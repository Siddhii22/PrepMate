import streamlit as st
from dotenv import load_dotenv
from utils.chatbot import get_llm

from utils.pdf_reader import extract_pdf_text
from utils.text_splitter import split_text
from utils.vector_store import create_vector_store
from utils.retriever import retrieve_chunks

load_dotenv()

st.set_page_config(
    page_title="PrepMate",
    page_icon="🎯",
    layout="wide"
)

st.title("🎯 PrepMate")
st.write("Welcome to PrepMate!")

# Resume Upload
uploaded_resume = st.file_uploader(
    "Upload your Resume (PDF)",
    type=["pdf"]
)

# Job Description Upload
uploaded_jd = st.file_uploader(
    "Upload Job Description (PDF)",
    type=["pdf"]
)

# ===========================
# Resume Processing
# ===========================
if uploaded_resume is not None:

    st.success("✅ Resume uploaded successfully!")

    st.write(uploaded_resume.name)
    st.write(uploaded_resume.type)
    st.write(uploaded_resume.size)

    # Extract Resume Text
    text = extract_pdf_text(uploaded_resume)

    # Split Resume into Chunks
    resume_chunks = split_text(text)

    # Create Vector Store
    vector_store = create_vector_store(resume_chunks)

    st.success("✅ Resume Vector Store Created!")

    # User Query
    query = st.text_input("Ask something about your resume")

    if query:
        results = retrieve_chunks(vector_store, query)

        context = ""

        for doc in results:
            context += doc.page_content + "\n\n"

        llm = get_llm()

        response = llm.invoke(
            f"""
        Answer the user's question using ONLY the resume information below.

        Resume:
        {context}

        Question:
        {query}
        """
        )

        st.subheader("AI Answer")

        if isinstance(response.content, list):
            st.write(response.content[0]["text"])
        else:
            st.write(response.content)

        

# ===========================
# Job Description Processing
# ===========================
if uploaded_jd is not None:

    st.success("✅ Job Description uploaded successfully!")

    jd_text = extract_pdf_text(uploaded_jd)

    st.subheader("Job Description Text")
    st.write(jd_text)