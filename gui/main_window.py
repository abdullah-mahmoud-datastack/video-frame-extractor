import os
import csv
import json
import datetime
from pathlib import Path
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLabel, QFileDialog, QLineEdit,
                             QMessageBox, QGroupBox, QSplitter, QStatusBar, QMenu)
from PySide6.QtCore import Qt, QTimer, QSettings
from PySide6.QtGui import QKeySequence, QAction, QImage, QClipboard, QGuiApplication, QPixmap

from core.video_processor import VideoProcessor
from gui.video_view import VideoView
from gui.timeline import TimelineWidget
from gui.batch_dialog import BatchDialog
from gui.settings_dialog import SettingsDialog
from utils.formatters import format_time, parse_time
from PIL import Image

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Video Frame Extractor")
        self.resize(1200, 800)
        
        self.processor = VideoProcessor()
        self.current_frame_ms = 0
        self.current_frame_image = None
        
        self.is_playing = False
        self.play_timer = QTimer(self)
        self.play_timer.timeout.connect(self._on_play_step)
        
        self.setAcceptDrops(True)
        self.settings = QSettings("VideoFrameExtractor", "Settings")
        self.recent_files = self.settings.value("recent_files", [])
        if not isinstance(self.recent_files, list):
            self.recent_files = []
        
        self._setup_ui()
        self._setup_actions()
        
    def _setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # Splitter for main content
        splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(splitter)
        
        # Left Panel (Video Info & Controls)
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        
        # Video Info Group
        info_group = QGroupBox("Video Information")
        info_layout = QVBoxLayout()
        self.lbl_filename = QLabel("File: None")
        self.lbl_resolution = QLabel("Resolution: -")
        self.lbl_fps = QLabel("FPS: -")
        self.lbl_duration = QLabel("Duration: -")
        self.lbl_frames = QLabel("Total Frames: -")
        self.lbl_codec = QLabel("Codec: -")
        
        for lbl in [self.lbl_filename, self.lbl_resolution, self.lbl_fps, 
                   self.lbl_duration, self.lbl_frames, self.lbl_codec]:
            info_layout.addWidget(lbl)
        info_group.setLayout(info_layout)
        left_layout.addWidget(info_group)
        
        # Extraction Panel
        extract_group = QGroupBox("Extraction Controls")
        extract_layout = QVBoxLayout()
        
        # Precise time inputs
        time_input_layout = QHBoxLayout()
        self.input_hms = QLineEdit("00:00:00.000")
        self.input_sec = QLineEdit("0.0")
        self.input_frame = QLineEdit("0")
        
        self.input_hms.editingFinished.connect(self._on_hms_input)
        self.input_sec.editingFinished.connect(self._on_sec_input)
        self.input_frame.editingFinished.connect(self._on_frame_input)
        
        time_input_layout.addWidget(QLabel("Time:"))
        time_input_layout.addWidget(self.input_hms)
        time_input_layout.addWidget(QLabel("Sec:"))
        time_input_layout.addWidget(self.input_sec)
        time_input_layout.addWidget(QLabel("Frame:"))
        time_input_layout.addWidget(self.input_frame)
        
        extract_layout.addLayout(time_input_layout)
        
        # Extract Buttons
        self.btn_extract = QPushButton("Extract Current Frame")
        self.btn_extract.clicked.connect(self._extract_current_frame)
        self.btn_extract.setMinimumHeight(40)
        self.btn_extract.setStyleSheet("font-weight: bold; background-color: #2E7D32; color: white;")
        
        self.btn_copy = QPushButton("Copy to Clipboard")
        self.btn_copy.clicked.connect(self._copy_to_clipboard)
        
        self.btn_batch = QPushButton("Batch Extraction")
        self.btn_batch.clicked.connect(self._show_batch_dialog)
        
        extract_layout.addWidget(self.btn_extract)
        extract_layout.addWidget(self.btn_copy)
        extract_layout.addWidget(self.btn_batch)
        extract_group.setLayout(extract_layout)
        
        left_layout.addWidget(extract_group)
        left_layout.addStretch()
        
        # Extracted Image Info
        img_info_group = QGroupBox("Extracted Image Info")
        img_info_layout = QVBoxLayout()
        self.lbl_img_res = QLabel("Resolution: -")
        self.lbl_img_time = QLabel("Timestamp: -")
        self.lbl_img_frame = QLabel("Frame: -")
        self.lbl_img_size = QLabel("File Size: -")
        
        img_info_layout.addWidget(self.lbl_img_res)
        img_info_layout.addWidget(self.lbl_img_time)
        img_info_layout.addWidget(self.lbl_img_frame)
        img_info_layout.addWidget(self.lbl_img_size)
        img_info_group.setLayout(img_info_layout)
        left_layout.addWidget(img_info_group)
        
        # Right Panel (Preview & Timeline)
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        # Video View
        self.video_view = VideoView()
        right_layout.addWidget(self.video_view, stretch=1)
        
        # Zoom Controls
        zoom_layout = QHBoxLayout()
        btn_zoom_in = QPushButton("Zoom In")
        btn_zoom_out = QPushButton("Zoom Out")
        btn_fit = QPushButton("Fit Window")
        btn_actual = QPushButton("100%")
        
        btn_zoom_in.clicked.connect(self.video_view.zoom_in)
        btn_zoom_out.clicked.connect(self.video_view.zoom_out)
        btn_fit.clicked.connect(self.video_view.fit_to_window)
        btn_actual.clicked.connect(self.video_view.actual_size)
        
        zoom_layout.addWidget(btn_zoom_in)
        zoom_layout.addWidget(btn_zoom_out)
        zoom_layout.addWidget(btn_fit)
        zoom_layout.addWidget(btn_actual)
        zoom_layout.addStretch()
        right_layout.addLayout(zoom_layout)
        
        # Timeline
        self.timeline = TimelineWidget()
        self.timeline.position_changed.connect(self._seek_to_ms)
        right_layout.addWidget(self.timeline)
        
        # Playback Controls
        playback_layout = QHBoxLayout()
        self.btn_prev = QPushButton("Prev Frame")
        self.btn_prev.clicked.connect(self._prev_frame)
        self.btn_play = QPushButton("Play")
        self.btn_play.clicked.connect(self._toggle_playback)
        self.btn_next = QPushButton("Next Frame")
        self.btn_next.clicked.connect(self._next_frame)
        
        playback_layout.addWidget(self.btn_prev)
        playback_layout.addWidget(self.btn_play)
        playback_layout.addWidget(self.btn_next)
        playback_layout.addStretch()
        right_layout.addLayout(playback_layout)
        
        # Add to splitter
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([300, 900])
        
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.statusBar.showMessage("Ready")
        
    def _setup_actions(self):
        menu_bar = self.menuBar()
        file_menu = menu_bar.addMenu("File")
        
        open_action = QAction("Open Video...", self)
        open_action.setShortcut(QKeySequence.Open)
        open_action.triggered.connect(self._open_video)
        file_menu.addAction(open_action)
        
        self.recent_menu = file_menu.addMenu("Recent Files")
        self._update_recent_menu()
        
        file_menu.addSeparator()
        
        exit_action = QAction("Exit", self)
        exit_action.setShortcut(QKeySequence.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        tools_menu = menu_bar.addMenu("Tools")
        
        export_action = QAction("Export Metadata...", self)
        export_action.triggered.connect(self._export_metadata)
        tools_menu.addAction(export_action)
        
        tools_menu.addSeparator()
        
        settings_action = QAction("Settings...", self)
        settings_action.triggered.connect(self._show_settings)
        tools_menu.addAction(settings_action)
        
    def _show_settings(self):
        dialog = SettingsDialog(self)
        if dialog.exec():
            # Apply settings if needed immediately
            pass
            
    def _export_metadata(self):
        if not self.processor.file_path:
            QMessageBox.warning(self, "Warning", "No video loaded.")
            return
            
        save_path, selected_filter = QFileDialog.getSaveFileName(
            self, "Export Metadata", "", 
            "CSV File (*.csv);;JSON File (*.json)"
        )
        
        if not save_path:
            return
            
        vid_name = Path(self.processor.file_path).stem
        time_str = format_time(self.current_frame_ms)
        frame_idx = self.processor.ms_to_frame(self.current_frame_ms)
        resolution = f"{self.processor.width}x{self.processor.height}"
        ext = self.settings.value("image_format", "png")
        
        metadata = {
            "video_filename": os.path.basename(self.processor.file_path),
            "timestamp": time_str,
            "frame_number": frame_idx,
            "resolution": resolution,
            "image_filename": f"{vid_name}_{time_str.replace(':', '-').replace('.', '-')}.{ext}",
            "output_directory": self.settings.value("output_dir", ""),
            "extraction_mode": self.settings.value("extraction_mode", "Fast (OpenCV)"),
            "date_extracted": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        try:
            if save_path.endswith(".csv"):
                with open(save_path, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=metadata.keys())
                    writer.writeheader()
                    writer.writerow(metadata)
            else:
                with open(save_path, 'w', encoding='utf-8') as f:
                    json.dump(metadata, f, indent=4)
                    
            self.statusBar.showMessage(f"Metadata exported to {save_path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to export metadata: {e}")
        
    def _update_recent_menu(self):
        self.recent_menu.clear()
        
        # Remove non-existent files
        self.recent_files = [f for f in self.recent_files if os.path.exists(f)]
        
        if not self.recent_files:
            action = QAction("No recent files", self)
            action.setEnabled(False)
            self.recent_menu.addAction(action)
        else:
            for file_path in self.recent_files:
                action = QAction(os.path.basename(file_path), self)
                action.triggered.connect(lambda checked=False, fp=file_path: self._load_video(fp))
                self.recent_menu.addAction(action)
                
            self.recent_menu.addSeparator()
            clear_action = QAction("Clear Recent Files", self)
            clear_action.triggered.connect(self._clear_recent_files)
            self.recent_menu.addAction(clear_action)
            
    def _clear_recent_files(self):
        self.recent_files = []
        self.settings.setValue("recent_files", self.recent_files)
        self._update_recent_menu()

    def keyPressEvent(self, event):
        """Handle keyboard shortcuts for navigation and playback."""
        if event.key() == Qt.Key_Left:
            self._prev_frame()
        elif event.key() == Qt.Key_Right:
            self._next_frame()
        elif event.key() == Qt.Key_Space:
            self._toggle_playback()
        else:
            super().keyPressEvent(event)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()
            
    def dropEvent(self, event):
        urls = event.mimeData().urls()
        if urls and urls[0].isLocalFile():
            file_path = urls[0].toLocalFile()
            ext = Path(file_path).suffix.lower()
            if ext in ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.webm']:
                self._load_video(file_path)
            else:
                QMessageBox.warning(self, "Invalid File", "Unsupported video format.")

    def _open_video(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Open Video", "", "Video Files (*.mp4 *.avi *.mov *.mkv *.wmv *.webm)"
        )
        if file_path:
            self._load_video(file_path)
            
    def _load_video(self, file_path):
        self.statusBar.showMessage(f"Loading {os.path.basename(file_path)}...")
        if self.processor.load_video(file_path):
            self.lbl_filename.setText(f"File: {os.path.basename(file_path)}")
            self.lbl_resolution.setText(f"Resolution: {self.processor.width}x{self.processor.height}")
            self.lbl_fps.setText(f"FPS: {self.processor.fps:.2f}")
            self.lbl_duration.setText(f"Duration: {format_time(self.processor.duration_ms)}")
            self.lbl_frames.setText(f"Total Frames: {self.processor.total_frames}")
            self.lbl_codec.setText(f"Codec: {self.processor.codec}")
            
            self.timeline.set_duration(self.processor.duration_ms)
            self._seek_to_ms(0)
            self.statusBar.showMessage("Video loaded successfully.")
            self.video_view.fit_to_window()
            
            # Update recent files
            if file_path in self.recent_files:
                self.recent_files.remove(file_path)
            self.recent_files.insert(0, file_path)
            self.recent_files = self.recent_files[:10]
            self.settings.setValue("recent_files", self.recent_files)
            self._update_recent_menu()
        else:
            QMessageBox.critical(self, "Error", "Failed to load video. It might be corrupted or unsupported.")
            self.statusBar.showMessage("Failed to load video.")
            
    def _seek_to_ms(self, ms: float):
        if not self.processor.cap:
            return
            
        frame_img = self.processor.get_frame_at_ms(ms)
        if frame_img is not None:
            self.current_frame_ms = ms
            self.current_frame_image = frame_img
            self.video_view.set_image(frame_img)
            self._update_inputs()
            
    def _seek_to_frame(self, frame_idx: int):
        if not self.processor.cap:
            return
            
        frame_idx = max(0, min(frame_idx, self.processor.total_frames - 1))
        frame_img = self.processor.get_frame_at_index(frame_idx)
        if frame_img is not None:
            ms = self.processor.frame_to_ms(frame_idx)
            self.current_frame_ms = ms
            self.current_frame_image = frame_img
            self.video_view.set_image(frame_img)
            self._update_inputs()
            self.timeline.set_position(ms)

    def _update_inputs(self):
        self.input_hms.setText(format_time(self.current_frame_ms))
        self.input_sec.setText(f"{self.current_frame_ms / 1000.0:.3f}")
        frame = self.processor.ms_to_frame(self.current_frame_ms)
        self.input_frame.setText(str(frame))
        self.timeline.set_position(self.current_frame_ms)

    def _on_hms_input(self):
        ms = parse_time(self.input_hms.text())
        self._seek_to_ms(ms)
        
    def _on_sec_input(self):
        try:
            sec = float(self.input_sec.text())
            self._seek_to_ms(sec * 1000)
        except ValueError:
            pass
            
    def _on_frame_input(self):
        try:
            frame = int(self.input_frame.text())
            self._seek_to_frame(frame)
        except ValueError:
            pass
            
    def _toggle_playback(self):
        if not self.processor.cap:
            return
            
        self.is_playing = not self.is_playing
        if self.is_playing:
            self.btn_play.setText("Pause")
            interval = int(1000 / self.processor.fps) if self.processor.fps > 0 else 33
            self.play_timer.start(interval)
        else:
            self.btn_play.setText("Play")
            self.play_timer.stop()
            
    def _on_play_step(self):
        next_ms = self.current_frame_ms + (1000.0 / self.processor.fps)
        if next_ms > self.processor.duration_ms:
            self._toggle_playback()
            return
        self._seek_to_ms(next_ms)
        
    def _prev_frame(self):
        frame = self.processor.ms_to_frame(self.current_frame_ms)
        self._seek_to_frame(frame - 1)
        
    def _next_frame(self):
        frame = self.processor.ms_to_frame(self.current_frame_ms)
        self._seek_to_frame(frame + 1)
        
    def _extract_current_frame(self):
        if self.current_frame_image is None or not self.processor.file_path:
            QMessageBox.warning(self, "Warning", "No video loaded or frame selected.")
            return
            
        vid_name = Path(self.processor.file_path).stem
        time_str = format_time(self.current_frame_ms).replace(":", "-").replace(".", "-")
        frame_idx = self.processor.ms_to_frame(self.current_frame_ms)
        resolution = f"{self.processor.width}x{self.processor.height}"
        now = datetime.datetime.now()
        
        template = self.settings.value("filename_template", "{video}_{timestamp}_{frame}")
        try:
            name_str = template.format(
                video=vid_name,
                timestamp=time_str,
                frame=frame_idx,
                resolution=resolution,
                date=now.strftime("%Y-%m-%d"),
                time=now.strftime("%H-%M-%S"),
                index="001"
            )
        except Exception:
            # Fallback if template is malformed
            name_str = f"{vid_name}_{time_str}"
            
        ext = self.settings.value("image_format", "png")
        default_name = f"{name_str}.{ext}"
        default_dir = self.settings.value("output_dir", "")
        
        if default_dir and os.path.exists(default_dir):
            default_path = os.path.join(default_dir, default_name)
        else:
            default_path = default_name
            
        save_path, _ = QFileDialog.getSaveFileName(
            self, "Save Frame", default_path, 
            f"Image (*.{ext});;PNG Image (*.png);;JPEG Image (*.jpg);;BMP Image (*.bmp);;TIFF Image (*.tiff)"
        )
        
        if save_path:
            self._save_image(self.current_frame_image, save_path)
            
            # Update info
            file_size_kb = os.path.getsize(save_path) / 1024.0
            h, w, _ = self.current_frame_image.shape
            
            self.lbl_img_res.setText(f"Resolution: {w}x{h}")
            self.lbl_img_time.setText(f"Timestamp: {format_time(self.current_frame_ms)}")
            self.lbl_img_frame.setText(f"Frame: {self.processor.ms_to_frame(self.current_frame_ms)}")
            self.lbl_img_size.setText(f"File Size: {file_size_kb:.2f} KB")
            
            self.statusBar.showMessage(f"Frame saved to {save_path} ({file_size_kb:.1f} KB)")

    def _copy_to_clipboard(self):
        if self.current_frame_image is None:
            QMessageBox.warning(self, "Warning", "No video loaded or frame selected.")
            return
            
        h, w, ch = self.current_frame_image.shape
        bytes_per_line = ch * w
        # The numpy array is RGB888. We need to keep a reference to data to prevent a crash
        # or just copy it. QImage will create a copy if we use .copy()
        q_img = QImage(self.current_frame_image.data, w, h, bytes_per_line, QImage.Format_RGB888).copy()
        
        clipboard = QGuiApplication.clipboard()
        clipboard.setImage(q_img)
        self.statusBar.showMessage("Frame copied to clipboard.")

    def _save_image(self, rgb_image, path):
        img = Image.fromarray(rgb_image)
        img.save(path)

    def _show_batch_dialog(self):
        if not self.processor.cap:
            QMessageBox.warning(self, "Warning", "Please load a video first.")
            return
            
        dialog = BatchDialog(self)
        if dialog.exec():
            timestamps = dialog.get_timestamps()
            output_dir = dialog.output_dir
            
            if not output_dir:
                QMessageBox.warning(self, "Warning", "No output directory selected.")
                return
                
            self._process_batch(timestamps, output_dir)
            
    def _process_batch(self, timestamps, output_dir):
        self.statusBar.showMessage("Batch extraction started...")
        count = 0
        original_ms = self.current_frame_ms
        
        for idx, ts in enumerate(timestamps):
            try:
                if ":" in ts:
                    ms = parse_time(ts)
                else:
                    ms = float(ts) * 1000
                    
                frame_img = self.processor.get_frame_at_ms(ms)
                if frame_img is not None:
                    filename = os.path.join(output_dir, f"frame_{idx+1:03d}.png")
                    self._save_image(frame_img, filename)
                    count += 1
            except Exception as e:
                print(f"Error extracting timestamp {ts}: {e}")
                
        self._seek_to_ms(original_ms)
        self.statusBar.showMessage(f"Batch extraction complete. {count} frames saved.")
        QMessageBox.information(self, "Batch Complete", f"Successfully extracted {count} frames.")
