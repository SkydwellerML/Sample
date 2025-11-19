"""
Layer 2: Safety Detection - OSHA Fatal Four incident detection
Detects: Falls, Struck-by, Caught-in/between, Electrocution hazards
Benchmarked against ViACT safety monitoring standards.
"""
import cv2
import numpy as np
from typing import List, Dict, Optional, Tuple
from datetime import datetime

from shared.models import (
    VideoFrame, SafetyIncident, Detection, BoundingBox,
    SafetyHazardType, OSHAFatalFour, AlertSeverity
)
from shared.utils import setup_logging


logger = setup_logging(__name__)


class SafetyDetector:
    """
    Detects OSHA Fatal Four safety hazards using computer vision.

    Fatal Four categories (60% of construction fatalities):
    1. Falls (36.5%) - from heights, scaffolding, ladders
    2. Struck-by (10.1%) - vehicles, falling objects
    3. Caught-in/between (2.5%) - equipment, machinery
    4. Electrocution (8.6%) - power lines, electrical equipment
    """

    def __init__(
        self,
        confidence_threshold: float = 0.5,
        enable_ppe_detection: bool = True,
        enable_zone_detection: bool = True
    ):
        self.confidence_threshold = confidence_threshold
        self.enable_ppe_detection = enable_ppe_detection
        self.enable_zone_detection = enable_zone_detection

        # In production, load trained models (YOLOv8, Faster R-CNN, etc.)
        self.models = self._load_models()

    def _load_models(self) -> Dict:
        """
        Load ML models for safety detection.

        Production models:
        - Person detection: YOLOv8
        - PPE detection: Custom trained model
        - Equipment detection: Custom trained model
        - Pose estimation: MediaPipe, OpenPose
        """
        logger.info("Loading safety detection models...")

        models = {
            'person_detector': None,  # YOLOv8 for person detection
            'ppe_detector': None,      # PPE detection model
            'equipment_detector': None, # Equipment detection
            'pose_estimator': None     # Pose estimation for fall detection
        }

        # For prototype, we'll simulate detections
        logger.info("Models loaded (prototype mode)")

        return models

    def detect_hazards(self, frame: VideoFrame) -> List[SafetyIncident]:
        """
        Detect all safety hazards in a video frame.

        Args:
            frame: Video frame to analyze

        Returns:
            List of detected safety incidents
        """
        incidents = []

        # Detect each Fatal Four category
        incidents.extend(self._detect_falls(frame))
        incidents.extend(self._detect_struck_by(frame))
        incidents.extend(self._detect_caught_in(frame))
        incidents.extend(self._detect_electrocution(frame))

        # Additional safety checks
        if self.enable_ppe_detection:
            incidents.extend(self._detect_ppe_violations(frame))

        if self.enable_zone_detection:
            incidents.extend(self._detect_zone_violations(frame))

        return incidents

    def _detect_falls(self, frame: VideoFrame) -> List[SafetyIncident]:
        """
        Detect fall hazards.

        Detection methods:
        - Workers near edges without fall protection
        - Workers on ladders without 3-point contact
        - Workers on scaffolding without guardrails
        - Workers above 6 feet without harness
        - Sudden downward motion detection
        """
        incidents = []

        # Simulated detection for prototype
        # In production, this would use:
        # 1. Person detection + pose estimation
        # 2. Height estimation from camera calibration
        # 3. Safety equipment detection (harness, guardrails)
        # 4. Optical flow for fall motion detection

        logger.debug("Analyzing frame for fall hazards")

        # Example simulated detection
        if np.random.random() < 0.05:  # 5% chance for demo
            incident = SafetyIncident(
                frame_id=frame.id,
                camera_id=frame.camera_id,
                incident_type=SafetyHazardType.FALL_FROM_HEIGHT,
                fatal_four_category=OSHAFatalFour.FALLS,
                severity=AlertSeverity.CRITICAL,
                confidence=0.85,
                description="Worker detected at height without fall protection",
                detections=[],
                metadata={
                    'height_estimate': '12 feet',
                    'fall_protection_detected': False,
                    'guardrails_present': False
                }
            )
            incidents.append(incident)

        return incidents

    def _detect_struck_by(self, frame: VideoFrame) -> List[SafetyIncident]:
        """
        Detect struck-by hazards.

        Detection methods:
        - Workers in vehicle/equipment paths
        - Falling objects above workers
        - Swinging loads near workers
        - Workers without high-visibility vests
        """
        incidents = []

        logger.debug("Analyzing frame for struck-by hazards")

        # In production:
        # 1. Detect vehicles and equipment
        # 2. Detect workers
        # 3. Calculate proximity and trajectories
        # 4. Detect overhead work and falling object risk
        # 5. Check for high-vis vest compliance

        if np.random.random() < 0.03:  # 3% chance for demo
            incident = SafetyIncident(
                frame_id=frame.id,
                camera_id=frame.camera_id,
                incident_type=SafetyHazardType.STRUCK_BY_OBJECT,
                fatal_four_category=OSHAFatalFour.STRUCK_BY,
                severity=AlertSeverity.HIGH,
                confidence=0.78,
                description="Worker in proximity to moving equipment",
                metadata={
                    'equipment_type': 'forklift',
                    'distance_to_worker': '8 feet',
                    'equipment_moving': True
                }
            )
            incidents.append(incident)

        return incidents

    def _detect_caught_in(self, frame: VideoFrame) -> List[SafetyIncident]:
        """
        Detect caught-in/between hazards.

        Detection methods:
        - Workers near operating machinery without guards
        - Workers in excavation trenches
        - Workers between equipment and structures
        - Unguarded moving parts
        """
        incidents = []

        logger.debug("Analyzing frame for caught-in hazards")

        # In production:
        # 1. Detect machinery and moving parts
        # 2. Detect workers
        # 3. Identify trench work
        # 4. Check for machine guards
        # 5. Analyze spatial relationships

        if np.random.random() < 0.02:  # 2% chance for demo
            incident = SafetyIncident(
                frame_id=frame.id,
                camera_id=frame.camera_id,
                incident_type=SafetyHazardType.CAUGHT_IN_EQUIPMENT,
                fatal_four_category=OSHAFatalFour.CAUGHT_IN_BETWEEN,
                severity=AlertSeverity.HIGH,
                confidence=0.72,
                description="Worker near operating machinery without proper guarding",
                metadata={
                    'machinery_type': 'excavator',
                    'guards_present': False,
                    'machinery_operating': True
                }
            )
            incidents.append(incident)

        return incidents

    def _detect_electrocution(self, frame: VideoFrame) -> List[SafetyIncident]:
        """
        Detect electrocution hazards.

        Detection methods:
        - Workers near power lines
        - Equipment near power lines
        - Exposed electrical components
        - Workers without electrical PPE
        - Water near electrical sources
        """
        incidents = []

        logger.debug("Analyzing frame for electrocution hazards")

        # In production:
        # 1. Detect power lines using line detection
        # 2. Detect electrical equipment
        # 3. Detect workers and equipment
        # 4. Calculate proximity to electrical sources
        # 5. Check for electrical PPE

        if np.random.random() < 0.02:  # 2% chance for demo
            incident = SafetyIncident(
                frame_id=frame.id,
                camera_id=frame.camera_id,
                incident_type=SafetyHazardType.ELECTRICAL_HAZARD,
                fatal_four_category=OSHAFatalFour.ELECTROCUTION,
                severity=AlertSeverity.CRITICAL,
                confidence=0.81,
                description="Equipment detected near overhead power lines",
                metadata={
                    'power_line_voltage': 'high voltage',
                    'distance_to_line': '6 feet',
                    'minimum_safe_distance': '10 feet'
                }
            )
            incidents.append(incident)

        return incidents

    def _detect_ppe_violations(self, frame: VideoFrame) -> List[SafetyIncident]:
        """
        Detect Personal Protective Equipment (PPE) violations.

        Required PPE:
        - Hard hat
        - Safety vest
        - Safety glasses
        - Gloves
        - Safety boots
        - Fall protection harness (when required)
        """
        incidents = []

        logger.debug("Analyzing frame for PPE violations")

        # In production:
        # 1. Detect persons
        # 2. Classify PPE for each person
        # 3. Check against required PPE for zone/activity

        if np.random.random() < 0.08:  # 8% chance for demo
            incident = SafetyIncident(
                frame_id=frame.id,
                camera_id=frame.camera_id,
                incident_type=SafetyHazardType.NO_HARD_HAT,
                fatal_four_category=None,  # Not a Fatal Four, but important
                severity=AlertSeverity.MEDIUM,
                confidence=0.88,
                description="Worker without required hard hat",
                metadata={
                    'required_ppe': ['hard_hat', 'safety_vest'],
                    'detected_ppe': ['safety_vest'],
                    'missing_ppe': ['hard_hat']
                }
            )
            incidents.append(incident)

        return incidents

    def _detect_zone_violations(self, frame: VideoFrame) -> List[SafetyIncident]:
        """
        Detect restricted zone violations.

        Zones:
        - Excavation areas
        - High-voltage areas
        - Active equipment zones
        - Fall hazard zones
        - Confined spaces
        """
        incidents = []

        logger.debug("Analyzing frame for zone violations")

        # In production:
        # 1. Define restricted zones (polygon regions)
        # 2. Detect persons
        # 3. Check if persons are in restricted zones
        # 4. Verify authorization

        if np.random.random() < 0.04:  # 4% chance for demo
            incident = SafetyIncident(
                frame_id=frame.id,
                camera_id=frame.camera_id,
                incident_type=SafetyHazardType.RESTRICTED_ZONE_ENTRY,
                fatal_four_category=None,
                severity=AlertSeverity.HIGH,
                confidence=0.76,
                description="Unauthorized entry into restricted zone",
                metadata={
                    'zone_type': 'excavation',
                    'zone_id': 'zone-3',
                    'authorized_personnel': False
                }
            )
            incidents.append(incident)

        return incidents

    def assess_severity(self, incident: SafetyIncident) -> AlertSeverity:
        """
        Assess incident severity based on multiple factors.

        Factors:
        - Fatal Four category (automatic CRITICAL/HIGH)
        - Proximity to hazard
        - Number of people at risk
        - Environmental conditions
        - Historical incident data
        """
        # Fatal Four incidents are always high priority
        if incident.fatal_four_category:
            if incident.fatal_four_category in [
                OSHAFatalFour.FALLS,
                OSHAFatalFour.ELECTROCUTION
            ]:
                return AlertSeverity.CRITICAL

            return AlertSeverity.HIGH

        # PPE violations
        if incident.incident_type in [
            SafetyHazardType.NO_HARD_HAT,
            SafetyHazardType.NO_SAFETY_VEST
        ]:
            return AlertSeverity.MEDIUM

        # Zone violations
        if incident.incident_type == SafetyHazardType.RESTRICTED_ZONE_ENTRY:
            return AlertSeverity.HIGH

        return AlertSeverity.MEDIUM
