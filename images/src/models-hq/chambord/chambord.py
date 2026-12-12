# The Château de Chambord in the high-quality look (hq.py), its great north-west front turned straight to
# the camera: the keep in the middle of the front with its round towers, the wings either side ending
# in their great round corner towers, the famous roofscape crowded with chimneys, dormers and turrets
# round the lantern of the double staircase, the low ranges round the courtyard behind (the modelled
# château in _sources/chambord/, Benjamin Bandić, CC BY 4.0, given the diorama's tuffeau and slate);
# the gravel round it, the lawns, the Cosson's canal before it, and the forest of the park beyond.
# Run: blender -b --factory-startup -P chambord.py -- chambord-1024.png 1024 chambord.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
import hq


def cavity(mat, distance, low):
    """Darkens a material in its hollows (window reveals, the gaps between chimneys and turrets) by ambient
    occlusion, so a pale stone keeps its detail."""
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    ao = n.new('ShaderNodeAmbientOcclusion')
    ao.samples = 8
    ao.inputs['Distance'].default_value = distance
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (low, low, low, 1.0)
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    l.new(ao.outputs['AO'], ramp.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    base = bsdf.inputs['Base Color']
    if base.links:
        l.new(base.links[0].from_socket, mix.inputs[6])
    else:
        mix.inputs[6].default_value = base.default_value
    l.new(ramp.outputs['Color'], mix.inputs[7])
    l.new(mix.outputs[2], base)
    return mat


def import_chateau():
    """The sourced château as one mesh, each face marked by its part: glass 3, doors 4, the rest 0 (the
    caller colours those by their slope); the source's benches left out."""
    path = os.path.join(SOURCES, 'chambord', 'chambord.fbx')
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    for o in new:
        if o.type != 'MESH':
            continue
        names = [sl.material.name if sl.material else '' for sl in o.material_slots]
        if any('Bench' in nm for nm in names):
            continue
        ev = o.evaluated_get(dg)
        tmp = ev.to_mesh()
        part = bmesh.new()
        part.from_mesh(tmp)
        bmesh.ops.transform(part, matrix=o.matrix_world, verts=part.verts)
        for f in part.faces:
            nm = names[f.material_index] if f.material_index < len(names) else ''
            f.material_index = 3 if nm.lower().startswith('glass') else (4 if nm.startswith('Door') or nm.startswith('Frame') else 0)
        me = bpy.data.meshes.new('tmp')
        part.to_mesh(me)
        part.free()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        ev.to_mesh_clear()
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)
    me = bpy.data.meshes.new('chateau')
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new('chateau', me)
    hq.COL.objects.link(ob)
    return ob


setup()
BEFORE = set(bpy.data.objects)
rng = random.Random(1519)
M['tuffeau'] = cavity(material('tuffeau', '#eadcc0', 0.7, vary='#ddcfb1', vary_scale=18, bump=0.08, bump_scale=200), 0.02, 0.42)
M['tuffeauShade'] = cavity(material('tuffeauShade', '#d9caab', 0.75, vary='#cfbf9f', vary_scale=18, bump=0.08, bump_scale=200), 0.02, 0.42)
M['chGlass'] = material('chambordGlass', '#2c3a4c', 0.2, vary='#364a60', vary_scale=40)
M['chDoor'] = material('chambordDoor', '#4a3426', 0.7)
M['slateC'] = cavity(banded(material('chambordSlate', '#46505c', 0.5, vary='#3d4651', vary_scale=14, metallic=0.2), 'Z', 300.0, strength=0.2), 0.02, 0.5)
M['gravelC'] = material('chambordGravel', '#b9aa8c', 0.95, vary='#a99a7c', vary_scale=40, bump=0.25, bump_scale=300)
M['lawnC'] = material('chambordLawn', '#6ec246', 0.85, vary='#61b03d', vary_scale=20, bump=0.15, bump_scale=200)
M['cosson'] = material('cosson', '#4f7f8a', 0.06, vary='#5b8b95', vary_scale=3, coat=0.6, bump=0.1, bump_scale=40)
M['forest'] = material('soloForest', '#3f6233', 0.85, vary='#4b7040', vary_scale=16, bump=0.3, bump_scale=90)
Z0 = G + 0.004

# ------------------------------------------------------------------ the grounds: lawns, the gravel round the château, the Cosson in front
slab('lawns', M['lawnC'], [(-2, -2), (2, -2), (2, 2), (-2, 2)], G - 0.004, Z0 - 0.001, margin=0.02)
slab('gravel', M['gravelC'], rect(0.0, 0.02, 2.06, 1.86), G - 0.003, Z0 - 0.0004, margin=0.05)   # the walk round the château
slab('lawnInner', M['lawnC'], rect(0.0, 0.05, 1.98, 1.72), G - 0.003, Z0, margin=0.05)            # its lawns, under it
slab('parterreWalk', M['gravelC'], rect(-0.08, -0.86, 1.68, 0.25), G - 0.003, Z0 + 0.0003, margin=0.05)   # one gravel bed: never two overlapping
for k, (cx, cy, w, h) in enumerate(((-0.62, -0.86, 0.5, 0.2), (-0.08, -0.86, 0.36, 0.2), (0.46, -0.86, 0.5, 0.2))):
    slab(f'parterre{k}', M['lawnC'], rect(cx + (0.08 if k == 1 else 0.0), cy, w - 0.02, h - 0.03), G - 0.003, Z0 + 0.0006, margin=0.05)
slab('cosson', M['cosson'], [(-2.0, -1.26), (2.0, -1.26), (2.0, -1.08), (-2.0, -1.08)], G - 0.003, Z0 - 0.0005, margin=0.03)
for k, y in enumerate((-1.275, -1.065)):
    slab(f'cossonBank{k}', M['tuffeauShade'], [(-2.0, y - 0.012), (2.0, y - 0.012), (2.0, y + 0.012), (-2.0, y + 0.012)], G - 0.003, Z0 + 0.002, margin=0.03)

# ------------------------------------------------------------------ the château: stone walls, slate roofs and cones, stone chimneys and lanterns
STONE, SHADE, SLATE = range(3)
src = import_chateau()
me = src.data
vs = [v.co for v in me.vertices]
xs, ys, zs = [v.x for v in vs], [v.y for v in vs], [v.z for v in vs]
cx, cy, zmin, zmax = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs), max(zs)
reach = max(math.hypot(v.x - cx, v.y - cy) for v in vs)
K = 1.18 / reach
me.transform(Matrix.Translation((0, 0, Z0 - 0.0005)) @ Matrix.Scale(K, 4) @ Matrix.Translation((-cx, -cy, -zmin)))
H = (zmax - zmin) * K
for m in (M['tuffeau'], M['tuffeauShade'], M['slateC'], M['chGlass'], M['chDoor']):
    me.materials.append(m)
ROOFS_FROM = 0.42           # roofs and cones start above this share of the height
for p in me.polygons:
    if p.material_index in (3, 4):
        continue
    nz = p.normal.z
    h = (p.center.z - Z0) / H
    if abs(nz) < 0.2:
        p.material_index = STONE
    elif nz > 0.2 and h > ROOFS_FROM and nz < 0.97:
        p.material_index = SLATE
    else:
        p.material_index = SHADE
print('CHATEAU', 'height', round(H, 3), 'scale', round(K, 5), 'faces', len(me.polygons))

# ------------------------------------------------------------------ the forest of the park behind and beside, clear of the château and its front
trees = []
for k in range(16000):
    x, y = rng.uniform(-1.5, 1.5), rng.uniform(-1.0, 1.5)
    r = math.hypot(x, y)
    if r > 1.42 or (abs(x) < 1.08 and y < 0.98) or y < -0.95:
        continue
    s = rng.uniform(0.016, 0.024)
    trees.append(((x, y, Z0 + s * 0.9), s, 0.9))
blob_cloud('parkForest', M['forest'], trees)
for k, (x, y, shirt) in enumerate(((-0.35, -0.95, 'red'), (0.1, -0.98, 'blue'), (0.5, -0.96, 'yellow'), (-0.75, -0.9, 'green'), (0.85, -0.92, 'red'))):
    person(f'p{k}', x, y, rng.random() * 6, shirt, z=Z0, scale=0.8)

# the whole layout turned so the front faces the camera squarely
R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('chambord')
