from typing import TYPE_CHECKING, Callable

if TYPE_CHECKING:
    from MainUI import MainUI

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QSlider,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from widgets.hover_button import HoverButton


class SettingsFrame(QWidget):
    def __init__(self, parent: QMainWindow) -> None:
        """Initialize settings frame."""
        super().__init__(parent)
        self.parent: MainUI = parent
        self.setStyleSheet(parent.styleSheet())

        self.DEFAULT_DELAY = 2
        self.DEFAULT_CHAT_DELAY = 2
        self.DEFAULT_FILE_DELAY = 2
        self.DEFAULT_MSG_COUNT = 10
        self.DEFAULT_MSG_DELAY = 3

        # Hardcoded values instead of constants
        self.DELAY_RANGE = (1, 30)
        self.DELAY_SUFFIX = " seconds"
        self.BACKUP_FILE_FILTER = "All Files (*)"

        self.initUI()

    def initUI(self) -> None:
        """Initialize UI components."""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(100, 100, 100, 200)

        # Düzenleri oluştur
        top_layout = self.create_top_layout()
        mid_layout = self.create_container_layout()
        bottom_layout = self.create_bottom_layout()

        # Ana düzeni oluştur
        main_layout.addLayout(top_layout)
        main_layout.addLayout(mid_layout)
        main_layout.addLayout(bottom_layout)
        self.setLayout(main_layout)

    def populate_stylesheets(self) -> None:
        """Populate ComboBox with available stylesheets."""
        import os

        css_dir = "css"  # CSS directory
        stylesheets = [f for f in os.listdir(css_dir) if f.endswith(".qss")]
        self.style_combo_box.blockSignals(True)  # Temporarily disable signals
        self.style_combo_box.addItems(stylesheets)
        self.set_default_stylesheet()  # Set default stylesheet
        self.style_combo_box.blockSignals(False)  # Re-enable signals

    def change_stylesheet(self, style: str) -> None:
        """Change app style based on ComboBox selection."""
        path = "css/" + style
        self.parent.setStyleSheet(self.parent.load_stylesheet(path))
        self.style_combo_box.setCurrentText(style)  # ComboBox'ı güncelle

    def set_default_stylesheet(self, default_style: str = None) -> None:
        """Set default stylesheet and update ComboBox."""
        if default_style:
            self.change_stylesheet(default_style)
            self.style_combo_box.setCurrentText(default_style)
        else:
            default_style = "default.qss"
            self.change_stylesheet(default_style)
            self.style_combo_box.setCurrentText(default_style)

    def create_top_layout(self) -> QVBoxLayout:
        """Üst düzeni oluştur."""
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignTop | Qt.AlignCenter)
        layout.setSpacing(10)
        layout.setContentsMargins(0, 0, 0, 10)

        self.frame_name = self.create_frame_name_label()
        layout.addWidget(self.frame_name, alignment=Qt.AlignCenter)

        self.style_combo_box = self.create_style_combo_box()
        self.populate_stylesheets()
        self.default_style_button = self.create_default_style_button()
        layout.addLayout(self.create_style_layout())

        return layout

    def create_frame_name_label(self) -> QLabel:
        """Çerçeve adını oluşturan QLabel'i döndür."""
        label = QLabel("Gönderim Ayarları")
        label.setObjectName("grupFrameName")
        label.setAlignment(Qt.AlignCenter)
        label.setWordWrap(True)
        label.setFixedSize(135, 28)
        return label

    def create_style_combo_box (self) -> QComboBox:
        """Stil seçim kutusunu oluşturan QComboBox'i döndür."""
        combo_box = QComboBox()
        combo_box.currentIndexChanged.connect(
            lambda: self.change_stylesheet(combo_box.currentText())
        )
        return combo_box

    def create_default_style_button(self) -> HoverButton:
        """Varsayılan stil butonunu oluşturan HoverButton'i döndür."""
        return self.create_button(
            "Ana Temayı Seç", lambda: self.set_default_stylesheet()
        )

    def create_style_layout(self) -> QHBoxLayout:
        """Stil bileşenleri için yatay düzeni oluşturan QHBoxLayout'i döndür."""
        style_layout = QHBoxLayout()
        style_layout.addWidget(self.style_combo_box)  # ComboBox'ı ekle
        # style_layout.addWidget(self.default_style_button)  # Butonu ekle
        return style_layout

    def create_container_layout(self) -> QVBoxLayout:
        """Gecikme girişi bileşenlerini içeren düzeni oluştur."""
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(10, 10, 10, 50)
        layout.setAlignment(Qt.AlignTop)

        # Gecikme girişi bileşenleri
        delay_input_layout = self.create_delay_input_layout()
        delay_file_layout = self.create_delay_file_layout()
        delay_chat_layout = self.create_delay_chat_layout()
        cool_down_layout = self.create_cool_down_layout()

        layout.addLayout(delay_input_layout)
        layout.addLayout(delay_file_layout)
        layout.addLayout(delay_chat_layout)
        layout.addLayout(cool_down_layout)
        return layout

    #! ############ Message Delay ############
    def create_delay_input_layout(self) -> QHBoxLayout:
        """Create content layout for message sending delay."""
        layout = QHBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(10, 10, 10, 0)
        layout.setAlignment(Qt.AlignTop)

        # Gecikme girişi bileşenleri
        self.delay_input_spinbox = self.create_delay_input_spinbox()
        self.delay_input_slider = self.create_delay_input_slider()

        layout.addWidget(QLabel("Mesaj Gönderme Gecikmesi: "))
        layout.addWidget(self.delay_input_spinbox)
        layout.addWidget(self.delay_input_slider)
        return layout

    def create_delay_input_spinbox(self) -> QDoubleSpinBox:
        """Mesaj gecikme girişi için spinbox oluştur ve yapılandır."""
        spinbox = QDoubleSpinBox()
        spinbox.setRange(*self.DELAY_RANGE)
        spinbox.setSuffix(self.DELAY_SUFFIX)
        spinbox.setValue(self.DEFAULT_DELAY)
        spinbox.setSingleStep(0.1)
        spinbox.valueChanged.connect(self.sync_delay_input_slider_with_spinbox)
        return spinbox

    def create_delay_input_slider(self) -> QSlider:
        """Mesaj gecikme girişi için kaydırıcı oluştur ve yapılandır."""
        slider = QSlider(Qt.Horizontal)
        slider.setRange(0, int(self.DELAY_RANGE[1] * 10))
        slider.setValue(int(self.DEFAULT_DELAY * 10))
        slider.setTickInterval(1)
        slider.setTickPosition(QSlider.TicksBelow)
        slider.valueChanged.connect(self.sync_delay_input_spinbox_with_slider)
        return slider

    def sync_delay_input_slider_with_spinbox(self, value):
        """Update slider when spinbox value changes."""
        self.delay_input_slider.setValue(int(value * 10))

    def sync_delay_input_spinbox_with_slider(self, value):
        """Update spinbox when slider value changes."""
        self.delay_input_spinbox.setValue(value / 10)
    #! ############ Message Delay ############

    #! ############ File Delay ############
    def create_delay_file_layout(self) -> QHBoxLayout:
        """Dosya gönderme gecikmesi için içerik düzeni oluştur"""
        layout = QHBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(10, 10, 10, 0)
        layout.setAlignment(Qt.AlignTop)

        # Gecikme girişi bileşenleri
        self.delay_file_spinbox = self.create_delay_file_spinbox()
        self.delay_file_slider = self.create_delay_file_slider()

        layout.addWidget(QLabel("Dosya Gönderme Gecikmesi: "))
        layout.addWidget(self.delay_file_spinbox)
        layout.addWidget(self.delay_file_slider)
        return layout

    def create_delay_file_spinbox(self) -> QDoubleSpinBox:
        """Dosya gönderme gecikme girişi için spinbox oluştur ve yapılandır."""
        spinbox = QDoubleSpinBox()
        spinbox.setRange(*self.DELAY_RANGE)
        spinbox.setSuffix(self.DELAY_SUFFIX)
        spinbox.setValue(self.DEFAULT_FILE_DELAY)
        spinbox.setSingleStep(0.1)
        spinbox.valueChanged.connect(self.sync_delay_file_slider_with_spinbox)
        return spinbox

    def create_delay_file_slider(self) -> QSlider:
        """Dosya gönderme girişi için kaydırıcı oluştur ve yapılandır."""
        slider = QSlider(Qt.Horizontal)
        slider.setRange(0, int(self.DELAY_RANGE[1] * 10))
        slider.setValue(int(self.DEFAULT_FILE_DELAY * 10))
        slider.setTickInterval(1)
        slider.setTickPosition(QSlider.TicksBelow)
        slider.valueChanged.connect(self.sync_delay_file_spinbox_with_slider)
        return slider

    def sync_delay_file_slider_with_spinbox(self, value):
        """Update slider when spinbox value changes."""
        self.delay_file_slider.setValue(int(value * 10))

    def sync_delay_file_spinbox_with_slider(self, value):
        """Update spinbox when slider value changes."""
        self.delay_file_spinbox.setValue(value / 10)
    #! ############ File Delay ############

    #! ############ Chat Delay ############
    def create_delay_chat_layout(self) -> QHBoxLayout:
        """Chat yüklenme gecikmesi için içerik düzeni oluştur"""
        layout = QHBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(10, 10, 10, 0)
        layout.setAlignment(Qt.AlignTop)

        # Gecikme girişi bileşenleri
        self.delay_chat_spinbox = self.create_delay_chat_spinbox()
        self.delay_chat_slider = self.create_delay_chat_slider()

        layout.addWidget(QLabel("Sohbet Yüklenme Gecikmesi: "))
        layout.addWidget(self.delay_chat_spinbox)
        layout.addWidget(self.delay_chat_slider)
        return layout

    def create_delay_chat_spinbox(self) -> QDoubleSpinBox:
        """Chat yüklenme gecikme girişi için spinbox oluştur ve yapılandır."""
        spinbox = QDoubleSpinBox()
        spinbox.setRange(*self.DELAY_RANGE)
        spinbox.setSuffix(self.DELAY_SUFFIX)
        spinbox.setValue(self.DEFAULT_CHAT_DELAY)
        spinbox.setSingleStep(0.1)
        spinbox.valueChanged.connect(self.sync_delay_chat_slider_with_spinbox)
        return spinbox

    def create_delay_chat_slider(self) -> QSlider:
        """Chat yüklenme girişi için kaydırıcı oluştur ve yapılandır."""
        slider = QSlider(Qt.Horizontal)
        slider.setRange(0, int(self.DELAY_RANGE[1] * 10))
        slider.setValue(int(self.DEFAULT_CHAT_DELAY * 10))
        slider.setTickInterval(1)
        slider.setTickPosition(QSlider.TicksBelow)
        slider.valueChanged.connect(self.sync_delay_chat_spinbox_with_slider)
        return slider

    def sync_delay_chat_slider_with_spinbox(self, value):
        """Update slider when spinbox value changes."""
        self.delay_chat_slider.setValue(int(value * 10))

    def sync_delay_chat_spinbox_with_slider(self, value):
        """Update spinbox when slider value changes."""
        self.delay_chat_spinbox.setValue(value / 10)
    #! ############ Chat Delay ############

    #! ############ CoolDown ############
    def  create_cool_down_layout(self) -> QHBoxLayout:
        layout = QHBoxLayout()
        self.timeout_checkbox = QCheckBox("Zamanlayıcıyı etkinleştir: ")
        self.timeout_checkbox.stateChanged.connect(self.handle_timer)
        
        self.msg_count_spinbox = QSpinBox()
        self.msg_count_spinbox.setRange(0, 100)
        self.msg_count_spinbox.setValue(self.DEFAULT_MSG_COUNT)
        self.msg_count_spinbox.setSingleStep(1)
        
        self.msg_delay_spinbox = QDoubleSpinBox()
        self.msg_delay_spinbox.setRange(1, 120)
        self.msg_delay_spinbox.setValue(self.DEFAULT_MSG_COUNT)
        self.msg_delay_spinbox.setSingleStep(0.5)
        
        layout.addWidget(self.timeout_checkbox)
        layout.addWidget(self.msg_count_spinbox)
        layout.addWidget(QLabel("adet mesajda bir"))
        layout.addWidget(self.msg_delay_spinbox)
        layout.addWidget(QLabel("saniye bekle."))
        
        return layout

    def handle_timer(self) -> None:
        """Handle timer operations."""
        pass
    #! ############ CoolDown ############

    def create_bottom_layout(self) -> QHBoxLayout:
        """Alt düzeni oluştur."""
        layout = QHBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(10, 0, 10, 10)
        layout.setAlignment(Qt.AlignTop)

        # Butonları oluştur
        layout.addWidget(self.create_button("Yedek Al", self.backup_settings))
        layout.addWidget(self.create_button("Yedek Yükle", self.restore_settings))
        layout.addWidget(self.create_button("Ayarları Kaydet", self.save_settings))
        return layout

    def create_button(self, text: str, callback: Callable) -> HoverButton:
        """Verilen metin ve geri çağırma ile bir buton oluştur."""
        button = HoverButton(text=text)
        button.clicked.connect(callback)
        return button

    def save_settings(self) -> None:
        """Save settings."""
        delay = self.msg_delay_spinbox.value()  # Long wait time (minutes)
        account_change_threshold = self.msg_count_spinbox.value()  # Account change frequency

        # Dummy operations
        message_delay = self.delay_input_spinbox.value()
        file_delay = self.delay_file_spinbox.value()
        chat_delay = self.delay_chat_spinbox.value()
        QMessageBox.information(
            self,
            "Settings Saved",
            f"Account change frequency: {account_change_threshold} messages, \n"
            f"Long wait time: {delay} seconds, \n"
            f"Message sending delay: {message_delay} seconds, \n"
            f"File sending delay: {file_delay} seconds, \n"
            f"Chat loading delay: {chat_delay} seconds set!\n"
        )

    def backup_settings(self) -> None:
        """Backup settings to file."""
        file_path = self.open_file_dialog(
            QFileDialog.getSaveFileName,
            "Yedek Dosyasını Kaydet",
            self.BACKUP_FILE_FILTER,
        )
        if not file_path:
            return

        try:
            QMessageBox.information(
                self,
                "Yedek Alındı",
                f"Ayarlar '{file_path}' dosyasına başarıyla yedeklendi.",
            )
        except Exception as e:
            QMessageBox.critical(
                self, "Yedek Hatası", f"Yedek alınırken bir hata oluştu: {e}"
            )

    def restore_settings(self) -> None:
        """Restore settings from file."""
        file_path = self.open_file_dialog(
            QFileDialog.getOpenFileName,
            "Yedek Dosyasını Seç",
            self.BACKUP_FILE_FILTER,
        )
        if not file_path:
            return

        result_message = (True, "Dummy backup loaded.")
        if result_message[0]:
            self.show_message("Yedek Yüklendi", result_message[1])
        else:
            QMessageBox.critical(self, "Yedek Yükleme Hatası", result_message[1])

    def open_file_dialog(
        self, dialog_method: Callable, dialog_title: str, file_filter: str
    ) -> str:
        """Open file dialog and return selected file path."""
        file_path, _ = dialog_method(self, dialog_title, "", file_filter)
        return file_path

    def show_message(self, prefix: str, result: str) -> None:
        """Show message box with information."""
        QMessageBox.information(self, prefix, result)
