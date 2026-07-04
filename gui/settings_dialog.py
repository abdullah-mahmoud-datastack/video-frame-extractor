from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTabWidget, 
                             QWidget, QFormLayout, QLineEdit, QComboBox, 
                             QSpinBox, QDoubleSpinBox, QCheckBox, QPushButton,
                             QDialogButtonBox, QLabel, QFileDialog)
from PySide6.QtCore import Qt, QSettings

class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.resize(600, 400)
        self.settings = QSettings("VideoFrameExtractor", "Settings")
        self._setup_ui()
        self._load_settings()
        
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)
        
        # Extraction Tab
        extract_tab = QWidget()
        extract_layout = QFormLayout(extract_tab)
        
        self.output_dir_input = QLineEdit()
        self.output_dir_btn = QPushButton("Browse...")
        self.output_dir_btn.clicked.connect(self._browse_output_dir)
        dir_layout = QHBoxLayout()
        dir_layout.addWidget(self.output_dir_input)
        dir_layout.addWidget(self.output_dir_btn)
        extract_layout.addRow("Default Output Folder:", dir_layout)
        
        self.filename_template_input = QLineEdit()
        self.filename_template_input.setToolTip("Placeholders: {video}, {timestamp}, {frame}, {date}, {time}, {resolution}, {index}")
        extract_layout.addRow("Filename Template:", self.filename_template_input)
        
        self.image_format_combo = QComboBox()
        self.image_format_combo.addItems(["png", "jpg", "bmp", "tiff"])
        extract_layout.addRow("Default Image Format:", self.image_format_combo)
        
        self.jpeg_quality_spin = QSpinBox()
        self.jpeg_quality_spin.setRange(1, 100)
        self.jpeg_quality_spin.setValue(95)
        extract_layout.addRow("JPEG Quality (1-100):", self.jpeg_quality_spin)
        
        self.png_compression_spin = QSpinBox()
        self.png_compression_spin.setRange(0, 9)
        self.png_compression_spin.setValue(3)
        extract_layout.addRow("PNG Compression (0-9):", self.png_compression_spin)
        
        self.extraction_mode_combo = QComboBox()
        self.extraction_mode_combo.addItems(["Fast (OpenCV)", "Accurate (FFmpeg)"])
        extract_layout.addRow("Extraction Mode:", self.extraction_mode_combo)
        
        self.tabs.addTab(extract_tab, "Extraction")
        
        # Timeline Tab
        timeline_tab = QWidget()
        timeline_layout = QFormLayout(timeline_tab)
        
        self.thumbnail_interval_spin = QSpinBox()
        self.thumbnail_interval_spin.setRange(1, 60)
        self.thumbnail_interval_spin.setValue(5)
        self.thumbnail_interval_spin.setSuffix(" seconds")
        timeline_layout.addRow("Thumbnail Interval:", self.thumbnail_interval_spin)
        
        self.tabs.addTab(timeline_tab, "Timeline")
        
        # Playback Tab
        playback_tab = QWidget()
        playback_layout = QFormLayout(playback_tab)
        
        self.playback_speed_spin = QDoubleSpinBox()
        self.playback_speed_spin.setRange(0.1, 10.0)
        self.playback_speed_spin.setSingleStep(0.1)
        self.playback_speed_spin.setValue(1.0)
        playback_layout.addRow("Playback Speed Multiplier:", self.playback_speed_spin)
        
        self.tabs.addTab(playback_tab, "Playback")
        
        # Appearance Tab
        appearance_tab = QWidget()
        appearance_layout = QFormLayout(appearance_tab)
        
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Dark", "Light", "System"])
        appearance_layout.addRow("Theme:", self.theme_combo)
        
        self.tabs.addTab(appearance_tab, "Appearance")
        
        # Buttons
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
    def _browse_output_dir(self):
        dir_path = QFileDialog.getExistingDirectory(self, "Select Default Output Directory")
        if dir_path:
            self.output_dir_input.setText(dir_path)
            
    def _load_settings(self):
        self.output_dir_input.setText(self.settings.value("output_dir", ""))
        self.filename_template_input.setText(self.settings.value("filename_template", "{video}_{timestamp}_{frame}"))
        self.image_format_combo.setCurrentText(self.settings.value("image_format", "png"))
        self.jpeg_quality_spin.setValue(int(self.settings.value("jpeg_quality", 95)))
        self.png_compression_spin.setValue(int(self.settings.value("png_compression", 3)))
        self.extraction_mode_combo.setCurrentText(self.settings.value("extraction_mode", "Fast (OpenCV)"))
        self.thumbnail_interval_spin.setValue(int(self.settings.value("thumbnail_interval", 5)))
        self.playback_speed_spin.setValue(float(self.settings.value("playback_speed", 1.0)))
        self.theme_combo.setCurrentText(self.settings.value("theme", "Dark"))
        
    def accept(self):
        self.settings.setValue("output_dir", self.output_dir_input.text())
        self.settings.setValue("filename_template", self.filename_template_input.text())
        self.settings.setValue("image_format", self.image_format_combo.currentText())
        self.settings.setValue("jpeg_quality", self.jpeg_quality_spin.value())
        self.settings.setValue("png_compression", self.png_compression_spin.value())
        self.settings.setValue("extraction_mode", self.extraction_mode_combo.currentText())
        self.settings.setValue("thumbnail_interval", self.thumbnail_interval_spin.value())
        self.settings.setValue("playback_speed", self.playback_speed_spin.value())
        self.settings.setValue("theme", self.theme_combo.currentText())
        super().accept()
