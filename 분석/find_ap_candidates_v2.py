"""발화 후보 찾기 v2 — 지렁이 녹음에서 고른 발로 틀을 만들지 않고, 미리 정한 기준 셋으로 발마다 판정한다.

쓰는 법:  python3 분석/find_ap_candidates_v2.py 지렁이.flac 거즈.flac [자극 음극→A 거리 mm, 기본 50]
필요:     numpy · scipy · ffmpeg(FLAC 읽기)
지금은 v3 · 성분 분석이 이 파일의 함수를 불러 쓴다.

원칙
  1. 틀 없음 — 눈으로 고른 발의 평균을 틀로 쓰지 않는다. 어떤 발도 미리 고르지 않는다.
  2. 다항식이 만든 모양인지 가린다 — 차수 · 맞춤 구간을 20가지로 바꿔 골 시점이 그대로인 것만 남긴다.
     다항식으로 매끄러운 곡선을 빼면, 빠지지 않은 나머지가 「차수와 구간이 정하는 물결」로 남는다.
     그 물결은 차수 · 구간을 바꾸면 자리가 옮겨 가고, 녹음에 실제로 있는 파형은 안 옮겨 간다.
  3. 크기 기준을 두 군데서 잰다 — 같은 발의 자극 전 구간(아티팩트 없음 · 그 개체의 잡음)과
     거즈(아티팩트 있음 · 신경 없음)에 똑같은 처리를 해서, 둘 다보다 커야 한다.
  4. 골이 없는 발에서도 골 시점을 지어내지 않는다 — 기준을 통과한 발만 시점을 적는다.
"""
import subprocess, sys
import numpy as np
from scipy import signal

FS = 48000
ms = lambda v: int(round(v * FS / 1000))

STIM_THR = 0.03                # 입력 2 가 이 값을 처음 넘는 샘플 = 자극 시작
STIM_LOW = 0.10                # 약한 발이 섞인 녹음은 입력 2 최대값의 이 비율을 문턱으로 쓴다
MIN_GAP_S = 0.5                # 이보다 가까운 시작은 같은 발
MEDIAN = 7                     # 1샘플 잡음 바늘(약 16 ms 마다) 제거. 발화(약 1 ms = 48샘플)는 남는다
CLIP = 0.98                    # 펄스 동안 입력 1 이 이 값을 넘으면 잘린 발 — 판정하지 않는다
DEGREES = (3, 4, 5, 6, 8)      # 다항식 차수
WINDOWS = ((0.6, 5.2), (1.0, 5.2), (0.6, 4.9), (1.2, 5.0))   # ms — 맞춤 구간(펄스 시작 모서리 뒤 ~ 끝 5.44 ms 전)
LOOK_50 = (2.5, 4.8)           # ms — 50 mm 에서 파형을 보는 구간
TROUGH_50 = (2.8, 4.2)         # ms — 50 mm 에서 골을 찾는 구간. 다른 거리는 거리에 비례해 옮긴다(set_distance)
STABLE_SD = 0.10               # ms — 20가지 설정에서 골 시점 표준편차가 이보다 작아야 한다(거즈는 0.27 이상)
NULL_FROM, NULL_TO, NULL_N = 1000, 80, 40   # ms — 자극 전 1000–80 ms 에서 40 구간. 버튼 누름(자극 24–44 ms 전)을 피한다
NULL_PCT = 95                  # 자극 전 구간의 이 백분위보다 커야 한다
GROUP_GAP_S = 8                # 발 사이가 이보다 길면 다른 묶음(단계)으로 본다 — 절차는 발 사이 5 s · 단계 사이 10 s 쉼


def read_flac(path):
    """열 0 = 입력 1(기록) · 열 1 = 입력 2. 모노로 녹음한 파일은 열 1 을 0 으로 채운다.
    soundfile(pip install soundfile)이 있으면 그것으로, 없으면 ffmpeg 로 읽는다."""
    try:
        import soundfile
        x, fs = soundfile.read(path, dtype='float32', always_2d=True)
        assert fs == FS, f'샘플링 {fs} Hz — 48000 Hz 녹음만 읽는다'
        x = x.astype(float)
    except ImportError:
        ch = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries', 'stream=channels',
                                 '-of', 'csv=p=0', path], capture_output=True, check=True, text=True).stdout.strip())
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-acodec', 'pcm_f32le', '-'],
                             capture_output=True, check=True).stdout
        x = np.frombuffer(raw, dtype='<f4').astype(float).reshape(-1, ch)
    return np.column_stack([x[:, 0], np.zeros(len(x))]) if x.shape[1] == 1 else x[:, :2]


def onsets(stim):
    def find(thr):
        on = np.where((stim[1:] > thr) & (stim[:-1] <= thr))[0] + 1
        return np.array([a for i, a in enumerate(on) if i == 0 or a - on[i - 1] > MIN_GAP_S * FS])
    on, low = find(STIM_THR), find(STIM_LOW * stim.max())
    # 약한 세기의 발은 STIM_THR 을 못 넘는다(2026-11-14 거즈: 최대 0.048 · 가장 약한 발 0.009).
    # 낮은 문턱에서 발이 더 나오면 그쪽을 쓴다 — 세기가 하나뿐인 옛 녹음은 발 수가 같아 그대로다.
    return low if len(low) > len(on) else on


K0 = ms(min(lo for lo, _ in WINDOWS)); K1 = ms(max(hi for _, hi in WINDOWS))
T = np.arange(K0, K1) / FS * 1000                     # 모든 맞춤 구간을 덮는 격자(ms)


def residual(rec, a, deg, lo, hi):
    """a 를 0 으로 놓고 lo–hi ms 에 deg 차 다항식을 맞춘 나머지. 격자 T 에 놓는다(구간 밖은 nan)."""
    k = np.arange(ms(lo), ms(hi))
    t = k / FS * 1000
    u = (t - t.mean()) / (t.max() - t.mean())          # −1..1 로 옮겨 높은 차수에서도 계산이 안정하다
    y = rec[a + k]
    e = np.full(len(T), np.nan)
    e[k - K0] = y - np.polynomial.legendre.legval(u, np.polynomial.legendre.legfit(u, y, deg))
    return e



def set_distance(mm):
    """보는 구간 · 골 구간을 거리에 비례해 옮긴다 — 잠복기가 거리에 비례한다는 가정(흥분 지연 무시)."""
    global DIST_MM, LOOK, TROUGH, IN_LOOK, IN_TROUGH
    k = mm / 50.0
    DIST_MM, LOOK, TROUGH = mm, (LOOK_50[0] * k, LOOK_50[1] * k), (TROUGH_50[0] * k, TROUGH_50[1] * k)
    IN_LOOK = (T > LOOK[0]) & (T < LOOK[1])
    IN_TROUGH = (T > TROUGH[0]) & (T < TROUGH[1])


set_distance(50.0)


def measure(rec, a):
    """20가지 설정의 나머지 → (나머지 중앙값, 봉우리 간 높이 중앙값, 골 시점 중앙값, 골 시점 표준편차)."""
    E = np.array([residual(rec, a, d, lo, hi) for d in DEGREES for lo, hi in WINDOWS])
    pp = np.median([np.ptp(e[IN_LOOK]) for e in E])
    tr = np.array([T[IN_TROUGH][np.argmin(e[IN_TROUGH])] for e in E])
    return np.nanmedian(E, axis=0), pp, np.median(tr), tr.std()


def timing(e):
    """골 · 그 앞 마지막 + → − 영점 · 골 뒤 최대점(ms)."""
    i = np.argmin(np.where(IN_TROUGH, e, np.inf)); t_tr = T[i]
    seg = np.where((T > LOOK[0]) & (T < t_tr))[0]
    z = seg[:-1][(e[seg[:-1]] > 0) & (e[seg[1:]] <= 0)]
    after = np.where((T > t_tr) & (T < LOOK[1]))[0]
    return (T[z[-1]] if len(z) else np.nan), t_tr, T[after[np.argmax(e[after])]]


def analyse(path):
    x = read_flac(path)
    rec = signal.medfilt(x[:, 0], MEDIAN)
    shots = []
    for a in onsets(x[:, 1]):
        clipped = np.abs(x[a:a + ms(5.5), 0]).max() > CLIP
        art = rec[a + ms(5)] - rec[a - ms(1)]                      # 펄스 끝 무렵 아티팩트 높이
        e, pp, tr, sd = measure(rec, a)
        starts = a - ms(NULL_TO) - np.linspace(0, ms(NULL_FROM - NULL_TO - 6), NULL_N).astype(int)
        nm = [measure(rec, s) for s in starts]
        null = np.percentile([m[1] for m in nm], NULL_PCT)
        shots.append(dict(t=a / FS, clipped=clipped, art=art, e=e, pp=pp, tr=tr, sd=sd, null=null,
                          null_pp=np.array([m[1] for m in nm]), null_sd=np.array([m[3] for m in nm])))
    return shots


def main():
    if len(sys.argv) > 3: set_distance(float(sys.argv[3]))
    print(f'거리 {DIST_MM:g} mm — 보는 구간 {LOOK[0]:.2f}–{LOOK[1]:.2f} ms · 골 구간 {TROUGH[0]:.2f}–{TROUGH[1]:.2f} ms\n')
    worm, gauze = analyse(sys.argv[1]), analyse(sys.argv[2])
    gmax = max(g['pp'] for g in gauze)
    print('거즈 (신경 없음):')
    for n, g in enumerate(gauze, 1):
        print(f' g{n}  p-p {g["pp"] * 1e4:5.1f}  골 {g["tr"]:.2f} ± {g["sd"]:.2f} ms')
    print(f'→ 거즈 p-p 최댓값 {gmax * 1e4:.1f} (×1e-4)\n')

    print(' #   t(s)  아티팩트  p-p   자극전95%  골(ms) ± sd   크기  안정  판정   (p-p ×1e-4)')
    passed = []
    for n, s in enumerate(worm, 1):
        if s['clipped']:
            print(f'{n:2d} {s["t"]:7.2f}   잘림 — 판정하지 않는다'); continue
        big = s['pp'] > max(gmax, s['null'])
        stable = s['sd'] < STABLE_SD
        ok = big and stable
        if ok: passed.append(n)
        print(f'{n:2d} {s["t"]:7.2f}  {s["art"]:+.3f}  {s["pp"] * 1e4:5.1f}   {s["null"] * 1e4:5.1f}    '
              f'{s["tr"]:.2f} ± {s["sd"]:.2f}   {"O" if big else "x"}     {"O" if stable else "x"}    {"후보" if ok else "-"}')

    # 아무 일도 없는 자극 전 구간에 같은 기준을 대면 몇 개가 통과하나 → 우연히 「후보」가 될 확률
    judged = [s for s in worm if not s['clipped']]
    fp = np.mean(np.concatenate([(s['null_pp'] > np.maximum(gmax, s['null'])) & (s['null_sd'] < STABLE_SD) for s in judged]))
    from scipy.stats import binom
    print(f'\n자극 전 구간 {len(judged) * NULL_N}개에 같은 기준 → {fp * 100:.1f} % 통과. '
          f'판정한 {len(judged)}발에서 우연히 {len(passed)}개 이상 나올 확률 ≈ {binom.sf(len(passed) - 1, len(judged), fp):.3f}')
    a_all = np.array([abs(s['art']) for s in judged]); p_all = np.array([s['pp'] for s in judged])
    print(f'판정한 {len(judged)}발의 아티팩트 높이와 p-p 의 상관 {np.corrcoef(a_all, p_all)[0, 1]:+.2f} '
          f'— 나머지가 아티팩트 찌꺼기라면 클수록 커야 한다')

    # 묶음(단계)마다 후보 수 — 발 사이가 GROUP_GAP_S 보다 길면 새 묶음
    groups, g = [], 0
    for n, s in enumerate(worm, 1):
        if n > 1 and s['t'] - worm[n - 2]['t'] > GROUP_GAP_S: g += 1
        groups.append(g)
    if max(groups) > 0:
        print('\n묶음마다 (역치 블록이면 묶음 1 = 1단계):')
        for k in range(max(groups) + 1):
            ns = [n for n, gg in enumerate(groups, 1) if gg == k]
            ok = [n for n in ns if n in passed]
            cut = sum(worm[n - 1]['clipped'] for n in ns)
            print(f' 묶음 {k + 1}: {ns[0]}–{ns[-1]}번 {len(ns)}발 · 후보 {len(ok)} {ok} · 잘림 {cut}')

    if len(passed) < 2:
        print('\n후보가 둘 미만 — 모양 비교를 하지 않는다'); return
    print(f'\n후보 {passed} — 서로의 모양 ({LOOK[0]:.2f}–{LOOK[1]:.2f} ms 피어슨 상관, 자기 자신 제외 평균)')
    seg = {n: worm[n - 1]['e'][IN_LOOK] - worm[n - 1]['e'][IN_LOOK].mean() for n in passed}
    for n in passed:
        cs = [np.corrcoef(seg[n], seg[m])[0, 1] for m in passed if m != n]
        d, tr, p2 = timing(worm[n - 1]['e'])
        print(f'{n:2d}  상관 평균 {np.mean(cs):+.2f} (최소 {min(cs):+.2f})   영점 {d:.2f} · 골 {tr:.2f} · 다시 오름 {p2:.2f} ms')
    trs = np.array([worm[n - 1]['tr'] for n in passed])
    print(f'\n골 {trs.min():.2f}–{trs.max():.2f} ms → {DIST_MM / trs.max():.0f}–{DIST_MM / trs.min():.0f} m/s ({DIST_MM:.0f} mm)')


if __name__ == '__main__':
    main()
