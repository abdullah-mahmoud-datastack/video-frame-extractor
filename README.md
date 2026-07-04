# 🎬 Video Frame Extractor

A modern desktop application built with Python for precise video frame extraction using OpenCV and FFmpeg.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![PySide6](https://img.shields.io/badge/PySide6-6.x-green)
![OpenCV](https://img.shields.io/badge/OpenCV-4.x-red)
![License](https://img.shields.io/badge/License-MIT-yellow)

![GUI of App](video_frame_extractor.png)

## Project Overview

Video Frame Extractor is a professional desktop application designed for extracting high-quality frames from videos with frame-level precision.

The application combines OpenCV, FFmpeg, and PySide6 to provide an intuitive interface featuring interactive timeline navigation, scene detection, thumbnail previews, batch extraction, and configurable export options.

## Features

- Video timeline with interactive navigation
- Precise frame extraction
- FFmpeg frame-accurate mode
- OpenCV fast extraction mode
- Filmstrip thumbnail preview
- Automatic scene detection
- Drag & Drop video loading
- Batch frame extraction
- Image comparison workspace
- Bookmarks and favorite timestamps
- Metadata export (CSV / JSON)
- Custom filename templates
- Clipboard support
- Recent files history
- GPU hardware acceleration (optional)
- Cross-platform support

## Screenshots

- **Main Window**: `assets/screenshots/main-window.png`
- **Timeline**: `assets/screenshots/timeline.png`
- **Scene Detection**: `assets/screenshots/scene-detection.png`
- **Comparison Tool**: `assets/screenshots/comparison.png`
- **Settings Panel**: `assets/screenshots/settings.png`

## Built With

- Python 3.12
- PySide6
- OpenCV
- FFmpeg
- Pillow
- NumPy

## Roadmap

- Video trimming
- OCR from extracted frames
- Object detection
- AI scene classification
- Face detection
- Subtitle extraction
- Video metadata editor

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
