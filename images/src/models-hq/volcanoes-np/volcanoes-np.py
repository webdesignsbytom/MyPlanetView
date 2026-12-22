# Volcanoes National Park (Rwanda) in the high-quality look (hq.py), laid out in metres: three of the
# Virunga volcanoes behind a forest clearing where a family of mountain gorillas sits. Karisimbi's broad
# cone with its little summit crater and pale top; Bisoke with the lake in its crater, its rim dipping on
# the near side; the eroded massif of Sabyinyo with its three jagged teeth of bare rock. Each is scored by
# radial gullies and wears the park's belts of vegetation up its slopes, fingering up the gullies: the
# dense montane forest at its foot, the bamboo belt, the Hagenia woodland with its flat crowns, the
# tree-heath, the alpine grassland with giant groundsels and giant lobelias, bare rock on the crags. In
# front, the clearing of trampled earth and flattened grass in its ring of meadow, clumps of wild celery
# round it, a fallen mossy log, old Hagenia trees hung with lichen, stands of golden bamboo, and the
# gorillas: the silverback, a mother carrying her infant, a youngster. No lava: distinct from the
# Nyiragongo Virunga model.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P volcanoes-np.py -- volcanoes-np-1024.png 1024 volcanoes-np.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(4507)
PL = Plan(0.014)
S = PL.S
CAMERA = math.atan2(-0.85, -0.53)               # the side the camera looks from
CLEAR = (-4.0, -51.0, 43.0, 26.0)               # the clearing: its middle and half sizes
# the volcanoes: middle, half sizes of the foot, height, crater (its share of the foot, its depth, the dip in
# its rim on the camera's side), gullies, seed
KARISIMBI = (-40.0, 38.0, 48.0, 44.0, 58.0, 0.07, 3.0, 0.0, 13, 1.3)
BISOKE = (24.0, 31.0, 40.0, 36.0, 52.0, 0.27, 8.0, 3.0, 12, 4.1)
SABYINYO = (58.0, 31.0, 30.0, 30.0, 30.0, 0.0, 0.0, 0.0, 9, 2.6)
TEETH = ((45.0, 30.0, 11.0, 10.0, 24.0, 0.7), (57.0, 35.0, 10.0, 9.0, 28.0, 1.9), (69.0, 37.0, 10.0, 9.0, 21.0, 3.1))

M['vnMeadow'] = material('vnMeadow', '#7aa14c', 0.9, vary='#8db25a', vary_scale=10, bump=0.3, bump_scale=200)
M['vnEarth'] = material('vnEarth', '#8a7254', 0.93, vary='#93a15c', vary_scale=7, bump=0.4, bump_scale=240)
M['vnTrample'] = material('vnTrample', '#99a35d', 0.92, vary='#aeac6b', vary_scale=14, bump=0.35, bump_scale=240)
M['vnForest'] = material('vnForest', '#3c6334', 0.92, vary='#4c733c', vary_scale=10, bump=0.5, bump_scale=120)
M['vnBamboo'] = material('vnBamboo', '#7ea447', 0.9, vary='#8fb052', vary_scale=12, bump=0.6, bump_scale=260)
M['vnHagenia'] = material('vnHagenia', '#5f8a44', 0.9, vary='#6c9650', vary_scale=10, bump=0.5, bump_scale=180)
M['vnHeath'] = material('vnHeath', '#66773f', 0.92, vary='#728247', vary_scale=9, bump=0.55, bump_scale=200)
M['vnAlpine'] = material('vnAlpine', '#7c8160', 0.93, vary='#6f7557', vary_scale=8, bump=0.45, bump_scale=160)
M['vnSummit'] = material('vnSummit', '#8f8a7c', 0.9, vary='#7f7a6d', vary_scale=7, bump=0.4, bump_scale=140)
M['vnRock'] = cavity(banded(material('vnRock', '#6e675c', 0.9, vary='#5a544b', vary_scale=6, bump=0.7, bump_scale=60), 'Z', 0.314 / (1.2 * S), strength=0.5), 0.04, 0.45)
M['vnLake'] = material('vnLake', '#4d878c', 0.06, vary='#5d979a', vary_scale=4, coat=0.7, bump=0.05, bump_scale=40)
M['vnCanopy1'] = material('vnCanopy1', '#3a6a33', 0.88, vary='#46773a', vary_scale=14, bump=0.45, bump_scale=90)
M['vnCanopy2'] = material('vnCanopy2', '#2d5730', 0.88, vary='#356236', vary_scale=14, bump=0.45, bump_scale=90)
M['vnCanopy3'] = material('vnCanopy3', '#4f7f3a', 0.88, vary='#5c8c42', vary_scale=14, bump=0.45, bump_scale=90)
M['vnBambooLeaf'] = material('vnBambooLeaf', '#86ad4c', 0.87, vary='#97ba58', vary_scale=16, bump=0.5, bump_scale=140)
M['vnHageniaLeaf'] = material('vnHageniaLeaf', '#557f3f', 0.88, vary='#648d48', vary_scale=14, bump=0.45, bump_scale=110)
M['vnShrub'] = material('vnShrub', '#5a6a35', 0.9, vary='#66763c', vary_scale=14, bump=0.5, bump_scale=120)
M['vnCelery'] = material('vnCelery', '#6aa443', 0.85, vary='#7db350', vary_scale=14, bump=0.4, bump_scale=120)
M['vnMoss'] = material('vnMoss', '#6e9a3e', 0.9, vary='#82aa4c', vary_scale=12, bump=0.5, bump_scale=160)
M['vnRosette'] = material('vnRosette', '#8aa66a', 0.8, vary='#9fb57c', vary_scale=14)
M['vnSkirt'] = material('vnSkirt', '#8b7a5a', 0.95, vary='#a08e6a', vary_scale=24, bump=0.6, bump_scale=200)
M['vnLobelia'] = material('vnLobelia', '#6f8a78', 0.85, vary='#869c8b', vary_scale=30, bump=0.5, bump_scale=260)
M['vnBark'] = material('vnBark', '#5b4632', 0.85, vary='#6b553e', vary_scale=24, bump=0.4, bump_scale=160)
M['vnLichen'] = material('vnLichen', '#a1a679', 0.94, vary='#c4c29b')
M['vnCane'] = material('vnCane', '#a6a45a', 0.72, vary='#c1ba72')
M['vnNode'] = material('vnNode', '#6f8547', 0.83)
M['gorilla'] = material('Dark charcoal gorilla fur', '#3d4140', .89, vary='#555a56', vary_scale=28, bump=.35, bump_scale=195)
M['silver'] = material('Silverback light grey dorsal coat', '#888b85', .9, vary='#a6aaa0', vary_scale=24, bump=.30, bump_scale=190)
M['furDark'] = material('Dark extremities', '#303837', .88, vary='#484d49', vary_scale=27, bump=.27, bump_scale=180)
M['face'] = material('Gorilla facial skin', '#444947', .74, vary='#555b56', vary_scale=50, bump=.13, bump_scale=180)
M['muzzle'] = material('Gorilla muzzle and eyelids', '#353938', .76, vary='#4d504b')
M['eye'] = material('Small brown reflective eyes', '#2b241f', .29, coat=.22)
M['nostril'] = material('Dark nostrils', '#242a29', .88)


# ------------------------------------------------------------------ the ground: the forest floor, the volcanoes, the crater lake
def polar(x, y, v):
    """A point's share of a volcano's foot (its outline uneven) and its bearing from the middle."""
    cx, cy, rx, ry = v[:4]
    dx, dy = (x - cx) / rx, (y - cy) / ry
    a = math.atan2(dy, dx)
    return math.hypot(dx, dy) * (1.0 + 0.06 * math.sin(3 * a + v[9]) + 0.035 * math.sin(7 * a + 2 * v[9])), a


def cone(x, y, v):
    """A volcano's height: a concave cone, its crater, and radial gullies down its flanks."""
    if math.hypot((x - v[0]) / v[2], (y - v[1]) / v[3]) > 1.15:
        return 0.0
    rho, a = polar(x, y, v)
    if rho >= 1.0:
        return 0.0
    h, rc, cd, dip, gullies, seed = v[4:]
    t = max(0.0, rho - rc) / (1.0 - rc)
    soft = (math.sqrt(t * t + 0.0144) - 0.12) / (math.sqrt(1.0144) - 0.12)       # the summit (or the crater's rim) rounded
    z = h * (1.0 - soft) ** 1.5
    if rho < rc:
        z -= cd * (1.0 - (rho / rc) ** 2)
    if dip:
        off = (a - CAMERA + math.pi) % math.tau - math.pi
        z -= dip * math.exp(-(off / 0.7) ** 2) * math.exp(-((rho - rc) / 0.12) ** 2)
    aw = a + 0.1 * math.sin(rho * 11.0 + seed)
    cut = max(0.0, math.cos(gullies * aw + seed)) ** 3 + 0.5 * max(0.0, math.cos((2 * gullies + 3) * aw + 2 * seed)) ** 4
    return z - h * 0.055 * cut * math.sin(math.pi * t)


def tooth(x, y, cx, cy, rx, ry, h, seed):
    """One of Sabyinyo's crags: a sharp, uneven peak."""
    dx, dy = (x - cx) / rx, (y - cy) / ry
    if math.hypot(dx, dy) > 1.6:
        return 0.0
    a = math.atan2(dy, dx)
    rho = math.hypot(dx, dy) * (1.0 + 0.22 * math.sin(3 * a + seed) + 0.12 * math.sin(5 * a + 2 * seed) + 0.06 * math.sin(9 * a + 3 * seed))
    return h * max(0.0, 1.0 - rho) ** 1.15 * (1.0 - 0.14 * max(0.0, math.cos(6 * a + seed)) ** 2)      # its faces cut by gullies


def ground_m(x, y):
    sab = cone(x, y, SABYINYO) + sum(tooth(x, y, *t) for t in TEETH)
    return 0.9 + 0.7 * math.sin(x * 0.05) * math.sin(y * 0.06) + max(cone(x, y, KARISIMBI), cone(x, y, BISOKE), sab)


def in_crater(x, y):
    return polar(x, y, BISOKE)[0] < BISOKE[5]


LAKE_Z = ground_m(BISOKE[0], BISOKE[1]) + BISOKE[6] * 0.45


def height(x, y):
    """The ground in metres: the rolling forest floor, the volcanoes rising from it, the crater lake."""
    z = ground_m(x, y)
    return max(z, LAKE_Z) if in_crater(x, y) else z


def clearing(x, y):
    """Under 1 inside the clearing (its edge uneven), rising past 1 out from it."""
    cx, cy, rx, ry = CLEAR
    dx, dy = (x - cx) / rx, (y - cy) / ry
    a = math.atan2(dy, dx)
    return math.hypot(dx, dy) * (1.0 + 0.06 * math.sin(5 * a + 1.0) + 0.035 * math.sin(11 * a + 0.3))


def wobble(x, y):
    return 3.0 * math.sin(x * 0.13 + 1.3) * math.sin(y * 0.11 + 0.4) + 1.8 * math.sin(x * 0.37 - y * 0.29) + 0.9 * math.sin(x * 0.9 + y * 0.7)


MEADOW, EARTH, TRAMPLE, FOREST, BAMBOO, HAGENIA, HEATH, ALPINE, SUMMIT, ROCK, LAKE = range(11)


def zone(x, y, zm, nz):
    """What grows at a point (an index into the ground's materials), by the belts up the volcanoes."""
    if zm < LAKE_Z + 0.03 and in_crater(x, y):
        return LAKE
    c = clearing(x, y)
    if c < 1.0:
        return EARTH if c < 0.84 else TRAMPLE
    if c < 1.3 and zm < 4.0 or zm < 12.0 and wobble(x * 0.55 + 7.0, y * 0.55 - 3.0) > 2.9:
        return MEADOW                                                  # the clearing's ring of meadow, and glades in the forest
    if zm > 24.0 and nz < 0.6 and polar(x, y, SABYINYO)[0] < 0.8:
        return ROCK
    zn = zm + wobble(x, y)
    for top, kind in ((13.0, FOREST), (22.0, BAMBOO), (32.0, HAGENIA), (42.0, HEATH)):
        if zn < top:
            return kind
    return SUMMIT if zm > 53.0 else ALPINE


def pick(z, nz, x, y):
    return zone(x / S, y / S, z / S, nz)


land = ground_tile(lambda x, y: height(x / S, y / S) * S,
                   [M[k] for k in ('vnMeadow', 'vnEarth', 'vnTrample', 'vnForest', 'vnBamboo', 'vnHagenia', 'vnHeath', 'vnAlpine', 'vnSummit', 'vnRock', 'vnLake')],
                   pick, rings=400, segs=1100, side=lambda z, x, y: pick(z, 1.0, x, y) if z > height(x / S, y / S) * S - 0.012 else FOREST)


def slope_nz(x, y):
    gx = (height(x + 0.4, y) - height(x - 0.4, y)) / 0.8
    gy = (height(x, y + 0.4) - height(x, y - 0.4)) / 0.8
    return 1.0 / math.sqrt(1.0 + gx * gx + gy * gy)


# ------------------------------------------------------------------ the belts of vegetation
CROWNS = {k: [] for k in ('vnCanopy1', 'vnCanopy2', 'vnCanopy3', 'vnBambooLeaf', 'vnHageniaLeaf', 'vnShrub', 'vnCelery', 'vnMoss', 'vnRosette')}
STEMS = bmesh.new()
LEAVES = {}
HAGENIAS = ((-63.0, -15.0), (-48.0, 2.0), (44.0, -10.0), (58.0, -9.0), (-75.0, 10.0), (78.0, 4.0))
BAMBOO_STANDS = ((-60.0, -37.0), (-50.0, -16.0), (44.0, -20.0), (62.0, -30.0), (-42.0, 0.0), (39.0, 0.0), (60.0, 17.0))
KEEP = [(x, y, 6.0) for x, y in HAGENIAS + BAMBOO_STANDS]


def stem(x, y, z0, z1, r):
    """A trunk, gathered with the others into one mesh."""
    bmesh.ops.create_cone(STEMS, cap_ends=True, cap_tris=False, segments=8, radius1=r * S, radius2=r * 0.7 * S, depth=(z1 - z0) * S,
                          matrix=Matrix.Translation(PL.p(x, y, (z0 + z1) / 2)))


def leaf(key, c, a, rise, length, width):
    """A lance-shaped leaf from the point c (on the tile), turned a about the upright, rising `rise` for
    each metre out, `length` metres long and `width` wide, its tip drooping."""
    bm = LEAVES.setdefault(key, bmesh.new())
    d = Vector((math.cos(a), math.sin(a), rise)).normalized() * (length * S)
    w = Vector((-math.sin(a), math.cos(a), 0.0)) * (width * S / 2)
    mid = c + d * 0.5
    v = [bm.verts.new(q) for q in (c, mid + w, mid + Vector((0.0, 0.0, 0.04 * length * S)), mid - w, c + d - Vector((0.0, 0.0, 0.2 * length * S)))]
    for f in ((0, 1, 2), (1, 4, 2), (0, 2, 3), (2, 4, 3)):
        bm.faces.new([v[i] for i in f])


def room(x, y, r):
    return PL.r(x, y) + r < PL.reach - 1.0 and all(math.hypot(x - a, y - b) > c for a, b, c in KEEP)


STEP = 4.0
for i in range(-32, 33):
    for j in range(-32, 33):
        x, y = i * STEP + rng.uniform(-1.3, 1.3), j * STEP + rng.uniform(-1.3, 1.3)
        if not room(x, y, 3.0):
            continue
        zm = height(x, y)
        kind = zone(x, y, zm, slope_nz(x, y))
        if kind == FOREST:                                             # the montane forest: billowing crowns packed close
            r = rng.uniform(2.2, 3.2)
            h = r * rng.uniform(1.9, 2.4)
            stem(x, y, zm - 0.3, zm + h * 0.55, 0.22)
            shade = rng.choice(('vnCanopy1', 'vnCanopy1', 'vnCanopy2', 'vnCanopy2', 'vnCanopy3'))
            for k in range(5):
                a = k * math.tau / 5 + rng.uniform(-0.4, 0.4)
                CROWNS[shade if k % 2 else rng.choice(('vnCanopy1', 'vnCanopy2', 'vnCanopy3'))].append(
                    (PL.p(x + 0.45 * r * math.cos(a), y + 0.45 * r * math.sin(a), zm + h * rng.uniform(0.55, 0.7)), r * rng.uniform(0.5, 0.66) * S, 0.9))
            CROWNS[shade].append((PL.p(x, y, zm + h * 0.8), r * 0.62 * S, 0.9))
        elif kind == BAMBOO:                                           # the bamboo belt: thickets of tall, feathery clumps
            for k in range(6):
                a = rng.uniform(0, math.tau)
                d = rng.uniform(0.3, 1.5)
                CROWNS['vnBambooLeaf'].append((PL.p(x + d * math.cos(a), y + d * math.sin(a), zm + rng.uniform(1.2, 2.0)), rng.uniform(0.45, 0.6) * S, 2.4))
        elif kind == HAGENIA and rng.random() < 0.6:                   # Hagenia woodland: low trees with flat, spreading crowns
            h = rng.uniform(3.4, 4.4)
            stem(x, y, zm - 0.3, zm + h, 0.24)
            CROWNS['vnHageniaLeaf'].append((PL.p(x, y, zm + h + 0.2), rng.uniform(1.4, 1.8) * S, 0.55))
            for k in range(3):
                a = k * math.tau / 3 + rng.uniform(-0.5, 0.5)
                CROWNS['vnHageniaLeaf'].append((PL.p(x + 1.2 * math.cos(a), y + 1.2 * math.sin(a), zm + h - 0.1), rng.uniform(1.0, 1.3) * S, 0.55))
        elif kind == HEATH and rng.random() < 0.65:                    # the tree-heath: low, fluffy shrubs
            CROWNS['vnShrub'].append((PL.p(x, y, zm + 0.6), rng.uniform(1.0, 1.4) * S, 0.8))
            a = rng.uniform(0, math.tau)
            CROWNS['vnShrub'].append((PL.p(x + 1.3 * math.cos(a), y + 1.3 * math.sin(a), zm + 0.4), rng.uniform(0.7, 0.9) * S, 0.8))


def groundsel(x, y, h, seed):
    """A giant groundsel: its stout trunk shaggy with dead leaves, forking into arms, each ending in a
    cabbage-like rosette of big leaves."""
    lr = random.Random(seed)
    z = height(x, y) - 0.2
    tube('Groundsel trunk', M['vnSkirt'], [PL.p(x, y, z), PL.p(x + 0.1, y, z + h * 0.55)], 0.38 * S, 2)
    for k in range(lr.choice((2, 3))):
        a = k * math.tau / 3 + lr.uniform(-0.4, 0.4)
        tip = (x + 1.1 * math.cos(a), y + 1.1 * math.sin(a), z + h * lr.uniform(0.85, 1.0))
        tube('Groundsel arm', M['vnSkirt'], [PL.p(x + 0.1, y, z + h * 0.5), PL.p((x + tip[0]) / 2, (y + tip[1]) / 2, z + h * 0.72), PL.p(*tip)], 0.26 * S, 2)
        c = PL.p(*tip)
        for j in range(9):
            leaf('vnRosette', c, j * math.tau / 9 + lr.uniform(-0.2, 0.2), 0.7, 1.3, 0.5)
        CROWNS['vnRosette'].append((c + Vector((0.0, 0.0, 0.2 * S)), 0.45 * S, 0.8))


def lobelia(x, y, h):
    """A giant lobelia: its tall flower spike over a rosette of long leaves."""
    z = height(x, y)
    cylinder('Lobelia spike', M['vnLobelia'], 0.3 * S, h * S, PL.p(x, y, z), segs=12, r2=0.1 * S)
    c = PL.p(x, y, z + 0.5)
    for j in range(11):
        leaf('vnRosette', c, j * math.tau / 11, 0.35, 1.6, 0.35)


done = []
for _ in range(4000):                                                  # the alpine grassland's giant plants
    x, y = rng.uniform(-90.0, 85.0), rng.uniform(-5.0, 80.0)
    zm = height(x, y)
    if zone(x, y, zm, slope_nz(x, y)) == ALPINE and room(x, y, 2.5) and all(math.hypot(x - a, y - b) > 6.0 for a, b in done):
        done.append((x, y))
        if len(done) % 2:
            groundsel(x, y, rng.uniform(3.6, 4.8), len(done))
        else:
            lobelia(x, y, rng.uniform(3.4, 4.6))
    if len(done) == 26:
        break

# ------------------------------------------------------------------ round the clearing: wild celery, the fallen log, old Hagenias, bamboo
cx, cy, rx, ry = CLEAR
for k in range(44):
    a = k * math.tau / 44 + rng.uniform(-0.05, 0.05)
    c = rng.uniform(1.0, 1.14)
    x, y = cx + rx * c * math.cos(a), cy + ry * c * math.sin(a)
    if room(x, y, 1.5):
        zm = height(x, y)
        for j in range(4):
            b = rng.uniform(0, math.tau)
            CROWNS['vnCelery'].append((PL.p(x + 1.2 * math.cos(b), y + 1.2 * math.sin(b), zm + 0.6), rng.uniform(1.0, 1.4) * S, 0.7))
LOG = [(-44.0, -41.0), (-35.0, -36.5), (-26.0, -33.5)]
tube('Fallen mossy log', M['vnBark'], [PL.p(x, y, height(x, y) + 0.8) for x, y in LOG], 1.0 * S, 3)
tube('Fallen log branch', M['vnBark'], [PL.p(-33.0, -36.0, height(-33.0, -36.0) + 1.2), PL.p(-34.5, -39.5, height(-34.5, -39.5) + 2.2)], 0.35 * S, 2)
for k in range(10):
    t = k / 9
    x, y = LOG[0][0] + (LOG[2][0] - LOG[0][0]) * t, LOG[0][1] + (LOG[2][1] - LOG[0][1]) * t + 0.3
    CROWNS['vnMoss'].append((PL.p(x, y, height(x, y) + 1.55), rng.uniform(0.6, 0.85) * S, 0.55))
for i, (x, y) in enumerate(HAGENIAS):                                  # old Hagenias hung with beard lichen
    z = height(x, y)
    r, h = 3.7 + (i % 3) * 0.7, 8.5 + i % 3
    tube('Hagenia trunk', M['vnBark'], [PL.p(x, y, z - 0.2), PL.p(x - 0.7, y + 0.4, z + h * 0.47), PL.p(x + 0.2, y, z + h * 0.83)], 0.3 * S, 2)
    for j in range(6):
        a = j * math.tau / 6
        bx, by, bz = x + r * 0.7 * math.cos(a), y + r * 0.7 * math.sin(a), z + h * (0.73 + 0.06 * (j % 3))
        tube('Hagenia branch', M['vnBark'], [PL.p(x - 0.4, y, z + h * 0.46), PL.p((x + bx) / 2, (y + by) / 2, bz - 0.65), PL.p(bx, by, bz)], 0.16 * S, 2)
        for k in range(5):
            CROWNS['vnHageniaLeaf'].append((PL.p(bx + 0.78 * math.cos(k * 2.1), by + 0.78 * math.sin(k * 2.1), bz + 0.4), 1.24 * S, 0.62))
        tube('Beard lichen', M['vnLichen'], [PL.p(bx, by, bz), PL.p(bx + 0.18, by, bz - 1.1), PL.p(bx + 0.09, by + 0.12, bz - 2.0)], 0.1 * S, 1)
for sx, sy in BAMBOO_STANDS:                                           # golden bamboo canes with their nodes and leaves
    for j in range(6):
        x, y = sx + rng.uniform(-4, 4), sy + rng.uniform(-4, 4)
        if PL.r(x, y) > 96.0:
            continue
        z = height(x, y)
        hh, dx, dy = rng.uniform(8, 13), rng.uniform(-2.1, 2.1), rng.uniform(-2, 2)
        tube('Bamboo cane', M['vnCane'], [PL.p(x + dx * t, y + dy * t, z + hh * t) for t in (0, 0.3, 0.6, 1)], 0.125 * S, 2)
        for i in range(1, 9):
            t = i / 9
            c = PL.p(x + dx * t, y + dy * t, z + hh * t)
            cylinder('Bamboo node', M['vnNode'], 0.163 * S, 0.055 * S, c, segs=12)
            if i >= 4:
                for sg in (-1, 1):
                    leaf('vnBambooLeaf', c, rng.uniform(0, math.tau) + (sg + 1) * math.pi / 2, -0.15, rng.uniform(1.5, 3.0), 0.4)

# ------------------------------------------------------------------ the mountain gorillas (kept as they were made)
B={}
def ell(k,center,scale,angle=0,rot=None,sub=3):
    bm=B.setdefault(k,bmesh.new())
    ma=Matrix.Translation(center)@(rot if rot is not None else Matrix.Rotation(angle,4,'Z'))@Matrix.Diagonal((*scale,1))
    bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1,matrix=ma)
def gorilla(x,y,f,angle,silver=False,young=False,mother=False):
    z0=height(x,y);c=math.cos(angle);s=math.sin(angle)
    def P(q):
        u,v,w=q;return PL.p(x+f*(u*c-v*s),y+f*(u*s+v*c),z0+f*w)
    def E(k,q,rr,sub=3):ell(k,P(q),tuple(r*f*S for r in rr),angle,sub=sub)
    def limb(k,a,b,wx,wy):
        pa,pb=P(a),P(b);length=(pb-pa).length;rot=(pb-pa).to_track_quat('Z','Y').to_matrix().to_4x4()
        ell(k,(pa+pb)*.5,(wx*f*S,wy*f*S,length*.66),rot=rot,sub=3)
    E('gorilla',(0,.8,4.9),(3.02,3.75,2.72))
    E('gorilla',(0,-1.00,5.77),(3.72,2.68,2.72))
    E('gorilla',(0,2.7,4.1),(2.65,2.05,2.25))
    if silver:E('silver',(0,1.40,6.40),(2.94,3.05,1.55))
    # Neck and heavily muscled head; ears, brow, broad forward mouth and nose.
    E('gorilla',(0,-2.6,6.22),(2.17,1.78,2.05))
    E('gorilla',(0,-3.73,7.03),(1.98,1.69,1.98))
    E('gorilla',(0,-3.48,8.09),(1.10,1.13,1.27 if silver else .79))
    E('face',(0,-4.94,6.93),(1.67,.88,1.54))
    E('muzzle',(0,-5.49,6.39),(1.26,.75,.77))
    E('face',(0,-5.37,6.85),(.80,.66,.63))
    E('muzzle',(0,-5.89,6.84),(.64,.28,.34))
    for sg in (-1,1):
        E('furDark',(sg*1.62,-3.94,6.9),(.43,.29,.48))
        E('face',(sg*1.67,-4.04,6.92),(.30,.12,.32))
        E('muzzle',(sg*.80,-5.36,7.66),(.78,.34,.25))
        E('eye',(sg*.72,-5.61,7.42),(.15,.115,.13),sub=2)
        E('nostril',(sg*.31,-6.11,6.79),(.14,.095,.11),sub=2)
        E('gorilla',(sg*2.72,-.83,5.72),(1.72,1.55,1.88))
        limb('gorilla',(sg*2.94,-1.1,5.55),(sg*3.95,-2.13,2.87),1.16,1.25)
        limb('furDark',(sg*3.95,-2.13,2.87),(sg*3.73,-3.56,.75),.85,.84)
        E('furDark',(sg*3.74,-3.76,.53),(.84,1.05,.55))
        for i in range(3):E('face',(sg*3.74+(i-1)*.38,-4.15,.37),(.22,.42,.30),sub=2)
        limb('gorilla',(sg*1.7,2.75,4.28),(sg*2.47,3.40,2.23),1.29,1.2)
        limb('furDark',(sg*2.47,3.40,2.23),(sg*1.92,2.49,.55),.72,.75)
        E('furDark',(sg*2.0,2.37,.40),(.73,1.04,.42))
    if mother:
        # Infant clinging onto mother's back, little head peering over a shoulder,
        # grasping long dark arms and legs curled around torso.
        E('gorilla',(.20,.85,8.03),(1.12,1.48,.95))
        E('gorilla',(.18,-.49,8.94),(.74,.72,.78))
        E('face',(.18,-1.03,8.90),(.58,.35,.57))
        for sg in (-1,1):
            limb('furDark',(sg*.84,.18,8.32),(sg*1.8,-.02,7.08),.28,.30)
            limb('furDark',(sg*.65,1.65,7.98),(sg*1.42,1.2,7.03),.32,.31)
gorilla(-21,-51,2.65,.95,True)
gorilla(21,-39,2.05,.94,False,mother=True)
gorilla(7,-69,1.16,.45,False,True)
for k,bm in B.items():finish('Mountain gorilla family – '+k,bm,M[k],smooth_all=True)

# ------------------------------------------------------------------ gathering the meshes
for key, blobs in CROWNS.items():
    if blobs:
        blob_cloud(key, M[key], blobs, subdivisions=2)
finish('Tree trunks', STEMS, M['vnBark'], smooth_sides=True)
for key, bm in LEAVES.items():
    ob = finish(key + ' leaves', bm, M[key], smooth_all=True)
    ob.modifiers.new('Leaf thickness', 'SOLIDIFY').thickness = 0.0016
render('volcanoes-np')
