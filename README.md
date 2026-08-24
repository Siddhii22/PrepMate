# PrepMate

### AI Resume Analysis & Mock Interview Platform

PrepMate is an AI-powered interview preparation platform that analyzes a candidate's **resume and target job description (JD)** to identify relevant skills, highlight skill gaps, and generate personalized mock interviews.

Instead of asking generic interview questions, PrepMate uses **RAG (Retrieval-Augmented Generation)** with **LangChain, Gemini, and FAISS** to generate interview content grounded in the candidate's actual resume and target role.

**🌐 Live Demo:** https://prepmate-3j0n.onrender.com/

> **Note:** Hosted on Render's free tier, so the first request may take 20–30 seconds to load.

---

## Why PrepMate?

Most interview preparation platforms generate generic questions. PrepMate uses both the **candidate's resume** and the **target job description** to make interview practice more relevant to the target role.

---

## Key Features

### Resume & JD Analysis
- Matches resumes against target job descriptions.
- Identifies relevant skills and potential skill gaps.

### Resume-Grounded RAG
- Extracts content from PDF resumes.
- Performs chunking, embeddings, and semantic retrieval using FAISS.
- Generates context-aware responses grounded in the candidate's resume.

### Personalized Mock Interviews
- Generates technical, project-based, and behavioral questions.
- Supports adjustable interview difficulty and interview length.

### Answer Evaluation & Reports
- Scores candidate responses.
- Highlights strengths and improvement areas.
- Generates downloadable PDF interview reports.

---

## System Architecture

```text
          Resume + Job Description
                     │
                     ▼
                PDF Parsing
                     │
                     ▼
                Text Chunking
                     │
                     ▼
                 Embeddings
                     │
                     ▼
               FAISS Retrieval
                     │
                     ▼
             Resume / JD Context
                     │
                     ▼
             Gemini + LangChain
                     │
                     ▼
          Personalized Interview
                     │
                     ▼
              Answer Evaluation
                     │
                     ▼
             Performance Report
```

---

## Tech Stack

| Category            | Technologies                        |
| -------------------- | ------------------------------------ |
| Language            | Python                              |
| UI                  | Streamlit                           |
| LLM                 | Google Gemini                       |
| Framework           | LangChain                           |
| Vector Store        | FAISS                               |
| AI Concepts         | RAG, Embeddings, Semantic Retrieval |
| Document Processing | PDF Parsing                         |
| Reports             | PDF Generation                      |

---

## Security

API credentials are managed using environment variables and are excluded from the repository via `.gitignore`.

---

## Author

**Siddhi Gupta**

- GitHub: [https://github.com/Siddhii22](https://github.com/Siddhii22)
- LinkedIn: [https://www.linkedin.com/in/siddhi-gupta-686165329](https://www.linkedin.com/in/siddhi-gupta-686165329)
