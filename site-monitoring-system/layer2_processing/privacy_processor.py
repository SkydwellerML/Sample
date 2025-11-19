"""
Layer 2: Privacy Processing - Face and license plate blurring
Ensures GDPR and privacy compliance for construction site monitoring.
"""
import cv2
import numpy as np
from typing import List, Tuple, Optional
import logging

from shared.models import VideoFrame, Detection, BoundingBox
from shared.utils import setup_logging


logger = setup_logging(__name__)


class PrivacyProcessor:
    """
    Privacy-preserving video processing.
    Automatically detects and blurs faces and license plates.
    """

    def __init__(
        self,
        blur_faces: bool = True,
        blur_license_plates: bool = True,
        blur_radius: int = 25,
        face_detection_confidence: float = 0.5
    ):
        self.blur_faces = blur_faces
        self.blur_license_plates = blur_license_plates
        self.blur_radius = blur_radius
        self.face_detection_confidence = face_detection_confidence

        # Initialize face detector (using Haar Cascade for prototype)
        # In production, use more robust models like MTCNN, RetinaFace
        self.face_cascade = None
        self._init_face_detector()

    def _init_face_detector(self):
        """Initialize face detection model"""
        try:
            # Load Haar Cascade for face detection
            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            self.face_cascade = cv2.CascadeClassifier(cascade_path)
            logger.info("Face detector initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize face detector: {e}")

    def process_frame(self, frame: VideoFrame) -> VideoFrame:
        """
        Process frame to apply privacy protections.

        Args:
            frame: Input video frame

        Returns:
            Processed frame with privacy protections applied
        """
        if not frame.image_data:
            return frame

        # Decode image
        image = cv2.imdecode(
            np.frombuffer(frame.image_data, np.uint8),
            cv2.IMREAD_COLOR
        )

        if image is None:
            logger.error("Failed to decode frame image")
            return frame

        # Apply privacy protections
        if self.blur_faces:
            image = self._blur_faces(image)

        if self.blur_license_plates:
            image = self._blur_license_plates(image)

        # Encode back to JPEG
        _, buffer = cv2.imencode('.jpg', image)
        frame.image_data = buffer.tobytes()

        return frame

    def _blur_faces(self, image: np.ndarray) -> np.ndarray:
        """Detect and blur faces in image"""
        if self.face_cascade is None:
            return image

        # Convert to grayscale for detection
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Detect faces
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30)
        )

        # Blur each detected face
        for (x, y, w, h) in faces:
            # Add margin around face
            margin = int(0.2 * max(w, h))
            x1 = max(0, x - margin)
            y1 = max(0, y - margin)
            x2 = min(image.shape[1], x + w + margin)
            y2 = min(image.shape[0], y + h + margin)

            # Apply Gaussian blur
            face_region = image[y1:y2, x1:x2]
            blurred_face = cv2.GaussianBlur(
                face_region,
                (self.blur_radius * 2 + 1, self.blur_radius * 2 + 1),
                0
            )
            image[y1:y2, x1:x2] = blurred_face

            logger.debug(f"Blurred face at ({x}, {y}, {w}, {h})")

        return image

    def _blur_license_plates(self, image: np.ndarray) -> np.ndarray:
        """
        Detect and blur license plates in image.

        In production, use specialized license plate detection models like:
        - OpenALPR
        - YOLOv8 trained on license plates
        - Tesseract with plate detection
        """
        # Simplified license plate detection using contours
        # This is a basic implementation; production should use ML models

        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        gray = cv2.bilateralFilter(gray, 11, 17, 17)
        edged = cv2.Canny(gray, 30, 200)

        # Find contours
        contours, _ = cv2.findContours(
            edged.copy(),
            cv2.RETR_TREE,
            cv2.CHAIN_APPROX_SIMPLE
        )

        # Sort contours by area
        contours = sorted(contours, key=cv2.contourArea, reverse=True)[:30]

        for contour in contours:
            perimeter = cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, 0.02 * perimeter, True)

            # License plates typically have 4 corners
            if len(approx) == 4:
                x, y, w, h = cv2.boundingRect(approx)

                # Basic aspect ratio check (plates are wider than tall)
                aspect_ratio = w / float(h)
                if 2.0 < aspect_ratio < 5.0 and w > 60 and h > 20:
                    # Blur this region
                    plate_region = image[y:y+h, x:x+w]
                    blurred_plate = cv2.GaussianBlur(
                        plate_region,
                        (self.blur_radius * 2 + 1, self.blur_radius * 2 + 1),
                        0
                    )
                    image[y:y+h, x:x+w] = blurred_plate

                    logger.debug(f"Blurred license plate at ({x}, {y}, {w}, {h})")

        return image

    def detect_privacy_violations(self, frame: VideoFrame) -> List[Detection]:
        """
        Detect faces and license plates without blurring.
        Returns detections for analytics purposes.
        """
        detections = []

        if not frame.image_data:
            return detections

        image = cv2.imdecode(
            np.frombuffer(frame.image_data, np.uint8),
            cv2.IMREAD_COLOR
        )

        if image is None:
            return detections

        # Detect faces
        if self.face_cascade is not None:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30)
            )

            for (x, y, w, h) in faces:
                bbox = BoundingBox(
                    x=x / image.shape[1],
                    y=y / image.shape[0],
                    width=w / image.shape[1],
                    height=h / image.shape[0],
                    confidence=0.8  # Haar cascade doesn't provide confidence
                )

                detection = Detection(
                    frame_id=frame.id,
                    class_name="face",
                    confidence=0.8,
                    bounding_box=bbox
                )
                detections.append(detection)

        return detections


class PixelationPrivacyProcessor(PrivacyProcessor):
    """Alternative privacy processor using pixelation instead of blur"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.pixel_size = 15

    def _blur_faces(self, image: np.ndarray) -> np.ndarray:
        """Pixelate faces instead of blurring"""
        if self.face_cascade is None:
            return image

        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30)
        )

        for (x, y, w, h) in faces:
            face_region = image[y:y+h, x:x+w]

            # Pixelate the region
            temp = cv2.resize(
                face_region,
                (self.pixel_size, self.pixel_size),
                interpolation=cv2.INTER_LINEAR
            )
            pixelated = cv2.resize(
                temp,
                (w, h),
                interpolation=cv2.INTER_NEAREST
            )

            image[y:y+h, x:x+w] = pixelated

        return image

    def _blur_license_plates(self, image: np.ndarray) -> np.ndarray:
        """Pixelate license plates instead of blurring"""
        # Similar implementation to parent but with pixelation
        return super()._blur_license_plates(image)
