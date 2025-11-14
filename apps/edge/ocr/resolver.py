"""OCR-based profile resolver."""
import re
from typing import Optional, Tuple
import cv2
import numpy as np
try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False

from profiles.loader import Profile, profile_loader
from core.logging import get_logger

logger = get_logger(__name__)


class OCRResolver:
    """Resolve profile from tyre sidewall text."""

    def __init__(self):
        self.enabled = TESSERACT_AVAILABLE
        if not self.enabled:
            logger.warning("Tesseract not available, OCR disabled")

    def extract_roi(self, image: np.ndarray) -> np.ndarray:
        """Extract text region from image (simple heuristic)."""
        # Simple approach: use center horizontal band
        h, w = image.shape[:2]
        roi = image[int(h * 0.4):int(h * 0.6), :]
        return roi

    def extract_text(self, image: np.ndarray) -> str:
        """Extract text from image using OCR."""
        if not self.enabled:
            return ""

        # Preprocess for OCR
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1]

        try:
            text = pytesseract.image_to_string(gray, config="--psm 7")
            return text.strip()
        except Exception as e:
            logger.error("OCR failed", extra={"error": str(e)})
            return ""

    def parse_sku(self, text: str) -> Optional[str]:
        """Parse SKU from text."""
        # Match pattern like 215/60R16, 225/55R17, etc.
        pattern = r"\d{3}/\d{2}R\d{2}"
        match = re.search(pattern, text)
        if match:
            return match.group(0)
        return None

    def resolve_profile(
        self,
        image: np.ndarray,
        manual_sku: Optional[str] = None
    ) -> Tuple[Optional[str], Optional[Profile]]:
        """Resolve profile from image or manual SKU."""
        sku = manual_sku

        if not sku and self.enabled:
            # Try OCR
            roi = self.extract_roi(image)
            text = self.extract_text(roi)
            sku = self.parse_sku(text)

            if sku:
                logger.info("SKU extracted via OCR", extra={"sku": sku, "text": text})

        if sku:
            profile = profile_loader.resolve_by_sku(sku)
            return sku, profile

        return None, None


# Global instance
ocr_resolver = OCRResolver()
