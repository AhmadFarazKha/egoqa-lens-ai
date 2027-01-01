#!/usr/bin/env python3
"""Generate docs/STEPS.md and docs/GUIDE-FOR-REVIEWERS.md from steps_data.py.

Reviewer-facing: Ahmad explaining his project to his audience.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps_data import STEPS
from make_node_images import NODES

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def img(n, s):
    return f"step-{n:02d}-{s['slug']}.png"


def steps_md():
    out = ["# EgoQA Lens AI — The 15 Steps, Explored in Full\n",
           "Every step of the journey, in front, in order: purpose, input, exact action, "
           "output, QA check and the common mistake. Each step has **two 4K visuals** — a scene "
           "image showing the work and an n8n-style node diagram showing what flows where.\n",
           "![System circuit diagram](../assets/system-circuit-diagram.png)\n",
           "*The full system as a circuit: connected blocks, labelled wires, and the QA feedback "
           "loop back to labeling. Native 3840×2160 rendered master.*\n"]
    out.append("| # | Step | Purpose |")
    out.append("|---|---|---|")
    for i, s in enumerate(STEPS, 1):
        out.append(f"| {i} | [{s['title']}](#step-{i}-{s['slug']}) | {s['purpose']} |")
    out.append("")
    for i, s in enumerate(STEPS, 1):
        nodes = NODES[i - 1]
        flow = " → ".join(f"**{name}** ({sub})" for name, sub, _ in nodes)
        wires = "; ".join(f"{nodes[j][0]} → {nodes[j+1][0]} carries *{nodes[j][2]}*"
                          for j in range(len(nodes) - 1) if nodes[j][2])
        out += [f"## Step {i}: {s['title']} {{#step-{i}-{s['slug']}}}\n",
                f"![Step {i} scene](../assets/steps/{img(i, s)})\n",
                f"**What is visible in the image:** {s['visible']}",
                f"**What is happening:** {s['purpose']} {s['action']}",
                f"**Code that does it:** `{s['repo']}`",
                f"**In one sentence:** “{s['say']}”\n",
                f"![Step {i} node diagram](../assets/steps/step-{i:02d}-nodes.png)\n",
                f"**Node by node:** {flow}.",
                f"**What flows where:** {wires}.\n",
                f"- **Purpose:** {s['purpose']}",
                f"- **Input:** {s['input']}",
                f"- **Exact action:** {s['action']}",
                f"- **Output:** {s['output']}",
                f"- **QA check:** {s['qa']}",
                f"- **Common mistake:** {s['mistake']}\n"]
    return "\n".join(out) + "\n"


def guide_md():
    out = ["# Guide for Reviewers — EgoQA Lens AI\n",
           "I built EgoQA Lens AI as original proof of work: a complete, runnable system for "
           "egocentric data annotation, video labeling, QA review and physical-AI video "
           "evaluation. This guide is how I explain the project to reviewers, step by step. "
           "All demo data is synthetic (fixed seed, no real people or footage); the workflow, "
           "math and measured results are real and re-runnable.\n",
           "## 60-second opening\n",
           "“EgoQA Lens AI is my proof-of-work system for AI video evaluation. It takes an "
           "egocentric clip through fifteen steps: privacy sweep, timeline segmentation, hand "
           "and object labeling with track IDs, frame QA, five-dimension rubric scoring, "
           "first-visible-error timestamping, A/B comparison, Cohen's kappa agreement, and "
           "export to JSONL, COCO and YOLO. It is a hybrid system — Python core, backend API "
           "server, CLI and a four-language dashboard — with 27 passing tests and measured "
           "demo results: 85.64 mean score and kappa 0.619 on a synthetic six-clip dataset.”\n",
           "**اردو میں مطلب:** یہ نظام پہلے شخص کی ویڈیو کو پندرہ مراحل سے گزارتا ہے: نجی معلومات کی جانچ، "
           "عملوں کی تقسیم، ہاتھوں اور چیزوں کی نشاندہی، معیار کی جانچ، پانچ پہلوؤں سے نمبر، پہلی غلطی کا وقت، "
           "دو ویڈیوز کا موازنہ، جائزہ کاروں کا اتفاق، اور آخر میں تربیت کے لیے تیار صورت میں برآمد۔\n",
           "## How to read this project in 5 minutes\n",
           "1. **Minute 1 — the circuit:** README top, system circuit diagram; follow the wires.",
           "2. **Minute 2 — the steps:** the 15-step table; open two step images and their node diagrams.",
           "3. **Minute 3 — run it:** `python -m egoqa demo` and `python -m unittest discover -s tests`.",
           "4. **Minute 4 — the API:** `python -m egoqa serve`, open the dashboard, call `/api/health`.",
           "5. **Minute 5 — the code:** `docs/CODE-WALKTHROUGH.md`, then `egoqa/scoring.py`.\n",
           "## Step-by-step: what happens and why\n"]
    for i, s in enumerate(STEPS, 1):
        out += [f"### Step {i}: {s['title']}\n",
                f"**Say it in one sentence:** “{s['say']}”",
                f"**اردو وضاحت:** {s['urdu']}",
                f"**Where it lives in the repo:** `{s['repo']}` · image `assets/steps/{img(i, s)}` "
                f"· node diagram `assets/steps/step-{i:02d}-nodes.png`",
                f"**Likely reviewer question:** {s['q']}",
                f"**Answer:** {s['a']}\n"]
    out += ["## Verify it yourself in minutes\n",
            "```bash",
            "python -m unittest discover -s tests -v   # 27 tests",
            "python -m egoqa demo --out examples       # report + JSONL + COCO + YOLO",
            "python -m egoqa compare fold_clothes_A fold_clothes_B",
            "python -m egoqa serve --port 8000         # dashboard + JSON API",
            "```\n",
            "Same seed, same numbers: 6 clips, 3 accepted, mean 85.64/100, kappa 0.619, "
            "first error in `fold_clothes_B` at 40.0s, A/B margin 17.49.\n"]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
    open(os.path.join(ROOT, "docs", "STEPS.md"), "w", encoding="utf-8").write(steps_md())
    open(os.path.join(ROOT, "docs", "GUIDE-FOR-REVIEWERS.md"), "w", encoding="utf-8").write(guide_md())
    print("docs written")
