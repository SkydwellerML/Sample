"""
Shared utility functions for the monitoring system.
"""
import hashlib
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import yaml
import json


def setup_logging(name: str, level: str = "INFO") -> logging.Logger:
    """Setup structured logging"""
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))

    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger


def load_config(config_path: str) -> Dict[str, Any]:
    """Load YAML configuration file"""
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def save_config(config: Dict[str, Any], config_path: str):
    """Save configuration to YAML file"""
    with open(config_path, 'w') as f:
        yaml.dump(config, f, default_flow_style=False)


def generate_hash(data: bytes) -> str:
    """Generate SHA-256 hash of data"""
    return hashlib.sha256(data).hexdigest()


def calculate_iou(box1: Dict, box2: Dict) -> float:
    """
    Calculate Intersection over Union (IoU) for two bounding boxes.

    Args:
        box1, box2: Dicts with keys 'x', 'y', 'width', 'height' (normalized 0-1)

    Returns:
        IoU value between 0 and 1
    """
    x1_min = box1['x']
    y1_min = box1['y']
    x1_max = box1['x'] + box1['width']
    y1_max = box1['y'] + box1['height']

    x2_min = box2['x']
    y2_min = box2['y']
    x2_max = box2['x'] + box2['width']
    y2_max = box2['y'] + box2['height']

    # Calculate intersection
    x_inter_min = max(x1_min, x2_min)
    y_inter_min = max(y1_min, y2_min)
    x_inter_max = min(x1_max, x2_max)
    y_inter_max = min(y1_max, y2_max)

    if x_inter_max < x_inter_min or y_inter_max < y_inter_min:
        return 0.0

    intersection = (x_inter_max - x_inter_min) * (y_inter_max - y_inter_min)

    # Calculate union
    area1 = box1['width'] * box1['height']
    area2 = box2['width'] * box2['height']
    union = area1 + area2 - intersection

    return intersection / union if union > 0 else 0.0


def is_within_timewindow(
    timestamp: datetime,
    window_start: Optional[datetime] = None,
    window_end: Optional[datetime] = None
) -> bool:
    """Check if timestamp is within time window"""
    if window_start and timestamp < window_start:
        return False
    if window_end and timestamp > window_end:
        return False
    return True


def calculate_confidence_score(
    detection_confidence: float,
    tracking_confidence: float = 1.0,
    temporal_consistency: float = 1.0
) -> float:
    """
    Calculate overall confidence score combining multiple factors.

    Args:
        detection_confidence: Confidence from object detection
        tracking_confidence: Confidence from object tracking
        temporal_consistency: Consistency across frames

    Returns:
        Combined confidence score (0-1)
    """
    return (detection_confidence * 0.5 +
            tracking_confidence * 0.3 +
            temporal_consistency * 0.2)


def should_suppress_alert(
    alert_type: str,
    last_alert_time: Optional[datetime],
    suppression_window_minutes: int = 30
) -> bool:
    """
    Check if alert should be suppressed to prevent fatigue.

    Args:
        alert_type: Type of alert
        last_alert_time: Time of last similar alert
        suppression_window_minutes: Suppression window in minutes

    Returns:
        True if alert should be suppressed
    """
    if last_alert_time is None:
        return False

    time_since_last = datetime.utcnow() - last_alert_time
    suppression_window = timedelta(minutes=suppression_window_minutes)

    return time_since_last < suppression_window


def format_incident_description(
    incident_type: str,
    location: Optional[str] = None,
    confidence: float = 0.0,
    additional_info: Optional[Dict[str, Any]] = None
) -> str:
    """Format human-readable incident description"""
    desc = f"{incident_type.replace('_', ' ').title()} detected"

    if location:
        desc += f" at {location}"

    if confidence > 0:
        desc += f" (confidence: {confidence:.1%})"

    if additional_info:
        details = ", ".join([f"{k}: {v}" for k, v in additional_info.items()])
        desc += f". Details: {details}"

    return desc


class ConfigManager:
    """Centralized configuration management"""

    def __init__(self, config_path: str = "config/config.yaml"):
        self.config_path = config_path
        self._config = None
        self.load()

    def load(self):
        """Load configuration from file"""
        try:
            self._config = load_config(self.config_path)
        except FileNotFoundError:
            self._config = self._get_default_config()

    def save(self):
        """Save configuration to file"""
        save_config(self._config, self.config_path)

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value with dot notation support"""
        keys = key.split('.')
        value = self._config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def set(self, key: str, value: Any):
        """Set configuration value with dot notation support"""
        keys = key.split('.')
        config = self._config

        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]

        config[keys[-1]] = value

    @staticmethod
    def _get_default_config() -> Dict[str, Any]:
        """Get default configuration"""
        return {
            "system": {
                "name": "Construction Site Monitor",
                "version": "1.0.0",
                "log_level": "INFO"
            },
            "cameras": {
                "max_concurrent": 10,
                "frame_rate": 5,
                "resolution": [1920, 1080]
            },
            "processing": {
                "privacy": {
                    "blur_faces": True,
                    "blur_license_plates": True,
                    "blur_radius": 25
                },
                "detection": {
                    "confidence_threshold": 0.5,
                    "nms_threshold": 0.4
                }
            },
            "alerting": {
                "channels": ["email", "push"],
                "suppression_window_minutes": 30,
                "critical_immediate": True
            },
            "analytics": {
                "data_retention_days": 90,
                "batch_size": 100
            }
        }
