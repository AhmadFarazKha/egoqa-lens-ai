"""Deterministic SYNTHETIC egocentric dataset for demo/testing.

No real people, homes, or footage: every clip, box, and score below is
generated from a fixed seed so results are reproducible and safe to share.
"""
from __future__ import annotations

import random

from .models import BBox, ClipAnnotation, FrameLabel, Segment

TASKS = {
    "fold_clothes": ["pick garment", "shake out", "fold sleeves", "fold in half",
                     "place in drawer"],
    "set_table": ["place plates", "place glasses", "lay cutlery", "fold napkins",
                  "final check"],
    "tidy_room": ["pick up items", "return to shelf", "straighten surface",
                  "wipe surface", "final check"],
}


def _clip(rng: random.Random, clip_id: str, task: str, quality: str) -> ClipAnnotation:
    actions = TASKS[task]
    seg_len = 12.0
    duration = seg_len * len(actions)
    segments = [Segment(start_s=i * seg_len, end_s=(i + 1) * seg_len, action=a,
                        quality="good" if quality == "good" else "usable")
                for i, a in enumerate(actions)]
    frames: list[FrameLabel] = []
    # One sampled frame every 2 seconds.
    for step in range(int(duration // 2)):
        t = step * 2.0
        progress = t / duration
        # A "flawed" generated clip develops impossible physics late on:
        # the object floats / passes through the hand after ~65% progress.
        if quality == "flawed" and progress > 0.65:
            error = min(0.95, 0.55 + (progress - 0.65) * 1.6 + rng.uniform(0, 0.08))
            note = "object floats above hand / interpenetration"
        elif quality == "flawed":
            error = rng.uniform(0.05, 0.3)
            note = ""
        else:
            error = rng.uniform(0.0, 0.18)
            note = ""
        boxes = [
            BBox("left_hand", 0.18 + rng.uniform(-0.03, 0.03), 0.55, 0.16, 0.22,
                 confidence=round(rng.uniform(0.9, 0.99), 2), track_id=1),
            BBox("right_hand", 0.62 + rng.uniform(-0.03, 0.03), 0.55, 0.16, 0.22,
                 confidence=round(rng.uniform(0.9, 0.99), 2), track_id=2),
            BBox("object", 0.40, 0.48 - (0.18 if error > 0.6 else 0.0), 0.22, 0.18,
                 confidence=round(rng.uniform(0.85, 0.98), 2), track_id=3,
                 occluded=(quality == "flawed" and progress > 0.8)),
            BBox("surface", 0.05, 0.78, 0.90, 0.20, track_id=4),
        ]
        # The flawed clip also leaks a phone screen once (privacy QA catch).
        if quality == "flawed" and step == 20:
            boxes.append(BBox("screen", 0.80, 0.08, 0.14, 0.20, track_id=5))
        # The good clip loses the left hand for two frames (realistic gap).
        if quality == "good" and step in (7, 8):
            boxes = [b for b in boxes if b.label != "left_hand"]
        frames.append(FrameLabel(
            timestamp_s=t, boxes=boxes,
            blur_score=round(rng.uniform(0.05, 0.35) if quality == "good"
                             else rng.uniform(0.1, 0.55), 2),
            exposure_score=round(rng.uniform(0.4, 0.6), 2),
            physical_error_score=round(error, 2), note=note))
    return ClipAnnotation(clip_id=clip_id, task=task, duration_s=duration,
                          source="synthetic", segments=segments, frames=frames)


def synthetic_dataset(seed: int = 42) -> list[ClipAnnotation]:
    """Six synthetic clips: a good vs flawed pair per household task."""
    rng = random.Random(seed)
    clips = []
    for task in TASKS:
        clips.append(_clip(rng, f"{task}_A", task, "good"))
        clips.append(_clip(rng, f"{task}_B", task, "flawed"))
    return clips


def synthetic_rater_labels(seed: int = 7) -> tuple[list[str], list[str]]:
    """Two raters' verdicts on 40 synthetic clips (for kappa demo)."""
    rng = random.Random(seed)
    truth = [rng.choices(["accept", "review", "reject"], weights=[5, 3, 2])[0]
             for _ in range(40)]

    def rate(accuracy: float) -> list[str]:
        labels = []
        for item in truth:
            if rng.random() < accuracy:
                labels.append(item)
            else:
                labels.append(rng.choice([x for x in
                                          ("accept", "review", "reject") if x != item]))
        return labels

    return rate(0.9), rate(0.85)
