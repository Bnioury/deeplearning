import streamlit as st
import requests
import json
import time
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# ─── Page Configuration ───────────────────────────────────────────────────────
st.set_page_config(
    page_title="MedAssist AI — Medical Diagnostic Assistant",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_URL = os.getenv("API_URL", "http://localhost:8000")
REQUEST_TIMEOUT = 30
MAX_RETRIES = 3
RETRY_DELAY = 2

# ─── Custom CSS ───────────────────────────────────────────────────────────────
def inject_custom_css():
    st.markdown("""
    <style>
        /* ── Hide Streamlit chrome ────────────────────────────────────────── */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}

        /* ── Global font & background ─────────────────────────────────────── */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        .stApp {
            background: linear-gradient(135deg, #f0f4f8 0%, #e2eaf2 100%);
        }

        /* ── Top banner ───────────────────────────────────────────────────── */
        .app-banner {
            background: linear-gradient(135deg, #0d6efd 0%, #0b5ed7 50%, #0a58ca 100%);
            padding: 1.8rem 2.5rem;
            border-radius: 0 0 1.5rem 1.5rem;
            color: white;
            margin-bottom: 1.5rem;
            box-shadow: 0 4px 20px rgba(13, 110, 253, 0.25);
            position: relative;
            overflow: hidden;
        }
        .app-banner::before {
            content: '';
            position: absolute;
            top: -50%;
            right: -10%;
            width: 300px;
            height: 300px;
            background: rgba(255,255,255,0.05);
            border-radius: 50%;
        }
        .app-banner::after {
            content: '';
            position: absolute;
            bottom: -30%;
            right: 5%;
            width: 200px;
            height: 200px;
            background: rgba(255,255,255,0.04);
            border-radius: 50%;
        }
        .app-banner .author-credit {
            font-size: 0.72rem;
            font-weight: 500;
            letter-spacing: 2.5px;
            text-transform: uppercase;
            color: rgba(200, 215, 240, 0.85);
            margin: 0 0 0.6rem 0;
            padding-bottom: 0.5rem;
            border-bottom: 1px solid rgba(255, 255, 255, 0.12);
            display: inline-block;
        }
        .app-banner .author-credit .author-name {
            font-variant: small-caps;
            font-weight: 600;
            letter-spacing: 1.5px;
            color: rgba(210, 195, 145, 0.92);
        }
        .app-banner .author-credit .author-title {
            font-weight: 300;
            letter-spacing: 1.8px;
            color: rgba(180, 195, 220, 0.7);
            font-size: 0.66rem;
        }
        .app-banner h1 {
            font-size: 1.9rem;
            font-weight: 700;
            margin: 0 0 0.3rem 0;
            letter-spacing: -0.3px;
        }
        .app-banner p {
            font-size: 0.95rem;
            opacity: 0.88;
            margin: 0;
            font-weight: 300;
        }
        .app-banner .disclaimer {
            font-size: 0.78rem;
            opacity: 0.65;
            margin-top: 0.6rem;
            font-style: italic;
        }

        /* ── Connection status badge ──────────────────────────────────────── */
        .status-badge {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 4px 14px;
            border-radius: 20px;
            font-size: 0.78rem;
            font-weight: 500;
        }
        .status-badge.connected {
            background: rgba(25, 135, 84, 0.12);
            color: #198754;
            border: 1px solid rgba(25, 135, 84, 0.25);
        }
        .status-badge.disconnected {
            background: rgba(220, 53, 69, 0.12);
            color: #dc3545;
            border: 1px solid rgba(220, 53, 69, 0.25);
        }
        .status-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            display: inline-block;
        }
        .status-dot.green {
            background: #198754;
            box-shadow: 0 0 6px rgba(25, 135, 84, 0.6);
            animation: pulse-green 2s infinite;
        }
        .status-dot.red {
            background: #dc3545;
            box-shadow: 0 0 6px rgba(220, 53, 69, 0.6);
        }
        @keyframes pulse-green {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }

        /* ── Chat messages ─────────────────────────────────────────────────── */
        [data-testid="stChatMessage"] {
            background: white;
            border-radius: 1rem;
            padding: 1rem 1.25rem !important;
            margin-bottom: 0.5rem;
            box-shadow: 0 1px 4px rgba(0,0,0,0.06);
            border: 1px solid rgba(0,0,0,0.04);
            transition: box-shadow 0.2s ease;
        }
        [data-testid="stChatMessage"]:hover {
            box-shadow: 0 2px 10px rgba(0,0,0,0.09);
        }
        [data-testid="stChatMessageAvatar-Assistant"] {
            background: linear-gradient(135deg, #0d6efd, #0a58ca) !important;
        }
        [data-testid="stChatMessageAvatar-User"] {
            background: linear-gradient(135deg, #6c757d, #495057) !important;
        }
        .stChatMessage p {
            font-size: 0.92rem;
            line-height: 1.6;
        }
        /* Ensure chat text is always visible (avoid very-light text colors) */
        [data-testid="stChatMessage"], [data-testid="stChatMessage"] * , .stChatMessage, .stChatMessage * {
            color: #1a2332 !important;
            opacity: 1 !important;
        }

        /* ── Chat timestamp ───────────────────────────────────────────────── */
        .chat-timestamp {
            font-size: 0.68rem;
            color: #8c9bab;
            margin-top: 0.35rem;
            text-align: right;
        }

        /* ── Welcome card ─────────────────────────────────────────────────── */
        .welcome-card {
            background: white;
            border-radius: 1.2rem;
            padding: 2rem 2.5rem;
            box-shadow: 0 2px 16px rgba(0,0,0,0.06);
            border: 1px solid rgba(13, 110, 253, 0.1);
            margin-bottom: 1.5rem;
        }
        .welcome-card h2 {
            color: #0d6efd;
            font-weight: 700;
            margin-bottom: 0.8rem;
        }
        .welcome-card ul {
            padding-left: 1.2rem;
        }
        .welcome-card li {
            margin-bottom: 0.4rem;
            color: #495057;
            font-size: 0.92rem;
        }

        /* ── Cards / containers ────────────────────────────────────────────── */
        .info-card {
            background: white;
            border-radius: 1rem;
            padding: 1.5rem;
            box-shadow: 0 1px 8px rgba(0,0,0,0.05);
            border: 1px solid rgba(0,0,0,0.04);
            margin-bottom: 1rem;
        }
        .info-card h3 {
            color: #0d6efd;
            font-weight: 600;
            margin-bottom: 0.6rem;
            font-size: 1.05rem;
        }
        .info-card p, .info-card li {
            color: #495057;
            font-size: 0.88rem;
            line-height: 1.55;
        }

        /* ── Phase indicator ───────────────────────────────────────────────── */
        .phase-indicator {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            background: white;
            border-radius: 2rem;
            padding: 0.6rem 1.2rem;
            box-shadow: 0 1px 8px rgba(0,0,0,0.05);
            border: 1px solid rgba(13, 110, 253, 0.15);
            margin-bottom: 1rem;
        }
        .phase-step {
            display: flex;
            align-items: center;
            gap: 4px;
            font-size: 0.78rem;
            font-weight: 500;
            color: #8c9bab;
        }
        .phase-step.active {
            color: #0d6efd;
            font-weight: 600;
        }
        .phase-step .step-num {
            width: 22px;
            height: 22px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 0.7rem;
            font-weight: 700;
            background: #e9ecef;
            color: #8c9bab;
        }
        .phase-step.active .step-num {
            background: #0d6efd;
            color: white;
        }
        .phase-step.completed .step-num {
            background: #198754;
            color: white;
        }
        .phase-step.completed {
            color: #198754;
        }
        .phase-connector {
            width: 24px;
            height: 2px;
            background: #dee2e6;
        }
        .phase-connector.done {
            background: #198754;
        }

        /* ── Buttons ──────────────────────────────────────────────────────── */
        .stButton > button {
            border-radius: 0.6rem;
            font-weight: 600;
            transition: all 0.2s ease;
        }
        .stButton > button:hover {
            transform: translateY(-1px);
            box-shadow: 0 4px 12px rgba(13, 110, 253, 0.3);
        }

        /* ── Primary action button ─────────────────────────────────────────── */
        .primary-btn > button {
            background: linear-gradient(135deg, #0d6efd, #0a58ca) !important;
            color: white !important;
            border: none !important;
            padding: 0.7rem 2rem !important;
            font-size: 1rem !important;
            border-radius: 0.7rem !important;
        }
        .primary-btn > button:hover {
            background: linear-gradient(135deg, #0b5ed7, #094db8) !important;
        }

        /* ── New consultation button ──────────────────────────────────────── */
        .new-consult-btn > button {
            background: white !important;
            color: #0d6efd !important;
            border: 2px solid #0d6efd !important;
            padding: 0.6rem 1.5rem !important;
            font-size: 0.9rem !important;
        }
        .new-consult-btn > button:hover {
            background: #0d6efd !important;
            color: white !important;
        }

        /* ── Sidebar styling ──────────────────────────────────────────────── */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0d1b2a 0%, #1b2d45 100%);
        }
        section[data-testid="stSidebar"] * {
            color: #c9d6e3 !important;
        }
        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3 {
            color: white !important;
        }
        section[data-testid="stSidebar"] .stButton > button {
            background: rgba(255,255,255,0.08);
            color: #c9d6e3 !important;
            border: 1px solid rgba(255,255,255,0.12);
        }
        section[data-testid="stSidebar"] .stButton > button:hover {
            background: rgba(255,255,255,0.15);
            color: white !important;
        }

        /* ── Text area styling ────────────────────────────────────────────── */
        .stTextArea textarea {
            border-radius: 0.7rem !important;
            border: 1.5px solid #dee2e6 !important;
            font-size: 0.92rem !important;
        }
        .stTextArea textarea:focus {
            border-color: #0d6efd !important;
            box-shadow: 0 0 0 3px rgba(13, 110, 253, 0.12) !important;
        }

        /* ── Chat input styling ───────────────────────────────────────────── */
        [data-testid="stChatInput"] textarea {
            border-radius: 1.5rem !important;
            border: 1.5px solid #dee2e6 !important;
        }

        /* ── Typing indicator ─────────────────────────────────────────────── */
        .typing-indicator {
            display: flex;
            align-items: center;
            gap: 4px;
            padding: 0.6rem 1rem;
            background: white;
            border-radius: 1rem;
            box-shadow: 0 1px 4px rgba(0,0,0,0.06);
            width: fit-content;
        }
        .typing-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #0d6efd;
            animation: typing-bounce 1.4s infinite ease-in-out;
        }
        .typing-dot:nth-child(1) { animation-delay: 0s; }
        .typing-dot:nth-child(2) { animation-delay: 0.2s; }
        .typing-dot:nth-child(3) { animation-delay: 0.4s; }
        @keyframes typing-bounce {
            0%, 60%, 100% { transform: translateY(0); opacity: 0.4; }
            30% { transform: translateY(-6px); opacity: 1; }
        }

        /* ── Report card ──────────────────────────────────────────────────── */
        .report-card {
            background: white;
            border-radius: 1.2rem;
            padding: 2rem;
            box-shadow: 0 2px 16px rgba(0,0,0,0.07);
            border-left: 4px solid #198754;
        }
        /* Improve readability for generated reports */
        .report-card .stMarkdown, .report-card .streamlit-expander, .report-card p, .report-card li {
            color: #1a2332 !important;
            opacity: 1 !important;
            font-size: 1rem !important;
            line-height: 1.6 !important;
            font-weight: 400 !important;
        }
        .report-card h1, .report-card h2, .report-card h3, .report-card h4 {
            color: #176f45 !important;
            margin-top: 0.6rem !important;
            margin-bottom: 0.4rem !important;
        }
        .report-card code, .report-card pre {
            background: #f8f9fa !important;
            border: 1px solid #ececec !important;
            padding: 0.5rem !important;
            border-radius: 0.5rem !important;
            color: #0b2a2b !important;
        }
        .report-card blockquote {
            border-left: 3px solid #e9ecef !important;
            padding-left: 1rem !important;
            color: #495057 !important;
            margin: 0.4rem 0 !important;
        }

        /* ── Expander styling ─────────────────────────────────────────────── */
        .streamlit-expanderHeader {
            border-radius: 0.7rem !important;
            font-weight: 500 !important;
        }

        /* ── Section headers ──────────────────────────────────────────────── */
        .section-header {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            margin-bottom: 1rem;
        }
        .section-header h2 {
            font-size: 1.3rem;
            font-weight: 700;
            color: #1a2332;
            margin: 0;
        }
        .section-header .icon {
            font-size: 1.4rem;
        }

        /* ── Separator ────────────────────────────────────────────────────── */
        .chat-separator {
            display: flex;
            align-items: center;
            gap: 0.8rem;
            margin: 0.8rem 0;
        }
        .chat-separator .line {
            flex: 1;
            height: 1px;
            background: #dee2e6;
        }
        .chat-separator .label {
            font-size: 0.72rem;
            color: #8c9bab;
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
    </style>
    """, unsafe_allow_html=True)

inject_custom_css()

# Inject accessible CSS if the user enabled high-contrast / large-text mode
def inject_accessible_css_dark():
    st.markdown(
        """
        <style>
        /* High visibility accessible styles - DARK (black backgrounds, white text) */
        :root { --acc-font-size: 20px; --acc-title-size: 22px; }
        html, body, [class*="css"] { font-size: var(--acc-font-size) !important; color: #ffffff !important; background-color: #000000 !important; }
        .stApp, .main, .block-container { font-size: var(--acc-font-size) !important; background-color: #000000 !important; color: #ffffff !important; }

        /* Chat messages */
        [data-testid="stChatMessage"], .stChatMessage, .stChatMessage p {
            background: #000000 !important;
            color: #ffffff !important;
            opacity: 1 !important;
            font-size: var(--acc-font-size) !important;
            line-height: 1.8 !important;
            border: 1px solid rgba(255,255,255,0.06) !important;
            box-shadow: none !important;
        }

        /* Cards and containers */
        .welcome-card, .info-card, .report-card, .typing-indicator, .phase-indicator {
            background: #000000 !important;
            color: #ffffff !important;
            border: 1px solid rgba(255,255,255,0.06) !important;
            box-shadow: none !important;
        }

        .report-card { border-left: 4px solid #28a745 !important; }
        .report-card p, .report-card li, .report-card h1, .report-card h2, .report-card h3 {
            color: #ffffff !important;
            font-size: var(--acc-font-size) !important;
            line-height: 1.8 !important;
        }
        .report-card h1, .report-card h2, .report-card h3 { color: #ffa500 !important; font-weight: 700 !important; }

        /* Inputs and buttons */
        .stTextArea textarea, textarea { background: #111111 !important; color: #ffffff !important; border: 1px solid rgba(255,255,255,0.08) !important; }
        .stButton > button, .primary-btn > button { background: #1a73e8 !important; color: white !important; font-size: 1.05rem !important; padding: 0.8rem 1.6rem !important; border: none !important; }
        .primary-btn > button:hover { opacity: 0.95 !important; }

        .section-header h2 { color: #ffffff !important; }
        .chat-separator .line { background: rgba(255,255,255,0.08) !important; }
        .phase-step .step-num { background: #333333 !important; color: #ffffff !important; }
        .phase-step.active .step-num { background: #ffa500 !important; color: #000000 !important; }

        /* High contrast focus outlines */
        :focus { outline: 3px solid #ffcc00 !important; outline-offset: 2px !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def inject_accessible_css_light():
    st.markdown(
        """
        <style>
        /* High visibility accessible styles - LIGHT (white backgrounds, black text) */
        :root { --acc-font-size: 20px; --acc-title-size: 22px; }
        html, body, [class*="css"] { font-size: var(--acc-font-size) !important; color: #000000 !important; background-color: #ffffff !important; }
        .stApp, .main, .block-container { font-size: var(--acc-font-size) !important; background-color: #ffffff !important; color: #000000 !important; }

        /* Chat messages */
        [data-testid="stChatMessage"], .stChatMessage, .stChatMessage p {
            background: #ffffff !important;
            color: #000000 !important;
            opacity: 1 !important;
            font-size: var(--acc-font-size) !important;
            line-height: 1.8 !important;
            border: 1px solid rgba(0,0,0,0.06) !important;
            box-shadow: none !important;
        }

        /* Cards and containers */
        .welcome-card, .info-card, .report-card, .typing-indicator, .phase-indicator {
            background: #ffffff !important;
            color: #000000 !important;
            border: 1px solid rgba(0,0,0,0.06) !important;
            box-shadow: none !important;
        }

        .report-card { border-left: 4px solid #198754 !important; }
        .report-card p, .report-card li, .report-card h1, .report-card h2, .report-card h3 {
            color: #000000 !important;
            font-size: var(--acc-font-size) !important;
            line-height: 1.8 !important;
        }
        .report-card h1, .report-card h2, .report-card h3 { color: #176f45 !important; font-weight: 700 !important; }

        /* Inputs and buttons */
        .stTextArea textarea, textarea { background: #ffffff !important; color: #000000 !important; border: 1px solid rgba(0,0,0,0.08) !important; }
        .stButton > button, .primary-btn > button { background: #0d6efd !important; color: white !important; font-size: 1.05rem !important; padding: 0.8rem 1.6rem !important; border: none !important; }
        .primary-btn > button:hover { opacity: 0.95 !important; }

        .section-header h2 { color: #000000 !important; }
        .chat-separator .line { background: rgba(0,0,0,0.08) !important; }
        .phase-step .step-num { background: #f0f0f0 !important; color: #000000 !important; }
        .phase-step.active .step-num { background: #198754 !important; color: #ffffff !important; }

        /* Placeholder color */
        textarea::placeholder, input::placeholder { color: rgba(0,0,0,0.6) !important; }

        /* High contrast focus outlines */
        :focus { outline: 3px solid #ffcc00 !important; outline-offset: 2px !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ─── Helper Functions ─────────────────────────────────────────────────────────

def get_consultation(thread_id):
    """Get consultation data with retry logic and proper error handling"""
    for attempt in range(MAX_RETRIES):
        try:
            r = requests.get(f"{API_URL}/consultation/{thread_id}", timeout=REQUEST_TIMEOUT)
            if r.status_code == 200:
                return r.json()
            elif r.status_code == 404:
                st.error(f"Session non trouvée (thread_id: {thread_id})")
                return None
            else:
                st.error(f"Erreur API: {r.status_code} - {r.text}")
        except requests.exceptions.Timeout:
            if attempt < MAX_RETRIES - 1:
                st.warning(f"Timeout, tentative {attempt + 1}/{MAX_RETRIES}...")
                time.sleep(RETRY_DELAY)
            else:
                st.error("Le serveur ne répond pas (timeout). Vérifiez que le backend est démarré.")
        except requests.exceptions.ConnectionError:
            st.error(f"Impossible de se connecter au serveur ({API_URL}). Vérifiez que le backend est démarré.")
            return None
        except Exception as e:
            st.error(f"Erreur inattendue: {str(e)}")
            return None
    return None


def check_backend_connection():
    """Check if the backend is reachable and return status"""
    try:
        health_check = requests.get(f"{API_URL}/", timeout=5)
        if health_check.status_code == 200:
            return True
        return False
    except:
        return False


def render_connection_status(connected):
    """Render the connection status badge"""
    if connected:
        st.markdown(
            '<span class="status-badge connected">'
            '<span class="status-dot green"></span> Backend Connected'
            '</span>', unsafe_allow_html=True
        )
    else:
        st.markdown(
            '<span class="status-badge disconnected">'
            '<span class="status-dot red"></span> Backend Disconnected'
            '</span>', unsafe_allow_html=True
        )


def render_phase_indicator(current_phase):
    """Render the consultation phase progress indicator"""
    phases = [
        ("1", "Symptoms"),
        ("2", "Q&A"),
        ("3", "Review"),
        ("4", "Report"),
    ]
    html = '<div class="phase-indicator">'
    for i, (num, label) in enumerate(phases):
        step_class = ""
        if i + 1 == current_phase:
            step_class = "active"
        elif i + 1 < current_phase:
            step_class = "completed"

        html += f'<span class="phase-step {step_class}">'
        html += f'<span class="step-num">{num}</span> {label}'
        html += '</span>'

        if i < len(phases) - 1:
            connector_class = "done" if i + 1 < current_phase else ""
            html += f'<span class="phase-connector {connector_class}"></span>'

    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)


def render_timestamp():
    """Return a formatted timestamp string"""
    return datetime.now().strftime("%H:%M")


def render_chat_separator(label="Earlier"):
    """Render a visual separator between chat sections"""
    st.markdown(
        f'<div class="chat-separator">'
        f'<span class="line"></span>'
        f'<span class="label">{label}</span>'
        f'<span class="line"></span>'
        f'</div>',
        unsafe_allow_html=True
    )


def render_typing_indicator():
    """Render a typing indicator animation"""
    st.markdown(
        '<div class="typing-indicator">'
        '<span class="typing-dot"></span>'
        '<span class="typing-dot"></span>'
        '<span class="typing-dot"></span>'
        '</div>',
        unsafe_allow_html=True
    )


# ─── Session State Initialization ─────────────────────────────────────────────
if "thread_id" not in st.session_state:
    st.session_state.thread_id = None
if "chat_timestamps" not in st.session_state:
    st.session_state.chat_timestamps = []

# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🏥 MedAssist AI")
    st.markdown("---")

    st.markdown("#### About")
    st.markdown(
        "MedAssist AI is a **multi-agent medical diagnostic assistant** "
        "powered by LangGraph. It guides you through a structured "
        "consultation flow with AI-driven questioning, physician review, "
        "and comprehensive reporting."
    )

    st.markdown("---")
    st.markdown("#### Connection Status")
    backend_connected = check_backend_connection()
    render_connection_status(backend_connected)
    if not backend_connected:
        st.caption(f"Make sure the backend is running at `{API_URL}`")

    # Accessibility mode selector for users with reduced vision
    st.markdown("---")
    if "accessibility_mode" not in st.session_state:
        st.session_state["accessibility_mode"] = "Aucun"
    current_mode = st.session_state.get("accessibility_mode", "Aucun")
    mode_index = 0 if current_mode == "Aucun" else (1 if current_mode == "Sombre" else 2)
    accessibility_mode = st.selectbox(
        "Mode accessibilité",
        ("Aucun", "Sombre", "Clair"),
        index=mode_index,
        help="Choisir un mode d'affichage à haut contraste : 'Sombre' (texte blanc sur fond noir) ou 'Clair' (texte noir sur fond blanc).",
    )
    st.session_state["accessibility_mode"] = accessibility_mode

    st.markdown("---")
    st.markdown("#### How It Works")
    st.markdown(
        """
        1. **Describe your symptoms** — provide an initial case description
        2. **Answer questions** — the AI asks clarifying questions
        3. **Physician review** — a human doctor reviews the AI's assessment
        4. **Get your report** — receive a structured medical report
        """
    )

    st.markdown("---")
    st.markdown("#### Session Info")
    if st.session_state.thread_id:
        st.markdown(f"**Thread ID:** `{st.session_state.thread_id[:8]}...`")
        st.markdown(f"**Messages:** {len(st.session_state.get('chat_timestamps', []))}")
    else:
        st.markdown("*No active consultation*")

    # Apply accessible CSS immediately according to selected mode
    mode = st.session_state.get("accessibility_mode")
    if mode == "Sombre":
        inject_accessible_css_dark()
    elif mode == "Clair":
        inject_accessible_css_light()

    st.markdown("---")
    st.markdown(
        '<div style="font-size:0.72rem; opacity:0.5; text-align:center; margin-top:1rem;">'
        '⚕️ This system does not replace a medical consultation.'
        '</div>',
        unsafe_allow_html=True
    )

# ─── Main Content Area ────────────────────────────────────────────────────────

# Top banner
st.markdown(
    '<div class="app-banner">'
    '<div class="author-credit">Developed by <span class="author-name">ESSIFI Aymene</span> — <span class="author-title">Data &amp; AI Engineer</span></div>'
    '<h1>🏥 MedAssist AI</h1>'
    '<p>Your AI-powered medical diagnostic assistant — structured consultations with multi-agent intelligence</p>'
    '<p class="disclaimer">⚕️ This system does not replace a professional medical consultation. Always consult a qualified healthcare provider.</p>'
    '</div>',
    unsafe_allow_html=True
)

# ─── Screen 1: Initial Case Input ─────────────────────────────────────────────
if not st.session_state.thread_id:
    render_phase_indicator(1)

    # Welcome card
    st.markdown(
        '<div class="welcome-card">'
        '<h2>👋 Welcome to MedAssist AI</h2>'
        '<p>Begin your consultation by describing your symptoms below. Our multi-agent system will:</p>'
        '<ul>'
        '<li>🔍 <strong>Analyze</strong> your symptoms using AI diagnostics</li>'
        '<li>❓ <strong>Ask</strong> clarifying questions to refine the assessment</li>'
        '<li>👨‍⚕️ <strong>Route</strong> findings for physician review</li>'
        '<li>📋 <strong>Generate</strong> a structured medical report</li>'
        '</ul>'
        '</div>',
        unsafe_allow_html=True
    )

    # Input card
    st.markdown('<div class="info-card">', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-header">'
        '<span class="icon">🩺</span>'
        '<h2>Describe Your Symptoms</h2>'
        '</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        "<span style='color:#6c757d; font-size:0.88rem;'>"
        "Provide as much detail as you can — when symptoms started, severity, "
        "related conditions, medications, etc."
        "</span>",
        unsafe_allow_html=True
    )
    initial_case = st.text_area(
        "Initial symptoms description:",
        value="J'ai de la toux et un peu de fièvre depuis hier.",
        label_visibility="collapsed",
        height=120,
    )

    st.markdown("</div>", unsafe_allow_html=True)

    # Start button
    st.markdown('<div class="primary-btn">', unsafe_allow_html=True)
    if st.button("🚀 Start Consultation", use_container_width=True):
        if not initial_case.strip():
            st.error("Please describe your symptoms before starting.")
        else:
            render_typing_indicator()
            with st.spinner("Initializing your consultation..."):
                try:
                    r = requests.post(
                        f"{API_URL}/sessions/start",
                        json={"initial_case": initial_case},
                        timeout=REQUEST_TIMEOUT,
                    )
                    if r.status_code == 200:
                        response_data = r.json()
                        if "thread_id" in response_data:
                            st.session_state.thread_id = response_data["thread_id"]
                            if "response" in response_data and response_data["response"]:
                                st.session_state.initial_response = response_data["response"]
                            st.session_state.chat_timestamps = [render_timestamp()]
                            st.rerun()
                        else:
                            st.error("Réponse invalide du serveur: thread_id manquant")
                    else:
                        st.error(f"Erreur lors du démarrage: {r.status_code} - {r.text}")
                except requests.exceptions.Timeout:
                    st.error("Le serveur ne répond pas (timeout). Vérifiez que le backend est démarré.")
                except requests.exceptions.ConnectionError:
                    st.error(f"Impossible de se connecter au serveur ({API_URL}).")
                except Exception as e:
                    st.error(f"Erreur inattendue: {str(e)}")
    st.markdown("</div>", unsafe_allow_html=True)

# ─── Active Consultation Screens ──────────────────────────────────────────────
else:
    consultation = get_consultation(st.session_state.thread_id)
    if not consultation:
        st.error("Impossible de récupérer les données de consultation. Le backend est peut-être arrêté.")
        st.markdown('<div class="primary-btn">', unsafe_allow_html=True)
        if st.button("🔄 Retry"):
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
        st.stop()

    # Validate consultation data structure
    if not isinstance(consultation, dict):
        st.error("Format de réponse invalide du serveur")
        st.stop()

    status = consultation.get("status")
    messages = consultation.get("messages", [])

    if not status:
        st.error("Statut de consultation non reçu du serveur")
        st.stop()

    # ── Top bar with phase indicator and new consultation ────────────────────
    col_phase, col_btn = st.columns([5, 1])
    with col_btn:
        st.markdown('<div class="new-consult-btn">', unsafe_allow_html=True)
        if st.button("➕ New Consultation", key="new_consult_top"):
            st.session_state.thread_id = None
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    # ─── Screen 2: Patient Q&A ───────────────────────────────────────────────
    if status == "active":
        render_phase_indicator(2)

        st.markdown(
            '<div class="section-header">'
            '<span class="icon">💬</span>'
            '<h2>Consultation — Question & Answer</h2>'
            '</div>',
            unsafe_allow_html=True
        )

        # Display initial AI response from the start endpoint if available
        if "initial_response" in st.session_state and st.session_state.initial_response:
            with st.chat_message("assistant"):
                st.markdown(st.session_state.initial_response)
                st.markdown(
                    f'<div class="chat-timestamp">{render_timestamp()}</div>',
                    unsafe_allow_html=True,
                )

        # Display resume AI response if available
        if "resume_response" in st.session_state and st.session_state.resume_response:
            with st.chat_message("assistant"):
                st.markdown(st.session_state.resume_response)
                st.markdown(
                    f'<div class="chat-timestamp">{render_timestamp()}</div>',
                    unsafe_allow_html=True,
                )
            st.session_state.resume_response = None

        # Chat separator before history
        if messages:
            render_chat_separator("Conversation History")

        # Display chat history with timestamps
        for i, msg in enumerate(messages):
            if msg["role"] == "patient":
                with st.chat_message("user"):
                    st.markdown(msg["content"])
                    ts = st.session_state.chat_timestamps[i] if i < len(st.session_state.chat_timestamps) else ""
                    if ts:
                        st.markdown(
                            f'<div class="chat-timestamp">{ts}</div>',
                            unsafe_allow_html=True,
                        )
            elif msg["role"] == "agent":
                with st.chat_message("assistant"):
                    st.markdown(msg["content"])
                    ts = st.session_state.chat_timestamps[i] if i < len(st.session_state.chat_timestamps) else ""
                    if ts:
                        st.markdown(
                            f'<div class="chat-timestamp">{ts}</div>',
                            unsafe_allow_html=True,
                        )

        # Check if we are waiting for user input
        if len(messages) > 0 and messages[-1]["role"] == "agent":
            patient_reply = st.chat_input("Type your response...")
            if patient_reply:
                if not patient_reply.strip():
                    st.warning("Please enter a valid response")
                else:
                    # Record timestamp for user message
                    st.session_state.chat_timestamps.append(render_timestamp())
                    # Add to UI immediately
                    st.session_state.temp_reply = patient_reply
                    try:
                        r = requests.post(
                            f"{API_URL}/consultation/resume",
                            json={
                                "thread_id": st.session_state.thread_id,
                                "message": patient_reply,
                            },
                            timeout=REQUEST_TIMEOUT,
                        )
                        if r.status_code == 200:
                            resume_data = r.json()
                            # Record timestamp for agent response
                            st.session_state.chat_timestamps.append(render_timestamp())
                            if "response" in resume_data and resume_data["response"]:
                                st.session_state.resume_response = resume_data["response"]
                            with st.spinner("Processing your response..."):
                                time.sleep(2)
                                st.rerun()
                        else:
                            st.error(f"Erreur lors de l'envoi: {r.status_code} - {r.text}")
                    except requests.exceptions.Timeout:
                        st.error("Timeout lors de l'envoi de la réponse")
                    except requests.exceptions.ConnectionError:
                        st.error("Erreur de connexion au serveur")
                    except Exception as e:
                        st.error(f"Erreur inattendue: {str(e)}")

    # ─── Screen 3: Physician Review ──────────────────────────────────────────
    elif status == "waiting_physician":
        render_phase_indicator(3)

        st.markdown(
            '<div class="section-header">'
            '<span class="icon">👨‍⚕️</span>'
            '<h2>Physician Review — Human-in-the-Loop</h2>'
            '</div>',
            unsafe_allow_html=True
        )

        # Info card
        st.markdown(
            '<div class="info-card">'
            '<h3>📋 Preliminary Assessment Complete</h3>'
            '<p>The AI has finished gathering information and has proposed an '
            'intermediate recommendation. A physician must now review and '
            'provide treatment guidance before the final report is generated.</p>'
            '</div>',
            unsafe_allow_html=True
        )

        # Interim care recommendation
        st.markdown('<div class="info-card">', unsafe_allow_html=True)
        st.markdown("#### 🏥 Interim Recommendation")
        interim_care = consultation.get("interim_care", "No recommendation available")
        st.markdown(f"<div style='background:#e8f4fd; padding:1rem; border-radius:0.7rem; border-left:4px solid #0d6efd; color:#1a2332; font-size:0.92rem;'>{interim_care}</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

        # Conversation history expander
        with st.expander("📜 View Full Conversation History"):
            for msg in messages:
                role_label = "🧑 Patient" if msg["role"] == "patient" else "🤖 System"
                role_color = "#495057" if msg["role"] == "patient" else "#0d6efd"
                st.markdown(
                    f"**<span style='color:{role_color}'>{role_label}</span>**: {msg['content']}",
                    unsafe_allow_html=True,
                )

        # Physician input card
        st.markdown('<div class="info-card">', unsafe_allow_html=True)
        st.markdown("#### ✍️ Physician Treatment Proposal")
        st.markdown(
            "<span style='color:#6c757d; font-size:0.85rem;'>"
            "Propose a treatment plan or clinical guidance. This will be incorporated "
            "into the final structured medical report."
            "</span>",
            unsafe_allow_html=True,
        )
        physician_treatment = st.text_area(
            "Treatment / Clinical Guidance:",
            value="Prescrire du paracétamol 1g et repos. Si aggravation sous 48h, reconsulter.",
            label_visibility="collapsed",
            height=100,
        )
        st.markdown("</div>", unsafe_allow_html=True)

        # Validate and generate button
        st.markdown('<div class="primary-btn">', unsafe_allow_html=True)
        if st.button("✅ Validate & Generate Report", use_container_width=True):
            if not physician_treatment.strip():
                st.error("Please propose a treatment before validating")
            else:
                with st.spinner("Generating your medical report..."):
                    try:
                        r = requests.post(
                            f"{API_URL}/consultation/resume",
                            json={
                                "thread_id": st.session_state.thread_id,
                                "physician_treatment": physician_treatment,
                            },
                            timeout=REQUEST_TIMEOUT,
                        )
                        if r.status_code == 200:
                            resume_data = r.json()
                            if "response" in resume_data and resume_data["response"]:
                                st.session_state.resume_response = resume_data["response"]
                            st.success("Report generated successfully!")
                            st.rerun()
                        else:
                            st.error(f"Erreur lors de la génération: {r.status_code} - {r.text}")
                    except requests.exceptions.Timeout:
                        st.error("Timeout lors de la génération du rapport")
                    except requests.exceptions.ConnectionError:
                        st.error("Erreur de connexion au serveur")
                    except Exception as e:
                        st.error(f"Erreur inattendue: {str(e)}")
        st.markdown("</div>", unsafe_allow_html=True)

    # ─── Screen 4: Final Report ──────────────────────────────────────────────
    elif consultation.get("next") == "FINISH":
        render_phase_indicator(4)

        st.markdown(
            '<div class="section-header">'
            '<span class="icon">📋</span>'
            '<h2>Final Medical Report</h2>'
            '</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="info-card" style="border-left:4px solid #198754;">'
            '<h3>✅ Consultation Complete</h3>'
            '<p>Your consultation has been completed. The structured medical report is ready below.</p>'
            '</div>',
            unsafe_allow_html=True
        )

        try:
            report_response = requests.get(
                f"{API_URL}/consultation/{st.session_state.thread_id}/report",
                timeout=REQUEST_TIMEOUT,
            )
            if report_response.status_code == 200:
                report_data = report_response.json()
                report = report_data.get("report", "Rapport non disponible.")
            else:
                st.error(f"Erreur lors de la récupération du rapport: {report_response.status_code}")
                report = "Erreur lors de la récupération du rapport."
        except requests.exceptions.Timeout:
            st.error("Timeout lors de la récupération du rapport")
            report = "Timeout lors de la récupération du rapport."
        except requests.exceptions.ConnectionError:
            st.error("Erreur de connexion au serveur")
            report = "Erreur de connexion au serveur."
        except Exception as e:
            st.error(f"Erreur inattendue: {str(e)}")
            report = f"Erreur: {str(e)}"

        # Report card
        st.markdown(
            '<div class="report-card">'
            '<h3 style="color:#198754; margin-bottom:1rem;">📋 Structured Medical Report</h3>',
            unsafe_allow_html=True
        )
        st.markdown(report)
        st.markdown("</div>", unsafe_allow_html=True)

        # New consultation button
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="primary-btn">', unsafe_allow_html=True)
        if st.button("🔄 Start New Consultation", use_container_width=True):
            st.session_state.thread_id = None
            st.session_state.chat_timestamps = []
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
