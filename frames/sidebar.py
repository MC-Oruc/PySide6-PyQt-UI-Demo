from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from MainUI import MainUI

from PySide6.QtCore import Qt, QTimer, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from frames.account_management_frame import AccountManagementFrame
from frames.bulk_message_frame import BulkMessageFrame
from frames.fast_bulk_message_frame import FastBulkMessageFrame
from frames.guide_frame import GuideFrame
from frames.number_collect_frame import NumberCollectFrame
from frames.settings_frame import SettingsFrame
from frames.wp_bulk_message_frame import GroupBroadcastFrame
from widgets.hover_button import HoverButton

class Sidebar(QFrame):
    def __init__(self, parent: QMainWindow) -> None:
        """Initialize sidebar menu."""
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        
        self.parent = parent
        self.initUI()

    def initUI(self) -> None:
        """Initialize UI components."""
        self.setMinimumWidth(200)
        self.setMaximumWidth(1000)

        self.sidebar_layout = QVBoxLayout(self)
        self.sidebar_layout.setAlignment(Qt.AlignLeft)
        self.sidebar_layout.setSpacing(0)
        self.sidebar_layout.setContentsMargins(10, 10, 10, 10)

        self.top_layout = self.create_top_layout()
        self.container = self.create_container_layout()
        self.bottom_layout = self.create_bottom_layout()

        self.sidebar_layout.addLayout(self.top_layout)
        self.sidebar_layout.addWidget(self.container)
        self.sidebar_layout.addLayout(self.bottom_layout)

    def create_top_layout(self) -> QVBoxLayout:
        """Create top layout."""
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignTop | Qt.AlignCenter)
        layout.setSpacing(5)  # Reduced spacing
        layout.setContentsMargins(0, 0, 0, 20)  # Reduced bottom margin

        self.account_svg = QSvgWidget("svg/sidebar-icon.svg")
        self.account_svg.setFixedSize(100, 100)

        # Add project name label
        self.project_name_label = QLabel("MessageHub")
        self.project_name_label.setAlignment(Qt.AlignCenter)
        self.project_name_label.setObjectName("projectNameLabel")
        self.project_name_label.setWordWrap(True)
        self.project_name_label.setFixedWidth(150)

        layout.addWidget(self.account_svg, alignment=Qt.AlignCenter)
        layout.addWidget(self.project_name_label, alignment=Qt.AlignCenter)

        return layout

    def create_bottom_layout(self) -> QHBoxLayout:
        """Create bottom layout with GitHub link."""
        layout = QHBoxLayout()
        layout.setAlignment(Qt.AlignBottom | Qt.AlignCenter)
        layout.setSpacing(5)
        layout.setContentsMargins(0, 0, 0, 0)

        self.svg = QSvgWidget("svg/favicon-dark.svg")
        self.svg.setFixedSize(70, 70)
        self.svg.mousePressEvent = self.open_url

        self.youtube_text = QLabel("Github\nLink")
        self.youtube_text.setAlignment(Qt.AlignCenter)
        self.youtube_text.setObjectName("youtube_text")
        self.youtube_text.mousePressEvent = self.open_url

        layout.addWidget(self.svg, alignment=Qt.AlignLeft)
        layout.addWidget(self.youtube_text, alignment=Qt.AlignRight)

        return layout

    def create_container_layout(self) -> QWidget:
        """Create container layout with navigation buttons."""
        container = QWidget(self)
        layout = QVBoxLayout(container)
        layout.setSpacing(5)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setAlignment(Qt.AlignCenter)

        # Butonları oluştur ve düzenle
        self.create_buttons(layout)

        return container

    def create_buttons(self, layout: QVBoxLayout) -> None:
        """Create navigation buttons."""
        buttons = [
            ("Hesap Yönetimi", AccountManagementFrame),
            ("Rehber Oluştur", GuideFrame),
            ("Rehbere Toplu Mesaj Gönder", BulkMessageFrame),
            ("İletişim Gruplarından\nKişi Topla", NumberCollectFrame),  # Updated text
            ("İletişim Gruplarına\nToplu Mesaj Gönder", GroupBroadcastFrame),  # Updated text and class
            ("Hızlı Toplu Mesaj Gönder", FastBulkMessageFrame),
            ("Gönderim Ayarları", SettingsFrame),
        ]

        for text, frame_class in buttons:
            button = HoverButton(text, border_radius=2)
            button.clicked.connect(lambda _, cls=frame_class: self.switch_frame(cls))
            layout.addWidget(button)

    def switch_frame(self, frame_class: QWidget) -> None:
        """Switch to specified frame."""
        self.parent: MainUI  # MainUI type object
        if (
            self.parent.fast_bulk_message_frame.is_sending
            or self.parent.bulk_message_frame.is_sending
            or self.parent.group_broadcast_frame.is_sending
        ):  # If message sending is in progress
            return
        frame = self.parent.findChild(frame_class)
        if frame:
            self.parent.switch_frame(frame)
            QTimer.singleShot(0, lambda: self.update_frame_data(frame))

    def update_frame_data(self, frame: QWidget) -> None:
        """Update frame data."""
        if isinstance(frame, BulkMessageFrame):
            self.update_guide_list(frame)
        elif isinstance(frame, GroupBroadcastFrame) or isinstance(  # Updated class name
            frame, NumberCollectFrame
        ):
            self.get_communication_groups_name(frame)  # Updated method name

    def update_guide_list(self, frame: BulkMessageFrame) -> None:
        """Update contact list in BulkMessageFrame."""
        guide_names = ["Rehber 1", "Rehber 2"]
        frame.guide_list.clear()
        frame.guide_list.addItems(guide_names)

    def get_communication_groups_name(self, frame: GroupBroadcastFrame) -> None:  # Updated method and parameter
        """Get communication group names."""  # Updated docstring
        guide_names = ["İletişim Grubu 1", "İletişim Grubu 2"]  # Updated group names
        frame.guide_list.clear()
        frame.guide_list.addItems(guide_names)

    def open_url(self, event=None) -> None:
        """Open URL in default web browser."""
        url = QUrl("https://github.com/MC-Oruc")
        QDesktopServices.openUrl(url)