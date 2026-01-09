import streamlit as st
import asyncio
from ..components import render_message, Settings
from ..clients import create_client, get_model_id, get_chat_response


def render(settings: Settings):
    """Render the chat tab."""
    chat_container = st.container()

    with chat_container:
        for msg in st.session_state.messages:
            render_message(msg["role"], msg["content"], msg.get("reasoning"))

    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

    # Handle pending prompts from quick actions
    pending = st.session_state.pending_prompt
    if pending:
        st.session_state.pending_prompt = None
        prompt = pending
    else:
        prompt = st.chat_input("Type your message here...")

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})

        model_id = get_model_id(settings.provider, settings.model)

        # Recreate client if provider or model changed
        provider_changed = st.session_state.current_provider != settings.provider
        model_changed = st.session_state.current_model != settings.model

        if not st.session_state.client or provider_changed or model_changed:
            st.session_state.client = create_client(settings.provider, model_id)
            st.session_state.current_provider = settings.provider
            st.session_state.current_model = settings.model

        with st.spinner("🤔 Thinking..."):
            try:
                response, reasoning = asyncio.run(
                    get_chat_response(st.session_state.client, prompt)
                )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response,
                    "reasoning": reasoning if settings.enable_thinking else None
                })
            except Exception as e:
                st.error(f"Error: {str(e)}")

        st.rerun()
