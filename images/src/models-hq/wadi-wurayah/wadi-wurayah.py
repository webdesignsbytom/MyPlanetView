# Wadi Wurayah (Fujairah, UAE), built to the HQ standard (hq.py, parts.py, scenery.py) the Papaseea way:
# the ground in metres in a frame turned so the fall faces the camera (a across, +b away), then into tile
# units. The waterfall is the focus: a stream on the high ground runs in its notch to the lip of a
# horseshoe amphitheatre of dark ophiolite and falls about 12 m into a turquoise plunge pool; the
# outflow meanders down the gravel wadi floor and off the front edge. The Hajar hills rise behind and on
# either side, bare brown rock and gravel with acacia clumps; date palms and oleander along the water,
# green sedges by the pool, hikers on the rock shelves.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, meander_river, wood, grass_drifts, scenery_rock, RIM_IN
import bmesh
from mathutils import Vector, noise as mnoise

setup(base=False)
rng = random.Random(2511)
PL = Plan(0.05)
S = PL.S
K = Kit(PL)

TH = math.radians(-30.0)                                              # the fall towards the camera
CT, SN = math.cos(TH), math.sin(TH)


def P2(a, b):
    return (a * CT - b * SN, a * SN + b * CT)


def plan(x, y):
    return x * CT + y * SN, -x * SN + y * CT


def nz(a, b, f, seed):
    return mnoise.noise(Vector((a * f, b * f, seed)))


# ------------------------------------------------------------------ the ground, in metres above G
HILL = 13.0                                                           # the high ground round the amphitheatre
LIPZ = 12.0                                                           # the notch's floor at the lip
LIPB = 10.1                                                           # the lip, on the frame's axis
BASIN = (0.0, 1.8, 10.5, 7.0)                                         # the amphitheatre's floor: centre, half-axes
POOL = (0.0, 3.0, 7.8, 5.6)                                           # the plunge pool
W = -0.45                                                             # the pool's water
WALL, WALL_FALL = 5.0, 9.0                                            # the walls' rise over run; near sheer under the fall
GULLY = [(0.0, LIPB), (-0.4, 13.0), (-2.2, 16.0), (-4.8, 18.6), (-7.0, 21.0)]   # the stream above, from the lip up
RIVER = [(0.0, -1.0), (1.6, -8.0), (-1.4, -15.0), (1.2, -22.0), (-0.6, -33.0)]  # the outflow's general line


def seg_dist(a, b, pts):
    """The distance to a polyline and how far along it the nearest point lies."""
    best, s_best, acc = 1e9, 0.0, 0.0
    for (a0, b0), (a1, b1) in zip(pts, pts[1:]):
        da, db = a1 - a0, b1 - b0
        L = math.hypot(da, db)
        t = max(0.0, min(1.0, ((a - a0) * da + (b - b0) * db) / (L * L)))
        d = math.hypot(a - a0 - t * da, b - b0 - t * db)
        if d < best:
            best, s_best = d, acc + t * L
        acc += L
    return best, s_best


def pool_q(a, b, p):
    return math.hypot((a - p[0]) / p[2], (b - p[1]) / p[3])


def hill(a, b):
    """The Hajar ground before the gorge: high behind and on both sides, falling towards the front."""
    r = math.hypot(a, b)
    h = HILL * sst(-12.0, 3.0, b)
    h += 3.0 * math.exp(-((a + 13.0) ** 2 + (b - 11.0) ** 2) / 40.0) + 3.5 * math.exp(-((a - 13.5) ** 2 + (b - 8.0) ** 2) / 45.0)
    calm = sst(3.0, 8.0, math.hypot(a, b - LIPB))                     # no lumps at the lip
    h += sst(0.5, 5.0, h) * calm * (2.0 * nz(a, b, 0.09, 4.1) + 0.7 * nz(a, b, 0.3, 5.3))
    h = max(0.0, h) + 0.2 * nz(a, b, 0.12, 8.8)
    return h * (1.0 - sst(12.0, 28.4, r))                             # the hills fall to the turf at the rim


def gorge(a, b):
    """How far outside the amphitheatre or the wadi below it (metres), and its walls' steepness."""
    g = (pool_q(a, b, BASIN) - 1.0) * BASIN[3]
    if b < BASIN[1]:
        c = 1.2 * math.sin(0.16 * b)
        g = min(g, abs(a - c) - (7.0 + 0.2 * max(0.0, -b - 4.0)))
    near = math.exp(-(a / 4.0) ** 2) * sst(5.0, 8.0, b)
    g += (0.9 - 0.5 * near) * nz(a, b, 0.35, 6.6)
    return g, WALL + (WALL_FALL - WALL) * near


def H(a, b):
    g, k = gorge(a, b)
    h = min(hill(a, b), 0.2 + max(0.0, g) * k)
    d, s = seg_dist(a, b, GULLY)                                      # the stream's notch above the lip
    hw = 1.6 + 1.8 * (1.0 - sst(0.0, 4.0, s))
    if d < hw:
        h = min(h, LIPZ + 0.12 * s + 1.4 * (d / hw) ** 2)
    q = pool_q(a, b, POOL)                                            # the plunge pool, its shelf in front
    if q < 1.0:
        h = min(h, -2.4 + 2.0 * q * q)
    elif q < 1.35 and b < POOL[1] + 2.0 and h > 0.35:
        h = min(h, 0.35 + (h - 0.35) * sst(1.0, 1.35, q))
    return h


def slope(a, b, e=0.6):
    return math.hypot(H(a + e, b) - H(a - e, b), H(a, b + e) - H(a, b - e)) / (2 * e)


def wet(a, b, m=0.0):
    """The rock the fall keeps wet, behind and beside it."""
    return abs(a) < 2.9 + 0.5 * nz(a, b, 0.4, 2.2) + m and 7.0 - m < b < LIPB + 0.2 + m


class Wadi:
    """The amphitheatre's rock, the worn shelves by the water and the outcrops on the hills, kept clear
    of trees; the water dressed after the ground."""
    order = 0

    def __init__(self, land):
        self.i_rock = land.mat(scenery_rock('wwRock', '#5a4a3e', dark='#463a31', scale=0.05, bump=0.5))
        self.i_wet = land.mat(scenery_rock('wwWet', '#302a25', dark='#25201c', scale=0.05, bump=0.35))
        self.i_worn = land.mat(scenery_rock('wwWorn', '#8f8573', dark='#7f7564', scale=0.05, bump=0.4))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        a, b = plan(x / S, y / S)
        zm = z / S
        if wet(a, b) and zm > W - 0.1:
            return self.i_wet
        if nzv < 0.72:
            return self.i_rock
        if (pool_q(a, b, POOL) < 1.4 + 0.12 * nz(a, b, 0.35, 9.3) and zm < 1.5) or (seg_dist(a, b, GULLY)[0] < 1.8 and b > LIPB - 0.3):
            return self.i_worn
        if zm > 2.5 and nz(a, b, 0.16, 7.3) + 0.4 * nz(a, b, 0.5, 8.1) > 0.12:
            return self.i_rock
        return None

    def clear(self, x, y, r):
        a, b = plan(x / S, y / S)
        m = r / S
        if pool_q(a, b, POOL) < 1.2 + m / 5.0 or wet(a, b, m + 0.5):
            return False
        if b > LIPB - 2.0 and seg_dist(a, b, GULLY)[0] < 3.0 + m:
            return False
        return slope(a, b) < 1.1

    def dress(self):
        pass


land = Land(base=lambda x, y: H(*plan(x / S, y / S)) * S, grass=('#9a8a6e', '#a29276'), earth='#5a4c41', cut='#8f7f66')
wadi = land.add(Wadi(land))
P2t = lambda a, b: (P2(a, b)[0] * S, P2(a, b)[1] * S)
riv = meander_river(land, [P2t(*p) for p in RIVER], width=0.11, depth=0.03, level=-0.026, wiggle=0.8,
                    seed=2512, bar='pebble', reeds=30, riffles=2, colour='#3f9c95')
land.mats[riv.i_bank] = material('wwBank', '#8f877a', 0.95, vary='#837b6f', vary_scale=60.0, bump=0.4, bump_scale=260.0)   # gravel, not brown earth
land.build(rings=380, segs=1100)

# ------------------------------------------------------------------ the water: the pool, the stream above, the fall, its foam
M['wwWater'] = material('wwWater', '#3f9c95', 0.1, vary='#4aa9a0', vary_scale=7.0, bump=0.04, bump_scale=40.0)
M['wwFall'] = material('wwFall', '#e9f4f6', 0.25, vary='#ffffff', vary_scale=1.0 / (0.5 * S))
M['wwFoam'] = material('wwFoam', '#f6f9f9', 0.6)

bm = bmesh.new()
ring = [bm.verts.new(PL.p(*P2(POOL[0] + 1.03 * POOL[2] * math.cos(t), POOL[1] + 1.03 * POOL[3] * math.sin(t)), W))
        for t in (2 * math.pi * k / 96 for k in range(96))]
bm.faces.new(ring)
finish('pool', bm, M['wwWater'], smooth_sides=False)


def gully_at(s):
    """The point s metres up the stream from the lip, and its direction downstream."""
    acc = 0.0
    for (a0, b0), (a1, b1) in zip(GULLY, GULLY[1:]):
        L = math.hypot(a1 - a0, b1 - b0)
        if s <= acc + L:
            t = (s - acc) / L
            return (a0 + t * (a1 - a0), b0 + t * (b1 - b0)), ((a0 - a1) / L, (b0 - b1) / L)
        acc += L
    return (GULLY[-1], (0.0, -1.0))


s_top = 0.0
while s_top < 13.0:
    (ca, cb), _ = gully_at(s_top + 0.3)
    if hill(ca, cb) - (LIPZ + 0.12 * (s_top + 0.3)) < 0.7:
        break
    s_top += 0.3

bm = bmesh.new()
prev = None
n = max(2, int(s_top / 0.3))
for j in range(n + 1):
    s = s_top * (1.0 - j / n)
    (ca, cb), (da, db) = gully_at(s)
    hw = 0.55 * (1.6 + 1.8 * (1.0 - sst(0.0, 4.0, s))) * min(1.0, 0.25 + (s_top - s) / 1.5)
    z = LIPZ + 0.12 * s + 0.3
    row = [bm.verts.new(PL.p(*P2(ca - db * hw * u, cb + da * hw * u), z)) for u in (-1.0, -0.5, 0.0, 0.5, 1.0)]
    if prev:
        for k in range(4):
            bm.faces.new([prev[k], prev[k + 1], row[k + 1], row[k]])
    prev = row
finish('stream', bm, M['wwWater'], smooth_all=True)


def wall_b(a, z):
    b = 4.0
    while b < 15.0 and H(a, b) < z:
        b += 0.05
    return b


ZTOP = LIPZ + 0.3
NR, US = 30, [-1.0 + 2.0 * k / 8 for k in range(9)]
cols = []
for u in US:
    bs = []
    for i in range(NR + 1):
        t = i / NR
        a = u * (1.9 + 1.0 * t)
        z = ZTOP - t * (ZTOP - (W - 0.1))
        b = LIPB if i == 0 else min(wall_b(a, z), LIPB)
        bs.append(b - 0.35 * min(1.0, 8.0 * t) - 1.3 * math.sqrt(t) - 0.3 * (1.0 - u * u) * math.sqrt(t))
    for _ in range(2):
        bs = [bs[0]] + [(bs[i - 1] + bs[i] + bs[i + 1]) / 3.0 for i in range(1, NR)] + [bs[NR]]
    cols.append(bs)
bm = bmesh.new()
grid = [[bm.verts.new(PL.p(*P2(u * (1.9 + 1.0 * i / NR), cols[k][i]), ZTOP - (i / NR) * (ZTOP - (W - 0.1))))
         for i in range(NR + 1)] for k, u in enumerate(US)]
for k in range(len(US) - 1):
    for i in range(NR):
        bm.faces.new([grid[k][i], grid[k + 1][i], grid[k + 1][i + 1], grid[k][i + 1]])
finish('fall', bm, M['wwFall'], smooth_all=True)

foot = sum(c[NR] for c in cols) / len(cols)
for j in range(22):
    u = rng.uniform(-1.0, 1.0)
    K.blob('foam', *P2(u * 3.3, foot + rng.uniform(-1.2, 0.5)), W + 0.05, rng.uniform(0.45, 0.9), squat=0.45)
for j in range(5):
    K.blob('foam', *P2(rng.uniform(-1.4, 1.4), LIPB - 0.15), ZTOP + 0.05, rng.uniform(0.3, 0.45), squat=0.5)

# ------------------------------------------------------------------ date palms, oleander, acacias, sedges and dry tufts
GROVES = [(-6.5, -13.5, 5), (5.5, -17.5, 4), (-5.0, -22.5, 4), (7.0, -9.5, 3)]
for ga, gb, count in GROVES:
    placed = 0
    for tries in range(60):
        if placed == count:
            break
        a, b = ga + rng.uniform(-2.8, 2.8), gb + rng.uniform(-2.8, 2.8)
        x, y = P2t(a, b)
        if land.clear(x, y, 1.0 * S):
            K.palm(*P2(a, b), rng.uniform(7.0, 10.0), z=land.ground(x, y, 0.3 * S) / S, name=f'palm{ga:.0f}_{placed}')
            land.occupy(x, y, 1.6 * S)
            placed += 1


def by_water(x, y):
    a, b = plan(x / S, y / S)
    d = seg_dist(a, b, RIVER)[0]
    if (2.0 < d < 6.0 and b < -3.0) or (1.2 < pool_q(a, b, POOL) < 1.7 and b < POOL[1] + 1.0):
        return 1.0
    return -1.0


ACACIAS = [(-13.0, -5.0), (12.5, -7.0), (-17.0, 4.0), (17.0, 2.0), (-8.0, 17.0), (9.0, 15.0)]


def acacia_clumps(x, y):
    a, b = plan(x / S, y / S)
    return 1.0 if any(math.hypot(a - ca, b - cb) < 3.2 for ca, cb in ACACIAS) else -1.0


def high_ground(x, y):
    a, b = plan(x / S, y / S)
    return 1.0 if hill(a, b) > 2.0 else -1.0


wood(land, by_water, kind='broadleaf', size=0.035, density=1.0, cap=40, seed=2513, gaps=0.3,
     colours=('#4d7d3c', '#5b8b45', '#46733a'))
wood(land, by_water, kind='broadleaf', size=0.03, density=0.6, cap=8, seed=2514, gaps=0.4,
     colours=('#c27a95', '#cf8aa3', '#b56e88'))
wood(land, acacia_clumps, kind='broadleaf', size=0.06, density=0.9, cap=26, seed=2515, gaps=0.2,
     colours=('#6f7f45', '#7c8b4e', '#62703d'))
grass_drifts(land, by_water, size=0.026, density=1.0, cap=140, seed=2516, colours=('#4f8a3c', '#5c9846', '#467d36'))
grass_drifts(land, high_ground, size=0.022, density=0.8, cap=160, seed=2517, colours=('#a39a62', '#b0a76c', '#948c58'))

# ------------------------------------------------------------------ hikers on the shelves and the wadi floor
PS = PL.people_scale(1.5)
SPOTS = []
for a, b in ((-6.8, -2.0), (6.5, -1.0), (4.0, -4.5), (-2.5, -6.0), (3.0, -12.0), (-2.5, -19.0)):
    if H(a, b) > 0.0 and pool_q(a, b, POOL) > 1.1 and slope(a, b) < 0.5:
        SPOTS.append((*P2(a, b), H(a, b) + 0.02))
K.people(SPOTS, PS, seed=2518)

M['wwPalm'] = material('wwPalm', '#557f37', 0.8)
K.build({'foam': M['wwFoam'], 'palm': M['wwPalm']})
render('wadi-wurayah')
