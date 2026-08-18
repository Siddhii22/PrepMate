import json
import re

from utils.chatbot import get_llm


def match_resume_with_jd(resume_text, jd_text):
    """
    Analyze Resume vs JD.

    Returns:

    {
        "match_score": 0-100,
        "strengths": [],
        "missing_skills": [],
        "recommendations": [],
        "full_report": ""
    }
    """

    llm = get_llm()

    prompt = f"""
You are an experienced Technical Recruiter.

Compare the following Resume and Job Description.

Resume:
{resume_text}

Job Description:
{jd_text}

Return ONLY valid JSON.

Format:

{{
    "match_score":85,

    "strengths":[
        "...",
        "...",
        "..."
    ],

    "missing_skills":[
        "...",
        "...",
        "..."
    ],

    "recommendations":[
        "...",
        "...",
        "..."
    ],

    "full_report":"Write a detailed recruiter report in markdown."
}}

Rules:

- Match score must be between 0 and 100.
- Maximum 5 strengths.
- Maximum 5 missing skills.
- Maximum 5 recommendations.
- Return ONLY JSON.
- Do NOT use markdown.
- Do NOT wrap inside ```.

"""

    try:

        response = llm.invoke(prompt)

        content = response.content

        if isinstance(content, list):
            content = content[0]["text"]

        content = content.strip()

        # Remove markdown fences if Gemini accidentally adds them
        content = re.sub(r"^```(?:json)?", "", content).strip()
        content = re.sub(r"```$", "", content).strip()

        report = json.loads(content)

        report.setdefault("match_score", 0)
        report.setdefault("strengths", [])
        report.setdefault("missing_skills", [])
        report.setdefault("recommendations", [])
        report.setdefault("full_report", "")

        try:
            report["match_score"] = max(
                0,
                min(100, int(report["match_score"]))
            )
        except Exception:
            report["match_score"] = 0

        report["error"] = False

        return report

    except Exception as e:

        print(f"[jd_matcher] analysis failed: {e}")

        return {

            "match_score": 0,

            "strengths": [],

            "missing_skills": [],

            "recommendations": [],

            "full_report": "",

            "error": True

        }


def format_analysis_report(report):
    """
    Converts analysis JSON into Markdown.
    """

    md = f"""
# 📊 Resume Match

**{report.get("match_score",0)}%**

---

## ✅ Strengths
"""

    for item in report.get("strengths", []):

        md += f"- {item}\n"

    md += "\n---\n\n## ❌ Missing Skills\n"

    for item in report.get("missing_skills", []):

        md += f"- {item}\n"

    md += "\n---\n\n## 💡 Recommendations\n"

    for item in report.get("recommendations", []):

        md += f"- {item}\n"

    md += "\n---\n\n## 📄 Detailed Recruiter Report\n\n"

    md += report.get("full_report", "")

    return md