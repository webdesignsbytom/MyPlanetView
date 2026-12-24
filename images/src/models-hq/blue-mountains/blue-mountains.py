# The Blue and John Crow Mountains in the high-quality look (hq.py, parts.py), laid out in metres and kept low:
# a slope of a forested ridge cut like a museum model, its cut showing the soil over the rock. The coffee grows
# on its middle slope in rows along terraces, shade trees standing among the bushes; a valley runs down its
# left side with a stream in it and a band of mist lying along it, a forested spur beyond; the ridge's top is
# rainforest in many greens, with giant tree ferns along its edges. On a bench at the foot stands a small coffee
# works: its house with a veranda and a roof of zinc, a shed for the pulper, a water tank, and its drying
# barbecues, flat beds of concrete with the beans spread on them and people raking them; a dirt road comes in
# to it. The hiking trail zigzags up the slope beside the coffee into the forest, with hikers on it.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P blue-mountains.py -- blue-mountains-1024.png 1024 blue-mountains.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.028, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1760)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def hash2(i, j):
    return math.sin(i * 127.1 + j * 311.7) * 43758.5453 % 1.0


def vnoise(x, y):
    """Smooth value noise, 0 to 1, its features about a unit apart."""
    i, j = math.floor(x), math.floor(y)
    fx, fy = smooth(x - i), smooth(y - j)
    a, b, c, d = hash2(i, j), hash2(i + 1, j), hash2(i, j + 1), hash2(i + 1, j + 1)
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy


# ------------------------------------------------------------------ materials
M['bmGrass'] = material('bmGrass', '#6a8c3f', 0.95, vary='#5d7f37', vary_scale=10, bump=0.5, bump_scale=300)
M['bmForestFloor'] = material('bmForestFloor', '#41592b', 0.95, vary='#4b6331', vary_scale=10, bump=0.5, bump_scale=300)
M['bmTerrace'] = material('bmTerrace', '#5c4634', 0.95, vary='#524030', vary_scale=12, bump=0.5, bump_scale=400)
M['bmBank'] = material('bmBank', '#6f7e40', 0.95, vary='#637238', vary_scale=10, bump=0.5, bump_scale=300)
M['bmPath'] = material('bmPath', '#8b7458', 0.95, vary='#7f6a50', vary_scale=20, bump=0.4, bump_scale=300)
M['bmYard'] = cavity(material('bmYard', '#a39885', 0.9, vary='#978c7a', vary_scale=20, bump=0.4, bump_scale=400), 0.02, 0.5)
M['bmStreambed'] = material('bmStreambed', '#6e6a5e', 0.9, vary='#625e53', vary_scale=10, bump=0.5, bump_scale=500)
M['bmTopsoil'] = material('bmTopsoil', '#4e3c2d', 0.95, vary='#463628', vary_scale=10, bump=0.5, bump_scale=300)
M['bmSubsoil'] = material('bmSubsoil', '#86684a', 0.95, vary='#7b5f44', vary_scale=10, bump=0.5, bump_scale=300)
M['bmBedrock'] = cavity(material('bmBedrock', '#6e675d', 0.9, vary='#635d54', vary_scale=8, bump=0.6, bump_scale=120), 0.02, 0.5)
M['bmCoffee'] = material('bmCoffee', '#2c5528', 0.5, vary='#356130', vary_scale=20, bump=0.4, bump_scale=300, coat=0.2)
LEAVES = [material(f'bmLeaf{k}', c, 0.9, vary=v, vary_scale=8, bump=0.6, bump_scale=150)
          for k, (c, v) in enumerate((('#2d5236', '#27492f'), ('#3b6a3a', '#335f33'), ('#4f7a38', '#456f31'), ('#3c6655', '#355c4c'),
                                      ('#5f8a40', '#557e39')))]
M['bmShade'] = material('bmShade', '#4a7a3c', 0.9, vary='#416f35', vary_scale=8, bump=0.6, bump_scale=150)
M['bmTrunk'] = material('bmTrunk', '#5a4a3c', 0.9)
M['bmFernTrunk'] = cavity(material('bmFernTrunk', '#4a3b2c', 0.9, vary='#3f3226', vary_scale=200, bump=0.9, bump_scale=900), 0.02, 0.5)
M['bmFern'] = material('bmFern', '#4c8a32', 0.7, vary='#5a9a3a', vary_scale=40, sss=0.1)
M['bmFernLight'] = material('bmFernLight', '#6fa23e', 0.7, vary='#7cae46', vary_scale=40, sss=0.1)
M['bmMist'] = material('bmMist', '#f6f8f8', 0.6, emission=('#ffffff', 0.4))
M['bmMist'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.055
M['bmWater'] = material('bmWater', '#5f8f9c', 0.05, vary='#6e9ca8', vary_scale=6, coat=0.7)
M['bmWall'] = cavity(material('bmWall', '#efe9da', 0.85, vary='#e5dece', vary_scale=30, bump=0.2, bump_scale=300), 0.02, 0.5)
M['bmTrim'] = cavity(material('bmTrim', '#f4f1ea', 0.7), 0.02, 0.5)
M['bmZinc'] = cavity(material('bmZinc', '#8f9497', 0.45, vary='#868b8e', vary_scale=40, metallic=0.6, bump=0.3, bump_scale=900), 0.02, 0.5)
M['bmShutter'] = material('bmShutter', '#3f6b52', 0.6, vary='#477559', vary_scale=40)
M['bmGlass'] = material('bmGlass', '#2a333b', 0.2, coat=0.5)
M['bmDoor'] = material('bmDoor', '#5b4634', 0.7)
M['bmWood'] = material('bmWood', '#7a6047', 0.8, vary='#6c543e', vary_scale=60)
M['bmConcrete'] = cavity(material('bmConcrete', '#cdc9c0', 0.85, vary='#c2beb4', vary_scale=30, bump=0.3, bump_scale=500), 0.02, 0.5)
M['bmBeans'] = material('bmBeans', '#a7875e', 0.9, vary='#987a54', vary_scale=60, bump=0.6, bump_scale=1500)
M['bmBeansDry'] = material('bmBeansDry', '#8a6b4a', 0.9, vary='#7d6143', vary_scale=60, bump=0.6, bump_scale=1500)
M['bmSack'] = material('bmSack', '#c4ad86', 0.95, vary='#b8a07a', vary_scale=60)
M['bmDark'] = material('bmDark', '#2a2622', 0.9)
M['bmBanana'] = material('bmBanana', '#78a845', 0.7, vary='#6c9a3e', vary_scale=30, sss=0.1)

# ------------------------------------------------------------------ the ground: the ridge's slope, its terraces, the valley, the bench
STEP = 1.8                                   # each coffee terrace's rise


def valley_x(y):
    """The valley's bottom line."""
    return -29.0 + 0.16 * y + 3.0 * (vnoise(y / 14.0, 4.0) - 0.5)


def slope(x, y):
    """The ridge's slope before it is terraced: rising from the foot to the crest at the back, the valley
    cut down its left side, the forested spur beyond."""
    crest = 22.0 + 5.0 * smooth((x + 10.0) / 50.0)
    h = crest * (0.12 + 0.88 * smooth((y + 42.0) / 78.0)) + 2.5 * vnoise(x / 16.0, y / 16.0) + 0.8 * vnoise(x / 5.0, y / 5.0)
    v = math.exp(-((x - valley_x(y)) / 8.5) ** 2)
    h -= (2.5 + 9.0 * smooth((y + 30.0) / 50.0)) * v
    h += 5.0 * smooth((-x - 40.0) / 10.0) * smooth((y + 20.0) / 30.0)
    return h


BENCH = (27.0, -29.0, 11.0)                  # the coffee works' bench: its middle and its size
Z_BENCH = slope(BENCH[0], BENCH[1]) + 0.3


def coffee_zone(x, y):
    """How fully (x, y) lies in the coffee: 1 in the middle of it, 0 outside."""
    return smooth((x + 15.0) / 4.0) * smooth((36.0 - x) / 4.0) * smooth((y + 17.0) / 4.0) * smooth((16.0 - y) / 4.0)


def terraced(h):
    """A height cut into terraces: level treads, short steep banks between them."""
    f = h / STEP - math.floor(h / STEP)
    return STEP * math.floor(h / STEP) + STEP * smooth((f - 0.8) / 0.2)


TRAIL = [(-13.0, -54.0), (-15.0, -42.0), (-22.0, -33.0), (-17.0, -23.0), (-23.0, -13.0), (-18.0, -3.0), (-24.0, 7.0), (-19.0, 17.0),
         (-26.0, 27.0), (-21.0, 38.0), (-27.0, 46.0)]
ROAD = [(54.0, -14.0), (44.0, -20.0), (35.0, -25.0)]


def to_line(pts, x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = min(1.0, max(0.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def ground(x, y):
    """The slope, terraced in the coffee, levelled for the works, the trail and the road worn into it."""
    h = slope(x, y)
    c = coffee_zone(x, y)
    h += c * (terraced(h) - h)
    bench = smooth((BENCH[2] + 3.0 - math.hypot(x - BENCH[0], (y - BENCH[1]) * 1.3)) / 4.0)
    h += bench * (Z_BENCH - h)
    road = smooth(1.0 - to_line(ROAD, x, y) / 3.0)
    h += road * (Z_BENCH - 0.2 - h) * smooth((x - 30.0) / 6.0) * 0.6
    return h - 0.2 * smooth(1.0 - to_line(TRAIL, x, y) / 1.6)


def pick(z, nz, x, y):
    """The stream's bed, the trail and the road, the works' yard, the terraces' treads and banks, the forest's
    floor up the slope and on the spur, else grass."""
    mx, my = x / S + PL.ox, y / S + PL.oy
    if abs(mx - valley_x(my)) < 1.6 and my > -50.0:
        return 6
    if to_line(TRAIL, mx, my) < 1.1 or to_line(ROAD, mx, my) < 2.2:
        return 4
    if math.hypot(mx - BENCH[0], (my - BENCH[1]) * 1.3) < BENCH[2] + 1.0:
        return 5
    if coffee_zone(mx, my) > 0.5:
        return 2 if nz > 0.9 else 3
    return 1 if my > 14.0 or mx < -33.0 else 0


def side(z, x, y):
    """The cut at the base's edge: the dark topsoil, the paler subsoil under it, the rock below."""
    top = ground(x / S + PL.ox, y / S + PL.oy) * S
    return 7 if z > top - 1.2 * S else (8 if z > top - 5.0 * S else 9)


ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S,
            [M['bmGrass'], M['bmForestFloor'], M['bmTerrace'], M['bmBank'], M['bmPath'], M['bmYard'], M['bmStreambed'], M['bmTopsoil'],
             M['bmSubsoil'], M['bmBedrock']], pick, rings=300, segs=900, side=side, side_rows=8)
K = Kit(PL)

# the stream down the valley
STREAM = [(valley_x(y), y) for y in [-53.0 + 1.5 * i for i in range(70)] if PL.r(valley_x(y), y) < PL.reach - 1.6]
bm = bmesh.new()
rows = []
for x, y in STREAM:
    w = 0.9 + 0.4 * vnoise(y / 6.0, 1.0)
    rows.append([bm.verts.new(PL.p(x + u * w, y, ground(x, y) + 0.12)) for u in (-1.0, 0.0, 1.0)])
for a, b in zip(rows, rows[1:]):
    for k in range(2):
        bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
finish('stream', bm, M['bmWater'], smooth_all=True)


# ------------------------------------------------------------------ the coffee in rows along its terraces, shade trees among it
def contour(x, level):
    """Where the slope at x reaches `level`: y, by halving."""
    lo, hi = -40.0, 30.0
    while hi - lo > 0.01:
        mid = (lo + hi) / 2
        if slope(x, mid) < level:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


SHADE = [(-6.0, -9.0), (6.0, 1.0), (18.0, -11.0), (28.0, 6.0), (-10.0, 9.0), (13.0, 12.0), (2.0, -14.0), (31.0, -6.0)]
BUSHES = []
for j in range(2, 30):
    level = STEP * j + 0.45 * STEP
    for i in range(36):
        x = -14.0 + 1.45 * i + 0.4 * (j % 2)
        y = contour(x, level)
        if coffee_zone(x, y) < 0.85 or any(math.hypot(x - sx, y - sy) < 1.8 for sx, sy in SHADE) or to_line(TRAIL, x, y) < 2.0:
            continue
        BUSHES.append((PL.p(x, y, STEP * j + 0.55), rng.uniform(0.72, 0.88) * S, 0.9))
blob_cloud('coffee', M['bmCoffee'], BUSHES, subdivisions=2)
for k, (x, y) in enumerate(SHADE):
    z = ground(x, y)
    h = rng.uniform(9.0, 12.0)
    tube(f'shadeTrunk{k}', M['bmTrunk'], [PL.p(x, y, z - 0.3), PL.p(x + 0.3, y, z + 0.6 * h), PL.p(x + 0.5, y + 0.2, z + h - 1.0)], 0.22 * S)
    for j in range(7):
        a = 2 * math.pi * j / 7 + k
        K.blob('shade', x + 0.5 + 2.6 * math.cos(a), y + 0.2 + 2.6 * math.sin(a), z + h + 0.2 * math.sin(2 * a), 2.0, 0.45)
    K.blob('shade', x + 0.5, y + 0.2, z + h + 0.6, 2.4, 0.5)

# ------------------------------------------------------------------ the coffee works: its house, the pulper's shed, the tank, the barbecues
ZB = Z_BENCH
HX0, HY0, HX1, HY1 = 26.0, -24.0, 39.0, -18.0                                               # the house
K.box('wall', HX0, HY0, HX1, HY1, ZB - 0.6, ZB + 3.4)
K.band('trim', [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)], ZB - 0.6, ZB + 0.5, 0.15)
K.prism_x('zinc', HX0 - 0.5, HX1 + 0.5,
          [(HY0 - 2.8, ZB + 3.0), (HY0 - 2.8, ZB + 3.15), ((HY0 + HY1) / 2, ZB + 5.2), (HY1 + 0.6, ZB + 3.3), (HY1 + 0.6, ZB + 3.15)])
K.box('wood', HX0, HY0 - 2.6, HX1, HY0, ZB - 0.3, ZB + 0.15)
for x in [HX0 + 0.3 + (HX1 - HX0 - 0.6) * k / 6 for k in range(7)]:
    K.box('trim', x - 0.1, HY0 - 2.5, x + 0.1, HY0 - 2.3, ZB + 0.15, ZB + 3.05)
K.parapet([(HX0 + 0.3, HY0 - 2.4), (HX1 - 0.3, HY0 - 2.4)], ZB + 0.15, h=0.9, spacing=0.5, role='trim')
for k in range(5):
    x = HX0 + 1.5 + (HX1 - HX0 - 3.0) * k / 4
    if k == 2:
        K.opening('door', x, HY0, ZB + 0.15, 1.1, 2.3, 0.0, -1.0, 'rect', 0.3)
        continue
    K.window(x, HY0, ZB + 1.1, 1.0, 1.5, 0.0, -1.0, frame='trim', glass='glass', sill=True, bars=False, depth=0.25)
    for sg in (-1, 1):
        K.opening('shutter', x + sg * 0.85, HY0, ZB + 1.05, 0.55, 1.6, 0.0, -1.0, 'rect', 0.22)
PX, PY = 18.0, -22.0                                                                          # the pulper's shed, open-sided
for dx, dy in ((-3.0, -2.5), (3.0, -2.5), (-3.0, 2.5), (3.0, 2.5)):
    K.box('wood', PX + dx - 0.12, PY + dy - 0.12, PX + dx + 0.12, PY + dy + 0.12, ZB - 0.3, ZB + 2.9)
K.prism_x('zinc', PX - 3.6, PX + 3.6, [(PY - 3.1, ZB + 2.8), (PY - 3.1, ZB + 2.95), (PY + 3.1, ZB + 3.9), (PY + 3.1, ZB + 3.75)])
K.box('concrete', PX - 2.0, PY - 1.2, PX + 0.5, PY + 1.2, ZB - 0.3, ZB + 1.2)
K.box('dark', PX - 1.6, PY - 0.8, PX + 0.1, PY + 0.8, ZB + 1.2, ZB + 1.6)
for dx, dy, dz in ((1.4, -1.5, 0.0), (2.2, -1.5, 0.0), (1.8, -1.5, 0.45), (1.4, -0.6, 0.0), (2.2, -0.6, 0.0)):
    K.box('sack', PX + dx - 0.35, PY + dy - 0.25, PX + dx + 0.35, PY + dy + 0.25, ZB + dz, ZB + dz + 0.45)
cylinder('tank', M['bmConcrete'], 1.6 * S, 2.6 * S, PL.p(40.5, -26.5, ZB - 0.3).to_tuple(), segs=24)
lathe('tankLid', M['bmZinc'], [(1.7 * S, 0.0), (0.0, 0.5 * S)], PL.p(40.5, -26.5, ZB + 2.3), segs=24)
BARBECUES = [(15.0, -32.0, 'beans'), (24.5, -33.0, 'beansDry'), (34.0, -33.5, 'beans')]
RAKERS = []
for bx, by, beans in BARBECUES:
    inner = [(bx - 3.8, by - 2.8), (bx + 3.8, by - 2.8), (bx + 3.8, by + 2.8), (bx - 3.8, by + 2.8)]
    K.box('concrete', bx - 4.2, by - 3.2, bx + 4.2, by + 3.2, ZB - 0.5, ZB + 0.1)
    K.band('concrete', inner, ZB + 0.1, ZB + 0.38, 0.4)
    K.box(beans, bx - 3.8, by - 2.8, bx + 3.8, by + 2.8, ZB + 0.1, ZB + 0.24)
    for j in range(5):
        K.box(beans, bx - 3.6, by - 2.4 + 1.2 * j - 0.15, bx + 3.6, by - 2.4 + 1.2 * j + 0.15, ZB + 0.24, ZB + 0.3)
    RAKERS.append((bx + rng.uniform(-2.0, 2.0), by + rng.uniform(-1.5, 1.5), ZB + 0.24))

# ------------------------------------------------------------------ the forest: crowns over the top of the slope and the spur, tree ferns at its edges
CROWNS = ([], [], [], [], [])
for gx in range(-17, 18):
    for gy in range(-18, 18):
        x, y = gx * 3.1 + rng.uniform(-1.1, 1.1), gy * 3.1 + rng.uniform(-1.1, 1.1)
        r = rng.uniform(2.0, 3.3)
        if PL.r(x, y) > PL.reach - 1.1 * r - 0.4:
            continue
        forest = y > 15.0 + 3.0 * vnoise(x / 7.0, 2.0) or x < valley_x(y) - 6.0 or (abs(x - valley_x(y)) > 2.5 and y > -40.0 and x < -27.0)
        open_ = coffee_zone(x, y) > 0.05 or to_line(TRAIL, x, y) < 2.0 + r or math.hypot(x - BENCH[0], (y - BENCH[1]) * 1.3) < BENCH[2] + 3.0 + r
        if open_ or to_line(ROAD, x, y) < 3.0 + r or abs(x - valley_x(y)) < 2.2 + 0.5 * r:
            continue
        if not forest and rng.random() < 0.82:
            continue
        zt = ground(x, y) + rng.uniform(6.5, 10.5)
        CROWNS[rng.randrange(5)].append((PL.p(x, y, zt), 0.8 * r * S, 0.75))
        for j in range(4):
            a = 1.57 * j + rng.uniform(0.0, 0.9)
            CROWNS[rng.randrange(5)].append((PL.p(x + 0.65 * r * math.cos(a), y + 0.65 * r * math.sin(a), zt - 0.3 * r + rng.uniform(-0.4, 0.4)),
                                             rng.uniform(0.45, 0.62) * r * S, 0.78))
for gx in range(-24, 25):
    for gy in range(-24, 25):
        x, y = gx * 2.2 + rng.uniform(-0.8, 0.8), gy * 2.2 + rng.uniform(-0.8, 0.8)
        r = rng.uniform(0.6, 1.2)
        if PL.r(x, y) > PL.reach - r - 0.4 or coffee_zone(x, y) > 0.05 or to_line(TRAIL, x, y) < 1.2 + r or to_line(ROAD, x, y) < 2.5 + r:
            continue
        if math.hypot(x - BENCH[0], (y - BENCH[1]) * 1.3) < BENCH[2] + 1.5 + r or abs(x - valley_x(y)) < 1.6 + r or rng.random() < 0.55:
            continue
        CROWNS[rng.randrange(5)].append((PL.p(x, y, ground(x, y) + 0.45 * r), r * S, 0.7))
for k, crowns in enumerate(CROWNS):
    blob_cloud(f'forest{k}', LEAVES[k], crowns, subdivisions=2)


def frond(bm, x, y, z, a, length, lift, droop, width, rows=9):
    """A tree fern's frond: a lacy strip arching out and down, cut into pinnae along its edges."""
    ca, sa = math.cos(a), math.sin(a)
    rows_v = []
    for i in range(rows + 1):
        t = i / rows
        r = length * t
        zc = z + lift * math.sin(math.pi * t * 0.7) - droop * t * t
        w = (width * math.sin(math.pi * min(1.0, t * 1.05)) ** 0.6 + 0.03) * (1.0 - 0.45 * (i % 2))
        rows_v.append([bm.verts.new(PL.p(x + ca * r - sa * s * w, y + sa * r + ca * s * w, zc + (0.08 if s == 0 else -0.04))) for s in (-1, 0, 1)])
    for r0, r1 in zip(rows_v, rows_v[1:]):
        for j in range(2):
            bm.faces.new((r0[j], r0[j + 1], r1[j + 1], r1[j]))


FRONDS = [bmesh.new(), bmesh.new()]
FERNS = [(-16.5, 10.0), (-21.0, 20.5), (-15.5, 23.0), (-23.5, 33.5), (-18.0, 36.0), (-8.0, 17.5), (4.0, 18.5), (20.0, 18.0), (34.0, 16.5),
         (-20.0, -6.0), (-26.0, 0.0), (-13.0, 1.0)]
for k, (x, y) in enumerate(FERNS):
    if to_line(TRAIL, x, y) < 1.6 or PL.r(x, y) > PL.reach - 4.0:
        continue
    h = rng.uniform(5.0, 7.5)
    z0 = ground(x, y)
    lean = rng.uniform(0.0, 2 * math.pi)
    top = (x + 0.6 * math.cos(lean), y + 0.6 * math.sin(lean), z0 + h)
    tube(f'fernTrunk{k}', M['bmFernTrunk'], [PL.p(x, y, z0 - 0.3), PL.p(x + 0.2 * math.cos(lean), y + 0.2 * math.sin(lean), z0 + 0.5 * h), PL.p(*top)],
         0.17 * S)
    for j in range(12):
        frond(FRONDS[j % 2], top[0], top[1], top[2], 2 * math.pi * j / 12 + k, rng.uniform(3.0, 4.0), rng.uniform(0.5, 0.9), rng.uniform(1.4, 2.2), 0.6)
finish('fernFronds', FRONDS[0], M['bmFern'], smooth_all=True)
finish('fernFrondsLight', FRONDS[1], M['bmFernLight'], smooth_all=True)
# bananas by the works
LEAVES_B = bmesh.new()
for k, (x, y) in enumerate(((11.0, -25.0), (9.0, -29.5), (42.0, -16.0), (44.5, -21.0))):
    z0 = ground(x, y)
    tube(f'bananaStem{k}', M['bmBanana'], [PL.p(x, y, z0 - 0.2), PL.p(x, y, z0 + 3.2)], 0.17 * S)
    for j in range(7):
        frond(LEAVES_B, x, y, z0 + 3.2, 2 * math.pi * j / 7 + k, 2.2, 0.6, 1.2, 0.45, rows=6)
finish('bananaLeaves', LEAVES_B, M['bmBanana'], smooth_all=True)

# ------------------------------------------------------------------ the mist lying along the valley
MIST = []
for k in range(60):
    y = -44.0 + 1.4 * k + rng.uniform(-0.5, 0.5)
    x = valley_x(y) + rng.uniform(-3.0, 3.0)
    if PL.r(x, y) > PL.reach - 4.5:
        continue
    MIST.append((PL.p(x, y, ground(valley_x(y), y) + rng.uniform(2.5, 4.0)), rng.uniform(3.2, 4.4) * S, 0.3))
    if k % 6 == 0:
        MIST.append((PL.p(x + rng.uniform(5.0, 9.0), y, ground(valley_x(y), y) + rng.uniform(4.0, 5.5)), rng.uniform(2.5, 3.5) * S, 0.3))
blob_cloud('mist', M['bmMist'], MIST, subdivisions=2)

# ------------------------------------------------------------------ hikers on the trail, people at the works
SPOTS = []
for k, t in enumerate((0.08, 0.2, 0.34, 0.47, 0.62, 0.78)):
    seg = t * (len(TRAIL) - 1)
    i = int(seg)
    (ax, ay), (bx, by) = TRAIL[i], TRAIL[i + 1]
    f = seg - i
    x, y = ax + (bx - ax) * f + 0.4 * (k % 2), ay + (by - ay) * f
    SPOTS.append((x, y, ground(x, y)))
SPOTS += RAKERS + [(30.0, -26.5, ZB), (22.0, -26.0, ZB), (17.5, -24.5, ZB)]
K.people(SPOTS, PL.people_scale(1.3), seed=1760)

K.build({'shade': M['bmShade'], 'wall': M['bmWall'], 'trim': M['bmTrim'], 'zinc': M['bmZinc'], 'wood': M['bmWood'], 'door': M['bmDoor'],
         'glass': M['bmGlass'], 'shutter': M['bmShutter'], 'concrete': M['bmConcrete'], 'dark': M['bmDark'], 'sack': M['bmSack'],
         'beans': M['bmBeans'], 'beansDry': M['bmBeansDry']})

R_TURN = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('blue-mountains')
