"""Export the structure-level generation (generate.py) for the deck: one branch per structure, every design's score in order,
and the geometry of each design that set a new best in its branch (own geometry only).
Run with the finger_eval python:  python export_gen.py GEN_DIR ../assets/gen.json name=label [name=label ...]"""
import json, sys
from pathlib import Path
import numpy as np, trimesh, yaml
sys.path.insert(0, '/home/haonan/zero_gripper/experiments/m0/get_search')
sys.path.insert(0, str(Path(__file__).parent))
sys.argv, ARGV = [sys.argv[0], '/dev/null'], sys.argv
import geometry_v2 as g

gen, out = Path(ARGV[1]), Path(ARGV[2])


def flat(m):
    return np.round(m.vertices * 1000, 1).ravel().tolist(), m.faces.ravel().tolist()


def dims(p):
    f = {k: v / 1000 if k.endswith('_mm') and v is not None else v for k, v in p.items()}
    L, pad = f['length_mm'], f['pad_mm']; zb = f['bend_at'] * L
    a0, a1 = f['root_width_mm'] * f['arm_width_ratio'], f['tip_width_mm'] * f['arm_tip_ratio']
    S0, S1, W0, w1 = f['span_mm'], a1 + f['slot_tip_span_extra_mm'], f['finger_root_mm'], f['tip_width_mm']
    return dict(f=f, L=L, pad=pad, zb=zb, S0=S0, S1=S1, W0=W0, w1=w1,
                single_w=lambda z: W0 if z <= zb else g.lerp(W0, w1, (z - zb) / (L - zb)),
                arm_w=lambda z: g.lerp(a0, a1, z / L),
                centre=lambda z: S0 / 2 if z <= zb else g.lerp(S0 / 2, S1 / 2, (z - zb) / (L - zb)))


def ridges(p):
    d = dims(p); pad, W0 = d['pad'], d['W0']
    zc, foot, h = p['cradle_at'] * d['L'], p['cradle_foot_mm'] / 1000, p['cradle_h_mm'] / 1000
    kw = dict(h1_frac=p.get('cradle_h1_frac', 1.), deg2_ratio=p.get('cradle_deg2_ratio', 1.))
    c, a = d['centre'](zc), d['arm_w'](zc)
    rs = g._ridges(-W0 / 2, W0 / 2, zc, foot, h, p['cradle_deg'], pad, 1, **kw)
    ro = [r for s in (-1, 1) for r in g._ridges(s * c - a / 2, s * c + a / 2, zc, foot, h, p['cradle_deg'], -pad, -1, **kw)]
    return [(r, -1) for r in rs] + [(r, 1) for r in ro]


def fins(p, spec):
    """same layout as evaluate_case.fin_array (boxes with the round top left out)"""
    d = dims(p); f, L, pad = d['f'], d['L'], d['pad']
    pitch, h, gap = spec.get('pitch_mm', 4.4) / 1000, spec.get('h_mm', 8.) / 1000, spec.get('gap_mm', .5) / 1000
    z0, z1 = spec.get('z0_mm', f['base_plate_mm'] * 1000 + 2) / 1000, spec.get('z1_mm', (L - f['bridge_mm']) * 1000 - 1) / 1000
    n = int((z1 - z0) / pitch); t = pitch - gap; side = spec.get('side_clear_mm', .6) / 1000
    out = []
    split = int(spec.get('split', 1))
    for jaw, sgn in (('A', 1), ('B', -1)):
        if jaw not in spec.get('jaws', 'AB'): continue
        for i in range(n):
            z = z0 + (i + .5) * pitch
            cols = [(0., min(d['single_w'](z - t / 2), d['single_w'](z + t / 2)) / 2 - side)] if jaw == 'A' else [(s * d['centre'](z), d['arm_w'](z + t / 2) / 2 - side) for s in (-1, 1)]
            cols = [(xc + (2 * q + 1 - split) * hw / split, hw / split - (gap / 2 if split > 1 else 0)) for xc, hw in cols for q in range(split)]
            for xc, hw in cols:
                b = trimesh.creation.box((2 * hw, h, t)); b.apply_translation((xc, sgn * (pad + h / 2), z))
                out.append((b, -1 if jaw == 'A' else 1))
    return out


if __name__ == '__main__':
    branches = []
    for arg in ARGV[3:]:
        name, label = arg.split('=', 1); run = gen / name
        if not (run / 'history.jsonl').exists(): continue
        H = [json.loads(l) for l in open(run / 'history.jsonl')]
        best, items = -1., []
        for i, h in enumerate(H):
            new = h['score'] > best + 1e-9; best = max(best, h['score'])
            it = {'i': i, 'score': round(h['score'], 3), 'best': round(best, 3)}
            d = run / 'evals' / h['eval'] / 'design'
            if new and (d / 'finger.yaml').exists():
                p = yaml.safe_load(open(d / 'finger.yaml'))['provenance']['parameters']
                M = {k: trimesh.load(d / f'{k}.obj', process=False) for k in ('body', 'opposing')}
                parts = [dict(zip('vf', flat(M['body'])), role='single', side=-1), dict(zip('vf', flat(M['opposing'])), role='arms', side=1)]
                spec = {k: h["params"][k] for k in ("pitch_mm", "h_mm") if k in h["params"]} | {"comb_one": {"jaws": "A"}, "pins": {"split": 2}}.get(name, {})
                hi = (ridges(p) if p.get('cradle_deg', 0) > 0 else []) + (fins(p, spec) if 'pitch_mm' in h['params'] else [])
                parts += [dict(zip('vf', flat(m)), role='hi', side=s) for m, s in hi]
                it |= {'new': True, 'parts': parts}
            items.append(it)
        branches.append({'name': name, 'label': label, 'items': items, 'best': round(best, 3)})
        print(name, len(items), 'designs, best', round(best, 3))
    out.write_text(json.dumps({'L': 83.198, 'branches': branches}, separators=(',', ':')))
    print(out.stat().st_size, 'bytes')
