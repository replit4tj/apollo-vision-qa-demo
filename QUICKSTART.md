# Quick Start Guide - 5 Minutes to Demo

## Prerequisites

Install these before starting:
```bash
# Check installations
python3 --version  # Should be 3.10+
docker --version   # Should be 20.10+
docker-compose --version  # Should be 2.0+
```

## Step 1: Generate Sample Images (1 min)

```bash
# Install required packages
pip3 install opencv-python numpy

# Generate 20 synthetic tyre images
python3 scripts/generate_samples.py

# Verify
ls -la data/samples/
# Should see 20 PNG files
```

## Step 2: Start Services (2 min)

```bash
# Build and start all services
make docker-up

# Or manually:
docker-compose build
docker-compose up -d

# Wait ~30 seconds for services to start
```

## Step 3: Open HMI (30 sec)

```bash
# Open in browser
open http://localhost:5173

# Or visit manually: http://localhost:5173
```

## Step 4: Run First Inspection (1 min)

1. **Select SKU**: Choose "215/60R16" from dropdown
2. **Click "Inspect Now"** button
3. **Observe Result**:
   - Live preview shows tyre image
   - Overlay appears with green contours
   - Result badge shows **PASS** or **FAIL**
   - Metrics displayed: fill, circularity, edge continuity
   - Latency shown (target: <150ms)

## Step 5: Enable Auto Trigger (30 sec)

1. Check **"Auto Trigger (3s)"** box
2. Watch table populate every 3 seconds
3. See mix of PASS/FAIL results
4. Click on different results to see overlays

## Demo Complete! 🎉

### What You've Just Seen

✅ **Full vision QA pipeline** - Color detection → Metrics → Decision
✅ **Real-time overlay** - Visual feedback on every inspection
✅ **Profile-based quality** - SKU-specific thresholds
✅ **Sub-150ms latency** - Fast enough for production
✅ **Mock PLC integration** - Results sent to webhook

### Next Steps

- **System Tab**: View statistics and health
- **Tuning Tab**: Inspect profile thresholds
- **Review Tab**: (Placeholder) Future gallery view
- **API Docs**: http://localhost:8080/docs

### Stop Services

```bash
make docker-down

# Or manually:
docker-compose down
```

## Troubleshooting

**Services won't start:**
```bash
docker-compose logs -f
```

**No images in preview:**
```bash
# Check if samples exist
ls data/samples/
# If empty, run: python3 scripts/generate_samples.py
```

**Port conflicts:**
```bash
# Check what's using ports
lsof -i :8080
lsof -i :5173
lsof -i :9090
```

## Stakeholder Demo Script

Use this 10-minute script for presentations:

### 1. Introduction (1 min)
"This is dotmark-qa, an edge vision QA system for tyre paint mark inspection. It detects yellow and red dots, donuts, and multiple marks, measuring quality metrics like fill, circularity, and edge continuity."

### 2. Manual Inspection (2 min)
- Show SKU selection
- Run single inspection
- Explain overlay (green = good, metrics shown)
- Point out latency (<150ms)

### 3. Auto Mode (2 min)
- Enable auto trigger
- Watch PASS/FAIL results stream in
- Click on FAIL result
- Show failure reasons (edge_gap, low_fill, etc.)

### 4. System View (2 min)
- Switch to System tab
- Show statistics (pass rate, avg latency)
- Show top failure reasons chart
- Demonstrate health monitoring

### 5. Tuning View (1 min)
- Switch to Tuning tab
- Show profile structure
- Explain threshold configurability
- Mention hot-reload feature

### 6. Production Path (2 min)
"For production deployment:
- Swap mock camera with Basler/IDS driver
- Connect to real PLC via Profinet/EtherNet/IP
- Tune thresholds on actual production data
- Optionally upgrade to ML-based segmentation (UNet/YOLO)"

## Key Selling Points

1. **Fast**: <150ms latency, suitable for inline inspection
2. **Reliable**: Comprehensive metrics with configurable thresholds
3. **Transparent**: Full visual overlay + metrics for every inspection
4. **Flexible**: Profile-based system supports multiple SKUs
5. **Production-Ready**: Mock components easily swappable
6. **Extensible**: Vision pipeline ready for ML upgrade

---

**Ready for questions!**
