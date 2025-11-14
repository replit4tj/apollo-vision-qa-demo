.PHONY: help setup samples test clean docker-build docker-up docker-down

help:
	@echo "dotmark-qa - Tyre Paint Mark QA System"
	@echo ""
	@echo "Available targets:"
	@echo "  setup        - Setup local development environment"
	@echo "  samples      - Generate sample images"
	@echo "  test         - Run backend tests"
	@echo "  docker-build - Build Docker images"
	@echo "  docker-up    - Start Docker services"
	@echo "  docker-down  - Stop Docker services"
	@echo "  clean        - Clean generated files"

setup:
	@echo "Setting up local environment..."
	cd apps/edge && pip install -r requirements.txt
	cd apps/hmi && npm install
	cd apps/mock-plc && npm install
	python3 scripts/seed_db.py
	@echo "Setup complete!"

samples:
	@echo "Generating sample images..."
	python3 scripts/generate_samples.py

test:
	@echo "Running backend tests..."
	cd apps/edge && pytest

docker-build:
	@echo "Building Docker images..."
	docker-compose build

docker-up: samples
	@echo "Starting Docker services..."
	docker-compose up -d
	@echo ""
	@echo "Services started:"
	@echo "  HMI:      http://localhost:5173"
	@echo "  API:      http://localhost:8080/docs"
	@echo "  Mock PLC: http://localhost:9090/health"

docker-down:
	@echo "Stopping Docker services..."
	docker-compose down

clean:
	@echo "Cleaning generated files..."
	rm -rf apps/edge/__pycache__
	rm -rf apps/edge/**/__pycache__
	rm -rf apps/edge/.pytest_cache
	rm -rf apps/edge/static/overlays/*.png
	rm -rf data/captures
	rm -f *.db
	@echo "Clean complete!"
