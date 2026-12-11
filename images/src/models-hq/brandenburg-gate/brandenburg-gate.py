# The Brandenburg Gate in the high-quality look (hq.py): Berlin's sandstone gate, its twelve Doric
# columns making five passages under the entablature and the attic, the copper-green Quadriga on top,
# the two guardhouses with their colonnades and green roofs reaching forward on Pariser Platz (the
# gate itself is the model in _sources/brandenburg-gate/, Res1n, CC BY 4.0, given the diorama's
# sandstone and copper, its hollows shaded so the columns stand out); Pariser Platz in front, paved in
# grey granite slabs with a paler band down the axis and its two lawns with their round fountains; the Platz des 18. März behind, paved too, the Tiergarten's lawns and trees
# beyond, a ring of grass round it all, and people.
# Run: blender -b --factory-startup -P brandenburg-gate.py -- brandenburg-gate-1024.png 1024 brandenburg-gate.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1791)


def cavity(mat, distance, low):
    """Darkens a material in its hollows by ambient occlusion, so the pale stone keeps its detail."""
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


def slabs(name, c1, c2, joint, size, rough=0.75):
    """Square granite slabs laid in rows (Object space, on the ground's plane), two tones and dark joints."""
    mat = material(name, c1, rough, bump=0.08, bump_scale=300)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    br = n.new('ShaderNodeTexBrick')
    br.offset = 0.5
    br.inputs['Color1'].default_value = lin(c1)
    br.inputs['Color2'].default_value = lin(c2)
    br.inputs['Mortar'].default_value = lin(joint)
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = size * 0.07
    br.inputs['Brick Width'].default_value = size
    br.inputs['Row Height'].default_value = size
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], br.inputs['Vector'])
    l.new(br.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.invert = True
    bump.inputs['Strength'].default_value = 0.5
    bump.inputs['Distance'].default_value = 0.001
    l.new(br.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return mat


M['sandstoneBG'] = cavity(material('sandstoneBG', '#e0cfa8', 0.65, vary='#cfbd95', vary_scale=24, bump=0.15, bump_scale=160), 0.03, 0.45)
M['copperBG'] = material('copperBG', '#5f9f86', 0.5, vary='#4d8a72', vary_scale=18, bump=0.1, bump_scale=200, metallic=0.2)
M['granite'] = slabs('pariserGranite', '#8f8d88', '#7f7d78', '#5d5b57', 0.075)
M['graniteLight'] = slabs('pariserAxis', '#b6b2aa', '#a9a59d', '#7d7a74', 0.075)
M['kerb'] = material('kerbBG', '#c9c5bc', 0.7)
M['lawnBG'] = material('lawnBG', '#5fae3c', 0.85, vary='#53a034', vary_scale=20, bump=0.15, bump_scale=300)
M['asphaltBG'] = material('asphaltBG', '#55575b', 0.85, vary='#4c4e52', vary_scale=30)
bpy.data.objects['turf'].data.materials[0] = M['lawnBG']

# ------------------------------------------------------------------ Pariser Platz, in front (-y)
GY0 = 0.135                     # the gate's front, between the guardhouses
slab('platz', M['granite'], [(-1.42, -1.6), (1.42, -1.6), (1.42, -0.62), (0.63, -0.62), (0.63, GY0 + 0.02), (-0.63, GY0 + 0.02), (-0.63, -0.62), (-1.42, -0.62)],
     G - 0.004, G + 0.004, margin=0.14)
slab('platzAxis', M['graniteLight'], rect(0.0, -0.75, 0.42, 1.8), G - 0.004, G + 0.0055, margin=0.14)
for sx in (-1, 1):
    cx, cy = sx * 0.62, -0.9
    slab(f'kerb{sx}', M['kerb'], rect(cx, cy, 0.5, 0.3), G - 0.004, G + 0.0085, margin=0.1)
    slab(f'lawn{sx}', M['lawnBG'], rect(cx, cy, 0.44, 0.24), G - 0.004, G + 0.011, margin=0.12)
    annulus(f'fountainRim{sx}', M['kerb'], 0.07, 0.055, G + 0.008, G + 0.02, segs=40, center=(cx, cy))
    cylinder(f'fountainWater{sx}', M['water'], 0.056, 0.016, (cx, cy, G + 0.002), segs=40)
    cylinder(f'fountainJet{sx}', M['kerb'], 0.01, 0.026, (cx, cy, G + 0.012), segs=12, r2=0.005)

# ------------------------------------------------------------------ the Platz des 18. März and the Tiergarten behind (+y)
slab('westPlatz', M['granite'], rect(0.0, 0.73, 2.9, 0.36), G - 0.004, G + 0.004, margin=0.14)
slab('road', M['asphaltBG'], rect(0.0, 1.17, 0.5, 0.55), G - 0.004, G + 0.003, margin=0.1)
for k in range(10):
    x = -1.15 + k * 0.255
    if abs(x) < 0.35:
        continue
    y = 1.02 + 0.08 * (k % 2)
    if math.hypot(x, y) + 0.12 < PLINTH_R - 0.05:
        tree(f'tiergarten{k}', x, y, h=0.24, r=0.1)
for k, x in enumerate((-0.55, -0.32, 0.32, 0.55)):
    tree(f'tiergartenFront{k}', x, 1.28 - 0.06 * (k % 2), h=0.2, r=0.08)

# ------------------------------------------------------------------ the gate
SCALE = 0.9
src = import_model('brandenburg-gate', 'gate')
if src is not None:
    me = src.data
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    zs = [v.co.z for v in me.vertices]
    me.transform(Matrix.Translation((0, 0, G + 0.004)) @ Matrix.Scale(SCALE, 4) @ Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs))))
    zmax = G + 0.004 + (max(zs) - min(zs)) * SCALE
    me.materials.clear()
    me.materials.append(M['sandstoneBG'])
    me.materials.append(M['copperBG'])
    for p in me.polygons:
        c = p.center
        quadriga = c.z > G + (zmax - G) * 0.88 and abs(c.x) < 0.3
        roof = p.normal.z > 0.35 and c.z > G + (zmax - G) * 0.4 and abs(c.x) > 0.62
        p.material_index = 1 if (quadriga or roof) else 0
        p.use_smooth = False

for k, (x, y, shirt) in enumerate(((-0.25, -0.5, 'red'), (0.05, -0.62, 'blue'), (0.12, -0.3, 'yellow'), (-0.1, -1.0, 'green'), (0.2, -1.25, 'red'),
                                   (-0.05, -0.15, 'blue'), (0.45, -0.68, 'yellow'), (-0.5, -0.7, 'white'), (0.3, -1.32, 'denim'), (-0.28, -1.2, 'red'))):
    person(f'p{k}', x, y, rng.random() * 6, shirt, z=G + 0.0055)

render('brandenburg-gate')
