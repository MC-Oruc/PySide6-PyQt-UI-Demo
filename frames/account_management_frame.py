import time
from subprocess import CREATE_NO_WINDOW
from typing import Optional

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QSizePolicy,
    QVBoxLayout,
)
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from widgets.hover_button import HoverButton
from widgets.multi_select_list_widget import MultiSelectListWidget


class ChromeDriverThread(QThread):
    success = Signal(None)
    error = Signal(str)

    def __init__(
        self, profile_path: str, driver_path: str = "C:/driver/chromedriver.exe"
    ) -> None:
        super().__init__()
        self.profile_path = profile_path
        self.driver_path = driver_path
        self.driver = None

    def run(self) -> None:
        time.sleep(1)
        try:
            chrome_service = Service(self.driver_path)
            chrome_service.creationflags = CREATE_NO_WINDOW
            options = webdriver.ChromeOptions()
            options.add_argument("user-data-dir=" + self.profile_path)
            options.add_argument(r"--silent")
            options.add_argument(r"--log-level=3")
            driver = webdriver.Chrome(
                executable_path=self.driver_path,
                options=options,
                service=chrome_service,
            )
            driver.get("https://web.whatsapp.com")  # Note: Keep this for actual functionality
            WebDriverWait(driver, 60).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "button._ai0b._ai08"))
            )
            driver.quit()
            self.success.emit()
        except Exception as e:
            driver.quit()
            self.error.emit(str(e))


class AccountManagementFrame(QFrame):
    def __init__(self, parent: QMainWindow) -> None:
        super().__init__(parent)

        # Dummy account list
        self.accounts = [
            ("Account 1", "+905551111111"),
            ("Account 2", "+905552222222"),
        ]
        self.active_account = None

        self.setObjectName("accountManagementFrame")
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        self.initUI()
        self.list_accounts()
        self.chrome_thread = None
        self.block_ui_message_box = None

    def initUI(self) -> None:
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setAlignment(Qt.AlignTop)
        self.main_layout.setSpacing(10)
        self.main_layout.setContentsMargins(20, 20, 20, 20)

        self.top_layout = self.create_top_layout()
        self.search_layout = self.create_search_layout()
        self.container_layout = self.create_container_layout()

        self.main_layout.addLayout(self.top_layout)
        self.main_layout.addLayout(self.search_layout)
        self.main_layout.addLayout(self.container_layout)

    def create_top_layout(self) -> QVBoxLayout:
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignTop | Qt.AlignCenter)
        layout.setSpacing(10)
        layout.setContentsMargins(0, 0, 0, 10)

        self.frame_name = QLabel("Hesap Yönetimi")
        self.frame_name.setObjectName("grupFrameName")
        self.frame_name.setAlignment(Qt.AlignCenter)
        self.frame_name.setWordWrap(True)
        self.frame_name.setFixedSize(200, 28)

        layout.addWidget(self.frame_name)
        return layout

    def create_search_layout(self) -> QVBoxLayout:
        layout = QHBoxLayout()
        layout.setAlignment(Qt.AlignTop)
        layout.setSpacing(10)
        layout.setContentsMargins(10, 0, 10, 0)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Hesap ara...")
        self.search_input.textChanged.connect(self.search_account)

        layout.addWidget(self.search_input)
        return layout

    def create_container_layout(self) -> QHBoxLayout:
        layout = QHBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setAlignment(Qt.AlignTop)

        self.account_list = MultiSelectListWidget(self)
        self.account_list.setFixedWidth(250)
        self.account_list.setFixedHeight(300)

        self.account_name_input = QLineEdit()
        self.account_name_input.setPlaceholderText("Hesap ismini giriniz...")

        self.number_input = QLineEdit()
        self.number_input.setPlaceholderText("Telefon numarasını giriniz...")

        self.active_account_label = QLabel("Aktif Hesap: Yok")
        self.set_active_account()

        self.input_buttons = self.create_button_layout()

        input_layout = QVBoxLayout()
        input_layout.setAlignment(Qt.AlignCenter)
        input_layout.addWidget(self.account_name_input)
        input_layout.addWidget(self.number_input)
        input_layout.addWidget(self.active_account_label)
        input_layout.addLayout(self.input_buttons)

        layout.addWidget(self.account_list)
        layout.addLayout(input_layout)
        return layout

    def create_button_layout(self) -> QHBoxLayout:
        layout = QHBoxLayout()
        layout.setAlignment(Qt.AlignBottom)
        layout.setSpacing(10)
        layout.setContentsMargins(0, 0, 0, 0)

        self.create_button = HoverButton(text="Oluştur")
        self.create_button.clicked.connect(self.create_account)

        self.delete_button = HoverButton(text="Sil")
        self.delete_button.clicked.connect(self.delete_account)

        self.activate_button = HoverButton(text="Aktifleştir")
        self.activate_button.clicked.connect(self.activate_account)

        layout.addWidget(self.create_button)
        layout.addWidget(self.delete_button)
        layout.addWidget(self.activate_button)
        return layout

    def list_accounts(self) -> None:
        self.account_list.clear()
        for acc in self.accounts:
            self.account_list.addItem(f"{acc[0]} - {acc[1]}")

    def check_active_account(self) -> Optional[str]:
        if self.active_account:
            return f"{self.active_account[0]} - {self.active_account[1]}"
        else:
            return None

    def set_active_account(self) -> None:
        item = self.check_active_account()
        if item:
            active_acc, _ = self.split_from_last_dash(item)
            self.active_account_label.setText(f"Aktif Hesap: {active_acc}")
        else:
            self.active_account_label.setText("Aktif Hesap: Yok")

    def activate_account(self) -> None:
        selected_items = self.account_list.selectedItems()
        if selected_items:
            selected_item = selected_items[0]
            account_info = self.split_from_last_dash(selected_item.text())
            self.active_account = (account_info[0], account_info[1])
            self.set_active_account()
        else:
            QMessageBox.warning(
                self, "Hesap Seçilmedi!", "Aktif hale getirmek için bir hesap seçiniz."
            )

    def delete_profile_folder(self, profil_name: str) -> None:
        pass

    def delete_account(self) -> None:
        selected_items = self.account_list.selectedItems()
        if selected_items:
            len_items = len(selected_items)
            reply = QMessageBox.question(
                self,
                "Hesap Silme",
                f"Seçili {len_items} hesabı silmek istediğinizden emin misiniz?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if reply == QMessageBox.Yes:
                for item in selected_items:
                    account_name, account_number = self.split_from_last_dash(
                        item.text()
                    )
                    self.accounts = [
                        acc for acc in self.accounts if acc[0] != account_name
                    ]
                    if self.active_account and self.active_account[0] == account_name:
                        self.active_account = None
                self.list_accounts()
                self.set_active_account()
                self.account_name_input.clear()
                self.number_input.clear()
                QMessageBox.information(self, "Başarılı", "Hesap(lar) silindi!")
        else:
            QMessageBox.warning(
                self, "Seçilmiş Hesap Yok", "Lütfen silmek için hesapları seçiniz."
            )

    def create_account(self) -> None:
        account_name = self.account_name_input.text().strip()
        number = self.add_number()

        if not number:
            return

        elif not account_name:
            QMessageBox.warning(
                self, "Hesap İsmi Girilmedi!", "Lütfen bir hesap ismi giriniz."
            )
            return

        for acc in self.accounts:
            if number == acc[1] or account_name == acc[0]:
                QMessageBox.warning(self, "Hesap Zaten Var!", "Bu hesap zaten mevcut.")
                return

        self.accounts.append((account_name, number))
        self.account_list.addItem(f"{account_name} - {number}")
        self.account_name_input.clear()
        self.number_input.clear()
        QMessageBox.information(self, "Başarılı", "Hesap oluşturuldu!")

    def on_qr_scan_success(self) -> None:
        pass

    def on_qr_scan_error(self, account_name: str, number: str) -> None:
        pass

    def search_account(self, text):
        """Filter accounts based on search text."""
        for index in range(self.account_list.count()):
            item = self.account_list.item(index)
            item.setHidden(text.lower() not in item.text().lower())

    def add_number(self) -> str:
        """Validate and return phone number."""
        number = self.number_input.text()
        valid_number = number  # Dummy validation
        if not valid_number:
            QMessageBox.warning(self, "Invalid Number!", "Please enter a number.")
            return
        return valid_number

    def split_from_last_dash(self, string: str) -> tuple:
        """Split string from last dash occurrence."""
        last_dash_index = string.rfind("-")
        if last_dash_index != -1:
            return string[: last_dash_index - 1], string[last_dash_index + 2 :]
        else:
            return string, ""

    def keyPressEvent(self, event: QKeyEvent) -> None:
        """Handle keyboard events."""
        if event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
            if self.account_name_input.hasFocus():
                self.number_input.setFocus(Qt.OtherFocusReason)
            elif self.number_input.hasFocus():
                self.create_account()
        if event.key() == Qt.Key_Delete:
            self.delete_account()
