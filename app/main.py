from PyQt6.QtWidgets import QApplication

from app.config import load_config
from app.ui.waifu_window import WaifuWindow


def main() -> None:
    app = QApplication([])
    app.setApplicationName("Yuki")

    config = load_config()

    window = WaifuWindow(config)
    window.show_on_desktop_corner()

    app.exec()