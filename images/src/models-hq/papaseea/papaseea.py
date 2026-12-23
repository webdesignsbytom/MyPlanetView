# Papase'ea Sliding Rocks (Samoa), built to the HQ standard (hq.py, parts.py, scenery.py), laid out in
# metres in a frame turned so the slides face the camera (a across, +b away), then into tile units.
# A stream comes out of the rainforest over two terraces of dark basalt: from the upper ledge (6 m) a
# smooth slide drops into a pool on the mid ledge (3 m), and from that pool two slides run down into
# the swimming pool at the foot, its rim of rock at 0.4 m and its water at -0.45 m; the outflow
# meanders off the front edge. The faces run at about 30 degrees where the water slides and steeper
# between. A concrete stair with its rail climbs on the right. Rainforest and breadfruit trees round
# it, ferns on the ground, people on the slides, swimming and on the rocks.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, meander_river, wood, grass_drifts, scenery_rock, RIM_IN
import bmesh
from mathutils import Vector, noise as mnoise

setup(base=False)
rng = random.Random(2214)
PL = Plan(0.05)
S = PL.S
K = Kit(PL)

TH = math.radians(-25.0)                                              # the slides' faces towards the camera
CT, SN = math.cos(TH), math.sin(TH)


def P2(a, b):
    return (a * CT - b * SN, a * SN + b * CT)


def plan(x, y):
    return x * CT + y * SN, -x * SN + y * CT


def rect(a0, a1, b0, b1):
    return [P2(a0, b0), P2(a1, b0), P2(a1, b1), P2(a0, b1)]


def nz(a, b, f, seed):
    return mnoise.noise(Vector((a * f, b * f, seed)))


# ------------------------------------------------------------------ the ground, in metres above G
UP_LANE = 1.5                                                         # the upper slide
MID_LANES = (-4.0, 4.5)                                               # the two lower slides
LANES = (UP_LANE,) + MID_LANES
W_LOW, W_MID = -0.45, 2.6                                             # the pools' water
POOL = (0.0, -15.6, 9.5, 4.6)                                         # the swimming pool: centre, half-axes
MIDPOOL = (0.5, -2.8, 6.8, 2.3)
SA, SB0, SB1, SZ0, SZ1 = 12.5, -14.0, 7.5, 0.1, 6.0                   # the stair: its line, foot and head


def pool_q(a, b, p):
    return math.hypot((a - p[0]) / p[2], (b - p[1]) / p[3])


def tier(a, b, c, ra, rb, rise, lanes):
    """A terrace's rise: its edge an arc in front, its sides running back; the face about 30 degrees
    where a slide runs and steep between."""
    q = math.hypot(a / ra, min(0.0, b - c) / rb)
    d = (1.0 - q) * rb + 0.7 * nz(a, b, 0.22, 3.1 + rise)
    w = 1.2 + 4.2 * max(math.exp(-((a - l) / 2.4) ** 2) for l in lanes)
    return rise * sst(-w / 2, w / 2, d)


def stair_z(b):
    return SZ0 + (SZ1 - SZ0) * (b - SB0) / (SB1 - SB0)


def H(a, b):
    r = math.hypot(a, b)
    h = tier(a, b, 1.0, 20.5, 11.0, 3.0, MID_LANES) + tier(a, b, 10.5, 17.0, 8.0, 3.0, (UP_LANE,))
    h += 0.18 * nz(a, b, 0.15, 7.7)
    h *= 1.0 - sst(21.5, 28.4, r)                                     # the hill falls to the turf at the rim
    # the slides' grooves, worn smooth
    for l, b_top, b_bot in ((UP_LANE, 15.0, -1.2), (MID_LANES[0], -4.2, -13.5), (MID_LANES[1], -4.2, -13.5)):
        e = abs(a - l) / 1.7
        if e < 1.0 and b_bot < b < b_top:
            h -= 0.32 * (1.0 - e * e) * sst(b_bot, b_bot + 1.0, b) * (1.0 - sst(b_top - 1.0, b_top, b))
    # the mid pool, cut into its ledge
    q = pool_q(a, b, MIDPOOL)
    if q < 1.0:
        h = min(h, 1.9 + 0.9 * q * q)
    # the swimming pool and its rim of rock at 0.4 m
    q = pool_q(a, b, POOL)
    if q < 1.0:
        h = min(h, -1.5 + 1.3 * q * q)
    elif q < 1.6:
        t = sst(1.0, 1.55, q)
        h = min(h, 0.4 + (h - 0.4) * sst(1.0, 1.3, q)) if h > 0.4 else 0.4 * (1.0 - t) + h * t
    # the stair's cutting
    if SB0 - 1.0 < b < SB1 + 0.5:
        h = min(h, stair_z(min(b, SB1)) - 0.05 + max(0.0, abs(a - SA) - 1.25) * 2.2)
    return h


TIERS = ((1.0, 20.5, 11.0, MID_LANES), (10.5, 17.0, 8.0, (UP_LANE,)))
SLIDES = ((UP_LANE, 15.0, -1.2), (MID_LANES[0], -4.2, -13.5), (MID_LANES[1], -4.2, -13.5))


def on_face(a, b, m=0.0):
    """On a terrace's face (its noise and width as tier() draws it)."""
    if math.hypot(a, b) > 23.0 + m:
        return False
    for c, ra, rb, lanes in TIERS:
        q = math.hypot(a / ra, min(0.0, b - c) / rb)
        d = (1.0 - q) * rb + 0.7 * nz(a, b, 0.22, 6.1)
        w = 1.2 + 4.2 * max(math.exp(-((a - l) / 2.4) ** 2) for l in lanes)
        if abs(d) < w / 2 + 0.35 + m:
            return True
    return False


def by_water(a, b, m=0.0):
    """The bare rock worn by the water: round the pools and along the slides, its edge ragged."""
    n = nz(a, b, 0.35, 9.3)
    if pool_q(a, b, POOL) < 1.3 + 0.12 * n + m / 4.6 or pool_q(a, b, MIDPOOL) < 1.35 + 0.15 * n + m / 2.3:
        return True
    for l, b_top, b_bot in SLIDES:
        if b_bot - 0.5 < b < b_top - 1.5 and abs(a - l) < 2.2 + 0.8 * n + m:
            return True
    return False


def rocky(a, b, m=0.0):
    return on_face(a, b, m) or by_water(a, b, m)


class Falls:
    """The terraces' rock, kept clear of trees; their water dressed after the ground."""
    order = 0

    def __init__(self, land):
        self.land = land
        self.i_rock = land.mat(scenery_rock('ppBasalt', '#3e3b37', dark='#33302d', scale=0.05, bump=0.45))
        self.i_concrete = land.mat(material('ppCut', '#8d8980', 0.9, vary='#848079', vary_scale=40.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        a, b = plan(x / S, y / S)
        if abs(a - SA) < 1.25 and SB0 - 0.5 < b < SB1 + 0.5:
            return self.i_concrete
        if rocky(a, b) or (nzv < 0.7 and math.hypot(a, b) < 23.0) or (abs(a - SA) < 4.0 and SB0 < b < SB1 + 1.0 and nzv < 0.85):
            return self.i_rock
        return None

    def clear(self, x, y, r):
        a, b = plan(x / S, y / S)
        m = r / S
        if rocky(a, b, m + 0.6):
            return False
        if abs(a - SA) < 2.2 + m and SB0 - 1.5 - m < b < SB1 + 1.5 + m:
            return False
        return True

    def dress(self):
        pass


land = Land(base=lambda x, y: H(*plan(x / S, y / S)) * S, grass=('#5f8f3a', '#699942'))
falls = land.add(Falls(land))
P2t = lambda a, b: (P2(a, b)[0] * S, P2(a, b)[1] * S)
meander_river(land, [P2t(0.0, -18.0), P2t(1.8, -22.5), P2t(-0.8, -27.0), P2t(-2.5, -33.0)], width=0.11, depth=0.03, level=-0.026, wiggle=0.8,
              seed=2215, bar='pebble', reeds=40, riffles=2, colour='#4f8f8a')
land.build()

# ------------------------------------------------------------------ the water: the pools, the slides' sheets, foam where they land
M['ppWater'] = material('ppWater', '#4f8f8a', 0.1, vary='#5b9c96', vary_scale=7.0, bump=0.04, bump_scale=40.0)
M['ppSheet'] = material('ppSheet', '#d4ebf1', 0.2, vary='#e6f4f7', vary_scale=1.0 / (0.6 * S))
M['ppFoam'] = material('ppFoam', '#f5f8f8', 0.6)


def pool_water(name, p, level):
    bm = bmesh.new()
    ring = []
    for k in range(72):
        t = 2 * math.pi * k / 72
        ring.append(bm.verts.new(PL.p(*P2(p[0] + 1.03 * p[2] * math.cos(t), p[1] + 1.03 * p[3] * math.sin(t)), level)))
    bm.faces.new(ring)
    return finish(name, bm, M['ppWater'], smooth_sides=False)


pool_water('poolLow', POOL, W_LOW)
pool_water('poolMid', MIDPOOL, W_MID)


def water_at(a, b):
    if pool_q(a, b, POOL) < 1.0:
        return W_LOW
    if pool_q(a, b, MIDPOOL) < 1.0:
        return W_MID
    return None


def sheet(name, lane, b_top, b_bot, hw=0.75, step=0.25):
    """The water's sheet down a slide's groove, from where it leaves a pool or ledge to where it lands."""
    rows, b = [], b_top
    started = False
    while b > b_bot:
        wl = water_at(lane, b)
        wet = wl is not None and H(lane, b) < wl + 0.02
        if wet and started:
            break
        if not wet:
            started = True
            rows.append(b)
        b -= step
    bm = bmesh.new()
    prev = None
    for b in rows:
        row = [bm.verts.new(PL.p(*P2(lane + hw * u, b), H(lane + hw * u, b) + 0.07)) for u in (-1.0, -0.5, 0.0, 0.5, 1.0)]
        if prev:
            for k in range(4):
                bm.faces.new([prev[k], prev[k + 1], row[k + 1], row[k]])
        prev = row
    finish(name, bm, M['ppSheet'], smooth_all=True)
    return rows[-1] - step if rows else b_bot


ends = [(UP_LANE, sheet('slideUpper', UP_LANE, 15.0, -4.0))]
for k, l in enumerate(MID_LANES):
    ends.append((l, sheet(f'slideLower{k}', l, -3.0, -15.0)))
for l, b in ends:
    wl = water_at(l, b) if water_at(l, b) is not None else H(l, b)
    for j in range(7):
        K.blob('foam', *P2(l + rng.uniform(-1.2, 1.2), b + rng.uniform(-1.1, 0.4)), wl + 0.05, rng.uniform(0.35, 0.6), squat=0.45)

# ------------------------------------------------------------------ the concrete stair and its rail, on the right
n = 24
tread = (SB1 - SB0) / n
rise = (SZ1 - SZ0) / n
posts = []
for k in range(n):
    b0 = SB0 + k * tread
    top = SZ0 + rise * (k + 1)
    K.solid('concrete', rect(SA - 1.1, SA + 1.1, b0, b0 + tread + 0.02), top - rise - 0.6, top)
    if k % 3 == 0 or k == n - 1:
        posts.append((b0 + tread / 2, top))
for b, top in posts:
    K.turned_box('rail', *P2(SA + 0.95, b), 0.09, 0.09, top - 0.1, top + 1.0, TH)
bmr = K.bm('rail')
for (b0, z0), (b1, z1) in zip(posts, posts[1:]):
    sq = [(-0.05, -0.05), (0.05, -0.05), (0.05, 0.05), (-0.05, 0.05)]
    add_prism(bmr, [bmr.verts.new(PL.p(*P2(SA + 0.95 + u, b0), z0 + 1.0 + w)) for u, w in sq],
              [bmr.verts.new(PL.p(*P2(SA + 0.95 + u, b1), z1 + 1.0 + w)) for u, w in sq])

# ------------------------------------------------------------------ rainforest and breadfruit trees, ferns
def forest(x, y):
    a, b = plan(x / S, y / S)
    if b < -7.5 and abs(a) < 12.0:
        return -1.0
    return 1.0


def breadfruit(x, y):
    a, b = plan(x / S, y / S)
    return 1.0 if (b < -9.0 and 13.0 < abs(a) < 26.0) else -1.0


wood(land, forest, kind='broadleaf', size=0.11, density=1.0, cap=110, seed=2216, gaps=0.15,
     colours=('#2f6a2c', '#3b7a33', '#2a5e2a'))
wood(land, breadfruit, kind='broadleaf', size=0.085, density=0.8, cap=14, seed=2217, gaps=0.3,
     colours=('#4f8f34', '#5a9a3a', '#47822f'))
grass_drifts(land, None, size=0.032, density=1.1, cap=320, seed=2218, colours=('#3f7d34', '#4b8c3a', '#35702e'))

# ------------------------------------------------------------------ people: on the slides, swimming, on the rocks and the stair
PS = PL.people_scale(1.5)
SPOTS = [(*P2(MID_LANES[0], -9.6), H(MID_LANES[0], -9.6) + 0.05), (*P2(MID_LANES[1] + 0.2, -7.9), H(MID_LANES[1] + 0.2, -7.9) + 0.05),
         (*P2(UP_LANE, 2.6), H(UP_LANE, 2.6) + 0.05)]
for a, b in ((-3.5, -16.5), (2.0, -14.8), (5.5, -17.0), (-6.5, -14.2)):
    SPOTS.append((*P2(a, b), W_LOW - 1.75 * 1.5 * 0.62))
for a, b in ((-9.8, -18.5), (8.6, -20.0), (-7.5, -5.0)):
    SPOTS.append((*P2(a, b), H(a, b) + 0.02))
for k in (5, 14):
    b = SB0 + (k + 0.5) * tread
    SPOTS.append((*P2(SA - 0.3, b), SZ0 + rise * (k + 1)))
K.people(SPOTS, PS, seed=2219)

K.build({'foam': M['ppFoam'], 'concrete': material('ppConcrete', '#b9b5ab', 0.9, vary='#aeaa9f', vary_scale=1.0 / (1.0 * S)),
         'rail': material('ppRail', '#6f7378', 0.5, metallic=0.6)})
render('papaseea')
