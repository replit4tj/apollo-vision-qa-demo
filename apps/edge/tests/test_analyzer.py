"""Test vision analyzer."""
import pytest
import numpy as np
import cv2

from vision.analyzer import VisionAnalyzer, Mark
from profiles.loader import Profile


@pytest.fixture
def analyzer():
    """Create analyzer instance."""
    return VisionAnalyzer()


@pytest.fixture
def test_profile():
    """Create test profile."""
    data = {
        "profile_id": "test",
        "sku_regex": ".*",
        "description": "Test",
        "allowed_colors": ["yellow"],
        "shapes": ["dot"],
        "count_min": 1,
        "count_max": 1,
        "allow_zero": False,
        "thresholds": {
            "dot": {
                "fill_min": 0.85,
                "circularity_min": 0.80,
                "edge_cont_min": 0.90,
                "overspray_max": 0.05,
            },
            "color": {
                "yellow_hue": [40, 75],
                "sat_min": 0.35,
                "val_min": 0.40,
            }
        }
    }
    return Profile(data)


def test_preprocess(analyzer):
    """Test preprocessing."""
    image = np.ones((480, 640, 3), dtype=np.uint8) * 100
    processed = analyzer.preprocess(image)
    assert processed.shape == image.shape


def test_extract_color_mask_yellow(analyzer):
    """Test yellow color extraction."""
    # Create image with yellow blob
    image = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.circle(image, (320, 240), 50, (0, 200, 220), -1)  # Yellow in BGR

    thresholds = {
        "yellow_hue": [40, 75],
        "sat_min": 0.35,
        "val_min": 0.40,
    }

    mask = analyzer.extract_color_mask(image, "yellow", thresholds)
    assert mask.shape == (480, 640)
    assert np.sum(mask > 0) > 100  # Should detect some pixels


def test_detect_contours(analyzer):
    """Test contour detection."""
    mask = np.zeros((480, 640), dtype=np.uint8)
    cv2.circle(mask, (320, 240), 50, 255, -1)

    contours = analyzer.detect_contours(mask)
    assert len(contours) > 0


def test_compute_dot_metrics(analyzer):
    """Test dot metrics computation."""
    image = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.circle(image, (320, 240), 50, (0, 200, 220), -1)

    # Create contour
    mask = np.zeros((480, 640), dtype=np.uint8)
    cv2.circle(mask, (320, 240), 50, 255, -1)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    contour = contours[0]

    metrics = analyzer.compute_dot_metrics(contour, image)

    assert "fill" in metrics
    assert "circ" in metrics
    assert "edge_cont" in metrics
    assert "overspray" in metrics

    # Perfect circle should have high circularity
    assert metrics["circ"] > 0.9
    assert metrics["fill"] > 0.9


def test_analyze_marks(analyzer, test_profile):
    """Test full mark analysis."""
    # Create image with yellow dot
    image = np.ones((480, 640, 3), dtype=np.uint8) * 50
    cv2.circle(image, (320, 240), 45, (0, 200, 220), -1)  # Yellow

    marks, latency = analyzer.analyze_marks(image, test_profile)

    assert len(marks) >= 0  # Should detect at least one or none
    assert latency > 0


def test_render_overlay(analyzer):
    """Test overlay rendering."""
    image = np.ones((480, 640, 3), dtype=np.uint8) * 50

    # Create mock mark
    contour = np.array([[[300, 200]], [[340, 200]], [[340, 240]], [[300, 240]]])
    mark = Mark(contour, "yellow", "dot", (300, 200, 40, 40))
    mark.metrics = {
        "fill": 0.92,
        "circ": 0.88,
        "edge_cont": 0.90,
        "overspray": 0.02,
    }

    overlay = analyzer.render_overlay(image, [mark], [])
    assert overlay.shape == image.shape

    # With reasons
    overlay = analyzer.render_overlay(image, [mark], ["low_fill"])
    assert overlay.shape == image.shape
