import numpy as np
import pytest

from sci_anim_kit import ecg as E


@pytest.mark.parametrize("bpm", [45, 60, 72, 100, 140, 175])
def test_detected_rate_within_1_bpm(bpm):
    t, x, rt = E.synth_ecg(bpm, 30, 250, noise=0.05, wander=0.2, seed=3)
    r = E.detect_r_peaks(x, 250)
    assert abs(E.heart_rate(r, 250) - bpm) <= 1.0
    assert len(r) == len(rt)


def test_r_peaks_land_on_true_times():
    t, x, rt = E.synth_ecg(80, 20, 500, noise=0.03, seed=1)
    r = E.detect_r_peaks(x, 500)
    assert np.max(np.abs(t[r] - rt)) < 0.02


def test_same_seed_same_signal_and_noise_changes_it():
    a = E.synth_ecg(70, 5, noise=0.1, seed=4)[1]
    assert np.array_equal(a, E.synth_ecg(70, 5, noise=0.1, seed=4)[1])
    assert not np.array_equal(a, E.synth_ecg(70, 5, noise=0.1, seed=5)[1])


def test_12_leads_and_avr_is_inverted():
    t, leads, rt = E.synth_12lead(72, 6, 250)
    assert leads.shape == (12, len(t))
    assert leads[E.LEADS.index("II")].max() > 0.8
    assert leads[E.LEADS.index("aVR")].min() < -0.5


def test_median_beat_peaks_at_zero():
    t, x, rt = E.synth_ecg(72, 12, 500)
    r = E.detect_r_peaks(x, 500)
    tb, beat = E.median_beat(x, 500, r)
    assert abs(tb[np.argmax(beat)]) < 0.01
