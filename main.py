import sys
from PySide6.QtWidgets import QApplication
from gui.main_window import MainWindow

def main():
    app = QApplication(sys.argv)
    
    # Set modern style
    app.setStyle("Fusion")
    
    # Apply basic dark theme
    dark_stylesheet = """
    QMainWindow {
        background-color: #2b2b2b;
    }
    QWidget {
        color: #e0e0e0;
        background-color: #2b2b2b;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    QGroupBox {
        border: 1px solid #555555;
        border-radius: 4px;
        margin-top: 1ex;
        font-weight: bold;
    }
    QGroupBox::title {
        subcontrol-origin: margin;
        subcontrol-position: top center;
        padding: 0 3px;
    }
    QPushButton {
        background-color: #3c3f41;
        border: 1px solid #555555;
        border-radius: 4px;
        padding: 5px 15px;
        min-height: 25px;
    }
    QPushButton:hover {
        background-color: #4b4e50;
    }
    QPushButton:pressed {
        background-color: #2b2b2b;
    }
    QLineEdit {
        background-color: #3c3f41;
        border: 1px solid #555555;
        border-radius: 3px;
        padding: 3px;
        color: #e0e0e0;
    }
    QSlider::groove:horizontal {
        border: 1px solid #999999;
        height: 8px;
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #B1B1B1, stop:1 #c4c4c4);
        margin: 2px 0;
        border-radius: 4px;
    }
    QSlider::handle:horizontal {
        background: #4a90e2;
        border: 1px solid #2e5b8e;
        width: 14px;
        margin: -4px 0;
        border-radius: 7px;
    }
    QTextEdit {
        background-color: #3c3f41;
        border: 1px solid #555555;
        color: #e0e0e0;
    }
    QGraphicsView {
        border: 1px solid #555555;
        background-color: #1e1e1e;
    }
    QStatusBar {
        background-color: #1e1e1e;
        color: #e0e0e0;
    }
    QMenuBar {
        background-color: #2b2b2b;
        color: #e0e0e0;
    }
    QMenuBar::item:selected {
        background-color: #3c3f41;
    }
    QMenu {
        background-color: #2b2b2b;
        color: #e0e0e0;
        border: 1px solid #555555;
    }
    QMenu::item:selected {
        background-color: #3c3f41;
    }
    """
    app.setStyleSheet(dark_stylesheet)
    
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
