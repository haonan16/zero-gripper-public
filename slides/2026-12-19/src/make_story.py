"""Dec 19 deck: the whole story in order (problem, design space, test, methods, search process, results).
python3 make_story.py ../index.html   — reads the run folders directly."""
import json, math, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / 'index.html'
Z = Path('/mnt/nvme1/haonan/zero_gripper_runs')
C3, V3, V2, C4 = Z / 'codesign3_20261217', Z / 'validate3_20261218', Z / 'validate2_20261212', Z / 'codesign4_20261219'
V4 = Z / 'validate4_20261220'
INK, MUTED, FAINT, KW = '#1A1A1A', '#6B6B6B', '#C9C9C9', '#A3242A'
SLATE, GOLD, RIDGE = '#5F7387', '#D9A441', '#4A5560'
L, N, P = 83.2, 16, 4.13
D = [.2, .3, .42, .55, .65, .75, .85, .92]; T = [[-30, 0], [-20, 0], [-10, 0], [10, 0], [20, 0], [30, 0]]
HANDLES = [('nominal', 12, 25, 'stadium'), ('thin', 8, 20, 'stadium'), ('thick', 16, 30, 'stadium'), ('round', 18, 18, 'stadium'),
           ('tall', 10, 32, 'stadium'), ('oval', 20, 28, 'ellipse'), ('boxy', 14, 22, 'rect')]   # first four: the search score
METHODS = [('random', 'random', FAINT), ('turbo', 'TuRBO', '#9AA6B2'), ('t2a', 'Transform2Act', '#B7A27A'), ('bodygen', 'BodyGen', '#7A8B6F'),
           ('cuco', 'CuCo', SLATE), ('llm', 'Language model', KW)]
STEPS = ['Problem', 'Design', 'Test', 'Search', 'Results', 'Next']


def hist(m, root=C3):
    return [json.loads(l) for l in open(root / m / 'history.jsonl')]


def full(name, kind, root=V3):
    f = root / name / 'results.json'
    if not f.exists(): return None
    R = json.load(open(f)); out = []
    for v in (D if kind == 'depth' else T):
        x = [r['score'] for r in R if r['set'] == kind and r['value'] == v]
        if x: out.append(sum(x) / len(x))
    return sum(out) / len(out)


slides = []
def S(sid, step, body, cls=''):
    bar = '' if step is None else '<div class="sbar">' + ''.join(f'<span class="{"on" if s == step else ""}">{s}</span>' for s in STEPS) + '</div>'
    slides.append(f'<section id="{sid}"{(" class=" + chr(34) + cls + chr(34)) if cls else ""}>{bar}\n{body}\n</section>')


# ---------- drawings ----------
def section_path(cx, cy, t, h, sec, s):
    """cross-section of a handle, t across the jaws (x), h tall (y), scale s px/mm"""
    w, hh = t * s / 2, h * s / 2
    if sec == 'ellipse': return f'<ellipse cx="{cx}" cy="{cy}" rx="{w}" ry="{hh}"'
    if sec == 'rect': return f'<rect x="{cx - w}" y="{cy - hh}" width="{2 * w}" height="{2 * hh}" rx="{1.5 * s}"'
    r = w; st = max(hh - r, 0)
    return (f'<path d="M{cx - r},{cy - st} A{r},{r} 0 0 1 {cx + r},{cy - st} L{cx + r},{cy + st} A{r},{r} 0 0 1 {cx - r},{cy + st} Z"')


def row_svg(design, s=10, w=None, label=None, handle=None, hi=False, pad=20):
    """one jaw seen from the side, root left, tip right; fins drawn to scale (mm * s). handle = (depth_frac, h_mm) drawn as a ghost."""
    W = w or int(L * s + 2 * pad); H = int(12 * s + 6 * s + 2 * pad)
    base = H - pad - 4 * s; x0 = pad; g = []
    g.append(f'<rect x="{x0}" y="{base}" width="{L * s}" height="{4 * s}" rx="{.8 * s}" fill="#E4E7EB" stroke="{RIDGE}" stroke-width="1.5"/>')
    off = (L - (N - 1) * P) / 2; fw = 2.2
    for i, (t, h) in enumerate(design):
        if not t: continue
        cx = x0 + (off + i * P) * s; y = base - h * s
        if t == 1: g.append(f'<rect x="{cx - fw * s / 2}" y="{y}" width="{fw * s}" height="{h * s}" fill="{RIDGE}"/>')
        elif t == 2: g.append(f'<rect x="{cx - fw * s / 2}" y="{y}" width="{fw * s}" height="{h * s}" rx="{fw * s * .45}" fill="{GOLD}" stroke="#A97C22" stroke-width="1"/>')
        else: g.append(f'<rect x="{cx - fw * s / 2 + 1}" y="{y}" width="{fw * s - 2}" height="{h * s}" rx="{fw * s * .45}" fill="#FFF7E3" stroke="{GOLD}" stroke-width="2" stroke-dasharray="4 3"/>')
    if handle:
        d, hh = handle; cx = x0 + d * L * s
        g.append(f'<rect x="{cx - hh * s / 2}" y="{base - 14 * s}" width="{hh * s}" height="{14 * s}" rx="{4 * s}" fill="{KW}" opacity=".18" stroke="{KW}" stroke-width="2"/>')
    if label: g.append(f'<text x="{W - pad}" y="{pad + 8}" font-size="26" text-anchor="end" fill="{KW if hi else INK}" font-weight="{600 if hi else 400}">{label}</text>')
    return f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">{"".join(g)}</svg>'


def curves(series, xmax, ymin, ymax, ylab, xlab='designs scored', w=1500, h=620, yt=None, xt=None):
    """series: [(label, [(x, y)], colour, bold)] — step lines of best-so-far"""
    x0, x1, y0, y1 = 120, w - 260, h - 90, 30
    fx = lambda v: x0 + v / xmax * (x1 - x0); fy = lambda v: y0 - (v - ymin) / (ymax - ymin) * (y0 - y1)
    g = [f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}" stroke="{INK}" stroke-width="2"/>',
         f'<text x="34" y="{(y0 + y1) / 2}" font-size="24" fill="{MUTED}" transform="rotate(-90 34 {(y0 + y1) / 2})" text-anchor="middle">{ylab}</text>',
         f'<text x="{(x0 + x1) / 2}" y="{h - 14}" font-size="24" fill="{MUTED}" text-anchor="middle">{xlab}</text>']
    for t in (yt or []):
        g.append(f'<line x1="{x0}" y1="{fy(t)}" x2="{x1}" y2="{fy(t)}" stroke="#EAEAEA"/><text x="{x0 - 14}" y="{fy(t) + 8}" font-size="22" fill="{MUTED}" text-anchor="end">{t:g}</text>')
    for t in (xt or []):
        g.append(f'<text x="{fx(t)}" y="{y0 + 34}" font-size="22" fill="{MUTED}" text-anchor="middle">{t}</text>')
    ends = []
    for lab, pts, col, b in series:
        d = 'M' + ' L'.join(f'{fx(x):.1f},{fy(y):.1f}' for x, y in pts)
        g.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{5 if b else 3}"/>')
        ends.append([fy(pts[-1][1]), lab, col, b, pts[-1][1]])
    ends.sort()
    for k in range(1, len(ends)): ends[k][0] = max(ends[k][0], ends[k - 1][0] + 30)
    for yy, lab, col, b, v in ends:
        g.append(f'<text x="{x1 + 14}" y="{yy + 8}" font-size="24" fill="{col if col != FAINT else "#9A9A9A"}" font-weight="{600 if b else 400}">{lab} {v:.2f}</text>')
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">{"".join(g)}</svg>'


def dots(scores, col, w=560, h=380, ymax=1.2, title='', best=None):
    x0, x1, y0, y1 = 70, w - 20, h - 50, 20; n = len(scores)
    fx = lambda i: x0 + i / 400 * (x1 - x0); fy = lambda v: y0 - max(v, 0) / ymax * (y0 - y1)
    g = [f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}" stroke="{INK}" stroke-width="2"/>']
    for t in (0, .5, 1):
        g.append(f'<text x="{x0 - 10}" y="{fy(t) + 7}" font-size="20" fill="{MUTED}" text-anchor="end">{t:g}</text>')
    g += [f'<circle cx="{fx(i):.1f}" cy="{fy(v):.1f}" r="3.2" fill="{col}" opacity=".55"/>' for i, v in enumerate(scores)]
    bs, b = [], -1
    for i, v in enumerate(scores): b = max(b, v); bs.append(f'{fx(i):.1f},{fy(b):.1f}')
    g.append(f'<polyline points="{" ".join(bs)}" fill="none" stroke="{INK}" stroke-width="2.5"/>')
    g += [f'<text x="{fx(t)}" y="{y0 + 30}" font-size="20" fill="{MUTED}" text-anchor="middle">{t}</text>' for t in (0, 200, 400)]
    g.append(f'<text x="{x0 + 6}" y="{y1 + 10}" font-size="26" font-weight="600" fill="{col if col != FAINT else INK}">{title}</text>')
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">{"".join(g)}</svg>'


def hbars(rows, vmax, w=820, h=None, unit='N·m'):
    """rows: [(label, value, colour)]"""
    rh = 52; h = h or rh * len(rows) + 50; x0 = 250; x1 = w - 90; g = []
    for k, (lab, v, col) in enumerate(rows):
        y = 10 + k * rh; bw = (v or 0) / vmax * (x1 - x0)
        g.append(f'<text x="{x0 - 14}" y="{y + 31}" font-size="24" text-anchor="end" fill="{KW if col == KW else INK}" font-weight="{600 if col == KW else 400}">{lab}</text>')
        g.append(f'<rect x="{x0}" y="{y + 8}" width="{bw:.1f}" height="{rh - 18}" fill="{col}" rx="3"/>')
        g.append(f'<text x="{x0 + bw + 10}" y="{y + 31}" font-size="24" fill="{MUTED}">{v:.2f}</text>')
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">{"".join(g)}</svg>'


# ---------- data ----------
H3 = {m: hist(m) for m, _, _ in METHODS}
def best_curve(h, step=8):
    b, out = -1, []
    for i, r in enumerate(h):
        b = max(b, r['score'])
        if (i + 1) % step == 0 or i == len(h) - 1: out.append((i + 1, b))
    return out
def best_at(h, n):
    b = max(h[:n], key=lambda r: r['score']); return b['design'], b['score']

# ---------- 1 cover ----------
S('cover', None, f"""<div class="main" style="gap:40px">
<h1 style="max-width:1600px">Searching for a gripper finger that holds a knife <span class="kw">wherever</span> it is grasped</h1>
<video src="assets/comb_poses.mp4" muted loop playsinline preload="auto" style="width:1500px;display:block;border:1px solid #E6E6E6"></video>
<p class="small">Progress, Dec 19 2026. Simulation only. The detailed log is in the Dec 10 deck.</p></div>""")

# ---------- 2 problem ----------
def face_view(grasps, s, fx0, cy, hh=25, hl=100):
    """finger seen face-on (root left), handles crossing it as bars, tilted in the plane of the face"""
    g = [f'<rect x="{fx0}" y="{cy - 10 * s}" width="{L * s}" height="{20 * s}" rx="6" fill="#E4E7EB" stroke="{RIDGE}" stroke-width="2"/>']
    for d, tilt in grasps:
        cx = fx0 + d * L * s; col = KW if tilt else INK
        g.append(f'<g transform="rotate({tilt} {cx} {cy})"><rect x="{cx - hh * s / 2}" y="{cy - hl * s / 2}" width="{hh * s}" height="{hl * s}" rx="{hh * s / 2.5}" fill="{col}" fill-opacity=".35" stroke="{col}" stroke-width="2"/></g>')
    return g

def panels(grasps, s, x0, cy, gap, labels=None):
    g = []
    for k, (d, t) in enumerate(grasps):
        fx = x0 + k * (L * s + gap)
        g += face_view([(d, t)], s, fx, cy, hl=70)
        if labels: g.append(f'<text x="{fx + L * s / 2}" y="{cy + 70 * s / 2 + 34}" font-size="24" fill="{KW if t else MUTED}" text-anchor="middle">{labels[k]}</text>')
    return g

def problem_svg():
    s = 2.3; W, Hh = 1600, 520; g = []
    g += panels([(.30, 0), (.65, 0), (.85, 0), (.42, 20)], s, 40, 250, 40, ['near root', 'middle', 'near tip', 'tilted 20°'])
    g.append(f'<text x="{40 + 2 * (L * s + 40) - 20}" y="40" font-size="28" fill="{INK}" text-anchor="middle">where the handle lands (finger seen face-on, root on the left)</text>')
    # handle family
    hx = 1040; g.append(f'<text x="{hx + 240}" y="40" font-size="28" fill="{INK}" text-anchor="middle">which handle it is (cross-sections)</text>')
    for k, (nm, t, h, sec) in enumerate(HANDLES):
        cx = hx + 40 + (k % 4) * 138; cy = 150 + (k // 4) * 230
        g.append(section_path(cx, cy, t, h, sec, 5) + f' fill="{INK}" opacity=".85"/>')
        g.append(f'<text x="{cx}" y="{cy + 105}" font-size="22" fill="{MUTED}" text-anchor="middle">{nm} {t}×{h}</text>')
    return f'<svg width="{W}" height="{Hh}" viewBox="0 0 {W} {Hh}">{"".join(g)}</svg>'

S('problem', 'Problem', f"""<h2>The robot does not get to choose <span class="kw">where</span> it holds the knife</h2>
<div class="main center">{problem_svg()}
<p class="body" style="max-width:1500px;text-align:center;margin-top:20px">The handle can land anywhere from root to tip, tilted, and every knife has a different handle. We want one passive finger that holds all of them, with no sensing or control.</p></div>""")

# ---------- 3 what hold means ----------
def torque_svg():
    W, Hh = 1500, 470; g = []; s = 9
    # end view: two jaws, handle between, roll arrow
    cx, cy = 330, 240
    g.append(f'<rect x="{cx - 6 * s - 60}" y="{cy - 170}" width="60" height="340" fill="#E4E7EB" stroke="{RIDGE}" stroke-width="2"/>')
    g.append(f'<rect x="{cx + 6 * s}" y="{cy - 170}" width="60" height="340" fill="#E4E7EB" stroke="{RIDGE}" stroke-width="2"/>')
    g.append(section_path(cx, cy, 12, 25, 'stadium', s) + f' fill="{KW}" opacity=".85"/>')
    g.append(f'<path d="M{cx + 150},{cy - 60} A160,160 0 0 1 {cx + 150},{cy + 60}" fill="none" stroke="{INK}" stroke-width="5" marker-end="url(#ah)"/>')
    g.append(f'<text x="{cx}" y="{Hh - 30}" font-size="28" text-anchor="middle">roll: twist about the handle</text>')
    g.append(f'<text x="{cx - 6 * s - 30}" y="{cy - 185}" font-size="22" fill="{MUTED}" text-anchor="middle">jaw</text><text x="{cx + 6 * s + 30}" y="{cy - 185}" font-size="22" fill="{MUTED}" text-anchor="middle">jaw</text>')
    # side view: finger with handle and blade, cutting moment
    fx0, fy = 760, 300
    g.append(f'<rect x="{fx0}" y="{fy}" width="{L * s * .85}" height="40" fill="#E4E7EB" stroke="{RIDGE}" stroke-width="2"/>')
    hx = fx0 + .5 * L * s * .85
    g.append(f'<rect x="{hx - 60}" y="{fy - 110}" width="120" height="110" rx="40" fill="{KW}" opacity=".85"/>')
    g.append(f'<line x1="{hx}" y1="{fy - 110}" x2="{hx}" y2="{fy - 260}" stroke="{MUTED}" stroke-width="10"/><text x="{hx + 20}" y="{fy - 230}" font-size="22" fill="{MUTED}">blade</text>')
    g.append(f'<path d="M{hx - 150},{fy - 210} A170,170 0 0 1 {hx + 150},{fy - 210}" fill="none" stroke="{INK}" stroke-width="5" marker-end="url(#ah)"/>')
    g.append(f'<text x="{hx}" y="{Hh - 30}" font-size="28" text-anchor="middle">cut: levers the handle along the finger</text>')
    return (f'<svg width="{W}" height="{Hh}" viewBox="0 0 {W} {Hh}"><defs><marker id="ah" markerWidth="10" markerHeight="10" refX="6" refY="5" orient="auto">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker></defs>{"".join(g)}</svg>')

S('hold', 'Problem', f"""<h2>“Holds” means it resists <span class="kw">twisting</span></h2>
<div class="main center">{torque_svg()}
<p class="body" style="max-width:1500px;text-align:center;margin-top:20px">Jaws close with 40 N, then a torque ramps up until the handle turns 10° or slips 2 mm. A grasp scores the smaller of the two torques, in N·m. Higher is better.</p></div>""")

# ---------- 4 design space ----------
legend = []
for t, nm, note in [(1, 'rigid ridge', 'fixed'), (2, 'locked fin', 'spring, locks once closed'), (3, 'free fin', 'spring only'), (0, 'empty', 'bare face')]:
    legend.append(f'<div style="text-align:center;width:300px">'
                  f'<svg width="80" height="150" viewBox="0 0 80 150">'
                  + ('' if t == 0 else
                     f'<rect x="26" y="{130 - 108}" width="28" height="108" rx="{0 if t == 1 else 12}" fill="{ {1: RIDGE, 2: GOLD, 3: "#FFF7E3"}[t]}" stroke="{ {1: RIDGE, 2: "#A97C22", 3: GOLD}[t]}" stroke-width="2" {"stroke-dasharray=\"5 4\"" if t == 3 else ""}/>')
                  + f'<rect x="0" y="130" width="80" height="20" fill="#E4E7EB" stroke="{RIDGE}"/></svg>'
                  f'<p style="font-size:28px;font-weight:600">{nm}</p><p class="small">{note}</p></div>')
EX = [(2, 6), (2, 6), (2, 11), (2, 11), (1, 5), (0, 0), (3, 9), (3, 9), (2, 8), (0, 0), (1, 7), (2, 12), (2, 12), (3, 6), (0, 0), (2, 4)]
S('space', 'Design', f"""<h2>The finger face is a row of <span class="kw">16 slots</span></h2>
<div class="main center" style="gap:30px">
<div style="display:flex;gap:40px;justify-content:center">{''.join(legend)}</div>
<div>{row_svg(EX, s=17)}</div>
<p class="body" style="max-width:1500px;text-align:center">Each slot holds one of four parts, 3–12 mm tall. One design = 16 (part, height) pairs, about 10<sup>24</sup> designs. Both jaws carry the same row. Above: one example, root on the left.</p></div>""")

# ---------- 5 fins at work ----------
S('fins', 'Design', f"""<h2>Fins under the handle sink; fins beside it stand as <span class="kw">walls</span></h2>
<div class="main center"><video src="assets/comb_poses.mp4" muted loop playsinline preload="auto" style="width:1700px;display:block;border:1px solid #E6E6E6"></video>
<p class="body" style="max-width:1500px;text-align:center;margin-top:24px">One row of locked fins (yellow), the handle (red) held at four places. The row shapes itself into a seat wherever the handle lands. A locked fin lets go above 20 N, like a real latch.</p></div>""")

# ---------- 6 test ----------
def test_svg(n_handles, grasps, title, s, per_row, gap=16):
    W = 860; rows = math.ceil(len(grasps) / per_row); ph = 70 * s + 30; Hh = 70 + rows * ph + 90
    g = [f'<text x="{W / 2}" y="34" font-size="30" font-weight="600" text-anchor="middle">{title}</text>']
    pw = L * s + gap; x0 = (W - per_row * pw + gap) / 2
    for r in range(rows):
        g += panels(grasps[r * per_row:(r + 1) * per_row], s, x0, 60 + r * ph + ph / 2, gap)
    for k, (nm, t, h, sec) in enumerate(HANDLES[:n_handles]):
        g.append(section_path(W / 2 + (k - (n_handles - 1) / 2) * 70, Hh - 45, t, h, sec, 1.4) + f' fill="{INK}"/>')
    return f'<svg width="{W}" height="{Hh}" viewBox="0 0 {W} {Hh}">{"".join(g)}</svg>'

GR4 = [(.30, 0), (.65, 0), (.85, 0), (.42, 20)]
GRF = [(d, 0) for d in D] + [(.42, t) for t in (-30, -20, -10, 10, 20, 30, 20, 20)]
S('test', 'Test', f"""<h2>Two tests: a quick <span class="kw">search score</span> and a full test</h2>
<div class="main"><div class="split" style="justify-content:center;gap:80px">
<div style="text-align:center">{test_svg(4, GR4, 'search score: 4 grasps × 4 handles', 1.8, 4, 30)}<p class="small">4 handles × 4 grasps, about a minute per design.<br>This is what every search method optimises.</p></div>
<div style="text-align:center">{test_svg(7, GRF, 'full test: 16 grasps × 7 handles', 1.05, 8)}<p class="small">8 places along the finger, 6 tilts, 2 tilted and 10 mm off-centre.<br>Run only on each method's winner.</p></div></div></div>""")

# ---------- 7 methods ----------
MROWS = [('Random', 'draws designs uniformly at random', 'reference'),
         ('TuRBO', 'Bayesian optimisation inside a trust region', 'snake co-design paper'),
         ('Transform2Act', 'an RL policy edits the row slot by slot, then sets heights', 'Transform2Act'),
         ('BodyGen', 'same, with a transformer policy', 'BodyGen'),
         ('CuCo', 'a cellular-automaton policy grows the row: 3 cells, then 6, then 12', 'CuCo'),
         ('Language model', 'reads every scored design, writes 24 new ones', 'L2R / LLM as operator')]
loop = (f'<div class="flow" style="margin-bottom:40px"><div class="box" style="background:#F2F2F2">method proposes 24 designs</div><div class="arrow">→</div>'
        f'<div class="box" style="background:#F2F2F2">simulator scores each one</div><div class="arrow">→</div><div class="box" style="background:#F2F2F2">scores go back to the method</div>'
        f'<div class="arrow">↺</div></div>')
tab = '<table class="res" style="font-size:28px;width:1500px;margin:0 auto"><tr><th>method</th><th style="text-align:left">how it proposes</th><th>from</th></tr>' + ''.join(
    f'<tr{" class=ours" if n == "Language model" else ""}><td>{n}</td><td style="text-align:left">{d}</td><td>{p}</td></tr>' for n, d, p in MROWS) + '</table>'
S('methods', 'Search', f"""<h2>Six search methods, one loop, the same <span class="kw">400</span> designs each</h2>
<div class="main">{loop}{tab}</div>""")

# ---------- 8 what the LLM sees ----------
pr = (C3 / 'llm' / 'gen_5.prompt.txt').read_text().splitlines()
i0 = next(i for i, l in enumerate(pr) if l.startswith('Evaluated solutions'))
esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;')
snip = [pr[0][:118] + ' …', '', '… the finger, the 4 parts, the test (the same words as these slides) …', '', pr[i0]] + [l[:104] + ' …' for l in pr[i0 + 1:i0 + 3]] + ['   … 115 more, worst to best …'] + \
       [l for l in pr[i0 + 1:] if l.startswith('[')][-2:] + [''] + [l for l in pr if l.startswith('Now please')]
S('llm', 'Search', f"""<h2>What the language model reads each <span class="kw">generation</span></h2>
<div class="main center"><pre style="font:22px/1.5 Menlo,Consolas,monospace;background:#F7F7F7;border:1px solid #E6E6E6;border-radius:10px;padding:28px 34px;width:1600px;white-space:pre-wrap;margin:0">{esc(chr(10).join(snip))}</pre>
<p class="small" style="margin-top:18px">A fresh model each generation. It sees only this text: no code, no simulator. The target is set a little above the best so far.</p></div>""")

# ---------- 9 search curves ----------
ser = [(lab, best_curve(H3[m]), col, m == 'llm') for m, lab, col in METHODS]
S('curves', 'Search', f"""<h2>On the search score, the language model climbs <span class="kw">fastest</span></h2>
<div class="main center">{curves(ser, 400, .5, 1.2, 'best search score so far (N·m)', yt=[.6, .8, 1.0, 1.2], xt=[0, 100, 200, 300, 400])}
<p class="small">Each line: the best design found so far. All methods start from random designs and get 400 simulations.</p></div>""")

# ---------- 10 every design ----------
S('dots', 'Search', f"""<h2>Every design tried: the language model stays near its <span class="kw">best</span></h2>
<div class="main"><div style="display:flex;gap:30px;justify-content:center">
{dots([r['score'] for r in H3['random']], '#9A9A9A', title='random')}{dots([r['score'] for r in H3['cuco']], SLATE, title='CuCo')}{dots([r['score'] for r in H3['llm']], KW, title='language model')}</div>
<p class="small" style="text-align:center;margin-top:20px">Each dot is one design (x: order tried, y: search score, N·m); the black line is the best so far. CuCo's policy learns to keep its rows good; the language model copies and edits its best rows.</p></div>""")

# ---------- 11 snapshots ----------
CK = [24, 100, 200, 400]
cells = ''
for m, lab, col in [('random', 'random', FAINT), ('cuco', 'CuCo', SLATE), ('llm', 'language model', KW)]:
    cells += f'<div style="text-align:center"><p style="font-size:30px;font-weight:600;color:{KW if m == "llm" else INK}">{lab}</p>'
    for n in CK:
        dsg, sc = best_at(H3[m], min(n, len(H3[m]))); sc_col = KW if (m == 'llm' and n == 400) else INK
        cells += f'<div style="display:flex;align-items:center;gap:8px"><span class="small" style="width:70px;text-align:right">{n}</span>{row_svg(dsg, s=5.0, pad=6)}<span style="font-size:24px;width:60px;color:{sc_col}">{sc:.2f}</span></div>'
    cells += '</div>'
S('snap', 'Search', f"""<h2>How the best row <span class="kw">changes</span> as each search goes on</h2>
<div class="main"><div style="display:flex;gap:28px;justify-content:center">{cells}</div>
<p class="small" style="text-align:center;margin-top:18px">Best design after 24, 100, 200, 400 designs, and its search score (N·m). The language model starts from random's first 24. Gold: locked fin, dashed: free fin, dark: rigid ridge. Root on the left.</p></div>""")

# ---------- 12 full test ----------
FT = [(lab, full('m_' + m, 'depth'), full('m_' + m, 'tilt'), col) for m, lab, col in METHODS]
FT = [r for r in FT if r[1] is not None]
FT_s = sorted(FT, key=lambda r: -r[1])
S('full', 'Results', f"""<h2>On the full test the methods are <span class="kw">close</span></h2>
<div class="main"><div class="split" style="justify-content:center;gap:40px">
<div style="text-align:center"><p class="small">handle held straight (8 places)</p>{hbars([(l, a, KW if c == KW else SLATE) for l, a, b, c in FT_s], 1.0)}</div>
<div style="text-align:center"><p class="small">handle tilted (6 tilts)</p>{hbars([(l, b, KW if c == KW else SLATE) for l, a, b, c in FT_s], 1.0)}</div></div>
<p class="small" style="text-align:center;margin-top:20px">Each method's best design, 7 handles, mean torque held (N·m), 20 N lock. A row of uniform 9 mm locked fins gives {full('m_llm_zeroshot', 'depth'):.2f} / {full('m_llm_zeroshot', 'tilt'):.2f}.</p></div>""")

# ---------- 13 fast vs full ----------
FAST = {m: max(r['score'] for r in H3[m]) for m, _, _ in METHODS}
def scatter(pts, w=1300, h=620):
    x0, x1, y0, y1 = 140, w - 260, h - 100, 40
    lo, hi = .85, 1.15; vlo, vhi = .65, .9
    fx = lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0); fy = lambda v: y0 - (v - vlo) / (vhi - vlo) * (y0 - y1)
    g = [f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}" stroke="{INK}" stroke-width="2"/><line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="{INK}" stroke-width="2"/>',
         f'<text x="{(x0 + x1) / 2}" y="{h - 24}" font-size="24" fill="{MUTED}" text-anchor="middle">search score of the best design (16 grasps, N·m)</text>',
         f'<text x="40" y="{(y0 + y1) / 2}" font-size="24" fill="{MUTED}" transform="rotate(-90 40 {(y0 + y1) / 2})" text-anchor="middle">full test (112 grasps, N·m)</text>']
    for t in (.9, 1.0, 1.1): g.append(f'<text x="{fx(t)}" y="{y0 + 32}" font-size="22" fill="{MUTED}" text-anchor="middle">{t:.1f}</text>')
    for t in (.7, .8, .9): g.append(f'<text x="{x0 - 12}" y="{fy(t) + 8}" font-size="22" fill="{MUTED}" text-anchor="end">{t:.1f}</text>')
    for lab, a, b, col in pts:
        g.append(f'<circle cx="{fx(a):.1f}" cy="{fy(b):.1f}" r="12" fill="{col}"/><text x="{fx(a) + 20:.1f}" y="{fy(b) + 8:.1f}" font-size="24" fill="{col if col != FAINT else MUTED}">{lab}</text>')
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">{"".join(g)}</svg>'
PTS = [(lab, FAST[m], (full('m_' + m, 'depth') + full('m_' + m, 'tilt')) / 2, KW if m == 'llm' else SLATE) for m, lab, col in METHODS if full('m_' + m, 'depth')]
S('overfit', 'Results', f"""<h2>A higher search score does not mean a better <span class="kw">grip</span></h2>
<div class="main"><div class="split" style="gap:40px">{scatter(PTS)}
<div class="tldr">16 grasps are too few: the searches tune the row to <b>those 16</b>. The best searcher on the score is not the best on the full test.</div></div></div>""")

# ---------- 14 lock ----------
LK = [('CuCo row', [full('m_cuco', k) for k in ('depth', 'tilt')], [full('cuco_lock50', k) for k in ('depth', 'tilt')], [full('cuco_locknone', k) for k in ('depth', 'tilt')], SLATE),
      ('9 mm row', [full('m_llm_zeroshot', k) for k in ('depth', 'tilt')], [full('llm_zeroshot_lock50', k) for k in ('depth', 'tilt')], [full('llm_zeroshot_locknone', k) for k in ('depth', 'tilt')], KW)]
def lockbars():
    rows = []
    for lab, a, b, c, col in LK:
        for nm, v in (('20 N', a), ('50 N', b), ('never lets go', c)):
            rows.append((f'{lab}, {nm}' if nm == '20 N' else nm, (v[0] + v[1]) / 2, col))
    return hbars(rows, 1.2, w=1100)
S('lock', 'Results', f"""<h2>How strong the lock is matters as much as the <span class="kw">row</span></h2>
<div class="main"><div class="split" style="gap:40px;justify-content:center"><div>{lockbars()}</div>
<div class="tldr">The same row holds <b>20–30% more</b> when the lock never lets go. What to build next is the lock.</div></div>
<p class="small" style="text-align:center;margin-top:20px">Full test, mean of straight and tilted, N·m. The lock force is the push at which a locked fin gives way.</p></div>""")

# ---------- 15 rounds ----------
RD = [('Round 1', '12 slots, mixed parts', 'the part types matter more than the method'),
      ('Round 2', '16 slots, perfect lock', 'methods tie on the full test'),
      ('Round 3', 'lock lets go at 20 N', 'searches overfit their 16 grasps'),
      ('Round 4', 'score on all 7 handles', 'full test unchanged: the score is not the limit')]
S('rounds', 'Next', f"""<h2>Four rounds, each fixing what the last one <span class="kw">showed</span></h2>
<div class="main"><div class="steps">{''.join(f'<div class="step {"on" if k == 3 else "done"}"><h3>{a}</h3><p>{b}</p><p style="color:{KW if k == 3 else MUTED}">→ {c}</p></div>' for k, (a, b, c) in enumerate(RD))}</div></div>""")

# ---------- 16 round four ----------
if (C4 / 'llm' / 'history.jsonl').exists():
    def logc(m):
        out = []
        for ln in open(C4 / f'{m}.log'):
            t = ln.split()
            if len(t) > 2 and t[0] == m: out.append((int(t[1]), float(t[-1])))
        return out
    h4 = hist('llm', C4); s4 = [('random', logc('random'), FAINT, 0), ('CuCo', logc('cuco'), SLATE, 0), ('Language model', best_curve(h4, 24), KW, 1)]
    xm = max(p[-1][0] for _, p, _, _ in s4)
    R34 = []
    for m, lab, col in METHODS:
        a4 = full('m_' + m, 'depth', V4)
        if a4 is None: continue
        a3 = (full('m_' + m, 'depth') + full('m_' + m, 'tilt')) / 2; b4 = (a4 + full('m_' + m, 'tilt', V4)) / 2
        R34 += [(f'{"LLM" if m == "llm" else lab}, round 3', a3, FAINT), ('round 4', b4, KW if m == 'llm' else SLATE)]
    side = f"""<div style="text-align:center"><p class="small">full test of each winner (112 grasps, N·m)</p>{hbars(R34, 1.0, w=700)}</div>""" if R34 else ''
    done = all((C4 / m / 'history.jsonl').exists() and sum(1 for _ in open(C4 / m / 'history.jsonl')) >= 399 for m in ('random', 'cuco', 'llm'))
    S('round4', 'Next', f"""<h2>Round four: the search score now uses all <span class="kw">seven</span> handles</h2>
<div class="main"><div class="split" style="gap:30px;align-items:center">{curves(s4, max(xm, 100), .5, 1.2, 'best search score so far (N·m)', w=1000 if R34 else 1500, yt=[.6, .8, 1.0, 1.2], xt=[x for x in range(0, xm + 1, 100)])}{side}</div>
<p class="small" style="text-align:center">7 handles × 4 grasps per design, 7× slower{'' if done else ', language model still running'}. Mean of straight and tilted. The wider score does <b>not</b> raise the full test: every winner lands near 0.8, like a plain row of 9 mm locked fins (0.81). The row has hit its limit; the lock is the next thing to change.</p></div>""")

S('next', 'Next', f"""<h2>Next</h2>
<div class="main"><div class="body" style="font-size:40px;line-height:1.7">
<p>1. Round four is done: a wider score leaves the full test near 0.8</p>
<p>2. Design the fin <span class="kw">lock</span>: it moves torque as much as the row does</p>
<p>3. Print the best row and test it on a real knife</p></div>
<p class="small" style="margin-top:50px">Every number and earlier step: <a href="../2026-12-10/">the Dec 10 deck</a>.</p></div>""")

CSS = open(HERE / 'ref_css.txt').read() + """
.sbar{position:absolute;top:26px;right:112px;display:flex;gap:22px;font-size:20px;color:#BDBDBD}
.sbar span.on{color:#A3242A;font-weight:600}
section h2{margin-top:8px}"""
html = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>A knife gripper, searched</title>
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
