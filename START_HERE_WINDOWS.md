# 🚀 START HERE: Complete Setup Guide for Windows

**Everything you need to run the full Pitch Starter Pack system with the beautiful chat UI.**

---

## ✅ Prerequisites

- Python 3.11+ installed (from earlier setup)
- AWS credentials configured (from earlier setup)
- Virtual environment created (from earlier setup)

If you haven't done these yet, follow the **QUICK_START_WINDOWS.md** guide first.

---

## 📋 Complete Checklist

### Phase 1: Preparation (5 minutes)

- [ ] Open PowerShell
- [ ] Navigate to project folder
- [ ] Activate virtual environment
- [ ] Set environment variables

### Phase 2: Dependencies (5 minutes)

- [ ] Install backend packages
- [ ] Install UI packages
- [ ] Verify installations

### Phase 3: Run Backend (2 minutes)

- [ ] Terminal 1: Start FastAPI backend
- [ ] Confirm it's running on port 8091

### Phase 4: Run UI (2 minutes)

- [ ] Terminal 2: Start Flask UI
- [ ] Confirm it's running on port 8502

### Phase 5: Test (3 minutes)

- [ ] Open browser to http://localhost:8502
- [ ] Upload an RFP
- [ ] Watch all 5 agents work
- [ ] Download outputs

---

## 🎯 Step-by-Step Instructions

### STEP 1: Open PowerShell & Navigate

```powershell
# Open PowerShell (search "PowerShell" in Windows)
# Then navigate to the project:

cd "C:\Users\NXT24\Downloads\PitchStarterPack-main\PitchStarterPack-main\app\PitchStarterPack"
```

Verify you're in the right place:
```powershell
dir
# You should see: ui/, pipeline/, server.py, etc.
```

---

### STEP 2: Activate Virtual Environment

```powershell
.\venv\Scripts\Activate.ps1
```

You should see `(venv)` at the start of the prompt.

---

### STEP 3: Install ALL Dependencies

```powershell
# Backend dependencies
pip install boto3 streamlit fastapi uvicorn python-docx duckdb pydantic beautifulsoup4 python-multipart strands-agents bedrock-agentcore[strands-agents]

# Deck generation dependencies
pip install python-pptx reportlab

# UI dependencies
pip install flask flask-cors
```

This will take **10-15 minutes**. Let it finish.

**Verify:**
```powershell
python -c "import fastapi, flask, pptx, duckdb; print('✓ All packages installed!')"
```

---

### STEP 4: Set Environment Variables

**IMPORTANT:** Do this in the PowerShell where you'll run FastAPI.

```powershell
$env:AWS_REGION = "us-west-2"
$env:PITCH_API_BASE = "http://127.0.0.1:8091"
$env:PITCH_SESSIONS_TABLE = "PitchStarterPackSessions"
$env:PITCH_ARTIFACTS_BUCKET = "pitchstarterpack-artifacts-330983282699"
$env:PITCH_DB_PATH = "C:\Users\NXT24\Downloads\PitchStarterPack-main\PitchStarterPack-main\app\PitchStarterPack\data\knowledge.duckdb"
```

---

### STEP 5: Start FastAPI Backend

**In Terminal 1 (the one you've been using):**

Make sure venv is still activated and env vars are set, then:

```powershell
python -m uvicorn server:app --host 127.0.0.1 --port 8091 --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8091
```

**Leave this terminal running. Don't close it.**

---

### STEP 6: Start Beautiful UI

**Open a NEW PowerShell window (Ctrl+Shift+T or search "PowerShell" again):**

Navigate to the UI folder:
```powershell
cd "C:\Users\NXT24\Downloads\PitchStarterPack-main\PitchStarterPack-main\PitchStarterPack\ui"
```

Activate venv:
```powershell
..\..\..\..\app\PitchStarterPack\venv\Scripts\Activate.ps1
```

(Or navigate to app/PitchStarterPack and activate from there)

Start Flask:
```powershell
python flask_server.py
```

You should see:
```
🎨 Beautiful Pitch UI running at http://127.0.0.1:8502
📡 Backend connected to: http://127.0.0.1:8091
```

**Leave this terminal running. Don't close it.**

---

### STEP 7: Open in Browser

Open your browser and go to:

```
http://localhost:8502
```

You should see the beautiful chat interface with:
- Navy sidebar on the left
- Orange "New Pitch" button
- Empty chat area with emoji
- Upload button at the bottom

---

## 🎮 Using the System

### Upload an RFP

1. **Click the 📎 button** in the input area
2. **Select an RFP file** from: `C:\Users\NXT24\Downloads\PitchStarterPack-main\PitchStarterPack-main\RFP_Dataset\TestingRFP\`
   - Try: `Request-for-Proposal-1.docx`
3. **Click "Send"** (the arrow button)

You'll see the system start working:

```
📎 Uploading Request-for-Proposal-1.docx...

⚡ Agent 1: RFP Extractor              Running
   ═══════════════════════════════════════
   Analyzing document structure...

✓ Agent 1: RFP Extractor              Done
   ✓ Extracted RFP for Acme Digital
```

---

### Watch All Agents Work

As you proceed through each stage, you'll see:

**Agent 1:** 🟡 Running → 🟢 Done (RFP extraction)
**Agent 2:** 🟡 Running → 🟢 Done (Knowledge search)
**Agent 3:** 🟡 Running → 🟢 Done (Web search)
**Agent 4:** 🟡 Running → 🟢 Done (Draft generation)
**Agent 5:** 🟡 Running → 🟢 Done (Storytelling)
**Deck Gen:** 🟡 Running → 🟢 Done (PowerPoint creation)

Each agent shows:
- Status (Running/Done)
- Progress bar (animated)
- Details about what it's doing

---

### Select Evidence

After research runs, you'll see checkboxes for evidence items:

```
☑ Topic: Cloud Migration
  ☑ [Credential-5] Cloud Architecture (2021)
  ☑ [ProposalResponse-12] Migration Case Study
  
☑ Topic: Analytics
  ☑ [Credential-8] BI Implementation (2023)
```

- Keep the ones you want
- Uncheck any you want to exclude
- Click "Generate Draft Proposal"

---

### Download Your Files

After all agents complete, you'll see three download buttons:

1. **📄 Draft Proposal** — Editable version with citations
2. **🎨 PowerPoint Deck** — 8-slide creative presentation
3. **📋 Final Proposal** — Formal document with appendix

Click to download each file to your Downloads folder!

---

## 🎨 What the UI Looks Like

### Empty State
```
🤖
Upload an RFP to Get Started

Our AI agents will analyze your RFP and generate a complete pitch deck
```

### Agent Running
```
⚡ Agent 1: RFP Extractor                            Running
   ═══════════════════════════════════════════════════════════
   Analyzing document structure, tables, and key information...
```

### Agent Complete
```
✓ Agent 2: Research                                 Done
   ✓ Found 15 credentials
   ✓ Retrieved relevant case studies
```

### Download Ready
```
Your pitch package is ready!

Opening Hook: "Cloud transformation that respects your legacy,
empowers your future. We don't disrupt—we elevate."

[📄 Draft Proposal] [🎨 PowerPoint Deck] [📋 Final Proposal]
```

---

## ⏱️ How Long Does It Take?

| Stage | Time |
|-------|------|
| Upload RFP | 10-20 sec |
| Agent 1 (Extract) | 20-30 sec |
| Agent 2 (Research) | 30-45 sec |
| Agent 3 (Web Search) | 20-30 sec |
| Agent 4 (Draft) | 30-45 sec |
| Agent 5 (Storytelling) | 20-30 sec |
| Deck Generator | 15-20 sec |
| **TOTAL** | **~3-4 minutes** |

**First run slower?** Yes — the knowledge base downloads and indexes (~5 min). Subsequent runs are faster (2-3 min).

---

## 🧪 Test RFPs

Located in: `RFP_Dataset/TestingRFP/`

Try each one to see different outputs:

1. **Request-for-Proposal-1.docx** — CRM implementation
2. **Request-for-Proposal-2.docx** — Analytics platform
3. **Request-for-Proposal-3.docx** — Cloud migration

---

## 🛠️ Troubleshooting

### "Connection refused on 8091"
**Problem:** FastAPI backend not running.
**Solution:** Check Terminal 1. Is it still running? Restart it.

### "Flask app not found"
**Problem:** Wrong directory.
**Solution:** Make sure you're in `PitchStarterPack/ui/` before running `python flask_server.py`.

### "No module named X"
**Problem:** Dependency not installed.
**Solution:** Run `pip install [package_name]` in activated venv.

### "Port 8502 already in use"
**Problem:** Another process is using that port.
**Solution:** 
```powershell
netstat -ano | find "8502"
# Find the PID, then:
taskkill /PID [PID] /F
```

### "CORS error in browser console"
**Problem:** FastAPI CORS not configured.
**Solution:** Make sure FastAPI is running (check Terminal 1).

### "File upload doesn't work"
**Problem:** Backend not responding.
**Solution:** Check both terminals are running. Restart Flask UI (Terminal 2).

---

## 📱 Multiple Sessions

Each uploaded RFP gets its own session ID.

- You can upload multiple RFPs
- Each gets saved in history (left sidebar)
- Click on any to reload it
- All work independently

---

## 💾 Downloaded Files

Your three output files appear in Downloads:

```
Downloads/
├── pitch_starter_pack.docx       (Editable draft)
├── pitch_deck.pptx               (PowerPoint presentation)
└── proposal_final.docx           (Formal proposal)
```

They're also saved on AWS:
- S3 bucket: `pitchstarterpack-artifacts-330983282699`
- DynamoDB: Session state saved automatically

---

## 🎓 Next Steps

After you've tried it:

1. **Customize the UI:** Edit colors in `ui/modern_chat_ui.html`
2. **Change your RFPs:** Use your own .docx files
3. **Deploy to AWS:** Run `agentcore deploy` for production
4. **Add your data:** Ingest your own knowledge base

---

## 📚 Documentation

- **BEAUTIFUL_UI_README.md** — UI design & features
- **UI_SETUP_GUIDE.md** — Detailed setup instructions
- **AGENTS_SUMMARY.md** — How agents work
- **WHAT_WAS_ADDED.md** — Technical details

---

## 🎉 You're All Set!

You now have a complete, production-ready AI agent system with a beautiful modern interface.

**Next:** Upload an RFP and watch the magic happen! 🪄

---

## 💬 Questions?

If something isn't working:

1. Check the error message in the browser (F12 → Console)
2. Check Terminal 1 (FastAPI) for errors
3. Check Terminal 2 (Flask UI) for errors
4. Restart both terminals
5. Clear browser cache (Ctrl+Shift+Delete)

**Most issues resolve by restarting the terminals!**

---

## 🚀 Ready?

```powershell
# Terminal 1: Backend
python -m uvicorn server:app --host 127.0.0.1 --port 8091 --reload

# Terminal 2: UI  
python flask_server.py

# Browser:
http://localhost:8502
```

Enjoy! 🎨✨
