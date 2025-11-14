"""Test decision engine."""
import pytest
import numpy as np

from vision.analyzer import Mark
from vision.decision import DecisionEngine
from profiles.loader import Profile


@pytest.fixture
def engine():
    """Create decision engine."""
    return DecisionEngine()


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
            }
        }
    }
    return Profile(data)


def create_mark(color="yellow", shape="dot", metrics=None):
    """Create a test mark."""
    contour = np.array([[[100, 100]], [[140, 100]], [[140, 140]], [[100, 140]]])
    mark = Mark(contour, color, shape, (100, 100, 40, 40))

    if metrics is None:
        metrics = {
            "fill": 0.90,
            "circ": 0.85,
            "edge_cont": 0.92,
            "overspray": 0.03,
        }

    mark.metrics = metrics
    return mark


def test_pass_decision(engine, test_profile):
    """Test PASS decision."""
    mark = create_mark()
    result, reasons = engine.evaluate([mark], test_profile)

    assert result == "PASS"
    assert len(reasons) == 0


def test_fail_low_fill(engine, test_profile):
    """Test FAIL due to low fill."""
    mark = create_mark(metrics={
        "fill": 0.70,  # Below threshold
        "circ": 0.85,
        "edge_cont": 0.92,
        "overspray": 0.03,
    })

    result, reasons = engine.evaluate([mark], test_profile)

    assert result == "FAIL"
    assert "low_fill" in reasons


def test_fail_poor_circularity(engine, test_profile):
    """Test FAIL due to poor circularity."""
    mark = create_mark(metrics={
        "fill": 0.90,
        "circ": 0.70,  # Below threshold
        "edge_cont": 0.92,
        "overspray": 0.03,
    })

    result, reasons = engine.evaluate([mark], test_profile)

    assert result == "FAIL"
    assert "poor_circularity" in reasons


def test_fail_edge_gap(engine, test_profile):
    """Test FAIL due to edge gap."""
    mark = create_mark(metrics={
        "fill": 0.90,
        "circ": 0.85,
        "edge_cont": 0.80,  # Below threshold
        "overspray": 0.03,
    })

    result, reasons = engine.evaluate([mark], test_profile)

    assert result == "FAIL"
    assert "edge_gap" in reasons


def test_fail_overspray(engine, test_profile):
    """Test FAIL due to overspray."""
    mark = create_mark(metrics={
        "fill": 0.90,
        "circ": 0.85,
        "edge_cont": 0.92,
        "overspray": 0.10,  # Above threshold
    })

    result, reasons = engine.evaluate([mark], test_profile)

    assert result == "FAIL"
    assert "smear" in reasons


def test_fail_wrong_count(engine, test_profile):
    """Test FAIL due to wrong count."""
    # No marks
    result, reasons = engine.evaluate([], test_profile)
    assert result == "FAIL"
    assert "wrong_count" in reasons

    # Too many marks
    marks = [create_mark(), create_mark()]
    result, reasons = engine.evaluate(marks, test_profile)
    assert result == "FAIL"
    assert "wrong_count" in reasons


def test_allow_zero(engine):
    """Test allow_zero flag."""
    data = {
        "profile_id": "test",
        "sku_regex": ".*",
        "description": "Test",
        "allowed_colors": ["yellow"],
        "shapes": ["dot"],
        "count_min": 0,
        "count_max": 1,
        "allow_zero": True,
        "thresholds": {"dot": {}}
    }
    profile = Profile(data)

    result, reasons = engine.evaluate([], profile)
    assert result == "PASS"


def test_wrong_color(engine, test_profile):
    """Test FAIL due to wrong color."""
    mark = create_mark(color="red")  # Profile expects yellow

    result, reasons = engine.evaluate([mark], test_profile)
    assert result == "FAIL"
    assert "wrong_color" in reasons
