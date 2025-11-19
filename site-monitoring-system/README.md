# Construction Site Monitoring System

A comprehensive computer vision-based monitoring system for construction site safety and progress tracking.

## Overview

This prototype implements a 5-layer architecture for construction site monitoring:

### Layer 1: Data Acquisition
- IP camera integration (RTSP/ONVIF support)
- Mobile camera support (iOS/Android)
- Extensible plugin architecture for future sources
- Real-time video streaming and frame capture

### Layer 2: Processing & Detection
- **Privacy Protection**: Face blurring, license plate anonymization
- **Safety Monitoring**: OSHA Fatal Four detection
  - Falls from heights
  - Struck-by objects
  - Caught-in/between hazards
  - Electrocution risks
- **Progress Monitoring**: 8-phase construction tracking
  - Site Preparation, Permits, Foundation
  - Framing
  - MEP (Plumbing, Electrical, HVAC)
  - Insulation & Drywall
  - Interior Finishes
  - Exterior Finishes & Landscaping
  - Final Inspections

### Layer 3: Intelligent Alerting & HITL
- Multi-channel notifications (push, email, SMS)
- Human-in-the-loop feedback system
- Smart alert filtering to prevent fatigue
- Daily digest and summary reports
- Confidence-based escalation

### Layer 4: Cloud Analytics & ML
- Google Cloud data lake integration
- ML model training pipeline
- Gamification features for safety compliance
- Predictive analytics and insights
- Continuous model improvement

### Layer 5: Integration & Visualization
- Procore API integration
- Real-time web dashboards
- Auto-compliance documentation
- RESTful API endpoints
- Webhook support

## Benchmarks

**Progress Monitoring**: Benchmarked against OpenSpace
- 360° photo capture equivalent through multi-camera support
- Automated progress tracking
- Timeline comparison views
- AI-powered anomaly detection

**Safety Monitoring**: Benchmarked against ViACT
- Real-time hazard detection
- PPE compliance monitoring
- Zone intrusion alerts
- Behavioral safety analysis

## Architecture

Built with:
- Python 3.11+
- FastAPI for APIs
- OpenCV & PyTorch for CV
- Google Cloud Platform
- PostgreSQL + TimescaleDB
- Redis for caching
- Docker & Kubernetes

## Quick Start

```bash
# Setup
pip install -r requirements.txt

# Configure
cp config/config.example.yaml config/config.yaml
# Edit config.yaml with your settings

# Run
docker-compose up

# Access
# API: http://localhost:8000
# Dashboard: http://localhost:3000
```

## Documentation

See `/docs` for:
- Architecture diagrams (UML)
- API documentation
- Integration guides
- Compliance reports
- Benchmark analysis

## License

MIT License - See LICENSE file
