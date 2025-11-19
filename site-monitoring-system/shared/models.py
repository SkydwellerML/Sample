"""
Shared data models for the construction site monitoring system.
"""
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Dict, Optional, Any
from uuid import UUID, uuid4


# ============================================================================
# ENUMS
# ============================================================================

class CameraType(Enum):
    """Types of camera sources"""
    IP_CAMERA = "ip_camera"
    MOBILE_CAMERA = "mobile_camera"
    DRONE = "drone"
    WEBCAM = "webcam"
    VIDEO_FILE = "video_file"


class ConstructionPhase(Enum):
    """Construction project phases for progress monitoring"""
    SITE_PREPARATION = "site_preparation"
    PERMITS = "permits"
    FOUNDATION = "foundation"
    FRAMING = "framing"
    MEP = "mep"  # Mechanical, Electrical, Plumbing
    INSULATION_DRYWALL = "insulation_drywall"
    INTERIOR_FINISHES = "interior_finishes"
    EXTERIOR_FINISHES = "exterior_finishes"
    FINAL_INSPECTION = "final_inspection"


class OSHAFatalFour(Enum):
    """OSHA Fatal Four hazard categories"""
    FALLS = "falls"
    STRUCK_BY = "struck_by"
    CAUGHT_IN_BETWEEN = "caught_in_between"
    ELECTROCUTION = "electrocution"


class SafetyHazardType(Enum):
    """Extended safety hazard types"""
    # Fatal Four
    FALL_FROM_HEIGHT = "fall_from_height"
    STRUCK_BY_OBJECT = "struck_by_object"
    CAUGHT_IN_EQUIPMENT = "caught_in_equipment"
    ELECTRICAL_HAZARD = "electrical_hazard"

    # Additional hazards
    NO_PPE = "no_ppe"
    NO_HARD_HAT = "no_hard_hat"
    NO_SAFETY_VEST = "no_safety_vest"
    NO_SAFETY_HARNESS = "no_safety_harness"
    RESTRICTED_ZONE_ENTRY = "restricted_zone_entry"
    UNSAFE_BEHAVIOR = "unsafe_behavior"
    EQUIPMENT_MALFUNCTION = "equipment_malfunction"


class AlertSeverity(Enum):
    """Alert severity levels"""
    CRITICAL = "critical"  # Immediate danger
    HIGH = "high"          # Serious hazard
    MEDIUM = "medium"      # Potential risk
    LOW = "low"            # Advisory
    INFO = "info"          # Informational


class AlertStatus(Enum):
    """Alert lifecycle status"""
    PENDING = "pending"
    ACKNOWLEDGED = "acknowledged"
    INVESTIGATING = "investigating"
    RESOLVED = "resolved"
    FALSE_POSITIVE = "false_positive"


class NotificationChannel(Enum):
    """Notification delivery channels"""
    PUSH = "push"
    EMAIL = "email"
    SMS = "sms"
    WEBHOOK = "webhook"
    DASHBOARD = "dashboard"


class HITLFeedbackType(Enum):
    """Human-in-the-loop feedback types"""
    TRUE_POSITIVE = "true_positive"
    FALSE_POSITIVE = "false_positive"
    MISSED_DETECTION = "missed_detection"
    SEVERITY_ADJUSTMENT = "severity_adjustment"


# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class CameraSource:
    """Camera source configuration"""
    id: UUID = field(default_factory=uuid4)
    name: str = ""
    type: CameraType = CameraType.IP_CAMERA
    location: str = ""
    url: Optional[str] = None  # RTSP URL for IP cameras
    credentials: Optional[Dict[str, str]] = None
    position: Optional[Dict[str, float]] = None  # lat, lon, alt
    field_of_view: Optional[Dict[str, float]] = None  # azimuth, elevation, range
    active: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class VideoFrame:
    """Video frame with metadata"""
    id: UUID = field(default_factory=uuid4)
    camera_id: UUID = None
    timestamp: datetime = field(default_factory=datetime.utcnow)
    frame_number: int = 0
    image_data: Optional[bytes] = None  # Raw image bytes
    image_path: Optional[str] = None    # Path to stored image
    width: int = 0
    height: int = 0
    format: str = "jpeg"
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class BoundingBox:
    """Bounding box for detected objects"""
    x: float  # Top-left x (normalized 0-1)
    y: float  # Top-left y (normalized 0-1)
    width: float  # Width (normalized 0-1)
    height: float  # Height (normalized 0-1)
    confidence: float = 0.0

    def to_pixel_coords(self, img_width: int, img_height: int) -> Dict[str, int]:
        """Convert to pixel coordinates"""
        return {
            'x': int(self.x * img_width),
            'y': int(self.y * img_height),
            'width': int(self.width * img_width),
            'height': int(self.height * img_height)
        }


@dataclass
class Detection:
    """Generic object detection result"""
    id: UUID = field(default_factory=uuid4)
    frame_id: UUID = None
    class_name: str = ""
    confidence: float = 0.0
    bounding_box: Optional[BoundingBox] = None
    attributes: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class SafetyIncident:
    """Safety incident detection"""
    id: UUID = field(default_factory=uuid4)
    frame_id: UUID = None
    camera_id: UUID = None
    incident_type: SafetyHazardType = None
    fatal_four_category: Optional[OSHAFatalFour] = None
    severity: AlertSeverity = AlertSeverity.MEDIUM
    confidence: float = 0.0
    description: str = ""
    detections: List[Detection] = field(default_factory=list)
    location: Optional[Dict[str, float]] = None
    image_path: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ProgressDetection:
    """Construction progress detection"""
    id: UUID = field(default_factory=uuid4)
    frame_id: UUID = None
    camera_id: UUID = None
    phase: ConstructionPhase = None
    completion_percentage: float = 0.0
    confidence: float = 0.0
    detected_elements: List[str] = field(default_factory=list)
    comparison_baseline: Optional[UUID] = None  # Reference frame for comparison
    changes_detected: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Alert:
    """Alert generated from incidents"""
    id: UUID = field(default_factory=uuid4)
    incident_id: Optional[UUID] = None
    title: str = ""
    description: str = ""
    severity: AlertSeverity = AlertSeverity.MEDIUM
    status: AlertStatus = AlertStatus.PENDING
    channels: List[NotificationChannel] = field(default_factory=list)
    recipients: List[str] = field(default_factory=list)
    image_urls: List[str] = field(default_factory=list)
    suppress_until: Optional[datetime] = None  # For smart filtering
    confidence: float = 0.0
    created_at: datetime = field(default_factory=datetime.utcnow)
    acknowledged_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class HITLFeedback:
    """Human-in-the-loop feedback"""
    id: UUID = field(default_factory=uuid4)
    alert_id: UUID = None
    incident_id: Optional[UUID] = None
    feedback_type: HITLFeedbackType = None
    user_id: str = ""
    comments: str = ""
    corrected_severity: Optional[AlertSeverity] = None
    corrected_classification: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AnalyticsEvent:
    """Event for analytics tracking"""
    id: UUID = field(default_factory=uuid4)
    event_type: str = ""
    source: str = ""
    data: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    session_id: Optional[UUID] = None
    user_id: Optional[str] = None


@dataclass
class GamificationScore:
    """Gamification scoring for safety compliance"""
    user_id: str = ""
    team_id: Optional[str] = None
    safety_score: float = 0.0
    streak_days: int = 0
    incidents_prevented: int = 0
    compliance_rate: float = 0.0
    badges: List[str] = field(default_factory=list)
    level: int = 1
    points: int = 0
    last_updated: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ComplianceReport:
    """Compliance documentation report"""
    id: UUID = field(default_factory=uuid4)
    project_id: str = ""
    report_type: str = "daily"  # daily, weekly, monthly, incident
    period_start: datetime = None
    period_end: datetime = None
    total_incidents: int = 0
    incidents_by_type: Dict[str, int] = field(default_factory=dict)
    safety_score: float = 0.0
    recommendations: List[str] = field(default_factory=list)
    generated_at: datetime = field(default_factory=datetime.utcnow)
    generated_by: str = "system"
    document_path: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
