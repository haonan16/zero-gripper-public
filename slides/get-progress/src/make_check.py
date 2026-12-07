"""Progress deck in the 3dws-equivariance talk style (1920x1080 stage, Inter, one red keyword per title)."""
import json, sys
from pathlib import Path

HERE = Path(__file__).parent
SEC = json.load(open(HERE / 'sec79.json'))
OUT = Path(sys.argv[1])
KW, INK, MUTED, FAINT = '#A3242A', '#1A1A1A', '#6B6B6B', '#C9C9C9'
RIGID, SINGLE, PAD, OBJ = '#9AA6B2', '#5F7387', '#D9A441', '#A3242A'


def section_svg(gap, obj_y=0.0, bridge=False, s=15.0, dims=True):
    d_body, d_opp = -gap / 2 - 1.3, gap / 2 + 1.3
    shapes = [(RIGID, p, d_opp) for p in SEC['opposing']] + [(PAD, p, d_opp) for p in SEC['opposing_pad']] \
        + [(SINGLE, p, d_body) for p in SEC['body']] + [(PAD, p, d_body) for p in SEC['pad']]
    if bridge:
        shapes.append(('BRIDGE', [[-11.1, -1.3], [11.1, -1.3], [11.1, 0], [-11.1, 0]], d_opp))
    xmin, xmax, ymin, ymax = -15, 15, -25, 25
    W, H = (xmax - xmin) * s, (ymax - ymin) * s
    X = lambda x: (x - xmin) * s
    Y = lambda y: (ymax - y) * s
    g = [f'<polygon fill="{PAD if c == "BRIDGE" else c}" stroke="{KW if c == "BRIDGE" else INK}" stroke-width="{5 if c == "BRIDGE" else 1}" points="{" ".join(f"{X(x):.1f},{Y(y + d):.1f}" for x, y in p)}"/>' for c, p, d in shapes]
    g.append(f'<rect fill="{OBJ}" x="{X(-1)}" y="{Y(obj_y + 1)}" width="{2 * s}" height="{2 * s}"/>')
    if dims and not bridge:
        yt = d_opp + 15.9 + 1.6
        g.append(f'<line stroke="{INK}" stroke-width="2" x1="{X(-5)}" y1="{Y(yt)}" x2="{X(5)}" y2="{Y(yt)}"/>'
                 f'<text x="{X(0)}" y="{Y(yt) - 10}" font-size="24" text-anchor="middle" fill="{INK}">10 mm slot</text>')
    if dims:
        yb = d_body - 15.9 - 1.6
        g.append(f'<line stroke="{INK}" stroke-width="2" x1="{X(-4.4)}" y1="{Y(yb)}" x2="{X(4.4)}" y2="{Y(yb)}"/>'
                 f'<text x="{X(0)}" y="{Y(yb) + 28}" font-size="24" text-anchor="middle" fill="{INK}">8.8 mm finger</text>')
    return f'<svg viewBox="0 0 {W:.0f} {H:.0f}" style="height:620px">' + ''.join(g) + '</svg>'


def status_chart():
    rows = [('completed', 2320, MUTED), ('no two-sided contact', 2613, KW),
            ('contact too deep (invalid)', 1152, FAINT), ('initial overlap (invalid)', 874, FAINT)]
    W, bh, gap, lx = 1080, 70, 46, 430
    H = len(rows) * (bh + gap)
    g = []
    for k, (name, n, c) in enumerate(rows):
        y = k * (bh + gap)
        w = n / 2613 * (W - lx - 140)
        g.append(f'<text x="{lx - 20}" y="{y + bh * .65}" font-size="28" text-anchor="end" fill="{INK}">{name}</text>'
                 f'<rect x="{lx}" y="{y}" width="{w:.0f}" height="{bh}" fill="{c}" rx="4"/>'
                 f'<text x="{lx + w + 14:.0f}" y="{y + bh * .65}" font-size="28" fill="{INK}">{n:,}</text>')
    return f'<svg viewBox="0 0 {W} {H}" style="width:1080px">' + ''.join(g) + '</svg>'


def torque_chart():
    # min over signs, centered cases c04 (Ø20) and c06 (Ø35), candidate g036_d05
    data = {'Ø20 mm': {'x': .461, 'y': .334, 'z': .114}, 'Ø35 mm': {'x': 1.0, 'y': .332, 'z': .258}}
    ceil = {'Ø20 mm': .20, 'Ø35 mm': .35}
    W, H, x0, y0, top = 1100, 640, 110, 560, 40
    sy = (y0 - top) / 1.0
    g = [f'<line x1="{x0}" y1="{y0}" x2="{W}" y2="{y0}" stroke="{INK}" stroke-width="2"/>']
    for v in [0, .5, 1.0]:
        y = y0 - v * sy
        g.append(f'<text x="{x0 - 14}" y="{y + 9}" font-size="24" text-anchor="end" fill="{MUTED}">{v:g}</text>')
    g.append(f'<line x1="{x0}" y1="{y0 - sy}" x2="{W}" y2="{y0 - sy}" stroke="{FAINT}" stroke-dasharray="8 8" stroke-width="2"/>'
             f'<text x="{W}" y="{y0 - sy - 12}" font-size="22" text-anchor="end" fill="{MUTED}">test limit 1 N·m</text>')
    g.append(f'<text x="30" y="{top + 260}" font-size="24" fill="{MUTED}" transform="rotate(-90 30 {top + 260})" text-anchor="middle">held torque (N·m)</text>')
    bw, gx = 92, 470
    labels = {'x': 'axis A', 'y': 'axis B', 'z': 'roll'}
    for gi, (name, axes) in enumerate(data.items()):
        bx = x0 + 60 + gi * gx
        for ai, (ax, v) in enumerate(axes.items()):
            x = bx + ai * (bw + 26)
            c = KW if ax == 'z' else '#9AA6B2'
            g.append(f'<rect x="{x}" y="{y0 - v * sy:.0f}" width="{bw}" height="{v * sy:.0f}" fill="{c}"/>'
                     f'<text x="{x + bw / 2}" y="{y0 + 30}" font-size="22" text-anchor="middle" fill="{MUTED}">{labels[ax]}</text>')
            if ax == 'z':
                yc = y0 - ceil[name] * sy
                g.append(f'<line x1="{x - 16}" y1="{yc:.0f}" x2="{x + bw + 16}" y2="{yc:.0f}" stroke="{INK}" stroke-width="3"/>'
                         f'<text x="{x + bw + 22}" y="{yc + 8:.0f}" font-size="22" fill="{INK}">μFr</text>')
        g.append(f'<text x="{bx + 165}" y="{y0 + 70}" font-size="28" text-anchor="middle" fill="{INK}">{name} handle</text>')
    return f'<svg viewBox="0 0 {W + 40} {H}" style="width:1100px">' + ''.join(g) + '</svg>'


def wedge_svg():
    import math
    def arrow(x1, y1, x2, y2):
        return f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{KW}" stroke-width="6" marker-end="url(#a)"/>'
    defs = f'<defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0,0L10,5L0,10z" fill="{KW}"/></marker></defs>'
    r, cx, cy = 86, 170, 190
    flat = (f'<g><rect x="20" y="{cy - r - 34}" width="300" height="34" fill="{RIGID}"/><rect x="20" y="{cy + r}" width="300" height="34" fill="{RIGID}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{SINGLE}"/>' + arrow(cx, cy - r - 80, cx, cy - r - 4) + arrow(cx, cy + r + 80, cx, cy + r + 4) +
            f'<text x="{cx}" y="400" font-size="30" text-anchor="middle" fill="{INK}">flat: N = F</text></g>')
    al = math.radians(30); ay = cy - r / math.sin(al)
    parts = []
    for sg in (-1, 1):
        d = (sg * math.sin(al), math.cos(al)); n = (-sg * math.cos(al), math.sin(al))  # n points from wall toward centre
        L = 190; T = 30
        P = [(cx, ay), (cx + L * d[0], ay + L * d[1]), (cx + L * d[0] - T * n[0], ay + L * d[1] - T * n[1]), (cx - T * n[0], ay - T * n[1])]
        parts.append('<polygon fill="%s" points="%s"/>' % (RIGID, ' '.join(f'{x:.0f},{y:.0f}' for x, y in P)))
        t = (cy - ay) * math.cos(al); fx, fy = cx + t * d[0], ay + t * d[1]
        parts.append(arrow(fx - 70 * n[0], fy - 70 * n[1], fx - 2 * n[0], fy - 2 * n[1]))
    vg = (f'<g transform="translate(420,0)">' + ''.join(parts) +
          f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{SINGLE}"/><rect x="20" y="{cy + r}" width="300" height="34" fill="{RIGID}"/>' +
          arrow(cx, cy + r + 80, cx, cy + r + 4) +
          f'<text x="{cx}" y="400" font-size="30" text-anchor="middle" fill="{INK}">V-groove: ΣN = F / sin α</text></g>')
    hd = (f'<g transform="translate(840,0)"><rect x="20" y="70" width="300" height="118" fill="{RIGID}"/>'
          f'<rect x="20" y="192" width="300" height="118" fill="{RIGID}"/>'
          f'<rect x="70" y="140" width="200" height="100" rx="44" fill="{SINGLE}" stroke="#FFFFFF" stroke-width="6"/>'
          f'<path d="M 120 120 A 70 70 0 0 1 230 130" fill="none" stroke="{KW}" stroke-width="6" marker-end="url(#a)"/>'
          f'<text x="{cx}" y="400" font-size="30" text-anchor="middle" fill="{INK}">pocket: shape stops roll</text></g>')
    return '<svg viewBox="0 0 1200 420" style="width:1500px">' + defs + flat + vg + hd + '</svg>'



slides = []
def S(sid, body, cls=''):
    slides.append(f'<section id="{sid}"{(" class=" + chr(34) + cls + chr(34)) if cls else ""}>\n{body}\n</section>')

def VID(src, alt, w=1500):
    return f'<video src="assets/{src}" muted loop playsinline preload="auto" aria-label="{alt}" style="width:{w}px;display:block;margin:0 auto;border:1px solid #E6E6E6"></video>'

def NUMS(*items):
    cells = ''.join(f'<div style="text-align:center"><div style="font-size:56px;font-weight:600;color:{c}">{v}</div><div style="font-size:26px;color:#6B6B6B">{l}</div></div>' for v, l, c in items)
    return f'<div style="display:flex;justify-content:center;gap:140px;margin-top:28px">{cells}</div>'
def knife_chart():
    # g036_d05, root grasp (0.4 L), nominal pose, min over valid signs (40 N roll: only the + sign stays under 1 mm contact depth)
    data = [('roll', .28, .47), ('cutting', .20, .23)]
    W, H, x0, y0, top = 1000, 600, 110, 520, 40
    sy = (y0 - top) / 0.6
    g = [f'<line x1="{x0}" y1="{y0}" x2="{W}" y2="{y0}" stroke="{INK}" stroke-width="2"/>']
    for v in [0, .2, .4, .6]:
        g.append(f'<text x="{x0 - 14}" y="{y0 - v * sy + 9:.0f}" font-size="24" text-anchor="end" fill="{MUTED}">{v:g}</text>')
    g.append(f'<text x="30" y="{top + 240}" font-size="24" fill="{MUTED}" transform="rotate(-90 30 {top + 240})" text-anchor="middle">held torque (N·m)</text>')
    for k, (name, a, b) in enumerate(data):
        bx = x0 + 90 + k * 420
        for j, (v, c, lab) in enumerate([(a, '#9AA6B2', '20 N'), (b, KW, '40 N')]):
            x = bx + j * 130
            g.append(f'<rect x="{x}" y="{y0 - v * sy:.0f}" width="110" height="{v * sy:.0f}" fill="{c}"/>'
                     f'<text x="{x + 55}" y="{y0 - v * sy - 12:.0f}" font-size="24" text-anchor="middle" fill="{INK}">{v:.2f}</text>'
                     f'<text x="{x + 55}" y="{y0 + 30}" font-size="22" text-anchor="middle" fill="{MUTED}">{lab}</text>')
        g.append(f'<text x="{bx + 120}" y="{y0 + 70}" font-size="28" text-anchor="middle" fill="{INK}">{name}</text>')
    return f'<svg viewBox="0 0 {W + 20} {H}" style="width:1000px">' + ''.join(g) + '</svg>'





def bars():
    data=[('20 N',[(.20,'soft (old)'),(.28,'stiff'),(.24,'SuperDex')]),('40 N',[(.23,'soft (old)'),(.43,'stiff'),(.46,'SuperDex')])]
    W,H,x0,y0,top=1100,560,110,470,40; sy=(y0-top)/.5
    cols=['#C9C9C9','#A3242A','#5F7387']
    g=[f'<line x1="{x0}" y1="{y0}" x2="{W}" y2="{y0}" stroke="#1A1A1A" stroke-width="2"/>']
    for v in [0,.25,.5]:
        g.append(f'<text x="{x0-14}" y="{y0-v*sy+9:.0f}" font-size="24" text-anchor="end" fill="#6B6B6B">{v:g}</text>')
    g.append(f'<text x="30" y="{top+220}" font-size="24" fill="#6B6B6B" transform="rotate(-90 30 {top+220})" text-anchor="middle">held torque, cutting axis (N·m)</text>')
    for k,(F,vals) in enumerate(data):
        bx=x0+80+k*480
        for j,(v,lab) in enumerate(vals):
            x=bx+j*130
            g.append(f'<rect x="{x}" y="{y0-v*sy:.0f}" width="110" height="{v*sy:.0f}" fill="{cols[j]}"/><text x="{x+55}" y="{y0-v*sy-12:.0f}" font-size="26" text-anchor="middle" fill="#1A1A1A">{v:.2f}</text><text x="{x+55}" y="{y0+30}" font-size="20" text-anchor="middle" fill="#6B6B6B">{lab}</text>')
        g.append(f'<text x="{bx+185}" y="{y0+75}" font-size="30" text-anchor="middle" fill="#1A1A1A">{F} per jaw</text>')
    return f'<svg viewBox="0 0 {W+20} {H}" style="width:1100px">'+''.join(g)+'</svg>'

S('chk-knife', f"""<h2>At 40 N, stiffer contact <span class="kw">doubles</span> the held torque</h2>
<div class="main"><div class="split">{bars()}<div class="tldr"><p class="t">TLDR:</p><p>The slow twist was the <b>soft contact</b> setting.<br><br>Two engines now agree: 0.43–0.46 N·m at 40 N.</p><p class="small">SuperDex knife runs: 14–18% of solver steps stopped early, so they count as support only.</p></div></div></div>""")

S('chk-friction', """<h2>Now it slips: <span class="kw">friction</span> sets the limit</h2>
<div class="main"><p class="body" style="text-align:center;font-size:52px;margin-top:40px">T ≈ μ · 2F · r</p>
<div style="display:flex;justify-content:center;gap:140px;margin-top:60px">
<div style="text-align:center"><div style="font-size:100px;font-weight:600">11–14 mm</div><div style="font-size:30px;color:#6B6B6B">r today</div></div>
<div style="text-align:center"><div style="font-size:100px;font-weight:600;color:#A3242A">25 mm</div><div style="font-size:30px;color:#6B6B6B">r needed for 1 N·m at 40 N</div></div></div>
<p class="body" style="text-align:center;margin-top:60px">So: make the contact <b style="color:#A3242A">wider</b></p></div>""")

S('chk-small', f"""<h2>2 mm, two fingers: MuJoCo <span class="kw">fails</span>, SuperDex holds</h2>
<div class="main">{NUMS(('> 1 mm', 'MuJoCo sinking, even with stiff contact', '#1A1A1A'), ('held', 'SuperDex', '#A3242A'), ('1.25 mm', 'jaw gap on the 2 mm part', '#1A1A1A'))}
<p class="body" style="text-align:center;margin-top:90px">The 872 failures are a <b style="color:#A3242A">MuJoCo</b> problem, not the design.<br>Use SuperDex for 2 mm tests.</p></div>""")

S('grid', """<h2>Nine designs: <span class="kw">tip</span> × root span</h2>
<div class="main"><img src="assets/grid_front.png" alt="Three by three grid of finger designs: columns slot, bridge at tip, arms converge; rows root span 20, 35, 50 mm" style="height:880px;display:block;margin:-20px auto 0"></div>""")

S('grid-q', """<h2>Before running: <span class="kw">check</span> the geometry</h2>
<div class="main"><div class="tldr" style="flex:0;font-size:40px;line-height:1.8">
<p>9 designs × (2 mm in SuperDex + knife 20/40 N, stiff contact)</p>
<p>Prediction at 40 N (T ≈ μF(r<sub>finger</sub> + span/2)): span 20 → <b>0.30</b>, 35 → <b>0.45</b>, 50 → <b>0.60</b> N·m.</p>
<p>So span alone will not reach 1 N·m: the single finger must widen too.</p>
<p>Prediction: slot fails 2 mm; bridge and converge hold it.</p></div></div>""")

CSS = open(HERE / 'ref_css.txt').read()
html = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sim Check Results</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=swap">
<style>{CSS}
.small.us{{color:var(--kw);font-weight:600}}
</style></head>
<body>
<div id="stage">
{chr(10).join(slides)}
</div>
<div id="nav"><button id="prev" aria-label="Previous slide">&#8592;</button><span id="count"></span><button id="next" aria-label="Next slide">&#8594;</button></div>
<script>
const S=[...document.querySelectorAll('#stage > section')];let i=0;
function fit(){{const st=document.getElementById('stage');const s=Math.min(innerWidth/1920,(innerHeight-40)/1080);st.style.transform='scale('+s+') translate(-50%,-50%)';st.style.marginTop='-20px';}}
function show(n){{i=Math.max(0,Math.min(S.length-1,n));S.forEach((s,j)=>{{s.classList.toggle('on',j===i);s.querySelectorAll('video').forEach(v=>{{if(j===i){{v.currentTime=0;v.play().catch(()=>{{}})}}else v.pause()}})}});document.getElementById('count').textContent=(i+1)+' / '+S.length;try{{history.replaceState(null,'','#'+(i+1))}}catch(e){{}}}}
addEventListener('keydown',e=>{{if(['ArrowRight','PageDown',' '].includes(e.key))show(i+1);if(['ArrowLeft','PageUp'].includes(e.key))show(i-1);}});
document.getElementById('prev').onclick=()=>show(i-1);document.getElementById('next').onclick=()=>show(i+1);
let x0=null;addEventListener('touchstart',e=>x0=e.touches[0].clientX);addEventListener('touchend',e=>{{if(x0===null)return;const d=e.changedTouches[0].clientX-x0;if(Math.abs(d)>40)show(i+(d<0?1:-1));x0=null;}});
addEventListener('resize',fit);fit();show((parseInt(location.hash.slice(1))||1)-1);
</script>
</body></html>'''
OUT.write_text(html)
print('wrote', OUT, len(slides), 'slides')
