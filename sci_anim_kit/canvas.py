"""2D light-buffer primitives: glowing text, molecule line art, dashed lines, glow/vignette/grain finish.

Everything draws additively into a float32 (H, W, 3) buffer `L` (0..1) on black, like Screen blending
in a compositor; `finish()` then adds the blur glow, background, vignette and film grain.
"""
import math
import os
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

WHITE = np.array([0.93, 0.93, 0.97], np.float32)
GREY = np.array([0.45, 0.46, 0.55], np.float32)
BG = np.array([0, 0, 10], np.float32) / 255
PINK = np.array([0xF0, 0x30, 0x90], np.float32) / 255
LILAC = np.array([0xB0, 0x70, 0xF0], np.float32) / 255
CYAN = np.array([0x50, 0xF0, 0xD0], np.float32) / 255

# Optional CJK-capable fonts for the i18n demo (first existing file wins). Set SCI_ANIM_FONT to override everything.
_CJK = ["C:/Windows/Fonts/malgun.ttf", "C:/Windows/Fonts/NotoSansKR-VF.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/System/Library/Fonts/AppleSDGothicNeo.ttc"]


@lru_cache(maxsize=64)
def font(size, cjk=False):
    path = os.environ.get("SCI_ANIM_FONT") or next((p for p in (_CJK if cjk else []) if os.path.exists(p)), None)
    if path:
        return ImageFont.truetype(path, size)
    return ImageFont.load_default(size)   # Pillow >= 10.1: scalable built-in font (Latin only)


def text_sprite(parts, size, cjk=False):
    """parts = [(string, rgb)] -> (rgb float image, alpha float image), one colour per word."""
    f = font(size, cjk)
    total = int(sum(f.getlength(p) for p, _ in parts)) + 20
    hgt = int(size * 1.6)
    rgb = np.zeros((hgt, total, 3), np.float32)
    al = np.zeros((hgt, total), np.float32)
    x = 10
    for p, col in parts:
        im = Image.new("L", (total, hgt), 0)
        ImageDraw.Draw(im).text((x, hgt // 2), p, fill=255, font=f, anchor="lm")
        a = np.asarray(im, np.float32) / 255
        rgb += a[..., None] * col
        al = np.maximum(al, a)
        x += f.getlength(p)
    return rgb, al


_sprites = {}


def put_text(L, s, size, cx, cy, alpha=1.0, parts=None, rise=0.0, anchor="c", cjk=False):
    """Light text at (cx, cy). parts=[(word, rgb)] colours words individually; rise = vertical offset in px."""
    if alpha <= 0.01:
        return
    parts = parts or [(s, WHITE)]
    key = (str(parts), size, cjk)
    if key not in _sprites:
        _sprites[key] = text_sprite(parts, size, cjk)
    rgb, al = _sprites[key]
    H, W = L.shape[:2]
    h, w = al.shape
    x0 = int(cx - w / 2) if anchor == "c" else int(cx)
    y0 = int(cy - h / 2 + rise)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya:
        return
    sub = (slice(ya, yb), slice(xa, xb))
    src = (slice(ya - y0, yb - y0), slice(xa - x0, xb - x0))
    L[sub] = np.maximum(L[sub], rgb[src] * alpha)


def dashed(L, p0, p1, col, alpha=1.0, dash=16, gap=12, th=2):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    n = np.linalg.norm(p1 - p0)
    if n < 1e-6:
        return
    u = (p1 - p0) / n
    s = 0.0
    while s < n:
        a, b = p0 + u * s, p0 + u * min(n, s + dash)
        cv2.line(L, tuple(a.astype(int)), tuple(b.astype(int)), (col * alpha).tolist(), th, cv2.LINE_AA)
        s += dash + gap


class Glyph:
    """Molecule as skeletal line art: heavy atoms + bonds, double bonds get an inner line, N/O get a letter.

    Build from atom/bond lists, a built-in ring, or an MDL .sdf (V2000) file: `Glyph.from_sdf(path)`.
    """

    def __init__(self, atoms, bonds, width=250):
        """atoms = [(element, x, y)], bonds = [(i, j, order)]; hydrogens are dropped; y is flipped to screen coordinates."""
        heavy = [i for i, a in enumerate(atoms) if a[0] != "H"]
        xy = np.array([[atoms[i][1], -atoms[i][2]] for i in heavy], np.float32)
        c = (xy.max(0) + xy.min(0)) / 2
        s = width / max(1e-6, xy[:, 0].max() - xy[:, 0].min())
        self.xy = (xy - c) * s
        self.el = [atoms[i][0] for i in heavy]
        idx = {i: k for k, i in enumerate(heavy)}
        self.bonds = [(idx[a], idx[b], o) for a, b, o in bonds if a in idx and b in idx]

    @classmethod
    def from_sdf(cls, path, width=250):
        rows = open(path, encoding="utf-8").read().splitlines()
        na, nb = int(rows[3][:3]), int(rows[3][3:6])
        atoms = [(r.split()[3], float(r.split()[0]), float(r.split()[1])) for r in rows[4:4 + na]]
        bonds = [(int(r[:3]) - 1, int(r[3:6]) - 1, int(r[6:9])) for r in rows[4 + na:4 + na + nb]]
        return cls(atoms, bonds, width)

    @classmethod
    def ring(cls, hetero=(), width=250):
        """Six-membered ring with alternating double bonds (benzene); hetero = {vertex: element} swaps atoms (pyridine: {0: 'N'})."""
        hetero = dict(hetero)
        atoms = [(hetero.get(k, "C"), math.cos(k * math.pi / 3), math.sin(k * math.pi / 3)) for k in range(6)]
        return cls(atoms, [(k, (k + 1) % 6, 2 if k % 2 == 0 else 1) for k in range(6)], width)

    def draw(self, L, cx, cy, ang=0.0, scale=1.0, col=WHITE, alpha=1.0, thick=3):
        if alpha <= 0.01:
            return
        H, W = L.shape[:2]
        R = np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]], np.float32)
        P = (self.xy @ R.T) * scale + [cx, cy]
        lay = np.zeros((H, W), np.float32)
        hetero = [k for k, e in enumerate(self.el) if e in ("N", "O")]
        for a, b, o in self.bonds:
            u = P[b] - P[a]
            u = u / (np.linalg.norm(u) + 1e-6)
            q0 = P[a] + u * (13 * scale if a in hetero else 0)    # leave room for the element letter
            q1 = P[b] - u * (13 * scale if b in hetero else 0)
            cv2.line(lay, tuple((q0 * 4).astype(int)), tuple((q1 * 4).astype(int)), 1.0, thick, cv2.LINE_AA, shift=2)
            if o == 2:   # double bond: shorter parallel line on the ring side
                nrm = np.array([-u[1], u[0]])
                if np.dot(nrm, P.mean(0) - (P[a] + P[b]) / 2) < 0:
                    nrm = -nrm
                o0, o1 = q0 + nrm * 8 * scale + u * 5 * scale, q1 + nrm * 8 * scale - u * 5 * scale
                cv2.line(lay, tuple((o0 * 4).astype(int)), tuple((o1 * 4).astype(int)), 1.0, max(1, thick - 1), cv2.LINE_AA, shift=2)
        L += lay[..., None] * col * alpha
        for k in hetero:
            put_text(L, self.el[k], int(26 * scale), P[k, 0], P[k, 1], alpha * 0.95)


def vignette(img, amount=0.25):
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / np.sqrt(2)
    return img * (1 - amount * np.clip(r, 0, 1) ** 2)[..., None]


def grain(img, t, amount=0.012, fps=30, seed=0):
    """Film grain that changes every 2nd frame."""
    k = abs(int(t * fps)) // 2
    n = np.random.default_rng(seed + k).standard_normal(img.shape[:2]).astype(np.float32)[..., None]
    return np.clip(img + n * amount, 0, 1)


def bloom(img, sigma=6.0, k1=0.8, k2=0.45):
    """Soft glow: add two Gaussian blurs of the image on top of itself (Screen-like on dark backgrounds)."""
    return img + cv2.GaussianBlur(img, (0, 0), sigma) * k1 + cv2.GaussianBlur(img, (0, 0), sigma * 4.3) * k2


def finish(L, t=0.0, fps=30, bg=BG, sigma=6.0, grain_amount=0.012):
    """Light buffer -> uint8 RGB frame: glow + background + vignette + grain."""
    img = bg + bloom(L, sigma)
    img = grain(vignette(np.clip(img, 0, 1), 0.2), t, grain_amount, fps)
    return (img * 255).astype(np.uint8)
