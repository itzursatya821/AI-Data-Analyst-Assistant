import streamlit as st
import pandas as pd


def show_insights(df):

    st.header("💡 Automated Data Insights")

    if df is None or df.empty:
        st.warning("Dataset is empty.")
        return

    st.subheader("Dataset Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Rows", len(df))
    col2.metric("Total Columns", len(df.columns))
    col3.metric(
        "Missing Values",
        int(df.isnull().sum().sum())
    )

    st.subheader("Numerical Insights")

    numeric_df = df.select_dtypes(include="number")

    if not numeric_df.empty:

        st.dataframe(
            numeric_df.describe(),
            use_container_width=True
        )

        for column in numeric_df.columns:

            st.write(f"**{column}**")

            col_a, col_b = st.columns(2)

            col_a.metric(
                "Average",
                round(numeric_df[column].mean(), 2)
            )

            col_b.metric(
                "Maximum",
                round(numeric_df[column].max(), 2)
            )

    else:
        st.info("No numerical columns found.")

    st.subheader("Categorical Insights")

    categorical_df = df.select_dtypes(exclude="number")

    for column in categorical_df.columns:

        mode = categorical_df[column].mode()

        if not mode.empty:
            st.write(f"Most common value in {column}: {mode.iloc[0]}")