import streamlit as st
from dataclasses import dataclass
from .clients import get_models_for_provider


@dataclass
class Settings:
    """Container for app settings from sidebar."""
    provider: str
    model: str
    enable_thinking: bool


def render_message(role: str, content: str, reasoning: str = None):
    """Render a chat message with styling."""
    if role == "user":
        st.markdown(f'<div class="user-message">{content}</div>', unsafe_allow_html=True)
    else:
        if reasoning:
            st.markdown(f'<div class="thinking-message">💭 {reasoning[:500]}{"..." if len(reasoning) > 500 else ""}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="ai-message">{content}</div>', unsafe_allow_html=True)


def render_header():
    """Render the main header."""
    st.markdown("""
    <div class="main-header">
        <h1>🤖 GLM Chat Studio</h1>
        <p>Powered by Zhipu AI - Chat, Vision & More</p>
    </div>
    """, unsafe_allow_html=True)


def render_sidebar() -> Settings:
    """Render sidebar and return settings."""
    with st.sidebar:
        st.markdown("## ⚙️ Settings")

        provider = st.selectbox(
            "Provider",
            ["GLM", "Gemini", "Mistral"],
            index=0,
            key="provider_select"
        )

        model_options = get_models_for_provider(provider)
        model = st.selectbox(
            "Model",
            model_options,
            index=0,
            key="model_select"
        )

        enable_thinking = st.toggle("Enable Thinking Mode", value=True)

        st.markdown("---")

        # Stats
        st.markdown("## 📊 Session Stats")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Messages", len(st.session_state.messages))
        with col2:
            st.metric("Provider", provider)

        st.markdown("---")

        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            if st.session_state.client:
                st.session_state.client.chat.clear()
            st.rerun()

        st.markdown("---")
        st.markdown("### 🎯 Quick Actions")

        if st.button("📝 Summarize last response", use_container_width=True):
            if st.session_state.messages:
                st.session_state.pending_prompt = "Please summarize your last response in 2-3 sentences."

        if st.button("🔍 Explain more", use_container_width=True):
            if st.session_state.messages:
                st.session_state.pending_prompt = "Can you explain that in more detail?"

    return Settings(
        provider=provider,
        model=model,
        enable_thinking=enable_thinking
    )


def render_footer():
    """Render the footer."""
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: #666; font-size: 0.85rem;'>"
        "Built with Streamlit & GLM SDK | Powered by Zhipu AI"
        "</div>",
        unsafe_allow_html=True
    )
