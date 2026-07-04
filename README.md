# Video Frame Extractor

A professional, modern, and user-friendly desktop application built with Python and PySide6 to accurately extract high-quality image frames from videos.

![GUI of App](video_frame_extractor.png)

## Features

- **Format Support:** MP4, AVI, MOV, MKV, WMV, WEBM
- **Video Preview:** Smooth scaling, zooming, panning
- **Interactive Timeline:** Seekbar, precision controls
- **Precise Selection:** Seek by Frame, Seconds, or HH:MM:SS.mmm
- **Frame Extraction:** Original quality frame saving in PNG, JPG, BMP, TIFF
- **Batch Extraction:** Extract multiple timestamps at once
- **Dark Mode:** Modern, comfortable UI

## Requirements

- Python 3.12+
- PySide6
- OpenCV (`cv2`)
- Pillow
- NumPy

## Installation

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the application:
   ```bash
   python main.py
   ```

## Packaging to Executable (Windows)

To package the application into a standalone executable (no Python required for users):

1. Install PyInstaller:
   ```bash
   pip install pyinstaller
   ```
2. Build the executable:
   ```bash
   pyinstaller --noconfirm --onedir --windowed --name "VideoFrameExtractor" "main.py"
   ```
3. The executable will be available in the `dist/VideoFrameExtractor/` directory. You can distribute this folder to users.
