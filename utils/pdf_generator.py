"""
pdf_generator.py
Handles PDF generation for resumes and cover letters using ReportLab.
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
import io


# ── Colour palettes per template ────────────────────────────────────────────
TEMPLATE_THEMES = {
    "Modern": {
        "accent":      colors.HexColor("#6C63FF"),
        "header_bg":   colors.HexColor("#6C63FF"),
        "header_text": colors.white,
        "subhead":     colors.HexColor("#6C63FF"),
        "body_text":   colors.HexColor("#2D2D2D"),
        "rule":        colors.HexColor("#6C63FF"),
    },
    "Professional": {
        "accent":      colors.HexColor("#1A365D"),
        "header_bg":   colors.HexColor("#1A365D"),
        "header_text": colors.white,
        "subhead":     colors.HexColor("#1A365D"),
        "body_text":   colors.HexColor("#1A1A1A"),
        "rule":        colors.HexColor("#1A365D"),
    },
    "Minimal": {
        "accent":      colors.HexColor("#333333"),
        "header_bg":   colors.HexColor("#F5F5F5"),
        "header_text": colors.HexColor("#333333"),
        "subhead":     colors.HexColor("#555555"),
        "body_text":   colors.HexColor("#444444"),
        "rule":        colors.HexColor("#CCCCCC"),
    },
}


def _build_styles(theme: dict) -> dict:
    """Build a style map from a theme dictionary."""
    base = getSampleStyleSheet()

    styles = {
        "name": ParagraphStyle(
            "Name",
            parent=base["Heading1"],
            fontSize=22,
            textColor=theme["header_text"],
            alignment=TA_CENTER,
            spaceAfter=2,
            fontName="Helvetica-Bold",
        ),
        "contact": ParagraphStyle(
            "Contact",
            parent=base["Normal"],
            fontSize=9,
            textColor=theme["header_text"],
            alignment=TA_CENTER,
            spaceAfter=4,
        ),
        "section": ParagraphStyle(
            "Section",
            parent=base["Heading2"],
            fontSize=11,
            textColor=theme["subhead"],
            spaceBefore=10,
            spaceAfter=3,
            fontName="Helvetica-Bold",
            borderPad=2,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["Normal"],
            fontSize=9.5,
            textColor=theme["body_text"],
            leading=14,
            alignment=TA_JUSTIFY,
            spaceAfter=3,
        ),
        "bullet": ParagraphStyle(
            "Bullet",
            parent=base["Normal"],
            fontSize=9.5,
            textColor=theme["body_text"],
            leading=14,
            leftIndent=12,
            bulletIndent=4,
            spaceAfter=2,
        ),
    }
    return styles


def generate_pdf(content: str, title: str = "Resume", template: str = "Modern") -> bytes:
    """
    Convert plain-text resume/cover letter content into a styled PDF.

    Args:
        content: Plain text content to render.
        title:   Document title shown in PDF metadata.
        template: One of 'Modern', 'Professional', 'Minimal'.

    Returns:
        PDF file as bytes.
    """
    theme = TEMPLATE_THEMES.get(template, TEMPLATE_THEMES["Modern"])
    styles = _build_styles(theme)

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.5 * inch,
        bottomMargin=0.65 * inch,
        title=title,
    )

    story = []
    lines = content.split("\n")
    first_name_done = False
    in_header_block = True  # treat the first non-blank lines as header contact

    for i, line in enumerate(lines):
        stripped = line.strip()

        # ── Header block: name + contact info ───────────────────────────────
        if not first_name_done and stripped:
            # First substantial line → name
            story.append(_colored_name_paragraph(stripped, theme, styles))
            first_name_done = True
            continue

        if in_header_block and stripped and not _is_section_header(stripped):
            story.append(Paragraph(stripped, styles["contact"]))
            continue

        # ── Section headers (===, ---, ALL CAPS, or keyword patterns) ────────
        if _is_section_header(stripped):
            in_header_block = False
            if stripped.startswith("===") or stripped.startswith("---"):
                story.append(HRFlowable(width="100%", thickness=1.2, color=theme["rule"], spaceAfter=4))
                continue
            story.append(Spacer(1, 4))
            story.append(Paragraph(stripped.replace(":", "").upper(), styles["section"]))
            story.append(HRFlowable(width="100%", thickness=0.5, color=theme["rule"], spaceAfter=2))
            continue

        # ── Blank line ────────────────────────────────────────────────────────
        if not stripped:
            in_header_block = False
            story.append(Spacer(1, 4))
            continue

        # ── Bullet lines ──────────────────────────────────────────────────────
        if stripped.startswith(("•", "-", "*", "·")):
            in_header_block = False
            text = stripped.lstrip("•-*· ").strip()
            story.append(Paragraph(f"• {text}", styles["bullet"]))
            continue

        # ── Regular body line ─────────────────────────────────────────────────
        in_header_block = False
        story.append(Paragraph(stripped, styles["body"]))

    doc.build(story)
    buffer.seek(0)
    return buffer.read()


def _colored_name_paragraph(name: str, theme: dict, styles: dict):
    """Return a Paragraph styled as the candidate name."""
    from reportlab.platypus import Table, TableStyle

    # Wrap name in a coloured band
    name_para = Paragraph(name, styles["name"])
    table = Table([[name_para]], colWidths=["100%"])
    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), theme["header_bg"]),
            ("TOPPADDING", (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ])
    )
    return table


def _is_section_header(line: str) -> bool:
    """Heuristic to detect resume section header lines."""
    if not line:
        return False
    if line.startswith(("===", "---")):
        return True
    section_keywords = [
        "EDUCATION", "EXPERIENCE", "SKILLS", "PROJECTS", "CERTIFICATIONS",
        "ACHIEVEMENTS", "OBJECTIVE", "SUMMARY", "LANGUAGES", "CONTACT",
        "WORK EXPERIENCE", "CAREER OBJECTIVE", "TECHNICAL SKILLS",
        "PROFESSIONAL EXPERIENCE", "AWARDS", "PUBLICATIONS", "REFERENCES",
        "INTERNSHIP", "TRAINING", "VOLUNTEER",
    ]
    upper = line.upper().rstrip(":").strip()
    return upper in section_keywords or (line.isupper() and len(line) > 3 and len(line) < 40)
