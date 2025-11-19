"""
Layer 1: Data Acquisition - Camera Interface
Supports IP cameras, mobile cameras, and extensible sources.
"""
from abc import ABC, abstractmethod
from typing import Optional, Generator, Dict, Any
import cv2
import numpy as np
from datetime import datetime
from uuid import UUID
import logging

from shared.models import CameraSource, VideoFrame, CameraType
from shared.utils import setup_logging


logger = setup_logging(__name__)


class CameraInterface(ABC):
    """Abstract base class for camera interfaces"""

    def __init__(self, camera_source: CameraSource):
        self.camera_source = camera_source
        self.is_active = False
        self.frame_count = 0

    @abstractmethod
    def connect(self) -> bool:
        """Establish connection to camera"""
        pass

    @abstractmethod
    def disconnect(self):
        """Close connection to camera"""
        pass

    @abstractmethod
    def get_frame(self) -> Optional[VideoFrame]:
        """Get single frame from camera"""
        pass

    @abstractmethod
    def stream_frames(self) -> Generator[VideoFrame, None, None]:
        """Stream frames from camera"""
        pass

    def is_connected(self) -> bool:
        """Check if camera is connected"""
        return self.is_active


class IPCamera(CameraInterface):
    """IP Camera interface supporting RTSP/ONVIF"""

    def __init__(self, camera_source: CameraSource):
        super().__init__(camera_source)
        self.capture = None
        self.rtsp_url = camera_source.url

    def connect(self) -> bool:
        """Connect to IP camera via RTSP"""
        try:
            logger.info(f"Connecting to IP camera: {self.camera_source.name}")

            # Add credentials to RTSP URL if provided
            if self.camera_source.credentials:
                username = self.camera_source.credentials.get('username')
                password = self.camera_source.credentials.get('password')
                if username and password:
                    # Format: rtsp://username:password@host:port/path
                    self.rtsp_url = self.rtsp_url.replace(
                        'rtsp://',
                        f'rtsp://{username}:{password}@'
                    )

            self.capture = cv2.VideoCapture(self.rtsp_url)

            if not self.capture.isOpened():
                logger.error(f"Failed to open RTSP stream: {self.rtsp_url}")
                return False

            self.is_active = True
            logger.info(f"Successfully connected to {self.camera_source.name}")
            return True

        except Exception as e:
            logger.error(f"Error connecting to IP camera: {e}")
            return False

    def disconnect(self):
        """Disconnect from IP camera"""
        if self.capture:
            self.capture.release()
            self.is_active = False
            logger.info(f"Disconnected from {self.camera_source.name}")

    def get_frame(self) -> Optional[VideoFrame]:
        """Capture single frame from IP camera"""
        if not self.is_active or not self.capture:
            return None

        ret, frame = self.capture.read()

        if not ret:
            logger.warning(f"Failed to read frame from {self.camera_source.name}")
            return None

        self.frame_count += 1

        # Convert frame to JPEG bytes
        _, buffer = cv2.imencode('.jpg', frame)
        image_data = buffer.tobytes()

        return VideoFrame(
            camera_id=self.camera_source.id,
            timestamp=datetime.utcnow(),
            frame_number=self.frame_count,
            image_data=image_data,
            width=frame.shape[1],
            height=frame.shape[0],
            format="jpeg"
        )

    def stream_frames(self) -> Generator[VideoFrame, None, None]:
        """Stream frames continuously from IP camera"""
        while self.is_active:
            frame = self.get_frame()
            if frame:
                yield frame


class MobileCamera(CameraInterface):
    """Mobile camera interface (iOS/Android via API)"""

    def __init__(self, camera_source: CameraSource):
        super().__init__(camera_source)
        self.api_endpoint = camera_source.url
        self.device_id = camera_source.metadata.get('device_id')

    def connect(self) -> bool:
        """Establish connection to mobile camera API"""
        try:
            logger.info(f"Connecting to mobile camera: {self.camera_source.name}")

            # In production, this would establish WebSocket or HTTP connection
            # to mobile app API endpoint
            self.is_active = True
            logger.info(f"Successfully connected to mobile camera {self.device_id}")
            return True

        except Exception as e:
            logger.error(f"Error connecting to mobile camera: {e}")
            return False

    def disconnect(self):
        """Disconnect from mobile camera"""
        self.is_active = False
        logger.info(f"Disconnected from mobile camera {self.device_id}")

    def get_frame(self) -> Optional[VideoFrame]:
        """Receive frame from mobile camera"""
        if not self.is_active:
            return None

        # In production, this would fetch frame from mobile app via API
        # For prototype, return placeholder
        logger.debug(f"Fetching frame from mobile camera {self.device_id}")

        self.frame_count += 1

        return VideoFrame(
            camera_id=self.camera_source.id,
            timestamp=datetime.utcnow(),
            frame_number=self.frame_count,
            width=1920,
            height=1080,
            format="jpeg",
            metadata={'source': 'mobile', 'device_id': self.device_id}
        )

    def stream_frames(self) -> Generator[VideoFrame, None, None]:
        """Stream frames from mobile camera"""
        while self.is_active:
            frame = self.get_frame()
            if frame:
                yield frame


class WebcamCamera(CameraInterface):
    """Webcam camera interface for testing"""

    def __init__(self, camera_source: CameraSource):
        super().__init__(camera_source)
        self.capture = None
        self.device_index = camera_source.metadata.get('device_index', 0)

    def connect(self) -> bool:
        """Connect to webcam"""
        try:
            logger.info(f"Connecting to webcam: {self.camera_source.name}")
            self.capture = cv2.VideoCapture(self.device_index)

            if not self.capture.isOpened():
                logger.error(f"Failed to open webcam {self.device_index}")
                return False

            self.is_active = True
            logger.info(f"Successfully connected to webcam")
            return True

        except Exception as e:
            logger.error(f"Error connecting to webcam: {e}")
            return False

    def disconnect(self):
        """Disconnect from webcam"""
        if self.capture:
            self.capture.release()
            self.is_active = False
            logger.info("Disconnected from webcam")

    def get_frame(self) -> Optional[VideoFrame]:
        """Capture frame from webcam"""
        if not self.is_active or not self.capture:
            return None

        ret, frame = self.capture.read()

        if not ret:
            logger.warning("Failed to read frame from webcam")
            return None

        self.frame_count += 1

        _, buffer = cv2.imencode('.jpg', frame)
        image_data = buffer.tobytes()

        return VideoFrame(
            camera_id=self.camera_source.id,
            timestamp=datetime.utcnow(),
            frame_number=self.frame_count,
            image_data=image_data,
            width=frame.shape[1],
            height=frame.shape[0],
            format="jpeg"
        )

    def stream_frames(self) -> Generator[VideoFrame, None, None]:
        """Stream frames from webcam"""
        while self.is_active:
            frame = self.get_frame()
            if frame:
                yield frame


class VideoFileCamera(CameraInterface):
    """Video file interface for testing/replay"""

    def __init__(self, camera_source: CameraSource):
        super().__init__(camera_source)
        self.capture = None
        self.video_path = camera_source.url

    def connect(self) -> bool:
        """Open video file"""
        try:
            logger.info(f"Opening video file: {self.video_path}")
            self.capture = cv2.VideoCapture(self.video_path)

            if not self.capture.isOpened():
                logger.error(f"Failed to open video file: {self.video_path}")
                return False

            self.is_active = True
            logger.info(f"Successfully opened video file")
            return True

        except Exception as e:
            logger.error(f"Error opening video file: {e}")
            return False

    def disconnect(self):
        """Close video file"""
        if self.capture:
            self.capture.release()
            self.is_active = False
            logger.info("Closed video file")

    def get_frame(self) -> Optional[VideoFrame]:
        """Read frame from video file"""
        if not self.is_active or not self.capture:
            return None

        ret, frame = self.capture.read()

        if not ret:
            # End of video, loop back to start
            self.capture.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = self.capture.read()

            if not ret:
                return None

        self.frame_count += 1

        _, buffer = cv2.imencode('.jpg', frame)
        image_data = buffer.tobytes()

        return VideoFrame(
            camera_id=self.camera_source.id,
            timestamp=datetime.utcnow(),
            frame_number=self.frame_count,
            image_data=image_data,
            width=frame.shape[1],
            height=frame.shape[0],
            format="jpeg"
        )

    def stream_frames(self) -> Generator[VideoFrame, None, None]:
        """Stream frames from video file"""
        while self.is_active:
            frame = self.get_frame()
            if frame:
                yield frame


class CameraFactory:
    """Factory for creating camera interfaces"""

    @staticmethod
    def create_camera(camera_source: CameraSource) -> CameraInterface:
        """Create appropriate camera interface based on type"""
        camera_map = {
            CameraType.IP_CAMERA: IPCamera,
            CameraType.MOBILE_CAMERA: MobileCamera,
            CameraType.WEBCAM: WebcamCamera,
            CameraType.VIDEO_FILE: VideoFileCamera,
        }

        camera_class = camera_map.get(camera_source.type)

        if not camera_class:
            raise ValueError(f"Unsupported camera type: {camera_source.type}")

        return camera_class(camera_source)
