from typing import List

from PySide6.QtCore import Qt, QThread
from PySide6.QtWidgets import QMainWindow, QMessageBox, QVBoxLayout

from frames.send_messages_worker import SendMessagesWorkerGroup
from frames.base_bulk_message_frame import BaseBulkMessageFrame


class GroupBroadcastFrame(BaseBulkMessageFrame):
    """Specialized frame class for bulk messaging to communication groups."""

    def __init__(self, parent: QMainWindow) -> None:
        """
        Initialize GroupBroadcastFrame.

        :param parent: Parent window object
        """
        super().__init__(parent)
        self.setObjectName("groupBroadcastFrame")
        self.initUI()

    def initUI(self) -> None:
        """Create user interface."""
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setAlignment(Qt.AlignTop)
        self.main_layout.setSpacing(10)
        self.main_layout.setContentsMargins(10, 20, 10, 20)

        self.top_layout = self.create_top_layout()
        self.container_layout = self.create_container_layout()

        self.main_layout.addLayout(self.top_layout)
        self.main_layout.addLayout(self.container_layout)

    def get_frame_title(self) -> str:
        return "İletişim Gruplarına Toplu Mesaj Gönder"  # Changed from "Whatsapp Gruplarına..."

    def get_list_title(self) -> str:
        return "Gruplar"  # Changed from "Gruplar"

    def get_group_items(self) -> List[str]:
        return ["İletişim Grubu 1", "İletişim Grubu 2"]  # Updated group names

    def sendMessages(self) -> None:
        """Start message sending process."""
        if self.is_sending:
            return

        messages = self.get_messages()
        selected_groups = self.get_selected_groups()
        media_files = self.media_paths

        if not any(messages):
            QMessageBox.warning(
                self, "No Message Entered", "Please enter at least one message."
            )
            return

        if not selected_groups:
            QMessageBox.warning(
                self, "No Group Selected", "Please select at least one communication group."
            )
            return

        self.start_sending_process(selected_groups, messages, media_files)

    def start_sending_process(
        self, numbers: List[str], messages: List[str], media_files: List[str]
    ) -> None:
        """Start message sending process and show progress dialog."""
        self.is_sending = True
        self.parent.setEnabled(False)

        self.processing_message_box = QMessageBox(
            QMessageBox.Warning,
            "Operation in Progress",
            "Message sending in progress, please wait.",
        )
        self.processing_message_box.setStandardButtons(QMessageBox.NoButton)
        self.processing_message_box.show()

        self.thread = QThread()
        self.worker = SendMessagesWorkerGroup(  # Renamed worker class
            None, numbers, messages, media_files, self.random_checkbox.isChecked()
        )

        self.worker.moveToThread(self.thread)

        self.thread.started.connect(self.worker.run)
        self.worker.finished.connect(self.on_send_finished)
        self.worker.finished.connect(self.close_processing_message_box)
        self.worker.finished.connect(self.thread.quit)
        self.worker.error.connect(self.on_error)
        self.worker.error.connect(self.close_processing_message_box)
        self.worker.error.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)

        self.thread.start()