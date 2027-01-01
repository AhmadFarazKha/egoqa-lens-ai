"""Dataset validation: structural checks before export or delivery."""
from __future__ import annotations

from .models import LABEL_CLASSES, ClipAnnotation


def validate_clip(clip: ClipAnnotation) -> list[dict]:
    issues: list[dict] = []

    def add(level: str, message: str) -> None:
        issues.append({"clip_id": clip.clip_id, "level": level, "message": message})

    if clip.duration_s <= 0:
        add("error", "duration_s must be positive")
    if not clip.segments:
        add("error", "no timeline segments labelled")
    if not clip.frames:
        add("warning", "no sampled frames labelled")

    ordered = sorted(clip.segments, key=lambda s: s.start_s)
    for prev, cur in zip(ordered, ordered[1:]):
        if prev.overlaps(cur):
            add("warning", f"segments overlap: '{prev.action}' / '{cur.action}'")
    for seg in clip.segments:
        if seg.end_s > clip.duration_s + 0.001:
            add("error", f"segment '{seg.action}' ends after clip duration")
        if not seg.action.strip():
            add("error", "segment with empty action label")

    seen_ts: set[float] = set()
    for frame in clip.frames:
        if frame.timestamp_s in seen_ts:
            add("warning", f"duplicate frame timestamp {frame.timestamp_s}s")
        seen_ts.add(frame.timestamp_s)
        if frame.timestamp_s > clip.duration_s + 0.001:
            add("error", f"frame at {frame.timestamp_s}s beyond clip duration")
        for box in frame.boxes:
            if box.label not in LABEL_CLASSES:
                add("warning", f"unknown label class '{box.label}'")
    return issues


def validate_dataset(clips: list[ClipAnnotation]) -> dict:
    ids = [c.clip_id for c in clips]
    issues: list[dict] = []
    if len(ids) != len(set(ids)):
        issues.append({"clip_id": "*", "level": "error",
                       "message": "duplicate clip_id values in dataset"})
    for clip in clips:
        issues.extend(validate_clip(clip))
    errors = sum(1 for i in issues if i["level"] == "error")
    return {"clips": len(clips), "errors": errors,
            "warnings": len(issues) - errors,
            "valid": errors == 0, "issues": issues}
