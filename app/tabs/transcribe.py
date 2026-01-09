import streamlit as st
import asyncio
import tempfile
import os
from audio_recorder_streamlit import audio_recorder

import sys
sys.path.insert(0, "c:/projects/glm-api/src/semantix-sdk")
from GLM import Client, Config

from ..components import Settings


def render(settings: Settings):
    """Render the audio transcription tab."""
    st.markdown("### 🎤 Audio Transcription")
    st.markdown("Convert speech to text using GLM ASR model")

    input_mode = st.radio(
        "Input Mode",
        ["🎙️ Record", "📁 Upload File"],
        horizontal=True,
        key="transcribe_mode"
    )

    audio_bytes = None
    audio_file = None
    transcribe_prompt = None

    if input_mode == "🎙️ Record":
        st.markdown("**Click the microphone to start recording:**")

        audio_bytes = audio_recorder(
            text="",
            recording_color="#e74c3c",
            neutral_color="#3498db",
            icon_size="2x",
            pause_threshold=2.0,
            key="audio_recorder"
        )

        if audio_bytes:
            st.audio(audio_bytes, format="audio/wav")
            st.success("Recording captured! Click 'Transcribe' to process.")

        transcribe_prompt = st.text_input(
            "Optional Context (helps with accuracy)",
            placeholder="e.g., Technical discussion about machine learning",
            key="transcribe_context_record"
        )

    else:  # Upload File mode
        audio_file = st.file_uploader(
            "Upload Audio File",
            type=["mp3", "wav", "flac", "m4a", "ogg", "webm", "aac"],
            key="audio_upload"
        )

        transcribe_prompt = st.text_input(
            "Optional Context (helps with accuracy)",
            placeholder="e.g., Technical discussion about machine learning",
            key="transcribe_context_upload"
        )

        if audio_file:
            st.audio(audio_file, format=f"audio/{audio_file.name.split('.')[-1]}")

    if st.button("🎤 Transcribe", use_container_width=True):
        tmp_path = None

        try:
            if input_mode == "🎙️ Record" and audio_bytes:
                with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
                    tmp.write(audio_bytes)
                    tmp_path = tmp.name

            elif input_mode == "📁 Upload File" and audio_file:
                with tempfile.NamedTemporaryFile(delete=False, suffix=f".{audio_file.name.split('.')[-1]}") as tmp:
                    tmp.write(audio_file.getvalue())
                    tmp_path = tmp.name

            if tmp_path:
                transcribe_client = Client(
                    model="glm-asr-2512",
                    config=Config()
                )

                with st.spinner("🎤 Transcribing audio..."):
                    result = asyncio.run(
                        transcribe_client.transcript.generate(
                            file=tmp_path,
                            prompt=transcribe_prompt if transcribe_prompt else None
                        )
                    )

                    if result:
                        st.markdown("### 📝 Transcription Result")
                        st.markdown(f"**Model:** {result.get('model', 'N/A')}")
                        st.markdown("---")
                        st.markdown(result.get("text", "No transcription returned"))

                        with st.expander("🔍 Raw Response"):
                            st.json(result)
                    else:
                        st.warning("No result returned from API")
            else:
                st.warning("Please record audio or upload a file first")

        except Exception as e:
            st.error(f"Error: {str(e)}")
        finally:
            if tmp_path and os.path.exists(tmp_path):
                os.unlink(tmp_path)
