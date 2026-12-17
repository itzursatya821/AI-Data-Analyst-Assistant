import os
import json
import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")


def understand_question(question, df):

    client = genai.Client(api_key=API_KEY)

    columns = list(df.columns)

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        include=["object", "category"]
    ).columns.tolist()

    prompt = f"""
    You are a data analysis query understanding assistant.

    Available dataset columns:
    {columns}

    Numeric columns:
    {numeric_columns}

    Categorical columns:
    {categorical_columns}

    User question:
    {question}

    Return ONLY valid JSON in this format:

    {{
        "operation": "sum",
        "column": "Sales",
        "group_by": null,
        "top_n": 1
    }}

    Supported operations:
    sum, mean, max, min, count, top, group_sum, describe

    Rules:
    - Use only available column names.
    - For total use sum.
    - For average use mean.
    - For highest value use max.
    - For lowest value use min.
    - For top products/categories use top or group_sum.
    - For summary use describe.
    - For record count use count.
    - If question cannot be understood, return operation as unknown.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    result_text = response.text.strip()

    result_text = result_text.replace("```json", "").replace("```", "").strip()

    return json.loads(result_text)


def execute_query(df, query_data):

    operation = query_data.get("operation")
    column = query_data.get("column")
    group_by = query_data.get("group_by")
    top_n = query_data.get("top_n", 1)

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    if operation == "count":
        return f"Total records: {len(df)}"

    if operation == "describe":
        return df.describe(include="all").to_string()

    if operation not in [
        "sum", "mean", "max", "min",
        "top", "group_sum"
    ]:
        return "Sorry, I could not understand this question."

    if column not in df.columns:
        return "The requested column does not exist."

    if column not in numeric_columns:
        return f"{column} is not a numerical column."

    if operation == "sum":
        return f"Total {column}: {df[column].sum():,.2f}"

    elif operation == "mean":
        return f"Average {column}: {df[column].mean():,.2f}"

    elif operation == "max":
        return f"Maximum {column}: {df[column].max():,.2f}"

    elif operation == "min":
        return f"Minimum {column}: {df[column].min():,.2f}"

    elif operation in ["top", "group_sum"]:

        if group_by not in df.columns:
            return "A valid category column was not identified."

        result = (
            df.groupby(group_by)[column]
            .sum()
            .sort_values(ascending=False)
            .head(max(1, min(int(top_n), 20)))
        )

        return result.to_string()

    return "Unsupported operation."


def show_smart_query(df):

    st.header("🧠 AI-Powered Smart Query Analysis")

    st.write(
        "Ask questions in natural language. "
        "Gemini understands your question and Pandas calculates the result."
    )

    if df.empty:
        st.warning("Dataset is empty.")
        return

    if not API_KEY:
        st.error("Gemini API key not found. Check your .env file.")
        return

    question = st.text_input(
        "Ask anything about your dataset",
        placeholder="Example: Which product has the highest total sales?"
    )

    if st.button("Analyze with AI"):

        if not question.strip():
            st.warning("Please enter a question.")
            return

        try:

            with st.spinner("AI is understanding your question..."):

                query_data = understand_question(question, df)

            with st.spinner("Calculating actual results with Pandas..."):

                answer = execute_query(df, query_data)

            st.session_state["smart_query_question"] = question
            st.session_state["smart_query_answer"] = answer

            st.success("Analysis completed!")

        except json.JSONDecodeError:
            st.error("AI returned an invalid response. Please try again.")

        except Exception as e:
            st.error(f"Analysis Error: {e}")

    if "smart_query_answer" in st.session_state:

        st.divider()

        st.subheader("📊 Analysis Result")

        st.write(
            "**Your Question:**",
            st.session_state["smart_query_question"]
        )

        st.code(
            st.session_state["smart_query_answer"]
        )

    st.divider()

    st.subheader("💡 Example Questions")

    st.write("""
    1. What is the total sales?
    2. Find the average sales.
    3. Which product has the highest sales?
    4. Show the top 3 cities by sales.
    5. Give me a summary of my dataset.
    """)