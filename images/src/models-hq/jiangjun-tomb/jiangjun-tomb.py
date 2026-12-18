# The Jiangjun Tomb in the high-quality look (hq.py, parts.py), laid out in metres: the "General's Tomb" of
# a Koguryo king at Ji'an in Jilin, China, the "pyramid of the East". Seven stepped tiers of dressed granite,
# 31.6 metres square at the foot, the first tier of four courses and the rest of three, each tier set back;
# the great rough boulders leaning against each side to hold the first tier in, three a side and one gone
# from the back; the burial chamber's dark opening in the fifth tier under its lintel, the holes of a lost
# roof on the top; the stone apron round its foot, the lawn and paths, the small attendant tomb, a dolmen
# on its stepped base, drawn nearer than it stands; pines and people.
# Run: blender -b --factory-startup -P jiangjun-tomb.py -- jiangjun-tomb-1024.png 1024 jiangjun-tomb.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='grass')
rng = random.Random(412)
PL = Plan(0.05, origin=(1.5, -1.0))
S = PL.S
M['jjGranite'] = cavity(ashlar('jjGranite', '#c2baa8', '#a69f8f', '#b1aa98', 3.2, 0.6, S, rough=0.85), 0.03, 0.4)
M['jjTop'] = cavity(material('jjTop', '#b5ad9c', 0.9, vary='#9d9585', vary_scale=8, bump=0.3, bump_scale=160), 0.03, 0.45)
M['jjBoulder'] = cavity(material('jjBoulder', '#9d978c', 0.9, vary='#7e786d', vary_scale=6, bump=0.6, bump_scale=60), 0.04, 0.35)
M['jjApron'] = masonry('jjApron', '#bdb6a6', '#9a9384', scale=55, rough=0.85, vary='#b0a998')
M['jjPath'] = material('jjPath', '#d2c9b4', 0.9, vary='#c4bba5', vary_scale=60, bump=0.4, bump_scale=600)
M['jjPine'] = material('jjPine', '#2f5a33', 0.85, vary='#284e2c', vary_scale=14, bump=0.4, bump_scale=90)
M['jjBark'] = material('jjBark', '#7a4b33', 0.8, vary='#633c28', vary_scale=30, bump=0.3, bump_scale=120)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rough_stone(name, mat, x, y, z, w, t, h, lean, turn, seed):
    """A great rough boulder w wide, t thick and h tall, its foot at (x, y, z), leaning by `lean` radians
    and turned by `turn` about the vertical."""
    r = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    for v in bm.verts:
        v.co *= 1.0 + r.uniform(-0.2, 0.2)
        v.co.x *= 1.15 if abs(v.co.x) > 0.6 else 1.0                                           # squared off, as split stone
        v.co.z = max(v.co.z, -0.8)
    m = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(lean, 4, 'X') @ \
        Matrix.Translation((0.0, 0.0, h / 2 * S)) @ Matrix.Diagonal((w / 2 * S, t / 2 * S, h / 2 * S, 1.0))
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    finish(name, bm, mat, smooth_sides=False)


# ------------------------------------------------------------------ the apron, the paths
slab('apron', M['jjApron'], [PL.xy(x, y) for x, y in ((-21.0, -21.0), (21.0, -21.0), (21.0, 21.0), (-21.0, 21.0))], G - 0.003, G + 0.0006,
     margin=0.006, ground=False)
slab('path', M['jjPath'], [PL.xy(x, y) for x, y in ((-2.5, -32.0), (2.5, -32.0), (2.5, -21.0), (-2.5, -21.0))], G - 0.003, G + 0.0006,
     margin=0.006, ground=False)
slab('pathSide', M['jjPath'], [PL.xy(x, y) for x, y in ((21.0, -12.0), (33.0, -12.0), (33.0, -8.0), (21.0, -8.0))], G - 0.003, G + 0.0006,
     margin=0.006, ground=False)

# ------------------------------------------------------------------ the seven tiers, course by course
H = 31.6 / 2
COURSE = 0.6
STEP = 1.38
z = 0.0
for tier in range(7):
    courses = 4 if tier == 0 else 3
    hw = H - tier * STEP
    for c in range(courses):
        inset = c * 0.06                                                                           # each course a little in from the one below
        K.box('granite', -hw + inset, -hw + inset, hw - inset, hw - inset, z - 0.02 if z > 0 else -0.2, z + COURSE)
        z += COURSE
    if tier == 4:                                                                                  # the burial chamber's opening, high in the fifth tier
        K.opening('dark', 0.0, -hw + 0.12, z - 1.75, 1.8, 1.5, 0.0, -1.0, 'rect', 1.2)
        K.opening('top', 0.0, -hw + 0.12, z - 0.27, 2.8, 0.25, 0.0, -1.0, 'rect', 0.15)
TOP = z
K.box('top', -H + 6 * STEP + 0.3, -H + 6 * STEP + 0.3, H - 6 * STEP - 0.3, H - 6 * STEP - 0.3, TOP - 0.05, TOP + 0.08)
for (x, y) in ((-5.0, -5.0), (5.0, -5.0), (5.0, 5.0), (-5.0, 5.0), (0.0, -5.0), (5.0, 0.0), (0.0, 5.0), (-5.0, 0.0)):
    cylinder(f'postHole{x}{y}', M['shadow'], 0.3 * S, 0.02 * S, PL.p(x, y, TOP + 0.08), segs=10)

# ------------------------------------------------------------------ the boulders leaning on the first tier, three a side, one gone
k = 0
for e, (nx, ny) in enumerate(((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0))):
    for j, u in enumerate((-9.0, 0.0, 9.0)):
        if e == 2 and j == 2:
            continue
        x, y = nx * (H + 1.2) - ny * u, ny * (H + 1.2) + nx * u
        turn = math.atan2(nx, -ny)
        rough_stone(f'boulder{k}', M['jjBoulder'], x * (H + 2.4) / (H + 1.2) if nx else x, y * (H + 2.4) / (H + 1.2) if ny else y, -0.4,
                    rng.uniform(3.4, 4.2), rng.uniform(1.6, 2.1), rng.uniform(5.6, 6.4), -0.42, turn, 412 + k)
        k += 1

# ------------------------------------------------------------------ the attendant tomb: a dolmen on its stepped base
DX, DY = 24.0, -3.0
for j in range(3):
    h = 4.2 - j * 1.1
    K.box('granite', DX - h, DY - h, DX + h, DY + h, -0.2 if j == 0 else 0.6 * j - 0.02, 0.6 * (j + 1))
for (ax, ay, w_, d_) in ((-1.25, 0.0, 0.4, 2.6), (1.25, 0.0, 0.4, 2.6), (0.0, 1.25, 2.1, 0.4)):
    K.box('boulder', DX + ax - w_ / 2, DY + ay - d_ / 2, DX + ax + w_ / 2, DY + ay + d_ / 2, 1.8, 3.4)
rough_stone('capstone', M['jjBoulder'], DX, DY, 3.3, 4.2, 3.6, 0.8, 0.0, 0.3, 77)

# ------------------------------------------------------------------ pines and people
PINES = []
for k, (x, y) in enumerate(((-24.0, 10.0), (-20.0, 19.0), (-11.0, 24.0), (-25.0, -4.0), (-26.0, 3.0))):
    if PL.r(x, y) + 2.6 < PL.reach - 0.6:
        h = rng.uniform(10.0, 12.5)
        lean = rng.uniform(-0.8, 0.8)
        tube(f'pineTrunk{k}', M['jjBark'], [PL.p(x, y, 0.0), PL.p(x + lean * 0.5, y, h * 0.5), PL.p(x + lean, y + 0.3, h * 0.85)], 0.32 * S)
        for j in range(9):
            f = rng.uniform(0.7, 0.98)
            a = j * 2.4 + rng.uniform(-0.4, 0.4)
            d = rng.uniform(0.6, 2.6)
            PINES.append((PL.p(x + lean * 0.9 + d * math.cos(a), y + 0.3 + d * math.sin(a), h * f).to_tuple(), rng.uniform(1.1, 1.6) * S, 0.4))
blob_cloud('pines', M['jjPine'], PINES, subdivisions=3)
K.people([(rng.uniform(-2.0, 2.0), rng.uniform(-30.0, -22.0)) for _ in range(3)] + [(rng.uniform(19.0, 27.0), rng.uniform(-12.0, -9.0)) for _ in range(2)],
         PL.people_scale(), seed=412)

K.build({'granite': M['jjGranite'], 'top': M['jjTop'], 'boulder': M['jjBoulder'], 'dark': M['shadow']})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('jiangjun-tomb')
