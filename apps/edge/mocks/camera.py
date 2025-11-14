"""Mock camera for testing."""
import random
from pathlib import Path
from typing import Optional
import cv2
import numpy as np
import yaml
from core.logging import get_logger

logger = get_logger(__name__)


class MockCamera:
    """Mock camera that serves sample images."""

    def __init__(self, config_path: str = "./configs/camera.yaml"):
        with open(config_path, "r") as f:
            config = yaml.safe_load(f)

        self.config = config["camera"]
        self.mock_config = self.config.get("mock", {})
        self.sample_dir = Path(self.mock_config.get("sample_dir", "./data/samples"))
        self.loop = self.mock_config.get("loop", True)
        self.jitter = self.mock_config.get("jitter", {})

        # Load sample images
        self.samples = []
        self._load_samples()
        self.current_idx = 0

    def _load_samples(self):
        """Load sample images from directory."""
        if not self.sample_dir.exists():
            logger.warning(f"Sample directory not found: {self.sample_dir}")
            return

        for ext in ["*.png", "*.jpg", "*.jpeg"]:
            for img_path in self.sample_dir.glob(ext):
                self.samples.append(img_path)

        logger.info(f"Loaded {len(self.samples)} sample images")

    def capture(self) -> Optional[np.ndarray]:
        """Capture an image."""
        if not self.samples:
            # Generate blank image
            return self._generate_blank()

        # Get next sample
        img_path = self.samples[self.current_idx]
        image = cv2.imread(str(img_path))

        if image is None:
            logger.error(f"Failed to load image: {img_path}")
            return self._generate_blank()

        # Apply jitter
        if self.jitter:
            image = self._apply_jitter(image)

        # Advance index
        self.current_idx = (self.current_idx + 1) % len(self.samples) if self.loop else min(self.current_idx + 1, len(self.samples) - 1)

        return image

    def _apply_jitter(self, image: np.ndarray) -> np.ndarray:
        """Apply random jitter to image."""
        # Brightness jitter
        brightness = self.jitter.get("brightness", 0.0)
        if brightness > 0:
            factor = 1.0 + random.uniform(-brightness, brightness)
            image = np.clip(image * factor, 0, 255).astype(np.uint8)

        # Hue jitter
        hue_shift = self.jitter.get("hue", 0)
        if hue_shift > 0:
            hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype(np.float32)
            hsv[:, :, 0] += random.uniform(-hue_shift, hue_shift)
            hsv[:, :, 0] = np.clip(hsv[:, :, 0], 0, 180)
            image = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)

        return image

    def _generate_blank(self) -> np.ndarray:
        """Generate blank image."""
        width = self.config.get("width", 640)
        height = self.config.get("height", 480)
        return np.ones((height, width, 3), dtype=np.uint8) * 200

    def get_status(self) -> dict:
        """Get camera status."""
        return {
            "type": "mock",
            "samples": len(self.samples),
            "current_idx": self.current_idx,
            "fps": self.config.get("fps", 30)
        }


# Global instance
mock_camera = MockCamera()
