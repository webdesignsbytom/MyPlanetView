# Koh Ker in the high-quality look (hq.py, parts.py), laid out in metres: Prasat Thom, the great pyramid temple
# of the tenth-century Khmer capital in the forest of northern Cambodia, 62 metres square and 36 high. Its
# seven tiers of laterite, each with its sandstone cornice, mossy and darker where the rain runs; the long
# stair straight up the middle of its front to the platform on top and the base of the lost sanctuary; young
# trees and ferns growing on its ledges; the stretch of laterite enclosure wall before it with its gate, the
# path, the jungle all round, and people.
# Run: blender -b --factory-startup -P koh-ker.py -- koh-ker-1024.png 1024 koh-ker.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='grass')
rng = random.Random(928)
PL = Plan(0.03, origin=(0.0, -2.0))
S = PL.S
M['kkLaterite'] = cavity(ashlar('kkLaterite', '#8a5a42', '#775240', '#7c6a46', 2.8, 0.85, S, rough=0.95), 0.04, 0.35)
M['kkSand'] = cavity(material('kkSand', '#a09482', 0.85, vary='#6f7a52', vary_scale=6, bump=0.35, bump_scale=200), 0.03, 0.4)
M['kkStep'] = cavity(material('kkStep', '#8d6650', 0.9, vary='#64704a', vary_scale=5, bump=0.4, bump_scale=200), 0.03, 0.4)
M['kkPath'] = material('kkPath', '#b59c7c', 0.95, vary='#a58c6c', vary_scale=60, bump=0.4, bump_scale=600)
M['kkLeaf'] = material('kkLeaf', '#356f30', 0.8, vary='#2c5f28', vary_scale=14, bump=0.4, bump_scale=90)
M['kkLeafLight'] = material('kkLeafLight', '#4f8f3c', 0.8, vary='#447d33', vary_scale=14, bump=0.4, bump_scale=90)
M['kkFloor'] = material('kkFloor', '#5d7a3c', 0.95, vary='#4e6a32', vary_scale=10, bump=0.4, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['kkFloor']
BEFORE = set(bpy.data.objects)
K = Kit(PL)

H0 = 31.0                                                                                          # the pyramid's half width at its foot
TIER = 36.0 / 7
STEP = 3.6

# ------------------------------------------------------------------ the seven tiers, each with its cornice
for k in range(7):
    hw = H0 - STEP * k
    z0, z1 = TIER * k, TIER * (k + 1)
    K.box('laterite', -hw, -hw, hw, hw, z0 - (0.2 if k == 0 else 0.05), z1 - 0.6)
    K.band('sand', [(-hw, -hw), (hw, -hw), (hw, hw), (-hw, hw)], z1 - 0.65, z1 - 0.3, 0.3)
    K.box('sand', -hw + 0.05, -hw + 0.05, hw - 0.05, hw - 0.05, z1 - 0.65, z1)
    K.band('laterite', [(-hw, -hw), (hw, -hw), (hw, hw), (-hw, hw)], z0 + 0.5, z0 + 1.0, 0.18)       # the moulding at its foot
TOP = 36.0
HT = H0 - STEP * 7
K.box('sand', -4.2, -4.2, 4.2, 4.2, TOP - 0.05, TOP + 1.4)                                           # the lost sanctuary's base
K.band('sand', [(-4.2, -4.2), (4.2, -4.2), (4.2, 4.2), (-4.2, 4.2)], TOP + 1.0, TOP + 1.4, 0.3)
K.box('sand', -1.4, -1.4, 1.4, 1.4, TOP + 1.35, TOP + 2.2)

# ------------------------------------------------------------------ the stair straight up the front, its side walls
Y0, Y1 = -H0 - 4.4, -HT - 4.4                                                        # run over each tier's edge
N = 64
prof = [(Y0, -0.2)]
for j in range(N):
    y, z = Y0 + (Y1 - Y0) * j / N, TOP * j / N
    prof += [(y, z), (y + (Y1 - Y0) / N, z)]
prof += [(-HT + 0.5, TOP), (-HT + 0.5, -0.2)]
prof = [p for k, p in enumerate(prof) if k == 0 or p != prof[k - 1]]
K.prism_x('step', -3.4, 3.4, prof)
for sx in (-1, 1):
    x0, x1 = sorted((sx * 3.35, sx * 4.3))
    K.prism_x('laterite', x0, x1, [(Y0 - 0.3, -0.2), (-HT + 0.5, -0.2), (-HT + 0.5, TOP + 0.6), (Y1 - 0.3, TOP + 0.6), (Y0 - 0.3, 1.0)])

# ------------------------------------------------------------------ young trees and ferns on the ledges
SAPLINGS, FERNS = [], []
for k in range(7):
    hw = H0 - STEP * k
    z1 = TIER * (k + 1)
    for _ in range(9 - k):
        e = rng.randrange(4)
        u = rng.uniform(-hw + 1.0, hw - 1.0)
        if e == 0 and abs(u) < 6.0:
            continue
        d = hw + 1.6 if k < 6 else hw - 1.5
        x, y = ((u, -d), (d, u), (-u, d), (-d, -u))[e]
        if k < 6 and rng.random() < 0.45:
            tube(f'sapling{k}{len(SAPLINGS)}', M['trunk'], [PL.p(x, y, z1), PL.p(x + 0.2, y, z1 + 1.8)], 0.12 * S)
            SAPLINGS.append((PL.p(x + 0.2, y, z1 + 2.3).to_tuple(), rng.uniform(0.8, 1.3) * S, 0.8))
        else:
            FERNS.append((PL.p(x, y, z1 + 0.2).to_tuple(), rng.uniform(0.5, 0.9) * S, 0.55))
blob_cloud('saplings', M['kkLeafLight'], SAPLINGS, subdivisions=2)
blob_cloud('ferns', M['kkLeaf'], FERNS, subdivisions=2)

# ------------------------------------------------------------------ the enclosure wall before it, its gate, the path
WY = -H0 - 9.0
for (x0, x1) in ((-30.0, -4.5), (4.5, 30.0)):
    K.box('laterite', x0, WY - 0.8, x1, WY + 0.8, -0.2, 2.6)
    K.box('sand', x0 - 0.1, WY - 0.95, x1 + 0.1, WY + 0.95, 2.55, 2.9)
for sx in (-1, 1):
    K.box('laterite', sx * 4.5 - 1.2, WY - 2.2, sx * 4.5 + 1.2, WY + 2.2, -0.2, 4.4)
    K.box('sand', sx * 4.5 - 1.4, WY - 2.4, sx * 4.5 + 1.4, WY + 2.4, 4.35, 4.9)
slab('path', M['kkPath'], [PL.xy(x, y) for x, y in ((-3.0, -52.0), (3.0, -52.0), (3.0, Y0), (-3.0, Y0))], G - 0.003, G + 0.0008, margin=0.006, ground=False)

# ------------------------------------------------------------------ the jungle all round
CROWNS = []
for k in range(260):
    a = rng.uniform(0.0, 6.283)
    r = rng.uniform(36.0, PL.reach - 5.0)
    x, y = r * math.cos(a), -2.0 + r * math.sin(a)
    if max(abs(x), abs(y)) < H0 + 4.0 or (abs(x) < 13.0 and y < -30.0) or (abs(y - WY) < 2.0):
        continue
    h = rng.uniform(9.0, 16.0)
    if k % 3 == 0:
        tube(f'jungleTrunk{k}', M['trunk'], [PL.p(x, y, 0.0), PL.p(x, y, h * 0.7)], 0.35 * S)
    for j in range(3):
        CROWNS.append((PL.p(x + rng.uniform(-1.5, 1.5), y + rng.uniform(-1.5, 1.5), h - j * 1.6).to_tuple(), rng.uniform(1.8, 2.8) * S, 0.8))
blob_cloud('jungle', M['kkLeaf'], CROWNS, subdivisions=2)
K.people([(rng.uniform(-2.4, 2.4), rng.uniform(-50.0, -42.0)) for _ in range(3)] + [(rng.uniform(-2.0, 2.0), -H0 - 1.5, 3.0)], PL.people_scale(), seed=928)

K.build({'laterite': M['kkLaterite'], 'sand': M['kkSand'], 'step': M['kkStep']})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('koh-ker')
