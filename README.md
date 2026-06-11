# 📄 AI Resume & Portfolio Builder

> A production-ready AI-powered application to help students create professional, ATS-optimised resumes, cover letters, and portfolio content — built with Python, Streamlit, and Google Gemini.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-red?logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Google%20Gemini-2.5%20Flash-yellow?logo=google&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## ✨ Features

| Feature | Description |
|---|---|
| **AI Resume Generator** | ATS-friendly resumes in Fresher, Internship, and Experienced styles |
| **Cover Letter Writer** | Personalised cover letters for any role and company |
| **Portfolio Generator** | Professional portfolio content across 5 sections |
| **ATS Score Checker** | Resume analysis with score, missing keywords, and suggestions |
| **PDF Export** | Download resumes and cover letters in 3 beautiful templates |
| **Dark Mode UI** | Custom CSS with purple accent, responsive layout |

---

## 🗂️ Project Structure

```
AI-Resume-Builder/
├── app.py                   # Main Streamlit application
├── requirements.txt         # Python dependencies
├── README.md                # This file
├── assets/                  # Static assets (logos, icons)
├── utils/
│   ├── __init__.py
│   ├── gemini_helper.py     # Gemini API interactions
│   ├── pdf_generator.py     # ReportLab PDF generation
│   ├── ats_checker.py       # ATS score analysis
│   └── portfolio_generator.py  # Portfolio content generation
└── templates/               # Reserved for future HTML templates
```

---

## 🚀 Quick Start (Local)

### Prerequisites
- Python 3.10 or higher
- A Google Gemini API key (free at [aistudio.google.com](https://aistudio.google.com/app/apikey))

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/yourusername/AI-Resume-Builder.git
cd AI-Resume-Builder

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate       # macOS/Linux
venv\Scripts\activate          # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
streamlit run app.py
```

The app opens at **http://localhost:8501**

---

## 🔑 Gemini API Setup

1. Visit [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Sign in with your Google account
3. Click **"Create API Key"** → copy the key
4. Paste it in the sidebar of the app and click **Activate Key**

> The free tier allows ~60 requests/minute — more than enough for personal use.

---

## ☁️ Streamlit Cloud Deployment

### Step-by-step

1. **Push to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit – AI Resume Builder"
   git remote add origin https://github.com/yourusername/AI-Resume-Builder.git
   git push -u origin main
   ```

2. **Deploy on Streamlit Cloud**
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Click **"New app"**
   - Select your GitHub repository and `app.py` as the main file
   - Click **"Deploy"**

3. **Optional: Store API key as a Secret**
   - In Streamlit Cloud → App Settings → Secrets
   - Add:
     ```toml
     GEMINI_API_KEY = "your_api_key_here"
     ```
   - Then update `app.py` to pre-fill from `st.secrets`:
     ```python
     import os
     if "GEMINI_API_KEY" in st.secrets:
         st.session_state.api_key = st.secrets["GEMINI_API_KEY"]
     ```

---

## 🎨 PDF Templates

| Template | Best For |
|---|---|
| **Modern** | Tech roles, startups, creative positions |
| **Professional** | Corporate, banking, consulting |
| **Minimal** | Any role — clean and distraction-free |

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit + Custom CSS |
| AI Backend | Google Gemini 1.5 Flash |
| PDF Generation | ReportLab |
| Language | Python 3.10+ |
| Deployment | Streamlit Cloud |

---

## 📁 Key Files Explained

### `app.py`
The main application with all 7 pages:
- Home, Student Info, Resume Generator, Cover Letter, Portfolio, ATS Checker, Export

### `utils/gemini_helper.py`
- `configure_gemini()` — initialise the API
- `generate_resume_content()` — ATS-optimised resume
- `generate_cover_letter()` — personalised cover letter

### `utils/pdf_generator.py`
- `generate_pdf()` — converts plain text to a styled PDF with ReportLab
- Supports 3 colour themes (Modern, Professional, Minimal)

### `utils/ats_checker.py`
- `check_ats_score()` — returns JSON with score, keywords, suggestions
- `get_keyword_density()` — counts common tech keywords

### `utils/portfolio_generator.py`
- `generate_portfolio_content()` — generates 5 portfolio sections via Gemini

---

## 📸 Screenshots

> Add screenshots of your running app here after deployment.

```
screenshots/
├── home.png
├── student_info.png
├── resume_generator.png
├── ats_checker.png
└── export.png
```

---

## 📊 Project Report Summary

**Title:** AI Resume & Portfolio Builder  
**Technology:** Python, Streamlit, Google Gemini API, ReportLab  
**Objective:** Help final-year students create professional, ATS-optimised job application documents using generative AI.

**Key Outcomes:**
- Reduces resume creation time from hours to under 2 minutes
- ATS scoring helps students improve keyword density before applying
- Three PDF export templates suit different industry requirements
- Deployable on Streamlit Cloud with zero infrastructure cost

**Future Scope:**
- LinkedIn profile import
- Job board integration (LinkedIn Jobs, Naukri)
- Multi-language resume support
- Interview preparation Q&A module

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

## 🙏 Acknowledgements

- [Google Generative AI](https://ai.google.dev/) for the Gemini API
- [Streamlit](https://streamlit.io/) for the rapid UI framework
- [ReportLab](https://www.reportlab.com/) for PDF generation

---

*Built as a Final Year BTech Major Project.*
