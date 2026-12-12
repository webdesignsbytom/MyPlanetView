# El Tajín's Pyramid of the Niches in the high-quality look (hq.py), laid out in metres: six tiers,
# each a sloping talud, then a band of deep square niches (365 in all, with the stairway's) and the
# jutting "flying" cornice that throws its shadow over them; the steep stairway up the east face between
# its balustrades with their step-fret ornament, five little three-niche altars climbing its middle, and
# on top the temple (lost, drawn as the reconstructions show it); the grass plaza in front with the low
# ruined platforms of its neighbours, and the rainforest round it, palms among the trees; visitors.
# Run: blender -b --factory-startup -P el-tajin.py -- el-tajin-1024.png 1024 el-tajin.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1785)
S = 0.033               # metres to the tile's units
CY0 = -3.0              # the plan's middle
RC = (PLINTH_R - 0.04) / S
SQ = math.sqrt(2)

M['tjStone'] = cavity(material('tjStone', '#b3a891', 0.9, vary='#9a8f79', vary_scale=9, bump=0.35, bump_scale=160), 0.02, 0.5)
M['tjFace'] = cavity(material('tjFace', '#ada28b', 0.9, vary='#968a74', vary_scale=11, bump=0.4, bump_scale=180), 0.02, 0.45)
M['tjCornice'] = cavity(material('tjCornice', '#b7ac96', 0.88, vary='#a0957f', vary_scale=14, bump=0.3, bump_scale=140), 0.02, 0.5)
M['tjNiche'] = material('tjNiche', '#4a4239', 0.9, vary='#3e372f', vary_scale=20, bump=0.2, bump_scale=120)
M['tjStair'] = cavity(material('tjStair', '#b9ae98', 0.88, vary='#a2977f', vary_scale=10, bump=0.3, bump_scale=160), 0.02, 0.5)
M['tjFret'] = material('tjFret', '#958a74', 0.88, vary='#867b66', vary_scale=20)
M['tjRuin'] = cavity(masonry('tjRuin', '#a89d87', '#857a66', scale=55.0, rough=0.9, vary='#978c76'), 0.02, 0.5)
M['tjPath'] = material('tjPath', '#c9b590', 0.9, vary='#b8a27b', vary_scale=40, bump=0.25, bump_scale=500)
M['palmTrunk'] = banded(material('tjPalmTrunk', '#8a6a48', 0.85, vary='#76593b', vary_scale=20), 'Z', 900.0, strength=0.3)
M['frond'] = material('tjFrond', '#4f8c37', 0.8, vary='#5d9a40', vary_scale=20)
M['jungle'] = material('tjJungle', '#3b7a33', 0.8, vary='#2f6a2b', vary_scale=14, bump=0.4, bump_scale=90)


def P(x, y, z):
    return Vector((x * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x, y - CY0)


def blk(bm, x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    c = P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def square(name, mat, profile, z0, cx=0.0, cy=0.0):
    """A square solid from a profile of (half-width, height) in metres."""
    return lathe(name, mat, [(w * SQ * S, h * S) for w, h in profile], (0.0, 0.0, 0.0), segs=4, matrix=Matrix.Translation(P(cx, cy, z0)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))


BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the plaza, the paths and the forest floor
slab('plazaPath', M['tjPath'], [(x * S, (y - CY0) * S) for x, y in ((-5.0, -48.0), (5.0, -48.0), (5.0, -24.0), (-5.0, -24.0))], G - 0.002, G + 0.003)

# ------------------------------------------------------------------ the six tiers
W0, STEP, TH = 18.0, 2.0, 3.4          # the foot's half-width, each tier's step in, each tier's height
TAL, SILL, NICHE, LINT, CORN = 0.9, 0.15, 1.5, 0.3, 0.4   # the talud, the sill, the niches, the lintel, the cornice
SLOPE_IN, DEEP, OVER = 0.4, 0.8, 0.35
STAIR_W = 5.8                          # the stairway's half-width with its balustrades
TOP = 6 * TH
NICHES, BACKS = bmesh.new(), []
for k in range(6):
    W = W0 - STEP * k
    z0 = TH * k
    zt = z0 + TAL
    zn = zt + SILL
    zl = zn + NICHE
    zc = zl + LINT
    wf = W - SLOPE_IN                   # the face of the niche band
    # the talud, and the solid core behind the niches
    square(f'talud{k}', M['tjFace'], [(W, 0.0), (wf, TAL)], z0)
    square(f'core{k}', M['tjNiche'], [(wf - DEEP, 0.0), (wf - DEEP, zc - zt + 0.02)], zt)
    # the sill and the lintel bands, and the pillars between the niches, all round
    bm = bmesh.new()
    for a, b in ((zt, zn), (zl, zc)):
        blk(bm, -wf, wf, -wf, -wf + DEEP, a, b)
        blk(bm, -wf, wf, wf - DEEP, wf, a, b)
        blk(bm, -wf, -wf + DEEP, -wf + DEEP, wf - DEEP, a, b)
        blk(bm, wf - DEEP, wf, -wf + DEEP, wf - DEEP, a, b)
    n = max(3, round((2 * wf) / 1.6))
    pitch = 2 * wf / n
    pw = pitch - 1.15                   # the pillar's width
    for j in range(n + 1):
        u = -wf + j * pitch
        u0, u1 = max(-wf, u - pw / 2), min(wf, u + pw / 2)
        for side in (-1, 1):
            blk(bm, u0, u1, side * wf, side * (wf - DEEP), zn, zl)       # on the front and back faces
            blk(bm, side * wf, side * (wf - DEEP), u0, u1, zn, zl)       # on the sides
    finish(f'band{k}', bm, M['tjFace'], smooth_sides=False)
    # the inner frame of each niche: a lip stepped in round its mouth
    for j in range(n):
        uc = -wf + (j + 0.5) * pitch
        for nx, ny in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            if ny == -1 and abs(uc) < STAIR_W + 0.4:
                continue
            tx, ty = -ny, nx
            for lip, (du, dz, ww, hh) in enumerate(((0.0, NICHE - 0.18, 1.15, 0.18), (-0.485, 0.0, 0.18, NICHE), (0.485, 0.0, 0.18, NICHE))):
                cx = nx * (wf - DEEP * 0.45) + tx * (uc + du)
                cy = ny * (wf - DEEP * 0.45) + ty * (uc + du)
                c = P(cx, cy, zn + dz + hh / 2)
                sx = (DEEP * 0.25 if nx else ww) * S
                sy = (ww if nx else DEEP * 0.25) * S
                bmesh.ops.create_cube(NICHES, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal((sx, sy, hh * S, 1)))
    # the flying cornice: it leans out over the niches, then the terrace on its top
    square(f'cornice{k}', M['tjCornice'], [(wf - 0.05, 0.0), (W + OVER, CORN), (W + OVER, CORN + 0.22), (W - STEP + 0.4, CORN + 0.22)], zc - 0.01)
    # the next tier (or the top) stands on a filling up to the terrace
    square(f'fill{k}', M['tjStone'], [(wf - 0.1, 0.0), (wf - 0.1, TH - (zc - z0) + 0.005)], zc - 0.02)
finish('nicheFrames', NICHES, M['tjFace'], smooth_sides=False)

# ------------------------------------------------------------------ the stairway up the east face
YF, YT = -(W0 + 6.0), -(W0 - 5 * STEP + OVER + 0.3)     # its foot and its top
NS = 45
bm = bmesh.new()
for j in range(NS):
    f0, f1 = j / NS, (j + 1) / NS
    y0 = YF + (YT - YF) * f0
    y1 = YF + (YT - YF) * f1
    blk(bm, -STAIR_W + 1.5, STAIR_W - 1.5, y0, YT + 0.5, 0.0, TOP * f1)
finish('stairs', bm, M['tjStair'], smooth_sides=False)
# the balustrades either side, with their step-fret blocks
for side in (-1, 1):
    x0, x1 = side * (STAIR_W - 1.5), side * STAIR_W
    bm = bmesh.new()
    front = [bm.verts.new(P(x0, y, z)) for y, z in ((YF - 0.3, 0.0), (YF - 0.3, 1.3), (YT, TOP + 1.0), (YT + 1.0, TOP + 1.0), (YT + 1.0, 0.0))]
    back = [bm.verts.new(P(x1, y, z)) for y, z in ((YF - 0.3, 0.0), (YF - 0.3, 1.3), (YT, TOP + 1.0), (YT + 1.0, TOP + 1.0), (YT + 1.0, 0.0))]
    add_prism(bm, front if side > 0 else back, back if side > 0 else front)
    finish(f'balustrade{side}', bm, M['tjStair'], smooth_sides=False)
    # the step-frets: raised panels in a row up the balustrade's slope
    bm = bmesh.new()
    L = math.hypot(YT - YF, TOP)
    ang = math.atan2(TOP, YT - YF)
    nf = 14
    for f in range(nf):
        t = (f + 0.5) / nf
        y = YF - 0.3 + (YT - YF + 0.3) * t
        z = 1.3 + (TOP - 0.3) * t
        m = Matrix.Translation(P((x0 + x1) / 2, y, z + 0.02)) @ Matrix.Rotation(-(math.pi / 2 - ang) + math.pi / 2, 4, 'X')
        for (du, dv, wu, wv) in ((0.0, -0.55, 1.1, 0.2), (0.0, 0.0, 0.25, 0.9), (0.0, 0.55, 1.1, 0.2)):
            bmesh.ops.create_cube(bm, size=1.0, matrix=m @ Matrix.Translation((du * S, dv * S, 0)) @ Matrix.Diagonal((wu * S, wv * S, 0.18 * S, 1)))
    finish(f'frets{side}', bm, M['tjFret'], smooth_sides=False)
# the five little altars climbing the stair's middle, each with three niches
for a in range(5):
    zb = TH * (a + 0.75)
    yb = YF + (YT - YF) * (zb / TOP)
    bm = bmesh.new()
    blk(bm, -2.6, 2.6, yb - 0.4, yb + 2.6, zb - 0.6, zb + 2.3)
    finish(f'altar{a}', bm, M['tjFace'], smooth_sides=False)
    bm = bmesh.new()
    blk(bm, -2.75, 2.75, yb - 0.6, yb + 2.6, zb + 2.29, zb + 2.6)
    finish(f'altarCornice{a}', bm, M['tjCornice'], smooth_sides=False)
    windows(f'altarNiches{a}', M['tjNiche'], [(u * S, (yb - 0.4 + 0.33 - CY0) * S, G + (zb + 0.4) * S, 1.05 * S, 1.3 * S, (0, -1), 'rect') for u in (-1.6, 0.0, 1.6)], depth=0.7 * S)

# ------------------------------------------------------------------ the temple on top (as the reconstructions show it)
TW = 5.2
square('templeBase', M['tjStone'], [(TW + 0.8, 0.0), (TW + 0.8, 0.6)], TOP + 0.2)
square('templeTalud', M['tjFace'], [(TW, 0.0), (TW - 0.3, 0.9)], TOP + 0.8)
square('templeWall', M['tjFace'], [(TW - 0.3, 0.0), (TW - 0.3, 2.6)], TOP + 1.7)
square('templeCornice', M['tjCornice'], [(TW - 0.35, 0.0), (TW + 0.25, 0.45), (TW + 0.25, 0.7), (0.0, 0.7)], TOP + 4.3)
specs = [(0.0, (-(TW - 0.3) + 0.43 - CY0) * S, G + (TOP + 1.7) * S, 2.0 * S, 2.1 * S, (0, -1), 'rect')]
for u in (-3.3, 3.3):
    specs.append((u * S, (-(TW - 0.3) + 0.43 - CY0) * S, G + (TOP + 2.0) * S, 1.0 * S, 1.2 * S, (0, -1), 'rect'))
for nx in (-1, 1):
    for u in (-2.6, 0.0, 2.6):
        specs.append((nx * (TW - 0.3 - 0.43) * S, (u - CY0) * S, G + (TOP + 2.0) * S, 1.0 * S, 1.2 * S, (nx, 0), 'rect'))
windows('templeNiches', M['shadow'], specs, depth=0.9 * S)

# ------------------------------------------------------------------ the neighbours: low ruined platforms on the plaza
def platform(name, cx, cy, w, d, tiers, th=1.6):
    for t in range(tiers):
        square(f'{name}{t}', M['tjRuin'], [(w - 1.4 * t, 0.0), (w - 1.4 * t - 0.5, th * 0.6), (w - 1.4 * t - 0.5, th)], th * t, cx=cx, cy=cy)


platform('building2', 26.0, -23.0, 6.0, 0, 3)
platform('building5', -27.0, -21.0, 5.5, 0, 2)
platform('building3', -28.0, 13.0, 6.5, 0, 3)

# ------------------------------------------------------------------ the rainforest round the edge, palms among the trees
placed = 0
for k in range(900):
    a = rng.uniform(0, 2 * math.pi)
    r = rng.uniform(RC - 10.0, RC - 6.5)
    x, y = r * math.cos(a), CY0 + r * math.sin(a)
    if y - CY0 < -6.0 and abs(x) < 30.0:
        continue
    if abs(x) < 21.0 and -27.0 < y < 21.0:
        continue
    if min(math.hypot(x - 26.0, y + 23.0), math.hypot(x + 27.0, y + 21.0), math.hypot(x + 28.0, y - 13.0)) < 11.0:
        continue
    c = P(x, y, 0.0)
    if rng.random() < 0.18:
        h = rng.uniform(9.0, 12.0)
        lathe(f'palm{k}', M['palmTrunk'], [(0.4 * S, 0.0), (0.3 * S, h * 0.5 * S), (0.27 * S, h * S), (0.0, h * S)], P(x, y, -0.1), segs=10, smooth=True)
        for f in range(11):
            b = 2 * math.pi * f / 11 + x
            tube(f'palm{k}Frond{f}', M['frond'], [P(x, y, h), P(x + 2.0 * math.cos(b), y + 2.0 * math.sin(b), h + 0.9), P(x + 3.6 * math.cos(b), y + 3.6 * math.sin(b), h - 0.8)], 0.36 * S)
    else:
        tree(f'jungle{k}', c.x, c.y, h=rng.uniform(8.0, 13.0) * S, r=rng.uniform(3.5, 5.0) * S, mat=rng.choice(('leaf', 'leafDark', 'jungle')))
    placed += 1
    if placed >= 70:
        break

# two palms on the lawn at the front
for kk, (x, y, h) in enumerate(((13.0, -39.0, 10.5), (19.5, -35.5, 9.0))):
    lathe(f'lawnPalm{kk}', M['palmTrunk'], [(0.4 * S, 0.0), (0.3 * S, h * 0.5 * S), (0.27 * S, h * S), (0.0, h * S)], P(x, y, -0.1), segs=10, smooth=True)
    for f in range(11):
        b = 2 * math.pi * f / 11 + x
        tube(f'lawnPalm{kk}Frond{f}', M['frond'], [P(x, y, h), P(x + 2.0 * math.cos(b), y + 2.0 * math.sin(b), h + 0.9), P(x + 3.6 * math.cos(b), y + 3.6 * math.sin(b), h - 0.8)], 0.36 * S)

# ------------------------------------------------------------------ visitors on the plaza
SC = 1.75 * S / 0.075 * 1.5
k = 0
for t in range(400):
    x, y = rng.uniform(-20.0, 20.0), rng.uniform(-45.0, -26.0)
    if abs(x) < 7.5 and y > -26.5:
        continue
    if min(math.hypot(x - 13.0, y + 39.0), math.hypot(x - 19.5, y + 35.5)) < 1.5:
        continue
    if rad(x, y) > RC - 3.0:
        continue
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.003)
    k += 1
    if k >= 14:
        break

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('el-tajin')
