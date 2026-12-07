import re


def detect_emotion(message: str, available_emotions: list[str], fallback: str) -> str:
    text = message.lower().strip()

    dev_keywords = [
        "code", "python", "bug", "error", "traceback", "sql", "api", "git",
        "ram", "vram", "gpu", "cpu", "bios", "driver", "linux", "windows",
        "script", "function", "compile", "install", "config", "json", "terminal"
    ]
    hype_keywords = [
        "let's go", "lets go", "hyped", "awesome", "sick", "insane", "cracked",
        "fired up", "built", "finished", "worked", "win", "pumped", "yay"
    ]
    blunt_keywords = [
        "stupid", "dumb", "trash", "garbage", "annoying", "hate", "sucks",
        "roast", "be honest", "truth", "fuck", "shit", "bitch", "wtf", "bruh"
    ]

    dev_score = sum(1 for kw in dev_keywords if re.search(rf"\b{re.escape(kw)}\b", text))
    hype_score = sum(1 for kw in hype_keywords if re.search(rf"\b{re.escape(kw)}\b", text)) + text.count("!")
    blunt_score = sum(1 for kw in blunt_keywords if re.search(rf"\b{re.escape(kw)}\b", text))

    scores = {
        "Locked-In Dev": dev_score,
        "Hype Beast": hype_score,
        "Brutally Honest": blunt_score,
    }
    best_mood = max(scores, key=scores.get)
    if scores[best_mood] > 0 and best_mood in available_emotions:
        return best_mood

    if "Chill Friend" in available_emotions:
        return "Chill Friend"
    return fallback


def has_cjk_or_non_ascii_drift(text: str) -> bool:
    return bool(re.search(r"[\u4e00-\u9fff\u3400-\u4dbf]", text))
