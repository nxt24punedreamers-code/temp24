"""FastAPI backend orchestrating the 4-agent pitch pipeline as a fixed,
code-driven sequence (agents never delegate to each other directly). The
Streamlit chat UI (ui/streamlit_app.py) is the only intended client.

Flow:
  POST /sessions                      -> upload RFP, run Agent 1 (extract)
  POST /sessions/{id}/research        -> run Agent 2 (research) + Agent 3 (web search)
  POST /sessions/{id}/select          -> human picks evidence + costing model
  POST /sessions/{id}/draft           -> run Agent 4 (draft) + render .docx
  POST /sessions/{id}/edit-section    -> human-in-the-loop section edit
  GET  /sessions/{id}/download        -> fetch the latest .docx
"""

import os
import tempfile

from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel

from pipeline.agent1_extract import extract_rfp
from pipeline.agent2_research import recommend_costing, research_topics
from pipeline.agent3_websearch import research_brand
from pipeline.agent4_draft import apply_section_edit, draft_proposal, edit_section
from pipeline.agent5_storytelling import create_brand_story
from pipeline.deckgen import generate_pitch_deck
from pipeline.docgen import generate_docx
from pipeline.schemas import (
    BrandInsight,
    CostingRecommendation,
    DraftProposal,
    EvidenceItem,
    RFPExtraction,
    ResearchFindings,
)
from pipeline.session_store import load_session, new_session_id, save_session
from storage import s3

app = FastAPI(title="Pitch Starter Pack API")

DRAFT_DIR = os.path.join(tempfile.gettempdir(), "pitch_starter_pack_drafts")
os.makedirs(DRAFT_DIR, exist_ok=True)


def _get_session(session_id: str) -> dict:
    state = load_session(session_id)
    if state is None:
        raise HTTPException(404, f"session {session_id} not found")
    return state


@app.post("/sessions")
async def create_session(file: UploadFile):
    session_id = new_session_id()
    tmp_path = os.path.join(DRAFT_DIR, f"{session_id}_{file.filename}")
    with open(tmp_path, "wb") as f:
        f.write(await file.read())

    s3.upload_file(tmp_path, f"rfps/{session_id}/{file.filename}")

    extracted = extract_rfp(tmp_path)
    rfp: RFPExtraction = extracted["extraction"]

    state = {
        "session_id": session_id,
        "rfp_path": tmp_path,
        "rfp": rfp.model_dump(),
        "has_images": extracted["has_images"],
        "stage": "extracted",
    }
    save_session(session_id, state)
    return {"session_id": session_id, "rfp": rfp.model_dump(), "has_images": extracted["has_images"]}


@app.post("/sessions/{session_id}/research")
async def run_research(session_id: str):
    state = _get_session(session_id)
    rfp = RFPExtraction.model_validate(state["rfp"])

    topics = rfp.scope_areas or [rfp.background[:120] or "general proposal"]
    findings: list[ResearchFindings] = research_topics(topics)

    rfp_summary = f"{rfp.background}\nGoals: {rfp.goals}\nScope: {rfp.scope_areas}"
    costing = recommend_costing(rfp_summary)

    brand = research_brand(rfp.client_name or "the client", context=rfp.background[:200])

    state["findings"] = [f.model_dump() for f in findings]
    state["costing_recommendation"] = costing.model_dump()
    state["brand"] = brand.model_dump()
    state["stage"] = "researched"
    save_session(session_id, state)

    return {"findings": state["findings"], "costing_recommendation": state["costing_recommendation"], "brand": state["brand"]}


class SelectPayload(BaseModel):
    selected_evidence_keys: list[str]  # "doc_id:heading"
    costing_model: str
    costing_rationale: str = ""


@app.post("/sessions/{session_id}/select")
async def select_evidence_and_costing(session_id: str, payload: SelectPayload):
    state = _get_session(session_id)
    all_evidence: list[dict] = []
    for f in state.get("findings", []):
        all_evidence.extend(f["evidence"])

    by_key = {f"{e['doc_id']}:{e['heading']}": e for e in all_evidence}
    selected = [by_key[k] for k in payload.selected_evidence_keys if k in by_key]

    costing = CostingRecommendation.model_validate(state["costing_recommendation"])
    costing.recommended_model = payload.costing_model
    if payload.costing_rationale:
        costing.recommendation_rationale = payload.costing_rationale

    state["selected_evidence"] = selected
    state["costing_decision"] = costing.model_dump()
    state["stage"] = "selected"
    save_session(session_id, state)
    return {"selected_count": len(selected), "costing_decision": state["costing_decision"]}


@app.post("/sessions/{session_id}/draft")
async def run_draft(session_id: str):
    state = _get_session(session_id)
    rfp = RFPExtraction.model_validate(state["rfp"])
    evidence = [EvidenceItem.model_validate(e) for e in state.get("selected_evidence", [])]
    costing = CostingRecommendation.model_validate(state["costing_decision"])
    brand = BrandInsight.model_validate(state["brand"]) if state.get("brand") else None

    draft = draft_proposal(rfp, evidence, costing, brand)

    docx_path = os.path.join(DRAFT_DIR, f"{session_id}_draft.docx")
    generate_docx(draft, docx_path, evidence_pool=evidence)
    s3.upload_file(docx_path, f"drafts/{session_id}/pitch_starter_pack.docx")

    state["draft"] = draft.model_dump()
    state["docx_path"] = docx_path
    state["stage"] = "drafted"
    save_session(session_id, state)
    return {"draft": state["draft"], "docx_ready": True}


class EditPayload(BaseModel):
    section_id: str
    instruction: str


@app.post("/sessions/{session_id}/edit-section")
async def edit_section_endpoint(session_id: str, payload: EditPayload):
    state = _get_session(session_id)
    draft = DraftProposal.model_validate(state["draft"])
    evidence = [EvidenceItem.model_validate(e) for e in state.get("selected_evidence", [])]

    revised = edit_section(draft, payload.section_id, payload.instruction, evidence)
    draft = apply_section_edit(draft, revised)

    docx_path = state["docx_path"]
    generate_docx(draft, docx_path, evidence_pool=evidence)
    s3.upload_file(docx_path, f"drafts/{session_id}/pitch_starter_pack.docx")

    state["draft"] = draft.model_dump()
    save_session(session_id, state)
    return {"section": revised.model_dump(), "draft": state["draft"]}


@app.get("/sessions/{session_id}/download")
async def download_docx(session_id: str):
    state = _get_session(session_id)
    path = state.get("docx_path")
    if not path or not os.path.exists(path):
        raise HTTPException(404, "no draft generated yet")
    return FileResponse(path, filename="pitch_starter_pack.docx")


@app.get("/sessions/{session_id}")
async def get_session(session_id: str):
    return _get_session(session_id)


@app.post("/sessions/{session_id}/storytelling")
async def run_storytelling(session_id: str):
    state = _get_session(session_id)
    rfp = RFPExtraction.model_validate(state["rfp"])
    draft = DraftProposal.model_validate(state["draft"])
    brand = BrandInsight.model_validate(state.get("brand", {}))

    story = create_brand_story(rfp, draft, brand)

    state["brand_story"] = story.model_dump()
    state["stage"] = "storytelling_done"
    save_session(session_id, state)

    return {"brand_story": state["brand_story"]}


@app.post("/sessions/{session_id}/generate-deck")
async def generate_deck(session_id: str):
    state = _get_session(session_id)
    rfp = RFPExtraction.model_validate(state["rfp"])
    draft = DraftProposal.model_validate(state["draft"])
    brand_story = state.get("brand_story")
    costing = CostingRecommendation.model_validate(state.get("costing_decision", {}))
    evidence = [EvidenceItem.model_validate(e) for e in state.get("selected_evidence", [])]

    if not brand_story:
        raise HTTPException(400, "Brand story not generated yet. Run /storytelling first.")

    pptx_path = os.path.join(DRAFT_DIR, f"{session_id}_deck.pptx")
    docx_path = os.path.join(DRAFT_DIR, f"{session_id}_proposal_final.docx")

    from pipeline.agent5_storytelling import BrandStory
    brand_story_obj = BrandStory.model_validate(brand_story)
    generate_pitch_deck(pptx_path, docx_path, rfp, draft, brand_story_obj, costing, evidence)

    s3.upload_file(pptx_path, f"decks/{session_id}/pitch_deck.pptx")
    s3.upload_file(docx_path, f"proposals/{session_id}/proposal_final.docx")

    state["pptx_path"] = pptx_path
    state["proposal_docx_path"] = docx_path
    state["stage"] = "deck_generated"
    save_session(session_id, state)

    return {"pptx_ready": True, "docx_ready": True, "files": {"pptx": pptx_path, "docx": docx_path}}


@app.get("/sessions/{session_id}/download-deck")
async def download_deck(session_id: str):
    state = _get_session(session_id)
    path = state.get("pptx_path")
    if not path or not os.path.exists(path):
        raise HTTPException(404, "no deck generated yet")
    return FileResponse(path, filename="pitch_deck.pptx")


@app.get("/sessions/{session_id}/download-proposal")
async def download_proposal(session_id: str):
    state = _get_session(session_id)
    path = state.get("proposal_docx_path")
    if not path or not os.path.exists(path):
        raise HTTPException(404, "no proposal generated yet")
    return FileResponse(path, filename="proposal_final.docx")


@app.get("/health")
async def health():
    return {"status": "ok"}
