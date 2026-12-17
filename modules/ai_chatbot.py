import os
import streamlit as st
import pandas as pd

from dotenv import load_dotenv
from google import genai

load_dotenv()

try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
except Exception:
    API_KEY = os.getenv("GEMINI_API_KEY")


def get_gemini_response(question, df):

    if not API_KEY:
        return "API key not found. Please check your .env file."

    try:
        client = genai.Client(api_key=API_KEY)

        dataset_context = f"""
        You are an AI Data Analyst Assistant.

        Dataset Information:
        Total Rows: {df.shape[0]}
        Total Columns: {df.shape[1]}

        Column Names:
        {list(df.columns)}

        Data Types:
        {df.dtypes.to_string()}

        Statistical Summary:
        {df.describe(include="all").to_string()}

        Sample Data:
        {df.head(5).to_string(index=False)}

        Answer questions using the dataset information.
        Explain results in simple language.
        Do not invent values that are not available.
        """

        prompt = f"""
        {dataset_context}

        User Question:
        {question}
        """

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        return response.text or "No response generated."

    except Exception as e:
        return f"Gemini API Error: {str(e)}"


def show_ai_chatbot(df):

    st.header("🤖 AI Data Analyst Chatbot")

    st.write(
        "Ask questions about your uploaded dataset "
        "and get AI-powered explanations."
    )

    if df.empty:
        st.warning("Dataset is empty.")
        return

    st.info(
        "Your dataset summary and sample rows are sent to Google's "
        "Gemini API when you ask a question. Avoid uploading "
        "confidential or personal information."
    )

    if "ai_chat_history" not in st.session_state:
        st.session_state.ai_chat_history = []

    for chat in st.session_state.ai_chat_history:
        with st.chat_message(chat["role"]):
            st.markdown(chat["content"])

    question = st.chat_input(
        "Ask something about your dataset..."
    )

    if question:

        st.session_state.ai_chat_history.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner("Gemini is analyzing your dataset..."):

                answer = get_gemini_response(question, df)

                st.markdown(answer)

        st.session_state.ai_chat_history.append({
            "role": "assistant",
            "content": answer
        })

    if st.button("Clear Chat"):
        st.session_state.ai_chat_history = []
        st.rerun()
