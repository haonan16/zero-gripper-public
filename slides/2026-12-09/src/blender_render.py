"""Blender (bpy, Cycles) renders of the iteration steps from assets/models.json (own geometry).
  python blender_render.py MODEL OUT_DIR [--mode knife|small] [--frames N] [--size 720] [--samples 48] [--still]
Turntable: camera orbits once. Units: 1 Blender unit = 10 mm. The blade is drawn for illustration; the tests use the handle only."""
import argparse, json, math, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector

ap = argparse.ArgumentParser()
ap.add_argument('model'); ap.add_argument('out', type=Path)
ap.add_argument('--mode', default='knife'); ap.add_argument('--frames', type=int, default=72)
ap.add_argument('--size', default='720x720'); ap.add_argument('--samples', type=int, default=48)
ap.add_argument('--still', action='store_true'); ap.add_argument('--az', type=float, default=35.)
ap.add_argument('--anim', default='turn', help='turn | close (jaws close on the 2 mm part, illustration)'); ap.add_argument('--end_gap', type=float, default=2.); ap.add_argument('--el', type=float, default=18.)
ap.add_argument('--allhi', action='store_true'); ap.add_argument('--nohi', action='store_true'); ap.add_argument('--dist', type=float, default=44.)
a = ap.parse_args()
M = json.load(open(Path(__file__).parent.parent / 'assets/models.json'))[a.model]
S = .1                                    # mm -> units
COL = {'single': (.11, .17, .25), 'arms': (.33, .38, .44), 'pad': (.85, .42, .06), 'hi': (.55, .03, .04), 'ridge': (.07, .09, .11),
       'handle': (.035, .03, .028), 'blade': (.55, .56, .58), 'part': (.9, .75, .05)}

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def mat(name, rough=.45, metal=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*COL[name], 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    return m
MAT = {k: mat(k, {'pad': .8, 'blade': .25, 'handle': .5}.get(k, .42), 1. if k == 'blade' else 0.) for k in COL}

def obj(name, verts, faces, role, bevel=.03):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.data.materials.append(MAT[role])
    if bevel:
        b = o.modifiers.new('bevel', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(35)
    return o

gap = 0.
JAW = {}
for s in (-1, 1):
    JAW[s] = bpy.data.objects.new(f'jaw{s}', None); sc.collection.objects.link(JAW[s])
def set_gap(gmm):
    for s in (-1, 1): JAW[s].location = (0, s * gmm / 2 * S, 0)
set_gap(12. if a.mode == 'knife' else 2.)
for i, p in enumerate(M['parts']):
    v = [(p['v'][k] * S, (p['v'][k + 1] + p['side'] * gap / 2) * S, p['v'][k + 2] * S) for k in range(0, len(p['v']), 3)]
    f = [tuple(p['f'][k:k + 3]) for k in range(0, len(p['f']), 3)]
    role = 'hi' if (a.allhi and p['role'] == 'ridge') else p['role']
    if a.nohi and role == 'hi': role = 'arms'
    if role in ('hi', 'ridge') and len(M['parts']) > 4 and i >= 4:      # separate copies of ridges / bridge: lift them off the body they are fused into
        c = [sum(q[k] for q in v) / len(v) for k in range(3)]
        v = [tuple(c[k] + (q[k] - c[k]) * 1.03 for k in range(3)) for q in v]
    obj(f'p{i}', v, f, role, 0. if role == 'pad' else .03).parent = JAW[p['side']]

L = M['L'] * S
if a.mode == 'knife':
    zc, r, st, n = M['grasp_z'] * S, .6, .65, 16
    prof = [(r * math.cos(t), st + r * math.sin(t)) for t in [math.pi * k / n for k in range(n + 1)]] + \
           [(r * math.cos(t), -st + r * math.sin(t)) for t in [math.pi + math.pi * k / n for k in range(n + 1)]]
    m = len(prof)
    v = [(x, y, zc + z) for x in (-5., 5.) for y, z in prof]
    f = [tuple(range(m - 1, -1, -1)), tuple(range(m, 2 * m))] + [(k, (k + 1) % m, m + (k + 1) % m, m + k) for k in range(m)]
    obj('handle', v, f, 'handle', .05)
    bz0, bz1 = zc - 1.25, zc + 1.0                         # blade: spine up, edge down, tapering to a point
    v = [(5., -.09, bz0), (5., .09, bz0), (5., -.09, bz1), (5., .09, bz1), (15.5, -.09, bz1), (15.5, .09, bz1), (17., 0., bz1 - .15),
         (14., 0., bz0 - .05)]
    f = [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 6), (0, 2, 4, 6, 7), (1, 7, 6, 5, 3), (0, 7, 1)]
    obj('blade', v, f, 'blade', 0.)
else:
    bpy.ops.mesh.primitive_cube_add(size=2 * S, location=(0, 0, L - 6 * S)); CUBE = bpy.context.object; CUBE.data.materials.append(MAT['part'])

# ground, lights, camera
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -.02)); g = bpy.context.object; g.is_shadow_catcher = True; sc.render.film_transparent = True
gm = bpy.data.materials.new('ground'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (1, 1, 1, 1)
gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; g.data.materials.append(gm)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
def light(loc, energy, size):
    d = bpy.data.lights.new('l', 'AREA'); d.energy = energy; d.size = size
    o = bpy.data.objects.new('l', d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, L / 2)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
light((18, -22, 30), 3200, 18); light((-25, -8, 14), 700, 25); light((4, 26, 16), 900, 20)
tgt = bpy.data.objects.new('tgt', None); sc.collection.objects.link(tgt)
tgt.location = (0, 0, L * (.72 if a.mode == 'small' else .48))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 85; cam.parent = tgt
dist = a.dist * (.85 if a.mode == 'small' else 1.)
cam.location = (0, -dist * math.cos(math.radians(a.el)), dist * math.sin(math.radians(a.el)))
c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'

sc.render.engine = 'CYCLES'; sc.cycles.samples = a.samples; sc.cycles.use_denoising = True
prefs = bpy.context.preferences.addons['cycles'].preferences
for t in ('OPTIX', 'CUDA'):
    try:
        prefs.compute_device_type = t; prefs.get_devices()
        for d in prefs.devices: d.use = d.type != 'CPU'
        if any(d.use for d in prefs.devices): sc.cycles.device = 'GPU'; break
    except Exception as e: print('no', t, e)
W, H = map(int, a.size.split('x')); sc.render.resolution_x, sc.render.resolution_y = W, H
sc.view_settings.view_transform = 'Standard'
a.out.mkdir(parents=True, exist_ok=True)
if a.still:
    tgt.rotation_euler = (0, 0, math.radians(a.az)); sc.render.filepath = str(a.out / f'{a.model}_{a.mode}.png'); bpy.ops.render.render(write_still=True)
else:
    for k in range(a.frames):
        if a.anim == 'close':
            u = min(1., k / (a.frames * .7)); u = u * u * (3 - 2 * u)          # ease, then hold
            gmm = 14. + (a.end_gap - 14.) * u; set_gap(gmm)
            CUBE.location.y = max(0., 1. - gmm / 2) * S                        # pushed along by the single finger once it touches
            tgt.rotation_euler = (0, 0, math.radians(a.az))
        else:
            tgt.rotation_euler = (0, 0, math.radians(a.az) + 2 * math.pi * k / a.frames)
        sc.render.filepath = str(a.out / f'{a.model}_{a.mode}_{k:03d}.png'); bpy.ops.render.render(write_still=True)
print('done', a.model, a.mode)
