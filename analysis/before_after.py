"""Builds assets/before-after.png: the same two decay curves (half-lives 3 h and 5 h) as a default matplotlib plot vs. sci_anim_kit.scenes.decay_frame.
Run: python analysis/before_after.py   (matplotlib is used only here, for the Before panel)"""
import io
import os
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from sci_anim_kit.scenes import decay_frame

KO = "--ko" in sys.argv   # python analysis/before_after.py --ko -> writes before-after.ko.png only
T = lambda en, ko: ko if KO else en
KO_FONT = "C:/Windows/Fonts/NotoSansKR-VF.ttf"   # any Korean TTF; pass its path in env KO_FONT to override


def _ko(size, path=None, bold=False):
    f = ImageFont.truetype(path or os.environ.get("KO_FONT", KO_FONT), size)
    try:  # 가변 글꼴은 기본이 Thin이라 굵기를 지정한다
        f.set_variation_by_name("Bold" if bold else "Medium" if size >= 24 else "Regular")
    except (OSError, AttributeError):
        pass  # 가변 글꼴이 아님
    return f


def compose(before, after, cap_b, cap_a, out, W=1600, pad=30):
    """Two labelled panels (Before / After) with a wrapped caption under each, dark background."""
    pw = (W - 3 * pad) // 2
    f = (lambda s: _ko(s)) if KO else (lambda s: ImageFont.load_default(s))
    def wrap(t, font):
        lines, cur = [], ""
        for w in t.split():
            if font.getlength((cur + " " + w).strip()) > pw: lines.append(cur); cur = w
            else: cur = (cur + " " + w).strip()
        return "\n".join(lines + [cur])
    ims = []
    for im in (before, after):
        im = im.convert("RGB"); ims.append(im.resize((pw, round(im.height * pw / im.width)), Image.Resampling.LANCZOS))
    ph = max(i.height for i in ims)
    caps = [wrap(c, f(22)) for c in (cap_b, cap_a)]
    ch = max(c.count("\n") + 1 for c in caps) * 30
    can = Image.new("RGB", (W, pad + 56 + ph + 18 + ch + pad), (28, 30, 34)); d = ImageDraw.Draw(can)
    for i, (im, label, cap) in enumerate(zip(ims, ("이전", "이후") if KO else ("Before", "After"), caps)):
        x = pad + i * (pw + pad)
        d.text((x, pad), label, font=f(34), fill=(240, 240, 240))
        can.paste(im, (x, pad + 56))
        d.multiline_text((x, pad + 56 + ph + 18), cap, font=f(22), fill=(175, 180, 190), spacing=6)
    can.save(out.with_suffix(".ko.png") if KO else out)


h = np.linspace(0, 12, 200)
fig, ax = plt.subplots(figsize=(9.6, 5.4), dpi=100)                   # matplotlib defaults, nothing styled
ax.plot(h, 0.5 ** (h / 3.0), label="half-life 3 h")
ax.plot(h, 0.5 ** (h / 5.0), label="half-life 5 h")
ax.set_xlabel("hours"); ax.set_ylabel("amount left"); ax.legend()
buf = io.BytesIO(); fig.savefig(buf, format="png"); plt.close(fig)
compose(Image.open(buf), Image.fromarray(decay_frame(5.0)),
        T("Default matplotlib line plot of the two exponential decays: correct, but a still chart with no emphasis.",
          "지수 감쇠 곡선 두 개를 matplotlib 기본값으로 그린 선 그래프: 맞긴 하지만 강조 없이 멈춰 있는 차트예요."),
        T("The same curves from sci_anim_kit.scenes.decay_frame(5.0): glowing curves with the band between them, a marked 50 % line, a headline and a molecule glyph.",
          "같은 곡선을 sci_anim_kit.scenes.decay_frame(5.0)으로 그림: 빛나는 곡선과 그 사이 띠, 표시된 50 % 선, 제목, 분자 기호가 들어가요."),
        ROOT / "assets" / "before-after.png")
