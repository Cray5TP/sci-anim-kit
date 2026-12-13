"""Write an iterable of RGB uint8 frames as .gif, .mp4 or a single .png (by file extension)."""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image


def write(frames, path, fps=24):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    ext = path.suffix.lower()
    frames = list(frames)
    if ext == ".png":
        Image.fromarray(frames[0]).save(path)
    elif ext == ".gif":
        ims = [Image.fromarray(f).quantize(128, dither=Image.Dither.FLOYDSTEINBERG) for f in frames]
        ims[0].save(path, save_all=True, append_images=ims[1:], duration=round(1000 / fps), loop=0, optimize=True)
    elif ext == ".mp4":
        h, w = frames[0].shape[:2]
        vw = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
        for f in frames:
            vw.write(np.ascontiguousarray(f[..., ::-1]))
        vw.release()
    else:
        raise ValueError(f"unsupported output extension {ext!r} (use .gif, .mp4 or .png)")
    return path
