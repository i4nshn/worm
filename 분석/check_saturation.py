"""포화 확인 — 입력 1 이 1.0 에 닿지 않고도 한계에 붙은 발을 찾는다.

쓰는 법:  python3 분석/check_saturation.py 녹음.flac     (모노 녹음도 된다 — 자극 시점을 입력 1 에서 찾는다)
필요:     find_ap_candidates_v2.py 와 같은 것

포화된 기록은 입력을 따라가지 못하고 한 값에 붙어 천천히 0 쪽으로 돌아온다 — 기울기가 0 쪽(+ 또는 −)으로 바뀌고,
펄스가 끝나 입력이 크게 바뀌어도 기록은 안 바뀐다.
  1. 펄스 끝 직전 기울기 — 4.3–5.3 ms 에 맞춘 직선의 기울기. 아티팩트가 아직 자라고 있으면 아티팩트와 같은 부호다
  2. 펄스 끝 계단 — 5.3 ms 와 5.6 ms(펄스 끝 5.44 ms 뒤)의 차
  3. 계단이 없고(|계단| < 0.02) 크며(|값| > 0.1) 0 쪽으로 돌아오는 발을 기준선으로 삼아,
     다른 발과 그 선의 차를 3 · 4 · 5 ms 에서 적는다. 차가 0 근처로 줄어 같은 기울기로 나란히 가면 같은 한계에 닿은 것이다 —
     서로 다른 발의 아티팩트가 우연히 같은 값 · 같은 기울기를 따라갈 수는 없다.
"""
import os, sys
import numpy as np
from scipy import signal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import find_ap_candidates_v2 as V

NO_STEP, MIN_LEVEL, AT_MS = 0.02, 0.1, (3, 4, 5)


def main():
    x = V.read_flac(sys.argv[1])
    rec = signal.medfilt(x[:, 0], V.MEDIAN)
    if np.abs(x[:, 1]).max() > 0.005:
        on = V.onsets(x[:, 1])
    else:                                 # 모노 녹음(입력 2 없음) — 자극 시점을 입력 1 에서 찾는다(find_ap_v3 7절)
        import find_ap_v3 as A
        A.MONO = True
        got = A.mono_fold_shots(x[:, 0])
        on = (got if got is not None else A.mono_shots(x[:, 0]))[0]
    print(f'전체 최소 {x[:, 0].min():+.3f} · 최대 {x[:, 0].max():+.3f} — 1.0 근처 · −0.68 아래로 한 값에 머물면 포화다\n')
    k = np.arange(V.ms(0.5), V.ms(5.3)); t = k / V.FS * 1000
    late = (t >= 4.3)
    rows = []
    for a in on:
        y = rec[a + k]
        slope = np.polyfit(t[late], y[late], 1)[0]
        step = rec[a + V.ms(5.6)] - rec[a + V.ms(5.3)]
        clip = np.abs(x[a:a + V.ms(5.5), 0]).max() > V.CLIP
        rows.append((y, slope, step, clip))
    refs = [n for n, (y, slope, step, clip) in enumerate(rows, 1)
            if not clip and abs(step) < NO_STEP and abs(y[-1]) > MIN_LEVEL and slope * y[-1] < 0]
    ref = refs[0] if refs else None
    print(f'기준선(계단 없는 발): {ref if ref else "없음"}\n')
    print(' #  펄스 중 최소 · 최대   끝 직전 기울기(/ms)  끝 계단   기준선과의 차 ' + ' · '.join(f'{v} ms' for v in AT_MS))
    for n, (y, slope, step, clip) in enumerate(rows, 1):
        if clip:
            print(f'{n:2d}  1.0 에 잘림'); continue
        m = ''
        if ref and n != ref:
            d = y - rows[ref - 1][0]
            m = ' · '.join(f'{d[np.argmin(np.abs(t - v))]:+.3f}' for v in AT_MS)
        print(f'{n:2d}  {y.min():+.3f} · {y.max():+.3f}      {slope:+.4f}          {step:+.3f}    {m}')


if __name__ == '__main__':
    main()
