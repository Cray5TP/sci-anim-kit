"""Korean text for the README images (English page -> Korean page). Numbers and charts stay untouched."""
SIM = ("SYNTHETIC SIGNALS", "합성 신호")
PAIRS = {
    "hero": [
        ("pip install -e . · sci-anim-kit", "pip install -e . · sci-anim-kit"),
        ("Science explainers,<br><em>drawn in code</em>.", "과학 설명 영상을<br><em>코드로 그려요</em>."),
        ("Glow-line 2D primitives and a 12-lead 3D ECG render driven by a synthetic signal. Every number here was measured on one PC.", "빛나는 선의 2D 기본 도형과, 합성 신호로 움직이는 12유도 3D 심전도 렌더예요. 여기 나온 숫자는 모두 PC 한 대에서 쟀어요."),
        ("<small>2D primitives</small>", "<small>2D 기본 도형</small>"), ("<small>synthetic + R peaks</small>", "<small>합성 신호 + R 피크</small>"),
        ("synthetic ECG · noise ≤ 0.1 mV", "합성 심전도 · 노이즈 ≤ 0.1 mV"),
        ("noisy signals: heart rate within ±1 bpm", "노이즈가 있는 신호의 심박수가 ±1 bpm 이내"),
        ("worst error 0.05 bpm · 3D frame 0.55 s at 640x360 on a CPU · not for medical use", "최대 오차 0.05 bpm · 3D 프레임 640x360 CPU에서 0.55초 · 의료용 아님"),
    ],
    "results": [
        ("Can the detector still read the rate when the signal is noisy?", "신호에 노이즈가 있어도 검출기가 심박수를 읽을 수 있을까요?"),
        ("synthetic lead-II ECG, 72 bpm, white noise sd 0.1 mV + 0.2 mV baseline sway: detected 72.00 bpm (7 of 7 R peaks found)", "합성 II유도 심전도, 72 bpm, 백색 잡음 sd 0.1 mV + 기저선 흔들림 0.2 mV: 72.00 bpm 검출 (R 피크 7개 중 7개 찾음)"),
        SIM,
        ("rows: true bpm · columns: noise sd (mV) · bold: share of 20 signals within ±1 bpm · grey: worst error, bpm", "행: 실제 bpm · 열: 노이즈 sd (mV) · 굵은 글씨: 신호 20개 중 ±1 bpm 이내 비율 · 회색: 최대 오차, bpm"),
        ("<b>signals within ±1 bpm</b> when noise is at most 0.1 mV (a tenth of the R wave). The worst error there is 0.05 bpm.", "<b>±1 bpm 이내 신호</b> (노이즈가 0.1 mV 이하일 때, R파의 10분의 1). 이때 최대 오차는 0.05 bpm이에요."),
        ("At 0.2 mV most peaks are still found (F1 ≈ 0.98) but one false peak can move the mean rate by about 6 bpm; at 0.3 mV the detector is no longer reliable. This is a teaching-grade detector on made-up signals, not a clinical result.", "0.2 mV에서도 대부분의 피크를 찾지만(F1 ≈ 0.98) 가짜 피크 하나가 평균 심박수를 약 6 bpm 움직일 수 있고, 0.3 mV에서는 검출기를 믿을 수 없어요. 만들어 낸 신호에 쓴 교육용 검출기이고, 임상 결과가 아니에요."),
    ],
    "fig1": [
        SIM, ("Heart-rate error", "심박수 오차"), ("worst error of 20 signals per point, log scale", "점마다 신호 20개 중 최대 오차, 로그 눈금"),
        ("white-noise sd (mV, R wave = 1 mV)", "백색 잡음 sd (mV, R파 = 1 mV)"), ("bpm error", "bpm 오차"),
    ],
    "fig2": [
        SIM, ("R-peak F1 score", "R 피크 F1 점수"), ("hit = within 40 ms of a true R, mean of 20", "적중 = 실제 R에서 40 ms 이내, 20개 평균"),
        ("white-noise sd (mV, R wave = 1 mV)", "백색 잡음 sd (mV, R파 = 1 mV)"),
    ],
    "fig3": [
        ("3D ECG: seconds per frame", "3D 심전도: 프레임당 초"), ("Blender Cycles on CPU, 16 samples, median of 96 frames", "Blender Cycles CPU, 샘플 16개, 96프레임 중앙값"),
    ],
    "fig4": [
        ("2D scene: ms per frame", "2D 장면: 프레임당 ms"), ("numpy + OpenCV on CPU, median of 20 frames", "numpy + OpenCV CPU, 20프레임 중앙값"),
        ("24 fps budget 41.7 ms", "24 fps 허용 시간 41.7 ms"),
    ],
}
