from PySide6.QtGui import QGuiApplication, QKeySequence, QShortcut
from PySide6.QtWidgets import QAbstractItemView, QListWidget, QMainWindow


class MultiSelectListWidget(QListWidget):
    def __init__(self, parent: QMainWindow) -> None:
        super().__init__(parent)
        # self.setAcceptDrops(True)
        # self.setDragEnabled(True)
        self.setSelectionMode(QAbstractItemView.ExtendedSelection)

        self.copy_shortcut = QShortcut(QKeySequence("Ctrl+C"), self)
        self.copy_shortcut.activated.connect(self.copy_selected_items_to_clipboard)

    # Drag and drop methods commented out
    # def dragEnterEvent(self, event):
    #     event.accept()

    # def dragMoveEvent(self, event):
    #     event.accept()

    # def dropEvent(self, event):
    #     data = event.mimeData().text()
    #     self.addItem(data)

    def copy_selected_items_to_clipboard(self) -> None:
        """Copy selected items to clipboard."""
        selected_items = self.selectedItems()
        if selected_items:
            text_list = [item.text() for item in selected_items]
            clipboard_text = "\n".join(text_list)
            QGuiApplication.clipboard().setText(clipboard_text)

    def setToolTip(self, text: str) -> None:
        """Set tooltip text."""
        super(MultiSelectListWidget, self).setToolTip(text)
