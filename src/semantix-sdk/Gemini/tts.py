import asyncio
import base64
import wave
import io


class TTS:
    """Text-to-Speech module for Gemini Client."""

    # Known TTS models
    TTS_MODELS = [
        "gemini-2.5-flash-preview-tts",
        "gemini-2.5-pro-preview-tts",
    ]

    # Available voices with their characteristics
    VOICES = {
        "Zephyr": "Bright",
        "Puck": "Upbeat",
        "Charon": "Informative",
        "Kore": "Firm",
        "Fenrir": "Excitable",
        "Leda": "Youthful",
        "Orus": "Firm",
        "Aoede": "Breezy",
        "Callirrhoe": "Easy-going",
        "Autonoe": "Bright",
        "Enceladus": "Breathy",
        "Iapetus": "Clear",
        "Umbriel": "Easy-going",
        "Algieba": "Smooth",
        "Despina": "Smooth",
        "Erinome": "Clear",
        "Algenib": "Gravelly",
        "Rasalgethi": "Informative",
        "Laomedeia": "Upbeat",
        "Achernar": "Soft",
        "Alnilam": "Firm",
        "Schedar": "Even",
        "Gacrux": "Mature",
        "Pulcherrima": "Forward",
        "Achird": "Friendly",
        "Zubenelgenubi": "Casual",
        "Vindemiatrix": "Gentle",
        "Sadachbia": "Lively",
        "Sadaltager": "Knowledgeable",
        "Sulafat": "Warm",
    }

    def __init__(self, client):
        self.client = client

    def _pcm_to_wav(self, pcm_data: bytes, channels: int = 1, rate: int = 24000, sample_width: int = 2) -> bytes:
        """Convert raw PCM to WAV format using wave module."""
        buffer = io.BytesIO()
        with wave.open(buffer, "wb") as wf:
            wf.setnchannels(channels)
            wf.setsampwidth(sample_width)
            wf.setframerate(rate)
            wf.writeframes(pcm_data)
        return buffer.getvalue()

    async def create(
        self,
        text: str,
        model: str = None,
        voice: str = "Kore",
    ) -> dict:
        """
        Generate speech from text using Gemini TTS model.

        Args:
            text: Text to convert to speech
            model: Model to use. Defaults to "gemini-2.5-flash-preview-tts"
            voice: Voice name (default: "Kore")

        Returns:
            dict with generated audio data:
            {
                "data": [
                    {
                        "b64_json": "<base64-encoded-wav>",
                        "mime_type": "audio/wav"
                    }
                ]
            }
        """
        from google.genai import types

        # Determine model to use
        use_model = model or self.client.model

        # Check if model is a TTS model
        is_tts_model = any(tts_model in use_model.lower() for tts_model in self.TTS_MODELS)
        if not is_tts_model and "tts" not in use_model.lower():
            use_model = "gemini-2.5-flash-preview-tts"
            print(f"[Gemini] Model {model or self.client.model} is not a TTS model, using {use_model}")

        print(f"[Gemini] TTS request: model={use_model}, voice={voice}")

        # Build generation config with speech settings
        config = types.GenerateContentConfig(
            response_modalities=["AUDIO"],
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(
                        voice_name=voice,
                    )
                )
            ),
        )

        max_retries = 5
        last_error = None

        for attempt in range(max_retries):
            try:
                genai_client = self.client._genai_client

                # Use async generate_content
                response = await genai_client.aio.models.generate_content(
                    model=use_model,
                    contents=text,
                    config=config
                )

                # Extract audio from response
                audio_data = []
                if response.candidates:
                    for candidate in response.candidates:
                        if candidate.content and candidate.content.parts:
                            for part in candidate.content.parts:
                                if hasattr(part, 'inline_data') and part.inline_data:
                                    # Get raw PCM data
                                    pcm_data = part.inline_data.data

                                    # Decode if it's base64 encoded
                                    if isinstance(pcm_data, str):
                                        pcm_data = base64.b64decode(pcm_data)

                                    # Convert PCM to WAV
                                    wav_data = self._pcm_to_wav(pcm_data)

                                    audio_data.append({
                                        "b64_json": base64.b64encode(wav_data).decode("utf-8"),
                                        "mime_type": "audio/wav"
                                    })

                if not audio_data:
                    raise Exception("No audio generated in response")

                print(f"[Gemini] TTS generated successfully: {len(audio_data)} audio(s)")

                return {"data": audio_data}

            except Exception as e:
                last_error = e
                error_str = str(e).lower()
                print(f"[Gemini] Error: {e}")

                if "429" in error_str or "rate" in error_str or "quota" in error_str:
                    if attempt < max_retries - 1:
                        wait_time = 5 * (attempt + 1)
                        print(f"[Gemini] Rate limited. Retrying in {wait_time}s... (attempt {attempt + 1}/{max_retries})")
                        await asyncio.sleep(wait_time)
                        continue
                raise

        if last_error:
            raise last_error
