📊 AI Data Analyst Assistant

An interactive data analysis platform built with Python and Streamlit to help users explore datasets, generate visualizations, understand statistical insights, and perform AI-powered analysis.

🔗 Live Demo: https://ai-data-analyst-assistant-inw9hczpuchn7ljlmig4s9.streamlit.app/

🔗 GitHub Repository: https://github.com/itzursatya821/AI-Data-Analyst-Assistant

✨ Features

- Dataset Upload: Upload CSV and Excel files.
- Dataset Overview: Explore rows, columns, data types, missing values, and unique values.
- Data Preview: View uploaded datasets interactively.
- Statistical Analysis: Generate descriptive statistics and summaries.
- Data Visualization: Explore data through interactive charts.
- AI Data Assistant: Ask questions about your dataset using Gemini AI.
- Machine Learning: Explore machine learning and predictive analysis capabilities.
- Theme Selection: Switch between dark and light themes.
- User Authentication: Login and logout functionality.

🛠️ Tech Stack

Technology| Purpose
Python| Core programming
Streamlit| Web application
Pandas & NumPy| Data processing
Plotly & Matplotlib| Data visualization
Scikit-learn| Machine learning
Google Gemini API| AI-powered analysis
DuckDB & SQLAlchemy| Data and database operations

📂 Project Structure

AI-Data-Analyst-Assistant/
│
├── app.py
├── create_dataset.py
├── requirements.txt
├── style.css
│
├── dataset/
│
└── modules/
    ├── ai_chatbot.py
    ├── ai_insights.py
    └── other analysis modules

🚀 Run Locally

1. Clone the repository

git clone https://github.com/itzursatya821/AI-Data-Analyst-Assistant.git

2. Open the project folder

cd AI-Data-Analyst-Assistant

3. Install dependencies

pip install -r requirements.txt

4. Configure your Gemini API key

Create a ".env" file in the project root:

GEMINI_API_KEY=your_api_key_here

Never upload your ".env" file or expose your API key publicly.

5. Run the application

streamlit run app.py

🔐 API Configuration

The AI assistant requires a Google Gemini API key. Configure it securely using Streamlit Secrets when deploying to Streamlit Community Cloud.

🌐 Deployment

The application is deployed using Streamlit Community Cloud.

Live Application:
https://ai-data-analyst-assistant-inw9hczpuchn7ljlmig4s9.streamlit.app/

🎯 Project Objective

The objective of this project is to simplify data analysis by combining data processing, visualization, machine learning, and AI-powered assistance in one interactive platform.

👨‍💻 Developer

Satyam Tiwari

GitHub: https://github.com/itzursatya821

---

⭐ If you find this project useful, consider giving the repository a star!
