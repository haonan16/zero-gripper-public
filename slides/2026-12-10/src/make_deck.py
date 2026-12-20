"""Deck for the December 10 results (handle family, solver creep). python make_deck.py ../index.html"""
import json, re, sys
from pathlib import Path

from material_slides import add_material_slides

HERE = Path(__file__).parent
OUT = Path(sys.argv[1])
KW, INK, MUTED, FAINT = '#A3242A', '#1A1A1A', '#6B6B6B', '#C9C9C9'
RIGID, SINGLE, PAD, OBJ = '#9AA6B2', '#5F7387', '#D9A441', '#A3242A'
Z = Path('/mnt/nvme1/haonan/zero_gripper_runs')
slides = []
def S(sid, body, cls=''):
    slides.append(f'<section id="{sid}"{(" class=" + chr(34) + cls + chr(34)) if cls else ""}>\n{body}\n</section>')

def VID(src, alt, w=1560):
    return f'<video src="assets/{src}" muted loop playsinline preload="auto" aria-label="{alt}" style="width:{w}px;display:block;margin:0 auto;border:1px solid #E6E6E6"></video>'

def NUMS(*items):
    cells = ''.join(f'<div style="text-align:center"><div style="font-size:56px;font-weight:600;color:{c}">{v}</div><div style="font-size:26px;color:#6B6B6B">{l}</div></div>' for v, l, c in items)
    return f'<div style="display:flex;justify-content:center;gap:140px;margin-top:28px">{cells}</div>'

def table(head, rows, widths):
    th = ''.join(f'<th style="text-align:{"left" if i == 0 else "center"};padding:14px 24px;font-weight:600;color:{MUTED};font-size:26px;width:{w}px">{h}</th>' for i, (h, w) in enumerate(zip(head, widths)))
    body = ''
    for r, us in rows:
        body += '<tr>' + ''.join(f'<td style="text-align:{"left" if i == 0 else "center"};padding:22px 24px;border-top:1px solid #DADADA;font-size:{34 if i else 32}px;font-weight:{600 if us or i else 400};color:{c}">{v}</td>'
                                 for i, (v, c) in enumerate(r)) + '</tr>'
    return f'<table style="border-collapse:collapse;margin:40px auto 0">{"<tr>" + th + "</tr>"}{body}</table>'

def bars(data, vmax, unit, target=None, w=1000, h=560, cap=None):
    x0, y0, top = 110, h - 90, 40
    sy = (y0 - top) / vmax
    g = [f'<line x1="{x0}" y1="{y0}" x2="{w}" y2="{y0}" stroke="{INK}" stroke-width="2"/>',
         f'<text x="30" y="{(top + y0) / 2}" font-size="24" fill="{MUTED}" transform="rotate(-90 30 {(top + y0) / 2})" text-anchor="middle">{unit}</text>']
    if target:
        g.append(f'<line x1="{x0}" y1="{y0 - target * sy}" x2="{w}" y2="{y0 - target * sy}" stroke="{FAINT}" stroke-dasharray="8 8" stroke-width="2"/>'
                 f'<text x="{w}" y="{y0 - target * sy - 10}" font-size="22" text-anchor="end" fill="{MUTED}">target {target:g}</text>')
    bw = (w - x0 - 60) / len(data)
    for k, (name, v, c) in enumerate(data):
        x = x0 + 40 + k * bw
        lab = f'≥ {v:.1f}' if cap and v >= cap else f'{v:.2f}'
        g.append(f'<rect x="{x}" y="{y0 - v * sy:.0f}" width="{bw - 60:.0f}" height="{v * sy:.0f}" fill="{c}"/>'
                 f'<text x="{x + (bw - 60) / 2}" y="{y0 - v * sy - 12:.0f}" font-size="26" text-anchor="middle" fill="{INK}">{lab}</text>'
                 f'<text x="{x + (bw - 60) / 2}" y="{y0 + 36}" font-size="24" text-anchor="middle" fill="{INK}">{name}</text>')
    return f'<svg viewBox="0 0 {w + 20} {h}" style="width:{w}px">' + ''.join(g) + '</svg>'

MODELS = (HERE.parent / 'assets/models.json').read_text()

def V3(model, w, h, extra=''):
    return f'<div class="v3" data-model="{model}" data-w="{w}" data-h="{h}" {extra} style="width:{w}px;height:{h}px;cursor:grab;touch-action:none"></div>'

def step(model, name, lesson, us=False):
    return (f'<div style="width:316px">{V3(model, 316, 420)}<p style="font-weight:600;font-size:32px;color:{KW if us else INK};margin:8px 0 12px">{name}</p>'
            f'<p style="font-size:26px;line-height:1.3">{lesson}</p></div>')

def CAP(*items, w=1560):
    return f'<div class="vidrow" style="width:{w}px;margin:14px auto 0">' + ''.join(f'<p class="{"us" if u else ""}" style="font-size:30px">{t}</p>' for t, u in items) + '</div>'

def cradle_svg():
    """Side section (closing axis horizontal, finger length vertical): handle between flat pads, and in the cradle."""
    def handle(cx, cy, rot=0, r=36, h=150):
        return f'<rect x="{cx - r}" y="{cy - h / 2}" width="{2 * r}" height="{h}" rx="{r}" fill="{OBJ}" transform="rotate({rot} {cx} {cy})"/>'
    flat = (f'<g transform="translate(110,0)"><rect x="40" y="20" width="60" height="360" fill="{SINGLE}"/><rect x="100" y="60" width="10" height="300" fill="{PAD}"/>'
            f'<rect x="192" y="60" width="10" height="300" fill="{PAD}"/><rect x="202" y="20" width="60" height="360" fill="{RIGID}"/>'
            + handle(151, 200, 9) + f'<text x="151" y="430" font-size="28" text-anchor="middle" fill="{INK}">flat pads: the handle turns</text></g>')
    def ridge(x, y, s, up):
        d = 1 if up else -1
        return f'<polygon fill="{INK}" points="{x},{y} {x + s * 44},{y - d * 46} {x + s * 44},{y - d * 60} {x},{y - d * 60}"/>'
    cx = 760
    cr = (f'<g><rect x="{cx - 120}" y="20" width="60" height="360" fill="{SINGLE}"/><rect x="{cx + 60}" y="20" width="60" height="360" fill="{RIGID}"/>'
          + ridge(cx - 60, 142, 1, True) + ridge(cx - 60, 258, 1, False) + ridge(cx + 60, 142, -1, True) + ridge(cx + 60, 258, -1, False)
          + handle(cx, 200, 0, 52, 190) + f'<text x="{cx}" y="430" font-size="28" text-anchor="middle" fill="{INK}">cradle: wedged on four lines</text></g>')
    return '<svg viewBox="0 0 1000 450" style="width:1400px">' + flat + cr + '</svg>'

def LESS(*items, w=1920):
    return f'<div style="display:flex;width:{w}px;margin:6px auto 0">' + ''.join(f'<div style="flex:1;padding:0 14px;text-align:center"><p style="font-weight:600;font-size:28px;color:{KW if u else INK}">{n}</p><p style="font-size:24px;color:{MUTED};margin-top:6px;line-height:1.3">{t}</p></div>' for n, t, u in items) + '</div>'


R100 = json.load(open(Z / 'handles_i100_20261210/results.json'))
R10 = json.load(open(Z / 'handles_bridge_20261209/results.json'))
HANDLES = [('nominal_12x25', 12, 25, 's'), ('thin_8x20', 8, 20, 's'), ('thick_16x30', 16, 30, 's'), ('tall_10x32', 10, 32, 's'),
           ('round_18', 18, 18, 's'), ('oval_20x28', 20, 28, 'e'), ('boxy_14x22', 14, 22, 'r')]
DZ = (-10, -5, 0, 5, 10)
BLUE = '#3E6A99'

def icon(t, h, kind, cx, cy, k=2.2, fill=OBJ):
    if kind == 'e':
        return f'<ellipse cx="{cx}" cy="{cy}" rx="{t * k / 2}" ry="{h * k / 2}" fill="{fill}"/>'
    rx = 2 * k if kind == 'r' else t * k / 2
    return f'<rect x="{cx - t * k / 2}" y="{cy - h * k / 2}" width="{t * k}" height="{h * k}" rx="{rx}" fill="{fill}"/>'

def family_svg():
    g = ''
    for i, (n, t, h, kind) in enumerate(HANDLES):
        cx = 130 + i * 235
        g += icon(t, h, kind, cx, 170, 7) + f'<text x="{cx}" y="345" font-size="30" text-anchor="middle" fill="{INK}">{t} × {h}</text>'
    return f'<svg viewBox="0 0 1680 370" style="width:1680px">{g}</svg>'

def grid(res, gripper, title, us=False, w=520):
    """7 handles x 5 positions. Cell = how hard the handle can be turned before it lets go (darker = more); open cell with a cross = let go almost at once."""
    c0, r0, cw, ch = 86, 64, 80, 62
    g = f'<text x="{c0 + 2.5 * cw}" y="30" font-size="30" font-weight="600" text-anchor="middle" fill="{KW if us else INK}">{title}</text>'
    for i, (n, t, h, kind) in enumerate(HANDLES):
        y = r0 + i * ch
        g += icon(t, h, kind, 40, y + ch / 2 - 2, 1.5, MUTED)
        for j, dz in enumerate(DZ):
            v = next(r['score'] for r in res if r['gripper'] == gripper and r['handle'] == n and r['dz'] == dz)
            x = c0 + j * cw
            if v < .25:
                g += (f'<rect x="{x + 3}" y="{y + 3}" width="{cw - 6}" height="{ch - 6}" fill="#fff" stroke="{KW}" stroke-width="2"/>'
                      f'<path d="M{x + 28} {y + 19} l24 24 m0 -24 l-24 24" stroke="{KW}" stroke-width="3"/>')
            else:
                a = min(1., .25 + .75 * (v - .25) / .75)
                g += f'<rect x="{x + 3}" y="{y + 3}" width="{cw - 6}" height="{ch - 6}" fill="{BLUE}" fill-opacity="{a:.2f}"/>'
    for j, dz in enumerate(DZ):
        g += f'<text x="{c0 + j * cw + cw / 2}" y="{r0 + 7 * ch + 30}" font-size="22" text-anchor="middle" fill="{MUTED}">{dz:+d}</text>'
    return f'<svg viewBox="0 0 {c0 + 5 * cw + 10} {r0 + 7 * ch + 44}" style="width:{w}px">{g}</svg>'

def slope_svg():
    def panel(x0, deg, label, slides):
        import math
        L = 330; a = math.radians(deg); bx, by = x0, 330
        ex, ey = bx + L * math.cos(a), by - L * math.sin(a)
        fa = math.radians(26.6); fx, fy = bx + L * math.cos(fa), by - L * math.sin(fa)
        t = .62; px, py = bx + t * L * math.cos(a), by - t * L * math.sin(a)
        cx, cy = px - 46 * math.sin(a), py - 46 * math.cos(a)
        g = (f'<polygon points="{bx},{by} {ex},{by} {ex},{ey}" fill="{INK}"/>'
             f'<line x1="{bx}" y1="{by}" x2="{fx}" y2="{fy}" stroke="{KW}" stroke-width="3" stroke-dasharray="9 8"/>'
             f'<circle cx="{cx}" cy="{cy}" r="46" fill="{OBJ}"/>'
             f'<text x="{bx + 165}" y="{by + 50}" font-size="30" text-anchor="middle" fill="{INK}">face at {deg}°</text>'
             f'<text x="{bx + 165}" y="{by + 92}" font-size="30" font-weight="600" text-anchor="middle" fill="{KW if slides else MUTED}">{label}</text>')
        if slides:
            sx, sy = cx - 70 * math.cos(a), cy + 70 * math.sin(a)
            g += f'<line x1="{cx - 56 * math.cos(a)}" y1="{cy + 56 * math.sin(a)}" x2="{sx - 60 * math.cos(a)}" y2="{sy + 60 * math.sin(a)}" stroke="{KW}" stroke-width="5" marker-end="url(#ah)"/>'
        return g
    return (f'<svg viewBox="0 0 1200 440" style="width:1300px"><defs><marker id="ah" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{KW}"/></marker></defs>'
            + panel(120, 28, 'the handle stays put', False) + panel(700, 34, 'the handle slides home', True)
            + f'<text x="600" y="40" font-size="26" text-anchor="middle" fill="{KW}">dashed: the steepest face friction can hold (27°)</text></svg>')

def creep_svg():
    xs = [220, 520, 820]; y0, top, vmax = 430, 50, .45
    Y = lambda v: y0 - (y0 - top) * v / vmax
    def line(vals, c, lab, dy):
        pts = ' '.join(f'{x},{Y(v):.0f}' for x, v in zip(xs, vals))
        return (f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="5"/>' + ''.join(f'<circle cx="{x}" cy="{Y(v):.0f}" r="9" fill="{c}"/>' for x, v in zip(xs, vals))
                + f'<text x="{xs[0] - 20}" y="{Y(vals[0]) + dy:.0f}" font-size="28" font-weight="600" fill="{c}" text-anchor="end">{lab}</text>')
    g = (f'<line x1="140" y1="{y0}" x2="900" y2="{y0}" stroke="{INK}" stroke-width="2"/>'
         + ''.join(f'<text x="{x}" y="{y0 + 40}" font-size="26" text-anchor="middle" fill="{INK}">{t}</text>' for x, t in zip(xs, ('5× slower', 'our test', '4× faster')))
         + f'<text x="520" y="{y0 + 84}" font-size="24" text-anchor="middle" fill="{MUTED}">how fast the turning load is raised</text>'
         + f'<text x="40" y="{(y0 + top) / 2}" font-size="24" fill="{MUTED}" transform="rotate(-90 40 {(y0 + top) / 2})" text-anchor="middle">load at release (N·m)</text>'
         + line([.12, .27, .38], RIGID, 'old setting', 10) + line([.35, .38, .38], KW, 'fixed', -16))
    return f'<svg viewBox="-60 0 1000 530" style="width:1000px">{g}</svg>'

# ---- grasp pose section (added Dec 10 evening): sweeps of saddle_sweep.py ----
SW = Z / 'saddle_20261210/sweep'
def sweep(name):
    f = SW / name / 'results.json'
    return json.load(open(f)) if f.exists() else []
def smean(res, kind, v):
    x = [r['score'] for r in res if r['set'] == kind and r['value'] == v]
    return sum(x) / len(x) if x else None
DEPTHS = [.2, .3, .42, .55, .65, .75, .85, .92]
TILTS = [[-30, 0], [-20, 0], [-10, 0], [10, 0], [20, 0], [30, 0]]
def lines(series, xs, xlab, xtitle, w=900, h=520, vmax=1.0, note=None):
    """series: [(label, [values or None], colour, bold)]"""
    x0, y0, top, x1 = 110, h - 100, 30, w - 190
    sx = (x1 - x0) / (len(xs) - 1); sy = (y0 - top) / vmax
    g = [f'<line x1="{x0}" y1="{y0}" x2="{x1 + 20}" y2="{y0}" stroke="{INK}" stroke-width="2"/>',
         f'<text x="34" y="{(top + y0) / 2}" font-size="24" fill="{MUTED}" transform="rotate(-90 34 {(top + y0) / 2})" text-anchor="middle">torque held (N·m)</text>',
         f'<text x="{(x0 + x1) / 2}" y="{h - 16}" font-size="24" fill="{MUTED}" text-anchor="middle">{xtitle}</text>']
    for t in (0, .5, 1.):
        if t <= vmax:
            g.append(f'<text x="{x0 - 16}" y="{y0 - t * sy + 8}" font-size="22" fill="{MUTED}" text-anchor="end">{t:g}</text>'
                     + (f'<line x1="{x0}" y1="{y0 - t * sy}" x2="{x1 + 20}" y2="{y0 - t * sy}" stroke="#E6E6E6" stroke-width="1"/>' if t else ''))
    for k, l in enumerate(xlab):
        g.append(f'<text x="{x0 + k * sx}" y="{y0 + 34}" font-size="22" fill="{INK}" text-anchor="middle">{l}</text>')
    ends = []
    for lab, vals, c, bold in series:
        pts = [(x0 + k * sx, y0 - v * sy) for k, v in enumerate(vals) if v is not None]
        if not pts: continue
        g.append(f'<polyline points="{" ".join(f"{x:.0f},{y:.0f}" for x, y in pts)}" fill="none" stroke="{c}" stroke-width="{6 if bold else 4}" stroke-linejoin="round"/>'
                 + ''.join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{7 if bold else 5}" fill="{c}"/>' for x, y in pts))
        ends.append([pts[-1][1], lab, c, bold])
    ends.sort()
    for k in range(1, len(ends)):                      # keep the direct labels apart
        ends[k][0] = max(ends[k][0], ends[k - 1][0] + 30)
    for y, lab, c, bold in ends:
        g.append(f'<text x="{x1 + 30}" y="{y + 8:.0f}" font-size="24" font-weight="{600 if bold else 400}" fill="{c}">{lab}</text>')
    return f'<svg viewBox="0 0 {w} {h}" style="width:{w}px">' + ''.join(g) + '</svg>'
def along(*names_):
    return [(lab, [smean(sweep(n), 'depth', d) for d in DEPTHS], c, b) for lab, n, c, b in names_]
def tilt(*names_):
    return [(lab, [smean(sweep(n), 'tilt', t) for t in TILTS], c, b) for lab, n, c, b in names_]
DLAB = ['root', '', '0.4', '', '0.65', '', '', 'tip']
TLAB = ['−30°', '−20°', '−10°', '10°', '20°', '30°']

S('cover', f"""<h1 style="margin-top:24px">One cradle for <span class="kw">seven</span> knife handles</h1>
<div class="main"><div class="center">{family_svg()}</div>
<p class="small" style="text-align:center;margin-top:40px">Handle cross-sections, mm. Simulation results, December 10, 2026</p></div>""")

S('problem', f"""<h2>Yesterday's gripper fit <span class="kw">one</span> handle, in one place</h2>
<div class="main"><div class="split" style="gap:90px;justify-content:center">{grid(R100, 'prev_final', 'Yesterday', w=640)}
<div class="tldr" style="flex:0 0 720px;font-size:34px"><p>Rows: seven handles.<br>Columns: handle placed up to 10 mm off the cradle.</p><br>
<p><span style="color:{BLUE};font-weight:600">Blue</span> = held. Darker = held harder.<br><b>Crossed</b> = let go almost at once.</p><br>
<p>Off-centre, the hold gets <b>weak</b> or is lost.</p></div></div></div>""")

S('three', f"""<h2>Taller ridges with a steeper face hold them <span class="kw">all</span></h2>
<div class="main"><div style="display:flex;justify-content:center;gap:70px">{grid(R100, 'prev_final', 'Yesterday')}{grid(R100, 'new', 'Last night')}{grid(R100, 'v2_s2_e197', 'Today', True)}</div>
<p class="small" style="text-align:center;margin-top:30px">Columns: handle −10 to +10 mm off the cradle. Blue = held, crossed = let go. The light row is the round handle.</p></div>""")

S('video-mis', f"""<h2>Handle 10 mm off: stuck on the ridge, or <span class="kw">slides home</span></h2>
<div class="main">{VID('mis_cmp.mp4', 'Simulation seen along the knife handle, which starts 10 mm away from the cradle centre. In yesterday’s and last night’s grippers the handle ends up resting on a ridge and turns when loaded; in today’s gripper it slides to the centre of the cradle and stays', 1560)}
{CAP(('yesterday: sits on a ridge', 0), ('last night: jammed on a ridge', 0), ('today: slides to the centre', 1))}</div>""")

S('why-slope', f"""<h2>Why: the face must be well <span class="kw">steeper</span> than friction</h2>
<div class="main"><div class="center">{slope_svg()}</div>
<p class="body" style="text-align:center;margin-top:20px">Last night's ridges were only 2° steeper than friction: not enough.</p></div>""")

S('video-fam', f"""<h2>Seven handles, all 10 mm off, all <span class="kw">slide home</span></h2>
<div class="main" style="margin:0 -112px">{VID('fam_cmp.mp4', 'Simulation seen along the handle: seven handle shapes each start 10 mm from the cradle centre of today’s gripper; as the jaws close each slides to the centre', 1920).replace('border:1px solid #E6E6E6', 'border:0')}
<p class="small" style="text-align:center;margin-top:16px">Today's gripper. After closing, each handle is turned about its own axis until it lets go.</p></div>""")

S('view3d', f"""<h2>The three cradles. <span class="kw">Drag</span> to turn</h2>
<div class="main"><div style="display:flex;justify-content:center;gap:40px">
<div style="text-align:center">{V3('prev', 540, 700, 'data-allhi="1" data-gap="12"')}<p style="font-size:30px;font-weight:600">Yesterday</p><p class="small">ridges 6 mm high</p></div>
<div style="text-align:center">{V3('dec9', 540, 700, 'data-allhi="1" data-gap="15"')}<p style="font-size:30px;font-weight:600">Last night</p><p class="small">10 mm high, shallow face</p></div>
<div style="text-align:center">{V3('e197', 540, 700, 'data-allhi="1" data-gap="12"')}<p style="font-size:30px;font-weight:600;color:{KW}">Today</p><p class="small">10 mm high, steeper face</p></div></div></div>""")

S('div-test', '<h2>A flaw in<br>our own test</h2>', 'divider')

S('creep', f"""<h2>The old test let the handle <span class="kw">creep</span></h2>
<div class="main"><div class="split">{creep_svg()}
<div class="tldr"><p class="t">TLDR:</p><p>The simulator let a held handle turn <b>slowly</b>, so a slower test gave a lower number.<br><br>One solver setting fixes it. Round handle shown.</p></div></div></div>""")

S('creep-effect', f"""<h2>Creep was doing the <span class="kw">centring</span></h2>
<div class="main"><div style="display:flex;justify-content:center;gap:150px">{grid(R10, 'family_bridge', 'Last night, old test', w=600)}{grid(R100, 'new', 'Last night, fixed test', w=600)}</div>
<p class="body" style="text-align:center;margin-top:30px">Same gripper. With the fix, three handles no longer slide home.</p></div>""")

S('round', f"""<h2>The round handle: only <span class="kw">friction</span> holds it</h2>
<div class="main"><div class="split">{bars([('40 N, grip 0.5', .37, RIGID), ('40 N, grip 1.0', .70, RIGID), ('80 N, grip 0.5', .74, RIGID), ('80 N, grip 1.0', 1.06, KW)], 1.25, 'held roll torque (N·m)', target=1.0, w=1050)}
<div class="tldr"><p class="t">TLDR:</p><p>No ridge shape helps a round handle: best of <b>600 designs</b> is the same.<br><br>Stickier pads or more force do.</p></div></div></div>""")

FINS = 'fins_lock3'
S('div-pose', '<h2>What if the knife is held<br>somewhere else?</h2>', 'divider')

S('pose-problem', f"""<h2>The cradle holds in <span class="kw">one</span> place</h2>
<div class="main"><div class="split">{lines(along(('fixed cradle', 'rigid_free2', RIGID, 1)), DEPTHS, DLAB, 'where on the finger the handle is held')}
<div class="tldr"><p class="t">TLDR:</p><p>Held at the cradle: <b>0.75</b>.<br>Held past the upper ridge: 0.2 to 0.4.<br>At the root: 0.2.<br><br>Mean of seven handles.</p></div></div></div>""")

S('pose-saddle', f"""<h2>A cradle that slides and turns: better at <span class="kw">tilt</span> only</h2>
<div class="main"><div style="display:flex;justify-content:center;gap:40px">
{lines(along(('fixed', 'rigid_free2', RIGID, 0), ('slides, turns', 'saddle_free2', KW, 1)), DEPTHS, DLAB, 'where on the finger', w=860)}
{lines(tilt(('fixed', 'rigid_free2', RIGID, 0), ('slides, turns', 'saddle_free2', KW, 1)), TILTS, TLAB, 'handle tilted in the grasp', w=860)}</div>
<p class="body" style="text-align:center;margin-top:10px">It cannot go to a handle that lands outside its ridges.</p></div>""")

S('pose-video', f"""<h2>A comb of fins makes the seat <span class="kw">where</span> the handle lands</h2>
<div class="main">{VID('pos_cmp.mp4', 'Simulation seen along the knife handle, held at 0.65 of the finger length. With the fixed cradle and with the sliding cradle the handle sits beyond the ridges and turns at a quarter newton metre. With the comb, the fins under the handle sink and the fins beside it stay up and hold it', 1560)}
{CAP(('fixed cradle: handle beyond the ridges', 0), ('sliding cradle: the same', 0), ('comb: fins sink under the handle', 1))}</div>""")

S('pose-video2', f"""<h2>One comb, <span class="kw">four</span> different grasps</h2>
<div class="main">{VID('comb_poses.mp4', 'Simulation seen along the knife handle, four grasps with the same comb gripper: handle near the root of the finger, at the middle, near the tip, and tilted 20 degrees. In each the fins under the handle sink and the neighbouring fins stay up on both sides of it', 1560)}
{CAP(('near the root', 0), ('middle', 0), ('near the tip', 0), ('tilted 20°', 0))}</div>""")

S('pose-fins', f"""<h2>The comb holds from root to <span class="kw">tip</span></h2>
<div class="main"><div class="split">{lines(along(('fixed cradle', 'rigid_free2', RIGID, 0), ('sliding cradle', 'saddle_free2', SINGLE, 0), ('comb, free', 'fins_free2', '#C9C9C9', 0), ('comb of fins', FINS, KW, 1)), DEPTHS, DLAB, 'where on the finger the handle is held', w=1000)}
<div class="tldr"><p class="t">TLDR:</p><p>Comb: <b>0.55 to 0.95</b> anywhere on the finger.<br>Fixed cradle: 0.17 to 0.75.<br><br>The fins must <b>lock</b> once the jaws close. Left free (light gray), they give way.</p></div></div></div>""")

S('pose-tilt', f"""<h2>Tilted handles: the comb <span class="kw">follows</span></h2>
<div class="main"><div class="split">{lines(tilt(('fixed cradle', 'rigid_free2', RIGID, 0), ('sliding cradle', 'saddle_free2', SINGLE, 0), ('comb of fins', FINS, KW, 1)), TILTS, TLAB, 'handle tilted in the grasp', w=1000)}
<div class="tldr"><p class="t">TLDR:</p><p>Tilted up to 20°: comb <b>0.8</b>, fixed cradle 0.56 to 0.73.<br><br>At 30° all three drop to about 0.4.</p></div></div></div>""")

S('pose-lock', f"""<h2>How strong must the fin <span class="kw">lock</span> be? About 20 N</h2>
<div class="main" style="text-align:center">{bars([('no lock', .41, RIGID), ('holds 10 N', .61, RIGID), ('20 N', .65, KW), ('50 N', .66, RIGID), ('100 N', .69, RIGID), ('never lets go', .71, RIGID)], .9, 'mean torque held (N·m)', w=1400, h=600)}
<p class="small" style="text-align:center;margin-top:10px">Each fin's lock lets go above the force shown. 7 handles, 8 places along the finger.</p></div>""")

S('next', """<h2>Now: the structure search keeps <span class="kw">running</span></h2>
<div class="main"><div class="steps"><div class="step done"><h3>Any grasp pose</h3><p>comb of fins holds<br>root to tip, and tilted</p></div>
<div class="step on"><h3>Structure search</h3><p>four structures,<br>then the winner's variants</p></div>
<div class="step"><h3>A real lock</h3><p>needs about 20 N per fin;<br>the mechanism is not designed yet</p></div></div></div>""")

add_material_slides(S, table, {'pla': SINGLE, 'tpu': PAD, 'ink': INK, 'kw': KW})

S('div-backup', '<h2>Backup:<br>the numbers</h2>', 'divider')

def mean(g, res=R100): v = [r['score'] for r in res if r['gripper'] == g]; return f'{sum(v) / len(v):.2f}', f'{min(v):.2f}'
ROWS = [('Parallel jaw', 'parallel_jaw', 0), ('No ridges', 'no_cradle', 0), ('Yesterday (ridges 6 mm, 43°)', 'prev_final', 0), ('Last night (10 mm, 28°)', 'new', 0), ('Today (10 mm, 34°)', 'v2_s2_e197', 1)]
S('numbers', f"""<h2>Backup: all <span class="kw">35</span> cases per gripper</h2>
<div class="main">{table(['', 'mean (N·m)', 'worst (N·m)'], [([(n, KW if u else INK), (mean(g)[0], INK), (mean(g)[1], INK)], bool(u)) for n, g, u in ROWS], [760, 330, 330])}
<p class="small" style="text-align:center;margin-top:44px">7 handles × 5 positions. Score = weaker of roll and cutting torque held, 40 N per jaw, friction 0.5, limit 2 N·m, fixed test.</p></div>""")

S('backup-limits', """<h2>Backup: <span class="kw">limits</span></h2>
<div class="main"><div class="tldr" style="flex:0;font-size:30px;line-height:1.6">
<p>Simulation only, free space, no gravity, 40 N per jaw. Nothing is printed.</p>
<p>Today's cradle was found by a search scored with the old test; the design-by-design replay uses that search.</p>
<p>The comb is a mechanism model: ideal lock after closing, fins 3.9 mm thick, 8 mm travel, 0.3 N springs. A lock that lets go at 20 N keeps 0.65 of the ideal 0.71 N·m; ideal locks see up to 470 N at loads beyond the score.</p>
<p>Comb curves count 4 of 168 grasps as zero because the contact model was not trusted there (overlap above 1 mm).</p>
<p>The comb was not tested on the 2 mm part.</p>
<p>Every number shown before December 10 used the old test: roll low by 0.03 to 0.11 N·m on four handles checked.</p>
<p>All surfaces have friction 0.5. Real ridges (nylon) and pads (silicone) differ.</p>
<p>On the round handle today's gripper is weaker in cutting (0.53 N·m) than last night's (1.79).</p>
<p>The 2 mm part test was not rerun on today's gripper.</p></div></div>""")

EVO = r'''
<script>
function evo(el){
  const W=+el.dataset.w,H=+el.dataset.h,sec=el.closest('section'),svg=sec.querySelector('.evoplot'),cap=sec.querySelector('.evocap');
  fetch(el.dataset.src).then(r=>r.json()).then(D=>{
    let r;try{r=new THREE.WebGLRenderer({antialias:true,alpha:true});}catch(e){el.textContent='3D view needs WebGL';return;}
    r.setPixelRatio(Math.min(devicePixelRatio||1,2));r.setSize(W,H);el.appendChild(r.domElement);
    const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(28,W/H,10,2000);cam.position.set(0,40,265);cam.lookAt(0,0,0);
    scene.add(new THREE.HemisphereLight(0xffffff,0x8a8a8a,.95));const dl=new THREE.DirectionalLight(0xffffff,.55);dl.position.set(120,220,260);scene.add(dl);
    const turn=new THREE.Group(),fr=new THREE.Group();scene.add(turn);turn.add(fr);fr.rotation.x=-Math.PI/2;fr.position.y=-D.L/2;
    const edge=new THREE.LineBasicMaterial({color:0x1A1A1A,transparent:true,opacity:.35});
    const frames=D.items.filter(d=>d.parts),groups=frames.map(d=>{const g=new THREE.Group();g.visible=false;fr.add(g);
      for(const p of d.parts){let geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(p.v,3));geo.setIndex(p.f);geo=geo.toNonIndexed();geo.computeVertexNormals();
        const hi=p.role==='hi',m=new THREE.Mesh(geo,new THREE.MeshStandardMaterial({color:COL[p.role],roughness:.75,flatShading:true,polygonOffset:true,polygonOffsetFactor:hi?0:2,polygonOffsetUnits:hi?0:2}));
        m.position.y=p.side*7;m.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo,25),edge));g.add(m);}
      return g;});
    // plot: every design a dot, best so far a line
    const N=D.items.length,PW=760,PH=470,x0=90,y0=PH-70,sx=(PW-x0-30)/(N-1),sy=(y0-30)/.8,X=i=>x0+i*sx,Y=v=>y0-Math.min(v,.8)*sy;
    let h='<line x1="'+x0+'" y1="'+y0+'" x2="'+(PW-20)+'" y2="'+y0+'" stroke="#1A1A1A" stroke-width="2"/>';
    for(const t of [0,.4,.8])h+='<text x="'+(x0-14)+'" y="'+(Y(t)+8)+'" font-size="22" fill="#6B6B6B" text-anchor="end">'+t+'</text>';
    h+='<text x="'+(x0+PW)/2+'" y="'+(PH-14)+'" font-size="24" fill="#6B6B6B" text-anchor="middle">designs tried, in order</text>';
    h+='<text x="30" y="'+(y0+30)/2+'" font-size="24" fill="#6B6B6B" text-anchor="middle" transform="rotate(-90 30 '+(y0+30)/2+')">score (N·m)</text>';
    h+=D.items.map(d=>'<circle cx="'+X(d.i).toFixed(0)+'" cy="'+Y(d.score).toFixed(0)+'" r="4" fill="#C9C9C9"/>').join('');
    h+='<polyline id="evoline" fill="none" stroke="#A3242A" stroke-width="5" points=""/><circle id="evodot" r="11" fill="none" stroke="#1A1A1A" stroke-width="3"/>';
    svg.innerHTML=h;const line=svg.querySelector('#evoline'),dot=svg.querySelector('#evodot');
    let k=0,t=0,ry=.6,last=performance.now(),hold=0;
    function show(){groups.forEach((g,j)=>g.visible=j===k);const d=frames[k];
      line.setAttribute('points',D.items.filter(q=>q.i<=d.i).map(q=>X(q.i).toFixed(0)+','+Y(q.best).toFixed(0)).join(' '));
      dot.setAttribute('cx',X(d.i));dot.setAttribute('cy',Y(d.score));
      cap.innerHTML='design '+(d.i+1)+' of '+N+' &nbsp; score '+d.score.toFixed(2)+(d['new']?' &nbsp; <b style="color:#A3242A">new best</b>':'');}
    show();
    (function loop(now){requestAnimationFrame(loop);const dt=Math.min(.05,(now-last)/1000);last=now;if(!sec.classList.contains('on')){k=0;t=0;hold=0;return;}
      ry+=dt*.35;t+=dt;const need=hold||(frames[k]['new']?.9:.22);
      if(t>need){t=0;if(k===frames.length-1){hold=hold?0:3;if(!hold)k=0;}else k++;show();}
      turn.rotation.set(.12,ry,0);r.render(scene,cam);})(last);
  });
}
document.querySelectorAll('.evo').forEach(evo);
</script>
'''

GEN = r'''
<script>
function gen(el){
  const sec=el.closest('section'),svg=sec.querySelector('.genplot'),row=el,W=+el.dataset.w,H=+el.dataset.h;
  fetch(el.dataset.src).then(r=>r.json()).then(D=>{
    const B=D.branches.filter(b=>b.items.length),N=Math.max(...B.map(b=>b.items.length)),top=Math.max(...B.map(b=>b.best));
    const edge=new THREE.LineBasicMaterial({color:0x1A1A1A,transparent:true,opacity:.35});
    const V=B.map(b=>{const box=document.createElement('div');box.style.cssText='text-align:center;width:'+W+'px';row.appendChild(box);
      const cv=document.createElement('div');box.appendChild(cv);const lab=document.createElement('p');lab.style.cssText='font-size:30px;font-weight:600;margin-top:6px';lab.textContent=b.label;box.appendChild(lab);
      const sc=document.createElement('p');sc.className='small';box.appendChild(sc);
      cv.style.cssText='width:'+W+'px;height:'+H+'px';
      const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(28,W/H,10,2000);cam.position.set(0,40,290);cam.lookAt(0,0,0);
      scene.add(new THREE.HemisphereLight(0xffffff,0x8a8a8a,.95));const dl=new THREE.DirectionalLight(0xffffff,.55);dl.position.set(120,220,260);scene.add(dl);
      const turn=new THREE.Group(),fr=new THREE.Group();scene.add(turn);turn.add(fr);fr.rotation.x=-Math.PI/2;fr.position.y=-D.L/2;
      const frames=b.items.filter(d=>d.parts),groups=frames.map(d=>{const g=new THREE.Group();g.visible=false;fr.add(g);
        for(const p of d.parts){let geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(p.v,3));geo.setIndex(p.f);geo=geo.toNonIndexed();geo.computeVertexNormals();
          const hi=p.role==='hi',m=new THREE.Mesh(geo,new THREE.MeshStandardMaterial({color:COL[p.role],roughness:.75,flatShading:true,polygonOffset:true,polygonOffsetFactor:hi?0:2,polygonOffsetUnits:hi?0:2}));
          m.position.y=p.side*9;m.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo,25),edge));g.add(m);}
        return g;});
      return {b,r:null,cv,scene,cam,turn,frames,groups,lab,sc};});
    const PW=1500,PH=250,x0=110,y0=PH-58,sx=(PW-x0-260)/Math.max(1,N-1),vmax=Math.max(.8,Math.ceil(top*5)/5),sy=(y0-14)/vmax,X=i=>x0+i*sx,Y=v=>y0-Math.min(v,vmax)*sy;
    let h='<line x1="'+x0+'" y1="'+y0+'" x2="'+(X(N-1)+10)+'" y2="'+y0+'" stroke="#1A1A1A" stroke-width="2"/>';
    for(const t of [0,vmax/2,vmax])h+='<text x="'+(x0-14)+'" y="'+(Y(t)+8)+'" font-size="22" fill="#6B6B6B" text-anchor="end">'+(+t.toFixed(1))+'</text>';
    h+='<text x="'+(x0+X(N-1))/2+'" y="'+(PH-8)+'" font-size="24" fill="#6B6B6B" text-anchor="middle">designs tried</text>';
    h+='<text x="30" y="'+(y0+14)/2+'" font-size="22" fill="#6B6B6B" text-anchor="middle" transform="rotate(-90 30 '+(y0+14)/2+')">best (N·m)</text>';
    B.forEach((b,j)=>{h+='<polyline class="gl" data-j="'+j+'" fill="none" stroke="#9A9A9A" stroke-width="4" stroke-linejoin="round" points=""/><text class="gt" data-j="'+j+'" font-size="24" fill="#6B6B6B"></text>';});
    svg.innerHTML=h;const L=[...svg.querySelectorAll('.gl')],T=[...svg.querySelectorAll('.gt')];
    let k=0,t=0,ry=.6,last=performance.now(),hold=0;
    function show(){const cur=B.map(b=>{const q=b.items[Math.min(k,b.items.length-1)];return k<0?0:q.best;}),lead=cur.indexOf(Math.max(...cur));
      const ys=B.map((b,j)=>[Y(cur[j]),j]).sort((a,c)=>a[0]-c[0]);for(let q=1;q<ys.length;q++)ys[q][0]=Math.max(ys[q][0],ys[q-1][0]+28);
      B.forEach((b,j)=>{const n=Math.min(k,b.items.length-1),on=j===lead;
        L[j].setAttribute('points',b.items.slice(0,n+1).map(q=>X(q.i).toFixed(0)+','+Y(q.best).toFixed(0)).join(' '));L[j].setAttribute('stroke',on?'#A3242A':'#9A9A9A');L[j].setAttribute('stroke-width',on?6:4);
        const y=ys.find(q=>q[1]===j)[0];T[j].setAttribute('x',X(N-1)+26);T[j].setAttribute('y',y+8);T[j].setAttribute('fill',on?'#A3242A':'#6B6B6B');T[j].setAttribute('font-weight',on?600:400);T[j].textContent=b.label+' '+cur[j].toFixed(2);
        const v=V[j];let f=-1;v.frames.forEach((d,q)=>{if(d.i<=n)f=q;});v.groups.forEach((g,q)=>g.visible=q===f);
        v.lab.style.color=on?'#A3242A':'#1A1A1A';v.sc.textContent='best of '+(n+1)+': '+cur[j].toFixed(2)+' N·m';});}
    show();
    (function loop(now){requestAnimationFrame(loop);const dt=Math.min(.05,(now-last)/1000);last=now;if(!sec.classList.contains('on')){k=0;t=0;hold=0;for(const v of V)if(v.r){v.r.forceContextLoss();v.r.dispose();v.r.domElement.remove();v.r=null;}return;}
      for(const v of V)if(!v.r){try{v.r=new THREE.WebGLRenderer({antialias:true,alpha:true});}catch(e){continue;}v.r.setPixelRatio(Math.min(devicePixelRatio||1,2));v.r.setSize(W,H);v.cv.appendChild(v.r.domElement);}
      ry+=dt*.35;t+=dt;if(t>(hold||.45)){t=0;if(k>=N-1){hold=hold?0:5;if(!hold)k=0;}else k=Math.min(N-1,k+Math.max(1,Math.ceil(N/50)));show();}
      for(const v of V)if(v.r){v.turn.rotation.set(.12,ry,0);v.r.render(v.scene,v.cam);}})(last);
  });
}
document.querySelectorAll('.gen').forEach(gen);
</script>
'''

S('div-gen', '<h2>Generating the gripper:<br>structure, then shape</h2>', 'divider')

def tree_svg():
    """structure tree with the best score of each branch so far (read from the exported files)"""
    g1 = {b['name']: b for b in json.load(open(HERE.parent / 'assets/gen.json'))['branches']}
    g2 = {b['name']: b for b in json.load(open(HERE.parent / 'assets/gen2.json'))['branches']} if (HERE.parent / 'assets/gen2.json').exists() else {}
    def node(x, y, lab, b, sub=''):
        on = b is not None and b['best'] >= max([q['best'] for q in list(g1.values()) + list(g2.values())]) - 1e-9
        c = KW if on else INK
        return (f'<rect x="{x - 170}" y="{y - 62}" width="340" height="124" rx="14" fill="#fff" stroke="{c}" stroke-width="{4 if on else 2}"/>'
                f'<text x="{x}" y="{y - 14}" font-size="30" font-weight="600" fill="{c}" text-anchor="middle">{lab}</text>'
                f'<text x="{x}" y="{y + 26}" font-size="26" fill="{MUTED}" text-anchor="middle">{sub or (f"{b["best"]:.2f} N·m, {len(b["items"])} tried" if b else "queued")}</text>')
    xs1 = [260, 660, 1060, 1460]; n1 = [('flat', 'flat'), ('cradle', 'cradle'), ('comb', 'comb, locks'), ('comb_free', 'comb, free')]
    xs2 = [260, 660, 1060, 1460]; n2 = [('comb_one', 'comb on one jaw'), ('pins', 'fins split in two'), ('comb_square', 'flat-topped fins'), ('comb_free_stiff', 'no lock, stiff springs')]
    h = f'<text x="860" y="40" font-size="26" fill="{MUTED}" text-anchor="middle">generation 1: what sits on the grasp face</text>'
    for x in xs2: h += f'<path d="M1060 192 C1060 300 {x} 330 {x} 438" fill="none" stroke="#C9C9C9" stroke-width="3"/>'
    h += f'<rect x="620" y="372" width="480" height="40" fill="#fff"/><text x="860" y="402" font-size="26" fill="{MUTED}" text-anchor="middle">generation 2: one change to the leader</text>'
    for x, (k, lab) in zip(xs1, n1): h += node(x, 130, lab, g1.get(k))
    for x, (k, lab) in zip(xs2, n2): h += node(x, 500, lab, g2.get(k))
    return f'<svg viewBox="0 0 1720 580" style="width:1720px">{h}</svg>'

S('tree', f"""<h2>The search edits the <span class="kw">structure</span>, not only sizes</h2>
<div class="main" style="margin:0 -60px"><div class="center">{tree_svg()}</div>
<p class="small" style="text-align:center;margin-top:20px">Best score so far per structure: mean torque held over 4 handles × 5 grasps. Red = current leader. Searches still running.</p></div>""")

S('gen', f'''<h2>Four structures <span class="kw">compete</span>; search tunes each</h2>
<div class="main" style="margin-top:-10px"><div class="gen" data-src="assets/gen.json" data-w="400" data-h="470" style="display:flex;justify-content:center;gap:30px"></div>
<div style="text-align:center;margin-top:26px"><svg class="genplot" viewBox="0 0 1500 250" style="width:1500px"></svg></div>
<p class="small" style="text-align:center">Score: mean torque held over 4 handles × 5 grasps (root to tip, and tilted 20°). Moving or raised parts in red.</p></div>''')
S('gen2', f'''<h2>Then four <span class="kw">edits</span> of the winning comb</h2>
<div class="main" style="margin-top:-10px"><div class="gen" data-src="assets/gen2.json" data-w="400" data-h="470" style="display:flex;justify-content:center;gap:30px"></div>
<div style="text-align:center;margin-top:26px"><svg class="genplot" viewBox="0 0 1500 250" style="width:1500px"></svg></div>
<p class="small" style="text-align:center">Score: mean torque held over 4 handles × 5 grasps (root to tip, and tilted 20°). Moving or raised parts in red.</p></div>''')
VAL = Z / 'validate_20261211'
def vsweep(n):
    f = VAL / n / 'results.json'
    return json.load(open(f)) if f.exists() else []
def valong(lab, n, c, b): return (lab, [smean(vsweep(n), 'depth', d) for d in DEPTHS], c, b)
def vtilt(lab, n, c, b): return (lab, [smean(vsweep(n), 'tilt', t) for t in TILTS], c, b)
S('gen-valid', f"""<h2>Full test: flat-topped fins hold <span class="kw">more</span>, everywhere but the tip</h2>
<div class="main"><div class="split" style="gap:20px">{lines(along(('fixed cradle', 'rigid_free2', RIGID, 0)) + [valong('first comb', 'comb', SINGLE, 0), valong('no lock, stiff', 'comb_free_stiff', '#C9C9C9', 0), valong('flat tops', 'comb_square', KW, 1)], DEPTHS, DLAB, 'where on the finger the handle is held', w=930, vmax=1.25)}
{lines(tilt(('fixed cradle', 'rigid_free2', RIGID, 0)) + [vtilt('first comb', 'comb', SINGLE, 0), vtilt('no lock, stiff', 'comb_free_stiff', '#C9C9C9', 0), vtilt('flat tops', 'comb_square', KW, 1)], TILTS, TLAB, 'handle tilted in the grasp', w=930, vmax=1.25)}</div>
<p class="small" style="text-align:center;margin-top:10px">Search winners re-tested on 7 handles, slow ramp. Mean torque held, N·m.</p></div>""")

S('methods', f'''<h2>Every <span class="kw">method</span> from the papers, same problem, same budget</h2>
<div class="main" style="margin-top:-10px"><div class="gen" data-src="assets/methods.json" data-w="285" data-h="400" style="display:flex;justify-content:center;gap:14px"></div>
<div style="text-align:center;margin-top:26px"><svg class="genplot" viewBox="0 0 1500 250" style="width:1500px"></svg></div>
<p class="small" style="text-align:center">12 slots per jaw: <b style="color:#A3242A">red</b> fin that locks, <b style="color:#B8860B">yellow</b> fin left free, <b style="color:#4A5560">dark</b> rigid ridge. Score: 2 handles × 4 grasps, faster test. Budget 800 proposals each; the plot counts different designs (a repeat is not simulated again).</p></div>''')
def vmean(n):
    v = [smean(vsweep(n), 'depth', d) for d in DEPTHS]; v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else 0.
S('methods-valid', f"""<h2>On the full test, the <span class="kw">structure</span> matters more than the method</h2>
<div class="main" style="text-align:center">{bars([('random', vmean('m_random'), RIGID), ('Transform2Act', vmean('m_t2a'), RIGID), ('CuCo', vmean('m_cuco'), RIGID), ('BodyGen', vmean('m_bodygen'), RIGID), ('LLM operator', vmean('m_llm'), RIGID), ('plain comb', vmean('comb'), SINGLE), ('flat tops', vmean('comb_square'), KW)], 1.0, 'mean torque held (N·m)', w=1500, h=600)}
<p class="small" style="text-align:center;margin-top:10px">Each method's best slot row, re-tested on 7 handles at 8 places along the finger. The fast score used 2 handles; its gains over a plain comb did not carry over. Plain comb and flat tops: winners of the structure search.</p></div>""")

HAS_M2 = (HERE.parent / 'assets' / 'methods2.json').exists() and len(json.load(open(HERE.parent / 'assets' / 'methods2.json'))['branches']) > 0
if HAS_M2:
    S('methods2', f'''<h2>Round two: same methods on the <span class="kw">flat-topped</span> comb, four handles</h2>
<div class="main" style="margin-top:-10px"><div class="gen" data-src="assets/methods2.json" data-w="285" data-h="400" style="display:flex;justify-content:center;gap:14px"></div>
<div style="text-align:center;margin-top:26px"><svg class="genplot" viewBox="0 0 1500 250" style="width:1500px"></svg></div>
<p class="small" style="text-align:center">16 slots per jaw on the validated flat-topped finger. Score: 4 handles × 4 grasps. <b style="color:#A3242A">Red</b> locks, <b style="color:#B8860B">yellow</b> free, <b style="color:#4A5560">dark</b> rigid. 400 designs per method.</p></div>''')

S('div-methods', '<h2>All the methods<br>from the papers</h2>', 'divider')

S('methods-map', f"""<h2>What we took from each <span class="kw">paper</span></h2>
<div class="main" style="margin-top:-20px">{table(['paper', 'its method', 'here'], [
 ([('Snake co-design', INK), ('trust-region search (TuRBO)', INK), ('their optimizer, on slots', INK)], False),
 ([('', INK), ('language model as search operator', INK), ('their prompt, 24 per call', INK)], False),
 ([('Transform2Act', INK), ('edit skeleton, then sizes; GNN, PPO', INK), ('skeleton = part in each slot', INK)], False),
 ([('BodyGen', INK), ('same, with a transformer', INK), ('same episode, transformer', INK)], False),
 ([('CuCo (OpenReview)', INK), ('automaton grows the body; curriculum', INK), ('row grows 3, 6, 12 cells', INK)], False),
 ([('Learning to Reconfigure', INK), ('learn which joints lock; scheduler', INK), ('which fins lock, per grasp', INK)], False),
 ([('SuperDex', INK), ('contact simulator', INK), ('2 mm part test; final check', INK)], False)], [420, 700, 560])}
<p class="small" style="text-align:center;margin-top:18px">Their released code handles capsule or voxel robots only, so the algorithms were rewritten on our design space.</p></div>""")


# Learning to Reconfigure on the comb: shown once the run has data (refresh.sh copies it into assets)
_rc = HERE.parent / 'assets' / 'reconfig.json'
HAS_RC = _rc.exists() and len(json.load(open(_rc))['branches']) > 0
if HAS_RC:
    S('reconfig', f"""<h2>One comb, a learned <span class="kw">setting</span> for each grasp</h2>
<div class="main" style="margin-top:-10px"><div class="gen" data-src="assets/reconfig.json" data-w="330" data-h="430" style="display:flex;justify-content:center;gap:14px"></div>
<div style="text-align:center;margin-top:26px"><svg class="genplot" viewBox="0 0 1500 250" style="width:1500px"></svg></div>
<p class="small" style="text-align:center">Learning to Reconfigure: the hardware stays, each fin learns lock or free and a pre-set height. <b style="color:#A3242A">Red</b> locks, <b style="color:#B8860B">yellow</b> stays free. Score on that grasp only, 2 handles.</p></div>""")
_rr = HERE.parent / 'assets' / 'reconfig_result.json'
HAS_RR = _rr.exists()
if HAS_RR:
    _r = json.load(open(_rr)); _T = [('root', 'at the root'), ('tip', 'at the tip'), ('tilted', 'tilted 20°'), ('middle', 'in the middle'), ('between', 'new: between'), ('tilted_back', 'new: tilted back')]
    _C = ['passive_comb', 'one_for_all', 'scheduler']
    def _row(t, lab):
        v = [_r[c][t] for c in _C]; m = max(v)
        return ([(lab, INK)] + [(f'{x:.2f}', KW if x >= m - 1e-9 else INK) for x in v] + [(_r['scheduler_picks'][t].replace('primitive_', '').replace('_', ' '), MUTED)], False)
    _mean = [sum(_r[c][t] for t, _ in _T) / len(_T) for c in _C]
    S('reconfig-result', f"""<h2>Does choosing a setting beat the <span class="kw">passive</span> comb?</h2>
<div class="main">{table(['handle held', 'passive comb', 'one learned setting', 'scheduler picks', 'setting picked'], [_row(t, l) for t, l in _T] +
 [([('mean', INK)] + [(f'{x:.2f}', KW if x >= max(_mean) - 1e-9 else INK) for x in _mean] + [('', MUTED)], True)], [380, 300, 360, 320, 320])}
<p class="small" style="text-align:center;margin-top:26px">Torque held, N·m, 2 handles. Passive comb: every fin up and locking after closing. The last two grasps were never trained on.</p></div>""")

S('evo', f"""<h2>The search <span class="kw">grows</span> the cradle, design by design</h2>
<div class="main"><div class="split" style="gap:40px"><div class="evo" data-src="assets/evo.json" data-w="760" data-h="700" style="width:760px;height:700px"></div>
<div><svg class="evoplot" viewBox="0 0 760 470" style="width:760px"></svg><p class="evocap body" style="text-align:center;margin-top:18px"></p>
<p class="small" style="text-align:center;margin-top:14px">200 designs, each tested on 7 handles in 3 places. Ridges in red.</p></div></div></div>""")

VAL2 = Z / 'validate2_20261212'; ROB = Z / 'robust_20261213'
def v2sweep(n, root=None):
    f = (root or VAL2) / n / 'results.json'
    return json.load(open(f)) if f.exists() else []
def v2mean(n, kind='depth', root=None):
    v = [smean(v2sweep(n, root), kind, d) for d in (DEPTHS if kind == 'depth' else TILTS)]; v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else 0.
def v2along(lab, n, c, b, root=None): return (lab, [smean(v2sweep(n, root), 'depth', d) for d in DEPTHS], c, b)
HAS_V2 = all((VAL2 / f'm_{m}' / 'results.json').exists() for m in ('random', 'turbo', 't2a', 'bodygen', 'cuco', 'llm'))
if HAS_V2:
    _m2 = [('random', 'm_random'), ('TuRBO', 'm_turbo'), ('T2Act', 'm_t2a'), ('BodyGen', 'm_bodygen'), ('CuCo', 'm_cuco'), ('LLM', 'm_llm')]
    S('methods2-valid', f"""<h2>Held straight, every method now <span class="kw">beats</span> the uniform comb</h2>
<div class="main"><div class="split" style="gap:20px"><div style="text-align:center">{bars([(l, v2mean(n), KW if n == 'm_llm' else RIGID) for l, n in _m2] + [('uniform', vmean('comb_square'), SINGLE)], 1.2, 'held straight (N·m)', w=900, h=560)}</div>
<div style="text-align:center">{bars([(l, v2mean(n, 'tilt'), KW if n == 'm_llm' else RIGID) for l, n in _m2] + [('uniform', sum(smean(vsweep('comb_square'), 'tilt', t) for t in TILTS) / len(TILTS), SINGLE)], 1.2, 'held tilted (N·m)', w=900, h=560)}</div></div>
<p class="small" style="text-align:center;margin-top:10px">Each method's best slot row on 7 handles. Left: 8 places along the finger. Right: tilted 10° to 30°. Uniform: equal flat-topped fins from the structure search. Tilted, only Transform2Act, BodyGen and the LLM operator beat it; random search falls to 0.71.</p></div>""")
HAS_ROB = all((ROB / f'{d}_{k}' / 'results.json').exists() for d in ('winner', 'comb') for k in ('mu03', 'mu08', 'F20', 'F80'))
if HAS_ROB:
    S('robust', f"""<h2>Friction and grip force: torque <span class="kw">rises</span> with both</h2>
<div class="main"><div class="split" style="gap:20px">{lines([v2along('friction 0.3', 'winner_mu03', '#C9C9C9', 0, ROB), v2along('0.5', 'm_llm', RIGID, 0), v2along('0.8', 'winner_mu08', KW, 1, ROB)], DEPTHS, DLAB, 'where on the finger the handle is held', w=930, vmax=2.0)}
{lines([v2along('20 N per jaw', 'winner_F20', '#C9C9C9', 0, ROB), v2along('40 N', 'm_llm', RIGID, 0), v2along('80 N', 'winner_F80', KW, 1, ROB)], DEPTHS, DLAB, 'where on the finger the handle is held', w=930, vmax=2.0)}</div>
<p class="small" style="text-align:center;margin-top:10px">Round-two best design, 7 handles. Mean along the finger: friction 0.3 / 0.5 / 0.8 gives {v2mean('winner_mu03', root=ROB):.2f} / {v2mean('m_llm'):.2f} / {v2mean('winner_mu08', root=ROB):.2f} N·m (uniform flat tops: {v2mean('comb_mu03', root=ROB):.2f} / {vmean('comb_square'):.2f} / {v2mean('comb_mu08', root=ROB):.2f}); 20 / 40 / 80 N gives {v2mean('winner_F20', root=ROB):.2f} / {v2mean('m_llm'):.2f} / {v2mean('winner_F80', root=ROB):.2f} (uniform: {v2mean('comb_F20', root=ROB):.2f} / {vmean('comb_square'):.2f} / {v2mean('comb_F80', root=ROB):.2f}).</p></div>""")

HAS_LK = all((VAL2 / f'lock{b}' / 'results.json').exists() for b in (10, 20, 50))
if HAS_LK:
    _lk = [('10 N', 'lock10'), ('20 N', 'lock20'), ('50 N', 'lock50'), ('ideal lock', 'm_llm')]
    S('lock2', f"""<h2>The searched row needs a <span class="kw">strong</span> lock: 50 N keeps 85%</h2>
<div class="main"><div class="split" style="gap:20px"><div style="text-align:center">{bars([(l, v2mean(n), KW if n == 'm_llm' else RIGID) for l, n in _lk], 1.2, 'held straight (N·m)', w=900, h=560)}</div>
<div style="text-align:center">{bars([(l, v2mean(n, 'tilt'), KW if n == 'm_llm' else RIGID) for l, n in _lk], 1.2, 'held tilted (N·m)', w=900, h=560)}</div></div>
<p class="small" style="text-align:center;margin-top:10px">Round-two best design; each fin lets go above the force shown. 7 handles. Uniform flat-topped comb at the same lock: {v2mean('uniform_lock20'):.2f} / {v2mean('uniform_lock20', 'tilt'):.2f} at 20 N, {v2mean('uniform_lock50'):.2f} / {v2mean('uniform_lock50', 'tilt'):.2f} at 50 N: the searched row pays off only with a strong lock. The lock itself is not designed.</p></div>""")

VAL3 = Z / 'validate3_20261218'
_m3 = [('random', 'm_random'), ('TuRBO', 'm_turbo'), ('T2Act', 'm_t2a'), ('BodyGen', 'm_bodygen'), ('CuCo', 'm_cuco'), ('LLM', 'm_llm')]
HAS_V3 = all((VAL3 / n / 'results.json').exists() for _, n in _m3)
if HAS_V3:
    _z3 = [('LLM, no scores', 'm_llm_zeroshot')] if (VAL3 / 'm_llm_zeroshot' / 'results.json').exists() else []
    _ref3 = [('round 2 best', 'lock20', VAL2), ('uniform flat tops', 'uniform_lock20', VAL2)]
    _all3 = [(l, n, VAL3) for l, n in _m3 + _z3] + _ref3
    _rows3 = sorted(((l, v2mean(n, 'depth', r), v2mean(n, 'tilt', r), r is VAL2) for l, n, r in _all3), key=lambda x: -x[1] - x[2])
    _top3 = max(x[1] + x[2] for x in _rows3 if not x[3])
    def _r3(l, a, t, ref):
        c = MUTED if ref else (KW if a + t >= _top3 - 1e-9 else INK)
        return ([(l + (' (20 N lock)' if ref else ''), c), (f'{a:.2f}', c), (f'{t:.2f}', c)], False)
    S('methods3-valid', f"""<h2>With a 20 N lock, straight grasps hit a <span class="kw">ceiling</span> near 0.8 N·m</h2>
<div class="main">{table(['best row of', 'held straight', 'held tilted'], [_r3(*x) for x in _rows3], [620, 330, 330]).replace('padding:22px 24px', 'padding:11px 24px').replace('margin:40px auto 0', 'margin:10px auto 0')}
<p class="small" style="text-align:center;margin-top:22px">N·m, 7 handles; straight: 8 places along the finger, tilted: 10° to 30°. Round three: every locked fin lets go above 20 N, in the search score and in this test; 400 designs per method. LLM, no scores: 24 designs from the task text alone; its best is sixteen 9 mm locked fins and ties the searched LLM row. Tilted, CuCo and both LLM rows gain 0.12 to 0.15 over the uniform comb.</p></div>""")

HAS_LK3 = HAS_V3 and all((VAL3 / f'{n}_lock{b}' / 'results.json').exists() for n in ('cuco', 'llm_zeroshot') for b in ('50', 'none'))
if HAS_LK3:
    _lx = ['20 N', '50 N', 'ideal']
    def _lk3(kind):
        S_ = [('CuCo row', [v2mean('m_cuco', kind, VAL3), v2mean('cuco_lock50', kind, VAL3), v2mean('cuco_locknone', kind, VAL3)], RIGID, 0),
              ('9 mm row', [v2mean('m_llm_zeroshot', kind, VAL3), v2mean('llm_zeroshot_lock50', kind, VAL3), v2mean('llm_zeroshot_locknone', kind, VAL3)], KW, 1),
              ('round 2 best', [v2mean('lock20', kind), v2mean('lock50', kind), v2mean('m_llm', kind)], '#5F7387', 0),
              ('uniform flat', [v2mean('uniform_lock20', kind), v2mean('uniform_lock50', kind), vmean('comb_square') if kind == 'depth' else sum(smean(vsweep('comb_square'), 'tilt', t) for t in TILTS) / len(TILTS)], '#C9C9C9', 0)]
        return lines(S_, _lx, _lx, 'lock strength (fin lets go above)', w=900, h=560, vmax=1.3)
    S('lock3', f"""<h2>Lock strength moves torque as much as the <span class="kw">row</span> does</h2>
<div class="main"><div class="split" style="gap:20px"><div style="text-align:center"><p class="small">held straight</p>{_lk3('depth')}</div>
<div style="text-align:center"><p class="small">held tilted</p>{_lk3('tilt')}</div></div>
<p class="small" style="text-align:center;margin-top:10px">7 handles, N·m. 9 mm row: sixteen 9 mm locked fins, proposed by the language model with no scores. CuCo's row was searched with the 20 N lock, the round-two row with an ideal lock: each is best near the lock it was searched with. What to build next is the lock.</p></div>""")

R4 = Path('/mnt/nvme1/haonan/zero_gripper_runs/codesign4_20261219')
HAS_R4 = (R4 / 'llm' / 'history.jsonl').exists()
if HAS_R4:
    def _r4log(m):
        d = {}
        for ln in open(R4 / f'{m}.log'):
            t = ln.split()
            if len(t) > 2 and t[0] == m: d[int(t[1])] = float(t[-1])
        return d
    _h = [json.loads(l) for l in open(R4 / 'llm' / 'history.jsonl')]
    _r4 = {'CuCo': _r4log('cuco'), 'random': _r4log('random'), 'LLM': {i + 1: h['best'] for i, h in enumerate(_h) if (i + 1) % 24 == 0}}
    _upto = lambda d, x: max([v for n, v in d.items() if n <= x], default=None) if x < max(d) + 24 else None
    _n4 = max(max(d) for d in _r4.values()); _xs4 = list(range(24, _n4 + 1, 24))
    _s4 = [(k, [_upto(_r4[k], x) for x in _xs4], c, b) for k, c, b in (('random', '#C9C9C9', 0), ('CuCo', RIGID, 0), ('LLM', KW, 1))]
    S('round4', f"""<h2>Round four scores every design on all <span class="kw">seven</span> handles</h2>
<div class="main" style="text-align:center">{lines(_s4, _xs4, [str(x) if x % 48 == 0 else '' for x in _xs4], 'designs scored', w=1500, h=600, vmax=1.2)}
<p class="small" style="text-align:center;margin-top:10px">Best search score so far (mean over 7 handles × 4 grasps, 20 N lock; 7× the simulations per design of round three). Still running. Language model starts from random's first 24. Round two, per-grasp feedback: search score 1.54, but the full test gives {v2mean('m_llm_diag'):.2f} straight / {v2mean('m_llm_diag', 'tilt'):.2f} tilted, level with the plain language model ({v2mean('m_llm'):.2f} / {v2mean('m_llm', 'tilt'):.2f}).</p></div>""")

_fast3 = [('random', 'm_random', 1.061), ('TuRBO', 'm_turbo', 1.031), ('T2Act', 'm_t2a', .993), ('BodyGen', 'm_bodygen', .894), ('CuCo', 'm_cuco', .994),
          ('LLM', 'm_llm', 1.103), ('LLM, no scores', 'm_llm_zeroshot', 1.013), ('LLM + per-grasp', 'm_llm_diag', 1.154)]
if HAS_V3 and all((VAL3 / n / 'results.json').exists() for _, n, _ in _fast3):
    def _scatter(pts, w=1300, h=640):
        x0, x1, y0, y1 = 140, w - 260, h - 100, 40; fx = lambda v: x0 + (v - .85) / (1.2 - .85) * (x1 - x0); fy = lambda v: y0 - (v - .6) / (.95 - .6) * (y0 - y1)
        g = [f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}" stroke="{INK}" stroke-width="2"/>', f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{INK}" stroke-width="2"/>',
             f'<text x="{(x0 + x1) / 2}" y="{h - 20}" font-size="24" fill="{MUTED}" text-anchor="middle">search score (4 handles × 4 grasps, N·m)</text>',
             f'<text x="40" y="{(y0 + y1) / 2}" font-size="24" fill="{MUTED}" text-anchor="middle" transform="rotate(-90 40 {(y0 + y1) / 2})">full test (7 handles, N·m)</text>']
        for t in (.9, 1., 1.1, 1.2): g.append(f'<text x="{fx(t)}" y="{y0 + 34}" font-size="22" fill="{INK}" text-anchor="middle">{t:.1f}</text>')
        for t in (.6, .7, .8, .9): g.append(f'<text x="{x0 - 14}" y="{fy(t) + 8}" font-size="22" fill="{INK}" text-anchor="end">{t:.1f}</text><line x1="{x0}" y1="{fy(t)}" x2="{x1}" y2="{fy(t)}" stroke="#EEE"/>')
        for l, f, v, c in pts:
            g.append(f'<circle cx="{fx(f):.0f}" cy="{fy(v):.0f}" r="11" fill="{c}"/><text x="{fx(f) + 18:.0f}" y="{fy(v) + 8:.0f}" font-size="24" fill="{c}">{l}</text>')
        return f'<svg viewBox="0 0 {w} {h}" style="width:{w}px">' + ''.join(g) + '</svg>'
    _pts = [(l, f, (v2mean(n, 'depth', VAL3) + v2mean(n, 'tilt', VAL3)) / 2, KW if n == 'm_llm_diag' else RIGID) for l, n, f in _fast3]
    S('fast-vs-full', f"""<h2>A higher search score no longer means a better <span class="kw">grip</span></h2>
<div class="main" style="text-align:center">{_scatter(_pts)}
<p class="small" style="text-align:center;margin-top:6px">Round three (20 N lock), each method's best row. Full test: mean of held straight and held tilted. Giving the language model the 16 per-grasp scores lifts the search score to 1.15 but the full test falls to 0.77: the search fits the four handles and four grasps it is scored on.</p></div>""")

# Dec 18: every slot a locked fin of one height (fast score, 4 handles x 4 grasps), uniform_rows.py
UNI_H = list(range(3, 13))
UNI = {'ideal': [.678, .982, .955, 1.226, 1.2, 1.348, 1.382, 1.285, 1.254, 1.2], '20N': [.699, .974, .783, 1.006, .895, .924, 1.013, .874, .891, .827]}
S('uniform-rows', f"""<h2>One <span class="kw">number</span>, the fin height, gets 91% of the search</h2>
<div class="main" style="text-align:center">{lines([('ideal lock', UNI['ideal'], KW, 1), ('best found', [1.514] * 10, '#E3B4B6', 0), ('20 N lock', UNI['20N'], RIGID, 1), ('best found', [1.103] * 10, '#B8C0C8', 0)], UNI_H, [str(h) for h in UNI_H], 'height of every fin (mm), all 16 slots locked fins', w=1500, h=600, vmax=1.6)}
<p class="small" style="text-align:center;margin-top:10px">Fast score, 4 handles × 4 grasps, N·m. A row of 9 mm locked fins scores 1.38 with an ideal lock and 1.01 with a 20 N lock; random search needs 400 designs to reach 1.25 and 1.06, and the best of six methods reaches 1.51 and 1.10.</p></div>""")

_rr2 = HERE.parent / 'assets' / 'reconfig2_result.json'
HAS_RR2 = _rr2.exists()
if HAS_RR2:
    _r2 = json.load(open(_rr2))
    def _row2(t, lab):
        v = [_r2[c][t] for c in _C]; m = max(v)
        return ([(lab, INK)] + [(f'{x:.2f}', KW if x >= m - 1e-9 else INK) for x in v] + [(_r2['scheduler_picks'][t].replace('primitive_', '').replace('_', ' '), MUTED)], False)
    _mean2 = [sum(_r2[c][t] for t, _ in _T) / len(_T) for c in _C]
    S('reconfig2-result', f"""<h2>With four handles, <span class="kw">one</span> learned setting is nearly enough</h2>
<div class="main">{table(['handle held', 'passive comb', 'one learned setting', 'scheduler picks', 'setting picked'], [_row2(t, l) for t, l in _T] +
 [([('mean', INK)] + [(f'{x:.2f}', KW if x >= max(_mean2) - 1e-9 else INK) for x in _mean2] + [('', MUTED)], True)], [380, 300, 360, 320, 320])}
<p class="small" style="text-align:center;margin-top:26px">Round two: flat-topped comb, 16 slots, 4 handles, N·m. Choosing a setting per grasp adds 0.02 over one setting for all; both beat the passive comb by 0.2. One training run.</p></div>""")
SEEDS = {'random': (1.251, 1.037, 1.099), 'TuRBO': (1.315, 1.573, 1.330), 'Transform2Act': (1.402, 1.396, 1.442), 'BodyGen': (1.447, 1.420, 1.388), 'CuCo': (1.514, 1.401, 1.399)}
def _srow(l, v):
    return ([(l, INK)] + [(f'{x:.2f}', INK) for x in v] + [(f'{sum(v) / 3:.2f}', KW if l != 'random' else INK)], False)
S('seeds', f"""<h2>Three seeds: the methods are <span class="kw">tied</span>, all well above random</h2>
<div class="main">{table(['method', 'seed 0', 'seed 1', 'seed 2', 'mean'], [_srow(l, v) for l, v in SEEDS.items()] + [([('LLM operator', INK), ('1.48', INK), ('', INK), ('', INK), ('one run', MUTED)], False)], [420, 260, 260, 260, 260])}
<p class="small" style="text-align:center;margin-top:26px">Best fast score after 400 designs (4 handles × 4 grasps, N·m). TuRBO alone spans 1.32 to 1.57, more than the gap between any two methods' means.</p></div>""")

ORDER_ = ['cover', 'problem', 'three', 'video-mis', 'why-slope', 'video-fam', 'view3d', 'div-test', 'creep', 'creep-effect', 'round', 'div-pose', 'pose-problem', 'pose-saddle', 'pose-video', 'pose-video2', 'pose-fins', 'pose-tilt', 'pose-lock', 'div-gen', 'tree', 'gen', 'gen2', 'gen-valid', 'evo', 'div-methods', 'methods-map', 'methods', 'methods-valid', 'next', 'material-backbone', 'material-holes', 'div-backup', 'numbers', 'backup-limits']
ORDER = [k for k in ORDER_ if not k.startswith('reconfig')]
if HAS_M2: ORDER.insert(ORDER.index('methods-valid') + 1, 'methods2')
if HAS_M2 and HAS_V2: ORDER.insert(ORDER.index('methods2') + 1, 'methods2-valid')
if HAS_M2 and HAS_V2 and HAS_ROB: ORDER.insert(ORDER.index('methods2-valid') + 1, 'robust')
if 'robust' in ORDER and HAS_LK: ORDER.insert(ORDER.index('robust') + 1, 'lock2')
_at = ORDER.index('lock2' if 'lock2' in ORDER else 'robust' if 'robust' in ORDER else 'methods2-valid' if 'methods2-valid' in ORDER else 'methods2' if HAS_M2 else 'methods-valid') + 1
ORDER[_at:_at] = (['reconfig'] if HAS_RC else []) + (['reconfig-result'] if HAS_RR else [])
if HAS_RR and HAS_RR2: ORDER.insert(ORDER.index('reconfig-result') + 1, 'reconfig2-result')
if 'methods2-valid' in ORDER: ORDER.insert(ORDER.index('methods2-valid') + 1, 'seeds')
if 'lock2' in ORDER and HAS_V3: ORDER.insert(ORDER.index('lock2') + 1, 'methods3-valid')
if 'seeds' in ORDER: ORDER.insert(ORDER.index('seeds') + 1, 'uniform-rows')
if 'methods3-valid' in ORDER and HAS_LK3: ORDER.insert(ORDER.index('methods3-valid') + 1, 'lock3')
if 'methods3-valid' in ORDER and 'fast-vs-full' in [re.search(r'id="([^"]+)"', s).group(1) for s in slides]: ORDER.insert(ORDER.index('methods3-valid') + 1, 'fast-vs-full')
if HAS_R4: ORDER.insert(ORDER.index('lock3' if 'lock3' in ORDER else 'methods3-valid') + 1, 'round4')
_by = {re.search(r'id="([^"]+)"', s).group(1): s for s in slides}
slides = [_by[k] for k in ORDER]
CSS = open(HERE / 'ref_css.txt').read() + '\n.vb{font:600 26px Inter,Arial,sans-serif;padding:10px 26px;border:2px solid #DADADA;border-radius:10px;background:#fff;color:#1A1A1A;cursor:pointer}.vb.on{border-color:#A3242A;color:#A3242A}'
VIEW = '\n<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>\n<script>\nconst MODELS=__MODELS__;\nconst COL={single:0x5F7387,arms:0x9AA6B2,pad:0xD9A441,hi:0xA3242A,ridge:0x4A5560};\nfunction viewer(el){\n  const M=MODELS[el.dataset.model],W=+el.dataset.w,H=+el.dataset.h,big=!!el.dataset.big,allhi=!!el.dataset.allhi;\n  let r;try{r=new THREE.WebGLRenderer({antialias:true,alpha:true});}catch(e){el.textContent=\'3D view needs WebGL\';return;}\n  r.setPixelRatio(Math.min(devicePixelRatio||1,2));r.setSize(W,H);el.appendChild(r.domElement);\n  const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(28,W/H,10,2000);\n  const tip=el.dataset.mode===\'small\';cam.position.set(0,tip?M.L/2:40,tip?205:(big?245:250));cam.lookAt(0,tip?M.L/2-32:0,0);\n  scene.add(new THREE.HemisphereLight(0xffffff,0x8a8a8a,.95));\n  const dl=new THREE.DirectionalLight(0xffffff,.55);dl.position.set(120,220,260);scene.add(dl);\n  const turn=new THREE.Group(),fr=new THREE.Group();scene.add(turn);turn.add(fr);\n  fr.rotation.x=-Math.PI/2;fr.position.y=-M.L/2;            // finger z -> up\n  const jaws={\'-1\':new THREE.Group(),\'1\':new THREE.Group()};fr.add(jaws[\'-1\'],jaws[\'1\']);\n  const edge=new THREE.LineBasicMaterial({color:0x1A1A1A,transparent:true,opacity:.35});\n  function add(g,geo,color,hi,opacity){\n    geo=geo.toNonIndexed();geo.computeVertexNormals();\n    const m=new THREE.MeshStandardMaterial({color,roughness:.75,metalness:0,flatShading:true,polygonOffset:true,polygonOffsetFactor:hi?0:2,polygonOffsetUnits:hi?0:2,transparent:opacity<1,opacity,depthWrite:opacity>=1});\n    const mesh=new THREE.Mesh(geo,m);g.add(mesh);mesh.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo,25),edge));return mesh;}\n  for(const p of M.parts){const geo=new THREE.BufferGeometry();geo.setAttribute(\'position\',new THREE.Float32BufferAttribute(p.v,3));geo.setIndex(p.f);\n    const role=(allhi&&p.role===\'ridge\')?\'hi\':p.role;add(jaws[p.side],geo,COL[role],role===\'hi\',(tip&&p.side===-1)?.28:1);}\n  // knife handle: 12 x 25 mm stadium, 100 mm long, across the fingers at the grasp height\n  const sh=new THREE.Shape(),rr=+(el.dataset.hr||6),st=+(el.dataset.hs||6.5);sh.moveTo(rr,-st);sh.lineTo(rr,st);sh.absarc(0,st,rr,0,Math.PI,false);sh.lineTo(-rr,-st);sh.absarc(0,-st,rr,Math.PI,2*Math.PI,false);\n  const hg=new THREE.ExtrudeGeometry(sh,{depth:100,bevelEnabled:false,curveSegments:10});\n  hg.applyMatrix4(new THREE.Matrix4().makeBasis(new THREE.Vector3(0,1,0),new THREE.Vector3(0,0,1),new THREE.Vector3(1,0,0)));\n  hg.translate(-50,0,M.grasp_z);\n  const handle=add(fr,hg,0x1A1A1A,true,.3);\n  const cube=add(fr,new THREE.BoxGeometry(2,2,2),0x1A1A1A,true,1);cube.position.set(0,0,M.L-6);cube.visible=false;\n  const G0=+(el.dataset.gap||12);let gap=G0,target=G0,ry=.6,rx=.12,drag=null,idle=0,last=performance.now();\n  el.setMode=m=>{target=m===\'small\'?2:G0;handle.visible=m!==\'small\';cube.visible=m===\'small\';};\n  if(tip){ry=1.25;gap=target=2;el.setMode(\'small\');}\n  const cv=r.domElement;\n  cv.addEventListener(\'pointerdown\',e=>{drag=[e.clientX,e.clientY];cv.setPointerCapture(e.pointerId);el.style.cursor=\'grabbing\';});\n  cv.addEventListener(\'pointermove\',e=>{if(!drag)return;ry+=(e.clientX-drag[0])*.01;rx=Math.max(-1.2,Math.min(1.2,rx+(e.clientY-drag[1])*.01));drag=[e.clientX,e.clientY];idle=2.5;});\n  const up=()=>{drag=null;el.style.cursor=\'grab\';};cv.addEventListener(\'pointerup\',up);cv.addEventListener(\'pointercancel\',up);\n  [\'touchstart\',\'touchend\'].forEach(t=>el.addEventListener(t,e=>e.stopPropagation()));\n  (function loop(now){requestAnimationFrame(loop);const dt=Math.min(.05,(now-last)/1000);last=now;\n    if(!el.closest(\'section\').classList.contains(\'on\'))return;\n    if(!drag){idle-=dt;if(idle<=0)ry+=dt*.45;}\n    gap+=(target-gap)*Math.min(1,dt*6);jaws[\'-1\'].position.y=-gap/2;jaws[\'1\'].position.y=gap/2;\n    turn.rotation.set(rx,ry,0);r.render(scene,cam);})(last);\n}\ndocument.querySelectorAll(\'.v3\').forEach(viewer);\ndocument.querySelectorAll(\'.vb\').forEach(b=>b.onclick=()=>{const s=b.closest(\'section\');s.querySelectorAll(\'.vb\').forEach(x=>x.classList.toggle(\'on\',x===b));s.querySelectorAll(\'.v3\').forEach(v=>v.setMode&&v.setMode(b.dataset.mode));});\n</script>\n'.replace('__MODELS__', MODELS)
html = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Seven Knife Handles</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=swap">
<style>{CSS}</style></head>
<body>
<div id="stage">
{chr(10).join(slides)}
</div>
<div id="nav"><button id="prev" aria-label="Previous slide">&#8592;</button><span id="count"></span><button id="next-slide" aria-label="Next slide">&#8594;</button></div>
<script>
const S=[...document.querySelectorAll('#stage > section')];let i=0;
function fit(){{const st=document.getElementById('stage');const s=Math.min(innerWidth/1920,(innerHeight-40)/1080);st.style.transform='scale('+s+') translate(-50%,-50%)';st.style.marginTop='-20px';}}
function show(n){{i=Math.max(0,Math.min(S.length-1,n));S.forEach((s,j)=>{{s.classList.toggle('on',j===i);s.querySelectorAll('video').forEach(v=>{{if(j===i){{v.currentTime=0;v.play().catch(()=>{{}})}}else v.pause()}})}});document.getElementById('count').textContent=(i+1)+' / '+S.length;try{{history.replaceState(null,'','#'+(i+1))}}catch(e){{}}}}
addEventListener('keydown',e=>{{if(['ArrowRight','PageDown',' '].includes(e.key))show(i+1);if(['ArrowLeft','PageUp'].includes(e.key))show(i-1);}});
document.getElementById('prev').onclick=()=>show(i-1);document.getElementById('next-slide').onclick=()=>show(i+1);
let x0=null;addEventListener('touchstart',e=>x0=e.touches[0].clientX);addEventListener('touchend',e=>{{if(x0===null)return;const d=e.changedTouches[0].clientX-x0;if(Math.abs(d)>40)show(i+(d<0?1:-1));x0=null;}});
addEventListener('resize',fit);fit();show((parseInt(location.hash.slice(1))||1)-1);
</script>
{VIEW}
</body></html>'''
html = html.replace('</body></html>', EVO + GEN + '</body></html>')
OUT.write_text(html)
print('wrote', OUT, len(slides), 'slides')
