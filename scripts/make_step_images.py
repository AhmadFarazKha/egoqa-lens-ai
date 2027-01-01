#!/usr/bin/env python3
"""Render one native 3840x2160 image per workflow step (assets/steps/)."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_media import (W, H, INK, WHITE, TEAL, ORANGE, PURPLE, PINK, GREEN, RED, AMBER,
                        BLUE, GREY, LIGHT, FB, FR, FM, font, gradient, deco, rr, text, wrap,
                        card, bar, check, cross, hand)
from steps_data import STEPS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "steps")
os.makedirs(OUT, exist_ok=True)
CJK = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"


def motif(d, n, col, box):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if n == 1:  # clip intake
        rr(d, [cx - 620, cy - 340, cx + 620, cy + 340], 48, fill=(237, 246, 255), outline=col, width=10)
        hand(d, cx - 260, cy + 120, 150); hand(d, cx + 280, cy + 140, 140)
        rr(d, [cx - 180, cy - 190, cx + 180, cy - 40], 30, fill=col)
        d.polygon([(cx - 40, cy - 155), (cx - 40, cy - 75), (cx + 45, cy - 115)], fill=WHITE)
        text(d, (cx, cy + 420), "fold_clothes_A · 60s · egocentric", font(FB, 62), INK, anchor="mm")
    elif n == 2:  # privacy sweep
        rr(d, [cx - 620, cy - 340, cx + 620, cy + 340], 48, fill=(254, 242, 242), outline=col, width=10)
        hand(d, cx - 330, cy + 140, 150)
        rr(d, [cx + 60, cy - 260, cx + 460, cy + 220], 36, fill=INK)
        rr(d, [cx + 105, cy - 190, cx + 415, cy + 120], 24, fill=(147, 197, 253))
        d.rectangle([cx + 40, cy - 285, cx + 480, cy + 245], outline=RED, width=14)
        rr(d, [cx - 40, cy - 420, cx + 560, cy - 310], 26, fill=RED)
        text(d, (cx + 260, cy - 365), "privacy leak", font(FB, 56), WHITE, anchor="mm")
    elif n == 3:  # watch full
        rr(d, [x0 + 120, cy - 90, x1 - 120, cy + 90], 90, fill=LIGHT)
        rr(d, [x0 + 120, cy - 90, cx + 200, cy + 90], 90, fill=col)
        d.ellipse([cx + 120, cy - 130, cx + 380, cy + 130], fill=WHITE, outline=col, width=12)
        d.polygon([(cx + 215, cy - 55), (cx + 215, cy + 55), (cx + 305, cy)], fill=col)
        for t in range(0, 61, 15):
            x = x0 + 120 + t / 60 * (x1 - x0 - 240)
            text(d, (x, cy + 170), f"{t}s", font(FR, 54), GREY, anchor="ma")
        text(d, (cx, cy - 300), "watch start → finish, no skipping", font(FB, 68), INK, anchor="mm")
    elif n == 4:  # segmentation
        segs = [("reach", .18, BLUE), ("grasp", .20, TEAL), ("fold L", .20, GREEN), ("fold R", .20, ORANGE), ("place", .22, PURPLE)]
        x = x0 + 100
        for lab, frac, c in segs:
            w = frac * (x1 - x0 - 200)
            rr(d, [x, cy - 150, x + w - 16, cy + 150], 36, fill=c)
            text(d, (x + w / 2, cy), lab, font(FB, 62), WHITE, anchor="mm")
            x += w
        text(d, (cx, cy + 300), "coverage 100% · overlaps 0 · gaps 0", font(FB, 64), INK, anchor="mm")
    elif n == 5:  # bbox
        d.polygon([(x0 + 160, cy + 260), (x1 - 160, cy + 260), (x1 - 60, cy + 430), (x0 + 60, cy + 430)], fill=(217, 180, 140))
        rr(d, [cx - 380, cy - 160, cx + 380, cy + 260], 36, fill=(147, 197, 253), outline=BLUE, width=8)
        hand(d, cx - 620, cy + 60, 160); hand(d, cx + 640, cy + 80, 150)
        for (bx0, by0, bx1, by1), c, lab in [((cx - 880, cy - 300, cx - 380, cy + 300), TEAL, "left_hand"),
                                             ((cx + 400, cy - 270, cx + 880, cy + 310), ORANGE, "right_hand"),
                                             ((cx - 400, cy - 180, cx + 400, cy + 280), BLUE, "shirt")]:
            d.rectangle([bx0, by0, bx1, by1], outline=c, width=12)
            rr(d, [bx0, by0 - 92, bx0 + int(d.textlength(lab, font=font(FB, 50))) + 52, by0 - 8], 20, fill=c)
            text(d, (bx0 + 26, by0 - 50), lab, font(FB, 50), WHITE, anchor="lm")
    elif n == 6:  # tracking
        for i in range(3):
            x = x0 + 260 + i * 620
            rr(d, [x - 240, cy - 300, x + 240, cy + 300], 40, fill=LIGHT, outline=GREY, width=5)
            hand(d, x, cy + 60, 130)
            d.rectangle([x - 200, cy - 240, x + 200, cy + 240], outline=col, width=10)
            text(d, (x, cy - 390), f"frame {i*10}s · track 1", font(FB, 52), INK, anchor="mm")
            if i < 2:
                text(d, (x + 310, cy), "IoU\n0.91", font(FB, 52), col, anchor="mm")
        rr(d, [cx - 520, cy + 400, cx + 520, cy + 520], 60, fill=AMBER)
        text(d, (cx, cy + 460), "occluded frames flagged, never guessed", font(FB, 56), WHITE, anchor="mm")
    elif n == 7:  # frame QA
        flags = [("Blur", AMBER), ("Exposure", ORANGE), ("Occlusion", PURPLE),
                 ("Hands missing", BLUE), ("Privacy leak", RED), ("Low coverage", TEAL)]
        for i, (lab, c) in enumerate(flags):
            x = x0 + 140 + (i % 3) * 660
            y = cy - 330 + (i // 3) * 360
            card(d, [x, y, x + 600, y + 300])
            d.ellipse([x + 45, y + 45, x + 165, y + 165], fill=c)
            text(d, (x + 105, y + 105), "!", font(FB, 76), WHITE, anchor="mm")
            text(d, (x + 200, y + 70), lab, font(FB, 58), INK)
            text(d, (x + 55, y + 205), "flag + fix hint", font(FR, 50), GREY)
    elif n == 8:  # rubric
        dims = [("Physical plausibility", 92, TEAL), ("Temporal consistency", 88, BLUE),
                ("Hand–object contact", 90, GREEN), ("Occlusion handling", 81, PURPLE), ("Privacy safety", 100, PINK)]
        for i, (lab, score, c) in enumerate(dims):
            y = cy - 380 + i * 165
            text(d, (x0 + 160, y), lab, font(FB, 58), INK)
            bar(d, x0 + 160, y + 78, 1250, 48, score / 100, c)
            text(d, (x0 + 1480, y + 102), str(score), font(FB, 66), c, anchor="lm")
    elif n == 9:  # first error
        gx0, gx1, gy = x0 + 180, x1 - 180, cy + 300
        d.line([(gx0, gy), (gx1, gy)], fill=GREY, width=6)
        thr = gy - 250
        for x in range(gx0, gx1, 70):
            d.line([(x, thr), (x + 38, thr)], fill=RED, width=7)
        pts = []
        for i in range(61):
            t = i / 60
            v = 0.16 + 0.05 * math.sin(i * 0.7) + (max(0, t - 0.62) * 2.1)
            pts.append((gx0 + t * (gx1 - gx0), gy - min(v, 1) * 440))
        d.line(pts, fill=BLUE, width=12, joint="curve")
        ex = gx0 + 40 / 60 * (gx1 - gx0)
        d.line([(ex, cy - 330), (ex, gy)], fill=RED, width=10)
        rr(d, [ex - 400, cy - 470, ex + 400, cy - 350], 36, fill=RED)
        text(d, (ex, cy - 410), "first error · 40.0s", font(FB, 60), WHITE, anchor="mm")
    elif n == 10:  # cause effect
        chain = [("hand passes\nthrough cloth", RED), ("contact\nbreaks", ORANGE), ("segment\ninvalid", PURPLE)]
        for i, (lab, c) in enumerate(chain):
            x = x0 + 220 + i * 680
            card(d, [x, cy - 260, x + 560, cy + 260], outline=c)
            text(d, (x + 280, cy), lab, font(FB, 64), c, anchor="mm", spacing=16)
            if i < 2:
                d.polygon([(x + 575, cy - 40), (x + 665, cy), (x + 575, cy + 40)], fill=GREY)
        text(d, (cx, cy + 420), "written justification attached to the verdict", font(FB, 62), INK, anchor="mm")
    elif n == 11:  # A/B
        for i, (lab, score, c, win) in enumerate([("Clip A", "92.1", GREEN, True), ("Clip B", "74.6", RED, False)]):
            x = x0 + 180 + i * 1060
            card(d, [x, cy - 400, x + 940, cy + 400], outline=c)
            hand(d, x + 470, cy + 40, 150)
            (check if win else cross)(d, x + 800, cy - 280, 70)
            text(d, (x + 470, cy + 300), f"{lab} · {score}", font(FB, 72), c, anchor="mm")
        d.ellipse([cx - 110, cy - 110, cx + 110, cy + 110], fill=INK)
        text(d, (cx, cy), "VS", font(FB, 80), WHITE, anchor="mm")
    elif n == 12:  # kappa
        mat = [[42, 5, 1], [6, 18, 3], [0, 4, 21]]
        mx, my, cell = x0 + 320, cy - 360, 240
        for i in range(3):
            for j in range(3):
                c = TEAL if i == j else (254, 226, 226)
                rr(d, [mx + j * cell + 7, my + i * cell + 7, mx + (j + 1) * cell - 7, my + (i + 1) * cell - 7], 26, fill=c)
                text(d, (mx + j * cell + cell // 2, my + i * cell + cell // 2), str(mat[i][j]),
                     font(FB, 84), WHITE if i == j else RED, anchor="mm")
        text(d, (x1 - 520, cy - 160), "kappa", font(FB, 72), INK, anchor="mm")
        text(d, (x1 - 520, cy + 60), "0.619", font(FB, 200), TEAL, anchor="mm")
        text(d, (x1 - 520, cy + 300), "substantial agreement", font(FR, 54), GREY, anchor="mm")
    elif n == 13:  # decision
        for i, (lab, c, cnt) in enumerate([("ACCEPT", GREEN, "3 clips"), ("REVIEW", AMBER, "borderline"), ("REJECT", RED, "privacy / physics")]):
            x = x0 + 180 + i * 680
            card(d, [x, cy - 380, x + 600, cy + 380], outline=c)
            (check if i == 0 else cross if i == 2 else lambda dd, a, b, r: dd.ellipse([a - r, b - r, a + r, b + r], fill=AMBER))(d, x + 300, cy - 140, 95)
            if i == 1:
                text(d, (x + 300, cy - 140), "?", font(FB, 110), WHITE, anchor="mm")
            text(d, (x + 300, cy + 110), lab, font(FB, 78), c, anchor="mm")
            text(d, (x + 300, cy + 240), cnt, font(FR, 54), GREY, anchor="mm")
    elif n == 14:  # export
        for i, (lab, c, lines) in enumerate([("JSONL", TEAL, ['{"clip": "fold_A",', ' "verdict": "accept"}']),
                                             ("COCO", BLUE, ['"bbox": [250, 290,', ' 205, 105]']),
                                             ("YOLO", ORANGE, ["3 0.500 0.542", "1 0.199 0.588"])]):
            x = x0 + 140 + i * 680
            card(d, [x, cy - 380, x + 620, cy + 380])
            rr(d, [x, cy - 380, x + 620, cy - 220], 48, fill=c)
            d.rectangle([x, cy - 290, x + 620, cy - 220], fill=c)
            text(d, (x + 310, cy - 300), lab, font(FB, 76), WHITE, anchor="mm")
            for j, ln in enumerate(lines):
                text(d, (x + 60, cy - 110 + j * 120), ln, font(FM, 48), INK)
    elif n == 15:  # report proof
        metrics = [("85.64", "mean score", TEAL), ("50%", "accepted", GREEN), ("0.619", "kappa", PURPLE), ("21/21", "tests", ORANGE)]
        for i, (v, lab, c) in enumerate(metrics):
            x = x0 + 140 + (i % 2) * 1060
            y = cy - 400 + (i // 2) * 430
            card(d, [x, y, x + 980, y + 360])
            text(d, (x + 80, y + 60), v, font(FB, 130), c)
            text(d, (x + 80, y + 240), lab, font(FR, 58), GREY)


def render(n, step):
    col = step["color"]
    img = gradient((248, 250, 255), (226, 238, 255))
    d = deco(img, col)
    # progress dots
    for i in range(15):
        x = 220 + i * 92
        d.ellipse([x, 120, x + 56, 176], fill=col if i < n else (203, 213, 225))
    text(d, (W - 220, 148), f"STEP {n} OF 15", font(FB, 62), col, anchor="rm")
    d.ellipse([220, 260, 560, 600], fill=col)
    text(d, (390, 430), str(n), font(FB, 190), WHITE, anchor="mm")
    text(d, (650, 300), step["title"], font(FB, 128), INK)
    text(d, (650, 480), wrap(step["purpose"], font(FR, 64), W - 950, d), font(FR, 64), GREY, spacing=16)
    card(d, [220, 700, 3620, 1620])
    motif(d, n, col, (220, 700, 3620, 1620))
    cols = [("INPUT", step["input"]), ("ACTION", step["action"]), ("OUTPUT", step["output"])]
    for i, (lab, val) in enumerate(cols):
        x = 220 + i * 1160
        card(d, [x, 1670, x + 1060, 1975])
        rr(d, [x + 50, 1720, x + 50 + int(d.textlength(lab, font=font(FB, 46))) + 56, 1810], 45, fill=col)
        text(d, (x + 78, 1765), lab, font(FB, 46), WHITE, anchor="lm")
        text(d, (x + 50, 1845), wrap(val, font(FR, 44), 960, d), font(FR, 44), INK, spacing=9)
    text(d, (220, H - 100), "EgoQA Lens AI · Ahmad Faraz Khan · synthetic demo data", font(FR, 44), GREY)
    text(d, (W - 220, H - 100), "QA check in notes below the image", font(FB, 44), col, anchor="ra")
    name = f"step-{n:02d}-{step['slug']}.png"
    img.save(os.path.join(OUT, name), optimize=True)
    print(name, img.size)
    return name


if __name__ == "__main__":
    for i, s in enumerate(STEPS, 1):
        render(i, s)
    print("done", len(os.listdir(OUT)), "step images")
