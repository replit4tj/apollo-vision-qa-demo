"""Vision analysis pipeline for paint mark detection."""
import time
from typing import Tuple, List, Optional
import cv2
import numpy as np
from skimage.measure import label, regionprops
from scipy import stats
from core.schemas import MarkMetrics
from core.logging import get_logger

logger = get_logger(__name__)


class Mark:
    """Detected paint mark."""

    def __init__(
        self,
        contour: np.ndarray,
        color: str,
        shape: str,
        bbox: Tuple[int, int, int, int]
    ):
        self.contour = contour
        self.color = color
        self.shape = shape
        self.bbox = bbox
        self.metrics = {}


class VisionAnalyzer:
    """Paint mark vision analyzer."""

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.denoise = self.config.get("denoise", True)
        self.denoise_h = self.config.get("denoise_h", 5)

    def preprocess(self, image: np.ndarray) -> np.ndarray:
        """Preprocess image."""
        # Denoise
        if self.denoise:
            image = cv2.fastNlMeansDenoisingColored(image, None, self.denoise_h, self.denoise_h, 7, 21)

        return image

    def extract_color_mask(
        self,
        image: np.ndarray,
        color: str,
        thresholds: dict
    ) -> np.ndarray:
        """Extract color mask using HSV."""
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

        if color == "yellow":
            hue_range = thresholds.get("yellow_hue", [40, 75])
            lower = np.array([hue_range[0], int(thresholds.get("sat_min", 0.35) * 255), int(thresholds.get("val_min", 0.4) * 255)])
            upper = np.array([hue_range[1], 255, 255])
            mask = cv2.inRange(hsv, lower, upper)

        elif color == "red":
            # Red wraps around hue circle
            hue_low = thresholds.get("red_hue_low", [-10, 10])
            hue_high = thresholds.get("red_hue_high", [170, 180])
            sat_min = int(thresholds.get("sat_min", 0.35) * 255)
            val_min = int(thresholds.get("val_min", 0.4) * 255)

            lower1 = np.array([0, sat_min, val_min])
            upper1 = np.array([max(0, hue_low[1]), 255, 255])
            mask1 = cv2.inRange(hsv, lower1, upper1)

            lower2 = np.array([hue_high[0], sat_min, val_min])
            upper2 = np.array([180, 255, 255])
            mask2 = cv2.inRange(hsv, lower2, upper2)

            mask = cv2.bitwise_or(mask1, mask2)
        else:
            mask = np.zeros(image.shape[:2], dtype=np.uint8)

        # Morphology to clean up
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

        return mask

    def detect_contours(self, mask: np.ndarray, min_area: int = 100) -> List[np.ndarray]:
        """Detect contours in mask."""
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        # Filter by minimum area
        contours = [c for c in contours if cv2.contourArea(c) >= min_area]
        return contours

    def classify_shape(self, contour: np.ndarray) -> str:
        """Classify shape as dot or donut."""
        # Simple heuristic: check for inner contour
        mask = np.zeros((1000, 1000), dtype=np.uint8)
        x, y, w, h = cv2.boundingRect(contour)
        offset_contour = contour - [x - 100, y - 100]
        cv2.drawContours(mask, [offset_contour], -1, 255, -1)

        # Check for holes (inner contours)
        inner_contours, hierarchy = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
        if hierarchy is not None and len(hierarchy[0]) > 1:
            # Has inner contour -> donut
            return "donut"
        return "dot"

    def compute_dot_metrics(self, contour: np.ndarray, image: np.ndarray) -> dict:
        """Compute dot quality metrics."""
        area = cv2.contourArea(contour)
        perimeter = cv2.arcLength(contour, True)

        # Circularity
        circularity = 4 * np.pi * area / (perimeter ** 2) if perimeter > 0 else 0.0
        circularity = min(1.0, circularity)

        # Fit circle
        (cx, cy), radius = cv2.minEnclosingCircle(contour)
        circle_area = np.pi * radius ** 2

        # Fill ratio
        fill = area / circle_area if circle_area > 0 else 0.0

        # Edge continuity using Canny
        x, y, w, h = cv2.boundingRect(contour)
        roi = image[y:y+h, x:x+w]
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY) if len(roi.shape) == 3 else roi
        edges = cv2.Canny(gray, 50, 150)

        # Create mask for expected circle
        mask_circle = np.zeros_like(edges)
        cv2.circle(mask_circle, (int(cx - x), int(cy - y)), int(radius), 255, 2)

        # Edge continuity = overlap between detected edges and expected circle
        overlap = cv2.bitwise_and(edges, mask_circle)
        edge_cont = np.sum(overlap > 0) / (np.sum(mask_circle > 0) + 1e-6)
        edge_cont = min(1.0, edge_cont)

        # Overspray (area outside ideal circle)
        mask_full = np.zeros(image.shape[:2], dtype=np.uint8)
        cv2.drawContours(mask_full, [contour], -1, 255, -1)
        mask_ideal = np.zeros_like(mask_full)
        cv2.circle(mask_ideal, (int(cx), int(cy)), int(radius), 255, -1)

        overspray_area = np.sum((mask_full > 0) & (mask_ideal == 0))
        overspray = overspray_area / (area + 1e-6)
        overspray = min(1.0, overspray)

        return {
            "fill": float(fill),
            "circ": float(circularity),
            "edge_cont": float(edge_cont),
            "overspray": float(overspray),
            "ring_cont": None,
            "thickness_cov": None
        }

    def compute_donut_metrics(self, contour: np.ndarray, image: np.ndarray) -> dict:
        """Compute donut quality metrics."""
        # Basic circularity
        area = cv2.contourArea(contour)
        perimeter = cv2.arcLength(contour, True)
        circularity = 4 * np.pi * area / (perimeter ** 2) if perimeter > 0 else 0.0
        circularity = min(1.0, circularity)

        # Extract ring (approximate)
        x, y, w, h = cv2.boundingRect(contour)
        roi = image[y:y+h, x:x+w]

        # Ring continuity: check perimeter coverage
        # Use contour perimeter vs ideal circle
        (cx, cy), radius = cv2.minEnclosingCircle(contour)
        ideal_perimeter = 2 * np.pi * radius
        ring_cont = min(1.0, perimeter / (ideal_perimeter + 1e-6))

        # Thickness CoV: measure variation in ring thickness
        # Simple approximation: fit inner and outer radius
        moments = cv2.moments(contour)
        if moments["m00"] > 0:
            # Approximate inner radius (rough heuristic)
            inner_radius = radius * 0.7  # Assume ~70% inner
            thickness = radius - inner_radius
            # Coefficient of variation (simplified)
            thickness_cov = 0.05  # Placeholder for demo
        else:
            thickness_cov = 0.0

        return {
            "fill": 0.0,  # Not applicable for donut
            "circ": float(circularity),
            "edge_cont": float(ring_cont),
            "overspray": 0.0,
            "ring_cont": float(ring_cont),
            "thickness_cov": float(thickness_cov)
        }

    def analyze_marks(
        self,
        image: np.ndarray,
        profile: "Profile"
    ) -> Tuple[List[Mark], float]:
        """Analyze image for paint marks."""
        start = time.time()

        # Preprocess
        processed = self.preprocess(image)

        # Detect marks for each allowed color
        all_marks = []

        for color in profile.allowed_colors:
            # Extract color mask
            mask = self.extract_color_mask(processed, color, profile.thresholds.get("color", {}))

            # Detect contours
            contours = self.detect_contours(mask)

            for contour in contours:
                # Classify shape
                shape = self.classify_shape(contour)

                # Skip if not allowed
                if shape not in profile.shapes:
                    continue

                # Compute metrics
                bbox = cv2.boundingRect(contour)

                if shape == "dot":
                    metrics = self.compute_dot_metrics(contour, image)
                else:  # donut
                    metrics = self.compute_donut_metrics(contour, image)

                mark = Mark(contour, color, shape, bbox)
                mark.metrics = metrics
                all_marks.append(mark)

        # Check spacing for multi-dot
        if profile.count_min > 1:
            min_spacing = profile.thresholds.get("dot", {}).get("min_spacing", 50)
            all_marks = self._filter_by_spacing(all_marks, min_spacing)

        latency = (time.time() - start) * 1000
        return all_marks, latency

    def _filter_by_spacing(self, marks: List[Mark], min_spacing: int) -> List[Mark]:
        """Filter marks by minimum spacing."""
        if len(marks) <= 1:
            return marks

        # Compute centroids
        centroids = []
        for mark in marks:
            x, y, w, h = mark.bbox
            centroids.append((x + w/2, y + h/2))

        # Keep marks with sufficient spacing
        keep = [True] * len(marks)
        for i in range(len(marks)):
            for j in range(i + 1, len(marks)):
                dist = np.sqrt((centroids[i][0] - centroids[j][0])**2 +
                               (centroids[i][1] - centroids[j][1])**2)
                if dist < min_spacing:
                    # Keep the larger one
                    if cv2.contourArea(marks[i].contour) < cv2.contourArea(marks[j].contour):
                        keep[i] = False
                    else:
                        keep[j] = False

        return [m for i, m in enumerate(marks) if keep[i]]

    def render_overlay(
        self,
        image: np.ndarray,
        marks: List[Mark],
        reasons: List[str]
    ) -> np.ndarray:
        """Render overlay with annotations."""
        overlay = image.copy()

        for mark in marks:
            # Color code: green=good, yellow=warning, red=bad
            color_bgr = (0, 255, 0)  # Default green

            # Draw contour
            cv2.drawContours(overlay, [mark.contour], -1, color_bgr, 2)

            # Draw bounding box
            x, y, w, h = mark.bbox
            cv2.rectangle(overlay, (x, y), (x + w, y + h), color_bgr, 1)

            # Annotate metrics
            text = f"{mark.color[0].upper()}.{mark.shape[:3]} "
            text += f"F:{mark.metrics['fill']:.2f} C:{mark.metrics['circ']:.2f}"

            cv2.putText(
                overlay, text, (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.4, color_bgr, 1
            )

            # Draw fitted circle for dots
            if mark.shape == "dot":
                (cx, cy), radius = cv2.minEnclosingCircle(mark.contour)
                cv2.circle(overlay, (int(cx), int(cy)), int(radius), (255, 0, 255), 1)

        # Add result summary
        result_text = "PASS" if not reasons else "FAIL"
        result_color = (0, 255, 0) if not reasons else (0, 0, 255)

        cv2.putText(
            overlay, result_text, (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX, 1.0, result_color, 2
        )

        if reasons:
            y_offset = 60
            for reason in reasons[:5]:  # Show max 5 reasons
                cv2.putText(
                    overlay, f"- {reason}", (10, y_offset),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1
                )
                y_offset += 25

        return overlay
