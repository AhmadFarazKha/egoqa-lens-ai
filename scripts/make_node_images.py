#!/usr/bin/env python3
"""n8n-style node diagram per step + full system circuit diagram (3840x2160)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_media import (W, H, INK, WHITE, TEAL, ORANGE, PURPLE, PINK, GREEN, RED, AMBER,
                        BLUE, GREY, LIGHT, FB, FR, FM, font, gradient, deco, rr, text, wrap, card)
from steps_data import STEPS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "steps")
os.makedirs(OUT, exist_ok=True)

# (node name, sub-label, wire label to next node)
NODES = [
    [("Clip Intake", "trigger · new clip", "clip file"), ("Register Clip", "ClipAnnotation · models.py:117", "clip record"),
     ("Validate Identity", "ID + task + duration", "registered clip"), ("Ready Queue", "output", "")],
    [("Privacy Sweep", "faces · screens · documents", "findings"), ("IF Leak Found?", "decision node", "yes → flag"),
     ("Hard Gate Flag", "qa_flags() · qa.py:15", "privacy status"), ("Clean / Flagged", "output", "")],
    [("Open Clip", "trigger · play", "full stream"), ("Watch 0→60s", "natural speed, no skipping", "task map"),
     ("Note Candidates", "possible problem moments", "notes"), ("Review Ready", "output", "")],
    [("Timeline", "0–60s input", "boundaries"), ("Segment Actions", "Segment · models.py:90", "segments"),
     ("Coverage Check", "gaps + overlaps", "100% coverage"), ("Segment List", "output", "")],
    [("Sample Frames", "per segment", "frames"), ("Draw Boxes", "BBox · models.py:19", "hand + object boxes"),
     ("Frame Labels", "FrameLabel · models.py:66", "labels"), ("Label Set", "output", "")],
    [("Frame Labels", "input", "box sequence"), ("Assign Track IDs", "stable identity", "tracks"),
     ("IoU Compare", "BBox.iou()", "stability"), ("IF Occluded?", "flag, never guess", "tracks + flags"), ("Tracks + Flags", "output", "")],
    [("Frame Signals", "blur · exposure · hands", "signals"), ("qa_flags()", "qa.py:15", "flags"),
     ("Attach Fix Hints", "recorder guidance", "actionable flags"), ("QA Report", "output", "")],
    [("Evidence In", "segments + labels + QA", "evidence"), ("Score 5 Dimensions", "RubricScores · scoring.py:23", "dimension scores"),
     ("Weighted Total", "weights sum 100%", "0–100 score"), ("Verdict + Reason", "output", "")],
    [("Error Signal", "per-frame input", "signal curve"), ("Threshold Cross?", "first_visible_error() · scoring.py:62", "crossing"),
     ("Confirm Frames", "consecutive-frame check", "confirmed"), ("Timestamp 40.0s", "output", "")],
    [("First Error", "timestamp input", "error moment"), ("Trace Cause", "what moved, what broke", "cause chain"),
     ("Write Justification", "auditable reason", "justification"), ("Verdict Note", "output", "")],
    [("Clip A Score", "92.1 input", "score A"), ("Clip B Score", "74.6 input", "score B"),
     ("compare_pair()", "scoring.py:122", "deltas + margin"), ("Winner A +17.49", "output", "")],
    [("Reviewer A Labels", "independent input", "labels A"), ("Reviewer B Labels", "independent input", "labels B"),
     ("cohens_kappa()", "agreement.py:7", "kappa 0.619"), ("Agreement Report", "output", "")],
    [("Score + Flags", "decision input", "evidence"), ("IF Privacy Leak?", "hard gate", "no → continue"),
     ("Decision Rule", "accept / review / reject", "verdict"), ("Final Verdict", "output", "")],
    [("Validated Data", "validate_dataset()", "clean annotations"), ("export_jsonl()", "exporters.py:10", "JSONL"),
     ("export_coco()", "exporters.py:20", "COCO"), ("export_yolo()", "exporters.py:50", "YOLO labels")],
    [("All Results", "verdicts + metrics", "report data"), ("build_report()", "cli.py:16", "evaluation report"),
     ("Dashboard", "4 languages · RTL", "visual proof"), ("Interview Proof", "output", "")],
]

TYPE_COL = {"trigger": ORANGE, "decision": AMBER, "output": GREEN, "process": BLUE}


def node_type(name, sub, i, total):
    if i == 0:
        return "trigger"
    if i == total - 1:
        return "output"
    if name.startswith("IF"):
        return "decision"
    return "process"


def draw_node(d, x, y, w, h, name, sub, col, diamond=False):
    if diamond:
        cx, cy = x + w // 2, y + h // 2
        d.polygon([(cx, y), (x + w, cy), (cx, y + h), (x, cy)], fill=(255, 251, 235), outline=col, width=8)
        text(d, (cx, cy - 40), name, font(FB, 54), INK, anchor="mm")
        text(d, (cx, cy + 45), sub, font(FR, 44), GREY, anchor="mm")
        return
    card(d, [x, y, x + w, y + h])
    rr(d, [x, y, x + w, y + 120], 48, fill=col)
    d.rectangle([x, y + 70, x + w, y + 120], fill=col)
    d.ellipse([x + 36, y + 34, x + 88, y + 86], fill=WHITE)
    text(d, (x + 115, y + 60), name, font(FB, 52), WHITE, anchor="lm")
    text(d, (x + w // 2, y + 215), wrap(sub, font(FR, 48), w - 90, d), font(FR, 48), GREY,
         anchor="mm", spacing=12)
    # ports
    d.ellipse([x - 22, y + h // 2 - 22, x + 22, y + h // 2 + 22], fill=WHITE, outline=col, width=8)
    d.ellipse([x + w - 22, y + h // 2 - 22, x + w + 22, y + h // 2 + 22], fill=col, outline=WHITE, width=6)


def wire(d, x0, y0, x1, y1, label, col=GREY, label_only=False, no_label=False):
    mx = (x0 + x1) // 2
    if label_only:
        if label:
            w = int(d.textlength(label, font=font(FB, 42))) + 48
            rr(d, [mx - w // 2, y0 - 150, mx + w // 2, y0 - 68], 41, fill=WHITE, outline=col, width=4)
            text(d, (mx, y0 - 109), label, font(FB, 42), INK, anchor="mm")
        return
    pts = []
    for i in range(41):
        t = i / 40
        # cubic bezier with horizontal handles
        bx = (1 - t) ** 3 * x0 + 3 * (1 - t) ** 2 * t * (x0 + 130) + 3 * (1 - t) * t * t * (x1 - 130) + t ** 3 * x1
        by = (1 - t) ** 3 * y0 + 3 * (1 - t) ** 2 * t * y0 + 3 * (1 - t) * t * t * y1 + t ** 3 * y1
        pts.append((bx, by))
    d.line(pts, fill=col, width=9, joint="curve")
    d.polygon([(x1, y1), (x1 - 44, y1 - 24), (x1 - 44, y1 + 24)], fill=col)
    if label and not no_label:
        w = int(d.textlength(label, font=font(FB, 42))) + 48
        rr(d, [mx - w // 2, y0 - 150, mx + w // 2, y0 - 68], 41, fill=WHITE, outline=col, width=4)
        text(d, (mx, y0 - 109), label, font(FB, 42), INK, anchor="mm")


def render_nodes(n, step):
    col = step["color"]
    nodes = NODES[n - 1]
    img = gradient((248, 250, 255), (226, 238, 255))
    d = deco(img, col)
    # dotted canvas like a workflow editor
    for gx in range(160, W - 120, 120):
        for gy in range(640, 1760, 120):
            d.ellipse([gx, gy, gx + 10, gy + 10], fill=(148, 163, 184, 90))
    for i in range(15):
        x = 220 + i * 92
        d.ellipse([x, 120, x + 56, 176], fill=col if i < n else (203, 213, 225))
    text(d, (W - 220, 148), f"STEP {n} OF 15 · NODE DIAGRAM", font(FB, 62), col, anchor="rm")
    text(d, (220, 280), f"Step {n}: {step['title']}", font(FB, 118), INK)
    text(d, (220, 460), "Nodes and wires: what flows where, named after the actual code.",
         font(FR, 64), GREY)
    total = len(nodes)
    nw = 640 if total == 5 else 720
    gap = (W - 440 - total * nw) // (total - 1)
    y, nh = 980, 380
    xs = [220 + i * (nw + gap) for i in range(total)]
    for i, (name, sub, wirelab) in enumerate(nodes[:-1]):
        wire(d, xs[i] + nw + 22, y + nh // 2, xs[i + 1] - 22, y + nh // 2, wirelab, col, no_label=True)
    for i, (name, sub, wirelab) in enumerate(nodes):
        t = node_type(name, sub, i, total)
        draw_node(d, xs[i], y, nw, nh, name, sub, TYPE_COL[t], diamond=(t == "decision"))
    for i, (name, sub, wirelab) in enumerate(nodes[:-1]):
        wire(d, xs[i] + nw + 22, y + nh // 2, xs[i + 1] - 22, y + nh // 2, wirelab, col, label_only=True)
    legend = [("trigger / input", ORANGE), ("processing node", BLUE), ("decision (IF)", AMBER), ("output", GREEN)]
    x = 220
    for lab, c in legend:
        d.ellipse([x, 1560, x + 54, 1614], fill=c)
        text(d, (x + 78, 1587), lab, font(FB, 52), INK, anchor="lm")
        x += int(d.textlength(lab, font=font(FB, 52))) + 190
    card(d, [220, 1700, 3620, 1960])
    text(d, (300, 1760), "How to read it:  ", font(FB, 56), col)
    flow = "  →  ".join(name for name, _, _ in nodes)
    text(d, (300, 1860), wrap(flow, font(FR, 54), 3200, d), font(FR, 54), INK, spacing=12)
    text(d, (220, H - 110), "EgoQA Lens AI · Ahmad Faraz Khan · synthetic demo data", font(FR, 46), GREY)
    name = f"step-{n:02d}-nodes.png"
    img.save(os.path.join(OUT, name), optimize=True)
    print(name, img.size)


def render_circuit():
    img = gradient((13, 27, 76), (8, 60, 100))
    d = deco(img, TEAL)
    text(d, (220, 170), "EgoQA Lens AI — System Circuit", font(FB, 140), WHITE)
    text(d, (220, 360), "Every component as a connected block. Wires carry labelled data; the QA loop feeds back to labeling.",
         font(FR, 62), (191, 219, 254))
    blocks = [
        ("Clip Intake", "trigger", ORANGE), ("Privacy Gate", "hard gate", RED),
        ("Segmentation", "Segment", TEAL), ("Labeling", "BBox · tracks", PURPLE),
        ("Frame QA", "qa_flags()", PINK), ("Rubric Engine", "RubricScores", ORANGE),
        ("First-Error Detector", "timestamp", RED), ("A/B Comparator", "compare_pair()", BLUE),
        ("Kappa Agreement", "cohens_kappa()", TEAL), ("Decision Gate", "accept/review/reject", GREEN),
        ("Exporters", "JSONL·COCO·YOLO", PURPLE), ("Report / Dashboard", "proof", ORANGE),
    ]
    wirelabs = ["clip", "clean clip", "segments", "labels", "flags", "scores", "error time",
                "winner", "kappa", "verdict", "files"]
    bw, bh = 780, 300
    pos = []
    for i in range(12):
        row, col_i = divmod(i, 4)
        if row == 1:
            col_i = 3 - col_i  # serpentine
        x = 220 + col_i * (bw + 130)
        y = 560 + row * 470
        pos.append((x, y))
    for i, ((name, sub, c), (x, y)) in enumerate(zip(blocks, pos)):
        rr(d, [x, y, x + bw, y + bh], 48, fill=(255, 255, 255, 18), outline=c, width=8)
        d.ellipse([x + 44, y + 44, x + 124, y + 124], fill=c)
        text(d, (x + 84, y + 84), str(i + 1), font(FB, 58), WHITE, anchor="mm")
        text(d, (x + 160, y + 62), name, font(FB, 54), WHITE)
        text(d, (x + 160, y + 160), sub, font(FM, 50), (165, 200, 240))
        d.ellipse([x - 20, y + bh // 2 - 20, x + 20, y + bh // 2 + 20], fill=WHITE, outline=c, width=7)
        d.ellipse([x + bw - 20, y + bh // 2 - 20, x + bw + 20, y + bh // 2 + 20], fill=c, outline=WHITE, width=6)
    for i in range(11):
        (x0, y0), (x1, y1) = pos[i], pos[i + 1]
        if y0 == y1:
            if x1 > x0:
                wire(d, x0 + bw + 20, y0 + bh // 2, x1 - 20, y1 + bh // 2, wirelabs[i], TEAL)
            else:
                wire(d, x0 - 20, y0 + bh // 2, x1 + bw + 20, y1 + bh // 2, wirelabs[i], TEAL)
        else:
            cx = x0 + bw // 2
            d.line([(cx, y0 + bh + 10), (cx, y1 - 50)], fill=TEAL, width=9)
            d.polygon([(cx, y1 - 10), (cx - 26, y1 - 62), (cx + 26, y1 - 62)], fill=TEAL)
            w = int(d.textlength(wirelabs[i], font=font(FB, 44))) + 52
            rr(d, [cx - w // 2, (y0 + y1) // 2 + 90, cx + w // 2, (y0 + y1) // 2 + 174], 42,
               fill=WHITE, outline=TEAL, width=4)
            text(d, (cx, (y0 + y1) // 2 + 132), wirelabs[i], font(FB, 44), INK, anchor="mm")
    # feedback loop around the right edge: Frame QA -> Labeling
    (qx, qy), (lx, ly) = pos[4], pos[3]
    rx = W - 80
    d.line([(qx + bw + 20, qy + bh // 2), (rx, qy + bh // 2), (rx, ly + bh // 2), (lx + bw + 46, ly + bh // 2)],
           fill=AMBER, width=9, joint="curve")
    d.polygon([(lx + bw + 8, ly + bh // 2), (lx + bw + 60, ly + bh // 2 - 26), (lx + bw + 60, ly + bh // 2 + 26)], fill=AMBER)
    lab = "feedback: QA flags -> re-label / re-record"
    w = int(d.textlength(lab, font=font(FB, 50))) + 64
    rr(d, [W // 2 - w // 2, 462, W // 2 + w // 2, 566], 52, fill=AMBER)
    text(d, (W // 2, 514), lab, font(FB, 50), INK, anchor="mm")
    text(d, (220, H - 130), "Ahmad Faraz Khan · original proof-of-work · synthetic demo data · 27/27 tests · kappa 0.619",
         font(FR, 52), (165, 200, 240))
    out = os.path.join(ROOT, "assets", "system-circuit-diagram.png")
    img.save(out, optimize=True)
    print("system-circuit-diagram.png", img.size)


if __name__ == "__main__":
    for i, s in enumerate(STEPS, 1):
        render_nodes(i, s)
    render_circuit()
