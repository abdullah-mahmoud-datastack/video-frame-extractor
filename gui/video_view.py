from PySide6.QtWidgets import QGraphicsView, QGraphicsScene, QGraphicsPixmapItem
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap, QPainter
import numpy as np

class VideoView(QGraphicsView):
    """Custom view for rendering and zooming video frames."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.pixmap_item = QGraphicsPixmapItem()
        self.scene.addItem(self.pixmap_item)
        
        self.setRenderHint(QPainter.Antialiasing)
        self.setRenderHint(QPainter.SmoothPixmapTransform)
        self.setDragMode(QGraphicsView.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.AnchorUnderMouse)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        
        self.current_scale = 1.0
        self.min_scale = 0.1
        self.max_scale = 10.0
        
    def set_image(self, rgb_image: np.ndarray):
        """Displays an RGB numpy array image on the view."""
        h, w, ch = rgb_image.shape
        bytes_per_line = ch * w
        q_img = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(q_img)
        self.pixmap_item.setPixmap(pixmap)
        self.scene.setSceneRect(self.pixmap_item.boundingRect())
        
    def wheelEvent(self, event):
        """Handles zooming with mouse wheel."""
        zoom_in_factor = 1.25
        zoom_out_factor = 1 / zoom_in_factor
        
        if event.angleDelta().y() > 0:
            zoom_factor = zoom_in_factor
        else:
            zoom_factor = zoom_out_factor
            
        new_scale = self.current_scale * zoom_factor
        if self.min_scale <= new_scale <= self.max_scale:
            self.scale(zoom_factor, zoom_factor)
            self.current_scale = new_scale

    def fit_to_window(self):
        if self.pixmap_item.pixmap().isNull():
            return
        self.fitInView(self.scene.sceneRect(), Qt.KeepAspectRatio)
        self.current_scale = self.transform().m11()

    def actual_size(self):
        self.resetTransform()
        self.current_scale = 1.0

    def zoom_in(self):
        if self.current_scale * 1.25 <= self.max_scale:
            self.scale(1.25, 1.25)
            self.current_scale *= 1.25

    def zoom_out(self):
        if self.current_scale / 1.25 >= self.min_scale:
            self.scale(1 / 1.25, 1 / 1.25)
            self.current_scale /= 1.25
