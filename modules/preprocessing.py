import streamlit as st
import pandas as pd
from sklearn.preprocessing import StandardScaler, MinMaxScaler, LabelEncoder


def show_preprocessing(df):

    st.header("⚙️ Data Preprocessing")

    if df is None or df.empty:
        st.warning("Dataset is empty.")
        return

    st.subheader("Original Dataset")
    st.dataframe(df.head(), use_container_width=True)

    processed_df = df.copy()

    method = st.selectbox(
        "Choose Scaling Method",
        ["StandardScaler", "MinMaxScaler"]
    )

    numeric_columns = processed_df.select_dtypes(
        include="number"
    ).columns.tolist()

    if st.button("Apply Preprocessing"):

        if numeric_columns:

            if method == "StandardScaler":
                scaler = StandardScaler()
            else:
                scaler = MinMaxScaler()

            processed_df[numeric_columns] = scaler.fit_transform(
                processed_df[numeric_columns]
            )

        st.success("Preprocessing Completed!")

        st.dataframe(
            processed_df,
            use_container_width=True
        )

        st.download_button(
            "Download Processed Dataset",
            processed_df.to_csv(index=False),
            file_name="processed_dataset.csv",
            mime="text/csv"
        )