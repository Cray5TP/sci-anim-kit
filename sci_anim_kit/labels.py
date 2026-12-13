"""Caption chips (rounded translucent boxes with white text) faded in and out over rendered frames."""
import numpy as np
from PIL import Image, ImageDraw

from .canvas import font
from .motion import ease

DARK = (20, 20, 24)


def chip(im, xy, text, size, bg, alpha):
    """im = RGBA PIL image; returns it with one chip composited at xy (alpha 0..1)."""
    if alpha <= 0:
        return im
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    f, pad = font(size), size * 0.4
    l, t, r, b = d.textbbox(xy, text, font=f)
    d.rounded_rectangle((l - pad, t - pad * 0.7, r + pad, b + pad * 0.7), radius=pad * 0.8, fill=bg + (int(215 * alpha),))
    d.text(xy, text, font=f, fill=(255, 255, 255, int(255 * alpha)))
    return Image.alpha_composite(im, lay)


def captions(frame, t, caps, end):
    """caps = [(start s, end s, text, (x, y) as fractions, size as fraction of height, bg rgb)] -> frame (uint8 RGB) with chips."""
    H, W = frame.shape[:2]
    im = Image.fromarray(frame).convert("RGBA")
    for a, b, text, (x, y), s, bg in caps:
        al = ease((t - a) / 0.4) * (1 - ease((t - b + 0.3) / 0.3)) if b < end else ease((t - a) / 0.4)
        im = chip(im, (W * x, H * y), text, int(H * s), bg, al)
    return np.asarray(im.convert("RGB"))
