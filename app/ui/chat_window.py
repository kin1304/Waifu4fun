from __future__ import annotations

from app.ai.memory import CharacterMemory
from app.ai.prompt_builder import build_system_prompt
from app.ai.service import AIService
from app.config import AppConfig
from PyQt6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
)


class ChatWindow(QDialog):
    def __init__(self, parent=None, *, ai_service: AIService, memory: CharacterMemory, config: AppConfig) -> None:
        super().__init__(parent)
        self.ai_service = ai_service
        self.memory = memory
        self.config = config
        self.setWindowTitle("Chat with Yuki")
        self.setMinimumSize(420, 560)

        layout = QVBoxLayout(self)

        title = QLabel("Yuki")
        title.setStyleSheet("font-size: 24px; font-weight: 700;")

        self.history = QTextEdit()
        self.history.setReadOnly(True)

        input_row = QHBoxLayout()
        self.input = QLineEdit()
        self.input.setPlaceholderText("Nhập tin nhắn...")
        self.send_button = QPushButton("Gửi")
        self.send_button.clicked.connect(self.send_message)
        self.input.returnPressed.connect(self.send_message)

        input_row.addWidget(self.input, 1)
        input_row.addWidget(self.send_button)

        layout.addWidget(title)
        layout.addWidget(self.history, 1)
        layout.addLayout(input_row)

        self._append_message("Yuki", "Chào bạn, mình là Yuki.")

    def _append_message(self, speaker: str, message: str) -> None:
        self.history.append(f"<b>{speaker}:</b> {message}")

    def send_message(self) -> None:
        text = self.input.text().strip()
        if not text:
            return

        self._append_message("Bạn", text)
        if self._looks_like_memory_fact(text):
            self._remember_fact(text)

        reply = self._reply_with_ai(text)
        self._append_message("Yuki", reply)
        self.input.clear()

    def _reply_with_ai(self, text: str) -> str:
        profile_summary = self.memory.profile_summary()
        prompt = build_system_prompt(profile_summary, "đang trò chuyện với bạn")
        messages = [
            {"role": "system", "content": prompt},
            {"role": "user", "content": text},
        ]
        return self.ai_service.reply(messages)

    def _looks_like_memory_fact(self, text: str) -> bool:
        normalized = text.lower()
        return any(keyword in normalized for keyword in ["tên", "công việc", "sở thích", "thích"])

    def _remember_fact(self, text: str) -> None:
        normalized = text.lower()
        if "tên" in normalized:
            self.memory.remember_fact("name", text)
        elif "công việc" in normalized or "làm" in normalized:
            self.memory.remember_fact("work", text)
        elif "sở thích" in normalized or "thích" in normalized:
            self.memory.remember_fact("hobby", text)