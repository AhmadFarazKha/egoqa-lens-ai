# Guide for Reviewers — EgoQA Lens AI

I built EgoQA Lens AI as original proof of work: a complete, runnable system for egocentric data annotation, video labeling, QA review and physical-AI video evaluation. This guide is how I explain the project to reviewers, step by step. All demo data is synthetic (fixed seed, no real people or footage); the workflow, math and measured results are real and re-runnable.

## 60-second opening

“EgoQA Lens AI is my proof-of-work system for AI video evaluation. It takes an egocentric clip through fifteen steps: privacy sweep, timeline segmentation, hand and object labeling with track IDs, frame QA, five-dimension rubric scoring, first-visible-error timestamping, A/B comparison, Cohen's kappa agreement, and export to JSONL, COCO and YOLO. It is a hybrid system — Python core, backend API server, CLI and a four-language dashboard — with 27 passing tests and measured demo results: 85.64 mean score and kappa 0.619 on a synthetic six-clip dataset.”

**اردو میں مطلب:** یہ نظام پہلے شخص کی ویڈیو کو پندرہ مراحل سے گزارتا ہے: نجی معلومات کی جانچ، عملوں کی تقسیم، ہاتھوں اور چیزوں کی نشاندہی، معیار کی جانچ، پانچ پہلوؤں سے نمبر، پہلی غلطی کا وقت، دو ویڈیوز کا موازنہ، جائزہ کاروں کا اتفاق، اور آخر میں تربیت کے لیے تیار صورت میں برآمد۔

## How to read this project in 5 minutes

1. **Minute 1 — the circuit:** README top, system circuit diagram; follow the wires.
2. **Minute 2 — the steps:** the 15-step table; open two step images and their node diagrams.
3. **Minute 3 — run it:** `python -m egoqa demo` and `python -m unittest discover -s tests`.
4. **Minute 4 — the API:** `python -m egoqa serve`, open the dashboard, call `/api/health`.
5. **Minute 5 — the code:** `docs/CODE-WALKTHROUGH.md`, then `egoqa/scoring.py`.

## Step-by-step: what happens and why

### Step 1: Receive the egocentric clip

**Say it in one sentence:** “First, every clip enters the system with a clear identity: its ID, its task, and its duration.”
**اردو وضاحت:** سب سے پہلے ہر ویڈیو کو ایک واضح شناخت ملتی ہے: اس کا نمبر، اس کا کام اور اس کا دورانیہ، تاکہ آگے ہر نتیجہ اسی ویڈیو سے جڑا رہے۔
**Where it lives in the repo:** `egoqa/models.py — ClipAnnotation (line 117); egoqa/synthetic.py — synthetic_dataset() (line 71)` · image `assets/steps/step-01-receive-clip.png` · node diagram `assets/steps/step-01-nodes.png`
**Likely reviewer question:** Where does a clip enter your system?
**Answer:** As a ClipAnnotation record in models.py, carrying its ID, task, duration, segments and frame labels.

### Step 2: Privacy and consent sweep

**Say it in one sentence:** “Before any scoring, we sweep the clip for privacy leaks, because private data must never reach training.”
**اردو وضاحت:** نمبر دینے سے پہلے ویڈیو میں چہرے، کاغذات اور موبائل اسکرین جیسی نجی چیزیں تلاش کی جاتی ہیں، کیونکہ نجی معلومات تربیت تک کبھی نہیں جانی چاہیے۔
**Where it lives in the repo:** `egoqa/qa.py — qa_flags() privacy leakage (line 15); egoqa/scoring.py — RubricScores privacy hard gate (line 23)` · image `assets/steps/step-02-privacy-consent-sweep.png` · node diagram `assets/steps/step-02-nodes.png`
**Likely reviewer question:** What happens if a clip leaks a phone screen?
**Answer:** It fails the privacy hard gate and is rejected, whatever its total score.

### Step 3: Watch the full clip

**Say it in one sentence:** “We watch the complete clip once, so every later judgement understands the whole task.”
**اردو وضاحت:** پوری ویڈیو ایک بار شروع سے آخر تک دیکھی جاتی ہے تاکہ کام کی پوری کہانی سمجھ آئے اور کوئی فیصلہ ادھوری معلومات پر نہ ہو۔
**Where it lives in the repo:** `docs/STEPS.md step 3; dashboard timeline panel (dashboard/index.html)` · image `assets/steps/step-03-watch-full-clip.png` · node diagram `assets/steps/step-03-nodes.png`
**Likely reviewer question:** Why watch the whole clip before labeling?
**Answer:** Because segment boundaries and physical errors only make sense inside the full task flow.

### Step 4: Timeline segmentation

**Say it in one sentence:** “Next, the timeline is split into labelled action segments, with coverage and overlap checks.”
**اردو وضاحت:** پھر ویڈیو کے وقت کو چھوٹے چھوٹے عملوں میں بانٹا جاتا ہے، جیسے ہاتھ بڑھانا، پکڑنا اور تہہ کرنا، اور دیکھا جاتا ہے کہ کوئی حصہ رہ تو نہیں گیا۔
**Where it lives in the repo:** `egoqa/models.py — Segment (line 90) and ClipAnnotation coverage checks (line 117)` · image `assets/steps/step-04-timeline-segmentation.png` · node diagram `assets/steps/step-04-nodes.png`
**Likely reviewer question:** How do you know segmentation is complete?
**Answer:** The model measures segment coverage and reports overlaps and unlabelled gaps.

### Step 5: Hand and object bounding-box labeling

**Say it in one sentence:** “On sampled frames we label both hands and the object with tight, normalized bounding boxes.”
**اردو وضاحت:** منتخب تصویروں پر دونوں ہاتھوں اور چیز کے گرد درست خانے بنائے جاتے ہیں تاکہ نظام کو معلوم ہو کہ ہر چیز کہاں ہے۔
**Where it lives in the repo:** `egoqa/models.py — BBox (line 19) and FrameLabel (line 66)` · image `assets/steps/step-05-bbox-labeling.png` · node diagram `assets/steps/step-05-nodes.png`
**Likely reviewer question:** Why normalized coordinates?
**Answer:** So labels survive any resolution change and export cleanly to COCO and YOLO.

### Step 6: Track IDs and occlusion handling

**Say it in one sentence:** “Track IDs keep each hand and object consistent across frames, and occlusion is flagged honestly.”
**اردو وضاحت:** ہر ہاتھ اور چیز کو ایک مستقل نمبر ملتا ہے تاکہ وہ ہر تصویر میں پہچانی جائے، اور جب کوئی چیز چھپ جائے تو اسے صاف طور پر نشان زد کیا جاتا ہے۔
**Where it lives in the repo:** `egoqa/models.py — BBox.iou() and occlusion flag (line 19); egoqa/qa.py — occlusion flag (line 15)` · image `assets/steps/step-06-tracking-occlusion.png` · node diagram `assets/steps/step-06-nodes.png`
**Likely reviewer question:** How do you detect a broken track?
**Answer:** IoU between consecutive boxes drops sharply when identity or position jumps.

### Step 7: Frame QA: blur, exposure, visibility

**Say it in one sentence:** “Frame QA flags blur, bad exposure, missing hands and privacy leaks, each with a fix hint.”
**اردو وضاحت:** ہر تصویر کی صفائی، روشنی اور ہاتھوں کی موجودگی جانچی جاتی ہے، اور ہر خرابی کے ساتھ اس کا حل بھی لکھا جاتا ہے۔
**Where it lives in the repo:** `egoqa/qa.py — qa_flags() (line 15) and qa_summary() (line 59)` · image `assets/steps/step-07-frame-qa.png` · node diagram `assets/steps/step-07-nodes.png`
**Likely reviewer question:** What makes your QA flags useful?
**Answer:** Each flag carries a fix hint, so a recorder knows exactly what to change.

### Step 8: Rubric scoring: five dimensions

**Say it in one sentence:** “The rubric scores five weighted dimensions, led by physical plausibility, into one defensible verdict.”
**اردو وضاحت:** ویڈیو کو پانچ پہلوؤں سے نمبر ملتے ہیں: طبعی درستی، وقت کی روانی، ہاتھ اور چیز کا رابطہ، چھپاؤ اور نجی معلومات کی حفاظت۔
**Where it lives in the repo:** `egoqa/scoring.py — RubricScores (line 23) and auto_rubric() (line 88)` · image `assets/steps/step-08-rubric-scoring.png` · node diagram `assets/steps/step-08-nodes.png`
**Likely reviewer question:** Why does physical plausibility weigh most?
**Answer:** Because robotics data that breaks physics teaches the robot impossible motion.

### Step 9: First-visible-error timestamp

**Say it in one sentence:** “We timestamp the first visible physical error, confirmed across consecutive frames.”
**اردو وضاحت:** وہ لمحہ نشان زد کیا جاتا ہے جہاں پہلی طبعی غلطی نظر آتی ہے، اور ایک اکیلی خراب تصویر پر غلط الارم نہیں بجتا۔
**Where it lives in the repo:** `egoqa/scoring.py — first_visible_error() (line 62)` · image `assets/steps/step-09-first-visible-error.png` · node diagram `assets/steps/step-09-nodes.png`
**Likely reviewer question:** How do you avoid false first errors?
**Answer:** The crossing must be confirmed by consecutive frames before it counts.

### Step 10: Cause-and-effect justification

**Say it in one sentence:** “Every verdict carries a cause-and-effect justification that another reviewer can audit.”
**اردو وضاحت:** ہر فیصلے کے ساتھ وجہ لکھی جاتی ہے کہ غلطی کیوں ہوئی، تاکہ دوسرا جائزہ لینے والا بھی اسے جانچ سکے۔
**Where it lives in the repo:** `egoqa/scoring.py — RubricScores.justification (line 23); compare_pair() reason (line 122)` · image `assets/steps/step-10-cause-effect.png` · node diagram `assets/steps/step-10-nodes.png`
**Likely reviewer question:** What does a good justification contain?
**Answer:** The visible cause, the moment it starts, and which segment or score it invalidates.

### Step 11: A/B comparison

**Say it in one sentence:** “A/B comparison declares a winner with its margin and the dimension that decided it.”
**اردو وضاحت:** دو ویڈیوز کا موازنہ نمبروں سے ہوتا ہے: کون جیتی، کتنے نمبروں سے جیتی اور کس وجہ سے جیتی۔
**Where it lives in the repo:** `egoqa/scoring.py — compare_pair() (line 122)` · image `assets/steps/step-11-ab-comparison.png` · node diagram `assets/steps/step-11-nodes.png`
**Likely reviewer question:** What decided your demo A/B pair?
**Answer:** Privacy safety: the flawed clip leaked a phone screen, so A won by 17.49 points.

### Step 12: Second reviewer and Cohen's kappa

**Say it in one sentence:** “A second reviewer labels independently, and Cohen's kappa measures real agreement.”
**اردو وضاحت:** دوسرا جائزہ لینے والا الگ سے فیصلے کرتا ہے، پھر دونوں کے اتفاق کو درست سائنسی طریقے سے ناپا جاتا ہے۔
**Where it lives in the repo:** `egoqa/agreement.py — cohens_kappa() (line 7) and disagreement_report() (line 39)` · image `assets/steps/step-12-kappa-agreement.png` · node diagram `assets/steps/step-12-nodes.png`
**Likely reviewer question:** Why kappa instead of percent agreement?
**Answer:** Kappa removes agreement that would happen by chance, so the number is honest.

### Step 13: Accept, review, or reject decision

**Say it in one sentence:** “Scores, flags and agreement combine into one clear decision: accept, review, or reject.”
**اردو وضاحت:** تمام نمبر اور خرابیاں مل کر ایک صاف فیصلہ بنتی ہیں: قبول، دوبارہ جائزہ، یا مسترد۔
**Where it lives in the repo:** `egoqa/scoring.py — RubricScores.verdict (line 23); egoqa/cli.py — build_report() (line 16)` · image `assets/steps/step-13-decision.png` · node diagram `assets/steps/step-13-nodes.png`
**Likely reviewer question:** When does a clip go to review instead of accept?
**Answer:** When its score is borderline or a QA flag needs a human second look.

### Step 14: Export JSONL, COCO and YOLO

**Say it in one sentence:** “Validated annotations export to JSONL, COCO and YOLO, ready for training pipelines.”
**اردو وضاحت:** آخر میں منظور شدہ معلومات تین مشہور صورتوں میں دی جاتی ہیں تاکہ تربیتی نظام انہیں براہِ راست استعمال کر سکے۔
**Where it lives in the repo:** `egoqa/exporters.py — export_jsonl() (line 10), export_coco() (line 20), export_yolo() (line 50)` · image `assets/steps/step-14-export.png` · node diagram `assets/steps/step-14-nodes.png`
**Likely reviewer question:** Which export would a detection model use?
**Answer:** COCO or YOLO labels; JSONL carries the full annotation and verdict record.

### Step 15: Report, dashboard and interview proof

**Say it in one sentence:** “Finally, the report and dashboard present measured proof that anyone can re-run in minutes.”
**اردو وضاحت:** آخر میں رپورٹ اور ڈیش بورڈ پورا کام ناپے ہوئے نمبروں کے ساتھ دکھاتے ہیں، اور کوئی بھی اسے دوبارہ چلا کر جانچ سکتا ہے۔
**Where it lives in the repo:** `egoqa/cli.py — cmd_demo() (line 57); dashboard/index.html; examples/evaluation_report.json` · image `assets/steps/step-15-report-proof.png` · node diagram `assets/steps/step-15-nodes.png`
**Likely reviewer question:** How can I verify these numbers myself?
**Answer:** Clone the repo, run the tests and the demo command; the same seed reproduces the same report.

## Verify it yourself in minutes

```bash
python -m unittest discover -s tests -v   # 27 tests
python -m egoqa demo --out examples       # report + JSONL + COCO + YOLO
python -m egoqa compare fold_clothes_A fold_clothes_B
python -m egoqa serve --port 8000         # dashboard + JSON API
```

Same seed, same numbers: 6 clips, 3 accepted, mean 85.64/100, kappa 0.619, first error in `fold_clothes_B` at 40.0s, A/B margin 17.49.

