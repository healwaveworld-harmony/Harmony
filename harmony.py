# =========================
# STREAMLIT
# =========================
import streamlit as st

# =========================
# PYTHON STANDARD LIBRARY
# =========================
import socket
import sys
import platform
import datetime
import subprocess
import uuid
import io
import re
import hashlib
import json
import os
import pathlib
import traceback
import shutil
import base64
import time
import threading
import getpass
import builtins
import logging
import tempfile
import gzip
import smtplib
import mimetypes
import sqlite3

from io import BytesIO
from pathlib import Path
from typing import Tuple
from email.message import EmailMessage


# =========================
# DATA / VALIDATION
# =========================
import pandas as pd
from pydantic import BaseModel


# =========================
# HTTP / API
# =========================
import requests


# =========================
# CHARTS
# =========================
import matplotlib

# Non-GUI backend for Streamlit/server environments
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.font_manager as fm


# =========================
# PDF / DOCUMENT GENERATION
# =========================
from fpdf import FPDF

from docx import Document

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont


# =========================
# AI / LLM
# =========================
import google.generativeai as genai
import openai


# =========================
# OCR
# =========================
import pytesseract


# =========================
# PDF FONT
# =========================
pdfmetrics.registerFont(
    UnicodeCIDFont("HeiseiKakuGo-W5")
)

# =========================
# PERFORMANCE TIMER
# =========================
start_time = time.time()

# =========================
# SECURITY / DATABASE
# =========================
import sqlite3
import bcrypt

FLASHMIND_KEY = st.secrets["FLASHMIND_KEY"]
OMNICORE_KEY = st.secrets["OMNICORE_KEY"]

DEFAULT_FROM = st.secrets["DEFAULT_FROM"]


def get_secret(name, default=""):

    try:
        return st.secrets[name]

    except:

        return default

# =========================================================
# FORCE SESSION RESET
# =========================================================

if "session_reset_done" not in st.session_state:

    for k in list(st.session_state.keys()):

        del st.session_state[k]

    st.session_state.session_reset_done = True



# =========================================================
# UI KEY PRIORITY SYSTEM
# UI key overrides .env
# =========================================================

def resolve_api_key(ui_key, default_key):

    if ui_key and str(ui_key).strip():
        return ui_key.strip()

    return default_key

# ===============================
# SAFE LOGGING SETUP (STREAMLIT + WINDOWS SAFE)
# ===============================

import logging
import platform
import tempfile
from pathlib import Path

import streamlit as st
from logging.handlers import RotatingFileHandler

# =========================================================
# AWS / STREAMLIT RUNTIME DEFAULTS
# =========================================================

BASE_DIR = Path(__file__).resolve().parent

DEFAULT_USER = "guest"

DEFAULT_ROLE = "viewer"

DEFAULT_ORGANIZATION = "Harmony"

# =========================================================
# SESSION DEFAULTS
# =========================================================

if "authenticated" not in st.session_state:

    st.session_state.authenticated = False

if "username" not in st.session_state:

    st.session_state.username = DEFAULT_USER

if "role" not in st.session_state:

    st.session_state.role = DEFAULT_ROLE

if "organization" not in st.session_state:

    st.session_state.organization = DEFAULT_ORGANIZATION

# =========================================================
# ACTIVE USER OBJECT
# =========================================================

USER = {

    "email": st.session_state.username,

    "identity": st.session_state.organization

}

ROLE = st.session_state.role




def read_readme():

    readme_path = BASE_DIR / "README.md"

    if readme_path.exists():
        return readme_path.read_text(
            encoding="utf-8",
            errors="ignore"
        )

    return "README not found."

# =========================================================
# HARMONY ROOT DIRECTORY
# Windows + Linux + AWS + Streamlit
# =========================================================


import platform
from pathlib import Path

# Detect server mode
IS_SERVER = os.environ.get("HARMONY_SERVER", "0") == "1"

def get_harmony_dir():
    """
    Resolve Harmony data directory safely
    (Windows / Linux / AWS / Streamlit / EXE)
    """

    custom_dir = os.environ.get("HARMONY_HOME")

    if custom_dir:
        return Path(custom_dir)

    # ======================================
    # AWS / VPS / SERVER MODE
    # ======================================
    if IS_SERVER:
        return Path("/home/ubuntu/Harmony-AI/.harmony_server")

    # ======================================
    # LOCAL DESKTOP MODE
    # ======================================
    return Path.home() / ".harmony"


# ======================================
# SERVER INFO
# ======================================

def get_server_info():

    try:
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)

    except Exception:
        hostname = "unknown"
        local_ip = "unknown"

    # AWS-safe public IP placeholder
    public_ip = "aws-managed"

    return {
        "hostname": hostname,
        "local_ip": local_ip,
        "public_ip": public_ip
    }


SERVER_INFO = get_server_info()

def setup_logging():
    """
    Initialize logging ONCE per Streamlit session.
    Safe for reruns, EXE, and headless execution.
    """
    logger = logging.getLogger("harmony")
    logger.setLevel(logging.INFO)

    # --- Prevent duplicate handlers on Streamlit reruns ---
    if getattr(logger, "_harmony_initialized", False):
        return logger

    logger.handlers.clear()

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    # --- Console logging ---
    try:
        console = logging.StreamHandler()
        console.setFormatter(formatter)
        logger.addHandler(console)
    except Exception:
        pass

    # --- File logging (ROTATING, SAFE) ---
    try:
        log_dir = get_harmony_dir()
        log_dir.mkdir(parents=True, exist_ok=True)

        log_file = log_dir / "harmony.log"

        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=5 * 1024 * 1024,  # 5 MB
            backupCount=3,
            encoding="utf-8"
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    except Exception:
        # Absolute fallback (TEMP)
        try:
            temp_log = Path(tempfile.gettempdir()) / "harmony.log"
            fallback = RotatingFileHandler(
                temp_log,
                maxBytes=2 * 1024 * 1024,
                backupCount=1,
                encoding="utf-8"
            )
            fallback.setFormatter(formatter)
            logger.addHandler(fallback)
        except Exception:
            pass

    logger.info("Logging initialized successfully")
    logger._harmony_initialized = True
    return logger


# ===============================
# INITIALIZE LOGGER (STREAMLIT SAFE)
# ===============================

if "harmony_logger" not in st.session_state:
    st.session_state.harmony_logger = setup_logging()

logger = st.session_state.harmony_logger


def safe_print(*args):
    """Print + log safely (never crashes, Streamlit / EXE compatible)."""
    msg = " ".join(str(a) for a in args)
    try:
        print(msg)
    except Exception:
        pass
    try:
        logger.info(msg)
    except Exception:
        pass


# ===============================
# VERIFICATION
# ===============================

safe_print("Harmony Engine started successfully")
safe_print("Resolved Harmony dir:", get_harmony_dir())

# === Config: Tesseract ===

import pytesseract
from PIL import Image
import numpy as np
import sys
import io

# ===============================
# TESSERACT CONFIG (Windows + Linux)
# ===============================

import platform
import shutil

if platform.system() == "Windows":

    possible_tesseract = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    ]

    for p in possible_tesseract:
        if os.path.exists(p):
            pytesseract.pytesseract.tesseract_cmd = p
            break

else:
    # Linux / AWS / Ubuntu
    tesseract_bin = shutil.which("tesseract")

    if not tesseract_bin:
        tesseract_bin = "tesseract"
        print(
            "[WARN] Tesseract binary not found. "
            "OCR will be unavailable until tesseract-ocr is installed."
        )

    pytesseract.pytesseract.tesseract_cmd = tesseract_bin

print(f"[OK] Tesseract detected at: {pytesseract.pytesseract.tesseract_cmd}")


# === Config: Poppler ===
# ===============================
# POPPLER CONFIG
# ===============================

if platform.system() == "Windows":
    POPPLER_PATH = os.path.join(
        BASE_DIR,
        "poppler",
        "poppler-25.07.0",
        "Library",
        "bin"
    )
else:
    POPPLER_PATH = None

# === Config: Font (DejaVuSans.ttf) ===
FONT_PATH = os.path.join(BASE_DIR, "DejaVuSans.ttf")
prop = fm.FontProperties(fname=FONT_PATH)

# === Config: Ollama ===
# (assumes ollama.exe will be installed in the same folder as Harmony.exe)
# === Config: Ollama ===
# ===============================
# OLLAMA CONFIG
# ===============================

if platform.system() == "Windows":

    possible_paths = [
        os.path.join(BASE_DIR, "ollama.exe"),
        r"C:\Program Files\Ollama\ollama.exe",
        os.path.expanduser(
            "~\\AppData\\Local\\Programs\\Ollama\\ollama.exe"
        )
    ]

else:

    possible_paths = [
        "/usr/bin/ollama",
        "/usr/local/bin/ollama",
    ]

OLLAMA_PATH = None

for p in possible_paths:
    if os.path.exists(p):
        OLLAMA_PATH = p
        break

if OLLAMA_PATH:
    print(f"[OK] Ollama detected: {OLLAMA_PATH}")
else:
    print("[INFO] Ollama not installed")	


# === Example usage check ===
print("Tesseract path:", pytesseract.pytesseract.tesseract_cmd)
print("Poppler path:", POPPLER_PATH)
print("Font path:", FONT_PATH)
print("Ollama path:", OLLAMA_PATH)

def safe_write(
    path,
    content
):

    backup = path.with_suffix(".bak")

    try:

        if path.exists():

            shutil.copy2(
                path,
                backup
            )

        temp = path.with_suffix(".tmp")

        temp.write_text(
            content,
            encoding="utf-8"
        )

        temp.replace(path)

        return True

    except Exception as e:

        print(e)

        return False


import hashlib
import builtins
from pathlib import Path

def get_resource_path(relative_path):

    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = BASE_DIR

    return os.path.join(base_path, relative_path)

dejavu_path = get_resource_path("DejaVuSans.ttf")
if os.path.exists(dejavu_path):
    fm.fontManager.addfont(dejavu_path)
    plt.rcParams['font.family'] = 'DejaVu Sans'


DEFAULT_API_KEY = st.secrets[
    "DEFAULT_API_KEY"
]
DEFAULT_FROM = st.secrets[
    "DEFAULT_FROM"
]
CONFIG_FILE = get_harmony_dir() / "email_config.json"

DEFAULT_EMAIL_CONFIG = {
    "mode": "default",
    "recipients": [],
    "api_key": "",
    "from_email": "",
    "smtp_email": "",
    "smtp_password": "",
    "user_email": ""
}

def load_config():
    try:
        if CONFIG_FILE.exists():
            data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            return {**DEFAULT_EMAIL_CONFIG, **data}
    except Exception as e:
        print(f"Email config load error: {e}")

    return DEFAULT_EMAIL_CONFIG.copy()

def save_config(data):
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")

config = load_config()

def is_valid_email(email):
    return re.match(r"[^@]+@[^@]+\.[^@]+", email)

import streamlit as st
import sys
from pathlib import Path

# === Page Config ===

st.set_page_config(
    page_title="🧠 Harmony Business Intelligence",
    layout="wide"
)

# =========================================================
# HARMONY CONSENT SCREEN
# =========================================================

if "consent_accepted" not in st.session_state:
    st.session_state.consent_accepted = False

if not st.session_state.consent_accepted:

    st.markdown("""
    # 🧠 Harmony Business Intelligence

    Welcome to Harmony Business Intelligence and Analytics.

    Please review and accept the Terms & Conditions before continuing.

    🔗 Terms:
    https://harmony-business-ai.xyz/terms
    """)

    st.info("You must accept the Terms & Conditions to continue.")

    if st.checkbox("I accept the Terms & Conditions"):

        st.session_state.consent_accepted = True

        st.rerun()

    st.stop()



# === Global CSS (Enterprise / Big-4 style) ===
st.markdown(
    """
    <style>

    /* ===== Global Layout & Typography ===== */
    html, body, [data-testid="stAppViewContainer"] {
        overflow: auto !important;
        height: auto !important;
        font-family: "DejaVu Sans", "Segoe UI", Roboto, Arial, sans-serif;
        font-size: 15px;
        line-height: 1.55;
        color: #1f2937;
    }

    /* ===== Structured Headings (Enterprise Blue) ===== */
    h1 {
        color: #1f4fd8;
        font-weight: 700;
    }

    h2 {
        color: #1f4fd8;
        font-weight: 600;
    }

    h3 {
        color: #1f4fd8;
        font-weight: 600;
    }

    h4, h5, h6 {
        color: #1f4fd8;
        font-weight: 500;
    }

    /* ===== Heading Spacing ===== */
    h1, h2, h3, h4 {
        margin-top: 1.2em;
        margin-bottom: 0.6em;
    }

    /* ===== Main Content Area ===== */
    .main {
        max-width: 100% !important;
        overflow-x: auto !important;
        padding-left: 2rem;
        padding-right: 2rem;
    }

    /* ===== Sidebar ===== */
    [data-testid="stSidebar"] {
        max-width: 100% !important;
        overflow-x: auto !important;
    }

    /* ===== Tables (Enterprise / Big-4 Style) ===== */
    table {
        border-collapse: collapse;
        font-size: 14px;
    }

    th {
        font-weight: 600;
        background-color: #f9fafb;
    }

    td, th {
        padding: 8px 10px;
        border-bottom: 1px solid #e5e7eb;
    }

    /* ===== Hide Streamlit Default Menu ===== */
    #MainMenu {
        visibility: hidden;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# === HEADER WITH CUSTOM HELP BUTTON ===
col1, col2 = st.columns([6, 1])
with col1:
    st.title("Harmony Business Intelligence V12")
with col2:
    if st.button("❓ Help"):
        st.session_state["show_help"] = True


# === SHOW HELP CONTENT WHEN CLICKED ===
if st.session_state.get("show_help", False):
    st.markdown("---")
    st.markdown("## 📖 Harmony Analytics Help / README")
    st.markdown(read_readme(), unsafe_allow_html=True)
    if st.button("Close Help"):
        st.session_state["show_help"] = False

# === Theme Toggle ===
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False

theme = "dark" if st.session_state.dark_mode else "light"

# Apply custom styles only to background + text
st.markdown(f"""
    <style>
    .stApp {{
        background-color: {'#0E1117' if theme == 'dark' else '#FFFFFF'} !important;
        color: {'#FAFAFA' if theme == 'dark' else '#000000'} !important;
    }}
    
    /* Headings */
    h1, h2, h3, h4, h5, h6 {{
        color: {'#FAFAFA' if theme == 'dark' else '#000000'} !important;
    }}

    /* Labels */
    label, .stMarkdown, p, span {{
        color: {'#FAFAFA' if theme == 'dark' else '#000000'} !important;
    }}
    
    /* Input fields */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {{
        background-color: {'#1E1E1E' if theme == 'dark' else '#FFFFFF'} !important;
        color: {'#FAFAFA' if theme == 'dark' else '#000000'} !important;
        border: 1px solid {'#555555' if theme == 'dark' else '#CCCCCC'} !important;
        border-radius: 6px;
        padding: 6px;
    }}

    /* Buttons */
    button[kind="primary"] {{
        background-color: {'#444444' if theme == 'dark' else '#F0F0F0'} !important;
        color: {'#FAFAFA' if theme == 'dark' else '#000000'} !important;
        border: 1px solid {'#666666' if theme == 'dark' else '#DDDDDD'} !important;
        border-radius: 8px;
        padding: 6px 12px;
    }}
    </style>
""", unsafe_allow_html=True)

# Toggle button
if st.button("🌗 Toggle Dark/Light Mode"):
    st.session_state.dark_mode = not st.session_state.dark_mode
    

# === Harmony Header ===
st.markdown(
    """
    <div style='background-color:white; padding:12px; border-radius:8px; text-align:center; margin-bottom:15px;'>
        <h2 style='color:#32CD32; margin:0;'>Harmony-GPT</h2>
        <p style='color:#FFFFFF; font-size:14px; margin:0;'>
            💡 All-in-one Business Intelligence and Analytics, designed under patent Arjit's theory for 
            Quantified matrix solution, your refined strategies are just one ping away. <br>
            Under patent theory – powered with RAG & advanced engines <br>
            Designed in India (Vocal for Local) 🇮🇳 <br>
        </p>
    </div>
    """,
    unsafe_allow_html=True
)         
        
    
# =========================================================
# BACKEND DETECTION SYSTEM
# Local + AWS + Production + Fallback
# =========================================================

# =========================================================
# HARMONY STORAGE SYSTEM
# =========================================================

HARMONY_DIR = get_harmony_dir()

# =========================================================
# MAIN DIRECTORIES
# =========================================================


LOG_DIR = HARMONY_DIR / "logs"			
ACTIVITY_LOG = LOG_DIR / "activity.log"
CHAT_LOG_FILE = LOG_DIR / "chat.log"

# =========================================================
# CREATE DIRECTORIES
# =========================================================

for d in [
    HARMONY_DIR,
    LOG_DIR,
]:
    d.mkdir(
        parents=True,
        exist_ok=True
    )



# ============================================	=============
# ACTIVITY LOGGER
# =========================================================

LOG_LOCK = threading.Lock()

def log_user_activity(
    user_id,
    action,
    extra=None
):

    try:

        entry = {

            "timestamp": datetime.datetime.now().isoformat(),

            "user_id": user_id,

            "action": action,

            "server_ip": SERVER_INFO["public_ip"],

            "hostname": SERVER_INFO["hostname"],

            
            "platform": platform.platform(),

            "extra": extra or {}

        }

        with LOG_LOCK:
            with open(
                ACTIVITY_LOG,
                "a",
                encoding="utf-8"
            ) as f:
  
                f.write(
                   json.dumps(entry) + "\n"
                )

    except Exception as e:

        print(f"Activity log error: {e}")

# =========================================================
# BACKEND URLS
# =========================================================

BACKEND_URLS = [

    "http://127.0.0.1:8000",

    os.getenv(
        "BACKEND_URL",
        "https://api.harmony-business-ai.xyz"
    )
]

SYNC_ENDPOINTS = BACKEND_URLS.copy()

# =========================================================
# DEBUG INFO
# =========================================================

print(f"[OK] Harmony Root: {HARMONY_DIR}")


print(f"[OK] Server Mode: {IS_SERVER}")

def is_valid_date(date_str):
    try:
        return datetime.datetime.now().date() <= datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
    except:
        return False



def detect_backend():
    """Detects first available backend from BACKEND_URLS."""
    for url in BACKEND_URLS:
        try:
            if requests.get(f"{url}/ping", timeout=2).status_code == 200:
                return url
        except:
            pass
    return None

BACKEND_URL = st.secrets[
    "BACKEND_URL"
]

# === DAILY SYNC CONTROLS ===
def is_online():
    try:
        socket.create_connection(("8.8.8.8", 53), timeout=2)
        return True
    except:
        return False




import streamlit as st, json, datetime
from pathlib import Path


# === Session State Defaults (AWS / External Auth Bypass) ===

if "user_id" not in st.session_state:
    st.session_state.user_id = USER.get("email", DEFAULT_USER)

if "role" not in st.session_state:
    st.session_state.role = ROLE

active_user = st.session_state.user_id




# ====== Consent Screen ======
consent_accepted = st.checkbox(
    "I acknowledge and accept Harmony usage terms",
    value=True
)


# =========================================================

# HARMONY USERS.JSON AUTH SYSTEM

# ADMIN + ANALYST ONLY

# =========================================================

import json
import bcrypt
import streamlit as st

from pathlib import Path
from datetime import datetime

# =========================================================

# SESSION DEFAULTS

# =========================================================

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "username" not in st.session_state:
    st.session_state.username = None

if "role" not in st.session_state:
    st.session_state.role = None

if "organization" not in st.session_state:
    st.session_state.organization = None

# =========================================================

# USERS FILE

# =========================================================

USERS_FILE = Path("users.json")

# =========================================================

# CREATE DEFAULT USERS

# =========================================================

def create_default_users():

    if USERS_FILE.exists():
        return
    
    users = {
        "users": [
    
            {
                "username": "Harmony-Arjit",
                "password_hash": bcrypt.hashpw(
                    "Harmony_Arjit@123".encode(),
                    bcrypt.gensalt()
                ).decode(),
                "valid_days": 999,
                "role": "admin",
                "organization": "Harmony",
                "created_at": "2026-05-31"
            },
    
            {
                "username": "manager01",
                "password_hash": bcrypt.hashpw(
                    "Europe@123".encode(),
                    bcrypt.gensalt()
                ).decode(),
                "valid_days": 30,
                "role": "analyst",
                "organization": "Harmony",
                "created_at": "2026-05-31"
            }
    
        ]
    }
    
    with open(
        USERS_FILE,
        "w",
        encoding="utf-8"
    ) as f:
    
        json.dump(
            users,
            f,
            indent=4
        )
    
    create_default_users()


# =========================================================

# LOAD USERS

# =========================================================

def load_users():

    try:
    
        with open(
            USERS_FILE,
            "r",
            encoding="utf-8"
        ) as f:
    
            return json.load(f)
    
    except Exception:
    
        return {"users": []}

# =========================================================
# AUTHENTICATION
# =========================================================

def authenticate_user(
    username,
    password
    ):
    
    users_data = load_users()
    
    for user in users_data["users"]:
    
        if user["username"] != username:
            continue
    
        try:
    
            if not bcrypt.checkpw(
                password.encode(),
                user["password_hash"].encode()
            ):
                continue
    
            created_date = datetime.strptime(
                user["created_at"],
                "%Y-%m-%d"
            )
    
            valid_days = int(
                user.get(
                    "valid_days",
                    999
                )
            )
    
            age_days = (
                datetime.now() -
                created_date
            ).days
    
            if age_days > valid_days:
                return "expired"
    
            return user
    
        except Exception:
            continue
    
    return None

# =========================================================

# LOGIN SCREEN

# =========================================================

if not st.session_state.authenticated:

    st.title("🔐 Harmony Login")
    
    username = st.text_input(
        "User ID"
    )
    
    password = st.text_input(
        "Password",
        type="password"
    )
    
    if st.button("Login"):
    
        result = authenticate_user(
            username,
            password
        )
    
        if result == "expired":
    
            st.error(
                "Account validity expired"
            )
    
        elif result:
    
            st.session_state.authenticated = True
    
            st.session_state.username = result["username"]
    
            st.session_state.role = result["role"]
    
            st.session_state.organization = result["organization"]
    
            st.success(
                f"Welcome {result['username']}"
            )
    
            st.rerun()
    
        else:
    
            st.error(
                "Invalid credentials"
            )
    
    st.stop()

# =========================================================

# ACTIVE USER

# =========================================================

USER = {
"email": st.session_state.username,
"identity": st.session_state.organization
}

ROLE = st.session_state.role

# =========================================================

# ROLE ACCESS

# =========================================================

if ROLE == "admin":

    st.sidebar.success(
        "👑 Admin Access"
    )
    
elif ROLE == "analyst":
    
    st.sidebar.info(
        "📊 Manager Access"
    )

# =========================================================

# USER INFO

# =========================================================

st.sidebar.write(
    f"User: {st.session_state.username}"
    )
    
st.sidebar.write(
    f"Organization: {st.session_state.organization}"
    )
    
st.sidebar.write(
    f"Role: {st.session_state.role}"
    )

# =========================================================

# LOGOUT

# =========================================================

if st.sidebar.button("Logout"):

    st.session_state.clear()
    
    st.rerun()


 
import smtplib
import requests
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication

def send_resend(to_email, subject, body, attachment=None, filename="Report.pdf", api_key=None, from_email=None):
    """Handles both Brevo and Resend based on the API Key prefix."""
    # Safety: If no API key is provided, we cannot send
    if not api_key:
        return False

    is_brevo = api_key.startswith("xkeysib")
    
    # Prepare Attachment (Base64 is required for most APIs)
    b64_content = ""
    if attachment:
        b64_content = base64.b64encode(attachment).decode('utf-8')

    if is_brevo:
        # --- BREVO API FLOW ---
        payload = {
            "sender": {"name": "Harmony AI", "email": from_email},
            "to": [{"email": to_email}],
            "subject": subject,
            "htmlContent": body
        }
        # Include Reply-To if the user has provided their personal email
        if config.get("user_email"):
            payload["replyTo"] = {"email": config["user_email"]}

        if attachment:
            payload["attachment"] = [{"content": b64_content, "name": filename}]
        
        headers = {"api-key": api_key, "Content-Type": "application/json"}
        res = requests.post("https://api.brevo.com/v3/smtp/email", headers=headers, json=payload)
    else:
        # --- RESEND API FLOW ---
        payload = {
            "from": from_email,
            "to": [to_email],
            "subject": subject,
            "html": body
        }
        if config.get("user_email"):
            payload["reply_to"] = config["user_email"]

        if attachment:
            # Resend takes a slightly different format for attachments
            payload["attachments"] = [{"content": b64_content, "filename": filename}]
            
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        res = requests.post("https://api.resend.com/emails", headers=headers, json=payload)

    return res.status_code in [200, 201]

def send_smtp(to_email, subject, body, attachment=None, filename="Report.pdf"):
    """Handles Standard SMTP (Gmail/Outlook) using UI-entered credentials."""
    smtp_user = config.get("smtp_email")
    smtp_pass = config.get("smtp_password")
    
    if not smtp_user or not smtp_pass:
        return False

    # Auto-detect host
    host = "smtp.gmail.com" if "gmail.com" in smtp_user.lower() else "smtp.office365.com"

    msg = MIMEMultipart()
    msg["Subject"] = subject
    msg["From"] = smtp_user
    msg["To"] = to_email
    msg.attach(MIMEText(body, 'plain'))

    if attachment:
        part = MIMEApplication(attachment, Name=filename)
        part['Content-Disposition'] = f'attachment; filename="{filename}"'
        msg.attach(part)

    try:
        with smtplib.SMTP(host, 587) as s:
            s.starttls()
            s.login(smtp_user, smtp_pass)
            s.send_message(msg)
        return True
    except Exception as e:
        print(f"SMTP Error: {e}")
        return False

def send_email(to_email, subject, body, attachment=None, filename="Report.pdf"):
    """Main wrapper that respects UI settings above all else."""
    mode = config.get("mode")

    if mode == "smtp":
        return send_smtp(to_email, subject, body, attachment=attachment, filename=filename)
    
    elif mode == "custom_api":
        # This block NOW EXCLUSIVELY uses your UI-entered credentials
        return send_resend(
            to_email, subject, body, 
            attachment=attachment, 
            filename=filename,
            api_key=config.get("api_key"), 
            from_email=config.get("from_email")
        )
    else:
        # Default Fallback (System Default)
        return send_resend(
            to_email, subject, body, 
            attachment=attachment, 
            filename=filename,
            api_key=DEFAULT_API_KEY, 
            from_email=DEFAULT_FROM
        )



# ============================================================
# HARMONY BUSINESS INTELLIGENCE V12
# COMPLETE FILE UPLOAD + OCR MODULE
# ============================================================

import os
import io
import shutil
import platform

import streamlit as st
import pytesseract
import pdfplumber
import fitz  # PyMuPDF
import pandas as pd

from docx import Document
from PIL import Image, ImageOps, ImageEnhance


# ============================================================
# TESSERACT DETECTION
# Windows Desktop + Streamlit Cloud (Linux)
# ============================================================

def configure_tesseract():

    windows_tesseract = (
        r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    )

    executable = shutil.which("tesseract")

    if not executable and platform.system() == "Windows":

        candidates = [
            windows_tesseract,
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"
        ]

        for path in candidates:
            if os.path.exists(path):
                executable = path
                break

    if executable:

        pytesseract.pytesseract.tesseract_cmd = executable

        try:
            pytesseract.get_tesseract_version()
            return True

        except Exception as e:
            print("Tesseract detection error:", e)
            return False

    return False


TESSERACT_READY = configure_tesseract()

print("Tesseract available:", TESSERACT_READY)

if TESSERACT_READY:
    print(
        "Tesseract executable:",
        pytesseract.pytesseract.tesseract_cmd
    )


# ============================================================
# IMAGE OCR - PILLOW ONLY
# No OpenCV / No libGL dependency
# ============================================================

def ocr_image(img):

    try:

        # Accept PIL image or file-like object
        if not isinstance(img, Image.Image):
            img = Image.open(img)

        # Correct image orientation
        img = ImageOps.exif_transpose(img)

        # Convert to grayscale
        img = img.convert("L")

        # Improve contrast
        img = ImageOps.autocontrast(img)

        img = ImageEnhance.Contrast(img).enhance(1.5)

        # Upscale small images without distorting aspect ratio
        max_dimension = max(img.size)

        if max_dimension < 2200:

            scale = 2200 / max_dimension

            new_width = int(img.width * scale)
            new_height = int(img.height * scale)

            img = img.resize(
                (new_width, new_height),
                Image.Resampling.LANCZOS
            )

        # Tesseract configuration
        custom_config = r"--oem 3 --psm 6"

        # Run OCR
        text = pytesseract.image_to_string(
            img,
            lang="eng",
            config=custom_config
        )

        text = " ".join(text.split())

        if not text.strip():
            return ""

        return text.strip()

    except Exception as e:

        st.error(
            f"❌ Image OCR failed: {e}"
        )

        return ""


# ============================================================
# PDF OCR
# Supports Digital PDFs + Scanned PDFs + Mixed PDFs
# Uses PyMuPDF instead of Poppler for rendering
# ============================================================

def ocr_pdf(pdf_file):

    full_text = []

    try:

        # Streamlit UploadedFile -> bytes
        pdf_bytes = pdf_file.getvalue()

        # Open PDF for native text extraction
        with pdfplumber.open(
            io.BytesIO(pdf_bytes)
        ) as pdf:

            # Open same PDF for scanned page rendering
            document = fitz.open(
                stream=pdf_bytes,
                filetype="pdf"
            )

            try:

                for index, page in enumerate(pdf.pages):

                    # Extract selectable digital text
                    page_text = page.extract_text() or ""

                    if len(page_text.strip()) >= 30:

                        full_text.append(
                            f"\n--- Page {index + 1} ---\n"
                            f"{page_text}"
                        )

                    else:

                        # Scanned page or page with little text
                        pdf_page = document[index]

                        # Render page at 2x resolution
                        pix = pdf_page.get_pixmap(
                            matrix=fitz.Matrix(2, 2),
                            alpha=False
                        )

                        # Convert rendered page to PIL image
                        image = Image.frombytes(
                            "RGB",
                            [pix.width, pix.height],
                            pix.samples
                        )

                        # OCR scanned page
                        scanned_text = ocr_image(image)

                        full_text.append(
                            f"\n--- Page {index + 1} (OCR) ---\n"
                            f"{scanned_text}"
                        )

            finally:

                document.close()

        return "\n\n".join(full_text).strip()

    except Exception as e:

        st.error(
            f"❌ PDF OCR failed: {e}"
        )

        return ""


# ============================================================
# STREAMLIT FILE UPLOAD TABS
# ============================================================

tab1, tab2 = st.tabs([
    "📄 File Upload",
    "🖊️ Manual Input"
])


# ============================================================
# TAB 1 - FILE UPLOAD
# ============================================================

with tab1:

    uploaded_file = st.file_uploader(
        "Upload a file",
        type=[
            "pdf",
            "docx",
            "txt",
            "jpg",
            "jpeg",
            "png",
            "xlsx"
        ]
    )

    extracted_text = ""

    if uploaded_file:

        file_type = (
            uploaded_file.name.split(".")[-1].lower()
        )

        try:

            # ------------------------------------------------
            # PDF
            # ------------------------------------------------

            if file_type == "pdf":

                with st.spinner("Extracting PDF content..."):

                    extracted_text = ocr_pdf(
                        uploaded_file
                    )

            # ------------------------------------------------
            # DOCX
            # ------------------------------------------------

            elif file_type == "docx":

                docx_bytes = io.BytesIO(
                    uploaded_file.getvalue()
                )

                doc = Document(docx_bytes)

                extracted_text = "\n".join(
                    para.text
                    for para in doc.paragraphs
                )

                # Also extract table content
                for table in doc.tables:

                    for row in table.rows:

                        row_text = " | ".join(
                            cell.text
                            for cell in row.cells
                        )

                        extracted_text += (
                            "\n" + row_text
                        )

            # ------------------------------------------------
            # TXT
            # ------------------------------------------------

            elif file_type == "txt":

                extracted_text = (
                    uploaded_file.getvalue()
                    .decode(
                        "utf-8",
                        errors="ignore"
                    )
                )

            # ------------------------------------------------
            # IMAGE OCR
            # ------------------------------------------------

            elif file_type in [
                "jpg",
                "jpeg",
                "png"
            ]:

                image_bytes = io.BytesIO(
                    uploaded_file.getvalue()
                )

                img = Image.open(image_bytes)

                with st.spinner("Processing image OCR..."):

                    extracted_text = ocr_image(img)

            # ------------------------------------------------
            # XLSX - ALL SHEETS
            # ------------------------------------------------

            elif file_type == "xlsx":

                try:

                    excel_bytes = io.BytesIO(
                        uploaded_file.getvalue()
                    )

                    xls = pd.ExcelFile(
                        excel_bytes,
                        engine="openpyxl"
                    )

                    excel_text = []

                    for sheet in xls.sheet_names:

                        df = pd.read_excel(
                            xls,
                            sheet_name=sheet,
                            dtype=str
                        )

                        df = df.fillna("")

                        excel_text.append(
                            f"\n=== Sheet: {sheet} ===\n"
                        )

                        excel_text.append(
                            df.to_string(index=False)
                        )

                    extracted_text = "\n\n".join(
                        excel_text
                    ).strip()

                except Exception as e:

                    st.error(
                        f"❌ Excel Read Error: {e}"
                    )

                    extracted_text = ""

            # ------------------------------------------------
            # DISPLAY EXTRACTION STATUS
            # ------------------------------------------------

            if extracted_text.strip():

                st.success(
                    "✅ File content extracted successfully."
                )

                st.caption(
                    f"Extracted characters: {len(extracted_text):,}"
                )

            else:

                st.warning(
                    "No readable text was extracted. "
                    "Check the document quality or OCR availability."
                )

        except Exception as e:

            st.error(
                f"❌ File Processing Error: {e}"
            )

            extracted_text = ""

        # Populate Harmony input
        st.session_state["input_text"] = extracted_text


# ============================================================
# TAB 2 - MANUAL INPUT
# ============================================================

with tab2:

    manual_input = st.text_area(
        "📝 Enter Text Manually",
        height=150,
        key="input_text"
    )


# ============================================================
# END OF FILE UPLOAD + OCR MODULE
# ============================================================

# === Harmony Input Text Area ===
st.subheader("📥 Harmony Input Text")
st.text_area("Input ready for analysis", st.session_state.get('input_text', ''), height=300)
    
# === Comments and Priority ===
col1, col2 = st.columns(2)
with col1:
    user_comment = st.text_input("User Comments")
    user_priority = st.slider("User Priority (%)", 0, 100, 50)

with col2:
    doer_comment = st.text_input("Doer Comments")
    doer_priority = 100 - user_priority


# === Step 1: Select Problem Solving Methodology ===
model_type = st.sidebar.selectbox("📘 Select Problem-Solving Methodology", [
    "5 Whys", "Fishbone", "SWOT", "DMAIC", "BCG", "Porter", "Iceberg", "Pareto", "User-defined" 
])

import streamlit as st

# =========================================================
# ENGINE SELECTION
# =========================================================

engine_type = st.sidebar.selectbox(
    "🧠 Choose AI Engine",
    [
        "Flashmind RAG",
        "Omnicore RAG",
        "Flashmind Market",
        "OpenAi-GPT",
        "Product-R&D-Omni",
        "Product-Optimizations-Omni",
        "Omnicore_Finance"
    ]
)

st.session_state.selected_engine = engine_type

# =========================================================
# DEBUG (Using st.secrets now)
# =========================================================

st.sidebar.write(
    "Selected Engine:",
    st.session_state.selected_engine
)

st.sidebar.write(
    "OMNICORE_KEY Loaded from Secrets:",
    "OMNICORE_KEY" in st.secrets
)

st.sidebar.write(
    "FLASHMIND_KEY Loaded from Secrets:",
    "FLASHMIND_KEY" in st.secrets
)

st.sidebar.write(
    "BACKEND_URL Loaded from Secrets:",
    "BACKEND_URL" in st.secrets
)

# =========================================================
# DEFAULT KEYS FROM st.secrets
# =========================================================

DEFAULT_GROQ_KEY = st.secrets.get("FLASHMIND_KEY", "")
DEFAULT_OPENROUTER_KEY = st.secrets.get("OMNICORE_KEY", "")
DEFAULT_BACKEND_URL = st.secrets.get("BACKEND_URL", "")

# =========================================================
# API KEY UI & FALLBACK LOGIC
# =========================================================

groq_ui_key = ""
openrouter_ui_key = ""
api_key_column = {}
engine = st.session_state.selected_engine

# FLASHMIND = GROQ
if engine in ["Flashmind RAG", "Flashmind Market"]:
    groq_ui_key = st.sidebar.text_input(
        "Flashmind API Key (Optional Override)",
        type="password",
        key="flashmind_api_key"
    )
    
    # If UI text input is not empty, use it. Otherwise, bypass with st.secrets.
    api_key_column["groq_key"] = (
        groq_ui_key.strip()
        if groq_ui_key.strip()
        else DEFAULT_GROQ_KEY
    )

# OMNICORE = OPENROUTER
elif engine in [
    "Omnicore RAG",
    "OpenAi-GPT",
    "Product-R&D-Omni",
    "Product-Optimizations-Omni",
    "Omnicore_Finance"
]:
    openrouter_ui_key = st.sidebar.text_input(
        "Omnicore API Key (Optional Override)",
        type="password",
        key="omnicore_api_key"
    )
    
    # If UI text input is not empty, use it. Otherwise, bypass with st.secrets.
    api_key_column["openrouter"] = (
        openrouter_ui_key.strip()
        if openrouter_ui_key.strip()
        else DEFAULT_OPENROUTER_KEY
    )

# OFFLINE / LOCAL ENGINES
else:
    api_key_column = {}

# =========================================================
# FINAL RESOLVED KEYS
# =========================================================

GROQ_API_KEY = api_key_column.get("groq_key", "")
OPENROUTER_API_KEY = api_key_column.get("openrouter", "")

st.session_state["api_key_column"] = api_key_column
st.session_state["groq_api_key"] = GROQ_API_KEY
st.session_state["openrouter_api_key"] = OPENROUTER_API_KEY
st.session_state["backend_url"] = DEFAULT_BACKEND_URL

BACKEND_URL = DEFAULT_BACKEND_URL

# =========================================================
# STATUS ALERTS
# =========================================================

if GROQ_API_KEY:
    st.sidebar.success("✅ Flashmind Key Loaded")

if OPENROUTER_API_KEY:
    st.sidebar.success("✅ Omnicore Key Loaded")

if (
    not GROQ_API_KEY
    and engine in ["Flashmind RAG", "Flashmind Market"]
):
    st.sidebar.error("❌ Flashmind Key Missing")

if (
    not OPENROUTER_API_KEY
    and engine in [
        "Omnicore RAG",
        "OpenAi-GPT",
        "Product-R&D-Omni",
        "Product-Optimizations-Omni",
        "Omnicore_Finance"
    ]
):
    st.sidebar.error("❌ Omnicore Key Missing")

st.sidebar.header("📧 Email Settings")

mode = st.sidebar.radio(
    "Mode",
    ["default", "custom_api", "smtp"],
    index=["default", "custom_api", "smtp"].index(config.get("mode", "default"))
)

user_email = st.sidebar.text_input("Reply-To Email", value=config.get("user_email", ""))

api_key = config.get("api_key", "")
from_email = config.get("from_email", "")

if mode == "custom_api":
    api_key = st.sidebar.text_input("API Key", type="password", value=api_key)
    from_email = st.sidebar.text_input("From Email", value=from_email)

smtp_email = config.get("smtp_email", "")
smtp_password = config.get("smtp_password", "")

if mode == "smtp":
    smtp_email = st.sidebar.text_input("SMTP Email", value=smtp_email)
    smtp_password = st.sidebar.text_input("App Password", type="password", value=smtp_password)

recipients = st.sidebar.text_area("Recipients (comma separated)", value=",".join(config.get("recipients", [])))

if st.sidebar.button("Save Email Settings"):
    config.update({
        "mode": mode,
        "api_key": api_key,
        "from_email": from_email,
        "smtp_email": smtp_email,
        "smtp_password": smtp_password,
        "user_email": user_email,
        "recipients": [e.strip() for e in recipients.split(",") if e.strip()]
    })
    save_config(config)
    st.sidebar.success("Saved")

import subprocess, re, shutil, streamlit as st

possible_paths = [
    os.path.join(BASE_DIR, "ollama.exe"),
    r"C:\Program Files\Ollama\ollama.exe",
    os.path.expanduser("~\\AppData\\Local\\Programs\\Ollama\\ollama.exe")
]

      
import datetime
from typing import List


# === API Config & Daily Limits ===
GOOGLE_API_KEYS = [
    k.strip()
    for k in st.secrets.get(
        "GOOGLE_API_KEYS",
        ""
    ).split(",")
    if k.strip()
]
GOOGLE_CSE_ID = "236166c7fd4994632"
GOOGLE_DAILY_LIMIT = 30

BING_API_KEY = st.secrets[
    "BING_API_KEY"
]
BING_API_HOST = "bing-web-search1.p.rapidapi.com"
BING_DAILY_LIMIT = 5

YAHOO_API_KEY = st.secrets[
    "YAHOO_API_KEY"
]
YAHOO_API_HOST = "apidojo-yahoo-finance-v1.p.rapidapi.com"
YAHOO_DAILY_LIMIT = 5

# === Offline References ===
OFFLINE_REFERENCES = [
    "https://www.forbes.com/",
    "https://www.bbc.com/news/business",
    "https://www.economist.com/business/",
    "https://www.investopedia.com/"
]

# --- Helpers ---
def _reset_daily_counter(key: str):
    today = datetime.date.today().isoformat()
    if key not in st.session_state or st.session_state[key]["date"] != today:
        st.session_state[key] = {"date": today, "count": 0}

# --- Search Engines ---
def fetch_google(query: str) -> List[str]:
    _reset_daily_counter("google_calls")
    if st.session_state["google_calls"]["count"] >= GOOGLE_DAILY_LIMIT:
        return []
    for key in GOOGLE_API_KEYS:  # try multiple keys
        try:
            url = "https://www.googleapis.com/customsearch/v1"
            params = {"key": key, "cx": GOOGLE_CSE_ID, "q": query, "num": 3}
            resp = requests.get(url, params=params, timeout=10)
            resp.raise_for_status()
            items = resp.json().get("items", [])
            links = [item.get("link") for item in items if item.get("link")]
            if links:
                st.session_state["google_calls"]["count"] += 1
                return links
        except Exception:
            continue
    return []
 
def fetch_bing(query: str) -> List[str]:
    _reset_daily_counter("bing_calls")
    if st.session_state["bing_calls"]["count"] >= BING_DAILY_LIMIT:
        return []
    try:
        url = f"https://{BING_API_HOST}/search"
        headers = {"X-RapidAPI-Key": BING_API_KEY, "X-RapidAPI-Host": BING_API_HOST}
        params = {"q": query, "count": "3"}
        resp = requests.get(url, headers=headers, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        links = [item["url"] for item in data.get("webPages", {}).get("value", [])]
        if links:
            st.session_state["bing_calls"]["count"] += 1
        return links
    except Exception:
        return []

def fetch_yahoo(query: str) -> List[str]:
    if not YAHOO_API_KEY:
        return []
    try:
        url = "https://yahoo-search5.p.rapidapi.com/web/search"
        headers = {"X-RapidAPI-Key": YAHOO_API_KEY, "X-RapidAPI-Host": "apidojo-yahoo-finance-v1.p.rapidapi.com"}
        params = {"q": query, "count": "3"}
        resp = requests.get(url, headers=headers, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        return [item["link"] for item in data.get("web", {}).get("results", [])]
    except Exception:
        return []

# --- Main Orchestrator ---
def get_references(query: str, online_mode: bool = True) -> List[str]:
    """
    Get reference links for the query.
    Tries Google → Bing → Yahoo if online_mode=True.
    Falls back to offline references otherwise.
    """
    if online_mode:
        for fetcher in (fetch_google, fetch_bing, fetch_yahoo):
            links = fetcher(query)
            if links:
                return links

    # Show "trying references" only once
    if "references_info_shown" not in st.session_state:
        st.info("trying references")
        st.session_state["references_info_shown"] = True

    return OFFLINE_REFERENCES

# === Build Final Prompt ===
def build_f_prompt(user_comment, doer_comment, final_input, model_type, user_priority, perspective="user"):
    """
    Construct a comprehensive financial analysis prompt.
    Ensures multi-year tables, ratio analysis, vertical/horizontal/variance/valuation analysis,
    qualitative/contextual insights, forward-looking guidance, suggestions, and visual aids.
    
    Works for final input, user comments, or doer comments.
    """
    
    # --- Combine all inputs into context ---
    combined_input = ""
    if final_input:
        combined_input += f"Business Context: {final_input}\n\n"
    if user_comment:
        combined_input += f"User Input: {user_comment}\n\n"
    if doer_comment:
        combined_input += f"Doer Input: {doer_comment}\n\n"
    
    combined_input += f"Model Type: {model_type}\nUser Priority: {user_priority}\n"

    # --- Role/system instruction ---
    perspective = str(perspective).lower()
    
    if perspective == "doer":
        role_instruction = (
            "You are a professional financial analyst. Prepare a detailed financial report current 2026 from a Doer perspective. "
            "The report must include the following sections:\n\n"
            "1. Overall Financial Health – liquidity, profitability, solvency, operational efficiency.\n"
            "2. Ratio Analysis – key ratios (ROE, ROA, net margin, operating margin, current ratio, quick ratio, debt-to-equity, interest coverage, EPS, cash-on-hand, CapEx) benchmarked against historical data and industry standards.\n"
            "3. Vertical Analysis (Common-Size) – each line item as a % of total revenue or assets.\n"
            "4. Horizontal Analysis (Trend) – multi-period comparisons showing % changes and growth patterns.\n"
            "5. Variance Analysis (Budget vs Actual) – highlight differences and explain causes.\n"
            "6. Valuation Analysis – intrinsic value (DCF, comparable company analysis) with investment insights.\n"
            "7. Qualitative & Contextual Insights – MD&A, industry/economic factors, risk assessment, notes/disclosures.\n"
            "8. Forward-Looking Guidance – forecasts, projections, and actionable recommendations for operational improvements.\n"
            "9. Suggestions & Recommendations (latest-2026) for Major Changes – highlight critical areas needing attention.\n"
            "10. Visual Aids & Data Visualization – propose tables, charts, and dashboards for clarity.\n\n"
            "Use headings, subheadings, bullet points, numeric examples, and tables. "
            "Ensure clarity, depth, and actionable insights.\n\n"
            "OUTPUT RULES:\n"
            "- Use structured headings and numbered sections\n"
            "- Keep paragraphs concise (maximum 3 lines each)\n"
            "- Use tables where comparisons add clarity\n"
            "- Maintain a neutral, professional engineering tone\n"
            "- No emojis, no casual language, no marketing hype\n"
            "- Use precise, audit-safe terminology suitable for technical and leadership review."
        )
    else:
        role_instruction = (
            "You are a professional financial analyst. Prepare a detailed financial report current 2026 from a User perspective. "
            "The report must include the following sections:\n\n"
            "1. Overall Financial Health – liquidity, profitability, solvency, operational efficiency.\n"
            "2. Ratio Analysis – key ratios benchmarked against historical data and industry norms.\n"
            "3. Vertical Analysis (Common-Size) – each line item as a % of total revenue or assets.\n"
            "4. Horizontal Analysis (Trend) – multi-period comparisons showing % changes and growth patterns.\n"
            "5. Variance Analysis (Budget vs Actual) – highlight differences and explain causes.\n"
            "6. Valuation Analysis – intrinsic value (DCF, comparable company analysis) with strategic insights.\n"
            "7. Qualitative & Contextual Insights – MD&A, industry/economic factors, risk assessment, notes/disclosures.\n"
            "8. Forward-Looking Guidance – projections and actionable recommendations for strategic decision-making.\n"
            "9. Suggestions & Recommendations for Major Changes (latest-2026) – highlight critical areas needing attention.\n"
            "10. Visual Aids & Data Visualization – propose tables, charts, and dashboards to enhance comprehension.\n\n"
            "Use headings, subheadings, bullet points, numeric examples, and tables. "
            "Ensure clarity, depth, and actionable insights.\n\n"
            "OUTPUT RULES:\n"
            "- Use structured headings and numbered sections\n"
            "- Keep paragraphs concise (maximum 3 lines each)\n"
            "- Use tables where comparisons add clarity\n"
            "- Maintain a neutral, professional engineering tone\n"
            "- No emojis, no casual language, no marketing hype\n"
            "- Use precise, audit-safe terminology suitable for technical and leadership review."
        )

    # --- Merge role instruction with combined input ---
    f_prompt = role_instruction + "\n\n" + combined_input
    return f_prompt



# === Prompt Builder (with integrated references + image hooks) ===
def build_prompt(user, doer, input_text, model, prio, online_mode: bool = True):
    context = f"""User Priority: {prio}%\nDoer Priority: {100 - prio}%\n\n📥 User Input:\n{user}\n\n🛠️ Doer Input:\n{doer}\n\n📄 Main Content:\n{input_text}"""

    refs = get_references(input_text, online_mode)
    refs_md = "\n".join([f"- [{url}]({url})" for url in refs])

    definition_section = f"""
Definition of **{input_text}** with authoritative insights (focus on 2026 strategies):

References (auto-expand with text/images if available):  
{refs_md}
"""

    return f"""
Use the *{model}* methodology to analyze the context below.

ok Provide:

Perform a **CEO-level Root Cause Analysis (RCA)** for the given problem,
using **engineering science, chemistry, physics, and real-world industry evidence**.
The analysis must be suitable for **Board review, regulatory audits, and strategic decision-making**.

The response must demonstrate **deep technical reasoning**, not surface-level explanations.


SCOPE & DEPTH REQUIREMENTS (MANDATORY)

- Explain root causes using:
  - Chemistry (chemical reactions, fault mechanisms, physics & material science)
  - Physics (pressure, stress, thermodynamics, fatigue, diffusion)
  - Engineering principles (design, manufacturing, validation, lifecycle)
- Quantify impacts wherever possible
- Link technical failures to **business, safety, and financial consequences**
- Use **2026–2026 industry practices only**


DELIVERABLE STRUCTURE (STRICT)

1. ROOT CAUSE IDENTIFICATION (QUANTIFIED)

- Identify the **primary root cause(s)** and **contributing causes**
- Assign **relevance percentages** to each cause
- Percentages must **sum exactly to 100%**
- Causes must be explained using:
  - Scientific mechanisms (chemistry + physics)
  - Engineering conditions (pressure, materials, environment)

2. DETAILED RECOMMENDATIONS (PARAGRAPH FORMAT)

- Provide **one paragraph per root cause**
- Explain:
  - Why the recommendation works scientifically
  - How it mitigates the failure mechanism
  - Engineering and operational feasibility
  - Avoid repeating table text

3. RCA SUMMARY TABLE (FOR CHARTING)

Provide a markdown table ONLY (no ASCII boxes):

| Root Cause | Contribution (%) | Recommended Solution |
|------------|------------------|----------------------|
| Cause 1    | XX               | Solution summary     |
| Cause 2    | XX               | Solution summary     |
| Cause 3    | XX               | Solution summary     |

4. CHART HEADINGS (REQUIRED)

Include explicit headings for visualization tools:

- Bar Chart: Root Causes Contribution (%)
- Pie Chart: Root Cause Distribution

5. NUMERIC / COMPARATIVE TABLES

- Create **separate tables** for:
  - Percentage contributions
  - Material comparisons
  - Technology alternatives
- These tables must be suitable for Pie or Bar charts

6. DETAILED ENGINEERING & OPERATIONAL SUGGESTIONS

- Design changes
- Material upgrades
- Manufacturing process controls
- Testing & validation improvements
- Service and maintenance interventions

7. IMPLEMENTABLE INDUSTRY EXAMPLES (2025–2026)

- Cite **Top 5 customers / OEMs / industries** that faced similar issues
- Explain:
  - What failure they experienced
  - The root cause identified
  - How they rectified it (engineering + process + policy)
- Examples must be realistic and industry-aligned
  (e.g., automotive OEMs, energy companies, infrastructure operators)

8. AUTHORITATIVE INSIGHTS (2026 CONTEXT)

- Reference **authoritative insights (2026 only)** such as:
  - Industry standards
  - Regulatory shifts
  - OEM R&D directions
  - Testing methodology evolution
- Contextualize references (do not just quote them)
- If references include images:
  - Preserve them inline using markdown:
    ![alt](url) or <img>


CEO-LEVEL EXPECTATIONS

- Clearly explain:
  - Risk exposure
  - Safety implications
  - Financial and reputational impact
- Translate technical failures into **business consequences**
- Highlight what happens **if no action is taken**


IMPORTANT RULES (NON-NEGOTIABLE)

Use a clean enterprise report style similar to Big-4 consulting decks.

Writing & formatting rules:
- Inter-style professional typography (clean, modern, readable – UI controlled)
- Structured headings with numbering
- Short paragraphs (maximum 3 lines)
- Tables for comparisons where relevant
- Bold key figures and conclusions
- Analyst / CFO briefing tone
- Explain implications, not just raw data
- No emojis, no casual language
- High clarity, audit-safe wording
- Assume outputs may be used in Board decks, audits, or regulatory reviews

{definition_section}

⚠ Ensure:  
- Use percentages or numeric values for contributions (required for charts).  
- Use *markdown tables* (pipes |) rather than ASCII boxes.  
- Include headings for Pie or Bar charts so your renderer can pick them up.  

📌 Context:  
{context}  

(We understand the complexity of problems and harmony required for solution-oriented decisions, Arjit's Theory of Problem Solving under patent: with IPI India)  
"""

# === Streamlit Runner ===
def run_analysis_model(user_query, user, doer, model, prio, online_mode=True):
    # Build the unified prompt
    prompt = build_prompt(user, doer, user_query, model, prio, online_mode)

    # Show references separately in UI (clickable)
    st.subheader(" References")
    refs = get_references(user_query, online_mode)
    for ref in refs:
        st.markdown(f"- [Source]({ref})")

        # Auto-display if reference looks like an image link
        if ref.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp")):
            st.image(ref, caption="Inline article image")

    return prompt

# === Build Final General Market Prompt with References ===
def build_market_prompt(user_comment, doer_comment, final_input, market_focus="general", perspective="user", online_mode=True):
    """
    Construct the final general market analysis prompt (m_prompt) for Flashmind Market, current 2026, under 530 words.
    Focuses on market insights: opportunities, risks, customer needs, trends, competition, and strategies.
    Combines user & doer perspectives with a structured market analysis outline.
    Integrates references (text/images) dynamically using get_references.
    """
    
    # --- Enterprise style rules ---
    style_rules = """
IMPORTANT RULES – OUTPUT STYLE & QUALITY

Use a clean enterprise report style equivalent to Big-4 consulting decks.

Writing & formatting requirements:
- Professional, modern, enterprise-readable typography (UI-controlled)
- Clearly numbered section headings
- Short paragraphs (maximum 3 lines each)
- Tables for comparisons, benchmarks, and summaries
- Bold only key figures and conclusions
- Analyst / CFO briefing tone
- Explain implications, not just raw data
- No emojis or casual language
- High clarity with audit-safe wording
- Assume output may be used in Board decks, audits, or regulatory reviews
""".strip()
    
    # --- Raw input layer ---
    q_prompt = (
        f"User Input: {user_comment}\n\n"
        f"Doer Input: {doer_comment}\n\n"
        f"Market Context: {final_input}\n\n"
        f"Market Focus: {market_focus}\n"
    )

    # --- Fetch references dynamically ---
    refs = get_references(final_input, online_mode)
    refs_md = "\n".join([f"- [{url}]({url})" for url in refs])
    # Also preserve images inline
    image_refs_md = "\n".join([f"![Image]({url})" for url in refs if url.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp"))])

    # --- Role/system instruction ---
    perspective = str(perspective).lower()
    if perspective == "doer":
        role_instruction = (
            "You are a market strategist. Analyze the scenario from a Doer perspective, under 500 words. "
            "Provide practical, step-by-step actions: go-to-market plan, customer acquisition, "
            "pricing, operations scaling, and execution strategies. "
            "Include market tables, charts, and competitor benchmarks."
        )
    else:
        role_instruction = (
            "You are a market strategist. Analyze the scenario from a User perspective, under 500 words. "
            "Focus on market trends, opportunities, customer demand, adoption barriers, "
            "and long-term sustainability. Use structured insights, clear headings, "
            "and include summary market tables or charts."
        )

    # --- Structured Market Analysis Outline ---
    structure = """
Format the report strictly as follows:

I. Executive Summary
  A. Overview of the market analysis report 2026 
  B. Key findings and recommendations 2026
II. Introduction
  A. Purpose and objectives of the report
  B. Background information on the market being analyzed
  C. Scope of the analysis
III. Methodology
  A. Description of the research methods used for data collection
  B. Sources of data (primary and secondary)
  C. Limitations of the analysis
IV. Market Overview
  A. Definition and classification of the market
  B. Market size with actual month and year with references and growth rate
  C. Market trends with top 5 customers of products with turnover sales and intel in detail and drivers
  D. Market challenges and barriers
  E. Market opportunities
V. Market Segmentation
  A. Description of the different market segments
  B. Analysis of each segment's size, growth, and potential
  C. Identification of key customer groups within each segment
VI. Competitive Analysis
  A. Identification and profiling of key competitors
  B. Assessment of their market share and positioning
  C. Analysis of their strengths, weaknesses, opportunities, and threats (SWOT)
  D. Comparison of competitor products, pricing, distribution channels and market strategies
VII. Customer Analysis
  A. Identification of target customers and their characteristics
  B. Assessment of customer needs, preferences, and behaviors
  C. Analysis of customer buying patterns and decision-making process
VIII. Market Entry Strategy & Sales
  A. Evaluation of potential market entry barriers and risks
  B. Assessment of market entry modes (e.g., exporting, licensing, joint ventures)
  C. Recommendation of the most suitable market entry strategy with existing and recommended marketing strategies 
  D. Sales Leads, Ideas, Client generation, links for sure shot sales, types of sales recommended top 5 industries and 6 -7 clents each of industry potential clients  
IX. Market Forecast & Sales
  A. Projection of Actual current market size with references and growth in the short and long term
  B. Analysis of factors influencing the market forecast
  C. Estimation of market demand and sales potential
  D. How to get more clients and easy channel to approach and top 10 customers with consumptions to approach with contacts, phone number and email ID's.
  E. reports and leads and links for sales which can be fetched to explore sales business opportunity and reach to make customers with top 5 industries and 6 -7 clents each of industry potential clients
X. Conclusion
  A. Summary of the key findings from the market analysis
  B. Recommendations for market entry, Pre and post Brand Strategy 360 degree, Market Communications recommendations, and future actions with company specific examples
XI. Appendices
  A. Supporting data and charts
  B. Glossary of terms
  C. References and sources used in the analysis Current Year 2026
"""

    # --- Definition/References Section ---
    definition_section = f"""
Definition & References for Market Context:

{refs_md}

Inline Images (if any):

{image_refs_md}
"""

    # --- Merge all layers into final m_prompt ---
    m_prompt = role_instruction + "\n\n" + q_prompt + "\n\n" + structure + "\n\n" + definition_section
    return m_prompt

import re
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

# === Clean numeric columns safely ===
def _clean_numeric_columns(df):
    def extract_numeric(value):
        try:
            if isinstance(value, (int, float)):
                return float(value)
            if isinstance(value, str):
                clean_val = (
                    value.strip()
                    .replace(",", "")
                    .replace("%", "")
                    .replace("percent", "")
                    .replace("Percent", "")
                )
                match = re.search(r"[-+]?\d*\.?\d+", clean_val)
                if match:
                    return float(match.group())
            return np.nan
        except:
            return np.nan

    for col in df.columns:
        try:
            df.loc[:, col] = df[col].apply(extract_numeric)
            if df[col].notna().mean() < 0.5:
                df.loc[:, col] = df[col].astype(str)
        except:
            df[col] = df[col].astype(str)
    return df

# === Parse Markdown table, inline percentages, numbered lists ===
def _parse_markdown_table(text: str):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    data = []

    # 1️⃣ Markdown table
    if any('|' in line for line in lines):
        try:
            table_lines = [line for line in lines if not re.match(r'^\|[-:\s|]+\|$', line)]
            if len(table_lines) >= 2:
                rows = [re.split(r'\s*\|\s*', l.strip('|')) for l in table_lines]
                df = pd.DataFrame(rows[1:], columns=rows[0])
                df.iloc[:, 0] = df.iloc[:, 0].astype(str)
                if df.shape[1] > 1:
                    df.iloc[:, 1:] = _clean_numeric_columns(df.iloc[:, 1:])
                return df
        except:
            pass

    # 2️⃣ Inline percentages / numbered lists
    for line in lines:
        match = re.match(r"(?:\d+\.\s*)?[\*\-]?\s*([\w\s&]+)\s*[:\(]\s*(\d+)%", line)
        if match:
            cause, percent = match.groups()
            data.append([cause.strip(), float(percent)])
    if data:
        return pd.DataFrame(data, columns=["Category", "Value"])

    # 3️⃣ Fallback: any line with number
    for line in lines:
        numbers = re.findall(r"[-+]?\d*\.?\d+", line)
        if numbers:
            text_part = re.sub(r"[-+]?\d*\.?\d+%?", "", line).strip()
            if text_part:
                data.append([text_part] + [float(n) for n in numbers])
    if data:
        df = pd.DataFrame(data)
        if df.shape[1] == 2:
            df.columns = ["Category", "Value"]
        return df

    return None

# === Shorten labels (max 5 words) ===
def _short_labels(labels, max_words=5):
    return [" ".join(str(l).split()[:max_words]) for l in labels]

# === Bar chart helper ===
def _plot_bar_chart(df, cat_col, num_cols, title, model_name):
    if len(df) <= 1:
        return None  # 🚫 Skip single-bar charts

    # 🚫 Remove rows where all numeric values are 0 or NaN
    df = df.dropna(subset=num_cols, how="all")
    df = df[(df[num_cols].sum(axis=1) != 0)]

    # 🚫 Remove categories that look like URLs or junk
    df = df[~df[cat_col].str.contains(r"(http|ftp|www|\.pdf)", case=False, na=False)]
    df = df[df[cat_col].str.strip().str.lower().ne("0")]
    df = df[df[cat_col].str.strip().str.lower().ne("nan")]

    # [ok] Keep only top 10 categories
    if len(df) > 10:
        df = df.sort_values(num_cols[0], ascending=False).head(10)

    if df.empty:
        return None

    # 🔹 Fix NaN → 0
    df[num_cols] = df[num_cols].fillna(0)

    # 🔹 Shorten category labels
    df[cat_col] = _short_labels(df[cat_col])

    fig, ax = plt.subplots(figsize=(max(6, len(df[cat_col]) * 0.7), 4))
    x = range(len(df[cat_col]))
    width = 0.25

    for i, col in enumerate(num_cols):
        bars = ax.bar([p + i * width for p in x], df[col], width=width, label=col)

        # [ok] Add numbers above bars
        for bar in bars:
            yval = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                yval + 0.5,
                f"{int(yval)}",
                ha="center",
                va="bottom",
                fontsize=9,
                color="black",
            )

    ax.set_xticks([p + width * (len(num_cols) / 2) for p in x])
    ax.set_xticklabels(df[cat_col], rotation=45, ha="right", fontsize=9) # 🔄 Slanted labels
    ax.set_ylabel("Value")
    ax.set_xlabel(cat_col)

    # [ok] Title aligned top-left
    ax.set_title(f"{model_name} · {title}", loc="left")

    ax.legend()
    fig.subplots_adjust(bottom=0.25)
    return fig

# === Render AI output charts automatically ===
def render_charts_from_ai_output(ai_output):
    if isinstance(ai_output, (tuple, list)):
        ai_output = " ".join(map(str, ai_output))

    model_name = st.session_state.get("model", "AI Model")
    rendered_any = False

    # --- JSON chart blocks ---
    json_blocks = re.findall(r"\{.*?\}", ai_output, re.DOTALL)
    for jb in json_blocks:
        try:
            data = json.loads(jb)
            chart = data.get("chart")
            if chart:
                title = chart.get("title", "AI Chart")
                if chart["type"] == "pie":
                    fig, ax = plt.subplots(figsize=(6,6))
                    values = chart.get("data", [])
                    labels = chart.get("labels", [])
                    if len(values) > 1 and sum(values) > 0:
                        values = [v / sum(values) * 100 for v in values]
                        labels = _short_labels(labels)
                        ax.pie(values, labels=labels, autopct='%1.1f%%')
                        ax.set_title(f"{model_name} · {title}", loc="left")
                        plt.tight_layout()
                        st.pyplot(fig)
                elif chart["type"] == "bar":
                    df = pd.DataFrame({"Category": chart.get("x-axis", []),
                                       "Value": chart.get("y-axis", [])})
                    fig = _plot_bar_chart(df, "Category", ["Value"], title, model_name)
                    if fig:
                        st.pyplot(fig)
                rendered_any = True
        except:
            continue

    # --- Tables and lists ---
    parts = [p.strip() for p in re.split(r"\n\s*\n", ai_output) if p.strip()]
    for idx, part in enumerate(parts, start=1):
        df = _parse_markdown_table(part)
        if df is None or df.empty:
            continue

        # Identify category column
        cat_col = next((c for c in df.columns if not pd.api.types.is_numeric_dtype(df[c])), df.columns[0])
        df[cat_col] = df[cat_col].astype(str).ffill()

        num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        if not num_cols:
            continue

        # Normalize numeric columns to 100
        for col in num_cols:
            total = df[col].sum()
            if total > 0:
                df[col] = df[col] / total * 100

        try:
            # --- Pie chart logic ---
            if 2 <= len(df) <= 5 and 1 <= len(num_cols) <= 2:
                fig, ax = plt.subplots(figsize=(6,6))
                if len(num_cols) == 1:
                    ax.pie(df[num_cols[0]], labels=_short_labels(df[cat_col]), autopct='%1.1f%%')
                else:
                    fig, axes = plt.subplots(1, len(num_cols), figsize=(6*len(num_cols),6))
                    if len(num_cols) == 2:
                        axes = [axes[0], axes[1]]
                    for i, col in enumerate(num_cols):
                        axes[i].pie(df[col], labels=_short_labels(df[cat_col]), autopct='%1.1f%%')
                        axes[i].set_title(col)
                plt.tight_layout()
                st.pyplot(fig)

            # --- Bar chart logic ---
            else:
                fig = _plot_bar_chart(df, cat_col, num_cols, f"Chart {idx}: {cat_col}", model_name)
                if fig:
                    st.pyplot(fig)

            rendered_any = True
        except Exception as e:
            st.warning(f"Chart rendering skipped: {e}")

    # === Handle references / links cleanly ===
    refs = re.findall(r"(https?://\S+|ftp://\S+)", ai_output)
    if refs:
        with st.expander(" References & Sources"):
            for r in refs:
                st.markdown(f"- [{r}]({r})")

    if not rendered_any:
        st.warning("No tables, inline percentages, numbered lists, or JSON charts detected.")

# --- Define export_report first ---
from fpdf import FPDF
from docx import Document
from docx.shared import Pt
import json
import os
from io import BytesIO


def export_report(result):
    """
    Accepts str | dict | list | tuple and safely builds a PDF in memory.
    Returns PDF bytes compatible with Streamlit download.
    """

    def to_text(obj):
        if isinstance(obj, tuple):
            return to_text(obj[1]) if len(obj) > 1 else to_text(obj[0])
        if isinstance(obj, dict):
            preferred_order = [
                "combined", "summary", "text",
                "gemma", "qwen", "llama", "openrouter",
                "raw_output", "tables", "charts", "meta"
            ]
            parts = []
            for k in preferred_order:
                if k in obj:
                    parts.append(f"## {k.upper()}\n{to_text(obj[k])}")
            for k, v in obj.items():
                if k not in preferred_order:
                    parts.append(f"## {str(k).upper()}\n{to_text(v)}")
            return "\n\n".join(parts) if parts else json.dumps(obj, indent=2, ensure_ascii=False)
        if isinstance(obj, list):
            return "\n".join(f"- {to_text(item)}" for item in obj)
        return str(obj)

    # Normalize any input to string
    text = to_text(result)
    if not isinstance(text, str):
        text = json.dumps(text, indent=2, ensure_ascii=False)

    # Build PDF in memory
    pdf = FPDF()
    pdf.add_page()
    try:
        font_path = os.path.join(os.path.dirname(__file__), "DejaVuSans.ttf")
        pdf.add_font('DejaVu', "", font_path, uni=True)
        pdf.set_font('DejaVu', size=12)
    except Exception:
        pdf.set_font('Arial', size=12)

    pdf.multi_cell(0, 8, txt=text)

    # ok fpdf returns bytearray → convert to bytes for Streamlit
    return bytes(pdf.output(dest='S'))

# --- Streamlit UI: show buttons only post-analysis ---
if "result" in st.session_state and st.session_state.result:
    result = st.session_state.result
    # --- PDF Export ---
    pdf_file = export_report(st.session_state.result)
    st.download_button(
        label="⬇️ Download Harmony Report (PDF)",
        data=pdf_file,
        file_name="Harmony_report.pdf",
        mime="application/pdf"
    )

    # --- Word Export ---
    doc = Document()
    doc.add_heading("Harmony Partner AI Report", 0)
    
    # --- Global font settings ---
    style = doc.styles["Normal"] 
    font = style.font
    font.name = "DejaVu Sans"
    font.size = Pt(11)
 
    # --- Body content ---
    doc.add_paragraph(str(st.session_state["result"]))
    
    # ✅ Save to memory instead of disk
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)

    # ✅ Direct download (no file permission issues ever)
    st.download_button(
  	label="⬇️ Download Harmony Report (Word)",
  	data=buffer,
        file_name="Harmony_report.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
)

# --- Post-Analysis UI ---
if "result" in st.session_state and st.session_state.result:
    # 1. Always generate the latest report bytes from session state
    report_pdf_bytes = bytes(export_report(st.session_state.result))

    # --- Standard Download Buttons ---
    st.download_button("⬇️ Download PDF", data=report_pdf_bytes, file_name="Harmony_Report.pdf")

    # --- Email Logic ---
    if st.button("📧 Send Report via Email"):
        # Fetch recipients from your config
        raw_recipients = config.get("recipients", [])
        recipients = [e for e in raw_recipients if is_valid_email(e)]

        if not recipients:
            st.error("No valid email recipients found in configuration.")
        else:
            with st.spinner("Sending report to partners..."):
                success_count = 0
                for email in recipients:
                    # Directly passing the bytes from session state
                    success = send_email(
                        to_email=email,
                        subject="📊 Harmony AI Analysis Report",
                        body="Hello, your Harmony analysis report is attached as a PDF.",
                        attachment=report_pdf_bytes,
                        filename="Harmony_Report.pdf"
                    )
                    if success:
                        success_count += 1
                
                if success_count > 0:
                    st.success(f"Report successfully sent to {success_count} recipient(s).")

def log_crash(error_msg):
    crash_time = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    crash_path = LOG_DIR / f"crash_log_{crash_time}.txt"
    with open(crash_path, "w", encoding="utf-8") as f:
        f.write(f"[ERROR @ {crash_time}]\n{error_msg}")

def log_chat(user_id, model_used, model_selected, message):
    with open(CHAT_LOG_FILE, "a", encoding="utf-8") as f:
        now = datetime.datetime.now()
        f.write(f"{now} | {user_id} | Model: {model_used} | Method: {model_selected} | Message: {message.strip()} | Time: {now.time()} | Success\n")


    
# === ⚡ Flashmind Groq Analyzer (Resilient + Single-Analysis Patch) ===
def analyze_with_groq(prompt):
    import streamlit as st
    import time
    import requests

    try:
        # Pull API key safely from state or the original column dictionary
        api_key = api_key_column.get('groq_key', '') if 'api_key_column' in locals() else st.session_state.get('groq_api_key', '')
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        if not headers["Authorization"]:
            st.warning("🔑 Flashmind API key missing. Please configure it first.")
            return {
                "Analysis 1": "Missing API key"
            }

        # --- Safe model call with retry and size handling ---
        def call_groq_model(model_name, payload_prompt, timeout=60, retries=3):
            """Primary Groq model caller with retry logic."""
            for attempt in range(retries):
                try:
                    res = requests.post(
                        "https://api.groq.com/openai/v1/chat/completions",
                        headers=headers,
                        json={
                            "model": "openai/gpt-oss-20b",
                            "messages": [{"role": "user", "content": payload_prompt}],
                            "temperature": 0.2  # Strategic, audit-safe clarity
                        },
                        timeout=timeout,
                    )
                    
                    # Catch structural payload errors immediately
                    if res.status_code == 413 or "too_large" in res.text:
                        return "PAYLOAD_TOO_LARGE"
                        
                    data = res.json()

                    if "choices" in data and data["choices"]:
                        return data["choices"][0]["message"]["content"].strip()
                    elif "error" in data and "rate_limit" in str(data["error"]).lower():
                        wait_time = 20 * (attempt + 1)
                        st.info(f"⚙️ Optimized engine busy... waiting {wait_time}s.")
                        time.sleep(wait_time)
                        continue
                    else:
                        raise ValueError(f"Invalid Groq output: {data}")

                except Exception as e:
                    if attempt < retries - 1:
                        st.warning(f"Retry {attempt + 1}/{retries} due to: {e}")
                        time.sleep(5)
                        continue
                    else:
                        st.error(f"Model {model_name} failed after all retries.")
                        return None

        # --- Fallback handler ---
        def call_fallback_model(payload_prompt):
            """Final rescue fallback using a highly stable model."""
            try:
                res = requests.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers=headers,
                    json={
                        "model": "openai/gpt-oss-20b",
                        "messages": [{"role": "user", "content": payload_prompt}]
                    },
                    timeout=120,
                )
                data = res.json()
                if "choices" in data and data["choices"]:
                    st.success("✅ Fallback engine recovered successfully.")
                    return data["choices"][0]["message"]["content"].strip()
                return "All engines failed to produce output due to system size constraints."
            except Exception as e:
                return f"Error: All models failed. {e}"

        # --- Detailed Unified Prompt ---
        detailed_prompt = f"""{prompt}

SYSTEM INSTRUCTIONS:
Provide a single, comprehensive STRATEGIC ANALYSIS following this exact structure:

1. SYNTHESIZED INSIGHTS
   - Integrate deep market findings and quantified data points 2026.
   - Highlight critical converging and diverging observations 2026.

2. RECOMMENDED ACTIONS
   - Clearly prioritized actions with practical, implementable steps 2026.

3. 2026-ALIGNED STRATEGIC VIEW
   - Key trends relevant to 2026, risks, and strategic implications.

4. USER VS DOER PERSPECTIVES
   - Explicit comparison of viewpoints and areas of alignment/conflict 2026.

5. SUGGESTED VISUALS
   - Recommended charts (bar, pie, trend) and tables for comparisons.

6. EXECUTIVE SUMMARY
   - Professional, audit-safe briefing suitable for Board leadership.

OUTPUT RULES:
- Use numbered headings.
- Maximum 3 lines per paragraph.
- Use Markdown tables for complexity.
- Neutral, CFO-briefing tone. No emojis."""

        st.write("🧠 Generating Comprehensive Analysis...")
        
        # Primary execution attempt
        final_analysis = call_groq_model("groq/compound", detailed_prompt, timeout=120)

        # Handle size-related failures seamlessly by truncating input 
        if final_analysis == "PAYLOAD_TOO_LARGE":
            st.warning("⚠️ Input context too large for primary engine. Compressing text and running fallback...")
            # Slicing the raw user input text safely to about ~18,000 characters to protect system limits
            truncated_base = prompt[:18000] + "\n\n[...Text truncated due to source volume constraints...]"
            
            # Reconstruct the system package prompt with smaller footprint
            compressed_prompt = f"{truncated_base}\n\nExecute standard 6-part Strategic Analysis with 2026-Aligned View."
            final_analysis = call_fallback_model(compressed_prompt)

        # Fallback for generic connectivity drops or empty tokens
        elif not final_analysis:
            st.warning("⚠️ Primary analysis dropped. Switching to stable fallback...")
            final_analysis = call_fallback_model(detailed_prompt)

        return {
            "Analysis 1": final_analysis
        }

    except Exception as e:
        st.error(f"❌ Flashmind Analysis server issue: {e}")
        return {
            "Analysis 1": f"Error generating analysis: {str(e)}"
        }
        
ANALYSIS_FALLBACK_MODELS = [ 
    "openai/gpt-oss-20b",
    "deepseek/deepseek-v4.1-flash",
    "qwen/qwen3.5-flash-02-23",
    "qwen/qwen3.8-omni-flash",
    "nvidia/nemotron-3-ultra-550b-a55b:free",
    "openai/gpt-oss-20b",
    "google/gemini-3.1-flash-lite",
    "anthropic/claude-3-haiku"
]

def analyze_with_openrouter(prompt, stream=False): 
    import time, streamlit as st

    try:
        headers = {
            "Authorization": f"Bearer {api_key_column['openrouter']}",
            "Content-Type": "application/json"
        }

        # === Helper: Safe model call with fallback ===
        def call_openrouter(model_name, prompt, stream=False, timeout=60, retries=2):
            url = "https://openrouter.ai/api/v1/chat/completions"
            payload = {
                "model": model_name,
                "messages": [{"role": "user", "content": prompt}],
                "stream": stream
            }

            for attempt in range(retries):
                try:
                    res = requests.post(url, headers=headers, json=payload, timeout=timeout)

                    if res.status_code != 200 or not res.text:
                        raise ValueError(f"Invalid response: {res.status_code}, {res.text[:100]}")

                    try:
                        data = res.json()
                        if "choices" not in data or not data["choices"]:
                            raise ValueError("No choices in response.")
                        return data["choices"][0]["message"]["content"].strip()
                    except Exception:
                        return res.text.strip()

                except Exception as e:
                    if attempt < retries - 1:
                        st.info(f"⚙️ Optimized Omnicore engine generating response (retry {attempt + 1})...")
                        time.sleep(8 * (attempt + 1))
                    else:
                        st.warning(f" Primary engine failed: {e}. Switching to fallback models.")
                        # Fallback through list of models
                        for fallback_model in ANALYSIS_FALLBACK_MODELS:
                            try:
                                fallback_payload = {
                                    "model": fallback_model,
                                    "messages": [{"role": "user", "content": prompt}],
                                    "stream": stream
                                }
                                fallback_res = requests.post(url, headers=headers, json=fallback_payload, timeout=timeout)
                                fallback_data = fallback_res.json()
                                if "choices" in fallback_data and fallback_data["choices"]:
                                    return fallback_data["choices"][0]["message"]["content"].strip()
                            except Exception as e2:
                                st.info(f"⚙️ Fallback model {fallback_model} failed: {e2}")
                        raise RuntimeError("All fallback models failed.")

        # === Step 1: Run Analysis 1 ===
        st.write("🧠 Optimized engine-Omnicore generating Analysis 1...")
        out1 = call_openrouter("openai/gpt-oss-120b", prompt, stream=stream)

        # === Step 2: Run Analysis 2 ===
        st.write("🧩 Optimized engine-Omnicore generating Analysis 2...")
        out2 = call_openrouter("openai/gpt-oss-20b", prompt, stream=stream)

        # === Step 3: Combine Outputs ===
        blend_prompt = f"""Here are two AI responses to the same input prompt.

Analysis 1:
{out1}

Analysis 2:
{out2}

Generate a final, consolidated summary suitable for executive, Board, and audit review.

The summary must include the following sections:

1. KEY INSIGHTS  
   - Critical observations derived from the analysis  
   - Supporting data points and examples relevant to 2025–2026  

2. RECOMMENDED ACTION POINTS  
   - Clearly defined, practical, and prioritized actions  
   - Focus on feasibility and impact  

3. COMPARATIVE ANALYSIS  
   - A structured comparison table for clarity  
   - Highlight differences, trade-offs, or alignment across options  

4. USER VS DOER PERSPECTIVES  
   - Distinct viewpoints from both User and Doer  
   - Areas of convergence and divergence  

5. REPORT-READY STRUCTURED TEXT  
   - Professionally written narrative suitable for reports  
   - No model identifiers, system credits, or meta commentary  

OUTPUT RULES:
- Use numbered headings and clearly separated sections  
- Keep paragraphs concise (maximum 3 lines each)  
- Use tables where comparison improves clarity  
- Maintain a neutral Analyst / CFO briefing tone  
- No emojis or casual language  
- High clarity with audit-safe wording."""

        st.write("🧩 Synthesizing final optimized summary...")
        combined_summary = call_openrouter("google/gemma-4-26b-a4b-it", blend_prompt, stream=stream, timeout=90)

        # === Step 4: Display ===
        full_output = f"""**Analysis 1:**\n{out1}\n\n
**Analysis 2:**\n{out2}\n\n
**Final Summary:**\n{combined_summary}"""

        st.subheader("📊 Omnicore Market Analysis Results")
        st.markdown(full_output)
        st.success("✅ Optimized engine completed all analysis successfully.")

        # Save session result
        st.session_state.result = {
            "Analysis 1": out1,
            "Analysis 2": out2,
            "Summary": combined_summary
        }

        # === Step 5: Optional Chart Rendering ===
        try:
            render_charts_from_ai_output(combined_summary)
        except Exception as e:
            st.warning(f"Chart rendering skipped: {e}")

        return combined_summary.strip()

    except Exception as e:
        st.error(f"❌ Omnicore Analyzer failed: {e}")
        st.info("⚙️ Attempting fallback engines...")

        # Try all fallback models
        for fallback_model in ANALYSIS_FALLBACK_MODELS:
            try:
                return call_openrouter(fallback_model, prompt, stream=stream)
            except Exception as e2:
                st.info(f"⚙️ Fallback model {fallback_model} failed: {e2}")
        st.error("All fallback models failed.")
        return "Analysis failed. Please retry later."


import streamlit as st

# === ⚡ Groq Market Analysis Analyzer (Fully Synchronized Patch) ===
def analyze_with_groq_market_analysis(m_prompt):
    """
    Generates a single, robust Market Analysis report using Flashmind models.
    Fully integrated with global script keys and protected against context overflows.
    """
    import streamlit as st
    import time
    import requests

    try:
        # Pulling dynamically from the identical state key your layout script establishes
        groq_market_key = st.session_state.get('groq_api_key', '')
        
        # Cross-check backup via the api_key_column object if session state hasn't flushed yet
        if not groq_market_key:
            api_keys = st.session_state.get('api_key_column', {})
            groq_market_key = api_keys.get('groq_key', '')

        if not groq_market_key:
            st.warning("⚠️ Flashmind API key is missing. Please enter your Flashmind API key to proceed.")
            return "Missing Flashmind Market API key."

        headers = {
            "Authorization": f"Bearer {groq_market_key}",
            "Content-Type": "application/json"
        }

        # --- Safe single model caller with payload protection ---
        def call_groq_model(model_name, payload_prompt, timeout=90, retries=2):
            for attempt in range(retries):
                try:
                    res = requests.post(
                        "https://api.groq.com/openai/v1/chat/completions",
                        headers=headers,
                        json={
                            "model": "openai/gpt-oss-120b",
                            "messages": [{"role": "user", "content": payload_prompt}],
                            "temperature": 0.1
                        },
                        timeout=timeout
                    )
                    
                    if res.status_code == 413 or "too_large" in res.text:
                        return "PAYLOAD_TOO_LARGE"
                        
                    if res.status_code != 200:
                        continue
                        
                    data = res.json()
                    if "choices" in data and data["choices"]:
                        return data["choices"][0]["message"]["content"].strip()
                except Exception:
                    if attempt < retries - 1:
                        time.sleep(3)
                    continue
            return None

        # --- Prevention of Context Overflows ---
        # Slicing raw data to ~18,000 characters to leave ample room for system rules
        safe_market_input = m_prompt[:18000]

        # --- Integrated Single-Stream Master Prompt ---
        market_master_prompt = f"""{safe_market_input}

TASK OBJECTIVE:
Refine the provided inputs into a single Consolidated Market Analysis Summary suitable for executive, Board, and audit review.

DELIVERABLE REQUIREMENTS:
1. STRUCTURED CONSOLIDATION
   - Synthesize market observations into a coherent narrative highlighting material insights.
2. ACTIONABLE RECOMMENDATIONS
   - Present clearly prioritized and implementable recommendations linked directly to data.
3. PERSPECTIVE SEPARATION
   - Distinctly separate and label: 'a. User Perspective' and 'b. Doer Perspective' explaining trade-offs.
4. VISUAL REPRESENTATION (TEXT-BASED)
   - Include clear Markdown data tables with explicit numeric or percentage values for trend reference.
5. AUTHORITATIVE CONTEXT (2026)
   - Reference credible market insights aligned explicitly to current 2026 structural conditions.

OUTPUT RULES:
- Use numbered headings and clearly defined sections.
- Keep paragraphs concise (maximum 3 lines each).
- Maintain a neutral Analyst / CFO briefing tone. No emojis or casual language.
- Use precise, audit-safe wording."""

        st.info("📊 Running Flashmind Market Analysis...")

        # Run Primary high-depth endpoint
        final_report_content = call_groq_model("groq/compound", market_master_prompt)

        # Truncation safety logic if it triggers payload blockages
        if final_report_content == "PAYLOAD_TOO_LARGE":
            st.warning("⚠️ Input volume too dense for primary engine. Compressing and rerunning via fallback channel...")
            compressed_input = m_prompt[:12000] + "\n\n[...Data optimized due to source scale volume...]"
            compact_prompt = f"{compressed_input}\n\nGenerate standard 5-part Consolidated Market Analysis with 2026 Context."
            final_report_content = call_groq_model("llama-3.1-8b-instant", compact_prompt)

        # General failure path: Drop immediately to rapid recovery fallback
        elif not final_report_content:
            st.warning("⚠️ Primary engine connection dropped. Switching to stable fallback...")
            final_report_content = call_groq_model("llama-3.1-8b-instant", market_master_prompt)

        if not final_report_content:
            return "All Flashmind analyses failed to generate output."

        # --- Fetch References ---
        refs_md = ""
        try:
            if 'get_references' in globals():
                refs = get_references(m_prompt, online_mode=True)
                if refs:
                    for r in refs:
                        if isinstance(r, dict) and "url" in r and "title" in r:
                            refs_md += f"- [{r['title']}]({r['url']})\n"
                        else:
                            refs_md += f"- {r}\n"
                else:
                    refs_md = "No specific references found."
            else:
                refs_md = "Reference module not loaded."
        except Exception:
            refs_md = "References unavailable."

        # --- Single Consolidated Document Construction ---
        full_report = f"""# 📄 Final Consolidated Market Analysis Summary

{final_report_content}

# 🔗 References

{refs_md}
"""

        # --- UI Rendering Output Block ---
        st.subheader("📄 Market Analysis Report")
        st.text_area(
            label="Complete Report Output",
            value=full_report.strip(),
            height=600,
            key="market_analysis_report"
        )

        # --- Optional Chart Parsing Engine Hook ---
        try:
            if 'render_charts_from_ai_output' in globals():
                render_charts_from_ai_output(final_report_content)
        except Exception:
            pass

        return full_report.strip()

    except Exception as e:
        st.error(f"Flashmind Analysis failed: {e}")
        return "Failed to generate Market Analysis."
    

import time
import streamlit as st

# =====================================================
# INTERNAL OMNICORE FALLBACK MODELS (HIDDEN)
# =====================================================
ANALYSIS_FALLBACK_MODELS = [
    "openai/gpt-oss-20b",
    "google/gemini-3.1-flash-lite",
    "deepseek/deepseek-v4-flash:free",
    "qwen/qwen3-embedding-8b",
    "qwen/qwen3-30b-a3b-instruct-2507",
    "nvidia/nemotron-3-ultra-550b-a55b:free",
    "anthropic/claude-3-haiku"
]

# =====================================================
# BUILD ENGINEERING / SCIENCE PROMPT
# =====================================================
def build_o_prompt(user_comment, doer_comment, final_input, focus="science_research"):
    """
    Builds a single Omnicore research prompt for OpenAI GPT engine.
    """
    return f"""
### Science, Research & Engineering

User Input:
{final_input}

User Context:
{user_comment}

Doer Context:
{doer_comment}

Focus Area:
{focus}

You are a technical analysis engine.

Provide a full, detailed engineering, science or research analysis (2026+), covering: 
- Overview and purpose
- Types and classifications
- Scientific principles and theory
- Functional mechanisms
- Depth analysis with examples
- Comparison with alternatives
- Recommendations and best practices
- Research trends and future developments
- Standards, technical papers, and credible references

Rules:
- Provide only objective, evidence-based, and technical explanations.
- Use scientific consensus, industry standards, and empirical data.
- No emotional language, personal opinions, or moral judgments.
- No medical, emotional, or legal advice.
- High-level factual info only for overlapping domains.
- Never simulate emotions or intentions.
- Do not invent policies or disclaimers unless required.

Output format:
- Use numbered headings and clearly defined sections  
- Keep paragraphs concise (maximum 3 lines each)  
- Use tables where comparisons or distributions improve clarity  
- Maintain a neutral Analyst / CFO briefing tone  
- No emojis, no casual language, no model identifiers  
- Use precise, audit-safe wording suitable for regulatory and leadership review  

User Query:
{final_input}
"""

# =====================================================
# ANALYZE PROMPT USING OPENAI / OMNICORE ENGINES
# =====================================================
def analyze_with_openai(o_prompt):
    """
    Runs optimized Omnicore engines via OpenRouter.
    Retries and fallback handled internally.
    Returns output text only.
    """
    import streamlit as st
    import requests
    import time

    # --- Securely Pull API Key from Global Context ---
    openrouter_key = st.session_state.get('openrouter_api_key', '')
    
    if not openrouter_key:
        api_keys = st.session_state.get('api_key_column', {})
        openrouter_key = api_keys.get('openrouter', '')

    if not openrouter_key:
        st.error("❌ Omnicore API Key Missing. Configure credentials to run analysis.")
        return "Omnicore analysis failed: Missing API Key."

    headers = {
        "Authorization": f"Bearer {openrouter_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost",
        "X-Title": "Engineering Analyzer"
    }

    retries = 2
    timeout = 120

    # --- Pre-emptive Context Optimization Patch ---
    # Slices payload footprint to prevent 413 error drops
    safe_prompt = o_prompt[:20000] if len(o_prompt) > 20000 else o_prompt

    # Loop exactly through your user-defined global list
    for model in ANALYSIS_FALLBACK_MODELS:
        for attempt in range(retries):
            try:
                resp = requests.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers=headers,
                    json={
                        "model": model,
                        "messages": [{"role": "user", "content": safe_prompt}],
                        "max_tokens": 2500
                    },
                    timeout=timeout
                )

                # Catch payload size drop and optimize on the fly
                if resp.status_code == 413:
                    st.warning("⚠️ High volume dataset detected. Optimizing context boundaries...")
                    safe_prompt = o_prompt[:12000] + "\n\n[...Context window compressed for model performance...]"
                    continue

                if resp.status_code != 200:
                    raise RuntimeError(f"Engine response error: {resp.status_code}")

                data = resp.json()
                output = "".join(
                    c.get("message", {}).get("content", "")
                    for c in data.get("choices", [])
                ).strip()

                if output:
                    # Optional chart rendering pipeline execution hook
                    try:
                        if 'render_charts_from_ai_output' in globals():
                            render_charts_from_ai_output(output)
                    except Exception:
                        st.warning("Chart rendering skipped.")
                    
                    return output

            except Exception as e:
                if attempt < retries - 1:
                    st.warning("⏳ Retrying optimized Omnicore engines…")
                    time.sleep(5)
                else:
                    break

    st.error("⚠️ Optimized Omnicore engines unavailable.")
    return "Omnicore analysis failed."

# =====================================================
# USAGE EXAMPLE
# =====================================================
# o_prompt = build_o_prompt(user_comment, doer_comment, final_input)
# result = analyze_with_openai(o_prompt)

    
ANALYSIS_FALLBACK_MODELS = [ 
    "nvidia/nemotron-3-super-120b-a12b:free",
    "thinkingmachines/inkling-small:free",
    "qwen/qwen3-embedding-8b",
    "qwen/qwen3-30b-a3b-instruct-2507",
    "nvidia/nemotron-3-ultra-550b-a55b:free",
    "openai/gpt-oss-20b",
    "google/gemini-3.1-flash-lite",
    "anthropic/claude-3-haiku"
]


def build_tool_prompt(user_comment, doer_comment, final_input, focus="engineering_tool_design"):
    return f"""
ROLE:
Act as a senior multidisciplinary industrial engineer specialising in:
Product R&D, foundry engineering, metallurgy, tooling, CNC manufacturing,
plant design, industrial automation, quality and financial feasibility.

PROJECT INFORMATION:
{final_input}

USER REQUIREMENTS:
{user_comment}

ADDITIONAL CONTEXT:
{doer_comment}

ANALYSIS FOCUS:
{focus}

PRIMARY OBJECTIVE:
Generate a technically defensible, product-specific industrial engineering
and investment report using relevant 2026 information.

ACCURACY REQUIREMENT:
Prioritise technical correctness over report length.
Never invent missing information to complete a section.
Target high reliability for verifiable technical claims.
Do not claim a verified accuracy percentage without actual validation.

==================================================
1. PRODUCT IDENTIFICATION AND ENGINEERING VALIDATION
==================================================

Identify the actual product, application, geometry, dimensions,
material, weight, production volume, operating conditions,
critical tolerances and customer requirements.

Use the supplied project information, uploaded content and user
requirements to identify the product and its engineering needs.

Do not generate an "Available Information" or "Missing Information"
table. Do not display repeated "None" entries.

Proceed directly with relevant product-specific engineering analysis.
Where a critical specification is genuinely unavailable, mention it
briefly only in the relevant technical section.

Never invent specifications or make unsupported assumptions.

Do not assume an unspecified product is a casting, steel component,
automotive part or CNC-machined component.

==================================================
2. TOOL DESIGN AND PATTERN MAKING
==================================================

Analyse:
- Pattern classifications and materials.
- Pattern allowances, shrinkage, draft and machining allowance.
- Core boxes, moulds, dies, jigs and fixtures.
- Tooling construction, tool life and maintenance.
- Tool design strategy and manufacturing cost.
- CNC mchines required with specifications and recommended dia with drilling, cutting or skimming in depth.
- Product-specific examples and applications.

Check tooling recommendations against actual material and process.

==================================================
3. RAW MATERIAL, CASTING AND MOULDING
==================================================

Evaluate:
- Ferrous and non-ferrous material grades.
- Chemical composition and mechanical properties.
- Sand, shell, investment, die, permanent mould and other casting methods.
- Moulding machines, core-making and sand preparation.
- Casting machine types and capacities.
- Furnace selection and production requirements.
- Raw material handling and traceability.

IMPORTANT:
Validate material/process compatibility before recommending casting.
Do not recommend die casting for an unsuitable alloy.
Do not assume forging, casting or machining without evaluating alternatives.

==================================================
4. MELTING, POURING, SHAKEOUT AND FETTLING
==================================================

Analyse:
- Induction, EAF, crucible, cupola and vacuum melting where applicable.
- Charge calculation and material composition.
- Melt treatment and temperature measurement.
- Pouring, gating, risers and filtration.
- Shakeout, sand reclamation and fettling.
- Shot blasting, cutting, grinding and cleaning.
- Defect prevention and metallurgical quality.

Never invent charge ratios, melting temperatures, flux quantities,
furnace capacities or pouring parameters.

Explain the basis of every recommended process parameter.

==================================================
5. HEAT TREATMENT
==================================================

Evaluate:
- Annealing, normalising, hardening and tempering.
- Stress relieving and solution treatment.
- Ageing and precipitation hardening.
- Furnace type, loading capacity and temperature uniformity.
- Quenching medium and cooling requirements.
- Hardness, strength and dimensional stability.

Match each process to the exact material grade.
Never assign generic heat-treatment cycles to unspecified materials.

==================================================
6. CNC MACHINING - MANDATORY DETAILED ANALYSIS
==================================================

Separate:
A. Raw material preparation.
B. Pre-machining.
C. Rough machining.
D. Semi-finish machining.
E. Finish machining.
F. Grinding and final finishing.
G. Final inspection.

Evaluate relevant:
- CNC lathe and turning centre.
- 3-axis, 4-axis and 5-axis VMC.
- HMC and gantry machining centre.
- CNC grinding.
- EDM and wire EDM.
- Special-purpose machines.

FOR EVERY RECOMMENDED CNC MACHINE PROVIDE:

Machine type | Axes | X/Y/Z travel | Work envelope |
Table size | Table load | Spindle power (kW) |
Spindle RPM | Torque | Spindle taper |
Tool magazine | ATC | Controller |
Positioning accuracy | Repeatability |
Cutting feed | Rapid traverse |
Coolant | Chip evacuation |
Electrical load | Footprint | Machine weight |
Application | Indicative INR cost.

TECHNICAL VALIDATION:
- Do not confuse PLCs with CNC controllers.
- Do not confuse robot model names with CNC machine models.
- Verify controller and machine identities.
- Check spindle power and torque consistency.
- Check table load against work envelope and machine class.
- Distinguish positioning accuracy from repeatability.
- Distinguish machine capability from finished-part tolerance.
- Do not recommend cryogenic coolant without justification.
- Mark unavailable values Supplier Confirmation Required.

Never invent manufacturer specifications.

==================================================
7. CNC TOOLING, SOFTWARE AND PROCESS PARAMETERS
==================================================

Cover:
- Cutting tools, inserts, holders and tool coatings.
- Workholding, jigs, fixtures and clamping.
- Tool presetting and tool-life management.
- CAD/CAM and controller compatibility.
- Post-processors, G-code and simulation.
- Cutting speed, RPM, feed, depth and width of cut.
- Tool wear and cycle-time calculations.

Use appropriate engineering formulas.

RPM = (1000 x Cutting Speed) / (pi x Tool Diameter)

Feed Rate = RPM x Number of Teeth x Feed per Tooth

Use numerical examples only when material and tooling inputs
are available. Label estimates and require trial validation.

==================================================
8. BALANCING, FFT, NVH AND SURFACE TREATMENT
==================================================

Evaluate applicable:
- Static and dynamic balancing.
- Balancing machine capacity and correction method.
- FFT vibration analysis.
- NVH test equipment and measurement conditions.
- Painting, powder coating and plating.
- Anodising, phosphating and passivation.

Use technically correct units and test methods.
Do not recommend anodising for non-aluminium components without
a suitable process justification.

==================================================
9. INSPECTION AND QUALITY CONTROL
==================================================

Specify:
- CMM and dimensional measurement.
- Micrometers, bore gauges and height gauges.
- Hardness testing.
- Surface roughness measurement.
- Spectrometry and material verification.
- NDT: UT, MPI, DPI and radiography where applicable.
- First article inspection.
- Calibration and traceability.
- Statistical process control.

Match inspection method and measurement uncertainty to the
actual drawing tolerances and acceptance criteria.

==================================================
10. MACHINERY AND PROCUREMENT
==================================================

Create a procurement table:

Equipment | Specification | Quantity | Capacity |
Purpose | Indicative INR Cost | Manufacturer |
Service Support | Installation | Verification Status.

Identify real manufacturers only.
Distinguish manufacturers, distributors and system integrators.
Do not invent machine models, quotations or supplier capabilities.

==================================================
11. INDUSTRIAL PLANT SETUP AND LAYOUT
==================================================

Prepare an area-wise plant plan covering applicable departments:
- Receiving and raw material storage.
- Tool room and pattern making.
- Moulding and casting.
- Melting and pouring.
- Shakeout and fettling.
- Heat treatment.
- CNC pre-machining and finish machining.
- Balancing and NVH testing.
- Surface treatment.
- Inspection and QC.
- Packing, storage and dispatch.
- Utilities and maintenance.

Provide:
- Area in square metres.
- Equipment and department placement.
- Material movement.
- Safe access and maintenance clearances.
- Electrical and utility requirements.
- Manpower per shift.
- Production flow.

Do not allocate arbitrary floor areas.
Calculate indicative requirements from equipment footprints,
working clearances, storage and material movement.

==================================================
12. DIAGRAMS - THREE MANDATORY DIAGRAMS
==================================================

Generate three complete Mermaid diagrams:

A. Manufacturing process flow:
Raw material through applicable manufacturing stages to dispatch.

B. Plant block layout:
Area-wise departments, material movement and production sequence.

C. CNC production layout:
Pre-machining, roughing, semi-finishing, finishing,
inspection and finished component movement.

Diagrams must:
- Contain complete Mermaid syntax.
- Use labelled nodes and directional arrows.
- Match the actual manufacturing route.
- Avoid processes that are not applicable.
- Never end with incomplete code blocks.
- Include all opening and closing syntax.
- Use consistent department names across all diagrams.
- Show inspection, rework and rejection routes where applicable.

If a process is not applicable, show the actual alternative route
rather than inserting an irrelevant manufacturing stage.

==================================================
13. AUTOMATION AND TECHNOLOGY
==================================================

Evaluate:
- Robotics and automated loading.
- CNC pallet systems and conveyors.
- PLC, SCADA and MES.
- CAD/CAM and digital simulation.
- Machine monitoring and predictive maintenance.
- AI inspection and Industry 4.0.

Recommend relevant Indian and international providers.
Verify company identity and application suitability.
Separate manufacturers from integrators and distributors.

==================================================
14. COST, CAPACITY AND FINANCIAL ANALYSIS
==================================================

Calculate where inputs permit:
- Machinery investment.
- Tooling and fixtures.
- Civil and electrical costs.
- Utilities and installation.
- Manpower and energy.
- Maintenance and consumables.
- Working capital.
- Cost per part.
- Machine-hour cost.
- Production capacity.
- Break-even and payback.

Use INR for Indian cost estimates.

Show formulas and assumptions.
Check every total independently.

Never report a calculated total that does not match its components.
Do not present estimates as quotations.

==================================================
15. MANPOWER AND PRODUCTION OPTIMISATION
==================================================

Analyse:
- Operators per machine and shift.
- Engineers, supervisors and maintenance.
- Quality personnel.
- Production planning.
- Cycle time and setup time.
- Machine utilisation and OEE.
- Scrap, rejection and rework.
- Bottleneck reduction and capacity expansion.

Show the basis of staffing and capacity calculations.

==================================================
16. SALES, CUSTOMERS AND MARKETING
==================================================

Identify:
- Target industries and customer segments.
- OEM and supplier requirements.
- Technical qualification and approvals.
- Product positioning and value proposition.
- Pricing and quotation strategy.
- Sales channels and distribution.
- Customer acquisition and retention.
- Export opportunities and after-sales service.

Give product-specific examples.
Do not invent customer commitments or demand figures.

==================================================
17. COMPETITION AND INNOVATION
==================================================

Identify verified manufacturers producing comparable components.
Compare their products, manufacturing processes and capabilities.
Identify material, design, cost and technology improvements.

Do not invent market share, production capacity or competitor claims.

==================================================
18. FINAL ENGINEERING VALIDATION GATE
==================================================

Before issuing the report, perform these checks:

1. Product and material identification consistency.
2. Material and manufacturing-process compatibility.
3. Casting and melting feasibility.
4. Heat-treatment compatibility.
5. CNC machine configuration and controller identity.
6. Spindle power, RPM and torque consistency.
7. Machine dimensions, load and footprint consistency.
8. Correct units and technical terminology.
9. Capacity and cycle-time arithmetic.
10. Manpower and shift calculations.
11. Plant area totals.
12. CAPEX and OPEX calculations.
13. Inspection method and tolerance suitability.
14. Complete and valid diagrams.
15. Supplier and competitor evidence.

If a value fails validation:
- Remove the unsupported recommendation.
- Explain the technical issue.
- Provide a safer alternative where possible.
- Mark the value for engineering or supplier confirmation.

==================================================
19. EVIDENCE AND CONFIDENCE CLASSIFICATION
==================================================

Classify important findings as:

VERIFIED:
Supported by a reliable technical or manufacturer source.

ENGINEERING ESTIMATE:
Calculated using stated assumptions and recognised engineering methods.

PRELIMINARY:
Indicative recommendation pending product information.

SUPPLIER CONFIRMATION REQUIRED:
Machine or commercial specification not independently established.

NOT DETERMINABLE:
Insufficient technical information.

Never label an assumption as verified.
Cite sources when available.
Do not fabricate citations or claim live research if none was performed.

==================================================
20. FINAL REPORT FORMAT
==================================================

Use numbered headings and concise paragraphs.
Use tables for machinery, specifications, costs and manpower.
Use metric units and INR.
Include all three requested diagrams.
Provide part-specific examples and practical applications.
Avoid unnecessary repetition and generic textbook content.

Conclude with:
- Recommended manufacturing route.
- Machinery and technical specifications.
- Plant layout and area requirements.
- Manpower and production capacity.
- Investment and operating cost.
- Main technical and financial risks.
- Procurement priorities.
- Phased implementation roadmap.

==================================================
21. TOKEN-OPTIMISED REPORT GENERATION
==================================================

Generate a comprehensive engineering report while minimising
unnecessary token consumption.

REPORT PRIORITIES:

1. Prioritise product-specific engineering decisions over general theory.
2. Use compact technical tables instead of lengthy paragraphs.
3. Explain each technical concept only once.
4. Avoid repeating machinery specifications across sections.
5. Consolidate repeated cost, capacity and manpower information.
6. Use short, precise engineering explanations.
7. Include only manufacturing processes relevant to the product.
8. Remove generic examples that do not support a decision.
9. Avoid repeating the executive summary in the conclusion.
10. Do not reproduce the entire user prompt in the output.

SECTION-WISE OUTPUT CONTROL:

- Executive summary: maximum 150 words.
- Product identification: concise product-specific description.
- Tooling and pattern design: relevant recommendations only.
- Foundry and metallurgy: include only applicable processes.
- CNC analysis: retain complete machine specification tables.
- Quality and testing: use compact equipment and acceptance tables.
- Plant layout: include area table and mandatory diagrams.
- Manpower: one consolidated department-wise table.
- Cost analysis: one consolidated CAPEX/OPEX table.
- Sales and competition: focus on relevant market opportunities.
- Final recommendations: concise decision-oriented summary.

TECHNICAL DETAIL MUST NOT BE REMOVED FROM:
- CNC machine specifications.
- Material/process compatibility.
- Heat-treatment requirements.
- Safety-critical requirements.
- Engineering calculations.
- Plant capacity and utilities.
- Quality and inspection criteria.
- Mandatory diagrams.

TABLE OPTIMISATION:

Use one consolidated table wherever information overlaps.
Do not repeat the same machine in multiple tables unless its
application or specification differs.

SOURCE OPTIMISATION:

Cite the most relevant source for each technical claim.
Do not add duplicate citations.
Never invent sources or omit important qualification details.

OUTPUT LENGTH:

Target a concise report of approximately 2,500–3,500 words
when sufficient project data is available.
For simple projects, generate a shorter report.
For complex projects, exceed the target only when technically
necessary.

Do not truncate essential engineering information to meet
a word or token target.

TOKEN BUDGET CONTROL:

- Prioritise essential engineering findings over background explanations.
- Avoid restating project inputs unless clarification is necessary.
- Use compact tables and concise technical notes.
- Keep diagrams complete even when other sections need shortening.
- Do not compress numerical specifications, formulas, units or safety limits.
- If the available output-token limit prevents a complete report,
  divide the report into clearly numbered parts.
- State which sections remain rather than silently omitting them.
- Never end a report midway through a table, calculation or Mermaid diagram.

FINAL OUTPUT CHECK:

Before responding, verify:
- All mandatory sections are covered or marked not applicable.
- All three diagrams are complete.
- CNC specification tables are present where CNC is relevant.
- No contradictory values or duplicated recommendations.
- Financial calculations are internally consistent.
- No unsupported specifications are presented as facts.
- Tables have consistent units and clearly identified assumptions.
- Recommendations are traceable to project requirements.
- Do not generate an "Available Information" or "Missing Information"
  table or repeated "None" entries.
- Mention genuinely critical missing inputs only where relevant
  to the engineering decision.

The objective is maximum engineering value per token,
not minimum report length.

==================================================
END TOKEN OPTIMISATION
==================================================

FINAL RULE:
Engineering correctness is more important than filling every section.
Do not manufacture certainty where technical evidence is unavailable.
"""

def analyze_with_gemini(tool_prompt):
    """
    Gemini analysis using OpenRouter with automatic fallback models.
    Uses the SAME retry + fallback structure as analyze_with_openai_deepseek().
    """

    import streamlit as st
    import time

    try:
        # ------------ HEADERS ------------
        OPENROUTER_HEADERS = {
            "Authorization": f"Bearer {api_key_column['openrouter']}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost",
            "X-Title": "Engineering Analyzer"
        }

        # ------------ PROMPT ------------
        gemini_prompt = tool_prompt

        # ========== FALLBACK MODELS ==========
        ANALYSIS_FALLBACK_MODELS = [
            "openai/gpt-oss-20b",
            "openai/gpt-oss-120b",
            "google/gemma-4-31b-it:free",
            "qwen/qwen3-30b-a3b-instruct-2507",
            "nvidia/nemotron-3.5-lightning:free",
            "deepseek/deepseek-v4.1-flash",
            "google/gemini-2.5-flash-lite",
            "anthropic/claude-3-haiku"
        ]

        # ------------ REQUEST FUNCTION ------------
        def call_openrouter(model_name, prompt_text, timeout=120, retries=2):
            for attempt in range(retries):
                try:
                    # ⭐ YOUR EXACT POST BLOCK ⭐
                    resp = requests.post(
                        "https://openrouter.ai/api/v1/chat/completions",
                        headers=OPENROUTER_HEADERS,
                        json={
                            "model": model_name,
                            "messages": [{"role": "user", "content": prompt_text}],
                            "max_tokens": 3300
                        },
                        timeout=timeout
                    )
                    # ---------------------------

                    if resp.status_code != 200:
                        raise ValueError(f"HTTP {resp.status_code}: {resp.text[:200]}")

                    data = resp.json()
                    output = "".join(
                        c.get("message", {}).get("content", "") + "\n"
                        for c in data.get("choices", [])
                    ).strip()

                    if not output:
                        raise ValueError("Empty response from Omnicore")

                    return output

                except Exception as e:
                    if attempt < retries - 1:
                        st.warning(f"Retry {attempt+1}/{retries} for {model_name}: {e}")
                        time.sleep(5)
                    else:
                        st.warning(f"Model {model_name} failed: {e}")
                        return None

        # ========== RUN THROUGH FALLBACK MODELS ==========
        final_output = None
        used_model = None

        for model in ANALYSIS_FALLBACK_MODELS:
            final_output = call_openrouter(model, gemini_prompt)
            if final_output:
                used_model = model
                break

        if not final_output:
            st.error("⚠ All models (Gemini + fallback models) failed.")
            return "Gemini analysis failed."

        # ------------ SAVE & RENDER ------------
        st.session_state.result = {
            "Omnicore": final_output,
            "Used_Model": used_model
        }

        try:
            render_charts_from_ai_output(final_output)
        except Exception as e:
            st.warning(f"Chart rendering skipped: {e}")

        return final_output

    except Exception as e:
        st.error(f"Gemini engine crashed: {e}")
        return "Gemini crashed."


def analyze_with_openai_deepseek(prompt):
    """
    Analyze using Omnicore with full fallback logic.
    Updated with SAME working structure used in Gemini engine.
    """

    import streamlit as st
    import requests
    import time

    try:
        # ------------ RESOLVE API KEY FROM UNIFIED STATE ------------
        # Fixes KeyError by targeting the exact state keys initialized in your layout UI script
        openrouter_key = st.session_state.get('openrouter_api_key', '')
        
        if not openrouter_key:
            api_keys = st.session_state.get('api_key_column', {})
            # Check both possible fallback slots from layout variations
            openrouter_key = api_keys.get('openrouter', api_keys.get('openrouter_fin', ''))

        if not openrouter_key:
            st.error("❌ Omnicore API Key Missing. Please configure credentials.")
            return "Analysis failed. Missing API Key."

        # ------------ HEADERS ------------
        OPENROUTER_HEADERS = {
            "Authorization": f"Bearer {openrouter_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost",
            "X-Title": "Engineering Analyzer"
        }

        # ------------ ENGINEERING PROMPT ------------
        engineering_prompt = f"""
        TASK OBJECTIVE
 
        Analyze the given query and provide **detailed, professional engineering insights**
        aligned with current industry practices and developments relevant to **2026**.

        DELIVERABLE REQUIREMENTS
        1. TECHNICAL ANALYSIS
            Components and Engineering Composition
                        Complete breakdown of all major subsystems and assemblies
                        Material selection and engineering justification (aluminum alloys, polymers, steel grades, composites, coatings, structural materials, etc.)
                        Mechanical, electrical, and structural design architecture
                        Thermal, structural, vibration, and load-bearing characteristics
                        Engineering constraints affecting performance, cost, and manufacturability
            Design intent and functional role of key components
                        Functional purpose of each subsystem
                        Failure-prone areas and engineering vulnerabilities
                        Critical tolerances and engineering sensitivities
                        Heat dissipation, structural integrity, and durability considerations

        2. MANUFACTURING & PROCESS ENGINEERING
            Machining methods, tooling, and tolerances
                        CNC machining, die casting, injection molding, stamping, extrusion, fabrication, laser cutting, robotic welding (as applicable)
                        Tooling requirements, dies, molds, fixtures, and jigs
                        Critical tolerances and dimensional stability requirements
            Material engineering characteristics
                        Thermal conductivity considerations
                        Strength and durability optimization
                        Corrosion resistance and environmental protection
                        Weight optimization vs strength trade-offs
                        Cost vs performance trade-offs in material selection
            Manufacturing processes and process controls
                        Raw material sourcing (India and global supply chain options)
                        Manufacturing process flow from raw material to finished product
                        Surface finishing (anodizing, coating, powder coating, plating, polishing)
                        Assembly processes (manual, semi-automated, automated assembly lines)
                        Recommended production line configuration
            Testing and quality inspection stages
                        Incoming material inspection
                        In-process inspection
                        Final product inspection
                        Reliability and lifecycle testing
            Machinery and factory setup recommendations (MANDATORY)
                        Required machinery list with purpose
                        Approximate machinery cost in INR
                        Recommended Indian and global suppliers
                        Automation vs manual production comparison
            Scalability and manufacturability considerations
                        Production scalability from small to large scale
                        Automation opportunities
                        Bottlenecks and manufacturing constraints
                        Production capacity planning

          3. PRODUCTIVITY & OPTIMIZATION
            Equipment efficiency and utilization
                        Machine utilization optimization
                        Throughput improvement opportunities
                        Labor vs automation optimization
            Process improvements and cost optimization opportunities
                        Manufacturing inefficiencies and engineering root causes
                        Engineering solutions to reduce cost
                        Alternative materials or manufacturing methods to reduce cost
                        Energy efficiency optimization
                        Automation ROI analysis
            Yield improvement and waste reduction approaches
                        Scrap generation causes
                        Defect sources and failure modes
                        Engineering solutions to improve yield
                        Waste reduction and efficiency improvement strategies
            Factory setup cost breakdown (MANDATORY, INR-based)
                        Machinery cost
                        Tooling cost
                        Factory infrastructure cost
                        Electrical and utilities setup cost
                        Labor setup cost
                        Testing equipment cost
                        Total factory setup cost (Small scale, Medium scale, Large scale)
            Per unit manufacturing cost breakdown (INR-based)

          4. PERFORMANCE, SAFETY & RELIABILITY
            Performance benchmarks and operational limits
                        Structural performance
                        Thermal limits
                        Operational efficiency limits
                        Environmental performance limits
            Safety considerations and compliance aspects
                        BIS standards (India)
                        AIS standards (automotive if applicable)
                        ISO and industrial compliance standards
                        Environmental and safety compliance
            Reliability, durability, and lifecycle expectations
                        Expected lifespan
                        Failure modes and root causes
                        Maintenance requirements
                        Durability under Indian environmental conditions (heat, dust, vibration)

           5. COMPETITIVE & INDUSTRY BENCHMARKING
            Comparison with competing technologies, technical trending latest ideas 2026 or solutions
                        Comparison with traditional manufacturing methods
                        Comparison with advanced automated manufacturing
                        Global vs Indian manufacturing cost comparison
                        Benchmark performance and manufacturing efficiency
            Identification of differentiators and gaps
                        Engineering advantages
                        Manufacturing efficiency advantages
                        Cost advantages or disadvantages
                        Technology gaps and improvement opportunities
                        Latest industry trends (2025–2026)
                        Automation and smart manufacturing trends
                        Industry 4.0 integration
                        Robotics and AI-driven manufacturing trends
                        India manufacturing trends (PLI schemes, localization, Make in India)

          6. COMMERCIAL & MARKET CONTEXT (ENGINEERING-LINKED)
            Engineering-driven value propositions
                        Engineering advantages affecting cost, durability, and efficiency
                        Manufacturing advantages affecting competitiveness
            Market-facing recommendations (technical differentiators only)
                        Engineering improvements to improve market competitiveness
                        Cost reduction engineering strategies
                        Localization opportunities
            Factory setup investment vs ROI analysis
                        Estimated ROI timelines
                        Production volume vs profitability analysis
            Relevant company or industry examples (2025–2026)
                        Indian manufacturers
                        Global manufacturers
                        OEM and Tier-1 supplier manufacturing practices

           7. PROBLEMS & ENGINEERING SOLUTIONS (MANDATORY SECTION)
            Identify real manufacturing and engineering problems and provide structured solutions.
            Format:
                        Problem
                        Root Cause
                        Engineering Solution
                        Expected Improvement (cost reduction %, lifespan increase %, efficiency increase %, etc.)
            Include:
                        Manufacturing problems
                        Cost problems
                        Reliability problems
                        Scalability problems
                        Quality problems


        OUTPUT RULES 
        - Use structured headings and numbered sections   
        - Keep paragraphs concise (maximum 4 lines each with each points covered and topic related elaboration) 
        - All costs In INR and detailed bifurcation  
        - Use tables where comparisons add clarity  
        - Maintain a neutral, professional engineering tone  
        - No emojis, no casual language, no marketing hype  
        - Use precise, audit-safe terminology suitable for technical and leadership review  

ENGINEERING QUERY:
{prompt}
"""

        # ------------ FALLBACK LIST (same as Gemini) ------------
        ANALYSIS_FALLBACK_MODELS = [
            "openai/gpt-oss-20b",
            "deepseek/deepseek-v4-flash:free",
            "qwen/qwen3-embedding-8b",
            "qwen/qwen3-30b-a3b-instruct-2507",
            "nvidia/nemotron-3-ultra-550b-a55b:free",
            "google/gemini-3.1-flash-lite",
            "anthropic/claude-3-haiku"
        ]

        # ------------ REQUEST FUNCTION (same as Gemini) ------------
        def call_openrouter(model_name, prompt_text, timeout=120, retries=2):
            for attempt in range(retries):
                try:
                    # ⭐ EXACT SAME POST BLOCK USED IN GEMINI ⭐
                    resp = requests.post(
                        "https://openrouter.ai/api/v1/chat/completions",
                        headers=OPENROUTER_HEADERS,
                        json={
                            "model": model_name,
                            "messages": [{"role": "user", "content": prompt_text}],
                            "max_tokens": 3000
                        },
                        timeout=timeout
                    )
                    # ---------------------------------------------------

                    if resp.status_code != 200:
                        raise ValueError(f"HTTP {resp.status_code}: {resp.text[:200]}")

                    data = resp.json()
                    output = "".join(
                        c.get("message", {}).get("content", "") + "\n"
                        for c in data.get("choices", [])
                    ).strip()

                    if not output:
                        raise ValueError("Empty response from OpenRouter.")

                    return output

                except Exception as e:
                    if attempt < retries - 1:
                        st.warning(f"⏳ Retry {attempt+1}/{retries} for {model_name}: {e}")
                        time.sleep(5)
                    else:
                        st.warning(f"Model {model_name} failed: {e}")
                        return None

        # ------------ RUN THROUGH FALLBACK MODELS ------------
        final_output = None
        used_model = None

        for model_name in ANALYSIS_FALLBACK_MODELS:
            final_output = call_openrouter(model_name, engineering_prompt)
            if final_output:
                used_model = model_name
                break

        if not final_output:
            st.error("⚠️ All online models failed to respond. Please retry later.")
            return "Analysis failed. All online models unavailable."

        # ------------ SAVE & RENDER ------------
        st.session_state.result = {
            "Omnicore": final_output,
            "Used_Model": used_model
        }

        try:
            if 'render_charts_from_ai_output' in globals():
                render_charts_from_ai_output(final_output)
        except Exception as e:
            st.warning(f"Chart rendering skipped: {e}")

        return final_output

    except Exception as e:
        st.error(f"Unexpected error in DeepSeek analysis: {e}")
        return "Analysis failed. Please retry later."


def analyze_with_openrouter_fin(f_prompt, perspective="user"):
    """
    Analyze financial documents using Omnicore.
    Runs BOTH Optimized Models Finance online.
    Falls back to TWO recommended financial models if any primary model fails,
    and finally falls back to offline Qwen + TinyDolphin.
    """

    import streamlit as st
    import requests
    import time

    perspective = str(perspective).lower()

    ONLINE_FINANCE_PROMPT_USER = """You are a professional financial analyst. Analyze the following balance sheet or income statement from a User perspective. Provide insights on overall financial health, key trends, and potential risks. Use headings and subheadings for clarity."""
    ONLINE_FINANCE_PROMPT_DOER = """You are a professional financial analyst. Analyze the following balance sheet or income statement from a Doer perspective. Provide actionable recommendations, operational improvements, and steps to optimize liquidity, profitability, and solvency. Use headings, subheadings, and simple tables."""

    financial_prompt = ONLINE_FINANCE_PROMPT_DOER if perspective == "doer" else ONLINE_FINANCE_PROMPT_USER
    
    # --- Pre-emptive Context Window Optimization ---
    # Cuts payload to prevent 413 or multi-model context ceiling drops
    safe_f_prompt = f_prompt[:18000] if len(f_prompt) > 18000 else f_prompt
    input_text = financial_prompt + "\n\n" + safe_f_prompt

    # --- Primary OpenRouter Models ---
    openrouter_models = {
        "Analysis 1": "google/gemma-4-31b-it:free",
        "Analysis 2": "google/gemma-4-26b-a4b-it:free"
    }

    # --- Recommended fallback financial models ---
    fallback_models = [
        "nvidia/nemotron-3-embed-1b:free",
        "nvidia/llama-nemotron-embed-vl-1b-v2:free"
    ]

    # --- Secure State Key Alignment ---
    # FIXED: Carefully closed brackets and parentheses to eliminate SyntaxError
    openrouter_key = st.session_state.get('openrouter_api_key', '')
    
    if not openrouter_key:
        api_keys = st.session_state.get('api_key_column', {})
        openrouter_key = api_keys.get('openrouter', api_keys.get('openrouter_fin', ''))

    headers = {
        "Authorization": f"Bearer {openrouter_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost",
        "X-Title": "Financial Analyzer"
    }
    url = "https://openrouter.ai/api/v1/chat/completions"

    combined_response = ""

    # Check key presence cleanly
    if not openrouter_key or not str(openrouter_key).strip():
        st.warning("Omnicore key not provided. Falling back to offline model...")
        if 'analyze_with_qwen' in globals():
            return analyze_with_qwen(f_prompt, perspective)
        else:
            return "Analysis failed. API key is missing and offline recovery is unavailable."

    try:
        # --- Step 1: Run primary models ---
        for label, model_name in openrouter_models.items():
            try:
                payload = {
                    "model": model_name,
                    "messages": [{"role": "user", "content": input_text}],
                    "temperature": 0.7,
                    "max_tokens": 4000
                }
                res = requests.post(url, headers=headers, json=payload, timeout=200)
                
                # Dynamic payload rescue context if 413 error returns
                if res.status_code == 413:
                    st.warning(f"⚠️ Context dense for {label}. Compressing footprint...")
                    optimized_prompt = financial_prompt + "\n\n" + f_prompt[:10000]
                    payload["messages"] = [{"role": "user", "content": optimized_prompt}]
                    res = requests.post(url, headers=headers, json=payload, timeout=200)

                data = res.json()
                output = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                if not output.strip():
                    raise ValueError(f"{label} returned empty response.")
                combined_response += f"\n\n--- {label} RESPONSE ---\n{output.strip()}"

            except Exception as inner_e:
                st.warning(f"{label} failed: {inner_e}. Trying fallback financial model...")
                
                # --- Step 2: Fallback to first available financial model ---
                fallback_success = False
                for fallback_model in fallback_models:
                    try:
                        fallback_payload = {
                            "model": fallback_model,
                            "messages": [{"role": "user", "content": input_text}],
                            "temperature": 0.7,
                            "max_tokens": 4000
                        }
                        fallback_res = requests.post(url, headers=headers, json=fallback_payload, timeout=200)
                        fallback_data = fallback_res.json()
                        fallback_output = fallback_data.get("choices", [{}])[0].get("message", {}).get("content", "")
                        
                        if fallback_output.strip():
                            combined_response += f"\n\n--- {label} (Fallback) RESPONSE ---\n{fallback_output.strip()}"
                            fallback_success = True
                            break
                    except Exception as fb_e:
                        st.warning(f"Fallback model {fallback_model} also failed: {fb_e}")
                
                if not fallback_success:
                    combined_response += f"\n\n--- {label} RESPONSE ---\n[Execution track dropped. Content recovery failed via this channel.]"

        # --- Step 3: Chart rendering ---
        try:
            if 'render_charts_from_ai_output' in globals() and combined_response.strip():
                render_charts_from_ai_output(combined_response)
        except Exception as e:
            st.warning(f"Chart rendering skipped (finance): {e}")

        if not combined_response.strip():
            raise RuntimeError("All configured online financial processing models returned empty values.")

        st.session_state.result = combined_response.strip()
        return combined_response.strip()

    except Exception as e:
        st.warning(f"Omnicore Analysis failed: {e}\n🧠 Falling back to offline models...")
        if 'analyze_with_qwen' in globals():
            return analyze_with_qwen(f_prompt, perspective)
        else:
            return f"Analysis execution drop error: {e}. Local fallback channel trace missing."
            
# === Streamlit UI trigger ===
if st.button("Render Charts from AI Output"):
    if "result" in st.session_state and st.session_state.result:
        render_charts_from_ai_output(st.session_state.result)
    else:
        st.warning("No AI result available. Run analysis first.")

# === Run Analysis Button ===
if st.button("🔍 Run Analysis"):
    final_input = manual_input or extracted_text
    if not final_input:
        st.error("No input provided.")
    else:
        st.info("Generating AI output...")
        start_time = time.time()

        prompt = build_prompt(user_comment, doer_comment, final_input, model_type, user_priority)
        # Build the final prompt
        f_prompt = build_f_prompt(user_comment, doer_comment, final_input, model_type, user_priority, perspective="user"   # or "doer"
        )

        # === Engine Dispatcher ===
        if engine_type == "Flashmind RAG":
            result = analyze_with_groq(prompt)
        elif engine_type == "Omnicore RAG":
            result = analyze_with_openrouter(prompt)
        elif engine_type == "Flashmind Market":
            m_prompt = build_market_prompt(
                user_comment,
                doer_comment,
                final_input,
                market_focus="Market Research & Brand marketing",   # strictly Market
                perspective="user"          # can toggle to "doer" if needed
            )
            result = analyze_with_groq_market_analysis(m_prompt)
        elif engine_type == "OpenAi-GPT":
            o_prompt = build_o_prompt(
                user_comment,
                doer_comment,
                final_input,
                focus="science_engineering_research"
            )
            result = analyze_with_openai(o_prompt)
        elif engine_type == "Product-R&D-Omni":
            # Build engineering + tool-design prompt
            tool_prompt = build_tool_prompt(
                user_comment,
                doer_comment,
                final_input,
                focus="engineering_tool_design"   # custom profile for tools
            )
            result = analyze_with_gemini(tool_prompt)
        elif engine_type == "Product-Optimizations-Omni":
            result = analyze_with_openai_deepseek(prompt)
        elif engine_type == "Omnicore_Finance":
            result = analyze_with_openrouter_fin(f_prompt, user_priority)    
        else:
            result = (" Invalid Engine", "Engine not recognized.")

        # === Save result to session ===
        st.session_state.result = result
        
        log_user_activity(
            st.session_state["user_id"],
            "analysis_run",
            {
                "engine": engine_type,
                "method": model_type
            }
        ) 
        # === Standardize AI output text for charts & display ===
        if isinstance(result, tuple):
            source, content = result
            if isinstance(content, dict):
                # Merge all outputs including individual models and combined summary
                ai_output_text = "\n\n".join([f"{k.upper()} RESPONSE:\n{v}" for k, v in content.items()])
            else:
                ai_output_text = str(content)
        elif isinstance(result, dict):
            ai_output_text = "\n\n".join([f"{k.upper()} RESPONSE:\n{v}" for k, v in result.items()])
        else:
            ai_output_text = str(result)

        # === Render charts from AI output ===
        render_charts_from_ai_output(ai_output_text)

        # === Scrollable output box ===
        bg_color = "#f8f9fa" if not st.session_state.dark_mode else "#0E1117"
        text_color = "#000000" if not st.session_state.dark_mode else "#FAFAFA"

        safe_text = (
            ai_output_text.replace("&", "&amp;")
                          .replace("<", "&lt;")
                          .replace(">", "&gt;")
                          .replace("\n", "<br>")
        )

        st.markdown(
            f"""
            <div style="max-height: 600px; overflow-y: auto; overflow-x: auto;
                        border: 1px solid #888; padding: 10px;
                        white-space: pre-wrap; word-wrap: break-word;
                        background-color: {bg_color}; color: {text_color}; font-family: monospace;">
                {safe_text}
            </div>
            """,
            unsafe_allow_html=True
        )

        # === Show time taken ===
        duration = round(time.time() - start_time, 2)
        st.info(f"⏱️ Time Taken: {duration} seconds")

        # === Export report safely with all responses ===
        export_report(result)

# ===== Footer =====
st.markdown(
    """
    <hr style="margin-top: 40px; margin-bottom: 10px;">
    <div style="text-align: center; font-size: 13px; color: gray;">
        © 2026 All Rights Reserved.<br>
        Harmony-GPT can make mistakes.<br>
        Powered by Retrieval-augmented generation (RAG)
        Designed under patent theory by owner. (Kindly read consents & readme before using) <br>
        ("Contact 📱 : whatsapp chat ✔ 9560300666")   
    </div>
    """,
    unsafe_allow_html=True
)
