import json
import re
from utils.chatbot import get_llm


def generate_interview_questions(
    resume_text,
    jd_text,
    difficulty="Medium",
    company="General",
    num_questions=10
):
    """
    Generates interview questions.
    Returns a Python list.
    """

    llm = get_llm()

    if company != "General":

        style = f"""
Generate interview questions in the style commonly asked in
{company} Software Engineering interviews.
"""

    else:

        style = f"""
Generate {difficulty.lower()} level interview questions.
"""

    prompt = f"""
You are a Senior Software Engineer conducting a real interview.

Resume:

{resume_text}

Job Description:

{jd_text}

{style}

f"Generate EXACTLY {num_questions} interview questions."

Distribution:

- 5 Technical
- 3 Project
- 2 Behavioral

Return ONLY valid JSON.

Example:

[
  {{
    "category":"Technical",
    "question":"Explain Random Forest."
  }},
  {{
    "category":"Project",
    "question":"Why did you choose Random Forest?"
  }}
]

Rules:

- Return ONLY JSON.
- No markdown.
- No explanations.
- No ```.

"""

    try:

        response = llm.invoke(prompt)

        content = response.content

        if isinstance(content, list):
            content = content[0]["text"]

        content = content.strip()

        content = re.sub(r"^```(?:json)?", "", content).strip()
        content = re.sub(r"```$", "", content).strip()

        return json.loads(content)

    except Exception as e:

        print(e)

        return [

            {
                "category":"Technical",
                "question":"Unable to generate interview questions right now."
            }

        ]