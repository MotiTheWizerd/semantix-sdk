import json
import asyncio
import aiohttp
import tempfile
from pathlib import Path

try:
    from pydub import AudioSegment
    HAS_PYDUB = True
except ImportError:
    HAS_PYDUB = False


class Transcript:
    """Transcription (Speech-to-Text) module for GLM Client."""

    def __init__(self, client):
        self.client = client

    def _convert_to_mono(self, file_path: str) -> str:
        """Convert audio file to mono channel. Returns path to mono file."""
        if not HAS_PYDUB:
            print("[GLM] pydub not installed, skipping mono conversion")
            return file_path

        try:
            audio = AudioSegment.from_file(file_path)

            # Check if already mono
            if audio.channels == 1:
                print(f"[GLM] Audio already mono ({audio.channels} channel)")
                return file_path

            print(f"[GLM] Converting from {audio.channels} channels to mono")

            # Convert to mono
            mono_audio = audio.set_channels(1)

            # Save to temp file
            suffix = Path(file_path).suffix or ".wav"
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
            tmp.close()

            mono_audio.export(tmp.name, format=suffix.lstrip("."))
            print(f"[GLM] Mono conversion complete: {tmp.name}")

            return tmp.name
        except Exception as e:
            print(f"[GLM] Mono conversion failed: {e}, using original file")
            return file_path

    def _get_mime_type(self, file_path: str) -> str:
        """Get MIME type from audio file extension."""
        ext = Path(file_path).suffix.lower()
        mime_types = {
            ".mp3": "audio/mpeg",
            ".wav": "audio/wav",
            ".flac": "audio/flac",
            ".m4a": "audio/mp4",
            ".ogg": "audio/ogg",
            ".webm": "audio/webm",
            ".aac": "audio/aac",
        }
        return mime_types.get(ext, "audio/mpeg")

    async def generate(
        self,
        file: str = None,
        prompt: str = None,
        model: str = "glm-asr-2512",
        stream: bool = False
    ) -> dict:
        """
        Transcribe audio to text using GLM ASR model.

        Can be used in two modes:
        1. File mode: Pass an audio file to transcribe
        2. Prompt mode: Pass text prompt directly (for testing/playground)

        Args:
            file: Local file path to audio file (optional)
            prompt: Text prompt - required if no file provided
            model: Model to use (default: glm-asr-2512)
            stream: Enable streaming response

        Returns:
            dict with transcription result:
            {
                "id": str,
                "created": int,
                "request_id": str,
                "model": str,
                "text": str  # The transcribed text
            }
        """
        if not file and not prompt:
            raise ValueError("Must provide either 'file' or 'prompt'")

        api_url = f"{self.client.config.base_url}/audio/transcriptions"

        headers = {
            "Authorization": f"Bearer {self.client.api_key}"
        }

        max_retries = 5
        last_error = None

        for attempt in range(max_retries):
            try:
                async with aiohttp.ClientSession() as session:
                    # Build multipart form data
                    data = aiohttp.FormData()
                    data.add_field("model", model)
                    data.add_field("stream", str(stream).lower())

                    if file:
                        # File mode: transcribe audio file
                        file_path = Path(file)
                        if not file_path.exists():
                            raise FileNotFoundError(f"Audio file not found: {file}")

                        # Convert to mono if needed (API requires mono channel)
                        mono_file = self._convert_to_mono(str(file_path))
                        mono_path = Path(mono_file)

                        print(f"[GLM] Transcription request: model={model}, file={mono_path.name}")
                        data.add_field(
                            "file",
                            open(mono_path, "rb"),
                            filename=mono_path.name,
                            content_type=self._get_mime_type(str(mono_path))
                        )
                        if prompt:
                            data.add_field("prompt", prompt)
                    else:
                        # Prompt-only mode
                        print(f"[GLM] Transcription request: model={model}, prompt-only mode")
                        data.add_field("prompt", prompt)

                    async with session.post(api_url, data=data, headers=headers) as response:
                        if response.status == 429:
                            if attempt < max_retries - 1:
                                wait_time = 5 * (attempt + 1)
                                print(f"[GLM] Rate limited. Retrying in {wait_time}s... (attempt {attempt + 1}/{max_retries})")
                                await asyncio.sleep(wait_time)
                                continue

                        if response.status >= 400:
                            error_body = await response.text()
                            print(f"[GLM] Raw error response: {error_body}")
                            try:
                                error_json = json.loads(error_body)
                                error_msg = error_json.get("error", {}).get("message", error_body)
                            except json.JSONDecodeError:
                                error_msg = error_body
                            raise Exception(f"GLM API Error: {error_msg}")

                        result = await response.json()
                        print(f"[GLM] Transcription completed: {len(result.get('text', ''))} chars")
                        return result

            except aiohttp.ClientResponseError as e:
                last_error = e
                if e.status == 429 and attempt < max_retries - 1:
                    wait_time = 5 * (attempt + 1)
                    print(f"[GLM] Rate limited. Retrying in {wait_time}s... (attempt {attempt + 1}/{max_retries})")
                    await asyncio.sleep(wait_time)
                else:
                    raise

        if last_error:
            raise last_error
