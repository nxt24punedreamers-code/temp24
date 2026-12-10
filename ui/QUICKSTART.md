# SETUP GUIDE - Proposal Headstart Python Flask

## ✅ Project Successfully Moved to Desktop!

Your Python Flask version of Proposal Headstart is now ready on:
```
C:\Users\LA_pkshir03\OneDrive - dentsu\Desktop\proposal-headstart
```

## 🚀 Getting Started (5 Steps)

### Step 1: Open Terminal/Command Prompt
Navigate to the Desktop folder:
```powershell
cd "C:\Users\LA_pkshir03\OneDrive - dentsu\Desktop\proposal-headstart"
```

### Step 2: Create Virtual Environment (Optional but Recommended)
```powershell
python -m venv venv
venv\Scripts\activate
```

### Step 3: Install Dependencies
```powershell
pip install -r requirements.txt
```

### Step 4: Start the Application
```powershell
python app.py
```

You should see:
```
 * Running on http://127.0.0.1:5000
 * Press CTRL+C to quit
```

### Step 5: Open in Browser
Navigate to: **http://localhost:5000**

---

## 📂 Project Structure

```
proposal-headstart/
│
├── app.py                      ⭐ Main Flask application
├── requirements.txt            📦 Python dependencies
├── .gitignore                  
├── README.md                   📚 Documentation
│
├── templates/                  🌐 HTML Files
│   ├── base.html              # Base template with header/footer
│   └── dashboard.html         # Main application page
│
├── static/                     🎨 Frontend Assets
│   ├── css/
│   │   └── style.css          # All application styles
│   └── js/
│       └── main.js            # JavaScript functions
│
├── backend/                    ⚙️ Backend Logic
│   ├── __init__.py
│   ├── models.py              # Data classes
│   ├── utils.py               # Utility functions
│   └── services/
│       └── rfp_analyzer.py    # RFP analysis service
│
└── data/                       📊 Data Layer
    └── mock_data.py           # Mock data for demo
```

---

## 🔧 Available Endpoints

### Upload & Analyze RFP
```
POST http://localhost:5000/api/analyze-rfp
Content-Type: application/json

Body: { "rfp_text": "Your RFP text here..." }
```

### Get Sample RFPs
```
GET http://localhost:5000/api/samples
```

### Health Check
```
GET http://localhost:5000/api/health
```

---

## 📦 What's Included

### Backend Files
- ✅ `app.py` - Flask application with 5 API endpoints
- ✅ `backend/models.py` - Data classes for type safety
- ✅ `backend/utils.py` - Utility functions
- ✅ `backend/services/rfp_analyzer.py` - RFP analysis engine
- ✅ `data/mock_data.py` - Sample data

### Frontend Files
- ✅ `templates/base.html` - Base template
- ✅ `templates/dashboard.html` - Main page (1500+ lines)
- ✅ `static/css/style.css` - Complete styling
- ✅ `static/js/main.js` - JavaScript utilities

### Configuration
- ✅ `requirements.txt` - All dependencies listed
- ✅ `.gitignore` - Git configuration
- ✅ `README.md` - Full documentation

---

## 📋 Features Working

✅ Upload/paste RFP documents  
✅ Sample RFP loading  
✅ RFP Analysis tab (extract client, goals, scope, budget, timeline)  
✅ Knowledge Search tab (case studies with relevance scoring)  
✅ Expert Suggestions tab (team member matching)  
✅ Story Outline tab (pitch narrative)  
✅ Gaps tab (gap analysis with recommendations)  
✅ Responsive design (desktop, tablet, mobile)  
✅ Loading animations  
✅ Tab navigation  

---

## 🛠️ Dependencies

```
Flask==3.0.0              # Web framework
Flask-CORS==4.0.0         # Cross-origin requests
python-dotenv==1.0.0      # Environment variables
Werkzeug==3.0.1          # WSGI utilities
Jinja2==3.1.2            # Template engine
click==8.1.7             # CLI utilities
colorama==0.4.6          # Colored terminal output
```

---

## 🎯 Next Steps

### Option 1: Run with Mock Data (Demo)
```powershell
python app.py
```
- Uses hardcoded sample data
- No backend setup needed
- Perfect for testing UI

### Option 2: Connect to Database
1. Set up PostgreSQL or MongoDB
2. Create database models
3. Update `backend/models.py`
4. Modify `app.py` to use database instead of mock data

### Option 3: Add Real NLP Analysis
1. Install NLP library: `pip install nltk spacy`
2. Enhance `backend/services/rfp_analyzer.py`
3. Improve extraction accuracy

---

## 🔧 Configuration

Create a `.env` file in the root directory:

```
FLASK_ENV=development
FLASK_DEBUG=True
API_TIMEOUT=30
ENABLE_EXPORTS=true
```

---

## 🚀 Deployment

### For Production:
```powershell
# Install gunicorn
pip install gunicorn

# Run production server
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Docker (Optional):
```powershell
# Build image
docker build -t proposal-headstart .

# Run container
docker run -p 5000:5000 proposal-headstart
```

---

## 📱 Browser Support

- ✅ Chrome/Chromium (Latest)
- ✅ Firefox (Latest)
- ✅ Safari (Latest)
- ✅ Edge (Latest)
- ✅ Mobile browsers (iOS Safari, Chrome Mobile)

---

## 🔐 Security Notes

- ✅ CORS properly configured
- ✅ Input validation on backend
- ✅ XSS protection via Jinja2 escaping
- ⏭️ Add CSRF protection in production
- ⏭️ Implement user authentication
- ⏭️ Add rate limiting

---

## ❓ Troubleshooting

### "Module not found: Flask"
```powershell
# Activate virtual environment first
venv\Scripts\activate
# Then install dependencies
pip install -r requirements.txt
```

### "Port 5000 already in use"
```powershell
# Use different port
$env:FLASK_ENV = "development"
# Edit app.py and change port=5000 to port=8000
```

### Templates not loading
- Ensure `templates/` folder exists in root directory
- Check file permissions
- Restart Flask server

### CSS/JS not loading
- Check browser console for 404 errors
- Verify files exist in `static/` folder
- Clear browser cache (Ctrl+Shift+Delete)

---

## 📞 Support

For issues:
1. Check the console for error messages
2. Review the README.md for detailed docs
3. Check Flask debug toolbar (if enabled)
4. Inspect browser console (F12)

---

## 🎉 You're All Set!

Your Python Flask Proposal Headstart application is ready!

**Location**: Desktop/proposal-headstart/  
**Start**: `python app.py`  
**Access**: http://localhost:5000  

Happy coding! 🚀
