from __future__ import annotations

from app.events.process_detector import contains_any_process, running_process_names


def classify_activity() -> str:
    process_names = running_process_names()

    if contains_any_process(process_names, ["code", "vscode", "pycharm", "idea"]):
        return "coding"
    if contains_any_process(process_names, ["chrome", "msedge", "firefox", "vlc", "mpv"]):
        return "watching"
    if contains_any_process(process_names, ["spotify", "music", "applemusic"]):
        return "music"
    if contains_any_process(process_names, ["steam", "game", "launcher"]):
        return "gaming"
    if contains_any_process(process_names, ["python", "node", "terminal", "cmd", "powershell"]):
        return "working"

    return "idle"