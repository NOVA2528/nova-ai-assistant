import json
from pathlib import Path
import gradio as gr
import ollama
from emotion_engine import detect_emotion, has_cjk_or_non_ascii_drift
from tools import add_note, list_notes, get_system_info

PERSONA_FILE = Path("persona.json")
FALLBACK_PERSONA_FILE = Path("persona.example.json")
MEMORY_FILE = Path("memory.json")

DEFAULT_PERSONA = {
    "ai_name": "Kairo",
    "model": "huihui_ai/llama3.2-abliterate:1b",
    "base_personality": "You are a direct, casual personal AI assistant. Reply 100% in English only.",
    "emotions": {
        "Chill Friend": {"temperature": 0.65, "directive": "Be casual, friendly, and helpful in English."},
        "Locked-In Dev": {"temperature": 0.3, "directive": "Be strictly technical, concise, and accurate in English."},
    },
}


def load_persona() -> dict:
    for path in (PERSONA_FILE, FALLBACK_PERSONA_FILE):
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8-sig"))
    return DEFAULT_PERSONA


def build_system_prompt(persona: dict, emotion_name: str) -> str:
    emotions = persona.get("emotions", DEFAULT_PERSONA["emotions"])
    emotion_cfg = emotions.get(emotion_name, next(iter(emotions.values())))
    return (
        f"Your name is {persona['ai_name']}.\n"
        f"{persona['base_personality']}\n"
        f"{emotion_cfg['directive']}"
    )


def load_memory() -> list[dict]:
    if MEMORY_FILE.exists():
        try:
            data = json.loads(MEMORY_FILE.read_text(encoding="utf-8-sig"))
            if isinstance(data, list):
                return data[-30:]
        except json.JSONDecodeError:
            pass
    return []


def save_memory(history: list[dict]) -> None:
    MEMORY_FILE.write_text(json.dumps(history[-30:], indent=2), encoding="utf-8")


persona = load_persona()
AI_NAME = persona["ai_name"]
MODEL_NAME = persona["model"]
EMOTIONS = persona.get("emotions", DEFAULT_PERSONA["emotions"])
EMOTION_CHOICES = list(EMOTIONS.keys())


def handle_slash_command(message: str) -> str | None:
    cmd = message.strip()
    if cmd.startswith("/note "):
        return add_note(cmd[6:])
    if cmd == "/notes":
        return list_notes()
    if cmd == "/sys":
        return get_system_info()
    return None


def chat_stream(message: str, history: list[dict], control_mode: str, manual_emotion: str):
    cmd_output = handle_slash_command(message)
    if cmd_output is not None:
        yield cmd_output
        save_memory(
            history
            + [{"role": "user", "content": message}, {"role": "assistant", "content": cmd_output}]
        )
        return

    active_emotion = (
        detect_emotion(message, EMOTION_CHOICES, EMOTION_CHOICES[0])
        if control_mode == "Automatic"
        else manual_emotion
    )
    temp = EMOTIONS.get(active_emotion, {}).get("temperature", 0.65)
    system_prompt = build_system_prompt(persona, active_emotion)

    messages = [{"role": "system", "content": system_prompt}]
    for turn in history:
        role = turn.get("role")
        content = turn.get("content")
        if role in ("user", "assistant") and isinstance(content, str):
            messages.append({"role": role, "content": content})
    messages.append({"role": "user", "content": message})

    partial_reply = ""
    for chunk in ollama.chat(
        model=MODEL_NAME,
        messages=messages,
        stream=True,
        options={"temperature": temp, "repeat_penalty": 1.15, "num_ctx": 2048},
    ):
        token = chunk["message"]["content"]
        partial_reply += token
        yield partial_reply

    if has_cjk_or_non_ascii_drift(partial_reply):
        strict_messages = [
            {
                "role": "system",
                "content": system_prompt + "\nSTRICT OVERRIDE: Rewrite in plain English only. Zero Chinese characters.",
            },
            {"role": "user", "content": message},
        ]
        retry = ollama.chat(
            model=MODEL_NAME,
            messages=strict_messages,
            stream=False,
            options={"temperature": 0.35, "repeat_penalty": 1.2, "num_ctx": 2048},
        )
        cleaned = retry["message"]["content"].strip()
        if cleaned and not has_cjk_or_non_ascii_drift(cleaned):
            partial_reply = cleaned
            yield partial_reply

    save_memory(
        history
        + [{"role": "user", "content": message}, {"role": "assistant", "content": partial_reply}]
    )


def update_mood_indicator(control_mode: str, manual_emotion: str, last_msg: str = "") -> str:
    if control_mode == "Automatic":
        detected = detect_emotion(last_msg, EMOTION_CHOICES, EMOTION_CHOICES[0]) if last_msg else EMOTION_CHOICES[0]
        return f"**Mode:** Automatic • **Current Mood:** `{detected}`"
    return f"**Mode:** Manual • **Current Mood:** `{manual_emotion}`"


with gr.Blocks(title=f"{AI_NAME} — Personal AI") as demo:
    gr.Markdown(f"# {AI_NAME} // Personal AI with Manual & Auto Emotion Engine")
    gr.Markdown("Switch between **Manual** and **Automatic** mood control • Commands: `/note <text>`, `/notes`, `/sys`")

    with gr.Row():
        control_mode = gr.Radio(
            choices=["Manual", "Automatic"],
            value="Automatic",
            label="Emotion Mode",
            interactive=True,
        )
        manual_emotion = gr.Radio(
            choices=EMOTION_CHOICES,
            value=EMOTION_CHOICES[0],
            label="Manual Mood (used in Manual mode)",
            interactive=True,
        )

    mood_status = gr.Markdown(update_mood_indicator("Automatic", EMOTION_CHOICES[0]))

    chatbot = gr.Chatbot(value=load_memory(), height=450)
    chat_ui = gr.ChatInterface(
        fn=chat_stream,
        chatbot=chatbot,
        additional_inputs=[control_mode, manual_emotion],
    )

    control_mode.change(
        fn=update_mood_indicator,
        inputs=[control_mode, manual_emotion],
        outputs=mood_status,
    )
    manual_emotion.change(
        fn=update_mood_indicator,
        inputs=[control_mode, manual_emotion],
        outputs=mood_status,
    )
    chat_ui.textbox.submit(
        fn=lambda msg, mode, mood: update_mood_indicator(mode, mood, msg),
        inputs=[chat_ui.textbox, control_mode, manual_emotion],
        outputs=mood_status,
    )

    wipe_btn = gr.Button("Wipe Memory")
    wipe_btn.click(fn=lambda: ([], save_memory([]))[0], outputs=chatbot)

if __name__ == "__main__":
    demo.launch()
