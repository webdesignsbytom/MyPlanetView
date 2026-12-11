# The Ishtar Gate at Babylon in the high-quality look (hq.py), laid out in metres (drawn nearer
# together): the gate of blue glazed brick as it stands rebuilt at Babylon, its two towers either side of
# the round-arched passage, every face in courses of deep blue glaze crossed by bands of yellow with
# white rosettes, the yellow rim round the arch, the stepped Babylonian battlements along every top;
# the blue wing walls either side; the Processional Way paved in brick between its own blue walls; the
# excavated mud-brick walls of the city behind, date palms round about, and visitors. The bulls,
# dragons and lions moulded in the glazed brick are sculpture and are left out.
# Run: blender -b --factory-startup -P babylon.py -- babylon-1024.png 1024 babylon.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='sand')
rng = random.Random(575)


def brick_mat(name, c1, c2, mortar, bw, rh, rough=0.35, coat=0.0):
    """Courses of bricks on every wall (Object space: along x + y, courses up z)."""
    mat = material(name, c1, rough, coat=coat)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    tc = [x for x in n if x.bl_idname == 'ShaderNodeTexCoord'][0]
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Object'], sep.inputs['Vector'])
    add = n.new('ShaderNodeMath')
    add.operation = 'ADD'
    l.new(sep.outputs['X'], add.inputs[0])
    l.new(sep.outputs['Y'], add.inputs[1])
    comb = n.new('ShaderNodeCombineXYZ')
    l.new(add.outputs['Value'], comb.inputs['X'])
    l.new(sep.outputs['Z'], comb.inputs['Y'])
    br = n.new('ShaderNodeTexBrick')
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Brick Width'].default_value = bw
    br.inputs['Row Height'].default_value = rh
    br.inputs['Mortar Size'].default_value = rh * 0.12
    br.inputs['Color1'].default_value = lin(c1)
    br.inputs['Color2'].default_value = lin(c2)
    br.inputs['Mortar'].default_value = lin(mortar)
    l.new(comb.outputs['Vector'], br.inputs['Vector'])
    l.new(br.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.25
    bump.inputs['Distance'].default_value = 0.001
    l.new(br.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return mat


S = 0.05                # metres to the tile's units
CX0, CY0 = 0.0, -4.0
RC = (PLINTH_R - 0.006) / S
M['igSand'] = material('igSand', '#dcc493', 0.9, vary='#cfb27c', vary_scale=5, bump=0.2, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['igSand']
M['igBlue'] = brick_mat('igBlue', '#1f4f9f', '#2a5fb2', '#173c74', 0.4 * S, 0.14 * S, rough=0.22, coat=0.4)
M['igYellow'] = brick_mat('igYellow', '#dba53b', '#e4b44a', '#a97c2a', 0.4 * S, 0.14 * S, rough=0.25, coat=0.4)
M['igMud'] = brick_mat('igMud', '#bf9c6c', '#b39060', '#9f7f55', 0.4 * S, 0.14 * S, rough=0.9)
M['igWay'] = masonry('igWay', '#b48d62', '#8f6e4b', scale=70.0, vary='#a98257')
M['igRosette'] = material('igRosette', '#f3ecd9', 0.35, coat=0.3)
M['igPalm'] = material('igPalm', '#5f8a3a', 0.8, vary='#4f7a30', vary_scale=14, bump=0.3, bump_scale=90)


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


BEFORE = set(bpy.data.objects)
BLUE, YEL, MUD, WHITE, YELC = (bmesh.new() for _ in range(5))
DARK = []


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def spec(lst, x, y, z, w, h, nx, ny, shape):
    q = P(x, y, z)
    lst.append((q.x, q.y, q.z, w * S, h * S, (nx, ny), shape))


def disc(bm, x, y, z, nx, ny, r, depth, segs=14):
    q = P(x, y, z)
    rot = Vector((nx, ny, 0)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r * S, radius2=r * S, depth=depth * S, matrix=Matrix.Translation(q) @ rot)


def rosette(x, y, z, nx, ny):
    disc(WHITE, x, y, z, nx, ny, 0.34, 0.12)
    disc(YELC, x + nx * 0.07, y + ny * 0.07, z, nx, ny, 0.14, 0.08)


def band(axis, c, a0, a1, nrm, zc, hgt=0.9):
    """A band of yellow glaze with white rosettes across a face (the face along `axis` at c, facing nrm)."""
    t = 0.14
    if axis == 'x':
        box3(YEL, a0, c + min(0.0, nrm * t), a1, c + max(0.0, nrm * t), zc - hgt / 2, zc + hgt / 2)
    else:
        box3(YEL, c + min(0.0, nrm * t), a0, c + max(0.0, nrm * t), a1, zc - hgt / 2, zc + hgt / 2)
    n = max(1, int((a1 - a0) / 0.95))
    for i in range(n):
        a = a0 + (a1 - a0) * (i + 0.5) / n
        x, y = (a, c + nrm * t) if axis == 'x' else (c + nrm * t, a)
        nx, ny = (0.0, nrm) if axis == 'x' else (nrm, 0.0)
        rosette(x, y, zc, nx, ny)


def merlons(x0, y0, x1, y1, z, pitch=2.1):
    """Stepped Babylonian battlements round the top of a block (x0..x1, y0..y1) at height z."""
    def row(a0, a1, along, c, t):
        n = max(1, int((a1 - a0) / pitch))
        for i in range(n):
            a = a0 + (a1 - a0) * (i + 0.5) / n
            for k, w in enumerate((1.5, 1.0, 0.5)):
                z0 = z + 0.62 * k
                if along == 'x':
                    box3(BLUE, a - w / 2, c - t / 2, a + w / 2, c + t / 2, z0, z0 + 0.64)
                else:
                    box3(BLUE, c - t / 2, a - w / 2, c + t / 2, a + w / 2, z0, z0 + 0.64)
    t = 0.8
    row(x0, x1, 'x', y0 + t / 2, t)
    row(x0, x1, 'x', y1 - t / 2, t)
    row(y0 + 1.2, y1 - 1.2, 'y', x0 + t / 2, t)
    row(y0 + 1.2, y1 - 1.2, 'y', x1 - t / 2, t)


def block(x0, y0, x1, y1, z1, bands, faces='nsew', cornice=True):
    """A block of blue glazed brick on a buff footing, bands of rosettes round it, a cornice and battlements."""
    box3(BLUE, x0, y0, x1, y1, -0.2, z1 - 0.3)
    box3(MUD, x0 - 0.15, y0 - 0.15, x1 + 0.15, y1 + 0.15, -0.2, 0.7)
    for zc in bands:
        if 's' in faces:
            band('x', y0, x0, x1, -1.0, zc)
        if 'n' in faces:
            band('x', y1, x0, x1, 1.0, zc)
        if 'w' in faces:
            band('y', x0, y0, y1, -1.0, zc)
        if 'e' in faces:
            band('y', x1, y0, y1, 1.0, zc)
    if cornice:
        box3(YEL, x0 - 0.2, y0 - 0.2, x1 + 0.2, y1 + 0.2, z1 - 0.7, z1 - 0.15)
        box3(BLUE, x0 - 0.3, y0 - 0.3, x1 + 0.3, y1 + 0.3, z1 - 0.15, z1 + 0.05)
    merlons(x0 - 0.3, y0 - 0.3, x1 + 0.3, y1 + 0.3, z1)


# ------------------------------------------------------------------ the gate
TZ, CZ = 19.0, 15.5
for sx in (-1, 1):                                                               # its towers
    xa, xb = sorted((sx * 5.0, sx * 11.0))
    block(xa, -3.0, xb, 10.0, TZ, (4.6, 9.6, 14.6), faces='swen')
block(-5.0, 0.0, 5.0, 10.0, CZ, (13.0,), faces='sn')                             # between them, the arch
spec(YEL_SPEC := [], 0.0, 0.0, 0.0, 6.8, 12.0, 0.0, -1.0, 'round')
windows('archRim', M['igYellow'], YEL_SPEC, depth=0.3 * S)
spec(DARK, 0.0, 0.0, 0.0, 5.2, 11.0, 0.0, -1.0, 'round')
for k in range(13):                                                              # rosettes round the arch
    a = math.pi * k / 12
    rosette(3.05 * math.cos(a), -0.16, 8.4 + 3.05 * math.sin(a), 0.0, -1.0)
for z in (1.2, 2.6, 4.0, 5.4, 6.8):
    for sx in (-1, 1):
        rosette(sx * 3.05, -0.16, z + 0.4, 0.0, -1.0)
box3(MUD, -2.6, -0.5, 2.6, 10.5, -0.2, 0.05)                                     # the passage's floor

# ------------------------------------------------------------------ the wing walls and the Processional Way
for sx in (-1, 1):
    xa, xb = sorted((sx * 11.0, sx * 25.0))
    block(xa, 1.0, xb, 7.0, 12.0, (3.8, 8.2), faces='s' + ('w' if sx < 0 else 'e'))
WY0 = -27.0
for sx in (-1, 1):
    xa, xb = sorted((sx * 8.4, sx * 9.8))
    block(xa, WY0, xb, -3.0, 7.5, (2.6, 5.4), faces='swe')
pts = [P(x, y, 0)[:2] for x, y in ((-8.4, WY0 - 8.0), (8.4, WY0 - 8.0), (8.4, -0.5), (-8.4, -0.5))]
slab('way', M['igWay'], clip_to_plinth(pts, 0.05), G - 0.004, G + 0.0025, margin=0.05)

# ------------------------------------------------------------------ the excavated city behind, the palms
RUINS = [(-24.0, 12.0, -14.0, 20.0), (-12.0, 14.0, -3.0, 22.0), (3.0, 13.0, 12.0, 19.0), (15.0, 11.0, 24.0, 19.0), (-20.0, 23.0, -8.0, 29.0), (6.0, 22.0, 16.0, 28.0)]
for x0, y0, x1, y1 in RUINS:
    for (ax, ay, bx, by) in ((x0, y0, x1, y0 + 1.2), (x0, y1 - 1.2, x1, y1), (x0, y0, x0 + 1.2, y1), (x1 - 1.2, y0, x1, y1)):
        n = max(1, int(max(bx - ax, by - ay) / 2.5))
        for i in range(n):
            h = rng.uniform(0.9, 3.4)
            if bx - ax > by - ay:
                a0, a1 = ax + (bx - ax) * i / n, ax + (bx - ax) * (i + 1) / n
                if rad((a0 + a1) / 2, ay) < RC - 2.0:
                    box3(MUD, a0, ay, a1, by, -0.2, h)
            else:
                a0, a1 = ay + (by - ay) * i / n, ay + (by - ay) * (i + 1) / n
                if rad(ax, (a0 + a1) / 2) < RC - 2.0:
                    box3(MUD, ax, a0, bx, a1, -0.2, h)
FRONDBM = bmesh.new()
PALMS = []
for _ in range(4000):
    x, y = rng.uniform(-RC, RC) + CX0, rng.uniform(-RC, RC) + CY0
    if rad(x, y) > RC - 5.5 or len(PALMS) > 34:
        continue
    if abs(x) < 30.0 and -18.0 < y < 9.0 or abs(x) < 13.0 and y < 0.0:
        continue
    if any(x0 - 1.5 < x < x1 + 1.5 and y0 - 1.5 < y < y1 + 1.5 for x0, y0, x1, y1 in RUINS):
        continue
    if any(math.hypot(x - a, y - b) < 4.2 for a, b in PALMS):
        continue
    PALMS.append((x, y))
for x, y in PALMS:
    h = rng.uniform(8.0, 12.0)
    lean = (rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8))
    q0, q1 = P(x, y, -0.2), P(x + lean[0], y + lean[1], h)
    bar(f'palm{x:.1f}{y:.1f}', M['trunk'], q0, q1, 0.5 * S)
    for j in range(12):
        a = 2 * math.pi * j / 12 + rng.uniform(-0.2, 0.2)
        up = rng.uniform(-0.2, 0.5)
        ln = rng.uniform(3.4, 4.3)
        d = Vector((math.cos(a), math.sin(a), 0.0))
        side = Vector((-math.sin(a), math.cos(a), 0.0))
        mid = q1 + d * ln * 0.5 * S + Vector((0, 0, (0.8 + up) * S))
        tip = q1 + d * ln * S + Vector((0, 0, (-1.0 + up * 2.0) * S))
        vs = [FRONDBM.verts.new(v) for v in (q1, mid - side * 0.55 * S, tip, mid + side * 0.55 * S)]
        FRONDBM.faces.new(vs)
    bmesh.ops.create_cone(FRONDBM, cap_ends=True, segments=8, radius1=0.6 * S, radius2=0.22 * S, depth=1.0 * S, matrix=Matrix.Translation(q1))
finish('fronds', FRONDBM, M['igPalm'], smooth_sides=False)
SC = 1.75 * S / 0.075 * 1.5
for k in range(12):
    x, y = rng.uniform(-6.5, 6.5), rng.uniform(WY0 + 2.0, -3.5)
    if rad(x, y) > RC - 3.0:
        continue
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.0025)

for bm, name, mat in ((BLUE, 'blueGlaze', 'igBlue'), (YEL, 'yellowGlaze', 'igYellow'), (MUD, 'mudBrick', 'igMud'), (WHITE, 'rosettes', 'igRosette'), (YELC, 'rosetteHearts', 'igYellow')):
    finish(name, bm, M[mat], smooth_sides=False)
windows('openings', M['shadow'], DARK, depth=0.6 * S)

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('babylon')
