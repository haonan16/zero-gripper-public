"""Deck for the December 8-9 results (same talk style as get-progress). python make_deck.py ../index.html"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).parent
OUT = Path(sys.argv[1])
KW, INK, MUTED, FAINT = '#A3242A', '#1A1A1A', '#6B6B6B', '#C9C9C9'
RIGID, SINGLE, PAD, OBJ = '#9AA6B2', '#5F7387', '#D9A441', '#A3242A'
Z = Path('/mnt/nvme1/haonan/zero_gripper_runs')
best = lambda m: max(json.loads(l)['score'] for l in open(Z / f'{m}_20261209/history.jsonl'))
count = lambda m: sum(1 for _ in open(Z / f'{m}_20261209/history.jsonl'))
TB, PG, RD = best('turbo'), best('pg'), best('random')
NT = count('turbo')
NH = [json.loads(l) for l in open(Z / 'nested_20261209/history.jsonl')]
NV = [h for h in NH if 'best_grasp' in h]
NBEST = max(h['score'] for h in NH)
NGAIN = max(h['best_grasp_score'] - h['heuristic_score'] for h in NV)
NDONE = 'all 60 designs' if len(NH) >= 60 else f'{len(NH)} of 60 designs so far, still running'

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

S('cover', f'''<h1 style="margin-top:24px">One gripper for a <span class="kw">knife</span> and a 2 mm part</h1>
<div class="main">{VID('hero_turn.mp4', 'Rendered turntable of our gripper holding a knife by the handle: two ridges on each jaw sit above and below the handle, and a plate joins the two arms at the tip', 1000)}
<p class="small" style="text-align:center;margin-top:10px">Rendering of the simulated design. December 9, 2026</p></div>''')

S('goal', """<h2>Two jobs that <span class="kw">pull</span> the shape apart</h2>
<div class="main"><div class="steps"><div class="step on"><h3>A 2 mm part</h3><p>needs a tip that closes fully</p></div>
<div class="step on"><h3>A knife</h3><p>needs a wide, stiff hold at the root</p></div></div>
<p class="body" style="text-align:center;margin-top:110px;color:#6B6B6B">Each earlier gripper does one of the two</p></div>""")

S('table', f"""<h2>Earlier grippers do <span class="kw">one</span> job each</h2>
<div class="main">{table(['', '2 mm part held', 'cutting torque (N·m)', 'roll torque (N·m)'], [
    ([('Parallel jaw', INK), ('4 / 4', INK), ('0.26', KW), ('0.60', INK)], False),
    ([('2-against-1 (GET-style)', INK), ('0 / 13', KW), ('0.44', KW), ('0.56', INK)], False),
    ([('Ours: bridge tip + cradle', KW), ('5 / 5', INK), ('≥ 2.0', INK), ('0.74', INK)], True)], [620, 330, 400, 360])}
<p class="small" style="text-align:center;margin-top:44px">40 N per jaw, friction 0.5, each gripper at its own best grasp. 2.0 is the test limit. Target: 1 N·m.</p></div>""")

S('ours-3d', f'''<h2>The gripper: a <span class="kw">cradle</span> at the root, a <span class="kw">bridge</span> at the tip</h2>
<div class="main"><div class="split" style="gap:70px">{V3('ours', 900, 800, 'data-allhi="1" data-big="1"')}
<div class="tldr" style="font-size:32px"><p><b>Cradle</b>: two ridges on each jaw, near the root. The knife handle sits between them and cannot turn.</p><br>
<p><b>Bridge</b>: a plate that joins the two arms at the tip. The single finger closes on it, so a 2 mm part has a face to rest on.</p><br>
<p style="display:flex;gap:16px"><button class="vb on" data-mode="knife">Knife</button><button class="vb" data-mode="small">2 mm part</button></p>
<p class="small" style="margin-top:18px">Drag to turn. Red = the two parts we added.</p></div></div></div>''')

def LESS(*items, w=1920):
    return f'<div style="display:flex;width:{w}px;margin:6px auto 0">' + ''.join(f'<div style="flex:1;padding:0 14px;text-align:center"><p style="font-weight:600;font-size:28px;color:{KW if u else INK}">{n}</p><p style="font-size:24px;color:{MUTED};margin-top:6px;line-height:1.3">{t}</p></div>' for n, t, u in items) + '</div>'

STEPS = (('1. Parallel jaw', 'Flat pads only rub. The knife turns.', 0), ('2. Two against one', 'Two arms resist the turn. The finger passes between them.', 0),
         ('3. Arms wider apart', 'Helps a little, then stops helping.', 0), ('4. Add ridges', 'Ridges block the turn. The tip still drops a small part.', 0),
         ('5. Add a bridge', 'Holds the knife and the small part.', 1))
S('iteration', f'''<h2>Five steps. Each one fixes <span class="kw">one</span> failure</h2>
<div class="main" style="margin:0 -112px">{VID('steps_turn.mp4', 'Rendered turntables of the five gripper versions holding a knife: parallel jaw, two arms against one finger, arms wider apart, ridges added at the root, bridge added at the tip', 1920).replace('border:1px solid #E6E6E6', 'border:0')}
{LESS(*STEPS)}
<p class="small" style="text-align:center;margin-top:26px">Red = what changed in that step.</p></div>''')

S('steps-cut', f'''<h2>The same cutting test on <span class="kw">all five</span></h2>
<div class="main" style="margin:0 -112px">{VID('steps_cut.mp4', 'Simulation of the five gripper versions holding a knife handle while the cutting torque ramps up: the first three let the handle swing out, the two with ridges hold it', 1920).replace('border:1px solid #E6E6E6', 'border:0')}
{LESS(('1. Parallel jaw', 'lets go first', 0), ('2. Two against one', 'lets go', 0), ('3. Arms wider apart', 'lets go later', 0), ('4. Add ridges', 'holds', 1), ('5. Add a bridge', 'holds', 1))}</div>''')

S('div-knife', '<h2>Job 1:<br>the knife</h2>', 'divider')

S('video-cut', f'''<h2>Cutting: the others let go, ours <span class="kw">holds</span></h2>
<div class="main">{VID('cmp_y_clean.mp4', 'Simulation, three grippers hold a knife handle while the cutting torque ramps up: the parallel jaw lets go first, then the 2-against-1 gripper, ours holds to the end of the test')}
{CAP(('parallel jaw: lets go first', 0), ('2-against-1: lets go next', 0), ('ours: holds to the end', 1))}</div>''')

S('side', f'''<h2>Seen along the handle: it <span class="kw">swings</span>, or it is wedged</h2>
<div class="main">{VID('cmp_side.mp4', 'Simulation seen along the knife handle while the cutting torque ramps up: between flat pads the handle swings out of the parallel jaw and the 2-against-1 gripper; between the ridges of our gripper it stays in place', 1560)}
{CAP(('parallel jaw: swings out', 0), ('2-against-1: swings out', 0), ('ours: wedged between ridges', 1))}</div>''')

S('why-cut', f"""<h2>Why: flat pads let the handle <span class="kw">turn</span></h2>
<div class="main"><div class="center">{cradle_svg()}</div>
<p class="body" style="text-align:center;margin-top:30px">Ridges 52 mm apart <b style="color:#A3242A">block</b> the turn. Flat pads only rub.</p></div>""")

S('video-roll', f'''<h2>Roll: all three slip, ours <span class="kw">last</span></h2>
<div class="main">{VID('cmp_x_clean.mp4', 'Simulation, three grippers hold a knife handle while a torque about the handle axis ramps up: all three let the handle roll, ours last')}
{CAP(('parallel jaw', 0), ('2-against-1', 0), ('ours: slips last, still slips', 1))}</div>''')

S('roll', f"""<h2>Roll torque is still <span class="kw">short</span></h2>
<div class="main"><div class="split">{bars([('parallel jaw', .60, RIGID), ('2-against-1', .56, RIGID), ('ours', .74, KW)], 1.1, 'held roll torque (N·m)', target=1.0)}
<div class="tldr"><p class="t">TLDR:</p><p>Best of <b>{NT + 120} designs</b>: 0.76 N·m.<br><br>The handle is only 12 × 25 mm. No shape in this family gets past it at 40 N.</p></div></div></div>""")

S('div-small', '<h2>Job 2:<br>a 2 mm part</h2>', 'divider')

S('small-fail', f'''<h2>2-against-1: the finger <span class="kw">slides past</span></h2>
<div class="main">{VID('small_2a1.mp4', 'Simulation, 2-against-1 gripper closing on a 2 mm box: the single finger enters the gap between the two arms without gripping the box', 1400)}
<p class="body" style="text-align:center;margin-top:24px">The gap between the arms is wider than the finger.</p></div>''')

S('small-ours', f'''<h2>A <span class="kw">bridge</span> gives the finger something to close on</h2>
<div class="main">{VID('close_cmp.mp4', 'Rendered drawing of two grippers closing on a 2 mm part, seen from above the tip: in the 2-against-1 gripper the single finger goes through the slot between the arms; in ours it stops on the bridge plate with the part between', 1400)}
{CAP(('2-against-1: the finger goes through', 0), ('ours: stops on the bridge', 1), w=1400)}
<p class="small" style="text-align:center;margin-top:14px">Drawing of the geometry, not a simulation. Yellow = the 2 mm part.</p></div>''')

S('div-backup', '<h2>Backup:<br>the numbers</h2>', 'divider')

S('div-grasp', '<h2>The grasp is part<br>of the design</h2>', 'divider')

S('grasp-flip', f"""<h2>One shared grasp gives the <span class="kw">wrong</span> ranking</h2>
<div class="main"><div class="split">{bars([('narrow, shared', .32, RIGID), ('wide, shared', .61, RIGID), ('narrow, own', .71, KW), ('wide, own', .61, KW)], .9, 'held torque, weaker axis (N·m)', w=1050)}
<div class="tldr"><p class="t">TLDR:</p><p>With one <b>shared</b> grasp the wide gripper wins 2 to 1.<br><br>With each gripper at its <b>own</b> best grasp the narrow one wins.</p></div></div></div>""")

S('grasp-opt', f"""<h2>So every gripper gets its <span class="kw">own</span> grasp</h2>
<div class="main"><div class="steps"><div class="step on"><h3>Search the grasp</h3><p>depth, offset, 3 angles<br>40 tries per gripper</p></div>
<div class="step on"><h3>Shake it</h3><p>± 2 mm, ± 5°<br>8 perturbed grasps</p></div>
<div class="step on"><h3>Then compare</h3><p>ours: 0.74 in 8 / 8<br>others: 0.24 to 0.44</p></div></div>
<p class="small" style="text-align:center;margin-top:70px">Score = weaker of cutting and roll torque, N·m. Torque axes stay fixed in the knife.</p></div>""")

S('div-method', '<h2>Borrowed<br>optimizers</h2>', 'divider')

S('optim', f"""<h2>Three optimizers, the <span class="kw">same</span> answer</h2>
<div class="main"><div class="split">{bars([('trust-region BO', TB, RIGID), ('policy gradient', PG, RIGID), ('random', RD, RIGID)], 1.1, 'best score in 60 designs (N·m)', target=1.0)}
<div class="tldr"><p class="t">TLDR:</p><p>The optimizer is <b>not</b> the limit.<br><br>The cradle and the bridge were <b>new parts</b>, not better numbers. That is the job for the agent.</p></div></div>
<p class="small" style="text-align:center;margin-top:10px">Trust-region BO from the snake co-design code, 60 designs per method. Policy gradient: what BodyGen reduces to without a controller.</p></div>""")

S('nested', f'''<h2>Design and grasp searched <span class="kw">together</span></h2>
<div class="main"><div class="steps"><div class="step on"><h3>Outer loop</h3><p>trust-region BO<br>picks a gripper</p></div>
<div class="step on"><h3>Inner loop</h3><p>28 grasps tried<br>for that gripper</p></div>
<div class="step on"><h3>Score</h3><p>its best grasp,<br>shaken 4 ways</p></div></div>
{NUMS((f'{NBEST:.2f}', 'best score (N·m)', INK), (f'+{NGAIN:.2f}', 'most the grasp search added', KW), ('0.75', 'same optimizer, 3 fixed grasps', INK))}
<p class="small" style="text-align:center;margin-top:40px">{NDONE}. Same two-level structure as the snake co-design code; their inner loop trains a controller, ours finds the grasp.</p></div>''')

S('next', """<h2>Next: <span class="kw">print</span> it</h2>
<div class="main"><div class="steps"><div class="step done"><h3>Simulation</h3><p>both jobs, one gripper</p></div>
<div class="step on"><h3>Roll</h3><p>more force, more friction,<br>or grip the narrow edges</p></div>
<div class="step"><h3>Hardware</h3><p>print, measure friction,<br>repeat the two tests</p></div></div></div>""")

S('backup-limits', """<h2>Backup: <span class="kw">limits</span></h2>
<div class="main"><div class="tldr" style="flex:0;font-size:30px;line-height:1.6">
<p>Simulation only, free space, no table, friction 0.5, 40 N per jaw. Nothing is printed.</p>
<p>Knife: MuJoCo, stiff contact. A second engine agrees on the cradle (cutting 1.0 at a 1.0 limit, roll 0.77) with 1 to 2% stopped solver steps.</p>
<p>2 mm part: second engine only; most runs have a few stopped solver steps (up to 52 of 1,400), so these counts are supporting evidence.</p>
<p>The cradle is sized for a 12 × 25 mm handle. Other handles are not tested.</p>
<p>2-against-1 is our own GET-inspired geometry, not the GET gripper itself.</p>
<p>The narrow gripper's best grasp sits below its pad, on bare plastic. Not yet checked in the second engine.</p></div></div>""")

ORDER = ['cover', 'ours-3d', 'iteration', 'steps-cut', 'div-knife', 'video-cut', 'side', 'why-cut', 'video-roll', 'div-small', 'small-fail', 'small-ours', 'next',
         'div-backup', 'table', 'roll', 'grasp-flip', 'grasp-opt', 'optim', 'nested', 'backup-limits']
_by = {re.search(r'id="([^"]+)"', s).group(1): s for s in slides}
slides = [_by[k] for k in ORDER]
CSS = open(HERE / 'ref_css.txt').read() + '\n.vb{font:600 26px Inter,Arial,sans-serif;padding:10px 26px;border:2px solid #DADADA;border-radius:10px;background:#fff;color:#1A1A1A;cursor:pointer}.vb.on{border-color:#A3242A;color:#A3242A}'
VIEW = '\n<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>\n<script>\nconst MODELS=__MODELS__;\nconst COL={single:0x5F7387,arms:0x9AA6B2,pad:0xD9A441,hi:0xA3242A,ridge:0x4A5560};\nfunction viewer(el){\n  const M=MODELS[el.dataset.model],W=+el.dataset.w,H=+el.dataset.h,big=!!el.dataset.big,allhi=!!el.dataset.allhi;\n  let r;try{r=new THREE.WebGLRenderer({antialias:true,alpha:true});}catch(e){el.textContent=\'3D view needs WebGL\';return;}\n  r.setPixelRatio(Math.min(devicePixelRatio||1,2));r.setSize(W,H);el.appendChild(r.domElement);\n  const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(28,W/H,10,2000);\n  const tip=el.dataset.mode===\'small\';cam.position.set(0,tip?M.L/2:40,tip?205:(big?245:250));cam.lookAt(0,tip?M.L/2-32:0,0);\n  scene.add(new THREE.HemisphereLight(0xffffff,0x8a8a8a,.95));\n  const dl=new THREE.DirectionalLight(0xffffff,.55);dl.position.set(120,220,260);scene.add(dl);\n  const turn=new THREE.Group(),fr=new THREE.Group();scene.add(turn);turn.add(fr);\n  fr.rotation.x=-Math.PI/2;fr.position.y=-M.L/2;            // finger z -> up\n  const jaws={\'-1\':new THREE.Group(),\'1\':new THREE.Group()};fr.add(jaws[\'-1\'],jaws[\'1\']);\n  const edge=new THREE.LineBasicMaterial({color:0x1A1A1A,transparent:true,opacity:.35});\n  function add(g,geo,color,hi,opacity){\n    geo=geo.toNonIndexed();geo.computeVertexNormals();\n    const m=new THREE.MeshStandardMaterial({color,roughness:.75,metalness:0,flatShading:true,polygonOffset:true,polygonOffsetFactor:hi?0:2,polygonOffsetUnits:hi?0:2,transparent:opacity<1,opacity,depthWrite:opacity>=1});\n    const mesh=new THREE.Mesh(geo,m);g.add(mesh);mesh.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo,25),edge));return mesh;}\n  for(const p of M.parts){const geo=new THREE.BufferGeometry();geo.setAttribute(\'position\',new THREE.Float32BufferAttribute(p.v,3));geo.setIndex(p.f);\n    const role=(allhi&&p.role===\'ridge\')?\'hi\':p.role;add(jaws[p.side],geo,COL[role],role===\'hi\',(tip&&p.side===-1)?.28:1);}\n  // knife handle: 12 x 25 mm stadium, 100 mm long, across the fingers at the grasp height\n  const sh=new THREE.Shape(),rr=6,st=6.5;sh.moveTo(rr,-st);sh.lineTo(rr,st);sh.absarc(0,st,rr,0,Math.PI,false);sh.lineTo(-rr,-st);sh.absarc(0,-st,rr,Math.PI,2*Math.PI,false);\n  const hg=new THREE.ExtrudeGeometry(sh,{depth:100,bevelEnabled:false,curveSegments:10});\n  hg.applyMatrix4(new THREE.Matrix4().makeBasis(new THREE.Vector3(0,1,0),new THREE.Vector3(0,0,1),new THREE.Vector3(1,0,0)));\n  hg.translate(-50,0,M.grasp_z);\n  const handle=add(fr,hg,0x1A1A1A,true,.3);\n  const cube=add(fr,new THREE.BoxGeometry(2,2,2),0x1A1A1A,true,1);cube.position.set(0,0,M.L-6);cube.visible=false;\n  let gap=12,target=12,ry=.6,rx=.12,drag=null,idle=0,last=performance.now();\n  el.setMode=m=>{target=m===\'small\'?2:12;handle.visible=m!==\'small\';cube.visible=m===\'small\';};\n  if(tip){ry=1.25;gap=target=2;el.setMode(\'small\');}\n  const cv=r.domElement;\n  cv.addEventListener(\'pointerdown\',e=>{drag=[e.clientX,e.clientY];cv.setPointerCapture(e.pointerId);el.style.cursor=\'grabbing\';});\n  cv.addEventListener(\'pointermove\',e=>{if(!drag)return;ry+=(e.clientX-drag[0])*.01;rx=Math.max(-1.2,Math.min(1.2,rx+(e.clientY-drag[1])*.01));drag=[e.clientX,e.clientY];idle=2.5;});\n  const up=()=>{drag=null;el.style.cursor=\'grab\';};cv.addEventListener(\'pointerup\',up);cv.addEventListener(\'pointercancel\',up);\n  [\'touchstart\',\'touchend\'].forEach(t=>el.addEventListener(t,e=>e.stopPropagation()));\n  (function loop(now){requestAnimationFrame(loop);const dt=Math.min(.05,(now-last)/1000);last=now;\n    if(!el.closest(\'section\').classList.contains(\'on\'))return;\n    if(!drag){idle-=dt;if(idle<=0)ry+=dt*.45;}\n    gap+=(target-gap)*Math.min(1,dt*6);jaws[\'-1\'].position.y=-gap/2;jaws[\'1\'].position.y=gap/2;\n    turn.rotation.set(rx,ry,0);r.render(scene,cam);})(last);\n}\ndocument.querySelectorAll(\'.v3\').forEach(viewer);\ndocument.querySelectorAll(\'.vb\').forEach(b=>b.onclick=()=>{const s=b.closest(\'section\');s.querySelectorAll(\'.vb\').forEach(x=>x.classList.toggle(\'on\',x===b));s.querySelectorAll(\'.v3\').forEach(v=>v.setMode&&v.setMode(b.dataset.mode));});\n</script>\n'.replace('__MODELS__', MODELS)
html = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Knife and 2 mm Part</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=swap">
<style>{CSS}</style></head>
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
{VIEW}
</body></html>'''
OUT.write_text(html)
print('wrote', OUT, len(slides), 'slides', TB, PG, RD, NT)
