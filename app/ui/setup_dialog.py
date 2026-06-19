from __future__ import annotations

from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QDialogButtonBox,
    QVBoxLayout,
)

from app.config import AppConfig


class SetupDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Yuki setup lần đầu")
        self.setMinimumWidth(520)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.provider = QComboBox()
        self.provider.addItems(["ollama_local", "ollama_cloud", "openai"])

        self.base_url = QLineEdit("http://localhost:11434")
        self.api_key = QLineEdit()
        self.api_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.model = QLineEdit("qwen3:8b")

        image_row = QHBoxLayout()
        self.character_image = QLineEdit()
        self.image_button = QPushButton("Chọn ảnh")
        self.image_button.clicked.connect(self.pick_image)
        image_row.addWidget(self.character_image, 1)
        image_row.addWidget(self.image_button)

        form.addRow("Provider", self.provider)
        form.addRow("Base URL", self.base_url)
        form.addRow("API key", self.api_key)
        form.addRow("Model", self.model)
        form.addRow("Ảnh nhân vật", image_row)

        self.provider.currentTextChanged.connect(self._sync_provider_fields)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addLayout(form)
        layout.addWidget(buttons)

        self._sync_provider_fields(self.provider.currentText())

    def _sync_provider_fields(self, provider: str) -> None:
        provider = provider.lower()
        requires_api_key = provider in {"openai", "ollama_cloud"}
        self.api_key.setEnabled(requires_api_key)

        if provider == "openai":
            self.base_url.setPlaceholderText("https://api.openai.com")
            if not self.base_url.text().strip():
                self.base_url.setText("https://api.openai.com")
            self.model.setPlaceholderText("gpt-4o-mini")
        elif provider == "ollama_cloud":
            self.base_url.setPlaceholderText("https://ollama.com/api")
            if not self.base_url.text().strip():
                self.base_url.setText("https://ollama.com/api")
            self.model.setPlaceholderText("gpt-oss:120b")
        else:
            self.base_url.setPlaceholderText("http://localhost:11434")
            if not self.base_url.text().strip():
                self.base_url.setText("http://localhost:11434")
            self.model.setPlaceholderText("qwen3:8b")

    def pick_image(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Chọn ảnh nhân vật",
            "",
            "Images (*.png *.jpg *.jpeg *.webp *.bmp)",
        )
        if file_path:
            self.character_image.setText(file_path)

    def to_config(self) -> AppConfig:
        return AppConfig(
            provider=self.provider.currentText().strip().lower(),
            base_url=self.base_url.text().strip(),
            api_key=self.api_key.text().strip(),
            model=self.model.text().strip(),
            character_image=self.character_image.text().strip(),
        )
