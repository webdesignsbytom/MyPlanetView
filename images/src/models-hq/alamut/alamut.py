# Alamut Castle, Iran, in the high-quality look (hq.py, parts.py), laid out in metres: the Nizari
# fortress of Hassan-i Sabbah, the "eagle's nest", on its long crag over the Alamut valley. The crag of
# conglomerate in beds, its cliffs sheer below the walls and its foot in scree; along its top the ruined
# curtain wall of rubble stone, broken in places, with its round towers standing to different heights,
# their tops broken; the upper castle on the higher west end behind its own wall, the stump of its keep;
# in the lower castle the footings of rooms, the rock-cut cistern with water in it, a fragment of a vault;
# the gate between two tower stumps at the top of the stone stair that climbs the scree and then the cliff
# on its masonry flight, iron rails beside it. The meadow round the crag's foot, the path to the stair,
# poplars and walnut trees, people climbing.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P alamut.py -- alamut-1024.png 1024 alamut.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1090)
PL = Plan(0.043, origin=(0.0, -2.0))
S = PL.S
M['alRock'] = cavity(layered('alRock', ['#a88f72', '#bba386', '#94806a', '#c4ae93', '#8b7762'], scale=0.314 / (1.3 * S), distortion=1.8, rough=0.92,
                             bump=0.6, bump_scale=90), 0.05, 0.45)
M['alTop'] = material('alTop', '#aaa168', 0.95, vary='#958c58', vary_scale=9, bump=0.5, bump_scale=300)
M['alScree'] = material('alScree', '#b8a88b', 0.95, vary='#a39477', vary_scale=12, bump=0.7, bump_scale=420)
M['alMeadow'] = material('alMeadow', '#8fae55', 0.9, vary='#7b9a48', vary_scale=8, bump=0.4, bump_scale=300)
M['alPath'] = material('alPath', '#d0bb95', 0.95, vary='#c2ac86', vary_scale=12, bump=0.5, bump_scale=500)
M['alWall'] = cavity(rubble('alWall', '#bfac8d', '#8d7d64', 0.55, 0.3, S, vary='#a8977a'), 0.03, 0.45)
M['alStone'] = cavity(material('alStone', '#c9b99c', 0.85, vary='#b8a88b', vary_scale=14, bump=0.3, bump_scale=200), 0.02, 0.45)
M['alWater'] = material('alWater', '#4f7c84', 0.08, vary='#5b8a90', vary_scale=6)
M['alBark'] = material('alBark', '#6d5a46', 0.9, vary='#5c4b3a', vary_scale=30, bump=0.4, bump_scale=300)
M['alLeaf'] = material('alLeaf', '#5b8a3a', 0.85, vary='#679a44', vary_scale=12, bump=0.3, bump_scale=110)
M['alLeafDark'] = material('alLeafDark', '#476f2f', 0.85, vary='#527d36', vary_scale=12, bump=0.3, bump_scale=110)
Z0 = 0.05
H = 12.0                                     # the crag's top
UP = 2.4                                     # the upper castle stands this much higher, at the west end
TAL = 9.5                                    # the scree's reach beyond the cliff's top
TOP = [(-22.0, -2.0), (-17.0, -7.5), (-6.0, -9.5), (8.0, -9.5), (18.0, -7.5), (22.0, -3.0), (22.5, 2.5), (16.0, 7.5), (2.0, 9.0),
       (-12.0, 8.5), (-20.0, 6.0), (-23.0, 2.0)]
CIST = (12.0, -1.5, 16.5, 2.2)               # the cistern
GATE = (9.6, -8.2)
STAIR = [(27.0, -25.0), (20.5, -13.2), (11.2, -11.4)]       # the foot, the cliff's foot, the top of the masonry flight
PATHS = [((32.0, -32.0), STAIR[0], 1.2), ((STAIR[0][0], STAIR[0][1]), (34.0, -14.0), 1.0), (GATE, (1.0, 0.5), 0.9), ((1.0, 0.5), (-8.0, 1.0), 0.9)]


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def inside(px, py, poly):
    c = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
            c = not c
    return c


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def signed(px, py):
    """Distance outside the crag's top (negative inside), its edge made ragged."""
    d = min(seg_dist(px, py, *a, *b) for a, b in zip(TOP, TOP[1:] + TOP[:1]))
    d = -d if inside(px, py, TOP) else d
    return d + 0.6 * math.sin(0.35 * px + 1.3) * math.sin(0.5 * py) + 0.35 * math.sin(0.9 * px + 0.4 * py)


def upper(px):
    return UP * ease((-px - 7.0) / 3.0)


def gh(px, py):
    """The ground's height in metres: the crag's top, its cliffs, the scree, the meadow; the cistern cut in."""
    if CIST[0] < px < CIST[2] and CIST[1] < py < CIST[3]:
        return H - 2.4
    sd = signed(px, py)
    top = H + upper(px)
    if sd <= 0.0:
        return top + 0.12 * min(-sd, 2.0)
    if sd < 1.6:
        return top - top * 0.6 * (sd / 1.6) ** 0.85
    if sd < TAL:
        return top * 0.4 * (1.0 - ease((sd - 1.6) / (TAL - 1.6)) ** 0.8)
    return 0.15 * math.sin(px * 0.21) * math.sin(py * 0.17)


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


def sector(cx, cy, ro, ri, a0, a1, n=6):
    outer = [(cx + ro * math.cos(a0 + (a1 - a0) * k / n), cy + ro * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    inner = [(cx + ri * math.cos(a0 + (a1 - a0) * k / n), cy + ri * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n, -1, -1)]
    return outer + inner


def tower(cx, cy, r, h, seed):
    """A round tower of rubble, its body standing to h, its top broken: the ring's pieces higher here, lower there."""
    r_ = random.Random(seed)
    base = gh(cx, cy) - 1.0
    cylinder(f'tower{seed}', M['alWall'], r * S, (base + h - base - 0.6 + 1.0) * S, PL.p(cx, cy, base), segs=28)
    for k in range(8):
        a0 = 2 * math.pi * k / 8 + 0.02
        if r_.random() < 0.2:
            continue
        K.solid('wall', sector(cx, cy, r, r - 0.75, a0, a0 + 2 * math.pi / 8 - 0.04), base + h - 0.7, base + 1.0 + h + r_.uniform(-0.4, 1.6))
    K.band('stone', [(cx + (r + 0.02) * math.cos(2 * math.pi * k / 16), cy + (r + 0.02) * math.sin(2 * math.pi * k / 16)) for k in range(16)],
           base + 1.0, base + 1.6, 0.25)


def wall_run(pts, thick, lo, hi, seed, skip=None):
    """A ruined wall along a line of points: stretches of rubble to heights between lo and hi above the
    ground, breaches here and there, the tops ragged."""
    r_ = random.Random(seed)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        n = max(1, int(L / 1.6))
        a = math.atan2(by - ay, bx - ax)
        for k in range(n):
            t = (k + 0.5) / n
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            if skip is not None and skip(x, y):
                continue
            wave = 0.5 + 0.5 * math.sin(x * 0.31 + y * 0.23 + seed)
            if wave < 0.12:
                continue
            g = gh(x, y)
            top = g + lo + (hi - lo) * wave + r_.uniform(-0.3, 0.3)
            K.turned_box('wall', x, y, L / n + 0.03, thick, g - 1.2, top)
            if r_.random() < 0.5:
                K.turned_box('wall', x + r_.uniform(-0.3, 0.3), y, L / n * 0.5, thick * 0.8, top - 0.1, top + r_.uniform(0.3, 0.8), a)
            K.turned_box('stone', x, y, L / n + 0.04, thick + 0.25, g - 1.2, g + 0.5, a)


# ------------------------------------------------------------------ the curtain wall round the top, its towers, the gate
RING = offset_outline(TOP, -1.0)
near_gate = lambda x, y: math.hypot(x - GATE[0], y - GATE[1]) < 2.6
wall_run(RING + RING[:1], 1.4, 1.8, 4.6, 7, skip=near_gate)
for k, (x, y) in enumerate(RING):
    if math.hypot(x - GATE[0], y - GATE[1]) > 5.0 and k % 2 == 0:
        tower(x, y, rng.uniform(2.0, 2.6), rng.uniform(4.0, 7.0), 20 + k)
ga = math.atan2(-7.5 + 9.5, 18.0 - 8.0)                                   # the gate's wall runs with the edge
gx, gy = GATE
for s in (-1, 1):
    tower(gx + s * 2.3 * math.cos(ga), gy + s * 2.3 * math.sin(ga), 1.7, 5.4 + 0.6 * s, 60 + s)
K.turned_box('wall', gx, gy, 2.8, 1.8, H - 1.0, H + 5.2, ga)
K.opening('shade', gx + 0.92 * math.sin(ga), gy - 0.92 * math.cos(ga), H + 0.15, 1.5, 2.6, math.sin(ga), -math.cos(ga), 'round', 0.3)
K.relief('stone', gx + 0.92 * math.sin(ga), gy - 0.92 * math.cos(ga), math.sin(ga), -math.cos(ga), -0.1, 0.15, Kit.arch_band(2.1, 2.9, 1.5, 2.6, 'round'))

# ------------------------------------------------------------------ the upper castle: its wall across the crag, the keep's stump
wall_run([(-7.5, -9.0), (-7.8, -3.0), (-8.6, 3.0), (-9.0, 8.0)], 1.3, 2.4, 4.2, 11)
tower(-8.2, 0.0, 2.2, 6.0, 90)
KX, KY = -15.5, 0.5
K.box('wall', KX - 3.2, KY - 3.0, KX + 3.2, KY + 3.0, gh(KX, KY) - 1.0, gh(KX, KY) + 6.5)
for (x0, y0, x1, y1, h) in ((KX - 3.2, KY - 3.0, KX - 1.6, KY + 3.0, 2.4), (KX + 0.4, KY + 1.4, KX + 3.2, KY + 3.0, 1.6), (KX - 1.6, KY - 3.0, KX + 1.0, KY - 1.6, 1.0)):
    K.box('wall', x0, y0, x1, y1, gh(KX, KY) + 6.4, gh(KX, KY) + 6.5 + h)
for k in range(3):
    K.opening('shade', KX - 1.6 + 1.6 * k, KY - 3.0, gh(KX, KY) + 3.2, 0.5, 1.2, 0.0, -1.0, 'round', 0.3)

# ------------------------------------------------------------------ the lower castle: rooms' footings, the cistern, the vault's fragment
ROOMS = [(-5.0, -6.5, 0.0, -2.5), (0.0, -6.5, 5.0, -2.5), (-5.0, 2.0, -0.5, 6.5), (4.0, 2.5, 9.5, 6.5), (17.0, -4.5, 20.0, 1.5), (-20.0, -3.0, -17.5, 3.0)]
for k, (x0, y0, x1, y1) in enumerate(ROOMS):
    wall_run([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], 0.8, 0.4, 1.5, 30 + k)
cx0, cy0, cx1, cy1 = CIST
for x0, y0, x1, y1 in ((cx0 - 0.5, cy0 - 0.5, cx1 + 0.5, cy0 + 0.05), (cx0 - 0.5, cy1 - 0.05, cx1 + 0.5, cy1 + 0.5),
                       (cx0 - 0.5, cy0, cx0 + 0.05, cy1), (cx1 - 0.05, cy0, cx1 + 0.5, cy1)):
    K.box('stone', x0, y0, x1, y1, H - 2.6, H + 0.45)
K.box('water', cx0 + 0.04, cy0 + 0.04, cx1 - 0.04, cy1 - 0.04, H - 2.5, H - 1.5)
VX0, VX1, VY = 1.0, 5.0, 0.5                                            # the vault: two walls and the arch springing over them
for y in (VY - 2.0, VY + 2.0):
    K.box('wall', VX0, y - 0.45, VX1, y + 0.45, H - 0.5, H + 2.4)
K.prism_x('wall', VX0, VX1 - 1.4, [(VY + 2.45 * math.cos(math.pi * k / 10), H + 2.4 + 2.45 * math.sin(math.pi * k / 10)) for k in range(11)] +
          [(VY + 1.55 * math.cos(math.pi * k / 10), H + 2.4 + 1.55 * math.sin(math.pi * k / 10)) for k in range(10, -1, -1)])

# ------------------------------------------------------------------ the stair: steps up the scree, the masonry flight against the cliff, its rails
(sx0, sy0), (sx1, sy1), (sx2, sy2) = STAIR
zf = gh(sx1, sy1) + 0.2
for (xa, ya, za), (xb, yb, zb) in (((sx0, sy0, gh(sx0, sy0) + 0.15), (sx1, sy1, zf)), ((sx1, sy1, zf), (sx2, sy2, H + 0.15))):
    n = int((zb - za) / 0.3) + 1
    a = math.atan2(yb - ya, xb - xa)
    for i in range(n):
        t = (i + 1) / n
        x, y = xa + (xb - xa) * (i + 0.5) / n, ya + (yb - ya) * (i + 0.5) / n
        z = max(za + (zb - za) * t, gh(x, y) + 0.12)
        K.turned_box('stone', x, y, math.hypot(xb - xa, yb - ya) / n + 0.03, 1.8, min(gh(x, y), z) - 0.6, z, a)
    for o in (-0.95, 0.95):
        ox, oy = -math.sin(a) * o, math.cos(a) * o
        pts = []
        for i in range(n + 1):
            t = i / n
            x, y = xa + (xb - xa) * t + ox, ya + (yb - ya) * t + oy
            pts.append(PL.p(x, y, max(za + (zb - za) * t, gh(x, y) + 0.12) + 1.0).to_tuple())
            if i % 4 == 0:
                K.box('iron', x - 0.04, y - 0.04, x + 0.04, y + 0.04, max(za + (zb - za) * t, gh(x, y)) - 0.1, max(za + (zb - za) * t, gh(x, y) + 0.12) + 1.0)
        tube(f'rail{k_}{o}' if False else f'rail{xa:.0f}{o}', M['iron'], pts, 0.04 * S)
K.turned_box('stone', (sx2 + gx) / 2, (sy2 + gy) / 2, math.hypot(gx - sx2, gy - sy2) + 1.0, 2.0, H - 1.0, H + 0.15, math.atan2(gy - sy2, gx - sx2))


# ------------------------------------------------------------------ poplars and walnut trees in the meadow, people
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


for k, (x, y, h) in enumerate(((-30.0, -10.0, 11.0), (-28.5, -14.0, 10.0), (-31.0, 4.0, 10.5), (33.0, -6.0, 10.0), (31.5, -2.0, 11.0), (16.0, -27.0, 9.5))):
    if PL.r(x, y) < PL.reach - 1.5:
        p = PL.p(x, y, Z0 + gh(x, y) - 0.2)
        cypress(f'poplar{k}', p.x, p.y, h * S, 0.75 * S, z=p.z)
for k, (x, y, h, sp) in enumerate(((-18.0, -22.0, 7.0, 3.0), (-6.0, -26.0, 6.5, 2.8), (6.0, -27.5, 6.5, 2.8), (29.0, 10.0, 7.0, 3.0), (-26.0, 14.0, 7.0, 3.0))):
    if PL.r(x, y) + sp < PL.reach - 1.0:
        walnut(f'walnut{k}', x, y, h, sp, 1090 + k)
SPOTS = [(28.5, -27.0, Z0), (24.0, -19.5, Z0 + gh(24.0, -19.5) + 0.2), (16.0, -12.4, Z0 + (gh(16.0, -12.4) + H) / 2 + 0.4), (gx - 1.0, gy + 2.0, Z0 + H),
         (3.0, -1.2, Z0 + H), (-3.0, 0.5, Z0 + H), (-14.5, -4.5, Z0 + H + UP), (10.0, 4.0, Z0 + H), (-10.0, -24.0, Z0), (2.0, -25.0, Z0)]
K.people(SPOTS, PL.people_scale() * 0.95, seed=1090)
K.build({'wall': M['alWall'], 'stone': M['alStone'], 'shade': M['shadow'], 'water': M['alWater'], 'iron': M['iron']})

# turned so the crag's long south face and the stair face the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('alamut')
