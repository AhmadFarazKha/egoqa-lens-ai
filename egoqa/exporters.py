"""Exporters: JSONL (training/eval), COCO-style, and YOLO-style labels."""
from __future__ import annotations

import json
from pathlib import Path

from .models import LABEL_CLASSES, ClipAnnotation


def export_jsonl(clips: list[ClipAnnotation], path: str | Path) -> Path:
    """One JSON object per clip — the format eval pipelines ingest."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        for clip in clips:
            fh.write(json.dumps(clip.to_dict(), ensure_ascii=False) + "\n")
    return path


def export_coco(clips: list[ClipAnnotation], path: str | Path) -> Path:
    """COCO-style detection export (absolute pixel boxes per sampled frame)."""
    categories = [{"id": i + 1, "name": name} for i, name in enumerate(LABEL_CLASSES)]
    cat_id = {c["name"]: c["id"] for c in categories}
    images, annotations = [], []
    image_id = ann_id = 0
    for clip in clips:
        for frame in clip.frames:
            image_id += 1
            images.append({"id": image_id, "clip_id": clip.clip_id,
                           "timestamp_s": frame.timestamp_s,
                           "width": clip.width, "height": clip.height,
                           "file_name": f"{clip.clip_id}_{frame.timestamp_s:.2f}s.jpg"})
            for box in frame.boxes:
                ann_id += 1
                annotations.append({
                    "id": ann_id, "image_id": image_id,
                    "category_id": cat_id.get(box.label, 0),
                    "bbox": [round(box.x * clip.width, 1), round(box.y * clip.height, 1),
                             round(box.w * clip.width, 1), round(box.h * clip.height, 1)],
                    "area": round(box.area * clip.width * clip.height, 1),
                    "iscrowd": 0, "occluded": box.occluded,
                })
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"images": images, "annotations": annotations,
                                "categories": categories}, indent=2), encoding="utf-8")
    return path


def export_yolo(clips: list[ClipAnnotation], out_dir: str | Path) -> list[Path]:
    """YOLO-style labels: one .txt per frame, `class cx cy w h` normalized."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    class_index = {name: i for i, name in enumerate(LABEL_CLASSES)}
    written: list[Path] = []
    for clip in clips:
        for frame in clip.frames:
            lines = [
                f"{class_index.get(b.label, 0)} {b.cx:.6f} {b.cy:.6f} {b.w:.6f} {b.h:.6f}"
                for b in frame.boxes
            ]
            file = out_dir / f"{clip.clip_id}_{frame.timestamp_s:.2f}s.txt"
            file.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
            written.append(file)
    (out_dir / "classes.txt").write_text("\n".join(LABEL_CLASSES) + "\n", encoding="utf-8")
    return written
