import sqlite3
import os
import json
from datetime import datetime

# Database path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "users.db")


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # User Activity Logs
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS activity_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            activity TEXT,
            timestamp TEXT
        )
    """)

    # Dataset History
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dataset_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            filename TEXT,
            total_rows INTEGER,
            total_columns INTEGER,
            timestamp TEXT
        )
    """)

    # Analysis History
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS analysis_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            analysis_type TEXT,
            result TEXT,
            timestamp TEXT
        )
    """)

    conn.commit()
    conn.close()


def log_activity(username, activity):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO activity_logs (username, activity, timestamp)
        VALUES (?, ?, ?)
    """, (username, activity, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

    conn.commit()
    conn.close()


def save_dataset_history(username, filename, total_rows, total_columns):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO dataset_history
        (username, filename, total_rows, total_columns, timestamp)
        VALUES (?, ?, ?, ?, ?)
    """, (
        username,
        filename,
        total_rows,
        total_columns,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()


def save_analysis_history(username, analysis_type, result):
    conn = get_connection()
    cursor = conn.cursor()

    if isinstance(result, (dict, list)):
        result = json.dumps(result, default=str)

    cursor.execute("""
        INSERT INTO analysis_history
        (username, analysis_type, result, timestamp)
        VALUES (?, ?, ?, ?)
    """, (
        username,
        analysis_type,
        str(result),
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()


def get_activity_history(username):
    conn = get_connection()

    data = conn.execute("""
        SELECT activity, timestamp
        FROM activity_logs
        WHERE username = ?
        ORDER BY id DESC
    """, (username,)).fetchall()

    conn.close()
    return data


def get_dataset_history(username):
    conn = get_connection()

    data = conn.execute("""
        SELECT filename, total_rows, total_columns, timestamp
        FROM dataset_history
        WHERE username = ?
        ORDER BY id DESC
    """, (username,)).fetchall()

    conn.close()
    return data


def get_analysis_history(username):
    conn = get_connection()

    data = conn.execute("""
        SELECT analysis_type, result, timestamp
        FROM analysis_history
        WHERE username = ?
        ORDER BY id DESC
    """, (username,)).fetchall()

    conn.close()
    return data