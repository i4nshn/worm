#!/usr/bin/env python3
"""자극기 보드 A3 가로 1장 조립 검토도 (병렬 핀 저항).

Run: cd 도면생성 && python3 stsy_stim_draw.py
그리는 도구(선·글자·내보내기)는 stsy_1ch_draw.py 것을 그대로 쓴다 — 두 도면의
색·굵기·글꼴이 같아야 실험실에서 헷갈리지 않는다.
결선 자료는 전부 stsy_stim_data.py 에 있다.
"""
from pathlib import Path
import stsy_stim_data as D
import stsy_1ch_data as R
import stsy_1ch_draw as V

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '장치' / '그림'
PDF_OUT = ROOT / '장치'
INK, MUT, BLUE, GREEN, PURPLE, PINK, RED = V.INK, V.MUT, V.BLUE, V.GREEN, V.PURPLE, V.PINK, V.RED

# 이 보드의 좌표계로 갈아끼운다. V.xy 가 이 값들을 읽는다.
V.X0, V.P = 62, 6.9
V.YY = dict(zip('ABCDE', [78, 83, 88, 93, 98]))
V.YY.update(dict(zip('FGHIJ', [113, 118, 123, 128, 133])))
V.YY.update(TV=58, TG=64, BG=150, BV=156)
XY, o = V.xy, V.o
t, box, line, dot, badge, tl = V.t, V.box, V.line, V.dot, V.badge, V.text_lines
RIGHT = V.X0 + (D.LAST_COL + 1) * V.P


def jump(i, mids=(), label=None):
    a, b = D.WIRES[i-1]
    line([XY(a), *mids, XY(b)], BLUE, .62, True)
    for h in (a, b): dot(*XY(h), .8, BLUE)
    if label: badge(*label, str(i))


def lead(h, pts, color, dash=None):
    line([*pts, XY(h)], color, .8, True, dash)
    dot(*XY(h), 1, color)


def board():
    t(64, 43, f'쓰는 구간 0~{D.LAST_COL}열 확대도', 3.6, INK, 500)
    t(268, 43, '그림 좌표는 0부터 시작', 2.6, MUT, 400, 'end')
    box(56, 47, 214, 117, '#f7f8fa', '#bcc8d0', .4, 2)
    box(59, 102.5, 208, 7, '#dce3e8', rx=0)          # 가운데 홈
    # R1–R4 가 지나가는 11~17열 A~D — 비워 둔다.
    kx0, kx1 = XY((11, 'A'))[0] - 2.6, XY((17, 'A'))[0] + 2.6
    box(kx0, V.YY['A'] - 2.6, kx1 - kx0, V.YY['D'] - V.YY['A'] + 5.2, '#fbeceb', RED, .3, .6)
    for c in range(D.LAST_COL + 1):
        x = V.X0 + c * V.P
        for r in D.ROWS:
            y = V.YY[r]
            if r in 'AF': box(x - .62, y - .62, 1.24, 21.3, '#e0e6ec', rx=.3)
            box(x - .58, y - .58, 1.16, 1.16, '#9eabb5', rx=.15)
    for r in D.ROWS:
        t(60.5, V.YY[r] + .8, r, 2.3, MUT, 500, 'middle')
        t(267, V.YY[r] + .8, r, 2.3, MUT, 500, 'middle')
    # 레일 네 줄 중 아래 GND 한 줄만 쓴다. 나머지 셋은 흐리게 그리고 그렇게 적는다.
    for r in D.RAILS:
        y = V.YY[r]
        live = (r == D.USED_RAIL)
        line([(V.X0 - 2, y), (V.X0 + D.LAST_COL * V.P + 2, y)],
             '#dae1e8' if live else '#eef1f4', 2.6)
        for c in range(D.LAST_COL + 1):
            if D.rail_hole(c):
                box(V.X0 + c * V.P - .58, y - .58, 1.16, 1.16,
                    '#9eabb5' if live else '#ccd4da', rx=.15)
        t(60, y + .8, D.RAIL_NAMES[r].split()[0], 2.3, INK if live else '#aab4bc', 500, 'end')
        if not live:
            t(RIGHT - 2, y + .8, '안 씀', 2.3, '#aab4bc', 400, 'end')
    for c in range(D.LAST_COL + 1):
        t(V.X0 + c * V.P, 74.5, c, 2.2, MUT, 400, 'middle')
        t(V.X0 + c * V.P, 139.5, c, 2.2, MUT, 400, 'middle')


def parts_and_ics():
    c0, _, _, top, bot, rt, rb = D.NANO
    x0, x1 = XY((c0, rt))[0], XY((c0 + 14, rt))[0]
    box(x0 - 3, V.YY['E'] + 3, x1 - x0 + 6, V.YY['I'] - V.YY['E'] - 6, '#2b4c63', '#17303f', .4, 1.2)
    t((x0 + x1) / 2, 110, '아두이노 나노', 3.4, 'white', 600, 'middle')
    t((x0 + x1) / 2, 115.5, 'USB 왼쪽 · 실크 글자로 대조함', 2.4, '#b9cdd9', 400, 'middle')
    box(x0 - 8, V.YY['F'] + 1, 6, 12, '#8fa6b4', '#17303f', .3, .8)
    t(x0 - 5, V.YY['H'] - .3, 'USB', 2.1, INK, 500, 'middle')
    # 위판이 오른쪽으로 한 열 더 튀어나온다 — 그 열은 비워 둔다.
    for c in D.BLOCKED_COLS:
        xb = XY((c, 'E'))[0]
        box(xb - 2.1, V.YY['E'] - 4, 4.2, V.YY['I'] - V.YY['E'] + 8, '#f6dedb', RED, .5, .6)
        for r in ('F', 'H'):
            t(xb, V.YY[r] + 1, '×', 3.4, RED, 600, 'middle')
        t(xb, V.YY['G'] + 1.2, c, 2.3, RED, 600, 'middle')
    used_pins = (*D.DRIVE_PINS, 'D8', '5V', 'A0')
    # 핀 이름은 몸통 안쪽에 쓴다 — 윗핀 위쪽 A~D 행은 R1–R4 가 지나간다.
    for row, names in ((rt, top), (rb, bot)):
        for i, s in enumerate(names):
            x, y = XY((c0 + i, row))
            live = s in used_pins or (c0 + i, row) == D.NANO_GND_USED
            dot(x, y, 1, RED if live else '#dfc574')
            t(x, y + (5.2 if row == rt else -4.4), s, 2.0,
              '#ffb4ab' if live else '#b9cdd9', 600 if live else 400, 'middle')

    # 택트스위치 — 다리 바깥으로 한 열씩, 위아래로 한 행씩 더 먹는 몸통을 그대로 그린다.
    sa, sb = D.SWITCH_COLS
    ra, rb2 = D.SWITCH_ROWS
    bc0 = min(c for c, _ in D.SWITCH_BODY); bc1 = max(c for c, _ in D.SWITCH_BODY)
    bx0, bx1 = XY((bc0, 'E'))[0], XY((bc1, 'E'))[0]
    by0, by1 = V.YY[ra], V.YY[rb2]
    box(bx0 - 2.3, by0 - 2.3, bx1 - bx0 + 4.6, by1 - by0 + 4.6, '#4a4a4a', '#222', .4, 1.2)
    t((bx0 + bx1) / 2, by0 + 4.6, '자극 버튼', 2.8, 'white', 600, 'middle')
    dot((bx0 + bx1) / 2, (by0 + by1) / 2, 3.4, '#1a1a1a')
    t((bx0 + bx1) / 2, by1 - 2.4, '4핀이지만 2핀이다', 2.3, '#f0b8b2', 500, 'middle')
    for c in (sa, sb):
        for row in (ra, rb2): dot(*XY((c, row)), .95, '#bfc6cb')
    line([XY((sa, ra)), XY((sb, ra))], '#9aa0a6', .45, dash='1 1')
    line([XY((sa, rb2)), XY((sb, rb2))], '#9aa0a6', .45, dash='1 1')

    for p in D.PARTS:
        x1p, y1 = XY(p['p1']); x2p, _ = XY(p['p2'])
        line([(x1p, y1), (x2p, y1)], '#7b7d79', .5)
        xm = (x1p + x2p) / 2
        box(xm - 8, y1 - 1.5, 16, 3, '#e8d3a6', '#937a4d', .25, .6)
        t(xm, y1 + 1, f'{p["name"]} {p["label"]}', 2.2, INK, 500, 'middle')
        for h in (p['p1'], p['p2']): dot(*XY(h), .7, '#5e625a')


def wires():
    for i in range(1, len(D.WIRES) + 1):
        mids, label = (), None
        if i == 2: mids, label = [(XY((6, 'D'))[0], 70), (XY((20, 'C'))[0], 70)], (150, 68)
        if D.WIRE_ROLES[i-1].startswith('잭 '):      # 잭 접지 — J행에서 GND 레일로 곧게. 번호는 엇갈려 단다
            x, _ = XY(D.WIRES[i-1][0]); label = (x, 143.6 if i % 2 else 146.6)
        jump(i, mids, label)


def outside():
    # 왼쪽 — 전원은 AA 3개 홀더 하나(4.5 V)를 5V 핀에 직결한다. VIN 은 안 쓴다.
    t(8, 52, '전원', 3.6, INK, 500)
    box(8, 60, 40, 26, '#f0e9f6', '#ac95bd', .35, 1.2)
    t(11, 66, 'AA 3개 홀더 (4.5 V)', 2.7, PURPLE, 500)
    box(11, 69, 26, 10, '#dad1df', '#836c90', .3, .7)
    t(24, 75.5, '1.5 V × 3', 2.4, PURPLE, 500, 'middle')
    t(42, 72, '+', 2.8, RED, 500); t(42, 82, '−', 2.8, INK, 500)
    t(11, 83.5, '새 알카라인만 · 충전지 금지', 2.3, MUT)

    box(8, 100, 40, 16, '#f0e9f6', '#ac95bd', .35, 1.2)
    t(11, 106, '기록 보드', 2.75, PURPLE, 500)
    gj = D.POSTS['GND 점퍼']
    t(11, 111.5, f'GND 점퍼 {D.hole_name(gj)} ↔ 기록 {R.hole_name(R.POSTS["GND 점퍼"])}', 2.15, MUT)
    gx, gy = XY(gj)                                   # GND 점퍼 — 레일에서 짧게 내려 이름표만 단다
    dot(gx, gy, 1.1, BLUE)
    o.append(f'<circle cx="{gx}" cy="{gy}" r="2" fill="none" stroke="{BLUE}" stroke-width=".5"/>')
    t(gx - 2.6, gy - 3.2, 'GND 점퍼', 2.1, BLUE, 600, 'end')

    lead(D.POSTS['AA+'], [(48, 72), (52, 72), (52, 172), (XY(D.POSTS['AA+'])[0], 172)], PURPLE)
    lead(D.POSTS['AA-'], [(48, 82), (50, 82), (50, 176), (XY(D.POSTS['AA-'])[0], 176)], PURPLE)
    t(XY(D.POSTS['AA+'])[0] - 1.5, 146, '5V', 2.3, PURPLE, 500, 'end')

    # 아래 — 도통 탐침 둘(2026-11-14). 수–수 점퍼의 빈 끝이 탐침이다. 검사 뒤 뽑는다.
    box(60, 186, 62, 22, '#fdf0f6', PINK, .35, 1.2)
    t(63, 192.5, '도통 탐침 — 검사 뒤 뽑는다', 2.9, PINK, 500)
    t(63, 197.5, '수–수 점퍼 2개의 빈 끝', 2.4, MUT)
    t(63, 203.5, '1 = A0 (5J) · 2 = GND (3BG) · 오른쪽 표', 2.3, MUT)
    for k, (nm, h) in enumerate(D.TESTER.items()):
        hx, _ = XY(h)
        lead(h, [(hx, 186)], PINK, '1.6 .8')
        t(hx + 1.4, 184.6, nm.split()[1], 2.3, PINK, 600)

    # 아래 — 자극 전극 쌍.
    box(150, 186, 52, 22, '#e8f4f1', '#4f9e90', .35, 1.2)
    t(153, 192.5, '자극 전극 쌍 →  챔버', 2.9, GREEN, 500)
    t(153, 197.5, '왼쪽 − 기록 쪽 · 오른쪽 + 진입 쪽', 2.4, MUT)
    t(153, 203.5, '쌍 간격 3 mm · − 핀에 기록 G 선(흰색)도 물린다', 2.3, MUT)
    # 지렁이 위 순서대로 − 가 왼쪽, + 가 오른쪽
    lead(D.POSTS['자극−'], [(190, 186), (190, 166), (XY(D.POSTS['자극−'])[0], 166)], GREEN)
    lead(D.POSTS['자극+'], [(196, 186), (196, 141.5), (XY(D.POSTS['자극+'])[0], 141.5)], GREEN)
    t(187.5, 185, '−', 3, GREEN, 600, 'end'); t(197.5, 185, '+', 3, GREEN, 600)

    # 아래 — 잭 메모. 잭 그림은 보드 오른쪽 홈 옆이다.
    box(212, 186, 58, 22, '#eef0f1', '#8a9298', .35, 1.2)
    t(215, 192.5, '3.5 mm 잭 — 모노에서는 안 꽂는다', 2.9, INK, 500)
    t(215, 197.5, '이득 측정 ① 때만 → M-Track 입력 1', 2.35, RED)
    t(215, 203.5, 'F행 한 줄 S · R2 · R1 · T — 기록 보드와 같다', 2.35, MUT)
    # 잭 네 선 — F행 한 줄에서 홈으로 올라가 오른쪽 잭으로 곧게. 순서가 그대로라 꼬이지 않는다.
    short = {'SLEEVE': 'S', 'RING2': 'R2', 'RING1': 'R1', 'TIP': 'T'}
    lanes = []
    for k, nm in enumerate(['SLEEVE', 'RING2', 'RING1', 'TIP']):
        hx, hy = XY(D.JACK[nm])
        yl = 103.4 + k * 1.9
        line([(hx, hy), (hx, yl), (266, yl)], INK, .7, True)
        dot(hx, hy, .9, INK)
        t(hx, hy + 4.6, short[nm], 2.1, INK, 600, 'middle')
        lanes.append(yl)
    box(266, 101.4, 12, lanes[-1] - 101.4 + 2.2, '#eef0f1', '#8a9298', .35, .6)
    for k, nm in enumerate(['SLEEVE', 'RING2', 'RING1', 'TIP']):
        t(267, lanes[k] + .7, short[nm], 1.8, INK, 500)
    t(272, 99.6, '잭', 2.2, INK, 500, 'middle')

    # 이득 측정 ② 때만 — 기록 보드의 A · B · G 선 끝(점선). 오른쪽 「이득 측정」.
    for k, (nm, h) in enumerate(D.GAIN_LEADS.items()):
        hx, hy = XY(h)
        if h[1] == 'G':                       # 분압점 — G·H 사이로 들어온다(F행 잭 선과 떨어지게)
            yl = 120.5
            line([(276, yl), (hx, yl), (hx, hy)], RED, .7, True, '2 1')
            t(262, yl - 1.1, f'② 기록 {nm}', 2.1, RED, 600, 'middle')
        else:                                 # GND 레일 — V+ 레일 아래로 돌아 들어온다
            yl = 159 + k * 3.2
            line([(276, yl), (hx, yl), (hx, hy)], RED, .7, True, '2 1')
            t(262, yl - .6, f'② 기록 {nm}', 2.1, RED, 600, 'middle')   # 보드 오른쪽 끝 — 자극 전극 선과 겹치지 않게
        dot(hx, hy, 1, RED)

    for name, h, node in D.PROBES:
        x, y = XY(h)
        o.append(f'<rect x="{x-1.5}" y="{y-1.5}" width="3" height="3" transform="rotate(45 {x} {y})" '
                 f'fill="none" stroke="{PINK}" stroke-width=".5"/>')
        t(x + 2.4, y - 1.4, name, 2.2, PINK, 500)


def tables():
    t(10, 214, f'점퍼선 {len(D.WIRES)}개', 3.4, INK, 500)
    for i, (a, b) in enumerate(D.WIRES):
        yy = 220 + i * 4.2
        if i % 2 == 0: box(10, yy - 3.0, 150, 4.4, '#f6f8fa', rx=0)
        t(12, yy, i + 1, 2.7, BLUE, 500)
        t(20, yy, f'{D.hole_name(a)} ↔ {D.hole_name(b)}', 2.8)
        t(52, yy, D.WIRE_ROLES[i], 2.6)

    t(10, 253, '신호가 가는 길', 3.4, INK, 500)
    tl(10, 258.5, [
        'D4 · D5 → 220 Ω (R1 · R2) · D6 · D7 → 1 kΩ (R3 · R4) → 18 열 = 자극+ 18J',
        f'18 열 → Rd1 100 kΩ → 27 열(분압점) = 잭 TIP {D.hole_name(D.JACK["TIP"])} → Rd2 1 kΩ → 22 열 → GND',
        '어느 핀을 켜느냐가 세기 · 무부하 0.41 0.81 1.84 2.25 2.66 3.69 4.09 4.50 V',
        '켜지 않은 핀도 LOW — 그래서 저항 넷이 늘 병렬이고 출력저항 ≈ 90 Ω 은 그대로다',
        '세기 순서는 스케치가 정한다 · 다이얼 없음',
    ], 2.6, 4.2)

    t(176, 214, '부품 · 외부 접속', 3.4, INK, 500)
    yy = 220
    for p in D.PARTS:
        t(176, yy, f'{p["name"]}  {p["label"]}', 2.8, INK, 500)
        t(268, yy, f'{D.hole_name(p["p1"])} ↔ {D.hole_name(p["p2"])}', 2.8, INK, 400, 'end')
        yy += 4.6
    tl(176, yy + 1, [
        'R1 · R2 = 220 Ω, R3 · R4 = 1 kΩ — 넷 다 220 Ω 이상(핀 전류 ≤ 20 mA).',
        '전원: AA+ 13J(5V 핀) / AA− 14BG · VIN 은 안 쓴다',
        '자극 전극: − 16BG / + 18J(지렁이 위 순서) · 잭 ' + ' / '.join(f'{k} {D.hole_name(D.JACK[n])}' for k, n in (('S','SLEEVE'),('R2','RING2'),('R1','RING1'),('T','TIP'))) + '(이득 측정 ① 때만)',
        '도통 탐침: 1 = 5J(A0) · 2 = 3BG — 검사 뒤 뽑는다. 이득 측정 ②: A 24G · B 20BG · G 21BG.',
        '11~17 열 A~D 는 비운다 — R1~R4 몸통·다리가 지나간다. R4 는 11 열(28 mm)을 건넌다.',
        '나노 위판이 17 열을, 버튼 몸통이 19~23 열 D~G 를 덮는다. 버튼은 D8 이다.',
        '지속시간 · 세기 순서는 스케치가 정한다. 전극이 맞닿으면 220 Ω 핀 ≈ 20 mA · 1 kΩ 핀 ≈ 4.5 mA.',
        f'기록 보드와는 GND 점퍼 한 가닥({D.hole_name(D.POSTS["GND 점퍼"])} ↔ 기록 {R.hole_name(R.POSTS["GND 점퍼"])})으로만 잇는다. 자극− 핀에는 기록 G 선도 물린다.',
    ], 2.55, 3.9)

    right_panels()
    t(320, 254, f'탐침 {len(D.PROBES)}곳', 3.4, INK, 500)
    yy = 260
    for name, h, node in D.PROBES:
        t(320, yy, name, 2.7, PINK, 500)
        t(330, yy, D.hole_name(h), 2.7)
        t(348, yy, node, 2.7, MUT)
        yy += 4.6

    box(10, 279, 400, 14, '#f3f5f6', rx=1)
    tl(13, 284, [
        '검사 범위: 구멍 중복 · 레일 구멍 · 부품 몸통 · 망의 전기적 일관성 · 점퍼가 남의 구멍을 지나나. 실물 작동은 검사하지 않는다.',
        '안전: 5V 핀에는 AA 3개만(9 V 를 꽂으면 나노가 죽는다). 배선 변경 · USB 연결 때는 AA+ 를 뽑는다. '
        '실험 중에는 USB 를 뺀다(접지 고리). 인체 연결 금지.',
    ], 2.6, 4.6)


def right_panels():
    # 도통 검사 — 멀티미터 대신. 자극기를 켜 두고(USB 없이 AA), 쏘지 않는 동안 L LED 를 본다.
    x0 = 280
    t(x0, 45, '도통 검사 — 멀티미터 대신', 3.6, PINK, 600)
    tl(x0, 51, [
        '자극기를 AA 로 켜 둔다(USB 빼기). 쏘지 않는 동안 L LED 가 표시다.',
        '탐침 1 · 2 끝을 맞대 → L LED 켜짐이면 검사기 정상.',
        '기록 보드는 건전지를 끄고, AD623 모듈을 꽂기 전에 한다.',
        '켜짐 = 약 1–3 kΩ 아래로 이어짐 · 1 MΩ 은 꺼짐.',
    ], 2.45, 3.8)
    rp = {nm: f'기록 {nm} ({R.hole_name(h)})' for nm, h, _ in R.PROBES}   # 기록 보드 탐침 구멍은 결선 정본에서 읽는다
    rows = [
        ('탐침 1', '탐침 2', 'L LED'),
        ('G 선 끝(자극− 에 물리는 쪽)', rp['P0'], '켜짐'),
        ('A 핀 끝', rp['P3'], '켜짐'),
        ('B 핀 끝', rp['P4'], '켜짐'),
        ('A 핀 끝', '기록 P0', '꺼짐 (1 MΩ)'),
        ('B 핀 끝', '기록 P0', '꺼짐 (1 MΩ)'),
        ('A 핀 끝', 'B 핀 끝', '꺼짐'),
        ('기록 P1 · P2', '기록 P0', '꺼짐 (잠깐 깜빡임 가능)'),
        ('브레이크아웃 S 핀', '기록 P0', '켜짐'),
        ('브레이크아웃 T 핀', rp['P6'], '켜짐'),
        ('자극+ 핀 끝', '그대로 (자극기 GND)', '켜짐 (≈ 90 Ω)'),
        ('자극− 핀 끝', '그대로 (자극기 GND)', '켜짐'),
    ]
    for i, (a, b, c) in enumerate(rows):
        yy = 70 + i * 4.4
        if i == 0:
            box(x0, yy - 3.1, 128, 4.4, '#fdf0f6', rx=0)
        elif i % 2 == 0:
            box(x0, yy - 3.1, 128, 4.4, '#f6f8fa', rx=0)
        w = 500 if i == 0 else 400
        t(x0 + 1.5, yy, a, 2.45, INK, w)
        t(x0 + 38, yy, b, 2.45, INK, w)
        t(x0 + 82, yy, c, 2.45, RED if '꺼짐' in c else GREEN, 500 if i else w)
    tl(x0, 125, ['어긋나면 그 선 · 그 구멍부터 바꾼다(죽은 구멍: 옛 보드 30H · 20BG).',
                 '끝나면 탐침 점퍼 두 개를 뽑는다 — 지렁이 쪽 전극에 닿으면 약한 직류가 흐른다.',
                 '꽂는 법 · 대는 법 그림: 장치/도통검사.pdf'], 2.4, 3.8, RED)

    # 이득 측정 — 모노(브레이크아웃 하나). 지렁이 없이.
    t(x0, 140, '이득 측정 — 모노 · 지렁이 없이', 3.6, RED, 600)
    tl(x0, 146, [
        '자극 전극 두 선은 아무 데도 닿지 않게 둔다. 노브는 ① · ② 같게(5).',
        f'① 직결 — 브레이크아웃 4선을 이 보드 F행 한 줄에: S {D.hole_name(D.JACK["SLEEVE"])} … T {D.hole_name(D.JACK["TIP"])}',
        '     (홈 옆 잭 그림). 케이블은 M-Track 입력 1. 버튼 한 번(30발) 녹음.',
        f'② 증폭 — 브레이크아웃 4선을 기록 보드 F행 한 줄로 되돌린다(S {R.hole_name(R.JACK["SLEEVE"])} … T {R.hole_name(R.JACK["TIP"])}).',
        '     기록 보드의 전극선 끝을 이 보드에(빨간 점선):',
        '     ' + ' · '.join(f'{nm} → {D.hole_name(h)}' for nm, h in D.GAIN_LEADS.items()) + ' (A 는 P3 · 분압점). 버튼 한 번 녹음.',
        '트리머 각도를 바꿀 때마다 ② 만 다시 한다(① 은 노브가 같으면 그대로).',
        '이득 = ② 높이 ÷ ① 높이 — 세기마다 낸다. 파일 이름에 각도를 적는다.',
        '② 에서 1.0 에 잘리는 세기는 빼고 약한 세기로 낸다.',
    ], 2.45, 4.1)


def draw():
    D.check()
    o.clear()
    o.append('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
             'width="420mm" height="297mm" viewBox="0 0 420 297">')
    o.append('<g font-family="DejaVu Sans, Noto Sans CJK KR, sans-serif">')
    box(0, 0, 420, 297, 'white')
    t(10, 15, 'STSY | 자극기 보드 — 병렬 핀 저항', 6.2, INK, 600)
    t(10, 22, '브레드보드 1개 · 나노 1개 · 저항 6개 · 버튼 1개 · AA 3개 · '
              '기록 보드와는 GND 점퍼 한 가닥', 3.4)
    t(410, 13, 'A3 가로 / 1장', 3.2, MUT, 500, 'end')
    t(410, 19, '2026-11-14 밤 · V7 (220 · 220 · 1k · 1k Ω) · 측정 배치(GND 점퍼)', 2.9, MUT, 400, 'end')
    box(10, 27, 400, 10, '#fff2da')
    t(14, 33.6, '핀 4개가 각자 저항을 거쳐 18열에서 만나고 켠 조합이 세기다. 모노에서는 잭을 꽂지 않는다. '
                '켤 때 버튼을 누르고 있으면 최대 15발. 이 도면은 모델 검사만 통과했다.', 3.35, RED, 500)
    board(); wires(); parts_and_ics(); outside(); tables()
    t(10, 296, '기준: 도면생성/stsy_stim_data.py · 자극기/stsy_stim.ino', 2.5, BLUE)
    o.append('</g></svg>')
    OUT.mkdir(parents=True, exist_ok=True)
    svg = OUT / '조립도_자극기.svg'
    png = OUT / '조립도_자극기.png'
    pdf = PDF_OUT / '조립도_자극기.pdf'
    svg_text = '\n'.join(o)
    svg.write_text(svg_text, encoding='utf-8')
    V.render(svg_text, svg, png, pdf, 3600)
    print(f'저장: {svg} · {png} · {pdf}')


if __name__ == '__main__':
    draw()
