from __future__ import annotations

from collections.abc import Iterable

import psutil


def running_process_names() -> list[str]:
    names: list[str] = []
    for process in psutil.process_iter(["name"]):
        info = process.info.get("name")
        if info:
            names.append(info.lower())
    return names


def contains_any_process(process_names: Iterable[str], keywords: Iterable[str]) -> bool:
    lower_names = [name.lower() for name in process_names]
    lower_keywords = [keyword.lower() for keyword in keywords]
    return any(keyword in name for name in lower_names for keyword in lower_keywords)