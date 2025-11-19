"""
Layer 2: Progress Monitoring - Construction phase tracking
Benchmarked against OpenSpace progress monitoring.

Tracks 8 construction phases:
1. Site Preparation, Permits, Foundation
2. Framing
3. MEP (Mechanical, Electrical, Plumbing)
4. Insulation & Drywall
5. Interior Finishes
6. Exterior Finishes & Landscaping
7. Final Inspections
"""
import cv2
import numpy as np
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta

from shared.models import (
    VideoFrame, ProgressDetection, ConstructionPhase, Detection
)
from shared.utils import setup_logging, calculate_iou


logger = setup_logging(__name__)


class ProgressMonitor:
    """
    Construction progress monitoring using computer vision.

    Features:
    - Automatic phase detection
    - Completion percentage estimation
    - Change detection over time
    - Timeline comparison
    - Anomaly detection
    """

    def __init__(
        self,
        confidence_threshold: float = 0.6,
        enable_timeline_comparison: bool = True
    ):
        self.confidence_threshold = confidence_threshold
        self.enable_timeline_comparison = enable_timeline_comparison

        # Store baseline images for comparison
        self.baselines: Dict[str, VideoFrame] = {}

        # Phase detection models
        self.models = self._load_models()

        # Phase detection signatures
        self.phase_signatures = self._define_phase_signatures()

    def _load_models(self) -> Dict:
        """
        Load ML models for progress detection.

        Production models:
        - Semantic segmentation for construction elements
        - Object detection for equipment/materials
        - Scene classification for phase identification
        """
        logger.info("Loading progress monitoring models...")

        models = {
            'scene_classifier': None,      # Phase classification
            'element_detector': None,      # Structural element detection
            'material_detector': None,     # Material detection
            'equipment_detector': None     # Equipment detection
        }

        logger.info("Models loaded (prototype mode)")
        return models

    def _define_phase_signatures(self) -> Dict[ConstructionPhase, Dict]:
        """
        Define visual signatures for each construction phase.

        Each phase has characteristic elements, equipment, and activities.
        """
        return {
            ConstructionPhase.SITE_PREPARATION: {
                'elements': ['cleared_land', 'excavation', 'grading'],
                'equipment': ['excavator', 'bulldozer', 'grader'],
                'materials': ['soil', 'gravel'],
                'color_profile': 'brown_earth_tones'
            },
            ConstructionPhase.FOUNDATION: {
                'elements': ['footings', 'foundation_walls', 'concrete_slab'],
                'equipment': ['concrete_mixer', 'pump_truck', 'rebar'],
                'materials': ['concrete', 'rebar', 'forms'],
                'color_profile': 'gray_concrete'
            },
            ConstructionPhase.FRAMING: {
                'elements': ['wall_frames', 'roof_trusses', 'floor_joists'],
                'equipment': ['crane', 'forklift', 'scaffolding'],
                'materials': ['lumber', 'steel_beams', 'plywood'],
                'color_profile': 'wood_tones'
            },
            ConstructionPhase.MEP: {
                'elements': ['pipes', 'ductwork', 'electrical_conduit'],
                'equipment': ['lift', 'drill', 'threading_machine'],
                'materials': ['pipes', 'wire', 'ductwork'],
                'color_profile': 'metallic_gray'
            },
            ConstructionPhase.INSULATION_DRYWALL: {
                'elements': ['insulation', 'drywall_sheets', 'taped_joints'],
                'equipment': ['drywall_lift', 'scaffolding'],
                'materials': ['insulation', 'drywall', 'joint_compound'],
                'color_profile': 'white_gray'
            },
            ConstructionPhase.INTERIOR_FINISHES: {
                'elements': ['painted_walls', 'flooring', 'fixtures'],
                'equipment': ['paint_sprayer', 'flooring_tools'],
                'materials': ['paint', 'flooring', 'trim'],
                'color_profile': 'varied_colors'
            },
            ConstructionPhase.EXTERIOR_FINISHES: {
                'elements': ['siding', 'roofing', 'landscaping'],
                'equipment': ['lift', 'compressor'],
                'materials': ['siding', 'shingles', 'plants'],
                'color_profile': 'finished_exterior'
            },
            ConstructionPhase.FINAL_INSPECTION: {
                'elements': ['completed_building', 'signage', 'parking'],
                'equipment': ['minimal'],
                'materials': ['minimal'],
                'color_profile': 'complete'
            }
        }

    def detect_progress(
        self,
        frame: VideoFrame,
        expected_phase: Optional[ConstructionPhase] = None
    ) -> ProgressDetection:
        """
        Detect construction progress in a video frame.

        Args:
            frame: Video frame to analyze
            expected_phase: Expected phase (if known)

        Returns:
            Progress detection result
        """
        logger.debug("Analyzing frame for construction progress")

        # Detect current phase
        detected_phase, confidence = self._classify_phase(frame)

        # Estimate completion percentage
        completion = self._estimate_completion(frame, detected_phase)

        # Detect changes if baseline exists
        changes = []
        baseline_id = None

        if self.enable_timeline_comparison:
            baseline_key = f"{frame.camera_id}_{detected_phase.value}"
            if baseline_key in self.baselines:
                baseline_id = self.baselines[baseline_key].id
                changes = self._detect_changes(
                    frame,
                    self.baselines[baseline_key]
                )

        # Detect elements present
        elements = self._detect_elements(frame, detected_phase)

        progress = ProgressDetection(
            frame_id=frame.id,
            camera_id=frame.camera_id,
            phase=detected_phase,
            completion_percentage=completion,
            confidence=confidence,
            detected_elements=elements,
            comparison_baseline=baseline_id,
            changes_detected=changes,
            metadata={
                'expected_phase': expected_phase.value if expected_phase else None,
                'phase_match': expected_phase == detected_phase if expected_phase else None
            }
        )

        return progress

    def _classify_phase(self, frame: VideoFrame) -> Tuple[ConstructionPhase, float]:
        """
        Classify construction phase from video frame.

        In production, uses CNN for scene classification.
        """
        # Simulated detection for prototype
        # In production, this would use a trained model

        # For demo, cycle through phases based on time
        phases = list(ConstructionPhase)
        phase_index = (datetime.utcnow().hour // 3) % len(phases)

        detected_phase = phases[phase_index]
        confidence = np.random.uniform(0.7, 0.95)

        logger.debug(f"Detected phase: {detected_phase.value} (confidence: {confidence:.2f})")

        return detected_phase, confidence

    def _estimate_completion(
        self,
        frame: VideoFrame,
        phase: ConstructionPhase
    ) -> float:
        """
        Estimate completion percentage for current phase.

        Methods:
        - Element count vs. expected elements
        - Area coverage analysis
        - Comparison with reference images
        - Temporal progression
        """
        # Simulated estimation for prototype
        # In production, use semantic segmentation and element counting

        # Base completion on phase
        phase_index = list(ConstructionPhase).index(phase)
        total_phases = len(ConstructionPhase)

        # Overall project completion
        overall_completion = (phase_index / total_phases) * 100

        # Phase-specific completion (random for demo)
        phase_completion = np.random.uniform(0, 100)

        logger.debug(f"Phase completion: {phase_completion:.1f}%")

        return phase_completion

    def _detect_elements(
        self,
        frame: VideoFrame,
        phase: ConstructionPhase
    ) -> List[str]:
        """
        Detect construction elements present in frame.

        Uses object detection to identify:
        - Structural elements
        - Materials
        - Equipment
        """
        signature = self.phase_signatures.get(phase, {})
        expected_elements = signature.get('elements', [])

        # Simulated detection for prototype
        # In production, use object detection model

        # Randomly detect some expected elements
        detected = []
        for element in expected_elements:
            if np.random.random() > 0.3:  # 70% detection rate
                detected.append(element)

        logger.debug(f"Detected elements: {detected}")

        return detected

    def _detect_changes(
        self,
        current_frame: VideoFrame,
        baseline_frame: VideoFrame
    ) -> List[str]:
        """
        Detect changes between current frame and baseline.

        Methods:
        - Frame differencing
        - Feature matching
        - Semantic change detection
        """
        changes = []

        # In production, implement robust change detection:
        # 1. Align images using feature matching
        # 2. Apply semantic segmentation to both
        # 3. Compare semantic maps
        # 4. Identify new/removed elements

        # Simulated changes for prototype
        possible_changes = [
            "New framing completed in Section A",
            "Concrete foundation cured",
            "Electrical conduit installed",
            "Drywall hung in 3 rooms",
            "Roofing shingles applied",
            "Paint applied to walls",
            "Flooring installed in main area"
        ]

        # Randomly report some changes
        num_changes = np.random.randint(0, 3)
        changes = np.random.choice(possible_changes, num_changes, replace=False).tolist()

        logger.debug(f"Detected {len(changes)} changes from baseline")

        return changes

    def set_baseline(self, frame: VideoFrame, phase: ConstructionPhase):
        """Set baseline frame for a phase for future comparisons"""
        baseline_key = f"{frame.camera_id}_{phase.value}"
        self.baselines[baseline_key] = frame

        logger.info(f"Set baseline for phase {phase.value}")

    def compare_to_schedule(
        self,
        current_phase: ConstructionPhase,
        scheduled_phase: ConstructionPhase,
        scheduled_date: datetime
    ) -> Dict:
        """
        Compare actual progress to scheduled progress.

        Returns:
            Analysis of schedule adherence
        """
        current_date = datetime.utcnow()

        phases = list(ConstructionPhase)
        current_index = phases.index(current_phase)
        scheduled_index = phases.index(scheduled_phase)

        # Calculate delay/advance
        phase_difference = current_index - scheduled_index
        days_difference = (current_date - scheduled_date).days

        status = "on_track"
        if phase_difference < 0:
            status = "behind_schedule"
        elif phase_difference > 0:
            status = "ahead_of_schedule"

        return {
            'status': status,
            'phase_difference': phase_difference,
            'days_difference': days_difference,
            'current_phase': current_phase.value,
            'scheduled_phase': scheduled_phase.value,
            'recommendation': self._get_schedule_recommendation(status, phase_difference)
        }

    def _get_schedule_recommendation(
        self,
        status: str,
        phase_difference: int
    ) -> str:
        """Get recommendation based on schedule status"""
        if status == "behind_schedule":
            return f"Project is {abs(phase_difference)} phase(s) behind. Consider adding resources or adjusting timeline."
        elif status == "ahead_of_schedule":
            return f"Project is {phase_difference} phase(s) ahead of schedule. Excellent progress!"
        else:
            return "Project is on track with schedule."

    def generate_progress_report(
        self,
        detections: List[ProgressDetection],
        period_start: datetime,
        period_end: datetime
    ) -> Dict:
        """
        Generate progress report for a time period.

        Args:
            detections: List of progress detections
            period_start: Start of reporting period
            period_end: End of reporting period

        Returns:
            Comprehensive progress report
        """
        if not detections:
            return {'error': 'No detections provided'}

        # Group by phase
        by_phase = {}
        for detection in detections:
            phase = detection.phase.value
            if phase not in by_phase:
                by_phase[phase] = []
            by_phase[phase].append(detection)

        # Calculate statistics
        current_phase = detections[-1].phase
        avg_completion = np.mean([d.completion_percentage for d in detections])

        all_changes = []
        for detection in detections:
            all_changes.extend(detection.changes_detected)

        return {
            'period_start': period_start.isoformat(),
            'period_end': period_end.isoformat(),
            'current_phase': current_phase.value,
            'average_completion': avg_completion,
            'total_detections': len(detections),
            'phases_observed': list(by_phase.keys()),
            'total_changes': len(all_changes),
            'key_changes': all_changes[:10],  # Top 10 changes
            'report_generated': datetime.utcnow().isoformat()
        }
