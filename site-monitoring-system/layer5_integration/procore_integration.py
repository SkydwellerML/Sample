"""
Layer 5: Procore Integration
Integrates with Procore construction management platform.
"""
from typing import Dict, List, Optional
from datetime import datetime
import logging
import requests

from shared.models import SafetyIncident, ComplianceReport, ProgressDetection
from shared.utils import setup_logging


logger = setup_logging(__name__)


class ProcoreClient:
    """
    Procore API client for construction management integration.

    Features:
    - Project sync
    - Daily logs
    - Safety observations
    - RFIs (Requests for Information)
    - Document management
    - Schedule integration
    """

    def __init__(
        self,
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
        access_token: Optional[str] = None,
        company_id: Optional[str] = None
    ):
        self.client_id = client_id
        self.client_secret = client_secret
        self.access_token = access_token
        self.company_id = company_id

        self.base_url = "https://api.procore.com/rest/v1.0"
        self.session = requests.Session()

        if access_token:
            self.session.headers.update({
                'Authorization': f'Bearer {access_token}',
                'Procore-Company-Id': str(company_id)
            })

        logger.info(f"Initialized Procore client for company {company_id}")

    def authenticate(self) -> bool:
        """
        Authenticate with Procore API.

        In production, implements OAuth 2.0 flow.
        """
        try:
            logger.info("Authenticating with Procore API")

            # In production, perform OAuth authentication
            # auth_url = "https://login.procore.com/oauth/authorize"
            # token_url = "https://login.procore.com/oauth/token"

            # For prototype, assume authentication successful
            return True

        except Exception as e:
            logger.error(f"Procore authentication failed: {e}")
            return False

    def get_projects(self) -> List[Dict]:
        """
        Get list of projects from Procore.

        Returns:
            List of project dictionaries
        """
        logger.info("Fetching projects from Procore")

        try:
            # In production:
            # response = self.session.get(f"{self.base_url}/projects")
            # return response.json()

            # For prototype, return sample data
            return [
                {
                    'id': 12345,
                    'name': 'Downtown Office Construction',
                    'project_number': 'PROJ-2024-001',
                    'status': 'active',
                    'start_date': '2024-01-15',
                    'completion_date': '2025-06-30'
                }
            ]

        except Exception as e:
            logger.error(f"Failed to fetch projects: {e}")
            return []

    def create_safety_observation(
        self,
        project_id: int,
        incident: SafetyIncident
    ) -> Dict:
        """
        Create safety observation in Procore from detected incident.

        Args:
            project_id: Procore project ID
            incident: Safety incident to report

        Returns:
            Created observation details
        """
        logger.info(
            f"Creating safety observation in Procore for incident {incident.id}"
        )

        observation_data = {
            'observation': {
                'title': f"{incident.incident_type.value.replace('_', ' ').title()}",
                'description': incident.description,
                'status': 'open',
                'priority': self._map_severity_to_priority(incident.severity),
                'observed_at': incident.timestamp.isoformat(),
                'location': incident.metadata.get('location', 'Unknown'),
                'created_by_id': None,  # System-generated
                'custom_fields': {
                    'detection_confidence': incident.confidence,
                    'camera_id': str(incident.camera_id),
                    'fatal_four_category': incident.fatal_four_category.value if incident.fatal_four_category else None
                }
            }
        }

        try:
            # In production:
            # url = f"{self.base_url}/projects/{project_id}/observations"
            # response = self.session.post(url, json=observation_data)
            # return response.json()

            # For prototype
            return {
                'id': 67890,
                'project_id': project_id,
                'status': 'created',
                'procore_url': f'https://app.procore.com/projects/{project_id}/observations/67890'
            }

        except Exception as e:
            logger.error(f"Failed to create safety observation: {e}")
            return {}

    def create_daily_log_entry(
        self,
        project_id: int,
        date: datetime,
        progress: Optional[ProgressDetection] = None,
        incidents: Optional[List[SafetyIncident]] = None
    ) -> Dict:
        """
        Create daily log entry with progress and incident summary.

        Args:
            project_id: Procore project ID
            date: Date for daily log
            progress: Progress detection data
            incidents: List of incidents for the day

        Returns:
            Created daily log details
        """
        logger.info(f"Creating daily log entry for project {project_id}")

        # Build daily log content
        log_content = f"**Construction Site Monitoring - Daily Report**\n\n"

        if progress:
            log_content += f"**Progress Update:**\n"
            log_content += f"- Current Phase: {progress.phase.value.replace('_', ' ').title()}\n"
            log_content += f"- Completion: {progress.completion_percentage:.1f}%\n"
            log_content += f"- Detected Elements: {', '.join(progress.detected_elements)}\n\n"

        if incidents:
            log_content += f"**Safety Incidents: {len(incidents)}**\n"
            for incident in incidents:
                log_content += f"- {incident.incident_type.value}: {incident.description}\n"
        else:
            log_content += "**Safety: No incidents reported**\n"

        daily_log_data = {
            'daily_log': {
                'date': date.date().isoformat(),
                'notes': log_content,
                'created_by_id': None
            }
        }

        try:
            # In production:
            # url = f"{self.base_url}/projects/{project_id}/daily_logs"
            # response = self.session.post(url, json=daily_log_data)
            # return response.json()

            return {
                'id': 11111,
                'project_id': project_id,
                'date': date.date().isoformat(),
                'status': 'created'
            }

        except Exception as e:
            logger.error(f"Failed to create daily log: {e}")
            return {}

    def upload_compliance_report(
        self,
        project_id: int,
        report: ComplianceReport,
        file_path: str
    ) -> Dict:
        """
        Upload compliance report to Procore documents.

        Args:
            project_id: Procore project ID
            report: Compliance report
            file_path: Path to report file

        Returns:
            Uploaded document details
        """
        logger.info(f"Uploading compliance report to Procore project {project_id}")

        try:
            # In production:
            # 1. Upload file to Procore
            # 2. Create document metadata
            # 3. Link to appropriate folder

            return {
                'id': 22222,
                'project_id': project_id,
                'filename': f"compliance_report_{report.report_type}_{report.period_start.date()}.pdf",
                'folder': 'Safety/Compliance Reports',
                'url': f'https://app.procore.com/projects/{project_id}/documents/22222'
            }

        except Exception as e:
            logger.error(f"Failed to upload compliance report: {e}")
            return {}

    def create_rfi(
        self,
        project_id: int,
        subject: str,
        question: str,
        assignee_id: Optional[int] = None
    ) -> Dict:
        """
        Create RFI (Request for Information) in Procore.

        Useful for escalating detected issues that require clarification.

        Args:
            project_id: Procore project ID
            subject: RFI subject
            question: RFI question/description
            assignee_id: User to assign RFI to

        Returns:
            Created RFI details
        """
        logger.info(f"Creating RFI in Procore: {subject}")

        rfi_data = {
            'rfi': {
                'subject': subject,
                'question': question,
                'assignee_id': assignee_id,
                'status': 'open',
                'priority': 'normal'
            }
        }

        try:
            # In production:
            # url = f"{self.base_url}/projects/{project_id}/rfis"
            # response = self.session.post(url, json=rfi_data)
            # return response.json()

            return {
                'id': 33333,
                'project_id': project_id,
                'subject': subject,
                'status': 'created'
            }

        except Exception as e:
            logger.error(f"Failed to create RFI: {e}")
            return {}

    def get_schedule(self, project_id: int) -> Dict:
        """
        Get project schedule from Procore.

        Used for comparing actual progress against schedule.

        Args:
            project_id: Procore project ID

        Returns:
            Schedule data
        """
        logger.info(f"Fetching schedule for project {project_id}")

        try:
            # In production:
            # url = f"{self.base_url}/projects/{project_id}/schedule"
            # response = self.session.get(url)
            # return response.json()

            return {
                'project_id': project_id,
                'milestones': [
                    {
                        'name': 'Foundation Complete',
                        'planned_date': '2024-03-15',
                        'status': 'complete'
                    },
                    {
                        'name': 'Framing Complete',
                        'planned_date': '2024-05-01',
                        'status': 'in_progress'
                    }
                ]
            }

        except Exception as e:
            logger.error(f"Failed to fetch schedule: {e}")
            return {}

    def sync_project_data(self, project_id: int) -> Dict:
        """
        Bi-directional sync of project data.

        Args:
            project_id: Procore project ID

        Returns:
            Sync summary
        """
        logger.info(f"Syncing project data for project {project_id}")

        # Fetch latest data from Procore
        project = self.get_projects()
        schedule = self.get_schedule(project_id)

        # In production, update local database with Procore data
        # and push local updates to Procore

        return {
            'project_id': project_id,
            'last_sync': datetime.utcnow().isoformat(),
            'status': 'success',
            'records_synced': {
                'observations': 5,
                'daily_logs': 1,
                'documents': 2
            }
        }

    def _map_severity_to_priority(self, severity) -> str:
        """Map alert severity to Procore priority"""
        from shared.models import AlertSeverity

        priority_map = {
            AlertSeverity.CRITICAL: 'high',
            AlertSeverity.HIGH: 'high',
            AlertSeverity.MEDIUM: 'normal',
            AlertSeverity.LOW: 'low',
            AlertSeverity.INFO: 'low'
        }

        return priority_map.get(severity, 'normal')
