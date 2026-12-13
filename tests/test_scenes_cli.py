import os
import shutil

import numpy as np
import pytest
from PIL import Image

from sci_anim_kit import cli
from sci_anim_kit.scenes import DECAY_DURATION, decay_frame


def test_frame_shape_and_progress():
    a, b = decay_frame(0.0, 320, 180), decay_frame(6.0, 320, 180)
    assert a.shape == (180, 320, 3) and a.dtype == np.uint8
    assert b.astype(int).sum() > a.astype(int).sum() * 1.5      # more drawn later in the scene


def test_frame_is_deterministic_and_korean_labels_render():
    assert np.array_equal(decay_frame(3.3, 320, 180), decay_frame(3.3, 320, 180))
    assert decay_frame(6.0, 320, 180, "ko").shape == (180, 320, 3)


def test_cli_demo2d_png_and_gif(tmp_path):
    png, gif = tmp_path / "a.png", tmp_path / "a.gif"
    cli.main(["demo2d", "--out", str(png), "--size", "320x180", "--t", "6"])
    cli.main(["demo2d", "--out", str(gif), "--size", "160x90", "--fps", "3"])
    assert Image.open(png).size == (320, 180)
    assert Image.open(gif).n_frames > 10 and gif.stat().st_size > 1000


def test_cli_demo2d_mp4(tmp_path):
    mp4 = tmp_path / "a.mp4"
    cli.main(["demo2d", "--out", str(mp4), "--size", "160x90", "--fps", "4"])
    assert mp4.stat().st_size > 1000
    assert DECAY_DURATION == 8.0


def test_cli_ecg_csv(tmp_path, capsys):
    out = tmp_path / "e.csv"
    cli.main(["ecg", "--out", str(out), "--bpm", "90", "--duration", "20"])
    detected = float(capsys.readouterr().out.split("detected ")[1].split(" bpm")[0])
    assert abs(detected - 90) <= 1
    assert len(out.read_text().splitlines()) == 1 + 20 * 250


def test_ecg3d_without_blender_gives_clear_error(monkeypatch):
    monkeypatch.delenv("BLENDER", raising=False)
    monkeypatch.setenv("PATH", "")
    with pytest.raises(SystemExit) as e:
        cli.main(["ecg3d"])
    assert "Blender not found" in str(e.value)


@pytest.mark.skipif(not (os.environ.get("BLENDER") or shutil.which("blender")), reason="Blender not available (set BLENDER)")
def test_cli_ecg3d_renders_a_file(tmp_path):
    out = tmp_path / "e.gif"
    cli.main(["ecg3d", "--out", str(out), "--res", "160x90", "--samples", "4"])
    assert out.stat().st_size > 2000
