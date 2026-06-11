"""
app.py  –  AI Resume & Portfolio Builder
=========================================
A Streamlit application that uses Google Gemini to help students create
professional resumes, cover letters, and portfolio content.

Run: streamlit run app.py
"""

import streamlit as st
import time

# ── Page config MUST be first Streamlit call ────────────────────────────────
st.set_page_config(
    page_title="AI Resume Builder",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Local utilities ──────────────────────────────────────────────────────────
from utils.gemini_helper import configure_gemini, generate_resume_content, generate_cover_letter
from utils.portfolio_generator import generate_portfolio_content
from utils.ats_checker import check_ats_score, get_keyword_density
from utils.pdf_generator import generate_pdf


# ══════════════════════════════════════════════════════════════════════════════
# CUSTOM CSS — Dark-mode-aware design with purple accent
# ══════════════════════════════════════════════════════════════════════════════
def inject_css():
    st.markdown(
        """
        <style>
        /* ── Google Font ─────────────────────────────────────── */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Space+Grotesk:wght@400;600;700&display=swap');

        /* ── Root tokens ─────────────────────────────────────── */
        :root {
            --accent:        #6C63FF;
            --accent-light:  #8B85FF;
            --accent-dim:    #2D2A5E;
            --success:       #22C55E;
            --warning:       #F59E0B;
            --danger:        #EF4444;
            --card-bg:       rgba(255,255,255,0.04);
            --border:        rgba(108,99,255,0.25);
            --radius:        12px;
        }

        /* ── Global ──────────────────────────────────────────── */
        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        /* ── Sidebar ─────────────────────────────────────────── */
        section[data-testid="stSidebar"] {
            background: linear-gradient(160deg, #0F0E1A 0%, #1A1833 100%);
            border-right: 1px solid var(--border);
        }
        section[data-testid="stSidebar"] * { color: #E2E0FF !important; }

        .sidebar-logo {
            text-align: center;
            padding: 1.5rem 0 1rem;
        }
        .sidebar-logo h1 {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 1.4rem;
            font-weight: 700;
            color: #fff !important;
            margin: 0;
        }
        .sidebar-logo p {
            font-size: 0.75rem;
            color: #9999CC !important;
            margin: 0;
        }
        .sidebar-badge {
            display: inline-block;
            background: var(--accent-dim);
            color: var(--accent-light) !important;
            font-size: 0.65rem;
            font-weight: 600;
            padding: 2px 8px;
            border-radius: 20px;
            margin-top: 4px;
            letter-spacing: 0.08em;
            text-transform: uppercase;
        }

        /* ── Page header ─────────────────────────────────────── */
        .page-hero {
            background: linear-gradient(135deg, #1A1833 0%, #0F0E1A 60%, #1A1833 100%);
            border: 1px solid var(--border);
            border-radius: var(--radius);
            padding: 2rem 2.5rem;
            margin-bottom: 1.5rem;
            position: relative;
            overflow: hidden;
        }
        .page-hero::before {
            content: '';
            position: absolute;
            top: -60px; right: -60px;
            width: 200px; height: 200px;
            background: radial-gradient(circle, rgba(108,99,255,0.25) 0%, transparent 70%);
            border-radius: 50%;
        }
        .page-hero h2 {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 1.8rem;
            font-weight: 700;
            color: #fff;
            margin: 0 0 0.3rem;
        }
        .page-hero p {
            color: #9999CC;
            margin: 0;
            font-size: 0.95rem;
        }

        /* ── Cards ───────────────────────────────────────────── */
        .ai-card {
            background: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: var(--radius);
            padding: 1.25rem 1.5rem;
            margin-bottom: 1rem;
        }
        .ai-card h4 {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 1rem;
            font-weight: 600;
            color: var(--accent-light);
            margin: 0 0 0.5rem;
        }

        /* ── Score ring ──────────────────────────────────────── */
        .score-ring {
            display: flex;
            align-items: center;
            justify-content: center;
            flex-direction: column;
            padding: 1.5rem;
        }
        .score-number {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 3.5rem;
            font-weight: 700;
            line-height: 1;
        }
        .score-label { font-size: 0.85rem; color: #9999CC; margin-top: 4px; }

        /* ── Tag chips ───────────────────────────────────────── */
        .chip {
            display: inline-block;
            background: var(--accent-dim);
            color: var(--accent-light);
            font-size: 0.75rem;
            font-weight: 500;
            padding: 3px 10px;
            border-radius: 20px;
            margin: 3px;
        }
        .chip-danger {
            background: rgba(239,68,68,0.15);
            color: #FCA5A5;
        }
        .chip-success {
            background: rgba(34,197,94,0.15);
            color: #86EFAC;
        }

        /* ── Section divider ─────────────────────────────────── */
        .section-divider {
            border: none;
            border-top: 1px solid var(--border);
            margin: 1.5rem 0;
        }

        /* ── Streamlit widget overrides ──────────────────────── */
        div[data-testid="stTextInput"] input,
        div[data-testid="stTextArea"] textarea,
        div[data-testid="stSelectbox"] div {
            border-radius: 8px !important;
            border-color: var(--border) !important;
        }
        div[data-testid="stTextInput"] input:focus,
        div[data-testid="stTextArea"] textarea:focus {
            border-color: var(--accent) !important;
            box-shadow: 0 0 0 2px rgba(108,99,255,0.2) !important;
        }

        /* Primary buttons */
        div[data-testid="stButton"] button[kind="primary"] {
            background: linear-gradient(135deg, var(--accent) 0%, var(--accent-light) 100%) !important;
            border: none !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
            letter-spacing: 0.02em !important;
            transition: transform 0.15s, box-shadow 0.15s !important;
        }
        div[data-testid="stButton"] button[kind="primary"]:hover {
            transform: translateY(-1px) !important;
            box-shadow: 0 6px 20px rgba(108,99,255,0.35) !important;
        }

        /* ── Resume preview box ──────────────────────────────── */
        .resume-preview {
            background: #FAFAFA;
            color: #1A1A1A;
            border-radius: 8px;
            padding: 2rem;
            font-family: 'Courier New', monospace;
            font-size: 0.82rem;
            line-height: 1.6;
            white-space: pre-wrap;
            border: 1px solid #E0E0E0;
            max-height: 600px;
            overflow-y: auto;
        }

        /* ── Portfolio section cards ─────────────────────────── */
        .portfolio-section {
            background: var(--card-bg);
            border-left: 3px solid var(--accent);
            border-radius: 0 var(--radius) var(--radius) 0;
            padding: 1rem 1.25rem;
            margin-bottom: 1rem;
        }
        .portfolio-section h5 {
            font-family: 'Space Grotesk', sans-serif;
            color: var(--accent-light);
            font-size: 0.85rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            margin: 0 0 0.5rem;
        }

        /* ── API key input ───────────────────────────────────── */
        .api-key-box {
            background: linear-gradient(135deg, rgba(108,99,255,0.08) 0%, rgba(108,99,255,0.03) 100%);
            border: 1px dashed var(--border);
            border-radius: var(--radius);
            padding: 1.25rem 1.5rem;
            margin-bottom: 1.5rem;
        }

        /* ── Progress bar color ──────────────────────────────── */
        div[data-testid="stProgress"] > div > div {
            background: var(--accent) !important;
        }

        /* Hide Streamlit branding */
        #MainMenu, footer { visibility: hidden; }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ══════════════════════════════════════════════════════════════════════════════
# SESSION STATE INITIALISATION
# ══════════════════════════════════════════════════════════════════════════════
def init_session():
    defaults = {
        "api_key": "",
        "api_configured": False,
        "student_data": {},
        "generated_resume": "",
        "generated_cover_letter": "",
        "portfolio_content": {},
        "ats_result": {},
        "selected_template": "Modern",
        "resume_style": "Fresher",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
def render_sidebar():
    with st.sidebar:
        st.markdown(
            """
            <div class="sidebar-logo">
                <h1>📄 ResumeAI</h1>
                <p>Powered by Google Gemini</p>
                <span class="sidebar-badge">BTech Project</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("---")

        # API Key
        st.markdown("**🔑 Gemini API Key**")
        api_key_input = st.text_input(
            "Enter your API key",
            type="password",
            value=st.session_state.api_key,
            placeholder="AIza...",
            label_visibility="collapsed",
        )
        if api_key_input != st.session_state.api_key:
            st.session_state.api_key = api_key_input
            st.session_state.api_configured = False

        if st.button("✅ Activate Key", use_container_width=True):
            if api_key_input:
                with st.spinner("Verifying…"):
                    try:
                        configure_gemini(api_key_input)
                        st.session_state.api_configured = True
                        st.success("API key activated!")
                    except Exception as e:
                        st.error(f"Invalid key: {e}")
            else:
                st.warning("Please enter an API key.")

        status = "🟢 Active" if st.session_state.api_configured else "🔴 Not configured"
        st.caption(f"Status: {status}")

        st.markdown("---")
        st.markdown("**📌 Navigation**")
        page = st.radio(
            "Go to",
            [
                "🏠  Home",
                "👤  Student Info",
                "📝  Resume Generator",
                "✉️  Cover Letter",
                "🌐  Portfolio",
                "🔍  ATS Checker",
                "⬇️  Export",
            ],
            label_visibility="collapsed",
        )
        st.markdown("---")
        st.markdown("**⚙️ Settings**")
        st.session_state.selected_template = st.selectbox(
            "PDF Template", ["Modern", "Professional", "Minimal"]
        )
        st.session_state.resume_style = st.selectbox(
            "Resume Style", ["Fresher", "Internship", "Experienced"]
        )
        st.markdown("---")
        st.caption("v1.0.0 · Made with ❤️ using Streamlit")

    return page


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: HOME
# ══════════════════════════════════════════════════════════════════════════════
def page_home():
    st.markdown(
        """
        <div class="page-hero">
            <h2>🚀 AI Resume & Portfolio Builder</h2>
            <p>Create professional, ATS-optimized resumes and portfolios in minutes — powered by Google Gemini.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)
    features = [
        ("📝", "AI Resume Generator", "ATS-friendly resumes in Fresher, Internship & Experienced styles."),
        ("✉️", "Cover Letter Writer", "Personalized cover letters tailored to any job and company."),
        ("🌐", "Portfolio Builder", "Professional portfolio sections generated in seconds."),
        ("🔍", "ATS Score Checker", "Analyze your resume and get an ATS score out of 100."),
        ("🎨", "3 PDF Templates", "Modern, Professional, and Minimal themes for download."),
        ("⚡", "Instant Export", "Download your resume and cover letter as PDF with one click."),
    ]
    cols = [col1, col2, col3, col1, col2, col3]
    for (icon, title, desc), col in zip(features, cols):
        with col:
            st.markdown(
                f"""
                <div class="ai-card">
                    <div style="font-size:1.8rem">{icon}</div>
                    <h4>{title}</h4>
                    <p style="color:#9999CC;font-size:0.85rem;margin:0">{desc}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)
    st.markdown("### 🗺️ How to Get Started")
    steps = [
        ("1", "Get your Gemini API key from Google AI Studio (free)", "https://aistudio.google.com/app/apikey"),
        ("2", "Paste the key in the sidebar and click **Activate Key**", None),
        ("3", "Fill in your details under **Student Info**", None),
        ("4", "Generate your resume, cover letter, or portfolio", None),
        ("5", "Check your ATS score and download the PDF", None),
    ]
    for num, text, link in steps:
        extra = f" → [Get it here]({link})" if link else ""
        st.markdown(f"**Step {num}:** {text}{extra}")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: STUDENT INFO
# ══════════════════════════════════════════════════════════════════════════════
def page_student_info():
    st.markdown(
        """
        <div class="page-hero">
            <h2>👤 Student Information</h2>
            <p>Fill in your details below. All fields are used to personalise your AI-generated content.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    sd = st.session_state.student_data  # shorthand

    with st.form("student_form"):
        # ── Personal Details ──────────────────────────────────────────────
        st.markdown("#### 📋 Personal Details")
        c1, c2 = st.columns(2)
        with c1:
            name  = st.text_input("Full Name *", value=sd.get("name", ""), placeholder="e.g. Priya Sharma")
            email = st.text_input("Email *",     value=sd.get("email", ""), placeholder="priya@example.com")
            phone = st.text_input("Phone *",     value=sd.get("phone", ""), placeholder="+91 9876543210")
        with c2:
            linkedin = st.text_input("LinkedIn URL",  value=sd.get("linkedin", ""), placeholder="linkedin.com/in/priya")
            github   = st.text_input("GitHub URL",    value=sd.get("github", ""),   placeholder="github.com/priya")
            address  = st.text_input("City / Address", value=sd.get("address", ""), placeholder="Mumbai, Maharashtra")

        st.markdown("---")
        st.markdown("#### 🎯 Career Objective")
        objective = st.text_area(
            "Career Objective",
            value=sd.get("objective", ""),
            height=100,
            placeholder="Aspiring software engineer seeking to leverage Python and ML skills to build scalable solutions…",
        )

        st.markdown("---")
        st.markdown("#### 🎓 Education")
        education = st.text_area(
            "Education Details",
            value=sd.get("education", ""),
            height=130,
            placeholder=(
                "B.Tech Computer Science – XYZ University (2021–2025), CGPA 8.7\n"
                "12th Grade – ABC School (2021), 92%\n"
                "10th Grade – ABC School (2019), 95%"
            ),
        )

        st.markdown("---")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### 🛠️ Skills")
            skills = st.text_area(
                "Skills",
                value=sd.get("skills", ""),
                height=120,
                placeholder="Python, Java, React, Node.js, SQL, Machine Learning, Git, Docker, AWS…",
            )
            st.markdown("#### 🏆 Certifications")
            certifications = st.text_area(
                "Certifications",
                value=sd.get("certifications", ""),
                height=100,
                placeholder="Google Data Analytics Certificate (2024)\nAWS Cloud Practitioner (2024)…",
            )
        with c2:
            st.markdown("#### 🏅 Achievements")
            achievements = st.text_area(
                "Achievements",
                value=sd.get("achievements", ""),
                height=120,
                placeholder="1st Prize at Hackathon XYZ (2024)\nStudent of the Year Award (2023)…",
            )
            st.markdown("#### 🌐 Languages Known")
            languages = st.text_area(
                "Languages",
                value=sd.get("languages", ""),
                height=100,
                placeholder="English (Fluent), Hindi (Native), Marathi (Conversational)…",
            )

        st.markdown("---")
        st.markdown("#### 💼 Work Experience / Internships")
        experience = st.text_area(
            "Work Experience",
            value=sd.get("experience", ""),
            height=130,
            placeholder=(
                "Software Development Intern – TechCorp (Jun–Aug 2024)\n"
                "  • Built REST APIs using Flask, reducing response time by 30%\n"
                "  • Automated data pipelines using Python and Pandas"
            ),
        )

        st.markdown("---")
        st.markdown("#### 🚀 Projects")
        projects = st.text_area(
            "Projects",
            value=sd.get("projects", ""),
            height=160,
            placeholder=(
                "1. AI Chatbot (Python, LangChain, OpenAI)\n"
                "   – Built a document Q&A chatbot with 95% accuracy\n"
                "2. E-Commerce Platform (React, Node.js, MongoDB)\n"
                "   – Full-stack app with 500+ users"
            ),
        )

        st.markdown("---")
        submitted = st.form_submit_button("💾 Save Information", type="primary", use_container_width=True)

    if submitted:
        if not name or not email:
            st.error("⚠️ Name and Email are required fields.")
        else:
            st.session_state.student_data = {
                "name": name, "email": email, "phone": phone,
                "linkedin": linkedin, "github": github, "address": address,
                "objective": objective, "education": education, "skills": skills,
                "certifications": certifications, "achievements": achievements,
                "languages": languages, "experience": experience, "projects": projects,
            }
            st.success("✅ Information saved! Head to the Resume Generator to create your resume.")
            st.balloons()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: RESUME GENERATOR
# ══════════════════════════════════════════════════════════════════════════════
def page_resume_generator():
    st.markdown(
        """
        <div class="page-hero">
            <h2>📝 AI Resume Generator</h2>
            <p>Generate an ATS-optimised resume tailored to your style in one click.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not st.session_state.api_configured:
        st.warning("⚠️ Please activate your Gemini API key in the sidebar first.")
        return
    if not st.session_state.student_data.get("name"):
        st.info("ℹ️ Please fill in your **Student Info** before generating a resume.")
        return

    sd = st.session_state.student_data
    col1, col2 = st.columns([2, 1])
    with col1:
        style = st.selectbox(
            "Resume Style",
            ["Fresher", "Internship", "Experienced"],
            index=["Fresher", "Internship", "Experienced"].index(st.session_state.resume_style),
        )
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        generate_btn = st.button("⚡ Generate Resume", type="primary", use_container_width=True)

    if generate_btn:
        with st.spinner("🤖 Gemini is crafting your resume…"):
            progress = st.progress(0)
            for i in range(0, 80, 10):
                time.sleep(0.12)
                progress.progress(i)
            resume_text = generate_resume_content(sd, style)
            progress.progress(100)
            time.sleep(0.3)
            progress.empty()

        if resume_text.startswith("Error"):
            st.error(resume_text)
        else:
            st.session_state.generated_resume = resume_text
            st.success("✅ Resume generated successfully!")

    if st.session_state.generated_resume:
        st.markdown("---")
        st.markdown("### 👀 Resume Preview")
        st.markdown(
            f"<div class='resume-preview'>{st.session_state.generated_resume}</div>",
            unsafe_allow_html=True,
        )
        st.markdown("---")

        col1, col2, col3 = st.columns(3)
        with col1:
            template = st.selectbox("PDF Template", ["Modern", "Professional", "Minimal"], key="res_tpl")
        with col3:
            if st.button("📥 Download Resume PDF", type="primary", use_container_width=True):
                with st.spinner("Generating PDF…"):
                    pdf_bytes = generate_pdf(
                        st.session_state.generated_resume,
                        title=f"{sd.get('name', 'Resume')} – Resume",
                        template=template,
                    )
                st.download_button(
                    label="⬇️ Click to Save PDF",
                    data=pdf_bytes,
                    file_name=f"{sd.get('name', 'resume').replace(' ', '_')}_resume.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: COVER LETTER
# ══════════════════════════════════════════════════════════════════════════════
def page_cover_letter():
    st.markdown(
        """
        <div class="page-hero">
            <h2>✉️ AI Cover Letter Generator</h2>
            <p>Create a personalised cover letter for any job and company in seconds.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not st.session_state.api_configured:
        st.warning("⚠️ Please activate your Gemini API key in the sidebar first.")
        return
    if not st.session_state.student_data.get("name"):
        st.info("ℹ️ Please fill in your **Student Info** first.")
        return

    col1, col2 = st.columns(2)
    with col1:
        job_role = st.text_input("Job Role *", placeholder="e.g. Software Development Engineer Intern")
    with col2:
        company_name = st.text_input("Company Name *", placeholder="e.g. Google, Infosys, Startup XYZ")

    generate_btn = st.button("✉️ Generate Cover Letter", type="primary", use_container_width=True)

    if generate_btn:
        if not job_role or not company_name:
            st.error("Please enter both Job Role and Company Name.")
        else:
            with st.spinner("🤖 Crafting your cover letter…"):
                progress = st.progress(0)
                for i in range(0, 80, 10):
                    time.sleep(0.1)
                    progress.progress(i)
                letter = generate_cover_letter(st.session_state.student_data, job_role, company_name)
                progress.progress(100)
                time.sleep(0.2)
                progress.empty()

            if letter.startswith("Error"):
                st.error(letter)
            else:
                st.session_state.generated_cover_letter = letter
                st.success("✅ Cover letter generated!")

    if st.session_state.generated_cover_letter:
        st.markdown("---")
        st.markdown("### 📄 Cover Letter Preview")
        st.markdown(
            f"<div class='resume-preview'>{st.session_state.generated_cover_letter}</div>",
            unsafe_allow_html=True,
        )

        col1, col2 = st.columns(2)
        with col1:
            template = st.selectbox("PDF Template", ["Modern", "Professional", "Minimal"], key="cl_tpl")
        with col2:
            if st.button("📥 Download Cover Letter PDF", type="primary", use_container_width=True):
                with st.spinner("Generating PDF…"):
                    pdf_bytes = generate_pdf(
                        st.session_state.generated_cover_letter,
                        title="Cover Letter",
                        template=template,
                    )
                sd = st.session_state.student_data
                st.download_button(
                    label="⬇️ Click to Save PDF",
                    data=pdf_bytes,
                    file_name=f"{sd.get('name', 'cover_letter').replace(' ', '_')}_cover_letter.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: PORTFOLIO
# ══════════════════════════════════════════════════════════════════════════════
def page_portfolio():
    st.markdown(
        """
        <div class="page-hero">
            <h2>🌐 AI Portfolio Generator</h2>
            <p>Generate professional portfolio content to showcase on your personal website or LinkedIn.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not st.session_state.api_configured:
        st.warning("⚠️ Please activate your Gemini API key in the sidebar first.")
        return
    if not st.session_state.student_data.get("name"):
        st.info("ℹ️ Please fill in your **Student Info** first.")
        return

    if st.button("🌐 Generate Portfolio Content", type="primary", use_container_width=True):
        with st.spinner("🤖 Generating your portfolio sections…"):
            progress = st.progress(0)
            for i in range(0, 90, 15):
                time.sleep(0.2)
                progress.progress(i)
            content = generate_portfolio_content(st.session_state.student_data)
            progress.progress(100)
            time.sleep(0.2)
            progress.empty()
        st.session_state.portfolio_content = content
        st.success("✅ Portfolio content generated!")

    if st.session_state.portfolio_content:
        pc = st.session_state.portfolio_content
        sections = [
            ("introduction",    "👋 Personal Introduction"),
            ("about_me",        "🙋 About Me"),
            ("skills_summary",  "🛠️ Skills Summary"),
            ("project_showcase","🚀 Project Showcase"),
            ("career_goals",    "🎯 Career Goals"),
        ]
        for key, label in sections:
            if key in pc and not pc[key].startswith("Error"):
                st.markdown(
                    f"""
                    <div class="portfolio-section">
                        <h5>{label}</h5>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.markdown(pc[key])
                st.markdown("")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: ATS CHECKER
# ══════════════════════════════════════════════════════════════════════════════
def page_ats_checker():
    st.markdown(
        """
        <div class="page-hero">
            <h2>🔍 ATS Score Checker</h2>
            <p>Analyse your resume against Applicant Tracking Systems and get actionable feedback.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not st.session_state.api_configured:
        st.warning("⚠️ Please activate your Gemini API key in the sidebar first.")
        return

    resume_input = st.text_area(
        "Paste your resume text here (or use the generated resume below)",
        value=st.session_state.generated_resume,
        height=250,
        placeholder="Paste full resume text…",
    )
    job_desc = st.text_area(
        "Optional: Paste a Job Description for keyword matching",
        height=120,
        placeholder="Paste the job description here to get role-specific keyword analysis…",
    )

    if st.button("🔍 Analyse ATS Score", type="primary", use_container_width=True):
        if not resume_input.strip():
            st.error("Please provide resume text to analyse.")
        else:
            with st.spinner("🤖 Analysing your resume…"):
                progress = st.progress(0)
                for i in range(0, 85, 12):
                    time.sleep(0.15)
                    progress.progress(i)
                result = check_ats_score(resume_input, job_desc)
                progress.progress(100)
                time.sleep(0.2)
                progress.empty()
            st.session_state.ats_result = result
            st.success("✅ Analysis complete!")

    if st.session_state.ats_result:
        r = st.session_state.ats_result
        score = r.get("score", 0)
        grade = r.get("grade", "N/A")

        # Score colour
        if score >= 80:
            colour = "#22C55E"
        elif score >= 60:
            colour = "#F59E0B"
        else:
            colour = "#EF4444"

        # ── Score display ────────────────────────────────────────────────
        st.markdown("---")
        col1, col2 = st.columns([1, 2])
        with col1:
            st.markdown(
                f"""
                <div class="score-ring">
                    <div class="score-number" style="color:{colour}">{score}</div>
                    <div class="score-label">/ 100  ·  Grade {grade}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.progress(score / 100)

        with col2:
            st.markdown(f"**📊 Summary:** {r.get('summary', '')}")

            st.markdown("**✅ Strengths**")
            for s in r.get("strengths", []):
                st.markdown(
                    f"<span class='chip chip-success'>✓ {s}</span>",
                    unsafe_allow_html=True,
                )

        st.markdown("---")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**🔑 Missing Keywords**")
            for kw in r.get("missing_keywords", []):
                st.markdown(f"<span class='chip chip-danger'>✗ {kw}</span>", unsafe_allow_html=True)

        with col2:
            st.markdown("**⚡ Formatting Issues**")
            for fi in r.get("formatting_issues", []):
                st.markdown(f"<span class='chip'>⚠ {fi}</span>", unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("**💡 Improvement Suggestions**")
        for i, s in enumerate(r.get("improvement_suggestions", []), 1):
            st.markdown(
                f"""
                <div class="ai-card">
                    <h4>Suggestion {i}</h4>
                    <p style="margin:0;color:#CCC">{s}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

        # Keyword density
        st.markdown("---")
        st.markdown("**🔎 Keyword Density**")
        kd = get_keyword_density(resume_input)
        if kd:
            cols = st.columns(min(len(kd), 6))
            for (kw, cnt), col in zip(list(kd.items())[:6], cols):
                col.metric(kw.title(), cnt)
        else:
            st.info("No common tech keywords detected.")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: EXPORT
# ══════════════════════════════════════════════════════════════════════════════
def page_export():
    st.markdown(
        """
        <div class="page-hero">
            <h2>⬇️ Export Documents</h2>
            <p>Download your generated resume and cover letter as professional PDFs.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    template = st.selectbox("Select PDF Template", ["Modern", "Professional", "Minimal"])
    sd = st.session_state.student_data

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            """
            <div class="ai-card">
                <h4>📄 Resume PDF</h4>
                <p style="color:#9999CC;font-size:0.85rem">Download your ATS-optimised resume.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.session_state.generated_resume:
            pdf_bytes = generate_pdf(
                st.session_state.generated_resume,
                title=f"{sd.get('name', 'Resume')} – Resume",
                template=template,
            )
            st.download_button(
                label="⬇️ Download Resume PDF",
                data=pdf_bytes,
                file_name=f"{sd.get('name', 'resume').replace(' ', '_')}_resume.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        else:
            st.info("Generate your resume first.")

    with col2:
        st.markdown(
            """
            <div class="ai-card">
                <h4>✉️ Cover Letter PDF</h4>
                <p style="color:#9999CC;font-size:0.85rem">Download your personalised cover letter.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.session_state.generated_cover_letter:
            pdf_bytes_cl = generate_pdf(
                st.session_state.generated_cover_letter,
                title="Cover Letter",
                template=template,
            )
            st.download_button(
                label="⬇️ Download Cover Letter PDF",
                data=pdf_bytes_cl,
                file_name=f"{sd.get('name', 'cover_letter').replace(' ', '_')}_cover_letter.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        else:
            st.info("Generate your cover letter first.")

    st.markdown("---")
    st.markdown("#### 📋 Raw Text Export")
    col1, col2 = st.columns(2)
    with col1:
        if st.session_state.generated_resume:
            st.download_button(
                "⬇️ Resume (.txt)",
                data=st.session_state.generated_resume,
                file_name="resume.txt",
                mime="text/plain",
                use_container_width=True,
            )
    with col2:
        if st.session_state.generated_cover_letter:
            st.download_button(
                "⬇️ Cover Letter (.txt)",
                data=st.session_state.generated_cover_letter,
                file_name="cover_letter.txt",
                mime="text/plain",
                use_container_width=True,
            )


# ══════════════════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════════════════
def main():
    inject_css()
    init_session()
    page = render_sidebar()

    if "Home" in page:
        page_home()
    elif "Student Info" in page:
        page_student_info()
    elif "Resume Generator" in page:
        page_resume_generator()
    elif "Cover Letter" in page:
        page_cover_letter()
    elif "Portfolio" in page:
        page_portfolio()
    elif "ATS Checker" in page:
        page_ats_checker()
    elif "Export" in page:
        page_export()


if __name__ == "__main__":
    main()
