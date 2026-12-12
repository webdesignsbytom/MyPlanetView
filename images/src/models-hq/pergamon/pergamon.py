# Pergamon in the high-quality look (hq.py), laid out in metres: the acropolis hill, the theatre's steep
# narrow fan of andesite seats falling down the slope in three tiers, split by its walkways and stairs,
# to the little orchestra and the long stage terrace on its high buttressed wall, with the Temple of
# Dionysus's podium and stair at its end; above, the Temple of Trajan's white marble Corinthian columns,
# entablature and pediment raised again on their podium, the stoas' columns round the platform and the
# arched vaults holding the platform up; the Altar of Zeus's foundation with its pines on a terrace of
# its own, olive trees and pines on the dry slopes, and visitors.
# Run: blender -b --factory-startup -P pergamon.py -- pergamon-1024.png 1024 pergamon.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='grass')
rng = random.Random(3931)
M['pgGrass'] = material('pgGrass', '#a3a464', 0.9, vary='#919357', vary_scale=6, bump=0.3, bump_scale=300)
M['pgRock'] = material('pgRock', '#a8957b', 0.9, vary='#8c7a63', vary_scale=14, bump=0.8, bump_scale=120)
M['pgSeat'] = material('pgSeat', '#bdb4a2', 0.82, vary='#aea592', vary_scale=18, bump=0.3, bump_scale=200)
M['pgRiser'] = material('pgRiser', '#8f8676', 0.85, vary='#827a6b', vary_scale=18, bump=0.3, bump_scale=200)
M['pgStone'] = masonry('pgStone', '#a69d8b', '#7b7365', scale=90.0, vary='#998f7d')
M['pgStoneLight'] = masonry('pgStoneLight', '#b8ae9b', '#8d8574', scale=90.0, vary='#aba18e')
M['pgMarble'] = material('pgMarble', '#ede8dd', 0.6, vary='#e0d9cb', vary_scale=14, bump=0.2, bump_scale=220)
M['pgOlive'] = material('pgOlive', '#8a9a68', 0.85, vary='#7a8a5a', vary_scale=14, bump=0.35, bump_scale=90)
M['pgPine'] = material('pgPine', '#55703f', 0.85, vary='#486235', vary_scale=14, bump=0.35, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['pgGrass']

S = 0.0180              # metres to the tile's units
CX0, CY0 = -2.0, 6.0
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def smooth(a, b, t):
    t = min(1.0, max(0.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the theatre's shape (needed by the ground)
OX, OY = -16.0, -14.0                                                            # the orchestra's middle
ZO = 9.0                                                                         # the orchestra and the stage terrace's level
R0, TREAD, RISE = 10.6, 0.78, 0.68
ROWS = 42
WALKS = (14, 28)                                                                 # the walkways between the tiers
HALF = math.radians(46.0)                                                        # the fan's half-angle about +y


def cavea_profile():
    pts = [(R0 - 0.6, ZO)]
    r, z = R0, ZO
    for i in range(ROWS):
        z += RISE
        pts += [(r, z)]
        r += TREAD * (2.8 if i in WALKS else 1.0)
        pts += [(r, z)]
    return pts


PROFILE = cavea_profile()
R1, ZT = PROFILE[-1]


def cavea_z(r):
    if r < R0:
        return ZO
    for (ra, za), (rb, zb) in zip(PROFILE, PROFILE[1:]):
        if ra <= r <= rb and za == zb:
            return za
    return ZT


def flatten(h, x, y, x0, y0, x1, y1, level, margin):
    dx = max(x0 - x, 0.0, x - x1)
    dy = max(y0 - y, 0.0, y - y1)
    w = smooth(0.0, margin, math.hypot(dx, dy))
    return level + (h - level) * w


TRAJ = (22.0, 16.0, 56.0, 50.0)                                                  # the Trajaneum's platform
ZTR = 44.0
ALTAR = (31.0, -11.0, 49.0, 5.0)
ZAL = 15.0


def H(x, y):
    ay = 48.0 if y > 34.0 else 42.0                                              # the acropolis: a mound, steepest to the front
    d = ((x - 8.0) / 55.0) ** 2 + ((y - 34.0) / ay) ** 2
    h = 1.0 + 45.0 * math.exp(-d ** 1.3)
    h += 1.2 * math.sin(x * 0.13 + y * 0.07) + 0.8 * math.sin(x * 0.29 - y * 0.21)
    h = flatten(h, x, y, TRAJ[0] + 1.0, TRAJ[1] + 1.0, TRAJ[2] - 1.0, TRAJ[3] - 1.0, 35.0, 5.0)
    h = flatten(h, x, y, ALTAR[0] - 3.0, ALTAR[1] - 3.0, ALTAR[2] + 3.0, ALTAR[3] + 3.0, ZAL, 5.0)
    if y > -29.0 and -64.0 < x < 46.0 and y < -13.0:                              # the stage terrace, built up
        h = ZO - 0.3
    dx, dy = x - OX, y - OY
    r = math.hypot(dx, dy)
    a = math.atan2(dx, dy)
    if r < R1 + 9.0 and dy > -4.0:                                               # the hill's shoulders round the theatre, as high as its seats
        level = cavea_z(min(r, R1)) + 1.2 + (2.0 if r > R1 else 0.0)
        w = (1.0 - smooth(0.0, 0.4, abs(a) - HALF)) * (1.0 - smooth(R1 + 3.0, R1 + 9.0, r))
        h = max(h, h + (level - h) * w)
    if r < R1 + 2.0 and abs(a) < HALF + 0.02 and dy > -2.0:                       # the theatre, cut into the hill
        h = min(h, cavea_z(r) - 0.8)
    if r < R0:
        h = ZO - 0.3
    return max(0.0, h) * (1.0 - smooth(0.9, 0.997, rad(x, y) / RC))


def pick(z, nz, xs, ys):
    return 1 if nz < 0.62 else 0


land = terrain('ground', lambda xs, ys: H(xs / S + CX0, ys / S + CY0) * S, [M['pgGrass'], M['pgRock']], pick, rings=160, segs=460)
BEFORE = set(bpy.data.objects)
ST, SL, MB = bmesh.new(), bmesh.new(), bmesh.new()
WIN = []


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def arch(x, y, z0, w, h, nx, ny):
    q = P(x, y, z0)
    WIN.append((q.x, q.y, q.z, w * S, h * S, (nx, ny), 'round'))


# ------------------------------------------------------------------ the theatre: seats, walkways, stairs, orchestra
SEG = 56
bm = bmesh.new()
prof = PROFILE + [(R1 + 2.5, ZT), (R1 + 2.5, ZO - 2.0), (R0 - 0.6, ZO - 2.0)]
grid = []
for r, z in prof:
    row = []
    for j in range(SEG + 1):
        a = -HALF + 2 * HALF * j / SEG
        row.append(bm.verts.new(P(OX + r * math.sin(a), OY + r * math.cos(a), z)))
    grid.append(row)
for i in range(len(prof)):
    a, b = grid[i], grid[(i + 1) % len(prof)]
    for j in range(SEG):
        f = bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
for j in (0, SEG):
    bm.faces.new([grid[i][j] for i in range(len(prof))])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
for f in bm.faces:
    f.material_index = 0 if f.normal.z > 0.5 else 1
multi('cavea', bm, [M['pgSeat'], M['pgRiser']], smooth=False)
for k in range(1, 6):                                                            # the stairs between the wedges
    a = -HALF + 2 * HALF * k / 6
    for t0, t1 in ((0, WALKS[0]), (WALKS[0] + 1, WALKS[1]), (WALKS[1] + 1, ROWS - 1)):
        ra, za = PROFILE[1 + 2 * t0]
        rb, zb = PROFILE[1 + 2 * t1]
        bar(f'stair{k}{t0}', M['pgRiser'], P(OX + ra * math.sin(a), OY + ra * math.cos(a), za + 0.05), P(OX + rb * math.sin(a), OY + rb * math.cos(a), zb + 0.05), 0.9 * S)
for t in WALKS:                                                                  # the walkways' parapets
    r, z = PROFILE[2 + 2 * t]
    angs = [-HALF + 2 * HALF * j / 40 for j in range(41)]
    for a0, a1 in zip(angs, angs[1:]):
        ring = [(r + 0.1, a0), (r + 0.1, a1), (r + 0.6, a1), (r + 0.6, a0)]
        add_prism(SL, [SL.verts.new(P(OX + rr * math.sin(aa), OY + rr * math.cos(aa), z - 0.1)) for rr, aa in ring],
                  [SL.verts.new(P(OX + rr * math.sin(aa), OY + rr * math.cos(aa), z + 0.8)) for rr, aa in ring])
lathe('orchestra', M['pgStoneLight'], [(0.0, -0.3 * S), ((R0 - 0.6) * S, -0.3 * S), ((R0 - 0.6) * S, 0.12 * S), (0.0, 0.12 * S)], P(OX, OY, ZO), segs=48)

# ------------------------------------------------------------------ the stage terrace on its buttressed wall, the Temple of Dionysus
TY0, TY1 = -29.0, -13.0
XL, XR = -63.0, 45.0
pts = []
for x, y in ((XL, TY0), (XR, TY0), (XR, TY1), (XL, TY1)):
    pts.append((x, y))
add_prism(ST, [ST.verts.new(P(x, y, -0.5)) for x, y in pts], [ST.verts.new(P(x, y, ZO - 0.25)) for x, y in pts])
box3(SL, XL, TY0, XR, TY1, ZO - 0.25, ZO)                                       # its paving
x = XL + 4.0
while x < XR - 2.0:                                                              # buttresses down the wall's face
    if rad(x, TY0 - 1.2) < RC - 1.0:
        add_prism(ST, [ST.verts.new(P(xx, yy, -0.5)) for xx, yy in ((x - 0.8, TY0 - 1.6), (x + 0.8, TY0 - 1.6), (x + 0.8, TY0), (x - 0.8, TY0))],
                  [ST.verts.new(P(xx, yy, ZO - 1.0)) for xx, yy in ((x - 0.8, TY0 - 0.3), (x + 0.8, TY0 - 0.3), (x + 0.8, TY0), (x - 0.8, TY0))])
    x += 7.0
for k in range(24):                                                              # the stoa's column stumps along its edge
    x = XL + 5.0 + k * 4.4
    if x > XR - 3.0:
        break
    cylinder(f'stump{k}', M['pgStoneLight'], 0.45 * S, rng.uniform(0.6, 1.8) * S, P(x, TY0 + 2.2, ZO), segs=14)
# the Temple of Dionysus at its west end: its podium and the stair up its front
DX0, DX1, DY0, DY1 = -61.0, -51.0, -25.0, -17.0
box3(ST, DX0, DY0, DX1, DY1, ZO - 0.2, ZO + 4.4)
box3(SL, DX0 - 0.3, DY0 - 0.3, DX1 + 0.3, DY1 + 0.3, ZO + 4.4, ZO + 4.8)
for k in range(12):
    box3(SL, DX1 + 0.0, DY0 + 0.4, DX1 + 4.6 - k * 0.38, DY1 - 0.4, ZO - 0.2, ZO + 0.4 * (k + 1))
for k, (yy, h) in enumerate(((DY0 + 1.2, 4.5), (DY0 + 3.1, 2.2), (DY1 - 3.1, 5.6), (DY1 - 1.2, 1.4))):
    cylinder(f'dcol{k}', M['pgMarble'], 0.42 * S, h * S, P(DX1 - 1.0, yy, ZO + 4.8), segs=16)

# ------------------------------------------------------------------ the Trajaneum's platform on its vaults
X0, Y0, X1, Y1 = TRAJ
pts = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]
add_prism(ST, [ST.verts.new(P(x, y, 30.0)) for x, y in pts], [ST.verts.new(P(x, y, ZTR - 0.3)) for x, y in pts])
box3(SL, X0 - 0.3, Y0 - 0.3, X1 + 0.3, Y1 + 0.3, ZTR - 0.3, ZTR)
for k in range(9):                                                               # the vaults' arches: the south face and the west face
    x = X0 + 2.4 + k * (X1 - X0 - 4.8) / 8
    arch(x, Y0 - 0.02, 35.2, 2.4, 4.6, 0.0, -1.0)
    arch(x, Y0 - 0.02, 40.5, 1.6, 2.4, 0.0, -1.0)
for k in range(9):
    y = Y0 + 2.4 + k * (Y1 - Y0 - 4.8) / 8
    arch(X0 - 0.02, y, 35.2, 2.4, 4.6, -1.0, 0.0)
    arch(X0 - 0.02, y, 40.5, 1.6, 2.4, -1.0, 0.0)
# the temple: podium with its front stair, columns raised again at the front, stumps elsewhere
CXT, CYT = 39.0, 33.0
PX0, PX1, PY0, PY1 = CXT - 8.0, CXT + 8.0, CYT - 10.0, CYT + 10.0
box3(MB, PX0, PY0, PX1, PY1, ZTR - 0.1, ZTR + 2.9)
box3(MB, PX0 - 0.25, PY0 - 0.25, PX1 + 0.25, PY1 + 0.25, ZTR + 2.9, ZTR + 3.2)
for k in range(8):
    box3(MB, PX0 + 2.0, PY0 - 3.4 + k * 0.42, PX1 - 2.0, PY0 + 0.1, ZTR - 0.1, ZTR + 0.36 * (k + 1))
ZC = ZTR + 3.2
HC = 10.0
COLS = []
for k in range(6):
    COLS.append((PX0 + 1.0 + k * (PX1 - PX0 - 2.0) / 5, PY0 + 1.0, 'front'))
for k in range(1, 7):
    for x in (PX0 + 1.0, PX1 - 1.0):
        COLS.append((x, PY0 + 1.0 + k * (PY1 - PY0 - 2.0) / 6, 'side%d' % k))
for k in range(1, 5):
    COLS.append((PX0 + 1.0 + k * (PX1 - PX0 - 2.0) / 5, PY1 - 1.0, 'back'))
for x, y, where in COLS:
    if where == 'front' or where == 'side1':
        column(f'col{x:.0f}{y:.0f}', M['pgMarble'], P(x, y, 0).x, P(x, y, 0).y, P(0, 0, ZC).z, HC * S, 0.6 * S, segs=20)
        lathe(f'capital{x:.0f}{y:.0f}', M['pgMarble'], [(0.62 * S, 0.0), (0.95 * S, 1.2 * S), (0.0, 1.2 * S)], P(x, y, ZC + HC - 0.6), segs=20)
    else:
        cylinder(f'stub{x:.0f}{y:.0f}', M['pgMarble'], 0.6 * S, rng.uniform(0.6, 2.6) * S, P(x, y, ZC), segs=20)
ZE = ZC + HC + 0.5
box3(MB, PX0 + 0.2, PY0 + 0.2, PX1 - 0.2, PY0 + 1.8 + (PY1 - PY0 - 2.0) / 6 + 0.4, ZE, ZE + 1.1)             # the architrave
box3(MB, PX0 + 0.05, PY0 + 0.05, PX1 - 0.05, PY0 + 1.95 + (PY1 - PY0 - 2.0) / 6 + 0.4, ZE + 1.1, ZE + 2.0)    # the frieze and cornice
ped = [(PX0 + 0.05, ZE + 2.0), (PX1 - 0.05, ZE + 2.0), (CXT, ZE + 4.6)]
add_prism(MB, [MB.verts.new(P(x, PY0 + 0.05, z)) for x, z in ped], [MB.verts.new(P(x, PY0 + 1.6, z)) for x, z in ped])
box3(MB, CXT - 4.0, PY0 + 5.0, CXT + 4.0, PY1 - 3.0, ZC, ZC + 1.6)            # the cella's low walls
box3(MB, CXT - 3.4, PY0 + 5.6, CXT + 3.4, PY1 - 3.6, ZC + 0.1, ZC + 1.7)
# the stoas round the platform: columns along the back and the east side
for k in range(12):
    x = X0 + 2.0 + k * (X1 - X0 - 4.0) / 11
    h = 6.0 if k % 3 else 6.0
    if k < 7:
        column(f'stoaN{k}', M['pgMarble'], P(x, Y1 - 2.0, 0).x, P(x, Y1 - 2.0, 0).y, P(0, 0, ZTR).z, 6.0 * S, 0.38 * S, segs=14)
    else:
        cylinder(f'stoaNstub{k}', M['pgMarble'], 0.38 * S, rng.uniform(0.5, 1.6) * S, P(x, Y1 - 2.0, ZTR), segs=14)
box3(MB, X0 + 1.4, Y1 - 2.5, X0 + 2.6 + 6 * (X1 - X0 - 4.0) / 11, Y1 - 1.5, ZTR + 6.0, ZTR + 6.9)
for k in range(10):
    y = Y0 + 4.0 + k * (Y1 - Y0 - 8.0) / 9
    cylinder(f'stoaEstub{k}', M['pgMarble'], 0.38 * S, rng.uniform(0.5, 2.2) * S, P(X1 - 2.0, y, ZTR), segs=14)
box3(ST, X0, Y1 - 0.6, X1, Y1, ZTR - 0.1, ZTR + 3.0)                            # the back wall of the north stoa

# ------------------------------------------------------------------ the Altar of Zeus's foundation and its pines
A0, B0, A1, B1 = ALTAR
box3(ST, A0 + 1.5, B0 + 1.5, A1 - 1.5, B1 - 1.5, ZAL - 0.3, ZAL + 3.2)
box3(SL, A0 + 1.2, B0 + 1.2, A1 - 1.2, B1 - 1.2, ZAL - 0.3, ZAL + 0.6)
for k in range(5):                                                               # the steps of its broad stair, on the west
    box3(SL, A0 + 1.2 - (k + 1) * 0.0, B0 + 4.0, A0 + 1.5 + 4.0 - k * 0.8, B1 - 4.0, ZAL - 0.3, ZAL + 0.6 * (k + 1))

# ------------------------------------------------------------------ olives and pines on the slopes, visitors
OLIVES, PINES = [], []
TREES = []
for _ in range(9000):
    x, y = rng.uniform(-RC, RC) + CX0, rng.uniform(-RC, RC) + CY0
    if rad(x, y) > RC - 4.0 or len(TREES) >= 85:
        continue
    dx, dy = x - OX, y - OY
    if math.hypot(dx, dy) < R1 + 5.0 and abs(math.atan2(dx, dy)) < HALF + 0.12:
        continue
    if TY0 - 6.0 < y < TY1 + 3.0 and XL - 3.0 < x < XR + 3.0:
        continue
    if TRAJ[0] - 4.0 < x < TRAJ[2] + 3.0 and TRAJ[1] - 6.0 < y < TRAJ[3] + 3.0:
        continue
    if ALTAR[0] - 1.0 < x < ALTAR[2] + 1.0 and ALTAR[1] - 3.0 < y < ALTAR[3] + 1.0:
        continue
    if TY0 - 20.0 < y < TY0 - 6.0 and -40.0 < x < 25.0:                         # nothing just in front of the theatre's foot
        continue
    if any(math.hypot(x - a, y - b) < 4.5 for a, b in TREES):
        continue
    TREES.append((x, y))
for k, (x, y) in enumerate(TREES):
    z = H(x, y)
    if k % 4 == 0 and y > TY0:                                                   # an umbrella pine (none in front, where it would cover the terrace)
        h = rng.uniform(8.0, 11.0)
        bar(f'pine{k}', M['trunk'], P(x, y, z - 0.3), P(x + 0.5, y, z + h * 0.8), 0.3 * S)
        for j in range(12):
            a = rng.uniform(0, 2 * math.pi)
            d = rng.uniform(0.0, 3.2)
            PINES.append((P(x + 0.5 + d * math.cos(a), y + d * math.sin(a), z + h + rng.uniform(-0.6, 0.4)).to_tuple(), rng.uniform(1.6, 2.2) * S, 0.42))
        continue
    h = rng.uniform(3.6, 5.0)
    bar(f'olive{k}', M['trunk'], P(x, y, z - 0.3), P(x, y, z + h * 0.5), 0.32 * S)
    for j in range(5):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0.0, 1.3)
        OLIVES.append((P(x + d * math.cos(a), y + d * math.sin(a), z + h * rng.uniform(0.65, 0.95)).to_tuple(), rng.uniform(1.3, 1.8) * S, 0.8))
for x, y in ((35.0, -7.0), (45.0, 1.0)):                                        # the altar's two pines
    h = 10.0
    bar(f'altarpine{x:.0f}', M['trunk'], P(x, y, ZAL + 3.0), P(x + 0.4, y, ZAL + 3.0 + h * 0.8), 0.3 * S)
    for j in range(12):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0.0, 3.2)
        PINES.append((P(x + 0.4 + d * math.cos(a), y + d * math.sin(a), ZAL + 3.0 + h + rng.uniform(-0.6, 0.4)).to_tuple(), rng.uniform(1.6, 2.2) * S, 0.42))
blob_cloud('olives', M['pgOlive'], OLIVES, subdivisions=2)
blob_cloud('pines', M['pgPine'], PINES, subdivisions=2)

SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(-30.0, -20.0, ZO), (-8.0, -24.0, ZO), (10.0, -21.0, ZO), (25.0, -18.0, ZO), (-45.0, -22.0, ZO), (-16.0, -16.0, ZO),
         (30.0, 22.0, ZTR), (36.0, 19.0, ZTR), (48.0, 20.0, ZTR), (27.0, 42.0, ZTR)]
for k in range(10):                                                              # people on the seats
    a = rng.uniform(-HALF + 0.1, HALF - 0.1)
    i = rng.randrange(2, ROWS - 2)
    r, z = PROFILE[2 + 2 * i]
    SPOTS.append((OX + (r - TREAD * 0.4) * math.sin(a), OY + (r - TREAD * 0.4) * math.cos(a), z))
for k, (x, y, z) in enumerate(SPOTS):
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.0015)

windows('openings', M['shadow'], WIN, depth=0.004)
finish('stone', ST, M['pgStone'], smooth_sides=False)
finish('stoneLight', SL, M['pgStoneLight'], smooth_sides=False)
finish('marble', MB, M['pgMarble'], smooth_sides=False)

R = Matrix.Rotation(math.radians(-22.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE) + [land]:
    ob.matrix_world = R @ ob.matrix_world
render('pergamon')
