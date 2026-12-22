# Carnac in the high-quality look (hq.py), laid out in metres (the alignments drawn far shorter than their
# kilometre): the Ménec alignments, nine rows of rough granite menhirs splotched with lichen marching
# across the heath and growing smaller along the lines, starting from the oval cromlech the hamlet's
# granite cottages stand by, with their slate roofs, white windows and blue shutters; the wooden fence
# and the visitors' path along the rows; a dolmen of three uprights under its capstone; the
# Saint-Michel tumulus with its little chapel, its bell tower and calvary on top; maritime pines,
# heather and gorse.
# Run: blender -b --factory-startup -P carnac.py -- carnac-1024.png 1024 carnac.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(base=False)
rng = random.Random(4500)
S = 0.038
TURN = math.radians(-20.0)
RC = PLINTH_R * 0.995 / S

M['granite'] = cavity(material('carnacGranite', '#77756e', 0.88, vary='#9b9670', vary_scale=24, bump=0.9, bump_scale=140), 0.04, 0.45)
M['graniteHouse'] = cavity(masonry('menecGranite', '#a49d90', '#7b746a', scale=1 / (0.45 * S), rough=0.9, vary='#968f81'), 0.02, 0.6)
M['slate'] = banded(material('bretonSlate', '#3f4752', 0.6, vary='#36404a', vary_scale=40, bump=0.2, bump_scale=300), 'Z', 1 / (0.22 * S), 0.35)
M['shutter'] = material('bretonShutter', '#2f6fa3', 0.6)
M['trimC'] = material('carnacTrim', '#f2efe8', 0.55)
M['heath'] = material('carnacHeath', '#5f7d3b', 0.9, vary='#6f8a44', vary_scale=9, bump=0.45, bump_scale=260)
M['mown'] = material('carnacMown', '#7aa851', 0.85, vary='#86b25b', vary_scale=10, bump=0.3, bump_scale=240)
M['heather'] = material('carnacHeather', '#7d6a60', 0.9, vary='#8a6f78', vary_scale=12, bump=0.5, bump_scale=260)
M['path'] = material('carnacPath', '#c8b896', 0.9, vary='#b8a885', vary_scale=40, bump=0.3, bump_scale=400)
M['gorse'] = material('gorse', '#e8c02a', 0.75, vary='#f0cf45', vary_scale=40)
M['gorseLeaf'] = material('gorseLeaf', '#4c6e2c', 0.8)
M['heatherBush'] = material('heatherBush', '#8a527f', 0.85, vary='#9b6290', vary_scale=40, bump=0.5, bump_scale=400)
M['pineBark'] = material('pineBark', '#6b4a35', 0.85, vary='#5d3f2c', vary_scale=30, bump=0.5, bump_scale=200)
M['pineNeedles'] = material('pineNeedles', '#3c5f33', 0.8, vary='#46703a', vary_scale=20, bump=0.4, bump_scale=200)
M['fence'] = material('carnacFence', '#7a5f45', 0.85)
M['wire'] = material('carnacWire', '#6b6b6b', 0.5, metallic=0.4)
M['recessC'] = material('carnacRecess', '#2a2826', 0.9)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def Z(z):
    return G + z * S


def xy(x, y):
    return (x * S, y * S)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def cube(bm, x, y, z, sx, sy, sz, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


# ------------------------------------------------------------------ the plan: the rows run from the cromlech (front right) to the back left
U = Vector((-0.886, 0.464)).normalized()              # along the rows
N = Vector((-U.y, U.x))                               # across them, towards the front
A = Vector((14.0, -10.0))                             # where the rows start, at the cromlech's end
ROWS, GAP, STEP = 9, 3.4, 3.2
HALF = GAP * (ROWS - 1) / 2
CROM = A - U * 7.0                                    # the cromlech's middle
MOUND = Vector((13.0, 22.0))                          # the Saint-Michel tumulus
MOUND_R, MOUND_H = 10.5, 6.5
DOLMEN = Vector((-19.0, -19.0))
HOUSES = [(Vector((29.5, -1.0)), math.radians(-62.0)), (Vector((22.5, 7.5)), math.radians(-70.0))]


def along(x, y):
    """Where (x, y) is in the rows' frame: how far along them, how far across."""
    d = Vector((x, y)) - A
    return d.dot(U), d.dot(N)


def crom_d(x, y):
    """How far outside the cromlech's oval (in its own units: 1 is its edge)."""
    d = Vector((x, y)) - CROM
    return math.hypot(d.dot(U) / 7.0, d.dot(N) / 11.0)


def height(x, y):
    h = 0.35 * math.sin(x / 9.0) * math.cos(y / 11.0) + 0.25
    r = math.hypot(x - MOUND.x, (y - MOUND.y) * 1.25)
    h += MOUND_H * smooth((MOUND_R - r) / (MOUND_R - 3.0)) ** 0.8
    return h * (1.0 - smooth((math.hypot(x, y) - (RC - 4.0)) / 3.8))


def path_d(x, y):
    s, t = along(x, y)
    return abs(t - HALF - 5.0) if -6.0 < s < 60.0 else 99.0


def pick(z, nz, x, y):
    xm, ym = x / S, y / S
    s, t = along(xm, ym)
    if path_d(xm, ym) < 1.2:
        return 3
    if (abs(t) < HALF + 3.5 and -3.0 < s < 60.0) or crom_d(xm, ym) < 1.25 or math.hypot(xm - MOUND.x, (ym - MOUND.y) * 1.25) < MOUND_R - 1.0:
        return 1
    return 2 if (math.sin(xm * 0.31 + 2.0 * math.sin(ym * 0.17)) + math.sin(ym * 0.27 + 1.3)) > 0.9 else 0


land = ground_tile(lambda x, y: height(x / S, y / S) * S, [M['heath'], M['mown'], M['heather'], M['path']], pick, rings=320, segs=900)    # the ground and the rim one piece
BEFORE = set(bpy.data.objects)


# ------------------------------------------------------------------ the menhirs: rough lumps of granite, tapering, lichened
STONES = bmesh.new()


def menhir(x, y, h, w, d, rot, seed):
    lr = random.Random(seed)
    lean = Matrix.Rotation(lr.uniform(-0.07, 0.07), 4, 'X') @ Matrix.Rotation(lr.uniform(-0.05, 0.05), 4, 'Y')
    m = Matrix.Translation(P(x, y, height(x, y) - 0.4)) @ Matrix.Rotation(rot, 4, 'Z') @ lean
    geom = bmesh.ops.create_icosphere(STONES, subdivisions=2, radius=1.0)
    skew = Vector((lr.uniform(-0.25, 0.25), lr.uniform(-0.15, 0.15)))
    bulge = [lr.uniform(0.85, 1.15) for _ in range(6)]
    for v in geom['verts']:
        c = v.co.copy()
        t = (c.z + 1.0) / 2.0
        flat = math.hypot(c.x, c.y)
        if flat > 1e-6:
            a = math.atan2(c.y, c.x)
            rad = (1.0 - 0.22 * t) * math.sqrt(max(0.0, 1.0 - t ** 9)) * bulge[int((a + math.pi) / (2 * math.pi) * 6) % 6]
            rad *= 1.0 + 0.12 * math.sin(5.0 * a + seed) * math.sin(7.0 * t + seed) + 0.05 * math.sin(13.0 * a + 3.0 * seed)
            px, py = math.cos(a) * rad * w / 2, math.sin(a) * rad * d / 2
        else:
            px, py = 0.0, 0.0
        px += skew.x * t * t * w
        py += skew.y * t * t * d
        v.co = m @ Vector((px * S, py * S, (t * (h + 0.4)) * S))


k = 0
for row in range(ROWS):
    t = -HALF + GAP * row
    for q in range(24):
        s = 1.5 + STEP * q + 0.6 * math.sin(q * 1.7 + row)
        p = A + U * s + N * (t + 0.5 * math.sin(s / 9.0 + row * 0.7))
        if math.hypot(p.x, p.y) > RC - 3.5 or rng.random() < 0.12:
            continue
        h = max(0.7, 3.8 - 2.7 * s / 60.0 + rng.uniform(-0.5, 0.5))
        menhir(p.x, p.y, h, min(2.2, h * rng.uniform(0.4, 0.62)), h * rng.uniform(0.3, 0.42), math.atan2(U.y, U.x) + rng.uniform(-0.4, 0.4), k)
        k += 1
for q in range(26):                                   # the cromlech's oval, the stones set close
    a = 2 * math.pi * q / 26
    p = CROM + U * 7.0 * math.cos(a) + N * 11.0 * math.sin(a)
    if abs(math.sin(a)) < 0.3 and math.cos(a) > 0:     # open where the rows begin
        continue
    h = rng.uniform(1.4, 2.4)
    menhir(p.x, p.y, h, h * 0.55, h * 0.38, a + math.pi / 2, 500 + q)

# the dolmen: three uprights and a capstone over them, its mound worn away
for q, (dx, dy, h) in enumerate(((-1.6, -0.9, 2.2), (1.4, -1.0, 2.1), (0.0, 1.3, 2.3))):
    menhir(DOLMEN.x + dx, DOLMEN.y + dy, h, 1.3, 0.7, rng.uniform(0, 3), 900 + q)
CAP = bmesh.new()
geom = bmesh.ops.create_icosphere(CAP, subdivisions=3, radius=1.0)
lr = random.Random(77)
for v in geom['verts']:
    c = v.co.copy()
    v.co = P(DOLMEN.x + c.x * 3.0 * (1 + 0.08 * lr.uniform(-1, 1)), DOLMEN.y + c.y * 2.2 * (1 + 0.08 * lr.uniform(-1, 1)), height(DOLMEN.x, DOLMEN.y) + 2.3 + 0.35 + c.z * 0.55)
finish('dolmenCap', CAP, M['granite'], smooth_all=True)
finish('menhirs', STONES, M['granite'], smooth_all=True)

# ------------------------------------------------------------------ the fence and the visitors' path along the rows
POSTS = bmesh.new()
for side in (-1, 1):
    line = []
    for q in range(40):
        s = -4.0 + 1.6 * q
        p = A + U * s + N * side * (HALF + 3.0)
        if math.hypot(p.x, p.y) > RC - 3.0:
            continue
        line.append(p)
    for q, p in enumerate(line):
        if q % 2 == 0:
            cube(POSTS, p.x, p.y, height(p.x, p.y) + 0.45, 0.14, 0.14, 1.2)
    for z in (0.45, 0.9):
        tube(f'wire{side}{z}', M['wire'], [P(p.x, p.y, height(p.x, p.y) + z) for p in line], 0.025 * S)
finish('fencePosts', POSTS, M['fence'], smooth_sides=False)


# ------------------------------------------------------------------ the Ménec hamlet's cottages by the cromlech
def cottage(k, c, rot, length, depth, wall):
    m = Matrix.Translation(P(c.x, c.y, height(c.x, c.y) - 0.4)) @ Matrix.Rotation(rot, 4, 'Z')
    W = bmesh.new()
    bmesh.ops.create_cube(W, size=1.0, matrix=m @ Matrix.Translation((0, 0, (wall + 0.4) / 2 * S)) @ Matrix.Diagonal((length * S, depth * S, (wall + 0.4) * S, 1)))
    for sx in (-1, 1):                                # the gable ends, with a chimney at each
        x = sx * length / 2
        tri = [W.verts.new(m @ (Vector((x, yy, zz)) * S)) for yy, zz in ((-depth / 2, wall + 0.4), (depth / 2, wall + 0.4), (0.0, wall + 0.4 + depth * 0.62))]
        tri2 = [W.verts.new(m @ (Vector((x - sx * 0.6, yy, zz)) * S)) for yy, zz in ((-depth / 2, wall + 0.4), (depth / 2, wall + 0.4), (0.0, wall + 0.4 + depth * 0.62))]
        add_prism(W, tri, tri2)
        bmesh.ops.create_cube(W, size=1.0, matrix=m @ Matrix.Translation(((x - sx * 0.5) * S, 0.0, (wall + depth * 0.62 + 1.6) * S)) @ Matrix.Diagonal((1.0 * S, 1.4 * S, 2.6 * S, 1)))
    finish(f'cottage{k}', W, M['graniteHouse'], smooth_sides=False)
    R = bmesh.new()
    over, rise = 0.35, depth * 0.62
    for sy in (-1, 1):
        eave = [R.verts.new(m @ (Vector((sx * (length / 2 - 0.3), sy * (depth / 2 + over), wall + 0.4 - over * 0.62)) * S)) for sx in (-1, 1)]
        top = [R.verts.new(m @ (Vector((sx * (length / 2 - 0.3), 0.0, wall + 0.4 + rise + 0.1)) * S)) for sx in (-1, 1)]
        low = [R.verts.new(m @ (Vector((sx * (length / 2 - 0.3), sy * (depth / 2 + over), wall + 0.4 - over * 0.62 + 0.25)) * S)) for sx in (-1, 1)]
        high = [R.verts.new(m @ (Vector((sx * (length / 2 - 0.3), 0.0, wall + 0.4 + rise + 0.35)) * S)) for sx in (-1, 1)]
        add_prism(R, [eave[0], top[0], high[0], low[0]], [eave[1], top[1], high[1], low[1]])
    finish(f'cottageRoof{k}', R, M['slate'], smooth_sides=False)
    OPEN, SH = [], []
    for sy in (-1, 1):
        for q, u in enumerate((-length * 0.3, 0.0, length * 0.3)):
            n = (m.to_3x3() @ Vector((0, sy, 0))).normalized()
            p = m @ (Vector((u, sy * (depth / 2 + 0.02), 0.0)) * S)
            if q == 1 and sy < 0:
                OPEN.append((p.x, p.y, Z(height(c.x, c.y)), 1.1 * S, 2.1 * S, (n.x, n.y), 'rect'))
            else:
                SH.append((p.x, p.y, Z(height(c.x, c.y) + 0.9), 0.9 * S, 1.2 * S, (n.x, n.y), 'rect'))
            if q != 1:
                tn = (m.to_3x3() @ Vector((1, 0, 0))).normalized()
                for side in (-1, 1):
                    pp = p + tn * side * 0.72 * S
                    SHUT.append((pp.x, pp.y, Z(height(c.x, c.y) + 0.85), 0.42 * S, 1.3 * S, (n.x, n.y), 'rect'))
    DOORS.extend(OPEN)
    WINS.extend(SH)


SHUT, DOORS, WINS = [], [], []
cottage(0, HOUSES[0][0], HOUSES[0][1], 11.0, 6.0, 4.2)
cottage(1, HOUSES[1][0], HOUSES[1][1], 9.0, 5.6, 3.8)
glazed('cottageWindows', WINS, M['trimC'], depth=0.12 * S)
windows('cottageDoors', M['shutter'], DOORS, depth=0.14 * S)
windows('cottageShutters', M['shutter'], SHUT, depth=0.16 * S)
DRY = bmesh.new()                                     # a dry-stone wall round the cottages' garden
for q in range(30):
    a = math.radians(-120.0 + 140.0 * q / 29)
    p = Vector((26.0, 3.0)) + Vector((math.cos(a), math.sin(a))) * 9.5
    if math.hypot(p.x, p.y) < RC - 3.0 and crom_d(p.x, p.y) > 1.3:
        cube(DRY, p.x, p.y, height(p.x, p.y) + 0.25, 1.4, 0.7, 1.1, a + math.pi / 2)
finish('dryWall', DRY, M['graniteHouse'], smooth_sides=False)

# ------------------------------------------------------------------ the Saint-Michel tumulus: its chapel, bell tower and calvary
MZ = height(MOUND.x, MOUND.y)
CH = bmesh.new()
crot = math.radians(-20.0)
mc = Matrix.Translation(P(MOUND.x, MOUND.y, MZ - 0.5)) @ Matrix.Rotation(crot, 4, 'Z')
bmesh.ops.create_cube(CH, size=1.0, matrix=mc @ Matrix.Translation((0, 0, 2.6 * S)) @ Matrix.Diagonal((8.0 * S, 4.6 * S, 5.2 * S, 1)))
bmesh.ops.create_cube(CH, size=1.0, matrix=mc @ Matrix.Translation((-5.2 * S, 0, 3.9 * S)) @ Matrix.Diagonal((2.6 * S, 2.6 * S, 7.8 * S, 1)))
bmesh.ops.create_cube(CH, size=1.0, matrix=mc @ Matrix.Translation((4.4 * S, 0, 2.0 * S)) @ Matrix.Diagonal((1.2 * S, 3.4 * S, 4.0 * S, 1)))
finish('chapel', CH, M['graniteHouse'], smooth_sides=False)
CR = bmesh.new()
tri = [CR.verts.new(mc @ (Vector((-4.3, yy, zz)) * S)) for yy, zz in ((-2.7, 5.0), (2.7, 5.0), (0.0, 7.6))]
tri2 = [CR.verts.new(mc @ (Vector((4.3, yy, zz)) * S)) for yy, zz in ((-2.7, 5.0), (2.7, 5.0), (0.0, 7.6))]
add_prism(CR, tri, tri2)
finish('chapelRoof', CR, M['slate'], smooth_sides=False)
spire_base = mc @ Vector((-5.2 * S, 0.0, 7.8 * S))
pyramid('chapelSpire', M['slate'], spire_base.x, spire_base.y, spire_base.z, 3.0 * S, 3.6 * S, rot=crot)
CROSS = bmesh.new()
cp = mc @ Vector((6.5 * S, 2.8 * S, 0.0))
cube(CROSS, cp.x / S, cp.y / S, MZ + 0.6, 1.4, 1.4, 1.2)
cube(CROSS, cp.x / S, cp.y / S, MZ + 2.6, 0.35, 0.35, 3.2)
cube(CROSS, cp.x / S, cp.y / S, MZ + 3.4, 1.6, 0.3, 0.3, crot)
finish('calvary', CROSS, M['graniteHouse'], smooth_sides=False)
CHW = []
for u in (-1.8, 1.4):
    for sy in (-1, 1):
        n = (mc.to_3x3() @ Vector((0, sy, 0))).normalized()
        p = mc @ Vector((u * S, sy * 2.32 * S, 0.0))
        CHW.append((p.x, p.y, Z(MZ + 1.2), 0.9 * S, 2.0 * S, (n.x, n.y), 'round'))
n = (mc.to_3x3() @ Vector((-1, 0, 0))).normalized()
for zz, w, hgt in ((0.0, 1.2, 2.4), (5.4, 0.8, 1.6)):
    p = mc @ Vector((-6.52 * S, 0.0, 0.0))
    CHW.append((p.x, p.y, Z(MZ - 0.5 + zz), w * S, hgt * S, (n.x, n.y), 'round'))
for face in range(4):
    n = (mc.to_3x3() @ Vector((math.cos(face * math.pi / 2), math.sin(face * math.pi / 2), 0))).normalized()
    p = mc @ Vector((-5.2 * S, 0.0, 0.0))
    q = Vector((p.x, p.y)) + Vector((n.x, n.y)) * 1.32 * S
    CHW.append((q.x, q.y, Z(MZ + 5.6), 0.7 * S, 1.3 * S, (n.x, n.y), 'round'))
windows('chapelOpenings', M['recessC'], CHW, depth=0.12 * S)

# ------------------------------------------------------------------ maritime pines, gorse and heather, all off the rows
def pine(k, x, y, h, lean):
    z = height(x, y)
    a = rng.uniform(0, 2 * math.pi)
    lx, ly = math.cos(a) * lean, math.sin(a) * lean
    pts = [P(x, y, z - 0.3), P(x + lx * 0.3, y + ly * 0.3, z + h * 0.4), P(x + lx * 0.75, y + ly * 0.75, z + h * 0.75), P(x + lx, y + ly, z + h)]
    tube(f'pineTrunk{k}', M['pineBark'], pts, 0.32 * S)
    top = Vector((x + lx, y + ly, z + h))
    blobs = []
    for q in range(7):
        b = 2 * math.pi * q / 7 + rng.random()
        r = rng.uniform(1.6, 3.4)
        blobs.append((P(top.x + math.cos(b) * r, top.y + math.sin(b) * r, top.z + rng.uniform(-0.4, 0.6)).to_tuple(), rng.uniform(1.8, 2.5) * S, 0.5))
    blobs.append((P(top.x, top.y, top.z + 0.6).to_tuple(), 2.6 * S, 0.55))
    return blobs


def clear_of_all(x, y, margin):
    s, t = along(x, y)
    return not ((abs(t) < HALF + 3.0 + margin and -6.0 - margin < s < 62.0) or crom_d(x, y) < 1.3 + margin / 8.0
                or math.hypot(x - MOUND.x, y - MOUND.y) < MOUND_R + margin or (Vector((x, y)) - DOLMEN).length < 5.0 + margin
                or any((Vector((x, y)) - c).length < 8.0 + margin for c, _ in HOUSES))


NEEDLES = []
PINES = []
for _ in range(1500):
    x, y = rng.uniform(-40, 40), rng.uniform(-40, 40)
    if (math.hypot(x, y) > RC - 6.0 or not clear_of_all(x, y, 3.0) or (along(x, y)[1] > 0.0 and y < -6.0)
            or any(math.hypot(x - a, y - b) < 6.5 for a, b in PINES)):
        continue
    PINES.append((x, y))
for k, (x, y) in enumerate(PINES[:12]):
    NEEDLES.extend(pine(k, x, y, rng.uniform(9.0, 12.0), rng.uniform(0.6, 1.6)))
blob_cloud('pineCrowns', M['pineNeedles'], NEEDLES, subdivisions=2)
GORSE, FLOWERS, HEATHER = [], [], []
PATCHES = []
for _ in range(400):
    x, y = rng.uniform(-38, 38), rng.uniform(-38, 38)
    if math.hypot(x, y) < RC - 4.0 and clear_of_all(x, y, 2.0) and not any(math.hypot(x - a, y - b) < 9.0 for a, b in PATCHES):
        PATCHES.append((x, y))
for _ in range(3000):
    cx, cy = PATCHES[rng.randrange(len(PATCHES))]
    x, y = cx + rng.gauss(0.0, 2.6), cy + rng.gauss(0.0, 2.6)
    if math.hypot(x, y) > RC - 2.5 or not clear_of_all(x, y, 0.8) or path_d(x, y) < 2.2 or any(math.hypot(x - c[0] / S, y - c[1] / S) < 1.1 for c, _, _ in GORSE[-6:]):
        continue
    z = height(x, y)
    if rng.random() < 0.5:
        r = rng.uniform(0.6, 1.1)
        GORSE.append((P(x, y, z + r * 0.4).to_tuple(), r * S, 0.75))
        for _q in range(3):
            FLOWERS.append((P(x + rng.uniform(-r, r) * 0.7, y + rng.uniform(-r, r) * 0.7, z + r * 0.75).to_tuple(), r * 0.35 * S, 0.7))
    else:
        r = rng.uniform(0.5, 0.9)
        HEATHER.append((P(x, y, z + r * 0.25).to_tuple(), r * S, 0.62))
blob_cloud('gorse', M['gorseLeaf'], GORSE[:150], subdivisions=2)
blob_cloud('gorseFlowers', M['gorse'], FLOWERS[:450], subdivisions=1)
blob_cloud('heather', M['heatherBush'], HEATHER[:170], subdivisions=2)

# ------------------------------------------------------------------ visitors along the path and in the cromlech
SPOTS = []
for s in (4.0, 12.0, 19.0, 27.0, 36.0):
    p = A + U * s + N * (HALF + 5.0)
    SPOTS.append((p.x, p.y))
SPOTS += [(CROM.x + 2.0, CROM.y - 1.0), (CROM.x - 1.5, CROM.y + 3.0), (MOUND.x + 4.0, MOUND.y - 3.5), (25.0, -4.0)]
for k, (x, y) in enumerate(SPOTS):
    person(f'p{k}', *xy(x, y), rng.random() * 6, ('red', 'yellow', 'blue', 'green', 'white', 'denim')[k % 6], scale=0.62, z=Z(height(x, y)) + 0.0004)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
land.matrix_world = R @ land.matrix_world
render('carnac')
