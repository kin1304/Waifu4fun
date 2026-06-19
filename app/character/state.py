from dataclasses import dataclass


@dataclass(slots=True)
class CharacterState:
    name: str = "Yuki"
    activity: str = "sleep"
    mood: str = "calm"