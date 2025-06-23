from typing import List

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMainWindow, QVBoxLayout

from frames.base_bulk_message_frame import BaseBulkMessageFrame


class BulkMessageFrame(BaseBulkMessageFrame):
    """Rehbere toplu mesaj gönderme işlemleri için özel frame sınıfı."""

    def __init__(self, parent: QMainWindow) -> None:
        """
        BulkMessageFrame sınıfının yapıcı metodu.

        :param parent: Üst pencere nesnesi
        """
        super().__init__(parent)
        self.setObjectName("bulkMessageFrame")
        self.initUI()

    def initUI(self) -> None:
        """Kullanıcı arayüzünü oluşturur."""
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setAlignment(Qt.AlignTop)
        self.main_layout.setSpacing(10)
        self.main_layout.setContentsMargins(10, 20, 10, 20)

        self.top_layout = self.create_top_layout()
        self.container_layout = self.create_container_layout()

        self.main_layout.addLayout(self.top_layout)
        self.main_layout.addLayout(self.container_layout)

    def get_frame_title(self) -> str:
        return "Rehbere Toplu Mesaj Gönder"

    def get_list_title(self) -> str:
        return "Rehber"

    def get_group_items(self) -> List[str]:
        return ["Rehber 1", "Rehber 2"]
