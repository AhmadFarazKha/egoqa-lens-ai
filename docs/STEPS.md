# EgoQA Lens AI — The 15 Steps, Explored in Full

Every step of the journey, in front, in order: purpose, input, exact action, output, QA check and the common mistake. Each step has **two 4K visuals** — a scene image showing the work and an n8n-style node diagram showing what flows where.

![System circuit diagram](../assets/system-circuit-diagram.png)

*The full system as a circuit: connected blocks, labelled wires, and the QA feedback loop back to labeling. Native 3840×2160 rendered master.*

| # | Step | Purpose |
|---|---|---|
| 1 | [Receive the egocentric clip](#step-1-receive-clip) | Start from one clearly identified first-person clip with known task and duration. |
| 2 | [Privacy and consent sweep](#step-2-privacy-consent-sweep) | Protect people before protecting data quality: no private content reaches training. |
| 3 | [Watch the full clip](#step-3-watch-full-clip) | Understand the whole task before judging any single frame. |
| 4 | [Timeline segmentation](#step-4-timeline-segmentation) | Split the task into labelled action segments an evaluator can grade. |
| 5 | [Hand and object bounding-box labeling](#step-5-bbox-labeling) | Show exactly where the hands and the task object are in sampled frames. |
| 6 | [Track IDs and occlusion handling](#step-6-tracking-occlusion) | Keep identity stable across frames and be honest when something is hidden. |
| 7 | [Frame QA: blur, exposure, visibility](#step-7-frame-qa) | Catch capture-quality problems before they poison the dataset. |
| 8 | [Rubric scoring: five dimensions](#step-8-rubric-scoring) | Grade the clip the way a human evaluator grades: weighted, written, defensible. |
| 9 | [First-visible-error timestamp](#step-9-first-visible-error) | Pinpoint the exact second the clip first becomes physically wrong. |
| 10 | [Cause-and-effect justification](#step-10-cause-effect) | Explain why the error happened, in writing a reviewer can audit. |
| 11 | [A/B comparison](#step-11-ab-comparison) | Choose between two candidate clips with evidence, not preference. |
| 12 | [Second reviewer and Cohen's kappa](#step-12-kappa-agreement) | Prove the labels are trustworthy by measuring reviewer agreement correctly. |
| 13 | [Accept, review, or reject decision](#step-13-decision) | Turn scores, flags and agreement into one clear dataset decision. |
| 14 | [Export JSONL, COCO and YOLO](#step-14-export) | Deliver the validated dataset in the formats training pipelines actually read. |
| 15 | [Report, dashboard and interview proof](#step-15-report-proof) | Show the whole journey as measured proof anyone can re-run. |

## Step 1: Receive the egocentric clip {#step-1-receive-clip}

![Step 1 scene](../assets/steps/step-01-receive-clip.png)

**What is visible in the image:** A first-person clip card with clip ID, task name and duration entering the pipeline.
**What is happening:** Start from one clearly identified first-person clip with known task and duration. Register the clip with an ID, task label and duration; nothing is scored yet.
**Code that does it:** `egoqa/models.py — ClipAnnotation (line 117); egoqa/synthetic.py — synthetic_dataset() (line 71)`
**In one sentence:** “First, every clip enters the system with a clear identity: its ID, its task, and its duration.”

![Step 1 node diagram](../assets/steps/step-01-nodes.png)

**Node by node:** **Clip Intake** (trigger · new clip) → **Register Clip** (ClipAnnotation · models.py:117) → **Validate Identity** (ID + task + duration) → **Ready Queue** (output).
**What flows where:** Clip Intake → Register Clip carries *clip file*; Register Clip → Validate Identity carries *clip record*; Validate Identity → Ready Queue carries *registered clip*.

- **Purpose:** Start from one clearly identified first-person clip with known task and duration.
- **Input:** Raw egocentric clip (phone, headcam, or AI-generated continuation) + task name.
- **Exact action:** Register the clip with an ID, task label and duration; nothing is scored yet.
- **Output:** A ClipAnnotation record ready for review.
- **QA check:** Clip ID is unique; task and duration match the file.
- **Common mistake:** Scoring before registering which clip and task this is.

## Step 2: Privacy and consent sweep {#step-2-privacy-consent-sweep}

![Step 2 scene](../assets/steps/step-02-privacy-consent-sweep.png)

**What is visible in the image:** A phone screen inside the scene boxed in red and marked as a privacy leak.
**What is happening:** Protect people before protecting data quality: no private content reaches training. Flag any privacy leakage; a leak later triggers the rubric hard gate.
**Code that does it:** `egoqa/qa.py — qa_flags() privacy leakage (line 15); egoqa/scoring.py — RubricScores privacy hard gate (line 23)`
**In one sentence:** “Before any scoring, we sweep the clip for privacy leaks, because private data must never reach training.”

![Step 2 node diagram](../assets/steps/step-02-nodes.png)

**Node by node:** **Privacy Sweep** (faces · screens · documents) → **IF Leak Found?** (decision node) → **Hard Gate Flag** (qa_flags() · qa.py:15) → **Clean / Flagged** (output).
**What flows where:** Privacy Sweep → IF Leak Found? carries *findings*; IF Leak Found? → Hard Gate Flag carries *yes → flag*; Hard Gate Flag → Clean / Flagged carries *privacy status*.

- **Purpose:** Protect people before protecting data quality: no private content reaches training.
- **Input:** The registered clip, watched for faces, documents, screens and addresses.
- **Exact action:** Flag any privacy leakage; a leak later triggers the rubric hard gate.
- **Output:** Privacy status for the clip: clean, or flagged with the exact problem.
- **QA check:** Every person visible has consent; no screens, documents or addresses remain.
- **Common mistake:** Treating privacy as a small deduction instead of a hard failure.

## Step 3: Watch the full clip {#step-3-watch-full-clip}

![Step 3 scene](../assets/steps/step-03-watch-full-clip.png)

**What is visible in the image:** A playhead travelling across the full clip timeline from 0 to 60 seconds.
**What is happening:** Understand the whole task before judging any single frame. Watch completely once, noting the task flow and anything that feels physically wrong.
**Code that does it:** `docs/STEPS.md step 3; dashboard timeline panel (dashboard/index.html)`
**In one sentence:** “We watch the complete clip once, so every later judgement understands the whole task.”

![Step 3 node diagram](../assets/steps/step-03-nodes.png)

**Node by node:** **Open Clip** (trigger · play) → **Watch 0→60s** (natural speed, no skipping) → **Note Candidates** (possible problem moments) → **Review Ready** (output).
**What flows where:** Open Clip → Watch 0→60s carries *full stream*; Watch 0→60s → Note Candidates carries *task map*; Note Candidates → Review Ready carries *notes*.

- **Purpose:** Understand the whole task before judging any single frame.
- **Input:** The privacy-checked clip, start to finish, at natural speed.
- **Exact action:** Watch completely once, noting the task flow and anything that feels physically wrong.
- **Output:** A mental map of the task and candidate problem moments.
- **QA check:** The whole clip was watched; no judgement was made from a thumbnail.
- **Common mistake:** Jumping straight to labels and missing the story of the task.

## Step 4: Timeline segmentation {#step-4-timeline-segmentation}

![Step 4 scene](../assets/steps/step-04-timeline-segmentation.png)

**What is visible in the image:** Five coloured action segments filling the 60-second timeline with no gaps.
**What is happening:** Split the task into labelled action segments an evaluator can grade. Create segments such as reach, grasp, fold left, fold right, place in drawer.
**Code that does it:** `egoqa/models.py — Segment (line 90) and ClipAnnotation coverage checks (line 117)`
**In one sentence:** “Next, the timeline is split into labelled action segments, with coverage and overlap checks.”

![Step 4 node diagram](../assets/steps/step-04-nodes.png)

**Node by node:** **Timeline** (0–60s input) → **Segment Actions** (Segment · models.py:90) → **Coverage Check** (gaps + overlaps) → **Segment List** (output).
**What flows where:** Timeline → Segment Actions carries *boundaries*; Segment Actions → Coverage Check carries *segments*; Coverage Check → Segment List carries *100% coverage*.

- **Purpose:** Split the task into labelled action segments an evaluator can grade.
- **Input:** The watched clip and its action boundaries.
- **Exact action:** Create segments such as reach, grasp, fold left, fold right, place in drawer.
- **Output:** A segment list with start/end times, coverage and overlap checks.
- **QA check:** Coverage is complete; overlaps and unlabelled gaps are zero.
- **Common mistake:** Segments that overlap or leave silent gaps in the timeline.

## Step 5: Hand and object bounding-box labeling {#step-5-bbox-labeling}

![Step 5 scene](../assets/steps/step-05-bbox-labeling.png)

**What is visible in the image:** Two hands and a shirt on a table, each inside a labelled coloured box with track ID and confidence.
**What is happening:** Show exactly where the hands and the task object are in sampled frames. Draw normalized bounding boxes for left hand, right hand and object, with confidence.
**Code that does it:** `egoqa/models.py — BBox (line 19) and FrameLabel (line 66)`
**In one sentence:** “On sampled frames we label both hands and the object with tight, normalized bounding boxes.”

![Step 5 node diagram](../assets/steps/step-05-nodes.png)

**Node by node:** **Sample Frames** (per segment) → **Draw Boxes** (BBox · models.py:19) → **Frame Labels** (FrameLabel · models.py:66) → **Label Set** (output).
**What flows where:** Sample Frames → Draw Boxes carries *frames*; Draw Boxes → Frame Labels carries *hand + object boxes*; Frame Labels → Label Set carries *labels*.

- **Purpose:** Show exactly where the hands and the task object are in sampled frames.
- **Input:** Sampled frames from each segment.
- **Exact action:** Draw normalized bounding boxes for left hand, right hand and object, with confidence.
- **Output:** FrameLabel records with BBox coordinates in 0–1 space.
- **QA check:** Boxes hug the hand/object tightly; coordinates stay inside 0–1.
- **Common mistake:** Loose boxes that include half the table and teach the model the wrong region.

## Step 6: Track IDs and occlusion handling {#step-6-tracking-occlusion}

![Step 6 scene](../assets/steps/step-06-tracking-occlusion.png)

**What is visible in the image:** The same hand tracked across three frames with IoU values and one occlusion flag.
**What is happening:** Keep identity stable across frames and be honest when something is hidden. Assign track IDs, compare boxes with IoU, and flag occluded frames.
**Code that does it:** `egoqa/models.py — BBox.iou() and occlusion flag (line 19); egoqa/qa.py — occlusion flag (line 15)`
**In one sentence:** “Track IDs keep each hand and object consistent across frames, and occlusion is flagged honestly.”

![Step 6 node diagram](../assets/steps/step-06-nodes.png)

**Node by node:** **Frame Labels** (input) → **Assign Track IDs** (stable identity) → **IoU Compare** (BBox.iou()) → **IF Occluded?** (flag, never guess) → **Tracks + Flags** (output).
**What flows where:** Frame Labels → Assign Track IDs carries *box sequence*; Assign Track IDs → IoU Compare carries *tracks*; IoU Compare → IF Occluded? carries *stability*; IF Occluded? → Tracks + Flags carries *tracks + flags*.

- **Purpose:** Keep identity stable across frames and be honest when something is hidden.
- **Input:** Frame labels across time for the same hand/object.
- **Exact action:** Assign track IDs, compare boxes with IoU, and flag occluded frames.
- **Output:** Stable tracks plus explicit occlusion flags.
- **QA check:** IoU between neighbouring frames is high; hidden objects are flagged, not guessed.
- **Common mistake:** Inventing a box for an object that is fully hidden.

## Step 7: Frame QA: blur, exposure, visibility {#step-7-frame-qa}

![Step 7 scene](../assets/steps/step-07-frame-qa.png)

**What is visible in the image:** Six QA flag cards: blur, exposure, occlusion, hands missing, privacy leakage, low coverage.
**What is happening:** Catch capture-quality problems before they poison the dataset. Run qa_flags(): blur, exposure, occlusion, hands-not-visible, privacy, low coverage.
**Code that does it:** `egoqa/qa.py — qa_flags() (line 15) and qa_summary() (line 59)`
**In one sentence:** “Frame QA flags blur, bad exposure, missing hands and privacy leaks, each with a fix hint.”

![Step 7 node diagram](../assets/steps/step-07-nodes.png)

**Node by node:** **Frame Signals** (blur · exposure · hands) → **qa_flags()** (qa.py:15) → **Attach Fix Hints** (recorder guidance) → **QA Report** (output).
**What flows where:** Frame Signals → qa_flags() carries *signals*; qa_flags() → Attach Fix Hints carries *flags*; Attach Fix Hints → QA Report carries *actionable flags*.

- **Purpose:** Catch capture-quality problems before they poison the dataset.
- **Input:** Frame labels plus per-frame quality signals.
- **Exact action:** Run qa_flags(): blur, exposure, occlusion, hands-not-visible, privacy, low coverage.
- **Output:** A flag list where every flag carries a concrete fix hint.
- **QA check:** Every flag names the problem and how to fix or re-record it.
- **Common mistake:** Reporting 'bad quality' without saying what to fix.

## Step 8: Rubric scoring: five dimensions {#step-8-rubric-scoring}

![Step 8 scene](../assets/steps/step-08-rubric-scoring.png)

**What is visible in the image:** Five rubric bars with weights and scores beside a green ACCEPT verdict card.
**What is happening:** Grade the clip the way a human evaluator grades: weighted, written, defensible. Score physical plausibility, temporal consistency, hand–object contact, occlusion, privacy.
**Code that does it:** `egoqa/scoring.py — RubricScores (line 23) and auto_rubric() (line 88)`
**In one sentence:** “The rubric scores five weighted dimensions, led by physical plausibility, into one defensible verdict.”

![Step 8 node diagram](../assets/steps/step-08-nodes.png)

**Node by node:** **Evidence In** (segments + labels + QA) → **Score 5 Dimensions** (RubricScores · scoring.py:23) → **Weighted Total** (weights sum 100%) → **Verdict + Reason** (output).
**What flows where:** Evidence In → Score 5 Dimensions carries *evidence*; Score 5 Dimensions → Weighted Total carries *dimension scores*; Weighted Total → Verdict + Reason carries *0–100 score*.

- **Purpose:** Grade the clip the way a human evaluator grades: weighted, written, defensible.
- **Input:** Segments, frame labels, QA flags and the evaluator's judgement.
- **Exact action:** Score physical plausibility, temporal consistency, hand–object contact, occlusion, privacy.
- **Output:** A weighted 0–100 score with accept/review/reject verdict and justification.
- **QA check:** Weights sum to 100%; privacy below the gate forces reject.
- **Common mistake:** One gut-feeling number with no dimensions behind it.

## Step 9: First-visible-error timestamp {#step-9-first-visible-error}

![Step 9 scene](../assets/steps/step-09-first-visible-error.png)

**What is visible in the image:** An error-signal curve crossing the red threshold, marked at exactly 40.0 seconds.
**What is happening:** Pinpoint the exact second the clip first becomes physically wrong. Find the first threshold crossing confirmed by consecutive frames.
**Code that does it:** `egoqa/scoring.py — first_visible_error() (line 62)`
**In one sentence:** “We timestamp the first visible physical error, confirmed across consecutive frames.”

![Step 9 node diagram](../assets/steps/step-09-nodes.png)

**Node by node:** **Error Signal** (per-frame input) → **Threshold Cross?** (first_visible_error() · scoring.py:62) → **Confirm Frames** (consecutive-frame check) → **Timestamp 40.0s** (output).
**What flows where:** Error Signal → Threshold Cross? carries *signal curve*; Threshold Cross? → Confirm Frames carries *crossing*; Confirm Frames → Timestamp 40.0s carries *confirmed*.

- **Purpose:** Pinpoint the exact second the clip first becomes physically wrong.
- **Input:** Per-frame error signals across the clip.
- **Exact action:** Find the first threshold crossing confirmed by consecutive frames.
- **Output:** One timestamp, for example 40.0 seconds, with no single-frame false alarms.
- **QA check:** The error is visible at that second and confirmed in following frames.
- **Common mistake:** Marking a later, bigger error instead of the first visible one.

## Step 10: Cause-and-effect justification {#step-10-cause-effect}

![Step 10 scene](../assets/steps/step-10-cause-effect.png)

**What is visible in the image:** A cause chain: hand passes through cloth, contact breaks, segment becomes invalid.
**What is happening:** Explain why the error happened, in writing a reviewer can audit. Write the cause chain: what moved, what broke, and what it invalidates.
**Code that does it:** `egoqa/scoring.py — RubricScores.justification (line 23); compare_pair() reason (line 122)`
**In one sentence:** “Every verdict carries a cause-and-effect justification that another reviewer can audit.”

![Step 10 node diagram](../assets/steps/step-10-nodes.png)

**Node by node:** **First Error** (timestamp input) → **Trace Cause** (what moved, what broke) → **Write Justification** (auditable reason) → **Verdict Note** (output).
**What flows where:** First Error → Trace Cause carries *error moment*; Trace Cause → Write Justification carries *cause chain*; Write Justification → Verdict Note carries *justification*.

- **Purpose:** Explain why the error happened, in writing a reviewer can audit.
- **Input:** The first-error timestamp, rubric scores and QA flags.
- **Exact action:** Write the cause chain: what moved, what broke, and what it invalidates.
- **Output:** A written justification attached to the verdict.
- **QA check:** The justification names a visible cause, not a vague feeling.
- **Common mistake:** 'Looks wrong' with no cause a second reviewer can verify.

## Step 11: A/B comparison {#step-11-ab-comparison}

![Step 11 scene](../assets/steps/step-11-ab-comparison.png)

**What is visible in the image:** Clip A at 92.1 against Clip B at 74.6, winner A by 17.49 points.
**What is happening:** Choose between two candidate clips with evidence, not preference. Compare weighted scores and per-dimension deltas; declare winner and margin.
**Code that does it:** `egoqa/scoring.py — compare_pair() (line 122)`
**In one sentence:** “A/B comparison declares a winner with its margin and the dimension that decided it.”

![Step 11 node diagram](../assets/steps/step-11-nodes.png)

**Node by node:** **Clip A Score** (92.1 input) → **Clip B Score** (74.6 input) → **compare_pair()** (scoring.py:122) → **Winner A +17.49** (output).
**What flows where:** Clip A Score → Clip B Score carries *score A*; Clip B Score → compare_pair() carries *score B*; compare_pair() → Winner A +17.49 carries *deltas + margin*.

- **Purpose:** Choose between two candidate clips with evidence, not preference.
- **Input:** Two scored clips of the same task, A and B.
- **Exact action:** Compare weighted scores and per-dimension deltas; declare winner and margin.
- **Output:** Winner, margin in points, and a reason sentence.
- **QA check:** The margin and the deciding dimension are both stated.
- **Common mistake:** Picking a winner without showing by how much or why.

## Step 12: Second reviewer and Cohen's kappa {#step-12-kappa-agreement}

![Step 12 scene](../assets/steps/step-12-kappa-agreement.png)

**What is visible in the image:** A two-reviewer confusion matrix beside kappa 0.619, substantial agreement.
**What is happening:** Prove the labels are trustworthy by measuring reviewer agreement correctly. Compute Cohen's kappa, which corrects for agreement by chance.
**Code that does it:** `egoqa/agreement.py — cohens_kappa() (line 7) and disagreement_report() (line 39)`
**In one sentence:** “A second reviewer labels independently, and Cohen's kappa measures real agreement.”

![Step 12 node diagram](../assets/steps/step-12-nodes.png)

**Node by node:** **Reviewer A Labels** (independent input) → **Reviewer B Labels** (independent input) → **cohens_kappa()** (agreement.py:7) → **Agreement Report** (output).
**What flows where:** Reviewer A Labels → Reviewer B Labels carries *labels A*; Reviewer B Labels → cohens_kappa() carries *labels B*; cohens_kappa() → Agreement Report carries *kappa 0.619*.

- **Purpose:** Prove the labels are trustworthy by measuring reviewer agreement correctly.
- **Input:** Verdict labels from two independent reviewers.
- **Exact action:** Compute Cohen's kappa, which corrects for agreement by chance.
- **Output:** Kappa value with interpretation, plus a disagreement report.
- **QA check:** Kappa is reported, not raw percent agreement.
- **Common mistake:** Claiming 90% agreement when chance alone explains most of it.

## Step 13: Accept, review, or reject decision {#step-13-decision}

![Step 13 scene](../assets/steps/step-13-decision.png)

**What is visible in the image:** Three decision gates: green accept, amber review, red reject, with clip counts.
**What is happening:** Turn scores, flags and agreement into one clear dataset decision. Apply the decision rule: accept, send to review, or reject with reason.
**Code that does it:** `egoqa/scoring.py — RubricScores.verdict (line 23); egoqa/cli.py — build_report() (line 16)`
**In one sentence:** “Scores, flags and agreement combine into one clear decision: accept, review, or reject.”

![Step 13 node diagram](../assets/steps/step-13-nodes.png)

**Node by node:** **Score + Flags** (decision input) → **IF Privacy Leak?** (hard gate) → **Decision Rule** (accept / review / reject) → **Final Verdict** (output).
**What flows where:** Score + Flags → IF Privacy Leak? carries *evidence*; IF Privacy Leak? → Decision Rule carries *no → continue*; Decision Rule → Final Verdict carries *verdict*.

- **Purpose:** Turn scores, flags and agreement into one clear dataset decision.
- **Input:** Weighted score, privacy gate, QA flags and kappa.
- **Exact action:** Apply the decision rule: accept, send to review, or reject with reason.
- **Output:** Final verdict per clip, ready for export or re-recording.
- **QA check:** No clip with a privacy leak or unresolved flag is accepted.
- **Common mistake:** Accepting borderline clips silently to inflate dataset size.

## Step 14: Export JSONL, COCO and YOLO {#step-14-export}

![Step 14 scene](../assets/steps/step-14-export.png)

**What is visible in the image:** Three export cards showing JSONL, COCO and YOLO file contents.
**What is happening:** Deliver the validated dataset in the formats training pipelines actually read. Export annotations.jsonl, coco_annotations.json and YOLO label files.
**Code that does it:** `egoqa/exporters.py — export_jsonl() (line 10), export_coco() (line 20), export_yolo() (line 50)`
**In one sentence:** “Validated annotations export to JSONL, COCO and YOLO, ready for training pipelines.”

![Step 14 node diagram](../assets/steps/step-14-nodes.png)

**Node by node:** **Validated Data** (validate_dataset()) → **export_jsonl()** (exporters.py:10) → **export_coco()** (exporters.py:20) → **export_yolo()** (exporters.py:50).
**What flows where:** Validated Data → export_jsonl() carries *clean annotations*; export_jsonl() → export_coco() carries *JSONL*; export_coco() → export_yolo() carries *COCO*.

- **Purpose:** Deliver the validated dataset in the formats training pipelines actually read.
- **Input:** Accepted, validated clip annotations.
- **Exact action:** Export annotations.jsonl, coco_annotations.json and YOLO label files.
- **Output:** Training-ready files, including 180 YOLO label files in the demo.
- **QA check:** Validation passes with zero errors before anything is exported.
- **Common mistake:** Exporting first and validating never.

## Step 15: Report, dashboard and interview proof {#step-15-report-proof}

![Step 15 scene](../assets/steps/step-15-report-proof.png)

**What is visible in the image:** Dashboard metric cards with mean score, acceptance, kappa and QA-clean rate.
**What is happening:** Show the whole journey as measured proof anyone can re-run. Publish the report and dashboard; walk reviewers through all 15 steps.
**Code that does it:** `egoqa/cli.py — cmd_demo() (line 57); dashboard/index.html; examples/evaluation_report.json`
**In one sentence:** “Finally, the report and dashboard present measured proof that anyone can re-run in minutes.”

![Step 15 node diagram](../assets/steps/step-15-nodes.png)

**Node by node:** **All Results** (verdicts + metrics) → **build_report()** (cli.py:16) → **Dashboard** (4 languages · RTL) → **Interview Proof** (output).
**What flows where:** All Results → build_report() carries *report data*; build_report() → Dashboard carries *evaluation report*; Dashboard → Interview Proof carries *visual proof*.

- **Purpose:** Show the whole journey as measured proof anyone can re-run.
- **Input:** Verdicts, metrics, exports and the evaluation report.
- **Exact action:** Publish the report and dashboard; walk reviewers through all 15 steps.
- **Output:** A re-runnable proof: 27/27 tests, 85.64 mean score, kappa 0.619.
- **QA check:** Every number in the report comes from an actual run, seed 42.
- **Common mistake:** Claiming results that nobody can reproduce.

