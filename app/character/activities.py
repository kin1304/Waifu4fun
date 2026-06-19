from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Activity:
    key: str
    label: str
    emoji: str


ACTIVITIES = [
    Activity("sleep", "ngủ", "😴"),
    Activity("eat", "ăn", "🍜"),
    Activity("read", "đọc sách", "📖"),
    Activity("play", "chơi game", "🎮"),
    Activity("music", "nghe nhạc", "🎧"),
]