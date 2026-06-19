from __future__ import annotations

from PyQt6.QtCore import QObject, QTimer, pyqtSignal

from app.character.activities import ACTIVITIES


class ActivityScheduler(QObject):
    activityChanged = pyqtSignal(str)

    def __init__(self) -> None:
        super().__init__()
        self._index = 0
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._advance)

    def start(self, interval_ms: int = 60_000) -> None:
        self._timer.start(interval_ms)

    def stop(self) -> None:
        self._timer.stop()

    def current_activity(self) -> str:
        return ACTIVITIES[self._index].key

    def _advance(self) -> None:
        self._index = (self._index + 1) % len(ACTIVITIES)
        self.activityChanged.emit(ACTIVITIES[self._index].key)