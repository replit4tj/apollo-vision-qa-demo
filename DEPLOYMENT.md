# Deployment Guide

## Prerequisites

### For Docker Deployment
- Docker 20.10+
- Docker Compose 2.0+
- 4GB RAM minimum
- 10GB disk space

### For Local Development
- Python 3.10+
- Node.js 18+
- npm 9+
- 8GB RAM recommended

## Quick Start (Docker)

### 1. Generate Sample Data
```bash
# Install Python dependencies for sample generation
pip3 install opencv-python numpy

# Generate 20 synthetic tyre images
python3 scripts/generate_samples.py
```

### 2. Build and Start Services
```bash
# Build all Docker images
docker-compose build

# Start all services in detached mode
docker-compose up -d

# Check logs
docker-compose logs -f
```

### 3. Access Services
- **HMI**: http://localhost:5173
- **API Documentation**: http://localhost:8080/docs
- **Mock PLC**: Check terminal logs

### 4. Stop Services
```bash
docker-compose down
```

## Local Development Setup

### Backend (Edge Service)

```bash
# Navigate to edge service
cd apps/edge

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Generate samples (if not done)
cd ../..
python3 scripts/generate_samples.py

# Initialize database
python3 scripts/seed_db.py

# Run edge service
cd apps/edge
python main.py
```

Service runs on http://localhost:8080

### Frontend (HMI)

```bash
# Navigate to HMI
cd apps/hmi

# Install dependencies
npm install

# Start development server
npm run dev
```

Service runs on http://localhost:5173

### Mock PLC

```bash
# Navigate to mock PLC
cd apps/mock-plc

# Install dependencies
npm install

# Start server
npm start
```

Service runs on http://localhost:9090

## Testing

### Backend Tests
```bash
cd apps/edge
pytest -v
```

### Build Production HMI
```bash
cd apps/hmi
npm run build
```

## Environment Variables

Create `.env` file in project root:

```env
# Edge Service
DEBUG=false
DATABASE_URL=sqlite:///./dotmark_qa.db
PLC_WEBHOOK_URL=http://localhost:9090/result
PLC_ENABLED=true

# Camera
CAMERA_CONFIG_PATH=./configs/camera.yaml
PROFILES_CONFIG_PATH=./configs/profiles.yaml
```

## Production Deployment

### 1. Replace Mock Camera
Edit `apps/edge/mocks/camera.py` or create new camera driver:

```python
from your_camera_sdk import Camera

class ProductionCamera:
    def __init__(self):
        self.camera = Camera()
        self.camera.connect()

    def capture(self):
        return self.camera.grab_image()
```

### 2. Replace Mock PLC
Implement real PLC I/O using appropriate library (e.g., pycomm3 for Allen-Bradley, snap7 for Siemens).

### 3. Update Profiles
Edit `configs/profiles.yaml` with actual SKUs and thresholds tuned on production data.

### 4. SSL/TLS
Add HTTPS reverse proxy (nginx, traefik) in front of services.

### 5. Authentication
Implement auth middleware in FastAPI and HMI.

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'cv2'"
```bash
pip install opencv-python-headless
```

### Issue: "Port already in use"
```bash
# Check what's using the port
lsof -i :8080
# Kill the process or change port in config
```

### Issue: "Database locked"
```bash
# Stop all services
docker-compose down
# Remove database
rm *.db
# Restart
docker-compose up -d
```

### Issue: "WebSocket connection failed"
- Check edge service is running: `curl http://localhost:8080/api/health`
- Check CORS settings in `apps/edge/core/config.py`
- Check browser console for errors

### Issue: "No sample images"
```bash
# Generate samples
python3 scripts/generate_samples.py

# Verify
ls -la data/samples/
```

## Performance Tuning

### Reduce Latency
1. Decrease ROI size in `configs/camera.yaml`
2. Disable denoising: `denoise: false`
3. Use smaller downscale_max value
4. Simplify contour approximation

### Improve Accuracy
1. Tune thresholds in `configs/profiles.yaml`
2. Increase denoise_h for noisy images
3. Enable CLAHE: `clahe: true`
4. Collect real production data and retrain

## Monitoring

### Health Check
```bash
curl http://localhost:8080/api/health
```

### View Logs
```bash
# Docker
docker-compose logs -f edge

# Local
# Logs are JSON formatted to stdout
```

### Metrics
Access http://localhost:5173 → System tab for:
- Total inspections
- Pass/fail rate
- Average latency
- Top failure reasons

## Backup and Restore

### Backup Database
```bash
cp dotmark_qa.db dotmark_qa_backup_$(date +%Y%m%d).db
```

### Backup Overlays
```bash
tar -czf overlays_backup_$(date +%Y%m%d).tar.gz apps/edge/static/overlays/
```

### Restore
```bash
cp dotmark_qa_backup_YYYYMMDD.db dotmark_qa.db
```

## Scaling

### Horizontal Scaling
- Deploy multiple edge instances behind load balancer
- Use shared database (PostgreSQL instead of SQLite)
- Store overlays in S3/object storage

### Vertical Scaling
- Increase container memory/CPU limits
- Use GPU for ML-based segmentation
- Optimize image processing pipeline

## License

MIT - See LICENSE file
