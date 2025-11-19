# Quick Start Guide

Get the Construction Site Monitoring System running in 5 minutes!

## Prerequisites

- Python 3.11+
- Docker & Docker Compose
- Git
- (Optional) Google Cloud Platform account

## Option 1: Quick Demo (No Setup Required)

Run the demo to see all features:

```bash
cd site-monitoring-system
python tests/demo.py
```

This will demonstrate:
- ✅ Camera acquisition
- ✅ Privacy protection
- ✅ Safety detection (OSHA Fatal Four)
- ✅ Progress monitoring
- ✅ Intelligent alerting
- ✅ Gamification
- ✅ API integration

## Option 2: Local Development Setup

### 1. Clone and Setup

```bash
cd site-monitoring-system

# Install Python dependencies
pip install -r requirements.txt

# Copy example config
cp config/config.example.yaml config/config.yaml

# Edit config as needed
nano config/config.yaml
```

### 2. Run with Docker Compose

```bash
cd deployment
docker-compose up -d
```

This starts:
- ✅ API server (port 8000)
- ✅ PostgreSQL with TimescaleDB
- ✅ Redis cache
- ✅ Prometheus metrics
- ✅ Grafana dashboards
- ✅ Nginx reverse proxy

### 3. Access Services

- **API Documentation**: http://localhost:8000/docs
- **API Health**: http://localhost:8000/health
- **Grafana Dashboards**: http://localhost:3001 (admin/admin)
- **Prometheus**: http://localhost:9090

### 4. Add Your First Camera

```bash
curl -X POST http://localhost:8000/cameras \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Main Entrance",
    "type": "ip_camera",
    "location": "Gate 1",
    "url": "rtsp://your-camera-ip:554/stream",
    "credentials": {
      "username": "admin",
      "password": "password"
    }
  }'
```

### 5. View Real-time Alerts

```bash
# List recent alerts
curl http://localhost:8000/alerts

# Get specific alert
curl http://localhost:8000/alerts/{alert_id}

# Acknowledge alert
curl -X POST http://localhost:8000/alerts/{alert_id}/acknowledge?user_id=manager
```

### 6. Check Progress

```bash
# Get current progress
curl http://localhost:8000/progress

# Get progress timeline
curl http://localhost:8000/progress/timeline?days=30
```

### 7. Submit Feedback

```bash
curl -X POST http://localhost:8000/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "alert_id": "alert-123",
    "feedback_type": "true_positive",
    "user_id": "safety_manager",
    "comments": "Confirmed incident"
  }'
```

## Option 3: Production Deployment (Kubernetes)

### 1. Build and Push Docker Image

```bash
cd deployment

# Build image
docker build -t gcr.io/your-project/construction-monitor:latest -f Dockerfile ..

# Push to registry
docker push gcr.io/your-project/construction-monitor:latest
```

### 2. Deploy to Kubernetes

```bash
# Create namespace and deploy
kubectl apply -f kubernetes/deployment.yaml

# Check status
kubectl get pods -n construction-monitor

# Get external IP
kubectl get svc api-service -n construction-monitor
```

### 3. Configure DNS

Point your domain to the LoadBalancer IP:

```
api.construction-monitor.com → {EXTERNAL_IP}
```

### 4. Setup SSL/TLS

```bash
# Install cert-manager (if not already)
kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.13.0/cert-manager.yaml

# Certificate will be auto-provisioned via Let's Encrypt
```

## Configuration

### Essential Configuration

Edit `config/config.yaml`:

```yaml
# Camera settings
cameras:
  max_concurrent: 10
  frame_rate: 5
  resolution:
    width: 1920
    height: 1080

# Processing
processing:
  privacy:
    blur_faces: true
    blur_license_plates: true

  safety:
    confidence_threshold: 0.5
    enable_fatal_four: true

# Alerting
alerting:
  channels:
    - email
    - push
  suppression_window_minutes: 30

  notifications:
    email:
      smtp_host: "smtp.gmail.com"
      from_address: "alerts@your-domain.com"

# Google Cloud (if using)
analytics:
  data_lake:
    project_id: "your-gcp-project"
    bucket_name: "your-bucket"
```

### Environment Variables

Create `.env` file:

```bash
# Database
DB_USER=postgres
DB_PASSWORD=your_secure_password
DB_NAME=construction_monitor

# Google Cloud
GCP_PROJECT_ID=your-project
GOOGLE_APPLICATION_CREDENTIALS=/path/to/credentials.json

# API Keys
FCM_API_KEY=your_fcm_key
TWILIO_ACCOUNT_SID=your_twilio_sid
TWILIO_AUTH_TOKEN=your_twilio_token
SENDGRID_API_KEY=your_sendgrid_key

# Procore
PROCORE_CLIENT_ID=your_client_id
PROCORE_CLIENT_SECRET=your_client_secret
PROCORE_COMPANY_ID=your_company_id

# Security
JWT_SECRET=your_random_secret_key
```

## Testing

### Run Unit Tests

```bash
pytest tests/ -v
```

### Run Integration Tests

```bash
pytest tests/integration/ -v
```

### Load Testing

```bash
# Install locust
pip install locust

# Run load test
locust -f tests/load_test.py --host=http://localhost:8000
```

## Monitoring

### View Logs

```bash
# Docker Compose
docker-compose logs -f api

# Kubernetes
kubectl logs -f deployment/api-deployment -n construction-monitor

# Follow camera worker logs
kubectl logs -f deployment/camera-worker-deployment -n construction-monitor
```

### Metrics & Dashboards

Access Grafana: http://localhost:3001

Pre-configured dashboards:
- System Overview
- Camera Health
- Detection Performance
- Alert Statistics
- API Performance

### Health Checks

```bash
# API health
curl http://localhost:8000/health

# Database connectivity
docker-compose exec postgres pg_isready

# Redis connectivity
docker-compose exec redis redis-cli ping
```

## Troubleshooting

### Camera Not Connecting

```bash
# Test RTSP connection
ffmpeg -i rtsp://camera-ip:554/stream -frames:v 1 test.jpg

# Check camera logs
kubectl logs -f deployment/camera-worker-deployment -n construction-monitor
```

### High False Positive Rate

1. Adjust confidence threshold in `config.yaml`:
   ```yaml
   processing:
     safety:
       confidence_threshold: 0.7  # Increase from 0.5
   ```

2. Submit HITL feedback to improve model

3. Check `/analytics/summary` for accuracy metrics

### Alerts Not Sending

1. Check notification service logs:
   ```bash
   docker-compose logs notification-service
   ```

2. Verify credentials in `.env` file

3. Test notification endpoints:
   ```bash
   curl http://localhost:8000/test/email
   ```

### Performance Issues

1. Scale up workers:
   ```bash
   kubectl scale deployment camera-worker-deployment --replicas=5
   ```

2. Reduce frame rate:
   ```yaml
   cameras:
     frame_rate: 2  # Reduce from 5
   ```

3. Enable Redis caching for API responses

## API Examples

### Python

```python
import requests

# Add camera
response = requests.post('http://localhost:8000/cameras', json={
    'name': 'Work Zone Camera',
    'type': 'ip_camera',
    'url': 'rtsp://192.168.1.100:554/stream'
})
camera_id = response.json()['id']

# Get alerts
alerts = requests.get('http://localhost:8000/alerts').json()

# Submit feedback
requests.post('http://localhost:8000/feedback', json={
    'alert_id': alerts[0]['id'],
    'feedback_type': 'true_positive',
    'user_id': 'manager'
})
```

### JavaScript

```javascript
// Add camera
fetch('http://localhost:8000/cameras', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    name: 'Work Zone Camera',
    type: 'ip_camera',
    url: 'rtsp://192.168.1.100:554/stream'
  })
});

// Get real-time updates via WebSocket
const ws = new WebSocket('ws://localhost:8000/ws/alerts');
ws.onmessage = (event) => {
  const alert = JSON.parse(event.data);
  console.log('New alert:', alert);
};
```

### cURL

```bash
# Get analytics summary
curl http://localhost:8000/analytics/summary?days=7

# Get leaderboard
curl http://localhost:8000/gamification/leaderboard?limit=10

# Export compliance report
curl -X POST http://localhost:8000/reports/export \
  -d "report_type=compliance&format=pdf"
```

## Procore Integration

### 1. Get Procore Credentials

1. Log in to Procore
2. Go to Developer Tools
3. Create new app
4. Copy Client ID and Secret

### 2. Configure

Add to `config.yaml`:

```yaml
integrations:
  procore:
    enabled: true
    client_id: "${PROCORE_CLIENT_ID}"
    client_secret: "${PROCORE_CLIENT_SECRET}"
    company_id: "12345"
    auto_sync: true
```

### 3. Verify Integration

```bash
# Test Procore connection
curl http://localhost:8000/integrations/procore/test

# Sync project data
curl -X POST http://localhost:8000/integrations/procore/sync?project_id=12345
```

## Next Steps

1. **Review Documentation**
   - `docs/ARCHITECTURE.md` - System architecture
   - `docs/BENCHMARK_ANALYSIS.md` - Industry comparison
   - `architecture/*.puml` - UML diagrams

2. **Customize Detection**
   - Train models with your site data
   - Adjust confidence thresholds
   - Define custom zones

3. **Setup Integrations**
   - Connect to Procore
   - Configure notification channels
   - Setup webhooks

4. **Production Checklist**
   - [ ] Configure SSL/TLS
   - [ ] Setup monitoring alerts
   - [ ] Configure backups
   - [ ] Load test
   - [ ] Security audit
   - [ ] Team training

## Support

- **Documentation**: `/docs` directory
- **Issues**: GitHub Issues
- **API Docs**: http://localhost:8000/docs

## License

MIT License - See LICENSE file
