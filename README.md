<p align="center"><img src="assets/hero.png" alt="Science explainers, drawn in code. 420 of 420 noisy synthetic ECGs read within 1 bpm." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-338ced?style=flat-square" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/tests-26_passing-00a888?style=flat-square" alt="26 tests passing">
  <img src="https://img.shields.io/badge/Blender-5.3_(optional)-e76624?style=flat-square" alt="Blender 5.3 optional">
  <img src="https://img.shields.io/badge/data-100%25_synthetic-d28e05?style=flat-square" alt="synthetic data only">
</p>

<h1 align="center">🫀 420 of 420 noisy synthetic ECGs<br>read to within ±1 bpm, drawn as a 3D animation.</h1>

<h3 align="center">A small Python library + CLI for code-made science explainers: glow-line 2D primitives, a synthetic ECG generator with an R-peak detector, and a 12-lead 3D ECG render in Blender.<br>Every number below was measured on one PC, on synthetic signals.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>🎯 420/420</h2><b>signals read within ±1 bpm</b><br><sub>noise up to 0.1 mV on a 1 mV R wave; worst error 0.05 bpm</sub></td>
<td align="center" width="33%"><h2>🎞️ 0.55 s</h2><b>per 3D frame at 640x360</b><br><sub>Blender Cycles, CPU, 16 samples; a 4 s clip took 59 s</sub></td>
<td align="center" width="33%"><h2>⚡ 34 ms</h2><b>per 2D frame at 480x270</b><br><sub>numpy + OpenCV; 141 ms at 960x540</sub></td>
</tr></table>

<p align="center"><a href="#-install">🚀 Install</a> · <a href="#-results">📊 Results</a> · <a href="#%EF%B8%8F-how-it-works">⚙️ How it works</a> · <a href="#%EF%B8%8F-limits">⚠️ Limits</a> · <a href="README.ko.md">🇰🇷 한국어</a></p>

<p align="center"><img src="assets/results.png" alt="Synthetic ECG with detected R peaks and a heart-rate accuracy grid" width="100%"></p>

> [!WARNING]
> **Not for medical use.** All signals are generated in code from a sum-of-Gaussians model. The waveforms are stylised, the per-lead amplitudes are invented, and the R-peak detector is a teaching-grade sketch. Nothing here diagnoses or measures anything about a person. No patient data is included.

## 🌱 New here?

Making a science explainer video usually means drawing the same things again and again: glowing curves, molecule drawings, a heartbeat line. This kit lets you make those pictures with a few lines of Python instead of a video editor. It is for people who like to make teaching videos by code. The headline number, 420/420, is a test: we made 420 fake heartbeat recordings with a known heart rate, added some static to them, and asked the program to count the beats. All 420 answers were within 1 beat per minute of the true value, like a student who reads 420 clocks and is never more than a minute off. Everything is fake data, so it teaches how to draw; it is not a medical tool.

<p align="center"><img src="assets/demo.gif" alt="Left: 12-lead 3D ECG rendered in Blender. Right: the 2D half-life scene drawn by the library." width="88%"></p>

## Before → After

<p align="center"><img src="assets/before-after.png" alt="Before and after" width="100%"></p>

Left: the two decay curves (half-lives 3 h and 5 h) as a default matplotlib plot. Right: the same curves from `sci_anim_kit.scenes.decay_frame(5.0)`, drawn in code with glow, the band between them, a 50 % line and a molecule glyph. Made with `python analysis/before_after.py`.

## 🤔 Why

Explainer videos for science topics often need the same few things: glowing curves that draw themselves, molecule line art, a sentence that fades in with one coloured word, and sometimes a 3D scene. This kit holds those pieces as plain functions of time, so a frame is `f(t)` and you can render one still, a whole clip, or test it. The ECG is the showcase because it needs real data shape without real patients: a signal with a known heart rate that you can check the detector against.

| Piece | What it gives you | Needs |
|---|---|---|
| `motion` | `ease`, `smoother`, `out_cubic`, `out_back`, `win` (fade in/out window) | numpy |
| `canvas` | glow text with per-word colour, `Glyph` molecule line art (built-in ring or `.sdf` file), `dashed`, bloom + vignette + grain finish | OpenCV, Pillow |
| `scenes` | `decay_frame(t)`: two half-life curves with a band, molecule glyph, captions (EN / KO) | the above |
| `ecg` | `synth_ecg`, `synth_12lead`, `detect_r_peaks`, `heart_rate`, `median_beat` | numpy |
| `blender_ecg3d` + `ecg3d` command | 12 leads as glowing 3D waterfall, camera move, lead colouring, QRS glow, caption chips | Blender 4.x / 5.x |

## 🚀 Install

<p align="center"><img src="assets/terminal.gif" alt="sci-anim demo2d, ecg, ecg3d and pytest with real output" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/sci-anim-kit
cd sci-anim-kit
pip install -e ".[test]"

sci-anim demo2d --out demo2d.gif              # 2D scene (.gif, .mp4, or .png for one frame with --t)
sci-anim ecg --bpm 72 --noise 0.1             # synthetic lead II as CSV + detector check
sci-anim ecg3d --blender /path/to/blender --out ecg3d.gif   # or set BLENDER; ~1 min at 640x360
python -m pytest -q                           # 25 tests, +1 that renders with Blender if BLENDER is set
```

Library use is a few lines; see [examples/primitives.py](examples/primitives.py). Dependencies: `numpy`, `opencv-python`, `Pillow`. Blender is only needed for `ecg3d`.

## 📊 Results

Measured on one Windows 11 desktop (AMD Zen 4 CPU), Python 3.12.8, numpy 2.4.6, OpenCV 5.1.0, Blender 5.3.0, on 2026-12-14. Raw numbers: [analysis/ecg_accuracy.json](analysis/ecg_accuracy.json), [analysis/render_times.json](analysis/render_times.json). Reproduce with `python analysis/bench_ecg.py` and `python analysis/bench_render.py --blender PATH`.

- **Heart rate.** 700 synthetic 30 s signals (7 rates from 40 to 180 bpm, 5 noise levels, 20 seeds each, plus 0.2 mV baseline sway). With noise up to 0.1 mV, **all 420 were within ±1 bpm** (worst 0.05 bpm) and every R peak was found (F1 = 1.0).
- **Where it breaks.** At 0.2 mV noise most peaks are still found (F1 0.98 to 0.99), but one false or missed peak moves the mean rate by 6 to 10 bpm, so only 10% to 60% of signals stay within ±1 bpm. At 0.3 mV it is not usable.
- **Speed.** A 3D frame costs 0.55 s (640x360), 1.06 s (960x540) or 1.69 s (1280x720) at 16 samples. The 2D scene is real-time at 24 fps only at 480x270 (34 ms against a 41.7 ms budget); 1080p takes about 1 s per frame because of the large blur for the glow.

**How to read these numbers**

- **Heart-rate error (bpm).** Smaller is better. Under 1 bpm is good; 6 to 10 bpm off means the detector got confused by noise.
- **F1 score.** A grade from 0 to 1 for "did it find every heartbeat and nothing extra". 1.0 is perfect; 0.98 still means almost all beats are right; much lower means many missed or false beats.
- **Noise (mV).** How strong the static is compared with the heartbeat spike (1 mV). Up to 0.1 mV is quiet and fine; 0.3 mV is too noisy to use.
- **Time per frame.** Smaller is faster. About 42 ms per frame or less feels smooth at 24 frames per second; 3D frames take about half a second or more, so 3D is for making a clip, not live viewing.

<table><tr>
<td width="50%"><img src="assets/fig1.png" alt="Fig. 1 heart-rate error vs noise"><br><sub><b>Fig. 1</b> Worst heart-rate error per noise level, one line per true rate (40 to 180 bpm), simulated signals. At or below 0.1 mV every line stays within 0.05 bpm.</sub></td>
<td width="50%"><img src="assets/fig2.png" alt="Fig. 2 F1 of R-peak detection"><br><sub><b>Fig. 2</b> R-peak F1 score vs noise, simulated signals. The 40 bpm line falls first (fewest beats, so one miss costs most).</sub></td>
</tr><tr>
<td><img src="assets/fig3.png" alt="Fig. 3 3D render time"><br><sub><b>Fig. 3</b> 3D ECG render time per frame, median of 96 frames: 0.55 s at 640x360.</sub></td>
<td><img src="assets/fig4.png" alt="Fig. 4 2D frame time"><br><sub><b>Fig. 4</b> 2D scene time per frame, median of 20: 34 ms at 480x270, 141 ms at 960x540.</sub></td>
</tr></table>

## ⚙️ How it works

- **Frames are pure functions of `t`.** `decay_frame(t, W, H)` returns an RGB array, so stills, clips, parallel renders and tests all call the same function.
- **Light buffer.** Everything draws additively into a float32 `(H, W, 3)` array on black (like Screen blending). `finish()` then adds two Gaussian blurs for the glow, a vignette and film grain that changes every second frame.
- **Synthetic ECG.** Each beat is five Gaussians (P, Q, R, S, T) placed relative to a known R time; the 12 leads reuse them with different gains. `detect_r_peaks` band-passes with two moving averages, squares the derivative, thresholds at 40% of the maximum, enforces a 250 ms refractory period and snaps each hit to the raw maximum.
- **3D render.** `ecg3d` computes median beats per lead, writes them to an `.npz`, and runs `blender -b --python blender_ecg3d.py`. Leads are bevelled curves with emission materials; the camera pushes in on the front view (a normal ECG strip), swings to a 3/4 view, leads colour up (limb cyan, chest pink) and the QRS windows glow. Bloom and captions are added afterwards in Python, so Blender only needs Cycles.

## 🛠️ Customize

- `--lang ko` switches the 2D scene to Korean labels (set `SCI_ANIM_FONT` to a CJK font file if none is found; Latin text uses Pillow's built-in font, or any font via the same variable).
- `Glyph.from_sdf("molecule.sdf")` draws any MDL V2000 molecule file as line art; `Glyph.ring({0: "N"})` is a pyridine-style ring.
- `sci-anim ecg3d --res 1280x720 --samples 32` for a better render at higher cost; `--noise 0.05` adds noise to the source signal.

## ⚠️ Limits

- **Synthetic only.** The ECG shapes are plausible, not physiological. Per-lead gains are made up, there is no real P-QRS-T morphology variation, no arrhythmia model. The detector assumes a positive R wave and was only tested on this model.
- **One machine, CPU only.** Timings are from one desktop; Blender ran on the CPU (OpenImageDenoise on). A GPU would be faster, which I did not measure.
- **GIF quality.** Demo GIFs are 64 to 128 colours, so gradients look banded; the mp4 output is cleaner.
- **Blender versions.** Tested on 5.3.0 only. The script uses `use_nodes`, which newer Blender versions may deprecate.
- **Scope.** Not a plotting library, not a video editor; no audio.

## 📖 Words used here

- **ECG (electrocardiogram).** A line chart of the tiny electric signal your heart makes with each beat. Here every ECG is made up by code.
- **Synthetic.** Made by a program, not recorded from a real person.
- **bpm (beats per minute).** How many heartbeats happen in one minute, the usual way to say heart rate.
- **R peak / R wave.** The tall, sharp spike in each heartbeat on the chart. Counting these spikes gives the heart rate.
- **QRS, P, Q, S, T.** Names of the small bumps and dips that make up one heartbeat shape. QRS is the sharp central part.
- **Lead / 12-lead.** One lead is one view of the heart's signal from one spot on the body. A 12-lead ECG shows 12 such views at once.
- **mV (millivolt).** A very small unit of voltage, used to measure the height of the signal.
- **Noise.** Random wobble added on top of a signal, like static on a radio.
- **Baseline sway.** A slow drifting up and down of the whole line, like when a person breathes.
- **Detector.** The code that looks for the R peaks.
- **F1 score.** One number from 0 to 1 that mixes "found all the real beats" and "did not invent extra ones".
- **Gaussian.** A smooth bell-shaped bump. Adding five of them makes a fake heartbeat.
- **Half-life.** The time it takes for half of something (such as a medicine in the body) to be gone.
- **Frame / fps.** A frame is one still picture of a video. fps means frames per second; 24 fps is the usual film speed.
- **2D / 3D.** Flat drawing versus a scene with depth that can be viewed from different angles.
- **Blender / Cycles.** Blender is a free 3D program. Cycles is its renderer, the part that turns a 3D scene into a picture.
- **Render / samples.** To render is to turn a scene into a final image. More samples make it cleaner but slower.
- **Glow, bloom, vignette, grain.** Looks added at the end: soft light around bright lines, a dark edge, and film-like speckle.
- **CPU.** The main chip of a computer; here it did all the work without a graphics card.
- **CLI.** A program you run by typing commands in a terminal window.
- **numpy, OpenCV, Pillow.** Free Python add-ons for number crunching, image processing and drawing text.
- **GIF / mp4.** Two video file kinds. GIF is simple but has few colours; mp4 looks cleaner.
- **`.sdf` file.** A text file that describes a molecule's atoms and bonds.
- **MIT license.** A permissive licence: you may use and change the code for free.
- **Tests (pytest).** Small programs that check the code still works.

## ⭐ If this helped

Star the repo, and tell me which scene type you would want next.

## 📄 License

MIT. The code began as two personal scripts (a 2D science-scene script and a Blender ECG visual). They were rewritten around synthetic data for this release.
