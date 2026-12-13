"""Demo scene: two half-lives drawn as glowing curves with a band between them, a molecule line-art glyph, and text.

`decay_frame(t)` is a pure function of time, so any frame can be rendered alone (stills, parallel renders, tests).
Illustrative math only (exponential decay), not a pharmacokinetic model.
"""
import cv2
import numpy as np

from .canvas import CYAN, GREY, LILAC, PINK, WHITE, Glyph, dashed, finish, put_text
from .motion import ease, out_back, out_cubic, win

DECAY_DURATION = 8.0
LABELS = {
    "en": dict(h1="Two half-lives, one band", h2=[("50 %", LILAC), (" is left after 3 to 5 hours", WHITE)],
               axis="hours", y="amount left", half="half", ring="molecule line art",
               end=[("Half is gone, ", WHITE), ("half", LILAC), (" is still there", WHITE)],
               foot="illustrative exponential decay - not for medical use"),
    "ko": dict(h1="반감기 두 개, 띠 하나", h2=[("절반", LILAC), ("이 남는 시간은 3~5시간", WHITE)],
               axis="시간", y="남은 양", half="절반", ring="분자 선화",
               end=[("절반은 사라지고 ", WHITE), ("절반", LILAC), ("은 남아 있다", WHITE)],
               foot="예시용 지수 감쇠 - 의료용 아님"),
}
_RING = Glyph.ring({0: "N"}, 230)


def decay_frame(t, W=960, H=540, lang="en", grain=0.012):
    """One RGB uint8 frame (H, W, 3) of the demo at time t seconds."""
    S = LABELS[lang]
    cjk = lang != "en"
    u = H / 540.0
    L = np.zeros((H, W, 3), np.float32)
    # headline: one sentence at a time
    put_text(L, S["h1"], int(40 * u), W * 0.34, H * 0.12, win(t, 0.2, 8.0, 0.4, 0), rise=14 * u * (1 - out_cubic((t - 0.2) / 0.5)), cjk=cjk)
    put_text(L, "", int(26 * u), W * 0.34, H * 0.20, win(t, 1.0, 8.0, 0.4, 0), parts=S["h2"], cjk=cjk)
    # graph: x = hours 0..12, y = fraction left 1..0
    x0, x1, y0, y1 = W * 0.08, W * 0.62, H * 0.80, H * 0.32
    gx = lambda h: x0 + h / 12 * (x1 - x0)
    gy = lambda f: y0 - f * (y0 - y1)
    a = win(t, 0.3, 8.0, 0.4, 0)
    pa = out_cubic((t - 0.3) / 0.5)
    th = max(1, int(2 * u))
    cv2.line(L, (int(x0), int(y0)), (int(x0 + (x1 - x0 + 20 * u) * pa), int(y0)), (GREY * a).tolist(), th, cv2.LINE_AA)
    cv2.line(L, (int(x0), int(y0)), (int(x0), int(y0 - (y0 - y1 + 30 * u) * pa)), (GREY * a).tolist(), th, cv2.LINE_AA)
    for hr in (0, 3, 6, 9, 12):
        put_text(L, str(hr), int(18 * u), gx(hr), y0 + 22 * u, a * 0.8 * pa)
    put_text(L, S["axis"], int(18 * u), x1 + 6 * u, y0 + 22 * u, a * 0.6 * pa, anchor="l", cjk=cjk)
    put_text(L, S["y"], int(18 * u), x0 + 8 * u, y1 - 34 * u, a * 0.7 * pa, anchor="l", cjk=cjk)
    prog = ease((t - 0.8) / 2.2)
    hrs = np.linspace(0, 12 * prog, 160)
    if prog > 0.01:
        curves = [np.c_[gx(hrs), gy(0.5 ** (hrs / hl))].astype(np.int32) for hl in (3.0, 5.0)]
        band = np.zeros((H, W), np.float32)
        cv2.fillPoly(band, [np.vstack([curves[0], curves[1][::-1]])], 0.22, cv2.LINE_AA)
        L += band[..., None] * LILAC * a
        for pts in curves:
            cv2.polylines(L, [pts], False, (WHITE * a).tolist(), max(1, int(3 * u)), cv2.LINE_AA)
            cv2.circle(L, tuple(pts[-1]), max(2, int(8 * u)), (WHITE * a).tolist(), -1, cv2.LINE_AA)
    # dashed 50 % line and the two crossing points
    b = a * ease((t - 3.0) / 0.4)
    if b > 0:
        dashed(L, (x0, gy(0.5)), (x1, gy(0.5)), LILAC, b, dash=14 * u, gap=10 * u, th=th)
        put_text(L, S["half"], int(22 * u), x1 - 10 * u, gy(0.5) - 22 * u, b, parts=[(S["half"], LILAC)], cjk=cjk)
        for hr in (3, 5):
            dashed(L, (gx(hr), y0), (gx(hr), gy(0.5)), GREY, b, 7 * u, 7 * u, th)
            cv2.circle(L, (int(gx(hr)), int(gy(0.5))), max(2, int(8 * u)), (LILAC * b).tolist(), -1, cv2.LINE_AA)
            put_text(L, f"{hr} h", int(20 * u), gx(hr) + (-26 if hr == 3 else 26) * u, y0 - 26 * u, b * 0.9)
    # molecule glyph pops in on the right and turns slowly
    g = out_back((t - 3.6) / 0.8, 1.2)
    if g > 0:
        _RING.draw(L, W * 0.82, H * 0.44, ang=0.25 * (t - 3.6), scale=g * u, col=CYAN, alpha=min(1.0, g), thick=max(1, int(3 * u)))
        put_text(L, S["ring"], int(20 * u), W * 0.82, H * 0.68, ease((t - 4.4) / 0.4) * 0.85, cjk=cjk)
    put_text(L, "", int(30 * u), W * 0.5, H * 0.90, ease((t - 5.6) / 0.5), parts=S["end"], rise=10 * u * (1 - out_cubic((t - 5.6) / 0.5)), cjk=cjk)
    put_text(L, S["foot"], int(14 * u), W * 0.5, H * 0.97, 0.5, cjk=cjk)
    return finish(L, t, sigma=6 * u, grain_amount=grain)
