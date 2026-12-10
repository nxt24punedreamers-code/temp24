# Pitch Starter Pack: 5-Agent Pipeline

## Complete Pipeline Overview

| Agent | Input | Output | Purpose |
|-------|-------|--------|---------|
| **Agent 1** (Extract) | RFP PDF/DOCX | Structured JSON | Parse RFP, extract client needs, goals, scope |
| **Agent 2** (Research) | RFP summary + keywords | Evidence items + costing recommendations | Search knowledge base for past work & precedent |
| **Agent 3** (Web Search) | Client name + context | Brand insights + website research | Research client brand, market position |
| **Agent 4** (Draft) | RFP + evidence + costing | Proposal sections + Word doc | Generate evidence-grounded draft proposal |
| **Agent 5** (Storytelling) | RFP + draft + brand research | Brand narrative + story | **NEW:** Create creative brand story for pitch |

## New: Agents 5 & Deck Generator

### Agent 5: Creative Brand Storytelling
**File:** `pipeline/agent5_storytelling.py`

Creates a compelling brand narrative that positions the company uniquely for the client RFP.

**Output (BrandStory):**
```python
{
  "opening_hook": "Memorable pitch opening",
  "narrative": "2-3 minute compelling story",
  "key_themes": [
    {"theme": "Theme name", "supporting_points": [...]}
  ],
  "differentiators": ["What makes us unique"],
  "closing_statement": "Memorable closing"
}
```

### Deck Generator: PowerPoint + Final Proposal
**File:** `pipeline/deckgen.py`

Generates a creative, professional pitch deck (PPTX) + final proposal (DOCX) with:
- **Title slide** with the brand story hook
- **Our Story** slide with the narrative
- **Your Challenge** slide (client context)
- **Why We're Positioned** slide (differentiators)
- **Our Approach** slide (key proposal sections)
- **Track Record** slide (credentials + evidence)
- **Commercial** slide (costing model)
- **Closing** slide with the brand story closing

Plus a final DOCX proposal with full details + evidence appendix.

## Flow in Streamlit UI

1. **Upload RFP** → Agent 1 extracts
2. **Run Research** → Agents 2 & 3 gather evidence + brand research
3. **Select Evidence** → Human picks which evidence to use + costing model
4. **Generate Draft** → Agent 4 creates draft proposal
5. **Request Edits** → Human can request section edits
6. **Create Pitch Deck** ✨ **NEW** → Agent 5 creates brand story + Deck Generator creates PPTX + final DOCX
7. **Download All** → Download draft, deck, final proposal

## API Endpoints

**New endpoints:**

```
POST /sessions/{id}/storytelling
  - Input: session with draft + brand research
  - Output: { "brand_story": BrandStory }

POST /sessions/{id}/generate-deck
  - Input: session with brand story + draft
  - Output: { "pptx_ready": true, "docx_ready": true }

GET /sessions/{id}/download-deck
  - Returns: pitch_deck.pptx file

GET /sessions/{id}/download-proposal
  - Returns: proposal_final.docx file
```

## Setup

Install new dependencies:
```bash
pip install python-pptx reportlab
```

Or update everything:
```bash
cd /path/to/PitchStarterPack/app/PitchStarterPack
pip install -r pyproject.toml --upgrade
```

## Outputs

After deck generation, you get:

1. **pitch_starter_pack.docx** — Draft proposal (editable, with citations)
2. **pitch_deck.pptx** — Creative PowerPoint deck (8 slides, brand-focused)
3. **proposal_final.docx** — Final formal proposal (with evidence appendix)

All files are:
- Uploaded to S3 (`pitchstarterpack-artifacts-330983282699`)
- Stored locally in temp directory
- Available for download via UI
