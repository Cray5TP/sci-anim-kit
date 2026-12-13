"""Render time per frame: 2D scene (numpy/OpenCV, CPU) and 3D ECG (Blender Cycles, CPU).

python analysis/bench_render.py --blender PATH   ->  analysis/render_times.json
"""
import argparse
import json
import platform
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from sci_anim_kit.scenes import decay_frame  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--blender", required=True)
a = p.parse_args()
res = dict(machine=dict(platform=platform.platform(), cpu=platform.processor(), python=platform.python_version(), numpy=np.__version__),
           blender=subprocess.run([a.blender, "--version"], capture_output=True, text=True).stdout.splitlines()[0])
import cv2  # noqa: E402
res["machine"]["opencv"] = cv2.__version__

res["sci2d_ms_per_frame"] = {}
for size in ((480, 270), (960, 540), (1920, 1080)):
    for _ in range(3):
        decay_frame(6.0, *size)       # warm-up
    ts = []
    for k in range(20):
        t0 = time.perf_counter()
        decay_frame(0.4 * k, *size)
        ts.append((time.perf_counter() - t0) * 1000)
    res["sci2d_ms_per_frame"][f"{size[0]}x{size[1]}"] = dict(median=float(np.median(ts)), min=float(min(ts)), max=float(max(ts)), n=len(ts))

res["ecg3d"] = {}
for rs, samples in (("640x360", 16), ("960x540", 16), ("1280x720", 16)):
    with tempfile.TemporaryDirectory() as tmp:
        tj = Path(tmp) / "t.json"
        t0 = time.perf_counter()
        subprocess.run([sys.executable, "-m", "sci_anim_kit.cli", "ecg3d", "--blender", a.blender, "--res", rs, "--samples", str(samples),
                        "--out", str(Path(tmp) / "o.mp4"), "--times", str(tj)], check=True, cwd=HERE.parent, capture_output=True)
        wall = time.perf_counter() - t0
        times = json.loads(tj.read_text())
    res["ecg3d"][rs] = dict(samples=samples, frames=len(times), render_s_median=float(np.median(times)), render_s_min=float(min(times)),
                            render_s_max=float(max(times)), total_wall_s=wall)
    print(rs, res["ecg3d"][rs], flush=True)
(HERE / "render_times.json").write_text(json.dumps(res, indent=1))
