import streamlit as st
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()


def show_ai_insights(df):

    st.header("🧠 AI Business Insights Generator")

    if df is None or df.empty:
        st.warning("Please upload a dataset.")
        return

    st.subheader("Dataset Preview")
    st.dataframe(df.head(10), use_container_width=True)

    if st.button("Generate AI Business Insights"):

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            st.error("Gemini API key not found. Check your .env file.")
            return

        try:
            client = genai.Client(api_key=api_key)

            dataset_summary = df.describe(
                include="all"
            ).to_string()

            prompt = f"""
            You are an expert Data Analyst.

            Analyze this dataset and provide:

            1. Business Overview
            2. Important Trends
            3. Performance Insights
            4. Problems in the Dataset
            5. Business Recommendations

            Dataset Preview:
            {df.head(20).to_string()}

            Dataset Summary:
            {dataset_summary}
            """

            with st.spinner("Generating AI Business Insights..."):

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt
                )

            st.subheader("AI Generated Insights")
            st.markdown(response.text)

        except Exception as e:
            st.error(f"AI Insights Error: {e}")