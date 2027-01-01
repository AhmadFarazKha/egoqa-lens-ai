"""Render thumbnail/preview assets with PIL (illustrations, not screenshots
of real footage). Run: python scripts/make_assets.py"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
BLUE, VIOLET, TEAL, ROSE, AMBER = (37, 99, 235), (124, 58, 237), (13, 148, 136), (225, 29, 72), (245, 158, 11)
INK, MUTED, BG = (23, 35, 59), (91, 107, 140), (244, 247, 255)


def font(size, bold=False):
    names = ["DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"]
    for name in names:
        for base in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/"):
            try:
                return ImageFont.truetype(base + name, size)
            except OSError:
                continue
    return ImageFont.load_default()


def gradient(draw, w, h, left, right):
    for x in range(w):
        ratio = x / w
        color = tuple(int(left[i] + (right[i] - left[i]) * ratio) for i in range(3))
        draw.line([(x, 0), (x, h)], fill=color)


def thumbnail(report):
    w, h = 1280, 720
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    gradient(d, w, 300, BLUE, VIOLET)
    d.text((60, 60), "EgoQA Lens AI", font=font(84, True), fill="white")
    d.text((62, 170), "Egocentric annotation · Video labeling · QA review", font=font(34), fill=(219, 234, 254))
    d.text((62, 220), "Physical-AI video evaluation with first-error timestamps", font=font(34), fill=(219, 234, 254))
    # Timeline segments + first-error marker
    actions = ["pick garment", "shake out", "fold sleeves", "fold in half", "place in drawer"]
    colors = [BLUE, TEAL, VIOLET, (219, 39, 119), (234, 88, 12)]
    x, y, seg_w = 60, 360, (w - 120) // 5
    for i, (action, color) in enumerate(zip(actions, colors)):
        d.rounded_rectangle([x + i * seg_w, y, x + (i + 1) * seg_w - 6, y + 90], 14, fill=color)
        d.text((x + i * seg_w + 16, y + 32), action, font=font(24, True), fill="white")
    marker_x = x + int((w - 120) * 40 / 60)
    d.line([(marker_x, y - 18), (marker_x, y + 108)], fill=ROSE, width=6)
    d.text((marker_x - 120, y + 122), "first visible error @ 40.0s", font=font(26, True), fill=ROSE)
    m = report["headline_metrics"]
    stats = [f"{m['clips_evaluated']} clips", f"{m['accepted']} accepted",
             f"mean {m['mean_weighted_score']}/100",
             f"kappa {report['inter_rater_agreement']['kappa']}"]
    x = 60
    for stat in stats:
        tw = d.textlength(stat, font=font(30, True)) + 44
        d.rounded_rectangle([x, 590, x + tw, 662], 36, fill="white", outline=(219, 228, 245), width=2)
        d.text((x + 22, 608), stat, font=font(30, True), fill=INK)
        x += tw + 24
    d.text((60, 678), "Synthetic demo data only · Ahmad Faraz Khan", font=font(22), fill=MUTED)
    img.save(ROOT / "assets" / "thumbnail.png")


def preview(report):
    """Dashboard-style preview card grid (PIL illustration of the web UI)."""
    w, h = 1280, 800
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    d.text((50, 36), "EgoQA Lens AI — dashboard preview", font=font(40, True), fill=INK)
    d.text((50, 92), "English | Urdu | Arabic | Chinese · RTL supported · synthetic data",
           font=font(24), fill=MUTED)
    y = 150
    for clip in report["clips"]:
        r = clip["rubric"]
        d.rounded_rectangle([50, y, w - 50, y + 86], 16, fill="white",
                            outline=(219, 228, 245), width=2)
        color = TEAL if r["verdict"] == "accept" else AMBER if r["verdict"] == "review" else ROSE
        d.ellipse([76, y + 26, 110, y + 60], fill=color)
        d.text((130, y + 16), clip["clip_id"], font=font(28, True), fill=INK)
        d.text((130, y + 50), f"score {r['weighted_total']}/100 · {r['verdict']} · "
                              f"QA flags {len(clip['qa_flags'])}", font=font(23), fill=MUTED)
        bar_x, bar_w = 760, 420
        d.rounded_rectangle([bar_x, y + 32, bar_x + bar_w, y + 54], 11, fill=(232, 238, 251))
        d.rounded_rectangle([bar_x, y + 32, bar_x + bar_w * r["weighted_total"] / 100, y + 54],
                            11, fill=BLUE)
        y += 102
    img.save(ROOT / "assets" / "dashboard-preview.png")


if __name__ == "__main__":
    report = json.loads((ROOT / "examples" / "evaluation_report.json").read_text())
    (ROOT / "assets").mkdir(exist_ok=True)
    thumbnail(report)
    preview(report)
    print("assets/thumbnail.png + assets/dashboard-preview.png written")
