"""잡음 밀도 — 자극 전 조용한 구간에서 입력 1 의 1–20 kHz 잡음 크기를 낸다. AD623 이득을 녹음끼리 비교할 때 쓴다.

쓰는 법:  python3 분석/noise_floor.py 녹음.flac [녹음.flac …]
필요:     numpy · scipy · ffmpeg
방법 · 결과는 데이터/보관/2026-11-14/분석방법.md 「10월 이득」.

발마다 자극 1000–100 ms 전(0.9 s)을 떼어 평균을 빼고, Welch(4096 점)로 파워 스펙트럼을 내어 1–20 kHz 평균의 제곱근을 잰다.
발들의 중앙값이 그 녹음의 값이다(단위 ×1e-9/√Hz · 디지털 값 기준 — 노브가 같은 녹음끼리만 비교한다).
자극 시점은 입력 2 가 있으면 입력 2, 없으면 입력 1 의 펄스 계단(find_ap_v3 모노)으로 찾는다.
"""
import os, sys
import numpy as np
from scipy import signal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import find_ap_candidates_v2 as V
import find_ap_v3 as A


def density(path):
    x = V.read_flac(path)
    y = x[:, 0]
    if np.abs(x[:, 1]).max() > 0.005:
        on = V.onsets(x[:, 1])
    else:
        A.MONO = True
        on = A.mono_shots(y)[0]
    vals = []
    for a in on:
        s = y[a - V.ms(1000):a - V.ms(100)]
        if len(s) < V.ms(900): continue
        f, p = signal.welch(s - s.mean(), V.FS, nperseg=4096)
        m = (f > 1000) & (f < 20000)
        vals.append(np.sqrt(p[m].mean()))
    return np.median(vals) * 1e9, len(vals)


if __name__ == '__main__':
    for path in sys.argv[1:]:
        d, n = density(path)
        print(f'{os.path.basename(path)}: 1–20 kHz 잡음 밀도 {d:.0f} ×1e-9/√Hz (구간 {n})')
