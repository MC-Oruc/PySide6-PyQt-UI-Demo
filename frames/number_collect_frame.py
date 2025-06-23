from typing import TYPE_CHECKING, List

if TYPE_CHECKING:
    from MainUI import MainUI

from PySide6.QtCore import QObject, QPoint, Qt, QThread, Signal
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMenu,
    QMessageBox,
    QVBoxLayout,
    QWidget,
)

from widgets.hover_button import HoverButton
from widgets.multi_select_list_widget import MultiSelectListWidget


class RefreshGuideWorker(QObject):
    finished = Signal(str, list)
    error = Signal(str, str)

    def __init__(self):
        super().__init__()

    def run(self):
        try:
            groups = ["Grup 1", "Grup 2"]
            self.finished.emit("Başarılı", groups)
        except Exception as e:
            self.error.emit("Hata", str(e))


class CollectNumbersWorker(QObject):
    finished = Signal(str, list)
    error = Signal(str, str)

    def __init__(self, db, selected_groups: List[str]):
        super().__init__()
        self.selected_groups = selected_groups

    def run(self):
        try:
            for group in self.selected_groups:
                self.finished.emit("Başarılı", ["+905551111111", "+905552222222"])
        except Exception as e:
            self.error.emit("Numaralar toplamadı!", str(e)[:150])


class NumberCollectFrame(QWidget):
    def __init__(self, parent: QMainWindow) -> None:
        super().__init__(parent)
        self.parent: MainUI
        self.parent = parent

        self.is_sending = False  # Driver interaction status
        self.initUI()

    def initUI(self) -> None:
        main_layout = QVBoxLayout(self)
        top_layout = self.create_top_layout()
        container_layout = self.create_container_layout()

        main_layout.addLayout(top_layout)
        main_layout.addLayout(container_layout)

    def create_top_layout(self) -> QVBoxLayout:
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        layout.setSpacing(10)
        layout.setContentsMargins(0, 0, 0, 10)

        frame_name = QLabel("İletişim Gruplarından Kişi Topla")  # Updated from "Whatsapp Gruplarından..."
        frame_name.setObjectName("grupFrameName")
        frame_name.setAlignment(Qt.AlignCenter)
        frame_name.setWordWrap(True)
        frame_name.setFixedSize(270, 28)

        layout.addWidget(frame_name)
        return layout

    def create_container_layout(self) -> QHBoxLayout:
        container_layout = QHBoxLayout()
        left_layout = self.create_left_layout()
        right_layout = self.create_right_layout()

        container_layout.addLayout(left_layout)
        container_layout.addLayout(right_layout)

        return container_layout

    def create_left_layout(self) -> QVBoxLayout:
        left_layout = QVBoxLayout()
        left_top_layout = QHBoxLayout()

        self.frame_name = QLabel("İletişim Grupları")
        self.frame_name.setObjectName("grupFrameName")
        self.frame_name.setWordWrap(True)
        self.frame_name.setFixedSize(145, 28)

        self.guide_list = self.create_group_list()
        self.guide_list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.guide_list.customContextMenuRequested.connect(
            self.show_groups_context_menu
        )

        self.refresh_button = HoverButton(
            text="Yenile",
            normal_color=(210, 210, 210),
            hover_color=(180, 180, 180),
            pressed_color=(140, 140, 140),
            text_color=(50, 50, 50),
            shadow_enabled=False,
        )
        self.refresh_button.clicked.connect(self.refresh_guide_list)

        left_top_layout.addWidget(self.frame_name)
        left_top_layout.addWidget(self.refresh_button)

        left_layout.addLayout(left_top_layout)
        left_layout.addWidget(self.guide_list)

        return left_layout

    def create_right_layout(self) -> QVBoxLayout:
        right_layout = QVBoxLayout()

        self.collected_numbers_list = MultiSelectListWidget(self)
        self.collected_numbers_list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.collected_numbers_list.customContextMenuRequested.connect(
            self.show_numbers_context_menu
        )

        self.save_to_excel_button = HoverButton(text="Numaraları Excel'e kaydet")
        self.save_to_excel_button.clicked.connect(lambda: self.save_numbers("excel"))

        self.save_to_csv_button = HoverButton(text="Numaraları CSV kaydet")
        self.save_to_csv_button.clicked.connect(lambda: self.save_numbers("csv"))

        self.save_to_txt_button = HoverButton(text="Numaraları TXT kaydet")
        self.save_to_txt_button.clicked.connect(lambda: self.save_numbers("txt"))

        right_layout.addLayout(self.create_top_right_layout())
        right_layout.addWidget(self.collected_numbers_list)
        right_layout.addWidget(self.save_to_excel_button)
        right_layout.addWidget(self.save_to_csv_button)
        right_layout.addWidget(self.save_to_txt_button)

        return right_layout

    def create_top_right_layout(self) -> QHBoxLayout:
        right_top_layout = QHBoxLayout()

        number_label = QLabel("Toplanan Numara Sayısı: ")
        number_label.setObjectName("grupFrameName")
        number_label.setWordWrap(True)
        number_label.setFixedSize(175, 28)
        self.number_count_label = QLabel("0 adet")

        self.start_button = HoverButton(text="BAŞLAT")
        self.start_button.setFixedWidth(280)
        self.start_button.clicked.connect(self.start_collecting_numbers)

        right_top_layout.addWidget(number_label)
        right_top_layout.addWidget(self.number_count_label)
        right_top_layout.addWidget(self.start_button)
        return right_top_layout

    def create_group_list(self) -> MultiSelectListWidget:
        group_edit_list = MultiSelectListWidget(self)
        group_edit_list.setSelectionMode(QAbstractItemView.SingleSelection)
        group_edit_list.setToolTip("Shift ya da Ctrl ile çoklu seçim yapabilirsiniz.")
        group_edit_list.setFixedWidth(280)
        group_edit_list.addItems(["İletişim Grubu 1", "İletişim Grubu 2", "İletişim Grubu 3"])  # Updated group names
        return group_edit_list

    def refresh_guide_list(self) -> None:
        """Start new thread to update group list."""
        if self.is_sending:  # If message sending is in progress, exit
            return

        self.is_sending = True  # Operation started
        self.parent.setEnabled(False)  # Disable entire UI

        # Show warning message
        self.processing_message_box = QMessageBox(
            QMessageBox.Warning,
            "Operation in Progress",
            "Communication group list is being updated, please wait.",
        )
        self.processing_message_box.setStandardButtons(QMessageBox.NoButton)
        self.processing_message_box.show()

        # QThread kullanarak iş parçacığı oluşturma
        self.thread = QThread()
        self.worker = RefreshGuideWorker()

        self.worker.moveToThread(self.thread)

        # Sinyalleri bağlama
        self.thread.started.connect(self.worker.run)

        self.worker.finished.connect(self.on_refresh_finished)
        self.worker.finished.connect(self.close_processing_message_box)
        self.worker.finished.connect(self.thread.quit)

        self.worker.error.connect(self.on_refresh_error)
        self.worker.error.connect(self.close_processing_message_box)
        self.worker.error.connect(self.thread.quit)

        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)

        self.thread.start()

    def on_refresh_finished(self, prefix: str, groups: List[str]) -> None:
        """Called when group list is successfully updated."""
        self.guide_list.clear()  # Clear current list
        self.guide_list.addItems(groups)  # Add new groups
        self.is_sending = False  # Operation finished
        self.parent.setEnabled(True)  # Re-enable entire UI
        self.processing_message_box.close()
        QMessageBox.information(self, prefix, "Communication group list updated successfully!")

    def on_refresh_error(self, prefix: str, message: str) -> None:
        """Called when error occurs during update."""
        self.is_sending = False  # Operation finished
        self.parent.setEnabled(True)  # Re-enable entire UI
        self.processing_message_box.close()
        QMessageBox.critical(self, prefix, message)

    def start_collecting_numbers(self) -> None:
        """Start new thread to collect numbers from selected groups."""
        if self.is_sending:  # If message sending is in progress, exit
            return

        selected_groups = [
            self.guide_list.item(i).text()
            for i in range(self.guide_list.count())
            if self.guide_list.item(i).isSelected()
        ]

        if not selected_groups:
            QMessageBox.warning(self, "Warning", "Please select at least one communication group.")
            return

        self.number_count_label.setText("0 items")  # Reset number count at start

        self.is_sending = True  # Driver interaction started
        self.parent.setEnabled(False)  # Disable entire UI

        # Show warning message
        self.processing_message_box = QMessageBox(
            QMessageBox.Warning,
            "Operation in Progress",
            "Contact collection in progress, please wait.",
        )
        self.processing_message_box.setStandardButtons(QMessageBox.NoButton)
        self.processing_message_box.show()

        # QThread kullanarak iş parçacığı oluşturma
        self.thread = QThread()
        self.worker = CollectNumbersWorker(None, selected_groups)

        self.worker.moveToThread(self.thread)

        # Sinyalleri bağlama
        self.thread.started.connect(self.worker.run)

        self.worker.finished.connect(self.on_collecting_finished)
        self.worker.finished.connect(self.close_processing_message_box)
        self.worker.finished.connect(self.thread.quit)

        self.worker.error.connect(self.on_collecting_error)
        self.worker.error.connect(self.close_processing_message_box)
        self.worker.error.connect(self.thread.quit)

        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)

        self.thread.start()

    def on_collecting_finished(self, prefix: str, collected_numbers: List[str]) -> None:
        """Called when collection operation is completed."""
        self.collected_numbers_list.clear()
        self.collected_numbers_list.addItems(collected_numbers)
        self.number_count_label.setText(
            f"{len(collected_numbers)} items"
        )  # Update collected number count
        self.is_sending = False  # Message sending finished
        self.parent.setEnabled(True)  # Re-enable entire UI
        self.processing_message_box.close()
        QMessageBox.information(self, prefix, "Contacts collected!")

    def on_collecting_error(self, prefix: str, message: str) -> None:
        """Called when error occurs."""
        self.is_sending = False  # Message sending finished
        self.parent.setEnabled(True)  # Re-enable entire UI
        self.processing_message_box.close()
        QMessageBox.critical(self, prefix, message)

    def close_processing_message_box(self) -> None:
        if self.processing_message_box:
            self.processing_message_box.close()
            self.processing_message_box = None

    # TODO: Fix This
    def show_groups_context_menu(self, pos: QPoint) -> None:
        # context_menu = QMenu(self)
        # action = context_menu.exec_(self.guide_list.mapToGlobal(pos))
        # Add logic to handle context menu actions
        pass

    def show_numbers_context_menu(self, pos: QPoint) -> None:
        context_menu = QMenu(self)
        delete_action = context_menu.addAction("Seçili Numaraları Sil")
        action = context_menu.exec_(self.collected_numbers_list.mapToGlobal(pos))
        if action == delete_action:
            self.remove_selected_items(self.collected_numbers_list)

    def remove_selected_items(self, list_widget: MultiSelectListWidget) -> None:
        selected_items = list_widget.selectedItems()
        if selected_items:
            len_items = len(selected_items)
            reply = QMessageBox.question(
                self,
                "Emin misiniz?",
                f"{len_items} adet seçili numarayı silmek istediğinizden emin misiniz?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if reply == QMessageBox.Yes:
                for item in selected_items:
                    list_widget.takeItem(list_widget.row(item))

    def save_numbers(self, file_type: str) -> None:
        file_dialog = QFileDialog()
        options = QFileDialog.Options()
        file_path, _ = file_dialog.getSaveFileName(
            self,
            "Dosya Kayıt",
            "",
            f"{file_type.upper()} Files (*.{file_type});;All Files (*)",
            options=options,
        )

        if not file_path:
            return

        try:
            numbers = [
                self.collected_numbers_list.item(i).text()
                for i in range(self.collected_numbers_list.count())
            ]
            if file_type == "txt":
                with open(file_path, "w") as file:
                    file.write("\n".join(numbers))
            elif file_type == "csv":
                import csv

                with open(file_path, "w", newline="") as file:
                    writer = csv.writer(file)
                    for number in numbers:
                        writer.writerow([number])
            elif file_type == "excel":
                import pandas as pd

                file_path, _ = file_path.rsplit(".", 1)
                file_path += ".xlsx"  # or '.xls' depending on your preference

                df = pd.DataFrame(numbers)
                df.to_excel(file_path, index=False, header=False)
            QMessageBox.information(
                self, "Başarılı", f"Numaralar {file_path} dosyasına kaydedildi."
            )
        except Exception as e:
            QMessageBox.critical(
                self,
                "Dosya Kaydetme Hatası",
                f"Dosya kaydedilirken bir hata oluştu: {e}",
            )
