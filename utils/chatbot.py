import streamlit as st
from langchain_google_genai import ChatGoogleGenerativeAI


@st.cache_resource
def get_llm():
    return ChatGoogleGenerativeAI(
        model="gemini-3.6-flash"
    )