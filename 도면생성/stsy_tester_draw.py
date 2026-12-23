#!/usr/bin/env python3
"""도통 검사 그림 — 멀티미터 대신 자극기 나노로 선 · 구멍이 이어졌는지 본다. A4 가로 1장.

Run: cd 도면생성 && python3 stsy_tester_draw.py
탐침 구멍(A0 · GND)은 stsy_stim_data.py 의 TESTER, 기록 보드 탐침 구멍은 stsy_1ch_data.py 의 PROBES 에서 읽는다.
그리는 도구는 stsy_1ch_draw.py 것을 쓴다.
"""
from pathlib import Path
import stsy_stim_data as D
import stsy_1ch_data as R
import stsy_1ch_draw as V

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '장치' / '그림'
PDF_OUT = ROOT / '장치'
INK, MUT, BLUE, GREEN, PINK, RED = V.INK, V.MUT, V.BLUE, V.GREEN, V.PINK, V.RED
t, box, line, dot, tl, o = V.t, V.box, V.line, V.dot, V.text_lines, V.o
ORANGE = '#e8912d'

T1 = D.TESTER['탐침 1 (A0)']
T2 = D.TESTER['탐침 2 (GND)']


def rows():
    """도통 검사 표 — 자극기 조립도의 표와 같은 내용이다."""
    rp = {nm: f'기록 {nm} ({R.hole_name(h)})' for nm, h, _ in R.PROBES}
    return [
        ('G 선 끝(자극− 에 물리는 쪽)', rp['P0'], '켜짐'),
        ('A 핀 끝', rp['P3'], '켜짐'),
        ('B 핀 끝', rp['P4'], '켜짐'),
        ('A 핀 끝', '기록 P0', '꺼짐 (1 MΩ)'),
        ('B 핀 끝', '기록 P0', '꺼짐 (1 MΩ)'),
        ('A 핀 끝', 'B 핀 끝', '꺼짐'),
        ('기록 P1 · P2', '기록 P0', '꺼짐 (잠깐 깜빡임 가능)'),
        ('브레이크아웃 S 핀', '기록 P0', '켜짐'),
        ('브레이크아웃 T 핀', rp['P6'], '켜짐'),
        ('자극+ 핀 끝', '— (탐침 1 만)', '켜짐 (≈ 90 Ω)'),
        ('자극− 핀 끝', '— (탐침 1 만)', '켜짐'),
        ('기록 P0', '— (탐침 1 만 · GND 점퍼를 꽂은 뒤)', '켜짐'),
    ]


def plug(x, y, color):
    """수–수 점퍼선의 빈 끝(금속 핀)."""
    box(x - 1.3, y, 2.6, 5, color, rx=.4)
    line([(x, y + 5), (x, y + 8)], '#8d969c', .9)


def panel_plug():
    # ① 꽂는다 — 자극기 보드의 나노 아래쪽 일부
    t(12, 32, '① 자극기 보드에 점퍼 두 가닥을 꽂는다', 4, INK, 600)
    P, x0 = 7, 16
    X = lambda c: x0 + c * P
    yI, yJ, yBG = 66, 73, 86
    box(10, 38, 82, 56, '#f7f8fa', '#bcc8d0', .4, 2)
    box(X(1.4), 42, X(8.6) - X(1.4), 19, '#2b4c63', '#17303f', .4, 1.2)
    t((X(1.4) + X(8.6)) / 2, 50, '아두이노 나노 (아래쪽 핀만)', 2.8, 'white', 500, 'middle')
    dot(X(7.2), 56, 1.3, ORANGE); t(X(7.2) - 2.2, 57, 'L LED', 2.4, '#ffd29b', 500, 'end')
    names = ['D13', '3V3', 'REF', 'A0', 'A1', 'A2', 'A3']
    for c in range(0, 9):
        for y in (yI, yJ):
            box(X(c) - .7, y - .7, 1.4, 1.4, '#9eabb5', rx=.2)
        if D.rail_hole(c):
            box(X(c) - .7, yBG - .7, 1.4, 1.4, '#9eabb5', rx=.2)
        t(X(c), 81, c, 2.4, MUT, 400, 'middle')
    line([(X(0) - 2, yBG), (X(8) + 2, yBG)], '#dae1e8', 2.6)
    for c in range(0, 9):
        if D.rail_hole(c): box(X(c) - .7, yBG - .7, 1.4, 1.4, '#9eabb5', rx=.2)
    for i, nm in enumerate(names):
        c = 2 + i
        dot(X(c), yI, 1.1, RED if nm == 'A0' else '#dfc574')
        t(X(c), yI - 2.4, nm, 2.2, PINK if nm == 'A0' else '#b9cdd9', 600 if nm == 'A0' else 400, 'middle')
    t(12.5, yI + .9, 'I', 2.4, MUT, 500); t(12.5, yJ + .9, 'J', 2.4, MUT, 500)
    t(X(8) + 3, yBG + .9, 'GND 레일', 2.4, MUT, 500)
    # 두 점퍼
    for h, nm, xe in ((T1, '탐침 1', X(5)), (T2, '탐침 2', X(3))):
        y = yJ if h[1] == 'J' else yBG
        dot(X(h[0]), y, 1.3, PINK)
        line([(X(h[0]), y), (X(h[0]), 104)], PINK, 1.1, True)
        plug(X(h[0]), 104, PINK)
        right = nm == '탐침 1'                 # 두 이름이 겹치지 않게 1 은 오른쪽, 2 는 왼쪽
        xt, anc = (X(h[0]) + 2.4, 'start') if right else (X(h[0]) - 2.4, 'end')
        t(xt, 108, nm, 3, PINK, 600, anc)
        t(xt, 112, f'{D.hole_name(h)} 에 꽂음', 2.4, MUT, 400, anc)
    t(12, 122, '탐침 1 = 5J(A0 핀 바로 아래) · 탐침 2 = 3BG(GND 레일).', 2.6, INK)
    t(12, 126.5, '흔한 수–수 점퍼선이다. 지렁이 전극이 아니다. 빈 끝이 탐침이다.', 2.6, RED, 500)


def panel_check():
    # ② 맞대 본다 — 검사기 자체 확인
    x0 = 104
    t(x0, 32, '② 두 끝을 맞대 본다', 4, INK, 600)
    box(x0, 38, 76, 56, '#fdf0f6', PINK, .35, 2)
    line([(x0 + 26, 44), (x0 + 26, 62)], PINK, 1.1); plug(x0 + 26, 62, PINK)
    line([(x0 + 50, 44), (x0 + 50, 62)], PINK, 1.1); plug(x0 + 50, 62, PINK)
    t(x0 + 26, 42, '탐침 1', 2.6, PINK, 600, 'middle'); t(x0 + 50, 42, '탐침 2', 2.6, PINK, 600, 'middle')
    line([(x0 + 26, 70), (x0 + 38, 76), (x0 + 50, 70)], '#8d969c', .9)
    t(x0 + 38, 81, '금속 끝끼리 닿게', 2.5, MUT, 500, 'middle')
    o.append(f'<circle cx="{x0 + 66}" cy="86" r="3" fill="{ORANGE}" stroke="#b5651d" stroke-width=".4"/>')
    t(x0 + 61, 87, 'L LED 켜짐 →', 2.6, INK, 600, 'end')
    tl(x0, 102, ['자극기를 AA 로 켜 둔다(USB 는 뺀다).',
                 '쏘지 않는 동안 L LED 가 표시다.',
                 '켜지면 검사기가 정상이다.',
                 '켜짐 = 약 1–3 kΩ 아래로 이어짐 · 1 MΩ 은 꺼짐.'], 2.6, 4.4)


def panel_use():
    # ③ 잰다 — 예: G 선
    x0 = 196
    t(x0, 32, '③ 재고 싶은 두 곳에 댄다 — 예: G 선', 4, INK, 600)
    box(x0, 38, 90, 56, '#f7f8fa', '#bcc8d0', .4, 2)
    # 시침핀(G 전극) — 지렁이 쪽 끝
    line([(x0 + 18, 46), (x0 + 18, 80)], '#9aa3a8', 1.0)
    dot(x0 + 18, 45, 2.0, '#d9dde0')
    t(x0 + 18, 86, 'G 선 끝의 집게', 2.6, INK, 500, 'middle')
    t(x0 + 18, 90, '(흰 선 · 자극− 핀에 물리는 쪽)', 2.2, MUT, 400, 'middle')
    g = R.hole_name(R.POSTS['G'])
    line([(x0 + 18, 46), (x0 + 30, 52), (x0 + 30, 70), (x0 + 67, 70), (x0 + 67, 60.5)], '#c5c9cc', 1.0, False, '1.5 1')
    t(x0 + 46, 74, f'흰 선 → 기록 보드 {g}', 2.2, MUT, 400, 'middle')
    # 탐침 1 이 핀 끝(아래)에 닿는다
    line([(x0 + 8, 60), (x0 + 8, 76)], PINK, 1.1); plug(x0 + 8, 76, PINK)
    line([(x0 + 8, 84), (x0 + 16.5, 80)], '#8d969c', .9)
    t(x0 + 6, 58, '탐침 1', 2.6, PINK, 600, 'middle')
    # 기록 보드 P0 구멍에 탐침 2
    p0 = R.hole_name(dict((n, h) for n, h, _ in R.PROBES)['P0'])
    box(x0 + 60, 50, 28, 12, '#eef2f5', '#bcc8d0', .3, 1)
    t(x0 + 74, 48, '기록 보드 (둘 다 GND)', 2.3, INK, 500, 'middle')
    dot(x0 + 67, 56, 1.1, '#c5c9cc'); t(x0 + 67, 54, g, 2.0, MUT, 500, 'middle')
    o.append(f'<rect x="{x0 + 80 - 1.5}" y="{56 - 1.5}" width="3" height="3" transform="rotate(45 {x0 + 80} 56)" '
             f'fill="none" stroke="{PINK}" stroke-width=".5"/>')
    t(x0 + 80, 54, f'P0 {p0}', 2.0, PINK, 500, 'middle')
    line([(x0 + 80, 66), (x0 + 80, 82)], PINK, 1.1); plug(x0 + 80, 82, PINK)
    line([(x0 + 80, 66), (x0 + 80, 57.5)], '#8d969c', .9)
    t(x0 + 78, 76, '탐침 2', 2.6, PINK, 600, 'end')
    tl(x0, 102, [f'L LED 가 켜지면 G 선 끝 → 흰 선 → {g} 구멍 → GND 가 이어져 있다.',
                 '안 켜지면 그 선이나 구멍이 문제다 — 구멍을 옆으로 옮겨 다시 본다.',
                 '기록 보드는 건전지를 끄고 AD623 모듈을 꽂기 전에 한다.',
                 '끝나면 탐침 두 가닥을 뽑는다 — 지렁이 쪽에 닿으면 약한 직류가 흐른다.'], 2.6, 4.4)


def table():
    t(12, 136, '도통 검사 표 — 위에서부터 차례로', 3.6, INK, 600)
    hdr = ('탐침 1', '탐침 2', 'L LED')
    for half in range(2):
        x0 = 12 + half * 138
        box(x0, 139.5, 134, 5, '#fdf0f6', rx=0)
        for j, s in enumerate(hdr):
            t(x0 + 2 + j * (44 if j < 2 else 44), 143, s, 2.6, INK, 600)
    for i, (a, b, c) in enumerate(rows()):
        half, k = divmod(i, 6)
        x0 = 12 + half * 138
        yy = 149 + k * 5.4
        if k % 2: box(x0, yy - 3.6, 134, 5.4, '#f6f8fa', rx=0)
        t(x0 + 2, yy, a, 2.6); t(x0 + 46, yy, b, 2.6)
        t(x0 + 90, yy, c, 2.6, RED if '꺼짐' in c else GREEN, 600)
    tl(12, 190, ['「꺼짐」 줄에서 켜지면 붙으면 안 되는 곳이 붙은 것이다(예: A 가 GND 에 닿음).',
                 '자극+ · 자극− 핀 끝은 자극기 GND 와 이미 이어져 있어서 탐침 1 만 대면 된다.'], 2.5, 4.2, MUT)


def draw():
    D.check(); R.check()
    o.clear()
    o.append('<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 297 210">')
    o.append('<g font-family="DejaVu Sans, Noto Sans CJK KR, sans-serif">')
    box(0, 0, 297, 210, 'white')
    t(12, 14, 'STSY | 도통 검사 — 멀티미터 대신 자극기 나노로', 5.4, INK, 600)
    t(12, 21, '탐침 = 새로 꽂는 수–수 점퍼선 두 가닥(전극 아님). 선 · 구멍이 이어졌는지 L LED 로 본다. 검사 때만 꽂고 끝나면 뽑는다.', 2.9, MUT)
    t(285, 14, 'A4 가로 / 1장 · 2026-11-14', 2.6, MUT, 400, 'end')
    panel_plug(); panel_check(); panel_use(); table()
    t(12, 205, '기준: 도면생성/stsy_stim_data.py(TESTER) · stsy_1ch_data.py(PROBES) · 자극기/stsy_stim.ino', 2.3, BLUE)
    o.append('</g></svg>')
    OUT.mkdir(parents=True, exist_ok=True)
    svg, png, pdf = OUT / '도통검사.svg', OUT / '도통검사.png', PDF_OUT / '도통검사.pdf'
    svg_text = '\n'.join(o)
    svg.write_text(svg_text, encoding='utf-8')
    V.render(svg_text, svg, png, pdf, 2400)
    print(f'저장: {svg} · {png} · {pdf}')


if __name__ == '__main__':
    draw()
