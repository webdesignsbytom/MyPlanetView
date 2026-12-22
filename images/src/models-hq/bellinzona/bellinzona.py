# Bellinzona, Switzerland, in the high-quality look (hq.py, parts.py), laid out in metres: Castelgrande, the
# greatest of the town's three castles, on its rock above the Ticino valley. The grey stone curtain wall
# following the edge of the rock's flat top, its swallow-tailed battlements; inside, the lawn of the great
# court, the White Tower and the taller Black Tower standing over it with their own battlements and slit
# windows, the wall between the two halves of the court, and the long south wing under its tiled roof;
# the Murata, the battlemented wall that ran from the castle down the slope across the valley, stepping
# down with the ground to its gate tower; the rock's grey crags, chestnut trees on the lower slopes, the
# meadows of the valley floor, and people. The rock is drawn lower than it is; the town is left out.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P bellinzona.py -- bellinzona-1024.png 1024 bellinzona.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1515)
PL = Plan(0.0235, origin=(4.0, -2.0))
S = PL.S
M['bzLawn'] = material('bzLawn', '#86ac55', 0.9, vary='#78a04b', vary_scale=6, bump=0.3, bump_scale=400)
M['bzMeadow'] = material('bzMeadow', '#9ab75f', 0.92, vary='#8aaa53', vary_scale=4, bump=0.3, bump_scale=400)
M['bzRock'] = layered('bzRock', ['#8d8a83', '#7a776f', '#99968e', '#6f6c65'], scale=40.0, distortion=1.4, rough=0.9, bump=0.6, bump_scale=60, axis='Z')
M['bzStone'] = cavity(masonry('bzStone', '#a7a297', '#77736b', scale=30.0, rough=0.9, vary='#99948a'), 0.02, 0.45)
M['bzWhite'] = cavity(masonry('bzWhite', '#d8d3c7', '#aaa59a', scale=30.0, rough=0.85, vary='#cdc8bc'), 0.02, 0.45)
M['bzBlack'] = cavity(masonry('bzBlack', '#7d7870', '#55514b', scale=30.0, rough=0.9, vary='#6f6a62'), 0.02, 0.45)
M['bzPlaster'] = material('bzPlaster', '#e4dccb', 0.8, vary='#d9d0bd', vary_scale=14, bump=0.1, bump_scale=200)
M['bzRoof'] = banded(material('bzRoof', '#a9573a', 0.7, vary='#97492f', vary_scale=14, bump=0.12, bump_scale=200), 'Y', 300.0, strength=0.25)
M['bzScrub'] = material('bzScrub', '#6b8a3e', 0.9, vary='#5c7a35', vary_scale=14, bump=0.4, bump_scale=90)
M['bzChestnut'] = material('bzChestnut', '#5d8237', 0.85, vary='#52752f', vary_scale=14, bump=0.4, bump_scale=90)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


EA, EB, HT = 31.0, 20.0, 21.0          # the rock's flat top, an oval, and its height


def rock_e(x, y):
    return math.hypot(x / EA, y / EB)


def g(x, y):
    """Metres above the valley floor: the flat top, the crags falling from its edge, the slopes below."""
    e = rock_e(x, y)
    n = 0.9 * math.sin(x * 0.31 + 1.0) * math.cos(y * 0.27) + 0.5 * math.sin(x * 0.83 - y * 0.61)
    if e < 1.0:
        return HT
    t = (e - 1.0) / 0.62
    if t >= 1.0:
        return 0.35 + 0.35 * n
    crag = 1.6 * n + 1.8 * math.sin(x * 1.3 + 2.0 * math.sin(y * 0.5)) * math.cos(y * 1.1 - x * 0.2)
    return HT * (1.0 - t ** 0.55) + (0.35 + 0.35 * n) * t + crag * math.sin(math.pi * t) ** 0.7


def H(x, y):
    return g(x / S + PL.ox, y / S + PL.oy) * S


NAMES = ['bzLawn', 'bzMeadow', 'bzRock']


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if rock_e(mx, my) < 1.0:
        return 0
    if nz < 0.72 or rock_e(mx, my) < 1.25:
        return 2
    return 1


land = ground_tile(H, [M[n] for n in NAMES], pick, rings=340, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def swallow(points, z, closed=True, w=1.05, h=1.5, step=1.9, depth=0.9, role='stone'):
    """Swallow-tailed (Ghibelline) battlements along a line of points: each merlon notched in a V."""
    segs = list(zip(points, points[1:])) + ([(points[-1], points[0])] if closed else [])
    for (ax, ay), (bx, by) in segs:
        length = math.hypot(bx - ax, by - ay)
        if length < 0.5:
            continue
        ux, uy = (bx - ax) / length, (by - ay) / length
        n = max(1, int(length / step))
        for k in range(n):
            t = (k + 0.5) / n
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            K.relief(role, x, y, -uy, ux, -depth / 2, depth / 2,
                     [(-w / 2, z - 0.1), (w / 2, z - 0.1), (w / 2, z + h), (0.0, z + h - 0.55), (-w / 2, z + h)])


def oval(a, b, n=56):
    return [(a * math.cos(2 * math.pi * k / n), b * math.sin(2 * math.pi * k / n)) for k in range(n)]


# ------------------------------------------------------------------ the curtain wall round the rock's top, its battlements
WALL_IN = [(x * (0.965 + 0.022 * math.sin(3 * k * 2 * math.pi / 56 + 0.7) + 0.012 * math.cos(5 * k * 2 * math.pi / 56)),
            y * (0.95 + 0.022 * math.sin(3 * k * 2 * math.pi / 56 + 0.7) + 0.012 * math.cos(5 * k * 2 * math.pi / 56)))
           for k, (x, y) in enumerate(oval(EA, EB))]          # following the rock's edge, not a perfect oval
ZW = HT + 5.5
K.band('stone', WALL_IN, HT - 9.0, ZW, 1.7)
K.band('stone', WALL_IN, ZW - 0.6, ZW + 0.06, 1.9)           # the wall walk's coping, a hair above the wall's top
swallow(offset_outline(WALL_IN, 0.85), ZW)

# ------------------------------------------------------------------ the White Tower, the Black Tower and the wall across the court
def tower(cx, cy, w, h, role, name):
    K.box(role, cx - w / 2, cy - w / 2, cx + w / 2, cy + w / 2, HT - 0.5, HT + h)
    OUT = [(cx - w / 2, cy - w / 2), (cx + w / 2, cy - w / 2), (cx + w / 2, cy + w / 2), (cx - w / 2, cy + w / 2)]
    K.band(role, OUT, HT + h - 0.9, HT + h - 0.3, 0.35)                     # the corbel course under the parapet
    K.band(role, OUT, HT + h - 0.3, HT + h + 1.2, 0.35)
    K.solid(role, OUT, HT + h - 0.3, HT + h - 0.05)
    swallow(offset_outline(OUT, 0.18), HT + h + 1.2, w=0.9, h=1.3, step=1.6, depth=0.7, role=role)
    for nx, ny in ((0, -1), (-1, 0), (1, 0), (0, 1)):                         # slit windows up each face
        for z in (h * 0.35, h * 0.6, h * 0.82):
            K.relief('shade', cx + nx * w / 2, cy + ny * w / 2, float(nx), float(ny), -0.3, 0.03,
                     [(-0.25, HT + z), (0.25, HT + z), (0.25, HT + z + 1.6), (-0.25, HT + z + 1.6)])


tower(-11.0, 3.0, 8.0, 24.0, 'white', 'whiteTower')
tower(8.5, 5.5, 7.4, 29.0, 'black', 'blackTower')
K.box('stone', -7.0, 2.2, 4.8, 3.8, HT - 0.5, HT + 7.5)                         # the wall dividing the court
swallow([(-7.0, 3.0), (4.8, 3.0)], HT + 7.5, closed=False, w=0.95, h=1.3, step=1.7, depth=0.8)

# ------------------------------------------------------------------ the south wing: plastered walls, windows, a tiled roof
SX0, SX1, SY0, SY1, ZS = -18.0, 6.0, -15.6, -9.6, 9.0
K.box('plaster', SX0, SY0, SX1, SY1, HT - 0.5, HT + ZS)
for k in range(7):
    x = SX0 + 2.0 + (SX1 - SX0 - 4.0) * k / 6
    for z in (2.0, 5.6):
        K.window(x, SY1, HT + z, 1.3, 1.9, 0.0, 1.0, bars=False, sill=True)
        K.window(x, SY0, HT + z, 1.3, 1.9, 0.0, -1.0, bars=False, sill=True)
K.prism_x('roof', SX0 - 0.6, SX1 + 0.6, [(SY0 - 0.7, HT + ZS - 0.3), ((SY0 + SY1) / 2, HT + ZS + 3.4), (SY1 + 0.7, HT + ZS - 0.3),
                                        (SY1 + 0.7, HT + ZS - 0.05), ((SY0 + SY1) / 2, HT + ZS + 3.65), (SY0 - 0.7, HT + ZS - 0.05)])
for x in (SX0, SX1):
    K.prism_x('plaster', x - 0.01 if x == SX0 else x - 0.29, x + 0.29 if x == SX0 else x + 0.01,
              [(SY0, HT + ZS - 0.1), (SY1, HT + ZS - 0.1), ((SY0 + SY1) / 2, HT + ZS + 3.2)])

# ------------------------------------------------------------------ the Murata stepping down the slope to its gate tower
MURATA = [(EA * 0.96, -4.0), (44.0, -10.0), (52.0, -15.0)]
pts = []
for (ax, ay), (bx, by) in zip(MURATA, MURATA[1:]):
    n = int(math.hypot(bx - ax, by - ay) / 2.2)
    pts += [(ax + (bx - ax) * k / n, ay + (by - ay) * k / n) for k in range(n)]
pts.append(MURATA[-1])
for (ax, ay), (bx, by) in zip(pts, pts[1:]):
    x, y = (ax + bx) / 2, (ay + by) / 2
    zg = min(g(ax, ay), g(bx, by), g(x, y))
    top = max(g(ax, ay), g(bx, by), g(x, y)) + 6.5
    a = math.atan2(by - ay, bx - ax)
    K.turned_box('stone', x, y, math.hypot(bx - ax, by - ay) + 0.25, 1.8, zg - 1.0, top, a)
    swallow([(ax, ay), (bx, by)], top, closed=False, w=0.9, h=1.3, step=1.1, depth=0.85)
GX, GY = MURATA[-1]
zg = g(GX, GY)
K.box('stone', GX - 3.2, GY - 3.2, GX + 3.2, GY + 3.2, zg - 1.0, zg + 13.0)
GT = [(GX - 3.2, GY - 3.2), (GX + 3.2, GY - 3.2), (GX + 3.2, GY + 3.2), (GX - 3.2, GY + 3.2)]
K.band('stone', GT, zg + 12.4, zg + 13.0, 0.3)
swallow(offset_outline(GT, 0.15), zg + 13.0, w=0.9, h=1.3, step=1.6, depth=0.7)
K.relief('shade', GX, GY - 3.2, 0.0, -1.0, -0.4, 0.03,
         [(-1.5, zg - 0.05), (1.5, zg - 0.05), (1.5, zg + 3.4)] + [(1.5 * math.cos(math.pi * j / 10), zg + 3.4 + 1.5 * math.sin(math.pi * j / 10)) for j in range(1, 10)] + [(-1.5, zg + 3.4)])

# ------------------------------------------------------------------ scrub clinging to the crags
SCRUB = []
for k in range(260):
    a = rng.uniform(0.0, 2 * math.pi)
    e = rng.uniform(1.08, 1.5)
    x, y = EA * e * math.cos(a), EB * e * math.sin(a)
    if PL.r(x, y) > PL.reach - 3.0 or min(math.hypot(x - px, y - py) for px, py in MURATA) < 4.0:
        continue
    z = g(x, y)
    SCRUB.append((PL.p(x, y, z + 0.4).to_tuple(), rng.uniform(0.9, 1.7) * S, 0.7))
blob_cloud('scrub', M['bzScrub'], SCRUB, subdivisions=2)

# ------------------------------------------------------------------ chestnut trees on the lower slopes, people
for k in range(70):
    x, y = rng.uniform(-60.0, 66.0), rng.uniform(-62.0, 58.0)
    e = rock_e(x, y)
    if PL.r(x, y) > PL.reach - 5.0 or e < 1.32:
        continue
    if min(math.hypot(x - px, y - py) for px, py in pts) < 5.0:
        continue
    bx, by = PL.xy(x, y)
    h = rng.uniform(9.0, 13.0)
    tree(f'chestnut{k}', bx, by, h=h * S, r=h * 0.42 * S, mat='bzChestnut', z=G + (g(x, y) - 0.3) * S)
K.people([(rng.uniform(-6.0, 4.0), rng.uniform(-7.0, 0.5), HT) for _ in range(4)] + [(rng.uniform(-24.0, -15.0), rng.uniform(-2.0, 8.0), HT) for _ in range(3)],
         PL.people_scale(), seed=1515)

K.build({'stone': M['bzStone'], 'white': M['bzWhite'], 'black': M['bzBlack'], 'plaster': M['bzPlaster'], 'roof': M['bzRoof'],
         'shade': M['shadow'], 'trim': M['bzStone'], 'glass': M['glass'], 'frame': M['bzStone']})

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('bellinzona')
