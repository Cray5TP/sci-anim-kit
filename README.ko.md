<p align="center"><img src="assets/hero.ko.png" alt="코드로 그리는 과학 설명 영상. 잡음 섞인 합성 심전도 420개 중 420개를 ±1 bpm 안으로 읽었어요." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-338ced?style=flat-square" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/tests-26_passing-00a888?style=flat-square" alt="26 tests passing">
  <img src="https://img.shields.io/badge/Blender-5.3_(optional)-e76624?style=flat-square" alt="Blender 5.3 optional">
  <img src="https://img.shields.io/badge/data-100%25_synthetic-d28e05?style=flat-square" alt="synthetic data only">
</p>

<h1 align="center">🫀 잡음 섞인 합성 심전도 420개를 전부<br>±1 bpm 안으로 읽고, 3D 애니메이션으로 그려요.</h1>

<h3 align="center">코드로 만드는 과학 설명 영상용 작은 파이썬 라이브러리와 CLI예요. 빛나는 선 2D 도구, 합성 심전도 생성기와 R파 검출기, Blender 12유도 3D 심전도가 들어 있어요.<br>아래 숫자는 전부 한 대의 PC에서 합성 신호로 직접 잰 값이에요.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>🎯 420/420</h2><b>±1 bpm 안으로 읽은 신호</b><br><sub>R파 1 mV 기준 잡음 0.1 mV 이하, 최대 오차 0.05 bpm</sub></td>
<td align="center" width="33%"><h2>🎞️ 0.55초</h2><b>3D 한 프레임 (640x360)</b><br><sub>Blender Cycles, CPU, 샘플 16개. 4초 영상이 59초</sub></td>
<td align="center" width="33%"><h2>⚡ 34 ms</h2><b>2D 한 프레임 (480x270)</b><br><sub>numpy + OpenCV. 960x540은 141 ms</sub></td>
</tr></table>

<p align="center"><a href="#-설치">🚀 설치</a> · <a href="#-결과">📊 결과</a> · <a href="#%EF%B8%8F-동작-방식">⚙️ 동작 방식</a> · <a href="#%EF%B8%8F-한계">⚠️ 한계</a> · <a href="README.md">🇺🇸 English</a></p>

<p align="center"><img src="assets/results.ko.png" alt="검출된 R파가 표시된 합성 심전도와 심박수 정확도 표" width="100%"></p>

> [!WARNING]
> **의료용이 아니에요.** 모든 신호는 가우시안 합 모델로 코드에서 만든 값이에요. 파형은 모양만 흉내 낸 것이고, 유도별 진폭은 임의로 정했고, R파 검출기는 교육용 스케치예요. 사람에 대해 진단하거나 측정하는 것이 아니에요. 환자 데이터는 들어 있지 않아요.

## 🌱 처음이라면

과학 설명 영상을 만들다 보면 빛나는 곡선, 분자 그림, 심장 박동선처럼 비슷한 그림을 계속 다시 그리게 돼요. 이 키트는 영상 편집 프로그램 대신 파이썬 몇 줄로 그 그림을 만들게 해 줘요. 코드로 교육용 영상을 만들고 싶은 분이 쓰면 좋아요. 맨 위의 420/420은 시험 결과예요. 심박수를 이미 아는 가짜 심장 박동 기록 420개를 만들고, 거기에 잡음을 섞은 뒤, 프로그램에게 박동을 세게 했어요. 420개 모두 정답과 1분에 1번 이내로 맞았어요. 시계 420개를 읽는 학생이 단 한 번도 1분 넘게 틀리지 않은 것과 비슷해요. 데이터는 전부 가짜라서, 그림 그리는 법을 배우는 용도이고 의료 도구가 아니에요.

<p align="center"><img src="assets/demo.gif" alt="왼쪽: Blender로 그린 12유도 3D 심전도. 오른쪽: 라이브러리로 그린 2D 반감기 장면." width="88%"></p>

## 전후 비교

<p align="center"><img src="assets/before-after.ko.png" alt="적용 전과 후 비교" width="100%"></p>

왼쪽은 반감기 3시간과 5시간 두 감쇠 곡선을 matplotlib 기본 설정으로 그린 것이에요. 오른쪽은 같은 곡선을 `sci_anim_kit.scenes.decay_frame(5.0)`로 그린 프레임으로, 빛 번짐과 두 곡선 사이의 띠, 50% 선, 분자 선화가 들어가요. `python analysis/before_after.py`로 만들었어요.

## 🤔 왜 만들었나요

과학 설명 영상에는 늘 비슷한 조각이 필요해요. 스스로 그려지는 빛나는 곡선, 분자 선화, 한 단어만 색이 다른 문장, 가끔 3D 장면이에요. 이 키트는 그 조각을 시간 `t`의 함수로 모아 뒀어요. 그래서 프레임은 `f(t)`이고, 한 장만 뽑든 영상 전체를 뽑든 테스트하든 같은 함수를 불러요. 심전도를 대표 예제로 고른 이유는 실제 환자 없이도 데이터다운 모양이 필요하고, 심박수를 아는 신호라서 검출기를 바로 검증할 수 있기 때문이에요.

| 모듈 | 하는 일 | 필요한 것 |
|---|---|---|
| `motion` | `ease`, `smoother`, `out_cubic`, `out_back`, `win`(나타나고 사라지는 구간) | numpy |
| `canvas` | 단어별 색 글로우 글자, `Glyph` 분자 선화(내장 고리 또는 `.sdf`), `dashed`, 블룸·비네트·그레인 마감 | OpenCV, Pillow |
| `scenes` | `decay_frame(t)`: 반감기 곡선 두 개와 띠, 분자, 자막(영어/한국어) | 위와 같음 |
| `ecg` | `synth_ecg`, `synth_12lead`, `detect_r_peaks`, `heart_rate`, `median_beat` | numpy |
| `blender_ecg3d` + `ecg3d` 명령 | 12유도 3D 폭포, 카메라 이동, 유도 색, QRS 발광, 자막 칩 | Blender 4.x / 5.x |

## 🚀 설치

<p align="center"><img src="assets/terminal.gif" alt="sci-anim demo2d, ecg, ecg3d, pytest 실제 출력" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/sci-anim-kit
cd sci-anim-kit
pip install -e ".[test]"

sci-anim demo2d --out demo2d.gif              # 2D 장면 (.gif, .mp4, 한 장은 .png와 --t)
sci-anim ecg --bpm 72 --noise 0.1             # 합성 II유도를 CSV로 저장하고 검출기 확인
sci-anim ecg3d --blender /path/to/blender --out ecg3d.gif   # BLENDER 환경 변수도 가능, 640x360에서 약 1분
python -m pytest -q                           # 테스트 25개 + BLENDER가 있으면 렌더 테스트 1개
```

라이브러리로 쓰는 법은 [examples/primitives.py](examples/primitives.py)에 몇 줄로 있어요. 의존성은 `numpy`, `opencv-python`, `Pillow`예요. Blender는 `ecg3d`에만 필요해요.

## 📊 결과

Windows 11 데스크톱 한 대(AMD Zen 4 CPU), Python 3.12.8, numpy 2.4.6, OpenCV 5.1.0, Blender 5.3.0에서 2026-12-14에 잰 값이에요. 원본 숫자는 [analysis/ecg_accuracy.json](analysis/ecg_accuracy.json), [analysis/render_times.json](analysis/render_times.json)에 있고, `python analysis/bench_ecg.py`와 `python analysis/bench_render.py --blender 경로`로 다시 만들 수 있어요.

- **심박수.** 30초짜리 합성 신호 700개(40~180 bpm 7단계, 잡음 5단계, 시드 20개씩, 기저선 흔들림 0.2 mV 포함)예요. 잡음 0.1 mV 이하에서는 **420개 전부가 ±1 bpm 안**이었고(최대 0.05 bpm) 모든 R파를 찾았어요(F1 = 1.0).
- **무너지는 곳.** 잡음 0.2 mV에서는 대부분의 R파를 찾지만(F1 0.98~0.99) 하나만 잘못 잡거나 놓쳐도 평균 심박수가 6~10 bpm 흔들려서 ±1 bpm 안에 드는 신호는 10~60%예요. 0.3 mV에서는 쓸 수 없어요.
- **속도.** 3D 한 프레임은 16샘플 기준 0.55초(640x360), 1.06초(960x540), 1.69초(1280x720)예요. 2D 장면은 480x270에서만 24 fps 실시간(34 ms, 예산 41.7 ms)이고, 1080p는 글로우용 큰 블러 때문에 프레임당 약 1초예요.

**숫자를 읽는 방법**

- **심박수 오차(bpm).** 작을수록 좋아요. 1 bpm 아래면 좋은 값이고, 6~10 bpm씩 틀리면 잡음 때문에 검출기가 헷갈린 거예요.
- **F1 점수.** "박동을 하나도 안 놓치고, 없는 박동도 만들지 않았나"를 0~1로 매긴 점수예요. 1.0이 완벽하고, 0.98이면 거의 다 맞아요. 이보다 많이 낮으면 놓치거나 잘못 센 박동이 많다는 뜻이에요.
- **잡음(mV).** 박동 봉우리(1 mV)에 비해 지직거림이 얼마나 센지예요. 0.1 mV 이하는 조용해서 괜찮고, 0.3 mV는 너무 시끄러워서 쓸 수 없어요.
- **프레임당 시간.** 작을수록 빨라요. 초당 24프레임이면 프레임당 약 42 ms 이하일 때 부드러워요. 3D는 프레임당 0.5초 이상이라 실시간 보기보다는 영상을 만들어 두는 용도예요.

<table><tr>
<td width="50%"><img src="assets/fig1.ko.png" alt="그림 1 잡음별 심박수 오차"><br><sub><b>그림 1</b> 잡음 수준별 최대 심박수 오차, 실제 심박수(40~180 bpm)마다 한 줄, 합성(simulated) 신호예요. 0.1 mV 이하에서는 모든 줄이 0.05 bpm 안이에요.</sub></td>
<td width="50%"><img src="assets/fig2.ko.png" alt="그림 2 R파 검출 F1"><br><sub><b>그림 2</b> 잡음별 R파 F1 점수, 합성 신호예요. 박동이 가장 적은 40 bpm이 먼저 떨어져요.</sub></td>
</tr><tr>
<td><img src="assets/fig3.ko.png" alt="그림 3 3D 렌더 시간"><br><sub><b>그림 3</b> 3D 심전도 프레임당 렌더 시간, 96프레임 중앙값: 640x360에서 0.55초.</sub></td>
<td><img src="assets/fig4.ko.png" alt="그림 4 2D 프레임 시간"><br><sub><b>그림 4</b> 2D 장면 프레임당 시간, 20프레임 중앙값: 480x270에서 34 ms, 960x540에서 141 ms.</sub></td>
</tr></table>

## ⚙️ 동작 방식

- **프레임은 `t`의 순수 함수예요.** `decay_frame(t, W, H)`가 RGB 배열을 돌려줘서 정지 화면, 영상, 병렬 렌더, 테스트가 모두 같은 함수를 써요.
- **빛 버퍼.** 모든 것을 검은 바탕의 float32 `(H, W, 3)` 배열에 더하기로 그려요(Screen 합성과 같아요). `finish()`가 가우시안 블러 두 장으로 글로우를 더하고, 비네트와 두 프레임마다 바뀌는 필름 그레인을 입혀요.
- **합성 심전도.** 한 박동은 R 시각을 기준으로 놓은 가우시안 다섯 개(P, Q, R, S, T)예요. 12유도는 같은 파형에 유도별 이득만 달리 써요. `detect_r_peaks`는 이동 평균 두 개로 대역을 거르고, 미분을 제곱하고, 최댓값의 40%에서 문턱을 걸고, 250 ms 불응 구간을 두고, 각 지점을 원 신호의 최댓값으로 옮겨요.
- **3D 렌더.** `ecg3d`가 유도별 중앙값 박동을 `.npz`로 쓰고 `blender -b --python blender_ecg3d.py`를 실행해요. 유도는 발광 재질의 곡선이고, 카메라가 정면(평소 심전도)에서 밀고 들어갔다가 3/4 시점으로 돌고, 유도가 색을 입고(팔다리 청록, 가슴 분홍) QRS 구간이 빛나요. 블룸과 자막은 파이썬에서 얹기 때문에 Blender에는 Cycles만 있으면 돼요.

## 🛠️ 사용자 지정

- `--lang ko`로 2D 장면을 한국어 라벨로 바꿔요(CJK 글꼴을 못 찾으면 `SCI_ANIM_FONT`에 글꼴 파일을 지정해요).
- `Glyph.from_sdf("molecule.sdf")`는 MDL V2000 분자 파일을 선화로 그리고, `Glyph.ring({0: "N"})`은 피리딘 모양 고리예요.
- `sci-anim ecg3d --res 1280x720 --samples 32`는 비용이 더 들지만 더 좋은 화질이에요. `--noise 0.05`는 원본 신호에 잡음을 더해요.

## ⚠️ 한계

- **합성 신호만 써요.** 심전도 모양은 그럴듯할 뿐 생리학적으로 정확하지 않아요. 유도별 이득은 임의 값이고, 박동마다 달라지는 형태나 부정맥 모델은 없어요. 검출기는 R파가 위로 향한다고 가정하고, 이 모델에서만 시험했어요.
- **한 대, CPU만.** 시간은 한 대의 데스크톱에서 쟀고 Blender는 CPU로 돌렸어요(OpenImageDenoise 사용). GPU는 더 빠를 텐데 재지 않았어요.
- **GIF 화질.** 데모 GIF는 64~128색이라 그라데이션에 띠가 보여요. mp4 출력이 더 깨끗해요.
- **Blender 버전.** 5.3.0에서만 시험했어요. 스크립트가 `use_nodes`를 써서 더 새로운 버전에서는 경고가 날 수 있어요.
- **범위.** 그래프 라이브러리도 영상 편집기도 아니고, 소리는 없어요.

## 📖 용어 풀이

- **심전도(ECG).** 심장이 한 번 뛸 때마다 나오는 아주 작은 전기 신호를 선 그래프로 그린 거예요. 여기서는 전부 코드로 지어낸 값이에요.
- **합성(synthetic).** 실제 사람에게서 잰 것이 아니라 프로그램이 만든 데이터예요.
- **bpm.** 1분에 심장이 몇 번 뛰는지예요. 심박수를 말하는 보통 방법이에요.
- **R파(R peak).** 한 번의 박동에서 가장 높고 뾰족하게 솟는 부분이에요. 이 봉우리를 세면 심박수를 알 수 있어요.
- **QRS, P, Q, S, T.** 박동 한 번의 모양을 이루는 작은 언덕과 골짜기의 이름이에요. QRS는 가운데 뾰족한 부분이에요.
- **유도 / 12유도.** 유도 하나는 몸의 한 자리에서 본 심장 신호 한 가지예요. 12유도는 그런 12가지를 한꺼번에 보여 줘요.
- **mV(밀리볼트).** 아주 작은 전압 단위예요. 신호의 높이를 재는 데 써요.
- **잡음.** 신호 위에 얹힌 무작위 흔들림이에요. 라디오의 지직거림 같아요.
- **기저선 흔들림.** 숨을 쉴 때처럼 선 전체가 천천히 위아래로 떠다니는 것이에요.
- **검출기.** R파를 찾아내는 코드예요.
- **F1 점수.** "진짜 박동을 다 찾았나"와 "없는 박동을 만들지 않았나"를 합쳐 0~1로 나타낸 숫자예요.
- **가우시안.** 부드러운 종 모양 언덕이에요. 다섯 개를 더하면 가짜 박동 하나가 돼요.
- **반감기.** 어떤 것(예: 몸속 약)이 절반으로 줄어드는 데 걸리는 시간이에요.
- **프레임 / fps.** 프레임은 영상의 사진 한 장이에요. fps는 1초에 몇 장인지이고, 24fps가 영화의 보통 속도예요.
- **2D / 3D.** 납작한 그림과, 깊이가 있어서 여러 각도에서 볼 수 있는 장면이에요.
- **Blender / Cycles.** Blender는 무료 3D 프로그램이고, Cycles는 3D 장면을 그림으로 바꿔 주는 렌더러예요.
- **렌더 / 샘플.** 렌더는 장면을 완성된 그림으로 만드는 일이에요. 샘플을 많이 쓰면 깨끗하지만 느려져요.
- **글로우, 블룸, 비네트, 그레인.** 마지막에 더하는 효과예요. 밝은 선 주변의 부드러운 빛, 어두운 가장자리, 필름 같은 입자예요.
- **CPU.** 컴퓨터의 중심 칩이에요. 여기서는 그래픽카드 없이 CPU만으로 계산했어요.
- **CLI.** 터미널 창에 명령을 입력해서 쓰는 프로그램이에요.
- **numpy, OpenCV, Pillow.** 숫자 계산, 이미지 처리, 글자 그리기를 도와주는 무료 파이썬 도구예요.
- **GIF / mp4.** 영상 파일의 두 종류예요. GIF는 간단하지만 색이 적고, mp4는 더 깨끗해요.
- **`.sdf` 파일.** 분자의 원자와 결합을 적어 둔 텍스트 파일이에요.
- **MIT 라이선스.** 코드를 공짜로 쓰고 고쳐도 되는 너그러운 라이선스예요.
- **테스트(pytest).** 코드가 아직 잘 돌아가는지 확인하는 작은 프로그램이에요.

## ⭐ 도움이 됐다면

저장소에 별을 눌러 주시고, 다음에 보고 싶은 장면 종류를 알려 주세요.

## 📄 라이선스

MIT. 코드는 개인 스크립트 두 개(2D 과학 장면, Blender 심전도 시각화)에서 출발했고, 이번 공개를 위해 합성 데이터 기준으로 다시 썼어요.
