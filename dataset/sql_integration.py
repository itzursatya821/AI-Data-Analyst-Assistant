import sqlite3
import pandas as pd
import streamlit as st

DATABASE_NAME = "ai_analyst.db"


def get_connection():
    return sqlite3.connect(DATABASE_NAME)


def save_dataset_to_sql(df, table_name="uploaded_data"):

    conn = get_connection()

    try:
        df.to_sql(
            table_name,
            conn,
            if_exists="replace",
            index=False
        )
        return True

    finally:
        conn.close()


def get_tables():

    conn = get_connection()

    try:
        query = """
        SELECT name
        FROM sqlite_master
        WHERE type='table'
        """

        tables = pd.read_sql_query(query, conn)

        return tables["name"].tolist()

    finally:
        conn.close()


def execute_sql_query(query):

    query = query.strip()

    if not query:
        raise ValueError("Please enter a SQL query.")

    if not query.lower().startswith("select "):
        raise ValueError("Only SELECT queries are allowed.")

    conn = get_connection()

    try:
        result = pd.read_sql_query(query, conn)
        return result

    finally:
        conn.close()


def show_sql_integration(df):

    st.header("🗄️ SQL Database Integration")

    st.write("Save and analyze your dataset using SQL.")

    st.subheader("1. Save Dataset")

    table_name = st.text_input(
        "Enter Table Name",
        value="uploaded_data"
    )

    if st.button("Save Dataset to SQL"):

        if not table_name.replace("_", "").isalnum():

            st.error("Use only letters, numbers and underscores.")

        else:

            try:

                save_dataset_to_sql(df, table_name)

                st.success(
                    f"Dataset saved successfully: {table_name}"
                )

            except Exception as e:

                st.error(str(e))

    st.subheader("2. Available SQL Tables")

    if st.button("Show Tables"):

        tables = get_tables()

        if tables:
            st.write(tables)
        else:
            st.info("No SQL tables found.")

    st.subheader("3. SQL Query Editor")

    sql_query = st.text_area(
        "Write SQL Query",
        value="SELECT * FROM uploaded_data LIMIT 10;",
        height=150
    )

    if st.button("Execute SQL Query"):

        try:

            result = execute_sql_query(sql_query)

            st.success("Query Executed Successfully!")

            st.dataframe(
                result,
                use_container_width=True
            )

            st.download_button(
                "Download Query Result",
                result.to_csv(index=False).encode("utf-8"),
                "sql_result.csv",
                "text/csv"
            )

        except Exception as e:

            st.error(f"SQL Error: {e}")