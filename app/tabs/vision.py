import streamlit as st
import asyncio
from ..components import Settings
from ..clients import get_vision_response

# Import GLM Client directly for vision (requires specific model)
import sys
sys.path.insert(0, "c:/projects/glm-api/src/semantix-sdk")
from GLM import Client, Config


def render(settings: Settings):
    """Render the vision/image analysis tab."""
    st.markdown("### 🖼️ Image Analysis")

    image_source = st.radio(
        "Image Source",
        ["URL", "Upload"],
        horizontal=True
    )

    image_url = None
    uploaded_file = None

    if image_source == "URL":
        image_url = st.text_input(
            "Image URL",
            placeholder="https://example.com/image.jpg"
        )
        if image_url:
            try:
                st.image(image_url, caption="Preview", width=300)
            except:
                st.warning("Could not load image preview")
    else:
        uploaded_file = st.file_uploader(
            "Upload Image",
            type=["png", "jpg", "jpeg", "gif", "webp"]
        )
        if uploaded_file:
            st.image(uploaded_file, caption="Preview", width=300)

    vision_prompt = st.text_area(
        "What would you like to know about this image?",
        placeholder="Describe the image in detail...",
        height=100
    )

    if st.button("🔍 Analyze Image", use_container_width=True):
        if (image_url or uploaded_file) and vision_prompt:
            vision_client = Client(
                model="glm-4.6v",
                config=Config(is_stream=False, response_format="json")
            )

            response = ""
            reasoning = ""

            with st.spinner("🔍 Analyzing image..."):
                try:
                    if image_url:
                        response, reasoning = asyncio.run(
                            get_vision_response(
                                vision_client,
                                vision_prompt,
                                image_url=image_url,
                                thinking=settings.enable_thinking
                            )
                        )
                    elif uploaded_file:
                        st.warning("File upload not yet supported. Please use URL.")

                    if reasoning:
                        with st.expander("💭 Thinking Process", expanded=False):
                            st.markdown(reasoning)

                    if response:
                        st.markdown("### 📝 Analysis Result")
                        st.markdown(response)

                except Exception as e:
                    st.error(f"Error: {str(e)}")
        else:
            st.warning("Please provide an image and a prompt")
