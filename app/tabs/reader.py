import streamlit as st
import asyncio

import sys
sys.path.insert(0, "c:/projects/glm-api/src/semantix-sdk")
from GLM import Client, Config

from ..components import Settings


def render(settings: Settings):
    """Render the web reader tab."""
    st.markdown("### 📖 Web Reader")
    st.markdown("Read and parse web page content")

    reader_url = st.text_input(
        "URL to Read",
        placeholder="https://example.com/article",
        key="reader_url"
    )

    col1, col2 = st.columns(2)
    with col1:
        keep_images = st.checkbox("Keep Images", value=False, key="reader_images")
    with col2:
        summarize = st.checkbox("Summarize Content", value=False, key="reader_summarize")

    if st.button("📖 Read Page", use_container_width=True):
        if reader_url:
            reader_client = Client(
                config=Config()
            )

            with st.spinner("📖 Reading page..."):
                try:
                    result = asyncio.run(
                        reader_client.reader.read(
                            url=reader_url,
                            keep_images=keep_images,
                            summarize=summarize
                        )
                    )

                    if result and "reader_result" in result:
                        reader_result = result["reader_result"]

                        st.markdown(f"### {reader_result.get('title', 'No Title')}")
                        st.markdown(f"**URL:** [{reader_result.get('url', '')}]({reader_result.get('url', '')})")

                        if reader_result.get('description'):
                            st.markdown(f"**Description:** {reader_result.get('description')}")

                        st.markdown("---")

                        content = reader_result.get('content', 'No content')
                        st.markdown(content[:5000] + ("..." if len(content) > 5000 else ""))

                        if reader_result.get('metadata'):
                            with st.expander("📋 Metadata"):
                                st.json(reader_result['metadata'])

                        with st.expander("🔍 Raw Response"):
                            st.json(result)
                    else:
                        st.warning("No content returned")

                except Exception as e:
                    st.error(f"Error: {str(e)}")
        else:
            st.warning("Please enter a URL to read")
