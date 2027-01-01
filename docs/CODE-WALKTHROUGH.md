# Code Walkthrough for Reviewers — EgoQA Lens AI

How I explain each core module to reviewers: the key class/function, its exact
file and line range, a short excerpt, what the important lines do in plain
English and easy Urdu, inputs/outputs, and a likely question with its answer.
Line ranges verified against the current files.

---

## 1. `egoqa/models.py` — the annotation data model (158 lines)

**Key classes:** `BBox` (lines 19–63), `FrameLabel` (66–87), `Segment`
(90–114), `ClipAnnotation` (117–158).

```python
class BBox:
    """Normalized bounding box: x/y = top-left corner, w/h = size."""
    label: str
    x: float; y: float; w: float; h: float
    confidence: float = 1.0
    occluded: bool = False
    track_id: int | None = None

    def __post_init__(self) -> None:
        for name in ("x", "y", "w", "h", "confidence"):
            value = getattr(self, name)
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"BBox.{name} must be in [0,1], got {value}")
```

- **Plain English:** A box stores label, position, size, confidence, occlusion
  and track ID. `__post_init__` runs at creation and rejects any coordinate
  outside 0–1, so an invalid label can never enter the dataset.
  `BBox.iou()` (lines 53–60) measures overlap between two boxes — the
  track-stability check. `ClipAnnotation.coverage()` and
  `hand_visibility()` summarise segment coverage and hands-in-frame rate.
- **اردو وضاحت:** یہ خانہ بتاتا ہے کہ ہاتھ یا چیز تصویر میں کہاں ہے۔ بنتے ہی جانچ ہو جاتی ہے کہ
  نمبر درست حد میں ہیں؛ غلط خانہ نظام میں داخل ہی نہیں ہو سکتا۔
- **Input → output:** label + normalized coordinates → validated `BBox`;
  segments + frames → clip coverage/visibility metrics.
- **Likely question:** Why validate inside the model instead of later?
  **Answer:** Bad labels are cheapest to stop at creation; every later stage
  can then trust the data.

## 2. `egoqa/scoring.py` — rubric, first error, A/B (147 lines)

**Key parts:** `RUBRIC_WEIGHTS` (lines 14–20), `RubricScores` (23–59),
`first_visible_error()` (62–85), `auto_rubric()` (88–119),
`compare_pair()` (122–147).

```python
def verdict(self) -> str:
    total = self.weighted_total()
    if self.privacy_safety < 2.0:
        return "reject"  # privacy leakage is a hard gate
    if total >= 80:
        return "accept"
    if total >= 55:
        return "review"
    return "reject"
```

- **Plain English:** Five dimensions (0–5) combine with weights — physical
  plausibility 30%, temporal consistency 20%, hand–object contact 20%,
  occlusion 15%, privacy 15% — into a 0–100 total. Privacy below 2.0 rejects
  outright. `first_visible_error()` scans frames in time order and returns the
  first timestamp where the error score stays at/above threshold for
  consecutive frames, so one noisy frame never raises a false alarm.
  `compare_pair()` returns winner, margin, per-dimension deltas and a reason.
- **اردو وضاحت:** پانچ پہلوؤں کے نمبر وزن کے ساتھ مل کر سو میں سے مجموعہ بناتے ہیں۔ نجی معلومات
  کی حفاظت کمزور ہو تو ویڈیو فوراً مسترد ہو جاتی ہے، چاہے باقی نمبر اچھے ہوں۔
- **Input → output:** five dimension scores → weighted total + verdict;
  clip frames → first-error timestamp; two clips → A/B winner + margin.
- **Likely question:** Why consecutive-frame confirmation?
  **Answer:** Human evaluators confirm an error before timestamping it; the
  code mirrors that and avoids single-frame false alarms.

## 3. `egoqa/qa.py` — QA flags (74 lines)

**Key functions:** `qa_flags()` (lines 15–56), `qa_summary()` (59–74).

- **Plain English:** `qa_flags()` checks blur, exposure, occlusion,
  hands-not-visible, privacy leakage and low segment coverage against
  thresholds. Every flag is a dict with type, severity, evidence and a
  **fix hint** for the recorder. `qa_summary()` rolls flags up per dataset:
  clean rate and flags by type.
- **اردو وضاحت:** یہ حصہ دھندلا پن، کم روشنی، چھپاؤ اور نجی معلومات جیسی خرابیاں پکڑتا ہے اور
  ہر خرابی کے ساتھ اس کا حل بھی لکھتا ہے۔
- **Input → output:** one clip → flag list; clip list → QA summary.
- **Likely question:** What makes a flag actionable?
  **Answer:** It names the problem, shows the evidence, and tells the recorder
  exactly what to change.

## 4. `egoqa/agreement.py` — Cohen's kappa (43 lines)

**Key functions:** `cohens_kappa()` (lines 7–36),
`disagreement_report()` (39–43).

```python
observed = sum(1 for a, b in zip(rater_a, rater_b) if a == b) / n
count_a, count_b = Counter(rater_a), Counter(rater_b)
expected = sum((count_a[k] / n) * (count_b[k] / n)
               for k in set(count_a) | set(count_b))
kappa = 1.0 if expected == 1.0 else (observed - expected) / (1 - expected)
```

- **Plain English:** `observed` is raw agreement; `expected` is the agreement
  two raters would reach by chance given their label habits; kappa is the
  chance-corrected remainder, returned with a plain-language band
  (0.619 = "substantial" in the demo).
- **اردو وضاحت:** صرف فیصد اتفاق گمراہ کن ہو سکتا ہے، اس لیے اتفاقِ اتفاقی حصہ نکال کر اصل اتفاق
  ناپا جاتا ہے۔
- **Input → output:** two label lists → kappa, observed/expected agreement,
  interpretation; disagreements ranked worst-first.
- **Likely question:** Why not report percent agreement?
  **Answer:** Because chance inflates it; kappa is the honest number.

## 5. `egoqa/exporters.py` — JSONL / COCO / YOLO (66 lines)

**Key functions:** `export_jsonl()` (lines 10–17), `export_coco()` (20–47),
`export_yolo()` (50–66).

- **Plain English:** JSONL writes one full annotation record per line; COCO
  builds images/annotations/categories with pixel boxes; YOLO writes one
  label file per sampled frame (`class cx cy w h`, normalized) plus
  `classes.txt` — 180 files in the demo.
- **اردو وضاحت:** منظور شدہ معلومات تین مشہور صورتوں میں دی جاتی ہیں تاکہ تربیتی نظام انہیں
  براہِ راست پڑھ سکے۔
- **Input → output:** validated clips → training-ready files.
- **Likely question:** Which format for which consumer?
  **Answer:** JSONL for the full record, COCO/YOLO for detection training.

## 6. `egoqa/validation.py` — structural validation (54 lines)

**Key functions:** `validate_clip()` (lines 7–40),
`validate_dataset()` (43–54).

- **Plain English:** Checks segment order/overlap, frame timestamps inside
  duration, label sanity and coverage; returns errors vs warnings.
  `validate_dataset()` aggregates to `{valid, errors, warnings}` — the demo
  reports `valid=True, errors=0, warnings=0`.
- **اردو وضاحت:** برآمد سے پہلے پورے ڈیٹا کی ساخت جانچی جاتی ہے تاکہ کوئی خرابی تربیت تک نہ جائے۔
- **Input → output:** clips → validation report gating the export step.
- **Likely question:** Errors vs warnings?
  **Answer:** Errors block trust in the data; warnings flag quality to review.

## 7. `egoqa/synthetic.py` — deterministic demo dataset (97 lines)

**Key functions:** `_clip()` (lines 22–68), `synthetic_dataset()` (71–78),
`synthetic_rater_labels()` (81–97).

- **Plain English:** Builds six clips — good-vs-flawed pairs for fold clothes,
  set table, tidy room — from a fixed seed. Flawed clips develop impossible
  physics after ~65% progress and leak a phone screen once, so every detector
  has something real to catch. Same seed, same dataset, same numbers.
- **اردو وضاحت:** یہ مصنوعی ڈیٹا مقررہ بیج سے بنتا ہے، اس لیے ہر بار وہی نتائج آتے ہیں اور کوئی
  بھی انہیں دوبارہ جانچ سکتا ہے۔
- **Input → output:** seed → six annotated clips + two rater label lists.
- **Likely question:** Why synthetic data?
  **Answer:** It proves the workflow and math honestly, with no real people,
  homes or footage — and anyone can reproduce it.

## 8. `egoqa/cli.py` + `egoqa/server.py` — CLI and backend API

**Key functions:** `build_report()` (`cli.py` lines 16–54), `cmd_demo()`
(57–79), `cmd_compare()` (88–94), `cmd_serve()`; server handlers
`health()`, `demo_report()`, `steps()`, `evaluate()`, `compare()` in
`egoqa/server.py`.

- **Plain English:** `build_report()` is the one pipeline both interfaces
  share: rubric, first error, QA, A/B pairs, kappa, validation and headline
  metrics. The CLI writes report + exports; the stdlib HTTP server exposes
  `GET /api/health`, `/api/demo-report`, `/api/steps` and
  `POST /api/evaluate`, `/api/compare`, and serves the dashboard, which
  fetches the live API with a static fallback.
- **اردو وضاحت:** ایک ہی مرکزی رپورٹ کمانڈ لائن اور ویب سرور دونوں استعمال کرتے ہیں، اس لیے
  ہر جگہ وہی نمبر نظر آتے ہیں۔
- **Input → output:** dataset → report JSON / API responses / dashboard.
- **Likely question:** Is this just an HTML page?
  **Answer:** No — Python core package, backend API server, CLI, tests and
  dashboard: a complete hybrid system with zero dependencies.
