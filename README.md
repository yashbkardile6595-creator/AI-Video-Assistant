# 🎬 AI Video Assistant

**Turn any meeting video, lecture, or podcast into a searchable knowledge base — transcribe, summarize, extract action items, and chat with it.**

A Streamlit application that takes a **YouTube URL** or a **local audio/video file**, transcribes it (English or Hinglish), generates a title and summary, extracts action items / key decisions / open questions, and lets you **ask questions about the content** using Retrieval-Augmented Generation (RAG).

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B)
![Sarvam AI](https://img.shields.io/badge/STT%20%2B%20LLM-Sarvam%20AI-orange)
![ChromaDB](https://img.shields.io/badge/Vector%20Store-ChromaDB-green)

---

## 📸 Working Snapshots

### 1. Home — paste a URL or local file and analyse

![Home screen](docs/screenshots/01-home.jpeg)

### 2. Analysis result — title and summary generated

![Analysis result](docs/screenshots/02-analysis.jpeg)

### 3. Insights — action items, key decisions and open questions

![Insights](docs/screenshots/03-insights.jpeg)

### 4. Chat with your meeting — answers grounded in the transcript

![RAG chat](docs/screenshots/04-chat.jpeg)

> The screenshots above were captured from a real end-to-end run of the app using a short meeting recording.

---

## ✨ Features

- **YouTube & local files** — downloads audio from a URL or converts any local audio/video file with FFmpeg.
- **Two transcription engines**
  - `english` → local **OpenAI Whisper** (no API key, runs on your machine).
  - `hinglish` → **Sarvam AI Saaras** speech-to-text-translate (Hindi/Hinglish → English).
- **Automatic meeting intelligence**
  - Short professional **title**
  - Bullet-point **summary**
  - **Action items** with owner and deadline
  - **Key decisions**
  - **Open questions / follow-ups**
- **RAG chat** — ask natural-language questions and get answers grounded only in the current transcript, with a graceful fallback when the answer is not present.
- **Live pipeline status** in the sidebar for every stage.
- **Custom dark UI** built with Streamlit and CSS.
- **Fresh vector store per run** — a new transcript never mixes with older ones.

---

## 🔄 How It Works

```mermaid
flowchart LR
    A[YouTube URL / Local file] --> B[Download or convert audio]
    B --> C[Split into 10-minute WAV chunks]
    C --> D{Language}
    D -->|english| E[Local Whisper]
    D -->|hinglish| F[Sarvam STT + translate]
    E --> G[Full transcript]
    F --> G
    G --> H[Title generation]
    G --> I[Summary]
    G --> J[Action items · Decisions · Questions]
    G --> K[Chunk + embed]
    K --> L[(ChromaDB)]
    L --> M[RAG chat]
```

### Pipeline stages

| Stage | Module | What happens |
|-------|--------|--------------|
| 1. Audio processing | `utils/audio_processor.py` | Downloads YouTube audio with `yt-dlp`, converts local files to mono 16 kHz WAV, splits into 10-minute chunks. |
| 2. Transcription | `core/transcriber.py` | Whisper for English, Sarvam for Hinglish. Sarvam audio is sliced into ≤25 s pieces because its sync API limit is 30 s. |
| 3. Title & summary | `core/summarizer.py` | Map-reduce summarization over transcript chunks, then a final combined summary. |
| 4. Extraction | `core/extractor.py` | Three focused LLM prompts produce action items, key decisions, and open questions. |
| 5. RAG engine | `core/vector_store.py`, `core/rag_engine.py` | Splits the transcript, embeds it with `all-MiniLM-L6-v2`, stores it in ChromaDB, and answers questions with the top-k retrieved chunks. |

---

## 🧰 Tech Stack

| Layer | Technology |
|-------|------------|
| UI | Streamlit, custom CSS |
| Speech-to-text | OpenAI Whisper (local), Sarvam AI `saaras:v2.5` |
| LLM | Sarvam AI `sarvam-105b-conversations` via an OpenAI-compatible endpoint |
| Orchestration | LangChain (LCEL), `langchain-openai` |
| Embeddings | HuggingFace `sentence-transformers/all-MiniLM-L6-v2` |
| Vector store | ChromaDB (local, persistent) |
| Audio | yt-dlp, pydub, FFmpeg |
| Language | Python 3.10+ |

---

## 📁 Project Structure

```text
AI-Video-Assistant/
├── app.py                    # Streamlit UI and pipeline orchestration
├── main.py                   # CLI entry point
├── test.py                   # Quick manual test script
├── Requirements.txt
├── .env                      # API keys and model configuration
├── core/
│   ├── llm.py                # Shared LLM factory (Sarvam OpenAI-compatible)
│   ├── transcriber.py        # Whisper / Sarvam transcription
│   ├── summarizer.py         # Title + summary chains
│   ├── extractor.py          # Action items, decisions, questions
│   ├── rag_engine.py         # LCEL RAG chain + ask_question()
│   └── vector_store.py       # Chunking, embeddings, ChromaDB
├── utils/
│   └── audio_processor.py    # Download / convert / chunk audio
├── docs/
│   └── screenshots/          # README screenshots
└── downloades/               # Generated audio and chunks (git-ignored recommended)
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.10+**
- **FFmpeg** available on `PATH` (required by `yt-dlp` and `pydub`)
  - Windows: `winget install Gyan.FFmpeg`
  - macOS: `brew install ffmpeg`
  - Linux: `sudo apt install ffmpeg`
- A **Sarvam AI API key** — <https://www.sarvam.ai/>

### 1. Install dependencies

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r Requirements.txt
```

> On **Python 3.13+**, `pydub` needs the `audioop` shim. It is included in `Requirements.txt` as `audioop-lts`; no extra step is required.

### 2. Configure environment variables

Create or edit `.env` in the project root:

```env
# Speech-to-text + LLM (same key powers both)
SARVAM_API_KEY=your_sarvam_key_here
SARVAM_STT_MODEL=saaras:v2.5

# Sarvam OpenAI-compatible LLM
LLM_BASE_URL=https://api.sarvam.ai/v1
LLM_MODEL=sarvam-105b-conversations
LLM_MAX_TOKENS=4096

# Local Whisper model: tiny | base | small | medium | large
WHISPER_MODEL=small

# Embeddings / vector store
EMBEDDING_MODEL=all-MiniLM-L6-v2
CHROMA_DIR=vector_db
```

### 3. Run the app

```bash
streamlit run app.py
```

Open <http://localhost:8501>, paste a **YouTube URL** or an **absolute local file path**, choose the language, and click **⚡ Analyse**.

> The first page load can take ~1 minute while the ML libraries import. Later runs are faster.

---

## 🖥️ Usage

### Streamlit UI

1. Enter a YouTube URL (e.g. `https://www.youtube.com/watch?v=...`) **or** an absolute path to a local file (`.mp4`, `.mkv`, `.mp3`, `.wav`, …).
2. Pick a language:
   - **english** → local Whisper.
   - **hinglish** → Sarvam (translates to English while transcribing).
3. Click **Analyse** and follow the live status in the sidebar.
4. Review the title, summary, action items, decisions, and questions.
5. Use **Chat with your Meeting** to ask follow-up questions.

### CLI

```bash
python main.py
```

You will be prompted for the source and language. After the analysis, an interactive chat loop starts (type `exit` to quit).

### Quick test script

```bash
python test.py
```

Edit the `source` and `language` variables at the top of `test.py` to point at your own media.

---

## ⚙️ Design Notes

- **Chunking:** long audio is split into 10-minute WAV chunks so transcription is resilient and memory-friendly.
- **Sarvam 30-second limit:** Hinglish chunks are further sliced into 25-second pieces before each API call.
- **Fresh transcript isolation:** the Chroma collection is cleared before each analysis so answers always refer to the current video only.
- **Grounded answers:** the RAG prompt instructs the model to answer *only* from retrieved transcript context and to say when information is missing.
- **CPU friendly:** Whisper falls back to FP32 on machines without CUDA.

---

## 🩺 Troubleshooting

| Problem | Fix |
|---------|-----|
| `SARVAM_API_KEY is not set` | Ensure `.env` exists in the project root and contains a valid key. |
| `401 Invalid API Key` from Mistral | The project now uses Sarvam for the LLM stage; update `SARVAM_API_KEY` instead. |
| `module 'pyaudioop' has no attribute 'tomono'` | Install the shim: `pip install audioop-lts` (already in `Requirements.txt`). |
| `ffmpeg not found` | Install FFmpeg and make sure it is on `PATH`. |
| Blank page on first load | Wait ~1 minute for heavy imports; then reload. |
| Empty LLM output | Use `LLM_MODEL=sarvam-105b-conversations` (the reasoning model `sarvam-105b` can exhaust its token budget before answering). |
| Old answers appearing in chat | Restart the app or re-run **Analyse**; the vector store is reset per run. |

---

## ⚠️ Limitations

- The LLM stage currently targets Sarvam's OpenAI-compatible API; other providers need a small change in `core/llm.py`.
- Whisper runs on CPU by default and can be slow for very long recordings.
- Very large videos consume significant disk space in `downloades/` and `vector_db/`.
- The chat is grounded in a single transcript; there is no cross-meeting search yet.

## 🗺️ Roadmap

- [ ] PDF / Markdown export of the meeting report
- [ ] Speaker diarization and speaker-labelled summaries
- [ ] Cross-meeting knowledge base
- [ ] Pluggable LLM providers (OpenAI, Groq, Gemini, Ollama)
- [ ] Background job queue for long recordings

---

## 🙏 Credits

Built with [Streamlit](https://streamlit.io/), [LangChain](https://www.langchain.com/), [ChromaDB](https://www.trychroma.com/), [OpenAI Whisper](https://github.com/openai/whisper), [Sarvam AI](https://www.sarvam.ai/), [yt-dlp](https://github.com/yt-dlp/yt-dlp) and [FFmpeg](https://ffmpeg.org/).

> **Note:** `.env` contains secrets and is ignored by git. Never commit your API keys.
