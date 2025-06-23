from typing import List

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QVBoxLayout,
)

from frames.base_bulk_message_frame import BaseBulkMessageFrame
from widgets.hover_button import HoverButton
from widgets.multi_select_list_widget import MultiSelectListWidget


class FastBulkMessageFrame(BaseBulkMessageFrame):
    """Hızlı toplu mesaj gönderme işlemleri için özel frame sınıfı."""

    def __init__(self, parent: QMainWindow) -> None:
        """
        FastBulkMessageFrame sınıfının yapıcı metodu.

        :param parent: Üst pencere nesnesi
        """
        super().__init__(parent)
        self.setObjectName("fastBulkMessageFrame")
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

    def create_left_layout(self) -> QVBoxLayout:
        layout = QVBoxLayout()
        top_layout = QHBoxLayout()

        layout.setSpacing(10)
        layout.setAlignment(Qt.AlignTop)

        number_label = QLabel("Numaralar")
        number_label.setObjectName("grupFrameName")
        number_label.setWordWrap(True)
        number_label.setAlignment(Qt.AlignLeft)

        self.number_count_label = QLabel("0 Adet Numara")
        self.number_count_label.setAlignment(Qt.AlignRight | Qt.AlignCenter)

        top_layout.addWidget(number_label)
        top_layout.addWidget(self.number_count_label)

        self.number_list = self.create_group_list()
        self.number_list.setFixedWidth(200)

        self.number_input = QLineEdit()
        self.number_input.setPlaceholderText("Bir numara giriniz...")
        self.number_input.setFixedWidth(200)
        self.number_input.returnPressed.connect(self.add_number)

        add_number_button = HoverButton("Numarayı Ekle")
        add_number_button.setFixedWidth(200)
        add_number_button.clicked.connect(self.add_number)

        remove_number_button = HoverButton("Seçili Numarayı Sil")
        remove_number_button.setFixedWidth(200)
        remove_number_button.clicked.connect(
            lambda: self.remove_selected_items(self.number_list)
        )

        load_file_button = HoverButton("Dosyadan numaraları ekle")
        load_file_button.setFixedWidth(200)
        load_file_button.clicked.connect(self.load_numbers_from_file)

        layout.addLayout(top_layout)
        layout.addWidget(self.number_list)
        layout.addWidget(self.number_input)
        layout.addWidget(add_number_button)
        layout.addWidget(remove_number_button)
        layout.addWidget(load_file_button)
        return layout

    def remove_selected_items(self, list_widget: MultiSelectListWidget) -> None:
        selected_items = list_widget.selectedItems()
        if not any(selected_items):
            return

        reply = QMessageBox.question(
            self,
            "Emin misiniz?",
            (
                "Seçili numaraları silmek istediğinize emin misiniz?"
                if len(selected_items) > 1
                else "Seçili Numarayı Silmek istediğinize emin misiniz?"
            ),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply == QMessageBox.Yes:
            for item in selected_items:
                list_widget.takeItem(list_widget.row(item))

    def get_frame_title(self) -> str:
        return "Hızlı Toplu Mesaj Gönder"

    def get_group_items(self) -> List[str]:
        return []

    def add_number(self) -> None:
        """Yeni numara ekler."""
        number = self.number_input.text()

        if number not in [
            self.number_list.item(i).text() for i in range(self.number_list.count())
        ]:
            self.number_list.addItem(number)
            self.number_input.clear()
        else:
            self.number_input.clear()

    def update_guide_count(self) -> None:
        """Numara sayısını günceller."""
        self.number_count_label.setText(f"{self.number_list.count()} Adet Numara")

    def get_numbers(self) -> List[str]:
        """Numaraları alır."""
        return [
            self.number_list.item(i).text() for i in range(self.number_list.count())
        ]

    def load_numbers_from_file(self) -> None:
        """Dosyadan numaraları yükler."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Numara Dosyasını Seç",
            "",
            "Text Files (*.txt *.csv *.xlsx);;All Files (*)",
        )

        if not file_path:
            return

        try:
            if file_path.endswith(".txt"):
                with open(file_path, "r") as file:
                    valid_numbers = [line.strip() for line in file if line.strip()]
                failed_numbers = []
            elif file_path.endswith(".csv"):
                import csv

                with open(file_path, newline="") as csvfile:
                    reader = csv.reader(csvfile)
                    valid_numbers = [
                        row[0].strip() for row in reader if row and row[0].strip()
                    ]
                failed_numbers = []
            elif file_path.endswith(".xlsx"):
                import pandas as pd

                df = pd.read_excel(file_path, header=None)
                valid_numbers = [
                    str(num).strip() for num in df.iloc[:, 0].dropna()
                ]
                failed_numbers = []
            else:
                valid_numbers = []
                failed_numbers = []

            added_numbers = 0
            for valid_number in valid_numbers:
                if valid_number not in [
                    self.number_list.item(i).text()
                    for i in range(self.number_list.count())
                ]:
                    self.number_list.addItem(valid_number)
                    added_numbers += 1

            if failed_numbers:
                QMessageBox.information(
                    self,
                    "Sonuç",
                    f"{added_numbers} numara eklendi, {len(failed_numbers)} numara eklenemedi.",
                )
            else:
                QMessageBox.information(
                    self,
                    "Sonuç",
                    f"Tüm numaralar başarıyla eklendi. Toplam {added_numbers} numara eklendi.",
                )

        except Exception as e:
            QMessageBox.critical(self, "Dosya Hatası", str(e))

    def sendMessages(self) -> None:
        """Mesajları gönderme işlemini başlatır."""
        if self.is_sending:
            return

        messages = self.get_messages()
        numbers = self.get_numbers()
        media_files = self.media_paths

        if not any(messages):
            QMessageBox.warning(
                self, "Mesaj Girilmedi", "Lütfen en az bir mesaj giriniz."
            )
            return

        if not any(numbers):
            QMessageBox.warning(
                self, "Numara Girilmedi", "Lütfen en az bir numara giriniz."
            )
            return

        self.start_sending_process(numbers, messages, media_files)
