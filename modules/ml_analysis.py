import streamlit as st
import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder

from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeRegressor, DecisionTreeClassifier
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
    accuracy_score,
    classification_report
)


def show_ml_analysis(df):

    st.header("🤖 Machine Learning Model Training")

    st.write(
        "Train Machine Learning models using your uploaded dataset."
    )

    if df.empty:
        st.warning("Dataset is empty.")
        return

    if len(df) < 10:
        st.warning(
            "At least 10 records are recommended for model training."
        )
        return

    st.subheader("📊 Dataset Information")

    col1, col2 = st.columns(2)

    col1.metric("Total Records", len(df))
    col2.metric("Total Features", len(df.columns))

    # Target selection
    st.subheader("1. Select Target Column")

    target_column = st.selectbox(
        "Choose the column you want to predict",
        df.columns
    )

    # Task selection
    st.subheader("2. Select ML Task")

    task = st.selectbox(
        "Choose Machine Learning Task",
        ["Regression", "Classification"]
    )

    # Feature selection
    feature_columns = [
        col for col in df.columns
        if col != target_column
    ]

    selected_features = st.multiselect(
        "Select Input Features",
        feature_columns,
        default=feature_columns
    )

    if not selected_features:
        st.warning("Please select at least one input feature.")
        return

    # Model selection
    st.subheader("3. Select Machine Learning Model")

    if task == "Regression":

        model_name = st.selectbox(
            "Choose Regression Model",
            [
                "Linear Regression",
                "Decision Tree Regressor",
                "Random Forest Regressor"
            ]
        )

    else:

        model_name = st.selectbox(
            "Choose Classification Model",
            [
                "Logistic Regression",
                "Decision Tree Classifier",
                "Random Forest Classifier"
            ]
        )

    # Train-test split
    test_size = st.slider(
        "Test Data Percentage",
        min_value=10,
        max_value=40,
        value=20
    )

    st.info(
        f"Training data: {100-test_size}% | "
        f"Testing data: {test_size}%"
    )

    if st.button("🚀 Train Machine Learning Model"):

        try:

            data = df[selected_features + [target_column]].copy()

            # Remove missing target rows
            data = data.dropna(subset=[target_column])

            if len(data) < 10:
                st.error(
                    "Not enough valid records after removing missing target values."
                )
                return

            X = data[selected_features]
            y = data[target_column]

            # Check target data
            if task == "Regression":

                y = pd.to_numeric(y, errors="coerce")

                valid_indices = y.notna()

                X = X.loc[valid_indices]
                y = y.loc[valid_indices]

                if len(y) < 10:
                    st.error(
                        "Regression requires at least 10 valid numerical target values."
                    )
                    return

            else:

                if y.nunique() < 2:
                    st.error(
                        "Classification requires at least two target classes."
                    )
                    return

            # Identify column types
            numeric_columns = X.select_dtypes(
                include=np.number
            ).columns.tolist()

            categorical_columns = [
                col for col in X.columns
                if col not in numeric_columns
            ]

            # Numeric preprocessing
            numeric_transformer = Pipeline(
                steps=[
                    ("imputer", SimpleImputer(strategy="median")),
                    ("scaler", StandardScaler())
                ]
            )

            # Categorical preprocessing
            categorical_transformer = Pipeline(
                steps=[
                    ("imputer", SimpleImputer(strategy="most_frequent")),
                    ("encoder", OneHotEncoder(handle_unknown="ignore"))
                ]
            )

            transformers = []

            if numeric_columns:
                transformers.append(
                    ("num", numeric_transformer, numeric_columns)
                )

            if categorical_columns:
                transformers.append(
                    ("cat", categorical_transformer, categorical_columns)
                )

            preprocessor = ColumnTransformer(
                transformers=transformers
            )

            # Select model
            if model_name == "Linear Regression":
                model = LinearRegression()

            elif model_name == "Decision Tree Regressor":
                model = DecisionTreeRegressor(
                    random_state=42
                )

            elif model_name == "Random Forest Regressor":
                model = RandomForestRegressor(
                    n_estimators=100,
                    random_state=42
                )

            elif model_name == "Logistic Regression":
                model = LogisticRegression(
                    max_iter=1000
                )

            elif model_name == "Decision Tree Classifier":
                model = DecisionTreeClassifier(
                    random_state=42
                )

            else:
                model = RandomForestClassifier(
                    n_estimators=100,
                    random_state=42
                )

            # Create complete pipeline
            pipeline = Pipeline(
                steps=[
                    ("preprocessor", preprocessor),
                    ("model", model)
                ]
            )

            # Split data
            stratify_data = None

            if task == "Classification":
                class_counts = y.value_counts()

                if (
                    class_counts.min() >= 2
                    and int(len(y) * test_size / 100) >= y.nunique()
                ):
                    stratify_data = y

            X_train, X_test, y_train, y_test = train_test_split(
                X,
                y,
                test_size=test_size / 100,
                random_state=42,
                stratify=stratify_data
            )

            # Train model
            with st.spinner("Training Machine Learning Model..."):

                pipeline.fit(X_train, y_train)

                predictions = pipeline.predict(X_test)

            st.success("Model Trained Successfully!")

            # Store trained model
            st.session_state["trained_ml_model"] = pipeline
            st.session_state["ml_feature_columns"] = selected_features
            st.session_state["ml_target_column"] = target_column
            st.session_state["ml_task"] = task

            # Evaluation
            st.divider()

            st.subheader("📈 Model Evaluation")

            if task == "Regression":

                mae = mean_absolute_error(
                    y_test,
                    predictions
                )

                mse = mean_squared_error(
                    y_test,
                    predictions
                )

                rmse = np.sqrt(mse)

                r2 = r2_score(
                    y_test,
                    predictions
                )

                col1, col2 = st.columns(2)

                col1.metric("MAE", round(mae, 3))
                col2.metric("RMSE", round(rmse, 3))

                col3, col4 = st.columns(2)

                col3.metric("MSE", round(mse, 3))
                col4.metric("R² Score", round(r2, 3))

                results_df = pd.DataFrame({
                    "Actual Values": y_test.values,
                    "Predicted Values": predictions
                })

                st.subheader("Actual vs Predicted")

                st.dataframe(
                    results_df,
                    use_container_width=True
                )

            else:

                accuracy = accuracy_score(
                    y_test,
                    predictions
                )

                st.metric(
                    "Model Accuracy",
                    f"{accuracy * 100:.2f}%"
                )

                st.subheader("Classification Report")

                report = classification_report(
                    y_test,
                    predictions,
                    output_dict=True,
                    zero_division=0
                )

                st.dataframe(
                    pd.DataFrame(report).transpose(),
                    use_container_width=True
                )

            st.info(
                f"Training Records: {len(X_train)} | "
                f"Testing Records: {len(X_test)}"
            )

        except Exception as e:

            st.error(f"Machine Learning Error: {e}")

    # Prediction section
    if "trained_ml_model" in st.session_state:

        st.divider()

        st.subheader("🔮 Make New Predictions")

        st.write(
            "Enter new feature values to generate a prediction."
        )

        saved_features = st.session_state["ml_feature_columns"]

        input_data = {}

        for col in saved_features:

            if pd.api.types.is_numeric_dtype(df[col]):

                default_value = df[col].median()

                if pd.isna(default_value):
                    default_value = 0.0

                input_data[col] = st.number_input(
                    f"Enter {col}",
                    value=float(default_value)
                )

            else:

                options = (
                    df[col]
                    .dropna()
                    .astype(str)
                    .unique()
                    .tolist()
                )

                options = sorted(options)

                if options:

                    input_data[col] = st.selectbox(
                        f"Select {col}",
                        options
                    )

                else:

                    input_data[col] = st.text_input(
                        f"Enter {col}"
                    )

        if st.button("Predict"):

            try:

                input_df = pd.DataFrame([input_data])

                prediction = st.session_state[
                    "trained_ml_model"
                ].predict(input_df)

                st.success(
                    f"Predicted Result: {prediction[0]}"
                )

            except Exception as e:

                st.error(f"Prediction Error: {e}")