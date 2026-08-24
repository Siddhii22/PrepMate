# PrepMate

### AI Resume Analysis & Mock Interview Platform

PrepMate is an AI-powered interview preparation platform that analyzes a candidate's **resume and target job description (JD)** to identify skill gaps and generate personalized interview practice.

It uses **RAG, LangChain, Gemini, and FAISS** to generate interview content grounded in the candidate's resume and job requirements.

## Live Demo

[Open PrepMate](https://prepmate-3j0n.onrender.com/)

## Features

### Resume & JD Analysis
- Compares a resume with a target job description.
- Identifies relevant skills and potential skill gaps.

### Resume-Grounded RAG
- Extracts content from PDF resumes.
- Splits resume content into smaller chunks.
- Generates embeddings and retrieves relevant information using FAISS.
- Uses retrieved context to provide resume-grounded responses.

### Personalized Mock Interviews
- Generates **technical, project-based, and behavioral** questions.
- Uses resume and JD context to make questions relevant to the candidate.
- Supports configurable interview difficulty and length.

### Answer Evaluation
- Evaluates candidate answers against expected responses.
- Provides scores, strengths, improvement areas, and ideal answers.

### Performance Reports
- Summarizes interview performance.
- Generates downloadable PDF reports.

## How It Works

```text
Resume + Job Description
          |
          v
      PDF Parsing
          |
          v
      Text Chunking
          |
          v
       Embeddings
          |
          v
     FAISS Retrieval
          |
          v
   Resume / JD Context
          |
          v
    Gemini + LangChain
          |
          v
 Personalized Interview
          |
          v
    Answer Evaluation
          |
          v
   Performance Report


## Tech Stack

- **Python**
- **Streamlit**
- **LangChain**
- **Google Gemini**
- **FAISS**
- **RAG**
- **Embeddings**
- **PDF Parsing**

## Project Structure

```text
PrepMate/
│
├── assets/
│   └── styles.css
│
├── utils/
│   ├── answer_evaluator.py
│   ├── chatbot.py
│   ├── interview_generator.py
│   ├── jd_matcher.py
│   ├── pdf_reader.py
│   ├── report_generator.py
│   ├── retriever.py
│   ├── text_splitter.py
│   └── vector_store.py
│
├── app.py
├── requirements.txt
└── README.md
