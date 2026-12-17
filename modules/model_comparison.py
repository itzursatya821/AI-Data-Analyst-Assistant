import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder

from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor

from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def show_model_comparison(df):

    st.header("🏆 Machine Learning Model Comparison")

    if df is None or len(df) < 10:
        st.warning("At least 10 records are required.")
        return

    target = st.selectbox("Select Target Column", df.columns)

    features = st.multiselect(
        "Select Input Features",
        [col for col in df.columns if col != target],
        default=[col for col in df.columns if col != target]
    )

    test_size = st.slider("Testing Data Percentage", 10, 40, 20)

    if not features:
        st.warning("Select at least one input feature.")
        return

    if st.button("Compare All Models"):

        try:
            data = df[features + [target]].copy()
            data[target] = pd.to_numeric(data[target], errors="coerce")
            data = data.dropna(subset=[target])

            if len(data) < 10:
                st.error("Not enough valid target values.")
                return

            X = data[features]
            y = data[target]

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

            models = {
                "Linear Regression": LinearRegression(),
                "Decision Tree": DecisionTreeRegressor(random_state=42),
                "Random Forest": RandomForestRegressor(
                    n_estimators=100, random_state=42
                )
            }

            results = []

            with st.spinner("Comparing models..."):
                for name, model in models.items():

                    pipeline = Pipeline([
                        ("preprocessor", preprocessor),
                        ("model", model)
                    ])

                    pipeline.fit(X_train, y_train)
                    predictions = pipeline.predict(X_test)

                    mse = mean_squared_error(y_test, predictions)

                    results.append({
                        "Model": name,
                        "MAE": mean_absolute_error(y_test, predictions),
                        "MSE": mse,
                        "RMSE": np.sqrt(mse),
                        "R2 Score": r2_score(y_test, predictions)
                    })

            results_df = pd.DataFrame(results)

            st.success("Model comparison completed!")

            st.subheader("Comparison Results")
            st.dataframe(results_df.round(3), use_container_width=True)

            best_model = results_df.loc[results_df["RMSE"].idxmin()]

            st.subheader("Best Performing Model")
            st.success(f"Best Model: {best_model['Model']}")

            col1, col2, col3 = st.columns(3)
            col1.metric("MAE", round(best_model["MAE"], 3))
            col2.metric("RMSE", round(best_model["RMSE"], 3))
            col3.metric("R² Score", round(best_model["R2 Score"], 3))

            st.subheader("RMSE Comparison")

            fig = px.bar(
                results_df,
                x="Model",
                y="RMSE",
                title="Model Performance Comparison",
                text_auto=".3f"
            )
            st.plotly_chart(fig, use_container_width=True)

            st.download_button(
                "Download Results CSV",
                results_df.to_csv(index=False),
                file_name="model_comparison.csv",
                mime="text/csv"
            )

        except Exception as e:
            st.error(f"Model Comparison Error: {e}")