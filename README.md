# EgoQA Lens AI 👁️

**Egocentric data annotation + video labeling + QA review + physical-AI video evaluation — one runnable system.**

![EgoQA Lens AI thumbnail](assets/thumbnail.png)

> **Honest scope:** original proof-of-work project by **Ahmad Faraz Khan**. All demo data is **synthetic** (generated from a fixed seed — no real people, homes, or footage). It is not work performed for, or affiliated with, any employer or data platform. It demonstrates the exact skills an AI Video Evaluator / egocentric-data role uses daily.

<!-- BEGIN GENERATED SECTIONS -->
## Repo map — a complete hybrid system (not HTML-only)

| Path | Role |
|---|---|
| `egoqa/models.py` | Annotation data model: `BBox`, `FrameLabel`, `Segment`, `ClipAnnotation` |
| `egoqa/scoring.py` | Rubric scoring, first-visible-error, auto-baseline, A/B comparison |
| `egoqa/qa.py` | QA flags (blur/exposure/occlusion/privacy) with fix hints |
| `egoqa/agreement.py` | Cohen's kappa + disagreement report |
| `egoqa/exporters.py` | JSONL / COCO-style / YOLO-style exporters |
| `egoqa/validation.py` | Structural dataset validation |
| `egoqa/synthetic.py` | Deterministic synthetic egocentric dataset (seed 42) |
| `egoqa/cli.py` | CLI: `demo` / `validate` / `compare` / `serve` |
| `egoqa/server.py` | **Backend API server** (stdlib `http.server`): `/api/health`, `/api/demo-report`, `/api/steps`, `POST /api/evaluate`, `POST /api/compare`; serves the dashboard |
| `dashboard/` | Four-language dashboard (English \| اردو \| العربية \| 中文, RTL, persisted); fetches the live API when served, static fallback otherwise |
| `docs/STEPS.md` | The 15 steps explored in full, two 4K visuals per step |
| `docs/GUIDE-FOR-REVIEWERS.md` | How Ahmad explains this project to reviewers |
| `docs/CODE-WALKTHROUGH.md` | Module-by-module code walkthrough with line ranges |
| `assets/images/` | 16 presentation images, native 3840×2160 rendered masters |
| `assets/steps/` | 15 step scene images + 15 n8n-style node diagrams, native 3840×2160 |
| `assets/system-circuit-diagram.png` | Full system circuit diagram, native 3840×2160 |
| `media/` | Presentation + workflow videos (English speech), 4K upscaled masters, thumbnails |
| `examples/` | Generated report, annotations.jsonl, COCO, 180 YOLO label files |
| `scripts/` | Reproducible builders for images, node diagrams, docs and videos |
| `tests/` | 27 unit tests (core + API handlers) |

## System circuit — nodes, wires, feedback loop

![EgoQA Lens AI system circuit diagram](assets/system-circuit-diagram.png)

*Native 3840×2160 rendered master. Clip intake → privacy gate → segmentation → labeling →
frame QA → rubric engine → first-error detector → A/B comparator → kappa agreement → decision
gate → exporters (JSONL/COCO/YOLO) → report/dashboard, with the QA feedback loop back to labeling.*

```mermaid
flowchart LR
    A[Clip Intake] --> B[Privacy Gate]
    B --> C[Segmentation]
    C --> D[Labeling<br/>BBox + tracks]
    D --> E[Frame QA<br/>qa_flags]
    E --> F[Rubric Engine<br/>RubricScores]
    F --> G[First-Error Detector]
    G --> H[A/B Comparator]
    H --> I[Kappa Agreement]
    I --> J[Decision Gate<br/>accept/review/reject]
    J --> K[Exporters<br/>JSONL · COCO · YOLO]
    K --> L[Report / Dashboard]
    E -. "feedback: QA flags → re-label / re-record" .-> D
```

## The 15 steps, in front

| # | Step | Purpose |
|---|---|---|
| 1 | Receive the egocentric clip | Start from one clearly identified first-person clip with known task and duration. |
| 2 | Privacy and consent sweep | Protect people before protecting data quality: no private content reaches training. |
| 3 | Watch the full clip | Understand the whole task before judging any single frame. |
| 4 | Timeline segmentation | Split the task into labelled action segments an evaluator can grade. |
| 5 | Hand and object bounding-box labeling | Show exactly where the hands and the task object are in sampled frames. |
| 6 | Track IDs and occlusion handling | Keep identity stable across frames and be honest when something is hidden. |
| 7 | Frame QA: blur, exposure, visibility | Catch capture-quality problems before they poison the dataset. |
| 8 | Rubric scoring: five dimensions | Grade the clip the way a human evaluator grades: weighted, written, defensible. |
| 9 | First-visible-error timestamp | Pinpoint the exact second the clip first becomes physically wrong. |
| 10 | Cause-and-effect justification | Explain why the error happened, in writing a reviewer can audit. |
| 11 | A/B comparison | Choose between two candidate clips with evidence, not preference. |
| 12 | Second reviewer and Cohen's kappa | Prove the labels are trustworthy by measuring reviewer agreement correctly. |
| 13 | Accept, review, or reject decision | Turn scores, flags and agreement into one clear dataset decision. |
| 14 | Export JSONL, COCO and YOLO | Deliver the validated dataset in the formats training pipelines actually read. |
| 15 | Report, dashboard and interview proof | Show the whole journey as measured proof anyone can re-run. |

Full detail with two images per step: [Visual Guide for Reviewers](#visual-guide-for-reviewers--step-by-step-what-happens-and-why) below and [`docs/STEPS.md`](docs/STEPS.md).
<!-- END GENERATED SECTIONS -->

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

# Run the test suite (27 tests)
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
tests/            27 unit tests (unittest)
```

## Tests

```text
Ran 27 tests in 0.119s — OK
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

<!-- BEGIN GENERATED SECTIONS -->
## Visual Guide for Reviewers — Step-by-Step: What Happens and Why

Every step has **two visuals**: a scene image showing the work, and an n8n-style node diagram showing nodes and wires. All images are native 3840×2160 rendered masters (programmatic illustrations of synthetic demo data — no real people or footage).

### Step 1: Receive the egocentric clip

![Step 1 — Receive the egocentric clip](assets/steps/step-01-receive-clip.png)

- **What is visible in the image:** A first-person clip card with clip ID, task name and duration entering the pipeline.
- **What is happening:** Start from one clearly identified first-person clip with known task and duration. Register the clip with an ID, task label and duration; nothing is scored yet.
- **Which code does it:** `egoqa/models.py — ClipAnnotation (line 117); egoqa/synthetic.py — synthetic_dataset() (line 71)`
- **In one sentence:** “First, every clip enters the system with a clear identity: its ID, its task, and its duration.”
- **Input → output:** Raw egocentric clip (phone, headcam, or AI-generated continuation) + task name. → A ClipAnnotation record ready for review.
- **QA check:** Clip ID is unique; task and duration match the file. **Common mistake:** Scoring before registering which clip and task this is.

![Step 1 node diagram](assets/steps/step-01-nodes.png)

- **Node by node:** **Clip Intake** (trigger · new clip) → **Register Clip** (ClipAnnotation · models.py:117) → **Validate Identity** (ID + task + duration) → **Ready Queue** (output).
- **What flows where:** Clip Intake → Register Clip carries *clip file*; Register Clip → Validate Identity carries *clip record*; Validate Identity → Ready Queue carries *registered clip*.

### Step 2: Privacy and consent sweep

![Step 2 — Privacy and consent sweep](assets/steps/step-02-privacy-consent-sweep.png)

- **What is visible in the image:** A phone screen inside the scene boxed in red and marked as a privacy leak.
- **What is happening:** Protect people before protecting data quality: no private content reaches training. Flag any privacy leakage; a leak later triggers the rubric hard gate.
- **Which code does it:** `egoqa/qa.py — qa_flags() privacy leakage (line 15); egoqa/scoring.py — RubricScores privacy hard gate (line 23)`
- **In one sentence:** “Before any scoring, we sweep the clip for privacy leaks, because private data must never reach training.”
- **Input → output:** The registered clip, watched for faces, documents, screens and addresses. → Privacy status for the clip: clean, or flagged with the exact problem.
- **QA check:** Every person visible has consent; no screens, documents or addresses remain. **Common mistake:** Treating privacy as a small deduction instead of a hard failure.

![Step 2 node diagram](assets/steps/step-02-nodes.png)

- **Node by node:** **Privacy Sweep** (faces · screens · documents) → **IF Leak Found?** (decision node) → **Hard Gate Flag** (qa_flags() · qa.py:15) → **Clean / Flagged** (output).
- **What flows where:** Privacy Sweep → IF Leak Found? carries *findings*; IF Leak Found? → Hard Gate Flag carries *yes → flag*; Hard Gate Flag → Clean / Flagged carries *privacy status*.

### Step 3: Watch the full clip

![Step 3 — Watch the full clip](assets/steps/step-03-watch-full-clip.png)

- **What is visible in the image:** A playhead travelling across the full clip timeline from 0 to 60 seconds.
- **What is happening:** Understand the whole task before judging any single frame. Watch completely once, noting the task flow and anything that feels physically wrong.
- **Which code does it:** `docs/STEPS.md step 3; dashboard timeline panel (dashboard/index.html)`
- **In one sentence:** “We watch the complete clip once, so every later judgement understands the whole task.”
- **Input → output:** The privacy-checked clip, start to finish, at natural speed. → A mental map of the task and candidate problem moments.
- **QA check:** The whole clip was watched; no judgement was made from a thumbnail. **Common mistake:** Jumping straight to labels and missing the story of the task.

![Step 3 node diagram](assets/steps/step-03-nodes.png)

- **Node by node:** **Open Clip** (trigger · play) → **Watch 0→60s** (natural speed, no skipping) → **Note Candidates** (possible problem moments) → **Review Ready** (output).
- **What flows where:** Open Clip → Watch 0→60s carries *full stream*; Watch 0→60s → Note Candidates carries *task map*; Note Candidates → Review Ready carries *notes*.

### Step 4: Timeline segmentation

![Step 4 — Timeline segmentation](assets/steps/step-04-timeline-segmentation.png)

- **What is visible in the image:** Five coloured action segments filling the 60-second timeline with no gaps.
- **What is happening:** Split the task into labelled action segments an evaluator can grade. Create segments such as reach, grasp, fold left, fold right, place in drawer.
- **Which code does it:** `egoqa/models.py — Segment (line 90) and ClipAnnotation coverage checks (line 117)`
- **In one sentence:** “Next, the timeline is split into labelled action segments, with coverage and overlap checks.”
- **Input → output:** The watched clip and its action boundaries. → A segment list with start/end times, coverage and overlap checks.
- **QA check:** Coverage is complete; overlaps and unlabelled gaps are zero. **Common mistake:** Segments that overlap or leave silent gaps in the timeline.

![Step 4 node diagram](assets/steps/step-04-nodes.png)

- **Node by node:** **Timeline** (0–60s input) → **Segment Actions** (Segment · models.py:90) → **Coverage Check** (gaps + overlaps) → **Segment List** (output).
- **What flows where:** Timeline → Segment Actions carries *boundaries*; Segment Actions → Coverage Check carries *segments*; Coverage Check → Segment List carries *100% coverage*.

### Step 5: Hand and object bounding-box labeling

![Step 5 — Hand and object bounding-box labeling](assets/steps/step-05-bbox-labeling.png)

- **What is visible in the image:** Two hands and a shirt on a table, each inside a labelled coloured box with track ID and confidence.
- **What is happening:** Show exactly where the hands and the task object are in sampled frames. Draw normalized bounding boxes for left hand, right hand and object, with confidence.
- **Which code does it:** `egoqa/models.py — BBox (line 19) and FrameLabel (line 66)`
- **In one sentence:** “On sampled frames we label both hands and the object with tight, normalized bounding boxes.”
- **Input → output:** Sampled frames from each segment. → FrameLabel records with BBox coordinates in 0–1 space.
- **QA check:** Boxes hug the hand/object tightly; coordinates stay inside 0–1. **Common mistake:** Loose boxes that include half the table and teach the model the wrong region.

![Step 5 node diagram](assets/steps/step-05-nodes.png)

- **Node by node:** **Sample Frames** (per segment) → **Draw Boxes** (BBox · models.py:19) → **Frame Labels** (FrameLabel · models.py:66) → **Label Set** (output).
- **What flows where:** Sample Frames → Draw Boxes carries *frames*; Draw Boxes → Frame Labels carries *hand + object boxes*; Frame Labels → Label Set carries *labels*.

### Step 6: Track IDs and occlusion handling

![Step 6 — Track IDs and occlusion handling](assets/steps/step-06-tracking-occlusion.png)

- **What is visible in the image:** The same hand tracked across three frames with IoU values and one occlusion flag.
- **What is happening:** Keep identity stable across frames and be honest when something is hidden. Assign track IDs, compare boxes with IoU, and flag occluded frames.
- **Which code does it:** `egoqa/models.py — BBox.iou() and occlusion flag (line 19); egoqa/qa.py — occlusion flag (line 15)`
- **In one sentence:** “Track IDs keep each hand and object consistent across frames, and occlusion is flagged honestly.”
- **Input → output:** Frame labels across time for the same hand/object. → Stable tracks plus explicit occlusion flags.
- **QA check:** IoU between neighbouring frames is high; hidden objects are flagged, not guessed. **Common mistake:** Inventing a box for an object that is fully hidden.

![Step 6 node diagram](assets/steps/step-06-nodes.png)

- **Node by node:** **Frame Labels** (input) → **Assign Track IDs** (stable identity) → **IoU Compare** (BBox.iou()) → **IF Occluded?** (flag, never guess) → **Tracks + Flags** (output).
- **What flows where:** Frame Labels → Assign Track IDs carries *box sequence*; Assign Track IDs → IoU Compare carries *tracks*; IoU Compare → IF Occluded? carries *stability*; IF Occluded? → Tracks + Flags carries *tracks + flags*.

### Step 7: Frame QA: blur, exposure, visibility

![Step 7 — Frame QA: blur, exposure, visibility](assets/steps/step-07-frame-qa.png)

- **What is visible in the image:** Six QA flag cards: blur, exposure, occlusion, hands missing, privacy leakage, low coverage.
- **What is happening:** Catch capture-quality problems before they poison the dataset. Run qa_flags(): blur, exposure, occlusion, hands-not-visible, privacy, low coverage.
- **Which code does it:** `egoqa/qa.py — qa_flags() (line 15) and qa_summary() (line 59)`
- **In one sentence:** “Frame QA flags blur, bad exposure, missing hands and privacy leaks, each with a fix hint.”
- **Input → output:** Frame labels plus per-frame quality signals. → A flag list where every flag carries a concrete fix hint.
- **QA check:** Every flag names the problem and how to fix or re-record it. **Common mistake:** Reporting 'bad quality' without saying what to fix.

![Step 7 node diagram](assets/steps/step-07-nodes.png)

- **Node by node:** **Frame Signals** (blur · exposure · hands) → **qa_flags()** (qa.py:15) → **Attach Fix Hints** (recorder guidance) → **QA Report** (output).
- **What flows where:** Frame Signals → qa_flags() carries *signals*; qa_flags() → Attach Fix Hints carries *flags*; Attach Fix Hints → QA Report carries *actionable flags*.

### Step 8: Rubric scoring: five dimensions

![Step 8 — Rubric scoring: five dimensions](assets/steps/step-08-rubric-scoring.png)

- **What is visible in the image:** Five rubric bars with weights and scores beside a green ACCEPT verdict card.
- **What is happening:** Grade the clip the way a human evaluator grades: weighted, written, defensible. Score physical plausibility, temporal consistency, hand–object contact, occlusion, privacy.
- **Which code does it:** `egoqa/scoring.py — RubricScores (line 23) and auto_rubric() (line 88)`
- **In one sentence:** “The rubric scores five weighted dimensions, led by physical plausibility, into one defensible verdict.”
- **Input → output:** Segments, frame labels, QA flags and the evaluator's judgement. → A weighted 0–100 score with accept/review/reject verdict and justification.
- **QA check:** Weights sum to 100%; privacy below the gate forces reject. **Common mistake:** One gut-feeling number with no dimensions behind it.

![Step 8 node diagram](assets/steps/step-08-nodes.png)

- **Node by node:** **Evidence In** (segments + labels + QA) → **Score 5 Dimensions** (RubricScores · scoring.py:23) → **Weighted Total** (weights sum 100%) → **Verdict + Reason** (output).
- **What flows where:** Evidence In → Score 5 Dimensions carries *evidence*; Score 5 Dimensions → Weighted Total carries *dimension scores*; Weighted Total → Verdict + Reason carries *0–100 score*.

### Step 9: First-visible-error timestamp

![Step 9 — First-visible-error timestamp](assets/steps/step-09-first-visible-error.png)

- **What is visible in the image:** An error-signal curve crossing the red threshold, marked at exactly 40.0 seconds.
- **What is happening:** Pinpoint the exact second the clip first becomes physically wrong. Find the first threshold crossing confirmed by consecutive frames.
- **Which code does it:** `egoqa/scoring.py — first_visible_error() (line 62)`
- **In one sentence:** “We timestamp the first visible physical error, confirmed across consecutive frames.”
- **Input → output:** Per-frame error signals across the clip. → One timestamp, for example 40.0 seconds, with no single-frame false alarms.
- **QA check:** The error is visible at that second and confirmed in following frames. **Common mistake:** Marking a later, bigger error instead of the first visible one.

![Step 9 node diagram](assets/steps/step-09-nodes.png)

- **Node by node:** **Error Signal** (per-frame input) → **Threshold Cross?** (first_visible_error() · scoring.py:62) → **Confirm Frames** (consecutive-frame check) → **Timestamp 40.0s** (output).
- **What flows where:** Error Signal → Threshold Cross? carries *signal curve*; Threshold Cross? → Confirm Frames carries *crossing*; Confirm Frames → Timestamp 40.0s carries *confirmed*.

### Step 10: Cause-and-effect justification

![Step 10 — Cause-and-effect justification](assets/steps/step-10-cause-effect.png)

- **What is visible in the image:** A cause chain: hand passes through cloth, contact breaks, segment becomes invalid.
- **What is happening:** Explain why the error happened, in writing a reviewer can audit. Write the cause chain: what moved, what broke, and what it invalidates.
- **Which code does it:** `egoqa/scoring.py — RubricScores.justification (line 23); compare_pair() reason (line 122)`
- **In one sentence:** “Every verdict carries a cause-and-effect justification that another reviewer can audit.”
- **Input → output:** The first-error timestamp, rubric scores and QA flags. → A written justification attached to the verdict.
- **QA check:** The justification names a visible cause, not a vague feeling. **Common mistake:** 'Looks wrong' with no cause a second reviewer can verify.

![Step 10 node diagram](assets/steps/step-10-nodes.png)

- **Node by node:** **First Error** (timestamp input) → **Trace Cause** (what moved, what broke) → **Write Justification** (auditable reason) → **Verdict Note** (output).
- **What flows where:** First Error → Trace Cause carries *error moment*; Trace Cause → Write Justification carries *cause chain*; Write Justification → Verdict Note carries *justification*.

### Step 11: A/B comparison

![Step 11 — A/B comparison](assets/steps/step-11-ab-comparison.png)

- **What is visible in the image:** Clip A at 92.1 against Clip B at 74.6, winner A by 17.49 points.
- **What is happening:** Choose between two candidate clips with evidence, not preference. Compare weighted scores and per-dimension deltas; declare winner and margin.
- **Which code does it:** `egoqa/scoring.py — compare_pair() (line 122)`
- **In one sentence:** “A/B comparison declares a winner with its margin and the dimension that decided it.”
- **Input → output:** Two scored clips of the same task, A and B. → Winner, margin in points, and a reason sentence.
- **QA check:** The margin and the deciding dimension are both stated. **Common mistake:** Picking a winner without showing by how much or why.

![Step 11 node diagram](assets/steps/step-11-nodes.png)

- **Node by node:** **Clip A Score** (92.1 input) → **Clip B Score** (74.6 input) → **compare_pair()** (scoring.py:122) → **Winner A +17.49** (output).
- **What flows where:** Clip A Score → Clip B Score carries *score A*; Clip B Score → compare_pair() carries *score B*; compare_pair() → Winner A +17.49 carries *deltas + margin*.

### Step 12: Second reviewer and Cohen's kappa

![Step 12 — Second reviewer and Cohen's kappa](assets/steps/step-12-kappa-agreement.png)

- **What is visible in the image:** A two-reviewer confusion matrix beside kappa 0.619, substantial agreement.
- **What is happening:** Prove the labels are trustworthy by measuring reviewer agreement correctly. Compute Cohen's kappa, which corrects for agreement by chance.
- **Which code does it:** `egoqa/agreement.py — cohens_kappa() (line 7) and disagreement_report() (line 39)`
- **In one sentence:** “A second reviewer labels independently, and Cohen's kappa measures real agreement.”
- **Input → output:** Verdict labels from two independent reviewers. → Kappa value with interpretation, plus a disagreement report.
- **QA check:** Kappa is reported, not raw percent agreement. **Common mistake:** Claiming 90% agreement when chance alone explains most of it.

![Step 12 node diagram](assets/steps/step-12-nodes.png)

- **Node by node:** **Reviewer A Labels** (independent input) → **Reviewer B Labels** (independent input) → **cohens_kappa()** (agreement.py:7) → **Agreement Report** (output).
- **What flows where:** Reviewer A Labels → Reviewer B Labels carries *labels A*; Reviewer B Labels → cohens_kappa() carries *labels B*; cohens_kappa() → Agreement Report carries *kappa 0.619*.

### Step 13: Accept, review, or reject decision

![Step 13 — Accept, review, or reject decision](assets/steps/step-13-decision.png)

- **What is visible in the image:** Three decision gates: green accept, amber review, red reject, with clip counts.
- **What is happening:** Turn scores, flags and agreement into one clear dataset decision. Apply the decision rule: accept, send to review, or reject with reason.
- **Which code does it:** `egoqa/scoring.py — RubricScores.verdict (line 23); egoqa/cli.py — build_report() (line 16)`
- **In one sentence:** “Scores, flags and agreement combine into one clear decision: accept, review, or reject.”
- **Input → output:** Weighted score, privacy gate, QA flags and kappa. → Final verdict per clip, ready for export or re-recording.
- **QA check:** No clip with a privacy leak or unresolved flag is accepted. **Common mistake:** Accepting borderline clips silently to inflate dataset size.

![Step 13 node diagram](assets/steps/step-13-nodes.png)

- **Node by node:** **Score + Flags** (decision input) → **IF Privacy Leak?** (hard gate) → **Decision Rule** (accept / review / reject) → **Final Verdict** (output).
- **What flows where:** Score + Flags → IF Privacy Leak? carries *evidence*; IF Privacy Leak? → Decision Rule carries *no → continue*; Decision Rule → Final Verdict carries *verdict*.

### Step 14: Export JSONL, COCO and YOLO

![Step 14 — Export JSONL, COCO and YOLO](assets/steps/step-14-export.png)

- **What is visible in the image:** Three export cards showing JSONL, COCO and YOLO file contents.
- **What is happening:** Deliver the validated dataset in the formats training pipelines actually read. Export annotations.jsonl, coco_annotations.json and YOLO label files.
- **Which code does it:** `egoqa/exporters.py — export_jsonl() (line 10), export_coco() (line 20), export_yolo() (line 50)`
- **In one sentence:** “Validated annotations export to JSONL, COCO and YOLO, ready for training pipelines.”
- **Input → output:** Accepted, validated clip annotations. → Training-ready files, including 180 YOLO label files in the demo.
- **QA check:** Validation passes with zero errors before anything is exported. **Common mistake:** Exporting first and validating never.

![Step 14 node diagram](assets/steps/step-14-nodes.png)

- **Node by node:** **Validated Data** (validate_dataset()) → **export_jsonl()** (exporters.py:10) → **export_coco()** (exporters.py:20) → **export_yolo()** (exporters.py:50).
- **What flows where:** Validated Data → export_jsonl() carries *clean annotations*; export_jsonl() → export_coco() carries *JSONL*; export_coco() → export_yolo() carries *COCO*.

### Step 15: Report, dashboard and interview proof

![Step 15 — Report, dashboard and interview proof](assets/steps/step-15-report-proof.png)

- **What is visible in the image:** Dashboard metric cards with mean score, acceptance, kappa and QA-clean rate.
- **What is happening:** Show the whole journey as measured proof anyone can re-run. Publish the report and dashboard; walk reviewers through all 15 steps.
- **Which code does it:** `egoqa/cli.py — cmd_demo() (line 57); dashboard/index.html; examples/evaluation_report.json`
- **In one sentence:** “Finally, the report and dashboard present measured proof that anyone can re-run in minutes.”
- **Input → output:** Verdicts, metrics, exports and the evaluation report. → A re-runnable proof: 27/27 tests, 85.64 mean score, kappa 0.619.
- **QA check:** Every number in the report comes from an actual run, seed 42. **Common mistake:** Claiming results that nobody can reproduce.

![Step 15 node diagram](assets/steps/step-15-nodes.png)

- **Node by node:** **All Results** (verdicts + metrics) → **build_report()** (cli.py:16) → **Dashboard** (4 languages · RTL) → **Interview Proof** (output).
- **What flows where:** All Results → build_report() carries *report data*; build_report() → Dashboard carries *evaluation report*; Dashboard → Interview Proof carries *visual proof*.

## Images

16 presentation images in [`assets/images/`](assets/images/) — hero, problem, annotation
timeline, bounding boxes, rubric, first error, A/B, QA flags, kappa, exports, dashboard,
measured metrics, workflow, privacy gate, interview proof, closing. Native 3840×2160
rendered masters (vector-style programmatic scenes, so the 4K is native render resolution,
not an upscale).

## Videos (English speech, step by step)

| Video | What it explains | Files |
|---|---|---|
| Presentation | All 15 steps scene by scene with English narration, measured results, closing | [`media/presentation.mp4`](https://github.com/AhmadFarazKha/egoqa-lens-ai/releases/download/v1.0.0/presentation.mp4) (1920×1080) · [`media/presentation-4k-upscaled.mp4`](https://github.com/AhmadFarazKha/egoqa-lens-ai/releases/download/v1.0.0/presentation-4k-upscaled.mp4) (3840×2160 upscaled master) · [thumbnail](media/presentation-thumbnail.png) |
| Workflow | The system circuit, then every step's node diagram explained node by node | [`media/workflow.mp4`](https://github.com/AhmadFarazKha/egoqa-lens-ai/releases/download/v1.0.0/workflow.mp4) (1920×1080) · [`media/workflow-4k-upscaled.mp4`](https://github.com/AhmadFarazKha/egoqa-lens-ai/releases/download/v1.0.0/workflow-4k-upscaled.mp4) (3840×2160 upscaled master) · [thumbnail](media/workflow-thumbnail.png) |

Honest labelling: the 1080p masters are rendered from native-4K stills with Ken Burns
motion; the 4K video files are **upscaled masters** from those 1080p renders, never claimed
as native-4K video. Narration is Piper TTS (en_GB-alan-medium, British English). No burned-in
captions — titles/labels on images only.

## Built by Ahmad Faraz Khan

I designed and built EgoQA Lens AI end to end as proof of the exact skills AI-video-evaluator
and egocentric-data roles use daily: annotation modelling, rubric design with a privacy hard
gate, first-error timestamping, pairwise comparison, chance-corrected agreement, QA flagging
with fix hints, training-ready exports, a backend API, and a four-language dashboard.

Design decisions I stand behind:

- **Privacy is a hard gate, not a deduction** — a leaked screen rejects the clip outright.
- **First error needs confirmation** — consecutive frames, mirroring human evaluators.
- **Kappa, not percent agreement** — honest, chance-corrected rater quality.
- **Zero dependencies** — Python standard library only, so anyone can run and verify it.
- **Measured, not claimed** — 27/27 tests, mean score 85.64/100, kappa 0.619, first error
  caught at 40.0s, A/B margin 17.49, all from the seed-42 synthetic run below.

Verify it yourself in minutes:

```bash
python -m unittest discover -s tests -v   # 27 tests
python -m egoqa demo --out examples       # report + JSONL + COCO + YOLO
python -m egoqa compare fold_clothes_A fold_clothes_B
python -m egoqa serve --port 8000         # dashboard + JSON API at localhost:8000
```

Honest scope: synthetic demo data proves the workflow and math; it is not employer work and
not affiliated with any data platform.

## How to Read This Project in 5 Minutes

1. **Circuit** (top of this README) — follow the wires.
2. **15-step table + visual guide** — two images per step, notes under every image.
3. **Run it** — tests and demo commands above.
4. **API** — `python -m egoqa serve`, then `/api/health`, `/api/demo-report`, `/api/steps`.
5. **Code** — [`docs/CODE-WALKTHROUGH.md`](docs/CODE-WALKTHROUGH.md) and
   [`docs/GUIDE-FOR-REVIEWERS.md`](docs/GUIDE-FOR-REVIEWERS.md).

<!-- END GENERATED SECTIONS -->
