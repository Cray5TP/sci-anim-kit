"""Builds the figure HTML pages (inline SVG) from analysis/*.json and the library, then render.py screenshots them.

python assets/src/make_figs.py && python assets/src/render.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
from sci_anim_kit import ecg as E  # noqa: E402

ACC = json.loads((ROOT / "analysis/ecg_accuracy.json").read_text())
REN = json.loads((ROOT / "analysis/render_times.json").read_text())
COL = ["#338ced", "#4fb4e8", "#00a888", "#7ccf6a", "#d28e05", "#e76624", "#f03090"]
HEAD = '<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="common.css"><style>%s</style></head><body>'


def page(name, css, body):
    (HERE / f"{name}.html").write_text(HEAD % css + body + "</body></html>", encoding="utf-8")


def rows(bpm):
    return [r for r in ACC["rows"] if r["bpm"] == bpm]


# ---------- ECG trace with detected peaks (real library output) ----------
def trace_svg(w, h, bpm=72, noise=0.1, dur=6.0, fs=250):
    t, x, rt = E.synth_ecg(bpm, dur, fs, noise=noise, wander=0.2, seed=2)
    r = E.detect_r_peaks(x, fs)
    est = E.heart_rate(r, fs)
    lo, hi = x.min() - 0.1, x.max() + 0.15
    X = lambda ti: 10 + ti / dur * (w - 20)
    Y = lambda v: h - 12 - (v - lo) / (hi - lo) * (h - 24)
    pts = " ".join(f"{X(a):.1f},{Y(b):.1f}" for a, b in zip(t, x))
    grid = "".join(f'<line x1="{X(s)}" y1="0" x2="{X(s)}" y2="{h}" stroke="#2a2a2a" stroke-width="1"/>' for s in range(int(dur) + 1))
    marks = "".join(f'<circle cx="{X(t[i]):.1f}" cy="{Y(x[i]):.1f}" r="7" fill="none" stroke="#00a888" stroke-width="2.5"/>' for i in r)
    return (f'<svg width="{w}" height="{h}">{grid}<polyline points="{pts}" fill="none" stroke="#efefef" stroke-width="1.6" stroke-linejoin="round"/>{marks}</svg>', est, len(r), len(rt))


# ---------- chart helpers ----------
def axes(w, h, l, b, xlabels, ylabels, ytitle, xtitle):
    s = ""
    for yv, ypx in ylabels:
        s += f'<line x1="{l}" y1="{ypx}" x2="{w - 14}" y2="{ypx}" stroke="#2a2a2a"/><text x="{l - 8}" y="{ypx + 4}" font-size="12" text-anchor="end">{yv}</text>'
    for xv, xpx in xlabels:
        s += f'<text x="{xpx}" y="{h - b + 22}" font-size="12" text-anchor="middle">{xv}</text>'
    s += f'<text x="{(l + w) / 2}" y="{h - 6}" font-size="12" text-anchor="middle">{xtitle}</text>'
    s += f'<text x="14" y="{(h - b) / 2}" font-size="12" text-anchor="middle" transform="rotate(-90 14 {(h - b) / 2})">{ytitle}</text>'
    return s


NOISES = sorted({r["noise"] for r in ACC["rows"]})
BPMS = sorted({r["bpm"] for r in ACC["rows"]})
CARD = ".frame{width:640px;height:400px;padding:16px 18px}h3{font:700 17px Inter;margin-bottom:2px}.sub{font:400 12px 'JetBrains Mono';color:var(--text-secondary);margin-bottom:6px}"


def fig_line(name, title, sub, key, log, ytitle):
    w, h, l, b = 604, 296, 56, 54
    X = lambda n: l + NOISES.index(n) / (len(NOISES) - 1) * (w - l - 40)
    vals = [max(r[key], 1e-2) if log else r[key] for r in ACC["rows"]]
    if log:
        import math
        lo, hi = math.log10(0.005), math.log10(100)
        Y = lambda v: 10 + (1 - (math.log10(max(v, 0.005)) - lo) / (hi - lo)) * (h - b - 10)
        yl = [(f"{v:g}", Y(v)) for v in (0.01, 0.1, 1, 10, 100)]
    else:
        Y = lambda v: 10 + (1 - (v - 0.7) / 0.3) * (h - b - 10)
        yl = [(f"{v:.1f}", Y(v)) for v in (0.7, 0.8, 0.9, 1.0)]
    s = axes(w, h, l, b, [(f"{n:g}", X(n)) for n in NOISES], yl, ytitle, "white-noise sd (mV, R wave = 1 mV)")
    for i, bpm in enumerate(BPMS):
        p = " ".join(f"{X(r['noise']):.1f},{Y(max(r[key], 0.005) if log else max(r[key], 0.7)):.1f}" for r in rows(bpm))
        s += f'<polyline points="{p}" fill="none" stroke="{COL[i]}" stroke-width="2.4"/>'
        ex, ey = X(NOISES[-1]), Y(max(rows(bpm)[-1][key], 0.005) if log else max(rows(bpm)[-1][key], 0.7))
        s += f'<circle cx="{ex}" cy="{ey}" r="3.5" fill="{COL[i]}"/>'
    if log:
        s += f'<line x1="{l}" y1="{Y(1)}" x2="{w - 14}" y2="{Y(1)}" stroke="#00a888" stroke-dasharray="6 5"/><text x="{l + 6}" y="{Y(1) - 6}" font-size="12" style="fill:#00a888">±1 bpm</text>'
    leg = "".join(f'<span style="margin-right:12px"><span class="dot" style="background:{COL[i]}"></span> <span class="mono" style="font-size:12px;color:var(--text-secondary)">{b_}</span></span>' for i, b_ in enumerate(BPMS))
    page(name, CARD, f'<div class="frame"><span class="badge sim">SYNTHETIC SIGNALS</span><h3>{title}</h3><div class="sub">{sub}</div>{leg}<svg width="{w}" height="{h}" style="margin-top:2px">{s}</svg></div>')


fig_line("fig1", "Heart-rate error", "worst error of 20 signals per point, log scale", "max_err_bpm", True, "bpm error")
fig_line("fig2", "R-peak F1 score", "hit = within 40 ms of a true R, mean of 20", "f1_mean", False, "F1")


def fig_bars(name, title, sub, items, unit, budget=None, fmt="{:.0f}"):
    w, h, l = 604, 300, 150
    mx = max(v for _, v in items) * 1.25
    s, y = "", 12
    for lbl, v in items:
        bw = v / mx * (w - l - 90)
        s += f'<text x="{l - 10}" y="{y + 22}" font-size="14" text-anchor="end">{lbl}</text><rect x="{l}" y="{y}" width="{bw:.1f}" height="32" rx="5" fill="var(--accent)"/><text x="{l + bw + 8:.1f}" y="{y + 22}" font-size="15" style="fill:#efefef">{fmt.format(v)} {unit}</text>'
        y += 52
    if budget:
        bx = l + budget[0] / mx * (w - l - 90)
        s += f'<line x1="{bx:.1f}" y1="0" x2="{bx:.1f}" y2="{y}" stroke="#d28e05" stroke-dasharray="6 5"/><text x="{bx + 6:.1f}" y="{y + 18}" font-size="12" style="fill:#d28e05">{budget[1]}</text>'
    page(name, CARD, f'<div class="frame"><span class="badge">MEASURED</span><h3>{title}</h3><div class="sub">{sub}</div><svg width="{w}" height="{h}" style="margin-top:14px">{s}</svg></div>')


e3 = REN["ecg3d"]
fig_bars("fig3", "3D ECG: seconds per frame", "Blender Cycles on CPU, 16 samples, median of 96 frames", [(k, v["render_s_median"] * 1) for k, v in e3.items()], "s", fmt="{:.2f}")
s2 = REN["sci2d_ms_per_frame"]
fig_bars("fig4", "2D scene: ms per frame", "numpy + OpenCV on CPU, median of 20 frames", [(k, v["median"]) for k, v in s2.items()], "ms", budget=(1000 / 24, "24 fps budget 41.7 ms"))

# ---------- main results figure ----------
svg, est, nd, nt = trace_svg(1176, 120)
cells = ""
for bpm in BPMS:
    cells += f'<div class="rl">{bpm}</div>'
    for n in NOISES:
        r = next(r for r in ACC["rows"] if r["bpm"] == bpm and r["noise"] == n)
        v = r["within_1bpm"]
        bg = "#00a888" if v == 1 else "#d28e05" if v >= 0.3 else "#e5484d"
        cells += f'<div class="cell" style="background:{bg}22;border-color:{bg}"><b>{int(round(v * 100))}%</b><small>{r["max_err_bpm"]:.2f}</small></div>'
head = "".join(f'<div class="ch">{n:g}</div>' for n in NOISES)
css = """.frame{width:1280px;height:720px;padding:32px 52px}
h2{font:700 30px Inter;letter-spacing:-.02em}.sub{font:400 15px 'JetBrains Mono';color:var(--text-secondary);margin:6px 0 16px}
.card{padding:14px 12px;position:relative}.card .badge{top:auto;bottom:12px;right:14px}.row{display:grid;grid-template-columns:690px 1fr;gap:22px;margin-top:20px}
.grid{display:grid;grid-template-columns:70px repeat(5,1fr);gap:5px;align-items:center;font:500 14px 'JetBrains Mono'}
.rl{color:var(--text-secondary);text-align:right;padding-right:10px}.ch{text-align:center;color:var(--text-secondary)}
.cell{border:1px solid;border-radius:8px;height:34px;display:flex;justify-content:center;align-items:center;gap:10px}.cell b{font:700 15px 'JetBrains Mono'}.cell small{font:400 11px 'JetBrains Mono';color:var(--text-secondary)}
.note{font:400 14px/1.6 Inter;color:var(--text-secondary)}.note b{color:var(--text-primary)}.big{font:700 54px 'JetBrains Mono';letter-spacing:-.04em;color:var(--accent)}"""
body = f"""<div class="frame">
<h2>Can the detector still read the rate when the signal is noisy?</h2>
<div class="sub">synthetic lead-II ECG, 72 bpm, white noise sd 0.1 mV + 0.2 mV baseline sway: detected {est:.2f} bpm ({nd} of {nt} R peaks found)</div>
<div class="card"><span class="badge sim">SYNTHETIC SIGNALS</span>{svg}</div>
<div class="row"><div class="card"><div class="grid"><div></div>{head}{cells}</div>
<div class="sub" style="margin:10px 0 0 6px">rows: true bpm · columns: noise sd (mV) · bold: share of 20 signals within ±1 bpm · grey: worst error, bpm</div></div>
<div><div class="big">{int(ACC['ok_signals_noise_le_0_1'])}/{ACC['signals_noise_le_0_1']}</div><div class="note"><b>signals within ±1 bpm</b> when noise is at most 0.1 mV (a tenth of the R wave). The worst error there is {max(r['max_err_bpm'] for r in ACC['rows'] if r['noise'] <= 0.1):.2f} bpm.<br><br>At 0.2 mV most peaks are still found (F1 ≈ 0.98) but one false peak can move the mean rate by about 6 bpm; at 0.3 mV the detector is no longer reliable. This is a teaching-grade detector on made-up signals, not a clinical result.</div></div></div>
</div>"""
page("results", css, body)
print("ok", est, nd, nt)

# ---------- hero ----------
ok, tot = int(ACC["ok_signals_noise_le_0_1"]), ACC["signals_noise_le_0_1"]
worst = max(r["max_err_bpm"] for r in ACC["rows"] if r["noise"] <= 0.1)
svg2, _, _, _ = trace_svg(300, 70, 72, 0.1, 4.0)
css = """.frame{width:1280px;height:640px;padding:64px 72px;display:grid;grid-template-columns:1.25fr 1fr;gap:56px;align-items:center}
h1{font:800 62px/1.02 Inter;letter-spacing:-.035em;margin:22px 0 20px}h1 em{font-style:normal;background:linear-gradient(90deg,var(--cyan),var(--lilac));-webkit-background-clip:text;color:transparent}
p.sub{font:400 21px/1.45 Inter;color:var(--text-secondary);max-width:560px}.chips{display:flex;flex-wrap:wrap;gap:10px;margin-top:34px}
.stat{padding:36px 36px 30px;position:relative}.stat .big{font:700 92px/1 'JetBrains Mono';letter-spacing:-.04em;margin:14px 0 10px}
.stat .lbl{font:500 18px/1.4 Inter}.stat .note{font:400 14px/1.5 Inter;color:var(--text-secondary);margin-top:10px}"""
body = f"""<div class="frame"><div>
<div class="eyebrow">pip install -e . · sci-anim-kit</div>
<h1>Science explainers,<br><em>drawn in code</em>.</h1>
<p class="sub">Glow-line 2D primitives and a 12-lead 3D ECG render driven by a synthetic signal. Every number here was measured on one PC.</p>
<div class="chips"><span class="chip"><span class="dot" style="background:var(--cyan)"></span>sci2d <small>2D primitives</small></span>
<span class="chip"><span class="dot" style="background:var(--lilac)"></span>ecg <small>synthetic + R peaks</small></span>
<span class="chip"><span class="dot" style="background:var(--pink)"></span>ecg3d <small>Blender</small></span></div></div>
<div class="card stat"><span class="badge">MEASURED</span><div class="eyebrow">synthetic ECG · noise ≤ 0.1 mV</div>
<div class="big">{ok}/{tot}</div><div class="lbl">noisy signals: heart rate within ±1 bpm</div>
<div style="margin-top:18px">{svg2}</div>
<div class="note">worst error {worst:.2f} bpm · 3D frame {e3['640x360']['render_s_median']:.2f} s at 640x360 on a CPU · not for medical use</div></div></div>"""
page("hero", css, body)
