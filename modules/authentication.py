import os
import sqlite3
import hashlib
import secrets
import hmac
import streamlit as st

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "users.db")


# =====================================
# DATABASE CONNECTION
# =====================================

def get_connection():
    return sqlite3.connect(DB_PATH)


def create_users_table():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            salt TEXT NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# =====================================
# PASSWORD HASHING
# =====================================

def hash_password(password, salt=None):

    if salt is None:
        salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        200000
    )

    return salt, password_hash.hex()


# =====================================
# USER REGISTRATION
# =====================================

def register_user(username, password):

    username = username.strip()

    if len(username) < 3:
        return False, "Username must contain at least 3 characters."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    salt, password_hash = hash_password(password)

    conn = get_connection()
    cursor = conn.cursor()

    try:

        cursor.execute("""
            INSERT INTO users (username, salt, password_hash)
            VALUES (?, ?, ?)
        """, (username, salt, password_hash))

        conn.commit()

        return True, "Account created successfully!"

    except sqlite3.IntegrityError:

        return False, "Username already exists."

    finally:

        conn.close()


# =====================================
# USER LOGIN
# =====================================

def login_user(username, password):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT salt, password_hash
        FROM users
        WHERE username = ?
    """, (username.strip(),))

    user = cursor.fetchone()
    conn.close()

    if user is None:
        return False

    salt, stored_hash = user

    _, entered_hash = hash_password(password, salt)

    return hmac.compare_digest(
        entered_hash,
        stored_hash
    )


# =====================================
# LOGOUT
# =====================================

def logout_user():

    st.session_state.pop("auth_user", None)
    st.rerun()


# =====================================
# AUTHENTICATION CSS
# =====================================

def load_auth_theme():

    st.markdown("""
    <style>

    .stApp {
        background:
            radial-gradient(ellipse at 15% 20%, #172554 0%, transparent 45%),
            radial-gradient(ellipse at 85% 75%, #312e81 0%, transparent 45%),
            linear-gradient(135deg, #020617, #0f172a, #111827);

        background-attachment: fixed;
    }

    .stApp::before {
        content: "";
        position: fixed;
        inset: 0;
        pointer-events: none;
        z-index: 0;

        background-image:
            radial-gradient(circle, rgba(56,189,248,0.8) 1px, transparent 2px),
            radial-gradient(circle, rgba(129,140,248,0.6) 1px, transparent 2px);

        background-size: 85px 85px, 125px 125px;

        animation: particleMove 18s linear infinite;
    }

    @keyframes particleMove {
        from {
            background-position: 0 0, 40px 40px;
        }

        to {
            background-position: 170px 170px, -85px 125px;
        }
    }

    .stApp .main .block-container {
        position: relative;
        z-index: 1;
        max-width: 1100px;
        padding-top: 2rem;
    }

    .auth-heading {
        text-align: center;
        padding: 20px 10px;
    }

    .auth-heading h1 {
        font-size: 43px;
        font-weight: 800;
        color: white;

        text-shadow:
            0 0 15px rgba(56,189,248,0.8),
            0 0 35px rgba(99,102,241,0.6);
    }

    .auth-heading p {
        color: #bae6fd;
        font-size: 16px;
        letter-spacing: 2px;
    }

    /* LOGIN CARD */

    [data-testid="stForm"] {
        background: rgba(15,23,42,0.82);
        border: 1px solid rgba(125,211,252,0.3);
        border-radius: 20px;
        padding: 25px;

        box-shadow:
            0 15px 45px rgba(0,0,0,0.4),
            0 0 25px rgba(59,130,246,0.12);

        backdrop-filter: blur(15px);
    }

    /* TABS */

    .stTabs [data-baseweb="tab-list"] {
        justify-content: center;
        gap: 20px;
    }

    .stTabs [data-baseweb="tab"] {
        color: #bae6fd;
        font-weight: bold;
    }

    .stTabs [aria-selected="true"] {
        color: #38bdf8 !important;
    }

    /* INPUTS */

    .stTextInput input {
        background: rgba(15,23,42,0.85);
        color: white;
        border: 1px solid rgba(56,189,248,0.35);
        border-radius: 10px;
    }

    /* BUTTONS */

    .stFormSubmitButton button {
        background: linear-gradient(90deg, #2563eb, #7c3aed);
        color: white;
        border: none;
        border-radius: 10px;
        font-weight: bold;
        transition: all 0.3s ease;
    }

    .stFormSubmitButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 0 22px rgba(56,189,248,0.5);
    }

    .auth-footer {
        text-align: center;
        color: #94a3b8;
        font-size: 12px;
        padding: 25px 0;
    }

    </style>
    """, unsafe_allow_html=True)


# =====================================
# 3D DATA SCIENCE VISUAL
# =====================================

def show_data_visual():

    st.html("""
    <style>

    .data-visual {
        height: 190px;
        position: relative;
        max-width: 750px;
        margin: 10px auto 25px;

        perspective: 700px;
        overflow: hidden;
        border-radius: 20px;

        background:
            linear-gradient(
                135deg,
                rgba(30,64,175,0.25),
                rgba(79,70,229,0.18)
            );

        border: 1px solid rgba(125,211,252,0.3);

        box-shadow:
            0 0 35px rgba(37,99,235,0.2),
            inset 0 0 30px rgba(56,189,248,0.1);
    }

    .data-grid {
        position: absolute;
        width: 130%;
        height: 150%;
        left: -15%;
        top: 20%;

        background-image:
            linear-gradient(rgba(56,189,248,0.22) 1px, transparent 1px),
            linear-gradient(90deg, rgba(56,189,248,0.22) 1px, transparent 1px);

        background-size: 35px 35px;

        transform: rotateX(62deg) rotateZ(-12deg);

        animation: gridMove 12s linear infinite;
    }

    @keyframes gridMove {
        from {
            background-position: 0 0;
        }

        to {
            background-position: 0 70px;
        }
    }

    .visual-label {
        position: absolute;
        top: 20px;
        left: 25px;

        color: #bae6fd;
        font-size: 12px;
        letter-spacing: 3px;
        font-weight: bold;
    }

    .data-node {
        position: absolute;
        width: 13px;
        height: 13px;
        border-radius: 50%;

        background: #38bdf8;

        box-shadow:
            0 0 10px #38bdf8,
            0 0 25px #2563eb,
            0 0 40px #6366f1;

        animation: nodeFloat 3s ease-in-out infinite alternate;
    }

    .node-one {
        top: 30%;
        left: 20%;
    }

    .node-two {
        top: 65%;
        left: 38%;
        animation-delay: 0.7s;
    }

    .node-three {
        top: 25%;
        left: 55%;
        animation-delay: 1.2s;
    }

    .node-four {
        top: 60%;
        left: 75%;
        animation-delay: 1.8s;
    }

    @keyframes nodeFloat {
        from {
            transform: translateY(0) scale(0.8);
        }

        to {
            transform: translateY(-18px) scale(1.3);
        }
    }

    .data-bars {
        position: absolute;
        bottom: 20px;
        right: 12%;

        display: flex;
        align-items: end;
        gap: 9px;
        height: 100px;
    }

    .data-bars span {
        width: 13px;
        border-radius: 5px 5px 0 0;

        background: linear-gradient(
            to top,
            #2563eb,
            #38bdf8,
            #a5f3fc
        );

        box-shadow: 0 0 15px rgba(56,189,248,0.5);

        animation: barPulse 2s ease-in-out infinite alternate;
    }

    .data-bars span:nth-child(1) {
        height: 35%;
    }

    .data-bars span:nth-child(2) {
        height: 60%;
        animation-delay: .2s;
    }

    .data-bars span:nth-child(3) {
        height: 45%;
        animation-delay: .4s;
    }

    .data-bars span:nth-child(4) {
        height: 85%;
        animation-delay: .6s;
    }

    .data-bars span:nth-child(5) {
        height: 100%;
        animation-delay: .8s;
    }

    @keyframes barPulse {
        from {
            filter: brightness(0.7);
        }

        to {
            filter: brightness(1.5);
        }
    }

    </style>

    <div class="data-visual">

        <div class="data-grid"></div>

        <div class="visual-label">
            DATA SCIENCE / AI / ML
        </div>

        <div class="data-node node-one"></div>
        <div class="data-node node-two"></div>
        <div class="data-node node-three"></div>
        <div class="data-node node-four"></div>

        <div class="data-bars">
            <span></span>
            <span></span>
            <span></span>
            <span></span>
            <span></span>
        </div>

    </div>
    """)


# =====================================
# AUTHENTICATION PAGE
# =====================================

def show_authentication():

    create_users_table()
    load_auth_theme()

    st.markdown("""
        <div class="auth-heading">
            <h1>🧠 AI DATA ANALYST</h1>
            <p>INTELLIGENCE • ANALYTICS • MACHINE LEARNING</p>
        </div>
    """, unsafe_allow_html=True)

    # Render HTML separately using st.html
    show_data_visual()

    login_tab, register_tab = st.tabs([
        "🔑 Login",
        "📝 Register"
    ])

    # LOGIN

    with login_tab:

        st.subheader("Welcome Back")

        with st.form("login_form"):

            username = st.text_input("Username")

            password = st.text_input(
                "Password",
                type="password"
            )

            login_button = st.form_submit_button(
                "Login",
                use_container_width=True
            )

            if login_button:

                if not username or not password:

                    st.warning(
                        "Please enter username and password."
                    )

                elif login_user(username, password):

                    st.session_state["auth_user"] = username.strip()

                    st.success("Login successful!")
                    st.rerun()

                else:

                    st.error("Invalid username or password.")

    # REGISTER

    with register_tab:

        st.subheader("Create New Account")

        with st.form("register_form"):

            new_username = st.text_input(
                "Choose Username"
            )

            new_password = st.text_input(
                "Choose Password",
                type="password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )

            register_button = st.form_submit_button(
                "Create Account",
                use_container_width=True
            )

            if register_button:

                if not new_username or not new_password:

                    st.warning("Please fill all required fields.")

                elif new_password != confirm_password:

                    st.error("Passwords do not match.")

                else:

                    success, message = register_user(
                        new_username,
                        new_password
                    )

                    if success:

                        st.success(message)
                        st.info("Now go to Login and sign in.")

                    else:

                        st.error(message)

    st.markdown("""
        <div class="auth-footer">
            POWERED BY AI • DATA SCIENCE • MACHINE LEARNING
        </div>
    """, unsafe_allow_html=True)

    return "auth_user" in st.session_state