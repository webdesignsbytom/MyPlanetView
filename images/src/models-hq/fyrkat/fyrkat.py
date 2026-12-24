# Fyrkat, the Viking-age ring fortress by Hobro, in the high-quality look (hq.py, parts.py), laid out in
# metres (x east, y north), drawn as it stood about 980: the round grass rampart, 120 m across inside,
# cut by its four gates at the compass points, each a timber-lined passage with a walkway bridging it;
# the two timber-paved streets crossing at the middle from gate to gate, and the trampled ring road
# inside the rampart's foot. In each quarter four longhouses round a square yard, their bowed walls of
# tarred upright planks, the raking posts of the gallery down each side, doors in plank frames, and the
# curved, hipped roofs of oak shingles in courses with their ridge boards. Groups of trees on the
# meadow behind the rampart, and people about the streets and yards.
# (A liberty: today only the rampart stands, the houses marked out in the grass and one rebuilt
# outside; all sixteen are drawn rebuilt, as that one is, so the tile reads as the fortress, and drawn
# a little short, 24 m for 28.5, so each yard's four fit inside the ring.)
# Run: blender -b --factory-startup -P fyrkat.py -- fyrkat-1024.png 1024 fyrkat.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood

setup(base=False)
rng = random.Random(980)
PL = Plan(1.494 / 83.0)
S = PL.S
K = Kit(PL)

# ------------------------------------------------------------------ materials
M['fkGrass'] = material('fkGrass', '#7aa94c', 0.92, vary='#84b155', vary_scale=1.0 / (6.0 * S), bump=0.3, bump_scale=1.0 / (0.1 * S))
M['fkBank'] = material('fkBank', '#4f7a31', 0.92, vary='#5c8838', vary_scale=1.0 / (3.0 * S), bump=0.6, bump_scale=1.0 / (0.12 * S))
M['fkTrack'] = material('fkTrack', '#b29c74', 0.95, vary='#a28c66', vary_scale=1.0 / (1.5 * S), bump=0.3, bump_scale=1.0 / (0.06 * S))
M['fkPlank'] = boarded(material('fkPlank', '#4f3a2b', 0.8, vary='#45322a', vary_scale=1.0 / (2.0 * S)), 0.32 * S, strength=0.3, gap=0.35)
M['fkTimber'] = material('fkTimber', '#76573c', 0.8, vary='#664a33', vary_scale=1.0 / (0.8 * S))
M['fkShingle'] = cavity(banded(material('fkShingle', '#8f7457', 0.85, vary='#7c634a', vary_scale=1.0 / (2.5 * S), bump=0.3, bump_scale=1.0 / (0.05 * S)),
                               'Z', 0.628 / (0.42 * S), strength=0.45), 0.02, 0.5)
M['fkRidge'] = material('fkRidge', '#5e4a38', 0.8)
M['fkDoor'] = material('fkDoor', '#2c2119', 0.85)
M['fkDeckX'] = banded(material('fkDeckX', '#a5865e', 0.85, vary='#937552', vary_scale=1.0 / (1.0 * S)), 'X', 0.628 / (0.45 * S), strength=0.5)
M['fkDeckY'] = banded(material('fkDeckY', '#a5865e', 0.85, vary='#937552', vary_scale=1.0 / (1.0 * S)), 'Y', 0.628 / (0.45 * S), strength=0.5)

# ------------------------------------------------------------------ the ground: the rampart and its gates
CREST, HALF, HIGH = 68.0, 7.0, 5.0
GATES = [(1.0, 0.0), (0.0, 1.0), (-1.0, 0.0), (0.0, -1.0)]
PASS = 2.9                                                            # the passage's half-width


def bank(r):
    """The rampart's height across it: a rounded top, its sides falling away smoothly."""
    t = abs(r - CREST) / HALF
    if t >= 1.0:
        return 0.0
    return HIGH * (1.0 if t < 0.22 else 0.5 * (1.0 + math.cos(math.pi * (t - 0.22) / 0.78)))


def height_m(x, y):
    h = bank(math.hypot(x, y))
    if h > 0.0:
        for dx, dy in GATES:
            if x * dx + y * dy > 0.0:
                lat = abs(-x * dy + y * dx)
                if lat < PASS + 0.6:
                    h *= sst(PASS, PASS + 0.6, lat)
    return h


def pick(z, nzv, x, y):
    if z / S > 0.3:
        return 1
    r = math.hypot(x, y) / S
    return 2 if 58.5 < r < 61.0 else 0


ground_tile(lambda x, y: height_m(x / S, y / S) * S, [M['fkGrass'], M['fkBank'], M['fkTrack']], pick, rings=300, segs=900)


# ------------------------------------------------------------------ helpers
def beam(role, a, b, t):
    """A square timber from a to b ((x, y, z) in metres), t thick."""
    bm = K.bm(role)
    A, B = PL.p(*a), PL.p(*b)
    d = (B - A).normalized()
    side = d.cross(Vector((0.0, 0.0, 1.0)))
    side = side.normalized() if side.length > 1e-6 else Vector((1.0, 0.0, 0.0))
    up = side.cross(d).normalized()
    h = 0.5 * t * S
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    add_prism(bm, [bm.verts.new(A + side * (h * i) + up * (h * j)) for i, j in corners], [bm.verts.new(B + side * (h * i) + up * (h * j)) for i, j in corners])


def rot(cx, cy, ang):
    c, s_ = math.cos(ang), math.sin(ang)
    return lambda u, v: (cx + c * u - s_ * v, cy + s_ * u + c * v), (c, s_)


# ------------------------------------------------------------------ the gates
for gx, gy in GATES:
    lx, ly = -gy, gx                                                  # across the passage
    for sgn in (-1.0, 1.0):
        prof = [(60.8, -0.2), (75.2, -0.2)] + [(r, bank(r) + 0.5) for r in [75.2 - 0.6 * k for k in range(24)] + [60.8]]
        K.side_prism('plank', sgn * (PASS + 0.15) * lx, sgn * (PASS + 0.15) * ly, gx, gy, 0.3, prof)
        for r in (61.2, 65.0, 71.0, 74.9):                            # the posts holding the facing
            px, py = r * gx + sgn * (PASS - 0.05) * lx, r * gy + sgn * (PASS - 0.05) * ly
            K.box('timber', px - 0.22, py - 0.22, px + 0.22, py + 0.22, -0.2, bank(r) + 0.85)
    # the walkway bridging the passage at the crest, its rails
    deck = [((66.3 * gx + s1 * 4.4 * lx), (66.3 * gy + s1 * 4.4 * ly)) for s1 in (-1.0, 1.0)]
    deck += [((69.7 * gx + s1 * 4.4 * lx), (69.7 * gy + s1 * 4.4 * ly)) for s1 in (1.0, -1.0)]
    K.solid('timber', deck, HIGH - 0.15, HIGH + 0.3)
    for r in (66.5, 69.5):
        beam('timber', (r * gx - 3.4 * lx, r * gy - 3.4 * ly, HIGH + 1.2), (r * gx + 3.4 * lx, r * gy + 3.4 * ly, HIGH + 1.2), 0.22)
        for s1 in (-3.3, 0.0, 3.3):
            px, py = r * gx + s1 * lx, r * gy + s1 * ly
            K.box('timber', px - 0.12, py - 0.12, px + 0.12, py + 0.12, HIGH + 0.2, HIGH + 1.3)

# ------------------------------------------------------------------ the streets: timber-paved, kerbed, crossing at the middle
ROAD = 2.4
K.solid('deckX', [(-75.2, -ROAD), (75.2, -ROAD), (75.2, ROAD), (-75.2, ROAD)], -0.05, 0.16)
K.solid('deckY', [(-ROAD, -75.2), (ROAD, -75.2), (ROAD, 75.2), (-ROAD, 75.2)], -0.05, 0.19)
for a0, a1 in ((-75.2, -ROAD - 0.3), (ROAD + 0.3, 75.2)):
    for s1 in (-1.0, 1.0):
        y0 = s1 * (ROAD + 0.15)
        K.box('timber', a0, y0 - 0.15, a1, y0 + 0.15, -0.05, 0.32)
        K.box('timber', y0 - 0.15, a0, y0 + 0.15, a1, -0.05, 0.33)

# ------------------------------------------------------------------ the longhouses
L2 = 12.0
QC, QA = 24.2, 16.9                                                  # a quarter's middle, a house's distance from it


def half_w(u):
    return 2.1 + 1.1 * (1.0 - (u / L2) ** 2)


def longhouse(hx, hy, ang, seed):
    W, (c, s_) = rot(hx, hy, ang)
    lr = random.Random(seed)

    def norm(lu, lv):
        n = math.hypot(lu, lv)
        lu, lv = lu / n, lv / n
        return c * lu - s_ * lv, s_ * lu + c * lv

    us = [-L2 + 2 * L2 * k / 20 for k in range(21)]
    outline = [W(u, -half_w(u)) for u in us] + [W(u, half_w(u)) for u in reversed(us)]
    K.solid('plank', outline, -0.2, 3.15)
    K.band('timber', outline, -0.2, 0.4, 0.14)                        # the sill beam
    # doors: two down each side, one in each end, in plank frames
    for side in (-1.0, 1.0):
        for u0 in (-4.8, 4.8):
            nx, ny = norm(side * 2.2 * u0 / L2 ** 2, side)
            px, py = W(u0, side * half_w(u0))
            K.opening('timber', px, py, 0.0, 1.7, 2.35, nx, ny, 'rect', 0.3)
            K.opening('door', px, py, 0.0, 1.15, 2.05, nx, ny, 'rect', 0.42)
        nx, ny = norm(side, 0.0)
        px, py = W(side * L2, 0.0)
        K.opening('timber', px, py, 0.0, 1.8, 2.5, nx, ny, 'rect', 0.3)
        K.opening('door', px, py, 0.0, 1.2, 2.2, nx, ny, 'rect', 0.42)
    # the raking posts of the gallery, leaning in to the wall plate
    for side in (-1.0, 1.0):
        for k in range(11):
            u = -10.0 + 2.0 * k
            if abs(abs(u) - 4.8) < 0.9:
                continue
            beam('timber', (*W(u, side * (half_w(u) + 1.0)), -0.1), (*W(u, side * (half_w(u) + 0.15)), 2.95), 0.28)
    # the roof: bowed eaves, a curved ridge, hipped ends, oak shingles in courses
    A, EAVE, OVER = L2 + 1.2, 1.7, 1.2
    BEND = half_w(L2) + OVER
    NA, NB = 64, 22

    def ridge(u):
        return 7.6 - 0.9 * (u / L2) ** 2

    def bw(u):
        return half_w(max(-L2, min(L2, u))) + OVER

    top, bot = [], []
    bm = K.bm('shingle')
    for i in range(NA + 1):
        s1 = -1.0 + 2.0 * i / NA
        u = s1 * A
        rowt, rowb = [], []
        for j in range(NB + 1):
            t = -1.0 + 2.0 * j / NB
            f = min(1.0, 1.0 - abs(t), (1.0 - abs(s1)) * A / (BEND * 1.05))
            z = EAVE + (ridge(u) - EAVE) * f
            x, y = W(u, t * bw(u))
            rowt.append(bm.verts.new(PL.p(x, y, z)))
            rowb.append(bm.verts.new(PL.p(x, y, z - 0.32)))
        top.append(rowt)
        bot.append(rowb)
    for i in range(NA):
        for j in range(NB):
            bm.faces.new((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]))
            bm.faces.new((bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j], bot[i][j]))
    ring_t = [top[i][0] for i in range(NA + 1)] + [top[NA][j] for j in range(1, NB + 1)] + [top[i][NB] for i in range(NA - 1, -1, -1)] + [top[0][j] for j in range(NB - 1, 0, -1)]
    ring_b = [bot[i][0] for i in range(NA + 1)] + [bot[NA][j] for j in range(1, NB + 1)] + [bot[i][NB] for i in range(NA - 1, -1, -1)] + [bot[0][j] for j in range(NB - 1, 0, -1)]
    for k in range(len(ring_t)):
        k2 = (k + 1) % len(ring_t)
        bm.faces.new((ring_t[k], ring_b[k], ring_b[k2], ring_t[k2]))
    # the ridge board along the top, and the smoke vents on it
    ue = A - BEND * 1.05
    pts = [-ue + 2 * ue * k / 8 for k in range(9)]
    for a, b in zip(pts, pts[1:]):
        beam('ridge', (*W(a, 0.0), ridge(a) + 0.05), (*W(b, 0.0), ridge(b) + 0.05), 0.42)
    for u0 in (-ue * 0.55, ue * 0.55):
        x, y = W(u0, 0.0)
        z0 = ridge(u0)
        beam('ridge', (x, y, z0 - 0.2), (x, y, z0 + 0.75), 0.9)
        bmv = K.bm('shingle')
        p = [PL.p(*W(u0 + du, dv), z0 + dz) for du, dv, dz in ((-0.75, -0.75, 0.7), (0.75, -0.75, 0.7), (0.75, 0.75, 0.7), (-0.75, 0.75, 0.7))]
        ap = PL.p(x, y, z0 + 1.15)
        vs = [bmv.verts.new(q) for q in p]
        va = bmv.verts.new(ap)
        for k in range(4):
            bmv.faces.new((vs[k], vs[(k + 1) % 4], va))
        bmv.faces.new(list(reversed(vs)))
    # a woodpile or a cart by the house now and then
    if lr.random() < 0.5:
        u0 = lr.choice((-7.5, 7.5))
        side = lr.choice((-1.0, 1.0))
        x, y = W(u0, side * (half_w(u0) + 3.2))
        for k in range(3):
            beam('timber', (*W(u0 - 1.2, side * (half_w(u0) + 2.9 + 0.35 * k)), 0.25), (*W(u0 + 1.2, side * (half_w(u0) + 2.9 + 0.35 * k)), 0.25), 0.45)
        for k in range(2):
            beam('timber', (*W(u0 - 1.0, side * (half_w(u0) + 3.07 + 0.35 * k)), 0.65), (*W(u0 + 1.0, side * (half_w(u0) + 3.07 + 0.35 * k)), 0.65), 0.45)


HOUSES = []
seed = 0
for qx in (-1.0, 1.0):
    for qy in (-1.0, 1.0):
        cx, cy = qx * QC, qy * QC
        for (dx, dy), ang in (((0.0, QA), 0.0), ((0.0, -QA), 0.0), ((QA, 0.0), math.pi / 2), ((-QA, 0.0), math.pi / 2)):
            seed += 1
            longhouse(cx + dx, cy + dy, ang, seed)
            HOUSES.append((cx + dx, cy + dy, ang))


def in_house(x, y, g):
    for hx, hy, ang in HOUSES:
        c, s_ = math.cos(ang), math.sin(ang)
        u, v = c * (x - hx) + s_ * (y - hy), -s_ * (x - hx) + c * (y - hy)
        if abs(u) < L2 + 1.2 + g and abs(v) < half_w(max(-L2, min(L2, u))) + 1.3 + g:
            return True
    return False


# ------------------------------------------------------------------ trees in groups on the meadow behind the rampart
BACK = (math.sin(math.radians(32.0)), math.cos(math.radians(32.0)))


def behind(x, y):
    r = math.hypot(x, y)
    if r < 1e-6:
        return -1.0
    radial = min(r - 76.0 * S, 1.47 - r) * 12.0
    groups = max(1.0 - math.hypot(x - gx * S, y - gy * S) / (11.0 * S) for gx, gy in GROVES)
    return min(radial, groups)


GROVES = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a, r in ((22.0, 80.0), (62.0, 80.0), (118.0, 80.0), (152.0, 80.0))]
wood(None, behind, kind='broadleaf', size=0.052, density=1.0, cap=60, seed=980, gaps=0.2)

# ------------------------------------------------------------------ people about the streets and yards
SPOTS = []
for _ in range(4000):
    if len(SPOTS) >= 46:
        break
    x, y = rng.uniform(-60.0, 60.0), rng.uniform(-60.0, 60.0)
    r = math.hypot(x, y)
    on_street = (abs(x) < ROAD - 0.5 or abs(y) < ROAD - 0.5) and r < 56.0
    in_yard = abs(abs(x) - QC) < 11.0 and abs(abs(y) - QC) < 11.0
    on_ring = 59.0 < r < 60.6
    if not (on_street or in_yard or on_ring) or in_house(x, y, 0.3) or any(math.hypot(x - p, y - q) < 3.0 for p, q, _z in SPOTS):
        continue
    SPOTS.append((x, y, 0.19 if on_street else 0.0))
K.people(SPOTS, PL.people_scale(1.5), seed=980)

K.build({'plank': M['fkPlank'], 'timber': M['fkTimber'], 'shingle': M['fkShingle'], 'ridge': M['fkRidge'], 'door': M['fkDoor'],
         'deckX': M['fkDeckX'], 'deckY': M['fkDeckY']})
render('fyrkat')
