from typing import TYPE_CHECKING, Callable, List

if TYPE_CHECKING:
    from MainUI import MainUI

from PySide6.QtCore import Qt, QThread
from PySide6.QtGui import QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QCheckBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QSizePolicy,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from frames.send_messages_worker import SendMessagesWorker
from widgets.custom_text_edit import CustomTextEdit
from widgets.hover_button import HoverButton
from widgets.multi_select_list_widget import MultiSelectListWidget
from widgets.photo_gallery import PhotoGallery


class BaseBulkMessageFrame(QFrame):
    """Toplu mesaj gönderme işlemleri için temel sınıf."""

    def __init__(self, parent: QMainWindow) -> None:
        """
        BaseBulkMessageFrame sınıfının yapıcı metodu.

        :param parent: Üst pencere nesnesi
        """
        super().__init__(parent)
        self.parent: MainUI
        self.parent = parent
        self.setObjectName("baseBulkMessageFrame")
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        self.media_paths: List[str] = []
        self.is_sending = False

    # UI oluşturma metodları
    def create_top_layout(self) -> QVBoxLayout:
        """Üst kısım düzenini oluşturur."""
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignTop | Qt.AlignCenter)
        layout.setSpacing(10)
        layout.setContentsMargins(0, 0, 0, 10)

        frame_name = QLabel(self.get_frame_title())
        frame_name.setObjectName("grupFrameName")
        frame_name.setAlignment(Qt.AlignCenter)
        frame_name.setWordWrap(True)
        frame_name.setFixedSize(280, 28)

        layout.addWidget(frame_name)
        return layout

    def create_container_layout(self) -> QHBoxLayout:
        """Ana konteyner düzenini oluşturur."""
        layout = QHBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setAlignment(Qt.AlignTop)

        layout.addLayout(self.create_left_layout())
        layout.addLayout(self.create_right_layout())
        return layout

    def create_left_layout(self) -> QVBoxLayout:
        """Sol kısım düzenini oluşturur."""
        layout = QVBoxLayout()
        top_layout = QHBoxLayout()

        layout.setSpacing(10)
        layout.setAlignment(Qt.AlignTop)

        guide_label = QLabel(self.get_list_title())
        guide_label.setObjectName("grupFrameName")
        guide_label.setWordWrap(True)
        guide_label.setFixedSize(90, 36)
        guide_label.setAlignment(Qt.AlignLeft)

        self.guide_count_label = QLabel("X Adet Grup")
        self.guide_count_label.setAlignment(Qt.AlignRight | Qt.AlignCenter)

        top_layout.addWidget(guide_label)
        top_layout.addWidget(self.guide_count_label)

        self.guide_list = self.create_group_list()

        layout.addLayout(top_layout)
        layout.addWidget(self.guide_list)
        return layout

    def create_right_layout(self) -> QVBoxLayout:
        """Sağ kısım düzenini oluşturur."""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setAlignment(Qt.AlignTop)

        self.tabs = self.createTabs()

        layout.addWidget(self.tabs, stretch=4)
        layout.addLayout(self.createControls(), stretch=1)

        return layout

    def createTabs(self) -> QTabWidget:
        """Mesaj sekmelerini oluşturur."""
        tabs = QTabWidget()
        tabs.setMinimumHeight(300)

        for i in range(6):
            tab = QWidget()
            tab_layout = QVBoxLayout()
            tab.setLayout(tab_layout)

            message_input = CustomTextEdit(self)
            message_input.setPlaceholderText(f"{i+1}. Mesaj için içerik giriniz...")
            tab_layout.addWidget(message_input)

            tabs.addTab(tab, f"Mesaj {i+1}")
        return tabs

    def createControls(self) -> QVBoxLayout:
        """Kontrol düğmelerini ve medya galerisini oluşturur."""
        vertical_layout = QVBoxLayout()
        horizontal_layout = QHBoxLayout()
        mini_vertical_layout = QVBoxLayout()

        media_label = QLabel("Eklenen Medyalar: ")
        media_label.setContentsMargins(0, 30, 0, 0)

        media_button = self.create_button("Medya Ekle", self.addMedia)

        self.media_gallery = PhotoGallery(self)
        self.media_gallery.setFixedHeight(120)
        self.media_gallery.setFixedWidth(400)

        self.random_checkbox = QCheckBox(
            "Mesajların sonuna rastgele sayı ekle (örn: 3452AE)"
        )

        send_button = self.create_button("Mesaj Gönderimini Başlat", self.sendMessages)
        send_button.setContentsMargins(10, 10, 10, 10)

        mini_vertical_layout.addWidget(media_label, alignment=Qt.AlignTop)
        mini_vertical_layout.addWidget(
            media_button, alignment=(Qt.AlignTop | Qt.AlignCenter)
        )

        horizontal_layout.addLayout(mini_vertical_layout)
        horizontal_layout.addWidget(
            self.media_gallery, alignment=Qt.AlignLeft, stretch=1
        )

        vertical_layout.addLayout(horizontal_layout)
        vertical_layout.addWidget(self.random_checkbox, alignment=Qt.AlignBottom)
        vertical_layout.addWidget(send_button, alignment=Qt.AlignBottom)
        return vertical_layout

    def create_group_list(self) -> MultiSelectListWidget:
        """Grup listesini oluşturur."""
        group_list = MultiSelectListWidget(self)
        group_list.setToolTip("Shift ya da Ctrl ile çoklu seçim yapabilirsiniz.")
        group_list.setFixedWidth(180)
        group_list.addItems(self.get_group_items())
        group_list.model().rowsInserted.connect(self.update_guide_count)
        group_list.model().rowsRemoved.connect(self.update_guide_count)
        return group_list

    def create_button(self, text: str, callback: Callable) -> HoverButton:
        """Özel düğme oluşturur."""
        button = HoverButton(text=text)
        button.clicked.connect(callback)
        return button

    # İş mantığı metodları
    def addMedia(self) -> None:
        """Medya dosyası ekler."""
        media_path, _ = QFileDialog.getOpenFileName(
            self, "Medya Ekle", "", "All Files (*)"
        )

        if not media_path:
            return

        self.media_paths.append(media_path)

        # Hardcoded supported formats
        SUPPORTED_MEDIA_FORMATS = ["png", "jpg", "jpeg", "bmp", "gif", "svg"]

        file_extension = media_path.split(".")[-1].lower()
        if file_extension in SUPPORTED_MEDIA_FORMATS:
            if file_extension == "svg":
                pixmap = self.render_svg(media_path)
            else:
                pixmap = QPixmap(media_path)

            if not pixmap.isNull():
                self.media_gallery.add_photo(pixmap)
        else:
            default_svg_path = "svg/file.svg"
            pixmap = self.render_svg(default_svg_path)
            self.media_gallery.add_photo(pixmap)

    def sendMessages(self) -> None:
        """Mesajları gönderme işlemini başlatır."""
        if self.is_sending:
            return

        messages = self.get_messages()
        selected_groups = self.get_selected_groups()
        media_files = self.media_paths

        if not any(messages):
            QMessageBox.warning(
                self, "Mesaj Girilmedi", "Lütfen en az bir mesaj giriniz."
            )
            return

        if not selected_groups:
            QMessageBox.warning(
                self, "Rehber Seçilmedi", "Lütfen en az bir rehber seçiniz."
            )
            return

        numbers = self.get_numbers_for_groups(selected_groups)

        if not any(numbers):
            QMessageBox.warning(
                self,
                "Seçilen rehberlerde numara bulunamadı",
                "Lütfen rehberleri kontrol ediniz.",
            )
            return

        self.start_sending_process(numbers, messages, media_files)

    def start_sending_process(
        self, numbers: List[str], messages: List[str], media_files: List[str]
    ) -> None:
        """Mesaj gönderme işlemini başlatır ve ilerleme mesajını gösterir."""
        self.is_sending = True
        self.parent.setEnabled(False)

        self.processing_message_box = QMessageBox(
            QMessageBox.Warning,
            "İşlem Devam Ediyor",
            "Mesaj gönderimi devam ediyor, lütfen bekleyin.",
        )
        self.processing_message_box.setStandardButtons(QMessageBox.NoButton)
        self.processing_message_box.show()

        self.thread = QThread()
        self.worker = SendMessagesWorker(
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

    def on_send_finished(self, prefix: str, result: str) -> None:
        """Mesaj gönderme işlemi tamamlandığında çağrılır."""
        self.is_sending = False
        self.parent.setEnabled(True)
        self.processing_message_box.close()
        QMessageBox.information(self, prefix, result)

    def on_error(self, prefix: str, result: str) -> None:
        """Mesaj gönderme işlemi sırasında hata oluştuğunda çağrılır."""
        self.is_sending = False
        self.parent.setEnabled(True)
        self.processing_message_box.close()
        QMessageBox.warning(self, prefix, result)

    def close_processing_message_box(self) -> None:
        """İşlem mesaj kutusunu kapatır."""
        if self.processing_message_box:
            self.processing_message_box.close()
            self.processing_message_box = None

    def update_guide_count(self) -> None:
        """Rehber sayısını günceller."""
        self.guide_count_label.setText(f"{self.guide_list.count()} Adet Grup")

    # Yardımcı metodlar
    def render_svg(self, path: str) -> QPixmap:
        """SVG dosyasını QPixmap'e dönüştürür."""
        svg_renderer = QSvgRenderer(path)
        size = svg_renderer.defaultSize()
        pixmap = QPixmap(size)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        svg_renderer.render(painter)
        painter.end()
        return pixmap

    def get_messages(self) -> List[str]:
        """Girilen mesajları alır."""
        return [
            self.tabs.widget(i).layout().itemAt(0).widget().toPlainText()
            for i in range(self.tabs.count())
            if self.tabs.widget(i).layout().itemAt(0).widget().toPlainText()
        ]

    def get_selected_groups(self) -> List[str]:
        """Seçili grupları alır."""
        return [
            self.guide_list.item(i).text()
            for i in range(self.guide_list.count())
            if self.guide_list.item(i).isSelected()
        ]

    def get_numbers_for_groups(self, groups: List[str]) -> List[str]:
        """Seçili gruplar için numaraları alır."""
        # Dummy numara listesi döndür
        numbers = []
        for group in groups:
            numbers.extend(["+905551111111", "+905552222222"])
        return numbers

    # Alt sınıflar tarafından uygulanacak metodlar
    def get_frame_title(self) -> str:
        """Frame başlığını döndürür."""
        raise NotImplementedError("Bu metod alt sınıfta uygulanmalıdır.")

    def get_list_title(self) -> str:
        """Liste başlığını döndürür."""
        raise NotImplementedError("Bu metod alt sınıfta uygulanmalıdır.")

    def get_group_items(self) -> List[str]:
        """Grup listesi öğelerini döndürür."""
        raise NotImplementedError("Bu metod alt sınıfta uygulanmalıdır.")
