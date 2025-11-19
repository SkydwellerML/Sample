"""
Layer 3: Intelligent Alerting System
Multi-channel notifications with smart filtering to prevent alert fatigue.
"""
from typing import List, Dict, Optional, Set
from datetime import datetime, timedelta
from collections import defaultdict
from uuid import UUID
import logging

from shared.models import (
    Alert, SafetyIncident, AlertSeverity, AlertStatus,
    NotificationChannel, HITLFeedback, HITLFeedbackType
)
from shared.utils import setup_logging, should_suppress_alert


logger = setup_logging(__name__)


class AlertManager:
    """
    Manages alert generation, routing, and suppression.

    Features:
    - Multi-channel notifications (push, email, SMS)
    - Smart alert suppression to prevent fatigue
    - Severity-based routing
    - Alert aggregation
    - HITL feedback integration
    """

    def __init__(
        self,
        suppression_window_minutes: int = 30,
        critical_immediate: bool = True,
        max_alerts_per_hour: int = 50
    ):
        self.suppression_window_minutes = suppression_window_minutes
        self.critical_immediate = critical_immediate
        self.max_alerts_per_hour = max_alerts_per_hour

        # Track recent alerts for suppression
        self.recent_alerts: Dict[str, datetime] = {}

        # Alert history for rate limiting
        self.alert_history: List[Alert] = []

        # Pending alerts (for aggregation)
        self.pending_alerts: List[Alert] = []

        # HITL feedback history
        self.feedback_history: List[HITLFeedback] = []

        # Channel configuration
        self.channel_config = self._get_default_channel_config()

    def _get_default_channel_config(self) -> Dict:
        """Get default notification channel configuration"""
        return {
            AlertSeverity.CRITICAL: [
                NotificationChannel.PUSH,
                NotificationChannel.SMS,
                NotificationChannel.EMAIL,
                NotificationChannel.WEBHOOK
            ],
            AlertSeverity.HIGH: [
                NotificationChannel.PUSH,
                NotificationChannel.EMAIL,
                NotificationChannel.DASHBOARD
            ],
            AlertSeverity.MEDIUM: [
                NotificationChannel.PUSH,
                NotificationChannel.DASHBOARD
            ],
            AlertSeverity.LOW: [
                NotificationChannel.DASHBOARD
            ],
            AlertSeverity.INFO: [
                NotificationChannel.DASHBOARD
            ]
        }

    def create_alert_from_incident(
        self,
        incident: SafetyIncident,
        recipients: Optional[List[str]] = None
    ) -> Optional[Alert]:
        """
        Create alert from safety incident.

        Args:
            incident: Safety incident to alert on
            recipients: List of recipient IDs/emails

        Returns:
            Alert object or None if suppressed
        """
        # Check if should suppress
        alert_key = f"{incident.incident_type.value}_{incident.camera_id}"

        if self._should_suppress(alert_key, incident.severity):
            logger.info(f"Suppressing alert for {alert_key} (within suppression window)")
            return None

        # Check rate limiting
        if not self._check_rate_limit():
            logger.warning("Alert rate limit exceeded")
            return None

        # Get appropriate channels based on severity
        channels = self.channel_config.get(
            incident.severity,
            [NotificationChannel.DASHBOARD]
        )

        # Create alert
        alert = Alert(
            incident_id=incident.id,
            title=self._generate_alert_title(incident),
            description=incident.description,
            severity=incident.severity,
            status=AlertStatus.PENDING,
            channels=channels,
            recipients=recipients or [],
            confidence=incident.confidence,
            metadata={
                'incident_type': incident.incident_type.value,
                'camera_id': str(incident.camera_id),
                'fatal_four': incident.fatal_four_category.value if incident.fatal_four_category else None
            }
        )

        # Update tracking
        self.recent_alerts[alert_key] = datetime.utcnow()
        self.alert_history.append(alert)

        # Handle based on severity
        if self.critical_immediate and incident.severity == AlertSeverity.CRITICAL:
            # Send immediately
            logger.info(f"Creating CRITICAL alert: {alert.title}")
            return alert
        else:
            # Add to pending for aggregation
            self.pending_alerts.append(alert)
            logger.info(f"Added alert to pending: {alert.title}")
            return alert

    def _should_suppress(self, alert_key: str, severity: AlertSeverity) -> bool:
        """Check if alert should be suppressed"""
        # Never suppress critical alerts
        if severity == AlertSeverity.CRITICAL:
            return False

        # Check suppression window
        if alert_key in self.recent_alerts:
            last_alert_time = self.recent_alerts[alert_key]
            return should_suppress_alert(
                alert_key,
                last_alert_time,
                self.suppression_window_minutes
            )

        return False

    def _check_rate_limit(self) -> bool:
        """Check if within rate limit"""
        # Clean old alerts from history
        cutoff_time = datetime.utcnow() - timedelta(hours=1)
        self.alert_history = [
            alert for alert in self.alert_history
            if alert.created_at > cutoff_time
        ]

        return len(self.alert_history) < self.max_alerts_per_hour

    def _generate_alert_title(self, incident: SafetyIncident) -> str:
        """Generate alert title from incident"""
        severity_prefix = {
            AlertSeverity.CRITICAL: "🚨 CRITICAL",
            AlertSeverity.HIGH: "⚠️ HIGH PRIORITY",
            AlertSeverity.MEDIUM: "⚡ ALERT",
            AlertSeverity.LOW: "ℹ️ NOTICE",
            AlertSeverity.INFO: "ℹ️ INFO"
        }

        prefix = severity_prefix.get(incident.severity, "ALERT")

        incident_name = incident.incident_type.value.replace('_', ' ').title()

        return f"{prefix}: {incident_name}"

    def aggregate_alerts(self, time_window_minutes: int = 15) -> List[Alert]:
        """
        Aggregate pending alerts for batch notification.

        Groups similar alerts together to reduce notification fatigue.

        Args:
            time_window_minutes: Time window for aggregation

        Returns:
            List of aggregated alerts
        """
        if not self.pending_alerts:
            return []

        cutoff_time = datetime.utcnow() - timedelta(minutes=time_window_minutes)

        # Get alerts within time window
        recent_pending = [
            alert for alert in self.pending_alerts
            if alert.created_at > cutoff_time
        ]

        # Group by severity and type
        grouped = defaultdict(list)

        for alert in recent_pending:
            key = (
                alert.severity,
                alert.metadata.get('incident_type')
            )
            grouped[key].append(alert)

        # Create aggregated alerts
        aggregated = []

        for (severity, incident_type), alerts in grouped.items():
            if len(alerts) == 1:
                aggregated.append(alerts[0])
            else:
                # Create summary alert
                summary_alert = Alert(
                    title=f"{len(alerts)} {incident_type} incidents detected",
                    description=f"Multiple incidents of type {incident_type}",
                    severity=severity,
                    status=AlertStatus.PENDING,
                    channels=self.channel_config.get(severity, []),
                    recipients=[],
                    metadata={
                        'aggregated_count': len(alerts),
                        'incident_type': incident_type,
                        'aggregated_alert_ids': [str(a.id) for a in alerts]
                    }
                )
                aggregated.append(summary_alert)

        # Clear pending alerts
        self.pending_alerts = []

        logger.info(f"Aggregated {len(recent_pending)} alerts into {len(aggregated)}")

        return aggregated

    def process_hitl_feedback(self, feedback: HITLFeedback):
        """
        Process human-in-the-loop feedback to improve alerting.

        Updates suppression rules and confidence thresholds based on feedback.

        Args:
            feedback: HITL feedback from user
        """
        self.feedback_history.append(feedback)

        logger.info(f"Received HITL feedback: {feedback.feedback_type.value}")

        # Adjust based on feedback type
        if feedback.feedback_type == HITLFeedbackType.FALSE_POSITIVE:
            self._handle_false_positive(feedback)

        elif feedback.feedback_type == HITLFeedbackType.MISSED_DETECTION:
            self._handle_missed_detection(feedback)

        elif feedback.feedback_type == HITLFeedbackType.SEVERITY_ADJUSTMENT:
            self._handle_severity_adjustment(feedback)

    def _handle_false_positive(self, feedback: HITLFeedback):
        """Handle false positive feedback"""
        # In production:
        # 1. Increase suppression window for this alert type
        # 2. Increase confidence threshold
        # 3. Retrain detection model with this example

        logger.info(f"Handling false positive for alert {feedback.alert_id}")

        # Increase suppression window temporarily
        self.suppression_window_minutes = min(
            self.suppression_window_minutes + 5,
            120  # Max 2 hours
        )

    def _handle_missed_detection(self, feedback: HITLFeedback):
        """Handle missed detection feedback"""
        # In production:
        # 1. Decrease confidence threshold
        # 2. Increase sensitivity
        # 3. Add to training set

        logger.info(f"Handling missed detection for alert {feedback.alert_id}")

    def _handle_severity_adjustment(self, feedback: HITLFeedback):
        """Handle severity adjustment feedback"""
        # Update severity for similar future alerts

        logger.info(
            f"Adjusting severity from {feedback.metadata.get('original_severity')} "
            f"to {feedback.corrected_severity}"
        )

    def get_alert_statistics(self, period_hours: int = 24) -> Dict:
        """
        Get alerting statistics for a time period.

        Args:
            period_hours: Hours to look back

        Returns:
            Statistics dictionary
        """
        cutoff_time = datetime.utcnow() - timedelta(hours=period_hours)

        recent_alerts = [
            alert for alert in self.alert_history
            if alert.created_at > cutoff_time
        ]

        # Count by severity
        by_severity = defaultdict(int)
        for alert in recent_alerts:
            by_severity[alert.severity.value] += 1

        # Count by status
        by_status = defaultdict(int)
        for alert in recent_alerts:
            by_status[alert.status.value] += 1

        # Calculate response times
        response_times = []
        for alert in recent_alerts:
            if alert.acknowledged_at:
                response_time = (alert.acknowledged_at - alert.created_at).total_seconds()
                response_times.append(response_time)

        avg_response_time = sum(response_times) / len(response_times) if response_times else 0

        return {
            'period_hours': period_hours,
            'total_alerts': len(recent_alerts),
            'by_severity': dict(by_severity),
            'by_status': dict(by_status),
            'avg_response_time_seconds': avg_response_time,
            'suppression_window_minutes': self.suppression_window_minutes,
            'rate_limit': self.max_alerts_per_hour
        }

    def generate_daily_digest(self) -> Dict:
        """
        Generate daily digest of alerts for HITL review.

        Returns:
            Daily digest report
        """
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)

        today_alerts = [
            alert for alert in self.alert_history
            if alert.created_at >= today_start
        ]

        # Group critical alerts
        critical_alerts = [
            alert for alert in today_alerts
            if alert.severity == AlertSeverity.CRITICAL
        ]

        # Get unacknowledged alerts
        unacknowledged = [
            alert for alert in today_alerts
            if alert.status == AlertStatus.PENDING
        ]

        return {
            'date': today_start.date().isoformat(),
            'total_alerts': len(today_alerts),
            'critical_alerts': len(critical_alerts),
            'unacknowledged_alerts': len(unacknowledged),
            'critical_alert_details': [
                {
                    'id': str(alert.id),
                    'title': alert.title,
                    'time': alert.created_at.isoformat(),
                    'status': alert.status.value
                }
                for alert in critical_alerts[:10]  # Top 10
            ],
            'requires_review': len(unacknowledged) > 0
        }
