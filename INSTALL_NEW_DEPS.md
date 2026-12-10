# Installing New Dependencies for Agent 5 & Pitch Deck

## Quick Install (Windows PowerShell)

After you've already set up the virtual environment (from the earlier setup guide), just run:

```powershell
# Make sure venv is activated
cd "C:\Users\NXT24\Downloads\PitchStarterPack-main\PitchStarterPack-main\app\PitchStarterPack"
.\venv\Scripts\Activate.ps1

# Install the new packages
pip install python-pptx reportlab
```

That's it! This adds:
- `python-pptx` — Creates PowerPoint files
- `reportlab` — Handles advanced PDF generation

## Verify Installation

```powershell
python -c "from pptx import Presentation; from reportlab.lib.pagesizes import letter; print('✓ PowerPoint & PDF libraries installed!')"
```

If you see the checkmark, you're ready to go!

## If You Already Have It All Set Up

Just restart your FastAPI backend and Streamlit UI:

**Terminal 1 (FastAPI):**
```powershell
cd "C:\Users\NXT24\Downloads\PitchStarterPack-main\PitchStarterPack-main\app\PitchStarterPack"
.\venv\Scripts\Activate.ps1
$env:AWS_REGION = "us-west-2"
$env:PITCH_API_BASE = "http://127.0.0.1:8091"
$env:PITCH_SESSIONS_TABLE = "PitchStarterPackSessions"
$env:PITCH_ARTIFACTS_BUCKET = "pitchstarterpack-artifacts-330983282699"
python -m uvicorn server:app --host 127.0.0.1 --port 8091 --reload
```

**Terminal 2 (Streamlit):**
```powershell
cd "C:\Users\NXT24\Downloads\PitchStarterPack-main\PitchStarterPack-main\app\PitchStarterPack"
.\venv\Scripts\Activate.ps1
streamlit run ui/streamlit_app.py --server.port 8501
```

Then refresh **http://localhost:8501** in your browser.

## New Flow in the UI

After you generate the draft proposal, you'll now see a button:

**→ Create Pitch Deck & Final Proposal**

Click it and the system will:
1. Run Agent 5 to create a creative brand story
2. Generate an 8-slide PowerPoint with the brand narrative
3. Create a final formal proposal document
4. Show you download buttons for all three files:
   - 📄 Draft Proposal (editable)
   - 🎨 PowerPoint Deck (creative pitch)
   - 📋 Final Proposal (formal deliverable)
