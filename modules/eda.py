import streamlit as st
import pandas as pd
import plotly.express as px


def show_eda(df):

    st.header("📊 Automatic Exploratory Data Analysis")

    if df is None or df.empty:
        st.warning("Dataset is empty.")
        return

    st.subheader("Dataset Information")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Rows", df.shape[0])
    col2.metric("Total Columns", df.shape[1])
    col3.metric("Missing Values", int(df.isnull().sum().sum()))

    st.subheader("Dataset Preview")
    st.dataframe(df.head(10), use_container_width=True)

    st.subheader("Data Types")
    st.dataframe(
        pd.DataFrame({
            "Column": df.columns,
            "Data Type": df.dtypes.astype(str).values
        }),
        use_container_width=True
    )

    st.subheader("Statistical Summary")
    st.dataframe(
        df.describe(include="all"),
        use_container_width=True
    )

    st.subheader("Missing Values Analysis")

    missing = df.isnull().sum()

    missing_df = pd.DataFrame({
        "Column": missing.index,
        "Missing Values": missing.values
    })

    st.dataframe(missing_df, use_container_width=True)

    if missing.sum() > 0:
        fig = px.bar(
            missing_df,
            x="Column",
            y="Missing Values",
            title="Missing Values by Column"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.success("No missing values found!")

    st.subheader("Numerical Correlation")

    numeric_df = df.select_dtypes(include="number")

    if numeric_df.shape[1] >= 2:

        correlation = numeric_df.corr()

        fig = px.imshow(
            correlation,
            text_auto=True,
            title="Correlation Heatmap",
            aspect="auto"
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("At least two numerical columns are required.")