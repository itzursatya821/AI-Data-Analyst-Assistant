import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px


def show_advanced_analysis(df):

    st.header("🔬 Advanced Data Analysis")

    if df.empty:
        st.warning("Dataset is empty.")
        return

    numeric_columns = df.select_dtypes(
        include=np.number
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        include=["object", "category"]
    ).columns.tolist()

    # 1. Correlation Analysis
    st.subheader("1. Correlation Analysis")

    if len(numeric_columns) >= 2:

        correlation = df[numeric_columns].corr()

        fig = px.imshow(
            correlation,
            text_auto=True,
            color_continuous_scale="RdBu_r",
            title="Correlation Heatmap"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.write("Correlation Matrix")

        st.dataframe(
            correlation,
            use_container_width=True
        )

        corr_pairs = correlation.where(
            np.triu(
                np.ones(correlation.shape),
                k=1
            ).astype(bool)
        ).stack()

        if not corr_pairs.empty:

            strongest_pair = corr_pairs.abs().idxmax()

            st.info(
                f"Strongest correlation: "
                f"{strongest_pair[0]} and {strongest_pair[1]} "
                f"({corr_pairs[strongest_pair]:.2f})"
            )

    else:
        st.warning(
            "Correlation analysis requires at least 2 numerical columns."
        )

    # 2. Outlier Detection
    st.subheader("2. Outlier Detection")

    if numeric_columns:

        selected_column = st.selectbox(
            "Select Column for Outlier Analysis",
            numeric_columns
        )

        series = df[selected_column].dropna()

        if not series.empty:

            q1 = series.quantile(0.25)
            q3 = series.quantile(0.75)

            iqr = q3 - q1

            lower = q1 - 1.5 * iqr
            upper = q3 + 1.5 * iqr

            outliers = series[
                (series < lower) |
                (series > upper)
            ]

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Values", len(series))
            col2.metric("Outliers", len(outliers))
            col3.metric("Normal Values", len(series) - len(outliers))

            fig = px.box(
                df,
                y=selected_column,
                title=f"Outlier Box Plot: {selected_column}"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.write("Outlier Values")

            st.dataframe(
                outliers.to_frame(name=selected_column),
                use_container_width=True
            )

    else:
        st.warning("No numerical columns available.")

    # 3. Trend Analysis
    st.subheader("3. Trend Analysis")

    if numeric_columns:

        trend_column = st.selectbox(
            "Select Numerical Column for Trend",
            numeric_columns
        )

        trend_data = pd.DataFrame({
            "Record Number": range(1, len(df) + 1),
            "Value": df[trend_column].values
        })

        trend_data = trend_data.dropna()

        fig = px.line(
            trend_data,
            x="Record Number",
            y="Value",
            markers=True,
            title=f"{trend_column} Trend Analysis"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        if not trend_data.empty:

            first_value = trend_data["Value"].iloc[0]
            last_value = trend_data["Value"].iloc[-1]

            if last_value > first_value:
                st.success("Overall trend is increasing.")

            elif last_value < first_value:
                st.info("Overall trend is decreasing.")

            else:
                st.info("No overall change detected.")

    # 4. Distribution Analysis
    st.subheader("4. Numerical Data Distribution")

    if numeric_columns:

        distribution_column = st.selectbox(
            "Select Column",
            numeric_columns,
            key="distribution_column"
        )

        fig = px.histogram(
            df,
            x=distribution_column,
            marginal="box",
            title=f"Distribution of {distribution_column}"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # 5. Statistical Summary
    st.subheader("5. Advanced Statistical Summary")

    if numeric_columns:

        summary = df[numeric_columns].agg([
            "mean",
            "median",
            "std",
            "min",
            "max",
            "skew"
        ]).T

        summary.columns = [
            "Mean",
            "Median",
            "Standard Deviation",
            "Minimum",
            "Maximum",
            "Skewness"
        ]

        st.dataframe(
            summary.round(2),
            use_container_width=True
        )

    st.success("Advanced Data Analysis Completed Successfully!")