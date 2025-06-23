from typing import Tuple

from PySide6.QtCore import QEvent, QVariantAnimation, Slot
from PySide6.QtGui import QColor, QIcon, QMouseEvent
from PySide6.QtWidgets import QGraphicsDropShadowEffect, QPushButton


class HoverButton(QPushButton):
    def __init__(
        self,
        text: str = "",
        icon: QIcon = None,
        anim_time: int = 250,
        normal_color: Tuple[int, int, int] = (20, 150, 120),
        hover_color: Tuple[int, int, int] = (2, 81, 68),
        pressed_color: Tuple[int, int, int] = (0, 70, 50),
        border_radius: int = 5,
        border_color: Tuple[int, int, int] = (0, 0, 0),
        text_color: Tuple[int, int, int] = (255, 255, 255),
        shadow_enabled: bool = True,
        flat: bool = True,
    ) -> None:
        """Initialize HoverButton with customizable parameters."""
        super(HoverButton, self).__init__()

        self.setMouseTracking(True)

        if icon is None:
            self.setText(text)
        else:
            self.setIcon(icon)

        # Style settings
        self.border_radius = border_radius
        self.border_color = border_color
        self.text_color = text_color
        self.flat = flat

        # Normal, hover and pressed styles
        self.normal_style = self.createStyleSheet(*normal_color)
        self.hover_style = self.createStyleSheet(*hover_color)
        self.pressed_style = self.createStyleSheet(*pressed_color)

        # Animation settings
        self.animation = QVariantAnimation()
        self.animation.setDuration(anim_time)
        self.animation.setStartValue(QColor(*normal_color))
        self.animation.setEndValue(QColor(*hover_color))
        self.animation.valueChanged.connect(self.updateBackgroundColor)
        self.animation.finished.connect(self.animationFinished)

        # Shadow effect
        if shadow_enabled:
            shadow = QGraphicsDropShadowEffect(self)
            shadow.setBlurRadius(10)
            shadow.setXOffset(2)
            shadow.setYOffset(2)
            shadow.setColor(QColor(0, 0, 0, 160))
            self.setGraphicsEffect(shadow)

        self.setStyleSheet(self.normal_style)

    def createStyleSheet(self, red: int, green: int, blue: int) -> str:
        """Create stylesheet function."""
        # Stil oluşturma fonksiyonu
        if self.flat:
            style = (
                f"background-color: rgb({red},{green},{blue});"
                f"border: none;"
                f"color: rgb({self.text_color[0]}, {self.text_color[1]}, {self.text_color[2]});"
                f"border-radius: {self.border_radius}px;"
                "padding: 5px;"
            )
        else:
            style = (
                f"background-color: rgb({red},{green},{blue});"
                f"border: 1px solid rgb({self.border_color[0]}, {self.border_color[1]}, {self.border_color[2]});"
                f"color: rgb({self.text_color[0]}, {self.text_color[1]}, {self.text_color[2]});"
                f"border-radius: {self.border_radius}px;"
                "padding: 5px;"
            )
        return style

    def enterEvent(self, event: QEvent) -> None:
        """Start hover animation when mouse enters button."""
        if not self.isDown():
            self.animation.setDirection(QVariantAnimation.Forward)
            self.animation.start()

    def leaveEvent(self, event: QEvent) -> None:
        """Start hover animation in reverse when mouse leaves button."""
        if not self.isDown():
            self.animation.setDirection(QVariantAnimation.Backward)
            self.animation.start()

    def mousePressEvent(self, event: QMouseEvent) -> None:
        """Apply pressed style when button is pressed."""
        self.setStyleSheet(self.pressed_style)
        super(HoverButton, self).mousePressEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        """Apply hover or normal style when button is released."""
        super(HoverButton, self).mouseReleaseEvent(event)
        if self.underMouse():
            self.setStyleSheet(self.hover_style)
        else:
            self.setStyleSheet(self.normal_style)

    @Slot(QColor)
    def updateBackgroundColor(self, color: QColor) -> None:
        """Update background color during animation."""
        rgba_color = (
            f"rgba({color.red()}, {color.green()}, {color.blue()}, {color.alpha()})"
        )
        if self.flat:
            style = (
                f"background-color: {rgba_color};"
                f"border: none;"
                f"color: rgb({self.text_color[0]}, {self.text_color[1]}, {self.text_color[2]});"
                f"border-radius: {self.border_radius}px;"
                "padding: 5px;"
            )
        else:
            style = (
                f"background-color: {rgba_color};"
                f"border: 1px solid rgb({self.border_color[0]}, {self.border_color[1]}, {self.border_color[2]});"
                f"color: rgb({self.text_color[0]}, {self.text_color[1]}, {self.text_color[2]});"
                f"border-radius: {self.border_radius}px;"
                "padding: 5px;"
            )
        self.setStyleSheet(style)

    def animationFinished(self) -> None:
        """Set style to normal or hover depending on animation direction."""
        if self.animation.direction() == QVariantAnimation.Backward:
            self.setStyleSheet(self.normal_style)
        else:
            self.setStyleSheet(self.hover_style)
