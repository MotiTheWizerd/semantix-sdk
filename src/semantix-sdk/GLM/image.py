import json
import base64
import asyncio
import aiohttp
from pathlib import Path
from io import BytesIO

try:
    from PIL import Image as PILImage
    HAS_PIL = True
except ImportError:
    HAS_PIL = False


class Image:
    """Image/Vision module for GLM Client."""

    # Max dimension for images (width or height)
    MAX_IMAGE_SIZE = 1024

    def __init__(self, client):
        self.client = client

    def _resize_image(self, image_data: bytes, max_size: int = None) -> bytes:
        """Resize image if it exceeds max dimensions."""
        if not HAS_PIL:
            return image_data

        max_size = max_size or self.MAX_IMAGE_SIZE

        img = PILImage.open(BytesIO(image_data))
        width, height = img.size

        # Only resize if image is larger than max_size
        if width <= max_size and height <= max_size:
            return image_data

        # Calculate new dimensions maintaining aspect ratio
        if width > height:
            new_width = max_size
            new_height = int(height * (max_size / width))
        else:
            new_height = max_size
            new_width = int(width * (max_size / height))

        print(f"[GLM] Resizing image from {width}x{height} to {new_width}x{new_height}")

        # Resize image
        img = img.resize((new_width, new_height), PILImage.Resampling.LANCZOS)

        # Convert back to bytes
        buffer = BytesIO()
        img_format = img.format or "PNG"
        if img.mode == "RGBA" and img_format == "JPEG":
            img = img.convert("RGB")
        img.save(buffer, format=img_format, quality=85)
        return buffer.getvalue()

    def _file_to_base64(self, file_path: str, max_size: int = None) -> str:
        """Convert a local file to base64 string, resizing if needed."""
        path = Path(file_path)
        with open(path, "rb") as f:
            image_data = f.read()

        # Resize if PIL is available
        image_data = self._resize_image(image_data, max_size)

        return base64.b64encode(image_data).decode("utf-8")

    def _get_mime_type(self, file_path: str) -> str:
        """Get MIME type from file extension."""
        ext = Path(file_path).suffix.lower()
        mime_types = {
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".gif": "image/gif",
            ".webp": "image/webp",
            ".bmp": "image/bmp",
        }
        return mime_types.get(ext, "image/png")

    def _get_mime_from_content_type(self, content_type: str) -> str:
        """Extract MIME type from Content-Type header."""
        if content_type:
            return content_type.split(";")[0].strip()
        return "image/png"

    async def _download_image(self, url: str) -> tuple[bytes, str]:
        """Download image from URL. Returns (image_bytes, mime_type)."""
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status != 200:
                    raise Exception(f"Failed to download image: HTTP {response.status}")

                content_type = response.headers.get("Content-Type", "image/png")
                mime_type = self._get_mime_from_content_type(content_type)
                image_data = await response.read()

                print(f"[GLM] Downloaded image: {len(image_data)} bytes, {mime_type}")
                return image_data, mime_type

    async def _download_and_resize_url(self, url: str, max_size: int = None) -> tuple[str, str]:
        """Download image from URL and resize if needed. Returns (base64_data, mime_type)."""
        max_size = max_size or self.MAX_IMAGE_SIZE

        image_data, mime_type = await self._download_image(url)

        # Resize if needed
        resized_data = self._resize_image(image_data, max_size)
        print(f"[GLM] After resize: {len(resized_data)} bytes")

        return base64.b64encode(resized_data).decode("utf-8"), mime_type

    def resize_to_base64(self, image_data: bytes, max_size: int = None) -> str:
        """Resize image and return as base64 string. Reusable utility method."""
        max_size = max_size or self.MAX_IMAGE_SIZE
        resized_data = self._resize_image(image_data, max_size)
        return base64.b64encode(resized_data).decode("utf-8")

    async def describe(
        self,
        prompt: str,
        url: str = None,
        file: str = None,
        thinking: bool = False,
        max_size: int = None
    ):
        """
        Describe or analyze an image using GLM vision model.

        Args:
            prompt: Question or instruction about the image
            url: URL of the image (use this OR file, not both)
            file: Local file path (will be converted to base64)
            thinking: Enable reasoning/thinking mode
            max_size: Max image dimension (width/height). Defaults to 1024.

        Yields:
            Stream of response chunks (if streaming) or full response
        """
        if not url and not file:
            raise ValueError("Must provide either 'url' or 'file'")

        # Build multimodal content array
        content = []

        if url:
            # Download and resize URL image to control size
            base64_data, mime_type = await self._download_and_resize_url(url, max_size)
            content.append({
                "type": "image_url",
                "image_url": {"url": f"data:{mime_type};base64,{base64_data}"}
            })
        elif file:
            mime_type = self._get_mime_type(file)
            base64_data = self._file_to_base64(file, max_size)
            content.append({
                "type": "image_url",
                "image_url": {"url": f"data:{mime_type};base64,{base64_data}"}
            })

        content.append({
            "type": "text",
            "text": prompt
        })

        api_url = f"{self.client.config.base_url}/chat/completions"
        stream = self.client.config.is_stream

        headers = {
            "Authorization": f"Bearer {self.client.api_key}",
            "Accept-Language": "en-US,en",
            "Content-Type": "application/json"
        }

        # GLM API uses lowercase model names
        model_name = self.client.model.lower()

        payload = {
            "model": model_name,
            "messages": [{"role": "user", "content": content}]
        }

        # Only add optional parameters if needed
        if stream:
            payload["stream"] = True
        if thinking:
            payload["thinking"] = {"type": "enabled"}

        print(f"[GLM] Vision request to {self.client.model} (stream={stream}, thinking={thinking})...")
        print(f"[GLM] Image source: {url[:100] if url else file if file else 'None'}")
        print(f"[GLM] Base64 payload size: {len(base64_data)} chars")

        max_retries = 5
        last_error = None
        accumulated_response = ""
        accumulated_reasoning = ""

        for attempt in range(max_retries):
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.post(api_url, json=payload, headers=headers) as response:
                        if response.status == 429:
                            if attempt < max_retries - 1:
                                wait_time = 5 * (attempt + 1)
                                print(f"[GLM] Rate limited. Retrying in {wait_time}s... (attempt {attempt + 1}/{max_retries})")
                                await asyncio.sleep(wait_time)
                                continue

                        # Handle errors with detailed message
                        if response.status >= 400:
                            error_body = await response.text()
                            print(f"[GLM] Raw error response: {error_body}")
                            try:
                                error_json = json.loads(error_body)
                                error_msg = error_json.get("error", {}).get("message", error_body)
                                error_code = error_json.get("error", {}).get("code", "unknown")
                                print(f"[GLM] Error code: {error_code}")
                            except json.JSONDecodeError:
                                error_msg = error_body

                            print(f"[GLM] API Error {response.status}: {error_msg}")
                            raise Exception(f"GLM API Error: {error_msg}")

                        if stream:
                            async for line in response.content:
                                line = line.decode('utf-8').strip()
                                if line.startswith('data: '):
                                    data = line[6:]
                                    if data and data != '[DONE]':
                                        try:
                                            chunk = json.loads(data)
                                            delta = chunk.get("choices", [{}])[0].get("delta", {})
                                            if "reasoning_content" in delta:
                                                accumulated_reasoning += delta["reasoning_content"]
                                            if "content" in delta:
                                                accumulated_response += delta["content"]
                                        except json.JSONDecodeError:
                                            pass
                                        yield data
                        else:
                            result = await response.json()
                            accumulated_response = result.get("choices", [{}])[0].get("message", {}).get("content", "")
                            yield result

                        return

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

    async def create(
        self,
        prompt: str,
        model: str = "cogView-4-250304",
        size: str = "1024x1024",
        quality: str = "standard",
        resize_output: int = None
    ):
        """
        Generate an image from a text prompt using GLM image generation model.

        Args:
            prompt: Text description of the image to generate
            model: Model to use (default: cogView-4-250304)
            size: Image size, e.g. "1024x1024", "768x1344", "1344x768"
            quality: Image quality - "standard" or "hd"
            resize_output: If set, download and resize output image to this max dimension.
                          Returns base64 data instead of URL.

        Returns:
            dict with generated image URL/base64 and metadata
        """
        api_url = f"{self.client.config.base_url}/images/generations"

        headers = {
            "Authorization": f"Bearer {self.client.api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": model,
            "prompt": prompt,
            "size": size,
            "quality": quality
        }

        print(f"[GLM] Image generation request: model={model}, size={size}, quality={quality}")

        max_retries = 5
        last_error = None

        for attempt in range(max_retries):
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.post(api_url, json=payload, headers=headers) as response:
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
                        print(f"[GLM] Image generated successfully")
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
