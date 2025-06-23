from typing import Any

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import QTextEdit


class CustomTextEdit(QTextEdit):
    enterPressed = Signal()

    def __init__(self, parent=None, *args: Any, **kwargs: Any) -> None:
        super().__init__(parent, *args, **kwargs)
        self.setStyleSheet(parent.styleSheet())

    def keyPressEvent(self, event: QKeyEvent) -> None:
        """Handle key press events."""
        if event.key() == Qt.Key_Return:
            if event.modifiers() & Qt.ShiftModifier:
                self.insertPlainText("\n")
            else:
                self.enterPressed.emit()  # Emit signal when Enter is pressed
        else:
            super().keyPressEvent(event)
