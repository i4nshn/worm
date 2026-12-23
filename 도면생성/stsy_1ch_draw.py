#!/usr/bin/env python3
"""단일 차동 채널 A3 가로 1장 조립 검토도.

Run: cd 도면생성 && python3 stsy_1ch_draw.py
필요: cairosvg 또는 Inkscape 명령행 · Noto Sans CJK KR 글꼴.
결선을 그리고 검사할 뿐, 증폭기의 실물 동작을 모의하거나 보증하지 않는다.
결선 자료는 전부 stsy_1ch_data.py 에 있다.
"""
from pathlib import Path
from html import escape
import os
import stsy_1ch_data as D

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '장치' / '그림'
PDF_OUT = ROOT / '장치'
INK, MUT = '#172c3b', '#526674'
BLUE, GREEN, PURPLE, PINK = '#2467a7', '#008477', '#80419d', '#cf187d'
RED = '#a7352c'
o = []

def t(x, y, s, fs=3, color=INK, weight=400, anchor='start'):
    # Use installed regular faces for stable PDF text and consistent labels.
    o.append(f'<text x="{x}" y="{y}" font-size="{fs}" fill="{color}" font-weight="400" text-anchor="{anchor}">{escape(str(s))}</text>')

def box(x,y,w,h,fill='white',stroke='none',sw=.25,rx=1):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

def line(points,color=INK,sw=.5,halo=False,dash=None):
    ps=' '.join(f'{x},{y}' for x,y in points)
    if halo:
        o.append(f'<polyline points="{ps}" fill="none" stroke="white" stroke-width="{sw+1}" stroke-linejoin="round"/>')
    ds=f' stroke-dasharray="{dash}"' if dash else ''
    o.append(f'<polyline points="{ps}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"{ds}/>')

def dot(x,y,r=.8,color=INK):
    o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')

def badge(x,y,s,color=BLUE):
    box(x-2.3,y-1.8,4.6,3.6,'white',color,.25,1)
    t(x,y+.9,s,2.45,color,500,'middle')

X0,P=78,5
YY=dict(zip('ABCDE',[77,82,87,92,97]))
YY.update(dict(zip('FGHIJ',[112,117,122,127,132])))
YY.update(TV=58,TG=63,BG=148,BV=153)
def xy(h): return (X0+P*h[0],YY[h[1]])

def jump(i, mids=(), label=None):
    a,b=D.WIRES[i-1]
    pts=[xy(a),*mids,xy(b)]
    line(pts,BLUE,.66,True)
    for h in (a,b): dot(*xy(h),.82,BLUE)
    if label: badge(*label,str(i))

def text_lines(x,y,lines,fs=2.8,gap=4,color=INK):
    for j,s in enumerate(lines): t(x,y+j*gap,s,fs,color)

def external(name,pts,color):
    h=xy(D.POSTS[name]); line([*pts,h],color,.8,True); dot(*h,1,color)

def render(svg_text, svg_file, png_file, pdf_file, png_width):
    """Inkscape 로 뽑고, 없으면 cairosvg 로 대신한다.

    ★ Inkscape 를 먼저 쓴다. 이 도면의 글꼴은 「DejaVu Sans, Noto Sans CJK KR」
    순서인데, cairosvg 는 글자 하나하나에 대한 글꼴 되돌림을 하지 않아
    한글이 전부 네모(두부)로 나온다. Inkscape 는 글자마다 되돌린다.
    cairosvg 로 뽑을 때는 한글이 깨지지 않았는지 반드시 눈으로 본다.
    """
    import shutil, subprocess, tempfile
    inkscape = shutil.which('inkscape')
    if inkscape:
        # 기존 출력 파일에 바로 덮어쓸 때 Inkscape 가 드물게 0바이트 파일을 남긴다.
        # 작업 폴더 밖 임시 디렉터리에서 완성·확인한 뒤 옮긴다.
        tmp = tempfile.mkdtemp(prefix='stsy-render-')
        png_tmp, pdf_tmp = f'{tmp}/drawing.png', f'{tmp}/drawing.pdf'
        try:
            subprocess.run([inkscape, str(svg_file), '--export-type=png',
                            f'--export-filename={png_tmp}',
                            f'--export-width={png_width}'], check=True)
            subprocess.run([inkscape, str(svg_file), '--export-type=pdf',
                            f'--export-filename={pdf_tmp}'], check=True)
            if not os.path.getsize(png_tmp) or not os.path.getsize(pdf_tmp):
                raise RuntimeError('Inkscape 가 빈 PNG/PDF 를 만들었다')
            shutil.move(png_tmp, png_file)
            shutil.move(pdf_tmp, pdf_file)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        return
    import cairosvg
    print('⚠ Inkscape 가 없어 cairosvg 로 뽑는다 — 한글이 네모로 나올 수 있다')
    cairosvg.svg2png(bytestring=svg_text.encode('utf-8'), write_to=str(png_file),
                     output_width=png_width)
    cairosvg.svg2pdf(bytestring=svg_text.encode('utf-8'), write_to=str(pdf_file))

def draw():
    D.check()
    o.clear()
    o.append('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="420mm" height="297mm" viewBox="0 0 420 297">')
    o.append('<g font-family="DejaVu Sans, Noto Sans CJK KR, sans-serif">')
    box(0,0,420,297,'white')
    t(10,15,'STSY | 1채널 차동 신경신호 기록 장치',6.2,INK,600)
    t(10,22,f'브레드보드 1개 · AD623 모듈 1개(트리머 {D.TRIMMER_DEG}° · 이득 {D.GAIN:g} 배 — 돌리지 않는다) · 기록 전극 A/B · G 선은 자극− 핀에 · 양전원 ±4.5 V',3.4)
    t(410,13,'A3 가로 / 1장',3.2,MUT,500,'end')
    t(410,19,'2026-11-14 밤 · 측정 배치(G 선 → 자극− · GND 점퍼 · 이득 11.9 배)',2.9,MUT,400,'end')
    box(10,27,400,10,'#fff2da')
    t(14,33.6,'배선 모델 검사 통과 ≠ 실물 작동 검증. 모듈 실크·레일 도통을 먼저 확인하고, 아래 ①~⑥을 순서대로 통과시킨다.',3.35,RED,500)

    # Breadboard: geometric holes and electrical continuity are independent.
    t(68,45,'사용 구간 0~36열 확대도',3.7,INK,500)
    t(279,45,'그림 좌표는 0부터 시작',2.65,MUT,400,'end')
    box(68,49,211,110,'#f7f8fa','#bcc8d0',.4,2)
    box(72,101,199,7,'#dce3e8',rx=0)
    for c in range(37):
        x=X0+c*P
        for r in D.ROWS:
            y=YY[r]
            if r in 'AF':
                box(x-.7,y-.7,1.4,21.4,'#e0e6ec',rx=.3)
            box(x-.65,y-.65,1.3,1.3,'#9eabb5',rx=.15)
    for r in D.ROWS:
        t(74,YY[r]+.85,r,2.4,MUT,500,'middle')
        t(264,YY[r]+.85,r,2.4,MUT,500,'middle')
    for r in D.RAILS:
        y=YY[r]
        for lo,hi in [(0,28),(30,36)]:
            line([(X0+lo*P-2,y),(X0+hi*P+2,y)],'#dae1e8',2.7)
        for c in range(37):
            if D.rail_hole(c): box(X0+c*P-.65,y-.65,1.3,1.3,'#9eabb5',rx=.15)
        t(74,y+.85,r,2.3,MUT,500,'end')
        t(263,y+.8,{'TV':'V-','TG':'GND','BG':'GND','BV':'V+'}[r],2.6,INK)
    # Preserve 30,31,32,33,34 as five holes. Only copper is split.
    for y in (55,65,145,155):
        line([(221,y),(225,y)],RED,.3)
    t(245,52.5,'오른쪽 레일 미사용',2.4,RED,400,'middle')
    for y in (83,127):
        line([(274,y),(277,y-3),(279,y),(282,y-3)],MUT,.4)
    t(155,105.8,'같은 열 A~E / F~J는 각각 도통 · 중앙 홈 양쪽은 절연',2.5,MUT,400,'middle')

    # Insulated wires use separate routes; only terminal dots connect.
    jump(1,label=(88,102))
    jump(2,label=(98,74.5))
    jump(3,label=(98,143))
    jump(4,label=(108,74.5))
    jump(5,label=(113,74.5))
    jump(6,label=(113,143))
    jump(7,[(103,137.5),(170,137.5),(170,127)],(150,137.5))
    jump(8,[(108,135),(133,135)],(120,135))
    jump(9,label=(158,142.5))
    jump(10,[(193,144),(198,144)],(191,142.5))
    jump(11,[(103,80),(128,80)],(121,80))
    jump(12,label=(178,87))
    jump(13,label=(247.5,93))
    for k,i in enumerate((14,15,16)):      # 잭 접지 셋 — J행에서 GND 레일로 곧게
        x,_=xy(D.WIRES[i-1][0]); jump(i,label=(x,142.2 if k!=1 else 145.2))

    # Module dimensions remain illustrative; header and obstruction use repo model.
    box(94,93.5,24,36,'#336f82','#184e60',.5,1.2)
    box(99,100,14,7,'#c4d4de',rx=.5)
    t(106,104.6,'AD623',2.85,INK,500,'middle')
    o.append('<circle cx="106" cy="113" r="3" fill="#298eca" stroke="white" stroke-width=".3"/>')
    line([(104,113),(108,113)],'white',.5)
    t(106,120.5,'트리머 위',2.5,'white',400,'middle')
    t(106,124,'글씨면 아래',2.25,'white',400,'middle')
    c0,_,_,_,top_names,bottom_names,top_row,bottom_row=D.MODULE
    for row,names in [(top_row,top_names),(bottom_row,bottom_names)]:
        for c,s in zip(range(c0,c0+4),names):
            x,y=xy((c,row)); dot(x,y,1,'#dfc574')
            t(x,y+(-4.7 if row==top_row else 4.2),s.replace('−','-'),2.05,INK,500,'middle')

    for p in D.PARTS:
        x1,y1=xy(p['p1']); x2,y2=xy(p['p2'])
        line([(x1,y1),(x2,y2)],'#7b7d79',.5)
        if p['kind']=='R':
            # 색띠는 그리지 않는다 — 저항은 멀티미터로 재서 고른다.
            xm=(x1+x2)/2; box(xm-6.2,y1-1.5,12.4,3,'#e8d3a6','#937a4d',.25,.6)
            t(xm,y1+1,p['label'],2.4,INK,500,'middle')
            t(xm,y1-3.3,p['name'],2.6,INK,500,'middle')
        elif y1==y2:
            xm=(x1+x2)/2; box(xm-7,y1-2.7,14,5.4,'#ede08e','#988939',.3,.5)
            t(xm,y1+.9,'474',2.8,INK,500,'middle')
            t(xm+3,y1-4.4,'Cout',2.6,INK,500,'middle')
        else:
            ym=(y1+y2)/2; box(x1-2,ym-1.3,4,2.6,'#aed2e4','#4b849e',.3,.8)
            t(x1+3.2,ym+.8,'104',2.25,MUT)
        for h in (p['p1'],p['p2']): dot(*xy(h),.72,'#5e625a')

    # Two actual 3-cell battery holders, not a resistor-based midpoint.
    t(10,45,'전원 | 3구 홀더 2개',3.6,INK,500)
    for y,name in [(54,'H+：1.5 V × 3'),(85,'H-：1.5 V × 3')]:
        box(10,y,38,23,'#f0e9f6','#ac95bd',.35,1.5)
        t(13,y+5,name,2.9,PURPLE,500)
        for j in range(3):
            box(14+j*10,y+8,8,10,'#dad1df','#836c90',.3,.7)
            t(18+j*10,y+14,'1.5',2.2,PURPLE,400,'middle')
        t(45.5,y+11,'+',3,RED,500)
        t(45.5,y+21,'-',3,INK,500)
    # Holder positives and negatives end at exact reserved holes.
    external('V+',[(48,64),(55,64),(55,161),(83,161)],PURPLE)
    line([(48,74),(59,74),(59,81)],PURPLE,.8,True)
    line([(48,95),(59,95),(59,81)],PURPLE,.8,True)
    external('0 V',[(59,81),(62,81),(62,66),(83,66)],PURPLE)
    dot(59,81,1,PURPLE); t(11,82,'H+ 검정 + H- 빨강 = 0 V',2.6,PURPLE)
    external('V-',[(48,105),(65,105),(65,54),(83,54)],PURPLE)
    t(10,113,'중점은 두 홀더의 직렬 접속점.',2.65,MUT)
    t(10,117,'레일 인쇄 색보다 V+/0/V-를 따른다.',2.35,MUT)

    # Surface-electrode overview. Spacings are stated as numbers, not to scale:
    # the chamber shape is undecided, so drawing them to scale would imply a design.
    t(10,125,'기록 전극',3.5,INK,500)
    # 지렁이 위 순서 그대로 — 진입 쪽(자극)이 오른쪽, 왼쪽부터 B · A · G (장치/전극배치.pdf).
    o.append('<path d="M 37,139 C 34,130 27,132 22,140 S 10,151 5,144" fill="none" stroke="#c79484" stroke-width="7" stroke-linecap="round"/>')
    # A–B dimension line above the worm.
    line([(31,130.5),(31,133.5)],GREEN,.35); line([(21,130.5),(21,138.5)],GREEN,.35)
    line([(21,130.5),(31,130.5)],GREEN,.35)
    t(26,129.4,f'{D.AB_MM:g} mm',2.5,GREEN,500,'middle')
    # Stimulus site: a bipolar pair. Only the marks and the distance are drawn.
    # The cathode is the reference point — excitation starts under it.
    o.append('<path d="M 46,147 l -3,-2.2 l 0,4.4 Z" fill="'+MUT+'"/>')
    o.append('<path d="M 46,154.5 l -3,-2.2 l 0,4.4 Z" fill="'+MUT+'"/>')
    t(52,126,'자극 쌍',2.4,MUT,500,'end')
    t(52,129.5,f'A ← {D.STIM_TO_A_MM:g} mm',2.2,MUT,500,'end')
    t(47.6,148.2,'−',3,MUT,600)
    t(47.6,155.7,'+',3,MUT,600)
    line([(43,147),(31,147)],MUT,.35,False,'1.2 1')
    line([(31,144.5),(31,147.8)],MUT,.35)
    # Labels sit clear of the dimension lines above and beside each dot.
    for x,y,s,dx,dy in [(31,136,'A',-4.2,-1.4),(21,141,'B',-5,.5)]:
        dot(x,y,1.3,GREEN); t(x+dx,y+dy,s,3,GREEN,500)
    o.append(f'<circle cx="37" cy="137" r="1.2" fill="white" stroke="{MUT}" stroke-width=".4"/>')   # G 핀 — 꽂아 두되 선 없음
    t(38.8,141.2,'G 핀(선 없음)',1.9,MUT,500)
    external('B',[(21,141),(21,163),(131,163),(131,122)],GREEN)
    external('A',[(31,136),(31,167),(166,167),(166,122)],GREEN)
    # G 선(흰색)은 G 핀이 아니라 자극− 핀에 물린다(2026-11-14 밤)
    external('G',[(43,147),(41,150.5),(41,171),(178,171)],GREEN)
    dot(43,147,1.2,GREEN)
    for name in ('A','B'):
        x,y=xy(D.POSTS[name]); t(x+1.6,y+4.2,name,2.9,GREEN,500)
    x,y=xy(D.POSTS['G']); t(x+2,y-1.7,'G',2.9,GREEN,500)
    t(10,175.2,'A→IN+ / B→IN- / G 선(흰색)은 자극− 핀에 물린다 · 구멍은 왼쪽부터 B · A · G',2.9,GREEN,500)
    t(10,179.8,'G 핀은 꽂아 두되 선을 달지 않는다. A · B 선은 꼬아 묶는다. 꼬리가 자극 쪽 · 배가 핀 쪽.',2.65)
    text_lines(10,184.5,[
        f'간격: A–B {D.AB_MM:g} mm · 음극→G {D.STIM_TO_G_MM:g} mm · 음극→A {D.STIM_TO_A_MM:g} mm. 챔버 모양은 미정.',
        '기준은 음극(−) — 발화가 그 아래서 시작한다. 양극(+)은 진입 쪽, G 는 음극과 A 사이.',
        '그림은 위치 개념도 · 실측해 기록한다. 전극선은 보드 옆 · 빨대 옆에서 테이프로 책상에 붙인다.',
    ],2.5,4.2,MUT)

    # Four separate jack-breakout leads: do not pretend its body fits 2.54 mm.
    # 네 선은 F행 한 줄(S · R2 · R1 · T). 홈 위로 올라가 오른쪽 잭으로 곧게 간다 — 순서가 그대로라 꼬이지 않는다.
    order=('SLEEVE','RING2','RING1','TIP')
    short={'SLEEVE':'S','RING2':'R2','RING1':'R1','TIP':'T'}
    lanes=[]
    for k,name in enumerate(order):
        x,y=xy(D.JACK[name])
        yl=101.4+k*2.2                         # 왼쪽 선이 위 차선 — 서로 건너지 않는다
        line([(x,y),(x,yl),(264,yl)],GREEN,.7,True); dot(x,y,.9,GREEN)
        t(x,y+4.4,short[name],2.2,GREEN,600,'middle')
        lanes.append(yl)
    box(264,99.2,14,lanes[-1]-99.2+2.4,'#e1ecea','#56857e',.4,.8)
    for k,name in enumerate(order):
        t(265.2,lanes[k]+.7,short[name],1.9,INK,500)
    t(271,96.8,'3.5 mm 잭',2.2,INK,500,'middle')

    # 자극기 보드와는 전선으로 잇지 않는다.
    box(132,176,50,14,'#f0e9f6','#ac95bd',.35,1.2)
    t(135,182,'자극기 보드',2.75,PURPLE,500)
    sj=__import__('stsy_stim_data').POSTS['GND 점퍼']
    t(135,187,f'GND 점퍼 한 가닥 → 자극기 {sj[0]}{sj[1]}',2.4,MUT)
    external('GND 점퍼',[(182,184),(218,184)],BLUE)
    x,y=xy(D.POSTS['GND 점퍼']); t(x+2,y+5.5,'GND 점퍼',2.1,BLUE,500)
    # Independent audio cable route to interface.
    line([(278,105),(281,105),(281,77),(291,77)],'#343b40',1.4,True)

    # Free probe locations overlay; labels are separate from occupied holes.
    for name,h,node in D.PROBES:
        x,y=xy(h)
        o.append(f'<path d="M{x},{y-1.7} L{x+1.7},{y} L{x},{y+1.7} L{x-1.7},{y} Z" fill="white" stroke="{PINK}" stroke-width=".55"/>')
        offsets={'P0':(3.1,2.2),'P1':(3.1,-.8),'P2':(3.1,1),'P3':(-3,-3.4),'P4':(-3,-3.4),'P5':(3,1),'P6':(3,1)}
        dx,dy=offsets[name]; t(x+dx,y+dy,name,2.65,PINK,500)

    # Put all column labels on top, so a jumper cannot erase a column number.
    for c in range(37):
        x=X0+c*P
        for y in (71,140):
            box(x-1.5,y-2.2,3,2.7,'#f7f8fa',rx=.25)
            t(x,y,c,2.1,MUT,400,'middle')

    # M-Track settings and exact signal mapping.
    box(287,41,123,55,'#edf3f6','#becdd5',.35,1.5)
    t(292,48,'M-Track Duo',4.3,INK,500)
    t(292,54,'INPUT 1：6.35 mm / INST',3.2,INK,500)
    text_lines(292,59,['+48 V OFF · GAIN 최소에서 시작','3.5 mm T → 6.35 mm Tip (신호)','S·R1·R2 → Sleeve / Ring도 접지 확인'],2.8,4.3)
    dot(294,77,2,'#3a4851'); t(299,78,'1',3.2)
    o.append('<circle cx="324" cy="77" r="2" fill="white" stroke="#70818b" stroke-width=".5"/>')
    t(329,78,'2 비움',3,MUT)
    t(292,85,'USB → PC / Audacity',3.2,INK,500)
    t(292,91,'입력 1 만 · 노브 5 · 48 kHz · 자극기는 M-Track 에 안 꽂는다',2.8)

    # Diagnostic worksheet, contained entirely on this page.
    t(288,103,'멀티미터 & 고장 분기',4.2,INK,500)
    box(287,107,123,17.5,'#fcebf4',rx=1)
    text_lines(291,112,['◇ P0~P6는 빈 탐침 구멍. 검정 리드는 P0(12TG).','리드선 COM / VΩ 단자. 전원 ON에서는 DC V만.'],2.85,4.4)
    t(291,121,'★ 멀티미터가 없다 — 도통(①·④)은 자극기 A0 탐침으로 본다(조립도_자극기 「도통 검사」).',2.7,RED,500)
    steps=[
        ('① 전원 OFF · 레일 / 저항',[
         '배터리·USB·전극·모듈을 모두 분리한다.',
         'V+↔GND / V-↔GND / V+↔V- 지속 도통이면 중지.',
         '단절 확인: 같은 레일 28↔30열은 실물로 측정.',
         'P3↔P0, P4↔P0 ≈ 1 MΩ(저항 공차 이내).',
         '0 Ω 쪽: 입력 단락 / OL: 저항·점퍼 누락 의심.']),
        ('② 모듈 없이 전원만 ON',[
         'P1(12TV) ≈ -4.5 V / P2(12BV) ≈ +4.5 V.',
         '새 전지·잔량에 따라 실제 전압은 달라진다.',
         '부호 반대: 홀더 극성 / 한쪽 0 V: 접속·전지 확인.',
         'P2↔P1 ≈ 전체 전압(명목 9 V). 확인 뒤 OFF.']),
        ('③ 모듈 영점 확인 · 전극은 분리',[
         '모듈 장착. 임시로 P3·P4를 GND에 연결한 뒤 ON.',
         'P5(10D) DC ≈ 0 V 쪽이어야 한다(정확한 0 아님).',
         '전원 쪽 수 V에 고정: 포화 의심 → 즉시 OFF.',
         'REF·±VS·GND·모듈 방향 확인, 이득 낮춰 재검사.']),
        ('④ 전극 연결 · 입력 단락 제거',[
         'OFF 후 임시 단락을 빼고 A/B/G 연결, 다시 ON.',
         'P3/P4는 입력 DC 참고값. 접촉·환경에 따라 변함.',
         'P5가 수 V에 붙으면 전극 DC 차·접촉·이득 점검.',
         '접지가 맞아도 큰 입력 DC 차는 차동으로 증폭됨.']),
        ('⑤ M-Track 연결 · Cout 앞/뒤 비교',[
         '+48 V OFF / INST / GAIN 최소. 연결 뒤 안정화.',
         'P6(28H) DC ≈ 0 V: Cout 뒤 DC 차단 확인용.',
         'P6≈0 V여도 P5 포화는 가능. P5도 반드시 확인.',
         '무파형: 잭 핀·케이블 도통, 입력 장치·게인 점검.']),
        ('⑥ Audacity에서 잡음·포화 확인',[
         '출력 DC 정상만으로 신경신호 검증이 끝나지 않음.',
         '평평한 꼭대기: 증폭기 / 인터페이스 게인 낮춰 확인.',
         '50/60 Hz 우세: 전극 접촉·GND·배선 길이 점검.',
         '신호 미검출 ≠ 발화 없음. 실제 기록으로 검증.']),
    ]
    y=128.5
    for k,(title,lines_) in enumerate(steps):
        height=6+len(lines_)*3.85
        box(287,y-1,123,height,'#f3f6f8' if k%2==0 else 'white',rx=0)
        t(290,y+3,title,3.15,INK,500)
        text_lines(290,y+7.2,lines_,2.66,3.85)
        y+=height+1.2

    # Bottom schedule: complete construction endpoints, independent of routes.
    line([(10,196),(279,196)],'#bfcbd3',.35)
    t(10,202,f'점퍼선 {len(D.WIRES)}개 | 각 번호의 두 구멍만 연결',3.7,INK,500)
    t(188,202,'부품 / 외부 접속',3.7,INK,500)
    for block in range(2):
        xx=10+block*88
        box(xx,206,85,5.7,'#e7edf2',rx=0)
        t(xx+1,210,'번호',2.55,MUT); t(xx+11,210,'시작 ↔ 끝',2.55,MUT); t(xx+45,210,'역할',2.55,MUT)
        half=(len(D.WIRES)+1)//2
        for j in range(half):
            i=block*half+j
            if i>=len(D.WIRES): break
            a,b=D.WIRES[i]; yy=215+j*5
            if j%2==0: box(xx,yy-3.2,85,5,'#f6f8fa',rx=0)
            t(xx+2,yy,i+1,2.75,BLUE,500)
            t(xx+11,yy,f'{D.hole_name(a)} ↔ {D.hole_name(b)}',2.85)
            t(xx+45,yy,D.WIRE_ROLES[i],2.65)
    yy=211
    for p in D.PARTS:
        t(188,yy,f'{p["name"]}  {p["label"]}',2.9,INK,500)
        t(279,yy,f'{D.hole_name(p["p1"])} ↔ {D.hole_name(p["p2"])}',2.8,INK,400,'end')
        yy+=5.2
    text_lines(188,yy+1,[
        'Cout·104는 무극성. 1 MΩ은 두 입력에 각각 1개.',
        '전원: V- 1TV / 0 V 1TG / V+ 1BV',
        '전극: ' + ' / '.join(f'{k} {D.hole_name(D.POSTS[k])}' for k in ('A','B','G')),
        '잭: ' + ' / '.join(f'{k} {D.hole_name(D.JACK[n])}' for k,n in (('S','SLEEVE'),('R2','RING2'),('R1','RING1'),('T','TIP'))),
        f'GND 점퍼: {D.hole_name(D.POSTS["GND 점퍼"])} ↔ 자극기 보드 19BG. 그 밖에는 자극기와 잇지 않는다.',
    ],2.65,4.3)
    # Explicit geometric / safety limitations prevent false precision.
    box(10,256,269,23,'#f3f5f6',rx=1)
    text_lines(13,261,[
        '기하: 터미널 열 간격 2.54 mm 기준. 모든 열 동일 / 레일 5홀 + 1칸 공백. 30~34열도 5홀.',
        '연속성: 같은 열 A~E / F~J만 묶임. 레일 28|30 분할은 가정이며 실물 도통 검사가 우선.',
        '실물: 보드 오른쪽 나머지는 생략. 모듈 외형·핀 방향·104 다리 간격·잭 핀명은 장착 전에 확인.',
        '안전: 배선 변경은 OFF. USB 연결 시 배터리 회로도 PC 접지와 연결됨. 인체 연결 금지.',
    ],2.75,4.6)
    line([(10,283),(410,283)],'#bfcbd3',.3)
    t(10,288,'선: 파랑 점퍼 / 보라 전원 / 초록 외부 리드 / 검정 오디오 · 점 없는 교차는 접속 아님 · 분홍 마름모는 탐침',2.55,MUT)
    sources=[
        (10,'기준: 도면생성/stsy_1ch_data.py',None),
        (145,'AD623 Rev.G, pp.24~27','https://www.analog.com/media/en/technical-documentation/data-sheets/AD623.pdf'),
        (235,'M-Track Duo Guide v1.5, pp.6,26','https://cdn.inmusicbrands.com/m-audio/maudio_documentation/M-Track%20Duo%20-%20User%20Guide%20-%20v1.5.pdf'),
    ]
    for x,label,url in sources:
        if url: o.append(f'<a xlink:href="{escape(url,quote=True)}">')
        t(x,293,label,2.5,BLUE)
        if url: o.append('</a>')
    t(410,293,'설계·결선 검토용 / 1 of 1',2.5,MUT,400,'end')
    o.append('</g></svg>')
    OUT.mkdir(parents=True,exist_ok=True)
    PDF_OUT.mkdir(parents=True,exist_ok=True)
    svg=OUT/'조립도_단일채널.svg'
    png=OUT/'조립도_단일채널.png'
    pdf=PDF_OUT/'조립도_단일채널.pdf'
    svg_text='\n'.join(o)
    svg.write_text(svg_text,encoding='utf-8')
    render(svg_text,svg,png,pdf,3600)
    print(f'저장: {svg} · {png} · {pdf}')

if __name__=='__main__': draw()
