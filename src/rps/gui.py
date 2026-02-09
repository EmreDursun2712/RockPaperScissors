"""PyQt5 GUI for Rock Paper Scissors with throw, shuffle, and reveal animation."""

from __future__ import annotations

import sys
from typing import Final

from PyQt5.QtCore import (
    QAbstractAnimation,
    QEasingCurve,
    QParallelAnimationGroup,
    QPoint,
    QPropertyAnimation,
    QSequentialAnimationGroup,
    QTimer,
    Qt,
    pyqtSignal,
)
from PyQt5.QtGui import QResizeEvent
from PyQt5.QtWidgets import (
    QApplication,
    QFrame,
    QGraphicsOpacityEffect,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from rps.game import Move, outcome, random_move


class Arena(QFrame):
    """Dark arena panel holding animated player and computer move labels."""

    reveal_finished = pyqtSignal()
    throw_finished = pyqtSignal()

    MOVE_EMOJI: Final[dict[Move, str]] = {
        Move.ROCK: "\u270a\ufe0f",
        Move.PAPER: "\u270b\ufe0f",
        Move.SCISSORS: "\u270c\ufe0f",
    }
    PLACEHOLDER_EMOJI: Final[str] = "❔"
    HAND_SIZE: Final[int] = 120
    HEADER_WIDTH: Final[int] = 180
    PANEL_MARGIN: Final[int] = 36
    INNER_GAP: Final[int] = 26

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("arena")
        self.setMinimumHeight(250)

        self.player_header = QLabel("Player", self)
        self.player_header.setAlignment(Qt.AlignCenter)
        self.player_header.setObjectName("arenaHeader")

        self.computer_header = QLabel("Computer", self)
        self.computer_header.setAlignment(Qt.AlignCenter)
        self.computer_header.setObjectName("arenaHeader")

        self.player_move_label = QLabel(self.PLACEHOLDER_EMOJI, self)
        self.player_move_label.setAlignment(Qt.AlignCenter)
        self.player_move_label.setObjectName("moveLabel")
        self.player_move_label.resize(self.HAND_SIZE, self.HAND_SIZE)

        self.computer_move_label = QLabel(self.PLACEHOLDER_EMOJI, self)
        self.computer_move_label.setAlignment(Qt.AlignCenter)
        self.computer_move_label.setObjectName("moveLabel")
        self.computer_move_label.resize(self.HAND_SIZE, self.HAND_SIZE)

        self._player_rest_pos = QPoint(0, 0)
        self._computer_rest_pos = QPoint(0, 0)
        self._player_center_pos = QPoint(0, 0)
        self._computer_center_pos = QPoint(0, 0)

        self._throw_group: QSequentialAnimationGroup | None = None
        self._reveal_animation: QPropertyAnimation | None = None
        self._opacity_effect = QGraphicsOpacityEffect(self.computer_move_label)
        self._opacity_effect.setOpacity(1.0)
        self.computer_move_label.setGraphicsEffect(self._opacity_effect)

        QTimer.singleShot(0, self._apply_rest_layout)

    def set_player_move(self, move: Move | None) -> None:
        """Set the player label from move or placeholder."""

        if move is None:
            self.player_move_label.setText(self.PLACEHOLDER_EMOJI)
            return
        self.player_move_label.setText(self.MOVE_EMOJI[move])

    def set_computer_move(self, move: Move | None) -> None:
        """Set the computer label from move or placeholder."""

        if move is None:
            self.computer_move_label.setText(self.PLACEHOLDER_EMOJI)
            return
        self.computer_move_label.setText(self.MOVE_EMOJI[move])

    def start_throw_animation(self) -> None:
        """Animate both move labels toward center and bounce back."""

        self._update_anchor_positions()
        self._stop_throw_animation()
        self._set_computer_opacity(1.0)

        inward_group = QParallelAnimationGroup(self)
        inward_group.addAnimation(
            self._build_pos_animation(
                self.player_move_label,
                self.player_move_label.pos(),
                self._player_center_pos,
                duration_ms=220,
                easing=QEasingCurve.OutQuad,
            )
        )
        inward_group.addAnimation(
            self._build_pos_animation(
                self.computer_move_label,
                self.computer_move_label.pos(),
                self._computer_center_pos,
                duration_ms=220,
                easing=QEasingCurve.OutQuad,
            )
        )

        return_group = QParallelAnimationGroup(self)
        return_group.addAnimation(
            self._build_pos_animation(
                self.player_move_label,
                self._player_center_pos,
                self._player_rest_pos,
                duration_ms=320,
                easing=QEasingCurve.OutBounce,
            )
        )
        return_group.addAnimation(
            self._build_pos_animation(
                self.computer_move_label,
                self._computer_center_pos,
                self._computer_rest_pos,
                duration_ms=320,
                easing=QEasingCurve.OutBounce,
            )
        )

        self._throw_group = QSequentialAnimationGroup(self)
        self._throw_group.addAnimation(inward_group)
        self._throw_group.addAnimation(return_group)
        self._throw_group.finished.connect(self.throw_finished.emit)
        self._throw_group.start()

    def start_reveal_animation(self) -> None:
        """Fade the computer move in for a small reveal effect."""

        self._stop_reveal_animation()
        self._set_computer_opacity(0.2)

        self._reveal_animation = QPropertyAnimation(
            self._opacity_effect,
            b"opacity",
            self,
        )
        self._reveal_animation.setDuration(240)
        self._reveal_animation.setStartValue(0.2)
        self._reveal_animation.setEndValue(1.0)
        self._reveal_animation.setEasingCurve(QEasingCurve.OutQuad)
        self._reveal_animation.finished.connect(self.reveal_finished.emit)
        self._reveal_animation.start()

    def reset(self) -> None:
        """Stop animations and reset labels and positions."""

        self._stop_throw_animation()
        self._stop_reveal_animation()
        self._set_computer_opacity(1.0)
        self.set_player_move(None)
        self.set_computer_move(None)
        self._apply_rest_layout()

    def is_animating(self) -> bool:
        """Return whether any arena animation is currently running."""

        throw_running = (
            self._throw_group is not None
            and self._throw_group.state() == QAbstractAnimation.Running
        )
        reveal_running = (
            self._reveal_animation is not None
            and self._reveal_animation.state() == QAbstractAnimation.Running
        )
        return throw_running or reveal_running

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self._update_anchor_positions()
        if not self.is_animating():
            self._apply_rest_layout()

    def _build_pos_animation(
        self,
        label: QLabel,
        start: QPoint,
        end: QPoint,
        duration_ms: int,
        easing: QEasingCurve.Type,
    ) -> QPropertyAnimation:
        animation = QPropertyAnimation(label, b"pos", self)
        animation.setDuration(duration_ms)
        animation.setStartValue(start)
        animation.setEndValue(end)
        animation.setEasingCurve(easing)
        return animation

    def _update_anchor_positions(self) -> None:
        width = max(self.width(), 2 * (self.HAND_SIZE + self.PANEL_MARGIN))
        height = max(self.height(), 220)

        hand_y = max(74, (height - self.HAND_SIZE) // 2 + 14)
        player_x = self.PANEL_MARGIN
        computer_x = width - self.PANEL_MARGIN - self.HAND_SIZE

        center_x = width // 2
        player_center_x = center_x - self.HAND_SIZE - (self.INNER_GAP // 2)
        computer_center_x = center_x + (self.INNER_GAP // 2)

        self._player_rest_pos = QPoint(player_x, hand_y)
        self._computer_rest_pos = QPoint(computer_x, hand_y)
        self._player_center_pos = QPoint(player_center_x, hand_y)
        self._computer_center_pos = QPoint(computer_center_x, hand_y)

        self._position_headers(player_x, computer_x)

    def _position_headers(self, player_x: int, computer_x: int) -> None:
        offset = (self.HEADER_WIDTH - self.HAND_SIZE) // 2
        header_y = 22
        self.player_header.setGeometry(
            player_x - offset,
            header_y,
            self.HEADER_WIDTH,
            32,
        )
        self.computer_header.setGeometry(
            computer_x - offset,
            header_y,
            self.HEADER_WIDTH,
            32,
        )

    def _apply_rest_layout(self) -> None:
        self._update_anchor_positions()
        self.player_move_label.move(self._player_rest_pos)
        self.computer_move_label.move(self._computer_rest_pos)

    def _set_computer_opacity(self, opacity: float) -> None:
        self._opacity_effect.setOpacity(opacity)

    def _stop_throw_animation(self) -> None:
        if self._throw_group is not None:
            self._throw_group.stop()

    def _stop_reveal_animation(self) -> None:
        if self._reveal_animation is not None:
            self._reveal_animation.stop()


class RPSWindow(QMainWindow):
    """Main application window."""

    APP_TITLE: Final[str] = "Rock Paper Scissors — Animated GUI"
    SHUFFLE_TICKS: Final[int] = 12
    SHUFFLE_INTERVAL_MS: Final[int] = 100

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(self.APP_TITLE)
        self.setMinimumSize(760, 500)

        self.player_score = 0
        self.computer_score = 0
        self.pending_player_move: Move | None = None
        self.computer_move: Move = Move.ROCK
        self.round_in_progress = False
        self.shuffle_ticks_elapsed = 0
        self.move_buttons: list[QPushButton] = []

        self.score_label: QLabel
        self.result_label: QLabel
        self.arena: Arena

        self.shuffle_timer = QTimer(self)
        self.shuffle_timer.setInterval(self.SHUFFLE_INTERVAL_MS)
        self.shuffle_timer.timeout.connect(self._shuffle_step)

        self._build_ui()
        self._apply_styles()
        self._update_score_label()

    def _build_ui(self) -> None:
        central = QWidget(self)
        self.setCentralWidget(central)

        root_layout = QVBoxLayout()
        root_layout.setContentsMargins(24, 24, 24, 24)
        root_layout.setSpacing(16)
        central.setLayout(root_layout)

        self.score_label = QLabel()
        self.score_label.setAlignment(Qt.AlignCenter)
        self.score_label.setObjectName("scoreLabel")

        self.result_label = QLabel("Choose your move")
        self.result_label.setAlignment(Qt.AlignCenter)
        self.result_label.setObjectName("resultLabel")

        self.arena = Arena(self)
        self.arena.reveal_finished.connect(self._finish_round)

        move_buttons_layout = QHBoxLayout()
        move_buttons_layout.setSpacing(10)

        for move, text in (
            (Move.ROCK, "Rock"),
            (Move.PAPER, "Paper"),
            (Move.SCISSORS, "Scissors"),
        ):
            button = QPushButton(text)
            button.setObjectName("moveButton")
            button.clicked.connect(
                lambda _checked=False, selected_move=move: self.play_round(
                    selected_move
                )
            )
            self.move_buttons.append(button)
            move_buttons_layout.addWidget(button)

        self.reset_button = QPushButton("Reset score")
        self.reset_button.setObjectName("resetButton")
        self.reset_button.clicked.connect(self.reset_score)

        root_layout.addWidget(self.score_label)
        root_layout.addWidget(self.result_label)
        root_layout.addWidget(self.arena)
        root_layout.addLayout(move_buttons_layout)
        root_layout.addWidget(self.reset_button, alignment=Qt.AlignRight)

    def _apply_styles(self) -> None:
        self.setStyleSheet(
            """
            QMainWindow {
                background-color: #f3f4f6;
            }

            QLabel#scoreLabel {
                color: #0f172a;
                font-size: 22px;
                font-weight: 700;
            }

            QLabel#resultLabel {
                color: #1f2937;
                font-size: 18px;
                font-weight: 600;
                min-height: 34px;
            }

            QFrame#arena {
                background-color: #111827;
                border: 1px solid #1f2937;
                border-radius: 14px;
            }

            QLabel#arenaHeader {
                color: #cbd5e1;
                font-size: 16px;
                font-weight: 700;
            }

            QLabel#moveLabel {
                color: #f9fafb;
                font-family: "Apple Color Emoji", "Segoe UI Emoji", "Noto Color Emoji", sans-serif;
                font-size: 64px;
                min-height: 100px;
            }

            QPushButton#moveButton {
                background-color: #2563eb;
                color: #ffffff;
                border: none;
                border-radius: 8px;
                padding: 10px 14px;
                font-size: 15px;
                font-weight: 600;
            }

            QPushButton#moveButton:hover {
                background-color: #1d4ed8;
            }

            QPushButton#moveButton:disabled {
                background-color: #93c5fd;
                color: #e5e7eb;
            }

            QPushButton#resetButton {
                background-color: #e5e7eb;
                color: #111827;
                border: 1px solid #cbd5e1;
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 14px;
                font-weight: 600;
            }

            QPushButton#resetButton:hover {
                background-color: #d1d5db;
            }
            """
        )

    def play_round(self, player_move: Move) -> None:
        """Start a round and launch throw + shuffle."""

        if self._is_round_busy():
            return

        self.round_in_progress = True
        self.pending_player_move = player_move
        self.computer_move = Move.ROCK

        self.arena.set_player_move(player_move)
        self.arena.set_computer_move(None)
        self.result_label.setText("1... 2... 3...")
        self.shuffle_ticks_elapsed = 0
        self._set_move_buttons_enabled(False)
        self.arena.start_throw_animation()
        self.shuffle_timer.start()

    def _shuffle_step(self) -> None:
        """Advance one frame of the shuffle animation."""

        if not self.round_in_progress:
            self.shuffle_timer.stop()
            return

        self.computer_move = random_move()
        self.arena.set_computer_move(self.computer_move)
        self.shuffle_ticks_elapsed += 1

        if self.shuffle_ticks_elapsed >= self.SHUFFLE_TICKS:
            self.shuffle_timer.stop()
            self._reveal_computer_choice()

    def _reveal_computer_choice(self) -> None:
        """Run reveal animation for the final computer choice."""

        if not self.round_in_progress:
            return

        self.arena.set_computer_move(self.computer_move)
        self.arena.start_reveal_animation()

    def _finish_round(self) -> None:
        """Resolve a round and update labels and scores."""

        if not self.round_in_progress or self.pending_player_move is None:
            return

        round_result = outcome(self.pending_player_move, self.computer_move)
        if round_result == "win":
            self.player_score += 1
            self.result_label.setText("You win 🔥")
        elif round_result == "lose":
            self.computer_score += 1
            self.result_label.setText("You lose 😅")
        else:
            self.result_label.setText("Tie 🤝")

        self.pending_player_move = None
        self.round_in_progress = False
        self._update_score_label()
        self._set_move_buttons_enabled(True)

    def reset_score(self) -> None:
        """Reset score and return labels to their initial state."""

        self.round_in_progress = False
        self.pending_player_move = None
        self.shuffle_ticks_elapsed = 0
        self.computer_move = Move.ROCK
        self.shuffle_timer.stop()

        self.player_score = 0
        self.computer_score = 0
        self._update_score_label()
        self.result_label.setText("Choose your move")
        self.arena.reset()
        self._set_move_buttons_enabled(True)

    def _update_score_label(self) -> None:
        self.score_label.setText(
            f"Score: Player {self.player_score} — {self.computer_score} Computer"
        )

    def _is_round_busy(self) -> bool:
        return (
            self.round_in_progress
            or self.shuffle_timer.isActive()
            or self.arena.is_animating()
        )

    def _set_move_buttons_enabled(self, enabled: bool) -> None:
        for button in self.move_buttons:
            button.setEnabled(enabled)


def main() -> None:
    """Launch the desktop application."""

    app = QApplication(sys.argv)
    window = RPSWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
