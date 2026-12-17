import os
import inspect
import importlib
from io import BytesIO

import streamlit as st
import pandas as pd


from modules.authentication import show_authentication, logout_user

from modules.database import (
    init_db,
    log_activity,
    save_dataset_history,
    get_activity_history,
    get_dataset_history,
    get_analysis_history
)


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="AI Data Analyst Assistant",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSS_PATH = os.path.join(BASE_DIR, "style.css")


# =====================================================
# DATABASE
# =====================================================

init_db()


# =====================================================
# SESSION STATE
# =====================================================

defaults = {
    "auth_user": None,
    "working_df": None,
    "dataset_filename": None,
    "last_logged_user": None,
    "last_dataset_logged": None,
    "last_uploaded_identity": None,
    "large_sample": None,
    "theme_selector": "Dark"
}

for key, value in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value


# =====================================================
# AUTHENTICATION
# =====================================================

if not st.session_state["auth_user"]:

    show_authentication()
    st.stop()


username = st.session_state["auth_user"]


if st.session_state.get("last_logged_user") != username:

    log_activity(username, "User logged in")

    st.session_state["last_logged_user"] = username


# =====================================================
# CSS
# =====================================================

if os.path.exists(CSS_PATH):

    try:

        with open(CSS_PATH, "r", encoding="utf-8") as file:

            st.markdown(
                f"<style>{file.read()}</style>",
                unsafe_allow_html=True
            )

    except Exception as error:

        st.warning(f"CSS loading issue: {error}")


# =====================================================
# MODULE CONFIGURATION
# =====================================================

MODULES = {

    "🔍 Automatic EDA": ("modules.eda", "show_eda"),

    "🧹 Data Cleaning": ("modules.data_cleaning", "show_data_cleaning"),

    "📈 Data Visualization": ("modules.visualization", "show_visualization"),

    "⚙️ Data Preprocessing": ("modules.preprocessing", "show_preprocessing"),

    "💡 Automated Insights": ("modules.insights", "show_insights"),

    "📄 PDF Report Generation": ("modules.report", "show_report"),

    "📊 Interactive Dashboard": ("modules.dashboard", "show_dashboard"),

    "🔬 Advanced Data Analysis": ("modules.advanced_analysis", "show_advanced_analysis"),

    "🗄️ SQL Integration": ("modules.sql_integration", "show_sql_integration"),

    "🤖 AI Chatbot": ("modules.ai_chatbot", "show_ai_chatbot"),

    "🧠 AI Business Insights": ("modules.ai_insights", "show_ai_insights"),

    "💬 Natural Language Analysis": ("modules.natural_language", "show_natural_language"),

    "⚡ Smart Query": ("modules.smart_query", "show_smart_query"),

    "🤖 ML Analysis": ("modules.ml_analysis", "show_ml_analysis"),

    "🏆 Model Comparison": ("modules.model_comparison", "show_model_comparison"),

    "📉 Model Evaluation": ("modules.model_evaluation", "show_model_evaluation"),

    "🎯 Prediction System": ("modules.prediction_system", "show_prediction_system")

}


# =====================================================
# DATASET LOADING
# =====================================================

def read_dataset(uploaded_file):

    filename = uploaded_file.name.lower()

    uploaded_file.seek(0)

    if filename.endswith(".csv"):

        try:

            return pd.read_csv(
                uploaded_file,
                low_memory=False
            )

        except UnicodeDecodeError:

            uploaded_file.seek(0)

            return pd.read_csv(
                uploaded_file,
                encoding="latin1",
                low_memory=False
            )

    elif filename.endswith((".xlsx", ".xls")):

        return pd.read_excel(uploaded_file)

    raise ValueError("Only CSV and Excel files are supported.")


def load_uploaded_dataset(uploaded_file):

    try:

        uploaded_file.seek(0)

        data = read_dataset(uploaded_file)

        if data.empty:

            st.error("Uploaded dataset is empty.")
            return False

        st.session_state["working_df"] = data

        st.session_state["dataset_filename"] = uploaded_file.name

        st.session_state["large_sample"] = None

        identity = (
            uploaded_file.name,
            uploaded_file.size
        )

        if st.session_state.get("last_dataset_logged") != identity:

            save_dataset_history(
                username,
                uploaded_file.name,
                len(data),
                len(data.columns)
            )

            log_activity(
                username,
                f"Dataset uploaded: {uploaded_file.name}"
            )

            st.session_state["last_dataset_logged"] = identity

        st.session_state["last_uploaded_identity"] = identity

        st.success("Dataset uploaded successfully!")

        return True

    except Exception as error:

        st.error("Dataset loading failed.")

        st.exception(error)

        return False


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown("# 📊 AI Analyst")

    st.caption("Intelligent Data Analysis Platform")

    st.divider()

    st.markdown(f"### 👤 {username}")

    # LOGOUT

    if st.button("🚪 Logout", use_container_width=True):

        log_activity(username, "User logged out")

        st.session_state["auth_user"] = None

        st.session_state["last_logged_user"] = None

        logout_user()

        st.rerun()

    st.divider()

    # DATASET UPLOAD

    st.markdown("### 📂 Upload Dataset")

    uploaded_file = st.file_uploader(
        "Upload CSV or Excel file",
        type=["csv", "xlsx", "xls"],
        key="main_dataset_uploader"
    )

    if uploaded_file is not None:

        identity = (
            uploaded_file.name,
            uploaded_file.size
        )

        if st.session_state.get("last_uploaded_identity") != identity:

            load_uploaded_dataset(uploaded_file)

    st.divider()

    # THEME

    st.markdown("### 🎨 Theme")

    theme = st.selectbox(
        "Choose Theme",
        ["Dark", "Light"],
        key="theme_selector"
    )

    if theme == "Light":

        st.markdown(
            """
            <style>

            .stApp {
                background-color: #f4f7fb !important;
                color: #172033 !important;
            }

            [data-testid="stSidebar"] {
                background-color: #e8eef8 !important;
            }

            </style>
            """,
            unsafe_allow_html=True
        )

    else:

        st.markdown(
            """
            <style>

            .stApp {
                background-color: #0e1117;
            }

            </style>
            """,
            unsafe_allow_html=True
        )

    st.divider()

    # NAVIGATION

    navigation_pages = [

        "🏠 Home",

        "📁 Dataset Overview"

    ] + list(MODULES.keys()) + [

        "🚀 Large Dataset Analyzer",

        "📜 Activity History",

        "🗂️ Dataset History",

        "📋 Analysis History"

    ]

    selected_page = st.selectbox(
        "Main Navigation",
        navigation_pages,
        key="app_navigation"
    )

    st.divider()

    # DATASET STATUS

    current_df = st.session_state["working_df"]

    if current_df is not None:

        st.success("Dataset Loaded")

        st.caption(f"Rows: {len(current_df):,}")

        st.caption(f"Columns: {len(current_df.columns):,}")

        st.caption(
            f"File: {st.session_state['dataset_filename']}"
        )

    else:

        st.warning("No dataset uploaded")


# =====================================================
# CURRENT DATASET
# =====================================================

df = st.session_state["working_df"]


# =====================================================
# EMPTY DATASET SCREEN
# =====================================================

if df is None:

    st.html("""
    <div style="
        background:linear-gradient(120deg,#172554,#312e81);
        padding:30px;
        border-radius:15px;
        text-align:center;
        margin-bottom:25px;
    ">

        <h1 style="color:white;">
            📊 AI Data Analyst Assistant
        </h1>

        <p style="color:#dbeafe;font-size:16px;">
            Analyze • Visualize • Predict • Generate Insights
        </p>

    </div>
    """)

    st.html("""
    <div style="
        text-align:center;
        padding:35px;
        border:1px dashed #64748b;
        border-radius:15px;
        color:inherit;
    ">
        <h2>📂 Upload Your Dataset</h2>

        <p>
            Upload a CSV or Excel file from the sidebar
            to start your analysis.
        </p>

        <p>
            Your dashboard, charts, statistics and
            AI analysis will appear after uploading.
        </p>
    </div>
    """)

    st.stop()


# =====================================================
# HEADER
# =====================================================

st.html("""
<div style="
    padding:25px;
    border-radius:15px;
    background:linear-gradient(120deg,#172554,#312e81);
    margin-bottom:20px;
">

    <h1 style="color:white;margin:0;">
        📊 AI Data Analyst Assistant
    </h1>

    <p style="color:#dbeafe;margin-top:8px;">
        Analyze • Visualize • Predict • Generate Insights
    </p>

</div>
""")


# =====================================================
# HOME PAGE
# =====================================================

def show_home():

    st.subheader("🏠 Welcome to AI Data Analyst Assistant")

    st.write(
        "Your intelligent platform for Data Analysis, "
        "Machine Learning and AI-powered Business Insights."
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Rows", f"{len(df):,}")

    col2.metric("Total Columns", f"{len(df.columns):,}")

    col3.metric(
        "Missing Values",
        f"{int(df.isnull().sum().sum()):,}"
    )

    col4.metric(
        "Duplicate Rows",
        f"{int(df.duplicated().sum()):,}"
    )

    st.divider()

    st.subheader("📋 Dataset Preview")

    st.dataframe(
        df.head(10),
        use_container_width=True
    )

    st.divider()

    st.subheader("📊 Numerical Summary")

    numeric_df = df.select_dtypes(include="number")

    if not numeric_df.empty:

        st.dataframe(
            numeric_df.describe(),
            use_container_width=True
        )

    else:

        st.info("No numerical columns found.")

    st.divider()

    st.subheader("📈 Quick Visualization")

    if not numeric_df.empty:

        import plotly.express as px

        column = st.selectbox(
            "Select a numerical column",
            numeric_df.columns.tolist(),
            key="home_chart_column"
        )

        fig = px.histogram(
            df,
            x=column,
            title=f"Distribution of {column}"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


# =====================================================
# DATASET OVERVIEW
# =====================================================

def show_dataset_overview():

    st.subheader("📁 Dataset Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Rows", f"{len(df):,}")

    col2.metric("Total Columns", f"{len(df.columns):,}")

    memory = df.memory_usage(deep=True).sum() / (1024 ** 2)

    col3.metric("Memory Usage", f"{memory:.2f} MB")

    st.divider()

    info_df = pd.DataFrame({

        "Column": df.columns,

        "Data Type": df.dtypes.astype(str).values,

        "Missing Values": df.isnull().sum().values,

        "Unique Values": df.nunique().values

    })

    st.subheader("🔍 Column Information")

    st.dataframe(
        info_df,
        use_container_width=True
    )

    st.divider()

    st.subheader("📋 Dataset Preview")

    preview_rows = st.selectbox(
        "Select preview rows",
        [100, 500, 1000, 5000],
        key="overview_preview"
    )

    st.dataframe(
        df.head(preview_rows),
        use_container_width=True
    )


# =====================================================
# LARGE DATASET ANALYZER
# =====================================================

def show_large_dataset_page():

    st.title("🚀 Large Dataset Analyzer")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Records", f"{len(df):,}")

    col2.metric("Total Columns", f"{len(df.columns):,}")

    memory = df.memory_usage(deep=True).sum() / (1024 ** 2)

    col3.metric("Memory Usage", f"{memory:.2f} MB")

    st.divider()

    st.subheader("📋 Dataset Preview")

    preview_rows = st.selectbox(
        "Select Preview Rows",
        [100, 500, 1000, 5000],
        key="large_preview"
    )

    st.dataframe(
        df.head(preview_rows),
        use_container_width=True
    )

    st.divider()

    st.subheader("🎲 Random Data Sampling")

    sample_size = st.number_input(
        "Number of records",
        min_value=1,
        max_value=len(df),
        value=min(1000, len(df)),
        step=100,
        key="large_sample_size"
    )

    if st.button("Generate Random Sample"):

        st.session_state["large_sample"] = df.sample(
            n=int(sample_size),
            random_state=42
        )

    sample_df = st.session_state.get("large_sample")

    if sample_df is not None:

        st.dataframe(
            sample_df,
            use_container_width=True
        )

        output = BytesIO()

        sample_df.to_excel(
            output,
            index=False,
            engine="openpyxl"
        )

        st.download_button(
            "📥 Download Sample Excel",
            data=output.getvalue(),
            file_name="sample_data.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    st.divider()

    st.subheader("📊 Dataset Statistics")

    if st.button("Generate Statistics"):

        statistics = df.describe(
            include="all"
        ).transpose()

        st.dataframe(
            statistics,
            use_container_width=True
        )

    st.divider()

    st.subheader("🔍 Column Information")

    column_info = pd.DataFrame({

        "Column": df.columns,

        "Data Type": df.dtypes.astype(str).values,

        "Missing Values": df.isnull().sum().values,

        "Unique Values": df.nunique().values

    })

    st.dataframe(
        column_info,
        use_container_width=True
    )

    st.divider()

    st.subheader("💾 Memory Information")

    memory_usage = (
        df.memory_usage(deep=True).iloc[1:] / (1024 ** 2)
    )

    memory_df = pd.DataFrame({

        "Column": df.columns,

        "Memory Usage (MB)": memory_usage.values

    })

    st.dataframe(
        memory_df,
        use_container_width=True
    )


# =====================================================
# MODULE RENDERER
# =====================================================

def render_module(page_name):

    module_path, function_name = MODULES[page_name]

    st.subheader(page_name)

    st.divider()

    try:

        module = importlib.import_module(module_path)

        if not hasattr(module, function_name):

            st.error(
                f"Function '{function_name}' not found."
            )

            return

        module_function = getattr(module, function_name)

        signature = inspect.signature(module_function)

        parameters = list(signature.parameters.values())

        if len(parameters) == 0:

            result = module_function()

        else:

            result = module_function(df)

        if isinstance(result, pd.DataFrame):

            st.subheader("Module Output")

            st.dataframe(
                result,
                use_container_width=True
            )

        elif isinstance(result, (str, int, float)):

            st.write(result)

    except Exception as error:

        st.error(f"Unable to load {page_name}")

        st.exception(error)


# =====================================================
# HISTORY DISPLAY
# =====================================================

def display_history(history, title):

    st.subheader(title)

    if history is None:

        st.info("No history available yet.")

        return

    try:

        if isinstance(history, pd.DataFrame):

            history_df = history

        elif isinstance(history, dict):

            history_df = pd.DataFrame([history])

        else:

            rows = []

            for row in history:

                if hasattr(row, "keys"):

                    rows.append(dict(row))

                else:

                    rows.append(row)

            history_df = pd.DataFrame(rows)

        if history_df.empty:

            st.info("No history available yet.")

        else:

            st.dataframe(
                history_df,
                use_container_width=True,
                hide_index=True
            )

    except Exception as error:

        st.error("Unable to display history.")

        st.exception(error)


# =====================================================
# ACTIVITY HISTORY
# =====================================================

def show_activity_history():

    try:

        history = get_activity_history(username)

        display_history(
            history,
            "📜 Activity History"
        )

    except Exception as error:

        st.error("Activity History could not be loaded.")

        st.exception(error)


# =====================================================
# DATASET HISTORY
# =====================================================

def show_dataset_history_page():

    try:

        history = get_dataset_history(username)

        display_history(
            history,
            "🗂️ Dataset History"
        )

    except Exception as error:

        st.error("Dataset History could not be loaded.")

        st.exception(error)


# =====================================================
# ANALYSIS HISTORY
# =====================================================

def show_analysis_history_page():

    try:

        history = get_analysis_history(username)

        display_history(
            history,
            "📋 Analysis History"
        )

    except Exception as error:

        st.error("Analysis History could not be loaded.")

        st.exception(error)


# =====================================================
# MAIN NAVIGATION
# =====================================================

if selected_page == "🏠 Home":

    show_home()

elif selected_page == "📁 Dataset Overview":

    show_dataset_overview()

elif selected_page == "🚀 Large Dataset Analyzer":

    show_large_dataset_page()

elif selected_page in MODULES:

    render_module(selected_page)

elif selected_page == "📜 Activity History":

    show_activity_history()

elif selected_page == "🗂️ Dataset History":

    show_dataset_history_page()

elif selected_page == "📋 Analysis History":

    show_analysis_history_page()

else:

    st.error("Selected page not found.")


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.html("""
<div style="
    text-align:center;
    padding:15px;
">

    <p>📊 AI Data Analyst Assistant</p>

    <p>
        Built with Python, Pandas, Streamlit,
        DuckDB and Machine Learning
    </p>

</div>
""")