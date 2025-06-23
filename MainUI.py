import sys

from PySide6.QtCore import (
    QEasingCurve,
    QParallelAnimationGroup,
    QPoint,
    QPropertyAnimation,
)
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QMainWindow,
    QMessageBox,
    QSizePolicy,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from frames.account_management_frame import AccountManagementFrame
from frames.bulk_message_frame import BulkMessageFrame
from frames.fast_bulk_message_frame import FastBulkMessageFrame
from frames.guide_frame import GuideFrame
from frames.number_collect_frame import NumberCollectFrame
from frames.settings_frame import SettingsFrame
from frames.sidebar import Sidebar
from frames.wp_bulk_message_frame import GroupBroadcastFrame


class MainUI(QMainWindow):
    def __init__(self) -> None:
        """Initialize the main user interface."""
        super().__init__()

        self.animation_in_progress = False  # Animation control flag
        self.res_mult = 0.8  # Resolution multiplier
        self.icon = QIcon("svg/favicon-dark.svg")  # App icon

        self.initUI()  # Initialize UI

    def initUI(self) -> None:
        """Initialize UI components."""
        self.setWindowIcon(self.icon)
        self.setWindowTitle("MessageHub - UI Demo")  # Changed from "UI Demo"
        self.resize(1280 * self.res_mult, 720 * self.res_mult)
        self.setMinimumSize(1070, 650)
        self.WindowToCenter()

        # Create central widget and content layout
        central_widget = QWidget(self)
        central_widget.setObjectName("centralWidget")
        central_layout = QVBoxLayout(central_widget)
        central_layout.setSpacing(0)
        central_layout.setContentsMargins(0, 0, 0, 0)
        self.setCentralWidget(central_widget)

        content_widget = QWidget(self)
        content_layout = QHBoxLayout(content_widget)
        content_layout.setSpacing(0)
        content_layout.setContentsMargins(0, 0, 0, 0)
        central_layout.addWidget(content_widget)

        # Create frames and setup stacked widget
        self.create_frames()
        self.stacked_widget = QStackedWidget()
        self.add_frames_to_stacked_widget()

        # Create and add sidebar
        self.sidebar = Sidebar(self)
        self.sidebar.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        content_layout.addWidget(self.sidebar)
        content_layout.addWidget(self.stacked_widget)

        # Load stylesheet
        theme = "default.qss"
        self.setStyleSheet(self.load_stylesheet(r"css/" + theme))

    def create_frames(self):
        """Create application frames."""
        self.account_management_frame = AccountManagementFrame(self)
        self.guide_frame = GuideFrame(self)
        self.number_collect_frame = NumberCollectFrame(self)
        self.bulk_message_frame = BulkMessageFrame(self)
        self.group_broadcast_frame = GroupBroadcastFrame(self)  # Updated variable name
        self.fast_bulk_message_frame = FastBulkMessageFrame(self)
        self.message_settings_frame = SettingsFrame(self)

    def add_frames_to_stacked_widget(self):
        """Add frames to stacked widget."""
        for frame in [
            self.account_management_frame,
            self.guide_frame,
            self.number_collect_frame,
            self.bulk_message_frame,
            self.group_broadcast_frame,  # Updated variable name
            self.fast_bulk_message_frame,
            self.message_settings_frame,
        ]:
            self.stacked_widget.addWidget(frame)

    def WindowToCenter(self) -> None:
        """Center window on screen."""
        screen = QApplication.primaryScreen()
        # Move window to center of screen
        self.move(
            (screen.geometry().width() - self.frameGeometry().width()) // 2,
            (screen.geometry().height() - self.frameGeometry().height()) // 2,
        )

    def switch_frame(self, frame: QWidget) -> None:
        """Switch to specified frame with animation."""
        if self.animation_in_progress or any(
            [
                self.fast_bulk_message_frame.is_sending,
                self.bulk_message_frame.is_sending,
                self.group_broadcast_frame.is_sending,  # Updated variable name
            ]
        ):
            return

        current_index = self.stacked_widget.currentIndex()
        new_index = self.stacked_widget.indexOf(frame)

        # Aynı çerçeveye geçiş yapılıyorsa hiçbir şey yapma
        if current_index != new_index:
            self.animate_frame(current_index, new_index)

    def animate_frame(self, old_index: int, new_index: int) -> None:
        """Animate transition between frames."""
        self.animation_in_progress = True  # Mark animation started

        # Get old and new widgets
        old_widget = self.stacked_widget.widget(old_index)
        new_widget = self.stacked_widget.widget(new_index)

        new_widget.resize(old_widget.size())  # Set new widget size

        # Define animation start and end positions
        start_pos = QPoint(0, self.height())
        finish_pos = QPoint(0, 0)
        old_finish_pos = QPoint(0, -self.height())

        # Position and show new widget
        new_widget.move(start_pos)
        new_widget.show()
        new_widget.raise_()  # Bring new widget to front

        # Animasyonları oluştur
        self.new_widget_animation = QPropertyAnimation(new_widget, b"pos")
        self.old_widget_animation = QPropertyAnimation(old_widget, b"pos")
        for animation, start, end in [
            (self.new_widget_animation, start_pos, finish_pos),
            (self.old_widget_animation, finish_pos, old_finish_pos),
        ]:
            animation.setDuration(400)
            animation.setStartValue(start)
            animation.setEndValue(end)
            animation.setEasingCurve(QEasingCurve.InOutQuad)

        # Animasyon grubunu oluştur ve başlat
        self.animation_group = QParallelAnimationGroup()
        self.animation_group.addAnimation(self.new_widget_animation)
        self.animation_group.addAnimation(self.old_widget_animation)
        self.animation_group.finished.connect(
            lambda: self.finish_frame_animation(old_widget, new_widget)
        )
        self.animation_group.start()

    def finish_frame_animation(self, old_widget: QWidget, new_widget: QWidget) -> None:
        """Handle animation completion."""
        old_widget.hide()
        old_widget.move(QPoint(0, 0))  # Reset old widget position
        self.stacked_widget.setCurrentWidget(new_widget)
        self.animation_in_progress = False  # Complete animation

    def load_stylesheet(self, path: str) -> str:
        """Load stylesheet from file."""
        try:
            with open(path) as file:
                return file.read()  # Return file content
        except Exception as e:
            self.show_message("Stylesheet load failed: ", str(e)[:150])
            return ""  # Return empty string

    def show_message(self, prefix: str, result: str) -> None:
        """Show message box with information."""
        QMessageBox.information(self, prefix, result)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainUI()
    window.show()
    sys.exit(app.exec())
