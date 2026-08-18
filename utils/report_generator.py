import io
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
)


def _safe(text):
    """Escape text so stray <, >, & from AI output can't break Paragraph XML parsing."""
    if text is None:
        return ""
    return escape(str(text))


def _build_styles():
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="PMTitle",
        parent=styles["Title"],
        fontSize=22,
        textColor=colors.HexColor("#4C3AA8"),
        spaceAfter=4,
    ))

    styles.add(ParagraphStyle(
        name="PMMeta",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.HexColor("#666666"),
        spaceAfter=14,
    ))

    styles.add(ParagraphStyle(
        name="PMSectionHeading",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.HexColor("#2D2D2D"),
        spaceBefore=18,
        spaceAfter=8,
    ))

    styles.add(ParagraphStyle(
        name="PMQuestion",
        parent=styles["Heading3"],
        fontSize=11,
        textColor=colors.HexColor("#4C3AA8"),
        spaceBefore=4,
        spaceAfter=4,
    ))

    styles.add(ParagraphStyle(
        name="PMBody",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
        spaceAfter=6,
    ))

    styles.add(ParagraphStyle(
        name="PMLabel",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.HexColor("#666666"),
        spaceAfter=2,
    ))

    return styles


def _rating_label(avg_score):
    if avg_score is None:
        return "N/A"
    if avg_score >= 8:
        return "Excellent"
    if avg_score >= 6:
        return "Good"
    return "Needs Improvement"


def generate_interview_pdf(
    questions,
    interview_results,
    difficulty,
    company,
    resume_analysis=None,
):
    """
    Builds a PDF report of a completed mock interview.

    questions: list of {"category", "question"}
    interview_results: dict {index: {"category", "score", "question",
                                      "answer", "feedback"}}
    difficulty: str
    company: str
    resume_analysis: optional dict from jd_matcher (match_score, strengths,
                      missing_skills, recommendations)

    Returns: bytes (PDF file content)
    """

    styles = _build_styles()
    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
        leftMargin=0.7 * inch,
        rightMargin=0.7 * inch,
    )

    story = []

    # ------------------------------------------------------------
    # Header
    # ------------------------------------------------------------

    story.append(Paragraph("PrepMate — Mock Interview Report", styles["PMTitle"]))
    story.append(Paragraph(
        f"Generated on {datetime.now().strftime('%d %B %Y, %I:%M %p')}",
        styles["PMMeta"]
    ))
    story.append(HRFlowable(width="100%", color=colors.HexColor("#E0E0E0")))
    story.append(Spacer(1, 12))

    # ------------------------------------------------------------
    # Summary
    # ------------------------------------------------------------

    total = len(questions)
    attempted = len(interview_results)

    avg_score = (
        sum(r["score"] for r in interview_results.values()) / attempted
        if attempted > 0 else None
    )

    summary_data = [
        ["Questions Answered", f"{attempted}/{total}"],
        ["Average Score", f"{avg_score:.1f}/10" if avg_score is not None else "N/A"],
        ["Overall Rating", _rating_label(avg_score)],
        ["Difficulty", difficulty or "-"],
        ["Interview Style", company or "-"],
    ]

    summary_table = Table(summary_data, colWidths=[2.2 * inch, 3.5 * inch])
    summary_table.setStyle(TableStyle([
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#666666")),
        ("FONTNAME", (1, 0), (1, -1), "Helvetica-Bold"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("LINEBELOW", (0, 0), (-1, -2), 0.5, colors.HexColor("#EEEEEE")),
    ]))

    story.append(summary_table)
    story.append(Spacer(1, 10))

    # ------------------------------------------------------------
    # Resume Analysis (optional)
    # ------------------------------------------------------------

    if resume_analysis and not resume_analysis.get("error"):

        story.append(Paragraph("Resume Analysis", styles["PMSectionHeading"]))
        story.append(Paragraph(
            f"Resume Match: <b>{resume_analysis.get('match_score', 0)}%</b>",
            styles["PMBody"]
        ))

        strengths = resume_analysis.get("strengths", [])
        if strengths:
            story.append(Paragraph("Strengths:", styles["PMLabel"]))
            for item in strengths:
                story.append(Paragraph(f"• {_safe(item)}", styles["PMBody"]))

        missing = resume_analysis.get("missing_skills", [])
        if missing:
            story.append(Paragraph("Missing Skills:", styles["PMLabel"]))
            for item in missing:
                story.append(Paragraph(f"• {_safe(item)}", styles["PMBody"]))

        story.append(Spacer(1, 6))

    # ------------------------------------------------------------
    # Per-question breakdown
    # ------------------------------------------------------------

    story.append(Paragraph("Question-by-Question Breakdown", styles["PMSectionHeading"]))

    if attempted == 0:
        story.append(Paragraph(
            "No answers were evaluated during this session.",
            styles["PMBody"]
        ))

    for index in sorted(interview_results.keys()):

        result = interview_results[index]
        feedback = result.get("feedback", {}) or {}

        story.append(HRFlowable(width="100%", color=colors.HexColor("#EEEEEE")))
        story.append(Spacer(1, 6))

        story.append(Paragraph(
            f"Q{index + 1}. [{_safe(result.get('category', 'General'))}] "
            f"Score: {result.get('score', 0)}/10",
            styles["PMQuestion"]
        ))

        story.append(Paragraph(
            _safe(result.get("question", "")),
            styles["PMBody"]
        ))

        story.append(Paragraph("Your Answer:", styles["PMLabel"]))
        story.append(Paragraph(
            _safe(result.get("answer", "")) or "(no answer recorded)",
            styles["PMBody"]
        ))

        strengths = feedback.get("strengths", [])
        if strengths:
            story.append(Paragraph("Strengths:", styles["PMLabel"]))
            for item in strengths:
                story.append(Paragraph(f"• {_safe(item)}", styles["PMBody"]))

        improvements = feedback.get("improvements", [])
        if improvements:
            story.append(Paragraph("Areas to Improve:", styles["PMLabel"]))
            for item in improvements:
                story.append(Paragraph(f"• {_safe(item)}", styles["PMBody"]))

        ideal_answer = feedback.get("ideal_answer", "")
        if ideal_answer:
            story.append(Paragraph("Ideal Answer:", styles["PMLabel"]))
            story.append(Paragraph(_safe(ideal_answer), styles["PMBody"]))

        story.append(Spacer(1, 8))

    story.append(Spacer(1, 16))
    story.append(HRFlowable(width="100%", color=colors.HexColor("#E0E0E0")))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Generated by PrepMate — AI-powered Resume Analysis & Interview Preparation",
        styles["PMMeta"]
    ))

    doc.build(story)

    buffer.seek(0)
    return buffer.getvalue()