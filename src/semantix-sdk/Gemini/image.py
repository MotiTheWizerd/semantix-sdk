import asyncio
import math


class Image:
    """Image generation module for Gemini Client."""

    # Size string to aspect ratio mapping
    SIZE_TO_ASPECT_RATIO = {
        "1024x1024": "1:1",
        "1344x768": "16:9",
        "768x1344": "9:16",
        "1024x768": "4:3",
        "768x1024": "3:4",
    }

    # Valid aspect ratios for Gemini
    VALID_ASPECT_RATIOS = ["1:1", "16:9", "9:16", "4:3", "3:4"]

    def __init__(self, client):
        self.client = client

    def _parse_size_to_aspect_ratio(self, size: str) -> str:
        """
        Convert size string (e.g., "1024x1024") to aspect ratio.
        If exact match not found, calculates closest aspect ratio.
        """
        if size in self.SIZE_TO_ASPECT_RATIO:
            return self.SIZE_TO_ASPECT_RATIO[size]

        # Try to parse and calculate aspect ratio
        try:
            parts = size.lower().split("x")
            if len(parts) == 2:
                width, height = int(parts[0]), int(parts[1])
                ratio = width / height

                # Find closest matching aspect ratio
                aspect_ratios = {
                    "1:1": 1.0,
                    "16:9": 16 / 9,
                    "9:16": 9 / 16,
                    "4:3": 4 / 3,
                    "3:4": 3 / 4,
                }

                closest = min(aspect_ratios.items(), key=lambda x: abs(x[1] - ratio))
                print(f"[Gemini] Mapped size {size} to aspect ratio {closest[0]}")
                return closest[0]
        except (ValueError, ZeroDivisionError):
            pass

        # Default to square if parsing fails
        print(f"[Gemini] Could not parse size '{size}', defaulting to 1:1")
        return "1:1"

    async def create(
        self,
        prompt: str,
        model: str = None,
        size: str = None,
        aspect_ratio: str = None,
        image_size: str = None,
    ) -> dict:
        """
        Generate an image from a text prompt using Gemini image generation model.

        Args:
            prompt: Text description of the image to generate
            model: Model to use. Defaults to client's model or "gemini-2.5-flash-image"
            size: Image size in "WIDTHxHEIGHT" format (e.g., "1024x1024").
                  Converted to aspect_ratio internally.
            aspect_ratio: Direct aspect ratio ("1:1", "16:9", "9:16", "4:3", "3:4")
            image_size: Resolution for Gemini 3 Pro only ("1K", "2K", "4K")

        Returns:
            dict with generated image data:
            {
                "data": [
                    {
                        "b64_json": "<base64-encoded-image>",
                        "mime_type": "image/png"
                    }
                ]
            }
        """
        from google.genai import types

        # Determine model to use - prefer explicitly passed model
        use_model = model or self.client.model

        # List of known image generation models
        IMAGE_GEN_MODELS = [
            "gemini-3-pro-image-preview",
            "gemini-2.5-flash-image",
            "gemini-2.0-flash-preview-image-generation",
        ]

        # Check if model supports image generation
        is_image_model = any(img_model in use_model.lower() for img_model in IMAGE_GEN_MODELS)
        if not is_image_model and "image" not in use_model.lower():
            # Default to image generation model if current model doesn't support it
            use_model = "gemini-2.5-flash-image"
            print(f"[Gemini] Model {model or self.client.model} may not support image generation, using {use_model}")

        # Determine aspect ratio
        final_aspect_ratio = None
        if aspect_ratio:
            if aspect_ratio in self.VALID_ASPECT_RATIOS:
                final_aspect_ratio = aspect_ratio
            else:
                print(f"[Gemini] Invalid aspect_ratio '{aspect_ratio}', ignoring")
        elif size:
            final_aspect_ratio = self._parse_size_to_aspect_ratio(size)

        print(f"[Gemini] Image generation request: model={use_model}, aspect_ratio={final_aspect_ratio}, image_size={image_size}")

        # Build generation config
        config_kwargs = {
            "response_modalities": ["IMAGE"],
        }

        # Build image config if we have parameters
        image_config_kwargs = {}
        if final_aspect_ratio:
            image_config_kwargs["aspect_ratio"] = final_aspect_ratio
        if image_size:
            image_config_kwargs["image_size"] = image_size

        if image_config_kwargs:
            config_kwargs["image_config"] = types.ImageConfig(**image_config_kwargs)

        config = types.GenerateContentConfig(**config_kwargs)

        max_retries = 5
        last_error = None

        for attempt in range(max_retries):
            try:
                genai_client = self.client._genai_client

                # Use async generate_content
                response = await genai_client.aio.models.generate_content(
                    model=use_model,
                    contents=prompt,
                    config=config
                )

                # Extract images from response
                images = []
                if response.candidates:
                    for candidate in response.candidates:
                        if candidate.content and candidate.content.parts:
                            for part in candidate.content.parts:
                                if hasattr(part, 'inline_data') and part.inline_data:
                                    images.append({
                                        "b64_json": part.inline_data.data,
                                        "mime_type": part.inline_data.mime_type or "image/png"
                                    })

                if not images:
                    raise Exception("No images generated in response")

                print(f"[Gemini] Image generated successfully: {len(images)} image(s)")

                return {"data": images}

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
