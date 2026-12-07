from datetime import datetime
import json
from pathlib import Path
import platform

NOTES_FILE = Path("notes.json")


def load_notes() -> list[dict]:
    if NOTES_FILE.exists():
        try:
            data = json.loads(NOTES_FILE.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return data
        except json.JSONDecodeError:
            pass
    return []


def add_note(text: str) -> str:
    cleaned = text.strip()
    if not cleaned:
        return "Provide note text after /note."
    notes = load_notes()
    entry = {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "note": cleaned,
    }
    notes.append(entry)
    NOTES_FILE.write_text(json.dumps(notes, indent=2), encoding="utf-8")
    return f"Saved note #{len(notes)}: {entry['note']}"


def list_notes() -> str:
    notes = load_notes()
    if not notes:
        return "No saved notes yet."
    return "\n".join(f"{i + 1}. [{n['time']}] {n['note']}" for i, n in enumerate(notes))


def get_system_info() -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return (
        f"Time: {now} | OS: {platform.system()} {platform.release()} | "
        f"Processor: {platform.processor() or 'Unknown'}"
    )
