# nova-ai-assistant
A lightweight, locally hosted personal AI assistant built with Python, Gradio, and Ollama—featuring a Manual &amp; Automatic Dynamic Emotion Engine, local slash commands, and persistent JSON memory.
# Nova // Local Personal AI Assistant

**Nova** is a lightweight, privacy-first personal AI assistant built with Python, Gradio, and Ollama. Designed to run smoothly on modest consumer hardware (such as 2 GB VRAM GPUs and 8 GB system RAM), Nova pairs local LLM inference with a custom **Dynamic Emotion Engine**, deterministic **slash commands**, and persistent local memory.

---

## Key Features

- **Dynamic Emotion Engine (Manual & Automatic Modes):**
  - **Automatic Mode:** Uses fast, zero-overhead CPU keyword and punctuation scoring (`emotion_engine.py`) to detect your tone and dynamically switch Nova's mood in real time.
  - **Manual Mode:** Toggle moods mid-conversation directly from the web UI without restarting or losing context.
  - **Inference Tuning per Mood:** Each emotion adjusts both behavioral system directives and generation parameters (`temperature`).
- **Local Slash Commands (`tools.py`):** Intercepts utility commands before hitting the model so actions run instantly with zero token cost:
  - `/note <text>` — Save timestamped quick notes locally to `notes.json`.
  - `/notes` — List all saved notes.
  - `/sys` — Display current local timestamp, OS details, and processor info.
- **Persistent Chat Memory:** Stores recent conversation history locally in `memory.json` with a one-click **Wipe Memory** reset button.
- **Language Drift Guardrail:** Automatically detects CJK/non-English character drift common in compact 1B models and runs a clean English recovery pass.

---

## Emotion Presets

| Mood | Temperature | Behavior |
| :--- | :---: | :--- |
| **Chill Friend** | `0.65` | Relaxed, supportive, conversational |
| **Brutally Honest** | `0.70` | Blunt, sarcastic, direct feedback with zero sugarcoating |
| **Hype Beast** | `0.85` | High-energy, enthusiastic, and encouraging |
| **Locked-In Dev** | `0.30` | Concise, strictly technical, and focused on code/debugging |

---

## Project Structure

```text
nova-ai-assistant/
├── app.py                  # Gradio UI, streaming chat loop, memory & drift handler
├── emotion_engine.py       # CPU-side keyword/sentiment mood detector & CJK guard
├── tools.py                # Local slash command handlers (/note, /notes, /sys)
├── persona.example.json    # Sample persona & emotion configuration template
├── requirements.txt        # Python dependencies (ollama, gradio)
└── .gitignore              # Excludes local memory, notes, private persona & venv
