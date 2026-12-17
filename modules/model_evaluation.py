import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)


def show_model_evaluation(df):

    st.header("📊 Advanced Model Evaluation")

    if df is None or len(df) < 10:
        st.warning("At least 10 records are required.")
        return

    target = st.selectbox("Select Target Column", df.columns)

    features = st.multiselect(
        "Select Input Features",
        [col for col in df.columns if col != target],
        default=[col for col in df.columns if col != target]
    )

    if not features:
        st.warning("Select at least one input feature.")
        return

    test_size = st.slider("Test Data Percentage", 10, 40, 20)

    if st.button("Evaluate Model"):

        try:
            data = df[features + [target]].copy()
            data[target] = pd.to_numeric(data[target], errors="coerce")
            data = data.dropna(subset=[target])

            X = data[features]
            y = data[target]

            if len(data) < 10:
                st.error("Not enough valid records.")
                return

            numeric_cols = X.select_dtypes(include=np.number).columns.tolist()
            categorical_cols = [
                col for col in X.columns if col not in numeric_cols
            ]

            transformers = []

            if numeric_cols:
                numeric_pipeline = Pipeline([
                    ("imputer", SimpleImputer(strategy="median")),
                    ("scaler", StandardScaler())
                ])
                transformers.append(("num", numeric_pipeline, numeric_cols))

            if categorical_cols:
                categorical_pipeline = Pipeline([
                    ("imputer", SimpleImputer(strategy="most_frequent")),
                    ("encoder", OneHotEncoder(handle_unknown="ignore"))
                ])
                transformers.append(("cat", categorical_pipeline, categorical_cols))

            preprocessor = ColumnTransformer(transformers=transformers)

            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=test_size / 100, random_state=42
            )

            model = Pipeline([
                ("preprocessor", preprocessor),
                ("model", RandomForestRegressor(
                    n_estimators=100,
                    random_state=42
                ))
            ])

            with st.spinner("Evaluating model..."):
                model.fit(X_train, y_train)
                predictions = model.predict(X_test)

            mae = mean_absolute_error(y_test, predictions)
            mse = mean_squared_error(y_test, predictions)
            rmse = np.sqrt(mse)
            r2 = r2_score(y_test, predictions)

            st.success("Model Evaluation Completed!")

            st.subheader("Performance Metrics")

            c1, c2, c3, c4 = st.columns(4)

            c1.metric("MAE", round(mae, 3))
            c2.metric("MSE", round(mse, 3))
            c3.metric("RMSE", round(rmse, 3))
            c4.metric("R² Score", round(r2, 3))

            st.subheader("Actual vs Predicted Values")

            comparison = pd.DataFrame({
                "Actual": y_test.values,
                "Predicted": predictions
            })

            fig = px.scatter(
                comparison,
                x="Actual",
                y="Predicted",
                title="Actual vs Predicted"
            )

            st.plotly_chart(fig, use_container_width=True)

            st.subheader("Residual Analysis")

            comparison["Residual"] = (
                comparison["Actual"] - comparison["Predicted"]
            )

            fig2 = px.histogram(
                comparison,
                x="Residual",
                title="Residual Distribution"
            )

            st.plotly_chart(fig2, use_container_width=True)

            st.subheader("Cross Validation")

            cv_folds = min(5, len(X_train))

            if cv_folds >= 2:
                scores = cross_val_score(
                    model,
                    X_train,
                    y_train,
                    cv=cv_folds,
                    scoring="r2"
                )

                st.write("Cross Validation R² Scores:")
                st.write(np.round(scores, 3))

                st.metric(
                    "Average CV R² Score",
                    round(scores.mean(), 3)
                )

            st.subheader("Evaluation Summary")

            st.write(f"Total Records: {len(data)}")
            st.write(f"Training Records: {len(X_train)}")
            st.write(f"Testing Records: {len(X_test)}")
            st.write("Algorithm: Random Forest Regressor")

            st.download_button(
                "Download Evaluation Results",
                comparison.to_csv(index=False),
                file_name="model_evaluation.csv",
                mime="text/csv"
            )

        except Exception as e:
            st.error(f"Evaluation Error: {e}")