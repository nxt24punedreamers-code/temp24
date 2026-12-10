# Beautiful Claude-Like Chat UI Setup

## Overview

A modern, beautiful chat interface that integrates with your FastAPI backend. Shows all 5 agents working in real-time with live progress indicators.

**Features:**
- Claude-like design (navy sidebar, orange accents)
- Live agent progress visualization
- File upload with drag-and-drop
- Multi-agent pipeline visualization
- Evidence selector
- Download buttons for all outputs
- Responsive mobile design

---

## Quick Start (Windows)

### Step 1: Install Flask

In PowerShell (with venv activated):

```powershell
pip install flask flask-cors
```

### Step 2: Start FastAPI Backend (Terminal 1)

```powershell
cd "C:\Users\NXT24\Downloads\PitchStarterPack-main\PitchStarterPack-main\app\PitchStarterPack"
.\venv\Scripts\Activate.ps1
$env:AWS_REGION = "us-west-2"
$env:PITCH_API_BASE = "http://127.0.0.1:8091"
$env:PITCH_SESSIONS_TABLE = "PitchStarterPackSessions"
$env:PITCH_ARTIFACTS_BUCKET = "pitchstarterpack-artifacts-330983282699"
python -m uvicorn server:app --host 127.0.0.1 --port 8091 --reload
```

### Step 3: Start Beautiful UI (Terminal 2)

```powershell
cd "C:\Users\NXT24\Downloads\PitchStarterPack-main\PitchStarterPack-main\PitchStarterPack\ui"
python flask_server.py
```

You should see:
```
🎨 Beautiful Pitch UI running at http://127.0.0.1:8502
📡 Backend connected to: http://127.0.0.1:8091
```

### Step 4: Open in Browser

**Visit: http://localhost:8502**

---

## UI Features

### 1. Sidebar Navigation
- Logo + app title
- "New Pitch" button
- Recent sessions history
- Active session highlight

### 2. Chat Area
- Empty state with emoji
- Messages from user (right, blue)
- Messages from assistant (left, gray)
- **Agent progress cards** showing:
  - Agent name
  - Status (Pending/Running/Done)
  - Progress bar (animated)
  - Details about what it's doing

### 3. Upload Area
- Click 📎 to upload RFP (PDF, DOCX, TXT)
- Text input for descriptions
- Send button with arrow

---

## Full Pipeline Flow

### Stage 1️⃣: Upload RFP
```
User: Uploads Request-for-Proposal-1.docx
↓
[Agent 1: RFP Extractor] ⚡ Running
├─ Analyzing document structure
├─ Extracting client name, goals, scope
└─ ✓ Done (Shows scope areas found)
```

**UI Shows:**
- Agent 1 progress card with animated progress bar
- Details: "Found X scope areas"
- "Run Research & Web Search" button appears

### Stage 2️⃣: Research & Web Search
```
User: Clicks "Run Research & Web Search"
↓
[Agent 2: Knowledge Base Research] ⚡ Running
├─ Searching knowledge base
├─ Finding relevant case studies
└─ ✓ Done (Found X credentials)

[Agent 3: Web Search] ⚡ Running
├─ Researching client brand
├─ Fetching market insights
└─ ✓ Done (Brand research complete)
```

**UI Shows:**
- Both agents' progress
- Final message: "Found X evidence items"
- **Evidence selector appears** with checkboxes

### Stage 3️⃣: Select Evidence
```
User: Sees evidence items grouped by topic
├─ ☑ Topic 1 Evidence
├─ ☑ Topic 2 Evidence
└─ ☑ Topic 3 Evidence

User clicks: "Generate Draft Proposal"
```

**UI Shows:**
- Expandable evidence panel
- Checkbox for each piece of evidence
- "Generate Draft Proposal" button

### Stage 4️⃣: Draft Generation
```
[Agent 4: Draft Generator] ⚡ Running
├─ Creating proposal sections
├─ Adding citations
└─ ✓ Done (Generated X sections)
```

**UI Shows:**
- Draft progress card
- Final status: "Generated X sections using Y evidence items"
- "Create Pitch Deck" button appears

### Stage 5️⃣: Pitch Deck & Storytelling ✨
```
[Agent 5: Storytelling] ⚡ Running
├─ Crafting brand narrative
├─ Creating opening hook
└─ ✓ Done

[Deck Generator] ⚡ Running
├─ Creating PowerPoint slides
├─ Generating final proposal
└─ ✓ Done
```

**UI Shows:**
- Both progress cards
- Brand story displayed: Opening hook + narrative + themes
- Three download buttons:
  - 📄 Draft Proposal
  - 🎨 PowerPoint Deck
  - 📋 Final Proposal

---

## UI Components

### Message Types

**User Message (Blue, Right-aligned)**
```
┌─────────────────────────┐
│  Upload RFP doc         │  U
└─────────────────────────┘
```

**Assistant Message (Gray, Left-aligned)**
```
AI  ┌─────────────────────────────────┐
    │  Processing your RFP with...    │
    └─────────────────────────────────┘
```

### Agent Status Card

```
⚡ Agent 1: RFP Extractor                    Running
   ═════════════════════════════════════════════
   Details: Analyzing document structure...
```

```
✓ Agent 2: Research                          Done
   ✓ Found 15 credentials
   ✓ Retrieved relevant case studies
```

---

## Color Scheme

- **Primary (Navy):** `#232F3E` — Sidebar background
- **Accent (Orange):** `#FF9900` — Buttons, highlights, accents
- **Background:** White
- **Secondary Background:** Light gray `#f8f9fa`
- **Text Primary:** `#202122` — Main text
- **Text Secondary:** `#65676b` — Muted text
- **Status Running:** Yellow `#eab308` — Animated pulse
- **Status Done:** Green `#22c55e` — Checkmark
- **Status Pending:** Gray `#e5e7eb` — Waiting

---

## File Structure

```
PitchStarterPack/ui/
├── flask_server.py              ← Flask app serving the UI
├── modern_chat_ui.html          ← Beautiful chat interface
├── UI_SETUP_GUIDE.md            ← This file
└── requirements.txt             ← Python dependencies
```

---

## Styling Features

### Animations
- **Slide In:** Messages fade in from bottom
- **Pulse:** Running agent icon pulses
- **Progress Bar:** Animated loading effect

### Responsive Design
- **Desktop:** Sidebar + Chat
- **Tablet:** Stacked sidebar and chat
- **Mobile:** Full responsive layout

### Accessibility
- Semantic HTML
- ARIA labels
- Keyboard navigation (Enter to send)
- Color contrast compliant

---

## Customization

### Change Colors

Edit the `:root` section in `modern_chat_ui.html`:

```css
:root {
    --primary: #232F3E;        /* Sidebar background */
    --accent: #FF9900;         /* Button, highlights */
    --bg: #ffffff;             /* Main background */
    --text-primary: #202122;   /* Main text */
}
```

### Change Sidebar Logo

In HTML, find:
```html
<div class="sidebar-logo">📝</div>
```

Change emoji to any icon you want (e.g., `🤖`, `🎯`, `💼`)

### Adjust Layout Width

```css
.sidebar {
    width: 280px;  /* ← Change this */
}
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "Connection refused" | Make sure FastAPI is running on 8091 |
| File upload not working | Check CORS is enabled in FastAPI |
| Buttons don't work | Check browser console for JS errors (F12) |
| Styling looks broken | Clear browser cache (Ctrl+Shift+Delete) |
| Running on different port | Change port in `flask_server.py` or `PORT` env var |

---

## Environment Variables

```powershell
$env:PITCH_API_BASE = "http://127.0.0.1:8091"  # Backend URL
$env:PORT = "8502"                              # UI port
```

---

## Browser Support

- ✅ Chrome/Chromium (recommended)
- ✅ Firefox
- ✅ Safari
- ✅ Edge
- ⚠️ IE11 (not supported)

---

## API Integration

The UI sends requests to the FastAPI backend:

```
Upload → POST /sessions
Research → POST /sessions/{id}/research
Select → POST /sessions/{id}/select
Draft → POST /sessions/{id}/draft
Storytelling → POST /sessions/{id}/storytelling
Deck → POST /sessions/{id}/generate-deck
Download → GET /sessions/{id}/download*
```

All endpoints are automatically proxied through Flask with CORS enabled.

---

## Development Mode

To auto-reload on file changes:

```bash
python flask_server.py
```

This runs Flask in debug mode. Changes to HTML/CSS/JS auto-refresh.

---

## Production Deployment

For production, serve with a proper WSGI server:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8502 flask_server:app
```

---

## Next Steps

1. ✅ Install Flask: `pip install flask flask-cors`
2. ✅ Start FastAPI backend (port 8091)
3. ✅ Start Flask UI (port 8502)
4. ✅ Open http://localhost:8502
5. ✅ Upload an RFP and watch agents work!
6. 📊 Download all three output files

Enjoy the beautiful new UI! 🎨