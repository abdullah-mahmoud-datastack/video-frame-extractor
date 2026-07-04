from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTextEdit, 
                             QPushButton, QLabel, QFileDialog)

class BatchDialog(QDialog):
    """Dialog for extracting frames from a list of timestamps."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Batch Extraction")
        self.resize(400, 300)
        
        layout = QVBoxLayout(self)
        
        layout.addWidget(QLabel("Enter timestamps (seconds, or HH:MM:SS.mmm), one per line:"))
        self.text_edit = QTextEdit()
        layout.addWidget(self.text_edit)
        
        btn_layout = QHBoxLayout()
        self.btn_select_dir = QPushButton("Select Output Folder...")
        self.btn_extract = QPushButton("Extract")
        
        btn_layout.addWidget(self.btn_select_dir)
        btn_layout.addWidget(self.btn_extract)
        layout.addLayout(btn_layout)
        
        self.output_dir = ""
        self.btn_select_dir.clicked.connect(self._select_dir)
        self.btn_extract.clicked.connect(self.accept)
        
    def _select_dir(self):
        dir_path = QFileDialog.getExistingDirectory(self, "Select Output Folder")
        if dir_path:
            self.output_dir = dir_path
            self.btn_select_dir.setText(f"Folder: {self.output_dir}")
            
    def get_timestamps(self):
        lines = self.text_edit.toPlainText().split('\n')
        return [line.strip() for line in lines if line.strip()]
