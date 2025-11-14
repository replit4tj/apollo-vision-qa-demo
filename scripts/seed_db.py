#!/usr/bin/env python3
"""Seed database with initial data."""
import sys
from pathlib import Path

# Add apps/edge to path
sys.path.insert(0, str(Path(__file__).parent.parent / "apps" / "edge"))

from storage.database import init_db
from core.logging import setup_logging

setup_logging("INFO")

if __name__ == "__main__":
    print("Initializing database...")
    init_db()
    print("Database initialized successfully!")
