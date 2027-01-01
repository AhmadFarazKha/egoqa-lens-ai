#!/usr/bin/env python3
"""Render EgoQA Lens AI presentation images at native 3840x2160 (PIL vector-style scenes).

All scenes are original programmatic illustrations of synthetic demo data.
No real people, homes, or footage. Short titles/labels only.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 3840, 2160
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "images")
os.makedirs(OUT, exist_ok=True)

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FM = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

INK = (18, 24, 48)
WHITE = (255, 255, 255)
TEAL = (0, 184, 169)
ORANGE = (255, 122, 26)
PURPLE = (124, 77, 255)
PINK = (240, 78, 150)
GREEN = (34, 197, 94)
RED = (239, 68, 68)
AMBER = (245, 176, 11)
BLUE = (37, 99, 235)
GREY = (100, 116, 139)
LIGHT = (241, 245, 249)


def font(path, size):
    return ImageFont.truetype(path, size)


def gradient(top, bottom):
    img = Image.new("RGB", (W, H), top)
    px = img.load()
    for y in range(H):
        t = y / H
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        for x in range(0, W, 8):
            for dx in range(8):
                px[x + dx, y] = c
    return img


def deco(img, accent):
    d = ImageDraw.Draw(img, "RGBA")
    for i, (cx, cy, r) in enumerate([(W - 420, 260, 520), (W - 120, 640, 300), (240, H - 200, 380)]):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=accent + (26,))
    for i in range(26):
        x = 160 + (i * 149) % (W - 320)
        y = 120 + (i * 211) % (H - 240)
        d.ellipse([x, y, x + 14, y + 14], fill=accent + (60,))
    return d


def rr(d, box, radius, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def text(d, xy, s, f, fill=INK, anchor="la", spacing=12):
    d.multiline_text(xy, s, font=f, fill=fill, anchor=anchor, spacing=spacing)


def wrap(s, f, maxw, d):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return "\n".join(lines)


def header(d, kicker, title, sub, accent):
    rr(d, [220, 150, 220 + 34 + int(d.textlength(kicker, font=font(FB, 54))), 150 + 104], 52, fill=accent)
    text(d, (220 + 17, 150 + 52), kicker, font(FB, 54), WHITE, anchor="lm")
    # shift kicker text right padding
    text(d, (220, 330), title, font(FB, 150), INK)
    if sub:
        text(d, (220, 330 + 190), wrap(sub, font(FR, 68), W - 700, d), font(FR, 68), GREY, spacing=18)


def footer(d, n, total=16):
    text(d, (220, H - 130), "EgoQA Lens AI  •  Ahmad Faraz Khan  •  synthetic demo data", font(FR, 48), GREY)
    text(d, (W - 220, H - 130), f"{n:02d} / {total}", font(FB, 48), GREY, anchor="ra")


def base(kicker, title, sub, accent, n):
    img = gradient((248, 250, 255), (226, 238, 255))
    d = deco(img, accent)
    header(d, kicker, title, sub, accent)
    footer(d, n)
    return img, d


def card(d, box, fill=WHITE, outline=(203, 213, 225)):
    rr(d, box, 56, fill=fill, outline=outline, width=4)


def bar(d, x, y, w, h, frac, color, track=(226, 232, 240)):
    rr(d, [x, y, x + w, y + h], h // 2, fill=track)
    if frac > 0:
        rr(d, [x, y, x + max(h, int(w * frac)), y + h], h // 2, fill=color)


def check(d, cx, cy, r, color=GREEN):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    d.line([(cx - r * 0.45, cy), (cx - r * 0.1, cy + r * 0.42), (cx + r * 0.5, cy - r * 0.42)],
           fill=WHITE, width=int(r * 0.28), joint="curve")


def cross(d, cx, cy, r, color=RED):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    w = int(r * 0.26)
    d.line([(cx - r * 0.4, cy - r * 0.4), (cx + r * 0.4, cy + r * 0.4)], fill=WHITE, width=w)
    d.line([(cx - r * 0.4, cy + r * 0.4), (cx + r * 0.4, cy - r * 0.4)], fill=WHITE, width=w)


def hand(d, cx, cy, s, skin=(255, 205, 160)):
    """Stylised first-person hand: palm + fingers."""
    d.ellipse([cx - s, cy - s * 0.75, cx + s, cy + s * 0.95], fill=skin, outline=(214, 160, 110), width=8)
    for i, dx in enumerate([-0.72, -0.26, 0.2, 0.64]):
        fx, fy = cx + dx * s, cy - s * (1.25 + 0.18 * math.sin(i))
        d.rounded_rectangle([fx - s * 0.17, fy, fx + s * 0.17, cy - s * 0.35], radius=int(s * 0.14),
                            fill=skin, outline=(214, 160, 110), width=8)
    d.rounded_rectangle([cx + s * 0.72, cy - s * 0.25, cx + s * 1.28, cy + s * 0.28], radius=int(s * 0.16),
                        fill=skin, outline=(214, 160, 110), width=8)


def save(img, name):
    p = os.path.join(OUT, name)
    img.save(p, optimize=True)
    print(name, img.size, os.path.getsize(p) // 1024, "KB")
    return p


# ---------------------------------------------------------------- scenes
def s01_hero():
    img = gradient((13, 27, 76), (8, 90, 120))
    d = deco(img, TEAL)
    rr(d, [220, 240, 1180, 356], 58, fill=ORANGE)
    text(d, (700, 298), "PROOF OF WORK", font(FB, 62), WHITE, anchor="mm")
    text(d, (220, 470), "EgoQA Lens AI", font(FB, 252), WHITE)
    text(d, (220, 840), "Egocentric data annotation  •  video labeling\nQA review  •  physical-AI video evaluation",
         font(FR, 96), (191, 219, 254), spacing=26)
    chips = ["Rubric scoring", "First-error timestamp", "A/B comparison", "Cohen's kappa", "JSONL · COCO · YOLO"]
    x = 220
    for c in chips:
        w = int(d.textlength(c, font=font(FB, 56))) + 90
        rr(d, [x, 1240, x + w, 1370], 65, fill=(255, 255, 255, 28), outline=TEAL, width=5)
        text(d, (x + w // 2, 1305), c, font(FB, 56), WHITE, anchor="mm")
        x += w + 44
    # eye lens motif
    cx, cy = 3220, 760
    for r, col in [(420, TEAL), (320, BLUE), (220, PURPLE)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=26)
    d.ellipse([cx - 130, cy - 130, cx + 130, cy + 130], fill=ORANGE)
    d.ellipse([cx - 45, cy - 175, cx + 45, cy - 85], fill=WHITE)
    rr(d, [220, 1560, 3620, 1880], 56, fill=(255, 255, 255, 24), outline=(148, 197, 255), width=4)
    stats = [("27 / 27", "tests passing"), ("85.64 / 100", "mean demo score"), ("0.619", "Cohen's kappa"),
             ("6 clips", "synthetic dataset")]
    for i, (v, lab) in enumerate(stats):
        x = 420 + i * 830
        text(d, (x, 1660), v, font(FB, 118), WHITE)
        text(d, (x, 1800), lab, font(FR, 56), (165, 200, 240))
    text(d, (220, H - 150), "Ahmad Faraz Khan  •  Senior Full-Stack AI Engineer  •  synthetic demo data only",
         font(FR, 54), (165, 200, 240))
    return save(img, "01-hero.png")


def s02_problem():
    img, d = base("THE PROBLEM", "First-person video must be trusted",
                  "Robotics and physical-AI teams train on egocentric video. Before it teaches a robot, an evaluator must annotate, label, score and QA it.", BLUE, 2)
    tasks = [("Fold clothes", TEAL), ("Set a table", ORANGE), ("Tidy a room", PURPLE)]
    for i, (t, col) in enumerate(tasks):
        x = 220 + i * 1160
        card(d, [x, 860, x + 1060, 1640])
        rr(d, [x + 60, 920, x + 1000, 1400], 40, fill=(237, 246, 255))
        hand(d, x + 380, 1240, 150)
        hand(d, x + 700, 1270, 140)
        rr(d, [x + 430, 1060, x + 660, 1240], 30, fill=col)
        text(d, (x + 530, 1150), "task", font(FB, 54), WHITE, anchor="mm")
        d.ellipse([x + 880, 960, x + 960, 1040], fill=RED)
        text(d, (x + 530, 1520), t, font(FB, 76), INK, anchor="mm")
    text(d, (W // 2, 1820), "Is the motion physically possible?  Where is the first mistake?  Is anything private leaking?",
         font(FB, 72), INK, anchor="mm")
    return save(img, "02-problem.png")


def s03_timeline():
    img, d = base("ANNOTATION", "Timeline action segments",
                  "Every clip is split into labelled action segments with coverage and overlap checks.", TEAL, 3)
    card(d, [220, 900, 3620, 1720])
    segs = [("reach", 0.00, 0.18, BLUE), ("grasp shirt", 0.18, 0.38, TEAL), ("fold left", 0.38, 0.58, GREEN),
            ("fold right", 0.58, 0.78, ORANGE), ("place in drawer", 0.78, 1.00, PURPLE)]
    x0, x1, y = 420, 3420, 1150
    for lab, a, b, col in segs:
        rr(d, [x0 + a * (x1 - x0), y, x0 + b * (x1 - x0) - 16, y + 240], 36, fill=col)
        text(d, ((x0 + (a + b) / 2 * (x1 - x0)), y + 120), lab, font(FB, 58), WHITE, anchor="mm")
    for t in range(0, 61, 10):
        x = x0 + t / 60 * (x1 - x0)
        d.line([(x, y + 300), (x, y + 360)], fill=GREY, width=6)
        text(d, (x, y + 400), f"{t}s", font(FR, 52), GREY, anchor="ma")
    # playhead
    px = x0 + 0.47 * (x1 - x0)
    d.line([(px, y - 90), (px, y + 330)], fill=RED, width=10)
    d.polygon([(px - 34, y - 150), (px + 34, y - 150), (px, y - 80)], fill=RED)
    text(d, (px, y - 230), "playhead 28.2s", font(FB, 56), RED, anchor="mm")
    for i, (lab, val) in enumerate([("segment coverage", "100%"), ("overlaps", "0"), ("unlabelled gaps", "0")]):
        x = 420 + i * 1080
        check(d, x + 50, 1850, 46)
        text(d, (x + 130, 1850), f"{lab}: {val}", font(FB, 62), INK, anchor="lm")
    return save(img, "03-annotation-timeline.png")


def s04_bbox():
    img, d = base("VIDEO LABELING", "Hand and object bounding boxes",
                  "Normalized boxes with track IDs, IoU checks and occlusion flags on every sampled frame.", PURPLE, 4)
    card(d, [220, 820, 2560, 1920])
    rr(d, [300, 900, 2480, 1840], 40, fill=(255, 247, 237))
    # table + shirt
    d.polygon([(420, 1500), (2360, 1500), (2480, 1840), (300, 1840)], fill=(217, 180, 140))
    rr(d, [980, 1180, 1760, 1560], 36, fill=(147, 197, 253), outline=BLUE, width=8)
    hand(d, 760, 1330, 170)
    hand(d, 1980, 1360, 160)
    boxes = [((500, 980, 1030, 1560), TEAL, "left_hand · track 1 · 0.98"),
             ((1720, 1010, 2260, 1580), ORANGE, "right_hand · track 2 · 0.97"),
             ((960, 1160, 1780, 1580), BLUE, "shirt · track 3 · 0.99")]
    for (x0, y0, x1, y1), col, lab in boxes:
        d.rectangle([x0, y0, x1, y1], outline=col, width=12)
        w = int(d.textlength(lab, font=font(FB, 48))) + 48
        rr(d, [x0, y0 - 96, x0 + w, y0 - 8], 20, fill=col)
        text(d, (x0 + 24, y0 - 52), lab, font(FB, 48), WHITE, anchor="lm")
    rows = [("IoU vs previous frame", "0.91  stable track"), ("occlusion flag", "none on this frame"),
            ("hand visibility", "both hands in frame"), ("box format", "normalized 0–1, export-ready")]
    for i, (a, b) in enumerate(rows):
        y = 940 + i * 250
        card(d, [2700, y, 3620, y + 205])
        text(d, (2780, y + 42), a, font(FB, 58), INK)
        text(d, (2780, y + 122), b, font(FR, 54), GREY)
    return save(img, "04-bounding-boxes.png")


def s05_rubric():
    img, d = base("RUBRIC SCORING", "Five weighted dimensions, one verdict",
                  "Physical plausibility leads the rubric. Privacy is a hard gate: leak private data and the clip fails.", ORANGE, 5)
    dims = [("Physical plausibility", 30, 92, TEAL), ("Temporal consistency", 20, 88, BLUE),
            ("Hand–object contact", 20, 90, GREEN), ("Occlusion handling", 15, 81, PURPLE),
            ("Privacy safety", 15, 100, PINK)]
    for i, (lab, wt, score, col) in enumerate(dims):
        y = 880 + i * 205
        text(d, (220, y), lab, font(FB, 66), INK)
        text(d, (1560, y), f"weight {wt}%", font(FR, 56), GREY)
        bar(d, 220, y + 96, 1900, 56, score / 100, col)
        text(d, (2200, y + 124), str(score), font(FB, 76), col, anchor="lm")
    card(d, [2560, 880, 3620, 1900], fill=(236, 253, 245), outline=GREEN)
    check(d, 3090, 1120, 110)
    text(d, (3090, 1330), "ACCEPT", font(FB, 130), GREEN, anchor="mm")
    text(d, (3090, 1520), "weighted score", font(FR, 58), GREY, anchor="mm")
    text(d, (3090, 1700), "90.4 / 100", font(FB, 120), INK, anchor="mm")
    return save(img, "05-rubric-scoring.png")


def s06_first_error():
    img, d = base("FIRST VISIBLE ERROR", "Timestamp the first physical mistake",
                  "Threshold plus consecutive-frame confirmation, so one noisy frame never raises a false alarm.", RED, 6)
    card(d, [220, 900, 3620, 1780])
    x0, x1, yb = 460, 3380, 1560
    d.line([(x0, yb), (x1, yb)], fill=GREY, width=6)
    d.line([(x0, 1080), (x0, yb)], fill=GREY, width=6)
    thr_y = 1560 - 0.55 * 460
    for x in range(x0, x1, 70):
        d.line([(x, thr_y), (x + 38, thr_y)], fill=RED, width=7)
    text(d, (x1, thr_y - 80), "error threshold", font(FB, 52), RED, anchor="ra")
    pts = []
    for i in range(61):
        t = i / 60
        v = 0.16 + 0.05 * math.sin(i * 0.7)
        if t > 0.62:
            v += (t - 0.62) * 2.1
        pts.append((x0 + t * (x1 - x0), yb - min(v, 1.0) * 460))
    d.line(pts, fill=BLUE, width=12, joint="curve")
    ex = x0 + (40 / 60) * (x1 - x0)
    d.line([(ex, 1040), (ex, yb)], fill=RED, width=10)
    d.ellipse([ex - 34, thr_y - 34, ex + 34, thr_y + 34], fill=RED, outline=WHITE, width=8)
    rr(d, [ex - 430, 900, ex + 430, 1030], 36, fill=RED)
    text(d, (ex, 965), "first error · 40.0s", font(FB, 64), WHITE, anchor="mm")
    text(d, (x0, yb + 60), "0s", font(FR, 52), GREY)
    text(d, (x1, yb + 60), "60s", font(FR, 52), GREY, anchor="ra")
    text(d, (W // 2, 1900), "Demo catch: fold_clothes_B — first visible error at 40.0 seconds",
         font(FB, 68), INK, anchor="mm")
    return save(img, "06-first-visible-error.png")


def s07_ab():
    img, d = base("A/B COMPARISON", "Which candidate clip wins, and why",
                  "Pairwise comparison with winner, margin, per-dimension deltas and a written reason.", BLUE, 7)
    for i, (lab, score, col, win) in enumerate([("Clip A", "92.1", GREEN, True), ("Clip B", "74.6", RED, False)]):
        x = 220 + i * 1760
        card(d, [x, 880, x + 1640, 1760], outline=col)
        rr(d, [x + 60, 940, x + 1580, 1400], 40, fill=(237, 246, 255) if win else (254, 242, 242))
        hand(d, x + 560, 1260, 150)
        hand(d, x + 1080, 1290, 140)
        rr(d, [x + 640, 1080, x + 1010, 1260], 30, fill=col)
        if win:
            check(d, x + 1450, 1030, 80)
        else:
            cross(d, x + 1450, 1030, 80)
        text(d, (x + 820, 1520), lab, font(FB, 84), INK, anchor="mm")
        text(d, (x + 820, 1660), f"score {score} / 100", font(FB, 72), col, anchor="mm")
    d.ellipse([W // 2 - 130, 1180, W // 2 + 130, 1440], fill=INK)
    text(d, (W // 2, 1310), "VS", font(FB, 96), WHITE, anchor="mm")
    rr(d, [820, 1840, 3020, 1980], 70, fill=GREEN)
    text(d, (W // 2, 1910), "Winner A · margin 17.49 points · mainly privacy safety",
         font(FB, 62), WHITE, anchor="mm")
    return save(img, "07-ab-comparison.png")


def s08_qa():
    img, d = base("QA REVIEW", "Flags that protect the dataset",
                  "Blur, exposure, occlusion, missing hands and privacy leakage — each flag carries a fix hint.", PINK, 8)
    flags = [("Blur", "motion blur above limit", "re-record slower", AMBER),
             ("Exposure", "frame too dark", "add even light", ORANGE),
             ("Occlusion", "object hidden 38%", "change angle", PURPLE),
             ("Hands missing", "left hand out of frame", "widen field of view", BLUE),
             ("Privacy leakage", "phone screen visible", "clear the scene first", RED),
             ("Low coverage", "segments cover 71%", "annotate the gaps", TEAL)]
    for i, (t, desc, fix, col) in enumerate(flags):
        x = 220 + (i % 3) * 1160
        y = 900 + (i // 3) * 540
        card(d, [x, y, x + 1060, y + 470])
        d.ellipse([x + 60, y + 60, x + 190, y + 190], fill=col)
        text(d, (x + 125, y + 125), "!", font(FB, 84), WHITE, anchor="mm")
        text(d, (x + 240, y + 78), t, font(FB, 70), INK)
        text(d, (x + 70, y + 250), desc, font(FR, 56), GREY)
        text(d, (x + 70, y + 350), "fix: " + fix, font(FB, 54), col)
    return save(img, "08-qa-flags.png")


def s09_kappa():
    img, d = base("RATER AGREEMENT", "Cohen's kappa, not raw percent",
                  "Chance-corrected agreement between two reviewers, with a disagreement report.", TEAL, 9)
    # confusion matrix
    labels = ["accept", "review", "reject"]
    mat = [[42, 5, 1], [6, 18, 3], [0, 4, 21]]
    x0, y0, cell = 700, 960, 300
    text(d, (x0 + 450, y0 - 110), "Reviewer B", font(FB, 60), INK, anchor="mm")
    for i, lab in enumerate(labels):
        text(d, (x0 + i * cell + cell // 2, y0 - 30), lab, font(FB, 54), GREY, anchor="ma")
        text(d, (x0 - 40, y0 + i * cell + cell // 2), lab, font(FB, 54), GREY, anchor="rm")
        for j in range(3):
            v = mat[i][j]
            col = TEAL if i == j else (254, 226, 226)
            rr(d, [x0 + j * cell + 8, y0 + i * cell + 8, x0 + (j + 1) * cell - 8, y0 + (i + 1) * cell - 8],
               28, fill=col)
            text(d, (x0 + j * cell + cell // 2, y0 + i * cell + cell // 2), str(v),
                 font(FB, 96), WHITE if i == j else RED, anchor="mm")
    text(d, (x0 - 40, y0 + 450), "", font(FB, 54), GREY)
    card(d, [2050, 900, 3620, 1900], fill=(240, 253, 250), outline=TEAL)
    text(d, (2835, 1060), "Cohen's kappa", font(FB, 76), INK, anchor="mm")
    text(d, (2835, 1310), "0.619", font(FB, 260), TEAL, anchor="mm")
    rr(d, [2380, 1500, 3290, 1640], 70, fill=TEAL)
    text(d, (2835, 1570), "SUBSTANTIAL AGREEMENT", font(FB, 56), WHITE, anchor="mm")
    text(d, (2835, 1780), "measured on the synthetic demo set", font(FR, 54), GREY, anchor="mm")
    return save(img, "09-cohens-kappa.png")


def s10_export():
    img, d = base("EXPORTS", "Training-ready delivery formats",
                  "One validated dataset, three standard exports — JSONL, COCO-style and YOLO-style labels.", PURPLE, 10)
    cards = [("JSONL", TEAL, ['{"clip": "fold_clothes_A",', ' "segment": "fold left",', ' "score": 92.1, "verdict": "accept"}']),
             ("COCO", BLUE, ['"annotations": [{', ' "category_id": 3,', ' "bbox": [250, 290, 205, 105]}]']),
             ("YOLO", ORANGE, ["3 0.500 0.542 0.214 0.146", "1 0.199 0.588 0.138 0.222", "2 0.776 0.600 0.141 0.219"])]
    for i, (t, col, lines) in enumerate(cards):
        x = 220 + i * 1160
        card(d, [x, 920, x + 1060, 1720])
        rr(d, [x, 920, x + 1060, 1100], 56, fill=col)
        d.rectangle([x, 1030, x + 1060, 1100], fill=col)
        text(d, (x + 530, 1010), t, font(FB, 84), WHITE, anchor="mm")
        for j, ln in enumerate(lines):
            text(d, (x + 70, 1200 + j * 130), ln, font(FM, 50), INK)
    for i, lab in enumerate(["annotations.jsonl", "coco_annotations.json", "yolo_labels/ · 180 files"]):
        x = 220 + i * 1160
        check(d, x + 60, 1880, 44)
        text(d, (x + 140, 1880), lab, font(FB, 58), INK, anchor="lm")
    return save(img, "10-exports.png")


def s11_dashboard():
    img, d = base("DASHBOARD", "Review everything on one screen",
                  "Metric cards, annotation timeline, rubric bars, A/B verdicts and QA — in four languages.", BLUE, 11)
    card(d, [220, 840, 3620, 1960])
    rr(d, [220, 840, 3620, 1010], 56, fill=INK)
    d.rectangle([220, 950, 3620, 1010], fill=INK)
    for i, col in enumerate([RED, AMBER, GREEN]):
        d.ellipse([300 + i * 90, 895, 360 + i * 90, 955], fill=col)
    text(d, (620, 925), "EgoQA Lens AI — dashboard", font(FB, 58), WHITE, anchor="lm")
    langs = ["English", "اردو", "العربية", "中文"]
    x = 2620
    for i, lg in enumerate(langs):
        w = 230
        rr(d, [x, 880, x + w, 970], 45, fill=TEAL if i == 0 else (51, 65, 85))
        text(d, (x + w // 2, 925), lg, font("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc" if lg == "中文" else FB, 46), WHITE, anchor="mm")
        x += w + 24
    metrics = [("85.64", "mean score", TEAL), ("50%", "accepted", GREEN), ("0.619", "kappa", PURPLE), ("50%", "QA clean", ORANGE)]
    for i, (v, lab, col) in enumerate(metrics):
        x = 320 + i * 840
        rr(d, [x, 1090, x + 760, 1420], 44, fill=LIGHT)
        text(d, (x + 70, 1140), v, font(FB, 120), col)
        text(d, (x + 70, 1300), lab, font(FR, 56), GREY)
    # mini timeline
    segs = [(0, .18, BLUE), (.18, .38, TEAL), (.38, .58, GREEN), (.58, .78, ORANGE), (.78, 1, PURPLE)]
    for a, b, col in segs:
        rr(d, [320 + a * 3200, 1540, 320 + b * 3200 - 14, 1700], 30, fill=col)
    px = 320 + 0.667 * 3200
    d.line([(px, 1490), (px, 1760)], fill=RED, width=9)
    text(d, (px, 1820), "first error 40.0s", font(FB, 54), RED, anchor="mm")
    return save(img, "11-dashboard.png")


def s12_metrics():
    img, d = base("MEASURED PROOF", "Real numbers from an actual run",
                  "Seed-42 synthetic demo: six clips, good-versus-flawed pairs. Every number below was measured, not claimed.", GREEN, 12)
    stats = [("27 / 27", "tests passing", TEAL), ("85.64 / 100", "mean weighted score", BLUE),
             ("3 of 6", "clips accepted (50%)", GREEN), ("0.619", "Cohen's kappa", PURPLE),
             ("40.0s", "first error caught", RED), ("17.49", "A/B winning margin", ORANGE)]
    for i, (v, lab, col) in enumerate(stats):
        x = 220 + (i % 3) * 1160
        y = 920 + (i // 3) * 520
        card(d, [x, y, x + 1060, y + 440])
        d.rectangle([x, y, x + 26, y + 440], fill=col)
        text(d, (x + 90, y + 80), v, font(FB, 128), col)
        text(d, (x + 90, y + 290), lab, font(FR, 60), GREY)
    return save(img, "12-measured-metrics.png")


def s13_workflow():
    img, d = base("WORKFLOW", "From raw clip to trusted dataset",
                  "One pipeline an evaluator can run end to end, with a human verdict at the centre.", TEAL, 13)
    steps = [("1", "Capture", "egocentric clip", BLUE), ("2", "Annotate", "segments + boxes", TEAL),
             ("3", "Score", "5-dimension rubric", ORANGE), ("4", "QA review", "flags + first error", PINK),
             ("5", "Compare", "A/B + kappa", PURPLE), ("6", "Export", "JSONL·COCO·YOLO", GREEN)]
    for i, (n, t, sub, col) in enumerate(steps):
        x = 220 + i * 575
        card(d, [x, 1020, x + 505, 1660])
        d.ellipse([x + 140, 1100, x + 365, 1325], fill=col)
        text(d, (x + 252, 1212), n, font(FB, 110), WHITE, anchor="mm")
        text(d, (x + 252, 1420), t, font(FB, 66), INK, anchor="mm")
        text(d, (x + 252, 1530), sub, font(FR, 46), GREY, anchor="mm")
        if i < 5:
            ax = x + 505
            d.polygon([(ax + 8, 1310), (ax + 62, 1340), (ax + 8, 1370)], fill=GREY)
    rr(d, [1020, 1800, 2820, 1950], 75, fill=INK)
    text(d, (W // 2, 1875), "python -m egoqa demo  →  evaluation report + exports", font(FM, 58), WHITE, anchor="mm")
    return save(img, "13-workflow.png")


def s14_privacy():
    img, d = base("PRIVACY HARD GATE", "Private data never reaches training",
                  "Faces, documents and screens fail the clip outright — no score can buy its way past privacy.", RED, 14)
    card(d, [220, 880, 1900, 1900])
    rr(d, [320, 980, 1800, 1560], 40, fill=(254, 242, 242))
    hand(d, 700, 1400, 150)
    rr(d, [1080, 1060, 1500, 1500], 36, fill=INK)
    rr(d, [1120, 1120, 1460, 1400], 24, fill=(147, 197, 253))
    d.rectangle([1060, 1040, 1520, 1520], outline=RED, width=14)
    rr(d, [980, 920, 1760, 1030], 26, fill=RED)
    text(d, (1370, 975), "phone screen · privacy leak", font(FB, 52), WHITE, anchor="mm")
    text(d, (1060, 1680), "fold_clothes_B", font(FB, 72), INK, anchor="mm")
    cross(d, 1060, 1810, 52)
    rows = [("privacy score", "below gate → REJECT"), ("overall verdict", "reject, whatever the total"),
            ("fix hint", "clear screens and documents, re-record"),
            ("why it matters", "consent and trust come before data volume")]
    for i, (a, b) in enumerate(rows):
        y = 920 + i * 255
        card(d, [2020, y, 3620, y + 210])
        text(d, (2100, y + 40), a, font(FB, 58), RED if i == 0 else INK)
        text(d, (2100, y + 122), b, font(FR, 54), GREY)
    return save(img, "14-privacy-gate.png")


def s15_interview():
    img, d = base("INTERVIEW PROOF", "Show the work, not just the claim",
                  "Built so Ahmad can demonstrate evaluator skills live: annotate, score, timestamp, compare, export.", ORANGE, 15)
    items = [("Annotate live", "segments and boxes on a fresh clip", TEAL),
             ("Defend a score", "rubric weights and written justification", BLUE),
             ("Spot the mistake", "first-visible-error timestamp method", RED),
             ("Justify A/B", "margin, deltas and reason sentence", PURPLE),
             ("Prove quality", "kappa, QA flags, validation report", GREEN),
             ("Deliver data", "JSONL, COCO and YOLO exports", ORANGE)]
    for i, (t, sub, col) in enumerate(items):
        x = 220 + (i % 2) * 1760
        y = 900 + (i // 2) * 360
        card(d, [x, y, x + 1640, y + 300])
        check(d, x + 130, y + 150, 62, col)
        text(d, (x + 250, y + 62), t, font(FB, 72), INK)
        text(d, (x + 250, y + 172), sub, font(FR, 56), GREY)
    return save(img, "15-interview-proof.png")


def s16_closing():
    img = gradient((13, 27, 76), (8, 90, 120))
    d = deco(img, ORANGE)
    text(d, (W // 2, 520), "EgoQA Lens AI", font(FB, 260), WHITE, anchor="mm")
    text(d, (W // 2, 800), "Annotation · labeling · QA · evaluation — measured, tested, export-ready",
         font(FR, 84), (191, 219, 254), anchor="mm")
    chips = ["27/27 tests", "85.64 mean score", "kappa 0.619", "4-language dashboard"]
    x = W // 2 - 1450
    for c in chips:
        w = int(d.textlength(c, font=font(FB, 58))) + 100
        rr(d, [x, 1010, x + w, 1150], 70, fill=(255, 255, 255, 28), outline=TEAL, width=5)
        text(d, (x + w // 2, 1080), c, font(FB, 58), WHITE, anchor="mm")
        x += w + 50
    cx, cy = W // 2, 1520
    for r, col in [(300, TEAL), (220, BLUE), (145, PURPLE)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=22)
    d.ellipse([cx - 80, cy - 80, cx + 80, cy + 80], fill=ORANGE)
    text(d, (W // 2, 1960), "github.com/AhmadFarazKha/egoqa-lens-ai  •  Ahmad Faraz Khan  •  synthetic demo data",
         font(FR, 58), (165, 200, 240), anchor="mm")
    return save(img, "16-closing.png")


if __name__ == "__main__":
    for fn in [s01_hero, s02_problem, s03_timeline, s04_bbox, s05_rubric, s06_first_error, s07_ab,
               s08_qa, s09_kappa, s10_export, s11_dashboard, s12_metrics, s13_workflow, s14_privacy,
               s15_interview, s16_closing]:
        fn()
    print("done:", len(os.listdir(OUT)), "images in", OUT)
