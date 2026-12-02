import os
import re
import tempfile

import streamlit as st

from main import run_pipeline
from core.rag_engine import ask_question

# ----------------------------------------------------------------------------
# Styling
# ----------------------------------------------------------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&family=Tiro+Devanagari+Hindi&display=swap');

:root {
    --bg: #07060f;
    --card: rgba(255, 255, 255, 0.05);
    --card-border: rgba(255, 255, 255, 0.12);
    --text: #F4F2FF;
    --muted: #A9A5C8;
    --saffron: #FFA94D;
    --rose: #FF5E7E;
    --violet: #8B5CF6;
    --cyan: #22D3EE;
    --grad: linear-gradient(120deg, #FFA94D 0%, #FF5E7E 45%, #8B5CF6 100%);
}

/* ---------- Base / forced dark ---------- */
html, body, .stApp, [class*="css"] { font-family: 'Poppins', sans-serif !important; }
.stApp { color: var(--text) !important; background: var(--bg) !important; }
.stApp p, .stApp li, .stApp span, .stApp label, .stApp div, .stApp h1, .stApp h2, .stApp h3, .stApp h4 {
    color: var(--text);
}
.stMarkdown p, .stMarkdown li { color: #E6E3FA !important; line-height: 1.8; font-size: 1.02rem; }
.stMarkdown strong { color: var(--saffron) !important; }
.stMarkdown h1, .stMarkdown h2, .stMarkdown h3 { color: #fff !important; }

/* aurora + grid background */
.stApp::before {
    content: ""; position: fixed; inset: 0; z-index: 0; pointer-events: none;
    background:
        radial-gradient(700px 450px at 8% 0%, rgba(139, 92, 246, 0.35), transparent 60%),
        radial-gradient(650px 450px at 95% 5%, rgba(255, 94, 126, 0.28), transparent 60%),
        radial-gradient(700px 500px at 50% 105%, rgba(34, 211, 238, 0.20), transparent 60%);
    animation: aurora 14s ease-in-out infinite alternate;
}
.stApp::after {
    content: ""; position: fixed; inset: 0; z-index: 0; pointer-events: none;
    background-image:
        linear-gradient(rgba(255,255,255,0.035) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255,255,255,0.035) 1px, transparent 1px);
    background-size: 46px 46px;
    mask-image: radial-gradient(ellipse at center, #000 30%, transparent 78%);
    -webkit-mask-image: radial-gradient(ellipse at center, #000 30%, transparent 78%);
}
@keyframes aurora { 0% { transform: scale(1) translateY(0); } 100% { transform: scale(1.12) translateY(-18px); } }

#MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; height: 0; }
[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapseButton"], [data-testid="collapsedControl"] { visibility: visible !important; }
[data-testid="stSidebar"] { background: rgba(12, 10, 28, 0.92) !important; border-right: 1px solid var(--card-border); }
.block-container { position: relative; z-index: 1; padding-top: 1.6rem; padding-bottom: 4rem; max-width: 1100px; }
[data-testid="stBottom"], [data-testid="stBottom"] > div { background: transparent !important; }

/* ---------- Hero ---------- */
.hero { text-align: center; padding: 2rem 1rem 1rem; position: relative; }
.hero .badge {
    display: inline-flex; align-items: center; gap: 8px; padding: 7px 18px; border-radius: 999px;
    background: var(--card); border: 1px solid var(--card-border);
    color: var(--muted) !important; font-size: 0.78rem; letter-spacing: 2px; text-transform: uppercase;
    backdrop-filter: blur(10px);
}
.hero .badge .dot { width: 8px; height: 8px; border-radius: 50%; background: #34D399; box-shadow: 0 0 10px #34D399; animation: pulse 1.8s infinite; }
@keyframes pulse { 0%,100% { opacity: 1; transform: scale(1); } 50% { opacity: .4; transform: scale(1.5); } }
.hero h1 {
    font-size: clamp(3rem, 8vw, 5.6rem); font-weight: 800; margin: 18px 0 0; letter-spacing: -2px; line-height: 1.02;
    background: var(--grad); background-size: 220% auto;
    -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent !important;
    animation: shine 6s linear infinite; filter: drop-shadow(0 6px 30px rgba(255, 94, 126, .35));
}
.hero .deva {
    font-family: 'Tiro Devanagari Hindi', serif; font-size: 1.9rem; margin-top: 4px;
    color: var(--saffron) !important; text-shadow: 0 0 24px rgba(255, 169, 77, .5);
}
.hero .tag { color: var(--muted) !important; font-size: 1.15rem; margin-top: 12px; font-weight: 300; }
.hero .tag b { color: #fff !important; font-weight: 500; }
.hero .divider { width: 90px; height: 4px; border-radius: 4px; background: var(--grad); margin: 22px auto 0; }
@keyframes shine { to { background-position: 220% center; } }

.orb { position: absolute; border-radius: 50%; filter: blur(55px); opacity: 0.4; z-index: 0; animation: float 9s ease-in-out infinite; }
.orb.o1 { width: 150px; height: 150px; background: var(--violet); top: 10px; left: 6%; }
.orb.o2 { width: 120px; height: 120px; background: var(--rose); top: 70px; right: 8%; animation-delay: -3s; }
.orb.o3 { width: 100px; height: 100px; background: var(--cyan); bottom: 0; left: 46%; animation-delay: -6s; }
@keyframes float { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-24px); } }

/* ---------- Steps ---------- */
.steps { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 16px; margin: 1.6rem 0 1.2rem; }
.step {
    position: relative; text-align: center; padding: 1.3rem 1rem 1.1rem; border-radius: 20px;
    background: var(--card); border: 1px solid var(--card-border); backdrop-filter: blur(12px);
    transition: transform .3s ease, border-color .3s ease, box-shadow .3s ease;
}
.step:hover { transform: translateY(-8px); border-color: rgba(255,169,77,.7); box-shadow: 0 18px 40px rgba(255, 94, 126, .18); }
.step .num {
    position: absolute; top: -12px; left: 50%; transform: translateX(-50%);
    width: 26px; height: 26px; border-radius: 50%; background: var(--grad);
    color: #fff !important; font-size: .78rem; font-weight: 700; display: flex; align-items: center; justify-content: center;
    box-shadow: 0 4px 14px rgba(255, 94, 126, .5);
}
.step .ic { font-size: 2rem; }
.step .tt { font-weight: 600; margin-top: 6px; font-size: 1rem; color: #fff !important; }
.step .ds { color: var(--muted) !important; font-size: .8rem; margin-top: 2px; }

/* ---------- Glass cards (st.container(border=True, key="card_*")) ---------- */
[class*="st-key-card"], [data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--card) !important; border: 1px solid var(--card-border) !important;
    border-radius: 22px !important; padding: 1.3rem 1.5rem !important; backdrop-filter: blur(16px);
    box-shadow: 0 12px 44px rgba(0, 0, 0, 0.4); transition: border-color .3s ease, box-shadow .3s ease;
}
[class*="st-key-card"]:hover { border-color: rgba(255,169,77,.55) !important; box-shadow: 0 16px 50px rgba(139, 92, 246, .25); }
.card-title { display: flex; align-items: center; gap: 10px; font-size: 1.15rem; font-weight: 600; color: #fff !important; margin-bottom: .2rem; }
.card-title .chip {
    width: 36px; height: 36px; border-radius: 11px; display: flex; align-items: center; justify-content: center;
    background: var(--grad); font-size: 1.1rem; box-shadow: 0 6px 18px rgba(255, 94, 126, .35);
}
.card-sub { color: var(--muted) !important; font-size: .85rem; margin-bottom: .6rem; }

/* ---------- Inputs (text color fix) ---------- */
div[data-baseweb="input"], div[data-baseweb="base-input"] {
    background: rgba(12, 10, 28, 0.85) !important; border: 1px solid rgba(255, 255, 255, 0.22) !important;
    border-radius: 14px !important; transition: border-color .2s ease, box-shadow .2s ease;
}
div[data-baseweb="input"]:focus-within, div[data-baseweb="base-input"]:focus-within {
    border-color: var(--saffron) !important; box-shadow: 0 0 0 3px rgba(255, 169, 77, .22) !important;
}
.stTextInput input, .stTextInput input:focus, .stTextInput input:-webkit-autofill {
    background: transparent !important; color: #FFFFFF !important; -webkit-text-fill-color: #FFFFFF !important;
    caret-color: var(--saffron) !important; padding: 14px 16px !important; font-size: 1rem !important; font-weight: 500;
    box-shadow: 0 0 0 1000px rgba(12, 10, 28, 0.0) inset !important;
}
.stTextInput input::placeholder { color: #8F8BB3 !important; -webkit-text-fill-color: #8F8BB3 !important; opacity: 1 !important; }

[data-testid="stFileUploader"] section {
    background: rgba(12, 10, 28, 0.6) !important; border: 1.5px dashed rgba(255, 169, 77, 0.6) !important;
    border-radius: 16px; padding: 1.1rem; transition: background .2s ease;
}
[data-testid="stFileUploader"] section:hover { background: rgba(255, 169, 77, 0.10) !important; }
[data-testid="stFileUploader"] section *, [data-testid="stFileUploaderFile"] * { color: #E6E3FA !important; }
[data-testid="stFileUploader"] small { color: var(--muted) !important; }
[data-testid="stFileUploader"] button {
    background: rgba(255, 255, 255, .1) !important; border: 1px solid rgba(255,255,255,.25) !important; border-radius: 10px !important;
    box-shadow: none !important; color: #fff !important;
}

/* ---------- Buttons ---------- */
.stButton > button {
    background: var(--grad) !important; background-size: 200% auto !important; color: #fff !important; border: 0 !important;
    border-radius: 16px !important; padding: .85rem 1.6rem !important; font-weight: 600 !important; font-size: 1.05rem !important;
    transition: transform .2s ease, box-shadow .2s ease, background-position .6s ease;
    box-shadow: 0 10px 30px rgba(255, 94, 126, .38); animation: glow 2.8s ease-in-out infinite;
}
.stButton > button p { color: #fff !important; font-weight: 600; }
.stButton > button:hover {
    transform: translateY(-3px) scale(1.03); background-position: right center !important;
    box-shadow: 0 16px 40px rgba(139, 92, 246, .55);
}
.stButton > button:active { transform: scale(.97); }
@keyframes glow { 0%,100% { box-shadow: 0 10px 30px rgba(255, 94, 126, .35); } 50% { box-shadow: 0 10px 44px rgba(139, 92, 246, .6); } }

/* ---------- Result header ---------- */
.pill {
    display: inline-block; padding: 5px 16px; border-radius: 999px; font-size: .74rem; font-weight: 600;
    background: rgba(52, 211, 153, 0.12); color: #34D399 !important; border: 1px solid rgba(52, 211, 153, 0.4);
    margin-bottom: 8px; letter-spacing: 1.5px; text-transform: uppercase;
}
.result-title {
    font-size: clamp(1.6rem, 3.4vw, 2.5rem); font-weight: 800; margin: .1rem 0 1rem; line-height: 1.2;
    background: var(--grad); -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent !important;
}
.metrics { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 14px; margin-bottom: 1.4rem; }
.metric {
    padding: 1.1rem 1.3rem; border-radius: 18px; background: var(--card); border: 1px solid var(--card-border);
    position: relative; overflow: hidden;
}
.metric::after { content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 4px; background: var(--grad); }
.metric .n {
    font-size: 1.8rem; font-weight: 800; background: var(--grad);
    -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent !important;
}
.metric .l { color: var(--muted) !important; font-size: .76rem; text-transform: uppercase; letter-spacing: 1.5px; }

/* ---------- Tabs ---------- */
.stTabs [data-baseweb="tab-list"] { gap: 8px; border-bottom: 1px solid var(--card-border); flex-wrap: wrap; padding-bottom: 2px; }
.stTabs [data-baseweb="tab"] {
    background: var(--card); border-radius: 14px 14px 0 0; padding: 11px 20px; height: auto;
    color: var(--muted) !important; font-weight: 500; border: 1px solid transparent; transition: all .2s ease;
}
.stTabs [data-baseweb="tab"] p { color: inherit !important; font-size: .95rem; }
.stTabs [data-baseweb="tab"]:hover { background: rgba(255, 255, 255, .09); color: #fff !important; }
.stTabs [aria-selected="true"] {
    color: #fff !important; background: rgba(255, 169, 77, 0.14) !important;
    border: 1px solid rgba(255, 169, 77, 0.45) !important; border-bottom: none !important;
}
.stTabs [data-baseweb="tab-highlight"] { background: var(--grad) !important; height: 3px; }
.stTabs [data-baseweb="tab-border"] { display: none; }

/* ---------- Chat ---------- */
[data-testid="stChatMessage"] {
    background: var(--card) !important; border: 1px solid var(--card-border); border-radius: 20px;
    padding: 1rem 1.3rem; margin-bottom: .8rem; backdrop-filter: blur(10px);
}
[data-testid="stChatMessage"] p { color: #F1EFFF !important; }
[data-testid="stChatInput"], [data-testid="stChatInput"] > div {
    background: rgba(12, 10, 28, 0.9) !important; border: 1px solid rgba(255,255,255,.22) !important; border-radius: 18px !important;
}
[data-testid="stChatInput"] textarea {
    color: #fff !important; -webkit-text-fill-color: #fff !important; caret-color: var(--saffron) !important; background: transparent !important;
}
[data-testid="stChatInput"] textarea::placeholder { color: #8F8BB3 !important; -webkit-text-fill-color: #8F8BB3 !important; opacity: 1; }
[data-testid="stChatInput"] button { background: var(--grad) !important; border-radius: 12px !important; }
[data-testid="stChatInput"] button svg { fill: #fff !important; color: #fff !important; }

/* ---------- Transcript ---------- */
.transcript {
    max-height: 500px; overflow-y: auto; white-space: pre-wrap; line-height: 1.9;
    color: #DAD7F2 !important; font-weight: 300; padding-right: 12px; font-size: 1rem;
}
.transcript::-webkit-scrollbar { width: 6px; }
.transcript::-webkit-scrollbar-thumb { background: var(--violet); border-radius: 6px; }

/* ---------- Misc ---------- */
.footer { text-align: center; color: var(--muted) !important; font-size: .85rem; margin-top: 3rem; }
.footer span { color: var(--rose) !important; }
.stSpinner > div { border-top-color: var(--saffron) !important; }
[data-testid="stAlert"] { border-radius: 14px; }
.fade-in { animation: fade .7s ease both; }
@keyframes fade { from { opacity: 0; transform: translateY(16px); } to { opacity: 1; transform: none; } }
</style>
"""


def card_title(icon: str, title: str, sub: str = "") -> None:
    sub_html = f'<div class="card-sub">{sub}</div>' if sub else ""
    st.markdown(
        f'<div class="card-title"><span class="chip">{icon}</span>{title}</div>{sub_html}',
        unsafe_allow_html=True,
    )


def save_upload(uploaded) -> str:
    """Persist an uploaded file to disk and return its path."""
    suffix = os.path.splitext(uploaded.name)[1]
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    tmp.write(uploaded.getbuffer())
    tmp.close()
    return tmp.name


_YOUTUBE_URL = re.compile(
    r"^(https?://)?((www|m|music)\.)?(youtube\.com/(watch\?|shorts/|live/|embed/)|youtu\.be/)\S+$",
    re.IGNORECASE,
)


def is_valid_youtube_url(url: str) -> bool:
    """Light sanity check so obviously wrong input is rejected before the heavy pipeline starts."""
    return bool(_YOUTUBE_URL.match(url.strip()))


def render_youtube_summarizer() -> None:
    """Render the Saaransh AI (YouTube Video Summarizer) interface. Called from app.py."""
    st.markdown(CSS, unsafe_allow_html=True)

    # ----------------------------------------------------------------------------
    # Session state
    # ----------------------------------------------------------------------------
    if "result" not in st.session_state:
        st.session_state.result = None
    if "yt_messages" not in st.session_state:
        st.session_state.yt_messages = []

    # ----------------------------------------------------------------------------
    # Hero
    # ----------------------------------------------------------------------------
    st.markdown(
        """
        <div class="hero fade-in">
            <div class="orb o1"></div><div class="orb o2"></div><div class="orb o3"></div>
            <span class="badge"><span class="dot"></span>AI Video Assistant</span>
            <h1>Saaransh AI</h1>
            <div class="deva">सारांश</div>
            <p class="tag"><b>The Essence of Every Conversation.</b></p>
            <div class="divider"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ----------------------------------------------------------------------------
    # Input section
    # ----------------------------------------------------------------------------
    if st.session_state.result is None:
        st.markdown(
            """
            <div class="steps fade-in">
                <div class="step"><div class="num">1</div><div class="ic">🎬</div><div class="tt">Drop a Source</div><div class="ds">YouTube link or file</div></div>
                <div class="step"><div class="num">2</div><div class="ic">🎙️</div><div class="tt">Transcribe</div><div class="ds">Speech to text</div></div>
                <div class="step"><div class="num">3</div><div class="ic">🧠</div><div class="tt">Distil</div><div class="ds">Summary &amp; insights</div></div>
                <div class="step"><div class="num">4</div><div class="ic">💬</div><div class="tt">Converse</div><div class="ds">Chat with it</div></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        left, right = st.columns(2, gap="large")

        with left:
            with st.container(border=True, key="card_url"):
                card_title("🔗", "YouTube URL", "Paste a link to any video")
                url = st.text_input(
                    "YouTube URL",
                    placeholder="https://www.youtube.com/watch?v=...",
                    label_visibility="collapsed",
                )

        with right:
            with st.container(border=True, key="card_file"):
                card_title("📁", "Local File", "Upload a video or audio file")
                uploaded = st.file_uploader(
                    "Upload a video or audio file",
                    type=["mp4", "mkv", "mov", "avi", "webm", "mp3", "wav", "m4a", "aac", "ogg", "flac"],
                    label_visibility="collapsed",
                )

        st.write("")
        _, mid, _ = st.columns([1, 1.2, 1])
        with mid:
            go = st.button("✨ Extract the Essence", use_container_width=True)

        if go:
            source = None
            if uploaded is not None:
                source = save_upload(uploaded)
            elif url.strip():
                source = url.strip()

            if not source:
                st.warning("Please paste a YouTube URL or upload a file to begin.")
            elif uploaded is None and not is_valid_youtube_url(source):
                st.error("That doesn't look like a valid YouTube link. Please paste a full URL such as https://www.youtube.com/watch?v=... or https://youtu.be/...")
            else:
                with st.spinner("Saaransh AI is listening, transcribing and distilling… this may take a few minutes ☕"):
                    try:
                        st.session_state.result = run_pipeline(source)
                        st.session_state.yt_messages = []
                        st.rerun()
                    except Exception as e:
                        st.error(f"Something went wrong: {e}")

    # ----------------------------------------------------------------------------
    # Results
    # ----------------------------------------------------------------------------
    else:
        result = st.session_state.result

        top_l, top_r = st.columns([5, 1])
        with top_l:
            st.markdown('<span class="pill">● Essence extracted</span>', unsafe_allow_html=True)
            st.markdown(f'<div class="result-title fade-in">{result["title"]}</div>', unsafe_allow_html=True)
        with top_r:
            st.write("")
            if st.button("↺ New", use_container_width=True):
                st.session_state.result = None
                st.session_state.yt_messages = []
                st.rerun()

        word_count = len(result["transcript"].split())
        read_min = max(1, round(word_count / 200))
        st.markdown(
            f"""
            <div class="metrics fade-in">
                <div class="metric"><div class="n">{word_count:,}</div><div class="l">Words transcribed</div></div>
                <div class="metric"><div class="n">~{read_min} min</div><div class="l">Reading time</div></div>
                <div class="metric"><div class="n">AI</div><div class="l">Powered insights</div></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        tab_sum, tab_act, tab_dec, tab_q, tab_tr, tab_chat = st.tabs(
            ["📋 Summary", "✅ Action Items", "🔑 Key Decisions", "❓ Open Questions", "📝 Transcript", "💬 Chat"]
        )

        with tab_sum:
            with st.container(border=True, key="card_summary"):
                card_title("📋", "Summary", "The essence in a nutshell")
                st.markdown(result["summary"])

        with tab_act:
            with st.container(border=True, key="card_actions"):
                card_title("✅", "Action Items", "What needs to be done")
                st.markdown(result["action_items"])

        with tab_dec:
            with st.container(border=True, key="card_decisions"):
                card_title("🔑", "Key Decisions", "What was decided")
                st.markdown(result["key_decisions"])

        with tab_q:
            with st.container(border=True, key="card_questions"):
                card_title("❓", "Open Questions", "What is still unanswered")
                st.markdown(result["open_questions"])

        with tab_tr:
            safe_text = (
                result["transcript"].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            )
            with st.container(border=True, key="card_transcript"):
                card_title("📝", "Full Transcript", "Every word, as spoken")
                st.markdown(f'<div class="transcript">{safe_text}</div>', unsafe_allow_html=True)

        with tab_chat:
            with st.container(border=True, key="card_chat_head"):
                card_title("💬", "Chat with your conversation", "Ask anything about what was said")

            st.write("")

            for msg in st.session_state.yt_messages:
                with st.chat_message(msg["role"], avatar="🧑" if msg["role"] == "user" else "🪔"):
                    st.markdown(msg["content"])

            prompt = st.chat_input("Ask Saaransh AI about this conversation…")
            if prompt:
                st.session_state.yt_messages.append({"role": "user", "content": prompt})
                with st.chat_message("user", avatar="🧑"):
                    st.markdown(prompt)
                with st.chat_message("assistant", avatar="🪔"):
                    with st.spinner("Thinking…"):
                        answer = ask_question(result["rag_chain"], prompt)
                    st.markdown(answer)
                st.session_state.yt_messages.append({"role": "assistant", "content": answer})

    # ----------------------------------------------------------------------------
    # Footer
    # ----------------------------------------------------------------------------
    st.markdown(
        '<div class="footer">Made with <span>♥</span> · Saaransh AI — The Essence of Every Conversation</div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    # Standalone mode: streamlit run youtube_app.py
    st.set_page_config(page_title="Saaransh AI", page_icon="🪔", layout="wide", initial_sidebar_state="collapsed")
    render_youtube_summarizer()
