#!/usr/bin/env python3
"""Build presentation + workflow videos: step images, Ken Burns motion,
English narration (Piper TTS, en_GB-alan-medium). No burned-in captions.

Requires: ffmpeg, piper (PIPER_BIN / PIPER_MODEL env or defaults below).
Outputs media/presentation.mp4, media/workflow.mp4 (1920x1080), plus
3840x2160 upscaled masters and thumbnails.
"""
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps_data import STEPS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA = os.path.join(ROOT, "media")
os.makedirs(MEDIA, exist_ok=True)
PIPER = os.environ.get("PIPER_BIN", "/tmp/ttsvenv/bin/piper")
MODEL = os.environ.get("PIPER_MODEL", "/tmp/piper/en_GB-alan-medium.onnx")
FPS = 30


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("FAILED:", " ".join(cmd), "\n", r.stderr[-2000:], flush=True)
        raise SystemExit(1)


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", path], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def narrate(text, out_wav):
    subprocess.run([PIPER, "--model", MODEL, "--length-scale", "0.88", "--output_file", out_wav],
                   input=text.encode(), check=True, capture_output=True)
    return duration(out_wav)


def scene_clip(image, seconds, out_mp4, variant):
    frames = max(2, int(seconds * FPS))
    # alternate gentle zoom-in / zoom-out / pan so every scene moves
    if variant % 3 == 0:
        z = "min(1+0.0009*on,1.16)"
        x, y = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    elif variant % 3 == 1:
        z = "max(1.16-0.0009*on,1.0)"
        x, y = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    else:
        z = "1.10"
        x = f"(iw-iw/zoom)*on/{frames}"
        y = "ih/2-(ih/zoom/2)"
    vf = (f"scale=2560:1440,zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s=1920x1080:fps={FPS},"
          f"fade=t=in:st=0:d=0.35,fade=t=out:st={seconds - 0.35:.2f}:d=0.35,format=yuv420p")
    run(["ffmpeg", "-y", "-loop", "1", "-i", image, "-vf", vf, "-t", f"{seconds:.2f}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", str(FPS), out_mp4])


def build(name, scenes):
    """scenes: list of (image_path, narration_text)."""
    tmp = os.path.join(MEDIA, f".build-{name}")
    os.makedirs(tmp, exist_ok=True)
    if True:
        def make_scene(i_image_text):
            i, (image, text) = i_image_text
            wav = os.path.join(tmp, f"a{i:02d}.wav")
            clip = os.path.join(tmp, f"v{i:02d}.mp4")
            padded = os.path.join(tmp, f"p{i:02d}.wav")
            if os.path.exists(clip) and os.path.exists(padded):
                secs = duration(clip)
            else:
                secs = narrate(text, wav) + 0.55
                scene_clip(image, secs, clip, i)
                run(["ffmpeg", "-y", "-i", wav, "-af", f"apad=whole_dur={secs:.2f}",
                     "-ar", "44100", "-ac", "1", padded])
            print(f"{name} scene {i + 1}/{len(scenes)} {secs:.1f}s", flush=True)
            return clip, padded
        with ThreadPoolExecutor(max_workers=4) as ex:
            pairs = list(ex.map(make_scene, enumerate(scenes)))
        clips = [c for c, _ in pairs]
        wavs = [w for _, w in pairs]
        vlist = os.path.join(tmp, "v.txt")
        alist = os.path.join(tmp, "a.txt")
        open(vlist, "w").write("".join(f"file '{c}'\n" for c in clips))
        open(alist, "w").write("".join(f"file '{w}'\n" for w in wavs))
        silent = os.path.join(tmp, "silent.mp4")
        voice = os.path.join(tmp, "voice.wav")
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", vlist, "-c", "copy", silent])
        inputs = []
        for w in wavs:
            inputs += ["-i", w]
        filt = "".join(f"[{i}:a]" for i in range(len(wavs))) + \
            f"concat=n={len(wavs)}:v=0:a=1[out]"
        run(["ffmpeg", "-y", *inputs, "-filter_complex", filt, "-map", "[out]",
             "-c:a", "pcm_s16le", voice])
        out = os.path.join(MEDIA, f"{name}.mp4")
        run(["ffmpeg", "-y", "-i", silent, "-i", voice, "-map", "0:v", "-map", "1:a",
             "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
             "-c:a", "aac", "-b:a", "160k", "-shortest", out])
        up = os.path.join(MEDIA, f"{name}-4k-upscaled.mp4")
        run(["ffmpeg", "-y", "-i", out, "-vf", "scale=3840:2160:flags=lanczos",
             "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-c:a", "copy", up])
        print(name, "duration", round(duration(out), 1), "s size",
              os.path.getsize(out) // 1024 // 1024, "MB; 4k upscaled",
              os.path.getsize(up) // 1024 // 1024, "MB")


def step_img(i, s):
    return os.path.join(ROOT, "assets", "steps", f"step-{i:02d}-{s['slug']}.png")


def node_img(i):
    return os.path.join(ROOT, "assets", "steps", f"step-{i:02d}-nodes.png")


if __name__ == "__main__":
    pres = [(os.path.join(ROOT, "assets", "images", "01-hero.png"),
             "EgoQA Lens AI: egocentric annotation, video labeling, QA review and "
             "physical AI evaluation, built by Ahmad Faraz Khan.")]
    for i, s in enumerate(STEPS, 1):
        pres.append((step_img(i, s), f"Step {i}. {s['say']}"))
    pres.append((os.path.join(ROOT, "assets", "images", "12-measured-metrics.png"),
                 "Measured results from an actual run: twenty-seven of twenty-seven tests passing, "
                 "mean score eighty-five point six four, and Cohen's kappa zero point six one nine."))
    pres.append((os.path.join(ROOT, "assets", "images", "16-closing.png"),
                 "EgoQA Lens AI. Annotation, labeling, QA and evaluation, measured, tested, "
                 "and export ready. Synthetic demo data, honestly labelled."))
    build("presentation", pres)

    work = [(os.path.join(ROOT, "assets", "system-circuit-diagram.png"),
             "The system circuit: connected blocks, labelled wires, QA feedback to labeling. "
             "Now the workflow, node by node.")]
    for i, s in enumerate(STEPS, 1):
        work.append((node_img(i),
                     f"Step {i}, {s['title']}. {s['purpose']}"))
    work.append((os.path.join(ROOT, "assets", "images", "11-dashboard.png"),
                 "The dashboard shows metric cards, the annotation timeline, rubric bars, "
                 "A B verdicts and QA, in English, Urdu, Arabic and Chinese."))
    work.append((os.path.join(ROOT, "assets", "images", "16-closing.png"),
                 "That is the full circuit, from raw clip to trusted dataset. "
                 "Run it yourself: python, dash m, egoqa, demo."))
    build("workflow", work)

    # thumbnails 1920x1080 from hero / circuit
    for src, dst in [("assets/images/01-hero.png", "media/presentation-thumbnail.png"),
                     ("assets/system-circuit-diagram.png", "media/workflow-thumbnail.png")]:
        run(["ffmpeg", "-y", "-i", os.path.join(ROOT, src), "-vf", "scale=1920:1080",
             os.path.join(ROOT, dst)])
    print("thumbnails done")
