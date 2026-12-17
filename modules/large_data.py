import streamlit as st
import pandas as pd
from io import BytesIO


def show_large_data(df):

    st.title("🚀 Large Dataset Analyzer")

    if df is None or df.empty:
        st.warning("Please upload a dataset first.")
        return

    st.subheader("Dataset Overview")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Rows", f"{len(df):,}")

    with col2:
        st.metric("Total Columns", f"{len(df.columns):,}")

    with col3:
        memory = df.memory_usage(deep=True).sum() / (1024 ** 2)
        st.metric("Memory Usage", f"{memory:.2f} MB")

    st.divider()

    st.subheader("Dataset Preview")

    preview_rows = st.selectbox(
        "Select Preview Rows",
        [100, 500, 1000, 5000]
    )

    st.dataframe(
        df.head(preview_rows),
        use_container_width=True
    )

    st.divider()

    st.subheader("Random Data Sampling")

    sample_size = st.number_input(
        "Number of Records",
        min_value=1,
        max_value=len(df),
        value=min(1000, len(df))
    )

    if st.button("Generate Random Sample"):

        sample_df = df.sample(
            n=int(sample_size),
            random_state=42
        )

        st.dataframe(sample_df, use_container_width=True)

        output = BytesIO()

        sample_df.to_excel(
            output,
            index=False,
            engine="openpyxl"
        )

        st.download_button(
            "Download Sample Excel",
            data=output.getvalue(),
            file_name="sample_data.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    st.divider()

    st.subheader("Dataset Statistics")

    if st.button("Generate Statistics"):

        st.dataframe(
            df.describe(include="all").transpose(),
            use_container_width=True
        )