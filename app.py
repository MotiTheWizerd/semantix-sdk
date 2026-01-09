import streamlit as st
from app.config import setup_page, init_session_state, load_styles
from app.components import render_header, render_sidebar, render_footer
from app.tabs import chat, vision, image_gen, tts, transcribe, search, reader


def main():
    setup_page()
    load_styles()
    init_session_state()

    settings = render_sidebar()
    render_header()

    # Create tabs for different modes
    tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs([
        "💬 Chat",
        "🖼️ Vision",
        "🎨 Image Gen",
        "🔊 TTS",
        "🔄 Image Clone",
        "🎤 Transcribe",
        "🔍 Search",
        "📖 Reader"
    ])

    with tab1:
        chat.render(settings)

    with tab2:
        vision.render(settings)

    with tab3:
        image_gen.render(settings)

    with tab4:
        tts.render(settings)

    with tab5:
        st.markdown("### 🔄 Image Clone")
        st.info("Coming soon...")

    with tab6:
        transcribe.render(settings)

    with tab7:
        search.render(settings)

    with tab8:
        reader.render(settings)

    render_footer()


if __name__ == "__main__":
    main()
