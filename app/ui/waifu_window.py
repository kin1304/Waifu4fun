from __future__ import annotations

import random

from PyQt6.QtCore import QPoint, QRectF, QTimer, Qt
from PyQt6.QtGui import QAction, QColor, QPainter, QPainterPath, QPixmap, QRadialGradient
from PyQt6.QtWidgets import (
    QApplication,
    QGraphicsDropShadowEffect,
    QLabel,
    QMenu,
    QVBoxLayout,
    QWidget,
)

from app.ai.memory import CharacterMemory
from app.ai.service import AIService
from app.character.activities import ACTIVITIES, Activity
from app.config import AppConfig
from app.ui.chat_window import ChatWindow


class WaifuWindow(QWidget):
    def __init__(self, config: AppConfig) -> None:
        super().__init__()
        self.config = config
        self._chat_window: ChatWindow | None = None
        self._current_activity = ACTIVITIES[0]
        self._wander_enabled = config.auto_wander
        self._wander_target: QPoint | None = None
        self._wander_speed = 4
        self._jump_frames: list[int] = []
        self._jump_index = 0
        self._jump_origin = QPoint()

        self.memory = CharacterMemory(config.memory_log_path)
        self.ai_service = AIService(config)

        self._wander_timer = QTimer(self)
        self._wander_timer.setInterval(35)
        self._wander_timer.timeout.connect(self._update_wander)

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(240, 280)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(28)
        shadow.setOffset(0, 12)
        shadow.setColor(QColor(0, 0, 0, 120))
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        self.avatar = QLabel()
        self.avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.avatar.setFixedSize(120, 120)
        self.avatar.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.avatar.customContextMenuRequested.connect(self.show_activity_menu)
        self._apply_avatar_image()

        self.name_label = QLabel("Yuki")
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.name_label.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.name_label.customContextMenuRequested.connect(self.show_activity_menu)
        self.name_label.setStyleSheet("color: #fff7f0; font-size: 28px; font-weight: 700;")

        self.status_label = QLabel(self._format_activity(self._current_activity))
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.status_label.customContextMenuRequested.connect(self.show_activity_menu)
        self.status_label.setStyleSheet("color: #ffe8d8; font-size: 18px; font-weight: 600;")

        self.hint_label = QLabel("Click phải để mở menu")
        self.hint_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.hint_label.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.hint_label.customContextMenuRequested.connect(self.show_activity_menu)
        self.hint_label.setStyleSheet("color: rgba(255, 248, 240, 180); font-size: 13px;")

        layout.addStretch(1)
        layout.addWidget(self.avatar, alignment=Qt.AlignmentFlag.AlignHCenter)
        layout.addWidget(self.name_label)
        layout.addWidget(self.status_label)
        layout.addWidget(self.hint_label)
        layout.addStretch(1)

        if self._wander_enabled:
            self._wander_timer.start()

    def _format_activity(self, activity: Activity) -> str:
        return f"{activity.emoji} {activity.label}"

    def _set_activity(self, activity: Activity) -> None:
        self._current_activity = activity
        self.status_label.setText(self._format_activity(activity))

    def show_activity_menu(self, position=None) -> None:
        menu = QMenu(self)

        chat_action = QAction("Mở chat", self)
        chat_action.triggered.connect(self.open_chat)
        menu.addAction(chat_action)

        wander_action = QAction("Chạy nhảy trên desktop", self)
        wander_action.setCheckable(True)
        wander_action.setChecked(self._wander_enabled)
        wander_action.toggled.connect(self.set_wander_enabled)
        menu.addAction(wander_action)

        menu.addSeparator()

        activities_menu = menu.addMenu("Hoạt động")
        for activity in ACTIVITIES:
            action = QAction(self._format_activity(activity), self)
            action.triggered.connect(lambda checked=False, item=activity: self._set_activity(item))
            activities_menu.addAction(action)

        menu.addSeparator()

        exit_action = QAction("Thoát chương trình", self)
        exit_action.triggered.connect(self._quit_app)
        menu.addAction(exit_action)

        if position is not None and hasattr(position, "toPoint"):
            global_position = position.toPoint()
        elif position is not None:
            global_position = position
        else:
            global_position = self.mapToGlobal(self.rect().center())

        menu.exec(global_position)

    def set_wander_enabled(self, enabled: bool) -> None:
        self._wander_enabled = enabled
        if enabled:
            if not self._wander_timer.isActive():
                self._wander_timer.start()
            self._pick_wander_target()
        else:
            self._wander_timer.stop()
            self._wander_target = None
            self._jump_frames = []

    def _update_wander(self) -> None:
        if not self._wander_enabled:
            return

        screen = self.screen()
        if screen is None:
            return

        if self._jump_frames:
            offset = self._jump_frames[self._jump_index]
            self.move(self._jump_origin.x(), self._jump_origin.y() + offset)
            self._jump_index += 1
            if self._jump_index >= len(self._jump_frames):
                self._jump_frames = []
                self._jump_index = 0
                self._pick_wander_target()
            return

        if self._wander_target is None:
            self._pick_wander_target()
            return

        current = self.pos()
        delta_x = self._wander_target.x() - current.x()
        delta_y = self._wander_target.y() - current.y()

        if abs(delta_x) <= self._wander_speed and abs(delta_y) <= self._wander_speed:
            self.move(self._wander_target)
            if random.random() < 0.45:
                self._start_jump()
            else:
                self._pick_wander_target()
            return

        step_x = max(-self._wander_speed, min(self._wander_speed, delta_x))
        step_y = max(-self._wander_speed, min(self._wander_speed, delta_y))
        self.move(current.x() + step_x, current.y() + step_y)

    def _pick_wander_target(self) -> None:
        screen = self.screen()
        if screen is None:
            return

        geometry = screen.availableGeometry()
        margin = 8
        min_x = geometry.x() + margin
        min_y = geometry.y() + margin
        max_x = geometry.x() + geometry.width() - self.width() - margin
        max_y = geometry.y() + geometry.height() - self.height() - margin

        current = self.pos()
        target_x = max(min_x, min(max_x, current.x() + random.randint(-260, 260)))
        target_y = max(min_y, min(max_y, current.y() + random.randint(-140, 140)))

        self._wander_target = QPoint(target_x, target_y)
        self._wander_speed = random.randint(3, 6)

    def _start_jump(self) -> None:
        self._jump_origin = self.pos()
        self._jump_frames = [0, -8, -16, -12, -4, 0, 3, 0]
        self._jump_index = 0

    def _quit_app(self) -> None:
        app = QApplication.instance()
        if app is not None:
            app.quit()

    def _apply_avatar_image(self) -> None:
        image_path = self.config.character_image.strip()
        if image_path:
            pixmap = QPixmap(image_path)
            if not pixmap.isNull():
                self.avatar.setPixmap(
                    pixmap.scaled(
                        self.avatar.size(),
                        Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                        Qt.TransformationMode.SmoothTransformation,
                    )
                )
                self.avatar.setStyleSheet("border-radius: 60px; background: rgba(255, 255, 255, 18);")
                return

        self.avatar.setText("Y")
        self.avatar.setStyleSheet(
            """
            QLabel {
                color: #fff9f3;
                background: rgba(255, 176, 140, 190);
                border-radius: 60px;
                font-size: 56px;
                font-weight: 700;
            }
            """
        )

    def show_on_desktop_corner(self) -> None:
        self.show()
        screen = self.screen()
        if screen is None:
            return

        geometry = screen.availableGeometry()
        margin = 24
        x = geometry.x() + geometry.width() - self.width() - margin
        y = geometry.y() + geometry.height() - self.height() - margin
        self.move(x, y)
        if self._wander_enabled:
            self._pick_wander_target()

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = QRectF(self.rect().adjusted(8, 8, -8, -8))
        path = QPainterPath()
        path.addRoundedRect(rect, 28, 28)

        gradient = QRadialGradient(rect.center(), rect.width() * 0.75)
        gradient.setColorAt(0.0, QColor(255, 207, 185, 220))
        gradient.setColorAt(1.0, QColor(111, 67, 58, 180))
        painter.fillPath(path, gradient)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.RightButton:
            self.show_activity_menu(event.globalPosition().toPoint())

    def contextMenuEvent(self, event) -> None:  # noqa: N802
        self.show_activity_menu(event.globalPos())

    def open_chat(self) -> None:
        if self._chat_window is None:
            self._chat_window = ChatWindow(
                self,
                ai_service=self.ai_service,
                memory=self.memory,
                config=self.config,
            )
        self._chat_window.show()
        self._chat_window.raise_()
        self._chat_window.activateWindow()
