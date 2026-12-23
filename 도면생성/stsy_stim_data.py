"""자극기 보드의 결선 정본. 자극기 조립도가 이 파일 하나를 읽는다.

기록 보드(stsy_1ch_data.py)와 **다른 브레드보드**이고, **GND 점퍼 한 가닥으로만 잇는다**(자극기 19BG ↔ 기록 28BG · 2026-11-14 밤).
지렁이 위 자극− 핀에는 기록 보드의 G 선(흰색)도 같이 물린다.

★ **병렬 핀 저항** — D4 · D5 는 **220 Ω**, D6 · D7 은 **1 kΩ** 을 거쳐 18열(자극+)에서 만난다(2026-11-04).
  어느 핀을 켜느냐(조합 16가지 · 전압 8가지)가 세기다. 켜지 않은 핀도 LOW 로 두므로 저항 넷이 늘 병렬이고,
  출력저항은 **1/(2/220 + 2/1000) ≈ 90 Ω**(GPIO 내부저항 별도)으로 조합과 무관하다.
  무부하 전압 = 4.5 V × (켠 핀 저항의 역수 합) ÷ (넷의 역수 합) — 0.41 · 0.81 · 1.84 · 2.25 · 2.66 · 3.69 · 4.09 · 4.50 V.
  원리(핀마다 저항, 끝만 모은다) — 출력저항이 세기와 무관해진다.
★ **저항이 핀 열에서 바로 18열로 간다 — 그 사이 점퍼가 없다.** 넷이 A · B · C · D 행을 하나씩 쓴다.
  11–17열 A–D 행은 저항 몸통 · 다리가 지나가므로 비워 둔다. R4 다리가 **11열(28 mm)** 을 건너야 한다.
★ **따로 된 Rs 는 없다** — 핀마다 붙은 저항이 전류를 막는다. 전극이 맞닿으면 220 Ω 핀 ≈ 20 mA · 1 kΩ 핀 ≈ 4.5 mA.
  R1–R4 는 모두 220 Ω 이상이다.
★ 전원은 **AA 3개 홀더 하나(4.5 V)를 나노 5V 핀에 직결**한다. VIN·레귤레이터를 안 거친다 —
  9 V 를 VIN 에 물렸을 때 원인 모르게 안 켜진 경로다(2026-09-19).
★ 0–29열만 쓰고 **레일은 아래 GND 한 줄, 왼쪽 구간만 쓴다** — 30열 레일 분리를 건너지 않는다.
★ 나노의 핀 위치는 **표준 나노 핀배열**이고 실크스크린 글자로 실물 대조했다 (2026-09-19).
  USB 가 왼쪽일 때 16열이 TX1(위) · VIN(아래)이다.
★ 나노 위판이 오른쪽으로 튀어나와 **17열은 못 쓴다** (2026-09-19 실물 확인) — BLOCKED_COLS.
★ **다이얼(가변저항)은 뺐다**(2026-11-04). 세기는 스케치가 정해진 순서로 바꾼다. A2 는 비어 있다.
★ **도통 검사기**(2026-11-14) — 멀티미터가 없어서 나노를 쓴다. A0 에서 탐침 1, GND 레일에서 탐침 2 를 수–수 점퍼로 빼고,
  쏘지 않는 동안 L LED 가 두 탐침이 이어졌는지 보인다(스케치). 검사가 끝나면 두 점퍼를 뽑는다.
★ **이득 측정**(모노 · 지렁이 없음) — ① 잭 브레이크아웃을 이 보드(JACK)에 꽂아 분압점을 입력 1 에 바로 녹음하고,
  ② 브레이크아웃을 기록 보드로 되돌린 뒤 기록 보드의 A · B · G 선 끝을 이 보드(GAIN_LEADS)에 꽂아 AD623 을 거친 것을 녹음한다.
  이득 = ② 높이 ÷ ① 높이. 11-14 의 방법(입력 1 ÷ 입력 2)과 같은 결선을 입력 하나로 두 번에 나눈 것이다.
★ **버튼은 D8** 이다 — D3 열 A–D 는 저항 밑에 들어간다.
★ **잭 브레이크아웃 네 선은 F행 연속 네 칸(24–27열)에 S · R2 · R1 · T 순서로 꽂는다**(2026-11-14) — 기록 보드와 같은 순서다.
  S · R2 · R1 칸은 J행에서 GND 레일로 짧은 세로 점퍼(5–7번)로 내린다. 그래서 분압점 M 은 27열이고,
  Rd1 은 18I → 27I, Rd2 는 27H → 22H(22열 아래쪽은 버튼의 GND 쪽 — 3번 점퍼)다.
★ Rd1 · Rd2 는 입력 2 분압이다. 분압비 Rd2/(Rd1+Rd2) = 1/101 ≈ **1/100**, 자극+ 에서 딴다 —
  입력 2 는 **자극 전극 사이에 실제로 걸린 전압**을 녹음한다.
★ 지속시간 · 세기 순서는 스케치가 정한다(자극기/stsy_stim.ino).
"""

ROWS = list('ABCDEFGHIJ')
RAILS = ('TV', 'TG', 'BG', 'BV')
RAIL_NAMES = {'TV': 'V-', 'TG': 'GND 위', 'BG': 'GND 아래', 'BV': 'V+'}
LAST_COL = 29      # 쓰는 구간만 그린다
PITCH_MM = 2.54
RAILGAP = 5        # 레일은 5·11·17·23·29 열에 구멍이 없다
RAILSPLIT = 30     # 레일 좌우가 갈린다는 가정. 이 보드는 왼쪽 구간만 쓴다
USED_RAIL = 'BG'   # 쓰는 레일은 아래 GND 한 줄뿐이다. 나머지 셋은 비워 둔다

# 아두이노 나노 — 2~16열, 윗핀 E행 / 아랫핀 I행. 몸통이 2~16열 F·G·H 를 덮는다.
# USB 는 왼쪽. 핀 이름은 실크스크린으로 실물 대조했다 (2026-09-19).
NANO_TOP = ['D12','D11','D10','D9','D8','D7','D6','D5','D4','D3','D2',
            'GND','RST','RX0','TX1']
NANO_BOT = ['D13','3V3','REF','A0','A1','A2','A3','A4','A5','A6','A7',
            '5V','RST','GND','VIN']
NANO = (2, '아두이노 나노', 'USB 는 왼쪽', NANO_TOP, NANO_BOT, 'E', 'I')
# 나노의 GND 는 위(13열)·아래(15열) 두 개이고 칩 안에서 이어져 있다.
# 아래 것 하나만 레일에 문다 — 위 GND 핀과 위쪽 레일 두 줄은 안 쓴다.
NANO_GND_USED = (15, 'I')
DRIVE_PINS = ('D4', 'D5', 'D6', 'D7')   # 어느 핀을 켜느냐가 세기다

# 나노 몸통이 2~16열을 덮고, 위판이 한 열 더 튀어나와 17열까지 죽는다.
BLOCKED_COLS = (17,)

# 택트스위치 — 다리는 20·22열의 D·G 행이고, 몸통이 19~23열 D~G 행을 덮는다.
# (2026-09-19 실물 확인 — 다리 바깥으로 한 열씩, 위아래로 한 행씩 더 먹는다.)
# 같은 행의 두 다리는 안에서 이미 붙어 있다.
SWITCH_COLS = (20, 22)
SWITCH_ROWS = ('D', 'G')
SWITCH_BODY = {(c, r) for c in range(19, 24) for r in 'DEFG'}

# 3.5 mm 잭 브레이크아웃 — 보드에 직접 못 꽂는다(2026-09-05 실물 확인). 옆에 두고
# 암–수 점퍼선 4개로 뺀다. 접지 셋은 GND 레일에 바로 꽂고, TIP 만 분압점에 꽂는다.
JACK = {'SLEEVE': (24,'F'), 'RING2': (25,'F'), 'RING1': (26,'F'), 'TIP': (27,'F')}

def rail_hole(c):
    return 0 <= c <= LAST_COL and c % 6 != RAILGAP

def rail_section(c):
    return 0 if c < RAILSPLIT else 1

S_COL = 18         # 자극+ 가 모이는 열
WIRES = [
    ((15, 'J'),  (15, 'BG')),
    ((6, 'D'),   (20, 'C')),
    ((22, 'J'),  (22, 'BG')),
    ((S_COL, 'E'), (S_COL, 'F')),
    ((24, 'J'),  (24, 'BG')),
    ((25, 'J'),  (25, 'BG')),
    ((26, 'J'),  (26, 'BG')),
]
WIRE_ROLES = [
    '나노 GND 를 레일에', '버튼을 D8 에', '버튼 반대쪽을 GND 에',
    '자극+ 위아래 이음', '잭 S 를 GND 에', '잭 R2 를 GND 에', '잭 R1 을 GND 에',
]
PARTS = [
    dict(name='R1',  value=220,   label='220 Ω',  p1=(10,'D'), p2=(S_COL,'D'), kind='R'),
    dict(name='R2',  value=220,   label='220 Ω',  p1=(9,'C'),  p2=(S_COL,'C'), kind='R'),
    dict(name='R3',  value=1e3,   label='1 kΩ',   p1=(8,'B'),  p2=(S_COL,'B'), kind='R'),
    dict(name='R4',  value=1e3,   label='1 kΩ',   p1=(7,'A'),  p2=(S_COL,'A'), kind='R'),
    dict(name='Rd1', value=100e3, label='100 kΩ', p1=(S_COL,'I'), p2=(27,'I'), kind='R'),
    dict(name='Rd2', value=1e3,   label='1 kΩ',   p1=(27,'H'), p2=(22,'H'), kind='R'),
]
POSTS = {
    'AA+': (13,'J'), 'AA-': (14,'BG'),
    'GND 점퍼': (19,'BG'),   # → 기록 보드 28BG (stsy_1ch_data.POSTS)
    '자극+': (S_COL,'J'),  '자극−': (16,'BG'),   # 자극− 를 자극+ 왼쪽에 — 지렁이 위 순서(왼쪽부터 … G · 자극− · 자극+)와 같게(2026-11-14)
}
STIM_PAIR_MM = 3.0   # 자극+ – 자극− 중심 간격(실물 배치 · check() 와 무관)
# 자극 전극은 쌍이다 — 전류는 루프를 돌아야 흐른다. 자극+ 가 18열에서 나가고
# 자극− 가 0 V 로 돌아온다. 챔버에서 둘을 3 mm 로 붙여 두면 자극 전류가 그 국소
# 루프에 대부분 갇히고, 기준 전극 G 를 타고 흐르는 몫이 줄어 아티팩트가 작아진다.
# 기록 보드와는 GND 점퍼 한 가닥으로 잇는다(POSTS 'GND 점퍼') — 모노 녹음에서 자극 시점을 찾으려면
# 자극 아티팩트가 입력 1 에 남아야 한다(2026-11-14 밤).
# 챔버 배치에서 음극(자극−)이 기록 쪽, 양극(자극+)이 진입 쪽이다. 양극 아래는
# 과분극돼서, 양극이 음극과 기록 사이에 있으면 발화가 거기서 막힐 수 있다.
# 도통 검사기 — 수–수 점퍼 두 개를 꽂고 빈 끝을 탐침으로 쓴다. 검사 뒤 뽑는다.
TESTER = {'탐침 1 (A0)': (5,'J'), '탐침 2 (GND)': (3,'BG')}
# 이득 측정 ② 때만 — 기록 보드의 전극선 끝을 여기에 꽂는다. 평소에는 비어 있다(P3 은 탐침 구멍을 그대로 쓴다).
GAIN_LEADS = {'A': (27,'G'), 'B': (20,'BG'), 'G': (21,'BG')}
PROBES = [
    ('P0', (10,'BG'), 'GND'),     ('P1', (7,'D'), 'D7 (1 kΩ 쪽)'),
    ('P2', (S_COL,'H'), '자극+'), ('P3', (27,'G'), '분압점 M'),
]

def hole_name(h):
    c, r = h
    return f'{c}{r}'

class Nets:
    def __init__(self):
        self.parent = {}
    def root(self, item):
        self.parent.setdefault(item, item)
        if self.parent[item] != item:
            self.parent[item] = self.root(self.parent[item])
        return self.parent[item]
    def union(self, a, b):
        self.parent[self.root(b)] = self.root(a)
    def same(self, a, b):
        return self.root(a) == self.root(b)

def check():
    R = PARTS[:4]
    assert min(p['value'] for p in R) >= 220, '220 Ω 밑은 전극이 맞닿을 때 핀 전류가 20 mA 를 넘는다'
    used = {}
    def use(h, label):
        assert h not in used, (h, used.get(h), label)
        assert 0 <= h[0] <= LAST_COL, h
        assert h[1] in ROWS + list(RAILS), h
        if h[1] in RAILS:
            assert rail_hole(h[0]), ('missing rail hole', h)
            assert h[1] == USED_RAIL, ('쓰지 않는 레일', h, label)
            assert rail_section(h[0]) == 0, ('레일 왼쪽 구간만 쓴다', h, label)
        used[h] = label
    for i, w in enumerate(WIRES, 1):
        for h in w: use(h, f'W{i:02}')
    for p in PARTS:
        for h in (p['p1'], p['p2']): use(h, p['name'])
    for name, h in POSTS.items(): use(h, name)
    for name, h in JACK.items(): use(h, name)
    for name, h in TESTER.items(): use(h, name)
    c0 = NANO[0]
    for row, names in ((NANO[5], NANO_TOP), (NANO[6], NANO_BOT)):
        for c in range(c0, c0+len(names)): use((c,row), 'nano')
    for c in SWITCH_COLS:
        for row in SWITCH_ROWS: use((c,row), 'switch')
    covered = {(c,r) for c in range(c0, c0+15) for r in 'FGH'}
    covered |= SWITCH_BODY - {(c,r) for c in SWITCH_COLS for r in SWITCH_ROWS}
    assert not covered.intersection(used), covered.intersection(used)
    for h, label in used.items():
        assert h[0] not in BLOCKED_COLS, ('나노 위판이 덮는 열', h, label)
    for name,h,node in PROBES:
        assert h not in used and h not in covered, ('occupied probe', name, h)
        assert h[0] not in BLOCKED_COLS, ('나노 위판이 덮는 열', name, h)
    # 가로로 누운 부품은 최소 5열(12.7 mm). 몸통 · 다리 밑에 쓰는 구멍이 없어야 한다.
    # R1–R4 는 남의 핀 열(D3 · D2 · GND …) 위를 지나간다 — 그 행이 비어 있으면 된다.
    for p in PARTS:
        c0p,r = p['p1']; c1p,_ = p['p2']
        assert abs(c1p-c0p)*PITCH_MM >= 12.7 - 1e-9, p['name']
        for c in range(min(c0p,c1p)+1, max(c0p,c1p)):
            assert (c,r) not in used, ('part body collision', p['name'], (c,r))
            assert (c,r) not in {h for _,h,_ in PROBES}, ('probe under part', p['name'], (c,r))

    n = Nets()
    for c in range(LAST_COL+1):
        for rows in ('ABCDE','FGHIJ'):
            for r in rows[1:]: n.union((c,rows[0]),(c,r))
    for r in RAILS:
        for section in (0,1):
            hs=[(c,r) for c in range(LAST_COL+1) if rail_hole(c) and rail_section(c)==section]
            for h in hs[1:]: n.union(hs[0],h)
    for a,b in WIRES: n.union(a,b)
    # 스위치: 같은 행의 두 다리는 안에서 붙어 있다. 누르기 전에는 위/아래가 끊겨 있다.
    for row in SWITCH_ROWS: n.union((SWITCH_COLS[0],row), (SWITCH_COLS[1],row))

    pin = {}
    for names,row in ((NANO_TOP,'E'), (NANO_BOT,'I')):
        for i,nm in enumerate(names): pin.setdefault(nm, (c0+i, row))
    pin['GND'] = NANO_GND_USED

    GND = (0,'BG'); S = POSTS['자극+']; M = JACK['TIP']
    nodes = [GND, S, M, pin['5V'], pin['A0'], pin['A2'], pin['D8']] + [pin[p] for p in DRIVE_PINS]
    assert len({n.root(h) for h in nodes}) == len(nodes), '서로 다른 노드가 붙었다'
    assert n.same(pin['GND'], GND), '나노 GND'
    for p, d in zip(R, DRIVE_PINS):
        assert n.same(p['p1'], pin[d]) and n.same(p['p2'], S), (p['name'], d)
    assert n.same(PARTS[4]['p1'], S) and n.same(PARTS[4]['p2'], M), 'Rd1 은 자극+ → 분압점'
    assert n.same(PARTS[5]['p1'], M) and n.same(PARTS[5]['p2'], GND), 'Rd2 는 분압점 → GND'
    assert n.same(POSTS['AA+'], pin['5V']), 'AA 3개(4.5 V)는 5V 핀에'
    assert not n.same(POSTS['AA+'], pin['VIN']), 'VIN 은 안 쓴다'
    for name in ('자극−','AA-','GND 점퍼'):
        assert n.same(POSTS[name], GND), name
    assert POSTS['자극−'][0] < POSTS['자극+'][0], '자극− 는 자극+ 왼쪽(지렁이 위 순서)'
    for name, h in JACK.items():
        if name != 'TIP': assert n.same(h, GND), name
    js = [JACK[k] for k in ('SLEEVE','RING2','RING1','TIP')]   # 한 행 연속 네 칸 · 기록 보드와 같은 순서
    assert len({h[1] for h in js}) == 1 and [h[0] for h in js] == list(range(js[0][0], js[0][0]+4)), '잭 한 줄'
    assert n.same(pin['D8'], (SWITCH_COLS[0],SWITCH_ROWS[0])), '버튼은 D8'
    assert n.same((SWITCH_COLS[0],SWITCH_ROWS[1]), GND), '버튼 반대쪽은 GND'
    for name, h, node in PROBES:
        want = {'P0': GND, 'P1': pin['D7'], 'P2': S, 'P3': M}[name]
        assert n.same(h, want), name
    assert n.same(TESTER['탐침 1 (A0)'], pin['A0']) and n.same(TESTER['탐침 2 (GND)'], GND), '도통 탐침'
    assert GAIN_LEADS['A'] == dict((nm, h) for nm, h, _ in PROBES)['P3'], '이득 측정 A 는 분압점 탐침 구멍 P3'
    for nm in ('B', 'G'):
        h = GAIN_LEADS[nm]
        assert h not in used and rail_hole(h[0]) and h[1] == USED_RAIL and rail_section(h[0]) == 0, ('이득 측정', nm, h)
        assert n.same(h, GND), ('이득 측정', nm)
    # 쓰지 않는 레일 세 줄에는 아무것도 없어야 한다.
    for r in RAILS:
        if r == USED_RAIL: continue
        assert not [h for h in used if h[1] == r], ('쓰지 않는 레일에 배선', r)

    # 점퍼가 다른 점퍼의 구멍 위를 지나가면 도면에서 한 줄로 보여 그 점퍼가 사라진다.
    # 지나가도 되는 것은 어차피 같은 망인 구멍뿐이다.
    def band(r): return 'ABCDE' if r in 'ABCDE' else 'FGHIJ'
    def span(a, b):
        (ca,ra), (cb,rb) = a, b
        if ra in ROWS and rb in ROWS and ra == rb:
            return {(c,ra) for c in range(min(ca,cb)+1, max(ca,cb))}
        if ca == cb and ra in ROWS and rb in ROWS and band(ra) == band(rb):
            bd = band(ra); lo, hi = sorted((bd.index(ra), bd.index(rb)))
            return {(ca,bd[i]) for i in range(lo+1, hi)}
        if ca == cb and ra in ROWS and rb in RAILS:
            bd = band(ra); i = bd.index(ra)
            return {(ca,r) for r in (bd[i+1:] if rb in ('BG','BV') else bd[:i])}
        return set()
    for i, w in enumerate(WIRES, 1):
        for h in span(*w) & set(used):
            assert n.same(h, w[0]), ('점퍼가 남의 구멍 위를 지난다', i, w, h, used[h])

    for start in range(0, LAST_COL-4, 6):
        assert all(rail_hole(c) for c in range(start,start+5))
    print(f'PASS: {len(WIRES)} jumpers, {len(PARTS)} resistors, 버튼, 분압, 잭, 도통 탐침 둘(A0 · GND), '
          f'{len(PROBES)} free probes, 이득 측정 자리(P3 · 20BG · 21BG). 다이얼 없음.')
    print('PASS: D4–D7 이 각자 저항(220 · 220 · 1k · 1k Ω)으로만 자극+ 에 닿고, 아래 GND 레일 왼쪽 구간만 쓴다.')
    print('Scope: layout and connectivity only. 실물 작동은 검증 전이다.')
    return n

if __name__ == '__main__':
    check()
