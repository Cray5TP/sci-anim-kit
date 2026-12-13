"""Synthetic ECG (sum-of-Gaussians PQRST model) and a small R-peak detector.

The signal is generated in code with a known heart rate, so there is no patient data and nothing here is
medical: the waveform is stylised, the per-lead amplitudes are made up to look plausible, and the detector
is a teaching-grade derivative threshold. NOT FOR MEDICAL USE.
"""
import numpy as np

LEADS = ["I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6"]
# wave: (offset from R in s, width s, amplitude mV) for P, Q, R, S, T
_WAVES = [(-0.18, 0.022, 0.12), (-0.040, 0.008, -0.12), (0.0, 0.010, 1.0), (0.040, 0.010, -0.25), (0.26, 0.045, 0.30)]
# per-lead gain of each wave (P, Q, R, S, T) - invented, only to give leads different shapes
_GAIN = {
    "I": (0.8, 0.6, 0.7, 0.4, 0.8), "II": (1.0, 0.6, 1.0, 0.5, 1.0), "III": (0.5, 0.4, 0.4, 0.5, 0.5),
    "aVR": (-0.9, -0.5, -0.8, -0.3, -0.9), "aVL": (0.3, 0.4, 0.4, 0.3, 0.3), "aVF": (0.8, 0.5, 0.7, 0.5, 0.8),
    "V1": (0.3, 0.0, 0.25, 2.8, -0.3), "V2": (0.4, 0.0, 0.5, 2.2, 0.9), "V3": (0.5, 0.2, 0.8, 1.4, 1.1),
    "V4": (0.6, 0.4, 1.3, 0.8, 1.1), "V5": (0.7, 0.6, 1.4, 0.4, 0.9), "V6": (0.7, 0.6, 1.2, 0.3, 0.7),
}


def r_times(bpm, duration, hrv=0.0, seed=0, start=0.4):
    """True R-peak times (s). hrv = RR jitter as a fraction of the mean RR (0 = perfectly regular)."""
    rr = 60.0 / bpm
    rng = np.random.default_rng(seed)
    out, t = [], start
    while t < duration - 0.35:
        out.append(t)
        t += rr * (1 + hrv * rng.standard_normal())
    return np.array(out)


def synth_ecg(bpm=72.0, duration=10.0, fs=250, lead="II", noise=0.0, wander=0.0, hrv=0.0, seed=0):
    """-> (t, x, r_true) : time axis, signal in mV, true R times. noise = white-noise sd in mV; wander = baseline sway amplitude mV."""
    t = np.arange(int(duration * fs)) / fs
    rt = r_times(bpm, duration, hrv, seed)
    g = _GAIN[lead]
    x = np.zeros_like(t)
    squeeze = min(1.0, (60.0 / bpm) / 0.8) ** 0.5     # keep P and T from colliding at fast rates
    for r in rt:
        for k, (off, sig, amp) in enumerate(_WAVES):
            off = off * (squeeze if k in (0, 4) else 1.0)
            x += amp * g[k] * np.exp(-0.5 * ((t - r - off) / sig) ** 2)
    rng = np.random.default_rng(seed + 1)
    x += noise * rng.standard_normal(t.size) + wander * np.sin(2 * np.pi * 0.25 * t + rng.uniform(0, 6.28))
    return t, x, rt


def synth_12lead(bpm=72.0, duration=10.0, fs=250, **kw):
    """-> (t, leads[12, N], r_true) for the 12 standard lead names in LEADS."""
    rows = []
    for ld in LEADS:
        t, x, rt = synth_ecg(bpm, duration, fs, lead=ld, **kw)
        rows.append(x)
    return t, np.array(rows), rt


def _ma(x, n):
    return np.convolve(x, np.ones(n) / n, mode="same")


def detect_r_peaks(x, fs, refractory=0.25):
    """Indices of R peaks (positive R wave assumed).

    Crude band-pass (short minus long moving average) -> squared derivative -> moving average -> threshold,
    then each hit is refined to the maximum of the raw signal. A Pan-Tompkins-style sketch, not a clinical detector.
    """
    band = _ma(x, max(2, int(0.024 * fs))) - _ma(x, max(5, int(0.15 * fs)))
    d = np.diff(band, prepend=band[0])
    m = _ma(d * d, max(3, int(0.08 * fs)))
    thr = 0.4 * m.max()
    cand = np.where((m[1:-1] >= m[:-2]) & (m[1:-1] > m[2:]) & (m[1:-1] > thr))[0] + 1
    keep, gap = [], int(refractory * fs)
    for i in cand[np.argsort(-m[cand])]:           # strongest first, enforce the refractory period
        if all(abs(i - j) >= gap for j in keep):
            keep.append(i)
    half = int(0.075 * fs)
    return np.array(sorted(int(max(0, i - half) + np.argmax(x[max(0, i - half):i + half + 1])) for i in keep), int)


def heart_rate(r_idx, fs):
    """Mean heart rate in bpm from R indices (needs >= 2 peaks)."""
    return 60.0 * fs * (len(r_idx) - 1) / (r_idx[-1] - r_idx[0])


def median_beat(x, fs, r_idx, pre=0.2, post=0.45):
    """Median of the beats around each R peak -> (t relative to R, beat). Beats too close to the edges are skipped."""
    a, b = int(pre * fs), int(post * fs)
    beats = np.array([x[i - a:i + b] for i in r_idx if i - a >= 0 and i + b <= len(x)])
    return np.arange(-a, b) / fs, np.median(beats, axis=0)
