import json
import re

from utils.chatbot import get_llm


def evaluate_answer(question, answer):
    """
    Evaluates an interview answer with encouraging, constructive feedback.

    Returns a dict:
    {
        "strengths": [str, ...],
        "improvements": [str, ...],
        "ideal_answer": str,
        "score": int (0-10)
    }
    """

    llm = get_llm()

    prompt = f"""
Act as an encouraging, supportive FAANG interviewer giving feedback to a
candidate after a mock interview. Be honest but kind — the goal is to help
them improve, not to discourage them.

Interview Question:
{question}

Candidate's Answer:
{answer}

Respond with ONLY a valid JSON object, no markdown, no code fences, no extra
text before or after. Use exactly these keys:

- "strengths": a list of 2-3 short strings, genuine strengths in the answer
  (structure, clarity, relevant knowledge, examples used, etc.)
- "improvements": a list of 2-3 short strings, specific and actionable
  improvements. Be constructive, not harsh.
- "ideal_answer": a short model answer (4-6 sentences) showing what a
  strong response would look like.
- "score": an integer from 0 to 10. Score fairly — only give a very low
  score (below 4) if the answer is completely irrelevant or blank. A
  reasonable, on-topic attempt should generally score 6 or above, even if
  it has gaps. Base the score on effort, relevance, and structure — not
  just perfection.
"""

    try:
        response = llm.invoke(prompt)

        content = response.content

        if isinstance(content, list):
            content = content[0]["text"]

        content = content.strip()

        # Strip markdown code fences if the model added them anyway
        content = re.sub(r"^```(?:json)?", "", content).strip()
        content = re.sub(r"```$", "", content).strip()

        feedback = json.loads(content)

        if not isinstance(feedback, dict):
            raise ValueError("Unexpected response format from AI.")

        feedback.setdefault("strengths", [])
        feedback.setdefault("improvements", [])
        feedback.setdefault("ideal_answer", "")
        feedback.setdefault("score", 0)

        return feedback

    except Exception as e:
        print(f"[answer_evaluator] evaluation failed: {e}")
        return {
            "strengths": [],
            "improvements": [],
            "ideal_answer": "",
            "score": 0,
            "error": True
        }


def format_feedback_markdown(feedback):
    """
    Formats the structured feedback dict into Markdown for display.
    """

    if feedback.get("error"):
        return "⚠️ AI service temporarily unavailable. Please try again later."

    md = "### ✅ Strengths\n"
    for item in feedback.get("strengths", []):
        md += f"- {item}\n"

    md += "\n### 🔧 Areas to Improve\n"
    for item in feedback.get("improvements", []):
        md += f"- {item}\n"

    md += f"\n### 💡 Ideal Answer\n{feedback.get('ideal_answer', '')}\n"

    md += f"\n### 📊 Score: {feedback.get('score', 0)}/10"

    return md