# Quick Start: Running Agents 1-5 & Pitch Deck on Windows

## Prerequisites
- Python 3.11+ installed (from earlier setup)
- AWS credentials configured (from earlier setup)
- Virtual environment created (from earlier setup)

---

## Step 1: Install New Dependencies

Open PowerShell and navigate to the project:

```powershell
cd "C:\Users\NXT24\Downloads\PitchStarterPack-main\PitchStarterPack-main\app\PitchStarterPack"
.\venv\Scripts\Activate.ps1
```

Install the new packages for PowerPoint and PDF:

```powershell
pip install python-pptx reportlab
```

Verify:
```powershell
python -c "from pptx import Presentation; print('✓ Ready to create pitch decks!')"
```

---

## Step 2: Set Environment Variables

In the same PowerShell (with venv active):

```powershell
$env:AWS_REGION = "us-west-2"
$env:PITCH_API_BASE = "http://127.0.0.1:8091"
$env:PITCH_SESSIONS_TABLE = "PitchStarterPackSessions"
$env:PITCH_ARTIFACTS_BUCKET = "pitchstarterpack-artifacts-330983282699"
$env:PITCH_DB_PATH = "C:\Users\NXT24\Downloads\PitchStarterPack-main\PitchStarterPack-main\app\PitchStarterPack\data\knowledge.duckdb"
```

---

## Step 3: Start FastAPI Backend

**Terminal 1:**

```powershell
cd "C:\Users\NXT24\Downloads\PitchStarterPack-main\PitchStarterPack-main\app\PitchStarterPack"
.\venv\Scripts\Activate.ps1
$env:AWS_REGION = "us-west-2"
$env:PITCH_API_BASE = "http://127.0.0.1:8091"
$env:PITCH_SESSIONS_TABLE = "PitchStarterPackSessions"
$env:PITCH_ARTIFACTS_BUCKET = "pitchstarterpack-artifacts-330983282699"
python -m uvicorn server:app --host 127.0.0.1 --port 8091 --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8091
```

---

## Step 4: Start Streamlit UI

**Terminal 2:**

```powershell
cd "C:\Users\NXT24\Downloads\PitchStarterPack-main\PitchStarterPack-main\app\PitchStarterPack"
.\venv\Scripts\Activate.ps1
$env:PITCH_API_BASE = "http://127.0.0.1:8091"
streamlit run ui/streamlit_app.py --server.port 8501
```

You should see:
```
You can now view your Streamlit app in your browser.
Local URL: http://localhost:8501
```

---

## Step 5: Use the System

Open **http://localhost:8501** in your browser.

### Full Pipeline Flow:

1. **Upload RFP** (sidebar)
   - Click "Analyze RFP" → Agent 1 extracts

2. **Run Research** 
   - Click "Run research + web search" → Agents 2 & 3 gather evidence + brand research

3. **Select Evidence**
   - Check/uncheck evidence items you want
   - Choose costing model
   - Click "Confirm selections & generate draft"

4. **Review Draft**
   - See all sections with citations
   - Request edits if needed
   - Click "Apply edit" to revise sections

5. **Create Pitch Deck** ✨ **NEW**
   - Click "→ Create Pitch Deck & Final Proposal"
   - Agent 5 creates a creative brand story
   - System generates PowerPoint + final proposal

6. **Download Everything**
   - 📄 Draft Proposal (editable)
   - 🎨 PowerPoint Deck (8-slide presentation)
   - 📋 Final Proposal (formal document)

---

## Example RFP Files to Test

Located in: `C:\Users\NXT24\Downloads\PitchStarterPack-main\PitchStarterPack-main\RFP_Dataset\TestingRFP\`

Try:
- `Request-for-Proposal-1.docx` — CRM implementation
- `Request-for-Proposal-2.docx` — Analytics platform
- `Request-for-Proposal-3.docx` — Cloud migration

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError: pptx` | Run `pip install python-pptx reportlab` |
| `Connection refused on 127.0.0.1:8091` | FastAPI not running. Check Terminal 1. |
| `streamlit: command not found` | Virtual environment not activated. Run `.\venv\Scripts\Activate.ps1` |
| Agent 5 times out | First run may take longer. It's calling Claude to create the story. Wait 1-2 min. |
| Download buttons don't work | Check that both FastAPI and Streamlit are running in separate terminals. |

---

## What Each Agent Does

| Agent | Input | Output | File |
|-------|-------|--------|------|
| **1: Extract** | RFP .docx | Structured JSON | `agent1_extract.py` |
| **2: Research** | RFP keywords | Evidence + costing | `agent2_research.py` |
| **3: Web Search** | Client name | Brand research | `agent3_websearch.py` |
| **4: Draft** | Evidence + costing | Proposal sections | `agent4_draft.py` |
| **5: Storytelling** | Draft + RFP + brand | Brand narrative ✨ **NEW** | `agent5_storytelling.py` |
| **Deck Generator** | Story + draft | PPTX + DOCX files ✨ **NEW** | `deckgen.py` |

---

## Output Files

After completing the pipeline, you get:

```
Downloads folder (browser)
├── pitch_starter_pack.docx        (Draft proposal, editable)
├── pitch_deck.pptx                (8-slide PowerPoint, creative)
└── proposal_final.docx            (Final formal proposal)
```

Also stored in AWS:
```
S3 Bucket: pitchstarterpack-artifacts-330983282699
├── rfps/{session_id}/
├── drafts/{session_id}/
├── decks/{session_id}/            ✨ NEW
└── proposals/{session_id}/        ✨ NEW
```

---

## Pro Tips

1. **Brand Story:** The opening hook and closing statement are designed to be memorable. Use them in the actual pitch!

2. **PowerPoint:** The deck is meant to be presented live. Each slide is concise—you fill in the details verbally.

3. **Final Proposal:** This is your formal deliverable. It has all the details, citations, and evidence appendix.

4. **Edit the Draft First:** Make any changes in the "Review & Edits" stage before generating the deck. The story and deck will reflect your final draft.

5. **Re-run Storytelling:** If you edit a draft section, you need to regenerate the deck to get the updated story. The pipeline captures whatever the final draft contains.

---

## Need Help?

- Check the logs in **Terminal 1** (FastAPI) and **Terminal 2** (Streamlit) for errors
- Error messages in the browser UI usually explain what went wrong
- If Agent 5 (storytelling) is slow, it's because it's calling Claude. First run takes ~30 seconds.

---

## Next: Deploy to AWS (Optional)

Once you're happy with the local version, you can deploy to AWS:

```bash
agentcore deploy
```

This would host the agent on AWS Lambda + API Gateway, accessible to anyone.

For now, the local setup is perfect for testing and iterating!

Enjoy your pitch automation! 🚀
