import streamlit as st
import pandas as pd


def show_data_cleaning(df):

    st.header("🧹 Data Cleaning")

    if df is None or df.empty:
        st.warning("Dataset is empty.")
        return

    st.subheader("Original Dataset")
    st.dataframe(df.head(10), use_container_width=True)

    st.subheader("Missing Values")
    missing = df.isnull().sum()

    st.dataframe(
        pd.DataFrame({
            "Column": missing.index,
            "Missing Values": missing.values
        }),
        use_container_width=True
    )

    st.subheader("Cleaning Options")

    option = st.selectbox(
        "Choose Cleaning Method",
        [
            "Remove Missing Values",
            "Fill Numeric Missing Values with Mean",
            "Fill Missing Values with Zero",
            "Remove Duplicate Rows"
        ]
    )

    if st.button("Apply Data Cleaning"):

        cleaned_df = df.copy()

        if option == "Remove Missing Values":
            cleaned_df = cleaned_df.dropna()

        elif option == "Fill Numeric Missing Values with Mean":
            numeric_cols = cleaned_df.select_dtypes(
                include="number"
            ).columns

            cleaned_df[numeric_cols] = cleaned_df[
                numeric_cols
            ].fillna(cleaned_df[numeric_cols].mean())

        elif option == "Fill Missing Values with Zero":
            cleaned_df = cleaned_df.fillna(0)

        elif option == "Remove Duplicate Rows":
            cleaned_df = cleaned_df.drop_duplicates()

        st.success("Data Cleaning Completed!")

        st.subheader("Cleaned Dataset")
        st.dataframe(cleaned_df, use_container_width=True)

        st.download_button(
            "Download Cleaned CSV",
            cleaned_df.to_csv(index=False),
            file_name="cleaned_dataset.csv",
            mime="text/csv"
        )

        st.metric("Original Rows", len(df))
        st.metric("Cleaned Rows", len(cleaned_df))