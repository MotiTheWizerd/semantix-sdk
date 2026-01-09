import streamlit as st
import asyncio

import sys
sys.path.insert(0, "c:/projects/glm-api/src/semantix-sdk")
from GLM import Client, Config

from ..components import Settings


def render(settings: Settings):
    """Render the web search tab."""
    st.markdown("### 🔍 Web Search")
    st.markdown("Search the web using GLM search API")

    search_query = st.text_input(
        "Search Query",
        placeholder="Enter your search query...",
        key="search_query"
    )

    col1, col2 = st.columns(2)
    with col1:
        result_count = st.slider("Number of Results", min_value=1, max_value=25, value=10, key="search_count")
    with col2:
        recency_filter = st.selectbox(
            "Recency Filter",
            ["None", "oneDay", "oneWeek", "oneMonth", "oneYear"],
            index=0,
            key="search_recency"
        )

    domain_filter = st.text_input(
        "Domain Filter (optional)",
        placeholder="e.g., github.com, stackoverflow.com",
        key="search_domain"
    )

    if st.button("🔍 Search", use_container_width=True):
        if search_query:
            search_client = Client(
                config=Config()
            )

            with st.spinner("🔍 Searching..."):
                try:
                    result = asyncio.run(
                        search_client.search.query(
                            search_query=search_query,
                            count=result_count,
                            recency_filter=recency_filter if recency_filter != "None" else None,
                            domain_filter=domain_filter if domain_filter else None
                        )
                    )

                    if result and "search_result" in result:
                        results = result["search_result"]
                        st.markdown(f"### 📋 Found {len(results)} results")

                        for i, item in enumerate(results, 1):
                            with st.expander(f"{i}. {item.get('title', 'No title')}", expanded=(i <= 3)):
                                st.markdown(f"**Link:** [{item.get('link', '')}]({item.get('link', '')})")
                                if item.get('publish_date'):
                                    st.markdown(f"**Published:** {item.get('publish_date')}")
                                st.markdown("---")
                                st.markdown(item.get('content', 'No content'))

                        with st.expander("🔍 Raw Response"):
                            st.json(result)
                    else:
                        st.warning("No results found")

                except Exception as e:
                    st.error(f"Error: {str(e)}")
        else:
            st.warning("Please enter a search query")
