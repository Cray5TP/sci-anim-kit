"""assets/demo.gif: 3D ECG (left, real Blender render) next to the 2D scene (right), 8 s, via the library itself.

python assets/src/demo_gif.py --blender PATH
"""
import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
from sci_anim_kit.scenes import decay_frame  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--blender", required=True)
a = p.parse_args()
FPS, W, H = 10, 480, 270
with tempfile.TemporaryDirectory() as tmp:
    mp4 = Path(tmp) / "e.mp4"
    subprocess.run([sys.executable, "-m", "sci_anim_kit.cli", "ecg3d", "--blender", a.blender, "--out", str(mp4)], check=True, cwd=ROOT, capture_output=True)
    cap, ecg = cv2.VideoCapture(str(mp4)), []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        ecg.append(cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA))
    for i in range(8 * FPS):
        t = i / FPS
        left = ecg[int((t % 4.0) / 4.0 * len(ecg)) % len(ecg)]            # 4 s clip played twice
        right = decay_frame(t, W, H, grain=0)[..., ::-1]
        cv2.imwrite(f"{tmp}/f{i:04d}.png", np.hstack([left, right]))
    ff = shutil.which("ffmpeg") or r"C:\ffmpeg\ffmpeg.exe"
    out = ROOT / "assets" / "demo.gif"
    subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/f%04d.png", "-vf",
                    "split[a][b];[a]palettegen=max_colors=64:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle",
                    "-loop", "0", str(out)], check=True)
    print("wrote", out, out.stat().st_size // 1024, "KB")
