"""Unit tests — run with: python -m unittest discover -s tests -v"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from egoqa import (BBox, ClipAnnotation, FrameLabel, RubricScores, Segment,
                   auto_rubric, cohens_kappa, compare_pair, export_coco,
                   export_jsonl, export_yolo, first_visible_error, qa_flags,
                   synthetic_dataset, validate_dataset)


def make_clip(error_series, privacy=False):
    frames = []
    for i, err in enumerate(error_series):
        boxes = [BBox("left_hand", 0.2, 0.5, 0.15, 0.2),
                 BBox("right_hand", 0.6, 0.5, 0.15, 0.2),
                 BBox("object", 0.4, 0.45, 0.2, 0.15)]
        if privacy and i == 0:
            boxes.append(BBox("screen", 0.8, 0.05, 0.15, 0.2))
        frames.append(FrameLabel(timestamp_s=i * 2.0, boxes=boxes,
                                 physical_error_score=err))
    return ClipAnnotation(clip_id="test", task="fold_clothes",
                          duration_s=len(error_series) * 2.0,
                          segments=[Segment(0, len(error_series) * 2.0, "fold")],
                          frames=frames)


class TestModels(unittest.TestCase):
    def test_bbox_iou_identical(self):
        b = BBox("object", 0.1, 0.1, 0.2, 0.2)
        self.assertAlmostEqual(b.iou(b), 1.0)

    def test_bbox_rejects_out_of_frame(self):
        with self.assertRaises(ValueError):
            BBox("object", 0.9, 0.1, 0.2, 0.2)

    def test_segment_rejects_inverted(self):
        with self.assertRaises(ValueError):
            Segment(5, 5, "fold")

    def test_coverage_and_hands(self):
        clip = make_clip([0.1, 0.1])
        self.assertEqual(clip.coverage(), 1.0)
        self.assertEqual(clip.hand_visibility()["both"], 1.0)


class TestScoring(unittest.TestCase):
    def test_weighted_total_bounds(self):
        self.assertEqual(RubricScores(5, 5, 5, 5, 5).weighted_total(), 100.0)
        self.assertEqual(RubricScores(0, 0, 0, 0, 0).weighted_total(), 0.0)

    def test_privacy_hard_gate(self):
        self.assertEqual(RubricScores(5, 5, 5, 5, 1).verdict(), "reject")

    def test_verdict_bands(self):
        self.assertEqual(RubricScores(4.5, 4.5, 4.5, 4.5, 4.5).verdict(), "accept")
        self.assertEqual(RubricScores(3, 3, 3, 3, 3).verdict(), "review")

    def test_rubric_range_validated(self):
        with self.assertRaises(ValueError):
            RubricScores(6, 3, 3, 3, 3)

    def test_first_error_needs_consecutive(self):
        clip = make_clip([0.1, 0.9, 0.1, 0.8, 0.85, 0.9])
        result = first_visible_error(clip)
        self.assertEqual(result["timestamp_s"], 6.0)

    def test_first_error_none_when_clean(self):
        self.assertIsNone(first_visible_error(make_clip([0.1, 0.2, 0.3])))

    def test_auto_rubric_penalises_privacy(self):
        clean = auto_rubric(make_clip([0.1, 0.1]))
        leaked = auto_rubric(make_clip([0.1, 0.1], privacy=True))
        self.assertLess(leaked.privacy_safety, clean.privacy_safety)

    def test_compare_pair_picks_better(self):
        good, bad = make_clip([0.05] * 6), make_clip([0.9] * 6)
        good.clip_id, bad.clip_id = "A", "B"
        self.assertEqual(compare_pair(good, bad)["winner"], "A")


class TestAgreementQAValidation(unittest.TestCase):
    def test_kappa_perfect(self):
        labels = ["accept", "review", "reject"] * 10
        self.assertEqual(cohens_kappa(labels, labels)["kappa"], 1.0)

    def test_kappa_chance_level(self):
        a = ["accept", "reject"] * 20
        b = ["accept", "accept", "reject", "reject"] * 10
        self.assertLess(abs(cohens_kappa(a, b)["kappa"]), 0.2)

    def test_kappa_length_mismatch(self):
        with self.assertRaises(ValueError):
            cohens_kappa(["a"], ["a", "b"])

    def test_qa_flags_privacy_and_blur(self):
        clip = make_clip([0.1], privacy=True)
        clip.frames[0].blur_score = 0.9
        types = {f["type"] for f in qa_flags(clip)}
        self.assertIn("privacy_leakage", types)
        self.assertIn("blur", types)

    def test_validation_catches_segment_beyond_duration(self):
        clip = make_clip([0.1])
        clip.segments.append(Segment(0, 999, "too long"))
        result = validate_dataset([clip])
        self.assertFalse(result["valid"])
        self.assertGreaterEqual(result["errors"], 1)

    def test_synthetic_dataset_valid_and_deterministic(self):
        first, second = synthetic_dataset(), synthetic_dataset()
        self.assertEqual([c.clip_id for c in first], [c.clip_id for c in second])
        self.assertTrue(validate_dataset(first)["valid"])
        self.assertEqual(len(first), 6)


class TestExporters(unittest.TestCase):
    def setUp(self):
        self.clips = synthetic_dataset()
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_jsonl_roundtrip(self):
        path = export_jsonl(self.clips, self.dir / "a.jsonl")
        lines = path.read_text().strip().splitlines()
        self.assertEqual(len(lines), 6)
        self.assertEqual(json.loads(lines[0])["source"], "synthetic")

    def test_coco_structure(self):
        path = export_coco(self.clips, self.dir / "coco.json")
        data = json.loads(path.read_text())
        self.assertGreater(len(data["annotations"]), 0)
        self.assertEqual(len(data["categories"]), 10)

    def test_yolo_files_and_format(self):
        files = export_yolo(self.clips, self.dir / "yolo")
        self.assertGreater(len(files), 0)
        first_line = files[0].read_text().strip().splitlines()[0].split()
        self.assertEqual(len(first_line), 5)
        self.assertTrue((self.dir / "yolo" / "classes.txt").exists())


if __name__ == "__main__":
    unittest.main()


class TestServerAPI(unittest.TestCase):
    def test_health(self):
        from egoqa.server import health
        self.assertEqual(health()["status"], "ok")

    def test_steps_count(self):
        from egoqa.server import steps
        self.assertEqual(steps()["count"], 15)

    def test_evaluate_accept_and_privacy_gate(self):
        from egoqa.server import evaluate
        good = {k: 4.8 for k in ("physical_plausibility", "temporal_consistency",
                "hand_object_contact", "occlusion_handling", "privacy_safety")}
        self.assertEqual(evaluate(good)["rubric"]["verdict"], "accept")
        leak = dict(good, privacy_safety=0.5)
        self.assertEqual(evaluate(leak)["rubric"]["verdict"], "reject")

    def test_evaluate_missing_dimension(self):
        from egoqa.server import evaluate
        with self.assertRaises(ValueError):
            evaluate({"physical_plausibility": 4})

    def test_compare_pair(self):
        from egoqa.server import compare
        result = compare({"clip_a": "fold_clothes_A", "clip_b": "fold_clothes_B"})
        self.assertIn("winner", result)

    def test_demo_report_metrics(self):
        from egoqa.server import demo_report
        report = demo_report()
        self.assertEqual(report["headline_metrics"]["clips_evaluated"], 6)
