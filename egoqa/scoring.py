"""Rubric scoring, first-visible-error detection, and A/B comparison.

This mirrors how an AI video evaluator grades a generated/physical-AI clip:
score each rubric dimension 0-5, timestamp the first visible physical error,
then justify an accept / review / reject verdict (or pick the better of A/B).
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

from .models import ClipAnnotation

RUBRIC_WEIGHTS = {
    "physical_plausibility": 0.30,
    "temporal_consistency": 0.20,
    "hand_object_contact": 0.20,
    "occlusion_handling": 0.15,
    "privacy_safety": 0.15,
}


@dataclass
class RubricScores:
    """Each dimension is scored 0 (fail) .. 5 (excellent)."""

    physical_plausibility: float
    temporal_consistency: float
    hand_object_contact: float
    occlusion_handling: float
    privacy_safety: float
    justification: str = ""

    def __post_init__(self) -> None:
        for name in RUBRIC_WEIGHTS:
            value = getattr(self, name)
            if not 0.0 <= value <= 5.0:
                raise ValueError(f"{name} must be in [0,5], got {value}")

    def weighted_total(self) -> float:
        """Weighted score normalized to 0..100."""
        total = sum(getattr(self, k) * w for k, w in RUBRIC_WEIGHTS.items())
        return round(total / 5.0 * 100, 2)

    def verdict(self) -> str:
        total = self.weighted_total()
        if self.privacy_safety < 2.0:
            return "reject"  # privacy leakage is a hard gate
        if total >= 80:
            return "accept"
        if total >= 55:
            return "review"
        return "reject"

    def weakest(self) -> str:
        return min(RUBRIC_WEIGHTS, key=lambda k: getattr(self, k))

    def to_dict(self) -> dict:
        return {**asdict(self), "weighted_total": self.weighted_total(),
                "verdict": self.verdict(), "weakest_dimension": self.weakest()}


def first_visible_error(clip: ClipAnnotation, threshold: float = 0.6,
                        consecutive: int = 2) -> dict | None:
    """First timestamp where physical-error score stays >= threshold.

    Requiring `consecutive` frames avoids flagging a single noisy frame —
    the same reason human evaluators confirm an error before timestamping it.
    """
    run = 0
    run_start: float | None = None
    for frame in sorted(clip.frames, key=lambda f: f.timestamp_s):
        if frame.physical_error_score >= threshold:
            if run == 0:
                run_start = frame.timestamp_s
            run += 1
            if run >= consecutive:
                return {
                    "timestamp_s": run_start,
                    "confirmed_at_s": frame.timestamp_s,
                    "error_score": frame.physical_error_score,
                    "note": frame.note or "physical implausibility detected",
                }
        else:
            run, run_start = 0, None
    return None


def auto_rubric(clip: ClipAnnotation) -> RubricScores:
    """Derive a first-pass rubric from frame/segment evidence.

    A human evaluator confirms or overrides these scores; the point is a
    consistent, explainable baseline instead of a blank form.
    """
    frames = clip.frames or []
    n = max(1, len(frames))
    mean_error = sum(f.physical_error_score for f in frames) / n
    mean_blur = sum(f.blur_score for f in frames) / n
    privacy_frames = sum(1 for f in frames if f.privacy_hits())
    occluded = sum(1 for f in frames for b in f.boxes if b.occluded)
    boxes = max(1, sum(len(f.boxes) for f in frames))
    hands = clip.hand_visibility()

    physical = max(0.0, 5.0 * (1 - mean_error))
    temporal = max(0.0, 5.0 * clip.coverage() * (1 - mean_blur * 0.5))
    contact = 5.0 * (0.6 * hands["both"] + 0.4 * max(hands["left"], hands["right"]))
    occlusion = max(0.0, 5.0 * (1 - occluded / boxes))
    privacy = 5.0 if privacy_frames == 0 else max(0.0, 5.0 - 2.5 * privacy_frames)
    return RubricScores(
        physical_plausibility=round(physical, 2),
        temporal_consistency=round(temporal, 2),
        hand_object_contact=round(contact, 2),
        occlusion_handling=round(occlusion, 2),
        privacy_safety=round(privacy, 2),
        justification=(
            f"Auto-baseline from {len(frames)} sampled frames: mean physical-error "
            f"{mean_error:.2f}, both-hands visibility {hands['both']:.0%}, "
            f"segment coverage {clip.coverage():.0%}, privacy-hit frames {privacy_frames}."
        ),
    )


def compare_pair(clip_a: ClipAnnotation, clip_b: ClipAnnotation,
                 scores_a: RubricScores | None = None,
                 scores_b: RubricScores | None = None) -> dict:
    """Pairwise A/B evaluation: winner, margin, per-dimension deltas, reason."""
    sa = scores_a or auto_rubric(clip_a)
    sb = scores_b or auto_rubric(clip_b)
    deltas = {k: round(getattr(sa, k) - getattr(sb, k), 2) for k in RUBRIC_WEIGHTS}
    total_a, total_b = sa.weighted_total(), sb.weighted_total()
    if abs(total_a - total_b) < 2.0:
        winner, reason = "tie", "Weighted totals within 2 points; escalate to a second rater."
    elif total_a > total_b:
        winner = "A"
        best = max(deltas, key=deltas.get)
        reason = f"A wins mainly on {best.replace('_', ' ')} (+{deltas[best]})."
    else:
        winner = "B"
        best = min(deltas, key=deltas.get)
        reason = f"B wins mainly on {best.replace('_', ' ')} (+{abs(deltas[best])})."
    return {
        "clip_a": clip_a.clip_id, "clip_b": clip_b.clip_id,
        "total_a": total_a, "total_b": total_b,
        "margin": round(abs(total_a - total_b), 2),
        "winner": winner, "reason": reason, "dimension_deltas_a_minus_b": deltas,
        "first_error_a": first_visible_error(clip_a),
        "first_error_b": first_visible_error(clip_b),
    }
