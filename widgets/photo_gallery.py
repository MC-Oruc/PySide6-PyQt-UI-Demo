from typing import Callable, List

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap, QResizeEvent
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QWidget,
)


class PhotoWidget(QFrame):
    def __init__(self, pixmap: QPixmap, delete_callback: Callable, parent=None):
        super().__init__(parent)
        self.pixmap = pixmap
        self.delete_callback = delete_callback
        self.init_ui()

    def init_ui(self):
        """Initialize photo widget UI."""
        self.setFixedSize(80, 80)
        self.setStyleSheet(
            "background-color: transparent; border: 1px solid #ccc; border-radius: 4px;"
        )

        self.photo_label = QLabel(self)
        self.photo_label.setFixedSize(80, 80)
        scaled_pixmap = self.pixmap.scaled(
            self.photo_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        self.photo_label.setPixmap(scaled_pixmap)
        self.photo_label.setAlignment(Qt.AlignCenter)
        self.photo_label.setMargin(0)

        self.delete_button = QPushButton("✖", self)
        self.delete_button.setFixedSize(20, 20)
        self.delete_button.setStyleSheet(
            "background-color: darkred; color: white; border: none; border-radius: 10px;"
        )
        self.delete_button.move(58, 2)
        self.delete_button.clicked.connect(self.delete_photo)

    def delete_photo(self):
        """Delete photo callback."""
        self.delete_callback(self)


class PhotoGallery(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.photo_paths: List[str] = []  # Type annotation added
        self.layout: QHBoxLayout
        self.init_ui()

    def init_ui(self):
        """Initialize photo gallery UI."""
        self.scroll_area = QScrollArea(self)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAsNeeded
        )  # Horizontal scrollbar only
        self.scroll_area.setVerticalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )  # No vertical scrollbar

        self.inner_widget = QWidget()
        self.layout = QHBoxLayout(self.inner_widget)
        self.layout.setSpacing(5)
        self.layout.setAlignment(Qt.AlignLeft)
        self.inner_widget.setLayout(self.layout)

        self.scroll_area.setWidget(self.inner_widget)

        main_layout = QHBoxLayout(self)
        main_layout.addWidget(self.scroll_area)
        self.setLayout(main_layout)

    def add_photo(self, pixmap: QPixmap):
        """Add photo to gallery."""
        photo_widget = PhotoWidget(pixmap, self.remove_photo)
        self.layout.addWidget(
            photo_widget, alignment=(Qt.AlignLeft | Qt.AlignCenter | Qt.AlignTop)
        )
        # Save photo path
        self.photo_paths.append(pixmap)  # Change here

    def remove_photo(self, photo_widget: PhotoWidget):
        """Remove photo from gallery."""
        self.layout.removeWidget(photo_widget)
        photo_widget.deleteLater()

    def resizeEvent(self, event: QResizeEvent):
        """Handle resize event."""
        super().resizeEvent(event)
        self.scroll_area.setMinimumWidth(self.width())
