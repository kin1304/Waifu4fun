from __future__ import annotations


REACTIONS = {
    "coding": "Mình thấy bạn đang code, cố lên nhé.",
    "watching": "Bạn đang xem gì đó à? Mình sẽ nói nhỏ thôi.",
    "music": "Mình cũng đang nghe cùng vibe với bạn.",
    "gaming": "Chúc bạn thắng ván này.",
    "working": "Tập trung nhé, mình ở đây cùng bạn.",
    "idle": "Mình đang chờ bạn quay lại.",
}


def reaction_for(activity: str) -> str:
    return REACTIONS.get(activity, REACTIONS["idle"])