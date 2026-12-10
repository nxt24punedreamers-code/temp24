"""Chat-style UI for the Pitch Starter Pack: upload an RFP, watch the 4-agent
pipeline run stage by stage, make the human-in-the-loop picks (evidence,
costing model), review the draft, request section edits, download the .docx.
"""

import os
from datetime import datetime

import requests
import streamlit as st

API_BASE = os.environ.get("PITCH_API_BASE", "http://127.0.0.1:8091")

st.set_page_config(page_title="Pitch Starter Pack", page_icon="📝", layout="wide")

# --------------------------------------------------------------------------
# Styling
# --------------------------------------------------------------------------

st.markdown(
    """
    <style>
        :root {
            --psp-navy: #232F3E;
            --psp-orange: #FF9900;
            --psp-orange-dark: #E88B00;
        }

        .block-container { padding-top: 1.6rem; max-width: 1100px; }

        /* Header banner */
        .psp-hero {
            background: linear-gradient(135deg, var(--psp-navy) 0%, #324258 100%);
            border-radius: 14px;
            padding: 1.4rem 1.8rem;
            margin-bottom: 1.4rem;
            color: #fff;
        }
        .psp-hero h1 { margin: 0; font-size: 1.6rem; color: #fff; }
        .psp-hero p { margin: 0.35rem 0 0 0; color: #cdd6e0; font-size: 0.95rem; }

        /* Stepper */
        .psp-stepper { display: flex; gap: 0.5rem; margin-bottom: 1.4rem; }
        .psp-step {
            flex: 1; text-align: center; padding: 0.55rem 0.4rem;
            border-radius: 10px; font-size: 0.82rem; font-weight: 600;
            background: #F0F2F6; color: #8a8f98; border: 1px solid #e3e6eb;
        }
        .psp-step.done { background: #FFF3DF; color: var(--psp-orange-dark); border-color: #FFE0A3; }
        .psp-step.active {
            background: var(--psp-orange); color: #fff; border-color: var(--psp-orange-dark);
            box-shadow: 0 2px 6px rgba(255,153,0,0.35);
        }

        /* Section cards */
        .psp-card {
            background: #ffffff; border: 1px solid #ebedf0; border-radius: 12px;
            padding: 1rem 1.2rem; margin-bottom: 1rem;
        }

        div[data-testid="stSidebar"] {
            background: var(--psp-navy);
        }
        div[data-testid="stSidebar"] * { color: #e9edf2; }
        div[data-testid="stSidebar"] .stButton button {
            background: var(--psp-orange); color: #1a1a1a; border: none; font-weight: 600;
        }
        div[data-testid="stSidebar"] .stButton button:hover { background: var(--psp-orange-dark); color: #fff; }

        .psp-history-item {
            border: 1px solid #39465b; border-radius: 8px; padding: 0.5rem 0.65rem;
            margin-bottom: 0.4rem; font-size: 0.82rem; background: #2b3a4d;
        }
        .psp-history-item .client { font-weight: 700; color: #fff; }
        .psp-history-item .meta { color: #a9b4c2; font-size: 0.72rem; }

        .stButton button[kind="primary"] {
            background: var(--psp-orange); border-color: var(--psp-orange-dark); color: #1a1a1a;
            font-weight: 600;
        }
        .stButton button[kind="primary"]:hover { background: var(--psp-orange-dark); color: #fff; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="psp-hero">
        <h1>📝 Pitch Starter Pack</h1>
        <p>Upload an RFP → evidence-backed draft proposal, with you in the loop on sources and pricing.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------
# Session state
# --------------------------------------------------------------------------

if "session_id" not in st.session_state:
    st.session_state.session_id = None
if "stage" not in st.session_state:
    st.session_state.stage = "idle"
if "chat" not in st.session_state:
    st.session_state.chat = []  # list of (role, text)
if "history" not in st.session_state:
    st.session_state.history = []  # list of dicts: session_id, client_name, stage, created_at


def say(role: str, text: str):
    st.session_state.chat.append((role, text))


def render_chat():
    for role, text in st.session_state.chat:
        with st.chat_message(role):
            st.markdown(text)


def _client_label(rfp: dict | None) -> str:
    if not rfp:
        return "Untitled RFP"
    return rfp.get("client_name") or "Untitled RFP"


def upsert_history_entry():
    """Record/update the current session in the sidebar history list."""
    sid = st.session_state.session_id
    if not sid:
        return
    entry = {
        "session_id": sid,
        "client_name": _client_label(st.session_state.get("rfp")),
        "stage": st.session_state.stage,
        "created_at": st.session_state.get("_history_created_at") or datetime.now().strftime("%b %d, %H:%M"),
    }
    st.session_state._history_created_at = entry["created_at"]
    existing = next((h for h in st.session_state.history if h["session_id"] == sid), None)
    if existing:
        existing.update(entry)
    else:
        st.session_state.history.insert(0, entry)


def reset_for_new_rfp():
    """Archive the current session (if any) and clear state so a fresh RFP can be uploaded."""
    upsert_history_entry()
    for key in ("session_id", "rfp", "findings", "costing_recommendation", "brand", "draft",
                "has_images", "_history_created_at"):
        st.session_state.pop(key, None)
    st.session_state.session_id = None
    st.session_state.stage = "idle"
    st.session_state.chat = []


def load_session_from_history(session_id: str):
    """Pull a prior session's full state back from the backend and make it current."""
    resp = requests.get(f"{API_BASE}/sessions/{session_id}")
    if not resp.ok:
        st.error(f"Couldn't reload that session: {resp.text}")
        return
    state = resp.json()
    st.session_state.session_id = session_id
    st.session_state.stage = state.get("stage", "idle")
    st.session_state.rfp = state.get("rfp")
    st.session_state.has_images = state.get("has_images", False)
    if state.get("findings") is not None:
        st.session_state.findings = state["findings"]
    if state.get("costing_recommendation") is not None:
        st.session_state.costing_recommendation = state["costing_recommendation"]
    if state.get("brand") is not None:
        st.session_state.brand = state["brand"]
    if state.get("draft") is not None:
        st.session_state.draft = state["draft"]
    st.session_state.chat = [
        ("assistant", f"Reopened session for **{_client_label(state.get('rfp'))}** (stage: {state.get('stage')}).")
    ]


# --------------------------------------------------------------------------
# Sidebar: new RFP + upload + history
# --------------------------------------------------------------------------

with st.sidebar:
    st.markdown("### 📂 Pitch Sessions")

    if st.session_state.session_id:
        if st.button("➕ Start a new RFP", use_container_width=True):
            reset_for_new_rfp()
            st.rerun()
        st.divider()

    if not st.session_state.session_id:
        st.markdown("#### 1. Upload RFP")
        uploaded = st.file_uploader("RFP document (.docx)", type=["docx"])
        if uploaded and st.button("Analyze RFP", type="primary", use_container_width=True):
            with st.spinner("Agent 1 extracting the RFP..."):
                resp = requests.post(f"{API_BASE}/sessions", files={"file": (uploaded.name, uploaded.getvalue())})
            if resp.ok:
                data = resp.json()
                st.session_state.session_id = data["session_id"]
                st.session_state.rfp = data["rfp"]
                st.session_state.has_images = data.get("has_images", False)
                st.session_state.stage = "extracted"
                st.session_state.chat = []
                say("assistant", f"Extracted the RFP for **{data['rfp'].get('client_name') or 'the client'}**. "
                                 f"Scope areas: {', '.join(data['rfp'].get('scope_areas', [])) or 'none found'}.")
                if data.get("has_images"):
                    say("assistant", "⚠️ This RFP contains embedded images that were not analyzed (no vision pass wired up).")
                upsert_history_entry()
                st.rerun()
            else:
                st.error(resp.text)

    if st.session_state.history:
        st.markdown("#### 🕓 History")
        for h in st.session_state.history:
            is_current = h["session_id"] == st.session_state.session_id
            cols = st.columns([4, 1])
            with cols[0]:
                st.markdown(
                    f"""<div class="psp-history-item">
                        <div class="client">{'🟢 ' if is_current else ''}{h['client_name']}</div>
                        <div class="meta">{h['stage']} · {h['created_at']}</div>
                    </div>""",
                    unsafe_allow_html=True,
                )
            with cols[1]:
                if not is_current and st.button("Open", key=f"open_{h['session_id']}"):
                    load_session_from_history(h["session_id"])
                    st.rerun()

sid = st.session_state.session_id
if not sid:
    render_chat()
    st.info("👋 Upload an RFP in the sidebar to start a new pitch session.")
    st.stop()

# --------------------------------------------------------------------------
# Stepper
# --------------------------------------------------------------------------

STAGES = ["extracted", "researched", "selected", "drafted"]
STAGE_LABELS = {
    "extracted": "1 · Extract",
    "researched": "2 · Research & Costing",
    "selected": "3 · Selections",
    "drafted": "4 · Draft & Edits",
}
current_idx = STAGES.index(st.session_state.stage) if st.session_state.stage in STAGES else -1

stepper_html = '<div class="psp-stepper">'
for i, stg in enumerate(STAGES):
    cls = "psp-step"
    if i < current_idx:
        cls += " done"
    elif i == current_idx:
        cls += " active"
    stepper_html += f'<div class="{cls}">{STAGE_LABELS[stg]}</div>'
stepper_html += "</div>"
st.markdown(stepper_html, unsafe_allow_html=True)

render_chat()

with st.container():
    st.markdown('<div class="psp-card">', unsafe_allow_html=True)
    st.subheader("Extracted RFP")
    with st.expander("View structured extraction", expanded=(st.session_state.stage == "extracted")):
        st.json(st.session_state.rfp)
    st.markdown("</div>", unsafe_allow_html=True)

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
            upsert_history_entry()
            st.rerun()
        else:
            st.error(resp.text)

if st.session_state.stage in ("researched", "selected", "drafted"):
    findings = st.session_state.findings
    st.markdown("**Pick which evidence to use in the draft** (unchecked items are excluded):")
    selected_keys = []
    ev_counter = 0
    for f in findings:
        st.markdown(f"**Topic: {f['topic']}**")
        if f.get("gap_note"):
            st.warning(f"Gap: {f['gap_note']}")
        for e in f["evidence"]:
            key = f"{e['doc_id']}:{e['heading']}"
            label = f"[{e['doc_type']}] {e['doc_id']} — {e['heading']} (client: {e.get('client') or 'n/a'})"
            checked = st.checkbox(label, value=True, key=f"ev_{ev_counter}")
            with st.expander("preview", expanded=False):
                st.caption(e["text"])
                st.caption(f"Why relevant: {e.get('relevance_note', '')}")
            if checked:
                selected_keys.append(key)
            ev_counter += 1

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
                upsert_history_entry()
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
    col1, col2 = st.columns([1, 1])
    with col1:
        dl = requests.get(f"{API_BASE}/sessions/{sid}/download")
        if dl.ok:
            st.download_button("⬇️ Download draft .docx", dl.content, file_name="pitch_starter_pack.docx",
                                use_container_width=True)
    with col2:
        if st.button("→ Create Pitch Deck & Final Proposal", type="primary", use_container_width=True):
            st.session_state.stage = "generating_deck"
            st.rerun()

# --- Stage 4: Pitch Deck Generation ----------------------------------------

if st.session_state.stage == "generating_deck":
    st.subheader("4. Create Pitch Deck & Final Proposal")

    st.info("🎨 Agent 5 is creating a creative brand story and pitch deck...")

    with st.spinner("Generating brand story..."):
        story_resp = requests.post(f"{API_BASE}/sessions/{sid}/storytelling")

    if story_resp.ok:
        brand_story = story_resp.json()["brand_story"]
        st.session_state.brand_story = brand_story

        with st.expander("📖 Brand Story", expanded=True):
            st.markdown(f"### {brand_story['opening_hook']}")
            st.write(brand_story["narrative"])
            st.markdown("**Key Themes:**")
            for theme in brand_story.get("key_themes", []):
                st.markdown(f"- **{theme['theme']}**")
            st.markdown("**Differentiators:**")
            for diff in brand_story.get("differentiators", []):
                st.markdown(f"- {diff}")
            st.markdown(f"**Closing:** {brand_story['closing_statement']}")

        say("assistant", f"✨ Brand story created! Opening hook: **{brand_story['opening_hook'][:80]}...**")

        with st.spinner("Generating PowerPoint deck and final proposal..."):
            deck_resp = requests.post(f"{API_BASE}/sessions/{sid}/generate-deck")

        if deck_resp.ok:
            st.session_state.stage = "deck_complete"
            say("assistant", "✅ Pitch deck and final proposal ready!")
            st.rerun()
        else:
            st.error(f"Deck generation failed: {deck_resp.text}")
    else:
        st.error(f"Story generation failed: {story_resp.text}")

if st.session_state.stage == "deck_complete":
    st.subheader("✅ Your Pitch Package is Ready")

    col1, col2, col3 = st.columns(3)

    with col1:
        draft_dl = requests.get(f"{API_BASE}/sessions/{sid}/download")
        if draft_dl.ok:
            st.download_button("📄 Draft Proposal", draft_dl.content, file_name="pitch_starter_pack.docx",
                               use_container_width=True, key="draft_final")

    with col2:
        deck_dl = requests.get(f"{API_BASE}/sessions/{sid}/download-deck")
        if deck_dl.ok:
            st.download_button("🎨 PowerPoint Deck", deck_dl.content, file_name="pitch_deck.pptx",
                               use_container_width=True, key="deck_final")

    with col3:
        proposal_dl = requests.get(f"{API_BASE}/sessions/{sid}/download-proposal")
        if proposal_dl.ok:
            st.download_button("📋 Final Proposal", proposal_dl.content, file_name="proposal_final.docx",
                               use_container_width=True, key="proposal_final")

    st.markdown("---")
    if st.button("✅ Finish & start a new RFP", type="primary", use_container_width=True):
        reset_for_new_rfp()
        st.rerun()
