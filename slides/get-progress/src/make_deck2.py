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

S('cover', '''<h1 style="margin-top:24px">An agent that <span class="kw">designs</span> grippers</h1>
<div class="main"><img src="assets/cover_g036.png" alt="Best GET-style finger pair from parametric search: one single finger facing two opposing arms" class="fig" style="width:1400px;height:790px;object-fit:contain;margin:0 auto"></div>''')

S('ingenuity', '''<h2>Great gripper geometry comes from <span class="kw">human insight</span></h2>
<div class="main"><div class="steps"><div class="step done"><h3>Fin-Ray</h3><p>bends around the object</p></div>
<div class="step done"><h3>2-against-1</h3><p>three contacts resist twist</p></div>
<div class="step done"><h3>V-groove, nail</h3><p>wedge in, scoop up</p></div></div>
<p class="body" style="text-align:center;margin-top:110px;color:#6B6B6B">Can an agent find such geometry <span class="kw">by itself</span>?</p></div>''')

S('goal', '''<h2>One gripper, <span class="kw">three</span> jobs</h2>
<div class="main"><div class="steps"><div class="step on"><h3>2 mm parts</h3><p>pick up tiny screws and pins</p></div>
<div class="step on"><h3>A knife</h3><p>hold it by the handle</p></div>
<div class="step on"><h3>Large torque</h3><p>keep the tool from twisting</p></div></div>
<p class="body" style="text-align:center;margin-top:110px;color:#6B6B6B">One actuator, 3D-printed fingers</p></div>''')

S('loop', '''<h2>Design by <span class="kw">search</span></h2>
<div class="main"><div class="flow"><p class="box io">CAD proposal</p><p class="arrow">&#8594;</p><p class="box wm">Simulator</p><p class="arrow">&#8594;</p><p class="box wm" style="background:#A3242A">Frozen tests</p><p class="arrow">&#8594;</p><p class="box io">failures</p></div>
<p class="body" style="text-align:center;margin-top:110px;color:#6B6B6B">verifier + world model, as in game search: but here both can be wrong</p></div>''')

S('div-param', '<h2>First try:<br>tune a GET-style shape</h2>', 'divider')

S('param', f'''<h2>867 designs, <span class="kw">zero</span> small-part grasps</h2>
<div class="main"><div class="split">{status_chart()}<div class="tldr"><p class="t">TLDR:</p><p><b>0 / 3,484</b> grasps of 2 mm parts.<br><br><b>29%</b> of runs were invalid sims, not bad designs.</p></div></div></div>''')

S('slot', f'''<h2>2 mm parts <span class="kw">slip through</span> the slot</h2>
<div class="main"><div class="row" style="justify-content:center;gap:120px">
<div class="center">{section_svg(8.0)}<p class="small">open</p></div>
<div class="center">{section_svg(-2.98, obj_y=2.49)}<p class="small">closed: the finger enters the slot</p></div></div></div>''')

S('slot-why', '''<h2>No parameter can <span class="kw">close</span> the slot</h2>
<div class="main"><div class="tldr" style="flex:0;font-size:44px;line-height:1.7">
<p>The arm spacing is <b>tied</b> to the tip width.</p><p>Every one of 867 designs has the slot.</p><p>It is a <b>structural</b> failure, so tuning cannot fix it.</p></div></div>''')

def reasons_chart():
    rows = [('2-against-1: fingers cross', 2612, KW), ('two-finger: contact too deep', 872, FAINT)]
    W, bh, gap, lx = 1080, 80, 60, 470
    g = []
    for k, (name, n, c) in enumerate(rows):
        y = k * (bh + gap); w = n / 2612 * (W - lx - 140)
        g.append(f'<text x="{lx - 20}" y="{y + bh * .65}" font-size="28" text-anchor="end" fill="{INK}">{name}</text>'
                 f'<rect x="{lx}" y="{y}" width="{w:.0f}" height="{bh}" fill="{c}" rx="4"/>'
                 f'<text x="{lx + w + 14:.0f}" y="{y + bh * .65}" font-size="28" fill="{INK}">{n:,}</text>')
    return f'<svg viewBox="0 0 {W} {2 * (bh + gap)}" style="width:1080px">' + ''.join(g) + '</svg>'


S('reasons', f"""<h2>Zero small-part grasps, <span class="kw">two</span> reasons</h2>
<div class="main"><div class="split">{reasons_chart()}<div class="tldr"><p class="t">TLDR:</p><p>One is the <b>geometry</b>: the slot.<br><br>The other is the <b>simulator</b>: at 20 N it sinks over 1 mm into a 2 mm part.</p></div></div></div>""")

S('engines', """<h2>A second engine agrees: the slot is <span class="kw">real</span></h2>
<div class="main"><div class="row" style="justify-content:center;gap:200px;text-align:center">
<div class="col"><p class="num">−2.98 mm</p><p class="small">MuJoCo jaw gap, no contact</p></div>
<div class="col"><p class="num good">−0.40 mm</p><p class="small">SuperDex jaw gap, no contact</p></div></div>
<p class="body" style="text-align:center;margin-top:110px;color:#6B6B6B">Same candidate, 2 mm box and sphere: the fingers pass each other in both</p></div>""")

S('torque', f'''<h2>Torque hits a <span class="kw">friction ceiling</span></h2>
<div class="main"><div class="split">{torque_chart()}<div class="tldr"><p class="t">TLDR:</p><p>Rolling a round handle is held only by friction: <b>T ≤ μ F r</b>.<br><br>At 20 N per jaw that is <b>0.2–0.35 N·m</b>, far below 1.</p></div></div></div>''')

S('div-geo', '<h2>Fix it with<br>geometry</h2>', 'divider')

S('fix-slot', f'''<h2>Close the slot <span class="kw">only at the tip</span></h2>
<div class="main"><div class="row" style="justify-content:center;gap:120px">
<div class="center">{section_svg(2.0, dims=False)}<p class="small">now: nothing opposes the part</p></div>
<div class="center">{section_svg(2.0, bridge=True, dims=False)}<p class="small us">proposed: a tip pad pinches it</p></div></div>
<p class="small" style="text-align:center;margin-top:24px">concept, not yet simulated; root keeps 2-against-1 for handles</p></div>''')

S('fix-torque', f'''<h2>Beat friction with <span class="kw">shape</span></h2>
<div class="main center">{wedge_svg()}
<p class="small" style="margin-top:24px">a 30° groove doubles the normal force; a flat knife handle cannot roll in a matching pocket</p></div>''')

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


S('div-knife', '<h2>The knife</h2>', 'divider')

S('knife-setup', """<h2>Hold the handle, <span class="kw">blade down</span></h2>
<div class="main"><div class="steps"><div class="step on"><h3>Handle</h3><p>flat, 12 × 25 mm</p></div>
<div class="step on"><h3>Roll</h3><p>blade twists in the cut</p></div>
<div class="step on"><h3>Cutting</h3><p>press down on the blade</p></div></div></div>""")

S('knife', f"""<h2>The handle <span class="kw">twists</span>, it does not slip</h2>
<div class="main"><div class="split">{knife_chart()}<div class="tldr"><p class="t">TLDR:</p><p>Twice the force helps <b>roll</b>, barely helps <b>cutting</b>.<br><br>The handle turns 10° with <b>no slip</b>: the grip is too soft in twist.</p></div></div>
<p class="small" style="text-align:center;margin-top:24px">pad or contact-model compliance: next, check in a second engine</p></div>""")

S('div-agent', '<h2>Let an agent<br>hunt the failures</h2>', 'divider')

steps = ['Triage', 'Hunt', 'Redesign']
desc = ['bad sim, motor limit, or bad design?', 'search poses and objects for the next failure', 'change structure, predict what improves']
for k in range(3):
    st = ''.join(f'<div class="step {"on" if j == k else ("done" if j < k else "")}"><h3>{j + 1}. {steps[j]}</h3><p>{desc[j]}</p></div>' for j in range(3))
    big = ['<span class="kw">29%</span> of failures were the simulator', 'the slot was found by <span class="kw">looking at a section</span>', 'every change must name the failure it fixes'][k]
    S(f'agent{k}', f'''<h2>How: <span class="kw">three</span> steps</h2>
<div class="main"><p class="body" style="text-align:center;font-size:44px;margin-bottom:120px">{big}</p><div class="steps">{st}</div></div>''')

S('takeaways', '''<h2>Takeaways</h2>
<div class="main"><div class="tldr" style="flex:0;font-size:44px;line-height:1.7">
<p>Parameter search <b>cannot</b> escape a bad structure.</p>
<p>Small parts and torque need <b>different</b> geometry along the finger.</p>
<p>Torque on round handles is <b>friction-limited</b>; shape can beat it.</p>
<p>Knife cutting is limited by <b>twist stiffness</b>, not friction.</p>
<p>Failures must be <b>triaged</b> before they drive design.</p></div></div>''')

S('next', '''<h2>Next: <span class="kw">zoned</span> fingers</h2>
<div class="main"><div class="steps"><div class="step done"><h3>Triage + knife tests</h3><p>done: 6,977 runs sorted</p></div>
<div class="step on"><h3>Trust 2 mm contact</h3><p>stiffer contact, second engine</p></div>
<div class="step"><h3>Agent redesign</h3><p>tip pad, groove, stiff pocket</p></div></div></div>''')

S('backup-limits', '''<h2>Backup: <span class="kw">limits</span> of these numbers</h2>
<div class="main"><div class="tldr" style="flex:0;font-size:32px;line-height:1.7">
<p>Rigid MuJoCo screening in free space: no tabletop pickup, no structural FEM, no hardware.</p>
<p>μ = 0.5, 20 N per jaw, 0.05 N·m/s ramps. Ceilings are rigid-contact estimates.</p>
<p>The F12 protocol (rigid 0.55, mirrored 0.40, paired 0.35) uses a different scorer: not comparable.</p>
<p>Tip pad, V-groove and pocket are concepts, not results.</p>\n<p>Knife: 40 N runs that exceed 1 mm contact depth under load are excluded; the 40 N grip itself is an assumption pending an XM430 check.</p></div></div>''')

CSS = open(HERE / 'ref_css.txt').read()
html = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Agent-Designed Grippers</title>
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
function show(n){{i=Math.max(0,Math.min(S.length-1,n));S.forEach((s,j)=>s.classList.toggle('on',j===i));document.getElementById('count').textContent=(i+1)+' / '+S.length;try{{history.replaceState(null,'','#'+(i+1))}}catch(e){{}}}}
addEventListener('keydown',e=>{{if(['ArrowRight','PageDown',' '].includes(e.key))show(i+1);if(['ArrowLeft','PageUp'].includes(e.key))show(i-1);}});
document.getElementById('prev').onclick=()=>show(i-1);document.getElementById('next').onclick=()=>show(i+1);
let x0=null;addEventListener('touchstart',e=>x0=e.touches[0].clientX);addEventListener('touchend',e=>{{if(x0===null)return;const d=e.changedTouches[0].clientX-x0;if(Math.abs(d)>40)show(i+(d<0?1:-1));x0=null;}});
addEventListener('resize',fit);fit();show((parseInt(location.hash.slice(1))||1)-1);
</script>
</body></html>'''
OUT.write_text(html)
print('wrote', OUT, len(slides), 'slides')
