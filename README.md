# EgoQA Lens AI 👁️

**Egocentric data annotation + video labeling + QA review + physical-AI video evaluation — one runnable system.**

![EgoQA Lens AI thumbnail](assets/thumbnail.png)

> **Honest scope:** original proof-of-work project by **Ahmad Faraz Khan**. All demo data is **synthetic** (generated from a fixed seed — no real people, homes, or footage). It is not work performed for, or affiliated with, any employer or data platform. It demonstrates the exact skills an AI Video Evaluator / egocentric-data role uses daily.

## The problem

Robotics and physical-AI teams train on first-person (egocentric) video: hands folding clothes, setting a table, tidying a room. Before that data — or an AI-generated continuation of it — can be trusted, a human evaluator must:

1. **Annotate** the timeline into labelled action segments.
2. **Label** hands/objects with bounding boxes and track IDs.
3. **Score** the clip on a rubric: physical plausibility, temporal consistency, hand–object contact, occlusion handling, privacy safety.
4. **Timestamp the first visible physical error** (object floats, hand interpenetrates, impossible motion).
5. **Compare A/B** candidate clips and justify the winner.
6. **QA-flag** blur, bad exposure, occlusion, hands leaving frame, and privacy leakage (faces, documents, screens).
7. **Measure rater agreement** (Cohen's kappa) so labels are trustworthy, and **export** in training-ready formats.

EgoQA Lens AI implements all seven as a tested, dependency-free Python package plus a multilingual dashboard.

## Architecture

```mermaid
flowchart LR
    A[Egocentric clip<br/>phone / headcam / generated] --> B[Annotation model<br/>segments + frame boxes]
    B --> C[Rubric scoring<br/>5 weighted dimensions]
    B --> D[First-visible-error<br/>timestamp detection]
    B --> E[QA flags<br/>blur · exposure · occlusion · privacy]
    C --> F[Verdict<br/>accept / review / reject]
    C --> G[Pairwise A/B<br/>winner + margin + reason]
    B --> H[Inter-rater agreement<br/>Cohen's kappa]
    B --> I[Validation]
    I --> J[Exports<br/>JSONL · COCO · YOLO]
    F --> K[Dashboard<br/>EN · Urdu · Arabic · Chinese]
    G --> K
    H --> K
```

## Features mapped to AI-video-evaluator work

| Evaluator task | EgoQA Lens AI implementation |
|---|---|
| Timeline action annotation | `Segment` model with coverage + overlap checks |
| Hand/object labeling | Normalized `BBox` labels, track IDs, IoU, occlusion flags |
| Rubric grading | `RubricScores`: 5 weighted dimensions → 0–100, accept/review/reject, privacy hard-gate |
| First visible error | `first_visible_error()`: threshold + consecutive-frame confirmation, no single-frame false alarms |
| Pairwise comparison | `compare_pair()`: winner, margin, per-dimension deltas, written reason |
| QA review | `qa_flags()`: blur, exposure, occlusion, hands-not-visible, privacy leakage, low coverage — each with a fix hint |
| Rater quality | `cohens_kappa()` + disagreement report (chance-corrected, not raw %) |
| Dataset delivery | `validate_dataset()` + JSONL / COCO-style / YOLO-style exporters |
| Reporting | CLI evaluation report (JSON) + colorful responsive dashboard, language switcher English \| Urdu \| Arabic \| Chinese, RTL, persisted choice |

## Quickstart

No dependencies — Python 3.10+ standard library only.

```bash
git clone https://github.com/AhmadFarazKha/egoqa-lens-ai.git
cd egoqa-lens-ai

# Generate the synthetic dataset, evaluation report and all exports
python -m egoqa demo --out examples

# Validate the dataset structure
python -m egoqa validate

# Pairwise A/B comparison with justification
python -m egoqa compare fold_clothes_A fold_clothes_B

# Run the test suite (21 tests)
python -m unittest discover -s tests -v

# Open the dashboard (static, no server needed)
#   dashboard/index.html
```

## Measured demo output (actual run, seed 42)

```text
EgoQA Lens AI — synthetic egocentric evaluation demo
  clips evaluated      : 6
  accepted             : 3 (50%)
  mean weighted score  : 85.64/100
  clips w/ first error : 3
  Cohen's kappa        : 0.619 (substantial)
  QA clean rate        : 50%
  validation           : valid=True errors=0 warnings=0
  wrote report + JSONL + COCO + 180 YOLO label files -> examples/
```

The synthetic set is a good-vs-flawed pair for three household tasks (fold clothes, set table, tidy room). Each flawed clip develops impossible physics after ~65% progress and leaks a phone screen once — the evaluator pipeline catches both: e.g. `fold_clothes_B` first visible error at **40.0s**, A/B winner **A** by **17.49 points**, mainly on privacy safety. Full numbers: [`examples/evaluation_report.json`](examples/evaluation_report.json).

## Dashboard

![Dashboard preview (PIL-rendered illustration of the web UI)](assets/dashboard-preview.png)

`dashboard/index.html` is a static, responsive, colorful UI showing metric cards, the annotation timeline with first-error marker, per-clip rubric bars, A/B verdicts, kappa and QA rollup. Language switcher: **English | اردو | العربية | 中文** — one language at a time, RTL for Urdu/Arabic, choice persisted in `localStorage`. Data comes from `dashboard/data.js`, generated from the CLI report. (Preview above is an honest PIL-rendered illustration, not a browser screenshot.)

## Project layout

```text
egoqa/            core package (stdlib only)
  models.py       BBox, FrameLabel, Segment, ClipAnnotation
  scoring.py      rubric, first-visible-error, auto-baseline, A/B compare
  agreement.py    Cohen's kappa + disagreement report
  qa.py           QA flags + dataset QA summary
  validation.py   structural dataset validation
  exporters.py    JSONL / COCO-style / YOLO-style
  synthetic.py    deterministic synthetic egocentric dataset
  cli.py          demo / validate / compare commands
dashboard/        index.html + styles.css + app.js + data.js
examples/         generated report, annotations.jsonl, COCO, YOLO labels
assets/           thumbnail + dashboard preview (PIL-rendered)
scripts/          make_assets.py
tests/            21 unit tests (unittest)
```

## Tests

```text
Ran 21 tests in 0.119s — OK
```

Coverage: bbox IoU/bounds, segment rules, rubric weighting + privacy hard-gate, first-error consecutive-frame logic, A/B winner, kappa perfect/chance cases, QA privacy+blur flags, validation errors, synthetic determinism, and all three exporters.

## Limits (honest)

- Synthetic data proves the **workflow and math**, not performance on real footage; frame scores (blur/exposure/physical-error) are inputs here — in production they come from CV models or the human rater.
- `auto_rubric()` is a consistent first-pass baseline for a human evaluator to confirm/override, not a replacement for judgement.
- No video decoding: the system works on sampled-frame annotations, which is how evaluator tooling is fed in practice.

## Author

**Ahmad Faraz Khan** — Senior Full-Stack AI Engineer (computer vision YOLO/OpenCV, RAG/agentic AI, FastAPI/Laravel/React, QA). Portfolio: https://ahmadfarazkha.github.io/ · LinkedIn: https://www.linkedin.com/in/ahmad-faraz-khan-803394172

## License

MIT — see [LICENSE](LICENSE).
