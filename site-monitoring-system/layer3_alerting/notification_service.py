"""
Layer 3: Multi-Channel Notification Service
Supports push notifications, email, SMS, and webhooks.
"""
from typing import List, Dict, Optional
from abc import ABC, abstractmethod
import json
from datetime import datetime
import logging

from shared.models import Alert, NotificationChannel, AlertSeverity
from shared.utils import setup_logging


logger = setup_logging(__name__)


class NotificationProvider(ABC):
    """Abstract base class for notification providers"""

    @abstractmethod
    def send(self, alert: Alert, recipients: List[str]) -> bool:
        """Send notification"""
        pass


class PushNotificationProvider(NotificationProvider):
    """
    Push notification provider.

    In production, integrates with:
    - Firebase Cloud Messaging (FCM)
    - Apple Push Notification Service (APNS)
    - OneSignal
    """

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        logger.info("Initialized Push Notification Provider")

    def send(self, alert: Alert, recipients: List[str]) -> bool:
        """Send push notification"""
        try:
            # In production, send via FCM/APNS
            logger.info(
                f"📱 PUSH: Sending alert '{alert.title}' to {len(recipients)} recipients"
            )

            payload = {
                'title': alert.title,
                'body': alert.description,
                'data': {
                    'alert_id': str(alert.id),
                    'severity': alert.severity.value,
                    'timestamp': alert.created_at.isoformat()
                },
                'priority': 'high' if alert.severity == AlertSeverity.CRITICAL else 'normal'
            }

            logger.debug(f"Push payload: {json.dumps(payload, indent=2)}")

            # Simulate successful send
            return True

        except Exception as e:
            logger.error(f"Failed to send push notification: {e}")
            return False


class EmailNotificationProvider(NotificationProvider):
    """
    Email notification provider.

    In production, integrates with:
    - SendGrid
    - Amazon SES
    - Mailgun
    """

    def __init__(
        self,
        smtp_host: Optional[str] = None,
        smtp_port: int = 587,
        api_key: Optional[str] = None
    ):
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.api_key = api_key
        logger.info("Initialized Email Notification Provider")

    def send(self, alert: Alert, recipients: List[str]) -> bool:
        """Send email notification"""
        try:
            logger.info(
                f"📧 EMAIL: Sending alert '{alert.title}' to {len(recipients)} recipients"
            )

            # Generate email content
            subject = alert.title
            body = self._generate_email_body(alert)

            logger.debug(f"Email subject: {subject}")
            logger.debug(f"Email recipients: {recipients}")

            # In production, send via SMTP or email API
            # For prototype, just log

            return True

        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False

    def _generate_email_body(self, alert: Alert) -> str:
        """Generate HTML email body"""
        severity_colors = {
            AlertSeverity.CRITICAL: '#dc3545',
            AlertSeverity.HIGH: '#fd7e14',
            AlertSeverity.MEDIUM: '#ffc107',
            AlertSeverity.LOW: '#0dcaf0',
            AlertSeverity.INFO: '#6c757d'
        }

        color = severity_colors.get(alert.severity, '#6c757d')

        html = f"""
        <html>
        <body style="font-family: Arial, sans-serif;">
            <div style="background-color: {color}; color: white; padding: 20px;">
                <h2>{alert.title}</h2>
            </div>
            <div style="padding: 20px;">
                <p><strong>Description:</strong> {alert.description}</p>
                <p><strong>Severity:</strong> {alert.severity.value.upper()}</p>
                <p><strong>Time:</strong> {alert.created_at.strftime('%Y-%m-%d %H:%M:%S UTC')}</p>
                <p><strong>Alert ID:</strong> {alert.id}</p>

                <hr>

                <p>Please review and take appropriate action.</p>

                <a href="https://dashboard.example.com/alerts/{alert.id}"
                   style="background-color: #007bff; color: white; padding: 10px 20px;
                          text-decoration: none; border-radius: 5px; display: inline-block;">
                    View in Dashboard
                </a>
            </div>
        </body>
        </html>
        """

        return html


class SMSNotificationProvider(NotificationProvider):
    """
    SMS notification provider.

    In production, integrates with:
    - Twilio
    - Amazon SNS
    - Nexmo
    """

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        logger.info("Initialized SMS Notification Provider")

    def send(self, alert: Alert, recipients: List[str]) -> bool:
        """Send SMS notification"""
        try:
            logger.info(
                f"📱 SMS: Sending alert '{alert.title}' to {len(recipients)} recipients"
            )

            # Generate concise SMS message (160 chars)
            message = self._generate_sms_message(alert)

            logger.debug(f"SMS message: {message}")

            # In production, send via Twilio or SMS API

            return True

        except Exception as e:
            logger.error(f"Failed to send SMS: {e}")
            return False

    def _generate_sms_message(self, alert: Alert) -> str:
        """Generate concise SMS message"""
        severity_emoji = {
            AlertSeverity.CRITICAL: '🚨',
            AlertSeverity.HIGH: '⚠️',
            AlertSeverity.MEDIUM: '⚡',
            AlertSeverity.LOW: 'ℹ️',
            AlertSeverity.INFO: 'ℹ️'
        }

        emoji = severity_emoji.get(alert.severity, '')

        # Keep under 160 characters
        message = f"{emoji} {alert.title[:50]}: {alert.description[:80]}"

        return message[:160]


class WebhookNotificationProvider(NotificationProvider):
    """
    Webhook notification provider for custom integrations.

    Supports integration with:
    - Slack
    - Microsoft Teams
    - Custom systems
    - IFTTT/Zapier
    """

    def __init__(self, webhook_urls: Optional[List[str]] = None):
        self.webhook_urls = webhook_urls or []
        logger.info(f"Initialized Webhook Provider with {len(self.webhook_urls)} URLs")

    def send(self, alert: Alert, recipients: List[str] = None) -> bool:
        """Send webhook notification"""
        try:
            logger.info(f"🔗 WEBHOOK: Sending alert '{alert.title}'")

            payload = {
                'alert_id': str(alert.id),
                'title': alert.title,
                'description': alert.description,
                'severity': alert.severity.value,
                'status': alert.status.value,
                'timestamp': alert.created_at.isoformat(),
                'confidence': alert.confidence,
                'metadata': alert.metadata
            }

            logger.debug(f"Webhook payload: {json.dumps(payload, indent=2)}")

            # In production, POST to webhook URLs
            # For prototype, just log

            return True

        except Exception as e:
            logger.error(f"Failed to send webhook: {e}")
            return False


class NotificationService:
    """
    Multi-channel notification service.

    Routes alerts to appropriate notification channels based on severity.
    """

    def __init__(self):
        self.providers = {
            NotificationChannel.PUSH: PushNotificationProvider(),
            NotificationChannel.EMAIL: EmailNotificationProvider(),
            NotificationChannel.SMS: SMSNotificationProvider(),
            NotificationChannel.WEBHOOK: WebhookNotificationProvider(),
            NotificationChannel.DASHBOARD: None  # Dashboard updates handled separately
        }

        self.notification_history = []

    def send_alert(self, alert: Alert) -> Dict[NotificationChannel, bool]:
        """
        Send alert through appropriate channels.

        Args:
            alert: Alert to send

        Returns:
            Dictionary mapping channels to success status
        """
        results = {}

        logger.info(
            f"Sending alert '{alert.title}' via {len(alert.channels)} channel(s)"
        )

        for channel in alert.channels:
            provider = self.providers.get(channel)

            if provider is None:
                if channel == NotificationChannel.DASHBOARD:
                    # Dashboard notifications handled by real-time updates
                    results[channel] = True
                    continue
                else:
                    logger.warning(f"No provider configured for channel: {channel.value}")
                    results[channel] = False
                    continue

            try:
                success = provider.send(alert, alert.recipients)
                results[channel] = success

                # Record in history
                self.notification_history.append({
                    'alert_id': alert.id,
                    'channel': channel,
                    'success': success,
                    'timestamp': datetime.utcnow()
                })

            except Exception as e:
                logger.error(f"Error sending via {channel.value}: {e}")
                results[channel] = False

        return results

    def send_batch(self, alerts: List[Alert]) -> Dict:
        """
        Send batch of alerts.

        Args:
            alerts: List of alerts to send

        Returns:
            Summary of batch send results
        """
        logger.info(f"Sending batch of {len(alerts)} alerts")

        results = {
            'total': len(alerts),
            'successful': 0,
            'failed': 0,
            'by_channel': {}
        }

        for alert in alerts:
            send_results = self.send_alert(alert)

            for channel, success in send_results.items():
                if success:
                    results['successful'] += 1
                else:
                    results['failed'] += 1

                channel_key = channel.value
                if channel_key not in results['by_channel']:
                    results['by_channel'][channel_key] = {'success': 0, 'failed': 0}

                if success:
                    results['by_channel'][channel_key]['success'] += 1
                else:
                    results['by_channel'][channel_key]['failed'] += 1

        logger.info(
            f"Batch send complete: {results['successful']} successful, "
            f"{results['failed']} failed"
        )

        return results

    def get_delivery_stats(self, hours: int = 24) -> Dict:
        """Get notification delivery statistics"""
        cutoff = datetime.utcnow() - timedelta(hours=hours)

        recent = [
            n for n in self.notification_history
            if n['timestamp'] > cutoff
        ]

        by_channel = {}
        for notification in recent:
            channel = notification['channel'].value
            if channel not in by_channel:
                by_channel[channel] = {'sent': 0, 'success': 0, 'failed': 0}

            by_channel[channel]['sent'] += 1
            if notification['success']:
                by_channel[channel]['success'] += 1
            else:
                by_channel[channel]['failed'] += 1

        return {
            'period_hours': hours,
            'total_sent': len(recent),
            'by_channel': by_channel
        }


# Import for datetime.timedelta
from datetime import timedelta
