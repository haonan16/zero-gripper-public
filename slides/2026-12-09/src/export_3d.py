"""Export the five iteration steps as small triangle meshes for the 3D viewers in the deck (own geometry only).
Run with the finger_eval python:  python export_3d.py ../assets/models.json"""
import json, sys
from pathlib import Path
import numpy as np, trimesh, yaml
sys.path.insert(0, '/home/haonan/zero_gripper/experiments/m0/get_search')
import geometry_v2 as g

Z = Path('/mnt/nvme1/haonan/zero_gripper_runs')
STEPS = [('parallel', Z / 'get_search_20261106/g063_d04/geometry', .40, None),
         ('two_one', Z / 'get_search_20261106/g036_d05/geometry', .40, 'arms'),
         ('wide', Z / 'grid_20261208/designs/slot_s50_f30', .40, 'arms'),
         ('cradle', Z / 'cradle_20261209/designs/converge_s50_f30_c45', .40, 'ridges'),
         ('ours', Z / 'final_20261209/ours_final', .45, 'bridge')]
GAP = .012


def part(m, role, dy):
    return {'role': role, 'side': -1 if dy < 0 else 1, 'v': np.round(m.vertices * 1000, 2).ravel().tolist(), 'f': m.faces.ravel().tolist()}


def extras(p):
    """Ridges and bridge rebuilt on their own, with the formulas of geometry_v2.build."""
    f = {k: v / 1000 if k.endswith('_mm') else v for k, v in g.FIXED.items()}
    L, pad = f['length_mm'], f['pad_mm']
    a0, a1 = f['root_width_mm'] * f['arm_width_ratio'], f['tip_width_mm'] * f['arm_tip_ratio']
    zb = f['bend_at'] * L
    S0, W0 = p['span_mm'] / 1000, p['finger_root_mm'] / 1000
    S1 = a1 + (f['converge_gap_mm'] if p['tip'] == 'converge' else f['slot_tip_span_extra_mm'])
    arm_w = lambda z: g.lerp(a0, a1, z / L)
    centre = lambda z: S0 / 2 if z <= zb else g.lerp(S0 / 2, S1 / 2, (z - zb) / (L - zb))
    rs, ro, br = [], [], []
    if p.get('cradle_deg', 0) > 0:
        zc, foot, h = p['cradle_at'] * L, p['cradle_foot_mm'] / 1000, p['cradle_h_mm'] / 1000
        rs = g._ridges(-W0 / 2, W0 / 2, zc, foot, h, p['cradle_deg'], pad, 1)
        ro = [r for s in (-1, 1) for r in g._ridges(s * centre(zc) - arm_w(zc) / 2, s * centre(zc) + arm_w(zc) / 2, zc, foot, h, p['cradle_deg'], -pad, -1)]
    if p['tip'] == 'bridge':
        xo = centre(L) + arm_w(L) / 2
        br = [g._loft([(z, -xo, xo, 0., f['depth_mm']) for z in (L - f['bridge_mm'], L)])]
    return rs, ro, br


out = {}
for name, d, depth, hi in STEPS:
    card = yaml.safe_load(open(d / 'finger.yaml'))
    p = card['provenance']['parameters']
    L = p.get('length_mm', 83.198) / 1000
    M = {k: trimesh.load(d / f'{k}.obj', process=False) for k in ('body', 'pad', 'opposing', 'opposing_pad')}
    parts = [part(M['body'], 'single', -GAP / 2), part(M['pad'], 'pad', -GAP / 2),
             part(M['opposing'], 'hi' if hi == 'arms' else 'arms', GAP / 2), part(M['opposing_pad'], 'pad', GAP / 2)]
    if 'tip' in p:
        rs, ro, br = extras(p)
        rrole = 'hi' if hi == 'ridges' else 'ridge'
        parts += [part(r, rrole, -GAP / 2) for r in rs] + [part(r, rrole, GAP / 2) for r in ro]
        parts += [part(b, 'hi' if hi == 'bridge' else 'arms', GAP / 2) for b in br]
    out[name] = {'parts': parts, 'L': L * 1000, 'grasp_z': depth * L * 1000, 'params': {k: v for k, v in p.items() if isinstance(v, (int, float, str))}}
    print(name, len(parts), 'parts', sum(len(q['f']) for q in parts) // 3, 'tris', {k: p.get(k) for k in ('tip', 'span_mm', 'finger_root_mm', 'cradle_deg')})
Path(sys.argv[1]).write_text(json.dumps(out, separators=(',', ':')))
print(Path(sys.argv[1]).stat().st_size, 'bytes')
