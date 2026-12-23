"""개체 추적표 — 날짜 폴더의 녹음을 성분 분석(find_components)으로 돌려 개체마다 일차별로 나란히 놓는다.

쓰는 법:
  python3 분석/추적표.py --시작 2026-11-23 데이터/2026-11-23 데이터/2026-11-24 … [--캐시 폴더] [--그림 폴더]
      --시작 은 노출 시작일(꼭 준다) — 노출마다 다르다(2026-11-14 · 2026-11-23).
      --캐시 를 주면 파일마다 결과를 그 폴더에 json 으로 두고 다시 쓴다(녹음 · 코드가 바뀌면 새로 계산). 저장소 밖에 둔다.
      --그림 을 주면 그 폴더에 두 장을 그린다 — 일차별_겹침.png(개체마다 일차별 평균 파형 · 색 = 일차 · 점 = MGF 도착)
                                                  · 일차별_속도.png(군마다 개체 속도의 가는 선 · 군 평균의 굵은 선 · 일차마다 n)

파일 이름: 날짜_군_통[_조건…]_모노_….flac — 군은 대조 · 구리 + 농도(구리400 · 구리600 …) · 탄산칼슘,
  조건은 탄산칼슘 · 죽은개체 · 구리 + 농도(탄산칼슘군을 구리 흙으로 옮긴 뒤 — 예: 2026-11-26_탄산칼슘_1_구리400_모노_….flac).
  탄산칼슘군은 옮긴 뒤에도 군 · 통이 그대로라 한 개체가 한 줄로 이어진다. 군 평균 · 속도 그림에서는 옮긴 농도로 나눠 묶는다(탄산칼슘→구리400).
일차 = 날짜 − 노출 시작일(--시작). 표는 대조 → 농도 낮은 순 → 탄산칼슘 → 통 번호 순.

표(일차마다):
  반응        O 있음 · ? 보류(1.5 ms 앞 골 — find_components) · X 없음 · 포화 = 최대 세기 발이 3발 미만이라 판정 안 함
  속도        50 mm ÷ MGF 도착(m/s · 흥분 지연 포함). 보류는 괄호 안에 골 시점(ms)
  운동뉴런    늦은 성분 — O 있음: 늦은 몫 ≥ 0.2 이고 늦은 꼭짓점 ≥ 잡음의 4 배 · △ 약함: 꼭짓점만 4 배 이상 · X 없음 ·
              – 잴 수 없음(반응 없음 · 도착이 3.1 ms 넘어 늦은 구간이 없다). 0.2 · 4 배는 2026-11-16 · 18 녹음을 보고 정한 경계다.
  역치        그 세기와 그보다 센 세기가 모두 반응하는 가장 약한 세기 단계(2 = 0.81 V … 6 = 3.69 V · 8 = 4.50 V 최대)
  첫 측정 대비  첫 「있음」 날 → 마지막 「있음」 날의 속도 변화(%)
  변화 · 판정  마지막 두 측정. 둘 다 「있음」이면 두 날의 95 % 범위가 겹치지 않을 때만 느려짐(악화) · 빨라짐(호전), 겹치면 같음.
              있음 → 없음 은 「반응 사라짐 · 악화」, 없음 → 있음 은 「반응 돌아옴 · 호전」. 죽은개체 는 「죽음」.
  확인        앞 날과 도착이 0.5 ms 넘게 옮겨 갔거나, 보류 · 포화 · 전압 비례(아티팩트 의심)면 적는다 — 그림을 눈으로 본다
"""
import datetime, hashlib, io, json, os, re, sys, contextlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import find_components as C

DAY_COLOR = ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17', '#6a4ce2', '#ec4647']   # 일차 순서대로
GROUP_COLOR = {'구리400': '#f2a600', '구리600': '#ee7fac', '탄산칼슘': '#008a17',
               '탄산칼슘→구리400': '#008a17', '탄산칼슘→구리600': '#6a4ce2'}                       # 없는 군은 회색
JUMP_MS = 0.5


def parse(name, start):
    m = re.match(r'(\d{4}-\d{2}-\d{2})_(대조|구리\d+|탄산칼슘)_(\d+)_(.*)\.flac$', name)
    if not m: return None
    tags = [t for t in ('탄산칼슘', '죽은개체') if t in m[4]] + re.findall(r'구리\d+', m[4])
    day = (datetime.date.fromisoformat(m[1]) - start).days
    return dict(군=m[2], 통=int(m[3]), 일차=day, 조건=tags)


def result(path, cache):
    key = None
    if cache:
        here = os.path.dirname(os.path.abspath(__file__))
        codes = ''.join(str(os.path.getmtime(os.path.join(here, c))) for c in ('find_components.py', 'find_ap_v3.py', 'find_ap_candidates_v2.py'))
        h = hashlib.sha1(f'{path}{os.path.getmtime(path)}{os.path.getsize(path)}{codes}'.encode()).hexdigest()[:16]
        key = os.path.join(cache, h + '.json')
        if os.path.exists(key): return json.load(open(key, encoding='utf-8'))
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        out, _ = C.components(path, 50.0)
    out = {k: (None if isinstance(v, float) and v != v else v) for k, v in out.items()}
    if key:
        os.makedirs(cache, exist_ok=True); json.dump(out, open(key, 'w', encoding='utf-8'), ensure_ascii=False)
    return out


def timing(r):
    """(도착 ms, 하한, 상한) — 「있음」만."""
    return (r['MGF_ms'], r.get('MGF_하한'), r.get('MGF_상한')) if r.get('등급') == '있음' else None


motor = C.motor


def mark_resp(r):
    g = r.get('등급', '')
    return 'O' if g == '있음' else '?' if g.startswith('보류') else '포화' if g.startswith('판정 안 함') else 'X'


def mark_motor(r):
    m = motor(r)
    return 'O' if m.startswith('있음') else '△' if m.startswith('약함') else 'X' if m.startswith('없음') else '–'


def change(r, prev):
    """(변화, 판정) — 이전에 잰 날과 비교."""
    rr, pr = mark_resp(r), mark_resp(prev)
    if pr == 'O' and rr == 'X': return '반응 사라짐', '악화'
    if pr == 'X' and rr == 'O': return '반응 돌아옴', '호전'
    t, pt = timing(r), timing(prev)
    if not (t and pt): return '–', '–'
    sure = t[1] > pt[2] or t[2] < pt[1]                                     # 두 날의 95 % 범위가 겹치지 않음
    v0, v1 = 50 / pt[0], 50 / t[0]
    pct = f'{(v1 - v0) / v0 * 100:+.0f} %'
    if not sure: return f'같음({pct})', '그대로'
    return (f'느려짐({pct})', '악화') if t[0] > pt[0] else (f'빨라짐({pct})', '호전')


def checks(seq):
    """seq — 일차 순서의 결과들. 눈으로 볼 것."""
    out = []
    for d, r in seq:
        g = r.get('등급', '')
        if g.startswith('보류'): out.append(f'{d}일 보류({r.get("보류_ms")} ms)')
        if g.startswith('판정 안 함'): out.append(f'{d}일 포화')
        if r.get('전압비례') == '의심': out.append(f'{d}일 전압 비례')
    t = [(d, timing(r)[0]) for d, r in seq if timing(r)]
    for (d0, a), (d1, b) in zip(t, t[1:]):
        if abs(b - a) > JUMP_MS: out.append(f'{d0}→{d1}일 도착 {b - a:+.2f} ms')
    return ' · '.join(out)


def gkey(g):
    """군 순서 — 대조 → 농도 순 → 탄산칼슘(→ 옮긴 농도 순)."""
    if g == '대조': return (0, 0)
    if g.startswith('탄산칼슘'): return (1, int(g.split('구리')[1]) if '구리' in g else 0)
    return (0, int(g[2:]))


def figures(rows, days, folder):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    import find_ap_v3 as A
    plt.rcParams.update({'font.family': A.korean_font(), 'font.size': 9, 'axes.unicode_minus': False})
    os.makedirs(folder, exist_ok=True)
    keys = sorted(rows); nc = 4; nr = (len(keys) + nc - 1) // nc
    fig, ax = plt.subplots(nr, nc, figsize=(4.2 * nc, 2.9 * nr), squeeze=False); ax = ax.ravel()
    for i, key in enumerate(keys):
        w = rows[key]; a = ax[i]
        a.axhspan(-C.DEPTH_K, C.DEPTH_K, color='#f0f0f0', zorder=0)
        for j, d in enumerate(days):
            if d not in w['날'] or not w['날'][d][0].get('_T'): continue
            r = w['날'][d][0]; c = DAY_COLOR[j % len(DAY_COLOR)]
            a.plot(r['_T'], r['_m'], color=c, lw=1.4, label=f'{d}일')
            t = timing(r)
            if t:
                y = np.interp(t[0], r['_T'], r['_m'])
                a.plot([t[0]], [y], 'o', ms=7, color=c, markeredgecolor='white', markeredgewidth=1.5, zorder=5)
        a.set_xlim(1.2, 4.6); a.set_xticks(np.arange(1.5, 4.6, 0.5)); a.grid(axis='x', color='#e0e0e0', lw=.6)
        for side in ('top', 'right'): a.spines[side].set_visible(False)
        a.set_title(f'{w["군"]} {w["통"]}', fontsize=10, loc='left')
        if i % nc == 0: a.set_ylabel('평균 파형 ÷ 잡음')
    for a in ax[len(keys):]: a.axis('off')
    from matplotlib.lines import Line2D
    fig.legend([Line2D([], [], color=DAY_COLOR[j % len(DAY_COLOR)], lw=2) for j in range(len(days))], [f'{d}일차' for d in days],
               loc='upper right', ncol=len(days), frameon=False, fontsize=10)
    fig.supxlabel('자극 시작 뒤 시간 (ms · 실제)'); fig.suptitle('일차별 평균 파형(0.1 ms 매끄럽게 · 잡음으로 나눔) — 점 = MGF 도착 · 띠 = 잡음 × 4.5', fontsize=11)
    plt.tight_layout(); plt.savefig(os.path.join(folder, '일차별_겹침.png'), dpi=110); plt.close(fig)
    # 속도 꺾은선 — 왼쪽 절대 속도 · 오른쪽 같은 개체의 첫 날 대비 %(첫 날 「있음」 개체만)
    groups = sorted({w['그룹'] for w in rows.values()}, key=gkey)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 5.2))
    for g in groups:
        c = GROUP_COLOR.get(g, '#888888'); mine = [w for w in rows.values() if w['그룹'] == g]
        speed = lambda w, d: 50 / timing(w['날'][d][0])[0] if d in w['날'] and timing(w['날'][d][0]) else None
        for w in mine:
            pts = [(d, speed(w, d)) for d in days if speed(w, d)]
            if len(pts) >= 2: a1.plot(*zip(*pts), color=c, lw=1, alpha=.4)
            for d, v in pts: a1.plot([d], [v], 'o', ms=4, color=c, alpha=.5)
            if speed(w, days[0]):
                pp = [(d, (speed(w, d) / speed(w, days[0]) - 1) * 100) for d in days if speed(w, d)]
                if len(pp) >= 2: a2.plot(*zip(*pp), color=c, lw=1, alpha=.4)
        m1 = [(d, np.mean(v), len(v)) for d in days for v in [[speed(w, d) for w in mine if speed(w, d)]] if v]
        m2 = [(d, np.mean(v), len(v)) for d in days for v in [[(speed(w, d) / speed(w, days[0]) - 1) * 100 for w in mine
                                                                 if speed(w, days[0]) and speed(w, d)]] if v]
        for a, mm in ((a1, m1), (a2, m2)):
            if mm: a.plot([m[0] for m in mm], [m[1] for m in mm], color=c, lw=2.6, marker='o', ms=9, markeredgecolor='white',
                          markeredgewidth=2, label=f'{g} (n {"·".join(str(m[2]) for m in mm)})', zorder=4)
    a2.axhline(0, color='#999999', lw=.8)
    for a, yl, t in ((a1, 'MGF 속도 (m/s · 50 mm ÷ 도착)', '속도 — 가는 선 = 개체 · 굵은 선 = 그날 「있음」 개체 평균'),
                     (a2, f'{days[0]}일차 대비 속도 변화 (%)', f'같은 개체의 {days[0]}일차 대비 — {days[0]}일차에 「있음」인 개체만')):
        a.set_xticks(days); a.set_xticklabels([f'{d}일차' for d in days]); a.set_ylabel(yl)
        a.grid(axis='y', color='#e6e6e6', lw=.6); a.set_title(t, fontsize=10, loc='left')
        for side in ('top', 'right'): a.spines[side].set_visible(False)
    h, l = a1.get_legend_handles_labels()
    fig.legend(h, l, loc='lower center', ncol=len(l), frameon=False, fontsize=8, title='군 (일차별 「있음」 개체 수)', title_fontsize=8)
    plt.tight_layout(rect=(0, 0.1, 1, 1)); plt.savefig(os.path.join(folder, '일차별_속도.png'), dpi=130); plt.close(fig)


def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    cache = folder = None
    if '--캐시' in a:
        i = a.index('--캐시'); cache = a[i + 1]; del a[i:i + 2]
    if '--그림' in a:
        i = a.index('--그림'); folder = a[i + 1]; del a[i:i + 2]
    if '--시작' not in a: sys.exit('--시작 YYYY-MM-DD(노출 시작일)를 준다\n' + __doc__)
    i = a.index('--시작'); start = datetime.date.fromisoformat(a[i + 1]); del a[i:i + 2]
    rows = {}
    for path_ in a:
        for f in sorted(os.listdir(path_)):
            info = parse(f, start)
            if not info: continue
            print(f'… {f}', file=sys.stderr, flush=True)
            r = result(os.path.join(path_, f), cache)
            g = info['군']
            key = (0 if g == '대조' else 10 ** 6 if g == '탄산칼슘' else int(g[2:]), info['통'])   # 대조 → 농도 순 → 탄산칼슘 → 통
            rows.setdefault(key, {'군': info['군'], '통': info['통'], '날': {}})
            rows[key]['날'][info['일차']] = (r, info['조건'])
    for w in rows.values():                                                   # 탄산칼슘군은 옮긴 구리 흙으로 나눠 묶는다
        cu = sorted({t for d in w['날'] for t in w['날'][d][1] if t.startswith('구리')})
        w['그룹'] = w['군'] + (f'→{cu[0]}' if w['군'] == '탄산칼슘' and cu else '')
    days = sorted({d for w in rows.values() for d in w['날']})
    print(f'일차 {" → ".join(map(str, days))} · 반응 O 있음 · ? 보류 · X 없음 · 운동뉴런 O 있음 · △ 약함 · X 없음 · – 잴 수 없음 · 속도 50 mm ÷ MGF 도착(m/s)')
    print()
    print('| 개체 | 반응 | 운동뉴런 | 속도 (m/s) | 역치 (세기) | 첫 측정 대비 | 변화(마지막 두 날) | 판정 | 확인 |')
    print('|---|---|---|---|---|---|---|---|---|')
    for key in sorted(rows):
        w = rows[key]
        tags = sorted({t for d in w['날'] for t in w['날'][d][1]})
        name = f'{w["군"]} {w["통"]}' + (f' · {"·".join(tags)}' if tags else '')
        resp, mot, spd, thr = [], [], [], []
        for d in days:
            if d not in w['날']:
                resp.append('·'); mot.append('·'); spd.append('·'); thr.append('·'); continue
            r = w['날'][d][0]; t = timing(r)
            resp.append(mark_resp(r)); mot.append(mark_motor(r) if t else '–')
            thr.append(str(r['역치']) if r.get('역치') and t else '–')
            spd.append(f'{50 / t[0]:.0f}' if t else f'({r["보류_ms"]} ms)' if r.get('보류_ms') else '–')
        seq = [(d, w['날'][d][0]) for d in days if d in w['날']]
        got = [r for _, r in seq]
        ch, verdict = change(got[-1], got[-2]) if len(got) >= 2 else ('–', '–')
        if '죽은개체' in tags: verdict = '죽음'
        ts = [timing(r)[0] for r in got if timing(r)]
        base = f'{(ts[0] / ts[-1] - 1) * 100:+.0f} %' if len(ts) >= 2 else '–'
        print(f'| {name} | {" → ".join(resp)} | {" → ".join(mot)} | {" → ".join(spd)} | {" → ".join(thr)} | {base} | {ch} | {verdict} | {checks(seq)} |')
    print()
    print('`·` 그날 녹음 없음 · `–` 값 없음. 「같음」은 두 날의 95 % 범위가 겹칠 때. 「첫 측정 대비」는 첫 「있음」 날 → 마지막 「있음」 날 속도 변화.')
    # 군별 평균 · 변화율
    print()
    print('| 군 | ' + ' | '.join(f'{d}일차 평균 (n)' for d in days) + f' | 개체별 {days[0]}일차 대비 평균 (n) |')
    print('|---|' + '---|' * (len(days) + 1))
    for g in sorted({w['그룹'] for w in rows.values()}, key=gkey):
        cells = []
        for d in days:
            v = [50 / timing(w['날'][d][0])[0] for w in rows.values() if w['그룹'] == g and d in w['날'] and timing(w['날'][d][0])]
            cells.append(f'{np.mean(v):.0f} ({len(v)})' if v else '–')
        pct = []
        for w in rows.values():
            if w['그룹'] != g or days[0] not in w['날'] or not timing(w['날'][days[0]][0]): continue
            last = [d for d in days[1:] if d in w['날'] and timing(w['날'][d][0])]
            if last: pct.append((timing(w['날'][days[0]][0])[0] / timing(w['날'][last[-1]][0])[0] - 1) * 100)
        print(f'| {g} | ' + ' | '.join(cells) + f' | {np.mean(pct):+.0f} % ({len(pct)}) |' if pct else f'| {g} | ' + ' | '.join(cells) + ' | – |')
    if folder: figures(rows, days, folder)


if __name__ == '__main__':
    main()
