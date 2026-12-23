"""발화 찾기 v3 — 발 하나씩 판정하지 않고, 한 개체의 여러 발을 평균해서 판정하고 시점을 잰다.

쓰는 법:
  python3 분석/find_ap_v3.py 지렁이.flac 거즈.flac [자극 음극→A 거리 mm, 기본 50] [--png 그림.png]
  python3 분석/find_ap_v3.py --compare 전.flac 전_거즈.flac 후.flac 후_거즈.flac [거리 mm] [--png 그림.png]
  --shots 1-10 을 붙이면 지렁이 녹음에서 그 번호의 발만 쓴다 · --look 2.6-5.0 은 보는 구간(파일 ms)을 바꾼다
  --ladder 는 2026-11-04 스케치(약한 세기 · 최대 번갈아 30발)의 녹음에서 속도(최대 세기 발)와 역치(약한 세기 발)를 함께 낸다.
           --compare 에 붙이면 속도 비교는 최대 세기 발로만 하고, 두 녹음의 역치 표를 함께 낸다
  --mono   는 자극기를 M-Track 에 잇지 않은 녹음(입력 2 없음)에 붙인다 — 자극 시점을 입력 1 의 펄스 아티팩트로 찾는다(7절)
  거즈 자리에 - 를 쓰면 대조 녹음 없이 자극 전 구간만 기준으로 판정한다(대조가 포화되는 배선 — 2026-11-14 밤부터의 측정 배치)
  --fold   는 --mono 인데 발마다 아티팩트가 잡음에 묻힌 녹음 — 일정한 발 간격으로 접어 자극 시점을 찾는다(7절 「겹치기」)
필요:     numpy · scipy · ffmpeg(FLAC 읽기) · 그림은 matplotlib + Noto Sans CJK KR 글꼴
방법 · 값 · 결과는 데이터/보관/2026-10-28/분석방법.md.

v2 에서 바꾼 것 — v2 는 발마다 따로 판정해서, 잡음 셋이 서로 다른 자리에서 「후보」가 되기도 하고
같은 파형이 있는 발을 놓치기도 했다(2026-10-28 분석방법 2절).
  1. 진짜 발화는 같은 개체의 여러 발에서 같은 자리 · 같은 모양으로 되풀이된다. 그래서 발마다
     「나머지 발들의 평균」과 닮은 정도(상관 r)를 내고, 그 평균 r̄ 로 반응이 있는지 판정한다.
  2. r̄ 이 우연인지 두 군데에 같은 계산을 해서 본다 — 같은 녹음의 자극 전 구간(자극도 아티팩트도 없음)과
     거즈(아티팩트는 있고 신경은 없음).
  3. 시점은 평균 파형에서 잰다. 파형이 + · − 로 출렁여 「가장 낮은 점」은 비슷한 골 둘 사이를 오가므로,
     파형 크기의 제곱을 무게로 한 무게중심을 쓴다 — 부호와 상관없다.
  4. 녹음의 시간은 실제보다 늘어나 있다(2026-10-28 분석방법 6절). 파일마다 자극 펄스 폭으로 비를 재서 실제 시간으로 바꾼다.
     늘어나지 않은 녹음(비가 1.05 아래)은 읽을 때 160/147 배로 늘려 옛 녹음과 같은 눈금에서 계산한다.
  5. 노출 전 · 후는 같은 개체의 평균 파형끼리 겹쳐 지연을 잰다 — 파형 크기(포락선)로 대략 맞추고,
     그 근처 ±0.35 ms 에서 파형으로 정밀하게 맞춘다. 부호가 뒤집혀 있어도 된다.
  6. 역치(--ladder) — 최대 세기 발의 평균 파형을 「발화 모양」으로 삼아, 약한 세기의 발마다 그 모양과 닮은 정도를
     ±0.3 ms 안에서 옮겨 가며 잰다. 세기마다 그 평균이 자극 전 구간 · 거즈에 같은 계산을 한 값보다 크면 「반응 있음」.
     역치 = 그 세기와 그보다 센 세기가 모두 반응하는 가장 약한 세기.
  7. 모노(--mono) — 입력 2 가 없으면 입력 1 에서 펄스를 찾는다. 펄스가 켜지고 꺼지는 두 순간에 아티팩트가 계단처럼
     뛰고, 두 계단은 펄스 폭(5 ms × 시간 비)만큼 떨어져 부호가 반대다. 이 짝을 찾고, 너무 작은 짝과
     뛴 뒤 높이가 남지 않는 짝(바늘 · 출렁임)과 발 간격(짝들 사이에서 가장 흔한 간격)에 맞는 이웃이 없는 짝은 버린다
     — 손으로 누른 10월 녹음처럼 간격이 일정하지 않으면 간격으로는 거르지 않는다. 간격이 발 간격의 두 배쯤이면 번호를 하나 건너뛴다. 시간 비는 두 계단 사이로,
     세기 확인은 입력 2 높이 대신 앞 계단의 크기로 한다. 검증은 데이터/보관/2026-11-14/분석방법.md.
아티팩트를 빼는 방법(다항식 20가지의 중앙값)은 v2 그대로다.
"""
import os, sys
import numpy as np
from scipy import signal, stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import find_ap_candidates_v2 as V

PULSE_US = 5000                # 스케치의 펄스 폭 — 파일의 시간 비를 재는 기준
OLD_SCALE = 160 / 147          # 지금까지의 녹음은 파일 시간이 실제의 약 1.088 배다(48000/44100 과 같은 값 · 원인 미확인).
SHOT_P_REAL = 3.0252          # 스케치의 실제 발 간격(s) — 입력 2 가 있는 2026-11-14 녹음 둘에서 파일 간격 3.2899 s ÷ 시간 비 1.0875
                               # 구간 상수(LOOK · v2 의 WINDOWS)가 모두 그 눈금이라, 늘어나지 않은 녹음은 읽을 때 같은 비로 늘린다
LOOK = (1.3, 5.0)              # ms(파일 시간) — 평균 파형을 보는 구간. 맞춤 구간(0.6–5.2)의 가장자리를 뺐다
RAIL, NEG_RAIL = 0.90, -0.68   # 펄스 동안 입력 1 이 이 밖으로 나가면 포화 근처 — 그 발은 쓰지 않는다
WILD = 4.0                     # 나머지의 크기가 발들 중앙값의 이 배를 넘으면 움직임 등으로 보고 쓰지 않는다
SHOT_R = 0.5                   # 이보다 r 이 큰 발을 「같은 파형이 있는 발」로 센다
SHOT_HALF = 0.5                # 반응 있음은 「같은 파형이 있는 발」이 쓴 발의 이 비율 이상이어야 한다(judge)
REFINE = 0.35                  # ms — 포락선으로 낸 지연 근처에서 파형으로 다시 맞추는 폭
N_BOOT = 1000
IN = (V.T > LOOK[0]) & (V.T < LOOK[1])
# 2026-11-04 스케치(자극기/stsy_stim.ino)의 세기 순서와 무부하 전압 — 스케치를 바꾸면 여기도 바꾼다
SEQ = [2, 8, 3, 8, 4, 8, 5, 8, 6, 8] * 3
VOLT = {1: 0.41, 2: 0.81, 3: 1.84, 4: 2.25, 5: 2.66, 6: 3.69, 7: 4.09, 8: 4.50}
TOP = 8
MATCH_LAG = 0.3                # ms — 약한 세기는 흥분 지연이 길 수 있어 발화 모양을 이만큼 옮겨 가며 맞춘다
rng = np.random.default_rng(0)
MONO = False                   # --mono — 자극 시점을 입력 1 에서 찾는다
LADDER = False                 # --ladder — 모노에서 첫 발이 빠졌을 때 번호를 세기 순서로 맞춘다
EDGE_K = 8                     # 모노 — 계단이 입력 1 의 샘플 간 변화(잡음) 표준편차의 이 배를 넘어야 후보
WIDTH_MS = (4.6, 6.0)          # 모노 — 두 계단 사이(파일 ms). 5 ms 펄스가 늘어난 녹음(5.45)과 안 늘어난 녹음(5.0)을 모두 덮는다
GAP_S = 3.0                    # 모노 겹치기 — 스케치의 발 간격(GAP_MS) · 파일 시간은 이 값 × 시간 비
FOLD_MIN = 20                  # 모노 겹치기 — 접은 점수가 잡음(중앙값 기준 퍼짐)의 이 배를 넘어야 자극 위상으로 믿는다
SHOT_KEEP = 0.3                # 모노 겹치기 — 앞뒤의 빈 자리를 버리는 기준(쏜 발 점수의 이 배)
FOLD = False                   # --fold — 겹치기로 자극 시점을 찾는다
STEP_REL = 0.1                # 모노 — 가장 뚜렷한 10짝의 중앙값의 이 비율보다 작은 짝은 버린다(약한 세기 최소 ≈ 0.18 배)
PERIOD_TOL = 0.12              # s — 다른 발과 「발 간격 ± 이 값」만큼 떨어진 짝만 진짜 발. 녹음 끊김(약 63 ms)을 덮는다


def time_scale(stim, on):
    """자극 펄스의 반높이 폭 ÷ 스케치의 폭 = 파일 시간 ÷ 실제 시간."""
    w = []
    for a in on:
        s = stim[a - V.ms(1):a + V.ms(PULSE_US / 1000 * 1.5)]
        h = np.median(stim[a + V.ms(0.3):a + V.ms(0.9)])
        up = np.where(s > h / 2)[0]
        end = up[0] + np.argmax(s[up[0]:] <= h / 2)
        w.append((end - up[0]) / V.FS * 1e6)
    return np.median(w) / PULSE_US


def held(y, i, jump):
    """i → i+1 의 뜀이 계단인가 — 뛴 뒤의 높이가 그대로 남아 있어야 한다(바늘 · 출렁임은 곧 돌아온다)."""
    after = np.median(y[i + 12:i + 36]) - np.median(y[i - 30:i - 6])   # 녹음 장치의 거름이 모서리를 몇 샘플 퍼뜨리고 출렁이게 해서 조금 떨어져 잰다
    return after / jump > 0.5


def ladder_offset(num, step):
    """--ladder 녹음에서 첫 발을 못 찾았으면 번호를 민다(7절 5)."""
    if True:                                              # 첫 발(가장 약한 세기)이 빠졌으면 번호가 밀린다 — 계단 크기 비가 순서표와 가장 맞는 자리로
        def misfit(o):                                      # 모든 발의 계단 크기 순서가 순서표의 전압 순서와 맞는 정도(순위 상관) — 포화로 위가 눌려도
            n = num + o                                     # 순서는 남고, 튀는 발 하나에 덜 휘둘린다. 최대 발을 넣어야 홀짝(최대 · 약한)이 갈린다 —
            if n[-1] > len(SEQ): return np.inf              # 약한 발만 보면 계단이 잡음만 한 녹음(2026-11-16 100mg2_2)에서 한 칸 밀린 번호를 골랐다
            lv = np.array([SEQ[i - 1] for i in n])
            if len(set(lv)) < 3: return np.inf
            return -stats.spearmanr(step, [VOLT[v] for v in lv])[0]
        fits = [misfit(o) for o in range(10)]
        best = int(np.argmin(fits))
        if fits[0] <= fits[best] + 0.1: best = 0            # 거의 같으면 빠진 발이 없다고 본다
        if best: print(f'  ※ 첫 {best}발을 못 찾았다 — 번호를 {best} 만큼 뒤로 붙인다')
        num = num + best
    return num


def mono_shots(raw):
    """입력 1 만으로 펄스를 찾는다(7절). 돌려주는 것 — 시작 샘플들 · 시간 비 · 발 번호들 · 앞 계단 크기들."""
    y = signal.medfilt(raw, V.MEDIAN)
    d = np.diff(y)
    sd = 1.4826 * np.median(np.abs(d - np.median(d)))
    pk, _ = signal.find_peaks(np.abs(d), height=EDGE_K * sd, distance=V.ms(0.5))
    cand = []
    for i in pk:
        j = pk[(pk >= i + V.ms(WIDTH_MS[0])) & (pk <= i + V.ms(WIDTH_MS[1]))]
        j = j[np.sign(d[j]) == -np.sign(d[i])]
        if len(j):
            jj = j[np.argmax(np.abs(d[j]))]
            if held(y, i, d[i]) and held(y, jj, d[jj]):
                cand.append((min(abs(d[i]), abs(d[jj])), i + 1, jj + 1))
    if not cand:
        sys.exit('입력 1 에서 펄스 모서리를 찾지 못했다 — 이 녹음은 --mono 로 읽을 수 없다')
    top = np.sort([c[0] for c in cand])[::-1][:10]
    cand = [c for c in cand if c[0] >= STEP_REL * np.median(top)]   # 진짜 발끼리는 크기가 비슷하고 잡음보다 수십 배 크다
    shots = []                                              # 0.5 s 안의 후보는 한 발 — 가장 뚜렷한 짝을 남긴다
    for c in sorted(cand, key=lambda c: c[1]):
        if shots and c[1] - shots[-1][1] < V.ms(500):
            if c[0] > shots[-1][0]: shots[-1] = c
        else: shots.append(c)
    t = np.array([c[1] for c in shots]) / V.FS
    pair = np.abs(t[:, None] - t[None, :])
    gaps = pair[(pair > 1) & (pair < 12)]
    if not len(gaps):
        sys.exit('입력 1 에서 간격이 맞는 펄스를 찾지 못했다 — 이 녹음은 --mono 로 읽을 수 없다')
    hist, edges = np.histogram(gaps, bins=np.arange(1, 12.05, 0.05))
    period = edges[np.argmax(hist)] + 0.025                 # 발 간격 — 가장 흔한 간격(3 s × 시간 비 등)
    regular = [c for c, row in zip(shots, pair) if np.any(np.abs(row - period) < PERIOD_TOL)]
    if len(regular) >= 0.85 * len(shots):                   # 스케치가 일정한 간격으로 쏜 녹음 — 간격이 안 맞는 짝은 버린다
        shots = regular
    else:                                                   # 버튼을 손으로 눌러 간격이 들쭉날쭉한 녹음(10월) — 간격으로 거르지 않는다
        period = np.inf
        print('  ※ 발 간격이 일정하지 않다 — 간격으로 거르지 않고 번호는 차례대로 붙인다')
    if len(shots) < 3:
        sys.exit('입력 1 에서 펄스를 3발 넘게 찾지 못했다 — 이 녹음은 --mono 로 읽을 수 없다')
    on = np.array([c[1] for c in shots])
    k = np.median([(c[2] - c[1]) / V.FS * 1e6 for c in shots]) / PULSE_US
    step = np.array([abs(np.median(raw[a + V.ms(0.3):a + V.ms(0.9)]) - np.median(raw[a - V.ms(2):a - V.ms(0.2)])) for a in on])
    num = [1]                                               # 간격이 발 간격의 두 배쯤이면 그 사이 한 발을 못 찾은 것 — 번호를 건너뛴다
    for g in np.diff(on) / V.FS:
        m = g / period
        num.append(num[-1] + (int(round(m)) if np.isfinite(period) and abs(m - round(m)) < PERIOD_TOL / period and round(m) >= 1 else 1))
    num = np.array(num)
    if LADDER: num = ladder_offset(num, step)
    return on, k, num, step


def mono_fold_shots(raw):
    """발마다는 아티팩트가 잡음에 묻힐 때(지렁이 · 이득 1 배) — 스케치의 발 간격이 일정하다는 것만 써서 자극 시점을 찾는다(7절 「겹치기」).
    ① 발 간격 P(파일 샘플)와 위상을 바꿔 가며 「켜짐 계단 − 5.45 ms 뒤 꺼짐 계단」 점수를 P 마다 접어 더하고 가장 큰 자리를 고른다.
    ② 그 자리의 평균 파형에서 켜짐 · 꺼짐 모서리를 샘플 단위로 정하고(시간 비 = 두 모서리 사이 ÷ 5 ms),
    ③ 발마다 예측 자리 ±80 ms 안에서 그 평균 모서리 모양과 가장 닮은 자리로 맞춘다(녹음이 약 63 ms 끊겨도 따라간다).
    돌려주는 것은 mono_shots 와 같다. 접은 점수가 잡음의 FOLD_MIN 배가 안 되면 None."""
    z = signal.sosfiltfilt(signal.butter(2, 200, 'high', fs=V.FS, output='sos'), raw)
    d = np.diff(signal.medfilt(z, V.MEDIAN))
    best = (0, None, None)
    # 펄스 폭 — 파일 시간이 늘어난 녹음(× 1.09), 안 늘어난 녹음(× 1.0), 줄어든 녹음(× 0.92 · 2026-11-16 다른 노트북 일부)을 다 본다
    for scale in (OLD_SCALE, 1.0, 1 / OLD_SCALE):
        L = V.ms(PULSE_US / 1000 * scale)
        sc = np.abs(d[:-L] - d[L:])
        lo, hi = int(GAP_S * 0.88 * V.FS), int(GAP_S * 1.15 * V.FS)       # 발 간격 후보 — 파일 시간이 실제의 0.88–1.15 배
        spec = np.fft.rfft(sc - sc.mean(), 2 ** int(np.ceil(np.log2(2 * len(sc)))))
        ac = np.fft.irfft(np.abs(spec) ** 2)[:hi + 1]                          # 자기상관 — 발 간격에서 봉우리
        P0 = lo + int(np.argmax(ac[lo:hi + 1]))
        for P in range(P0 - 40, P0 + 41):
            m = len(sc) // P
            if m < 3: return None
            f = sc[:m * P].reshape(m, P).sum(0)
            z_ = (f.max() - np.median(f)) / (1.4826 * np.median(np.abs(f - np.median(f))))
            if z_ > best[0]: best = (z_, P, int(np.argmax(f)))
    zscore, P, ph = best
    if zscore < FOLD_MIN: return None
    W0, W1 = V.ms(1), V.ms(8)
    starts = [ph + n * P for n in range(-1, len(raw) // P + 1) if ph + n * P - W0 >= 0 and ph + n * P + W1 < len(raw)]
    avg = np.mean([raw[a - W0:a + W1] - np.median(raw[a - W0:a]) for a in starts], axis=0)
    da = np.diff(avg)
    on_i = W0 - V.ms(0.6) + int(np.argmax(np.abs(da[W0 - V.ms(0.6):W0 + V.ms(0.6)]))) + 1   # 켜짐 모서리(평균 파형 안 · 접은 자리 ±0.6 ms)
    off_i = on_i + V.ms(4.6) + int(np.argmax(np.abs(da[on_i + V.ms(4.6):on_i + V.ms(6.0)]))) + 1
    k = (off_i - on_i) / V.FS * 1e6 / PULSE_US
    kP = P / V.FS / SHOT_P_REAL                                                 # 발 간격으로 잰 시간 비 — 3 s 를 재므로 5 ms 펄스 폭보다 정확하다
    # 접기가 됐다는 것이 스케치의 일정한 발 간격으로 쐈다는 뜻이라 발 간격 쪽을 늘 쓴다. 펄스 폭이 3 % 넘게 어긋나면 꺼짐 모서리를
    # 잘못 잡은 것이다(2026-11-23 600 2 · 탄산칼슘 1 — 펄스 폭 ×1.18 · ×1.13 · 발 간격 ×1.087) — 꺼짐 모서리를 발 간격 비로 다시 놓는다.
    if abs(kP / k - 1) < 0.03:
        print(f'  ※ 시간 비 — 펄스 폭 ×{k:.3f} · 발 간격 ×{kP:.4f} → 발 간격 쪽을 쓴다')
    else:
        print(f'  ※ 시간 비 — 펄스 폭 ×{k:.3f} 가 발 간격 ×{kP:.4f} 와 3 % 넘게 다르다 — 꺼짐 모서리를 잘못 잡은 것으로 보고 발 간격 쪽을 쓴다')
        off_i = on_i + int(round(PULSE_US / 1e6 * kP * V.FS))
    k = kP
    tpl = da[on_i - V.ms(0.3):off_i + V.ms(0.3)]; tpl = tpl - tpl.mean()
    o0 = on_i - V.ms(0.3)                                                       # 본 모양의 시작 = 켜짐 모서리 0.3 ms 앞
    on, score = [], []
    a = ph - W0 + on_i
    while a - P > W0: a -= P
    while a + V.ms(10) < len(raw):
        lo = max(a - V.ms(80), V.ms(1)); hi = min(a + V.ms(80), len(raw) - len(tpl) - V.ms(1))
        seg = np.diff(raw[lo - (on_i - o0) - 1:hi - (on_i - o0) + len(tpl)])
        c = np.correlate(seg - seg.mean(), tpl, 'valid')
        j = int(np.argmax(np.abs(c)))
        b = lo + j
        on.append(b); score.append(abs(c[j]))
        a = b + P
    on, score = np.array(on), np.array(score)
    # 버튼을 누르기 전 · 다 쏜 뒤의 「빈 자리」는 점수가 낮다 — 쏜 발들의 점수 중앙값의 SHOT_KEEP 배가 안 되는 앞뒤 자리를 버린다
    good = score >= SHOT_KEEP * np.median(np.sort(score)[len(score) // 2:])
    if good.any():
        i0, i1 = np.where(good)[0][[0, -1]]
        on, score = on[i0:i1 + 1], score[i0:i1 + 1]
    step = np.array([abs(np.median(raw[a + V.ms(0.3):a + V.ms(0.9)]) - np.median(raw[a - V.ms(2):a - V.ms(0.2)])) for a in on])
    num = np.arange(1, len(on) + 1)
    if LADDER: num = ladder_offset(num, step)
    print(f'  ※ 발마다 펄스가 잡음에 묻혀 있어 발 간격 {P / V.FS:.4f} s 로 접어 자극 시점을 찾았다(접은 점수 잡음의 {zscore:.0f} 배 · {len(on)}발)')
    return on, k, num, step


def find_shots(x):
    if MONO:
        got = mono_fold_shots(x[:, 0]) if FOLD else None
        if got is not None: return got
        return mono_shots(x[:, 0])
    on = V.onsets(x[:, 1])
    if len(on) < 3:
        sys.exit('입력 2 에 펄스가 없다 — 자극기를 M-Track 에 잇지 않은 녹음이면 --mono 를 붙인다')
    return on, time_scale(x[:, 1], on), np.arange(1, len(on) + 1), \
        np.array([np.median(x[a + V.ms(0.3):a + V.ms(0.9), 1]) for a in on])


def residuals(rec, starts):
    """발마다 v2 의 20가지 나머지의 중앙값(격자 V.T)."""
    return np.array([np.nanmedian([V.residual(rec, a, d, lo, hi) for d in V.DEGREES for lo, hi in V.WINDOWS], axis=0)
                     for a in starts])


def consistency(e):
    """발마다 「나머지 발들의 평균」과의 상관 r."""
    return np.array([np.corrcoef(e[i][IN], np.nanmean(np.delete(e, i, 0), axis=0)[IN])[0, 1] for i in range(len(e))])


def centroid(m, floor):
    """파형 크기의 제곱에서 잡음 몫(floor)을 빼고 낸 무게중심 시점(파일 ms)."""
    w = np.clip(m[IN] ** 2 - floor, 0, None)
    return np.sum(V.T[IN] * w) / np.sum(w) if w.sum() > 0 else np.nan


def analyse(path, pick=None):
    """pick — 쓸 발 번호의 집합(없으면 전부). 한 녹음에 조건이 둘 섞였을 때 나눠 본다."""
    x = V.read_flac(path)
    on, k, num, h2 = find_shots(x)
    if abs(k - OLD_SCALE) > 0.04:  # 시간 비가 옛 녹음(× 1.088)과 다른 녹음 — 옛 녹음과 같은 눈금으로 늘리거나 줄여 같은 계산을 한다
        from fractions import Fraction
        fr = Fraction(OLD_SCALE / k).limit_denominator(400)        # 구간 상수(LOOK · WINDOWS)가 × 1.088 눈금이다
        x = signal.resample_poly(x, fr.numerator, fr.denominator, axis=0)
        k0 = k
        on, k, num, h2 = find_shots(x)
        print(f'{os.path.basename(path)}: 시간 비 ×{k0:.3f} 녹음이다 — {fr.numerator}/{fr.denominator} 배로 바꿔 ×{k:.3f} 눈금에서 본다(결과는 실제 ms)')
    rec = signal.medfilt(x[:, 0], V.MEDIAN)
    shots = []
    for n, a, hh in zip(num, on, h2):
        seg = x[a + V.ms(0.6):a + V.ms(5.3), 0]
        why = ('고른 범위 밖' if pick and n not in pick else
               '잘림' if np.abs(x[a:a + V.ms(5.5), 0]).max() > V.CLIP else
               f'포화 근처(최대 {seg.max():+.2f})' if seg.max() > RAIL else
               f'포화 근처(최소 {seg.min():+.2f})' if seg.min() < NEG_RAIL else '')
        base = np.median(x[a - V.ms(20):a - V.ms(2), 0])
        shots.append(dict(n=int(n), a=a, why=why, art=rec[a + V.ms(3)] - base, h2=hh))
    use = [s for s in shots if not s['why']]
    if use:
        e = residuals(rec, [s['a'] for s in use])
        size = np.sqrt(np.nanmean(e[:, IN] ** 2, axis=1))
        for s, z in zip(use, size):
            if z > WILD * np.median(size): s['why'] = f'나머지가 너무 큼({z / np.median(size):.0f}배)'
        keep = [i for i, s in enumerate(use) if not s['why']]
        use = [use[i] for i in keep]; e = e[keep]
    out = dict(path=path, k=k, shots=shots, use=use, rec=rec, e_use=e if use else None)
    if len(use) < 3:
        return out
    r = consistency(e)
    for s, ri in zip(use, r): s['r'] = ri
    # 자극 전 구간 — 발마다 같은 거리만큼 앞(80–1000 ms)에서 같은 계산. 앞이 1 s 가 안 되는 발은 뺀다
    early = [s['a'] for s in use if s['a'] > V.ms(V.NULL_FROM + 10)]
    null_r, null_floor, null_m = [np.nan], [0.0], []
    if len(early) >= 3:
        null_r, null_floor = [], []
        for f in np.linspace(V.NULL_TO, V.NULL_FROM, V.NULL_N // 2):
            en = residuals(rec, [a - V.ms(f) for a in early])
            null_m.append(np.nanmean(en, axis=0))                                  # 자극 전 구간의 평균 파형 — find_components 의 잡음
            null_r.append(consistency(en).mean()); null_floor.append(np.nanmean(np.nanmean(en, axis=0)[IN] ** 2))
    out['nulls'] = np.nan_to_num(np.array(null_m))
    m = np.nanmean(e, axis=0)
    floor = np.mean(null_floor)
    boot = np.array([centroid(np.nanmean(e[rng.integers(0, len(e), len(e))], axis=0), floor) for _ in range(N_BOOT)])
    out.update(e=e, m=m, se=np.nanstd(e, axis=0) / np.sqrt(len(e)), rbar=r.mean(), null_r=np.array(null_r),
               floor=floor, c=centroid(m, floor), c_ci=np.nanpercentile(boot, [2.5, 97.5]))
    return out


def baseline(path, pick=None):
    """대조(키친타월 · 거즈) 녹음. 경로가 - 면 대조 없이 간다 — 빈 dict."""
    return {} if path in ('-', '없음') else analyse(path, pick)


def judge(w, g):
    """반응 있음 = r̄ 이 자극 전 구간의 r̄ 들과 거즈의 r̄ 보다 모두 크고, 같은 파형이 있는 발(r > SHOT_R)이 절반 이상.
    r̄ 만 보면 아티팩트를 빼고 남은 찌꺼기가 발마다 같아도 넘는다 — 10-25 거즈(r̄ +0.15 > 자극 전 +0.05 · 0/20발),
    2026-11-16 800mg1_2 · 800mg2_2(그림에 반응 없음 · 2/10 · 2/15발). 반응이 뚜렷한 녹음은 10/14 이상이었다."""
    if 'rbar' not in w or np.isnan(w['null_r']).all(): return False
    many = sum(s['r'] > SHOT_R for s in w['use'])
    return w['rbar'] > np.nanmax(w['null_r']) and w['rbar'] > g.get('rbar', -1) and many >= SHOT_HALF * len(w['use'])


def report(w, g, dist):
    if not w: return                      # 대조 없음
    name = os.path.basename(w['path'])
    print(f'{name}\n  시간 비(펄스 폭) ×{w["k"]:.3f} — 아래 「실제」는 파일 시간 ÷ 이 값')
    for s in w['shots']:
        if s['why'] == '고른 범위 밖': continue
        tail = f'제외 — {s["why"]}' if s['why'] else (f'r {s["r"]:+.2f}' if 'r' in s else '')
        print(f'  {s["n"]:2d}  아티팩트 {s["art"]:+.3f}  {"앞 계단" if MONO else "자극 높이"} {s["h2"]:.3f}  {tail}')
    if 'rbar' not in w:
        print(f'  쓸 수 있는 발 {len(w["use"])} — 3발이 안 돼 판정하지 않는다\n'); return
    many = sum(s['r'] > SHOT_R for s in w['use'])
    if g is None:  # 거즈 — 판정하지 않고 지렁이 판정의 기준으로만 쓴다
        print(f'  쓴 발 {len(w["use"])} · r̄ {w["rbar"]:+.2f}(자극 전 구간 r̄ 최대 {np.nanmax(w["null_r"]):+.2f}) — 지렁이 r̄ 이 넘어야 하는 기준\n')
        return
    gtxt = f'거즈 r̄ {g.get("rbar", np.nan):+.2f}' if g else '대조 녹음 없음'
    print(f'  쓴 발 {len(w["use"])} · r̄ {w["rbar"]:+.2f} | 자극 전 구간 r̄ 최대 {np.nanmax(w["null_r"]):+.2f} · {gtxt}'
          f' → {"반응 있음" if judge(w, g) else "반응 없음(판정 기준 미달)"} · r > {SHOT_R} 인 발 {many}/{len(w["use"])}')
    if judge(w, g):
        m = w['m']; c, (c0, c1), k = w['c'], w['c_ci'], w['k']
        lo_t = V.T[IN][np.argmin(m[IN])] / k; hi_t = V.T[IN][np.argmax(m[IN])] / k
        print(f'  평균 파형 p-p {np.ptp(m[IN]) * 1e4:.2f} ×1e-4 · 가장 낮은 점 {lo_t:.2f} · 가장 높은 점 {hi_t:.2f} ms(실제)')
        print(f'  무게중심 {c:.2f} ms(파일, 95 % {c0:.2f}–{c1:.2f}) → 실제 {c / k:.2f} ms ({c0 / k:.2f}–{c1 / k:.2f})'
              f' → {dist:g} mm ÷ 실제 = {dist / (c / k):.1f} m/s ({dist / (c1 / k):.1f}–{dist / (c0 / k):.1f}, 흥분 지연 포함)')
    print()


def on_real_grid(w, grid, lo, hi):
    """평균 파형을 실제 시간 격자로 옮긴다. lo–hi 밖은 0 이고, 가장자리는 부드럽게 줄인다(포락선이 가장자리에서 튀지 않게)."""
    y = np.interp(grid, V.T[IN] / w['k'], np.nan_to_num(w['m'][IN]), left=0, right=0)
    inside = (grid >= lo) & (grid <= hi)
    y[~inside] = 0
    y[inside] *= signal.windows.tukey(inside.sum(), 0.2)
    return y


def envelope(y):
    return np.abs(signal.hilbert(y - y.mean()))


def shift(a, b, step):
    """b 를 a 에 맞추는 지연(ms) — 포락선으로 대략, 그 근처에서 파형(부호 둘 다)으로 정밀하게. + 면 b 가 늦다."""
    lags = np.arange(-int(1.2 / step), int(1.2 / step) + 1)
    ea, eb = envelope(a), envelope(b)
    ce = [np.corrcoef(ea, np.roll(eb, -L))[0, 1] for L in lags]
    coarse = lags[int(np.argmax(ce))] * step
    best = (-2, 0.0, 1)
    for L in lags:
        if abs(L * step - coarse) > REFINE: continue
        for sgn in (1, -1):
            c = np.corrcoef(a, sgn * np.roll(b, -L))[0, 1]
            if c > best[0]: best = (c, L * step, sgn)
    return coarse, best


def compare(pre, post):
    step = 1000 / V.FS
    lo = max(LOOK[0] / pre['k'], LOOK[0] / post['k']); hi = min(LOOK[1] / pre['k'], LOOK[1] / post['k'])
    grid = np.arange(lo - 1.5, hi + 1.5, step)                 # 양쪽 1.5 ms 는 0 — 옮겨도 끝이 반대쪽으로 넘어오지 않게
    a, b = on_real_grid(pre, grid, lo, hi), on_real_grid(post, grid, lo, hi)
    coarse, (c, d, sgn) = shift(a, b, step)
    boot = []
    for _ in range(300):
        p2 = dict(pre, m=np.nanmean(pre['e'][rng.integers(0, len(pre['e']), len(pre['e']))], axis=0))
        q2 = dict(post, m=np.nanmean(post['e'][rng.integers(0, len(post['e']), len(post['e']))], axis=0))
        boot.append(shift(on_real_grid(p2, grid, lo, hi), on_real_grid(q2, grid, lo, hi), step)[1][1])
    d0, d1 = np.percentile(boot, [2.5, 97.5])
    base = pre['c'] / pre['k']
    print(f'노출 전 → 후 지연 {d:+.2f} ms(실제, 95 % {d0:+.2f} – {d1:+.2f}) · 포락선으로는 {coarse:+.2f} · '
          f'파형 상관 {c:+.2f} · 부호 {"같음" if sgn > 0 else "뒤집힘"}')
    print(f'  노출 전 무게중심 {base:.2f} ms(실제) 기준 {d / base * 100:+.0f} % (95 % {d0 / base * 100:+.0f} – {d1 / base * 100:+.0f} %)')
    if post['c'] / post['k'] + 0.6 > LOOK[1] / post['k']:
        print('  ※ 노출 후 파형의 끝이 보는 구간 끝(펄스 끝 직전)에 걸린다 — 지연이 실제보다 작게 나올 수 있다')
    if c < 0.5:
        print('  ※ 파형 상관이 0.5 미만 — 모양이 달라 지연을 믿기 어렵다')
    return grid, a, b, d, sgn


def korean_font():
    """있는 한글 글꼴 하나를 고른다(없으면 기본 글꼴 — 그림 속 한글이 네모로 나올 수 있다)."""
    from matplotlib import font_manager
    names = {f.name for f in font_manager.fontManager.ttflist}
    for n in ('Noto Sans CJK KR', 'NanumGothic', 'Malgun Gothic', 'AppleGothic', 'Noto Sans KR', 'AppleSDGothicNeo'):
        if n in names: return n
    return 'DejaVu Sans'


def figure(path, ws, labels, judged, cmp=None):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.family': korean_font(), 'font.size': 9, 'axes.unicode_minus': False})
    n = len(ws) + (1 if cmp else 0)
    fig, axs = plt.subplots(2, n, figsize=(5 * n, 8), gridspec_kw={'height_ratios': [3, 1.3]}, squeeze=False)
    for j, (w, lab, ok) in enumerate(zip(ws, labels, judged)):
        ax, bx = axs[0, j], axs[1, j]
        ax.set_title(lab, fontsize=9)
        if 'e' not in w:
            ax.text(0.5, 0.5, '쓸 수 있는 발이 3발 미만', transform=ax.transAxes, ha='center'); continue
        sc = 4 * np.nanstd(w['e'][:, IN]) * 1e4
        for i, (s, ei) in enumerate(zip(w['use'], w['e'])):
            ax.plot(V.T[IN] / w['k'], ei[IN] * 1e4 - i * sc, color='#2a78d6' if s['r'] > SHOT_R else '#8a8a86', lw=0.7)
            ax.text(LOOK[0] / w['k'] - 0.05, -i * sc, f'{s["n"]}  r {s["r"]:+.1f}', fontsize=7, ha='right', va='center')
        m, se, t = w['m'][IN] * 1e4, w['se'][IN] * 1e4, V.T[IN] / w['k']
        bx.fill_between(t, m - 2 * se, m + 2 * se, color='#e6e6e3')
        bx.plot(t, m, color='#222222', lw=1)
        if ok:      # 반응이 있다고 판정한 녹음에만 시점을 긋는다
            bx.axvline(w['c'] / w['k'], color='#eb6834', lw=1)
            bx.text(w['c'] / w['k'], bx.get_ylim()[1], f' 무게중심 {w["c"] / w["k"]:.2f} ms', color='#eb6834', fontsize=8, va='top')
        for a_ in (ax, bx): a_.set_xlim(LOOK[0] / w['k'] - 0.45, LOOK[1] / w['k'])
        ax.set_yticks([]); bx.set_xlabel('자극 시작 뒤 실제 시간 (ms)'); bx.set_ylabel('평균 나머지 (×1e-4)')
    if cmp:
        grid, a, b, d, sgn = cmp
        na, nb = a / np.abs(a).max(), b / np.abs(b).max()        # 노브가 다를 수 있어 크기는 각자 1 로 맞춘다
        cx = axs[0, -1]; cx.set_title(f'노출 전(검정) · 후(주황) — 후를 {-d:+.2f} ms 옮기고 부호 {"그대로" if sgn > 0 else "뒤집어"} 겹침', fontsize=9)
        cx.plot(grid, na, color='#222222'); cx.plot(grid - d, sgn * nb, color='#eb6834')
        axs[1, -1].plot(grid, na, color='#222222', lw=0.8); axs[1, -1].plot(grid, nb, color='#eb6834', lw=0.8)
        axs[1, -1].set_xlabel('실제 시간 (ms) — 옮기기 전')
        for a_ in axs[:, -1]: a_.set_xlim(grid[0] + 1.5, grid[-1] - 1.5)
    plt.tight_layout(); plt.savefig(path, dpi=110)
    print(f'그림 → {path}')


def shots_of(level):
    return {n for n, lv in enumerate(SEQ, 1) if lv == level}


def match(e, tpl):
    """발마다 발화 모양(tpl)을 ±MATCH_LAG 안에서 같은 부호로 옮겨 가며 낸 가장 큰 상관과, 그때의 크기 비(tpl = 1)."""
    L = int(round(MATCH_LAG * V.FS / 1000))
    t_in = np.nan_to_num(tpl)
    out = []
    for ei in e:
        y = np.nan_to_num(ei[IN]); best = (-2.0, 0.0)
        for s in range(-L, L + 1):
            t = np.roll(t_in, s)[IN]
            c = np.corrcoef(y, t)[0, 1]
            if c > best[0]: best = (c, np.dot(y, t) / np.dot(t, t))
        out.append(best)
    return np.array(out).reshape(-1, 2)


def ladder_table(wpath, gpath, top):
    """약한 세기마다 발화 모양과 닮은 정도 → 반응 여부 → 역치."""
    tpl = top['m']
    h_top = np.median([s['h2'] for s in top['use']])
    src = '입력 1 앞 계단 비(모노 — 아티팩트라 전압 비와 어긋날 수 있다)' if MONO else '입력 2 비는 실제 비'
    print(f'세기별 — 최대 세기({VOLT[TOP]:.2f} V) 평균 파형과 닮은 정도. 전압은 4.5 V · 무부하 계산값, {src}')
    print(f'  세기  무부하 V  {"계단 비" if MONO else "입력2 비"}(계산)  쓴 발  닮음 평균  자극 전 최대  거즈  크기 비  판정')
    rows = {}
    for lv in sorted(set(SEQ) - {TOP}):
        w, g = analyse(wpath, shots_of(lv)), baseline(gpath, shots_of(lv))
        ratio = np.median([s['h2'] for s in w['shots'] if s['n'] in shots_of(lv)]) / h_top
        if w['e_use'] is None or not len(w['use']):
            print(f'  {lv:3d}   {VOLT[lv]:5.2f}    {ratio:.2f}({VOLT[lv] / VOLT[TOP]:.2f})      0    — 쓸 발 없음'); continue
        sc = match(w['e_use'], tpl)
        nulls = [match(residuals(w['rec'], [s['a'] - V.ms(f) for s in w['use']]), tpl)[:, 0].mean()
                 for f in np.linspace(V.NULL_TO, V.NULL_FROM, V.NULL_N // 2)]
        gs = match(g['e_use'], tpl)[:, 0].mean() if g and g['e_use'] is not None and len(g['use']) else np.nan
        yes = sc[:, 0].mean() > max(nulls) and not (sc[:, 0].mean() <= gs)
        rows[lv] = yes
        warn = f'  ※ {"계단" if MONO else "입력 2"} 비가 순서표와 다르다' if abs(ratio - VOLT[lv] / VOLT[TOP]) > 0.08 else ''
        print(f'  {lv:3d}   {VOLT[lv]:5.2f}    {ratio:.2f}({VOLT[lv] / VOLT[TOP]:.2f})     {len(w["use"]):2d}    {sc[:, 0].mean():+.2f}'
              f'       {max(nulls):+.2f}      {gs:+.2f}   {sc[:, 1].mean():5.2f}   {"반응" if yes else "-"}{warn}')
    low = [lv for lv in sorted(rows) if all(rows[u] for u in rows if u >= lv)]
    if low:
        print(f'→ 역치: 세기 {low[0]}({VOLT[low[0]]:.2f} V 무부하) — 그보다 센 세기는 모두 반응했다')
    else:
        print(f'→ 역치: 약한 세기는 모두 반응이 없거나 들쭉날쭉하다 — {VOLT[max(rows)]:.2f} V 와 {VOLT[TOP]:.2f} V 사이')
    print()


def ladder(wpath, gpath, dist):
    top_w, top_g = analyse(wpath, shots_of(TOP)), baseline(gpath, shots_of(TOP))
    print(f'속도 — 최대 세기 발({sorted(shots_of(TOP))[0]} · {sorted(shots_of(TOP))[1]} · … 번)만 쓴다\n')
    report(top_g, None, dist)
    report(top_w, top_g, dist)
    top_w['ok'] = judge(top_w, top_g)
    if not top_w['ok']:
        print('최대 세기에서 반응이 없어 역치를 내지 않는다'); return top_w
    ladder_table(wpath, gpath, top_w)
    return top_w


def main():
    args = sys.argv[1:]
    png, pick = None, None
    if '--png' in args:
        i = args.index('--png'); png = args[i + 1]; del args[i:i + 2]
    if '--shots' in args:                                   # 예: --shots 1-10 — 지렁이 녹음(들)에서 쓸 발
        i = args.index('--shots'); lo, hi = map(int, args[i + 1].split('-')); pick = set(range(lo, hi + 1)); del args[i:i + 2]
    global MONO, LADDER, FOLD
    if '--fold' in args:
        args.remove('--fold'); FOLD = True
        if '--mono' not in args: args.append('--mono')
    if '--mono' in args:
        args.remove('--mono'); MONO = True
        print('모노 — 자극 시점을 입력 1 의 펄스 아티팩트로 찾는다\n')
    use_ladder = '--ladder' in args
    LADDER = use_ladder
    if use_ladder:
        args.remove('--ladder'); pick = shots_of(TOP)
    if '--look' in args:                                    # 예: --look 2.6-5.0 — 보는 구간(파일 ms)을 바꾼다
        global LOOK, IN
        i = args.index('--look'); LOOK = tuple(map(float, args[i + 1].split('-'))); del args[i:i + 2]
        IN = (V.T > LOOK[0]) & (V.T < LOOK[1])
        print(f'보는 구간 {LOOK[0]:.2f}–{LOOK[1]:.2f} ms(파일)\n')
    if args and args[0] == '--compare':
        pre, gpre, post, gpost = analyse(args[1], pick), baseline(args[2]), analyse(args[3], pick), baseline(args[4])
        dist = float(args[5]) if len(args) > 5 else 50.0
        for w, g in ((pre, gpre), (post, gpost)): report(g, None, dist); report(w, g, dist)
        if not (judge(pre, gpre) and judge(post, gpost)):
            print('둘 중 하나에 반응이 없어 지연을 재지 않는다'); return
        cmp = compare(pre, post)
        if use_ladder:
            print('\n노출 전'); ladder_table(args[1], args[2], pre)
            print('노출 후'); ladder_table(args[3], args[4], post)
        if png: figure(png, [pre, post], ['노출 전', '노출 후'], [True, True], cmp)
        return
    dist = float(args[2]) if len(args) > 2 else 50.0
    if use_ladder:
        w = ladder(args[0], args[1], dist)
        if png and 'e' in w: figure(png, [w], [os.path.basename(args[0]) + ' (최대 세기 발)'], [w.get('ok', False)])   # 반응 없음이면 시점 선을 긋지 않는다
        return
    w, g = analyse(args[0], pick), baseline(args[1])
    report(g, None, dist)
    report(w, g, dist)
    if png and g: figure(png, [w, g], [os.path.basename(args[0]), os.path.basename(args[1]) + ' (거즈)'], [judge(w, g), False])
    elif png: figure(png, [w], [os.path.basename(args[0])], [judge(w, g)])


if __name__ == '__main__':
    main()
