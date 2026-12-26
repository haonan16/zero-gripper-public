"""Dec 25 deck: a single-motor gripper that picks a curved needle and sews.
python3 make_deck.py ../index.html — reads experiments/needle_v2 result files directly."""
import json, math, sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / 'index.html'
X = Path('/home/haonan/zero_gripper/experiments/needle_v2')
INK, MUTED, FAINT, KW = '#1A1A1A', '#6B6B6B', '#C9C9C9', '#A3242A'
SLATE, GOLD, TAN = '#5F7387', '#D9A441', '#B7A27A'
COL = {'flat': '#9AA6B2', 'xhatch': TAN, 'V': KW}
STEPS = ['Problem', 'Jaw', 'Why', 'Sewing', 'Limits', 'Next']
slides = []


def S(sid, step, body, cls=''):
    bar = '' if step is None else '<div class="sbar">' + ''.join(f'<span class="{"on" if s == step else ""}">{s}</span>' for s in STEPS) + '</div>'
    slides.append(f'<section id="{sid}"{(" class=" + chr(34) + cls + chr(34)) if cls else ""}>{bar}\n{body}\n</section>')


def load(name):
    p = X / name
    return [json.loads(l) for l in open(p)] if p.exists() else []


def wilson(k, n, z=1.96):
    if n == 0:
        return 0, 0
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0, c - h), min(1, c + h)


def rate(rows, design, held=None):
    rr = [r for r in rows if r['design'] == design and (held is None or r['needle'].startswith('H') == held)]
    k = sum(r['n_ok'] >= 4 for r in rr)
    return k, len(rr)


def svg(w, h, body):
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">{"".join(body)}</svg>'


def T(x, y, s, size=24, col=MUTED, anchor='start', weight=400):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{col}" text-anchor="{anchor}" font-weight="{weight}">{s}</text>'


# ---------- data ----------
F2, F3, F4, F5 = load('sew_fact2.jsonl'), load('sew_fact3.jsonl'), load('sew_fact4.jsonl'), load('sew_fact5.jsonl')
F6, FZ, FH, F1 = load('sew_fact6.jsonl'), load('sew_zero.jsonl'), load('sew_holdfix.jsonl'), load('sew_fact1.jsonl')
MAIN = load('sew_main.jsonl')
FR, FRF = load('sew_frozen.jsonl'), load('sew_frozen_flat.jsonl')
CZ2, CO2 = load('sew_comply_zero2.jsonl'), load('sew_comply2.jsonl')
TOLC = load('tol_capture.jsonl') + load('tol_capture2.jsonl')
ES = load('sew_errsweep.jsonl')
SEQ, WID = load('sew_seq.jsonl'), load('sew_width.jsonl')
SOLV = load('sew_solver2.jsonl')
ALL = F1 + F2 + F3 + F4 + F5 + F6


# ---------- drawings ----------
def jaw_section(s=120):
    """Section through the jaw centre (cut along the finger axis). The curved needle touches jaw A here and
    jaw B at the two jaw edges, which keeps the faces ~0.25 mm apart (measured in simulation)."""
    a, dep, zg, h, r, gap = math.radians(87 / 2), 0.70, 1.06, 3.4, 0.45, 0.25
    b = dep * math.tan(a)
    W, H = 1000, 560
    ox, oy = 480, 470
    X_ = lambda y: ox + y * s
    Y_ = lambda z: oy - z * s
    g = []
    for sg, col, name in ((-1, '#E0B15A', 'jaw A'), (1, '#9FB0C2', 'jaw B')):
        f0 = gap * sg
        pts = [(f0, 0), (f0, zg - b), (f0 + sg * dep, zg), (f0, zg + b), (f0, h), (f0 + sg * 2.2, h), (f0 + sg * 2.2, 0)]
        g.append('<polygon points="' + ' '.join(f'{X_(y):.1f},{Y_(z):.1f}' for y, z in pts) + f'" fill="{col}" stroke="{INK}" stroke-width="2"/>')
        g.append(T(X_(f0 + sg * 1.3), Y_(h - 0.5), name, 26, INK, 'middle', 600))
    yc = -gap - dep + r / math.sin(a)   # wire centre seated in jaw A's groove
    g.append(f'<circle cx="{X_(yc)}" cy="{Y_(zg)}" r="{r * s}" fill="#D8DCE2" stroke="{INK}" stroke-width="2"/>')
    g.append(T(X_(-gap - 1.1), Y_(-0.0) + 36, '87°, 0.70 mm deep', 26, KW, 'middle', 600))
    g.append(f'<line x1="{X_(gap + 2.45)}" y1="{Y_(0)}" x2="{X_(gap + 2.45)}" y2="{Y_(zg)}" stroke="{MUTED}" stroke-width="2"/>')
    g.append(T(X_(gap + 2.6), Y_(zg / 2) + 8, '1.06 mm', 24))
    g.append(T(X_(gap + 1.1), Y_(0) + 36, 'fingertip', 24, MUTED, 'middle'))
    g.append(T(X_(0), Y_(h) - 16, '↑ flat finger face continues: everyday grasps', 22, MUTED, 'middle'))
    g.append(T(X_(gap + 2.6), Y_(zg + 1.2), 'wire Ø0.8–1.0', 22, INK))
    return svg(W, H, g)


def bars(rows, w=1500, h=560, vmax=1.0, unit='%'):
    """rows: [(label, k, n, colour, note)] horizontal bars with Wilson 95% CI whiskers."""
    x0, x1 = 360, w - 160
    bh, gapy = 44, 26
    g = []
    fx = lambda v: x0 + v / vmax * (x1 - x0)
    for t in (0, .25, .5, .75, 1.0):
        g.append(f'<line x1="{fx(t)}" y1="10" x2="{fx(t)}" y2="{h - 40}" stroke="#EEEEEE"/>' + T(fx(t), h - 10, f'{t * 100:.0f}%', 20, MUTED, 'middle'))
    for i, (lab, k, n, col, note) in enumerate(rows):
        y = 20 + i * (bh + gapy)
        p = k / n if n else 0
        lo, hi = wilson(k, n)
        g.append(T(x0 - 16, y + bh / 2 + 8, lab, 24, INK, 'end'))
        g.append(f'<rect x="{x0}" y="{y}" width="{max(fx(p) - x0, 2):.1f}" height="{bh}" rx="4" fill="{col}"/>')
        g.append(f'<line x1="{fx(lo):.1f}" y1="{y + bh / 2}" x2="{fx(hi):.1f}" y2="{y + bh / 2}" stroke="{INK}" stroke-width="2"/>')
        g.append(T(max(fx(p), fx(hi)) + 12, y + bh / 2 + 8, f'{k}/{n} {note}', 22, INK))
    return svg(w, h, g)


def lines(series, xs, ymax, xlab, ylab, w=1400, h=600, yt=None):
    x0, x1, y0, y1 = 120, w - 280, h - 80, 30
    fx = lambda v: x0 + (v - xs[0]) / (xs[-1] - xs[0]) * (x1 - x0)
    fy = lambda v: y0 - v / ymax * (y0 - y1)
    g = [f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}" stroke="{INK}" stroke-width="2"/>',
         T(34, (y0 + y1) / 2, ylab, 24, MUTED, 'middle').replace('<text', f'<text transform="rotate(-90 34 {(y0 + y1) / 2})"'),
         T((x0 + x1) / 2, h - 14, xlab, 24, MUTED, 'middle')]
    for t in (yt or []):
        g.append(f'<line x1="{x0}" y1="{fy(t)}" x2="{x1}" y2="{fy(t)}" stroke="#EEEEEE"/>' + T(x0 - 14, fy(t) + 8, f'{t:g}', 22, MUTED, 'end'))
    for xv in xs:
        g.append(T(fx(xv), y0 + 34, f'{xv:g}', 22, MUTED, 'middle'))
    ends = []
    for lab, pts, col, bold in series:
        d = 'M' + ' L'.join(f'{fx(x):.1f},{fy(y):.1f}' for x, y in pts)
        g.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{5 if bold else 3}"/>')
        g += [f'<circle cx="{fx(x):.1f}" cy="{fy(y):.1f}" r="6" fill="{col}" stroke="white" stroke-width="2"/>' for x, y in pts]
        ends.append([fy(pts[-1][1]), lab, col, bold])
    ends.sort()
    for k in range(1, len(ends)):
        ends[k][0] = max(ends[k][0], ends[k - 1][0] + 32)
    for yy, lab, col, bold in ends:
        g.append(T(x1 + 18, yy + 8, lab, 24, INK, 'start', 600 if bold else 400))
    return svg(w, h, g)


GTAGS = ['blended', '0 B blended', '1 drive', '1 B blended', '2 drive', '2 B blended', '3 drive', '3 B blended']


def grasp_error_fig(srcs):
    """Needle centre offset from plan (mm) after grasp 1..8; median and quartiles over trials still holding."""
    import statistics
    W, H = 1500, 560
    x0, x1, y0, y1 = 140, 1100, 470, 40
    ymax = 3.0
    fx = lambda i: x0 + i / 7 * (x1 - x0)
    fy = lambda v: y0 - min(v, ymax) / ymax * (y0 - y1)
    g = [f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}" stroke="{INK}" stroke-width="2"/>']
    for t in (0, 0.5, 1, 2, 3):
        g.append(f'<line x1="{x0}" y1="{fy(t)}" x2="{x1}" y2="{fy(t)}" stroke="#EEEEEE"/>' + T(x0 - 14, fy(t) + 8, f'{t:g}', 22, MUTED, 'end'))
    for i in range(8):
        g.append(T(fx(i), y0 + 34, str(i + 1), 22, MUTED, 'middle'))
    g.append(T((x0 + x1) / 2, H - 12, 'grasp number (1 = pick, then every handoff)', 24, MUTED, 'middle'))
    g.append(T(40, (y0 + y1) / 2, 'needle offset in hand (mm)', 24, MUTED, 'middle').replace('<text', f'<text transform="rotate(-90 40 {(y0 + y1) / 2})"'))
    for lab, rows, col in srcs:
        med, q1, q3, alive = [], [], [], []
        for tag in GTAGS:
            v = []
            for r in rows:
                d = {x['tag']: x for x in r.get('dbg', [])}
                if tag in d and (d[tag]['holdA'] or d[tag]['holdB']):
                    v.append(d[tag]['e_pos'])
            alive.append(len(v))
            if len(v) >= 3:
                v.sort(); med.append(statistics.median(v)); q1.append(v[len(v) // 4]); q3.append(v[(3 * len(v)) // 4])
            else:
                med.append(None); q1.append(None); q3.append(None)
        idx = [i for i in range(8) if med[i] is not None]
        if not idx:
            continue
        band = 'M' + ' L'.join(f'{fx(i):.1f},{fy(q3[i]):.1f}' for i in idx) + ' L' + ' L'.join(f'{fx(i):.1f},{fy(q1[i]):.1f}' for i in reversed(idx)) + ' Z'
        g.append(f'<path d="{band}" fill="{col}" fill-opacity="0.18"/>')
        g.append('<path d="M' + ' L'.join(f'{fx(i):.1f},{fy(med[i]):.1f}' for i in idx) + f'" fill="none" stroke="{col}" stroke-width="5"/>')
        g += [f'<circle cx="{fx(i):.1f}" cy="{fy(med[i]):.1f}" r="6" fill="{col}" stroke="white" stroke-width="2"/>' for i in idx]
        last = idx[-1]
        g.append(T(fx(last) + 16, fy(med[last]) + 8, f'{lab}: {alive[last]}/{alive[0]} held', 24, INK, 'start', 600))
    return svg(W, H, g)


def capture_strip():
    rows = load('capture.jsonl')
    by = defaultdict(dict)
    for r in rows:
        if r['needle'] != 'R15_d1.0':
            continue
        ok = r.get('tilt', 99) < 1.5 and abs(r.get('dz', 99)) < 0.2
        by[(r['design'], r['axis'])][r['v']] = ok
    W, H = 1500, 420
    g = []
    axes = [('dz', 'offset along finger (mm)', -1.4, 1.4), ('ry', 'tilt in jaw plane (°)', -16, 16)]
    for j, (ax, lab, lo, hi) in enumerate(axes):
        x0, x1 = 300 + j * 620, 300 + j * 620 + 520
        g.append(T((x0 + x1) / 2, 40, lab, 24, INK, 'middle'))
        for i, (dn, name) in enumerate((('flat7.7', 'flat'), ('serr7.7', 'V-groove'))):
            y = 80 + i * 120
            if j == 0:
                g.append(T(280, y + 40, name, 26, INK, 'end'))
            d = by.get((dn, ax), {})
            vs = sorted(d)
            if not vs:
                continue
            cw = (x1 - x0) / len(vs)
            for k, v in enumerate(vs):
                g.append(f'<rect x="{x0 + k * cw + 1:.1f}" y="{y}" width="{cw - 2:.1f}" height="70" rx="3" fill="{KW if d[v] and dn == "serr7.7" else (SLATE if d[v] else "#EEEEEE")}"/>')
        for v in (lo, 0, hi):
            g.append(T(x0 + (v - lo) / (hi - lo) * (x1 - x0), 350, f'{v:g}', 22, MUTED, 'middle'))
    g.append(T(300, 400, 'filled = the closing jaws bring the needle back into the nominal seat (R15, Ø1.0 needle, free in air)', 22))
    return svg(W, H, g)


def force_lines():
    rows = load('force_sweep2.jsonl')
    by = defaultdict(list)
    for r in rows:
        if r['lock'] is not None:
            continue
        v = (r.get('cross') or {}).get('0.5')
        if v is None:
            v = r['load'] if r['status'] in ('cap', 'slip') else 0.0
        by[(r['design'], r['force'])].append(v)
    import statistics
    def p20(v):
        v = sorted(v)
        return v[max(0, int(0.2 * len(v)) - 1)] if v else 0
    F = [4, 8, 16, 24, 40]
    ser = [('flat', [(f, p20(by[('flat7.7', f)])) for f in F], COL['flat'], False),
           ('crosshatch', [(f, p20(by[('xhatch7.7', f)])) for f in F], COL['xhatch'], False),
           ('V-groove', [(f, p20(by[('serr7.7', f)])) for f in F], COL['V'], True)]
    return lines(ser, F, 5.5, 'grip force (N)', 'tip load held, worst 20% (N)', yt=[0, 1, 2, 3, 4, 5]), ser


def everyday_svg():
    rows = load('everyday.jsonl')
    c = {}
    for r in rows:
        c[(r['obj'], r['load'], r['force'], r['design'])] = r['cap']
    objs = ['pin3_x', 'pen8_x', 'pen8_z', 'card', 'coin20', 'cube10', 'ball10']
    names = {'pin3_x': 'pin Ø3', 'pen8_x': 'pen across', 'pen8_z': 'pen along', 'card': 'card', 'coin20': 'coin', 'cube10': 'cube 10', 'ball10': 'ball 10'}
    loads = ['pull', 'slide_x', 'twist_y', 'twist_z']
    W, H = 1500, 560
    g = []
    x0, cw, ch = 260, 280, 58
    for j, ld in enumerate(loads):
        g.append(T(x0 + j * cw + cw / 2, 40, ld.replace('_', ' '), 24, INK, 'middle'))
    for i, o in enumerate(objs):
        y = 70 + i * (ch + 8)
        g.append(T(x0 - 16, y + ch / 2 + 8, names[o], 24, INK, 'end'))
        for j, ld in enumerate(loads):
            f, v = c.get((o, ld, 20.0, 'flat')), c.get((o, ld, 20.0, 'V87'))
            if not f or v is None:
                continue
            ratio = v / f
            col = '#EEF2F5' if ratio >= 0.97 else ('#F3E3C0' if ratio >= 0.9 else '#E9B8BA')
            g.append(f'<rect x="{x0 + j * cw + 4}" y="{y}" width="{cw - 8}" height="{ch}" rx="4" fill="{col}"/>')
            g.append(T(x0 + j * cw + cw / 2, y + ch / 2 + 8, f'{ratio * 100:.0f}%', 24, KW if ratio < 0.9 else INK, 'middle', 600 if ratio < 0.9 else 400))
    g.append(T(x0, H - 20, 'V-groove finger ÷ flat finger, held load at 20 N (4 N: same picture)', 22))
    return svg(W, H, g)


# ---------- slides ----------
k20, n20 = rate(F3, 'V@20')
kfr0 = sum(r['n_ok'] >= 4 for r in FR); nfr0 = len(FR); kff0 = sum(r['n_ok'] >= 4 for r in FRF); nff0 = len(FRF)
kf, nf = rate(F2, 'flat@20')
kx, nx = rate(F2, 'xhatch@20')
S('title', None, f"""<div class="main center"><div style="display:flex;gap:60px;align-items:center">
<video src="assets/V_sew.mp4" muted loop playsinline style="width:1000px;border-radius:8px"></video>
<div style="max-width:700px"><h1>A one-motor gripper that <span class="kw">sews</span></h1>
<p>Same fingers pick up a curved needle, hand it back and forth, and run four stitches.</p>
<p class="big">{kfr0}/{nfr0}</p><p>four-stitch runs on needles it never saw (frozen design, fresh random seeds). Flat jaws on the same seeds: {kff0}/{nff0}.</p>
<p class="small">Simulation (MuJoCo), random grasp errors at every handoff, 6 needles (3 never used for any choice).</p></div></div></div>""")

S('problem', 'Problem', """<h2>What makes sewing <span class="kw">hard</span> for a gripper</h2>
<div class="main"><div class="cols3">
<div><h3>Every handoff is off</h3><p>Each grasp is off by a random 0.25 mm and 3° (σ, per axis) from where the planner thinks.<br>No camera corrects it.</p><p class="kw">8 grasps per 4 stitches</p></div>
<div><h3>The needle is pushed hard</h3><p>Piercing takes 0.5–1.5 N at the tip, about 2 needle radii from the grip.</p><p class="kw">a big twist on a thin wire</p></div>
<div><h3>One gripper, many needles</h3><p>Radius 13–20 mm, wire 0.8–1.0 mm.<br>Three needles are held out.</p><p class="kw">one motor, still grips a pen or a coin</p></div>
</div></div>""")

S('flat', 'Problem', f"""<h2>Flat jaws <span class="kw">drop</span> the needle</h2>
<div class="main center"><div style="display:flex;gap:50px;align-items:center">
<video src="assets/flat_sew.mp4" muted loop playsinline style="width:1060px;border-radius:8px"></video>
<div style="max-width:620px"><p class="big">{kff0}/{nff0}</p><p>four-stitch runs with flat jaws at 20 N (frozen re-test seeds).</p>
<p>Every failed run ends with the needle dropped at a handoff, most after the first stitch. The needle sits wherever it lands, and the one stitch it makes is about 1 mm off.</p>
<p class="small">Same seed and motion plan as the title video (V-groove, 20 N).</p></div></div></div>""")

S('jaw', 'Jaw', f"""<h2>The jaw: one <span class="kw">V-groove</span> at the fingertip</h2>
<div class="main center"><div style="display:flex;gap:60px;align-items:center">{jaw_section()}
<div style="max-width:640px"><p>One groove across each jaw, 87° and 0.70 mm deep, 1.06 mm from the tip. Jaws 7.7 mm wide.</p>
<p>The curved needle touches jaw A at the middle and jaw B at both edges, so the clamp always goes through the wire, never face to face, for every wire 0.8–1.0 mm.</p>
<p>Found by search over groove angle, depth, width and one- or two-sided grooves.</p>
<p class="small">Buildable as a wire-EDM or ground insert: grooves aligned within 0.1 mm, depth ±0.03 mm; a 0.1 mm root radius is fine. Peak contact stress on the needle at 20 N: 2.1 GPa (Hertz), below yield onset of hardened needle wire.</p></div></div></div>""")

S('capture', 'Why', f"""<h2>Each grasp <span class="kw">resets</span> the needle</h2>
<div class="main center">{grasp_error_fig([('V-groove', [r for r in FR if r['seed'] < 230], KW), ('flat', FRF, COL['flat'])])}
<p style="max-width:1400px">Same random grasp errors for both jaws (held-out needles, 20 N, fresh seeds). With flat jaws the needle stays wherever each grasp leaves it and the error builds up until it falls out. The groove pulls it back to the same seat every time. Line: median; band: middle half.</p></div>""")

fl, ser = force_lines()
v4 = ser[2][1][0][1]; f4 = ser[0][1][0][1]
S('hold', 'Why', f"""<h2>The groove <span class="kw">holds</span> the needle 1.4–1.8× harder</h2>
<div class="main center">{fl}
<p style="max-width:1400px">Worst 20% of 60 misplaced grasps, load where the tip has moved 0.5 mm. At 4 N: {v4:.2f} N vs {f4:.2f} N. Crosshatch (the carbide needle-holder texture) is no better than flat here — rigid simulation cannot model teeth biting into steel.</p></div>""")

kz4 = rate(FZ, 'V0'); kz10 = rate(FH, 'V0+F10'); kfz = rate(FZ, 'flat0'); kf20z = rate(FH, 'flat0+F20')
S('twofail', 'Why', f"""<h2>Two ways to fail: <span class="kw">hold</span> and seat</h2>
<div class="main center">{bars([('V-groove 4 N, no grasp error', kz4[0], kz4[1], KW, ''), ('V-groove 10 N, no grasp error', kz10[0], kz10[1], KW, ''),
                                 ('flat 4 N, no grasp error', kfz[0], kfz[1], COL['flat'], ''), ('flat 20 N, no grasp error', kf20z[0], kf20z[1], COL['flat'], 'stitches drift > 1 mm')], h=330)}
<p style="max-width:1400px">Without grasp errors the V-groove fails only where piercing outpulls the 4 N grip; at 10 N it completed 16/16. Raising force costs nothing — the same single motor — up to the needle's contact-stress limit (20 N: peak 2.1 GPa, below yield onset of hardened needle wire). Flat jaws at 20 N hold the needle but stitches still drift.</p></div>""")

rows = []
for lab, src, dn, col in (('flat, 20 N', F2, 'flat@20', COL['flat']),
                          ('V-groove, 10 N', F2, 'V@10', '#C46A6F'), ('V-groove, 20 N', F3, 'V@20', KW),
                          ('V-groove, 30 N', F4, 'V@30', '#7E1B20')):
    k, n = rate(src, dn)
    rows.append((lab, k, n, col, ''))
S('main', 'Sewing', f"""<h2>Development runs: grip force is the first <span class="kw">lever</span></h2>
<div class="main center">{bars(rows, h=480)}
<p style="max-width:1400px">Seeds 0–19 per needle × 6 needles, used to choose the force — so the best row is optimistic (see the frozen re-test next). Whiskers: 95% interval. Random piercing force, hole stiffness, drag and friction per run. Same seeds for every row. Crosshatch is left out: in rigid simulation the needle rocks on the pyramid tips even with no grasp error, so it would not be a fair baseline.</p></div>""")

def frozen_rows():
    rr = []
    for nn, lab in (('H14_d0.8', 'R14, Ø0.8'), ('H16.5_d0.9', 'R16.5, Ø0.9'), ('H20_d1.0', 'R20, Ø1.0')):
        v = [r for r in FR if r['needle'] == nn]
        rr.append((f'V-groove, {lab}', sum(r['n_ok'] >= 4 for r in v), len(v), KW, ''))
    k = sum(r['n_ok'] >= 4 for r in FRF); n = len(FRF)
    rr.append(('flat, same seeds (all three)', k, n, COL['flat'], ''))
    return rr


def mcnemar():
    """Paired exact test V vs flat on shared (needle, seed)."""
    from math import comb
    fl = {(r['needle'], r['seed']): r['n_ok'] >= 4 for r in FRF}
    b = c = 0
    for r in FR:
        key = (r['needle'], r['seed'])
        if key in fl:
            v = r['n_ok'] >= 4
            b += v and not fl[key]
            c += fl[key] and not v
    n = b + c
    p = min(1.0, 2 * sum(comb(n, i) for i in range(0, min(b, c) + 1)) / 2 ** n) if n else 1.0
    return b, c, p


kfr = sum(r['n_ok'] >= 4 for r in FR); nfr = len(FR)
bb, cc, pp = mcnemar()
S('heldout', 'Sewing', f"""<h2>Frozen re-test on needles it never saw: <span class="kw">{kfr}/{nfr}</span></h2>
<div class="main center">{bars(frozen_rows(), h=330)}
<p style="max-width:1400px">Everything frozen (jaw, 20 N, motion plan), fresh random seeds 200–299, 100 runs per held-out needle. Paired with flat on the same seeds: V-groove succeeds where flat fails {bb} times, the reverse {cc} times (exact McNemar p = {pp:.1g}).</p></div>""")


def err_hist():
    import statistics
    out = {}
    for lab, src, dn in (('V-groove 20 N', F3, 'V@20'), ('flat 20 N', F2, 'flat@20')):
        e = [max(s['e_in'], s['e_out']) for r in src if r['design'] == dn for s in r['stitches'] if s.get('e_in') is not None and s.get('e_out') is not None]
        out[lab] = e
    W, H = 1400, 420
    x0, x1 = 260, 1300
    fx = lambda v: x0 + min(v, 3) / 3 * (x1 - x0)
    g = []
    for i, (lab, e) in enumerate(out.items()):
        y = 60 + i * 150
        g.append(T(x0 - 16, y + 30, lab, 24, INK, 'end'))
        col = KW if 'V' in lab else COL['flat']
        for v in e:
            g.append(f'<line x1="{fx(v):.1f}" y1="{y}" x2="{fx(v):.1f}" y2="{y + 60}" stroke="{col}" stroke-opacity="0.35" stroke-width="2"/>')
        if e:
            m = statistics.median(e)
            g.append(f'<line x1="{fx(m):.1f}" y1="{y - 10}" x2="{fx(m):.1f}" y2="{y + 70}" stroke="{INK}" stroke-width="3"/>' + T(fx(m) + 8, y - 14, f'median {m:.2f} mm (n={len(e)})', 22, INK))
    for t in (0, 0.5, 1, 2, 3):
        g.append(T(fx(t), H - 40, f'{t:g}' + (' mm' if t == 3 else ''), 22, MUTED, 'middle'))
    g.append(f'<line x1="{fx(1)}" y1="40" x2="{fx(1)}" y2="{H - 70}" stroke="{MUTED}" stroke-dasharray="6 6"/>' + T(fx(1) + 8, 36, 'success limit', 20))
    return svg(W, H, g)


S('accuracy', 'Sewing', f"""<h2>Median stitch error <span class="kw">0.03 mm</span></h2>
<div class="main center">{err_hist()}
<p style="max-width:1400px">Development seeds, completed stitches only. Each tick is one stitch: distance from the planned entry or exit point (worse of the two). The planner never sees the needle; the groove re-seats it at every grasp. p90 is 0.2–0.4 mm; the needle does not touch the cloth in this model, so real errors will be larger.</p></div>""")

ksf = rate(F5, 'V@20 fp1.5-3', held=True); kb = rate(F5, 'V@20 bias1', held=True)
kvf = rate(SOLV, 'V@10 fine'); kvt = rate(SOLV, 'V@10 torsion'); kff = rate(SOLV, 'flat@20 fine'); kft = rate(SOLV, 'flat@20 torsion')
S('robust', 'Sewing', f"""<h2>Harder cloth, other solvers: the <span class="kw">ranking</span> holds</h2>
<div class="main center">{bars([('V, piercing 1.5–3 N', *ksf, KW, ''), ('flat, piercing 1.5–3 N', *rate(F5, 'flat@20 fp1.5-3'), COL['flat'], ''),
                                 ('V 10 N, finer solver', *kvf, '#C46A6F', ''), ('V 10 N, torsion friction', *kvt, '#C46A6F', ''),
                                 ('flat, both solvers', kff[0] + kft[0], kff[1] + kft[1], COL['flat'], ''),
                                 ('V, biased grasp error', *kb, KW, ''), ('flat, biased grasp error', *rate(F5, 'flat@20 bias1'), COL['flat'], '')], h=560)}
<p style="max-width:1400px">Doubling the piercing force changes nothing for the groove. A persistent bias on top of the random error (≈1.4× larger total error) halves its success: grasp error is what limits it now.</p></div>""")

def comply_rows():
    rr = []
    for dn, lab, col in (('V@20 zero hand0.01', 'V-groove, no grasp error', KW), ('flat@20 zero hand0.01', 'flat, no grasp error', COL['flat']),
                         ('V@20 hand0.01', 'V-groove, with grasp errors', KW), ('flat@20 hand0.01', 'flat, with grasp errors', COL['flat'])):
        k, n = rate(CZ2 + CO2, dn)
        if n:
            rr.append((lab, k, n, col, ''))
    return rr


def errsweep_fig():
    pts = {}
    for dn in ('V', 'flat'):
        row = []
        for k in (0.0, 0.5, 1.5, 2.0):
            v = [r for r in ES if r['design'] == f'{dn}@20 err{k}']
            if v:
                row.append((k, sum(r['n_ok'] >= 4 for r in v) / len(v)))
        if dn == 'V' and FR:
            row.append((1.0, sum(r['n_ok'] >= 4 for r in FR) / len(FR)))
        if dn == 'flat' and FRF:
            row.append((1.0, sum(r['n_ok'] >= 4 for r in FRF) / len(FRF)))
        pts[dn] = sorted(row)
    ser = [('V-groove', [(x, 100 * y) for x, y in pts['V']], KW, True), ('flat', [(x, 100 * y) for x, y in pts['flat']], COL['flat'], False)]
    return lines(ser, [0, 0.5, 1.0, 1.5, 2.0], 100, 'grasp error at each handoff (× 0.25 mm and 3° per axis)', 'four-stitch success (%)', yt=[0, 25, 50, 75, 100])


S('errsweep', 'Sewing', f"""<h2>How much grasp error the jaw <span class="kw">tolerates</span></h2>
<div class="main center">{errsweep_fig()}
<p style="max-width:1400px">Held-out needles, 20 N, fresh seeds (45 runs per point; 300 at 1×). With errors up to about 0.13 mm and 1.5° per handoff the groove sews almost every time (44/45); flat jaws fail as soon as there is any error. Beyond 1× the groove falls off a cliff — a camera that keeps handoffs within ~0.5× would close the gap.</p></div>""")

S('comply', 'Sewing', f"""<h2>Not an artifact of <span class="kw">rigid</span> hands</h2>
<div class="main center">{bars(comply_rows(), h=330)}
<p style="max-width:1400px">Same runs with each hand on a spring (about 20 N/mm at the fingertip, a stiff arm) instead of an almost rigid weld, and a 0.15 s settle before each close. Flat jaws still lose the needle after one or two stitches; the groove still sews. With a 2 N/mm hand the groove never drops the needle, but the hand itself bends under piercing and stitches land 0.6–1.7 mm off.</p></div>""")


def tol_rows():
    import collections
    c = collections.defaultdict(list)
    for r in TOLC:
        if 'tilt' in r:
            c[r['variant']].append(r['tilt'] < 5)
    names = [('nominal', 'as designed'), ('root0.1', 'root radius 0.1 mm'), ('crest0.05', 'crest flat 0.05 mm'), ('angle3', 'angle ±3°'),
             ('depth0.03', 'depth +0.03 mm'), ('depth-0.03', 'depth −0.03 mm'), ('shift0.1', 'grooves misaligned 0.1 mm'),
             ('shift0.2', 'grooves misaligned 0.2 mm'), ('worst', 'worst case of all')]
    return [(lab, sum(c[k]), len(c[k]), KW if k in ('nominal', 'root0.1', 'crest0.05', 'angle3', 'depth0.03') else '#D9A0A3', '') for k, lab in names if c[k]]


S('tolerance', 'Sewing', f"""<h2>Buildable: what the <span class="kw">tolerances</span> must be</h2>
<div class="main center">{bars(tol_rows(), h=650)}
<p style="max-width:1400px">Share of 360 random grasps where the needle is not thrown off the seat (tilt under 5°). Root radius, crest flat and angle errors barely matter. What matters is the two grooves lining up and the groove not being shallow. Spec: misaligned ≤ 0.1 mm (88% vs 93% nominal), depth +0.03 / −0 mm.</p></div>""")

S('everyday', 'Sewing', f"""<h2>Still a normal gripper for <span class="kw">everyday</span> objects</h2>
<div class="main center">{everyday_svg()}
<p style="max-width:1400px">Objects pinched at the fingertip, pulled and twisted until they move 1 mm or 5°. The groove costs nothing except for a 3 mm pin squeezed exactly on it.</p></div>""")

S('dead', 'Limits', """<h2>What did <span class="kw">not</span> work</h2>
<div class="main"><div class="cols3">
<div><h3>Non-backdrivable drive</h3><p>Jaws can no longer be pushed open, but sewing did not improve (10/60 vs 13/60 at 4 N).</p></div>
<div><h3>Encoder check + regrasp</h3><p>A missed seat is visible on the motor encoder, but retrying did not raise success (44/60 vs 48/60 held-out at 20 N).</p></div>
<div><h3>Deep / shallow groove pair</h3><p>Better capture on training needles, but on Ø0.8 wire the jaw faces touch first and the needle sits loose. Rejected.</p></div>
<div><h3>Soft handoff</h3><p>Relaxing the holding hand while the other closes: no gain (45/60 vs 48/60).</p></div>
<div><h3>More force, handoff tricks</h3><p>30 N = 20 N. A gentle-close-then-ramp handoff (5 N then 20 N): 49/60 vs 50/60. A 9.5 or 6 mm jaw: 46 and 43/60. None beat the plain jaw.</p></div>
<div><h3>Fine roll correction</h3><p>The groove's small roll correction disappears with torsional friction in the solver. We do not claim it.</p></div>
</div></div>""")


def swivel_rows():
    rr = []
    for dn in ('V@20 swivel k2', 'V@20 swivel k10'):
        k, n = rate(F6, dn)
        if n:
            rr.append((dn.replace('V@20 ', 'V 20 N + '), k, n, '#7E1B20', ''))
    return rr


sw = swivel_rows()
S('next_fail', 'Limits', f"""<h2>The last 37%: the needle is <span class="kw">twisted</span> at handoff</h2>
<div class="main center">{bars([('V-groove 20 N', k20, n20, KW, '')] + sw, h=120 + 70 * len(sw)) if True else ''}
<p style="max-width:1400px">In the frozen re-test, failures are needle drops at a handoff (60% A→B in the cloth, 40% B→A in the air). Failed A→B handoffs have 2–3× larger tilt about the closing axis (median 3.8° vs 1.5°): the other hand still holds the needle, so the closing groove cannot turn it into line. Tested a swivel insert (pad on a pin along the closing axis, weak spring — passive, same motor): fewer drops, but more stitches miss — no net gain. Closing this gap is the open problem.</p></div>""")

S('limits', 'Limits', """<h2>What this does <span class="kw">not</span> show yet</h2>
<div class="main"><div class="cols3">
<div><h3>Only simulation</h3><p>No physical jaw has been built or tested.</p></div>
<div><h3>Cloth is a force model</h3><p>Piercing, hole springs and drag are prescribed; the needle does not collide with cloth.</p></div>
<div><h3>No vision</h3><p>Open-loop on purpose, to test the jaw alone. Real systems would add needle tracking.</p></div>
</div></div>""")

S('next', 'Next', """<h2>Next: <span class="kw">build</span> it</h2>
<div class="main"><div style="font-size:32px;line-height:1.8">
<p>1. Make the insert (87°, 0.70 mm, root radius ≤0.05 mm) for the existing single-motor gripper</p>
<p>2. Bench test: capture range and tip load vs grip force, real needles R13–20 — within ±25% of simulation?</p>
<p>3. Measure piercing force on real fabric and refit the cloth model</p>
<p>4. The last 37%: handoff twist (swivel insert did not help) — handoff force sequencing and jaw width are being tested</p></div></div>""")

CSS = open(HERE / 'ref_css.txt').read() + """
.sbar{position:absolute;top:26px;right:112px;display:flex;gap:22px;font-size:20px;color:#BDBDBD}
.sbar span.on{color:#A3242A;font-weight:600}
section h2{margin-top:8px}
.big{font-size:64px;font-weight:600;color:#A3242A;margin:10px 0}
.cols3{display:grid;grid-template-columns:repeat(3,1fr);gap:50px 60px;max-width:1600px}
.cols3 h3{font-size:30px;margin-bottom:8px}
.cols3 p{font-size:24px}"""
html = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>A one-motor gripper that sews</title>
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
</body></html>'''
OUT.write_text(html)
print('wrote', OUT, len(slides), 'slides')
