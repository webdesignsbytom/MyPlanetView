# Hegra (Mada'in Salih) in the high-quality look (hq.py), laid out in metres: Qasr al-Farid, "the Lonely
# Castle", the Nabataean tomb carved into a single boulder of golden sandstone standing alone in the
# desert near AlUla: the rounded rock with its layers and weathered top, and its face cut flat and
# carved: four pilasters with their plain Nabataean capitals, the doorway with its own pilasters,
# lintel and pediment, the two bands of the cornice and the two stepped crowns at the top; the foot of
# the face left rough, never finished. Sand to the tile's edge with a few loose stones, the rope
# barrier in front and visitors for its size. The eagle over the door is sculpture and is left out.
# Run: blender -b --factory-startup -P hegra.py -- hegra-1024.png 1024 hegra.blend [samples]
import os, sys, random
from mathutils import noise
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='sand')
rng = random.Random(106)
M['hgRock'] = layered('hgRock', ['#cf9259', '#d89e66', '#c4874f', '#dca46b', '#c98d55'], scale=1.6, distortion=3.0, bump=0.6, bump_scale=22, detail=5.0)


def weathered_top(mat, colour, lo=0.5, hi=0.78):
    """Darkens the rock's upward-facing surfaces (the weathered top) by the slope, with a soft, uneven edge."""
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n['Principled BSDF']
    rock = bsdf.inputs['Base Color'].links[0].from_socket
    geo = n.new('ShaderNodeNewGeometry')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Normal'], sep.inputs['Vector'])
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 3.0
    l.new(geo.outputs['Position'], tex.inputs['Vector'])
    wob = n.new('ShaderNodeMath')
    wob.operation = 'MULTIPLY_ADD'
    l.new(tex.outputs['Fac'], wob.inputs[0])
    wob.inputs[1].default_value = 0.4
    l.new(sep.outputs['Z'], wob.inputs[2])
    mr = n.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = lo + 0.2
    mr.inputs['From Max'].default_value = hi + 0.2
    l.new(wob.outputs[0], mr.inputs['Value'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(mr.outputs['Result'], mix.inputs['Factor'])
    l.new(rock, mix.inputs[6])
    mix.inputs[7].default_value = lin(colour)
    l.new(mix.outputs[2], bsdf.inputs['Base Color'])


weathered_top(M['hgRock'], '#a06e47')
M['hgFace'] = material('hgFace', '#dba571', 0.8, vary='#cd9562', vary_scale=14, bump=0.2, bump_scale=140)
M['hgShade'] = material('hgShade', '#c48d5b', 0.8, vary='#b67f4f', vary_scale=14, bump=0.2, bump_scale=140)
M['hgDark'] = material('hgDark', '#2b2120', 0.7)
M['hgSand'] = material('hgSand', '#e5c393', 0.9, vary='#d8b281', vary_scale=5, bump=0.25, bump_scale=300)
M['rope'] = material('rope', '#d8cbb0', 0.8)

S = 0.063               # metres to the tile's units
Z0 = G + 0.002
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the desert floor
def ground(x, y):
    r = math.hypot(x, y)
    taper = max(0.0, 1 - (r / 1.49) ** 10)
    rip = 0.004 * math.sin(38 * x + 9 * y + 3 * math.sin(4 * y)) + 0.006 * noise.noise(Vector((x * 2.5, y * 2.5, 0.3)))
    swell = 0.035 * max(0.0, noise.noise(Vector((x * 1.1 + 4.0, y * 1.1, 0.7))))
    return (rip + swell) * taper


terrain('sand', ground, [M['hgSand']], lambda z, nz, x, y: 0, rings=80, segs=240)

# ------------------------------------------------------------------ the boulder
FW, FTOP, FBOT = 7.0, 17.4, 2.6          # the carved face: half-width, the plate's top, the finished part's foot
YF = -9.6                                 # the face's plane
bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=80, radius=1.0)
RX, RY, RZ, CZ = 15.0, 13.5, 15.5, 8.6
for v in bm.verts:
    d = v.co.copy()
    n = 1.0 + 0.09 * noise.noise(d * 1.8 + Vector((3.0, 1.0, 0.0))) + 0.035 * noise.noise(d * 5.0) + 0.015 * noise.noise(d * 12.0)
    x, y, z = d.x * RX * n, d.y * RY * n, CZ + d.z * RZ * n
    if z > 17.0:                                       # a flatter, lumpier top
        z = 17.0 + (z - 17.0) * 0.8
    if z > FTOP + 0.6:                                 # cut back behind the stepped crowns
        y = max(y, YF + 1.6 - 0.9 * max(0.0, abs(x) - FW - 0.3))
    else:                                              # the face, the rock round it bulging forward
        rough = 0.25 * noise.noise(Vector((x * 0.6, z * 0.6, 2.0))) if z < FBOT + 0.4 else 0.0
        y = max(y, YF - 0.55 * max(0.0, abs(x) - (FW + 0.6)) + rough)
    z = max(z, -0.6)
    v.co = P(x, y, z)
finish('rock', bm, M['hgRock'], smooth_all=True)

# ------------------------------------------------------------------ the carved face
face, shade = bmesh.new(), bmesh.new()
WIN = []


def box(b, x0, y0, x1, y1, z0, z1):
    pts = [(min(x0, x1), min(y0, y1)), (max(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (min(x0, x1), max(y0, y1))]
    add_prism(b, [b.verts.new(P(x, y, z0)) for x, y in pts], [b.verts.new(P(x, y, z1)) for x, y in pts])


Y = YF - 0.05
box(face, -FW, Y - 0.15, FW, YF + 0.6, FBOT, FTOP)                           # the smoothed plate
box(shade, -FW - 0.25, Y - 0.55, FW + 0.25, YF + 0.6, FTOP, FTOP + 0.7)       # the cornice's two bands
box(face, -FW - 0.1, Y - 0.35, FW + 0.1, YF + 0.6, FTOP - 1.3, FTOP - 0.9)
for side in (-1, 1):                                                          # the two stepped crowns
    for k in range(5):
        x_in = side * 0.55
        x_edge = side * (FW - k * 1.25)
        box(face, min(x_edge, x_in), Y - 0.3, max(x_edge, x_in), YF + 0.6, FTOP + 0.7 + k * 0.85, FTOP + 0.7 + (k + 1) * 0.85)
for x in (-6.0, -2.4, 2.4, 6.0):                                              # the four pilasters
    box(face, x - 0.55, Y - 0.45, x + 0.55, YF + 0.6, FBOT + 0.6, FTOP - 1.7)
    box(shade, x - 0.85, Y - 0.6, x + 0.85, YF + 0.6, FTOP - 1.7, FTOP - 1.3)    # the plain capitals
    box(shade, x - 0.7, Y - 0.55, x + 0.7, YF + 0.6, FTOP - 2.1, FTOP - 1.7)
# the doorway: its pilasters, lintel and pediment
DW, DH = 1.5, 4.4
box(shade, -DW - 0.6, Y - 0.3, DW + 0.6, YF + 0.6, FBOT + 0.6, FBOT + 0.9)
for x in (-DW - 0.35, DW + 0.35):
    box(face, x - 0.3, Y - 0.35, x + 0.3, YF + 0.6, FBOT + 0.6, FBOT + 0.6 + DH + 0.6)
box(shade, -DW - 0.9, Y - 0.5, DW + 0.9, YF + 0.6, FBOT + DH + 1.2, FBOT + DH + 1.6)
tri = [(-DW - 1.0, FBOT + DH + 1.6), (DW + 1.0, FBOT + DH + 1.6), (0.0, FBOT + DH + 3.0)]
add_prism(face, [face.verts.new(P(u, Y - 0.45, z)) for u, z in tri], [face.verts.new(P(u, YF + 0.6, z)) for u, z in tri])
q = P(0.0, Y - 0.16, FBOT + 0.6)
WIN.append((q.x, q.y, q.z, 2 * DW * S, DH * S, (0, -1), 'rect'))
finish('face', face, M['hgFace'], smooth_sides=False)
finish('faceShade', shade, M['hgShade'], smooth_sides=False)
windows('doorway', M['hgDark'], WIN, depth=0.3 * S)

# ------------------------------------------------------------------ loose stones, the rope barrier, visitors
STONES = []
for k in range(28):
    a, r = rng.uniform(0, 2 * math.pi), rng.uniform(17.5, RC - 1.5)
    x, y = r * math.cos(a), r * math.sin(a)
    q = P(x, y, -0.1)
    q.z += ground(q.x, q.y)
    STONES.append(((q.x, q.y, q.z), rng.uniform(0.2, 0.6) * S, rng.uniform(0.55, 0.8)))
for k in range(4):                                                            # a few bigger rocks off to the sides
    a = rng.uniform(math.radians(10), math.radians(170))
    r = rng.uniform(18.5, RC - 2.6)
    x, y = r * math.cos(a), r * math.sin(a)
    q = P(x, y, 0.2)
    STONES.append(((q.x, q.y, q.z), rng.uniform(1.0, 1.8) * S, 0.7))
blob_cloud('stones', M['hgRock'], STONES, subdivisions=2)
POSTS = [(-11.0 + 2.2 * k, -14.6) for k in range(11)]
for k, (x, y) in enumerate(POSTS):
    q = P(x, y, 0.0)
    cylinder(f'post{k}', M['trunk'], 0.12 * S, 1.0 * S, (q.x, q.y, q.z), segs=8)
    if k:
        a, b = P(POSTS[k - 1][0], POSTS[k - 1][1], 0.85), P(x, y, 0.85)
        mid = (a + b) / 2 - Vector((0, 0, 0.12 * S))
        bar(f'ropeA{k}', M['rope'], a, mid, 0.07 * S)
        bar(f'ropeB{k}', M['rope'], mid, b, 0.07 * S)

SC = 1.75 * S / 0.075 * 1.5
for k, (x, y) in enumerate(((-5.0, -17.4), (-3.9, -17.0), (4.2, -18.2), (8.6, -16.6), (-9.5, -19.0), (1.0, -20.0))):
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, math.radians(90 + rng.uniform(-30, 30)), rng.choice(('white', 'red', 'blue', 'yellow', 'denim')), scale=SC, z=q.z + ground(q.x, q.y))

R = Matrix.Rotation(math.radians(-15.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('hegra')
