"""
portfolio_generator.py
Generates AI-powered portfolio content using Google Gemini.
"""

import google.generativeai as genai


def generate_portfolio_content(student_data: dict) -> dict:
    """
    Generate a complete portfolio summary using Gemini.

    Args:
        student_data: Dictionary of student information.

    Returns:
        Dictionary with portfolio sections as keys.
    """
    model = genai.GenerativeModel("gemini-2.5-flash")

    sections = {}

    # --- Personal Introduction ---
    intro_prompt = f"""
Write a compelling personal introduction (2-3 sentences) for a portfolio website.

Person: {student_data.get('name', '')}
Career Objective: {student_data.get('objective', '')}
Top Skills: {student_data.get('skills', '')}

Keep it professional, confident, and in first person. No fluff.
"""
    try:
        sections["introduction"] = model.generate_content(intro_prompt).text
    except Exception as e:
        sections["introduction"] = f"Error: {e}"

    # --- About Me ---
    about_prompt = f"""
Write a professional 'About Me' section (3-4 sentences) for a portfolio.

Name: {student_data.get('name', '')}
Education: {student_data.get('education', '')}
Skills: {student_data.get('skills', '')}
Achievements: {student_data.get('achievements', '')}
Languages: {student_data.get('languages', '')}

Write in first person. Make it warm, authentic, and professional.
"""
    try:
        sections["about_me"] = model.generate_content(about_prompt).text
    except Exception as e:
        sections["about_me"] = f"Error: {e}"

    # --- Skills Summary ---
    skills_prompt = f"""
Create a compelling skills summary for a portfolio based on:
Skills: {student_data.get('skills', '')}
Projects: {student_data.get('projects', '')}

Group skills into 2-3 categories (e.g., Technical Skills, Soft Skills, Tools).
Format as a clean bullet list with category headers.
"""
    try:
        sections["skills_summary"] = model.generate_content(skills_prompt).text
    except Exception as e:
        sections["skills_summary"] = f"Error: {e}"

    # --- Project Showcase ---
    project_prompt = f"""
Transform the following project list into professional portfolio project descriptions.

Projects: {student_data.get('projects', '')}

For each project:
- Write a 2-sentence description highlighting the problem solved and tech used.
- Add a "Key Highlights" bullet with 2 points.
- Keep it concise and impactful.
"""
    try:
        sections["project_showcase"] = model.generate_content(project_prompt).text
    except Exception as e:
        sections["project_showcase"] = f"Error: {e}"

    # --- Career Goals ---
    goals_prompt = f"""
Write a professional 'Career Goals' paragraph (3-4 sentences) for a portfolio.

Current Status: {student_data.get('objective', '')}
Skills: {student_data.get('skills', '')}
Experience: {student_data.get('experience', 'Student / Fresher')}

Make it forward-looking, ambitious but realistic. First person.
"""
    try:
        sections["career_goals"] = model.generate_content(goals_prompt).text
    except Exception as e:
        sections["career_goals"] = f"Error: {e}"

    return sections
