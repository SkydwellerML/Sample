# System Architecture

## Overview

The Construction Site Monitoring System is built on a **5-layer architecture** designed for scalability, privacy, and comprehensive monitoring capabilities.

```
┌─────────────────────────────────────────────────────────────┐
│                    LAYER 5: INTEGRATION                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ REST API │  │  Procore │  │Dashboard │  │ Webhooks │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
                              ▲
                              │
┌─────────────────────────────────────────────────────────────┐
│              LAYER 4: CLOUD ANALYTICS & ML                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │Data Lake │  │ML Pipeline│  │Analytics │  │Gamification│  │
│  │  (GCS)   │  │(Vertex AI)│  │ (BigQuery)│  │  Engine  │  │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
                              ▲
                              │
┌─────────────────────────────────────────────────────────────┐
│          LAYER 3: INTELLIGENT ALERTING & HITL               │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  Alert   │  │  Smart   │  │  Multi-  │  │   HITL   │   │
│  │ Manager  │  │Filtering │  │ Channel  │  │ Feedback │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
                              ▲
                              │
┌─────────────────────────────────────────────────────────────┐
│            LAYER 2: PROCESSING & DETECTION                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                  │
│  │ Privacy  │  │  Safety  │  │ Progress │                  │
│  │Processor │  │ Detector │  │ Monitor  │                  │
│  │(Blur)    │  │(Fatal 4) │  │(8 Phases)│                  │
│  └──────────┘  └──────────┘  └──────────┘                  │
└─────────────────────────────────────────────────────────────┘
                              ▲
                              │
┌─────────────────────────────────────────────────────────────┐
│              LAYER 1: DATA ACQUISITION                      │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │IP Camera │  │  Mobile  │  │  Webcam  │  │  Future  │   │
│  │ (RTSP)   │  │  Camera  │  │          │  │(Drones...)│   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## Layer 1: Data Acquisition

### Purpose
Capture video streams from multiple camera sources.

### Components

#### CameraInterface (Abstract)
Base class for all camera types.

```python
class CameraInterface(ABC):
    @abstractmethod
    def connect() -> bool
    @abstractmethod
    def get_frame() -> VideoFrame
    @abstractmethod
    def stream_frames() -> Generator
```

#### Camera Implementations
- **IPCamera**: RTSP/ONVIF support for IP cameras
- **MobileCamera**: iOS/Android via API
- **WebcamCamera**: Local webcam (testing)
- **VideoFileCamera**: Replay from files

#### CameraManager
Manages multiple cameras concurrently:
- Connection pooling
- Frame queue management
- Health monitoring
- Callback registration

### Extensibility
Plugin architecture allows adding new camera types:
```python
class DroneCamera(CameraInterface):
    # Implement interface
    pass

# Register with factory
CameraFactory.register('drone', DroneCamera)
```

---

## Layer 2: Processing & Detection

### Privacy Processor

**Purpose:** Ensure GDPR/privacy compliance.

**Features:**
- Face detection and blurring (Haar Cascade / MTCNN)
- License plate detection and obfuscation
- Configurable blur radius and method (Gaussian / Pixelation)

**Privacy-First Design:**
- Processing happens BEFORE any storage
- Blurred data never leaves the system
- Original frames discarded immediately

### Safety Detector

**Purpose:** Detect OSHA Fatal Four hazards.

**Detection Categories:**

1. **Falls** (36.5% of fatalities)
   - Height estimation from camera calibration
   - Fall protection equipment detection
   - Edge proximity analysis
   - Guardrail presence check

2. **Struck-by** (10.1% of fatalities)
   - Vehicle/equipment tracking
   - Worker proximity analysis
   - Trajectory prediction
   - High-vis vest detection

3. **Caught-in/between** (2.5% of fatalities)
   - Machine guard detection
   - Moving parts identification
   - Worker-machinery proximity
   - Excavation safety

4. **Electrocution** (8.6% of fatalities)
   - Power line detection
   - Electrical equipment identification
   - Safe distance verification
   - Electrical PPE check

**Additional Safety:**
- PPE compliance (hard hat, vest, harness)
- Restricted zone violations
- Unsafe behaviors

### Progress Monitor

**Purpose:** Track construction progress across 8 phases.

**Construction Phases:**
1. Site Preparation, Permits, Foundation
2. Framing the Structure
3. Plumbing, Electrical, HVAC (MEP)
4. Insulation and Drywall
5. Interior Finishes
6. Exterior Finishes and Landscaping
7. Final Inspections and Walkthrough

**Features:**
- Phase classification (CNN-based)
- Completion percentage estimation
- Change detection (baseline comparison)
- Timeline tracking
- Schedule adherence analysis

**Benchmarked against OpenSpace:**
- Multi-camera support vs. manual capture
- Real-time vs. batch processing
- Integrated safety (our advantage)

---

## Layer 3: Intelligent Alerting & HITL

### Alert Manager

**Purpose:** Generate and manage alerts with intelligence.

**Features:**

1. **Smart Suppression**
   - Prevent alert fatigue
   - Configurable time windows (default 30 min)
   - Never suppress CRITICAL alerts

2. **Alert Aggregation**
   - Group similar alerts
   - Batch notifications
   - Reduce noise

3. **Severity-based Routing**
   - CRITICAL → Push + SMS + Email + Webhook
   - HIGH → Push + Email
   - MEDIUM → Push
   - LOW/INFO → Dashboard only

4. **Rate Limiting**
   - Max alerts per hour
   - Prevent flooding
   - Graduated response

### Notification Service

**Multi-channel Support:**
- **Push**: FCM/APNS
- **Email**: SendGrid/SMTP
- **SMS**: Twilio
- **Webhook**: Slack/Teams/Custom

### HITL (Human-in-the-Loop) Feedback

**Purpose:** Continuous improvement through human feedback.

**Feedback Types:**
- True Positive confirmation
- False Positive correction
- Missed Detection reporting
- Severity Adjustment

**Impact:**
- Adjusts suppression rules dynamically
- Feeds ML training pipeline
- Improves detection accuracy over time
- Reduces false positive rate

**Daily Digest:**
- Summary of all alerts
- Requires human review
- Feedback collection
- Trend analysis

---

## Layer 4: Cloud Analytics & ML

### Data Lake (Google Cloud)

**Storage Architecture:**

```
Google Cloud Storage
├── frames/
│   ├── 2024/
│   │   ├── 01/
│   │   │   ├── 15/
│   │   │   │   ├── {camera_id}/
│   │   │   │   │   ├── {frame_id}.jpg
│
BigQuery
├── incidents
├── progress
├── alerts
├── feedback
└── analytics_events
```

**Data Retention:**
- Hot: 30 days (frequent access)
- Warm: 60 days (archive)
- Cold: 90 days (compliance)

### ML Training Pipeline

**Architecture:**
```
BigQuery → Training Data → Vertex AI → Model → Prediction Endpoint
    ↑                                              ↓
    └──────────── HITL Feedback ──────────────────┘
```

**Features:**
- Automated retraining (weekly or after N feedback)
- Model versioning and registry
- A/B testing for new models
- Canary deployments (10% traffic)
- Performance monitoring
- Automated rollback on degradation

**Training Triggers:**
- 100+ new feedback items
- Weekly schedule
- Manual trigger
- Performance degradation detected

### Gamification Engine

**Purpose:** Incentivize safety compliance.

**Mechanics:**
- **Points:** Earned for safe days, hazard reports
- **Levels:** Based on total points
- **Streaks:** Consecutive days without incidents
- **Badges:** Achievements (Safety Star, Hero, Legend)
- **Leaderboards:** Individual and team rankings

**Badges:**
- ⭐ Safety Star: 7 days no incidents
- 🦸 Safety Hero: 30 days no incidents
- 👑 Safety Legend: 100 days no incidents
- 🛡️ PPE Champion: 100% compliance 30 days
- 🔍 Hazard Hunter: 10 hazards reported

**Impact:**
- Increased worker engagement
- Positive safety culture
- Friendly competition
- Measurable behavior change

---

## Layer 5: Integration & Dashboards

### REST API (FastAPI)

**Endpoints:**

```
GET    /cameras              - List cameras
POST   /cameras              - Add camera
GET    /alerts               - List alerts
POST   /alerts/{id}/acknowledge
GET    /incidents            - Safety incidents
GET    /progress             - Construction progress
POST   /feedback             - Submit HITL feedback
GET    /analytics/summary    - Analytics
GET    /gamification/leaderboard
GET    /reports/compliance
```

**Authentication:**
- JWT tokens
- API keys
- OAuth 2.0 (optional)

**Rate Limiting:**
- 100 requests/minute per user
- Configurable per endpoint

### Procore Integration

**Bi-directional Sync:**

**Push to Procore:**
- Safety observations → Safety module
- Daily logs → Project logs
- Compliance reports → Documents
- RFIs for clarifications

**Pull from Procore:**
- Project schedule
- Milestone tracking
- Team roster
- Project metadata

**Sync Frequency:**
- Real-time: Safety observations
- Every 6 hours: Daily logs
- Daily: Compliance reports

### Web Dashboard

**Features:**
- Real-time camera views
- Alert notifications
- Progress timeline
- Analytics charts
- Leaderboards
- Incident heatmap
- Report generation

**Technology Stack:**
- React / Vue.js
- WebSocket for real-time updates
- Chart.js / D3.js for visualizations
- Material-UI / Tailwind CSS

---

## Data Flow

### End-to-End Flow

```
1. IP Camera captures frame (30 FPS)
2. CameraManager receives frame
3. PrivacyProcessor blurs faces/plates
4. SafetyDetector analyzes for hazards
5. ProgressMonitor classifies phase
6. If hazard detected:
   a. AlertManager creates alert
   b. Checks suppression rules
   c. NotificationService sends alerts
   d. DataLake stores incident
   e. Procore creates observation
7. Frame stored in GCS
8. Event logged to BigQuery
9. Dashboard updates in real-time
10. Daily: Generate digest
11. Weekly: ML retraining
```

---

## Scalability

### Horizontal Scaling

**API Tier:**
- Stateless design
- Scale to 3-10 pods (K8s HPA)
- Load balanced

**Processing Tier:**
- Worker pools (2-20 pods)
- Redis queue for distribution
- Camera affinity (sticky workers)

**Data Tier:**
- PostgreSQL read replicas
- TimescaleDB for time-series
- Redis cluster for caching

### Performance Targets

| Metric | Target | Current |
|--------|--------|---------|
| Cameras/Site | 50 | 10 |
| Frame Processing | 5 FPS | 5 FPS |
| Alert Latency | <5s | 3s |
| API Response | <200ms | <150ms |
| Uptime | 99.9% | 99.1% |

---

## Security

### Data Security

**Encryption:**
- At rest: AES-256
- In transit: TLS 1.3
- Database: Column-level encryption for PII

**Access Control:**
- Role-based access (RBAC)
- Principle of least privilege
- Audit logging

**Privacy:**
- Face/plate blurring mandatory
- GDPR compliant
- Data retention policies
- Right to be forgotten

### Network Security

- Private VPC
- Firewall rules
- DDoS protection (Cloud Armor)
- WAF for API endpoints

---

## Monitoring & Observability

### Metrics (Prometheus)
- Request latency
- Error rates
- Camera health
- Detection accuracy
- Queue depths

### Logging (Cloud Logging)
- Structured JSON logs
- Log levels
- Correlation IDs
- Centralized aggregation

### Tracing (Jaeger)
- Distributed tracing
- Request flow visualization
- Performance bottlenecks

### Alerting
- PagerDuty integration
- On-call rotations
- Incident management

---

## Disaster Recovery

### Backup Strategy
- Database: Daily automated backups
- Point-in-time recovery (7 days)
- GCS: Versioning enabled
- Cross-region replication

### Recovery Objectives
- **RTO** (Recovery Time Objective): 1 hour
- **RPO** (Recovery Point Objective): 15 minutes

---

## Cost Optimization

### GCP Monthly Estimate (50 cameras)

| Service | Monthly Cost |
|---------|-------------|
| GKE Cluster | $500 |
| Cloud Storage | $150 |
| BigQuery | $200 |
| Vertex AI | $300 |
| Load Balancer | $50 |
| Monitoring | $50 |
| **Total** | **~$1,250** |

**Cost per Camera:** $25/month

**Compared to:**
- OpenSpace: $30/camera/month + hardware
- ViACT: $60/camera/month + setup

---

## Future Enhancements

### Roadmap

**Q1 2025**
- [ ] BIM overlay integration
- [ ] Improve PPE accuracy to 90%
- [ ] Add safety glasses detection

**Q2 2025**
- [ ] Advanced behavioral analysis
- [ ] Predictive incident modeling
- [ ] Multi-site management dashboard

**Q3 2025**
- [ ] Drone integration
- [ ] Photogrammetry
- [ ] Voice alerts

**Q4 2025**
- [ ] AR safety visualization
- [ ] Automated compliance documentation
- [ ] Blockchain audit trail
