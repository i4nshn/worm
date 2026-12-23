"""단일 차동 채널의 결선 정본. 조립도가 이 파일 하나를 읽는다.

좌표는 0열부터 센다. 레일이 끊긴 자리는 연결 정보이지 구멍이 없다는 뜻이 아니다.
모듈 핀 이름은 **실물에서 확인한 것**이고 맨칩 핀 번호가 아니다 (2026-09-06).

★ **측정 배치(2026-11-14 밤 · 이 배치에서 반응을 되찾았다)**
  · **G 선(흰색 · 21BG)의 끝은 G 핀이 아니라 자극− 핀에 물린다** — 10월에 반응이 나오던 때의 기준점이다. G 핀은 꽂아 두되 선을 달지 않는다.
  · **GND 점퍼 한 가닥으로 자극기 보드와 잇는다** — 기록 28BG ↔ 자극기 19BG. 모노 녹음에서 자극 아티팩트가 입력 1 에 남아야 자극 시점을 찾는다.
  · **AD623 트리머 270° — 이득 11.9 배.** 돌리지 않는다. 360° 는 1 배이고 그 사이 이득은 나오지 않는다.
★ **전극 구멍은 지렁이 위 순서대로 왼쪽부터 B · A · G 다**(2026-11-14). 지렁이는 진입 쪽(자극)이 오른쪽이라
  왼쪽부터 B → A → G → 자극− → 자극+ 로 놓인다(장치/전극배치.pdf). 보드도 같은 순서여야 선이 꼬이지 않는다.
  A 는 그대로 IN+ 로, B 는 IN− 로 간다 — 7 · 8번 점퍼가 그만큼 길이가 바뀌었다.
★ **잭 브레이크아웃 네 선은 F행 연속 네 칸에 S · R2 · R1 · T 순서로 꽂는다**(2026-11-14) — 자극기 보드도 같은 순서다.
  S · R2 · R1 칸은 J행에서 GND 레일로 짧은 세로 점퍼(14–16번)로 내린다. 잭 선은 위(F), 점퍼는 아래(J)라 겹치지 않는다.
★ **Cout(474)은 J행에 눕히고 둘레 29–32열 F–J 를 비운다** — 474 가 커서 위아래 칸에 점퍼를 꽂기 어려웠다.
  OUT 은 12번 점퍼로 33열까지 와서 13번 점퍼로 홈을 건넌다.
"""

ROWS = list('ABCDEFGHIJ')
RAILS = ('TV', 'TG', 'BG', 'BV')
RAIL_NAMES = {'TV': 'V-', 'TG': 'GND 위', 'BG': 'GND 아래', 'BV': 'V+'}
LAST_COL = 36  # 도면은 쓰는 구간만 그린다. 오른쪽 나머지는 생략
PITCH_MM = 2.54
RAILGAP = 5    # 레일은 5·11·17·23·29·35 열에 구멍이 없다 (2026-08-29 현물 확인)

# AD623 모듈 — 4~7열, 윗핀 E행 / 아랫핀 I행. 몸통이 4~7열 F·G·H 와 3열 I 를 덮는다.
#   (열, 이름, 설명, 핀이름 위치, 윗줄 핀, 아랫줄 핀, 윗행, 아랫행)
MODULE = (4, 'AD623 모듈', '이득은 보드 위 트리머로', '핀 이름은 위아래에',
          ['GND', 'OUT', 'REF', '−VS'], ['GND', 'IN+', 'IN−', '+VS'], 'E', 'I')

# 3.5 mm 잭 브레이크아웃 — 보드 옆에 두고 암–수 점퍼선 4개로 F행 한 줄(25–28열)에 꽂는다. TIP 은 Cout 뒤
JACK = {'SLEEVE': (25, 'F'), 'RING2': (26, 'F'), 'RING1': (27, 'F'), 'TIP': (28, 'F')}

# 지렁이 몸 위의 전극 간격 — 보드 좌표가 아니라 실물 배치다. check() 와 무관하다.
# 전도시간은 A–B 사이의 시간차가 아니라 자극 시점 → 발화 시점의 잠복기로 구하고,
# 거리는 STIM_TO_A_MM 을 쓴다. 그래서 A–B 는 벌릴 이유가 없고, 벌리면 두 전극이 받는
# 잡음이 서로 달라져 차동 제거가 나빠진다 — 가까울수록 좋다 (2026-09-12).
AB_MM = 3.0          # 기록 전극 A–B 중심 간격 — 차동 쌍 하나 안의 두 전극
STIM_TO_G_MM = 10.0  # 자극 음극 → G(기준). G 는 자극과 A 사이에 둔다 —
                     # Bähring Troubleshooting 이 자극 아티팩트의 첫 점검 항목으로 든다.
STIM_TO_A_MM = 50.0  # 자극 지점 → A. 전도시간을 낼 때 나누는 거리가 이것이다
# 50 mm 는 Bähring 2014 Table 1 의 전도속도로 잠복기 1.66 ms
# ≈ 80 샘플(48 kHz)이다. 그 값은 Lumbricus terrestris 의 것이고 우리 개체는
# 말지렁이다. 25 mm 면 40 샘플이라
# 3 % 변화가 1.2 샘플로 양자화 바닥에 깔린다. 거리를 늘리면 자극 아티팩트가 더 잦아든
# 뒤에 발화가 도착하는 이득도 같이 온다.
# 자극 지점은 자극 음극이다 — 전기 자극은 음극에서 발화가 시작한다.

def rail_hole(c):
    return 0 <= c <= LAST_COL and c % 6 != RAILGAP

def rail_section(c):
    return 0 if c < 30 else 1

# Insulated jumpers. Endpoints alone form electrical junctions.
WIRES = [
    ((2, 'TG'), (2, 'BG')),
    ((4, 'B'), (4, 'TG')),
    ((4, 'J'), (4, 'BG')),
    ((6, 'B'), (6, 'TG')),
    ((7, 'B'), (7, 'TV')),
    ((7, 'J'), (7, 'BV')),
    ((5, 'J'), (18, 'I')),
    ((6, 'J'), (11, 'J')),
    ((16, 'J'), (16, 'BG')),
    ((23, 'J'), (24, 'BG')),
    ((5, 'B'), (10, 'B')),
    ((10, 'C'), (33, 'C')),
    ((33, 'E'), (33, 'F')),
    ((25, 'J'), (25, 'BG')),
    ((26, 'J'), (26, 'BG')),
    ((27, 'J'), (27, 'BG')),
]
WIRE_ROLES = [
    '위/아래 GND 연결', '모듈 위 GND', '모듈 아래 GND', 'REF의 0 V 기준',
    '모듈 음전원', '모듈 양전원', '기록 A 입력', '기록 B 입력',
    'Rb2의 GND', 'Rb1의 GND', 'OUT 마중', '출력 수평 이동',
    '출력 홈 건너기', '잭 S 를 GND 에', '잭 R2 를 GND 에', '잭 R1 을 GND 에',
]
PARTS = [
    dict(name='Rb1', value=1e6, label='1 MΩ', p1=(18,'G'), p2=(23,'G'), kind='R'),   # IN+ (A)
    dict(name='Rb2', value=1e6, label='1 MΩ', p1=(11,'G'), p2=(16,'G'), kind='R'),   # IN− (B)
    dict(name='Cout', value=0.47e-6, label='474 / 0.47 µF', p1=(33,'J'), p2=(28,'J'), kind='C'),   # OUT 33J → TIP 28J
    dict(name='Cd-', value=0.1e-6, label='104 / 0.1 µF', p1=(8,'TV'), p2=(8,'TG'), kind='C'),
    dict(name='Cd+', value=0.1e-6, label='104 / 0.1 µF', p1=(8,'BG'), p2=(8,'BV'), kind='C'),
]
POSTS = {
    'B': (11,'H'), 'A': (18,'H'), 'G': (21,'BG'),   # 왼쪽부터 지렁이 위 순서 B · A · G · 옛 보드의 20BG 는 실물에서 작동하지 않았다 (2026-11-05)
    'V-': (1,'TV'), '0 V': (1,'TG'), 'V+': (1,'BV'),
    'GND 점퍼': (28,'BG'),   # → 자극기 보드 19BG (stsy_stim_data.POSTS)
}
G_WIRE_ON = '자극−'      # G 선의 반대쪽 끝이 물리는 곳 — 지렁이 위 자극− 핀
TRIMMER_DEG, GAIN = 270, 11.9   # AD623 트리머 자리와 그 이득(2026-11-14 밤 실측)
PROBES = [
    ('P0', (12,'TG'), 'GND'), ('P1', (12,'TV'), 'V-'),
    ('P2', (12,'BV'), 'V+'), ('P3', (18,'F'), 'IN+'),
    ('P4', (11,'F'), 'IN-'), ('P5', (10,'D'), 'OUT'),
    ('P6', (28,'H'), 'TIP'),
]

def hole_name(h):
    c, r = h
    return f'{c}{r}'

# Kept simple and explicit, as in the original verification script.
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
    used = {}
    def use(h, label):
        assert h not in used, (h, used.get(h), label)
        assert 0 <= h[0] <= LAST_COL
        assert h[1] in ROWS + list(RAILS)
        if h[1] in RAILS:
            assert rail_hole(h[0]), ('missing rail hole', h)
            assert h[0] < 30, ('unused right rail', h)
        used[h] = label
    for i, w in enumerate(WIRES, 1):
        for h in w: use(h, f'W{i:02}')
    for p in PARTS:
        for h in (p['p1'],p['p2']): use(h, p['name'])
    for name, h in POSTS.items(): use(h, name)
    for name,h in JACK.items(): use(h, name)
    for row in ('E','I'):
        for c in range(4,8): use((c,row), 'module')
    covered = {(c,r) for c in range(4,8) for r in 'FGH'} | {(3,'I')}
    assert not covered.intersection(used)
    for name,h,node in PROBES:
        assert h not in used and h not in covered, ('occupied probe',name,h)
    # Keep bare leads and probe points away from the horizontal part bodies.
    for p in PARTS[:3]:
        c0,r = p['p1']; c1,_ = p['p2']
        assert abs(c1-c0)*PITCH_MM >= 12.7 - 1e-9
        for c in range(min(c0,c1)+1, max(c0,c1)):
            assert (c,r) not in used, ('part body collision',p['name'],(c,r))
            assert (c,r) not in {h for _,h,_ in PROBES}
    n = Nets()
    for c in range(LAST_COL+1):
        for rows in ('ABCDE','FGHIJ'):
            for r in rows[1:]: n.union((c,rows[0]),(c,r))
    for r in RAILS:
        for section in (0,1):
            hs=[(c,r) for c in range(LAST_COL+1) if rail_hole(c) and rail_section(c)==section]
            for h in hs[1:]: n.union(hs[0],h)
    for a,b in WIRES: n.union(a,b)
    expected = {'GND':(0,'TG'),'V-':(0,'TV'),'V+':(0,'BV'),
                'IN+':(5,'I'),'IN-':(6,'I'),'OUT':(5,'E'),'TIP':JACK['TIP']}
    assert len({n.root(h) for h in expected.values()}) == len(expected)
    assert n.same((4,'E'), expected['GND']) and n.same((4,'I'), expected['GND'])
    assert n.same((6,'E'), expected['GND'])
    assert n.same((7,'E'), expected['V-']) and n.same((7,'I'),expected['V+'])
    for name,node in [('A','IN+'),('B','IN-'),('G','GND'),('V-','V-'),('0 V','GND'),('V+','V+'),('GND 점퍼','GND')]:
        assert n.same(POSTS[name],expected[node])
    for p,node in zip(PARTS[:2],('IN+','IN-')):
        assert p['value']==1e6
        assert n.same(p['p1'],expected[node]) and n.same(p['p2'],expected['GND'])
    assert n.same(PARTS[2]['p1'],expected['OUT']) and n.same(PARTS[2]['p2'],expected['TIP'])
    for p,node in zip(PARTS[3:],('V-','V+')):
        assert {n.root(p['p1']),n.root(p['p2'])} == {n.root(expected[node]),n.root(expected['GND'])}
    for name,h in JACK.items():
        assert n.same(h,expected['TIP' if name=='TIP' else 'GND'])
    # 전극 구멍은 왼쪽부터 지렁이 위 순서(B · A · G)다 — 선이 꼬이지 않게
    assert POSTS['B'][0] < POSTS['A'][0] < POSTS['G'][0], '전극 구멍 순서 B · A · G'
    # 잭 네 선은 한 행 연속 네 칸, 순서 S · R2 · R1 · T(브레이크아웃 핀 순서) — 자극기 보드와 같다
    js = [JACK[k] for k in ('SLEEVE','RING2','RING1','TIP')]
    assert len({h[1] for h in js}) == 1 and [h[0] for h in js] == list(range(js[0][0], js[0][0]+4)), '잭 한 줄'
    # Cout 몸통 둘레(위아래 행)에 다른 것을 꽂지 않는다 — 474 가 커서 손이 안 들어간다
    c0,c1 = sorted((PARTS[2]['p1'][0], PARTS[2]['p2'][0]))
    near = {(c,r) for c in range(c0+1,c1) for r in 'FGHIJ'}
    assert not near.intersection(used), ('Cout 둘레', near.intersection(used))
    for name,h,node in PROBES: assert n.same(h,expected[node]), (name,h,node)
    for start in (0,6,12,18,24,30):
        assert all(rail_hole(c) for c in range(start,start+5))
        assert not rail_hole(start+5)
    assert not n.same((28,'TG'),(30,'TG'))
    print(f'PASS: {len(WIRES)} jumpers, 5 passive parts, module pin mapping, rail isolation, 7 free probes, differential inputs, output jack.')
    print('PASS: 전극 구멍 왼쪽부터 B · A · G, 잭 네 선 F행 한 줄(S · R2 · R1 · T), Cout 둘레 비어 있음.')
    print('PASS: rail groups have five holes, including columns 30-34. Terminal pitch stays 2.54 mm across all columns.')
    print('Scope: layout and connectivity checks only; physical module fit and analog operation require bench tests.')
    return n

if __name__ == '__main__':
    check()
