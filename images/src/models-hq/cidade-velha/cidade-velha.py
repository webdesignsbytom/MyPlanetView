# Cidade Velha, Cape Verde, in the high-quality look (hq.py, parts.py), laid out in metres: Ribeira Grande's
# square by the sea standing for the old town. The Pelourinho, the white marble pillory of 1520 on its
# stepped octagonal base, its twisted shaft crowned with Manueline points; the little church of Nossa
# Senhora do Rosário behind, whitewashed with its bell gable and tiled roof; two of Rua Banana's stone
# houses under thatch; the cobbled square, the dark pebble beach and the Atlantic in front, palms, people.
# The ground is one piece with the base (ground_tile): the sea runs out over the edge.
# Run: blender -b --factory-startup -P cidade-velha.py -- cidade-velha-1024.png 1024 cidade-velha.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5408)
PL = Plan(0.074, origin=(0.0, 3.0))
S = PL.S
M['cvMarble'] = material('cvMarble', '#efebe3', 0.45, vary='#e4dfd5', vary_scale=10, bump=0.1, bump_scale=200)
M['cvWhite'] = material('cvWhite', '#f1ede4', 0.85, vary='#e7e2d8', vary_scale=9, bump=0.2, bump_scale=160)
M['cvTrim'] = material('cvTrim', '#8a7a64', 0.8, vary='#7d6e59', vary_scale=10)
M['cvTile'] = banded(material('cvTile', '#b4593a', 0.75, vary='#a44f33', vary_scale=9, bump=0.3, bump_scale=140), 'X', 1.0 / (0.3 * S), strength=0.35)
M['cvStone'] = masonry('cvStone', '#7d746a', '#5d564e', scale=40, rough=0.9, vary='#70675d')
M['cvThatch'] = banded(material('cvThatch', '#a98f5e', 0.95, vary='#987f51', vary_scale=10, bump=0.6, bump_scale=120), 'Z', 1.0 / (0.22 * S), strength=0.3)
M['cvCobbles'] = masonry('cvCobbles', '#a59a8a', '#80766a', scale=120, rough=0.9, vary='#988d7d')
M['cvEarth'] = material('cvEarth', '#a98d6c', 0.93, vary='#9b8060', vary_scale=18, bump=0.45, bump_scale=300)
M['cvPebbles'] = material('cvPebbles', '#4e4a46', 0.9, vary='#5d5852', vary_scale=60, bump=0.7, bump_scale=500)
M['cvSea'] = material('cvSea', '#2b7f97', 0.08, vary='#3790a7', vary_scale=5, bump=0.05, bump_scale=30, coat=0.5)
M['cvLeaf'] = material('cvLeaf', '#5b8c3b', 0.85, vary='#517f35', vary_scale=10)
M['trunk'] = material('cvTrunk', '#8b7357', 0.9)
Z0 = 0.06
SEA = 0.0                       # the sea's level above the turf
SHORE = -13.0                   # where the pebbles meet the water


def gh(mx, my):
    """The ground in metres: the square, the beach going down to the water."""
    if my > SHORE + 4.0:
        return Z0
    return max(SEA, Z0 - 0.5 * (SHORE + 4.0 - my) / 4.0)


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if my < SHORE + 4.0 and z < (SEA + 0.02) * S:
        return 3
    if my < SHORE + 4.0:
        return 2
    if -11.0 < mx < 11.0 and my < 7.5:
        return 0
    return 1


land = ground_tile(lambda x, y: gh(x / S + PL.ox, y / S + PL.oy) * S, [M['cvCobbles'], M['cvEarth'], M['cvPebbles'], M['cvSea']], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the Pelourinho: the steps, the twisted shaft, the Manueline crown
PX, PY, F = 1.5, -4.5, 1.4                 # where it stands, and how much larger than life it is drawn
for k, r in enumerate((2.3, 1.85, 1.4, 0.95)):
    lathe(f'pillorStep{k}', M['cvMarble'], [(r * F * S, 0.0), (r * F * S, 0.32 * F * S), (0.0, 0.32 * F * S)], PL.p(PX, PY, Z0 - 0.1 + 0.32 * F * k), segs=8)
ZS = Z0 - 0.1 + 1.28 * F
lathe('pillorFoot', M['cvMarble'], [(0.55 * F * S, 0.0), (0.5 * F * S, 0.3 * F * S), (0.34 * F * S, 0.45 * F * S), (0.0, 0.45 * F * S)], PL.p(PX, PY, ZS), segs=16, smooth=True)
cylinder('pillorShaft', M['cvMarble'], 0.3 * F * S, 4.4 * F * S, PL.p(PX, PY, ZS + 0.4 * F), segs=16)
for j in range(4):
    pts = []
    for t in range(29):
        a = 2 * math.pi * j / 4 + t * 0.42
        pts.append(PL.p(PX + 0.31 * F * math.cos(a), PY + 0.31 * F * math.sin(a), ZS + (0.45 + 4.3 * t / 28) * F))
    for i, (p0, p1) in enumerate(zip(pts, pts[1:])):
        bar(f'pillorTwist{j}_{i}', M['cvMarble'], p0, p1, 0.1 * F * S)
ZC = ZS + 4.8 * F
lathe('pillorCapital', M['cvMarble'], [(0.36 * F * S, 0.0), (0.62 * F * S, 0.35 * F * S), (0.62 * F * S, 0.55 * F * S), (0.0, 0.55 * F * S)], PL.p(PX, PY, ZC), segs=16, smooth=True)
for k in range(8):
    a = 2 * math.pi * k / 8
    p = PL.p(PX + 0.5 * F * math.cos(a), PY + 0.5 * F * math.sin(a), ZC + 0.55 * F)
    lathe(f'pillorPoint{k}', M['cvMarble'], [(0.09 * F * S, 0.0), (0.0, 0.55 * F * S)], p, segs=6)
lathe('pillorCrown', M['cvMarble'], [(0.3 * F * S, 0.0), (0.22 * F * S, 0.6 * F * S), (0.0, 1.1 * F * S)], PL.p(PX, PY, ZC + 0.55 * F), segs=12, smooth=True)

# ------------------------------------------------------------------ Nossa Senhora do Rosário: the nave, the bell gable, the porch
CX0, CX1, CY0, CY1 = -4.5, 4.5, 8.5, 22.0
ZW = Z0 + 6.0
K.box('white', CX0, CY0, CX1, CY1, Z0 - 0.3, ZW)
K.prism_y('white', CY0, CY0 + 0.6, [(CX0, ZW), (CX1, ZW), (0.0, ZW + 3.2)])
K.prism_y('tile', CY0 + 0.3, CY1 + 0.4, [(CX0 - 0.5, ZW - 0.2), (CX1 + 0.5, ZW - 0.2), (0.0, ZW + 3.1)])
K.box('trim', CX0 - 0.15, CY0 - 0.15, CX0 + 0.5, CY0 + 0.5, Z0 - 0.3, ZW + 0.1)
K.box('trim', CX1 - 0.5, CY0 - 0.15, CX1 + 0.15, CY0 + 0.5, Z0 - 0.3, ZW + 0.1)
K.opening('door', 0.0, CY0, Z0, 1.8, 3.0, 0.0, -1.0, 'round', 0.4)
K.box('trim', -1.25, CY0 - 0.12, 1.25, CY0, Z0, Z0 + 0.25)
K.opening('shade', 0.0, CY0, Z0 + 4.6, 0.8, 1.0, 0.0, -1.0, 'round', 0.3)
for y in (CY0 + 4.0, CY0 + 9.0):
    K.opening('shade', CX0, y, Z0 + 3.0, 0.9, 1.6, -1.0, 0.0, 'round', 0.3)
    K.opening('shade', CX1, y, Z0 + 3.0, 0.9, 1.6, 1.0, 0.0, 'round', 0.3)
# the bell gable beside the front, its two bells in their arches
BX = CX1 + 1.6
K.box('white', BX - 1.6, CY0 + 0.5, BX + 1.6, CY0 + 1.5, Z0 - 0.3, Z0 + 8.2)
K.prism_y('white', CY0 + 0.5, CY0 + 1.5, [(BX - 1.6, Z0 + 8.2), (BX + 1.6, Z0 + 8.2), (BX, Z0 + 9.4)])
for k, bx in enumerate((BX - 0.75, BX + 0.75)):
    K.opening('shade', bx, CY0 + 0.5, Z0 + 6.2, 0.9, 1.6, 0.0, -1.0, 'round', 1.0)
    lathe(f'bell{k}', M['bronze'], [(0.32 * S, 0.0), (0.26 * S, 0.3 * S), (0.16 * S, 0.65 * S), (0.0, 0.7 * S)], PL.p(bx, CY0 + 0.6, Z0 + 6.4), segs=12, smooth=True)
cylinder('gableCross', M['cvTrim'], 0.08 * S, 1.0 * S, PL.p(0.0, CY0 + 0.3, ZW + 3.2), segs=6)
K.box('trim', -0.35, CY0 + 0.2, 0.35, CY0 + 0.4, ZW + 3.75, ZW + 3.9)

# ------------------------------------------------------------------ Rua Banana: two stone houses under thatch, a dry-stone wall
for k, (hx, hy, w, d) in enumerate(((-12.0, 1.0, 5.0, 4.2), (-12.4, 7.2, 5.4, 4.4))):
    K.box('stone', hx - w / 2, hy - d / 2, hx + w / 2, hy + d / 2, Z0 - 0.3, Z0 + 2.6)
    K.hip('thatch', hx - w / 2, hy - d / 2, hx + w / 2, hy + d / 2, Z0 + 2.6, 2.6, over=0.5)
    K.opening('door', hx + w / 2, hy, Z0, 0.9, 1.9, 1.0, 0.0, 'rect', 0.3)
    K.opening('shade', hx + w / 2, hy - 1.4, Z0 + 1.0, 0.6, 0.7, 1.0, 0.0, 'rect', 0.3)
for k in range(9):
    x = -9.5 + k * 1.1
    K.turned_box('stone', x, 11.4, 1.15, 0.6, Z0 - 0.2, Z0 + 0.9 + 0.15 * math.sin(k * 1.7), 0.0)

# ------------------------------------------------------------------ boats on the pebbles, palms, people
for k, (bx, by, a) in enumerate(((-6.0, -11.0, 0.3), (6.5, -10.6, -0.2))):
    hull = [(-2.0, 0.0), (-1.2, -0.7), (1.4, -0.7), (2.2, 0.0), (1.4, 0.7), (-1.2, 0.7)]
    pts = [(bx + x * math.cos(a) - y * math.sin(a), by + x * math.sin(a) + y * math.cos(a)) for x, y in hull]
    K.solid('boat' if k == 0 else 'boat2', pts, gh(bx, by) - 0.1, gh(bx, by) + 0.6)
for k, (x, y, h) in enumerate(((9.5, -4.0, 9.0), (12.0, 2.5, 10.0), (8.0, 13.5, 8.5), (-8.0, -7.0, 8.0))):
    K.palm(x, y, h, Z0, name=f'palm{k}')
K.people([(-2.5, -5.5, Z0), (4.6, -2.5, Z0), (-0.5, -8.0, Z0), (-1.0, 6.0, Z0), (-8.5, 3.0, Z0), (4.0, -9.5, gh(4.0, -9.5))], PL.people_scale() * 0.75, seed=5408)
K.build({'white': M['cvWhite'], 'trim': M['cvTrim'], 'tile': M['cvTile'], 'stone': M['cvStone'], 'thatch': M['cvThatch'], 'door': M['door'],
         'shade': M['shadow'], 'glass': M['shadow'], 'palm': M['cvLeaf'], 'boat': M['cvTile'], 'boat2': M['cvWhite']})

# turned so the pillory, the church's front and the houses face the camera
R = Matrix.Rotation(math.radians(-16.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('cidade-velha')
