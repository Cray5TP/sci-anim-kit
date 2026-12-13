"""sci-anim command line: demo2d | ecg | ecg3d."""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

from . import ecg as E
from .canvas import bloom
from .labels import DARK, captions
from .output import write
from .scenes import DECAY_DURATION, decay_frame

SCRIPT = Path(__file__).with_name("blender_ecg3d.py")
FPS3D, DUR3D = 24, 4.0


def _size(s):
    w, h = s.lower().split("x")
    return int(w), int(h)


def cmd_demo2d(a):
    w, h = _size(a.size)
    ts = [a.t] if a.out.lower().endswith(".png") else [i / a.fps for i in range(int(DECAY_DURATION * a.fps))]
    write((decay_frame(t, w, h, a.lang) for t in ts), a.out, a.fps)
    print("wrote", a.out)


def cmd_ecg(a):
    t, x, rt = E.synth_ecg(a.bpm, a.duration, a.fs, noise=a.noise, wander=a.wander, seed=a.seed)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write("t_s,lead_II_mV\n" + "\n".join(f"{ti:.4f},{xi:.5f}" for ti, xi in zip(t, x)) + "\n")
    print(f"wrote {a.out}; requested {a.bpm} bpm, detected {E.heart_rate(E.detect_r_peaks(x, a.fs), a.fs):.2f} bpm (synthetic, not medical)")


def find_blender(given=None):
    exe = given or os.environ.get("BLENDER") or shutil.which("blender")
    if not exe or not Path(exe).exists() and not shutil.which(exe):
        sys.exit("Blender not found: pass --blender PATH or set BLENDER (Blender 4.x/5.x, tested on 5.3).")
    return exe


def cmd_ecg3d(a):
    blender = find_blender(a.blender)
    fs = 500
    t, leads, rt = E.synth_12lead(a.bpm, 12.0, fs, noise=a.noise)
    r = E.detect_r_peaks(leads[E.LEADS.index("II")], fs)
    names = np.array([n.upper() for n in E.LEADS])
    beats = np.array([E.median_beat(x, fs, r)[1] for x in leads])
    tb = E.median_beat(leads[0], fs, r)[0]
    n = int(DUR3D * FPS3D)
    with tempfile.TemporaryDirectory() as tmp:
        npz = Path(tmp) / "beats.npz"
        np.savez(npz, t=tb, beats=beats, names=names)
        cmd = [blender, "-b", "--factory-startup", "--python", str(SCRIPT), "--", f"data={npz.as_posix()}",
               f"out={(Path(tmp) / 'f_####').as_posix()}", f"res={a.res}", f"frames={n}", f"fps={FPS3D}", f"samples={a.samples}"]
        run = subprocess.run(cmd, capture_output=True, text=True)
        line = next((l for l in run.stdout.splitlines() if l.startswith("ECG3D_TIMES")), None)
        if run.returncode or not line:
            sys.exit("Blender render failed:\n" + run.stdout[-1500:] + run.stderr[-1500:])
        times = json.loads(line.split(" ", 1)[1])
        caps = [(0.2, 1.4, f"Synthetic 12-lead ECG - {a.bpm:g} bpm", (0.04, 0.07), 0.05, DARK),
                (2.0, 3.9, "Leads fan out in depth: limb = cyan, chest = pink", (0.04, 0.07), 0.05, DARK),
                (0.0, DUR3D, "synthetic signal - not for medical use", (0.04, 0.92), 0.035, DARK)]
        frames = []
        for i in range(n):
            im = cv2.imread(str(Path(tmp) / f"f_{i:04d}.png"))[..., ::-1].astype(np.float32) / 255
            hi = np.clip(im - 0.25, 0, 1)      # glow only from the bright parts, so the background stays dark
            frames.append(captions((np.clip(im + bloom(hi, 3.0, 0.8, 0.45) - hi, 0, 1) * 255).astype(np.uint8), i / FPS3D, caps, DUR3D))
    write(frames, a.out, FPS3D)
    print(f"wrote {a.out}; {n} frames, median {np.median(times) * 1000:.0f} ms/frame render at {a.res}, {a.samples} samples")
    if a.times:
        Path(a.times).write_text(json.dumps(times), encoding="utf-8")


def main(argv=None):
    p = argparse.ArgumentParser(prog="sci-anim", description=__doc__)
    s = p.add_subparsers(dest="cmd", required=True)
    d = s.add_parser("demo2d", help="render the 2D demo scene (.gif/.mp4, or .png for one frame)")
    d.add_argument("--out", default="demo2d.gif")
    d.add_argument("--size", default="960x540")
    d.add_argument("--fps", type=int, default=24)
    d.add_argument("--lang", default="en", choices=["en", "ko"])
    d.add_argument("--t", type=float, default=7.0, help="time for .png stills")
    d.set_defaults(fn=cmd_demo2d)
    e = s.add_parser("ecg", help="write a synthetic lead-II ECG as CSV and check the R-peak detector")
    e.add_argument("--out", default="ecg.csv")
    e.add_argument("--bpm", type=float, default=72)
    e.add_argument("--duration", type=float, default=10)
    e.add_argument("--fs", type=int, default=250)
    e.add_argument("--noise", type=float, default=0.05)
    e.add_argument("--wander", type=float, default=0.0)
    e.add_argument("--seed", type=int, default=0)
    e.set_defaults(fn=cmd_ecg)
    g = s.add_parser("ecg3d", help="render the 12-lead 3D ECG with Blender (CPU Cycles)")
    g.add_argument("--out", default="ecg3d.gif")
    g.add_argument("--bpm", type=float, default=72)
    g.add_argument("--noise", type=float, default=0.0)
    g.add_argument("--blender", help="path to blender executable (or set BLENDER)")
    g.add_argument("--res", default="640x360")
    g.add_argument("--samples", type=int, default=16)
    g.add_argument("--times", help="also write per-frame render seconds to this JSON file")
    g.set_defaults(fn=cmd_ecg3d)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
