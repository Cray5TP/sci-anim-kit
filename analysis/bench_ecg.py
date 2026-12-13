"""R-peak detection accuracy on synthetic ECG with a known heart rate, across rates and noise levels.

python analysis/bench_ecg.py   ->  analysis/ecg_accuracy.json
Signals: 30 s at 250 Hz, lead II, baseline wander 0.2 mV, white noise sd given in mV (the R wave is 1 mV tall).
A detected peak counts as a hit if it is within 40 ms of a true R time.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sci_anim_kit import ecg as E  # noqa: E402

BPMS, NOISES, SEEDS, FS = [40, 60, 72, 90, 120, 150, 180], [0.0, 0.05, 0.1, 0.2, 0.3], 20, 250
rows = []
for bpm in BPMS:
    for noise in NOISES:
        err, f1 = [], []
        for seed in range(SEEDS):
            t, x, rt = E.synth_ecg(bpm, 30, FS, noise=noise, wander=0.2, seed=seed)
            r = E.detect_r_peaks(x, FS)
            err.append(abs(E.heart_rate(r, FS) - bpm) if len(r) > 1 else float("inf"))
            hit = sum(np.min(np.abs(t[r] - q)) < 0.04 for q in rt) if len(r) else 0
            prec = sum(np.min(np.abs(rt - t[i])) < 0.04 for i in r) / max(1, len(r))
            rec = hit / len(rt)
            f1.append(2 * prec * rec / (prec + rec) if prec + rec else 0.0)
        rows.append(dict(bpm=bpm, noise=noise, trials=SEEDS, max_err_bpm=float(np.max(err)), median_err_bpm=float(np.median(err)),
                         within_1bpm=float(np.mean(np.array(err) <= 1.0)), f1_mean=float(np.mean(f1))))
        print(rows[-1])
out = dict(fs=FS, duration_s=30, wander_mV=0.2, tolerance_s=0.04, rows=rows,
           total_signals=len(rows) * SEEDS, ok_signals_noise_le_0_1=sum(r["within_1bpm"] * r["trials"] for r in rows if r["noise"] <= 0.1),
           signals_noise_le_0_1=sum(r["trials"] for r in rows if r["noise"] <= 0.1))
Path(__file__).with_name("ecg_accuracy.json").write_text(json.dumps(out, indent=1))
