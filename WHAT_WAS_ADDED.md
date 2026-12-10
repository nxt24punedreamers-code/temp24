# What's New: Agents 5 & Pitch Deck Generation

## New Agent: Agent 5 - Creative Storytelling

### Purpose
Transforms a technical proposal into a compelling, emotionally resonant brand narrative.

Instead of: "We have 10+ years of cloud experience with 98% on-time delivery"

Agent 5 creates: "For over a decade, we've been the trusted partner for retailers who refuse to be disrupted. We don't just implement technology—we transform how organizations compete..."

### How It Works
- **Input:** RFP details, draft proposal, brand research
- **Process:** Claude generates a creative narrative with opening hook, story, themes, differentiators, closing
- **Output:** Structured brand story

```python
{
  "opening_hook": "Memorable pitch opening",
  "narrative": "2-3 min compelling story",
  "key_themes": [{theme, supporting_points}],
  "differentiators": ["What makes us unique"],
  "closing_statement": "Memorable close"
}
```

### File
`pipeline/agent5_storytelling.py` (96 lines)

---

## New Component: Pitch Deck & Proposal Generator

### Purpose
Creates three professional output files:
1. **PowerPoint Deck** (8 creative slides with brand story)
2. **Final Proposal Word Doc** (formal deliverable)
3. (Files generated automatically, no PDF conversion needed yet)

### Features
- **Slide 1:** Title slide with opening hook (branded Navy & Orange)
- **Slide 2:** Our Story (full brand narrative)
- **Slide 3:** Your Challenge (client's goals)
- **Slide 4:** Why We're Unique (differentiators)
- **Slide 5:** Our Approach (proposal sections)
- **Slide 6:** Track Record (credentials + evidence)
- **Slide 7:** Commercial (costing model)
- **Slide 8:** Closing (memorable conclusion)

**Final Proposal includes:**
- Brand story section
- Client context
- Full proposed approach with citations
- Commercial terms
- Evidence appendix with source documentation

### File
`pipeline/deckgen.py` (220+ lines)

---

## Updated Files

### 1. `pyproject.toml`
Added dependencies:
```
python-pptx>=0.6.23      # PowerPoint generation
reportlab>=4.0.0         # Advanced PDF/document rendering
```

### 2. `server.py`
Added 4 new API endpoints:

```python
POST /sessions/{id}/storytelling
  # Input: session with draft + brand research
  # Output: { "brand_story": BrandStory }
  # Does: Runs Agent 5 to create creative brand narrative

POST /sessions/{id}/generate-deck
  # Input: session with brand_story + draft
  # Output: { "pptx_ready": true, "docx_ready": true }
  # Does: Creates PowerPoint + final proposal

GET /sessions/{id}/download-deck
  # Returns: pitch_deck.pptx file

GET /sessions/{id}/download-proposal
  # Returns: proposal_final.docx file
```

Also added imports for Agent 5 and deck generator.

### 3. `ui/streamlit_app.py`
Added new UI stages:

**New Stage: "generating_deck"**
- Shows brand story creation process
- Displays the brand story with all components
- Shows deck generation process

**New Stage: "deck_complete"**
- Download buttons for all three files:
  - 📄 Draft Proposal
  - 🎨 PowerPoint Deck
  - 📋 Final Proposal

**Updated Stage: "drafted"**
- Added button "→ Create Pitch Deck & Final Proposal"

---

## Usage Flow

### In Streamlit UI

After generating a draft (Agent 4):

```
1. Review draft sections
2. Request edits if needed
3. Click "→ Create Pitch Deck & Final Proposal"
   ↓
4. Agent 5 creates brand story
   - Opening hook
   - Narrative
   - Key themes
   - Differentiators
   - Closing statement
   ↓
5. Deck generator creates files
   - pitch_deck.pptx (8 slides)
   - proposal_final.docx
   ↓
6. Download all three files
   - Draft proposal (editable)
   - PowerPoint deck (presentation)
   - Final proposal (formal)
```

---

## API Flow

### New Endpoints

```
POST /sessions/{id}/storytelling
├─ Input: session with draft + brand research
├─ Calls: Agent 5 (create_brand_story)
└─ Output: BrandStory object saved to session

POST /sessions/{id}/generate-deck
├─ Input: session with brand_story + draft + costing + evidence
├─ Calls: generate_pitch_deck (deckgen.py)
├─ Outputs:
│  ├─ pitch_deck.pptx (uploaded to S3)
│  └─ proposal_final.docx (uploaded to S3)
└─ Returns: File paths + ready status

GET /sessions/{id}/download-deck
├─ Retrieves: pitch_deck.pptx
└─ Returns: FileResponse to browser

GET /sessions/{id}/download-proposal
├─ Retrieves: proposal_final.docx
└─ Returns: FileResponse to browser
```

---

## Technical Details

### Agent 5 (Storytelling)

**System Prompt:**
- Instructs Claude to be a creative storyteller
- Creates human-centered narratives
- Uses evidence from approved sources
- Outputs structured story components

**Output Model (Pydantic):**
```python
class BrandStory(BaseModel):
    opening_hook: str
    narrative: str
    key_themes: list[ThemeHighlight]
    differentiators: list[str]
    closing_statement: str
```

### Deck Generator

**Uses:**
- `python-pptx` to create PowerPoint
- `python-docx` to create Word document

**Features:**
- Professional navy & orange branding
- Proper text formatting and hierarchy
- Slide layouts optimized for presentation
- Proper document formatting with headings
- Evidence citations in final proposal

---

## Files Changed/Added

### New Files
```
pipeline/agent5_storytelling.py    (96 lines) — Agent 5 implementation
pipeline/deckgen.py                 (220+ lines) — Deck & proposal generator
AGENTS_SUMMARY.md                   — Complete pipeline overview
WALKTHROUGH_NEW_FEATURES.md         — Detailed walkthrough with examples
QUICK_START_WINDOWS.md              — Windows setup guide
INSTALL_NEW_DEPS.md                 — Dependency installation guide
WHAT_WAS_ADDED.md                   — This file
```

### Modified Files
```
pyproject.toml                      — Added python-pptx, reportlab
server.py                           — Added 4 new endpoints
ui/streamlit_app.py                 — Added 2 new UI stages
```

---

## Installation

### For Windows Users

```powershell
cd path/to/PitchStarterPack/app/PitchStarterPack
.\venv\Scripts\Activate.ps1
pip install python-pptx reportlab
```

### For Linux/Mac Users

```bash
cd path/to/PitchStarterPack/app/PitchStarterPack
source .venv/bin/activate
pip install python-pptx reportlab
```

---

## Output Examples

### Brand Story (Agent 5 Output)
```
Opening Hook:
"Retail doesn't wait. Neither do we."

Narrative:
"For over a decade, we've been the trusted partner for retailers 
who refuse to be disrupted. We don't just implement technology—
we transform how organizations operate, compete, and win..."

Key Themes:
- Omnichannel Excellence (with supporting points)
- Cloud-First Architecture (with supporting points)
- Customer-Centric Innovation (with supporting points)

Differentiators:
- Former client success leaders now run your project
- Proprietary frameworks cutting deployment time by 40%
- Pre-built connectors for 100+ retail systems

Closing:
"Let's prove that transformation doesn't have to be disruptive."
```

### Generated Files
```
pitch_starter_pack.docx         — Original editable draft
pitch_deck.pptx                 — 8-slide creative presentation
proposal_final.docx             — Formal proposal with appendix
```

---

## What Makes This Creative?

1. **Opening Hook** — Memorable, attention-grabbing statement
2. **Narrative Spine** — Tells a cohesive story, not bullet lists
3. **Authentic Evidence** — Uses real credentials from approved sources
4. **Differentiators** — Specific reasons why THIS brand is unique
5. **Emotional Connection** — Speaks to client's aspirations, not just requirements
6. **Professional Design** — Branded, readable, presentation-ready
7. **Memorable Closing** — Leaves lasting impression

The pitch deck is **not** a generic summary—it's a **creative narrative** that positions the brand as the obvious choice.

---

## Testing Checklist

- [ ] Install python-pptx and reportlab
- [ ] Upload an RFP
- [ ] Run Agent 1 (extract)
- [ ] Run Agent 2 & 3 (research)
- [ ] Select evidence and costing model
- [ ] Generate draft (Agent 4)
- [ ] Request edits (optional)
- [ ] Click "Create Pitch Deck & Final Proposal"
- [ ] Wait for Agent 5 storytelling
- [ ] Review the brand story
- [ ] Wait for deck generation
- [ ] Download all three files
- [ ] Check PowerPoint opens correctly
- [ ] Check final proposal has all sections + appendix
- [ ] Verify citations and evidence are present

---

## Future Enhancements

Possible additions:
- PDF export (currently Word only, but PDF is easy to add)
- Slide animations and transitions
- Custom branding colors/themes
- Executive summary slide generation
- Risk/mitigation slide
- Timeline/roadmap slide
- Budget breakdown visualization
- Team org chart slide

For now, the core pipeline (Agents 1-5 + deck generation) is complete and ready to use!

---

## Questions?

Refer to:
- **WALKTHROUGH_NEW_FEATURES.md** — See what users experience
- **QUICK_START_WINDOWS.md** — Step-by-step setup and usage
- **AGENTS_SUMMARY.md** — Pipeline overview
