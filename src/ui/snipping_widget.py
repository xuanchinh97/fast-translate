from PySide6.QtCore import Qt, QPoint, QRect, Signal, QSize
from PySide6.QtGui import QPainter, QColor, QPen, QBrush, QPixmap, QCursor, QGuiApplication, QFont, QImage
from PySide6.QtWidgets import QWidget
from PIL import Image
from src.platforms import get_desktop


class SnippingWidget(QWidget):
    # Emits (PIL.Image, QPoint target_location)
    snippet_captured = Signal(object, QPoint)
    snippet_cancelled = Signal()

    def __init__(self):
        super().__init__()
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setCursor(Qt.CursorShape.CrossCursor)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)

        self._start_pos = None
        self._current_pos = None
        self._is_selecting = False
        self._background_pixmap = None

    def start_snipping(self):
        """Prepare screenshot background and display fullscreen across all monitors"""
        desktop = get_desktop()
        # Which screen(s) to cover is platform specific (all monitors on Windows,
        # the display under the cursor on macOS)
        combined_geo, pixmap = desktop.grab_screen_for_snipping()
        if combined_geo is None or pixmap is None:
            return
        self._background_pixmap = pixmap

        self.setGeometry(combined_geo)
        self._start_pos = None
        self._current_pos = None
        self._is_selecting = False

        desktop.activate_app()
        self.show()
        desktop.configure_overlay(self)
        self.raise_()
        self.activateWindow()

    def _to_pixmap_rect(self, rect: QRect) -> QRect:
        """Convert a logical (widget) rect to physical pixmap pixels (Retina / HiDPI aware)"""
        if not self._background_pixmap:
            return rect
        # Ratio between the physical grabbed image and the logical widget size
        pw = self._background_pixmap.width()
        ph = self._background_pixmap.height()
        sx = pw / max(1, self.width())
        sy = ph / max(1, self.height())
        return QRect(round(rect.x() * sx), round(rect.y() * sy),
                     round(rect.width() * sx), round(rect.height() * sy))

    def get_selection_rect(self) -> QRect:
        if not self._start_pos or not self._current_pos:
            return QRect()
        return QRect(self._start_pos, self._current_pos).normalized()

    def paintEvent(self, event):
        painter = QPainter(self)
        rect = self.get_selection_rect()

        # 1. Draw base desktop snapshot
        if self._background_pixmap:
            painter.drawPixmap(self.rect(), self._background_pixmap, self._background_pixmap.rect())

        # 2. Draw darkened overlay
        overlay_color = QColor(0, 0, 0, 110)
        painter.fillRect(self.rect(), overlay_color)

        # 3. Draw clear cutout if user is selecting
        if not rect.isEmpty() and self._background_pixmap:
            # Clear darkness from selection rect by redrawing the background portion
            painter.drawPixmap(rect, self._background_pixmap, self._to_pixmap_rect(rect))

            # Draw vibrant blue border
            pen = QPen(QColor(59, 130, 246), 2)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(rect)

            # Draw size badge
            size_text = f"{rect.width()} × {rect.height()}"
            painter.setFont(QFont(get_desktop().font_family, 9, QFont.Weight.Bold))
            painter.setPen(QColor(255, 255, 255))
            painter.setBrush(QColor(20, 20, 25, 200))

            badge_w, badge_h = 75, 20
            badge_x = rect.x()
            badge_y = rect.y() - badge_h - 4
            if badge_y < 10:
                badge_y = rect.y() + 6

            painter.drawRoundedRect(badge_x, badge_y, badge_w, badge_h, 4, 4)
            painter.drawText(QRect(badge_x, badge_y, badge_w, badge_h), Qt.AlignmentFlag.AlignCenter, size_text)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._start_pos = event.pos()
            self._current_pos = event.pos()
            self._is_selecting = True
            self.update()

    def mouseMoveEvent(self, event):
        if self._is_selecting:
            self._current_pos = event.pos()
            self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self._is_selecting:
            self._is_selecting = False
            rect = self.get_selection_rect()
            self.hide()

            if rect.width() > 10 and rect.height() > 10 and self._background_pixmap:
                # Crop pixmap
                # Crop pixmap in physical pixels (full Retina resolution -> better OCR)
                cropped_pixmap = self._background_pixmap.copy(self._to_pixmap_rect(rect))
                qimage = cropped_pixmap.toImage().convertToFormat(QImage.Format.Format_RGBA8888)

                # Direct raw buffer conversion (much faster than saving to PNG).
                # Respect bytesPerLine: rows may be padded.
                width = qimage.width()
                height = qimage.height()
                raw_bytes = bytes(qimage.constBits())
                pil_img = Image.frombuffer("RGBA", (width, height), raw_bytes, "raw", "RGBA",
                                           qimage.bytesPerLine(), 1)

                # Global position for popup placement (bottom-left or bottom-right of snip)
                global_target_pos = self.mapToGlobal(QPoint(rect.x(), rect.bottom()))
                self.snippet_captured.emit(pil_img, global_target_pos)
            else:
                self.snippet_cancelled.emit()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.hide()
            self.snippet_cancelled.emit()
        else:
            super().keyPressEvent(event)
