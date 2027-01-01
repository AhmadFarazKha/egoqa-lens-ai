"""EgoQA Lens AI — egocentric annotation, QA review & AI-video evaluation.

Original proof-of-work project by Ahmad Faraz Khan. Synthetic data only;
not affiliated with any employer or data platform.
"""
from .agreement import cohens_kappa, disagreement_report
from .exporters import export_coco, export_jsonl, export_yolo
from .models import BBox, ClipAnnotation, FrameLabel, Segment
from .qa import qa_flags, qa_summary
from .scoring import RubricScores, auto_rubric, compare_pair, first_visible_error
from .synthetic import synthetic_dataset, synthetic_rater_labels
from .validation import validate_clip, validate_dataset

__version__ = "1.0.0"
__all__ = [
    "BBox", "ClipAnnotation", "FrameLabel", "Segment", "RubricScores",
    "auto_rubric", "compare_pair", "first_visible_error",
    "cohens_kappa", "disagreement_report", "qa_flags", "qa_summary",
    "validate_clip", "validate_dataset",
    "export_jsonl", "export_coco", "export_yolo",
    "synthetic_dataset", "synthetic_rater_labels",
]
