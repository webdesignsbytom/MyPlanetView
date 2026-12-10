# Trakai Island Castle in the high-quality look (hq.py), laid out in metres (drawn closer together, to
# fit), in Lake Galvė, the lake's water to the edge: the red-brick Gothic castle on its island, grey
# fieldstone below and brick above; the outer bailey's curtain walls under their tiled covers, its
# round towers under tiled cones, the gate tower and the long buildings along its walls; across the
# moat the ducal palace round its little courtyard under steep red roofs, its tall keep before it; the
# wooden footbridge on its piles from the shore, the shore's trees, a yacht on the lake, and visitors.
# Run: blender -b --factory-startup -P trakai.py -- trakai-1024.png 1024 trakai.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1409)
S = 0.0175                      # scene units per metre


def ashlar(name, base, mortar, vary, w, h, rough=0.82):
    """Coursed ashlar on every face: blocks w x h metres, laid on x and z on the faces turned to y, on
    y and z on those turned to x, and as paving on the tops."""
    mat = material(name, base, rough, vary=vary, vary_scale=12)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    coord = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    cols, facs = [], []
    for a, b in (('X', 'Z'), ('Y', 'Z'), ('X', 'Y')):
        comb = n.new('ShaderNodeCombineXYZ')
        l.new(sep.outputs[a], comb.inputs['X'])
        l.new(sep.outputs[b], comb.inputs['Y'])
        br = n.new('ShaderNodeTexBrick')
        br.inputs['Color1'].default_value = (1, 1, 1, 1)
        br.inputs['Color2'].default_value = (0.86, 0.85, 0.83, 1)
        br.inputs['Mortar'].default_value = lin(mortar)
        br.inputs['Scale'].default_value = 1.0
        br.inputs['Mortar Size'].default_value = 0.07 * S
        br.inputs['Brick Width'].default_value = w * S
        br.inputs['Row Height'].default_value = h * S
        l.new(comb.outputs['Vector'], br.inputs['Vector'])
        cols.append(br.outputs['Color'])
        facs.append(br.outputs['Fac'])
    nsep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Normal'], nsep.inputs['Vector'])           # the object's own normal, as the blocks are laid in its space
    pick = []
    for axis in ('X', 'Z'):
        ab = n.new('ShaderNodeMath')
        ab.operation = 'ABSOLUTE'
        l.new(nsep.outputs[axis], ab.inputs[0])
        gt = n.new('ShaderNodeMath')
        gt.operation = 'GREATER_THAN'
        gt.inputs[1].default_value = 0.5
        l.new(ab.outputs[0], gt.inputs[0])
        pick.append(gt.outputs[0])

    def choose(kind, outs):
        m1 = n.new('ShaderNodeMix')
        m1.data_type = kind
        l.new(pick[0], m1.inputs['Factor'])
        key = 'A' if kind == 'RGBA' else 2
        sa, sb = (m1.inputs['A'], m1.inputs['B']) if kind == 'RGBA' else (m1.inputs[2], m1.inputs[3])
        l.new(outs[0], sa)
        l.new(outs[1], sb)
        m2 = n.new('ShaderNodeMix')
        m2.data_type = kind
        l.new(pick[1], m2.inputs['Factor'])
        ta, tb = (m2.inputs['A'], m2.inputs['B']) if kind == 'RGBA' else (m2.inputs[2], m2.inputs[3])
        l.new(m1.outputs['Result'] if kind == 'RGBA' else m1.outputs[0], ta)
        l.new(outs[2], tb)
        return m2.outputs['Result'] if kind == 'RGBA' else m2.outputs[0]

    colour = choose('RGBA', cols)
    fac = choose('FLOAT', facs)
    mul = n.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    src = bsdf.inputs['Base Color'].links[0].from_socket
    l.new(src, mul.inputs['A'])
    l.new(colour, mul.inputs['B'])
    l.new(mul.outputs['Result'], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.invert = True
    bump.inputs['Strength'].default_value = 0.55
    bump.inputs['Distance'].default_value = 0.0015
    l.new(fac, bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


M['brick'] = ashlar('trakaiBrick', '#a5482d', '#b88d74', '#8f3d26', 0.9, 0.35)
M['field'] = ashlar('fieldstone', '#8e8a82', '#6c6861', '#a39e95', 1.1, 0.7)
M['tiles'] = material('trakaiTiles', '#b5543a', 0.8, vary='#9e4630', vary_scale=40, bump=0.5, bump_scale=400)
M['dark'] = material('slitDark', '#2a2420', 0.8)
M['galve'] = material('lakeGalve', '#4d84a0', 0.06, vary='#5a91ad', vary_scale=5, coat=0.7)
M['isle'] = material('islandGrass', '#76a04c', 0.9, vary='#86ad58', vary_scale=30, bump=0.3, bump_scale=600)
M['planks'] = material('bridgePlanks', '#8a6a4c', 0.8, vary='#7a5c40', vary_scale=60, bump=0.4, bump_scale=900)
bpy.data.objects['turf'].data.materials[0] = M['galve']           # the lake to the edge
BEFORE = set(bpy.data.objects)
Z0 = G + 0.004
XO, YO = 14.0, -8.0               # the plan's middle
RC = (PLINTH_R - 0.006) / S
IZ = 1.2                          # the island's top above the water


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def Q(x, y):
    q = P(x, y, 0.0)
    return (q.x, q.y)


def W(x, y, z, w, h, normal, shape):
    q = P(x, y, z)
    return (q.x, q.y, q.z, w * S, h * S, normal, shape)


def chaikin(pts, n=3):
    for _ in range(n):
        out = []
        for a, b in zip(pts, pts[1:] + pts[:1]):
            out += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        pts = out
    return pts


def seg(bm, x0, y0, x1, y1, t, z0, z1, off=0.0):
    """A wall from (x0, y0) to (x1, y1), t thick, its middle `off` to the left of that line."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    c = [(x0 + nx * (off + s * t / 2), y0 + ny * (off + s * t / 2)) for s in (-1, 1)] + [(x1 + nx * (off + s * t / 2), y1 + ny * (off + s * t / 2)) for s in (1, -1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in c], [bm.verts.new(P(x, y, z1)) for x, y in c])


def seg_roof(bm, x0, y0, x1, y1, t, z, rise, off=0.0, over=0.6):
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    tri = lambda x, y: [P(x + nx * (off - t / 2 - over), y + ny * (off - t / 2 - over), z), P(x + nx * (off + t / 2 + over), y + ny * (off + t / 2 + over), z), P(x + nx * off, y + ny * off, z + rise)]
    add_prism(bm, [bm.verts.new(p) for p in tri(x0, y0)], [bm.verts.new(p) for p in tri(x1, y1)])


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def hip(bm, x0, x1, y0, y1, z, rise, over=0.6):
    x0, x1, y0, y1 = x0 - over, x1 + over, y0 - over, y1 + over
    if x1 - x0 >= y1 - y0:
        h = (y1 - y0) / 2
        r = [P(x0 + h, (y0 + y1) / 2, z + rise), P(x1 - h, (y0 + y1) / 2, z + rise)]
    else:
        h = (x1 - x0) / 2
        r = [P((x0 + x1) / 2, y0 + h, z + rise), P((x0 + x1) / 2, y1 - h, z + rise)]
    b = [bm.verts.new(P(x, y, z)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    a, c = bm.verts.new(r[0]), bm.verts.new(r[1])
    if x1 - x0 >= y1 - y0:
        faces = [(b[0], b[1], c, a), (b[2], b[3], a, c), (b[3], b[0], a), (b[1], b[2], c), list(reversed(b))]
    else:
        faces = [(b[1], b[2], c, a), (b[3], b[0], a, c), (b[0], b[1], a), (b[2], b[3], c), list(reversed(b))]
    for f in faces:
        bm.faces.new(f)


def round_tower(name, x, y, r, h):
    cylinder(name + 'Base', M['field'], r * S, (IZ + 4.0) * S, P(x, y, 0.0), segs=32)
    cylinder(name, M['brick'], r * S, (h - 4.0) * S, P(x, y, IZ + 4.0), segs=32)
    lathe(name + 'Cone', M['tiles'], [(0.0, 0.0), ((r + 0.8) * S, 0.0), ((r + 0.8) * S, 0.25 * S), (0.0, 8.5 * S)], P(x, y, IZ + h), segs=32)
    for k in range(3):
        a = math.radians(-120.0 - 40.0 * k)
        WINS.append(W(x + r * math.cos(a), y + r * math.sin(a), IZ + h * (0.38 + 0.2 * k), 0.5, 1.6, (math.cos(a), math.sin(a)), 'rect'))


brick, field, tiles = bmesh.new(), bmesh.new(), bmesh.new()
WINS, GOTH = [], []

# ------------------------------------------------------------------ the island, the moat, the shore
ISLE = chaikin([(-52.0, -54.0), (0.0, -60.0), (50.0, -58.0), (54.0, -10.0), (48.0, 20.0), (36.0, 42.0), (32.0, 70.0), (0.0, 76.0), (-34.0, 70.0), (-38.0, 42.0), (-48.0, 22.0), (-54.0, -10.0)])
slab('islandEdge', M['field'], [Q(x, y) for x, y in ISLE], Z0, Z0 + (IZ - 0.25) * S, margin=0.01)
slab('island', M['isle'], [Q(x * 0.985, y * 0.985 + 0.2) for x, y in ISLE], Z0 + (IZ - 0.25) * S, Z0 + IZ * S, margin=0.01)
slab('moat', M['galve'], [Q(-30.0, 19.0), Q(28.0, 18.0), Q(28.0, 24.0), Q(-30.0, 25.0)], Z0 + (IZ + 0.01) * S, Z0 + (IZ + 0.06) * S, margin=0.01)
SHORE = [(-300.0, -300.0), (-72.0, -90.0), (-75.0, -50.0), (-82.0, -24.0), (-80.0, -2.0), (-74.0, 26.0), (-70.0, 60.0), (-300.0, 300.0)]
slab('shore', M['isle'], [Q(x, y) for x, y in SHORE], Z0, Z0 + 1.6 * S, margin=0.01)

# ------------------------------------------------------------------ the outer bailey
A, B, C, D = (-40.0, -42.0), (38.0, -46.0), (36.0, 12.0), (-36.0, 14.0)
for (x0, y0), (x1, y1), h in ((A, B, 10.0), (B, C, 10.0), (C, D, 8.0), (D, A, 10.0)):
    seg(field, x0, y0, x1, y1, 2.2, 0.0, IZ + 3.6)
    seg(brick, x0, y0, x1, y1, 2.0, IZ + 3.6, IZ + h)
    seg_roof(tiles, x0, y0, x1, y1, 2.0, IZ + h, 2.4, over=0.5)
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / L, -(x1 - x0) / L                              # outward
    for k in range(int(L // 7.0)):
        f = (k + 0.5) / int(L // 7.0)
        WINS.append(W(x0 + (x1 - x0) * f + nx * 1.0, y0 + (y1 - y0) * f + ny * 1.0, IZ + h - 3.6, 0.45, 1.5, (nx, ny), 'rect'))
# the long buildings inside the east and south walls
for (x0, y0), (x1, y1), off in (((38.0, -40.0), (36.0, 8.0), 5.5), ((-30.0, -42.4), (30.0, -45.4), 5.5)):
    seg(field, x0, y0, x1, y1, 9.0, 0.0, IZ + 3.0, off=off)
    seg(brick, x0, y0, x1, y1, 9.0, IZ + 3.0, IZ + 9.5, off=off)
    seg_roof(tiles, x0, y0, x1, y1, 9.0, IZ + 9.5, 6.0, off=off, over=0.6)
round_tower('towerSW', *A, 6.0, 17.0)
round_tower('towerSE', *B, 6.0, 17.0)
round_tower('towerNE', *C, 5.0, 15.0)
# the gate tower in the west wall, where the bridge comes in
GX, GY = -38.0, -14.0
mbox(field, GX - 5.0, GX + 4.0, GY - 4.5, GY + 4.5, 0.0, IZ + 4.0)
mbox(brick, GX - 4.8, GX + 3.8, GY - 4.3, GY + 4.3, IZ + 4.0, IZ + 17.0)
hip(tiles, GX - 4.8, GX + 3.8, GY - 4.3, GY + 4.3, IZ + 17.0, 6.0)
GOTH.append(W(GX - 5.0, GY, IZ, 3.0, 4.6, (-1, 0), 'pointed'))
for z in (IZ + 8.0, IZ + 12.0):
    WINS.append(W(GX - 4.8, GY, z, 0.6, 1.8, (-1, 0), 'rect'))
    WINS.append(W(GX, GY - 4.3, z, 0.6, 1.8, (0, -1), 'rect'))
round_tower('towerNW', *D, 4.6, 14.0)

# ------------------------------------------------------------------ the ducal palace and its keep
PX0, PX1, PY0, PY1, PH = -24.0, 22.0, 26.0, 62.0, 15.0
for x0, x1, y0, y1, along_x in ((PX0, PX1, PY0, PY0 + 8.5, True), (PX0, PX1, PY1 - 8.5, PY1, True), (PX0, PX0 + 8.5, PY0 + 8.5, PY1 - 8.5, False), (PX1 - 8.5, PX1, PY0 + 8.5, PY1 - 8.5, False)):
    e = 0.1 if along_x else 0.0
    mbox(field, x0, x1, y0 + 0.02 - e, y1 - 0.02 + e, 0.0, IZ + 4.0)
    mbox(brick, x0 + 0.1, x1 - 0.1, y0 + e, y1 - e, IZ + 4.0, IZ + PH)
    if along_x:
        seg_roof(tiles, x0, (y0 + y1) / 2, x1, (y0 + y1) / 2, y1 - y0 - 0.2, IZ + PH, 8.5, over=0.6)
    else:
        seg_roof(tiles, (x0 + x1) / 2, y0, (x0 + x1) / 2, y1, x1 - x0 - 0.2, IZ + PH, 8.5, over=0.6)
for x in [PX0 + 3.0 + 4.0 * i for i in range(11)]:
    if not (-7.0 < x < 7.0):
        for z in (IZ + 5.5, IZ + 10.0):
            GOTH.append(W(x, PY0, z, 1.4, 2.8, (0, -1), 'pointed'))
for y in [PY0 + 3.0 + 4.0 * i for i in range(9)]:
    for z in (IZ + 5.5, IZ + 10.0):
        GOTH.append(W(PX0, y, z, 1.4, 2.8, (-1, 0), 'pointed'))
KX0, KX1, KY0, KY1, KH = -5.5, 5.5, 18.5, 30.0, 30.0
mbox(field, KX0, KX1, KY0, KY1, 0.0, IZ + 5.0)
mbox(brick, KX0 + 0.1, KX1 - 0.1, KY0 + 0.1, KY1 - 0.1, IZ + 5.0, IZ + KH)
hip(tiles, KX0 + 0.1, KX1 - 0.1, KY0 + 0.1, KY1 - 0.1, IZ + KH, 9.0)
GOTH.append(W(0.0, KY0, IZ, 3.0, 5.0, (0, -1), 'pointed'))
for z in (IZ + 9.0, IZ + 15.0, IZ + 21.0, IZ + 26.0):
    WINS.append(W(0.0, KY0 + 0.1, z, 0.9, 2.2 if z < IZ + 25.0 else 1.4, (0, -1), 'pointed'))
    WINS.append(W(KX0 + 0.1, (KY0 + KY1) / 2, z, 0.9, 2.2 if z < IZ + 25.0 else 1.4, (-1, 0), 'pointed'))

finish('brick', brick, M['brick'], smooth_sides=False)
finish('fieldstone', field, M['field'], smooth_sides=False)
finish('roofs', tiles, M['tiles'], smooth_sides=False)
windows('slits', M['dark'], WINS, depth=0.005)
windows('gothicWindows', M['dark'], GOTH, depth=0.005)

# ------------------------------------------------------------------ the footbridge, the drawbridge
wood = bmesh.new()
BX0, BX1, BY, BZ = -81.0, -52.0, -14.0, 2.4
mbox(wood, BX0, GX - 5.0, BY - 2.0, BY + 2.0, BZ - 0.35, BZ)
for x in [BX0 + 2.0 + 5.0 * i for i in range(9)]:
    if x < BX1 + 2.0:
        for s in (-1, 1):
            q = P(x, BY + s * 2.0, -0.4)
            bmesh.ops.create_cone(wood, cap_ends=True, segments=8, radius1=0.25 * S, radius2=0.25 * S, depth=(BZ + 1.4) * S, matrix=Matrix.Translation(q + Vector((0, 0, (BZ + 1.4) * S / 2))))
for s in (-1, 1):
    mbox(wood, BX0, GX - 5.0, BY + s * 2.0 - 0.12, BY + s * 2.0 + 0.12, BZ + 0.9, BZ + 1.1)
mbox(wood, -2.0, 2.0, 12.0, KY0, IZ + 0.4, IZ + 0.8)
finish('bridge', wood, M['planks'], smooth_sides=False)

# ------------------------------------------------------------------ a yacht
YX, YY, YH = -60.0, -54.0, math.radians(-18.0)
ym = Matrix.Translation(P(YX, YY, 0.0)) @ Matrix.Rotation(YH, 4, 'Z') @ Matrix.Scale(1.3, 4)
lathe('hull', M['white'], [(0.0, -0.4 * S), (0.85 * S, -0.3 * S), (1.2 * S, 0.3 * S), (1.15 * S, 0.75 * S), (0.0, 0.75 * S)], (0, 0, 0), segs=24, matrix=ym, sx=3.4)
cylinder('mast', M['white'], 0.1 * S, 10.5 * S, (0, 0, 0), segs=8, matrix=ym @ Matrix.Translation((0.6 * S, 0, 0.7 * S)))
sail = bmesh.new()
for tri in (((0.75, 1.6), (0.75, 10.6), (-2.9, 1.7)), ((1.0, 1.4), (0.85, 9.6), (3.9, 1.0))):
    front = [sail.verts.new(Vector((x * S, -0.03 * S, z * S))) for x, z in tri]
    back = [sail.verts.new(Vector((x * S, 0.03 * S, z * S))) for x, z in tri]
    add_prism(sail, front, back)
bmesh.ops.transform(sail, matrix=ym, verts=sail.verts)
finish('sails', sail, M['white'], smooth_sides=False)

# ------------------------------------------------------------------ trees, visitors
for k in range(26):
    x, y = rng.uniform(-150.0, -84.0), rng.uniform(-90.0, 80.0)
    if math.hypot(x + XO, y + YO) < RC - 6.0 and abs(y - BY) > 6.0:
        q = P(x, y, 1.6)
        tree(f'shoreTree{k}', q.x, q.y, rng.uniform(10.0, 14.0) * S, rng.uniform(3.8, 5.2) * S, 'leaf' if k % 3 else 'leafDark', z=q.z)
for k, (x, y) in enumerate(((44.0, 30.0), (40.0, 52.0), (-40.0, 50.0), (24.0, 68.0), (-28.0, 66.0))):
    q = P(x, y, IZ)
    tree(f'isleTree{k}', q.x, q.y, 11.0 * S, 4.4 * S, 'leaf' if k % 2 else 'leafDark', z=q.z)
for k, (x, y, z, rot, shirt) in enumerate(((-74.0, -14.5, BZ, 0.0, 'red'), (-68.0, -13.2, BZ, 3.1, 'white'), (-60.0, -14.8, BZ, 0.1, 'blue'), (-86.0, -20.0, 1.6, 1.2, 'yellow'),
                                           (-10.0, -20.0, IZ, 0.6, 'green'), (6.0, -12.0, IZ, 2.4, 'white'), (14.0, -26.0, IZ, 4.0, 'denim'), (-20.0, -4.0, IZ, 1.4, 'red'),
                                           (0.0, 8.0, IZ, 1.6, 'yellow'), (-26.0, -32.0, IZ, 5.0, 'blue'))):
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('trakai')
