import streamlit as st
import pandas as pd
import plotly.express as px


def show_dashboard(df):

    st.header("📊 Interactive Business Dashboard")

    if df.empty:
        st.warning("Dataset is empty.")
        return

    # Sidebar Filters
    st.sidebar.subheader("Dashboard Filters")

    filtered_df = df.copy()

    categorical_columns = filtered_df.select_dtypes(
        include=["object", "category"]
    ).columns.tolist()

    for col in categorical_columns:
        values = filtered_df[col].dropna().unique().tolist()

        selected = st.sidebar.multiselect(
            f"Filter {col}",
            values,
            default=values
        )

        filtered_df = filtered_df[
            filtered_df[col].isin(selected)
        ]

    if filtered_df.empty:
        st.warning("No data available for selected filters.")
        return

    numeric_columns = filtered_df.select_dtypes(
        include="number"
    ).columns.tolist()

    # KPI Cards
    st.subheader("📌 Key Performance Indicators")

    if numeric_columns:

        selected_metric = st.selectbox(
            "Select Main Metric",
            numeric_columns
        )

        total = filtered_df[selected_metric].sum()
        average = filtered_df[selected_metric].mean()
        maximum = filtered_df[selected_metric].max()
        minimum = filtered_df[selected_metric].min()

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total", f"{total:,.2f}")
        col2.metric("Average", f"{average:,.2f}")
        col3.metric("Maximum", f"{maximum:,.2f}")
        col4.metric("Minimum", f"{minimum:,.2f}")

    # Charts
    st.subheader("📈 Dashboard Charts")

    if categorical_columns and numeric_columns:

        col1, col2 = st.columns(2)

        with col1:

            category = st.selectbox(
                "Select Category",
                categorical_columns,
                key="dashboard_category"
            )

            metric = st.selectbox(
                "Select Numerical Metric",
                numeric_columns,
                key="dashboard_metric"
            )

            chart_data = (
                filtered_df.groupby(category)[metric]
                .sum()
                .reset_index()
            )

            fig = px.bar(
                chart_data,
                x=category,
                y=metric,
                title=f"{metric} by {category}"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with col2:

            fig = px.pie(
                chart_data,
                names=category,
                values=metric,
                title=f"{metric} Distribution"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    if len(numeric_columns) >= 2:

        x_axis = st.selectbox(
            "Select X Axis",
            numeric_columns,
            key="dashboard_x"
        )

        y_axis = st.selectbox(
            "Select Y Axis",
            numeric_columns,
            index=1,
            key="dashboard_y"
        )

        fig = px.scatter(
            filtered_df,
            x=x_axis,
            y=y_axis,
            title=f"{x_axis} vs {y_axis}"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.subheader("📋 Filtered Dataset")

    st.dataframe(
        filtered_df,
        use_container_width=True
    )

    st.success("Interactive Dashboard Generated Successfully!")