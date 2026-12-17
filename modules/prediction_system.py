import streamlit as st
import pandas as pd
import numpy as np


def show_prediction_system(df):

    st.header("🔮 ML Prediction System")

    st.write(
        "Enter input values to generate predictions using a trained model."
    )

    model = st.session_state.get("trained_model")
    features = st.session_state.get("trained_features")

    if model is None or not features:
        st.warning(
            "Please train a Machine Learning model first "
            "from the Machine Learning module."
        )
        return

    st.success("Trained model found!")

    st.subheader("Single Prediction")

    with st.form("prediction_form"):

        input_data = {}

        for feature in features:

            if feature not in df.columns:
                continue

            if pd.api.types.is_numeric_dtype(df[feature]):

                default_value = pd.to_numeric(
                    df[feature], errors="coerce"
                ).median()

                if pd.isna(default_value):
                    default_value = 0.0

                input_data[feature] = st.number_input(
                    feature,
                    value=float(default_value)
                )

            else:

                options = (
                    df[feature]
                    .dropna()
                    .astype(str)
                    .unique()
                    .tolist()
                )

                if not options:
                    options = ["Unknown"]

                input_data[feature] = st.selectbox(
                    feature,
                    options
                )

        submitted = st.form_submit_button("Predict")

    if submitted:

        try:

            input_df = pd.DataFrame([input_data])

            prediction = model.predict(input_df)[0]

            st.subheader("Prediction Result")

            st.success(f"Predicted Value: {prediction:.3f}")

            st.session_state["last_prediction"] = prediction

        except Exception as e:

            st.error(f"Prediction Error: {e}")

    st.markdown("---")

    st.subheader("Multiple Predictions")

    uploaded_file = st.file_uploader(
        "Upload CSV file for bulk prediction",
        type=["csv"],
        key="bulk_prediction_file"
    )

    if uploaded_file is not None:

        try:

            bulk_df = pd.read_csv(uploaded_file)

            missing_features = [
                feature for feature in features
                if feature not in bulk_df.columns
            ]

            if missing_features:

                st.error(
                    f"Missing columns: {missing_features}"
                )

            else:

                if st.button("Generate Bulk Predictions"):

                    predictions = model.predict(
                        bulk_df[features]
                    )

                    bulk_df["Predicted_Value"] = predictions

                    st.success("Bulk Predictions Completed!")

                    st.dataframe(
                        bulk_df,
                        use_container_width=True
                    )

                    st.download_button(
                        "Download Prediction Results",
                        bulk_df.to_csv(index=False),
                        file_name="bulk_predictions.csv",
                        mime="text/csv"
                    )

        except Exception as e:

            st.error(f"Bulk Prediction Error: {e}")