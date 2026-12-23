#!/usr/bin/env python3
"""지렁이 위 전극 다섯 개의 순서 · 간격 · 선 색 — A4 가로 1장. 측정할 때 옆에 두고 본다.

Run: cd 도면생성 && python3 stsy_electrode_draw.py
간격은 stsy_1ch_data.py(G · A · B)와 stsy_stim_data.py(자극 쌍)에서, 꽂는 구멍은 두 파일의 POSTS 에서 읽는다.
선 색은 2026-11-14 에 정했다 — 자극+ 검정 · 자극− 초록 · G 흰색 · A 빨강 · B 노랑.
측정 배치(2026-11-14 밤): G 선(흰색)은 G 핀이 아니라 자극− 핀에 같이 물린다. G 핀은 꽂아 두되 선이 없다.
"""
from pathlib import Path
import stsy_1ch_data as R
import stsy_stim_data as S
import stsy_1ch_draw as V

ROOT = Path(__file__).resolve().parents[1]
t, box, line, dot, o = V.t, V.box, V.line, V.dot, V.o
INK, MUT, RED = V.INK, V.MUT, V.RED

# (이름, 음극에서의 위치 mm, 선 색, 색 이름, 가는 곳)
E = [
    ('자극+', -S.STIM_PAIR_MM, '#1a1a1a', '검정', f'자극기 보드 {S.hole_name(S.POSTS["자극+"])}'),
    ('자극−', 0.0,             '#1f9d4d', '초록', f'자극기 {S.hole_name(S.POSTS["자극−"])} + 흰 선(기록 {R.hole_name(R.POSTS["G"])})'),
    ('G',     R.STIM_TO_G_MM,  '#c9ced2', '선 없음', '핀만 꽂아 둔다'),
    ('A',     R.STIM_TO_A_MM,  '#d62728', '빨강', f'기록 보드 {R.POSTS["A"][0]}{R.POSTS["A"][1]} (IN+)'),
    ('B',     R.STIM_TO_A_MM + R.AB_MM, '#f2c200', '노랑', f'기록 보드 {R.POSTS["B"][0]}{R.POSTS["B"][1]} (IN−)'),
]
SC, X0 = 3.0, 219           # 종이 mm ÷ 실물 mm · 음극의 x. 진입 쪽(자극)이 오른쪽이다
WY, WH = 112, 16            # 지렁이 몸통의 가운데 y · 굵기
X = lambda mm: X0 - mm * SC


def wire(x, y0, y1, color, sw=1.6):
    """테두리를 둘러 흰색 · 노랑도 흰 종이에서 보이게 한다."""
    line([(x, y0), (x, y1)], '#444444', sw + .7)
    line([(x, y0), (x, y1)], color, sw)


def dim(x0, x1, y, label):
    line([(x0, y), (x1, y)], INK, .35)
    for x in (x0, x1): line([(x, y - 2), (x, y + 2)], INK, .35)
    if label: t((x0 + x1) / 2, y + 5, label, 3.6, INK, 500, 'middle')


def draw():
    o.clear()
    o.append('<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 297 210">')
    o.append('<g font-family="DejaVu Sans, Noto Sans CJK KR, sans-serif">')
    box(0, 0, 297, 210, 'white')
    t(12, 16, 'STSY | 전극 배치 — 순서 · 간격 · 선 색', 6.2, INK, 600)
    t(12, 24, '오른쪽(진입 쪽 · 꼬리)부터  자극+ → 자극− → G → A → B.  거리는 모두 자극−(초록)에서 잰다.  G 선(흰색)은 자극− 핀에 물린다.', 3.6)

    # 지렁이
    x_l, x_r = X(R.STIM_TO_A_MM + R.AB_MM + 12), X(-16)
    box(x_l, WY - WH / 2, x_r - x_l, WH, '#e9b9a7', '#b9806c', .4, WH / 2)
    for k in range(int((x_r - x_l - 10) // 4)):
        xs = x_l + 6 + k * 4
        line([(xs, WY - WH / 2 + 1.2), (xs, WY + WH / 2 - 1.2)], '#d49c88', .25)
    t(x_r + 3, WY - 4, '진입 쪽', 3.2, MUT, 500); t(x_r + 3, WY + 1, '꼬리', 3.2, MUT, 500); t(x_l - 3, WY + 1, '머리', 3.2, MUT, 500, 'end')

    # 전극 · 선 · 이름표 — 이름표는 엇갈려 3 mm 쌍도 겹치지 않게 한다
    tops = [68, 46, 68, 46, 68]
    for (name, mm, color, cname, dest), top in zip(E, tops):
        x = X(mm)
        if name == 'G':                       # 핀만 — 선을 달지 않는다
            line([(x, WY - WH / 2 - 6), (x, WY + WH / 2 + 3)], '#8d969c', 1.0)
            line([(x, top + 13), (x, WY - WH / 2 - 6)], '#c9ced2', .4, False, '1.2 1.2')
        else:
            wire(x, top + 13, WY + WH / 2 + 3, color)
        if name == '자극−':                   # 기록 보드의 G 선(흰색)이 같은 핀에 물린다
            wire(x - 2.2, top + 13, WY - WH / 2 - 2, '#ffffff', 1.3)
            line([(x - 2.2, WY - WH / 2 - 2), (x, WY - WH / 2 + 1)], '#444444', 1.0)
        anchor = 'start' if name in ('자극+', 'A') else 'end'
        bx = x - 2 if anchor == 'end' else x + 2
        w = 46
        box(bx - w if anchor == 'end' else bx, top - 5, w, 17, '#f6f8fa', '#b8bec4', .3, 1.2)
        tx = bx - w + 3 if anchor == 'end' else bx + 3
        box(tx, top - 2.2, 7, 4.2, color, '#444444', .35, .8)
        t(tx + 9, top + 1.4, f'{name}  {cname}', 4.2, INK, 600)
        t(tx, top + 8.6, '→ ' + dest, 2.7, MUT)

    # 치수
    y = WY + WH / 2 + 12
    dim(X(-S.STIM_PAIR_MM), X(0), y, f'{S.STIM_PAIR_MM:g}')
    dim(X(R.STIM_TO_A_MM), X(R.STIM_TO_A_MM + R.AB_MM), y, f'{R.AB_MM:g}')
    dim(X(0), X(R.STIM_TO_G_MM), y + 12, '')
    t(X(R.STIM_TO_G_MM) - 3, y + 13.2, f'자극− → G  {R.STIM_TO_G_MM:g} mm', 3.6, INK, 500, 'end')
    dim(X(0), X(R.STIM_TO_A_MM), y + 26, f'자극− → A  {R.STIM_TO_A_MM:g} mm  (속도를 낼 때 나누는 거리 — 자로 재서 적는다)')
    t(X(-S.STIM_PAIR_MM) + 3, y + 1.2, 'mm', 2.8, MUT)

    box(12, 178, 273, 24, '#f3f5f6', rx=1)
    V.text_lines(16, 185, [
        '자극+ 가 바깥(진입 쪽), 자극− 가 기록 쪽이다 — 뒤집으면 자극+ 아래에서 발화가 막힐 수 있다.  꼬리가 자극 쪽, 배가 핀 쪽.',
        '기록 보드의 G 선(흰색)은 자극− 핀에 같이 물린다.  G 핀은 꽂아 두되 선을 달지 않는다.  A 와 B 는 벌리지 않는다(3 mm).',
        '빨대는 한쪽만 세로로 갈라 몸에 감기게 하고 핀은 몸에 닿게 높인다.  두 보드는 GND 점퍼 한 가닥(기록 28BG ↔ 자극기 19BG).  2026-11-14 밤.',
    ], 3.1, 5.6)
    t(12, 207, '기준: 도면생성/stsy_1ch_data.py · stsy_stim_data.py', 2.5, V.BLUE)
    o.append('</g></svg>')
    out = ROOT / '장치' / '그림'
    svg, png, pdf = out / '전극배치.svg', out / '전극배치.png', ROOT / '장치' / '전극배치.pdf'
    text = '\n'.join(o)
    svg.write_text(text, encoding='utf-8')
    V.render(text, svg, png, pdf, 2800)
    print(f'저장: {svg} · {png} · {pdf}')


if __name__ == '__main__':
    draw()
