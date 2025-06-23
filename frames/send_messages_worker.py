from typing import List

from PySide6.QtCore import QObject, Signal


class SendMessagesWorker(QObject):
    """Worker class that handles message sending operations in background."""

    finished = Signal(str, str)  # Signal emitted when operation finishes
    error = Signal(str, str)  # Signal emitted when error occurs

    def __init__(
        self,
        db,
        numbers: List[str],
        messages: List[str],
        media_files: List[str],
        isRandom: bool,
    ):
        """
        Initialize SendMessagesWorker.

        :param db: Database object
        :param numbers: List of numbers to send messages to
        :param messages: List of messages to send
        :param media_files: List of media files to send
        :param isRandom: Random number addition option
        """
        super().__init__()
        self.numbers = numbers
        self.messages = messages
        self.media_files = media_files
        self.isRandom = isRandom

    def run(self):
        """Main worker execution method."""
        self.finished.emit("Message Sent", "Dummy message sent.")


class SendMessagesWorkerGroup(QObject):
    """Worker class that handles group message sending operations in background."""

    finished = Signal(str, str)  # Signal emitted when operation finishes
    error = Signal(str, str)  # Signal emitted when error occurs

    def __init__(
        self,
        db,
        groups: List[str],
        messages: List[str],
        media_files: List[str],
        isRandom: bool,
    ):
        """
        Initialize SendMessagesWorkerGroup.

        :param db: Database object
        :param groups: List of groups to send messages to
        :param messages: List of messages to send
        :param media_files: List of media files to send
        :param isRandom: Random number addition option
        """
        super().__init__()
        self.groups = groups
        self.messages = messages
        self.media_files = media_files
        self.isRandom = isRandom

    def run(self):
        """Main worker execution method."""
        self.finished.emit("Message Sent", "Message successfully sent to groups.")
