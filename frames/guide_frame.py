from typing import List, Sequence, Tuple

from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidgetItem,
    QMainWindow,
    QMenu,
    QMessageBox,
    QVBoxLayout,
    QWidget,
)

from widgets.hover_button import HoverButton
from widgets.multi_select_list_widget import MultiSelectListWidget


class EditGroupDialog(QDialog):
    def __init__(
        self, group_name: str, numbers: Sequence[str], parent: QMainWindow
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Grubu Düzenle")
        self.group_name = group_name
        self.numbers = list(set(numbers))  # Benzersiz numaraları al
        self.initUI()

    def initUI(self) -> None:
        layout = QVBoxLayout(self)

        self.group_name_input = QLineEdit(self.group_name)

        self.number_list = MultiSelectListWidget(self)
        self.number_list.addItems(self.numbers)
        self.number_list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.number_list.customContextMenuRequested.connect(self.show_context_menu)

        self.number_input = QLineEdit()
        self.number_input.setPlaceholderText("Bir numara giriniz...")

        add_number_button = HoverButton("Numarayı Ekle")
        add_number_button.clicked.connect(self.add_number)

        remove_number_button = HoverButton("Seçili Numarayı Sil")
        remove_number_button.clicked.connect(
            lambda: self.remove_selected_items(self.number_list)
        )

        load_file_button = HoverButton("Dosyadan Numaraları Ekle")
        load_file_button.clicked.connect(self.load_numbers_from_file)

        save_button = HoverButton("Kaydet")
        save_button.clicked.connect(self.save_group)

        layout.addWidget(QLabel("Grup İsmi:"))
        layout.addWidget(self.group_name_input)
        layout.addWidget(QLabel("Numaralar:"))
        layout.addWidget(self.number_list)
        layout.addWidget(self.number_input)
        layout.addWidget(add_number_button)
        layout.addWidget(remove_number_button)
        layout.addWidget(load_file_button)
        layout.addWidget(save_button)

        self.setLayout(layout)

    def show_context_menu(self, pos: QPoint) -> None:
        context_menu = QMenu(self)
        selected_items = self.number_list.selectedItems()
        if not selected_items:
            return

        delete_action = context_menu.addAction("Seçili Numaraları Sil")
        action = context_menu.exec_(self.number_list.mapToGlobal(pos))
        if action == delete_action:
            self.remove_selected_items(self.number_list)

    def add_number(self) -> str:
        number = self.number_input.text()

        if number not in [
            self.number_list.item(i).text() for i in range(self.number_list.count())
        ]:
            self.number_list.addItem(number)
            self.number_input.clear()
        else:
            self.number_input.clear()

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

    def save_group(self) -> None:
        new_group_name, new_numbers = self.get_data()
        # Dummy işlemler
        self.accept()

    def get_data(self) -> Tuple[str, List[str]]:
        group_name = self.group_name_input.text().strip()
        numbers = [
            self.number_list.item(i).text() for i in range(self.number_list.count())
        ]
        unique_numbers = list(set(numbers))  # Benzersiz numaraları al
        return group_name, unique_numbers

    def closeEvent(
        self, event: QCloseEvent
    ) -> None:  # TODO: Bu kod sezgisel değil, kontrol edilecek!
        """
        Override closeEvent to prompt user to save changes before closing.

        Parameters:
        - event (QCloseEvent): The close event object.
        """

        """
        current_group_name, current_numbers = self.get_data()
        if current_group_name != self.group_name or sorted(current_numbers) != sorted(
            self.numbers
        ):
            reply = QMessageBox.question(
                self,
                "Kaydet",
                "Değişiklikleri kaydetmek istiyor musunuz?",
                QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel,
                QMessageBox.Cancel,
            )

            if reply == QMessageBox.Yes:
                self.save_group()
                event.accept()
            elif reply == QMessageBox.No:
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()
        """

        reply = QMessageBox.question(
            self,
            "Kaydet",
            "Değişiklikleri kaydetmek istiyor musunuz?",
            QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel,
            QMessageBox.Cancel,
        )
        if reply == QMessageBox.Yes:
            self.save_group()
            event.accept()
        elif reply == QMessageBox.No:
            event.accept()
        elif reply == QMessageBox.Cancel:
            event.ignore()

    def load_numbers_from_file(self) -> None:
        file_dialog = QFileDialog()
        file_path, _ = file_dialog.getOpenFileName(
            self,
            "Numara Dosyasını Seç",
            "",
            "Text Files (*.txt *.csv *.xlsx);;All Files (*)",
        )

        if not file_path:
            return

        try:
            # Remove BaseFunctions usage, just read lines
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
                valid_numbers = [str(num).strip() for num in df.iloc[:, 0].dropna()]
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
                # Remove BaseFunctions.save_failed_numbers usage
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


class GuideFrame(QWidget):
    def __init__(self, parent: QMainWindow):
        super().__init__(parent)
        self.setObjectName("GuideFrame")
        self.initUI()

    def initUI(self) -> None:
        layout = QHBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(10, 20, 10, 20)

        self.group_edit_list = self.create_group_list()
        self.group_edit_layout = self.create_group_edit_layout()

        layout.addWidget(self.group_edit_list)
        layout.addLayout(self.group_edit_layout)

    def create_group_list(self) -> MultiSelectListWidget:
        group_edit_list = MultiSelectListWidget(self)
        group_edit_list.setToolTip("Shift ya da Ctrl ile çoklu seçim yapabilirsiniz.")
        group_edit_list.setFixedWidth(180)
        group_edit_list.addItems(["Rehber 1", "Rehber 2"])
        group_edit_list.setContextMenuPolicy(Qt.CustomContextMenu)
        group_edit_list.customContextMenuRequested.connect(self.show_group_context_menu)
        return group_edit_list

    def create_group_edit_layout(self) -> None:
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setAlignment(Qt.AlignTop)

        self.frame_name = QLabel("Rehber Oluştur")
        self.frame_name.setObjectName("grupFrameName")
        self.frame_name.setWordWrap(True)
        self.frame_name.setFixedSize(155, 28)

        self.group_name_input = QLineEdit()
        self.group_name_input.setPlaceholderText("Buraya bir grup ismi giriniz...")
        self.group_name_input.returnPressed.connect(self.create_group)

        self.number_list = MultiSelectListWidget(self)
        self.number_list.setToolTip("Shift ya da Ctrl ile çoklu seçim yapabilirsiniz.")
        self.number_list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.number_list.customContextMenuRequested.connect(self.show_context_menu)

        self.number_input = QLineEdit()
        self.number_input.setPlaceholderText("Bir numara giriniz...")
        self.number_input.returnPressed.connect(self.add_number)

        add_number_button = HoverButton("Numarayı Ekle")
        add_number_button.clicked.connect(self.add_number)

        remove_number_button = HoverButton("Seçili Numarayı Sil")
        remove_number_button.clicked.connect(
            lambda: self.remove_selected_items(self.number_list)
        )

        load_file_button = HoverButton("Dosyadan numaraları ekle")
        load_file_button.clicked.connect(self.load_numbers_from_file)

        create_group_button = HoverButton("Grup oluştur")
        create_group_button.clicked.connect(self.create_group)

        layout.addWidget(self.frame_name)
        layout.addWidget(self.group_name_input)
        layout.addWidget(self.number_list)
        layout.addWidget(self.number_input)
        layout.addWidget(add_number_button)
        layout.addWidget(remove_number_button)
        layout.addWidget(load_file_button)
        layout.addWidget(create_group_button)

        return layout

    def create_group(self) -> None:
        group_name = self.group_name_input.text().strip()
        if not group_name:
            QMessageBox.warning(
                self, "Grup İsmi Girilmedi!", "Lütfen bir grup ismi giriniz."
            )
            return

        numbers = [
            self.number_list.item(i).text() for i in range(self.number_list.count())
        ]
        if not numbers:
            QMessageBox.warning(
                self,
                "Numara Yok!",
                "Lütfen gruba eklemek için en az bir numara giriniz.",
            )
            return

        # Dummy işlemler
        self.group_edit_list.addItem(group_name)
        self.group_name_input.clear()
        self.number_list.clear()

    def show_group_context_menu(self, pos: QPoint) -> None:
        context_menu = QMenu(self)
        selected_items = self.group_edit_list.selectedItems()
        if not selected_items:
            return

        edit_action = context_menu.addAction("Grubu Düzenle")

        delete_action = context_menu.addAction(
            "Seçili Grupları Sil" if len(selected_items) > 1 else "Seçili Grubu Sil"
        )

        action = context_menu.exec_(self.group_edit_list.mapToGlobal(pos))
        if action == edit_action:
            selected_item = self.group_edit_list.itemAt(pos)
            if selected_item:
                self.edit_group(selected_item)
        elif action == delete_action:
            self.remove_selected_items(self.group_edit_list)

    def edit_group(self, item: QListWidgetItem) -> None:
        group_name = item.text()
        numbers = self.get_group_numbers(group_name)  # Retrieve associated numbers
        dialog = EditGroupDialog(group_name, numbers, self)
        if dialog.exec_():
            new_group_name, new_numbers = dialog.get_data()
            item.setText(new_group_name)
            self.update_group_numbers(group_name, new_group_name, new_numbers)

    def remove_selected_items(self, list_widget: MultiSelectListWidget) -> None:
        selected_items = list_widget.selectedItems()
        if not selected_items:
            return

        reply = QMessageBox.question(
            self,
            "Emin misiniz?",
            (
                "Seçili grupları silmek istediğinize emin misiniz?"
                if len(selected_items) > 1
                else "Seçili grubu silmek istediğinize emin misiniz?"
            ),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply == QMessageBox.Yes:
            for item in selected_items:
                list_widget.takeItem(list_widget.row(item))

    def get_group_numbers(self, group_name: str) -> List[str]:
        return ["+905551111111", "+905552222222"]

    def update_group_numbers(
        self, old_group_name: str, new_group_name: str, new_numbers: List[str]
    ) -> None:
        pass

    def show_context_menu(self, pos: QPoint) -> None:
        context_menu = QMenu(self)
        selected_items = self.number_list.selectedItems()
        if not selected_items:
            return

        delete_action = context_menu.addAction("Seçili Numaraları Sil")
        action = context_menu.exec_(self.number_list.mapToGlobal(pos))
        if action == delete_action:
            self.remove_selected_items(self.number_list)

    def add_number(self) -> str:
        number = self.number_input.text()

        if number not in [
            self.number_list.item(i).text() for i in range(self.number_list.count())
        ]:
            self.number_list.addItem(number)
            self.number_input.clear()
        else:
            self.number_input.clear()

    def load_numbers_from_file(self) -> None:
        file_dialog = QFileDialog()
        file_path, _ = file_dialog.getOpenFileName(
            self,
            "Numara Dosyasını Seç",
            "",
            "Text Files (*.txt *.csv *.xlsx);;All Files (*)",
        )

        if not file_path:
            return

        try:
            # Remove BaseFunctions usage, just read lines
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
                valid_numbers = [str(num).strip() for num in df.iloc[:, 0].dropna()]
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
                # Remove BaseFunctions.save_failed_numbers usage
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
