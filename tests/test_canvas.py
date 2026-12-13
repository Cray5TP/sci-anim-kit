import numpy as np

from sci_anim_kit.canvas import CYAN, Glyph, dashed, finish, put_text

SDF = """benzene
  test

  6  6  0  0  0  0  0  0  0  0999 V2000
    1.0000    0.0000    0.0000 C   0  0
    0.5000    0.8660    0.0000 C   0  0
   -0.5000    0.8660    0.0000 C   0  0
   -1.0000    0.0000    0.0000 C   0  0
   -0.5000   -0.8660    0.0000 C   0  0
    0.5000   -0.8660    0.0000 N   0  0
  1  2  2  0
  2  3  1  0
  3  4  2  0
  4  5  1  0
  5  6  2  0
  6  1  1  0
M  END
"""


def test_ring_and_sdf_agree(tmp_path):
    ring = Glyph.ring({5: "N"})
    p = tmp_path / "m.sdf"
    p.write_text(SDF, encoding="utf-8")
    g = Glyph.from_sdf(p)
    assert len(g.bonds) == len(ring.bonds) == 6 and g.el == ring.el
    assert sum(o == 2 for *_, o in g.bonds) == 3


def test_glyph_draws_light_only_where_it_should():
    L = np.zeros((200, 200, 3), np.float32)
    Glyph.ring(width=100).draw(L, 100, 100, col=CYAN)
    assert L.max() > 0.5 and L[:20].max() == 0       # nothing near the top edge


def test_alpha_zero_draws_nothing():
    L = np.zeros((100, 100, 3), np.float32)
    Glyph.ring().draw(L, 50, 50, alpha=0)
    put_text(L, "x", 20, 50, 50, alpha=0)
    assert L.max() == 0


def test_text_and_dashed_and_finish():
    L = np.zeros((120, 240, 3), np.float32)
    put_text(L, "hello", 30, 120, 60)
    assert L[40:80].max() > 0.5
    n0 = (L[100] > 0).any(axis=1).sum()
    dashed(L, (10, 100), (230, 100), CYAN)
    assert (L[100] > 0).any(axis=1).sum() > n0
    img = finish(L)
    assert img.dtype == np.uint8 and img.shape == (120, 240, 3)


def test_text_off_canvas_is_ignored():
    L = np.zeros((50, 50, 3), np.float32)
    put_text(L, "far away", 20, 5000, 5000)
    assert L.max() == 0
