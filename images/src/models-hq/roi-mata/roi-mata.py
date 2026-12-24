# Chief Roi Mata's Domain in the high-quality look (hq.py, parts.py), laid out in metres and drawn
# close, after the toon: Vanuatu's sites of the great chief off Efate. In the middle Hat Island
# (Artok, Eretoka), where he lies: its forested crown on a broad low brim like a hat's, palms and
# trees round the brim, and on the brim's open front the burial ground's pairs of standing stones,
# with a reef and its broken surf round the island, the reef running on to the right. Behind on the
# left Lelepa's limestone headland: a curving plan with rounded shoulders, its strata and fluting,
# a wave-cut notch along the water, its forest rising unevenly and spilling over the edges, and in
# its front the great dark mouth of Fels Cave over a little shelf. Along the front Efate's curving
# shore, a beach of changing width, dark rocks at the water, a grassy bank with low scrub: Mangaas,
# the chief's residence, under a great banyan with its hanging roots, three standing stones beside
# it, palms. An outrigger canoe in the shallows, visitors.
# The ground is one piece with the base, the sea, the reefs and the land cut straight at its edge.
# Run: blender -b --factory-startup -P roi-mata.py -- roi-mata-1024.png 1024 roi-mata.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.05, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1019)

M['rmDeep'] = material('rmDeep', '#2a8cbc', 0.05, vary='#3a9cc6', vary_scale=3, coat=0.7, bump=0.08, bump_scale=40)
M['rmShallow'] = material('rmShallow', '#3fbcc4', 0.05, vary='#55c8c6', vary_scale=3, coat=0.7, bump=0.08, bump_scale=40)
M['rmReef'] = material('rmReef', '#86d2c4', 0.3, vary='#a3dccb', vary_scale=8, coat=0.4, bump=0.4, bump_scale=90)
M['rmSand'] = material('rmSand', '#ecdfbd', 0.95, vary='#e0d2ad', vary_scale=60, bump=0.2, bump_scale=500)
M['rmGrass'] = material('rmGrass', '#6aa64a', 0.95, vary='#88b95c', vary_scale=18, bump=0.7, bump_scale=160)
M['rmGrassDark'] = material('rmGrassDark', '#5a9442', 0.95, vary='#6aa24c', vary_scale=18, bump=0.8, bump_scale=160)
M['rmFloor'] = material('rmFloor', '#3f7a3a', 0.95, vary='#4a8442', vary_scale=10, bump=0.4, bump_scale=200)
M['rmCliff'] = banded(material('rmCliff', '#b2a78f', 0.9, vary='#9f947c', vary_scale=24, bump=0.9, bump_scale=110), 'Z', 5.2, 0.75)
M['rmCave'] = material('rmCave', '#1c1917', 0.95)
M['rmCaveMouth'] = material('rmCaveMouth', '#3a332d', 0.95, vary='#463e36', vary_scale=24, bump=0.6, bump_scale=120)
M['rmCanopy'] = material('rmCanopy', '#2f6f3a', 0.85, vary='#3b7d42', vary_scale=12, bump=0.5, bump_scale=120)
M['rmCanopyLight'] = material('rmCanopyLight', '#4f9446', 0.85, vary='#5ea24f', vary_scale=12, bump=0.5, bump_scale=120)
M['rmScrub'] = material('rmScrub', '#4d8a3e', 0.9, vary='#5d9848', vary_scale=10, bump=0.5, bump_scale=120)
M['rmBark'] = material('rmBark', '#7d6e5c', 0.9, vary='#6e604f', vary_scale=30, bump=0.7, bump_scale=150)
M['rmStone'] = material('rmStone', '#8a8478', 0.9, vary='#7b766b', vary_scale=30, bump=0.7, bump_scale=160)
M['rmRockDark'] = material('rmRockDark', '#5a5550', 0.9, vary='#67615b', vary_scale=20, bump=0.8, bump_scale=120)
M['rmFoam'] = material('rmFoam', '#eef8f6', 0.5)
M['rmPalm'] = material('rmPalm', '#5f9a3c', 0.8, vary='#6ea846', vary_scale=10, bump=0.3, bump_scale=120)
M['rmHull'] = material('rmHull', '#7a5236', 0.8, vary='#6c4830', vary_scale=30, bump=0.3, bump_scale=200)

WATER = -0.6
HC = (3.0, 1.0)                                     # Hat Island's brim: its centre and half-axes
BRIM_A, BRIM_B = 15.0, 10.0
CC = (3.0, 3.0)                                     # its crown: centre, half-axes, height above the brim
CROWN_A, CROWN_B, CROWN_H = 8.0, 5.4, 9.0
RC = (15.0, 9.0)                                    # the reef running on to the right and behind
RA, RB = 13.0, 10.0
LC = (-13.0, 14.5)                                  # Lelepa: centre, half-axes, the top of its cliff
LEL_A, LEL_B, LEL_H = 8.0, 5.8, 8.4
CAVE_T = -0.5 * math.pi                             # Fels Cave's place round the headland: its front


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def shore(X):
    return -19.5 + 2.2 * math.sin(X / 6.0 + 0.4) + 1.2 * math.sin(X / 2.7) + 0.008 * X * X


def beach_w(X):
    return 4.0 + 2.0 * math.sin(X / 5.0 + 1.0)


def efate(X, Y):
    d, w = shore(X) - Y, beach_w(X)
    roll = 0.3 * math.sin(X / 3.3) * math.cos(Y / 2.9) * sst(w + 1.0, w + 4.0, d)
    return WATER + 0.6 * sst(-2.0, 1.0, d) + 0.4 * sst(1.0, w, d) + 0.9 * sst(w, w + 2.5, d) + roll


def hat_q(X, Y):
    return ((X - HC[0]) / BRIM_A) ** 2 + ((Y - HC[1]) / BRIM_B) ** 2


def crown_q(X, Y):
    return ((X - CC[0]) / CROWN_A) ** 2 + ((Y - CC[1]) / CROWN_B) ** 2


def hat(X, Y):
    q, c = hat_q(X, Y), crown_q(X, Y)
    brim = WATER + 0.6 * (1.0 - sst(0.95, 1.12, q)) + 0.8 * (1.0 - sst(0.7, 0.95, q))
    top = (CROWN_H + 0.4 * math.sin(X / 1.7) * math.cos(Y / 2.1)) * (1.0 - sst(0.15, 1.0, c))
    return brim + top


def lel_n(t):
    return 1.0 + 0.1 * math.sin(2 * t + 0.5) + 0.07 * math.sin(3 * t + 1.9) + 0.035 * math.sin(5 * t + 0.3)


def from_cave(t):
    return abs(math.atan2(math.sin(t - CAVE_T), math.cos(t - CAVE_T)))


FRONT_Y = LC[1] + LEL_B * lel_n(CAVE_T) * math.sin(CAVE_T)


def lel_plan(t):
    """Lelepa's outline at the angle t: a curving plan, its front straightened round the cave."""
    x = LC[0] + LEL_A * lel_n(t) * math.cos(t)
    y = LC[1] + LEL_B * lel_n(t) * math.sin(t)
    return x, FRONT_Y + (y - FRONT_Y) * sst(0.5, 0.8, from_cave(t))


def lel_t(X, Y):
    return math.atan2((Y - LC[1]) / LEL_B, (X - LC[0]) / LEL_A)


def lel_s(X, Y):
    """How far outside Lelepa's cliff a point lies, in its own measure: 0 at the cliff."""
    return math.hypot((X - LC[0]) / LEL_A, (Y - LC[1]) / LEL_B) - lel_n(lel_t(X, Y))


def ground(X, Y):
    shelf = WATER + 0.75 * (1.0 - sst(0.16, 0.24, lel_s(X, Y))) * (1.0 - sst(0.6, 0.75, from_cave(lel_t(X, Y))))
    return max(efate(X, Y), hat(X, Y), shelf)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    h = ground(X, Y)
    q, d, s = hat_q(X, Y), shore(X) - Y, lel_s(X, Y)
    if h < WATER + 0.03:
        if 1.12 < q < 1.6 or -3.2 < d < -1.0 or s < 0.45 or ((X - RC[0]) / RA) ** 2 + ((Y - RC[1]) / RB) ** 2 < 1.0:
            return 2
        if q < 2.4 or d > -8.0 or s < 1.0:
            return 1
        return 0
    if crown_q(X, Y) < 1.0:
        return 6
    if h < 0.35:
        return 3
    if math.sin(X / 2.3 + 0.7) * math.cos(Y / 1.9) + 0.5 * math.sin(X / 1.1 - Y / 1.3) > 0.45:
        return 7
    return 4


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, [M['rmDeep'], M['rmShallow'], M['rmReef'], M['rmSand'], M['rmGrass'], M['rmCliff'], M['rmFloor'],
                                                              M['rmGrassDark']], pick, rings=340, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rock(name, x, y, z, r, tall, k, mat):
    """A rounded stone, its surface gently lumpy, standing tall times its width."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts:
        n = v.co.normalized()
        f = r * (1.0 + 0.1 * math.sin(3.1 * n.x + k) * math.cos(2.7 * n.y + 2 * k) + 0.06 * math.sin(5.3 * n.z + 3 * k))
        v.co = PL.p(x + f * n.x, y + 0.7 * f * n.y, z + r * tall * 0.85 + f * tall * n.z)
    finish(name, bm, M[mat], smooth_all=True)


# ------------------------------------------------------------------ the surf on the reefs' outer edges, in uneven broken patches
def brim_at(f, t):
    return HC[0] + f * BRIM_A * math.cos(t), HC[1] + f * BRIM_B * math.sin(t)


def reef_at(f, t):
    return RC[0] + f * RA * math.cos(t), RC[1] + f * RB * math.sin(t)


def lel_at(f, t):
    return LC[0] + (lel_n(t) + f) * LEL_A * math.cos(t), LC[1] + (lel_n(t) + f) * LEL_B * math.sin(t)


def shore_at(f, t):
    return t, shore(t) + f


def surf(at, t0, t1, f0, f1, gap, skip):
    """Patches of surf along a curve from t0 to t1, between f0 and f1, each a lens of uneven width."""
    t = t0
    while t < t1:
        dt = rng.uniform(1.0, 1.8) * gap
        if rng.random() > skip:
            fr = (0.0, 0.33, 0.67, 1.0)
            inner = [at(f0 + rng.uniform(0.0, 0.15) * (f1 - f0), t + dt * u) for u in fr]
            outer = [at(f0 + (f1 - f0) * (0.25 + 0.75 * math.sin(math.pi * u)) * rng.uniform(0.7, 1.1), t + dt * u) for u in reversed(fr)]
            K.clipped('foam', inner + outer, WATER - 0.1, WATER + 0.04)
        t += dt + rng.uniform(0.15, 0.5) * gap


surf(brim_at, 0.0, 2 * math.pi, 1.24, 1.3, math.radians(5.0), 0.15)
surf(reef_at, math.radians(-40.0), math.radians(150.0), 0.98, 1.03, math.radians(4.0), 0.2)
surf(lel_at, 0.0, 2 * math.pi, 0.42, 0.5, math.radians(5.0), 0.2)
surf(shore_at, -32.0, 32.0, 2.9, 3.4, 2.2, 0.15)

# ------------------------------------------------------------------ Hat Island: the forest on its crown, the trees round its brim, the burial ground
CANOPY, LIGHT = [], []
for i in range(-6, 7):
    for j in range(-5, 6):
        X, Y = CC[0] + 1.3 * i + rng.uniform(-0.4, 0.4), CC[1] + 1.0 * j + rng.uniform(-0.3, 0.3)
        if crown_q(X, Y) < 1.02:
            r = rng.uniform(1.3, 2.0)
            if rng.random() < 0.35:
                LIGHT.append((PL.p(X, Y, hat(X, Y) + 0.3 * r), r * S, 0.85))
            else:
                CANOPY.append((PL.p(X, Y, hat(X, Y) + 0.3 * r), r * S, 0.85))
BRIM_PALMS = []
for k, deg in enumerate((-22.0, -6.0, 10.0, 26.0, 42.0, 58.0, 74.0, 90.0, 106.0, 122.0, 138.0, 154.0, 205.0)):    # round the brim, its front left open
    X, Y = brim_at(0.8, math.radians(deg + rng.uniform(-3.0, 3.0)))
    if k % 3 == 1:
        BRIM_PALMS.append((X, Y))
    else:
        r = rng.uniform(1.3, 1.7)
        z = hat(X, Y)
        cylinder(f'brimTrunk{k}', M['trunk'], 0.18 * S, 2.4 * S, PL.p(X, Y, z - 0.2), segs=8, r2=0.12 * S)
        for a in range(4):
            LIGHT.append((PL.p(X + 0.65 * math.cos(a * 1.7 + k), Y + 0.65 * math.sin(a * 1.7 + k), z + 2.8 + 0.4 * (a % 2)), r * 0.75 * S, 0.85))
blob_cloud('canopy', M['rmCanopy'], CANOPY, subdivisions=2)
blob_cloud('canopyLight', M['rmCanopyLight'], LIGHT, subdivisions=2)
for X, Y in BRIM_PALMS:
    K.palm(X, Y, rng.uniform(5.5, 7.0), hat(X, Y))
for k, (x, y, r, tall) in enumerate(((2.6, -6.4, 0.34, 2.1), (3.4, -6.6, 0.28, 1.6), (4.6, -5.4, 0.36, 2.3), (5.4, -5.5, 0.28, 1.7), (6.6, -6.4, 0.38, 2.4),
                                     (7.4, -6.2, 0.3, 1.8), (8.6, -5.0, 0.34, 2.1), (9.4, -4.8, 0.28, 1.5), (10.4, -3.6, 0.32, 1.9), (11.1, -3.2, 0.27, 1.4),
                                     (5.2, -3.6, 0.3, 1.6), (7.8, -3.9, 0.3, 1.7))):
    rock(f'burialStone{k}', x, y, hat(x, y) - 0.3, 1.56 * r, 1.5 * tall, k, 'rmStone')

# ------------------------------------------------------------------ Lelepa: its limestone headland, Fels Cave, its forest
# (height, the cliff's own in-and-out there, the shoulder's rounding, how strongly fluted)
LEVELS = ((WATER - 0.3, 0.95, 1.0, 1.0), (WATER + 0.1, 0.9, 1.0, 0.6), (WATER + 0.5, 0.885, 1.0, 0.5), (WATER + 1.0, 0.92, 1.0, 0.8), (WATER + 1.5, 0.98, 1.0, 1.0),
          (1.3, 1.0, 1.0, 1.0), (3.0, 1.0, 1.0, 1.0), (3.2, 0.97, 1.0, 1.0), (5.2, 0.97, 1.0, 1.0), (5.4, 0.945, 1.0, 1.0), (6.5, 0.945, 1.0, 0.8),
          (7.1, 0.945, 0.975, 0.4), (7.6, 0.945, 0.94, 0.1), (8.0, 0.945, 0.88, 0.0), (8.25, 0.945, 0.8, 0.0), (LEL_H, 0.945, 0.7, 0.0))
rings = []
for z, own, shoulder, flute in LEVELS:
    ring = []
    for k in range(352):
        t = 2 * math.pi * k / 352
        x, y = lel_plan(t)
        w = sst(0.55, 0.85, from_cave(t))
        g = (1.0 + w * (own - 1.0)) * shoulder * (1.0 + w * flute * 0.035 * math.sin(44 * t + 0.6 * math.sin(7 * t)))
        ring.append(PL.p(LC[0] + (x - LC[0]) * g, LC[1] + (y - LC[1]) * g, z))
    rings.append(ring)
loft('lelepaCliff', M['rmCliff'], rings)
K.solid('lelTop', [(LC[0] + 0.69 * (x - LC[0]), LC[1] + 0.69 * (y - LC[1])) for x, y in (lel_plan(2 * math.pi * k / 80) for k in range(80))], LEL_H - 0.1, LEL_H + 0.06)
CW = 3.0
for name, size, d1 in (('caveMouth', 1.0, 0.12), ('cave', 0.8, 0.14)):                      # a ragged mouth, darker deeper in
    CAVE = [(CW * size * (u / 3.0 - 1.0), 0.1 + 0.25 * math.sin(4.0 * u) ** 2) for u in (0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5)]
    CAVE += [(CW * size * (1.0 + 0.08 * math.sin(7.0 * t) + 0.05 * math.sin(13.0 * t)) * math.cos(t),
              0.4 + size * 4.4 * (1.0 + 0.07 * math.sin(6.0 * t + 1.0)) * math.sin(t) ** 0.8) for t in (math.pi * k / 20 for k in range(21))]
    K.relief(name, LC[0], FRONT_Y, 0.0, -1.0, -1.0, d1, CAVE)
TOP, LTOP = [], []
for i in range(-6, 7):
    for j in range(-5, 6):
        X, Y = LC[0] + 1.35 * i + rng.uniform(-0.4, 0.4), LC[1] + 1.1 * j + rng.uniform(-0.3, 0.3)
        if lel_s(X, Y) < -0.3:
            r = rng.uniform(1.3, 2.3)
            if rng.random() < 0.3:
                LTOP.append((PL.p(X, Y, LEL_H + 0.25 * r + rng.uniform(0.0, 1.4)), r * S, 0.85))
            else:
                TOP.append((PL.p(X, Y, LEL_H + 0.25 * r + rng.uniform(0.0, 1.0)), r * S, 0.85))
t = 0.0
while t < 2 * math.pi:                                                                      # the canopy spilling over the shoulders, here and there
    x, y = lel_plan(t)
    f = rng.uniform(0.84, 0.96)
    TOP.append((PL.p(LC[0] + (x - LC[0]) * f, LC[1] + (y - LC[1]) * f, rng.uniform(6.3, 7.9)), rng.uniform(0.9, 1.5) * S, 0.85))
    t += rng.uniform(0.15, 0.55)
for k in range(9):                                                                          # bushes hanging in the fluted face, away from the cave
    t = CAVE_T + 0.9 + 4.4 * k / 8
    x, y = lel_plan(t)
    LTOP.append((PL.p(LC[0] + (x - LC[0]) * 1.04, LC[1] + (y - LC[1]) * 1.04, rng.uniform(3.4, 6.0)), rng.uniform(0.7, 1.0) * S, 0.8))
blob_cloud('lelepaForest', M['rmCanopy'], TOP, subdivisions=2)
blob_cloud('lelepaForestLight', M['rmCanopyLight'], LTOP, subdivisions=2)

# ------------------------------------------------------------------ Mangaas on Efate's shore: the banyan, its standing stones, palms, rocks, scrub
BX, BY = -12.5, -19.5
bz = ground(BX, BY)
lathe('banyanTrunk', M['rmBark'], [(2.1 * S, -0.3 * S), (1.7 * S, 0.2 * S), (1.25 * S, 1.2 * S), (1.1 * S, 2.8 * S), (1.2 * S, 4.0 * S), (1.65 * S, 4.8 * S), (0.4 * S, 5.4 * S)],
      PL.p(BX, BY, bz), segs=24, smooth=True)
for k in range(9):                                                                          # buttress roots and branches
    a = 2 * math.pi * k / 9 + 0.3
    bar(f'banyanButtress{k}', M['rmBark'], PL.p(BX + 0.8 * math.cos(a), BY + 0.8 * math.sin(a), bz + 2.2), PL.p(BX + 2.6 * math.cos(a), BY + 2.6 * math.sin(a), bz - 0.2), 0.44 * S)
for k in range(8):
    a = 2 * math.pi * k / 8
    R = rng.uniform(3.8, 5.4)
    bar(f'banyanBranch{k}', M['rmBark'], PL.p(BX, BY, bz + 4.6), PL.p(BX + R * math.cos(a), BY + 0.75 * R * math.sin(a), bz + 5.8), 0.42 * S)
for k in range(15):                                                                         # the hanging roots, grown into trunks of their own
    a = 2 * math.pi * k / 15 + rng.uniform(-0.15, 0.15)
    R = rng.uniform(2.8, 5.4)
    X, Y = BX + R * math.cos(a), BY + 0.72 * R * math.sin(a)
    bar(f'banyanRoot{k}', M['rmBark'], PL.p(X, Y, bz + 5.9), PL.p(X, Y, ground(X, Y) - 0.2), rng.uniform(0.16, 0.3) * S)
CROWN = [(PL.p(BX, BY, bz + 7.7), 3.9 * S, 0.55)]
for k in range(8):
    a = 2 * math.pi * k / 8
    CROWN.append((PL.p(BX + 4.0 * math.cos(a), BY + 2.9 * math.sin(a), bz + 7.1), 2.9 * S, 0.55))
for k in range(12):
    a = 2 * math.pi * k / 12 + 0.2
    CROWN.append((PL.p(BX + 6.2 * math.cos(a) + rng.uniform(-0.3, 0.3), BY + 3.9 * math.sin(a), bz + 6.4 + rng.uniform(-0.2, 0.3)), rng.uniform(1.8, 2.2) * S, 0.55))
blob_cloud('banyanCrown', M['rmCanopy'], CROWN, subdivisions=3)
blob_cloud('banyanTop', M['rmCanopyLight'], [(PL.p(BX + 1.6 * math.cos(a), BY + 1.2 * math.sin(a), bz + 8.9), 2.3 * S, 0.45) for a in (0.4, 2.5, 4.6)], subdivisions=3)
for k, (x, y, r, tall) in enumerate(((-3.6, -21.6, 0.58, 2.6), (-2.0, -22.2, 0.64, 3.2), (-0.4, -21.4, 0.52, 2.3))):
    rock(f'mangaasStone{k}', x, y, ground(x, y) - 0.3, r, tall, k + 20, 'rmStone')
for x, y, h in ((5.5, -22.5, 6.0), (9.0, -21.0, 6.6), (15.0, -19.5, 5.8)):
    K.palm(x, y, h, ground(x, y))
for k, (x, y, r) in enumerate(((12.6, -17.2, 1.2), (14.0, -18.0, 0.8), (15.8, -17.4, 1.4), (13.4, -16.0, 0.6), (17.4, -16.4, 0.9), (16.6, -15.4, 0.5),
                               (-19.6, -17.0, 1.0), (-21.0, -15.8, 0.7), (-18.4, -15.9, 0.5))):     # dark rocks at the water's edge
    rock(f'shoreRock{k}', x, y, WATER - 0.5 * r, r, 0.75, k + 40, 'rmRockDark')
SCRUB = []
while len(SCRUB) < 40:
    X, Y = rng.uniform(-26.0, 26.0), rng.uniform(-29.0, -15.0)
    d = shore(X) - Y
    if PL.r(X, Y) < PL.reach - 1.2 and d > beach_w(X) + 1.5 and math.hypot(X - BX, (Y - BY) / 0.8) > 7.0 and not (-5.0 < X < 1.0 and Y > -24.0):
        SCRUB.append((X, Y))
for X, Y in SCRUB:
    r = rng.uniform(0.35, 0.7)
    K.blob('scrub', X, Y, ground(X, Y) + 0.45 * r, r, 0.6)
    K.blob('scrub', X + 0.55 * r, Y + 0.3 * r, ground(X, Y) + 0.3 * r, 0.7 * r, 0.6)

# ------------------------------------------------------------------ an outrigger canoe in the shallows
CX, CY = 19.0, -8.0
SECTION = ((1.0, 0.1), (0.87, -0.2), (0.5, -0.4), (0.0, -0.45), (-0.5, -0.4), (-0.87, -0.2), (-1.0, 0.1), (-0.5, 0.14), (0.0, 0.15), (0.5, 0.14))
rings = []
for u in (-3.6, -3.1, -2.0, 0.0, 2.0, 3.1, 3.6):
    w = 0.4 * math.sqrt(1.0 - (u / 3.7) ** 2)
    lift = 0.35 * sst(2.6, 3.6, abs(u))
    rings.append([PL.p(CX + u, CY + w * a, WATER + 0.15 + lift + b) for a, b in SECTION])
loft('canoeHull', M['rmHull'], rings)
loft('canoeFloat', M['rmHull'], [[PL.p(CX + u, CY + 2.1 + 0.18 * f * math.cos(b), WATER + 0.06 + 0.18 * f * math.sin(b)) for b in (2 * math.pi * k / 10 for k in range(10))]
                                 for u, f in ((-2.3, 0.2), (-1.8, 0.9), (1.8, 0.9), (2.3, 0.2))])
for dx in (-0.9, 0.9):
    bar(f'canoeBoom{dx}', M['rmHull'], PL.p(CX + dx, CY, WATER + 0.3), PL.p(CX + dx, CY + 2.1, WATER + 0.3), 0.1 * S)
    bar(f'canoePeg{dx}', M['rmHull'], PL.p(CX + dx, CY + 2.1, WATER + 0.3), PL.p(CX + dx, CY + 2.1, WATER + 0.1), 0.08 * S)

# ------------------------------------------------------------------ visitors on the beach, at Mangaas, by the burial stones, at the cave, paddling
SPOTS = [(x, y, ground(x, y)) for x, y in ((-1.0, -19.6), (4.0, -18.6), (11.0, -19.4), (-5.6, -23.2), (-1.0, -23.8), (5.6, -7.2), (9.6, -6.0), (-9.0, 8.6))]
SPOTS += [(CX - 1.4, CY, WATER - 0.5), (CX + 1.1, CY, WATER - 0.5)]
K.people(SPOTS, PL.people_scale(), seed=1019)
K.build({'foam': M['rmFoam'], 'cave': M['rmCave'], 'palm': M['rmPalm'], 'scrub': M['rmScrub'], 'lelTop': M['rmFloor'], 'caveMouth': M['rmCaveMouth']})

# turned a little so the cave and the burial ground face the camera
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('roi-mata')
