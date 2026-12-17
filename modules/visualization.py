import streamlit as st
import pandas as pd
import plotly.express as px


def show_visualization(df):

    st.header("📈 Data Visualization")

    if df is None or df.empty:
        st.warning("Dataset is empty.")
        return

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        exclude="number"
    ).columns.tolist()

    chart_type = st.selectbox(
        "Select Chart Type",
        [
            "Bar Chart",
            "Line Chart",
            "Scatter Plot",
            "Histogram",
            "Pie Chart",
            "Box Plot"
        ]
    )

    if chart_type == "Histogram":

        if not numeric_columns:
            st.warning("No numerical columns available.")
            return

        column = st.selectbox("Select Column", numeric_columns)

        fig = px.histogram(
            df,
            x=column,
            title=f"Distribution of {column}"
        )

    elif chart_type == "Pie Chart":

        if not categorical_columns:
            st.warning("No categorical columns available.")
            return

        column = st.selectbox(
            "Select Category",
            categorical_columns
        )

        counts = df[column].value_counts().reset_index()
        counts.columns = [column, "Count"]

        fig = px.pie(
            counts,
            names=column,
            values="Count",
            title=f"Distribution of {column}"
        )

    elif chart_type == "Box Plot":

        if not numeric_columns:
            st.warning("No numerical columns available.")
            return

        column = st.selectbox("Select Column", numeric_columns)

        fig = px.box(
            df,
            y=column,
            title=f"Box Plot of {column}"
        )

    elif chart_type == "Bar Chart":

        if not categorical_columns:
            st.warning("No categorical columns available.")
            return

        category = st.selectbox(
            "Select Category",
            categorical_columns
        )

        if numeric_columns:
            value = st.selectbox(
                "Select Numerical Column",
                numeric_columns
            )

            fig = px.bar(
                df,
                x=category,
                y=value,
                title=f"{value} by {category}"
            )

        else:
            counts = df[category].value_counts().reset_index()
            counts.columns = [category, "Count"]

            fig = px.bar(
                counts,
                x=category,
                y="Count",
                title=f"Count of {category}"
            )

    elif chart_type == "Line Chart":

        if not numeric_columns:
            st.warning("No numerical columns available.")
            return

        column = st.selectbox("Select Column", numeric_columns)

        fig = px.line(
            df,
            y=column,
            title=f"Line Chart of {column}"
        )

    else:

        if len(numeric_columns) < 2:
            st.warning("At least two numerical columns are required.")
            return

        col1, col2 = st.columns(2)

        x_column = col1.selectbox(
            "X Axis",
            numeric_columns
        )

        y_options = [
            col for col in numeric_columns
            if col != x_column
        ]

        y_column = col2.selectbox(
            "Y Axis",
            y_options
        )

        fig = px.scatter(
            df,
            x=x_column,
            y=y_column,
            title=f"{y_column} vs {x_column}"
        )

    st.plotly_chart(fig, use_container_width=True)