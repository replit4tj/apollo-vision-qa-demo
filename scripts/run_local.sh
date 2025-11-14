#!/bin/bash
# Run all services locally

set -e

echo "Starting dotmark-qa services..."
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "Error: python3 not found"
    exit 1
fi

# Check if Node is available
if ! command -v node &> /dev/null; then
    echo "Error: node not found"
    exit 1
fi

# Generate samples if not exist
if [ ! -d "data/samples" ] || [ -z "$(ls -A data/samples)" ]; then
    echo "Generating sample images..."
    python3 scripts/generate_samples.py
fi

# Initialize database
echo "Initializing database..."
python3 scripts/seed_db.py

echo ""
echo "Services will be started in separate terminals."
echo "Please run the following commands in separate terminal windows:"
echo ""
echo "Terminal 1 (Edge Service):"
echo "  cd apps/edge && pip install -r requirements.txt && python main.py"
echo ""
echo "Terminal 2 (HMI):"
echo "  cd apps/hmi && npm install && npm run dev"
echo ""
echo "Terminal 3 (Mock PLC):"
echo "  cd apps/mock-plc && npm install && npm start"
echo ""
echo "Then access HMI at http://localhost:5173"
echo ""
