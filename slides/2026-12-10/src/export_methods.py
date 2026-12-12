"""Export the method comparison (codesign.py) for the deck, same format as export_gen.py: one branch per method.
Run with the finger_eval python:  python export_methods.py ROOT ../assets/methods.json name=label ..."""
import json, sys
from pathlib import Path
import numpy as np, trimesh, yaml
sys.path.insert(0, str(Path(__file__).parent))
ARGV = sys.argv; sys.argv = [sys.argv[0], '/dev/null', '/dev/null']
import export_gen as eg
root, out = Path(ARGV[1]), Path(ARGV[2])
import os
V2 = os.environ.get('CODESIGN_SPACE') == 'v2'
FINGER = Path('/mnt/nvme1/haonan/zero_gripper_runs/gen_20261210/' + ('comb_square/evals/e011' if V2 else 'comb/evals/e007') + '/design')
p = yaml.safe_load(open(FINGER / 'finger.yaml'))['provenance']['parameters']
M = {k: trimesh.load(FINGER / f'{k}.obj', process=False) for k in ('body', 'opposing')}
BASE = [dict(zip('vf', eg.flat(M['body'])), role='single', side=-1), dict(zip('vf', eg.flat(M['opposing'])), role='arms', side=1)]
ROLE = {1: 'ridge', 2: 'hi', 3: 'pad'}


def slots(design):
    d = eg.dims(p); f, L, pad = d['f'], d['L'], d['pad']; pitch, gap, side = (.00413 if V2 else .0055), .0005, .0006
    z0, z1 = f['base_plate_mm'] + .002, L - f['bridge_mm'] - .001; n = int((z1 - z0) / pitch); t = pitch - gap; parts = []
    for jaw, sgn in (('A', 1), ('B', -1)):
        for i, (ty, h) in enumerate(design[:n]):
            if not ty: continue
            z = z0 + (i + .5) * pitch; h = h / 1000
            cols = [(0., min(d['single_w'](z - t / 2), d['single_w'](z + t / 2)) / 2 - side)] if jaw == 'A' else [(s * d['centre'](z), d['arm_w'](z + t / 2) / 2 - side) for s in (-1, 1)]
            for xc, hw in cols:
                b = trimesh.creation.box((2 * hw, h, t)); b.apply_translation((xc, sgn * (pad + h / 2), z))
                parts.append(dict(zip('vf', eg.flat(b)), role=ROLE[ty], side=-1 if jaw == 'A' else 1))
    return parts


branches = []
for arg in ARGV[3:]:
    name, label = arg.split('=', 1); f = root / name / 'history.jsonl'
    if not f.exists(): continue
    H, seen = [], set()   # a design proposed again is not simulated again: count different designs only
    for l in open(f):
        h = json.loads(l); k = json.dumps(h['design'])
        if k not in seen: seen.add(k); H.append(h)
    best, items = -1., []
    for i, h in enumerate(H):
        new = h['score'] > best + 1e-9; best = max(best, h['score'])
        it = {'i': i, 'score': round(h['score'], 3), 'best': round(best, 3)}
        if new: it |= {'new': True, 'parts': BASE + slots(h['design'])}
        items.append(it)
    # keep the file small: geometry only for the last 12 improvements
    for it in [x for x in items if 'parts' in x][1:-12]: del it['parts']   # the first design stays, so the view is never empty
    branches.append({'name': name, 'label': label, 'items': items, 'best': round(best, 3)}); print(name, len(items), 'designs, best', round(best, 3))
out.write_text(json.dumps({'L': 83.198, 'branches': branches}, separators=(',', ':'))); print(out.stat().st_size, 'bytes')
