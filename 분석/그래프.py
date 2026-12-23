"""보고서용 그림 — find_ap_v3 와 같은 계산으로 그림 셋을 그린다.

쓰는 법:
  python3 분석/그래프.py 넓게 녹음.flac 그림.png
      자극 뒤 40 ms 까지 발마다 겹쳐 쌓은 그림(최대 세기 · 약한 세기 두 칸). 펄스 동안의 계단은 빼고 150–3000 Hz 만 남긴다.
  python3 분석/그래프.py 겹침 그림.png 녹음1.flac [녹음2.flac …] [--기준 기준파형.csv]
      녹음마다 최대 세기 발의 평균 파형(아티팩트를 뺀 나머지)을 크기 1 로 맞춰 겹친다. --기준 이 있으면 그 파형도 검정으로.
  python3 분석/그래프.py 속도 결과.csv 그림.png
      군별 · 노출 일차별 전도속도(95 % 범위 막대). 결과.csv 의 열: 날짜,군,통,일차,온도,거리mm,반응,r,잠복기ms,속도,하한,상한,포화
  python3 분석/그래프.py 기준 녹음.flac 기준파형.csv
      한 녹음의 최대 세기 평균 파형을 실제 시간 격자로 csv 에 적는다(겹침의 --기준 으로 쓴다).
필요:     find_ap_v3.py · find_ap_candidates_v2.py 와 같은 것 + matplotlib
모노 녹음(입력 2 없음)은 자극 시점을 겹치기로 찾는다(find_ap_v3 --fold 와 같다). 계산 방법은 find_ap_v3.py 머리 주석.
"""
import csv, io, os, sys, contextlib
import numpy as np
from scipy import signal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import find_ap_candidates_v2 as V
import find_ap_v3 as A
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams.update({'font.family': A.korean_font(), 'font.size': 9, 'axes.unicode_minus': False})
GROUPS = ['대조', '100', '400', '800']
COLOR = {'대조': '#222222', '100': '#2a78d6', '400': '#e8912d', '800': '#c0392b'}


def is_mono(x):
    return np.abs(x[:, 1]).max() < 0.005


def shots(path):
    """자극 시작 샘플들 · 시간 비 · 세기 번호들."""
    x = V.read_flac(path)
    if is_mono(x):
        A.MONO = A.FOLD = A.LADDER = True
        with contextlib.redirect_stdout(io.StringIO()):
            on, k, num, _ = A.mono_fold_shots(x[:, 0])
        lev = [A.SEQ[n - 1] if n <= len(A.SEQ) else 0 for n in num]
    else:
        A.MONO = A.FOLD = A.LADDER = False
        on = V.onsets(x[:, 1]); k = A.time_scale(x[:, 1], on); num = np.arange(1, len(on) + 1)
        h = np.array([np.median(x[a + V.ms(0.3):a + V.ms(0.9), 1]) for a in on])
        lev = [A.TOP if v > 0.7 * h.max() else 0 for v in h]
    return x, on, k, num, lev


def mean_wave(path):
    """최대 세기 발의 평균 나머지(실제 시간) — find_ap_v3.analyse 와 같은 계산."""
    x = V.read_flac(path)
    A.MONO = A.FOLD = A.LADDER = is_mono(x)
    with contextlib.redirect_stdout(io.StringIO()):
        w = A.analyse(path, A.shots_of(A.TOP) if A.MONO else None)
    if 'm' not in w:
        return None
    return V.T[A.IN] / w['k'], w['m'][A.IN], w


def wide(path, out):
    x, on, k, num, lev = shots(path)
    y = x[:, 0]
    sos = signal.butter(2, [150, 3000], 'band', fs=V.FS, output='sos')
    pre, post, pad = V.ms(3), V.ms(40), V.ms(20)
    L = int(round(A.PULSE_US / 1000 * k * V.FS / 1000))
    t = np.arange(-pre, post) / V.FS * 1000 / k
    fig, ax = plt.subplots(1, 2, figsize=(14, 9))
    for j, (want, title) in enumerate(((True, '최대 세기 발'), (False, '약한 세기 발'))):
        rows = []
        for a, n, lv in zip(on, num, lev):
            if (lv == A.TOP) != want or a - pre - pad < 0 or a + post + pad > len(y): continue
            seg = y[a - pre - pad:a + post + pad].copy()
            for e in (pre + pad, pre + pad + L):                    # 펄스 모서리 바늘을 직선으로 메운다
                lo, hi = e - V.ms(0.15), e + V.ms(0.4)
                seg[lo:hi] = np.linspace(seg[lo - 1], seg[hi], hi - lo)
            o = pre + pad                                          # 펄스 동안의 계단을 뺀다
            seg[o:o + L] -= np.median(seg[o + V.ms(0.5):o + L - V.ms(0.3)]) - np.median(seg[o - V.ms(2):o - V.ms(0.2)])
            z = signal.sosfiltfilt(sos, seg)[pad:-pad]
            rows.append(z)
            ax[j].plot(t, z * 1e4 - len(rows) * 3, lw=.6, color='#2a78d6')
            ax[j].text(-3.2, -len(rows) * 3, f'{n}', fontsize=7, ha='right', va='center')
        if rows:
            ax[j].plot(t, np.median(rows, 0) * 1e4 + 4, color='k', lw=1.2)
            ax[j].text(-3.2, 4, '중앙값', fontsize=7, ha='right', va='center')
        ax[j].axvspan(0, A.PULSE_US / 1000, color='#f3e3d8', alpha=.6)
        ax[j].set_xlim(-3, 36); ax[j].set_yticks([])
        ax[j].set_title(f'{title} · 150–3000 Hz · 한 칸 = 3 ×1e-4 · 주황 = 자극 펄스(계단은 뺌)')
        ax[j].set_xlabel('자극 시작 뒤 실제 시간 (ms)')
    fig.suptitle(os.path.basename(path), fontsize=9)
    plt.tight_layout(); plt.savefig(out, dpi=110)
    print(f'그림 → {out}')


def overlay(out, paths, ref=None):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    grid = np.arange(1.3, 4.5, 1000 / V.FS)
    if ref:
        t, v = np.loadtxt(ref, delimiter=',', skiprows=1, unpack=True)
        g = np.interp(grid, t, v); ax.plot(grid, g / np.abs(g).max(), color='k', lw=1.6, label=f'기준 — {os.path.basename(ref)}')
    cmap = plt.get_cmap('tab10')
    for i, p in enumerate(paths):
        got = mean_wave(p)
        if got is None:
            print(f'{os.path.basename(p)}: 쓸 수 있는 발이 3발 미만 — 그리지 않는다'); continue
        t, m, w = got
        g = np.interp(grid, t, np.nan_to_num(m))
        ax.plot(grid, g / np.abs(g).max(), color=cmap(i % 10), lw=1.1,
                label=f'{os.path.basename(p)} (r̄ {w.get("rbar", np.nan):+.2f})')
    ax.axhline(0, color='#cccccc', lw=.6)
    ax.set_xlabel('자극 시작 뒤 실제 시간 (ms)'); ax.set_ylabel('크기를 1 로 맞춤')
    ax.set_title('최대 세기 발의 평균 파형 — 아티팩트를 뺀 나머지')
    ax.legend(fontsize=7, loc='lower left')
    plt.tight_layout(); plt.savefig(out, dpi=130)
    print(f'그림 → {out}')


def speed(table, out):
    with open(table, encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    fig, ax = plt.subplots(figsize=(8, 4.8))
    days = sorted({float(r['일차']) for r in rows if r.get('일차')})
    shown = set()
    for gi, gname in enumerate(GROUPS):
        pts = [r for r in rows if r.get('군') == gname]
        for r in pts:
            d = float(r['일차']) + (gi - 1.5) * 0.12
            if r.get('반응', '').strip() in ('있음', 'O', 'o', 'yes') and r.get('속도'):
                v, lo, hi = float(r['속도']), float(r.get('하한') or r['속도']), float(r.get('상한') or r['속도'])
                ax.errorbar(d, v, yerr=[[v - lo], [hi - v]], fmt='o', color=COLOR[gname], ms=5, capsize=2,
                            label=None if gname in shown else f'{gname}' + ('' if gname == '대조' else ' mg/kg'))
            else:
                ax.plot(d, 0, marker='x', color=COLOR[gname], ms=6,
                        label=None if gname in shown else f'{gname}' + ('' if gname == '대조' else ' mg/kg'))
            shown.add(gname)
        for day in days:                                          # 그날 반응 있는 개체들의 평균
            vs = [float(r['속도']) for r in pts if float(r['일차']) == day and r.get('속도') and r.get('반응', '').strip() in ('있음', 'O', 'o', 'yes')]
            if vs:
                x0 = day + (gi - 1.5) * 0.12
                ax.plot([x0 - .05, x0 + .05], [np.mean(vs)] * 2, color=COLOR[gname], lw=2)
    ax.set_xlabel('노출 일차'); ax.set_ylabel('전도속도 (m/s, 흥분 지연 포함)')
    ax.set_title('군별 전도속도 — 점: 개체(95 % 범위) · 가로선: 그날 군 평균 · ×: 반응 없음(0 에 표시)')
    if days: ax.set_xticks(days); ax.set_xlim(min(days) - .6, max(days) + .6)
    h, l = ax.get_legend_handles_labels()                          # 범례를 군 순서대로
    order = sorted(range(len(l)), key=lambda i: [g for g in GROUPS if l[i].startswith(g)][0] in GROUPS and GROUPS.index(l[i].split()[0]))
    ax.legend([h[i] for i in order], [l[i] for i in order], fontsize=8)
    ax.set_ylim(bottom=-1)
    plt.tight_layout(); plt.savefig(out, dpi=130)
    print(f'그림 → {out}')


def reference(path, out):
    got = mean_wave(path)
    if got is None: sys.exit('쓸 수 있는 발이 3발 미만이다')
    t, m, _ = got
    np.savetxt(out, np.column_stack([t, np.nan_to_num(m) * 1e4]), delimiter=',', header='실제ms,평균나머지x1e-4', comments='', fmt='%.5f')
    print(f'기준 파형 → {out}')


def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    cmd = a[0]
    if cmd == '넓게': wide(a[1], a[2])
    elif cmd == '겹침':
        ref = None
        if '--기준' in a:
            i = a.index('--기준'); ref = a[i + 1]; del a[i:i + 2]
        overlay(a[1], a[2:], ref)
    elif cmd == '속도': speed(a[1], a[2])
    elif cmd == '기준': reference(a[1], a[2])
    else: sys.exit(__doc__)


if __name__ == '__main__':
    main()
