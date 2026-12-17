import streamlit as st
import pandas as pd


def show_natural_language(df):

    st.header("💬 Natural Language Data Analysis")

    if df is None or df.empty:
        st.warning("Dataset is empty.")
        return

    st.write(
        "Ask questions about your dataset using simple English."
    )

    question = st.text_input(
        "Enter your question",
        placeholder="Example: What is the average Sales?"
    )

    if st.button("Analyze Question"):

        if not question.strip():
            st.warning("Please enter a question.")
            return

        q = question.lower()

        try:

            if "average" in q or "mean" in q:

                numeric_cols = df.select_dtypes(
                    include="number"
                ).columns.tolist()

                if not numeric_cols:
                    st.warning("No numerical columns found.")
                else:
                    col = next(
                        (c for c in numeric_cols if c.lower() in q),
                        numeric_cols[0]
                    )

                    st.success(
                        f"Average {col}: {df[col].mean():.2f}"
                    )

            elif "maximum" in q or "highest" in q or "max" in q:

                numeric_cols = df.select_dtypes(
                    include="number"
                ).columns.tolist()

                if numeric_cols:
                    col = next(
                        (c for c in numeric_cols if c.lower() in q),
                        numeric_cols[0]
                    )

                    st.success(
                        f"Maximum {col}: {df[col].max()}"
                    )
                else:
                    st.warning("No numerical columns found.")

            elif "minimum" in q or "lowest" in q or "min" in q:

                numeric_cols = df.select_dtypes(
                    include="number"
                ).columns.tolist()

                if numeric_cols:
                    col = next(
                        (c for c in numeric_cols if c.lower() in q),
                        numeric_cols[0]
                    )

                    st.success(
                        f"Minimum {col}: {df[col].min()}"
                    )
                else:
                    st.warning("No numerical columns found.")

            elif "rows" in q or "records" in q:

                st.success(f"Total Records: {len(df)}")

            elif "columns" in q:

                st.success(
                    f"Columns: {', '.join(df.columns.tolist())}"
                )

            elif "missing" in q or "null" in q:

                st.dataframe(
                    df.isnull().sum().rename(
                        "Missing Values"
                    )
                )

            elif "top" in q or "first" in q:

                st.dataframe(df.head(5))

            else:

                st.info(
                    "Try questions about average, maximum, "
                    "minimum, rows, columns or missing values."
                )

        except Exception as e:

            st.error(f"Analysis Error: {e}")