import streamlit as st
from pathlib import Path


def setup_page():
    """Configure Streamlit page settings."""
    st.set_page_config(
        page_title="GLM Chat",
        page_icon="🤖",
        layout="wide",
        initial_sidebar_state="expanded"
    )


def init_session_state():
    """Initialize session state variables."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "client" not in st.session_state:
        st.session_state.client = None
    if "pending_prompt" not in st.session_state:
        st.session_state.pending_prompt = None
    if "current_provider" not in st.session_state:
        st.session_state.current_provider = None
    if "current_model" not in st.session_state:
        st.session_state.current_model = None


def load_styles():
    """Load and inject CSS styles."""
    css_path = Path(__file__).parent / "styles.css"
    with open(css_path) as f:
        css = f.read()
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
