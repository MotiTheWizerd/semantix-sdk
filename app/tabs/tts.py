import streamlit as st
import asyncio
import base64

import sys
sys.path.insert(0, "c:/projects/glm-api/src/semantix-sdk")
from Gemini import Client as GeminiClient, Config as GeminiConfig
from Gemini.models import MODELS as GEMINI_MODELS
from Gemini.tts import TTS

from ..components import Settings
from ..clients import get_model_id


def parse_error_message(error: Exception) -> tuple[str, str, str]:
    """
    Parse error and return (title, message, icon) for friendly display.
    """
    error_str = str(error).lower()

    if "429" in error_str or "quota" in error_str or "rate" in error_str or "resource_exhausted" in error_str:
        return (
            "API Quota Exceeded",
            "You've reached your API usage limit. Please wait a few minutes and try again, or check your API plan.",
            "🚫"
        )

    if "401" in error_str or "403" in error_str or "unauthorized" in error_str or "api_key" in error_str:
        return (
            "Authentication Error",
            "Invalid or missing API key. Please check your API key configuration.",
            "🔑"
        )

    if "safety" in error_str or "blocked" in error_str or "policy" in error_str:
        return (
            "Content Policy",
            "The request was blocked due to content safety policies. Please try different text.",
            "⚠️"
        )

    if "timeout" in error_str or "connection" in error_str or "network" in error_str:
        return (
            "Network Error",
            "Unable to connect to the API. Please check your internet connection and try again.",
            "🌐"
        )

    return (
        "Error",
        str(error),
        "❌"
    )


def display_error(error: Exception):
    """Display a friendly error message in Streamlit."""
    title, message, icon = parse_error_message(error)
    st.error(f"{icon} **{title}**\n\n{message}")
    with st.expander("Technical Details"):
        st.code(str(error), language="text")


def get_tts_capable_models():
    """Get list of Gemini models that support TTS."""
    return [m for m in GEMINI_MODELS if "text_to_speech" in m.get("abilities", [])]


def render(settings: Settings):
    """Render the Text-to-Speech tab."""
    st.markdown("### 🔊 Text-to-Speech")

    if settings.provider != "Gemini":
        st.warning("TTS is only available with Gemini provider. Please select Gemini in the sidebar.")
        return

    st.markdown("Convert text to speech using Gemini's TTS models")

    # Get TTS-capable models
    tts_models = get_tts_capable_models()
    model_names = [m["name"] for m in tts_models]

    # Build voice options with characteristics
    voice_options = [f"{name} ({char})" for name, char in TTS.VOICES.items()]

    col1, col2 = st.columns(2)
    with col1:
        selected_model = st.selectbox(
            "TTS Model",
            model_names,
            index=0,
            key="gemini_tts_model"
        )
    with col2:
        selected_voice_display = st.selectbox(
            "Voice",
            voice_options,
            index=list(TTS.VOICES.keys()).index("Kore"),  # Default to Kore
            key="gemini_tts_voice"
        )
        # Extract just the voice name (before the parenthesis)
        selected_voice = selected_voice_display.split(" (")[0]

    tts_text = st.text_area(
        "Enter text to convert to speech",
        placeholder="Hello! This is a test of the Gemini text-to-speech system.",
        height=150
    )

    if st.button("🔊 Generate Speech", use_container_width=True):
        if tts_text:
            with st.spinner("🔊 Generating speech... This may take a moment."):
                try:
                    # Get the model ID from display name
                    model_id = get_model_id("Gemini", selected_model)
                    st.info(f"Using model: {model_id}")

                    # Use Gemini client
                    tts_client = GeminiClient(
                        model=model_id,
                        config=GeminiConfig()
                    )

                    result = asyncio.run(
                        tts_client.tts.create(
                            text=tts_text,
                            model=model_id,
                            voice=selected_voice
                        )
                    )

                    # Display result
                    if result and "data" in result:
                        for i, audio_data in enumerate(result["data"]):
                            if "b64_json" in audio_data:
                                audio_bytes = base64.b64decode(audio_data["b64_json"])

                                # Audio player
                                st.audio(audio_bytes, format="audio/wav")

                                # Download button
                                st.download_button(
                                    label="📥 Download Audio",
                                    data=audio_bytes,
                                    file_name="generated_speech.wav",
                                    mime="audio/wav",
                                    use_container_width=True
                                )

                        st.success("✅ Speech generated successfully!")
                    else:
                        st.warning("No audio data in response")
                        st.json(result)

                except Exception as e:
                    display_error(e)
        else:
            st.warning("Please enter text to convert to speech")
