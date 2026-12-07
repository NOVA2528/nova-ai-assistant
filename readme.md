# Kairo — Local Personal AI Assistant

A lightweight, 100% offline personal AI assistant built with Python, Gradio, and Ollama. Designed to run smoothly on modest hardware while offering custom personalities, a dynamic **Manual/Automatic Emotion Engine**, persistent JSON memory, and deterministic slash commands.

## Features

* **Dynamic Emotion Engine (Manual & Automatic):**
  * **Manual Mode:** Toggle between custom moods (*Chill Friend*, *Brutally Honest*, *Hype Beast*, *Locked-In Dev*) mid-conversation via the web UI.
  * **Automatic Mode:** Analyzes your incoming message in real time (zero extra LLM overhead) and switches the active mood and model `temperature` to match your tone.
* **Built-in Slash Commands:** Intercepts commands before hitting the LLM for instant deterministic execution:
  * `/note <text>` — Saves a timestamped note to `notes.json`.
  * `/notes` — Lists all saved notes.
  * `/sys` — Displays local system time, OS, and processor info.
* **English Drift Guardrail:** Automatically detects CJK/non-English character drift common in small quantized/abliterated models and regenerates a clean English response.
* **Persistent Sliding-Window Memory:** Stores the last 30 messages locally in `memory.json` so conversations persist across restarts without overwhelming low-VRAM GPUs.
* **Privacy First:** Personal configurations (`persona.json`), chat history (`memory.json`), and notes (`notes.json`) are excluded via `.gitignore`.

## Project Structure

```text
├── app.py                  # Gradio UI, streaming Ollama inference & command router
├── emotion_engine.py       # Real-time sentiment/keyword mood scorer & CJK drift detector
├── tools.py                # Local slash command handlers (/note, /notes, /sys)
├── persona.example.json    # Safe public template for AI identity & emotion presets
├── requirements.txt        # Python dependencies
└── .gitignore              # Keeps local memory, notes, and private persona out of Git
```

## Quick Start

### 1. Prerequisites
* [Python 3.10+](https://www.python.org/)
* [Ollama](https://ollama.com/) installed and running locally

Pull the default lightweight model:
```bash
ollama run huihui_ai/llama3.2-abliterate:1b
```

### 2. Installation
Clone the repository and install dependencies inside a virtual environment:

```bash
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>

python -m venv .venv
# On Windows:
.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Customize Your Persona (Optional)
Copy `persona.example.json` to `persona.json` and edit the AI's name, base personality, emotion presets, or `temperature` values. (`persona.json` is ignored by Git so your personal profile stays private.)

```bash
cp persona.example.json persona.json
```

### 4. Run the Assistant
```bash
python app.py
```
Open the local URL shown in your terminal (default: `http://127.0.0.1:7860`).

## Emotion Presets

| Mood | Temperature | Behavior |
| :--- | :---: | :--- |
| **Chill Friend** | `0.65` | Relaxed, conversational, casual tone |
| **Brutally Honest** | `0.70` | Blunt, sarcastic, direct feedback with zero sugarcoating |
| **Hype Beast** | `0.85` | High-energy, enthusiastic, expressive reactions |
| **Locked-In Dev** | `0.30` | Strictly technical, concise, accurate coding & hardware help |

## License

MIT License — feel free to fork, modify, and build your own custom tools and moods on top of it.