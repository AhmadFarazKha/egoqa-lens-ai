#!/usr/bin/env python3
"""Insert repo-map/circuit/steps-table near README top and append the visual
guide, videos, built-by and reviewer sections. Idempotent via markers."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps_data import STEPS
from make_node_images import NODES

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
README = os.path.join(ROOT, "README.md")
BEGIN, END = "<!-- BEGIN GENERATED SECTIONS -->", "<!-- END GENERATED SECTIONS -->"


def top_sections():
    rows = "\n".join(
        f"| {i} | {s['title']} | {s['purpose']} |" for i, s in enumerate(STEPS, 1))
    return f"""{BEGIN}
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
| `dashboard/` | Four-language dashboard (English \\| اردو \\| العربية \\| 中文, RTL, persisted); fetches the live API when served, static fallback otherwise |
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
{rows}

Full detail with two images per step: [Visual Guide for Reviewers](#visual-guide-for-reviewers--step-by-step-what-happens-and-why) below and [`docs/STEPS.md`](docs/STEPS.md).
{END}
"""


def bottom_sections():
    out = [f"{BEGIN}"]
    out.append("## Visual Guide for Reviewers — Step-by-Step: What Happens and Why\n")
    out.append("Every step has **two visuals**: a scene image showing the work, and an "
               "n8n-style node diagram showing nodes and wires. All images are native "
               "3840×2160 rendered masters (programmatic illustrations of synthetic demo "
               "data — no real people or footage).\n")
    for i, s in enumerate(STEPS, 1):
        nodes = NODES[i - 1]
        flow = " → ".join(f"**{name}** ({sub})" for name, sub, _ in nodes)
        wires = "; ".join(f"{nodes[j][0]} → {nodes[j+1][0]} carries *{nodes[j][2]}*"
                          for j in range(len(nodes) - 1) if nodes[j][2])
        out += [f"### Step {i}: {s['title']}\n",
                f"![Step {i} — {s['title']}](assets/steps/step-{i:02d}-{s['slug']}.png)\n",
                f"- **What is visible in the image:** {s['visible']}",
                f"- **What is happening:** {s['purpose']} {s['action']}",
                f"- **Which code does it:** `{s['repo']}`",
                f"- **In one sentence:** “{s['say']}”",
                f"- **Input → output:** {s['input']} → {s['output']}",
                f"- **QA check:** {s['qa']} **Common mistake:** {s['mistake']}\n",
                f"![Step {i} node diagram](assets/steps/step-{i:02d}-nodes.png)\n",
                f"- **Node by node:** {flow}.",
                f"- **What flows where:** {wires}.\n"]
    out.append("""## Images

16 presentation images in [`assets/images/`](assets/images/) — hero, problem, annotation
timeline, bounding boxes, rubric, first error, A/B, QA flags, kappa, exports, dashboard,
measured metrics, workflow, privacy gate, interview proof, closing. Native 3840×2160
rendered masters (vector-style programmatic scenes, so the 4K is native render resolution,
not an upscale).

## Videos (English speech, step by step)

| Video | What it explains | Files |
|---|---|---|
| Presentation | All 15 steps scene by scene with English narration, measured results, closing | [`media/presentation.mp4`](media/presentation.mp4) (1920×1080) · [`media/presentation-4k-upscaled.mp4`](media/presentation-4k-upscaled.mp4) (3840×2160 upscaled master) · [thumbnail](media/presentation-thumbnail.png) |
| Workflow | The system circuit, then every step's node diagram explained node by node | [`media/workflow.mp4`](media/workflow.mp4) (1920×1080) · [`media/workflow-4k-upscaled.mp4`](media/workflow-4k-upscaled.mp4) (3840×2160 upscaled master) · [thumbnail](media/workflow-thumbnail.png) |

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
""")
    out.append(END)
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    text = open(README, encoding="utf-8").read()
    # strip any previous generated blocks
    while BEGIN in text:
        a = text.index(BEGIN)
        b = text.index(END) + len(END)
        text = text[:a].rstrip() + "\n" + text[b:].lstrip("\n")
    # refresh stale counts/layout in the hand-written part
    text = text.replace("(21 tests)", "(27 tests)").replace("Ran 21 tests", "Ran 27 tests")
    text = text.replace("21 unit tests (unittest)", "27 unit tests (unittest)")
    anchor = "## The problem"
    text = text.replace(anchor, top_sections() + "\n" + anchor, 1)
    text = text.rstrip() + "\n\n" + bottom_sections()
    open(README, "w", encoding="utf-8").write(text)
    print("README updated", len(text), "bytes")
