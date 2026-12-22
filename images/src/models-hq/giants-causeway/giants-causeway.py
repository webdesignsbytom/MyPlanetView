# The Giant's Causeway in the high-quality look (hq.py, parts.py), laid out in metres on the Antrim
# coast: the honeycomb of hexagonal basalt columns stepping down from the cliff's foot into the sea, tall
# at the back and low at the water, each a little apart from its neighbours, its top bevelled and domed
# or dished (the ball-and-socket joints), its sides banded by the cross joints, the tops worn paler than
# the dark sides, wet and weedy at the waterline; a lower causeway beside it; behind them the shore of
# boulders, the scree, and the cliff of dark basalt with its red laterite band and the Organ's tall
# columns standing in its face, grass on top; the coastal path along the cliff's foot; the sea, the surf
# along the shore and round the outer columns, and visitors on the stones.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P giants-causeway.py -- giants-causeway-1024.png 1024 giants-causeway.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1693)
PL = Plan(0.04, origin=(0.0, 0.0))
S = PL.S
WL = 0.0                 # the sea's surface

side_mats = []
for k, c in enumerate(('#353331', '#403c38', '#2e2d2c')):
    M[f'gcSide{k}'] = cavity(banded(material(f'gcSide{k}', c, 0.75, vary='#45423f', vary_scale=40, bump=0.15, bump_scale=200), 'Z', 0.314 / (0.55 * S), strength=0.45),
                             0.02, 0.4)
    side_mats.append(M[f'gcSide{k}'])
M['gcTop0'] = material('gcTop0', '#8d867c', 0.85, vary='#7d766d', vary_scale=60, bump=0.25, bump_scale=300)
M['gcTop1'] = material('gcTop1', '#7b756d', 0.85, vary='#6e6962', vary_scale=60, bump=0.25, bump_scale=300)
M['gcWet'] = material('gcWet', '#4a4744', 0.25, vary='#3f3d3b', vary_scale=40, coat=0.4)
M['gcWeed'] = material('gcWeed', '#55602f', 0.6, vary='#434d27', vary_scale=30)
M['gcCliff'] = cavity(banded(material('gcCliff', '#3c3936', 0.85, vary='#4a4540', vary_scale=6, bump=0.6, bump_scale=60), 'X', 0.314 / (1.3 * S), strength=0.45), 0.04, 0.4)
M['gcLaterite'] = material('gcLaterite', '#8e4a30', 0.9, vary='#7d3f28', vary_scale=8, bump=0.4, bump_scale=80)
M['gcScree'] = material('gcScree', '#6d665c', 0.95, vary='#5c564e', vary_scale=30, bump=0.8, bump_scale=150)
M['gcGrass'] = material('gcGrass', '#6a9a48', 0.9, vary='#5c8a3e', vary_scale=12, bump=0.3, bump_scale=150)
M['gcShore'] = material('gcShore', '#4f4b46', 0.8, vary='#5d5852', vary_scale=40, bump=0.7, bump_scale=220)
M['gcSea'] = material('gcSea', '#2f6478', 0.06, vary='#3a7287', vary_scale=6, coat=0.7, bump=0.06, bump_scale=30)
M['gcPath'] = material('gcPath', '#8b8378', 0.9, vary='#7f776d', vary_scale=30)
M['gcFoam'] = material('gcFoam', '#eef3f2', 0.6)
M['gcBoulder'] = cavity(material('gcBoulder', '#3a3836', 0.8, vary='#4a4744', vary_scale=20, bump=0.4, bump_scale=120), 0.03, 0.4)


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the ground: the sea, the boulder shore, the scree, the cliff and its grass top
def foot_y(x):
    return 15.0 + 0.12 * x + 1.0 * math.sin(x / 4.0)


def water_y(x):
    return foot_y(x) - 8.0 + 1.5 * math.sin(x / 6.0 + 1.0)


def path_y(x):
    return foot_y(x) - 2.2


def gh(x, y):
    foot, wy = foot_y(x), water_y(x)
    rough = 0.6 * math.sin(x / 1.7 + y * 1.3) + 0.4 * math.sin(x * 2.3 - y * 0.7)
    if y < wy:
        return WL - 2.5 * ease((wy - y) / 6.0)
    if y < foot:
        return 2.2 * ease((y - wy) / (foot - wy)) + 0.2 * math.sin(x * 1.3 + y * 0.9)
    if y < foot + 5.0:
        return 2.2 + 4.3 * ease((y - foot) / 5.0) + rough * ease((y - foot) / 2.0)
    if y < foot + 9.0:
        return 6.5 + 7.5 * ease((y - foot - 5.0) / 4.0) + rough * 1.3
    return 14.0 + 0.8 * ease((y - foot - 9.0) / 10.0) + 0.3 * math.sin(x / 5.0)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    zm = z / S
    if zm < WL + 0.03 and Y < water_y(X) + 0.3:
        return 0
    if nz < 0.55:
        return 4 if 9.4 < zm < 10.6 else 3
    if zm > 13.0:
        return 5
    if X > -6.0 and abs(Y - path_y(X)) < 1.1:
        return 6
    if Y > foot_y(X):
        return 5 if math.sin(X * 0.7) + math.sin(Y * 0.9 + X * 0.3) > 0.7 else 2
    return 1


def side(z, x, y):
    X, Y = plan_of(x, y)
    zm = z / S
    if Y < water_y(X) + 0.3:
        return 0
    if zm > 13.2:
        return 5
    return 4 if 9.4 < zm < 10.6 else 3


land = ground_tile(lambda x, y: max(gh(*plan_of(x, y)), WL) * S, [M['gcSea'], M['gcShore'], M['gcScree'], M['gcCliff'], M['gcLaterite'], M['gcGrass'], M['gcPath']],
                   pick, rings=360, segs=1000, side=side, side_rows=8)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ the columns: a hexagonal grid on two tongues, stepping down to the sea
def tongue(x, y, ax, ay, bx, by, w0, w1):
    """How far inside a tongue from (ax, ay) to (bx, by) a point is (metres; negative outside), and how far along."""
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
    width = w0 + (w1 - w0) * t + 1.5 * math.sin(t * 9.0)
    return width - math.hypot(x - ax - dx * t, y - ay - dy * t), t


R = 0.95                 # a column's radius (to its corners), drawn larger than life to be seen
TOPS = [M['gcTop0'], M['gcTop1'], M['gcWet'], M['gcWeed']]
COLS = bmesh.new()
top_of = []


def column(bm, x, y, z0, h, r, side_k, top_k, dome):
    """A hexagonal column from z0 to h: its sides, a bevel round its top, its top domed (or dished) to a point."""
    ring = lambda rr, z: [bm.verts.new(PL.p(x + rr * math.cos(math.pi / 6 + k * math.pi / 3), y + rr * math.sin(math.pi / 6 + k * math.pi / 3), z)) for k in range(6)]
    low, mid, top = ring(r, z0), ring(r, h - 0.1), ring(r - 0.09, h)
    centre = bm.verts.new(PL.p(x, y, h + dome))
    for k in range(6):
        n = (k + 1) % 6
        bm.faces.new((low[k], low[n], mid[n], mid[k])).material_index = side_k
        bm.faces.new((mid[k], mid[n], top[n], top[k])).material_index = 3 + top_k
        bm.faces.new((top[k], top[n], centre)).material_index = 3 + top_k


for i in range(-50, 51):
    for j in range(-50, 51):
        x = R * math.sqrt(3) * (i + j / 2.0)
        y = R * 1.5 * j
        main, tm = tongue(x, y, -12.0, 12.0, 16.0, -24.0, 12.0, 5.0)
        low, tl = tongue(x, y, -24.0, 8.0, -27.0, -12.0, 5.0, 2.5)
        if max(main, low) < 0 or PL.r(x, y) > PL.reach - 1.6 or gh(x, y) > 2.4:
            continue
        if main >= low:
            h, inside = 6.2 * (1.0 - tm) ** 1.3 + 0.4 + rng.uniform(-0.5, 0.5), main
        else:
            h, inside = 2.8 * (1.0 - tl) + 0.3 + rng.uniform(-0.4, 0.4), low
        h = round(h / 0.4) * 0.4                                         # each column a step up or down from its neighbours
        if inside < 2.0:
            h *= 0.5 + 0.25 * inside                                     # lower at the tongues' edges
        h = max(h, gh(x, y) + 0.35, 0.3)
        top_k = (3 if rng.random() < 0.5 else 2) if h < 0.9 else rng.randrange(2)
        column(COLS, x, y, min(gh(x, y), WL) - 1.0, h, R * 0.93, rng.randrange(3), top_k, rng.uniform(-0.06, 0.12))
        top_of.append((x, y, h, inside))
multi('columns', COLS, side_mats + TOPS, smooth=False)

# ------------------------------------------------------------------ the Organ: tall columns standing in the cliff's face
ORG = bmesh.new()
for row, dy in enumerate((5.6, 6.5)):
    for k in range(18):
        x = -31.0 + 1.0 * k + 0.5 * row
        y = foot_y(x) + dy
        if PL.r(x, y) > PL.reach - 1.5:
            continue
        top = 11.2 + 1.2 * math.sin(k * 0.7) + 0.6 * row + rng.uniform(-0.4, 0.4)
        column(ORG, x, y, gh(x, y) - 1.5, top, 0.52, rng.randrange(3), rng.randrange(2), rng.uniform(-0.03, 0.06))
multi('organ', ORG, side_mats + TOPS, smooth=False)

# ------------------------------------------------------------------ boulders on the shore and the scree, the surf, visitors
ROCKS = []
for _ in range(90):
    x = rng.uniform(-34.0, 34.0)
    y = foot_y(x) + rng.uniform(-3.5, 2.5) if rng.random() < 0.65 else water_y(x) + rng.uniform(0.0, 3.0)
    r = rng.uniform(0.35, 1.1)
    if PL.r(x, y) > PL.reach - 2.0 or max(tongue(x, y, -12.0, 12.0, 16.0, -24.0, 12.0, 5.0)[0], tongue(x, y, -24.0, 8.0, -27.0, -12.0, 5.0, 2.5)[0]) > -1.0 \
            or abs(y - path_y(x)) < 1.6:
        continue
    ROCKS.append((PL.p(x, y, max(gh(x, y), WL) + r * 0.25).to_tuple(), r * S, rng.uniform(0.5, 0.8)))
blob_cloud('boulders', M['gcBoulder'], ROCKS, subdivisions=2)
FOAM = []
for x, y, h, inside in top_of:
    if h < 1.3 and inside < 1.6 and rng.random() < 0.7:
        FOAM.append((PL.p(x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.6, 0.6), WL + 0.1).to_tuple(), rng.uniform(0.5, 0.9) * S, 0.25))
for k in range(-70, 71):
    x = k * 0.5
    y = water_y(x) - 0.4 + rng.uniform(-0.3, 0.2)
    if PL.r(x, y) < PL.reach - 1.2 and rng.random() < 0.8:
        FOAM.append((PL.p(x, y, WL + 0.05).to_tuple(), rng.uniform(0.4, 0.8) * S, 0.22))
blob_cloud('surf', M['gcFoam'], FOAM, subdivisions=1)
spots = sorted(top_of, key=lambda c: rng.random())
VIS = []
for x, y, h, inside in spots:
    if 1.5 < h < 6.0 and inside > 1.5 and all(math.hypot(x - a, y - b) > 4.0 for a, b, _ in VIS):
        VIS.append((x, y, h))
    if len(VIS) >= 8:
        break
VIS += [(x, path_y(x), gh(x, path_y(x))) for x in (6.0, 14.0, 21.0)]
K.people(VIS, PL.people_scale(), seed=1693)

Rz = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = Rz @ ob.matrix_world
render('giants-causeway')
