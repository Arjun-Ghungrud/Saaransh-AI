# 🪶 Saaransh AI (सारांश)

**The Essence of Every Conversation.**

Saaransh AI is a unified GenAI application built with Streamlit. It combines two tools in a single interface:

- 🤖 **Chatbot**: a conversational assistant with memory of the current chat (opens by default).
- 🎬 **YouTube Video Summarizer**: turns a YouTube link or an uploaded video/audio file into a transcript, summary, action items, key decisions and open questions, and lets you chat with the content.

Switch between the two modes from the sidebar at any time.

---

## ✨ Features

### Chatbot
- Multi-turn conversation with context kept in Streamlit session state
- Clear Chat button
- Powered by Groq (`openai/gpt-oss-120b`) through LangChain

### YouTube Video Summarizer
- Accepts a YouTube URL or an uploaded video/audio file (mp4, mkv, mov, avi, webm, mp3, wav, m4a, aac, ogg, flac)
- Speech-to-text transcription with OpenAI Whisper
- Generates:
  - A short title
  - A professional bullet-point summary
  - Action items (task, owner, deadline)
  - Key decisions
  - Open questions
  - Full transcript
- **Chat with the video** using RAG (Chroma vector store + HuggingFace embeddings)
- Validates YouTube links and shows friendly error messages

---

## 🧰 Tech Stack

| Area | Tools |
|---|---|
| UI | Streamlit |
| LLM | Groq `openai/gpt-oss-120b` via `langchain-groq` / `langchain` |
| Transcription | OpenAI Whisper |
| Embeddings | `all-MiniLM-L6-v2` (sentence-transformers, HuggingFace) |
| Vector store | Chroma (`langchain-chroma`) |
| Audio / video | `yt-dlp`, `pydub`, `ffmpeg` |
| Config | `python-dotenv` |
| Package manager | `uv` |

---

## 📁 Project Structure

```text
GenAI/
├── app.py                 # Main entry point (sidebar + mode routing)
├── youtube_app.py         # YouTube Summarizer (Saaransh AI) interface
├── main.py                # YouTube processing pipeline (run_pipeline)
├── test.py                # Command-line test of the pipeline
├── chatbot/
│   ├── __init__.py
│   ├── abc.py             # Chatbot Streamlit interface
│   ├── chat.py            # Simple chat model example (CLI)
│   └── chatbot.py         # Command-line chatbot
├── core/
│   ├── transcriber.py     # Whisper transcription
│   ├── summary.py         # Title and summary generation
│   ├── extracter.py       # Action items, decisions, open questions
│   ├── rag_engine.py      # RAG chain for chatting with the video
│   └── vector_store.py    # Chroma vector store and embeddings
├── utils/
│   └── audio_proce.py     # Audio download and processing
├── downloads/             # Temporary audio files (git-ignored)
├── vector_db/             # Chroma database (git-ignored)
├── pyproject.toml
├── uv.lock
└── .env                   # API keys (git-ignored)
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10 or newer
- [`uv`](https://docs.astral.sh/uv/)
- [`ffmpeg`](https://ffmpeg.org/) installed and available in your PATH
- A [Groq API key](https://console.groq.com/)

### 1. Clone the repository

```powershell
git clone https://github.com/Arjun-Ghungrud/Saaransh-AI.git
cd Saaransh-AI
```

### 2. Install dependencies

```powershell
uv sync
```

If the dependencies are not listed in `pyproject.toml` yet, install them with:

```powershell
uv add streamlit python-dotenv langchain langchain-groq langchain-core langchain-text-splitters langchain-chroma langchain-community sentence-transformers openai-whisper yt-dlp pydub
```

### 3. Install ffmpeg (Windows)

```powershell
winget install ffmpeg
```

Close and reopen your terminal afterwards, then check with `ffmpeg -version`.

### 4. Create your `.env` file

Create a file named `.env` in the project root:

```text
GROQ_API_KEY=your_groq_api_key_here
```

Optional: choose the Whisper model size (default is `small`):

```text
WHISPER_MODEL=small
```

### 5. Run the app

```powershell
uv run streamlit run app.py
```

The app opens at `http://localhost:8501` with **Chatbot** selected.

---

## 🧪 How to Use

**Chatbot**
1. Keep **Chatbot** selected in the sidebar.
2. Type a message and press Enter.
3. Use **Clear Chat** to start a new conversation.

**YouTube Video Summarizer**
1. Select **YouTube Video Summarizer** in the sidebar.
2. Paste a YouTube URL or upload a file.
3. Click **Extract the Essence** and wait for processing (the first run is slower because the models are downloaded).
4. Browse the tabs: Summary, Action Items, Key Decisions, Open Questions, Transcript and Chat.

Your chat history and results are kept when you switch between modes.

---

## 🔐 Security

- API keys live only in `.env`, which is listed in `.gitignore`.
- Never commit your `.env` file. If a key is ever pushed to GitHub, create a new key and delete the old one.

---

## 📝 Notes

- The first Whisper and embedding run downloads model files, so it can take a few minutes.
- Transcription runs on CPU by default, so long videos take time.
- Chroma stores data in `vector_db/`. Delete that folder if you want to start with a clean vector store.

---

## 👤 Author

**Arjun Ghungrud**: [GitHub](https://github.com/Arjun-Ghungrud)
