# The Guiana Space Centre in the high-quality look (hq.py, parts.py), laid out in metres: Europe's spaceport at
# Kourou, French Guiana, and the launch zone ELA-3. An Ariane 5 standing on its mobile launch table: the white
# core stage, the black band of the upper stage and the white fairing, the two solid boosters with their dark
# rings and the struts holding them; the lattice umbilical mast beside it with its arms; the table over the
# flame trench in the concrete deck, the rails it came along; the four lightning masts round the pad with the
# wires strung between their tops; the tall water tower that drowns the noise of the launch; the propellant
# tanks and a service building; roads, savanna and the rainforest all round. The water tower and the tanks stand
# far nearer the pad than they do, and the water tower is drawn a little shorter than it is.
# Run: blender -b --factory-startup -P kourou-space-centre.py -- kourou-space-centre-1024.png 1024 kourou-space-centre.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='grass')
rng = random.Random(1979)
PL = Plan(0.027, origin=(0.0, 0.0))
S = PL.S
M['kWhite'] = material('kWhite', '#f1f1ee', 0.45, vary='#e4e4e0', vary_scale=4, bump=0.05, bump_scale=60)
M['kBlack'] = material('kBlack', '#262729', 0.5)
M['kGrey'] = material('kGrey', '#8f949a', 0.55, metallic=0.4)
M['kSteel'] = material('kSteel', '#6c737b', 0.5, metallic=0.6)
M['kTable'] = cavity(material('kTable', '#5b6168', 0.6, metallic=0.4, vary='#4f555c', vary_scale=8), 0.02, 0.5)
M['kConcrete'] = cavity(masonry('kConcrete', '#c4c3bd', '#a9a8a2', scale=40, rough=0.9, vary='#b8b7b0'), 0.02, 0.5)
M['kRoad'] = material('kRoad', '#5d5f62', 0.9, vary='#55575a', vary_scale=40, bump=0.2, bump_scale=600)
M['kBallast'] = material('kBallast', '#8c8a84', 0.95, vary='#7a7872', vary_scale=200, bump=0.6, bump_scale=900)
M['kSleeper'] = material('kSleeper', '#6b5b4a', 0.9)
M['kRail'] = material('kRail', '#9aa0a6', 0.35, metallic=0.8)
M['kRed'] = material('kRed', '#c83a2c', 0.4, emission=('#ff4a35', 1.5))
M['kBlue'] = material('kBlue', '#2f5f9e', 0.5)
M['kTower'] = cavity(material('kTower', '#d9d8d2', 0.8, vary='#c7c6bf', vary_scale=10, bump=0.2, bump_scale=200), 0.02, 0.5)
M['kGlass'] = material('kGlass', '#3d5566', 0.15, coat=0.6)
M['kForest'] = [material(f'kForest{k}', c, 0.85, vary=c, vary_scale=12, bump=0.4, bump_scale=80) for k, c in enumerate(('#2f6b2c', '#3b7a33', '#28602a', '#467f37'))]
BEFORE = set(bpy.data.objects)
K = Kit(PL)

U, D = (0.85, -0.53), (0.53, 0.85)                                                                 # across the screen, and away from it
A = math.atan2(U[1], U[0])


def at(u, v):
    return (u * U[0] + v * D[0], u * U[1] + v * D[1])


def rect(cu, cv, w, d):
    return [at(cu + su * w / 2, cv + sv * d / 2) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def lattice(cx, cy, w, z0, z1, step, role, a=0.0, post=0.45, rod=0.28):
    """A square lattice tower: its four posts, a ring of beams every `step` metres, a brace across each face between."""
    ca, sa, hw = math.cos(a), math.sin(a), w / 2

    def p(u, v):
        return (cx + u * ca - v * sa, cy + u * sa + v * ca)

    for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        K.turned_box(role, *p(su * hw, sv * hw), post, post, z0, z1, a)
    n = max(1, round((z1 - z0) / step))
    for k in range(n + 1):
        z = z0 + (z1 - z0) * k / n
        for s in (-1, 1):
            K.turned_box(role, *p(0.0, s * hw), w - post, rod, z - rod / 2, z + rod / 2, a)
            K.turned_box(role, *p(s * hw, 0.0), rod, w - post, z - rod / 2, z + rod / 2, a)
    e, t = hw - post / 2, rod * 1.5
    for k in range(n):
        za, zb = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
        prof = [(-e, za), (-e + t, za), (e, zb), (e - t, zb)] if k % 2 == 0 else [(e, za), (e - t, za), (-e, zb), (-e + t, zb)]
        for fx, fy in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
            nx, ny = fx * ca - fy * sa, fx * sa + fy * ca
            fcx, fcy = p(fx * hw, fy * hw)
            K.relief(role, fcx, fcy, nx, ny, -rod * 0.35, rod * 0.35, prof)


# ------------------------------------------------------------------ the deck, the flame trench, the rails, the roads
ZT = 8.0                                                                                           # the launch table's top
slab('deck', M['kConcrete'], [PL.xy(*q) for q in rect(0.0, 0.0, 64.0, 46.0)], G - 0.003, G + 0.0009, margin=0.006)
slab('road', M['kRoad'], [PL.xy(*q) for q in (at(30.0, -6.0), at(80.0, -6.0), at(80.0, 2.0), at(30.0, 2.0))], G - 0.003, G + 0.0008, margin=0.006, ground=False)
slab('road2', M['kRoad'], [PL.xy(*q) for q in (at(-6.0, 22.0), at(2.0, 22.0), at(2.0, 80.0), at(-6.0, 80.0))], G - 0.003, G + 0.0008, margin=0.006, ground=False)
K.solid('dark', rect(0.0, 0.0, 50.0, 9.0), -0.2, 0.08)                                            # the flame trench under the table
for s in (-1, 1):
    K.solid('concrete', rect(0.0, s * 5.4, 50.0, 1.8), -0.2, 1.4)
    K.solid('concrete', rect(s * 25.9, 0.0, 1.8, 12.6), -0.2, 1.4)
for u in (-4.5, 4.5):                                                                              # the rails the table came along
    a0, a1 = at(u, -9.0), at(u, -80.0)
    K.railway(a0[0], a0[1], a1[0], a1[1], M['kBallast'], gauge=2.6)

# ------------------------------------------------------------------ the launch table, the umbilical mast and its arms
K.turned_box('table', 0.0, 0.0, 22.0, 18.0, 1.2, ZT, A)
for face, (nx, ny), L in ((lambda q: at(q, -9.0), (-D[0], -D[1]), 22.0), (lambda q: at(-11.0, q), (-U[0], -U[1]), 18.0)):
    for k in range(6):
        K.opening('dark', *face(-L / 2 + L * (k + 0.5) / 6), 2.4, L / 6 - 1.0, ZT - 3.6, nx, ny, 'rect', 0.2)
MU, MV = -6.4, 7.7                                                                                 # the umbilical mast
MX, MY = at(MU, MV)
lattice(MX, MY, 6.0, ZT, ZT + 46.0, 3.3, 'steel', A, post=0.6, rod=0.38)
ARM = math.atan2(-MY, -MX)
for z in (ZT + 12.0, ZT + 28.0, ZT + 38.0):                                                        # its platforms and arms
    K.turned_box('table', MX, MY, 7.4, 7.4, z - 0.5, z, A)
    K.turned_box('table', *at(MU * 0.49, MV * 0.49), 4.8, 1.1, z + 0.2, z + 1.2, ARM)
K.turned_box('table', MX, MY, 7.4, 7.4, ZT + 45.8, ZT + 46.6, A)

# ------------------------------------------------------------------ Ariane 5: the core, its upper stage, the fairing, the boosters
lathe('core', M['kWhite'], [(2.7 * S, -0.5 * S), (2.7 * S, 30.0 * S), (0.0, 30.0 * S)], PL.p(0.0, 0.0, ZT), segs=48, smooth=True)
lathe('upper', M['kBlack'], [(2.73 * S, 29.9 * S), (2.73 * S, 33.4 * S), (0.0, 33.4 * S)], PL.p(0.0, 0.0, ZT), segs=48, smooth=True)
lathe('veb', M['kGrey'], [(2.75 * S, 33.3 * S), (2.75 * S, 34.0 * S), (0.0, 34.0 * S)], PL.p(0.0, 0.0, ZT), segs=48, smooth=True)
lathe('fairing', M['kWhite'], [(r * S, z * S) for r, z in ((2.73, 33.95), (2.73, 43.0), (2.62, 45.4), (2.25, 47.8), (1.6, 50.0), (0.8, 51.5), (0.25, 52.1), (0.0, 52.2))],
      PL.p(0.0, 0.0, ZT), segs=48, smooth=True)
for z0 in (12.0, 22.5):
    lathe(f'coreBand{z0:.0f}', M['kGrey'], [(2.72 * S, z0 * S), (2.72 * S, (z0 + 0.35) * S), (0.0, (z0 + 0.35) * S)], PL.p(0.0, 0.0, ZT), segs=48, smooth=True)
K.turned_box('grey', *at(0.0, -2.75), 0.55, 0.4, ZT + 1.6, ZT + 29.9, A)               # the cable duct up the core
lathe('coreRing', M['kGrey'], [(2.73 * S, 0.0), (2.73 * S, 1.6 * S), (0.0, 1.6 * S)], PL.p(0.0, 0.0, ZT), segs=48, smooth=True)
for s in (-1, 1):
    bx, by = at(s * 4.45, 0.0)
    lathe(f'booster{s}', M['kWhite'], [(r * S, z * S) for r, z in ((1.85, -0.5), (1.85, 1.0), (1.55, 2.4), (1.55, 29.4), (1.42, 30.9), (1.05, 32.3), (0.5, 33.2), (0.0, 33.5))],
          PL.p(bx, by, ZT), segs=40, smooth=True)
    for z0, z1 in ((2.4, 3.2), (26.8, 27.5)):
        lathe(f'boosterRing{s}{z0}', M['kBlack'], [(1.58 * S, z0 * S), (1.58 * S, z1 * S), (0.0, z1 * S)], PL.p(bx, by, ZT), segs=40, smooth=True)
    K.turned_box('grey', *at(s * 4.45, -1.6), 0.4, 0.3, ZT + 3.2, ZT + 26.8, A)
    for z in (3.6, 27.9):                                                                          # the struts to the core
        K.turned_box('grey', *at(s * 3.0, 0.0), 1.8, 0.7, ZT + z, ZT + z + 0.6, A)

# ------------------------------------------------------------------ the lightning masts and the wires between their tops
MASTS = [(0.0, -36.0), (36.0, 0.0), (0.0, 36.0), (-36.0, 0.0)]
ZM = 49.0
for x, y in MASTS:
    K.box('concrete', x - 2.4, y - 2.4, x + 2.4, y + 2.4, -0.2, 1.0)
    lattice(x, y, 2.2, 0.9, ZM, 3.5, 'mast', 0.0, post=0.4, rod=0.26)
    K.box('mast', x - 1.6, y - 1.6, x + 1.6, y + 1.6, ZM - 0.3, ZM + 0.3)
    bar(f'rod{x:.0f}{y:.0f}', M['kSteel'], PL.p(x, y, ZM), PL.p(x, y, ZM + 5.0), 0.3 * S)
    K.blob('light', x, y, ZM + 5.2, 0.55)
for (x0, y0), (x1, y1) in zip(MASTS, MASTS[1:] + MASTS[:1]):
    tube(f'wire{x0:.0f}{y0:.0f}', M['kSteel'], [PL.p(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, ZM - 4.5 * math.sin(math.pi * t)) for t in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)], 0.22 * S)

# ------------------------------------------------------------------ the water tower, the propellant tanks, a service building
WX, WY = at(-26.0, 22.0)
lathe('waterTower', M['kTower'], [(r * S, z * S) for r, z in ((3.2, -0.2), (2.7, 3.0), (2.4, 30.0), (3.0, 32.0), (5.0, 35.0), (5.3, 40.0), (5.0, 41.2), (1.6, 42.0), (0.0, 42.2))],
      PL.p(WX, WY, 0.0), segs=40, smooth=True)
for z in (12.0, 22.0):
    lathe(f'towerRing{z:.0f}', M['kGrey'], [(2.7 * S, z * S), (2.7 * S, (z + 0.6) * S), (0.0, (z + 0.6) * S)], PL.p(WX, WY, 0.0), segs=40, smooth=True)
lathe('towerBand', M['kBlue'], [(5.32 * S, 36.6 * S), (5.32 * S, 37.8 * S), (0.0, 37.8 * S)], PL.p(WX, WY, 0.0), segs=40, smooth=True)
SX, SY = at(31.0, 12.0)                                                                            # the hydrogen sphere on its legs
for k in range(8):
    a = k * math.pi / 4
    K.box('grey', SX + 5.6 * math.cos(a) - 0.3, SY + 5.6 * math.sin(a) - 0.3, SX + 5.6 * math.cos(a) + 0.3, SY + 5.6 * math.sin(a) + 0.3, -0.2, 6.0)
lathe('sphere', M['kWhite'], [(7.0 * S * math.sin(t), (11.0 - 7.0 * math.cos(t)) * S) for t in [k * math.pi / 16 for k in range(17)]], PL.p(SX, SY, 0.0), segs=40, smooth=True)
for k in range(2):                                                                                 # the oxygen tanks lying on their saddles
    cx, cy = at(26.0, -12.0 - k * 6.0)
    for su in (-1, 1):
        K.turned_box('concrete', *at(26.0 + su * 4.5, -12.0 - k * 6.0), 1.0, 4.4, -0.2, 2.2, A)
    lathe(f'tank{k}', M['kWhite'], [(r, z) for r, z in ((1.2, -7.9), (2.0, -7.4), (2.4, -6.6), (2.4, 6.6), (2.0, 7.4), (1.2, 7.9), (0.0, 8.1))], (0.0, 0.0, 0.0), segs=32,
          smooth=True, matrix=Matrix.Translation(PL.p(cx, cy, 4.0)) @ Matrix.Rotation(A, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Diagonal((S, S, S, 1.0)))
BX, BY = at(38.0, -8.0)
K.turned_box('white', BX, BY, 16.0, 9.0, -0.2, 7.0, A)
K.turned_box('blue', BX, BY, 16.3, 9.3, 5.6, 6.4, A)
K.turned_box('grey', BX, BY, 16.4, 9.4, 7.0, 7.4, A)
for k in range(5):
    K.opening('glass', *at(38.0 - 6.4 + k * 3.2, -12.5), 1.6, 1.8, 2.6, -D[0], -D[1], 'rect', 0.2)

# ------------------------------------------------------------------ the rainforest, kept back from the front
TREES = {k: [] for k in range(4)}
for k in range(900):
    a, r = rng.uniform(0.0, 6.283), rng.uniform(38.0, 56.0)
    x, y = r * math.cos(a), r * math.sin(a)
    if 0.53 * x + 0.85 * y < -16.0 or min(math.hypot(x - mx, y - my) for mx, my in MASTS) < 6.0:
        continue
    u, v = 0.85 * x - 0.53 * y, 0.53 * x + 0.85 * y
    if (-7.0 < u < 3.0 and v > 20.0) or (u > 20.0 and -24.0 < v < 20.0) or (-34.0 < u < -18.0 and 14.0 < v < 30.0):
        continue
    h = rng.uniform(7.0, 13.0)
    for j in range(rng.randint(4, 7)):
        bx, by, br = x + rng.uniform(-2.6, 2.6), y + rng.uniform(-2.6, 2.6), rng.uniform(1.5, 2.5)
        if PL.r(bx, by) + br < PL.reach - 0.5:
            TREES[k % 4].append((PL.p(bx, by, h + rng.uniform(-1.5, 1.5)).to_tuple(), br * S, 0.75))
for k, blobs in TREES.items():
    blob_cloud(f'forest{k}', M['kForest'][k], blobs, subdivisions=3)
K.people([at(36.0 + rng.uniform(-6.0, 6.0), -15.0 + rng.uniform(-1.5, 1.5)) for _ in range(4)], PL.people_scale(), seed=1979)

K.build({'dark': M['shadow'], 'concrete': M['kConcrete'], 'table': M['kTable'], 'steel': M['kSteel'], 'grey': M['kGrey'], 'mast': M['kGrey'],
         'ballast': M['kBallast'], 'sleeper': M['kSleeper'], 'rail': M['kRail'], 'white': M['kWhite'], 'blue': M['kBlue'], 'glass': M['kGlass'], 'light': M['kRed']})
render('kourou-space-centre')
