import cv2
import numpy as np

class VideoProcessor:
    """Handles video file reading, frame extraction and metadata parsing using OpenCV."""
    
    def __init__(self):
        self.cap = None
        self.file_path = ""
        self.fps = 0.0
        self.total_frames = 0
        self.duration_ms = 0.0
        self.width = 0
        self.height = 0
        self.codec = ""
        
    def load_video(self, file_path: str) -> bool:
        """Loads a video file and retrieves its metadata."""
        if self.cap:
            self.cap.release()
            
        self.file_path = file_path
        # Use FFmpeg backend for better accuracy
        self.cap = cv2.VideoCapture(file_path, cv2.CAP_FFMPEG)
        
        if not self.cap.isOpened():
            return False
            
        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if self.fps > 0:
            self.duration_ms = (self.total_frames / self.fps) * 1000
        else:
            self.duration_ms = 0
            
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        # Get codec as string
        fourcc = int(self.cap.get(cv2.CAP_PROP_FOURCC))
        try:
            self.codec = "".join([chr((fourcc >> 8 * i) & 0xFF) for i in range(4)])
        except Exception:
            self.codec = "Unknown"
            
        return True
        
    def get_frame_at_ms(self, ms: float) -> np.ndarray:
        """Seek to a specific millisecond timestamp and extract the frame."""
        if not self.cap or not self.cap.isOpened():
            return None
            
        self.cap.set(cv2.CAP_PROP_POS_MSEC, ms)
        ret, frame = self.cap.read()
        if ret:
            # Convert BGR to RGB for UI and Pillow
            return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        return None
        
    def get_frame_at_index(self, frame_idx: int) -> np.ndarray:
        """Seek to a specific frame number and extract the frame."""
        if not self.cap or not self.cap.isOpened():
            return None
            
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ret, frame = self.cap.read()
        if ret:
            return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        return None
        
    def ms_to_frame(self, ms: float) -> int:
        if self.fps > 0:
            return int((ms / 1000.0) * self.fps)
        return 0
        
    def frame_to_ms(self, frame: int) -> float:
        if self.fps > 0:
            return (frame / self.fps) * 1000.0
        return 0.0

    def release(self):
        if self.cap:
            self.cap.release()
            self.cap = None
