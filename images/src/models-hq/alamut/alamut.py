# Alamut Castle, Iran, in the high-quality look (hq.py, parts.py), laid out in metres: the Nizari
# fortress of Hassan-i Sabbah, the "eagle's nest", on its long crag over the Alamut valley. The crag of
# conglomerate in beds, its cliffs sheer below the walls, boulders in the scree at its foot; along its top
# the ruined curtain wall of rubble stone, its top ragged and broken through in places, its round towers
# standing to different heights with their tops fallen; the upper castle on the higher west end behind its
# own wall, the shell of its keep; in the lower castle the footings of rooms, the rock-cut cistern with
# water in it, a fragment of a vault; the gate between two tower stumps, reached by the stone stair that
# climbs a spur of rock in two flights, iron rails beside it. The meadow round the crag's foot, the path
# to the stair, poplars, walnut trees and bushes, people climbing.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P alamut.py -- alamut-1024.png 1024 alamut.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1090)
PL = Plan(0.047, origin=(0.0, -1.5))
S = PL.S
M['alRock'] = cavity(layered('alRock', ['#8f826e', '#85796a', '#998c77', '#7e7264'], scale=0.314 / (6.0 * S), distortion=1.2, rough=0.92,
                             bump=0.6, bump_scale=90, detail=1.5), 0.05, 0.45)
M['alTop'] = material('alTop', '#aaa168', 0.95, vary='#958c58', vary_scale=9, bump=0.5, bump_scale=300)
M['alScree'] = material('alScree', '#b8a88b', 0.95, vary='#a39477', vary_scale=12, bump=0.7, bump_scale=420)
M['alMeadow'] = material('alMeadow', '#8fae55', 0.9, vary='#7b9a48', vary_scale=8, bump=0.4, bump_scale=300)
M['alPath'] = material('alPath', '#d0bb95', 0.95, vary='#c2ac86', vary_scale=12, bump=0.5, bump_scale=500)
M['alWall'] = cavity(rubble('alWall', '#cbc0a8', '#978b75', 0.55, 0.3, S, vary='#b7ab93'), 0.03, 0.45)
M['alStone'] = cavity(material('alStone', '#c9b99c', 0.85, vary='#b8a88b', vary_scale=14, bump=0.3, bump_scale=200), 0.02, 0.45)
M['alBoulder'] = cavity(material('alBoulder', '#857a69', 0.92, vary='#968a77', vary_scale=20, bump=0.8, bump_scale=160), 0.03, 0.5)
M['alWater'] = material('alWater', '#4f7c84', 0.08, vary='#5b8a90', vary_scale=6)
M['alBark'] = material('alBark', '#6d5a46', 0.9, vary='#5c4b3a', vary_scale=30, bump=0.4, bump_scale=300)
M['alLeaf'] = material('alLeaf', '#5b8a3a', 0.85, vary='#679a44', vary_scale=12, bump=0.3, bump_scale=110)
M['alLeafDark'] = material('alLeafDark', '#476f2f', 0.85, vary='#527d36', vary_scale=12, bump=0.3, bump_scale=110)
Z0 = 0.05
H = 10.5                                     # the crag's top
UP = 2.4                                     # the upper castle stands this much higher, at the west end
CLIFF = 1.4                                  # the cliff's width, from its top to its foot
TAL = 6.5                                    # the scree's reach beyond the cliff's top
TOP = [(-22.0, -2.0), (-17.0, -7.5), (-6.0, -9.5), (8.0, -9.5), (18.0, -7.5), (22.0, -3.0), (22.5, 2.5), (16.0, 7.5), (2.0, 9.0),
       (-12.0, 8.5), (-20.0, 6.0), (-23.0, 2.0)]
CIST = (1.0, -1.0, 5.5, 2.5)                 # the cistern
GATE = (9.6, -7.4)
STAIR = [(14.0, -19.0), (23.0, -14.5), (12.0, -10.6), GATE]        # the foot, the turn, the top of the flights, the gate
LEGS = [math.hypot(bx - ax, by - ay) for (ax, ay), (bx, by) in zip(STAIR, STAIR[1:])]
CLIMB = LEGS[0] + LEGS[1]
PATHS = [((6.0, -36.0), STAIR[0], 1.2), (STAIR[0], (-6.0, -22.0), 1.0), (GATE, (2.0, -3.0), 0.9), ((2.0, -3.0), (-7.0, 1.0), 0.9)]


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def inside(px, py, poly):
    c = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
            c = not c
    return c


def seg_near(px, py, ax, ay, bx, by):
    """The distance from a point to a segment, and how far along the segment its nearest point lies."""
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy), t


def seg_dist(px, py, ax, ay, bx, by):
    return seg_near(px, py, ax, ay, bx, by)[0]


def signed(px, py):
    """Distance outside the crag's top (negative inside), its edge made ragged."""
    d = min(seg_dist(px, py, *a, *b) for a, b in zip(TOP, TOP[1:] + TOP[:1]))
    d = -d if inside(px, py, TOP) else d
    return (d + 0.6 * math.sin(0.35 * px + 1.3) * math.sin(0.5 * py) + 0.35 * math.sin(0.9 * px + 0.4 * py)
            + 0.35 * abs(math.sin(1.6 * px + 0.9 * py)) * math.sin(0.7 * px - 1.1 * py))


def upper(px):
    return UP * ease((-px - 7.0) / 3.0)


def stair_near(px, py):
    """The distance to the stair's line, and the stair's height there: rising evenly up the two flights
    from the meadow to the crag's top, then level to the gate."""
    best, s0, height_ = 1e9, 0.0, 0.0
    for (a, b), L in zip(zip(STAIR, STAIR[1:]), LEGS):
        d, t = seg_near(px, py, *a, *b)
        if d < best:
            best, height_ = d, H * min(1.0, (s0 + t * L) / CLIMB)
        s0 += L
    return best, height_


def natural(px, py):
    sd = signed(px, py)
    top = H + upper(px)
    if sd <= 0.0:
        return top + 0.12 * min(-sd, 2.0)
    if sd < CLIFF:
        return top - top * 0.65 * (sd / CLIFF) ** 0.85
    if sd < TAL:
        return top * 0.35 * (1.0 - ease((sd - CLIFF) / (TAL - CLIFF)) ** 0.8)
    return 0.15 * math.sin(px * 0.21) * math.sin(py * 0.17)


def gh(px, py):
    """The ground's height in metres: the crag's top, its cliffs, the scree, the meadow; the spur of rock
    the stair climbs, cut down into the cliff and built up over the scree; the cistern cut in."""
    if CIST[0] < px < CIST[2] and CIST[1] < py < CIST[3]:
        return H - 2.4
    g = natural(px, py)
    d, z = stair_near(px, py)
    if d < 3.2:
        return g + (z - g) * (1.0 - ease((d - 1.4) / 1.8))
    return g


def height(x, y):
    return (Z0 + gh(x / S + PL.ox, y / S + PL.oy)) * S


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    zm = z / S - Z0
    if any(seg_dist(mx, my, *a, *b) < w for a, b, w in PATHS) and nz > 0.8:
        return 4
    if nz < 0.62:
        return 2
    if zm > H - 0.6:
        return 1
    if zm > 0.5:
        return 3
    return 0


land = ground_tile(height, [M['alMeadow'], M['alTop'], M['alRock'], M['alScree'], M['alPath']], pick, rings=340, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def floor_under(cx, cy, r):
    """The lowest ground under a footing of radius r, so nothing built on the cliff's edge hangs in the air."""
    return min([gh(cx, cy)] + [gh(cx + r * math.cos(2 * math.pi * k / 12), cy + r * math.sin(2 * math.pi * k / 12)) for k in range(12)]) - 0.6


def sector(cx, cy, ro, ri, a0, a1, n=2):
    outer = [(cx + ro * math.cos(a0 + (a1 - a0) * k / n), cy + ro * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    inner = [(cx + ri * math.cos(a0 + (a1 - a0) * k / n), cy + ri * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n, -1, -1)]
    return outer + inner


def ragged(pts, thick, lo, hi, seed, skip=None, breach=0.12, slits=False):
    """A ruined wall along a line of points, of rubble from the rock up: its top ragged, standing between
    lo and hi above the ground as a slow wave runs along it, sloping down into the breaches where the
    wave falls below `breach` and the wall is gone; with slits, arrow slits in its outer face (the left
    of the line's way, as the outline runs round anticlockwise) where it stands high enough."""
    r_ = random.Random(seed)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        dx, dy = (bx - ax) / L, (by - ay) / L
        e = thick / 2
        n = max(2, int((L + 2 * e) / 0.6))
        run = []
        for i in range(n + 1):
            u = -e + (L + 2 * e) * i / n
            x, y = ax + dx * u, ay + dy * u
            wave = min(1.0, max(0.0, 0.5 + 0.35 * math.sin(x * 0.31 + y * 0.23 + seed) + 0.2 * math.sin(x * 0.9 - y * 0.7 + 2 * seed)))
            gone = wave < breach or (skip is not None and skip(x, y))
            if not gone:
                run.append((u, x, y, lo + (hi - lo) * wave))
            if run and (gone or i == n):
                if len(run) > 1:
                    k = len(run)
                    tops = [(u_, gh(x_, y_) + h_ * min(1.0, 0.45 + 0.28 * min(j, k - 1 - j)) + r_.uniform(-0.25, 0.25))
                            for j, (u_, x_, y_, h_) in enumerate(run)]
                    floor = min(floor_under(x_, y_, thick * 0.7) for _, x_, y_, _ in run)
                    K.relief('wall', ax, ay, dy, -dx, -thick / 2, thick / 2, [(run[0][0], floor), (run[-1][0], floor)] + tops[::-1])
                    for j in range(2, k - 2, 6 if slits else k):
                        _, x_, y_, _ = run[j]
                        if tops[j][1] > gh(x_, y_) + 2.8:
                            K.opening('shade', x_ + dy * thick / 2, y_ - dx * thick / 2, gh(x_, y_) + 1.3, 0.28, 1.0, dy, -dx, 'rect', 0.25)
                run = []


def tower(cx, cy, r, h, seed):
    """A round tower of rubble from the rock up, standing h above the crag's top, its top fallen: the
    ring highest on one side, broken down to a stub on the other."""
    r_ = random.Random(seed)
    g = gh(cx, cy)
    foot = floor_under(cx, cy, r * 0.8)
    cylinder(f'tower{seed}', M['alWall'], r * S, (g + h - 1.2 - foot) * S, PL.p(cx, cy, foot), segs=32)
    a_hi = r_.uniform(0, 2 * math.pi)
    for k in range(20):
        a0 = 2 * math.pi * k / 20
        c = math.cos(a0 + math.pi / 20 - a_hi)
        top = g + h + 1.4 * c + r_.uniform(-0.3, 0.3)
        if c < -0.75:
            top = g + h - 0.9 + r_.uniform(0.0, 0.3)
        K.solid('wall', sector(cx, cy, r, r - 0.7, a0, a0 + 2 * math.pi / 20 + 0.004), g + h - 1.3, top)
    for a in (-0.5 * math.pi - 0.7, -0.5 * math.pi + 0.5):
        K.opening('shade', cx + r * math.cos(a), cy + r * math.sin(a), g + 1.6, 0.3, 1.1, math.cos(a), math.sin(a), 'rect', 0.25)


# ------------------------------------------------------------------ the curtain wall round the top, its towers, the gate
RING = offset_outline(TOP, -1.9)
ragged(RING + RING[:1], 1.4, 2.4, 5.4, 7, skip=lambda x, y: math.hypot(x - GATE[0], y - GATE[1]) < 2.6, slits=True)
for k, (x, y) in enumerate(offset_outline(TOP, -2.3)):
    if math.hypot(x - GATE[0], y - GATE[1]) > 5.0 and k % 2 == 0:
        tower(x, y, rng.uniform(1.9, 2.4), rng.uniform(4.8, 7.2), 20 + k)
ga = math.atan2(2.0, 10.0)                                                # the gate's wall runs with the edge
gx, gy = GATE
for s in (-1, 1):
    tower(gx + s * 2.3 * math.cos(ga), gy + s * 2.3 * math.sin(ga), 1.8, 6.2 + 0.6 * s, 60 + s)
K.turned_box('wall', gx, gy, 2.8, 1.8, H - 1.0, H + 5.6, ga)
fx, fy = gx + 0.9 * math.sin(ga), gy - 0.9 * math.cos(ga)              # the gate's outer face
K.opening('shade', fx, fy, H + 0.15, 1.5, 2.6, math.sin(ga), -math.cos(ga), 'round', 0.3)
K.relief('stone', fx, fy, math.sin(ga), -math.cos(ga), -0.1, 0.15, [(u, H + 0.15 + v) for u, v in Kit.arch_band(2.1, 2.9, 1.5, 2.6, 'round')])

# ------------------------------------------------------------------ the upper castle: its wall across the crag, the keep's shell
ragged([(-7.5, -9.0), (-7.8, -3.0), (-8.6, 3.0), (-9.0, 8.0)], 1.3, 2.6, 4.6, 11)
tower(-8.2, 0.0, 2.2, 6.0, 90)
KX, KY = -15.5, 0.5
kg = gh(KX, KY)
ragged([(KX - 3.2, KY - 3.0), (KX + 3.2, KY - 3.0), (KX + 3.2, KY + 3.0), (KX - 3.2, KY + 3.0), (KX - 3.2, KY - 3.0)], 1.2, 4.5, 8.0, 3, breach=0.05)
for k in range(3):
    K.opening('shade', KX - 1.8 + 1.8 * k, KY - 3.6, kg + 3.0, 0.55, 1.3, 0.0, -1.0, 'round', 0.3)
K.opening('shade', KX - 3.8, KY + 0.5, kg + 3.0, 0.55, 1.3, -1.0, 0.0, 'round', 0.3)

# ------------------------------------------------------------------ the lower castle: rooms' footings, the cistern, the vault's fragment
ROOMS = [(-5.0, -6.5, 0.0, -2.5), (0.0, -6.5, 5.0, -2.5), (-5.0, 2.0, -0.5, 6.5), (5.5, 3.2, 9.5, 6.5), (17.0, -4.5, 20.0, 1.5), (-20.0, -3.0, -17.5, 3.0)]
for k, (x0, y0, x1, y1) in enumerate(ROOMS):
    ragged([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], 0.8, 0.4, 1.6, 30 + k, breach=0.2)
cx0, cy0, cx1, cy1 = CIST
for x0, y0, x1, y1 in ((cx0 - 0.5, cy0 - 0.5, cx1 + 0.5, cy0 + 0.05), (cx0 - 0.5, cy1 - 0.05, cx1 + 0.5, cy1 + 0.5),
                       (cx0 - 0.5, cy0, cx0 + 0.05, cy1), (cx1 - 0.05, cy0, cx1 + 0.5, cy1)):
    K.box('stone', x0, y0, x1, y1, H - 2.6, H + 0.45)
K.box('water', cx0 + 0.04, cy0 + 0.04, cx1 - 0.04, cy1 - 0.04, H - 2.5, H - 1.5)
VX0, VX1, VY = 10.5, 14.5, 1.5                                          # the vault: two walls and the arch springing over them
for y in (VY - 2.0, VY + 2.0):
    K.box('wall', VX0, y - 0.45, VX1, y + 0.45, H - 0.5, H + 2.4)
K.prism_x('wall', VX0, VX1 - 1.4, [(VY + 2.45 * math.cos(math.pi * k / 10), H + 2.4 + 2.45 * math.sin(math.pi * k / 10)) for k in range(11)] +
          [(VY + 1.55 * math.cos(math.pi * k / 10), H + 2.4 + 1.55 * math.sin(math.pi * k / 10)) for k in range(10, -1, -1)])

# ------------------------------------------------------------------ the stair: two flights up the spur of rock, their rails, the landing
for leg in range(2):
    (xa, ya), (xb, yb) = STAIR[leg], STAIR[leg + 1]
    za, zb = H * sum(LEGS[:leg]) / CLIMB, H * sum(LEGS[:leg + 1]) / CLIMB
    n = int((zb - za) / 0.28) + 1
    a = math.atan2(yb - ya, xb - xa)
    for i in range(n):
        x, y = xa + (xb - xa) * (i + 0.5) / n, ya + (yb - ya) * (i + 0.5) / n
        z = za + (zb - za) * (i + 1) / n + 0.1
        K.turned_box('wall', x, y, LEGS[leg] / n + 0.03, 2.2, z - 1.0, z - 0.12, a)
        K.turned_box('stone', x, y, LEGS[leg] / n + 0.05, 2.0, z - 0.14, z, a)
    for o in (-0.9, 0.9):
        ox, oy = -math.sin(a) * o, math.cos(a) * o
        pts = []
        for i in range(n + 1):
            x, y, z = xa + (xb - xa) * i / n + ox, ya + (yb - ya) * i / n + oy, za + (zb - za) * i / n + 1.1
            pts.append(PL.p(x, y, z).to_tuple())
            if i % 4 == 0:
                K.box('iron', x - 0.04, y - 0.04, x + 0.04, y + 0.04, z - 1.2, z)
        tube(f'rail{leg}{o}', M['iron'], pts, 0.04 * S)
(xa, ya), (xb, yb) = STAIR[2], STAIR[3]
K.turned_box('stone', (xa + xb) / 2, (ya + yb) / 2, LEGS[2] + 1.0, 2.2, H - 1.0, H + 0.12, math.atan2(yb - ya, xb - xa))


# ------------------------------------------------------------------ boulders in the scree, bushes, poplars and walnut trees, people
def walnut(name, x, y, h, spread, seed):
    r = random.Random(seed)
    g = gh(x, y)
    fork = PL.p(x, y, Z0 + g + h * 0.4)
    tube(name + 'Trunk', M['alBark'], [PL.p(x, y, Z0 + g - 0.3).to_tuple(), fork.to_tuple()], 0.3 * S)
    crowns = [bmesh.new(), bmesh.new()]
    for j in range(4):
        a = 2 * math.pi * j / 4 + r.uniform(-0.4, 0.4)
        ex, ey, ez = x + math.cos(a) * spread * 0.5, y + math.sin(a) * spread * 0.5, Z0 + g + h * r.uniform(0.62, 0.72)
        tube(f'{name}Branch{j}', M['alBark'], [fork.to_tuple(), PL.p(ex, ey, ez - 0.4).to_tuple()], 0.12 * S)
        for i in range(3):
            q = PL.p(ex + r.uniform(-0.6, 0.6), ey + r.uniform(-0.6, 0.6), ez + r.uniform(-0.3, 0.8))
            bmesh.ops.create_icosphere(crowns[(i + j) % 2], subdivisions=2, radius=spread * r.uniform(0.32, 0.4) * S, matrix=Matrix.Translation(q))
    for i in range(3):
        q = PL.p(x + r.uniform(-0.7, 0.7), y + r.uniform(-0.7, 0.7), Z0 + g + h * r.uniform(0.82, 0.9))
        bmesh.ops.create_icosphere(crowns[i % 2], subdivisions=2, radius=spread * 0.42 * S, matrix=Matrix.Translation(q))
    finish(name + 'Leaf', crowns[0], M['alLeaf'], smooth_all=True)
    finish(name + 'LeafDark', crowns[1], M['alLeafDark'], smooth_all=True)


placed = 0
while placed < 34:
    x, y = rng.uniform(-30.0, 30.0), rng.uniform(-18.0, 17.0)
    sd = signed(x, y)
    if CLIFF + 0.6 < sd < TAL - 0.3 and stair_near(x, y)[0] > 3.6 and PL.r(x, y) < PL.reach - 2.0:
        r = rng.uniform(0.35, 1.0)
        K.blob('rock', x, y, Z0 + gh(x, y) + r * 0.25, r, 0.85)
        placed += 1
for x, y in ((-12.0, -19.5), (-9.5, -19.0), (4.0, -18.5), (18.5, -19.5), (25.0, -12.0), (-25.5, -9.0), (-26.5, 5.0), (8.5, -18.0)):
    K.blob('bush', x, y, Z0 + gh(x, y) + 0.3, rng.uniform(0.7, 1.0), 0.75)
for k, (x, y, h) in enumerate(((-26.0, -13.0, 10.0), (-23.5, -17.0, 9.0), (-27.5, -6.0, 9.5), (27.5, -8.0, 9.5), (28.5, 4.0, 10.0), (-12.0, -26.0, 8.5))):
    p = PL.p(x, y, Z0 + gh(x, y) - 0.2)
    cypress(f'poplar{k}', p.x, p.y, h * S, 0.75 * S, z=p.z)
for k, (x, y, h, sp) in enumerate(((-17.0, -23.0, 6.0, 2.6), (-4.0, -28.0, 5.5, 2.4), (25.0, 9.0, 6.0, 2.6), (-24.0, 12.0, 6.0, 2.6))):
    walnut(f'walnut{k}', x, y, h, sp, 1090 + k)
SPOTS = [(10.0, -30.0), (17.5, -17.2), (19.5, -13.3), (gx - 1.0, gy + 2.0), (3.0, -4.0), (-3.0, 0.5), (-14.5, -5.0), (12.0, -3.0), (-10.0, -24.0), (2.0, -25.0)]
K.people([(x, y, Z0 + gh(x, y)) for x, y in SPOTS], PL.people_scale() * 0.95, seed=1090)
K.build({'wall': M['alWall'], 'stone': M['alStone'], 'shade': M['shadow'], 'water': M['alWater'], 'iron': M['iron'], 'rock': M['alBoulder'],
         'bush': M['alLeafDark']})

# turned so the crag's long south face and the stair face the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('alamut')
