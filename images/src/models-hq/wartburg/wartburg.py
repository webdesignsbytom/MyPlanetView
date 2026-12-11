# The Wartburg in the high-quality look (hq.py), laid out in metres: the castle along the narrow top of
# its hill above Eisenach (the hill kept low and the castle drawn large, so it stands in the tile's
# middle), its red rock under the walls, the road along the spur to the drawbridge at its north end
# with walkers on it, the gatehouse, the outer bailey's
# half-timbered Vogtei and Ritterhaus in white plaster and dark oak with the Elisabethengang along the
# wall, the inner gate, the square keep with its battlements, slate spire and gilded cross, the Neue
# Kemenate, the Romanesque Palas with its rows of arcaded windows, the south tower, the curtain walls on
# the rock, a ring of beech and spruce forest round the meadows below, and visitors in the courtyards.
# Run: blender -b --factory-startup -P wartburg.py -- wartburg-1024.png 1024 wartburg.blend [samples]
import os, sys, time
T0 = time.time()
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(2563)
S = 0.0168                      # scene units per metre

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

M['stone'] = ashlar('wartburgStone', '#c9b99c', '#b2a284', '#d4c5a9', 1.2, 0.5)
M['stoneOld'] = ashlar('wartburgRubble', '#b7a88c', '#a19276', '#c3b598', 0.9, 0.42)
M['plaster'] = material('plaster', '#f1ece0', 0.8, vary='#e8e2d4', vary_scale=20, bump=0.1, bump_scale=300)
M['oak'] = material('oakTimber', '#5d4129', 0.75, vary='#4e3521', vary_scale=60)
M['slateRoof'] = material('wartburgSlate', '#565b64', 0.55, vary='#4d525a', vary_scale=20, bump=0.25, bump_scale=500)
M['tileRoof'] = material('wartburgTiles', '#a5513b', 0.75, vary='#954733', vary_scale=60, bump=0.4, bump_scale=500)
M['dark'] = material('openingDark', '#2b2a2c', 0.85)
M['court'] = masonry('wartburgCourt', '#b9ad97', '#9f937e', scale=150, rough=0.85, vary='#aea28c')
M['forest'] = material('thuringianForest', '#3c6b34', 0.8, vary='#477a3c', vary_scale=40, bump=0.45, bump_scale=300)
M['forestDark'] = material('thuringianForestDark', '#2f5a2f', 0.8, vary='#386636', vary_scale=40, bump=0.45, bump_scale=300)
M['forestLight'] = material('thuringianForestLight', '#5a8a3e', 0.8, vary='#669646', vary_scale=40, bump=0.45, bump_scale=300)
M['hillGrass'] = material('wartburgMeadow', '#6f9a48', 0.92, vary='#638e40', vary_scale=25, bump=0.35, bump_scale=600)
M['rockFace'] = material('wartburgRock', '#8d6a55', 0.9, vary='#74574a', vary_scale=9, bump=0.6, bump_scale=45)
M['road'] = material('wartburgRoad', '#cbbfa6', 0.9, vary='#bdb097', vary_scale=40, bump=0.2, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['hillGrass']
BEFORE = set(bpy.data.objects)
HT = 16.0                                       # the hilltop, above the base (its hill kept low, so the castle stands in the tile's middle)
Z0 = G + 0.004
XO, YO = 8.0, 0.0
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def Q(x, y, z):
    return P(x, y, HT + z)


def qbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Q((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def qprism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(Q(x, y, z0)) for x, y in pts], [bm.verts.new(Q(x, y, z1)) for x, y in pts])


def gable(bm, x0, x1, y0, y1, z0, rise, along, over=0.5):
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    if along == 'x':
        ym = (y0 + y1) / 2
        f = [Q(xa, ya, z0), Q(xa, yb, z0), Q(xa, ym, z0 + rise)]
        b = [Q(xb, ya, z0), Q(xb, yb, z0), Q(xb, ym, z0 + rise)]
    else:
        xm = (x0 + x1) / 2
        f = [Q(xa, ya, z0), Q(xb, ya, z0), Q(xm, ya, z0 + rise)]
        b = [Q(xa, yb, z0), Q(xb, yb, z0), Q(xm, yb, z0 + rise)]
    add_prism(bm, [bm.verts.new(p) for p in f], [bm.verts.new(p) for p in b])


def gable_end(bm, x, y0, y1, z0, rise, xb=None):
    """The triangle of wall under a gable roof running along x, from x to xb."""
    xb = x + 0.3 if xb is None else xb
    ym = (y0 + y1) / 2
    add_prism(bm, [bm.verts.new(Q(x, y, z)) for y, z in ((y0, z0), (y1, z0), (ym, z0 + rise))],
              [bm.verts.new(Q(xb, y, z)) for y, z in ((y0, z0), (y1, z0), (ym, z0 + rise))])


def hip(name, mat, x0, x1, y0, y1, z0, rise, over=0.6):
    c = Q((x0 + x1) / 2, (y0 + y1) / 2, z0)
    return hip_roof(name, mat, c.x, c.y, c.z, (x1 - x0) * S, (y1 - y0) * S, rise * S, over=over * S)


def beam(bm, a, b, w=0.28):
    a, b = Vector(a), Vector(b)
    d = b - a
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Q(*((a + b) / 2))) @ rot @ Matrix.Diagonal((w * S, w * S, d.length * S, 1)))


def timber(bm, ax, ay, bx, by, n, z0, z1, storey=3.0, post=1.7, seed=0):
    """Half-timbering on a plastered wall from (ax, ay) to (bx, by), turned to n: posts, rails and braces."""
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    ox, oy = n[0] * 0.14, n[1] * 0.14
    k = max(2, round(L / post))
    lr = random.Random(seed)
    levels = [z0]
    while levels[-1] + storey < z1 - 0.5:
        levels.append(levels[-1] + storey)
    levels.append(z1)
    for i in range(k + 1):
        t = min(max(i * L / k, 0.14), L - 0.14)
        x, y = ax + ux * t + ox, ay + uy * t + oy
        beam(bm, (x, y, z0), (x, y, z1))
    for z in levels:
        zz = min(max(z, z0 + 0.14), z1 - 0.14)
        beam(bm, (ax + ox, ay + oy, zz), (bx + ox, by + oy, zz))
    for j in range(len(levels) - 1):
        za, zb = levels[j] + 0.14, levels[j + 1] - 0.14
        for i in range(k):
            if (i + j) % 3 != 0 and lr.random() > 0.25:
                continue
            ta, tb = i * L / k + 0.1, (i + 1) * L / k - 0.1
            if (i + j) % 2:
                ta, tb = tb, ta
            beam(bm, (ax + ux * ta + ox, ay + uy * ta + oy, za), (ax + ux * tb + ox, ay + uy * tb + oy, zb), w=0.24)


SPEC = []


def win(x, y, z, w, h, n, shape='rect'):
    q = Q(x, y, z)
    SPEC.append((q.x, q.y, q.z, w * S, h * S, n, shape))


def crenels(bm, x0, y0, x1, y1, z, t=0.7, h=1.2, w=1.0, gap=0.9):
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int((L + gap) // (w + gap)))
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    for i in range(n):
        c = (L - (n * w + (n - 1) * gap)) / 2 + w / 2 + i * (w + gap)
        mx, my = x0 + ux * c, y0 + uy * c
        pts = [(mx - ux * w / 2 - nx * t / 2, my - uy * w / 2 - ny * t / 2), (mx + ux * w / 2 - nx * t / 2, my + uy * w / 2 - ny * t / 2),
               (mx + ux * w / 2 + nx * t / 2, my + uy * w / 2 + ny * t / 2), (mx - ux * w / 2 + nx * t / 2, my - uy * w / 2 + ny * t / 2)]
        qprism(bm, pts, z, z + h)


# ------------------------------------------------------------------ the hill
A0, A1, RAD = -44.0, 34.0, 21.0                  # the ridge's top: a long rounded shape round this line


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def ridge_d(u, v):
    t = min(max(u, A0), A1)
    return math.hypot(u - t, v) - RAD


def ground_m(u, v):
    d = ridge_d(u, v) + 0.9 * math.sin(u * 0.13) * math.sin(v * 0.21 + 0.4)
    if d < 0.0:
        h = HT
    elif d < 5.0:
        h = HT - 7.0 * (d / 5.0) ** 1.2
    else:
        h = (HT - 7.0) * (1.0 - sst(5.0, 34.0, d))
    gx0 = A0 - RAD - 11.0                       # the spur the road follows to the drawbridge, a ditch before it
    if u < gx0 + 2.0:
        spur = (HT - 1.2 - 0.16 * (gx0 - u)) * math.exp(-(v / 9.0) ** 2)
        h = max(h, spur)
    r = math.hypot(u + XO, v + YO)
    return 0.4 + max(0.0, h - 0.4) * (1.0 - sst(RC - 10.0, RC - 0.6, r))


def ground(x, y):
    return ground_m(x / S - XO, y / S - YO) * S


def pick(z, nz, x, y):
    u, v = x / S - XO, y / S - YO
    d = ridge_d(u, v)
    if d < -0.5 and z / S > HT - 0.3:
        return 0
    if nz < 0.62 and z / S > HT - 16.0:
        return 2
    return 1


terrain('hill', ground, [M['court'], M['hillGrass'], M['rockFace']], pick, rings=150, segs=360)

# ------------------------------------------------------------------ the curtain walls on the rock
walls = bmesh.new()
outline = []
for k in range(48):                             # round the ridge's top, a metre inside its edge
    a = 2 * math.pi * k / 48
    c, s_ = math.cos(a), math.sin(a)
    cx = A1 if c > 0 else A0
    outline.append((cx + (RAD - 0.8) * c, (RAD - 0.8) * s_))
outline.sort(key=lambda p: math.atan2(p[1], p[0] - (A0 + A1) / 2))
for (ax, ay), (bx, by) in zip(outline, outline[1:] + outline[:1]):
    L = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / L, -(bx - ax) / L
    hw = 7.0 if ay < 0 and by < 0 else 9.0
    pts = [(ax, ay), (bx, by), (bx - nx * 1.4, by - ny * 1.4), (ax - nx * 1.4, ay - ny * 1.4)]
    bz = min(ground_m(ax, ay), ground_m(bx, by)) - HT - 8.0
    qprism(walls, pts, bz, hw)
    crenels(walls, ax - nx * 0.35, ay - ny * 0.35, bx - nx * 0.35, by - ny * 0.35, hw, t=0.7, h=1.1, w=0.9, gap=0.9)
finish('curtainWalls', walls, M['stoneOld'], smooth_sides=False)

# ------------------------------------------------------------------ the gatehouse and drawbridge (north end)
st = bmesh.new()
tiles, slates = bmesh.new(), bmesh.new()
GX = A0 - RAD + 1.0
qbox(st, GX - 2.0, GX + 9.0, -6.0, 6.0, -10.0, 17.0)
gable(tiles, GX - 2.0, GX + 9.0, -6.0, 6.0, 17.0, 6.0, 'x', over=0.6)
gable_end(st, GX - 2.0, -6.0, 6.0, 17.0, 6.0, xb=GX - 1.7)
win(GX - 2.0, 0.0, 0.0, 3.4, 5.0, (-1, 0), 'round')
for y in (-3.0, 3.0):
    win(GX - 2.0, y, 9.0, 1.1, 1.8, (-1, 0))
    win(GX - 2.0, y, 13.0, 1.1, 1.8, (-1, 0))
for x in (GX + 1.5, GX + 5.5):
    win(x, -6.0, 9.0, 1.1, 1.8, (0, -1))
    win(x, -6.0, 13.0, 1.1, 1.8, (0, -1))
db = bmesh.new()
bmesh.ops.create_cube(db, size=1.0, matrix=Matrix.Translation(Q(GX - 7.0, 0.0, -0.25)) @ Matrix.Diagonal((10.0 * S, 3.6 * S, 0.5 * S, 1)))
for y in (-1.8, 1.8):
    bmesh.ops.create_cube(db, size=1.0, matrix=Matrix.Translation(Q(GX - 7.0, y, 0.4)) @ Matrix.Diagonal((10.0 * S, 0.2 * S, 0.9 * S, 1)))
finish('drawbridge', db, M['oak'], smooth_sides=False)
rb = bmesh.new()                                # the road along the spur to the drawbridge
ROAD = []
u = GX - 12.0
while math.hypot(u + XO, 0.0) < RC - 3.0:
    ROAD.append((u, 0.6 * math.sin((GX - 12.0 - u) * 0.05)))
    u -= 2.0
prev = None
for (u, v) in ROAD:
    row = [rb.verts.new(P(u, v + dv, ground_m(u, v + dv) + 0.12)) for dv in (-1.9, 1.9)]
    if prev:
        rb.faces.new((prev[0], prev[1], row[1], row[0]))
    prev = row
finish('road', rb, M['road'], smooth_sides=False)
pier = bmesh.new()
qbox(pier, GX - 13.5, GX - 10.5, -2.2, 2.2, ground_m(GX - 12.0, 0.0) - HT - 1.0, -0.4)
finish('drawbridgePier', pier, M['stoneOld'], smooth_sides=False)

# ------------------------------------------------------------------ the outer bailey: Vogtei, Ritterhaus, Elisabethengang
pl, tb = bmesh.new(), bmesh.new()
# the Vogtei, on the south wall, its stone ground floor and timbered upper floors
VX0, VX1 = GX + 10.0, GX + 30.0
qbox(st, VX0, VX1, -19.4, -8.0, -0.3, 4.0)
qbox(pl, VX0, VX1, -19.4, -8.0, 4.0, 10.5)
gable(tiles, VX0, VX1, -19.4, -8.0, 10.5, 6.5, 'x', over=0.5)
gable_end(pl, VX0, -19.4, -8.0, 10.5, 6.5, xb=VX0 + 0.3)
timber(tb, VX0, -19.4, VX1, -19.4, (0, -1), 4.0, 10.5, seed=1)
timber(tb, VX0, -8.0, VX1, -8.0, (0, 1), 4.0, 10.5, seed=7)
timber(tb, VX0, -8.0, VX0, -19.4, (-1, 0), 4.0, 10.5, seed=2)
for x in (VX0 + 2.6, VX0 + 6.0, VX0 + 9.4, VX0 + 12.8, VX0 + 16.4):
    for z in (5.1, 8.1):
        win(x, -19.4, z, 0.9, 1.4, (0, -1))
for x in (VX0 + 3.0, VX0 + 8.0, VX0 + 13.0, VX0 + 17.0):
    win(x, -8.0, 1.0, 1.0, 1.8, (0, 1))
ob_ = bmesh.new()                               # the Nuremberg oriel on its timbered corbel
qbox(ob_, VX0 + 7.0, VX0 + 10.0, -21.0, -19.3, 4.6, 9.6)
finish('oriel', ob_, M['oak'], smooth_sides=False)
win(VX0 + 8.5, -21.0, 5.6, 1.8, 2.8, (0, -1))
# the Ritterhaus, on the north wall
RX0, RX1 = GX + 10.0, GX + 26.0
qbox(st, RX0, RX1, 8.5, 19.4, -0.3, 4.0)
qbox(pl, RX0, RX1, 8.5, 19.4, 4.0, 10.0)
gable(tiles, RX0, RX1, 8.5, 19.4, 10.0, 6.0, 'x', over=0.5)
gable_end(pl, RX0, 8.5, 19.4, 10.0, 6.0, xb=RX0 + 0.3)
timber(tb, RX0, 8.5, RX1, 8.5, (0, -1), 4.0, 10.0, seed=3)
timber(tb, RX0, 19.4, RX0, 8.5, (-1, 0), 4.0, 10.0, seed=4)
for x in (RX0 + 2.5, RX0 + 6.0, RX0 + 9.5, RX0 + 13.0):
    for z in (5.0, 8.0):
        win(x, 8.5, z, 0.9, 1.4, (0, -1))
    win(x, 8.5, 1.0, 1.0, 1.8, (0, -1))
# the Elisabethengang: a long timbered gallery along the south wall
EX0, EX1 = VX1 + 1.0, GX + 48.0
qbox(pl, EX0, EX1, -19.8, -16.0, 7.0, 11.5)
gable(tiles, EX0, EX1, -19.8, -16.0, 11.5, 2.6, 'x', over=0.4)
timber(tb, EX0, -19.8, EX1, -19.8, (0, -1), 7.0, 11.5, storey=4.5, post=1.5, seed=5)
timber(tb, EX0, -16.0, EX1, -16.0, (0, 1), 7.0, 11.5, storey=4.5, post=1.5, seed=6)
for k in range(int((EX1 - EX0) / 3.0)):
    win(EX0 + 1.5 + k * 3.0, -19.8, 8.6, 0.9, 1.3, (0, -1))
# the inner gate between the baileys
IX = GX + 50.0
qbox(st, IX, IX + 8.0, -19.0, 19.0, -0.3, 13.0)
gable(slates, IX, IX + 8.0, -19.0, 19.0, 13.0, 5.5, 'y', over=0.5)
win(IX, 2.0, 0.0, 3.4, 4.8, (-1, 0), 'round')
win(IX, -10.0, 6.0, 1.0, 1.8, (-1, 0))
win(IX, -14.0, 6.0, 1.0, 1.8, (-1, 0))
win(IX + 4.0, -19.0, 6.0, 1.0, 1.8, (0, -1))
win(IX + 4.0, -19.0, 9.5, 1.0, 1.8, (0, -1))

# ------------------------------------------------------------------ the inner bailey: keep, Neue Kemenate, Palas, south tower
KX0, KX1, KY0, KY1 = IX + 12.0, IX + 21.0, 5.0, 14.0
KH = 30.0
qbox(st, KX0, KX1, KY0, KY1, -0.3, KH)
qbox(st, KX0 - 0.6, KX1 + 0.6, KY0 - 0.6, KY1 + 0.6, KH - 1.2, KH + 1.4)       # the corbelled parapet
for (ax, ay, bx, by) in ((KX0 - 0.3, KY0 - 0.3, KX1 + 0.3, KY0 - 0.3), (KX1 + 0.3, KY0 - 0.3, KX1 + 0.3, KY1 + 0.3),
                         (KX1 + 0.3, KY1 + 0.3, KX0 - 0.3, KY1 + 0.3), (KX0 - 0.3, KY1 + 0.3, KX0 - 0.3, KY0 - 0.3)):
    crenels(st, ax, ay, bx, by, KH + 1.4, t=0.6, h=1.3, w=1.0, gap=0.9)
kr = bmesh.new()
bmesh.ops.create_cube(kr, size=1.0, matrix=Matrix.Translation(Q((KX0 + KX1) / 2, (KY0 + KY1) / 2, KH + 2.4)) @ Matrix.Diagonal((5.6 * S, 5.6 * S, 2.2 * S, 1)))
bmesh.ops.create_cone(kr, cap_ends=True, cap_tris=False, segments=4, radius1=4.6 * S, radius2=0.0, depth=7.0 * S,
                      matrix=Matrix.Translation(Q((KX0 + KX1) / 2, (KY0 + KY1) / 2, KH + 7.0)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
finish('keepSpire', kr, M['slateRoof'], smooth_sides=False)
cr = bmesh.new()
cxk, cyk = (KX0 + KX1) / 2, (KY0 + KY1) / 2
bmesh.ops.create_cube(cr, size=1.0, matrix=Matrix.Translation(Q(cxk, cyk, KH + 12.6)) @ Matrix.Diagonal((0.45 * S, 0.45 * S, 3.8 * S, 1)))
bmesh.ops.create_cube(cr, size=1.0, matrix=Matrix.Translation(Q(cxk, cyk, KH + 13.4)) @ Matrix.Rotation(math.radians(-15), 4, 'Z') @ Matrix.Diagonal((0.45 * S, 2.4 * S, 0.45 * S, 1)))
finish('cross', cr, M['gold'], smooth_sides=False)
for z in (10.0, 17.0, 24.0):
    win(cxk, KY0, z, 1.0, 2.0, (0, -1), 'round')
    win(KX0, cyk, z, 1.0, 2.0, (-1, 0), 'round')
# the Neue Kemenate between keep and Palas
NX0, NX1 = KX1, KX1 + 12.0
qbox(st, NX0, NX1, 5.0, 18.5, -0.3, 15.0)
hip('kemenateRoof', M['slateRoof'], NX0, NX1, 5.0, 18.5, 15.0, 5.0)
for x in (NX0 + 3.0, NX0 + 6.0, NX0 + 9.0):
    for z in (3.0, 7.5, 11.5):
        win(x, 5.0, z, 1.0, 2.0, (0, -1))
# the Palas: three storeys of Romanesque arcades turned to the courtyard
PX0, PX1, PY0, PY1, PH = NX1, NX1 + 30.0, 4.0, 18.5, 18.0
qbox(st, PX0, PX1, PY0, PY1, -0.3, PH)
for z in (6.0, 12.0):
    qbox(st, PX0, PX1, PY0 - 0.35, PY1, z, z + 0.45)
hip('palasRoof', M['slateRoof'], PX0, PX1, PY0, PY1, PH, 6.0)
for g in range(4):                              # the ground floor's arches, then groups of arcades above
    xc = PX0 + 3.8 + g * 7.5
    win(xc, PY0, 0.8, 2.6, 4.0, (0, -1), 'round')
    for k in (-1, 0, 1):
        win(xc + k * 1.6, PY0, 7.4, 1.0, 3.0, (0, -1), 'round')
    for k in (-1.5, -0.5, 0.5, 1.5):
        win(xc + k * 1.45, PY0, 13.3, 0.95, 3.2, (0, -1), 'round')
for z in (2.0, 7.4, 13.3):
    win(PX0, 11.0, z, 1.2, 2.6, (-1, 0), 'round')
# the south tower at the far end
SX = A1 + RAD - 6.0
qbox(st, SX - 3.5, SX + 3.5, -13.5, -6.5, -0.3, 22.0)
for (ax, ay, bx, by) in ((SX - 3.2, -13.2, SX + 3.2, -13.2), (SX + 3.2, -13.2, SX + 3.2, -6.8), (SX + 3.2, -6.8, SX - 3.2, -6.8), (SX - 3.2, -6.8, SX - 3.2, -13.2)):
    crenels(st, ax, ay, bx, by, 22.0, t=0.6, h=1.2, w=0.9, gap=0.8)
win(SX, -13.5, 15.0, 1.0, 1.8, (0, -1), 'round')
win(SX - 3.5, -10.0, 15.0, 1.0, 1.8, (-1, 0), 'round')
# small buildings along the south wall of the inner bailey (the Gadem and the bath)
qbox(st, PX0 - 4.0, PX0 + 8.0, -19.4, -12.0, -0.3, 7.0)
gable(tiles, PX0 - 4.0, PX0 + 8.0, -19.4, -12.0, 7.0, 4.0, 'x', over=0.4)
gable_end(st, PX0 - 4.0, -19.4, -12.0, 7.0, 4.0, xb=PX0 - 3.7)
for x in (PX0 - 1.0, PX0 + 3.0):
    win(x, -12.0, 1.0, 1.1, 2.0, (0, 1))
finish('stoneBuildings', st, M['stone'], smooth_sides=False)
finish('plasterWalls', pl, M['plaster'], smooth_sides=False)
finish('timbering', tb, M['oak'], smooth_sides=False)
finish('tileRoofs', tiles, M['tileRoof'], smooth_sides=False)
finish('slateRoofs', slates, M['slateRoof'], smooth_sides=False)
wl = bmesh.new()                                # the cistern in the inner courtyard
bmesh.ops.create_cone(wl, cap_ends=True, cap_tris=False, segments=20, radius1=1.6 * S, radius2=1.6 * S, depth=1.0 * S, matrix=Matrix.Translation(Q(PX0 + 6.0, -4.0, 0.5)))
finish('cistern', wl, M['stone'])

# ------------------------------------------------------------------ the forest and visitors
crowns, dark, light = [], [], []
spruce = bmesh.new()
tries = 0
while len(crowns) + len(dark) + len(light) < 300 and tries < 40000:
    tries += 1
    u, v = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    d = ridge_d(u, v)
    if d < 9.0 or d > 64.0:
        continue
    if v < 0.0 and d < 30.0 and -60.0 < u < 50.0:              # the meadow in front of the castle left open
        continue
    if u < A0 - RAD - 4.0 and abs(v) < 9.0:                    # and the road along the spur
        continue
    if v < -8.0 and rng.random() < 0.55:
        continue
    rad = rng.uniform(3.0, 4.4)
    if math.hypot(u + XO, v + YO) + rad > RC - 2.0:
        continue
    if -14.0 < u < 6.0 and v < -20.0 and d < 40.0 and abs(u + 4.0 + (d - 6.0) * 0.12) < 3.5:
        continue
    pick_ = rng.random()
    if pick_ > 0.78:                            # a spruce among the beeches
        g = ground_m(u, v)
        hgt = rng.uniform(11.0, 15.0)
        for k, (z0, rr, hh) in enumerate(((0.12, 1.0, 0.5), (0.4, 0.75, 0.4), (0.65, 0.5, 0.35))):
            bmesh.ops.create_cone(spruce, cap_ends=True, cap_tris=False, segments=10, radius1=rad * 0.8 * rr * S, radius2=0.0, depth=hgt * hh * S,
                                  matrix=Matrix.Translation(P(u, v, g + hgt * z0 + hgt * hh / 2)))
        continue
    z = ground_m(u, v) + rad * 0.85 + rng.uniform(1.0, 3.5)
    q = P(u, v, z)
    (crowns if pick_ < 0.45 else dark if pick_ < 0.62 else light).append(((q.x, q.y, q.z), rad * S, rng.uniform(0.8, 0.95)))
finish('spruces', spruce, M['forestDark'], smooth_all=True)
blob_cloud('forest', M['forest'], crowns, subdivisions=2)
blob_cloud('forestDark', M['forestDark'], dark, subdivisions=2)
blob_cloud('forestLight', M['forestLight'], light, subdivisions=2)
for i, (u, v, rot, shirt) in enumerate(((GX + 12.0, -3.0, 0.3, 'red'), (GX + 16.0, 2.0, 2.0, 'blue'), (GX + 40.0, -6.0, 1.1, 'white'),
                                        (GX + 44.0, -3.0, 3.6, 'yellow'), (PX0 + 2.0, -7.0, 0.2, 'green'), (PX0 + 12.0, -3.0, 4.2, 'denim'),
                                        (PX0 + 22.0, -8.0, 1.7, 'red'), (GX - 6.0, 0.3, 1.5, 'white'))):
    q = Q(u, v, 0.0)
    person(f'visitor{i}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)
for i, (u, v, rot, shirt) in enumerate(((GX - 20.0, -0.8, 1.6, 'blue'), (GX - 27.0, 0.7, 4.7, 'yellow'), (GX - 31.0, -0.5, 1.5, 'green'))):
    q = P(u, v, ground_m(u, v) + 0.12)
    person(f'visitor{i}', q.x, q.y, rot, shirt, scale=1.75 * S / 0.075, z=q.z)

windows('openings', M['dark'], SPEC, depth=0.005)
print(f'  BUILT in {time.time() - T0:.1f}s')

R = Matrix.Rotation(math.radians(-15.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('wartburg')
