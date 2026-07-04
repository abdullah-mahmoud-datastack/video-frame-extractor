from PySide6.QtWidgets import QWidget, QSlider, QVBoxLayout, QHBoxLayout, QLabel
from PySide6.QtCore import Qt, Signal
from utils.formatters import format_time

class TimelineWidget(QWidget):
    position_changed = Signal(int)  # Emits current position in ms
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.duration_ms = 0
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Time labels
        labels_layout = QHBoxLayout()
        self.lbl_current = QLabel("00:00:00.000")
        self.lbl_duration = QLabel("00:00:00.000")
        labels_layout.addWidget(self.lbl_current)
        labels_layout.addStretch()
        labels_layout.addWidget(self.lbl_duration)
        
        # Slider
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setMinimum(0)
        self.slider.setMaximum(1000)
        
        self.slider.valueChanged.connect(self._on_slider_changed)
        
        layout.addLayout(labels_layout)
        layout.addWidget(self.slider)
        
    def set_duration(self, duration_ms: float):
        self.duration_ms = duration_ms
        self.slider.setMaximum(int(duration_ms))
        self.lbl_duration.setText(format_time(duration_ms))
        
    def set_position(self, pos_ms: float):
        self.slider.blockSignals(True)
        self.slider.setValue(int(pos_ms))
        self.slider.blockSignals(False)
        self.lbl_current.setText(format_time(pos_ms))
        
    def _on_slider_changed(self, value):
        self.lbl_current.setText(format_time(value))
        self.position_changed.emit(value)
