"""Command-line interface: demo, validate, export, compare."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .agreement import cohens_kappa, disagreement_report
from .exporters import export_coco, export_jsonl, export_yolo
from .qa import qa_flags, qa_summary
from .scoring import auto_rubric, compare_pair, first_visible_error
from .synthetic import synthetic_dataset, synthetic_rater_labels
from .validation import validate_dataset


def build_report(clips) -> dict:
    """Full evaluation report for a dataset (used by CLI + dashboard)."""
    per_clip = []
    for clip in clips:
        rubric = auto_rubric(clip)
        per_clip.append({
            "clip_id": clip.clip_id, "task": clip.task, "source": clip.source,
            "duration_s": clip.duration_s, "coverage": clip.coverage(),
            "hand_visibility": clip.hand_visibility(),
            "rubric": rubric.to_dict(),
            "first_visible_error": first_visible_error(clip),
            "qa_flags": qa_flags(clip),
            "segments": [s.to_dict() for s in clip.segments],
        })
    pairs = []
    by_id = {c.clip_id: c for c in clips}
    for task in ("fold_clothes", "set_table", "tidy_room"):
        a, b = by_id.get(f"{task}_A"), by_id.get(f"{task}_B")
        if a and b:
            pairs.append(compare_pair(a, b))
    rater_a, rater_b = synthetic_rater_labels()
    accepted = sum(1 for c in per_clip if c["rubric"]["verdict"] == "accept")
    return {
        "dataset": "SYNTHETIC egocentric demo dataset (no real footage)",
        "clips": per_clip,
        "pairwise_ab": pairs,
        "inter_rater_agreement": {**cohens_kappa(rater_a, rater_b),
                                  "disagreements": disagreement_report(rater_a, rater_b)},
        "qa_summary": qa_summary(clips),
        "validation": validate_dataset(clips),
        "headline_metrics": {
            "clips_evaluated": len(clips),
            "accepted": accepted,
            "accept_rate": round(accepted / len(clips), 4) if clips else 0,
            "mean_weighted_score": round(
                sum(c["rubric"]["weighted_total"] for c in per_clip) / max(1, len(per_clip)), 2),
            "clips_with_first_error": sum(1 for c in per_clip if c["first_visible_error"]),
        },
    }


def cmd_demo(args) -> int:
    clips = synthetic_dataset(seed=args.seed)
    report = build_report(clips)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "evaluation_report.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8")
    export_jsonl(clips, out / "annotations.jsonl")
    export_coco(clips, out / "coco_annotations.json")
    yolo_files = export_yolo(clips, out / "yolo_labels")
    m = report["headline_metrics"]
    print("EgoQA Lens AI — synthetic egocentric evaluation demo")
    print(f"  clips evaluated      : {m['clips_evaluated']}")
    print(f"  accepted             : {m['accepted']} ({m['accept_rate']:.0%})")
    print(f"  mean weighted score  : {m['mean_weighted_score']}/100")
    print(f"  clips w/ first error : {m['clips_with_first_error']}")
    print(f"  Cohen's kappa        : {report['inter_rater_agreement']['kappa']} "
          f"({report['inter_rater_agreement']['interpretation']})")
    print(f"  QA clean rate        : {report['qa_summary']['clean_rate']:.0%}")
    print(f"  validation           : valid={report['validation']['valid']} "
          f"errors={report['validation']['errors']} warnings={report['validation']['warnings']}")
    print(f"  wrote report + JSONL + COCO + {len(yolo_files)} YOLO label files -> {out}/")
    return 0


def cmd_validate(args) -> int:
    result = validate_dataset(synthetic_dataset(seed=args.seed))
    print(json.dumps(result, indent=2))
    return 0 if result["valid"] else 1


def cmd_compare(args) -> int:
    clips = {c.clip_id: c for c in synthetic_dataset(seed=args.seed)}
    if args.clip_a not in clips or args.clip_b not in clips:
        print(f"Unknown clip id. Available: {', '.join(sorted(clips))}")
        return 2
    print(json.dumps(compare_pair(clips[args.clip_a], clips[args.clip_b]), indent=2))
    return 0


def cmd_serve(args) -> int:
    from .server import serve
    return serve(port=args.port)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="egoqa", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name, func in (("demo", cmd_demo), ("validate", cmd_validate),
                       ("compare", cmd_compare), ("serve", cmd_serve)):
        p = sub.add_parser(name)
        p.add_argument("--seed", type=int, default=42)
        if name == "demo":
            p.add_argument("--out", default="examples")
        if name == "serve":
            p.add_argument("--port", type=int, default=8000)
        if name == "compare":
            p.add_argument("clip_a")
            p.add_argument("clip_b")
        p.set_defaults(func=func)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
