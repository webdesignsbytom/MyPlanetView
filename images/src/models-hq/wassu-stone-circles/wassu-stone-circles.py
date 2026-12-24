# The Wassu Stone Circles, the Gambia, one of the Stone Circles of Senegambia, in the high-quality look (hq.py,
# scenery.py), laid out in metres: circles of laterite pillars set up over burials more than a thousand years
# ago, each pillar its own rough, pitted, rust-brown column, some tapering, some with a cupped top, leaning a
# little, the tallest circle's stones over two and a half metres; the frontal stones standing to the east of
# their circles. Round them the savanna: red sandy soil worn into paths, dry grass in tufts, a few green shrubs,
# baobabs with their swollen trunks and acacias with their flat crowns kept to the edges, and visitors with
# their guide.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P wassu-stone-circles.py -- wassu-stone-circles-1024.png 1024 wassu-stone-circles.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1226)
PL = Plan(0.078, origin=(0.0, 0.0))
S = PL.S

M['wsLaterite'] = cavity(material('wsLaterite', '#8b4a2c', 0.95, vary='#6c3820', vary_scale=1.0 / (0.6 * S), bump=0.9, bump_scale=1.0 / (0.05 * S)), 0.03, 0.4)
M['wsLaterite2'] = cavity(material('wsLaterite2', '#9a5a36', 0.95, vary='#7a4428', vary_scale=1.0 / (0.6 * S), bump=0.9, bump_scale=1.0 / (0.05 * S)), 0.03, 0.4)
M['wsLaterite3'] = cavity(material('wsLaterite3', '#7a4430', 0.95, vary='#5f3322', vary_scale=1.0 / (0.6 * S), bump=0.9, bump_scale=1.0 / (0.05 * S)), 0.03, 0.4)
M['wsSand'] = material('wsSand', '#b98a5e', 0.95, vary='#a9714c', vary_scale=5, bump=0.3, bump_scale=1.0 / (0.08 * S))
M['wsPath'] = material('wsPath', '#a86e48', 0.95, vary='#9b6442', vary_scale=8, bump=0.2, bump_scale=1.0 / (0.06 * S))
M['wsDry'] = material('wsDry', '#b7a467', 0.95, vary='#a8955a', vary_scale=6, bump=0.25, bump_scale=1.0 / (0.06 * S))
M['wsBark'] = cavity(material('wsBark', '#8d8072', 0.85, vary='#7c7064', vary_scale=40, bump=0.6, bump_scale=1.0 / (0.15 * S)), 0.02, 0.5)
M['wsTwig'] = material('wsTwig', '#5d4a3a', 0.9)
M['wsLeaf'] = material('wsLeaf', '#5d7d34', 0.85, vary='#52712d', vary_scale=60, bump=0.6, bump_scale=200)
M['wsLeaf2'] = material('wsLeaf2', '#6f8b3a', 0.85, vary='#647f34', vary_scale=60, bump=0.6, bump_scale=200)
M['wsShrub'] = material('wsShrub', '#4f6e30', 0.85, vary='#45632a', vary_scale=60, bump=0.6, bump_scale=200)
M['wsSign'] = material('wsSign', '#6b4e33', 0.7)
M['wsSignFace'] = material('wsSignFace', '#e9e2cf', 0.6)

# ------------------------------------------------------------------ the plan, in metres (x west to east, y south to north)
# the circles: centre, radius, stones, the stones' height, frontal stones to the east
CIRCLES = [(-2.5, -1.7, 3.0, 16, 2.4, 2), (-10.2, 3.4, 2.6, 14, 1.6, 1), (4.7, 5.1, 2.5, 13, 1.8, 1), (6.8, -6.8, 2.2, 12, 1.3, 0),
           (-9.35, -8.1, 2.4, 12, 1.5, 1), (-2.55, 10.2, 2.3, 12, 1.4, 0), (11.5, 1.7, 1.9, 10, 1.1, 1)]


def to_plan(x, y):
    return x / S + PL.ox, y / S + PL.oy


def path_d(X, Y):
    """How far a point is from the worn paths between the circles (metres)."""
    pts = [(-20.0, -12.0), (-9.4, -5.2), (-2.5, -1.7), (4.7, 5.1), (11.5, 1.7), (20.0, 8.5)]
    best = 99.0
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(X - ax - t * dx, Y - ay - t * dy))
    return best + 0.6 * mnoise.noise(Vector((X * 0.3, Y * 0.3, 2.0)))


def ring_d(X, Y):
    """How far a point is from the nearest circle's ring of stones (metres, negative inside a circle)."""
    return min(math.hypot(X - cx, Y - cy) - r for cx, cy, r, *_ in CIRCLES)


def H(x, y):
    X, Y = to_plan(x, y)
    return (0.25 * mnoise.noise(Vector((X * 0.06, Y * 0.06, 1.0))) + 0.25) * S * (1.0 - sst(1.1, 1.45, math.hypot(x, y)))


SAND, PATH, DRY = range(3)


def pick(z, nzv, x, y):
    X, Y = to_plan(x, y)
    if path_d(X, Y) < 0.9 or ring_d(X, Y) < 1.0:
        return PATH
    n = mnoise.noise(Vector((X * 0.12, Y * 0.12, 5.0)))
    return DRY if n > -0.15 else SAND


land = Land(base=H)
land.mats = [M['wsSand'], M['wsPath'], M['wsDry']]
land.pick = pick
land.build(rings=300, segs=1000)


def gz(X, Y):
    x, y = PL.xy(X, Y)
    return land.z(x, y)


# ------------------------------------------------------------------ the stones
def pillar(name, X, Y, h, r, pr, mat):
    """One laterite pillar: a rough column, tapering or swelling a little, its top flat, domed or cupped, leaning."""
    taper = pr.uniform(0.78, 1.0)
    top = pr.choice(('flat', 'dome', 'cup', 'flat'))
    prof = [(r * 1.04, -0.3), (r * 1.02, 0.0), (r * (1.0 + pr.uniform(0.0, 0.05)), 0.35 * h), (r * (0.5 + 0.5 * taper), 0.8 * h),
            (r * taper, h)]
    if top == 'dome':
        prof += [(r * taper * 0.75, h + 0.08 * r), (0.0, h + 0.14 * r)]
    elif top == 'cup':
        prof += [(r * taper * 0.92, h + 0.03), (r * taper * 0.6, h - 0.08), (0.0, h - 0.12)]
    else:
        prof += [(r * taper * 0.9, h + 0.04), (0.0, h + 0.05)]
    x, y = PL.xy(X, Y)
    m = Matrix.Translation((x, y, G + gz(X, Y))) @ Matrix.Rotation(pr.uniform(-0.06, 0.06), 4, 'X') @ Matrix.Rotation(pr.uniform(-0.06, 0.06), 4, 'Y')
    lathe(name, mat, [(a * S, b * S) for a, b in prof], (0.0, 0.0, 0.0), segs=18, matrix=m, smooth=True, sx=pr.uniform(0.85, 1.0))


MATS = (M['wsLaterite'], M['wsLaterite2'], M['wsLaterite3'])
for c, (cx, cy, r, n, h, front) in enumerate(CIRCLES):
    pr = random.Random(400 + c)
    a0 = pr.uniform(0, 2 * math.pi)
    for k in range(n):
        a = a0 + 2 * math.pi * k / n + pr.uniform(-0.06, 0.06)
        hh = h * pr.uniform(0.85, 1.1)
        pillar(f'wsStone{c}_{k}', cx + r * math.cos(a), cy + r * math.sin(a), hh, pr.uniform(0.3, 0.42) * (1.0 + 0.15 * (h - 1.5)), pr, MATS[(c + k) % 3])
    for j in range(front):                                           # the frontal stones east of the circle
        pillar(f'wsFront{c}_{j}', cx + r + 1.5, cy + (j - (front - 1) / 2) * 1.1, h * pr.uniform(1.0, 1.15), 0.48, pr, MATS[j % 3])
    land.occupy(*PL.xy(cx, cy), (r + 1.2) * S)
    if front:
        land.occupy(*PL.xy(cx + r + 1.5, cy), 1.4 * S)
for k in range(5):                                                   # fallen stones lying in the grass
    cx, cy, r, n, h, front = CIRCLES[k]
    a = rng.uniform(0, 2 * math.pi)
    X, Y = cx + (r + 0.9) * math.cos(a), cy + (r + 0.9) * math.sin(a)
    x, y = PL.xy(X, Y)
    m = Matrix.Translation((x, y, G + gz(X, Y) + 0.2 * S)) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    lathe(f'wsFallen{k}', MATS[k % 3], [(a_ * S, b * S) for a_, b in ((0.24, -0.6), (0.26, 0.0), (0.22, 0.6), (0.0, 0.62))], (0.0, 0.0, 0.0), segs=14, matrix=m, smooth=True)

# ------------------------------------------------------------------ the trees at the edges: baobabs and acacias
LEAVES = {'wsLeaf': [], 'wsLeaf2': [], 'wsShrub': []}


def baobab(name, X, Y, h, girth, seed):
    pr = random.Random(seed)
    x, y = PL.xy(X, Y)
    z0 = G + gz(X, Y)
    prof = [(girth * 1.15, -0.3), (girth * 1.1, 0.0), (girth, 0.25 * h), (girth * 0.92, 0.5 * h), (girth * 0.7, 0.66 * h), (girth * 0.45, 0.72 * h), (0.0, 0.74 * h)]
    lathe(name + 'Trunk', M['wsBark'], [(a * S, b * S) for a, b in prof], (x, y, z0), segs=24, smooth=True)
    top = Vector((x, y, z0 + 0.66 * h * S))
    for k in range(6):                                               # its stubby branches, a few leaves at their ends
        b = 2 * math.pi * k / 6 + pr.uniform(-0.3, 0.3)
        reach = pr.uniform(0.2, 0.28) * h
        mid = top + Vector((0.5 * reach * math.cos(b) * S, 0.5 * reach * math.sin(b) * S, 0.12 * h * S))
        end = top + Vector((reach * math.cos(b) * S, reach * math.sin(b) * S, pr.uniform(0.16, 0.3) * h * S))
        tube(name + f'Branch{k}', M['wsBark'], [tuple(top), tuple(mid), tuple(end)], 0.05 * h * S)
        for j in range(3):
            twig = end + Vector((pr.uniform(-0.08, 0.08) * h * S, pr.uniform(-0.08, 0.08) * h * S, pr.uniform(0.02, 0.08) * h * S))
            tube(name + f'Twig{k}_{j}', M['wsTwig'], [tuple(end), tuple(twig)], 0.018 * h * S)
            for q in range(3):
                LEAVES['wsLeaf'].append((twig + Vector((pr.uniform(-0.6, 0.6) * S, pr.uniform(-0.6, 0.6) * S, pr.uniform(-0.2, 0.3) * S)), pr.uniform(0.45, 0.65) * S, 0.75))
    land.occupy(x, y, (girth + 1.0) * S)


def acacia(name, X, Y, h, r, seed):
    pr = random.Random(seed)
    x, y = PL.xy(X, Y)
    z0 = G + gz(X, Y)
    fork = Vector((x + pr.uniform(-0.3, 0.3) * S, y + pr.uniform(-0.3, 0.3) * S, z0 + 0.45 * h * S))
    tube(name + 'Trunk', M['wsTwig'], [(x, y, z0 - 0.004), tuple(fork)], 0.016 * h * S)
    for k in range(4):
        b = 2 * math.pi * k / 4 + pr.uniform(-0.4, 0.4)
        end = fork + Vector((0.55 * r * math.cos(b) * S, 0.55 * r * math.sin(b) * S, 0.42 * h * S))
        tube(name + f'Limb{k}', M['wsTwig'], [tuple(fork), tuple(end)], 0.01 * h * S)
        for j in range(5):                                           # the flat crown: thin layered pads
            u, d = pr.uniform(0, 2 * math.pi), pr.uniform(0.0, 0.55) * r
            LEAVES['wsLeaf2'].append((end + Vector((d * math.cos(u) * S, d * math.sin(u) * S, pr.uniform(0.0, 0.06) * h * S)), pr.uniform(0.32, 0.45) * r * S, 0.32))
    land.occupy(x, y, r * S)


baobab('wsBaobab0', -9.0, 9.5, 10.0, 1.8, 11)
baobab('wsBaobab1', 9.0, 9.5, 9.0, 1.6, 12)
acacia('wsAcacia0', -14.5, -4.0, 5.5, 2.4, 21)
acacia('wsAcacia1', 13.0, -6.0, 6.0, 2.3, 22)
acacia('wsAcacia2', 0.5, 14.5, 7.0, 2.4, 23)
for k in range(30):                                                  # green shrubs in clumps
    cx, cy = rng.choice(((-15.0, -6.0), (-13.5, 8.0), (12.0, -10.5), (12.5, 8.0), (-6.0, 15.0), (15.5, 2.5)))
    X, Y = cx + rng.uniform(-2.0, 2.0), cy + rng.uniform(-2.0, 2.0)
    if math.hypot(X, Y) < 16.8 and ring_d(X, Y) > 1.2:
        LEAVES['wsShrub'].append((PL.p(X, Y, gz(X, Y) / S + rng.uniform(0.2, 0.45)), rng.uniform(0.5, 0.9) * S, 0.7))
for mat, blobs in LEAVES.items():
    blob_cloud(f'{mat}Blobs', M[mat], blobs)

# ------------------------------------------------------------------ the site's sign by the path
K = Kit(PL)
SX, SY = -13.0, -9.9
K.box('sign', SX - 0.9, SY - 0.06, SX - 0.78, SY + 0.06, -0.2, 1.8)
K.box('sign', SX + 0.78, SY - 0.06, SX + 0.9, SY + 0.06, -0.2, 1.8)
K.box('sign', SX - 1.0, SY - 0.05, SX + 1.0, SY + 0.05, 1.0, 1.8)
K.box('face', SX - 0.9, SY - 0.09, SX + 0.9, SY - 0.04, 1.1, 1.7)
K.build({'sign': M['wsSign'], 'face': M['wsSignFace']}, name='ws')
for ob in set(bpy.data.objects) - BEFORE:
    if ob.name.startswith('wssign') or ob.name.startswith('wsface'):
        ob.matrix_world = Matrix.Translation((0.0, 0.0, gz(SX, SY))) @ ob.matrix_world


def grass(x, y):
    X, Y = to_plan(x, y)
    if path_d(X, Y) < 1.1 or ring_d(X, Y) < 1.2:
        return -1.0
    return 0.5


grass_drifts(land, grass, size=0.03, density=2.0, cap=1100, seed=47, colours=('#c2a95f', '#b39a52', '#a89a5a'))

# ------------------------------------------------------------------ visitors and their guide
SHIRTS = ('red', 'blue', 'yellow', 'green', 'white')
for k, (X, Y) in enumerate(((1.3, -2.6), (1.9, -1.2), (1.4, -0.1), (-6.2, -3.6), (8.4, 3.4), (-11.5, -10.4))):
    x, y = PL.xy(X, Y)
    person(f'wsPerson{k}', x, y, rng.uniform(0, 6), SHIRTS[k % 5], z=G + gz(X, Y), scale=PL.people_scale())

TURN = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in bpy.data.objects:
    if ob not in BEFORE:
        ob.matrix_world = TURN @ ob.matrix_world
render('wassu-stone-circles')
