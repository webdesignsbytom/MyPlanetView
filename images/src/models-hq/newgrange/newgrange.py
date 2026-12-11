# Newgrange in the Boyne Valley in the high-quality look (hq.py), laid out in metres (the mound drawn a
# little smaller and taller, to fit): the great round passage tomb, its front faced with the white quartz
# wall dotted with dark granite cobbles, lower round the back, and the grassy dome above; the ring of big
# grey kerbstones at its foot; the doorway with its stone lintel and the roof-box over it that lets in
# the midwinter sunrise, and the Entrance Stone lying across in front, carved with spirals; a few of the
# Great Circle's standing stones; the gravel path, the meadow, trees behind, and visitors.
# Run: blender -b --factory-startup -P newgrange.py -- newgrange-1024.png 1024 newgrange.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(3200)
S = 0.038                # metres to the tile's units
CY = 4.0                # the mound's middle, moved back
RC = 1.48 / S

M['ngField'] = material('ngField', '#4f8f36', 0.9, vary='#5d9a3a', vary_scale=9, bump=0.3, bump_scale=500)
M['ngMound'] = banded(material('ngMound', '#78c24f', 0.85, vary='#86cc5c', vary_scale=5, bump=0.1, bump_scale=300), 'X', 1.0 / (6.0 * S), strength=0.15, profile='SIN')
M['ngKerb'] = cavity(material('ngKerb', '#8d8f8c', 0.85, vary='#777a78', vary_scale=9, bump=0.5, bump_scale=120), 0.03, 0.55)
M['ngStone'] = material('ngStone', '#9a9993', 0.85, vary='#82817c', vary_scale=8, bump=0.6, bump_scale=110)
M['ngPath'] = material('ngPath', '#d9cdb4', 0.9, vary='#c9bb9e', vary_scale=60, bump=0.3, bump_scale=600)
M['ngGroove'] = material('ngGroove', '#55575a', 0.9)
bpy.data.objects['turf'].data.materials[0] = M['ngField']


def quartz():
    """The front wall's white quartz, set with dark rounded granite cobbles."""
    mat = material('ngQuartz', '#efeeea', 0.6, vary='#e2e1dc', vary_scale=60, bump=0.0)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    vor = n.new('ShaderNodeTexVoronoi')
    vor.inputs['Scale'].default_value = 1.0 / (0.5 * S)
    l.new(coord.outputs['Object'], vor.inputs['Vector'])
    bw = n.new('ShaderNodeRGBToBW')
    l.new(vor.outputs['Color'], bw.inputs['Color'])
    gt = n.new('ShaderNodeMath')
    gt.operation = 'GREATER_THAN'
    gt.inputs[1].default_value = 0.45
    l.new(bw.outputs['Val'], gt.inputs[0])
    near = n.new('ShaderNodeMath')
    near.operation = 'LESS_THAN'
    near.inputs[1].default_value = 0.36
    l.new(vor.outputs['Distance'], near.inputs[0])
    both = n.new('ShaderNodeMath')
    both.operation = 'MULTIPLY'
    l.new(gt.outputs[0], both.inputs[0])
    l.new(near.outputs[0], both.inputs[1])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(both.outputs[0], mix.inputs['Factor'])
    l.new(bsdf.inputs['Base Color'].links[0].from_socket, mix.inputs['A'])
    mix.inputs['B'].default_value = lin('#77797c')
    l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.5
    bump.inputs['Distance'].default_value = 0.002
    l.new(vor.outputs['Distance'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return cavity(mat, 0.02, 0.6)


M['ngQuartz'] = quartz()


def P(x, y, z):
    return Vector((x * S, (y - CY) * S, G + z * S))


BEFORE = set(bpy.data.objects)
TF = -math.pi / 2       # the front's direction from the middle


def ang(t):
    return (t - TF + math.pi) % (2 * math.pi) - math.pi


def RM(t):
    """The mound's radius at angle t: flattened a little at the entrance."""
    return 30.0 - 2.2 * math.exp(-(ang(t) / 0.32) ** 2)


def HW(t):
    """The wall's height: the quartz front, lower round the back."""
    a = abs(ang(t))
    return 1.3 + 4.4 * (1.0 - sst(1.25, 1.95, a))


HTOP = 15.5
NT, NR = 200, 22


def mound_z(t, f):
    return HW(t) + (HTOP - HW(t)) * (1.0 - f ** 2) ** 0.85


# the grassy dome, its edge a little in from the wall's face
bm = bmesh.new()
rings = []
for i in range(NR + 1):
    f = i / NR
    rings.append([bm.verts.new(P((RM(2 * math.pi * j / NT) - 0.25) * f * math.cos(2 * math.pi * j / NT),
                                 CY + (RM(2 * math.pi * j / NT) - 0.25) * f * math.sin(2 * math.pi * j / NT), mound_z(2 * math.pi * j / NT, f))) for j in range(NT)])
for a, b in zip(rings, rings[1:]):
    for j in range(NT):
        i = (j + 1) % NT
        bm.faces.new((a[j], a[i], b[i], b[j]))
finish('mound', bm, M['ngMound'], smooth_all=True)
# the wall: white quartz in front, from the ground up to the dome's edge, leaning in a little
bm = bmesh.new()
lo = [bm.verts.new(P(RM(2 * math.pi * j / NT) * math.cos(2 * math.pi * j / NT), CY + RM(2 * math.pi * j / NT) * math.sin(2 * math.pi * j / NT), -0.2)) for j in range(NT)]
hi = [bm.verts.new(P((RM(2 * math.pi * j / NT) - 0.3) * math.cos(2 * math.pi * j / NT), CY + (RM(2 * math.pi * j / NT) - 0.3) * math.sin(2 * math.pi * j / NT), HW(2 * math.pi * j / NT) + 0.05)) for j in range(NT)]
for j in range(NT):
    i = (j + 1) % NT
    bm.faces.new((lo[j], lo[i], hi[i], hi[j]))
finish('wall', bm, M['ngQuartz'], smooth_all=True)

# the kerbstones round its foot
KERB = bmesh.new()
n = 0
t = TF + 0.07
while t < TF + 2 * math.pi - 0.07:
    L = rng.uniform(2.6, 3.4)
    r = RM(t) + 0.55
    c = P(r * math.cos(t), CY + r * math.sin(t), 0.35)
    m = Matrix.Translation(c) @ Matrix.Rotation(t + math.pi / 2 + rng.uniform(-0.05, 0.05), 4, 'Z') @ Matrix.Diagonal((L / 2 * S, 0.55 * S, rng.uniform(0.75, 0.95) * S, 1))
    bmesh.ops.create_icosphere(KERB, subdivisions=2, radius=1.0, matrix=m)
    t += (L + 0.25) / r
    n += 1
finish('kerbstones', KERB, M['ngKerb'], smooth_all=True)

# the doorway, the roof-box over it, the Entrance Stone with its spirals
YW = CY - RM(TF)                     # the wall's face in front
DARK = []
for x in (-1.05, 1.05):
    box(f'jamb{x}', M['ngStone'], P(x, YW - 0.25, 1.0), (0.7 * S, 0.7 * S, 2.3 * S), bevel=0.004)
box('lintel', M['ngStone'], P(0.0, YW - 0.3, 2.3), (3.0 * S, 0.8 * S, 0.5 * S), bevel=0.004)
box('roofBoxLintel', M['ngStone'], P(0.0, YW - 0.3, 3.45), (3.2 * S, 0.8 * S, 0.5 * S), bevel=0.004)
for x in (-0.95, 0.95):
    box(f'roofBoxSide{x}', M['ngStone'], P(x, YW - 0.28, 2.9), (0.5 * S, 0.7 * S, 0.65 * S), bevel=0.003)
q = P(0.0, YW - 0.62, -0.1)
DARK.append((q.x, q.y, q.z, 1.35 * S, 2.15 * S, (0.0, -1.0), 'rect'))
q = P(0.0, YW - 0.66, 2.57)
DARK.append((q.x, q.y, q.z, 1.3 * S, 0.6 * S, (0.0, -1.0), 'rect'))
windows('doorway', M['shadow'], DARK, depth=0.08 * S)
YE = YW - 2.0
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0, matrix=Matrix.Translation(P(0.0, YE, 0.55)) @ Matrix.Diagonal((1.75 * S, 0.62 * S, 0.75 * S, 1)))
finish('entranceStone', bm, M['ngKerb'], smooth_all=True)
for k, (cx, turn) in enumerate(((-0.95, 1), (-0.35, -1), (0.55, 1), (1.15, -1))):
    pts = []
    for s in range(60):
        a = s / 59 * 4.6 * math.pi
        rr = 0.06 + 0.32 * s / 59
        x, z = cx + turn * rr * math.cos(a), 0.6 + rr * math.sin(a) * 0.9
        y = YE - 0.62 * math.sqrt(max(0.0, 1.0 - ((x / 1.75) ** 2 + ((z - 0.55) / 0.75) ** 2))) - 0.02
        pts.append(P(x, y, z))
    tube(f'spiral{k}', M['ngGroove'], pts, 0.045 * S)
for k in range(5):                                                   # the wooden steps over it
    box(f'step{k}', M['wood'], P(1.9, YE + 0.6 - 0.45 * k, 0.15 + 0.3 * (4 - k) / 4 * 3), (1.1 * S, 0.42 * S, 0.12 * S), bevel=0.002)

# the Great Circle's standing stones, the path, the trees behind, the visitors
for k, (a, h) in enumerate(((-1.0, 3.6), (-1.2, 3.1), (-1.96, 3.4), (-2.16, 2.9), (-0.76, 2.6), (-2.4, 2.4))):
    r = 34.5
    x, y = r * math.cos(a), CY + r * math.sin(a)
    if math.hypot(x, y) > RC - 2.0:
        continue
    st = box(f'standing{k}', M['ngStone'], P(x, y, h / 2 - 0.3), (2.1 * S, 1.3 * S, (h + 0.6) * S), rot_z=a + rng.uniform(-0.3, 0.3), bevel=0.012)
    st.rotation_euler = (rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06), 0.0)
    subsurf(st, 1)
slab('path', M['ngPath'], [(x * S, (y - CY) * S) for x, y in ((-2.2, YE - 1.0), (2.2, YE - 1.0), (4.0, -60.0), (-4.0, -60.0))], G - 0.003, G + 0.002)
RING = []
for j in range(121):
    t = TF - 1.75 + 3.5 * j / 120
    RING.append(((RM(t) + 1.6) * math.cos(t), CY + (RM(t) + 1.6) * math.sin(t)))
for j in range(120, -1, -1):
    t = TF - 1.75 + 3.5 * j / 120
    RING.append(((RM(t) + 3.6) * math.cos(t), CY + (RM(t) + 3.6) * math.sin(t)))
slab('walk', M['ngPath'], [(x * S, (y - CY) * S) for x, y in RING], G - 0.003, G + 0.0022)
slab('forecourt', M['ngPath'], [(x * S, (y - CY) * S) for x, y in ((-5.5, YW - 0.9), (5.5, YW - 0.9), (5.5, YE - 2.0), (-5.5, YE - 2.0))], G - 0.003, G + 0.0021)
CROWNS = []
for k in range(0):
    a = rng.uniform(0.35, math.pi - 0.35)
    r = rng.uniform(33.0, 37.0)
    x, y = r * math.cos(a), CY + r * math.sin(a)
    if math.hypot(x, y) > RC - 3.0:
        continue
    h = rng.uniform(7.0, 10.0)
    cylinder(f'trunk{k}', M['trunk'], 0.3 * S, h * 0.6 * S, P(x, y, 0.0), segs=8, r2=0.2 * S)
    for j in range(8):
        b = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0.0, 2.2)
        CROWNS.append((P(x + d * math.cos(b), y + d * math.sin(b), h * 0.65 + rng.uniform(0.3, 3.0)).to_tuple(), rng.uniform(1.6, 2.4) * S, 0.85))
blob_cloud('trees', M['leaf'], CROWNS)
SC = 1.75 * S / 0.075 * 1.5
k = 0
for _ in range(200):
    if rng.random() < 0.6:
        x, y = rng.uniform(-3.0, 3.0), rng.uniform(-45.0, YE - 7.0)
    else:
        t = TF + rng.uniform(-1.6, 1.6)
        rr = RM(t) + rng.uniform(2.0, 3.2)
        x, y = rr * math.cos(t), CY + rr * math.sin(t)
        if abs(x) < 4.0:
            continue
    if math.hypot(x, y - CY) > RC - 3.0:
        continue
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.0015)
    k += 1
    if k >= 14:
        break

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('newgrange')
