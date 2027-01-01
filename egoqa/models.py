"""Core data models for egocentric video annotation and evaluation.

All coordinates are normalized to [0, 1] relative to frame width/height so
labels stay resolution independent (phone, head-mounted camera, or robot cam).
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

LABEL_CLASSES = (
    "left_hand", "right_hand", "object", "tool", "container",
    "surface", "person", "face", "document", "screen",
)
PRIVACY_CLASSES = {"face", "document", "screen", "person"}


@dataclass
class BBox:
    """Normalized bounding box: x/y = top-left corner, w/h = size."""

    label: str
    x: float
    y: float
    w: float
    h: float
    confidence: float = 1.0
    occluded: bool = False
    track_id: int | None = None

    def __post_init__(self) -> None:
        for name in ("x", "y", "w", "h", "confidence"):
            value = getattr(self, name)
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"BBox.{name} must be in [0,1], got {value}")
        if self.w == 0 or self.h == 0:
            raise ValueError("BBox width/height must be > 0")
        if self.x + self.w > 1.0001 or self.y + self.h > 1.0001:
            raise ValueError("BBox extends beyond frame bounds")

    @property
    def cx(self) -> float:
        return self.x + self.w / 2

    @property
    def cy(self) -> float:
        return self.y + self.h / 2

    @property
    def area(self) -> float:
        return self.w * self.h

    def iou(self, other: "BBox") -> float:
        x1, y1 = max(self.x, other.x), max(self.y, other.y)
        x2 = min(self.x + self.w, other.x + other.w)
        y2 = min(self.y + self.h, other.y + other.h)
        inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
        union = self.area + other.area - inter
        return inter / union if union else 0.0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class FrameLabel:
    """Everything an annotator/QA pass records about one sampled frame."""

    timestamp_s: float
    boxes: list[BBox] = field(default_factory=list)
    blur_score: float = 0.0        # 0 sharp .. 1 very blurred
    exposure_score: float = 0.5    # 0 black .. 0.5 ideal .. 1 blown out
    physical_error_score: float = 0.0  # 0 plausible .. 1 impossible physics
    note: str = ""

    def hands_visible(self) -> tuple[bool, bool]:
        labels = {b.label for b in self.boxes}
        return ("left_hand" in labels, "right_hand" in labels)

    def privacy_hits(self) -> list[str]:
        return sorted({b.label for b in self.boxes} & PRIVACY_CLASSES)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["boxes"] = [b.to_dict() for b in self.boxes]
        return data


@dataclass
class Segment:
    """A labelled action interval on the clip timeline."""

    start_s: float
    end_s: float
    action: str
    annotator: str = "annotator-1"
    quality: str = "good"  # good | usable | reject

    def __post_init__(self) -> None:
        if self.end_s <= self.start_s:
            raise ValueError("Segment end must be after start")
        if self.quality not in {"good", "usable", "reject"}:
            raise ValueError(f"Unknown segment quality: {self.quality}")

    @property
    def duration_s(self) -> float:
        return round(self.end_s - self.start_s, 3)

    def overlaps(self, other: "Segment") -> bool:
        return self.start_s < other.end_s and other.start_s < self.end_s

    def to_dict(self) -> dict[str, Any]:
        return {**asdict(self), "duration_s": self.duration_s}


@dataclass
class ClipAnnotation:
    """One egocentric clip: metadata + timeline segments + frame labels."""

    clip_id: str
    task: str
    duration_s: float
    fps: float = 30.0
    width: int = 1920
    height: int = 1080
    source: str = "synthetic"  # synthetic | phone | headcam | robot
    segments: list[Segment] = field(default_factory=list)
    frames: list[FrameLabel] = field(default_factory=list)

    def labelled_seconds(self) -> float:
        return round(sum(s.duration_s for s in self.segments), 3)

    def coverage(self) -> float:
        """Fraction of clip duration covered by action segments."""
        if not self.duration_s:
            return 0.0
        return round(min(1.0, self.labelled_seconds() / self.duration_s), 4)

    def hand_visibility(self) -> dict[str, float]:
        if not self.frames:
            return {"left": 0.0, "right": 0.0, "both": 0.0}
        left = sum(f.hands_visible()[0] for f in self.frames)
        right = sum(f.hands_visible()[1] for f in self.frames)
        both = sum(all(f.hands_visible()) for f in self.frames)
        n = len(self.frames)
        return {"left": round(left / n, 4), "right": round(right / n, 4),
                "both": round(both / n, 4)}

    def to_dict(self) -> dict[str, Any]:
        return {
            "clip_id": self.clip_id, "task": self.task,
            "duration_s": self.duration_s, "fps": self.fps,
            "width": self.width, "height": self.height, "source": self.source,
            "coverage": self.coverage(),
            "hand_visibility": self.hand_visibility(),
            "segments": [s.to_dict() for s in self.segments],
            "frames": [f.to_dict() for f in self.frames],
        }
