import streamlit as st
import asyncio
import base64

import sys
sys.path.insert(0, "c:/projects/glm-api/src/semantix-sdk")
from GLM import Client as GLMClient, Config as GLMConfig
from Gemini import Client as GeminiClient, Config as GeminiConfig
from Gemini.models import MODELS as GEMINI_MODELS

from ..components import Settings
from ..clients import get_model_id


def parse_error_message(error: Exception) -> tuple[str, str, str]:
    """
    Parse error and return (title, message, icon) for friendly display.

    Returns:
        tuple: (title, message, icon) for st.error display
    """
    error_str = str(error).lower()

    # Quota/Rate limit errors
    if "429" in error_str or "quota" in error_str or "rate" in error_str or "resource_exhausted" in error_str:
        return (
            "API Quota Exceeded",
            "You've reached your API usage limit. Please wait a few minutes and try again, or check your API plan.",
            "🚫"
        )

    # Authentication errors
    if "401" in error_str or "403" in error_str or "unauthorized" in error_str or "api_key" in error_str:
        return (
            "Authentication Error",
            "Invalid or missing API key. Please check your API key configuration.",
            "🔑"
        )

    # Content safety/policy errors
    if "safety" in error_str or "blocked" in error_str or "policy" in error_str or "content" in error_str:
        return (
            "Content Policy",
            "The request was blocked due to content safety policies. Please try a different prompt.",
            "⚠️"
        )

    # Network errors
    if "timeout" in error_str or "connection" in error_str or "network" in error_str:
        return (
            "Network Error",
            "Unable to connect to the API. Please check your internet connection and try again.",
            "🌐"
        )

    # Model not found
    if "model" in error_str and ("not found" in error_str or "invalid" in error_str):
        return (
            "Model Error",
            "The selected model is not available. Please try a different model.",
            "🤖"
        )

    # Generic error
    return (
        "Error",
        str(error),
        "❌"
    )


def display_error(error: Exception):
    """Display a friendly error message in Streamlit."""
    title, message, icon = parse_error_message(error)

    st.error(f"{icon} **{title}**\n\n{message}")

    # Show technical details in expander for debugging
    with st.expander("Technical Details"):
        st.code(str(error), language="text")


def get_image_capable_models():
    """Get list of Gemini models that support image generation."""
    return [m for m in GEMINI_MODELS if "image_generation" in m.get("abilities", [])]


def render(settings: Settings):
    """Render the image generation tab."""
    st.markdown("### 🎨 Image Generation")

    # Provider-specific info
    if settings.provider == "Gemini":
        st.markdown("Generate images using Gemini's image generation models")

        # Get image-capable models
        image_models = get_image_capable_models()
        model_names = [m["name"] for m in image_models]

        col1, col2 = st.columns(2)
        with col1:
            selected_model = st.selectbox(
                "Image Model",
                model_names,
                index=0,
                key="gemini_image_model"
            )
        with col2:
            gen_size = st.selectbox(
                "Aspect Ratio",
                ["1:1", "16:9", "9:16", "4:3", "3:4"],
                index=0
            )
        gen_quality = None
    else:
        st.markdown("Generate images from text prompts using CogView-4")
        selected_model = "cogView-4-250304"

        col1, col2 = st.columns(2)
        with col1:
            gen_size = st.selectbox(
                "Image Size",
                ["1024x1024", "768x1344", "1344x768", "960x960", "720x1280", "1280x720"],
                index=0
            )
        with col2:
            gen_quality = st.selectbox(
                "Quality",
                ["standard", "hd"],
                index=0
            )

    gen_prompt = st.text_area(
        "Describe the image you want to generate",
        placeholder="A cute little kitten sitting on a sunny windowsill, with the background of blue sky and white clouds.",
        height=120
    )

    if st.button("🎨 Generate Image", use_container_width=True):
        if gen_prompt:
            with st.spinner("🎨 Generating image... This may take a moment."):
                try:
                    if settings.provider == "Gemini":
                        # Get the model ID from display name
                        model_id = get_model_id("Gemini", selected_model)
                        st.info(f"Using model: {model_id}")

                        # Use Gemini client with selected model
                        gen_client = GeminiClient(
                            model=model_id,
                            config=GeminiConfig()
                        )
                        result = asyncio.run(
                            gen_client.image.create(
                                prompt=gen_prompt,
                                model=model_id,  # Pass model explicitly to create()
                                aspect_ratio=gen_size
                            )
                        )
                    else:
                        # Use GLM client
                        gen_client = GLMClient(
                            model=selected_model,
                            config=GLMConfig()
                        )
                        result = asyncio.run(
                            gen_client.image.create(
                                prompt=gen_prompt,
                                size=gen_size,
                                quality=gen_quality
                            )
                        )

                    # Display result
                    if result and "data" in result:
                        for i, img_data in enumerate(result["data"]):
                            # Handle base64 response (Gemini)
                            if "b64_json" in img_data:
                                image_bytes = base64.b64decode(img_data["b64_json"])
                                st.image(image_bytes, caption="Generated Image", use_container_width=True)

                                # Download button for base64 images
                                st.download_button(
                                    label="📥 Download Image",
                                    data=image_bytes,
                                    file_name="generated_image.png",
                                    mime=img_data.get("mime_type", "image/png"),
                                    use_container_width=True
                                )
                            # Handle URL response (GLM)
                            elif "url" in img_data:
                                st.image(img_data["url"], caption="Generated Image", use_container_width=True)
                                st.markdown(f"[📥 Download Image]({img_data['url']})")

                        st.success("✅ Image generated successfully!")
                    else:
                        st.warning("No image data in response")
                        st.json(result)

                except Exception as e:
                    display_error(e)
        else:
            st.warning("Please enter a prompt to generate an image")
