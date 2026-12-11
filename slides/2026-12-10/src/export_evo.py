"""Export the designs a search evaluated, in order, as small meshes for the 'evolution' player in the deck (own geometry only).
Run with the finger_eval python:  python export_evo.py RUN_DIR ../assets/evo.json [--every 3]
Kept: every design that set a new best, plus every N-th of the rest."""
import json, sys
from pathlib import Path
import numpy as np, trimesh, yaml
sys.path.insert(0, '/home/haonan/zero_gripper/experiments/m0/get_search')
sys.path.insert(0, str(Path(__file__).parent))
sys.argv, ARGV = [sys.argv[0], '/dev/null'], sys.argv
import geometry_v2 as g

run, out = Path(ARGV[1]), Path(ARGV[2]); every = int(ARGV[4]) if len(ARGV) > 4 else 3
H = [json.loads(l) for l in open(run / 'history.jsonl')]


def flat(m):
    return np.round(m.vertices * 1000, 1).ravel().tolist(), m.faces.ravel().tolist()


def ridges(p):
    f = {k: v / 1000 if k.endswith('_mm') else v for k, v in g.FIXED.items()}
    L, pad = f['length_mm'], f['pad_mm']
    a0, a1 = f['root_width_mm'] * f['arm_width_ratio'], f['tip_width_mm'] * f['arm_tip_ratio']
    zb = f['bend_at'] * L; S0, W0 = p['span_mm'] / 1000, p['finger_root_mm'] / 1000
    S1 = a1 + f['slot_tip_span_extra_mm']
    arm_w = lambda z: g.lerp(a0, a1, z / L)
    centre = lambda z: S0 / 2 if z <= zb else g.lerp(S0 / 2, S1 / 2, (z - zb) / (L - zb))
    zc, foot, h = p['cradle_at'] * L, p['cradle_foot_mm'] / 1000, p['cradle_h_mm'] / 1000
    kw = dict(h1_frac=p.get('cradle_h1_frac', 1.), deg2_ratio=p.get('cradle_deg2_ratio', 1.))
    rs = g._ridges(-W0 / 2, W0 / 2, zc, foot, h, p['cradle_deg'], pad, 1, **kw)
    ro = [r for s in (-1, 1) for r in g._ridges(s * centre(zc) - arm_w(zc) / 2, s * centre(zc) + arm_w(zc) / 2, zc, foot, h, p['cradle_deg'], -pad, -1, **kw)]
    return rs, ro


best, items = -1., []
for i, h in enumerate(H):
    new = h['score'] > best + 1e-9
    best = max(best, h['score'])
    d = run / 'evals' / h['eval'] / 'design'
    if not (new or i % every == 0) or not (d / 'finger.yaml').exists():
        items.append({'i': i, 'score': round(h['score'], 3), 'best': round(best, 3)}); continue
    p = yaml.safe_load(open(d / 'finger.yaml'))['provenance']['parameters']
    M = {k: trimesh.load(d / f'{k}.obj', process=False) for k in ('body', 'opposing')}
    rs, ro = ridges(p)
    parts = [dict(zip('vf', flat(M['body'])), role='single', side=-1), dict(zip('vf', flat(M['opposing'])), role='arms', side=1)]
    parts += [dict(zip('vf', flat(r)), role='hi', side=-1) for r in rs] + [dict(zip('vf', flat(r)), role='hi', side=1) for r in ro]
    items.append({'i': i, 'score': round(h['score'], 3), 'best': round(best, 3), 'new': bool(new), 'parts': parts,
                  'z': round(p['cradle_at'] * p['length_mm'], 1)})
out.write_text(json.dumps({'L': 83.198, 'items': items}, separators=(',', ':')))
print(len(items), 'designs,', sum('parts' in x for x in items), 'with geometry,', out.stat().st_size, 'bytes')
