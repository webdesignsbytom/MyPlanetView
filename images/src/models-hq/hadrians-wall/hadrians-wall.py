# Hadrian's Wall in the high-quality look (hq.py), at its most famous stretch in Northumberland: the
# Roman wall riding the crest of the Whin Sill, up and down over the crags and through the nicks
# between them, Milecastle 39 in Castle Nick with its north and south gates, a turret's footings, the
# dark columned dolerite cliffs falling to the scree and Crag Lough, the worn line of the Wall Path on
# the gentle south side, drystone field walls, sheep, a few walkers and a small plantation by the lough.
# No tree in Sycamore Gap: it was felled in 2023.
# Run: blender -b --factory-startup -P hadrians-wall.py -- hadrians-wall-1024.png 1024 hadrians-wall.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(122)
S = 0.021                       # scene units per metre: the tile is 143 m across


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


M['wallStone'] = ashlar('wallStone', '#aaa190', '#7a7264', '#9b917e', 1.4, 0.6)
M['moor'] = material('moorGrass', '#7a9d48', 0.85, vary='#869f50', vary_scale=6, bump=0.2, bump_scale=300)
M['crag'] = banded(material('dolerite', '#57544f', 0.85, vary='#6d6962', vary_scale=4, bump=0.8, bump_scale=25), 'X', 140.0, strength=0.5)
M['scree'] = material('scree', '#7a766e', 0.9, vary='#8d887e', vary_scale=40, bump=0.45, bump_scale=200)
M['path'] = material('wallPath', '#958e60', 0.9, vary='#a29a6a', vary_scale=20, bump=0.1, bump_scale=200)
M['dryStone'] = material('dryStone', '#6f6c66', 0.9, vary='#85817a', vary_scale=60, bump=0.5, bump_scale=300)
M['fleece'] = material('fleece', '#ece8dc', 0.9, vary='#ddd7c7', vary_scale=40, bump=0.3, bump_scale=200)
M['sheepFace'] = material('sheepFace', '#2a2624', 0.7)
M['reed'] = material('reed', '#8a8f4a', 0.85, vary='#6f7a3a', vary_scale=20)
BEFORE = set(bpy.data.objects)
WATER = 1.6                     # the lough's level, metres above the base


def crest_y(X):
    return 4.0 + 5.0 * math.sin(X / 40.0) + 1.2 * math.sin(X / 13.0)


def smooth(a, b, t):
    t = min(1.0, max(0.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


BASE = 6.0                      # the south side's level, which the ridge sinks to at the tile's ends


def crest_h(X, dips=True):
    h = 17.0 + 2.5 * math.sin(X / 19.0 + 0.6) + 1.5 * math.sin(X / 8.0)
    if dips:
        h -= 7.0 * math.exp(-((X + 28.0) / 10.0) ** 2)     # Castle Nick, with the milecastle
        h -= 7.5 * math.exp(-((X - 4.0) / 7.5) ** 2)       # Sycamore Gap
    h += 3.0 * math.exp(-((X - 30.0) / 16.0) ** 2)         # Highshield Crags, over the lough
    return BASE + (h - BASE) * (1.0 - smooth(0.5, 0.9, abs(X) * S / PLINTH_R))


LX, LY, LA, LB = 28.0, crest_y(28.0) - 21.0, 30.0, 10.5      # Crag Lough, at the foot of Highshield Crags


def lough_e(X, Y):
    return math.hypot((X - LX) / LA, (Y - LY) / LB)


def height_m(X, Y):
    """The ground's height in metres above the base."""
    H = crest_h(X)
    d = Y - crest_y(X)
    cols = 1.1 * math.sin(X * 0.9) * math.sin(X * 0.37 + 1.0) + 0.6 * math.sin(X * 2.3)   # the dolerite's columns
    foot = 2.5
    top = foot + min(3.0, 0.3 * (H - foot))
    if d >= 3.0:                                                         # the gentle south side
        Hs = H + (crest_h(X, dips=False) - 2.5 - H) * smooth(3.0, 30.0, d)     # the nicks fade out down the slope
        z = max(BASE - 0.5 + 1.0 * math.sin(X / 23.0) * math.cos(Y / 27.0), Hs - 0.3 * (d - 3.0) - 0.002 * (d - 3.0) ** 2)
    elif d >= -2.0:                                                      # the crest
        z = H - 0.25 * max(0.0, -d)
    elif d >= -7.0:                                                      # the crag
        t = (d + 7.0) / 5.0
        z = top + (H - 0.5 - top) * t ** 0.32 + cols * (1 - t) * t * 4.0 * (H - top) / 12.0
    elif d >= -11.0:                                                     # the scree
        z = foot + (top - foot) * ((d + 11.0) / 4.0) ** 1.4
    else:
        z = foot + 0.5 * math.sin(X / 15.0) * math.sin(Y / 12.0)
    e = lough_e(X, Y)
    if e < 1.1:
        z = 0.4 + (z - 0.4) * smooth(0.7, 1.1, e)
    r = math.hypot(X, Y) * S / PLINTH_R
    return z * (1.0 - smooth(0.88, 0.985, r))


def height(x, y):
    return height_m(x / S, y / S) * S


def wall_y(X):
    return crest_y(X) + 1.2


def pick(z, nz, x, y):
    X, Y = x / S, y / S
    d = Y - crest_y(X)
    if lough_e(X, Y) < 0.95:
        return 3
    if nz < 0.62:
        return 1
    if d < -2.0 and nz < 0.85 and d > -13.0:
        return 2
    dw = Y - wall_y(X)
    if 3.6 < dw < 6.0:
        return 4
    if d > -2.0 and d < 9.0:
        return 5
    return 0


terrain('ground', height, [M['grass'], M['crag'], M['scree'], M['scree'], M['path'], M['moor']], pick, rings=130, segs=420)

# the lough: still water at the crag's foot, reeds along its north shore
bm = bmesh.new()
ring = [bm.verts.new(((LX + LA * 1.05 * math.cos(a)) * S, (LY + LB * 1.05 * math.sin(a)) * S, G + WATER * S)) for a in (2 * math.pi * k / 96 for k in range(96))]
bm.faces.new(ring)
finish('lough', bm, M['water'], smooth_sides=False)
blobs = []
for k in range(60):
    a = rng.uniform(math.pi * 1.05, math.pi * 1.95)
    e = rng.uniform(0.86, 1.0)
    X, Y = LX + LA * e * math.cos(a), LY + LB * e * math.sin(a)
    blobs.append((Vector((X * S, Y * S, G + (WATER + 0.2) * S)), rng.uniform(0.6, 1.1) * S, 0.7))
blob_cloud('reeds', M['reed'], blobs, subdivisions=1)


# ------------------------------------------------------------------ the wall, the milecastle and the turret
def strip(name, mat, pts, width, rise, sink=0.7, cap=None, wobble=0.0):
    """A wall along a path of plan points (metres), standing on the ground; a turf cap on top if asked."""
    bm, cm = bmesh.new(), bmesh.new()
    rows, crows = [], []
    for i, (X, Y) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(tx, ty)
        nx, ny = -ty / ln, tx / ln
        hw = width / 2
        lx, ly, rx, ry = X + nx * hw, Y + ny * hw, X - nx * hw, Y - ny * hw
        hl, hr = height_m(lx, ly), height_m(rx, ry)
        base = min(hl, hr) - sink
        top = max(hl, hr) + rise + wobble * math.sin(X * 0.31 + Y * 0.17)
        rows.append([bm.verts.new(P) for P in ((lx * S, ly * S, G + base * S), (rx * S, ry * S, G + base * S), (rx * S, ry * S, G + top * S), (lx * S, ly * S, G + top * S))])
        if cap:
            cw = hw * 0.92
            clx, cly, crx, cry = X + nx * cw, Y + ny * cw, X - nx * cw, Y - ny * cw
            crows.append([cm.verts.new(P) for P in ((clx * S, cly * S, G + (top - 0.05) * S), (crx * S, cry * S, G + (top - 0.05) * S),
                                                  (crx * S, cry * S, G + (top + 0.22) * S), (clx * S, cly * S, G + (top + 0.22) * S))])
    for b_, rr in ((bm, rows), (cm, crows)):
        if not rr:
            continue
        for a, b in zip(rr, rr[1:]):
            for k in range(4):
                j = (k + 1) % 4
                b_.faces.new((a[k], a[j], b[j], b[k]))
        b_.faces.new(list(reversed(rr[0])))
        b_.faces.new(rr[-1])
    finish(name, bm, mat, smooth_sides=False)
    if cap:
        finish(name + 'Turf', cm, cap, smooth_sides=False)
    else:
        cm.free()


X_END = 72.0
GATE = (-29.4, -26.6)
runs = [[]]
X = -X_END
while X <= X_END:
    if GATE[0] < X < GATE[1]:
        if runs[-1]:
            runs.append([])
    elif math.hypot(X, wall_y(X)) * S < 1.4:
        runs[-1].append((X, wall_y(X)))
    X += 0.8
for k, run in enumerate(r for r in runs if len(r) > 1):
    strip(f'wall{k}', M['wallStone'], run, 2.6, 2.0, cap=M['moor'], wobble=0.35)

# Milecastle 39: its walls on the south side, rounded at the corners, the gates north and south
W0, W1 = -37.0, -19.0
def south(X, dy):
    return (X, wall_y(X) + dy)
west = [south(W0, 1.0), south(W0, 7.0), south(W0, 13.0), south(W0, 16.5), south(W0 + 1.2, 18.8), south(W0 + 3.5, 20.2), south(-29.8, 20.8)]
east = [south(-26.2, 20.8), south(W1 - 3.5, 20.2), south(W1 - 1.2, 18.8), south(W1, 16.5), south(W1, 13.0), south(W1, 7.0), south(W1, 1.0)]
strip('milecastleWest', M['wallStone'], west, 2.6, 1.3, cap=M['moor'], wobble=0.2)
strip('milecastleEast', M['wallStone'], east, 2.6, 1.3, cap=M['moor'], wobble=0.2)
bm = bmesh.new()
for X, Y in ((GATE[0] - 0.6, wall_y(GATE[0])), (GATE[1] + 0.6, wall_y(GATE[1])), (-29.8 - 0.5, wall_y(-29.8) + 20.8), (-26.2 + 0.5, wall_y(-26.2) + 20.8)):
    z = height_m(X, Y)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((X * S, Y * S, G + (z + 0.7) * S)) @ Matrix.Diagonal((1.4 * S, 3.0 * S, 3.0 * S, 1)))
for X0, X1, dy in ((-35.0, -30.5, 6.0), (-35.0, -30.5, 11.5), (-25.5, -21.0, 6.0), (-25.5, -21.0, 11.5)):   # the footings of its barracks
    for X, Y, w, l, rot in ((X0, 0, 0.9, 5.5, 0), (X1, 0, 0.9, 5.5, 0)):
        Yc = wall_y(X) + dy
        z = height_m(X, Yc)
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((X * S, Yc * S, G + (z + 0.15) * S)) @ Matrix.Diagonal((w * S, l * S, 0.9 * S, 1)))
    Xm = (X0 + X1) / 2
    for side in (-2.3, 2.3):
        Yc = wall_y(Xm) + dy + side
        z = height_m(Xm, Yc)
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((Xm * S, Yc * S, G + (z + 0.15) * S)) @ Matrix.Diagonal(((X1 - X0) * S, 0.9 * S, 0.9 * S, 1)))
finish('milecastleStones', bm, M['wallStone'], smooth_sides=False)

# the footings of a turret, set into the wall's south side
strip('turret', M['wallStone'], [south(41.5, 1.0), south(41.5, 5.4), south(47.5, 5.4), south(47.5, 1.0)], 1.1, 1.0, cap=M['moor'])

# drystone field walls on the south side
for k, pts in enumerate(([(-50.0, wall_y(-50.0) + 2.0), (-51.0, 22.0), (-49.0, 42.0)],
                         [(16.0, wall_y(16.0) + 2.0), (15.0, 25.0), (13.0, 45.0), (11.0, 70.0)],
                         [(-49.5, 38.0), (-20.0, 40.0), (13.5, 39.0)])):
    dense = []
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        n = max(2, int(math.hypot(xb - xa, yb - ya) / 1.5))
        dense += [(xa + (xb - xa) * t / n, ya + (yb - ya) * t / n) for t in range(n)]
    dense.append(pts[-1])
    dense = [(X, Y) for X, Y in dense if math.hypot(X, Y) * S < 1.43]
    strip(f'fieldWall{k}', M['dryStone'], dense, 0.8, 1.2, sink=0.3, wobble=0.15)

# ------------------------------------------------------------------ the plantation by the lough, a few trees, sheep and walkers
for k in range(30):
    X, Y = rng.uniform(50.0, 64.0), rng.uniform(LY - 14.0, LY + 4.0)
    if math.hypot(X, Y) * S > 1.33 or lough_e(X, Y) < 1.08:
        continue
    h = rng.uniform(9.0, 12.0)
    fir(f'fir{k}', X * S, Y * S, h=h * S, r=h * 0.24 * S, z=G + height_m(X, Y) * S - 0.3 * S)
for k, (X, Y) in enumerate(((30.0, 44.0), (-8.0, 55.0), (48.0, 26.0))):
    h = rng.uniform(8.0, 10.0)
    tree(f'tree{k}', X * S, Y * S, h=h * S, r=h * 0.4 * S, z=G + height_m(X, Y) * S - 0.2 * S)
sheep = 0
tries = 0
while sheep < 18 and tries < 2000:
    tries += 1
    X, Y = rng.uniform(-66.0, 66.0), rng.uniform(-66.0, 66.0)
    if math.hypot(X, Y) * S > 1.33 or lough_e(X, Y) < 1.15:
        continue
    d = Y - crest_y(X)
    if -15.0 < d < 8.0 or (W0 - 3 < X < W1 + 3 and d < 28.0):
        continue
    z = height_m(X, Y)
    a = rng.uniform(0, 2 * math.pi)
    m = Matrix.Translation((X * S, Y * S, G + (z + 0.55) * S)) @ Matrix.Rotation(a, 4, 'Z')
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=m @ Matrix.Diagonal((0.65 * S, 0.38 * S, 0.36 * S, 1)))
    finish(f'sheep{sheep}', bm, M['fleece'], smooth_all=True)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=m @ Matrix.Translation((0.7 * S, 0.0, 0.1 * S)) @ Matrix.Diagonal((0.22 * S, 0.15 * S, 0.17 * S, 1)))
    finish(f'sheepHead{sheep}', bm, M['sheepFace'], smooth_all=True)
    sheep += 1
for k, (X, shirt) in enumerate(((-6.0, 'red'), (-4.5, 'blue'), (30.0, 'yellow'), (-48.0, 'green'))):
    Y = wall_y(X) + 4.8
    a = math.atan2(wall_y(X + 1) - wall_y(X), 1.0) + (math.pi if k == 2 else 0.0)
    person(f'p{k}', X * S, Y * S, a, shirt, scale=1.75 * S / 0.075, z=G + height_m(X, Y) * S)

R = Matrix.Rotation(math.radians(28.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('hadrians-wall')
