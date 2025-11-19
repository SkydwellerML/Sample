"""
Camera Manager - Manages multiple camera sources and frame distribution
"""
from typing import List, Dict, Optional, Callable
from uuid import UUID
import threading
import queue
import time
from datetime import datetime

from shared.models import CameraSource, VideoFrame
from shared.utils import setup_logging
from layer1_acquisition.camera_interface import CameraFactory, CameraInterface


logger = setup_logging(__name__)


class CameraManager:
    """Manages multiple camera sources and distributes frames"""

    def __init__(self, max_concurrent_cameras: int = 10):
        self.cameras: Dict[UUID, CameraInterface] = {}
        self.camera_threads: Dict[UUID, threading.Thread] = {}
        self.frame_queues: Dict[UUID, queue.Queue] = {}
        self.max_concurrent = max_concurrent_cameras
        self.is_running = False
        self.frame_callbacks: List[Callable[[VideoFrame], None]] = []

    def add_camera(self, camera_source: CameraSource) -> bool:
        """Add a camera source to the manager"""
        if len(self.cameras) >= self.max_concurrent:
            logger.warning(f"Maximum concurrent cameras ({self.max_concurrent}) reached")
            return False

        try:
            camera = CameraFactory.create_camera(camera_source)
            self.cameras[camera_source.id] = camera
            self.frame_queues[camera_source.id] = queue.Queue(maxsize=100)

            logger.info(f"Added camera: {camera_source.name} ({camera_source.type.value})")
            return True

        except Exception as e:
            logger.error(f"Failed to add camera {camera_source.name}: {e}")
            return False

    def remove_camera(self, camera_id: UUID) -> bool:
        """Remove a camera source"""
        if camera_id not in self.cameras:
            logger.warning(f"Camera {camera_id} not found")
            return False

        try:
            # Stop camera thread if running
            self.stop_camera(camera_id)

            # Disconnect and remove camera
            camera = self.cameras[camera_id]
            camera.disconnect()

            del self.cameras[camera_id]
            del self.frame_queues[camera_id]

            logger.info(f"Removed camera {camera_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to remove camera {camera_id}: {e}")
            return False

    def start_camera(self, camera_id: UUID) -> bool:
        """Start capturing from a camera"""
        if camera_id not in self.cameras:
            logger.warning(f"Camera {camera_id} not found")
            return False

        camera = self.cameras[camera_id]

        if not camera.connect():
            logger.error(f"Failed to connect camera {camera_id}")
            return False

        # Start camera thread
        thread = threading.Thread(
            target=self._camera_capture_loop,
            args=(camera_id,),
            daemon=True
        )
        thread.start()
        self.camera_threads[camera_id] = thread

        logger.info(f"Started camera {camera_id}")
        return True

    def stop_camera(self, camera_id: UUID):
        """Stop capturing from a camera"""
        if camera_id not in self.cameras:
            return

        camera = self.cameras[camera_id]
        camera.disconnect()

        # Wait for thread to finish
        if camera_id in self.camera_threads:
            thread = self.camera_threads[camera_id]
            thread.join(timeout=5)
            del self.camera_threads[camera_id]

        logger.info(f"Stopped camera {camera_id}")

    def start_all(self):
        """Start all cameras"""
        self.is_running = True

        for camera_id in self.cameras:
            self.start_camera(camera_id)

        logger.info(f"Started all cameras ({len(self.cameras)} total)")

    def stop_all(self):
        """Stop all cameras"""
        self.is_running = False

        for camera_id in list(self.cameras.keys()):
            self.stop_camera(camera_id)

        logger.info("Stopped all cameras")

    def register_frame_callback(self, callback: Callable[[VideoFrame], None]):
        """Register a callback to be called when frames are captured"""
        self.frame_callbacks.append(callback)

    def _camera_capture_loop(self, camera_id: UUID):
        """Main capture loop for a camera (runs in thread)"""
        camera = self.cameras.get(camera_id)

        if not camera:
            return

        logger.info(f"Starting capture loop for camera {camera_id}")

        while camera.is_connected() and self.is_running:
            try:
                frame = camera.get_frame()

                if frame:
                    # Add to queue
                    try:
                        self.frame_queues[camera_id].put_nowait(frame)
                    except queue.Full:
                        # Queue full, drop oldest frame
                        try:
                            self.frame_queues[camera_id].get_nowait()
                            self.frame_queues[camera_id].put_nowait(frame)
                        except:
                            pass

                    # Call registered callbacks
                    for callback in self.frame_callbacks:
                        try:
                            callback(frame)
                        except Exception as e:
                            logger.error(f"Frame callback error: {e}")

                # Small delay to control frame rate
                time.sleep(0.2)  # ~5 FPS

            except Exception as e:
                logger.error(f"Error in capture loop for camera {camera_id}: {e}")
                break

        logger.info(f"Capture loop ended for camera {camera_id}")

    def get_frame(self, camera_id: UUID, timeout: float = 1.0) -> Optional[VideoFrame]:
        """Get latest frame from a camera's queue"""
        if camera_id not in self.frame_queues:
            return None

        try:
            return self.frame_queues[camera_id].get(timeout=timeout)
        except queue.Empty:
            return None

    def get_camera_status(self, camera_id: UUID) -> Dict:
        """Get status of a camera"""
        if camera_id not in self.cameras:
            return {'error': 'Camera not found'}

        camera = self.cameras[camera_id]

        return {
            'camera_id': str(camera_id),
            'name': camera.camera_source.name,
            'type': camera.camera_source.type.value,
            'connected': camera.is_connected(),
            'frames_captured': camera.frame_count,
            'queue_size': self.frame_queues[camera_id].qsize()
        }

    def get_all_camera_status(self) -> List[Dict]:
        """Get status of all cameras"""
        return [
            self.get_camera_status(camera_id)
            for camera_id in self.cameras
        ]

    def health_check(self) -> Dict:
        """Perform health check on all cameras"""
        total_cameras = len(self.cameras)
        connected_cameras = sum(
            1 for camera in self.cameras.values()
            if camera.is_connected()
        )

        return {
            'timestamp': datetime.utcnow().isoformat(),
            'total_cameras': total_cameras,
            'connected_cameras': connected_cameras,
            'disconnected_cameras': total_cameras - connected_cameras,
            'is_running': self.is_running,
            'cameras': self.get_all_camera_status()
        }
