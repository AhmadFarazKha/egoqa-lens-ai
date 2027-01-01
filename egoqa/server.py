"""Backend API server for EgoQA Lens AI (stdlib only, zero dependencies).

Run:  python -m egoqa serve --port 8000
Then: http://localhost:8000/            dashboard (fetches the API)
      http://localhost:8000/api/health
      http://localhost:8000/api/demo-report
      http://localhost:8000/api/steps
      POST /api/evaluate   {"physical_plausibility": 4.6, ...}  (0-5 each)
      POST /api/compare    {"clip_a": "fold_clothes_A", "clip_b": "fold_clothes_B"}

The handler functions below are pure and unit-tested; the HTTP layer is a
thin http.server wrapper around them.
"""
from __future__ import annotations

import json
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .cli import build_report
from .scoring import RUBRIC_WEIGHTS, RubricScores, compare_pair
from .synthetic import synthetic_dataset

ROOT = Path(__file__).resolve().parent.parent
DASHBOARD = ROOT / "dashboard"

STEPS = [
    "Receive the egocentric clip", "Privacy and consent sweep", "Watch the full clip",
    "Timeline segmentation", "Hand and object bounding-box labeling",
    "Track IDs and occlusion handling", "Frame QA: blur, exposure, visibility",
    "Rubric scoring: five dimensions", "First-visible-error timestamp",
    "Cause-and-effect justification", "A/B comparison",
    "Second reviewer and Cohen's kappa", "Accept, review, or reject decision",
    "Export JSONL, COCO and YOLO", "Report, dashboard and interview proof",
]


def health() -> dict:
    return {"status": "ok", "service": "egoqa-lens-ai", "version": "1.0.0",
            "endpoints": ["/api/health", "/api/demo-report", "/api/steps",
                          "POST /api/evaluate", "POST /api/compare"]}


def demo_report(seed: int = 42) -> dict:
    """Full synthetic evaluation report (same payload the CLI writes)."""
    return build_report(synthetic_dataset(seed=seed))


def steps() -> dict:
    slugs = ["receive-clip", "privacy-consent-sweep", "watch-full-clip", "timeline-segmentation",
             "bbox-labeling", "tracking-occlusion", "frame-qa", "rubric-scoring",
             "first-visible-error", "cause-effect", "ab-comparison", "kappa-agreement",
             "decision", "export", "report-proof"]
    return {"steps": [{"step": i + 1, "title": title,
                        "image": "assets/steps/step-%02d-%s.png" % (i + 1, slug),
                        "node_diagram": "assets/steps/step-%02d-nodes.png" % (i + 1)}
                       for i, (title, slug) in enumerate(zip(STEPS, slugs))],
            "count": len(STEPS), "docs": "docs/STEPS.md"}


def evaluate(payload: dict) -> dict:
    """Score one clip from five rubric dimensions (each 0-5)."""
    missing = [k for k in RUBRIC_WEIGHTS if k not in payload]
    if missing:
        raise ValueError(f"missing rubric dimensions: {', '.join(missing)}")
    scores = RubricScores(
        **{k: float(payload[k]) for k in RUBRIC_WEIGHTS},
        justification=str(payload.get("justification", "")))
    return {"rubric": scores.to_dict(), "weights": RUBRIC_WEIGHTS}


def compare(payload: dict) -> dict:
    """A/B-compare two clips from the synthetic demo dataset by clip ID."""
    clips = {c.clip_id: c for c in synthetic_dataset(seed=int(payload.get("seed", 42)))}
    a, b = payload.get("clip_a"), payload.get("clip_b")
    if a not in clips or b not in clips:
        raise ValueError(f"unknown clip id; available: {', '.join(sorted(clips))}")
    return compare_pair(clips[a], clips[b])


ROUTES_GET = {"/api/health": health, "/api/demo-report": demo_report, "/api/steps": steps}
ROUTES_POST = {"/api/evaluate": evaluate, "/api/compare": compare}


class Handler(BaseHTTPRequestHandler):
    server_version = "EgoQALensAI/1.0"

    def log_message(self, *args):  # keep console clean
        pass

    def _json(self, obj, status=200):
        body = json.dumps(obj, indent=2).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ROUTES_GET:
            return self._json(ROUTES_GET[path]())
        rel = "index.html" if path in ("/", "") else path.lstrip("/")
        # dashboard files at root, project assets under /assets/
        candidate = (DASHBOARD / rel) if not rel.startswith("assets/") else (ROOT / rel)
        if candidate.is_file() and ROOT in candidate.resolve().parents:
            data = candidate.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type",
                             mimetypes.guess_type(candidate.name)[0] or "application/octet-stream")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            return self.wfile.write(data)
        return self._json({"error": "not found", "path": path}, 404)

    def do_POST(self):
        path = self.path.split("?")[0]
        if path not in ROUTES_POST:
            return self._json({"error": "not found", "path": path}, 404)
        try:
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length) or b"{}")
            return self._json(ROUTES_POST[path](payload))
        except (ValueError, TypeError) as exc:
            return self._json({"error": str(exc)}, 400)


def serve(port: int = 8000) -> int:
    httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"EgoQA Lens AI server: http://localhost:{port}/  (dashboard + /api/*)")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(serve())
