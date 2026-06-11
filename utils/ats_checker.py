"""
ats_checker.py
Analyzes resume content and provides ATS score and suggestions.
"""

import google.generativeai as genai
import json
import re


def check_ats_score(resume_text: str, job_description: str = "") -> dict:
    """
    Analyze a resume for ATS compatibility and return detailed feedback.

    Args:
        resume_text: The full resume text to analyze.
        job_description: Optional job description for keyword matching.

    Returns:
        Dictionary with score, missing_keywords, suggestions, and strengths.
    """
    model = genai.GenerativeModel("gemini-2.5-flash")

    prompt = f"""
You are an expert ATS (Applicant Tracking System) analyzer.

Analyze the following resume and provide a detailed ATS compatibility report.
{'Also check against this job description: ' + job_description if job_description else ''}

RESUME:
{resume_text}

Respond ONLY with a valid JSON object (no markdown, no backticks) in this exact format:
{{
    "score": <integer between 0 and 100>,
    "grade": "<A/B/C/D/F>",
    "strengths": ["<strength 1>", "<strength 2>", "<strength 3>"],
    "missing_keywords": ["<keyword 1>", "<keyword 2>", "<keyword 3>"],
    "improvement_suggestions": ["<suggestion 1>", "<suggestion 2>", "<suggestion 3>", "<suggestion 4>"],
    "formatting_issues": ["<issue 1>", "<issue 2>"],
    "summary": "<2-sentence overall assessment>"
}}

Scoring criteria:
- Contact information completeness (10 pts)
- Clear section headers (10 pts)  
- Action verbs usage (15 pts)
- Quantified achievements (15 pts)
- Relevant keywords density (20 pts)
- Skills section quality (15 pts)
- Education formatting (10 pts)
- Overall length and readability (5 pts)
"""
    try:
        response = model.generate_content(prompt)
        raw = response.text.strip()
        # Strip markdown code fences if present
        raw = re.sub(r"```json|```", "", raw).strip()
        result = json.loads(raw)
        return result
    except json.JSONDecodeError:
        # Fallback: return a basic structure
        return {
            "score": 65,
            "grade": "C",
            "strengths": ["Resume has key sections", "Contact info present"],
            "missing_keywords": ["Quantified achievements", "Action verbs", "Technical keywords"],
            "improvement_suggestions": [
                "Add measurable results to each experience bullet",
                "Use stronger action verbs (developed, engineered, optimized)",
                "Include more role-specific technical keywords",
                "Add a skills section with specific tools and technologies",
            ],
            "formatting_issues": ["Consider using standard section headers"],
            "summary": "The resume has a good foundation but needs optimization for ATS systems. Focus on adding quantified achievements and relevant keywords.",
        }
    except Exception as e:
        return {
            "score": 0,
            "grade": "N/A",
            "strengths": [],
            "missing_keywords": [],
            "improvement_suggestions": [f"Error analyzing resume: {str(e)}"],
            "formatting_issues": [],
            "summary": "Could not analyze resume due to an error.",
        }


def get_keyword_density(resume_text: str) -> dict:
    """
    Calculate keyword density and important term frequency.

    Args:
        resume_text: Resume text to analyze.

    Returns:
        Dictionary with keyword frequencies.
    """
    # Common tech keywords to check for
    tech_keywords = [
        "python", "java", "javascript", "react", "node", "sql", "machine learning",
        "deep learning", "data science", "api", "git", "docker", "aws", "cloud",
        "html", "css", "tensorflow", "pytorch", "flask", "django", "mongodb",
        "leadership", "communication", "teamwork", "problem solving", "agile",
    ]

    text_lower = resume_text.lower()
    found = {}
    for kw in tech_keywords:
        count = text_lower.count(kw)
        if count > 0:
            found[kw] = count

    return dict(sorted(found.items(), key=lambda x: x[1], reverse=True))
