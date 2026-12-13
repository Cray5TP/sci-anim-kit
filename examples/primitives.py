"""Smallest use of the 2D primitives: a glowing molecule, a dashed line and a coloured sentence -> primitives.png"""
import numpy as np
from PIL import Image

from sci_anim_kit.canvas import CYAN, LILAC, WHITE, Glyph, dashed, finish, put_text
from sci_anim_kit.motion import ease

t = 1.0                                                    # any time in seconds: frames are pure functions of t
L = np.zeros((360, 640, 3), np.float32)                    # additive light buffer
Glyph.ring({0: "N"}, 200).draw(L, 440, 180, ang=0.3 * t, col=CYAN, alpha=ease(t / 0.5))
dashed(L, (40, 300), (600, 300), LILAC)
put_text(L, "", 34, 220, 120, parts=[("Glow ", WHITE), ("primitives", LILAC)])
Image.fromarray(finish(L, t, sigma=4)).save("primitives.png")
