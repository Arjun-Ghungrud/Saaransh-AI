from dotenv import load_dotenv

# Must run before importing the YouTube modules (transcriber.py reads WHISPER_MODEL at import time)
load_dotenv()

import streamlit as st

# Only one set_page_config for the whole app
st.set_page_config(
    page_title="GenAI Studio",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

CHATBOT = "Chatbot"
YOUTUBE = "YouTube Video Summarizer"

# ---------------------------------------------------------------- Sidebar
with st.sidebar:
    st.markdown("## ✨ GenAI Studio")
    st.caption("Choose what you want to use")
    mode = st.radio(
        "Functionality",
        [CHATBOT, YOUTUBE],
        index=0,                 # Chatbot is the default
        key="app_mode",
    )
    st.divider()
    st.caption("Chatbot is the default mode.")

# ---------------------------------------------------------------- Router
if mode == CHATBOT:
    try:
        from chatbot.abc import render_chatbot
    except Exception as e:
        st.error(f"Could not load the Chatbot module: {e}")
        st.stop()
    render_chatbot()

else:
    # Imported lazily so the heavy Whisper / vector-store imports only load when needed
    try:
        from youtube_app import render_youtube_summarizer
    except Exception as e:
        st.error(f"Could not load the YouTube Summarizer module: {e}")
        st.stop()
    render_youtube_summarizer()
