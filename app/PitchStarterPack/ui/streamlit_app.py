"""Chat-style UI for the Pitch Starter Pack: upload an RFP, watch the 4-agent
pipeline run stage by stage, make the human-in-the-loop picks (evidence,
costing model), review the draft, request section edits, download the .docx.
"""

import os
import time

import requests
import streamlit as st

API_BASE = os.environ.get("PITCH_API_BASE", "http://127.0.0.1:8091")

st.set_page_config(page_title="Pitch Starter Pack", layout="wide")
st.title("📝 Pitch Starter Pack")
st.caption("Upload an RFP → evidence-backed draft proposal, with you in the loop on sources and pricing.")

if "session_id" not in st.session_state:
    st.session_state.session_id = None
if "stage" not in st.session_state:
    st.session_state.stage = "idle"
if "chat" not in st.session_state:
    st.session_state.chat = []  # list of (role, text)


def say(role: str, text: str):
    st.session_state.chat.append((role, text))


def render_chat():
    for role, text in st.session_state.chat:
        with st.chat_message(role):
            st.markdown(text)


# --- Stage 1: upload + extract ---------------------------------------------

with st.sidebar:
    st.header("1. Upload RFP")
    uploaded = st.file_uploader("RFP document (.docx)", type=["docx"])
    if uploaded and st.button("Analyze RFP", type="primary"):
        with st.spinner("Agent 1 extracting the RFP..."):
            resp = requests.post(f"{API_BASE}/sessions", files={"file": (uploaded.name, uploaded.getvalue())})
        if resp.ok:
            data = resp.json()
            st.session_state.session_id = data["session_id"]
            st.session_state.rfp = data["rfp"]
            st.session_state.stage = "extracted"
            say("assistant", f"Extracted the RFP for **{data['rfp'].get('client_name') or 'the client'}**. "
                             f"Scope areas: {', '.join(data['rfp'].get('scope_areas', [])) or 'none found'}.")
            if data.get("has_images"):
                say("assistant", "⚠️ This RFP contains embedded images that were not analyzed (no vision pass wired up).")
        else:
            st.error(resp.text)

render_chat()

sid = st.session_state.session_id
if not sid:
    st.info("Upload an RFP in the sidebar to start.")
    st.stop()

st.subheader("Extracted RFP")
with st.expander("View structured extraction", expanded=(st.session_state.stage == "extracted")):
    st.json(st.session_state.rfp)

# --- Stage 2: research --------------------------------------------------

st.subheader("2. Research & Costing")
if st.session_state.stage == "extracted":
    if st.button("Run research + web search (Agents 2 & 3)", type="primary"):
        with st.spinner("Searching the approved knowledge library and the web..."):
            resp = requests.post(f"{API_BASE}/sessions/{sid}/research")
        if resp.ok:
            data = resp.json()
            st.session_state.findings = data["findings"]
            st.session_state.costing_recommendation = data["costing_recommendation"]
            st.session_state.brand = data["brand"]
            st.session_state.stage = "researched"
            n_evidence = sum(len(f["evidence"]) for f in data["findings"])
            say("assistant", f"Found {n_evidence} evidence items across {len(data['findings'])} topics. "
                             f"Suggested costing model: **{data['costing_recommendation']['recommended_model']}**.")
            st.rerun()
        else:
            st.error(resp.text)

if st.session_state.stage in ("researched", "selected", "drafted"):
    findings = st.session_state.findings
    st.markdown("**Pick which evidence to use in the draft** (unchecked items are excluded):")
    selected_keys = []
    for f in findings:
        st.markdown(f"**Topic: {f['topic']}**")
        if f.get("gap_note"):
            st.warning(f"Gap: {f['gap_note']}")
        for e in f["evidence"]:
            key = f"{e['doc_id']}:{e['heading']}"
            label = f"[{e['doc_type']}] {e['doc_id']} — {e['heading']} (client: {e.get('client') or 'n/a'})"
            checked = st.checkbox(label, value=True, key=f"ev_{key}")
            with st.expander("preview", expanded=False):
                st.caption(e["text"])
                st.caption(f"Why relevant: {e.get('relevance_note', '')}")
            if checked:
                selected_keys.append(key)

    st.markdown("**Costing model**")
    costing = st.session_state.costing_recommendation
    COSTING_MODELS = [
        "Fixed Price (Fixed Fee)", "Time and Materials (T&M)", "Capped Time and Materials (Not-to-Exceed)",
        "Cost-Plus Fixed Fee (CPFF)", "Cost-Plus Percentage of Cost (CPPC)", "Cost-Plus Incentive Fee (CPIF)",
        "Milestone-Based Pricing", "Value-Based Pricing", "Retainer", "Unit Pricing (Per-Unit / Per-Deliverable)",
        "Dedicated Team",
    ]
    default_idx = COSTING_MODELS.index(costing["recommended_model"]) if costing["recommended_model"] in COSTING_MODELS else 0
    with st.expander("Why this costing model?", expanded=False):
        st.write(costing["recommendation_rationale"])
        for opt in costing.get("options_considered", []):
            st.caption(f"- {opt['model']} (fit {opt['fit_score']}/5): {opt['rationale']}")
    chosen_model = st.selectbox("Select costing model to use in the draft", COSTING_MODELS, index=default_idx)

    with st.expander("Brand research (Agent 3)", expanded=False):
        brand = st.session_state.brand
        st.write(brand["summary"])
        for s in brand.get("suggestions", []):
            st.caption(f"- {s}")
        if brand.get("sources"):
            st.caption("Sources: " + ", ".join(brand["sources"]))

    if st.button("Confirm selections & generate draft (Agent 4)", type="primary"):
        with st.spinner("Saving selections..."):
            sel_resp = requests.post(
                f"{API_BASE}/sessions/{sid}/select",
                json={"selected_evidence_keys": selected_keys, "costing_model": chosen_model},
            )
        if not sel_resp.ok:
            st.error(sel_resp.text)
        else:
            with st.spinner("Agent 4 drafting the proposal..."):
                draft_resp = requests.post(f"{API_BASE}/sessions/{sid}/draft")
            if draft_resp.ok:
                st.session_state.draft = draft_resp.json()["draft"]
                st.session_state.stage = "drafted"
                say("assistant", f"Draft ready with {len(st.session_state.draft['sections'])} sections, "
                                 f"using {len(selected_keys)} evidence items and **{chosen_model}** pricing.")
                st.rerun()
            else:
                st.error(draft_resp.text)

# --- Stage 3: draft review + edits --------------------------------------

if st.session_state.stage == "drafted":
    st.subheader("3. Draft Review & Edits")
    draft = st.session_state.draft
    st.markdown(f"### {draft['title']}")

    for section in draft["sections"]:
        with st.expander(f"{section['heading']}", expanded=False):
            st.write(section["content"])
            if section["citations"]:
                st.caption("Sources: " + "; ".join(section["citations"]))
            if section["gap_flags"]:
                st.error("Gaps: " + "; ".join(section["gap_flags"]))

    st.markdown("**Request an edit to a section**")
    section_ids = [s["section_id"] for s in draft["sections"]]
    section_headings = {s["section_id"]: s["heading"] for s in draft["sections"]}
    pick = st.selectbox("Section", section_ids, format_func=lambda sid_: section_headings[sid_])
    instruction = st.text_area("What should change?", placeholder="e.g. Make this shorter and lead with the SLA commitment.")
    if st.button("Apply edit"):
        with st.spinner("Revising section..."):
            resp = requests.post(
                f"{API_BASE}/sessions/{sid}/edit-section",
                json={"section_id": pick, "instruction": instruction},
            )
        if resp.ok:
            st.session_state.draft = resp.json()["draft"]
            say("assistant", f"Updated section **{section_headings[pick]}** per your instruction.")
            st.rerun()
        else:
            st.error(resp.text)

    st.divider()
    dl = requests.get(f"{API_BASE}/sessions/{sid}/download")
    if dl.ok:
        st.download_button("⬇️ Download draft .docx", dl.content, file_name="pitch_starter_pack.docx")
