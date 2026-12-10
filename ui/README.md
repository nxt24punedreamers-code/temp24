# Proposal Headstart - Python Flask Application

A powerful Flask-based web application that leverages AI and document understanding to analyze RFPs and generate comprehensive pitch starter packs with sourced recommendations.

## 🎯 Features

- **📋 RFP Analysis** - Automatically extract goals, scope, budget, timeline, and evaluation criteria
- **🔍 Knowledge Search** - Find relevant case studies and past work from your knowledge library
- **👥 Expert Matching** - Identify the best team members based on skills and experience
- **📖 Story Outline** - Auto-generate a compelling narrative around the client's needs
- **🔗 Source Citations** - Every claim is linked to verified sources and documentation
- **⚠️ Gap Analysis** - Identify where your library lacks relevant experience
- **📱 Fully Responsive** - Works seamlessly on desktop, tablet, and mobile devices

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Installation

```bash
# 1. Navigate to project directory
cd proposal-headstart

# 2. Create a virtual environment (optional but recommended)
python -m venv venv

# 3. Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt
```

### Running the Application

```bash
# Start the Flask development server
python app.py
```

The application will be available at: **http://localhost:5000**

## 📁 Project Structure

```
proposal-headstart/
├── public/                    # Static assets
├── src/
│   ├── components/
│   │   ├── common/           # Reusable UI components
│   │   ├── sections/         # Page sections/tabs
│   │   └── layout/           # Layout components
│   ├── types/                # TypeScript type definitions
│   ├── data/                 # Mock data and fixtures
│   ├── styles/               # CSS modules and global styles
│   │   ├── variables.css     # CSS variables and design tokens
│   │   ├── globals.css       # Global resets and utilities
│   │   ├── layout.css        # Layout utilities
│   │   └── components.css    # Component styles
│   ├── utils/                # Utility functions and constants
│   ├── App.tsx               # Main App component
│   └── main.tsx              # Entry point
├── index.html                # HTML template
├── vite.config.ts            # Vite configuration
├── tsconfig.json             # TypeScript configuration
├── package.json              # Dependencies
└── README.md                 # This file
```

## 🛠️ Tech Stack

- **Framework**: React 19 with TypeScript
- **Build Tool**: Vite 8
- **Styling**: CSS3 with CSS Variables
- **Package Manager**: npm

## 📖 Usage

### Upload an RFP

1. Navigate to the Upload section
2. Paste your RFP document or select a sample
3. Click "Generate Starter Pack"

### Review Results

The application generates five sections:

1. **RFP Analysis** - Extracted requirements and evaluation criteria
2. **Relevant Cases** - Matching case studies with relevance scores
3. **Expert Suggestions** - Recommended team members
4. **Story Outline** - Narrative structure with supporting evidence
5. **Gaps & Needs** - Areas requiring attention or additional documentation

## 🎨 Design System

The project uses a comprehensive design system with:

- **Color Palette**: Primary (Blue), Secondary (Purple), Success (Green), Warning (Orange), Danger (Red)
- **Typography**: System fonts with hierarchical sizing
- **Spacing**: Consistent 8px-based spacing scale
- **Components**: Reusable buttons, cards, badges, and form elements

## 🔄 State Management

The app uses React hooks for state management:

```typescript
- currentPack: Stores the generated pitch starter pack
- activeTab: Tracks the currently selected tab
- isProcessing: Indicates when the API is processing
```

## 🌐 API Integration

Currently uses mock data. To integrate with a real backend:

1. Update `src/data/mockData.ts` with actual API calls
2. Modify `handleRFPSubmit()` in `App.tsx` to call your API
3. Handle loading states and error handling

Example integration:
```typescript
const response = await fetch('/api/analyze-rfp', {
  method: 'POST',
  body: JSON.stringify({ rfpText })
})
const data = await response.json()
setCurrentPack(data)
```

## 🧪 Testing

```bash
# Run tests (when configured)
npm run test
```

## 📱 Responsive Design

The application is fully responsive with breakpoints at:
- 1024px (tablet)
- 768px (mobile tablet)
- 480px (mobile phone)

## 🚀 Deployment

### Build Artifacts

```bash
npm run build
# Creates optimized bundle in ./dist/
```

### Deploy to Vercel

```bash
npm install -g vercel
vercel
```

### Deploy to Netlify

```bash
npm run build
# Connect your GitHub repo to Netlify
```

## 📝 Environment Variables

Create a `.env` file in the root directory:

```env
VITE_API_URL=http://localhost:3000/api
VITE_ENV=development
```

See `.env.example` for all available options.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support, email support@example.com or open an issue on GitHub.

## 🗺️ Roadmap

- [ ] Real backend API integration
- [ ] User authentication and projects
- [ ] Export to PowerPoint/PDF
- [ ] Team collaboration features
- [ ] Advanced filtering and sorting
- [ ] Custom branding options
- [ ] Integration with knowledge management systems

## 📚 Additional Resources

- [React Documentation](https://react.dev)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)
- [Vite Guide](https://vitejs.dev/guide/)
- [CSS Variables Reference](https://developer.mozilla.org/en-US/docs/Web/CSS/--*)

---

**Last Updated**: 2026-12-10
**Version**: 0.1.0
