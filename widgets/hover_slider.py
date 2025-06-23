from typing import Tuple

from PySide6.QtCore import QEvent, QRect, Qt, QVariantAnimation, Slot
from PySide6.QtGui import QColor, QPainter
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QGraphicsDropShadowEffect, QSlider


class HoverSlider(QSlider):
    def __init__(
        self,
        orientation,
        parent=None,
        anim_time: int = 250,
        normal_color: Tuple[int, int, int] = (20, 150, 120),
        hover_color: Tuple[int, int, int] = (2, 81, 68),
        groove_svg_path: str = "svg/sidebar-icon.svg",
        handle_svg_path: str = "svg/sidebar-icon.svg",
        shadow_enabled: bool = True,
    ):
        """Initialize the HoverSlider with customizable parameters."""
        super(HoverSlider, self).__init__(orientation, parent)

        self.setMouseTracking(True)
        self.setAttribute(Qt.WA_TranslucentBackground, True)

        # SVG renderers
        self.groove_renderer = QSvgRenderer(groove_svg_path, self)
        self.handle_renderer = QSvgRenderer(handle_svg_path, self)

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

        self.normal_color = QColor(*normal_color)
        self.hover_color = QColor(*hover_color)
        self.current_color = self.normal_color

    def enterEvent(self, event: QEvent) -> None:
        """Start the hover animation when the mouse enters the slider."""
        self.animation.setDirection(QVariantAnimation.Forward)
        self.animation.start()

    def leaveEvent(self, event: QEvent) -> None:
        """Start the hover animation in reverse when the mouse leaves the slider."""
        self.animation.setDirection(QVariantAnimation.Backward)
        self.animation.start()

    @Slot(QColor)
    def updateBackgroundColor(self, color: QColor) -> None:
        """Update the background color during animation."""
        self.current_color = color
        self.update()

    def animationFinished(self) -> None:
        """Set the color to normal or hover depending on the animation direction."""
        self.current_color = (
            self.hover_color
            if self.animation.direction() == QVariantAnimation.Forward
            else self.normal_color
        )
        self.update()

    def paintEvent(self, event) -> None:
        """Custom paint event to render the slider using SVGs."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # Draw the groove
        groove_rect = self.rect()
        self.groove_renderer.render(painter, groove_rect)

        # Draw the handle
        handle_rect = self.handleRect()
        self.handle_renderer.render(painter, handle_rect)

        painter.end()

    def handleRect(self) -> QRect:
        """Calculate the handle rectangle based on the current value."""
        available_width = self.width() - self.handle_renderer.defaultSize().width()
        pos_x = (
            available_width
            * (self.value() - self.minimum())
            / (self.maximum() - self.minimum())
        )
        handle_rect = QRect(
            pos_x,
            (self.height() - self.handle_renderer.defaultSize().height()) / 2,
            self.handle_renderer.defaultSize().width(),
            self.handle_renderer.defaultSize().height(),
        )
        return handle_rect
