"""
gemini_helper.py
Handles all Google Gemini API interactions for the AI Resume Builder.
"""

import google.generativeai as genai
import streamlit as st


def configure_gemini(api_key: str):
    """Configure the Gemini API with the provided key."""
    genai.configure(api_key=api_key)


def get_model():
    """Return a configured Gemini generative model."""
    return genai.GenerativeModel("gemini-2.5-flash")


def generate_resume_content(student_data: dict, style: str = "Fresher") -> str:
    """
    Generate ATS-friendly resume content using Gemini.

    Args:
        student_data: Dictionary containing all student information.
        style: Resume style — 'Fresher', 'Internship', or 'Experienced'.

    Returns:
        Generated resume text.
    """
    model = get_model()

    prompt = f"""
You are an expert resume writer specializing in ATS-optimized resumes for students and professionals.

Create a professional, ATS-friendly resume for the following person using the '{style}' style.

STUDENT DATA:
- Name: {student_data.get('name', '')}
- Email: {student_data.get('email', '')}
- Phone: {student_data.get('phone', '')}
- LinkedIn: {student_data.get('linkedin', '')}
- GitHub: {student_data.get('github', '')}
- Address: {student_data.get('address', '')}
- Career Objective: {student_data.get('objective', '')}
- Education: {student_data.get('education', '')}
- Skills: {student_data.get('skills', '')}
- Certifications: {student_data.get('certifications', '')}
- Projects: {student_data.get('projects', '')}
- Work Experience: {student_data.get('experience', '')}
- Achievements: {student_data.get('achievements', '')}
- Languages: {student_data.get('languages', '')}

INSTRUCTIONS:
1. Format the resume in clean plain text with clear section headings (use === for section breaks).
2. Use strong action verbs and quantifiable achievements where possible.
3. Tailor the tone for a {style} resume.
4. Include all provided sections — skip only truly empty ones.
5. Keep it concise, under 2 pages worth of content.
6. Ensure it passes ATS scanners by using standard section names.

Generate the full resume now:
"""
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error generating resume: {str(e)}"


def generate_cover_letter(student_data: dict, job_role: str, company_name: str) -> str:
    """
    Generate a customized cover letter.

    Args:
        student_data: Student information dictionary.
        job_role: Target job role.
        company_name: Target company name.

    Returns:
        Generated cover letter text.
    """
    model = get_model()

    prompt = f"""
You are a professional career counselor and expert cover letter writer.

Write a compelling, personalized cover letter for the following applicant:

APPLICANT:
- Name: {student_data.get('name', '')}
- Email: {student_data.get('email', '')}
- Skills: {student_data.get('skills', '')}
- Experience: {student_data.get('experience', 'Fresher / No prior experience')}
- Projects: {student_data.get('projects', '')}
- Achievements: {student_data.get('achievements', '')}

TARGET:
- Job Role: {job_role}
- Company: {company_name}

INSTRUCTIONS:
1. Write a professional 3-paragraph cover letter.
2. Opening: Express enthusiasm for the role and company.
3. Middle: Highlight 2-3 key skills/projects relevant to the role.
4. Closing: Call to action, thank the reader.
5. Keep tone confident but not arrogant.
6. Personalize it specifically for {company_name} and {job_role}.

Write the cover letter now:
"""
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error generating cover letter: {str(e)}"


def improve_resume_section(section_text: str, section_name: str) -> str:
    """
    Improve a specific resume section using AI.

    Args:
        section_text: Current text of the section.
        section_name: Name of the section (e.g., 'Skills', 'Projects').

    Returns:
        Improved section text.
    """
    model = get_model()

    prompt = f"""
You are a resume optimization expert.

Improve the following '{section_name}' section of a resume to make it more impactful, 
professional, and ATS-friendly.

CURRENT CONTENT:
{section_text}

INSTRUCTIONS:
- Use strong action verbs.
- Quantify achievements where possible.
- Remove fluff and filler words.
- Keep it concise and impactful.
- Return ONLY the improved section text, no preamble.
"""
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error improving section: {str(e)}"
