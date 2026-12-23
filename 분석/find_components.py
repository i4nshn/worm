"""성분 분석 — 최대 세기 발의 평균 파형에서 MGF 도착(첫 큰 음의 골)과 그 뒤의 늦은 성분을 본다.

쓰는 법:
  python3 분석/find_components.py 녹음.flac [녹음2.flac …] [--거리 50] [--png 폴더] [--csv 결과.csv]
      --png 는 녹음마다 평균 파형 한 장(figure 의 주석) · 운동뉴런 판정은 motor(추적표와 같다)

반응 판정과 도착 시점(2026-11-25 — 그림을 눈으로 본 판정과 맞춰 정했다 · 2026-11-23 · 24 · 25 녹음 35개):
  1. 자극 시점 · 시간 비 · 아티팩트 빼기는 find_ap_v3 를 그대로 쓴다(최대 세기 발).
  2. 평균 파형을 0.1 ms 이동평균으로 매끄럽게 한다 — 한 샘플 바늘과 잔떨림을 지운다.
     잡음 σ = 자극 전 구간(발마다 80–1000 ms 앞 20곳)에 같은 계산 · 같은 매끄럽게 한 평균 파형의 크기(1.2–4.6 ms).
  3. 골 후보 — 1.35–4.2 ms 안에서 앞뒤 0.2 ms 안의 가장 낮은 점(진짜 골 · 굽이가 아니다).
  4. 후보가 「활동전위 골」이려면 둘을 모두 넘는다:
     · 깊이 — 잡음 σ 의 4.5 배보다 깊다. 자극 전 구간 20곳 × 녹음 35개 = 700개의 가짜 평균 파형에 이 규칙을 그대로 대면
               두 반쪽 조건을 넘는 가장 깊은 골이 699개에서 4.2 배 이하였다(4 배 이상 3개 · 넘은 1개는 8.4 배로 그 녹음의 다른 19곳이 1.7 배 이하 — 움직임 같은 사건)
     · 두 반쪽 — 홀수 발 평균과 짝수 발 평균에도 ±0.2 ms 안에 골이 있고, 각각 전체 골 깊이의 0.7 배보다 깊다
                 · 두 반쪽 골의 시점 차가 0.2 ms 안(「있음」 도착의 95 % 범위 폭이 0.21 ms 까지다)(한 샘플 바늘은 한쪽 반쪽에 몰린다 — 2026-11-25 구리400 3 0.65)
  5. 판정 — 있음: 1.5–4.2 ms 에서 4 를 넘는 첫 골이 MGF 도착이다(몸 밖 기록의 활동전위는 「+ − +」이고 도착은 음의 골 —
                    Bähring 2014 는 첫 음의 봉우리를 쓴다). 그 뒤의 골은 늦은 성분이다 — 운동뉴런 반응은 MGF 가 있어야 생기므로
                    늦은 골 하나만 있으면 활동전위가 늦게 온 것이다. 속도 = 거리 ÷ 도착(흥분 지연 포함). 95 % 범위는 발 복원추출 1000번.
           보류(창 맨 앞): 1.35–1.5 ms 에 4 를 넘는 골이 있다 — 펄스 시작 찌꺼기와 겹쳐 가를 수 없다. 그 뒤 골로 넘어가지 않는다
                    (넘어가면 2차 골을 도착으로 잡는다 — 2026-11-25 탄산칼슘 4).
           없음: 넘는 골이 없다.
     0.7 · 0.2 ms · 1.5 ms 는 위 녹음 35개를 눈으로 본 판정과 세기별 검증에 맞춘 경계다. 경계에서 판단한 것(2026-11-25):
     2026-11-23 구리600 2 의 4.9 배 골(두 반쪽 시점 차 0.15 ms)은 활동전위 · 구리600 1 의 3.2 배 골은 아님(가짜 골 3 배 이상 3.4 %) · 2026-11-25 구리400 3 의
     2.41 ms 골은 아님(폭 0.02–0.06 ms 의 바늘이 가장 약한 세기에도 같은 크기) · 2026-11-25 탄산칼슘 4 의 1.44 ms 보류는 아님.
  6. 세기별 검증 — 약한 세기(2–6)마다 평균 파형을 도착 ±0.25 ms 에서 최대 세기 모양에 투영한 비. 활동전위는 역치 아래 0 근처 ·
     위 1 근처(전부 아니면 전무), 아티팩트 찌꺼기는 자극 전압 비(0.18 · 0.41 · 0.50 · 0.59 · 0.82)를 따라간다.
     다섯 세기 모두 전압 비와 0.25 안이면 「전압 비례 — 아티팩트 의심」. 역치 = 그 세기와 그보다 센 세기가 모두 0.5 를 넘는 가장 약한 세기.
     find_ap_v3 의 r̄ · 「같은 파형 발」은 참고로만 적는다 — 넓은 창 상관이라 약하지만 뚜렷한 골을 놓치고(2026-11-24 탄산칼슘 2),
     MGF 구간 판정은 아티팩트 찌꺼기의 넓은 물결도 통과시켰다(2026-11-23 구리400 3).

그 밖의 계산(도착이 「있음」일 때):
  · 늦은 몫 — (파형² − 잡음²)을 [1.2, 도착+0.8) 과 [도착+0.8, 4.2] ms 로 나눠 더한 값의 늦은 쪽 비율(매끄럽게 하지 않은 평균).
    늦은 성분 = 거대 운동뉴런 반응으로 본다(가설 — Kladt 2010 Experiment 6: MGF 1–2 ms 뒤 · 넓고 불규칙 · 30 Hz 에서 시냅스 억압).
  · 발마다 크기 — 각 구간에서 평균 파형에 투영한 값. 늦은 ÷ MGF 를 발 순서에 대어 순위상관과 「뒤 5발 ÷ 앞 5발」.
  · 흔들림 — 발마다 각 구간을 평균 모양과 ±0.3 ms 안에서 맞춘 지연의 표준편차.
  · 도피 수축 — 최대 세기 발의 8–40 ms(20–500 Hz) RMS ÷ 자극 전 RMS. 같은 구간 원신호가 0.90 위 · −0.68 아래로 나간 발을 센다.
"""
import csv, io, os, sys, contextlib
import numpy as np
from scipy import signal, stats
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import find_ap_candidates_v2 as V
import find_ap_v3 as A

SMOOTH_MS = 0.1        # 이동평균 폭
NOISE_IN = (1.2, 4.6)  # 실제 ms — 잡음 σ 를 재는 구간(평균 파형을 그리는 구간)
SEARCH = (1.35, 4.2)   # 골 후보를 찾는 구간 — 4.2 뒤는 펄스 끝(5 ms) 찌꺼기
NEIGH_MS = 0.2         # 진짜 골 — 앞뒤 이 안에서 가장 낮다
DEPTH_K = 4.5          # 골 깊이 ÷ 잡음 σ — 자극 전 구간의 가짜 골 최대 4.2 배(머리 주석 4)
HALF_MIN, HALF_MS = 0.7, 0.2    # 두 반쪽 — 각 반쪽 골 ÷ 전체 골 · 반쪽 골 시점 차
EDGE_MS = 1.5          # 이보다 이른 골은 펄스 시작 찌꺼기와 겹친다 — 보류
LADDER_WIN = 0.25      # 세기별 검증 — 도착 ± 이만큼
PROP_TOL = 0.25        # 세기별 비가 모두 전압 비와 이 안이면 「전압 비례」
LATE_GAP = 0.8         # 도착 뒤 이만큼부터 늦은 성분(같은 활동전위의 뒤쪽 + 조각 0.3–0.5 ms 를 뺀다)
LATE_END = 4.2
N_BOOT = 1000
LATE_SHARE, LATE_SNR = 0.2, 4.0  # 운동뉴런 성분 「있음」 — 늦은 몫 · 늦은 꼭짓점 ÷ 잡음(motor)


def is_mono(path):
    return np.abs(V.read_flac(path)[:, 1]).max() < 0.005


def run(path, pick):
    with contextlib.redirect_stdout(io.StringIO()):
        return A.analyse(path, pick)


def smoother(k):
    L = max(3, int(round(SMOOTH_MS * V.FS / 1000 * k)))
    return lambda x: np.convolve(x, np.ones(L) / L, mode='same')


def candidates(T, raw, m, halves, sg):
    """골 후보마다 깊이 · 두 반쪽 · 날카로움과 넘었는지(ok)."""
    out = []
    idx = np.where((T >= SEARCH[0]) & (T <= SEARCH[1]))[0]
    for i in idx[1:-1]:
        if m[i] > m[i - 1] or m[i] > m[i + 1] or m[i] >= 0: continue
        if m[i] > m[np.abs(T - T[i]) <= NEIGH_MS].min(): continue
        if out and T[i] - out[-1]['t'] < 0.02: continue                      # 평평한 바닥의 같은 골
        depth = -m[i] / sg
        nb = np.abs(T - T[i]) <= HALF_MS
        hr = [h[nb].min() / m[i] for h in halves]
        ht = [T[nb][np.argmin(h[nb])] for h in halves]
        sharp = raw[np.abs(T - T[i]) <= 0.1].min() / m[i]
        ok = depth >= DEPTH_K and min(hr) >= HALF_MIN and abs(ht[0] - ht[1]) <= HALF_MS
        out.append(dict(t=float(T[i]), i=int(i), depth=float(depth), half=float(min(hr)), half_dt=float(abs(ht[0] - ht[1])),
                        sharp=float(sharp), ok=bool(ok)))
    return out


def components(path, dist):
    rng = np.random.default_rng(0)
    mono = is_mono(path)
    A.MONO = A.FOLD = A.LADDER = mono
    w = run(path, A.shots_of(A.TOP) if mono else None)
    out = dict(파일=os.path.basename(path), 거리=dist)
    if 'rbar' not in w:
        out['등급'] = '판정 안 함(3발 미만)'; return out, None
    ok_v3 = A.judge(w, {})
    many = sum(s['r'] > A.SHOT_R for s in w['use'])
    out.update(반응='있음' if ok_v3 else '없음', 같은파형=f'{many}/{len(w["use"])}', rbar=round(w['rbar'], 2), 쓴발=len(w['use']))
    k = w['k']; sm = smoother(k)
    Tf = V.T / k; ef = np.nan_to_num(w['e'])
    raw_f = ef.mean(0); m_f = sm(raw_f); halves = [sm(ef[0::2].mean(0)), sm(ef[1::2].mean(0))]
    noise = (Tf >= NOISE_IN[0]) & (Tf <= NOISE_IN[1])
    sg = float(np.sqrt(np.mean(np.array([sm(x) for x in w['nulls']])[:, noise] ** 2))) if len(w['nulls']) else np.nan
    cs = candidates(Tf, raw_f, m_f, halves, sg)
    good = [c for c in cs if c['ok']]
    edge = next((c for c in good if c['t'] < EDGE_MS), None)
    main = None if edge else next((c for c in good if c['t'] >= EDGE_MS), None)
    out['후보'] = ' · '.join(f"{c['t']:.2f}({c['depth']:.0f}{'' if c['ok'] else '✗'})" for c in cs if c['depth'] >= 4)
    out['수축'], out['수축포화'] = muscle(path, w)
    # 그림 · 추적표용(매끄럽게 한 평균 파형 · 실제 ms)
    d = dict(T=Tf[noise], raw=raw_f[noise], m=m_f[noise], halves=[h[noise] for h in halves], sg=sg, cands=cs, w=w, t0=np.nan)
    out['_T'] = np.round(Tf[noise], 4).tolist(); out['_m'] = np.round(m_f[noise] / sg, 2).tolist()
    if main is None:
        if edge:
            out.update(등급='보류(창 맨 앞)', 보류_ms=round(edge['t'], 2), 골_깊이=round(edge['depth'], 1)); d['t_flag'] = edge['t']
            if mono: out.update(ladder(path, edge['t'], sm))
        else:
            out['등급'] = '없음'
        return out, d
    t0 = main['t']; i0 = main['i']
    boot = []
    near = np.abs(Tf - t0) <= NEIGH_MS
    for _ in range(N_BOOT):
        mb = sm(ef[rng.integers(0, len(ef), len(ef))].mean(0))
        boot.append(Tf[near][np.argmin(mb[near])])
    lo, hi = np.percentile(boot, [2.5, 97.5])
    out.update(등급='있음', MGF_ms=round(t0, 2), MGF_하한=round(lo, 2), MGF_상한=round(hi, 2), 부호='아래',
               속도=round(dist / t0, 1), 속도_하한=round(dist / hi, 1), 속도_상한=round(dist / lo, 1),
               골_깊이=round(main['depth'], 1), 반쪽=round(main['half'], 2), 반쪽차_ms=round(main['half_dt'], 2), 날카로움=round(main['sharp'], 2))
    # 늦은 성분 · 역치 — 매끄럽게 하지 않은 평균과 그 잡음(v3 의 floor)으로 지난 기준과 같게 잰다
    T = Tf[A.IN]; e = ef[:, A.IN]; m = e.mean(0); sigma = np.sqrt(w['floor'])
    j0 = int(np.argmin(np.abs(T - t0)))
    out['MGF_잡음배'] = round(abs(m[j0]) / sigma, 1)
    cut = t0 + LATE_GAP
    early = (T >= 1.2) & (T < cut); late = (T >= cut) & (T <= LATE_END)
    E = lambda s: np.clip(m[s] ** 2 - sigma ** 2, 0, None).sum()
    out['늦은몫'] = round(E(late) / (E(early) + E(late)), 2) if E(early) + E(late) > 0 else np.nan
    proj = lambda s: np.array([np.dot(x[s], m[s]) / np.dot(m[s], m[s]) for x in e])
    a_e, a_l = proj(early), proj(late)
    n = np.array([s['n'] for s in w['use']])
    ratio = a_l / np.where(np.abs(a_e) > 0.2, a_e, np.nan)
    ok_r = ~np.isnan(ratio)
    out['늦은÷MGF_순서상관'] = round(stats.spearmanr(n[ok_r], ratio[ok_r])[0], 2) if ok_r.sum() >= 6 else np.nan
    out['늦은÷MGF_뒤5÷앞5'] = round(np.nanmean(ratio[ok_r][-5:]) / np.nanmean(ratio[ok_r][:5]), 2) if ok_r.sum() >= 10 else np.nan
    out['MGF흔들림'] = round(jitter(e, m, early, k), 3); out['늦은흔들림'] = round(jitter(e, m, late, k), 3)
    if late.sum() * 1000 / (V.FS * k) >= 0.3:                                # 늦은 구간이 0.3 ms 는 돼야 잰다(도착이 3.1 ms 넘으면 못 잰다)
        j = np.where(late)[0][np.argmax(np.abs(m[late]))]
        out['늦은_지연_ms'] = round(T[j] - t0, 2)
        out['늦은÷MGF_크기'] = round(abs(m[j]) / abs(m[j0]), 2)
    else:
        out['늦은몫'] = np.nan
    if mono:
        out.update(ladder(path, t0, sm))
    d.update(t0=t0, cut=cut)
    return out, d


def jitter(e, m, s, k):
    L = int(round(0.3 * V.FS / 1000 * k)); lags = []
    for x in e:
        c = [np.dot(np.roll(x, -l)[s], m[s]) for l in range(-L, L + 1)]
        lags.append((np.argmax(c) - L) / V.FS * 1000 / k)
    return float(np.std(lags))


def ladder(path, t0, sm):
    """세기별 검증과 역치 — 머리 주석 6."""
    w = run(path, None)
    T = V.T / w['k']; e = np.nan_to_num(w['e']); lv = np.array([A.SEQ[s['n'] - 1] for s in w['use']])
    win = np.abs(T - t0) <= LADDER_WIN
    tpl = sm(e[lv == A.TOP].mean(0))[win]; tpl = tpl - tpl.mean()
    r = {}
    for L in sorted(set(lv) - {A.TOP}):
        x = sm(e[lv == L].mean(0))[win]; x = x - x.mean()
        r[int(L)] = float(np.dot(x, tpl) / np.dot(tpl, tpl))
    out = dict(세기별=' · '.join(f'{L}:{v:.2f}' for L, v in r.items()))
    if len(r) == 5:
        prop = all(abs(v - A.VOLT[L] / A.VOLT[A.TOP]) <= PROP_TOL for L, v in r.items())
        out['전압비례'] = '의심' if prop else '아님'
        thr = A.TOP
        for L in sorted(r, reverse=True):
            if r[L] >= 0.5: thr = L
            else: break
        out['역치'] = int(thr)
    return out


def muscle(path, w):
    """analyse 가 쓴 입력 1(리샘플했으면 × 1.088 눈금 · 7샘플 중앙값)에서 잰다 — 자극 시점과 눈금이 같다."""
    x = w['rec']; k = w['k']
    sos = signal.butter(2, [20, 500], 'band', fs=V.FS, output='sos'); y = signal.sosfiltfilt(sos, x)
    post, pre, clip, top = [], [], 0, 0.0
    for s in w['use']:
        a = s['a']; f = lambda ms: a + int(ms * k * V.FS / 1000)
        if f(-40) < 0 or f(40) > len(y): continue
        post.append(np.sqrt(np.mean(y[f(8):f(40)] ** 2))); pre.append(np.sqrt(np.mean(y[f(-40):f(-5)] ** 2)))
        seg = x[f(5.5):f(40)]
        clip += int((seg > A.RAIL).any() or (seg < A.NEG_RAIL).any()); top = max(top, np.abs(seg).max())
    if not post: return np.nan, ''
    return round(float(np.median(post) / np.median(pre)), 1), f'{clip}/{len(post)}발 · 최대 |x| {top:.2f}'


def motor(out):
    """운동뉴런 성분(늦은 성분) 판정 — 있음: 늦은 몫 ≥ 0.2 이고 늦은 꼭짓점 ≥ 잡음의 4 배 · 약함: 꼭짓점만 4 배 이상 · 없음: 그 밖.
    늦은 꼭짓점 ÷ 잡음 = 늦은÷MGF_크기 × MGF_잡음배. 0.2 · 4 배는 2026-11-16 · 18 녹음을 보고 정한 경계다. MGF 가 없으면 '—'."""
    late, ratio = out.get('늦은몫'), out.get('늦은÷MGF_크기')
    if late is None or ratio is None or late != late or ratio != ratio: return '—'
    snr = ratio * (out.get('MGF_잡음배') or 0)
    if snr >= LATE_SNR and late >= LATE_SHARE: return f'있음({late:.2f})'
    if snr >= LATE_SNR: return f'약함({late:.2f})'
    return f'없음({late:.2f})'


def figure(png, out, d):
    """평균 파형 한 장 — 최대 세기 발에서 자극 아티팩트를 빼고 남은 파형.
    검정 = 평균(0.1 ms 매끄럽게) · 파랑 · 주황 = 홀수 · 짝수 발 평균 · 연회색 = 매끄럽게 하기 전 평균
    진한 회색 띠 = 잡음 σ · 연한 띠 = 잡음 × 4.5(골이 넘어야 하는 깊이) · 빗금 = 펄스 시작 찌꺼기와 겹치는 구간(1.5 ms 앞)
    빨간 선 = MGF 도착(있음) · 빨간 점선 = 보류의 골 · 파란 구간 = 늦은 성분(운동뉴런 반응 추정)."""
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from matplotlib.ticker import MultipleLocator
    plt.rcParams.update({'font.family': A.korean_font(), 'font.size': 10, 'axes.unicode_minus': False})
    fig, ax = plt.subplots(figsize=(9, 4.8))
    T, sg = d['T'], d['sg'] * 1e4
    ax.axhspan(-DEPTH_K * sg, DEPTH_K * sg, color='#f0f0f0', zorder=0)
    ax.axhspan(-sg, sg, color='#d4d4d4', zorder=0)
    ax.axvspan(T[0], EDGE_MS, facecolor='none', edgecolor='#cfcfcf', hatch='///', lw=0, zorder=0)
    ax.axvspan(LATE_END, T[-1], facecolor='none', edgecolor='#cfcfcf', hatch='///', lw=0, zorder=0)
    ax.plot(T, d['raw'] * 1e4, color='#c8c8c8', lw=0.8, zorder=2, label='평균(매끄럽게 하기 전)')
    ax.plot(T, d['halves'][0] * 1e4, color='#257de0', lw=1.0, zorder=3, label='홀수 발 평균')
    ax.plot(T, d['halves'][1] * 1e4, color='#f47230', lw=1.0, zorder=3, label='짝수 발 평균')
    ax.plot(T, d['m'] * 1e4, color='#191919', lw=1.8, zorder=4, label='평균(0.1 ms 매끄럽게)')
    ax.set_xlim(T[0], T[-1])
    ax.xaxis.set_major_locator(MultipleLocator(0.5)); ax.xaxis.set_minor_locator(MultipleLocator(0.1))
    ax.grid(which='major', axis='x', color='#b0b0b0', lw=.7); ax.grid(which='minor', axis='x', color='#e4e4e4', lw=.5)
    ax.set_axisbelow(True)
    for side in ('top', 'right'): ax.spines[side].set_visible(False)
    lo, hi = ax.get_ylim()
    g = out.get('등급', '')
    box = dict(boxstyle='round,pad=.2', fc='white', ec='none', alpha=.85)
    if g == '있음':
        t0 = d['t0']
        ax.axvspan(d['cut'], LATE_END, color='#d6e6f5', alpha=.6, zorder=1)
        ax.axvline(t0, color='#c0392b', lw=2, zorder=5)
        ax.text(t0 - 0.03, lo + (hi - lo) * 0.05, f'MGF 도착\n{t0:.2f} ms → {out["속도"]:.0f} m/s', color='#c0392b',
                fontsize=11, fontweight='bold', ha='right', va='bottom', zorder=6, bbox=box)
        mot = motor(out)
        if mot != '—':
            ax.text((d['cut'] + LATE_END) / 2, hi - (hi - lo) * 0.05, f'늦은 성분(운동뉴런 반응 추정)\n{mot.split("(")[0]} · 늦은 몫 {out.get("늦은몫")}',
                    color='#1f5fa8', fontsize=9, fontweight='bold', ha='center', va='top', zorder=6, bbox=box)
        sub = (f'골 깊이 잡음의 {out["골_깊이"]:.0f} 배 · 두 반쪽 {out["반쪽"]:.2f} · 시점 95 % {out["MGF_하한"]}–{out["MGF_상한"]} ms · 역치 세기 {out.get("역치", "–")}'
               f'\n세기별(2 · 3 · 4 · 5 · 6 → 최대 1) {out.get("세기별", "–")}' + (' — 전압 비례: 아티팩트 의심' if out.get('전압비례') == '의심' else ''))
    elif 't_flag' in d:
        tf = d['t_flag']
        ax.axvline(tf, color='#c0392b', lw=1.5, ls='--', zorder=5)
        ax.text(tf - 0.03, lo + (hi - lo) * 0.05, f'{g}\n{tf:.2f} ms', color='#c0392b', fontsize=10, fontweight='bold',
                ha='right', va='bottom', zorder=6, bbox=box)
        sub = f'1.5 ms 앞 — 펄스 시작 찌꺼기와 겹쳐 MGF 인지 가를 수 없다 · 골 깊이 잡음의 {out["골_깊이"]:.0f} 배\n세기별(2 · 3 · 4 · 5 · 6 → 최대 1) {out.get("세기별", "–")}'
    else:
        sub = '반응 없음 — 잡음의 4.5 배를 넘고 두 반쪽에 함께 있는 골이 없다'
    ax.set_title(f'{os.path.splitext(out["파일"])[0]} · 판정 {g}\n{sub}', fontsize=10, loc='left')
    ax.set_xlabel('자극 시작 뒤 시간 (ms · 실제 시간)'); ax.set_ylabel('평균 파형 (×1e-4)')
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.14), fontsize=8, frameon=False, ncol=4)
    fig.text(0.01, 0.01, f'최대 세기 {out.get("쓴발", "")}발 · 진한 회색 = 잡음 σ · 연한 회색 = 잡음 × 4.5 · 빗금 = 판정하지 않는 구간 · '
             f'속도 = {out["거리"]:.0f} mm ÷ 시간(흥분 지연 포함)', fontsize=8, color='#555555')
    plt.tight_layout(rect=(0, 0.03, 1, 1)); plt.savefig(png, dpi=150, bbox_inches='tight'); plt.close(fig)


COLS = ['파일', '거리', '등급', 'MGF_ms', 'MGF_하한', 'MGF_상한', '속도', '속도_하한', '속도_상한', '골_깊이', '반쪽', '반쪽차_ms', '날카로움',
        '보류_ms', '후보', '세기별', '전압비례', '반응', '같은파형', 'rbar', '쓴발', 'MGF_잡음배',
        '늦은몫', '늦은_지연_ms', '늦은÷MGF_크기', '늦은÷MGF_순서상관', '늦은÷MGF_뒤5÷앞5', 'MGF흔들림', '늦은흔들림', '역치', '수축', '수축포화']



def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    opt = lambda key, dflt: (a.pop(a.index(key) + 1), a.remove(key))[0] if key in a else dflt
    dist = float(opt('--거리', 50)); png = opt('--png', None); table = opt('--csv', None)
    rows = []
    for path in a:
        out, d = components(path, dist)
        rows.append(out)
        print('  '.join(f'{c} {out[c]}' for c in COLS if c in out))
        if png and d is not None:
            os.makedirs(png, exist_ok=True)
            figure(os.path.join(png, os.path.splitext(out['파일'])[0] + '_성분.png'), out, d)
    if table:
        new = not os.path.exists(table)
        with open(table, 'a', newline='', encoding='utf-8-sig') as f:
            wr = csv.DictWriter(f, COLS, extrasaction='ignore'); new and wr.writeheader(); wr.writerows(rows)


if __name__ == '__main__':
    main()
