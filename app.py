import streamlit as st
import pandas as pd
from dotenv import load_dotenv

from utils.chatbot import get_llm
from utils.pdf_reader import extract_pdf_text
from utils.text_splitter import split_text
from utils.vector_store import create_vector_store
from utils.retriever import retrieve_chunks
from utils.jd_matcher import match_resume_with_jd, format_analysis_report
from utils.interview_generator import generate_interview_questions
from utils.answer_evaluator import evaluate_answer, format_feedback_markdown
from utils.report_generator import generate_interview_pdf

# ==========================================================
# Page Config
# ==========================================================

load_dotenv()

MAX_FILE_SIZE_MB = 5
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024

st.set_page_config(
    page_title="PrepMate",
    layout="wide"
)

# ==========================================================
# Load CSS
# ==========================================================

def load_css():
    with open("assets/styles.css") as f:
        st.markdown(
            f"<style>{f.read()}</style>",
            unsafe_allow_html=True
        )

load_css()

# ==========================================================
# Hero Section
# ==========================================================

st.markdown(
    """
    <div class="hero-title">
        PrepMate
    </div>
    """,
    unsafe_allow_html=True
)

st.markdown(
    """
    <div class="hero-subtitle">
        Personalized AI Interview Preparation
    </div>
    """,
    unsafe_allow_html=True
)

# ==========================================================
# Session State
# ==========================================================

if "resume_text" not in st.session_state:
    st.session_state.resume_text = None

if "jd_text" not in st.session_state:
    st.session_state.jd_text = None

if "vector_store" not in st.session_state:
    st.session_state.vector_store = None

if "analysis" not in st.session_state:
    st.session_state.analysis = None

if "questions" not in st.session_state:
    st.session_state.questions = None

if "feedback" not in st.session_state:
    st.session_state.feedback = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "current_question_index" not in st.session_state:
    st.session_state.current_question_index = 0

if "current_feedback" not in st.session_state:
    st.session_state.current_feedback = None

if "interview_results" not in st.session_state:
    st.session_state.interview_results = {}

if "attempted_questions" not in st.session_state:
    st.session_state.attempted_questions = {}

if "evaluated_questions" not in st.session_state:
    st.session_state.evaluated_questions = set()

if "interview_difficulty" not in st.session_state:
    st.session_state.interview_difficulty = None

if "interview_company" not in st.session_state:
    st.session_state.interview_company = None

resume_text = st.session_state.resume_text
jd_text = st.session_state.jd_text
vector_store = st.session_state.vector_store

# ==========================================================
# Sidebar
# ==========================================================

with st.sidebar:

    st.markdown("## Session")
    st.markdown("---")

    st.markdown("**Resume**")
    st.markdown(
        "✅ Ready" if st.session_state.resume_text
        else "⬜ Not Uploaded"
    )

    st.markdown("**Job Description**")
    st.markdown(
        "✅ Ready" if st.session_state.jd_text
        else "⬜ Not Uploaded"
    )

    st.markdown("**Interview**")

    if not st.session_state.questions:
        st.markdown("⬜ Not Started")
    elif st.session_state.current_question_index < len(st.session_state.questions):
        st.markdown("🟡 In Progress")
    else:
        st.markdown("✅ Completed")

    st.markdown("💬 Chat History")

    st.metric(
        "Messages",
        len(st.session_state.chat_history) // 2
    )

    st.markdown("---")

    if st.button("🔄 Start New Session", use_container_width=True):

        st.cache_data.clear()
        st.cache_resource.clear()
        st.session_state.clear()
        st.rerun()

# ==========================================================
# Tabs
# ==========================================================

tab1, tab2, tab3 = st.tabs(
    [
        "Workspace",
        "Resume Assistant",
        "Mock Interview"
    ]
)

# ==========================================================
# TAB 1
# Documents
# ==========================================================

with tab1:

    st.markdown(
        '<div class="section-title">Upload Documents</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    # ------------------------------------------------------
    # Resume Upload
    # ------------------------------------------------------

    with col1:

        with st.container(border=True):

            st.subheader("Resume")

            st.write("")

            uploaded_resume = st.file_uploader(
                "Upload Resume (PDF)",
                type=["pdf"],
                key="resume"
            )

            if uploaded_resume is not None:

                if uploaded_resume.size > MAX_FILE_SIZE_BYTES:

                    st.error(f"Resume too large (Max {MAX_FILE_SIZE_MB} MB)")
                    st.stop()

                if uploaded_resume.name != st.session_state.get("resume_name"):

                    try:

                        with st.spinner("Analyzing Resume..."):

                            resume_text = extract_pdf_text(
                                uploaded_resume
                            )

                            chunks = split_text(
                                resume_text
                            )

                            vector_store = create_vector_store(
                                chunks
                            )

                            st.session_state.resume_text = resume_text
                            st.session_state.vector_store = vector_store
                            st.session_state.resume_name = uploaded_resume.name

                    except Exception as e:
                        print(f"[app] resume read failed: {e}")
                        st.error("Could not read this file. Please upload a valid PDF resume.")
                        st.stop()

                resume_text = st.session_state.resume_text
                vector_store = st.session_state.vector_store

                st.write("")
                st.write("**File Name:**", uploaded_resume.name)
                st.write(
                    "**Size:**",
                    round(uploaded_resume.size / 1024, 2),
                    "KB"
                )

    # ------------------------------------------------------
    # JD Upload
    # ------------------------------------------------------

    with col2:

        with st.container(border=True):

            st.subheader("Job Description")

            st.write("")

            uploaded_jd = st.file_uploader(
                "Upload JD (PDF)",
                type=["pdf"],
                key="jd"
            )

            if uploaded_jd is not None:

                if uploaded_jd.size > MAX_FILE_SIZE_BYTES:

                    st.error(f"JD too large (Max {MAX_FILE_SIZE_MB} MB)")
                    st.stop()

                if uploaded_jd.name != st.session_state.get("jd_name"):

                    try:

                        with st.spinner("Analyzing Job Description..."):
                            st.session_state.jd_text = extract_pdf_text(uploaded_jd)
                            st.session_state.jd_name = uploaded_jd.name

                    except Exception as e:
                        print(f"[app] JD read failed: {e}")
                        st.error("Could not read this file. Please upload a valid PDF job description.")
                        st.stop()

                jd_text = st.session_state.jd_text

                st.write("")
                st.info("Job Description ready.")

                with st.expander(
                    "View Job Description"
                ):
                    st.write(jd_text)

# ==========================================================
# TAB 2
# Resume Chat
# ==========================================================

with tab2:

    st.markdown(
        '<div class="section-title">AI Resume Assistant</div>',
        unsafe_allow_html=True
    )

    st.caption("Chat with your resume — ask anything about your experience, skills, or projects.")

    if vector_store is None:

        st.info("📄 Upload your resume first from the Documents tab.")

    else:

        query = st.chat_input(
            "Ask anything about your resume..."
        )

        if query:

            try:

                with st.spinner("Searching Resume..."):

                    docs = retrieve_chunks(
                        vector_store,
                        query
                    )

                    context = ""

                    for doc in docs:
                        context += doc.page_content + "\n\n"

                    llm = get_llm()

                    response = llm.invoke(
                        f"""
Answer the user's question using ONLY the resume below.

Resume:

{context}

Question:
{query}
"""
                    )

                answer = response.content

                if isinstance(answer, list):
                    answer = answer[0]["text"]

                st.session_state.chat_history.append(
                    ("You", query)
                )

                st.session_state.chat_history.append(
                    ("PrepMate", answer)
                )

            except Exception as e:
                print(f"[app] chat failed: {e}")
                st.error("AI service temporarily unavailable. Please try again later.")

        if st.button("🗑 Clear Chat", use_container_width=True):
            st.session_state.chat_history.clear()
            st.rerun()

        for sender, msg in st.session_state.chat_history:

            if sender == "You":
                with st.chat_message("user"):
                    st.markdown(msg)

            else:
                with st.chat_message("assistant"):
                    st.markdown(msg)

# ==========================================================
# TAB 3
# Resume Analysis + Interview Practice
# ==========================================================

with tab3:

    st.markdown(
        '<div class="section-title">Mock Interview</div>',
        unsafe_allow_html=True
    )

    st.caption("Analyze your resume, then practice a personalized AI interview.")

    if resume_text is None or jd_text is None:

        st.warning(
            "Upload both Resume and Job Description first."
        )

    else:

        col1, col2 = st.columns(2)

        # ------------------------------------------------------
        # Resume Analysis
        # ------------------------------------------------------

        with col1:

            st.subheader("Resume Analysis")

            if st.button(
                "Analyze Resume",
                use_container_width=True,
                disabled=(resume_text is None or jd_text is None)
            ):

                try:

                    with st.spinner("Analyzing Resume vs JD..."):

                        st.session_state.analysis = match_resume_with_jd(
                            resume_text,
                            jd_text
                        )

                except Exception as e:
                    print(f"[app] resume analysis failed: {e}")
                    st.error("AI service temporarily unavailable. Please try again later.")

            if st.session_state.analysis:

                analysis = st.session_state.analysis

                match_pct = analysis.get("match_score", 0)

                analysis_failed = analysis.get("error", False)

                if analysis_failed:

                    st.error("Unable to calculate match. Please try analyzing again.")

                else:

                    st.success("Resume analysis completed.")

                    if match_pct >= 85:
                        match_label = "Excellent Match"
                    elif match_pct >= 70:
                        match_label = "Strong Alignment"
                    elif match_pct >= 50:
                        match_label = "Moderate Fit"
                    else:
                        match_label = "Needs Improvement"

                    st.metric("Resume Match", f"{match_pct}%", delta=match_label, delta_color="off")
                    st.progress(min(max(match_pct, 0), 100) / 100)

                    strengths_col, gaps_col = st.columns(2)

                    with strengths_col:

                        with st.container(border=True):

                            st.markdown("**✅ Strengths**")

                            for item in analysis.get("strengths", []):
                                st.markdown(f"- {item}")

                    with gaps_col:

                        with st.container(border=True):

                            st.markdown("**⚠️ Missing Skills**")

                            missing = analysis.get("missing_skills", [])

                            if missing:
                                for item in missing:
                                    st.markdown(f"- {item}")
                            else:
                                st.markdown("_No major gaps found._")

                    with st.container(border=True):

                        st.markdown("**💡 Recommendations**")

                        for item in analysis.get("recommendations", []):
                            st.markdown(f"- {item}")

                    with st.expander(
                        "View Detailed Report"
                    ):
                        st.markdown(analysis.get("full_report", ""))

                    st.download_button(
                        "⬇️ Download Analysis",
                        data=format_analysis_report(analysis),
                        file_name="resume_analysis.txt",
                        use_container_width=True
                    )

        # ------------------------------------------------------
        # Interview Practice (quiz-style flow)
        # ------------------------------------------------------

        with col2:

            st.subheader(
                "🎤 Mock Interview"
            )

            difficulty = st.selectbox(
                "Difficulty",
                [
                    "Easy",
                    "Medium",
                    "Hard"
                ]
            )
            num_questions = st.selectbox(
            "Interview Length",
            [
                "Quick (5)",
                "Standard (10)",
                "Comprehensive (15)"
            ],
            index=1
        )
            question_count = {
                "Quick (5)": 5,
                "Standard (10)": 10,
                "Comprehensive (15)": 15
            }[num_questions]

            company = st.selectbox(
                "Interview Style",
                [
                    "General",
                    "Google",
                    "Amazon",
                    "Microsoft",
                    "Adobe",
                    "Goldman Sachs",
                    "Atlassian"
                ]
            )

            if st.button(
                "Start Interview",
                use_container_width=True,
                disabled=(resume_text is None or jd_text is None)
            ):

                try:

                    with st.spinner("Generating Interview Questions..."):

                        st.session_state.questions = generate_interview_questions(
                            resume_text,
                            jd_text,
                            difficulty,
                            company,
                            question_count
                        )

                        st.session_state.current_question_index = 0
                        st.session_state.current_feedback = None
                        st.session_state.interview_results = {}
                        st.session_state.attempted_questions = {}
                        st.session_state.evaluated_questions = set()
                        st.session_state.interview_difficulty = difficulty
                        st.session_state.interview_company = company

                    st.toast("Your interview is ready! 🎯")

                except Exception as e:
                    print(f"[app] interview generation failed: {e}")
                    st.error("AI service temporarily unavailable. Please try again later.")

            if st.session_state.questions:

                questions = st.session_state.questions
                index = st.session_state.current_question_index

                if index < len(questions):

                    q = questions[index]

                    st.markdown("---")

                    st.progress((index + 1) / len(questions))
                    st.caption(f"Question {index+1} of {len(questions)}")

                    st.markdown(
                        f"""
<div class="question-card">
<b>{q['category']}</b>
<p>{q['question']}</p>
</div>
""",
                        unsafe_allow_html=True
                    )

                    answer = st.text_area(
                        "Your Answer",
                        key=f"answer_{index}",
                        height=180
                    )
                    # Save answer automatically
                    if answer.strip():
                        st.session_state.attempted_questions[index] = {
                            "category": q["category"],
                            "question": q["question"],
                             "answer": answer
                        }


                    eval_col, next_col = st.columns(2)

                    with eval_col:

                        if st.button(
                            "Evaluate Answer",
                            use_container_width=True
                        ):

                            if answer.strip():

                                try:

                                    with st.spinner("Evaluating Answer..."):

                                        feedback = evaluate_answer(
                                            q["question"],
                                            answer
                                        )

                                        st.session_state.current_feedback = feedback

                                        st.session_state.interview_results[index] = {
                                            "category": q["category"],
                                            "score": feedback.get("score", 0),
                                            "question": q["question"],
                                            "answer": answer,
                                            "feedback": feedback
                                        }
                                        st.session_state.evaluated_questions.add(index)

                                except Exception as e:
                                    print(f"[app] answer evaluation failed: {e}")
                                    st.error("AI service temporarily unavailable. Please try again later.")

                            else:

                                st.warning("Please write an answer first.")

                    if st.session_state.current_feedback:

                        st.markdown(
                            format_feedback_markdown(st.session_state.current_feedback)
                        )
                    if st.session_state.attempted_questions:

                        with st.expander("📝 Review Previous Answers"):

                            for i in sorted(st.session_state.attempted_questions.keys()):

                                if i == index:
                                    continue

                                item = st.session_state.attempted_questions[i]

                                st.markdown(f"### Question {i+1}")

                                st.write(item["question"])

                                st.markdown("**Your Answer**")

                                st.write(item["answer"])

                                if i in st.session_state.interview_results:

                                    st.markdown("**Score**")

                                    st.write(
                                         f"{st.session_state.interview_results[i]['score']}/10"
                                         )

                                    st.markdown("**Feedback**")

                                    st.markdown(
                                         format_feedback_markdown(
                                             st.session_state.interview_results[i]["feedback"]
                                        )
                                    )                   

                                st.markdown("---")

                    with next_col:

                        if st.button(
                            "Next Question →",
                            use_container_width=True
                        ):

                            st.session_state.current_feedback = None

                            st.session_state.current_question_index += 1

                            st.rerun()

                else:

                    st.success("Interview Completed")

                    results = st.session_state.interview_results
                    attempted = len(st.session_state.attempted_questions)
                    total = len(questions)

                    evaluated = len(results)

                    avg_score = (
                        sum(r["score"] for r in results.values()) / evaluated
                        if evaluated > 0 else None
                    )

                    st.markdown("### Interview Summary")

                    summary_col1, summary_col2, summary_col3, summary_col4 = st.columns(4)

                    with summary_col1:
                        st.metric("Questions Attempted", f"{attempted}/{total}")

                    with summary_col2:
                        st.metric(
                            "Average Score",
                            f"{avg_score:.1f}/10" if avg_score is not None else "—"
                        )

                    with summary_col3:
                        if avg_score is None:
                            rating = "—"
                        elif avg_score >= 8:
                            rating = "🌟 Excellent"
                        elif avg_score >= 6:
                            rating = "👍 Good"
                        else:
                            rating = "📌 Needs Improvement"
                        st.metric("Overall Rating", rating)

                    with summary_col4:

                        st.metric(
                            "Evaluated",
                            f"{len(st.session_state.evaluated_questions)}/{attempted}"
                        )

                    st.markdown(
                        f"**Difficulty:** {st.session_state.interview_difficulty or '—'}  \n"
                        f"**Interview Style:** {st.session_state.interview_company or '—'}"
                    )

                    if evaluated > 0:

                        category_scores = {}

                        for r in results.values():
                            category_scores.setdefault(r["category"], []).append(r["score"])

                        category_avg = {
                            cat: sum(scores) / len(scores)
                            for cat, scores in category_scores.items()
                        }

                        strongest = max(category_avg, key=category_avg.get)
                        weakest = min(category_avg, key=category_avg.get)

                        strong_col, weak_col = st.columns(2)

                        with strong_col:
                            st.markdown(f"**💪 Strongest Area:** {strongest}")

                        with weak_col:
                            st.markdown(f"**📌 Needs Improvement:** {weakest}")

                        if len(category_avg) > 1:

                            st.markdown("**Performance by Category**")

                            chart_df = pd.DataFrame(
                                {"Average Score": category_avg}
                            )

                            st.bar_chart(chart_df, height=240)

                    else:

                        st.caption("Evaluate at least one answer to see your strongest and weakest areas.")

                    st.markdown(
                        """
Review your answers, identify weak areas, and try another difficulty
level or interview style to strengthen your preparation.
"""
                    )
                    if len(results) > 0:

                        try:

                            pdf_bytes = generate_interview_pdf(
                                questions=questions,
                                interview_results=results,
                                difficulty=st.session_state.interview_difficulty,
                                company=st.session_state.interview_company,
                                resume_analysis=st.session_state.analysis
                            )

                            st.download_button(
                                "📄 Download Interview Report (PDF)",
                                data=pdf_bytes,
                                file_name="prepmate_interview_report.pdf",
                                mime="application/pdf",
                                use_container_width=True
                            )

                        except Exception as e:

                            print(f"[app] PDF report generation failed: {e}")

                            st.caption("Report download is temporarily unavailable.")

                    else:

                        st.info(
                            "Complete at least one answer evaluation to generate your interview report."
                        )

           

                if st.button("Practice Again"):

                        st.session_state.current_question_index = 0

                        st.session_state.current_feedback = None

                        st.session_state.interview_results = {}
                        st.session_state.questions = None
                        st.session_state.attempted_questions = {}
                        st.session_state.evaluated_questions = set()

                        st.rerun()

# ==========================================================
# Footer
# ==========================================================

st.markdown("---")

st.markdown(
    """
<div class="footer">
    Built with<br>
    Python • Streamlit • LangChain • Gemini • FAISS
</div>
""",
    unsafe_allow_html=True
)