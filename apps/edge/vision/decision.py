"""Decision engine for quality assessment."""
from typing import List, Tuple
from vision.analyzer import Mark
from profiles.loader import Profile
from core.logging import get_logger

logger = get_logger(__name__)


class DecisionEngine:
    """Quality decision engine."""

    def evaluate(
        self,
        marks: List[Mark],
        profile: Profile
    ) -> Tuple[str, List[str]]:
        """Evaluate marks against profile and return (result, reasons)."""
        reasons = []

        # Check count
        mark_count = len(marks)

        if mark_count < profile.count_min:
            if not (profile.allow_zero and mark_count == 0):
                reasons.append("wrong_count")

        if mark_count > profile.count_max:
            reasons.append("wrong_count")

        # Check each mark
        for i, mark in enumerate(marks):
            # Check color
            if mark.color not in profile.allowed_colors:
                reasons.append(f"wrong_color")
                continue

            # Check shape
            if mark.shape not in profile.shapes:
                reasons.append(f"unexpected_mark")
                continue

            # Check thresholds
            if mark.shape == "dot":
                dot_thresh = profile.thresholds.get("dot", {})

                if mark.metrics["fill"] < dot_thresh.get("fill_min", 0.85):
                    reasons.append("low_fill")

                if mark.metrics["circ"] < dot_thresh.get("circularity_min", 0.80):
                    reasons.append("poor_circularity")

                if mark.metrics["edge_cont"] < dot_thresh.get("edge_cont_min", 0.92):
                    reasons.append("edge_gap")

                if mark.metrics["overspray"] > dot_thresh.get("overspray_max", 0.05):
                    reasons.append("smear")

            elif mark.shape == "donut":
                donut_thresh = profile.thresholds.get("donut", {})

                if mark.metrics.get("ring_cont", 0) < donut_thresh.get("ring_cont_min", 0.95):
                    reasons.append("edge_gap")

                if mark.metrics.get("thickness_cov", 0) > donut_thresh.get("thickness_cov_max", 0.08):
                    reasons.append("poor_circularity")

                if mark.metrics["circ"] < donut_thresh.get("circularity_min", 0.75):
                    reasons.append("poor_circularity")

        # Deduplicate reasons
        reasons = list(set(reasons))

        result = "PASS" if not reasons else "FAIL"

        return result, reasons
