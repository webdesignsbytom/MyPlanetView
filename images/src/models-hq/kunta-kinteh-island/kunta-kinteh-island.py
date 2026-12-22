# Kunta Kinteh Island, The Gambia, in the high-quality look (hq.py, parts.py), laid out in metres: the
# little island in the Gambia River and the ruins of Fort James on it. The fort's broken walls of red
# laterite and lime, the stump of its bastion with cannons lying where they fell, the stone revetment
# against the eroding shore; two baobabs, the sand, the wooden jetty and a painted pirogue on the wide brown
# river all round, people.
# The ground is one piece with the base (ground_tile): the river runs out over the edge.
# Run: blender -b --factory-startup -P kunta-kinteh-island.py -- kunta-kinteh-island-1024.png 1024 kunta-kinteh-island.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5502)
PL = Plan(0.078, origin=(0.0, 1.0))
S = PL.S
M['kkStone'] = masonry('kkStone', '#93583a', '#c8b494', scale=34, rough=0.9, vary='#834e33')
M['kkSand'] = material('kkSand', '#d5bf95', 0.92, vary='#c9b289', vary_scale=24, bump=0.4, bump_scale=300)
M['kkEarth'] = material('kkEarth', '#b08a62', 0.93, vary='#a27e58', vary_scale=18, bump=0.45, bump_scale=320)
M['kkRiver'] = material('kkRiver', '#6f7f5c', 0.1, vary='#7a8a66', vary_scale=5, bump=0.05, bump_scale=30, coat=0.5)
M['kkRock'] = material('kkRock', '#6d5c4f', 0.9, vary='#5f5045', vary_scale=12, bump=0.6, bump_scale=150)
M['kkBark'] = material('kkBark', '#8d8070', 0.9, vary='#7e7262', vary_scale=14, bump=0.5, bump_scale=150)
M['kkLeaf'] = material('kkLeaf', '#5f8a3a', 0.85, vary='#547c33', vary_scale=10, bump=0.3, bump_scale=90)
M['kkIron'] = material('kkIron', '#3c3a38', 0.6, metallic=0.5)
M['kkWood'] = material('kkWood', '#7a6048', 0.85, vary='#6c5540', vary_scale=12)
M['kkBoat'] = material('kkBoat', '#2f6fa8', 0.6)
M['kkBoat2'] = material('kkBoat2', '#e9c33b', 0.6)
Z0 = 0.9                        # the island's top above the river
RIVER = 0.0


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def shore(mx, my):
    """How far inside the island's shore a point lies (m): negative out in the river."""
    a = math.atan2(my, mx)
    r = 13.2 + 1.3 * math.sin(3 * a + 0.6) + 0.7 * math.sin(5 * a + 2.0)
    return r - math.hypot(mx / 1.15, my)


def gh(mx, my):
    return RIVER + Z0 * smooth(shore(mx, my) / 2.5)


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    d = shore(mx, my)
    if d < 0.05:
        return 2
    if d < 3.0:
        return 0
    return 1


land = ground_tile(lambda x, y: gh(x / S + PL.ox, y / S + PL.oy) * S, [M['kkSand'], M['kkEarth'], M['kkRiver']], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def ragged(x0, y0, x1, y1, lo, hi, seed=0, step=0.6, thick=1.0, gaps=()):
    """A ruined wall from (x0, y0) to (x1, y1), its top wandering between lo and hi, broken through at `gaps`."""
    r = random.Random(seed)
    length = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(length / step))
    a = math.atan2(y1 - y0, x1 - x0)
    top = (lo + hi) / 2
    for k in range(n):
        t = (k + 0.5) / n
        if any(abs(length * t - c) < w / 2 for c, w in gaps):
            continue
        top = min(hi, max(lo, top + r.uniform(-0.3, 0.3) + (r.uniform(-1.0, 1.0) if r.random() < 0.12 else 0.0)))
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        z = gh(x, y)
        K.turned_box('stone', x, y, length / n + 0.02, thick, z - 0.4, z + top, a)


# ------------------------------------------------------------------ Fort James: the keep's broken walls, the bastion's stump, the outer wall
FX0, FX1, FY0, FY1 = -5.0, 5.0, -3.0, 5.0
ragged(FX0, FY0, FX1, FY0, 2.0, 4.6, seed=1, gaps=((5.0, 1.6),))
ragged(FX1, FY0, FX1, FY1, 2.6, 5.2, seed=2)
ragged(FX1, FY1, FX0, FY1, 3.2, 5.6, seed=3)
ragged(FX0, FY1, FX0, FY0, 1.4, 3.8, seed=4, gaps=((4.5, 2.0),))
ragged(0.0, FY0, 0.0, FY1, 1.2, 3.0, seed=5, thick=0.7)
for k, (x, y) in enumerate(((FX0, FY0), (FX1, FY0), (FX1, FY1), (FX0, FY1))):
    K.turned_box('stone', x, y, 1.6, 1.6, gh(x, y) - 0.4, gh(x, y) + 3.8 + 0.9 * (k % 2), 0.0)
BX, BY = -7.5, -5.5                                     # the bastion's stump at the front corner
BAST = [(BX - 2.6, BY), (BX, BY - 3.0), (BX + 2.6, BY), (BX, BY + 2.6)]
K.solid('stone', BAST, gh(BX, BY) - 0.4, gh(BX, BY) + 1.4)
for (x0, y0), (x1, y1) in zip(BAST, BAST[1:] + BAST[:1]):
    ragged(x0, y0, x1, y1, 1.6, 2.4, seed=int(x0 * 10), thick=0.6)
ragged(6.5, -6.5, 11.0, -1.0, 0.6, 1.6, seed=6, thick=0.8)
ragged(-11.5, 0.5, -9.5, 7.5, 0.5, 1.4, seed=7, thick=0.8)
# the cannons, lying on the bastion and among the stones
for k, (x, y, a) in enumerate(((BX - 0.6, BY - 0.4, 0.5), (BX + 0.9, BY + 0.3, 2.1), (7.6, -3.2, 1.2), (2.4, -5.0, 0.2))):
    z = gh(x, y) + (1.4 if k < 2 else 0.0) + 0.3
    d = Vector((math.cos(a), math.sin(a), 0.0))
    p0 = PL.p(x, y, z) - d * 1.2 * S
    p1 = PL.p(x, y, z) + d * 1.2 * S
    bar(f'cannon{k}', M['kkIron'], p0, p1, 0.5 * S)
    bar(f'cannonMuzzle{k}', M['kkIron'], p1 - d * 0.1 * S, p1 + d * 0.15 * S, 0.62 * S)
# the revetment of stones along the eroding front
for k in range(16):
    a = math.radians(205 + k * 9.0)
    rr = 13.0 + 1.3 * math.sin(3 * a + 0.6) + 0.7 * math.sin(5 * a + 2.0)
    x, y = 1.15 * rr * math.cos(a) * 0.96, rr * math.sin(a) * 0.96
    K.blob('rock', x, y, RIVER + 0.25, 0.8 + 0.2 * math.sin(k * 2.3), 1.8)

# ------------------------------------------------------------------ the baobabs, the jetty and the pirogue, people
for k, (tx, ty, s_) in enumerate(((7.5, 6.0, 1.0), (-4.0, 10.5, 0.85))):
    z = gh(tx, ty)
    lathe(f'baobab{k}', M['kkBark'], [(1.6 * s_ * S, 0.0), (1.4 * s_ * S, 1.8 * s_ * S), (1.0 * s_ * S, 5.0 * s_ * S), (0.6 * s_ * S, 6.2 * s_ * S), (0.0, 6.3 * s_ * S)], PL.p(tx, ty, z - 0.2), segs=18, smooth=True)
    crown = []
    for j in range(6):
        a = 2 * math.pi * j / 6 + 0.4 * k
        p1 = PL.p(tx + 2.4 * s_ * math.cos(a), ty + 2.4 * s_ * math.sin(a), z + 7.4 * s_)
        bar(f'baobabBranch{k}{j}', M['kkBark'], PL.p(tx, ty, z + 5.6 * s_), p1, 0.45 * s_ * S)
        crown.append((p1 + Vector((0, 0, 0.5 * S)), 1.4 * s_ * S, 0.55))
    blob_cloud(f'baobabCrown{k}', M['kkLeaf'], crown, subdivisions=2)
JX = 2.0
for k in range(5):
    y = -12.2 - k * 1.2
    K.box('wood', JX - 1.0, y - 0.55, JX + 1.0, y + 0.55, RIVER + 0.75, RIVER + 0.9)
    for sx in (-1, 1):
        cylinder(f'pile{k}{sx}', M['kkWood'], 0.12 * S, 1.6 * S, PL.p(JX + sx * 0.9, y, RIVER - 0.6), segs=8)
hull = [(-3.6, 0.0), (-2.7, -0.7), (2.7, -0.7), (3.8, 0.0), (2.7, 0.7), (-2.7, 0.7)]          # the pirogue, alongside the jetty
K.solid('boat', [(JX + 5.0 + x, -15.4 + y) for x, y in hull], RIVER - 0.2, RIVER + 0.55)
K.solid('boat2', [(JX + 5.0 + 0.92 * x, -15.4 + 0.85 * y) for x, y in hull], RIVER + 0.55, RIVER + 0.75)
K.people([(1.5, -10.5, gh(1.5, -10.5)), (-1.5, -8.0, gh(-1.5, -8.0)), (3.0, -1.0, gh(3.0, -1.0)), (-6.0, -2.0, gh(-6.0, -2.0))], PL.people_scale() * 0.75, seed=5502)
K.build({'stone': M['kkStone'], 'rock': M['kkRock'], 'wood': M['kkWood'], 'boat': M['kkBoat'], 'boat2': M['kkBoat2'], 'shade': M['shadow'], 'glass': M['shadow'], 'trim': M['kkStone']})

# turned so the fort's front, its bastion and the jetty face the camera
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('kunta-kinteh-island')
