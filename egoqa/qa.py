"""QA flagging for egocentric clips: blur, exposure, occlusion, privacy."""
from __future__ import annotations

from .models import ClipAnnotation

THRESHOLDS = {
    "blur": 0.65,               # frame blur_score above this is flagged
    "exposure_low": 0.18,       # too dark
    "exposure_high": 0.82,      # blown out
    "both_hands_min": 0.80,     # egocentric briefs usually want >=80-95%
    "coverage_min": 0.85,       # labelled segment coverage of the clip
}


def qa_flags(clip: ClipAnnotation, thresholds: dict | None = None) -> list[dict]:
    """Return QA flags with severity, timestamp (if frame-level), and fix hint."""
    t = {**THRESHOLDS, **(thresholds or {})}
    flags: list[dict] = []

    for frame in clip.frames:
        if frame.blur_score > t["blur"]:
            flags.append({"type": "blur", "severity": "medium",
                          "timestamp_s": frame.timestamp_s,
                          "detail": f"blur {frame.blur_score:.2f} > {t['blur']}",
                          "fix": "Re-record with steadier head movement / brighter light."})
        if frame.exposure_score < t["exposure_low"] or frame.exposure_score > t["exposure_high"]:
            flags.append({"type": "exposure", "severity": "medium",
                          "timestamp_s": frame.timestamp_s,
                          "detail": f"exposure {frame.exposure_score:.2f} outside "
                                    f"[{t['exposure_low']}, {t['exposure_high']}]",
                          "fix": "Adjust lighting; avoid backlit windows."})
        for hit in frame.privacy_hits():
            flags.append({"type": "privacy_leakage", "severity": "high",
                          "timestamp_s": frame.timestamp_s,
                          "detail": f"'{hit}' visible in frame",
                          "fix": "Remove/cover it, get consent, or reject the clip."})
        occluded = [b.label for b in frame.boxes if b.occluded]
        if occluded:
            flags.append({"type": "occlusion", "severity": "low",
                          "timestamp_s": frame.timestamp_s,
                          "detail": f"occluded: {', '.join(sorted(set(occluded)))}",
                          "fix": "Keep hands/objects in frame; widen lens (0.5x)."})

    hands = clip.hand_visibility()
    if clip.frames and hands["both"] < t["both_hands_min"]:
        flags.append({"type": "hands_not_visible", "severity": "high",
                      "timestamp_s": None,
                      "detail": f"both hands visible {hands['both']:.0%} "
                                f"< {t['both_hands_min']:.0%} brief minimum",
                      "fix": "Tilt camera down; work inside the frame centre."})
    if clip.coverage() < t["coverage_min"]:
        flags.append({"type": "low_segment_coverage", "severity": "medium",
                      "timestamp_s": None,
                      "detail": f"segments cover {clip.coverage():.0%} of clip",
                      "fix": "Label idle gaps or trim the clip to the task."})
    return flags


def qa_summary(clips: list[ClipAnnotation]) -> dict:
    """Dataset-level QA rollup: flag counts by type/severity, clean-clip rate."""
    by_type: dict[str, int] = {}
    by_severity: dict[str, int] = {}
    clean = 0
    for clip in clips:
        flags = qa_flags(clip)
        if not any(f["severity"] == "high" for f in flags):
            clean += 1
        for flag in flags:
            by_type[flag["type"]] = by_type.get(flag["type"], 0) + 1
            by_severity[flag["severity"]] = by_severity.get(flag["severity"], 0) + 1
    return {"clips": len(clips), "flags_by_type": by_type,
            "flags_by_severity": by_severity,
            "clips_without_high_flags": clean,
            "clean_rate": round(clean / len(clips), 4) if clips else 0.0}
