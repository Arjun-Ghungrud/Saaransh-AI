import streamlit as st
from dotenv import load_dotenv

from langchain.chat_models import init_chat_model
from langchain_core.messages import (
    AIMessage,
    SystemMessage,
    HumanMessage
)

load_dotenv()

# Custom CSS (same as before, plus a centered width so it looks like the original "centered" layout)
CSS = """
<style>
    .main {
        background-color: #0e1117;
    }

    .block-container {
        max-width: 736px;
    }

    .title {
        text-align: center;
        font-size: 38px;
        font-weight: bold;
        color: #ffffff;
    }

    .subtitle {
        text-align: center;
        color: #a0a0a0;
        font-size: 16px;
    }

    .stChatMessage {
        border-radius: 12px;
    }
</style>
"""


# Initialize Groq model
@st.cache_resource
def load_model():
    return init_chat_model(
        "openai/gpt-oss-120b",
        model_provider="groq",
    )


def render_chatbot():
    """Render the AI Chatbot interface. Called from app.py."""
    st.markdown(CSS, unsafe_allow_html=True)

    try:
        model = load_model()
    except Exception as e:
        st.error(f"Could not load the chat model. Check GROQ_API_KEY in your .env file. Details: {e}")
        st.stop()

    # Initialize message history (own key so it never clashes with the YouTube mode)
    if "chatbot_messages" not in st.session_state:
        st.session_state.chatbot_messages = [
            SystemMessage(content="You are a helpful assistant.")
        ]

    # Header
    st.markdown(
        '<div class="title">🤖 AI Chatbot</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Powered by Groq + LangChain</div>',
        unsafe_allow_html=True
    )

    st.divider()

    # Clear chat button
    if st.button("🗑️ Clear Chat"):
        st.session_state.chatbot_messages = [
            SystemMessage(content="You are a helpful assistant.")
        ]
        st.rerun()

    # Display previous conversation
    for message in st.session_state.chatbot_messages:

        if isinstance(message, HumanMessage):
            with st.chat_message("user"):
                st.markdown(message.content)

        elif isinstance(message, AIMessage):
            with st.chat_message("assistant"):
                st.markdown(message.content)

    # Chat input
    prompt = st.chat_input("Ask me anything...")

    if prompt:

        # Exit functionality
        if prompt == "0":
            st.info("Thanks for chatting! 👋")
            st.stop()

        # Add user message
        st.session_state.chatbot_messages.append(
            HumanMessage(content=prompt)
        )

        with st.chat_message("user"):
            st.markdown(prompt)

        # Generate response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    response = model.invoke(
                        st.session_state.chatbot_messages
                    )
                except Exception as e:
                    # Remove the unanswered user message so the history stays consistent
                    st.session_state.chatbot_messages.pop()
                    st.error(f"Something went wrong while generating a response: {e}")
                    st.stop()

                st.markdown(response.content)

        # Add AI response
        st.session_state.chatbot_messages.append(
            AIMessage(content=response.content)
        )


if __name__ == "__main__":
    # Standalone mode: streamlit run chatbot/abc.py
    st.set_page_config(
        page_title="AI Chatbot",
        page_icon="🤖",
        layout="centered"
    )
    render_chatbot()
