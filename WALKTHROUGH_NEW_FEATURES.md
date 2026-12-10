# New Features Walkthrough: Agent 5 & Pitch Deck Generation

## What's New?

After you create a draft proposal (Agent 4), you now have **two new steps**:

### Step 5: Create Pitch Deck (Agent 5 - Creative Storytelling)
### Step 6: Download All Files

---

## User Experience Flow

### After Draft is Generated

You'll see the draft review screen with sections, citations, and edit options (as before).

**New button appears:**
```
→ Create Pitch Deck & Final Proposal  [PRIMARY BUTTON]
```

---

### Click the Button → Agent 5 Storytelling Runs

The UI shows:
```
4. Create Pitch Deck & Final Proposal

🎨 Agent 5 is creating a creative brand story and pitch deck...
[Generating brand story...]
```

Agent 5 creates a **BrandStory** with:
- **Opening Hook**: A memorable, attention-grabbing statement about why this partnership is transformative
- **Narrative**: A 2-3 minute pitch story that connects the brand's expertise to the client's needs
- **Key Themes**: Major value propositions with supporting points
- **Differentiators**: What makes this brand uniquely suited for this client
- **Closing Statement**: A memorable close that leaves lasting impression

---

### Brand Story is Displayed

An expandable section shows the story:

```
📖 Brand Story

▶ Why We're the Right Partner for Your Digital Transformation

[Opening Hook]
"[Memorable statement about the partnership]"

[Full Narrative]
"We believe that transforming your business starts with understanding 
your unique challenges. For 10+ years, we've partnered with retail 
leaders to modernize their operations..."

[Key Themes]
- Omnichannel Integration
  • 50+ successful multi-channel migrations
  • Proven 98% customer retention through unified experience
  
- Data-Driven Decision Making
  • Enterprise analytics platform serving 500M+ transactions/year
  
[Differentiators]
- 10+ years in cloud transformation for retail
- 98% on-time delivery across all engagements
- Former client success team now leading implementation

[Closing]
"Let's build the future of retail together."
```

---

### Deck Generation Starts

The UI shows:
```
[Generating PowerPoint deck and final proposal...]
```

The system creates:

1. **pitch_deck.pptx** (8 creative slides)
   - Slide 1: Title slide with the opening hook (orange & navy branding)
   - Slide 2: Our Story (the full narrative)
   - Slide 3: Your Challenge (client's goals)
   - Slide 4: Why We're Uniquely Positioned (differentiators)
   - Slide 5: Our Proposed Approach (key sections from draft)
   - Slide 6: Proven Track Record (selected evidence/credentials)
   - Slide 7: Commercial Approach (costing model + rationale)
   - Slide 8: Closing slide with the closing statement

2. **proposal_final.docx** (formal final proposal)
   - Title page with client name
   - Our Story section (with opening hook + narrative)
   - Why We're Uniquely Positioned (themes + supporting points)
   - Your Challenge (client context, industry, goals)
   - Our Proposed Approach (all draft sections with citations)
   - Commercial Approach (pricing model)
   - Appendix: Full credentials with source links

Both files use professional branding (navy & orange colors from AWS).

---

### Final Step: Download All Files

When ready, you see:

```
✅ Your Pitch Package is Ready

[📄 Draft Proposal]  [🎨 PowerPoint Deck]  [📋 Final Proposal]
```

**Three files for download:**

1. **📄 Draft Proposal** (`pitch_starter_pack.docx`)
   - The original editable draft with citations
   - Use this to make your own edits before finalizing
   - Shows evidence sources inline

2. **🎨 PowerPoint Deck** (`pitch_deck.pptx`)
   - Creative, branded pitch presentation
   - 8 slides optimized for stakeholder presentations
   - Uses the brand story as the narrative spine
   - Professional design with navy & orange theme

3. **📋 Final Proposal** (`proposal_final.docx`)
   - Formal, comprehensive proposal document
   - Includes the brand story + full approach + all evidence
   - Ready to send to the client
   - Includes evidence appendix with source documentation

---

## Creative Elements

### Brand Story (Agent 5)
- Not just a summary of capabilities
- Tells a human-centered story about why this brand exists and what they stand for
- Connects the brand's story to the client's aspirations
- Uses specific evidence to build credibility (not generic claims)
- Memorable opening and closing statements

### PowerPoint Design
- **Slide 1:** Navy background, large orange opening hook (attention-grabbing)
- **Slide 2-7:** Professional layout with clear hierarchy and bullet points
- **Slide 8:** Navy background, large orange closing statement (memorable ending)
- Each slide is designed to be presented live (not read-heavy)
- The brand narrative carries through as the story spine

### Final Proposal
- Maintains professional formatting
- Interweaves the brand story with technical details
- Every claim is sourced and cited
- Evidence appendix shows the depth of research
- Ready to print and send

---

## Example Output Files

### Sample Brand Story (Agent 5 Output)

```
Opening Hook:
"Retail doesn't wait. Neither do we."

Narrative:
"For over a decade, we've been the trusted partner for retailers who 
refuse to be disrupted. We don't just implement technology—we transform 
how organizations operate, compete, and win in an omnichannel world. 
Our approach starts with deep understanding of your business, your 
customer, and your unique competitive pressures. Then we do what most 
consultants can't: we move fast and deliver exceptional outcomes."

Key Themes:
1. Omnichannel Excellence
   - 50+ successful multi-channel integrations
   - Average 3-month faster time-to-value than industry peers
   - 98% customer satisfaction on deployment

2. Cloud-First Architecture
   - 15+ petabytes of transaction data processed annually
   - 99.99% uptime across all cloud deployments
   - Architected for scale from day one

Differentiators:
- Former client success leaders now run your project
- Proprietary frameworks cutting deployment time by 40%
- Pre-built connectors for 100+ retail systems

Closing:
"Let's prove that transformation doesn't have to be disruptive."
```

---

## Behind the Scenes

**Agent 5 (Storytelling):**
- Takes the RFP, draft proposal, and brand research as input
- Uses Claude to generate a compelling narrative
- Outputs structured story components
- Ensures authenticity (uses only evidence from approved sources)

**Deck Generator:**
- Consumes the brand story, draft, costing, and evidence
- Uses `python-pptx` to create a professional PowerPoint
- Uses `python-docx` to create a formatted Word document
- All files are uploaded to S3 for durability

---

## What Makes This Creative?

1. **Opening Hook** — Grabs attention with a bold statement
2. **Narrative Spine** — Tells a cohesive story, not a bulleted list
3. **Differentiators** — What makes THIS brand unique, not generic
4. **Specific Evidence** — Uses real credentials and outcomes
5. **Closing Statement** — Leaves a lasting impression
6. **Design** — Professional branding, visual hierarchy, readable

The pitch deck and final proposal are **not** auto-generated summaries—they're **creatively crafted narratives** that position your brand as the obvious choice.

---

## Files Created in This Session

- `pipeline/agent5_storytelling.py` — Agent 5 implementation
- `pipeline/deckgen.py` — PowerPoint + final proposal generator
- `server.py` (updated) — New API endpoints for storytelling + deck generation
- `streamlit_app.py` (updated) — New UI stages for brand story + file downloads
- `pyproject.toml` (updated) — Added `python-pptx` and `reportlab` dependencies

---

## Next Steps

1. Install the new dependencies: `pip install python-pptx reportlab`
2. Restart FastAPI backend and Streamlit
3. Upload an RFP and go through the full pipeline
4. At the draft stage, click **"→ Create Pitch Deck & Final Proposal"**
5. Watch Agent 5 create the story and the deck generator create the files
6. Download all three files
