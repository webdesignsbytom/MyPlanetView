# The island of Gorée, Senegal, in the high-quality look (hq.py, parts.py), laid out in metres: the House of
# Slaves (Maison des Esclaves), standing for the island. Its rose-red rendered walls round the courtyard,
# the back block and the two wings of two storeys under hipped roofs of red tiles; in the courtyard the two
# curving stairs that rise to meet at the upper gallery, its white balustrade; between their feet the
# dark passage running through to the Door of No Return in the back wall, over the rocks and the sea; the
# cells' little doors, the shuttered windows above; the low wall and gate to the street; a baobab, the
# bougainvillea over the walls, people. The island's other houses are left out.
# The ground is one piece with the base (ground_tile): the sea runs out over the edge.
# Run: blender -b --factory-startup -P goree.py -- goree-1024.png 1024 goree.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5305)
PL = Plan(0.079, origin=(-1.5, 1.0))
S = PL.S
M['grWall'] = material('grWall', '#c97a62', 0.85, vary='#bb6d56', vary_scale=24, bump=0.15, bump_scale=200)
M['grTrim'] = material('grTrim', '#efe3cc', 0.7, vary='#e4d7be', vary_scale=20)
M['grTile'] = banded(material('grTile', '#a9553a', 0.75, vary='#994b32', vary_scale=14, bump=0.2, bump_scale=200), 'Z', 1.0 / (0.3 * S), strength=0.3)
M['grWood'] = material('grWood', '#5f4330', 0.75, vary='#523a2a', vary_scale=20)
M['grSand'] = material('grSand', '#d9c39a', 0.92, vary='#ccb58b', vary_scale=24, bump=0.4, bump_scale=300)
M['grPave'] = material('grPave', '#c9b393', 0.9, vary='#bba585', vary_scale=10, bump=0.4, bump_scale=400)
M['grSea'] = material('grSea', '#3d7a8c', 0.08, vary='#478698', vary_scale=5, bump=0.05, bump_scale=30, coat=0.5)
M['grRock'] = material('grRock', '#5b5048', 0.9, vary='#4d433c', vary_scale=10, bump=0.6, bump_scale=120)
M['grBark'] = material('grBark', '#9a8a78', 0.9, vary='#8a7a69', vary_scale=14, bump=0.5, bump_scale=150)
M['grLeaf'] = material('grLeaf', '#6f9a45', 0.85, vary='#628a3b', vary_scale=10, bump=0.3, bump_scale=90)
M['grFlower'] = material('grFlower', '#c2397f', 0.7, vary='#b02f70', vary_scale=8, bump=0.3, bump_scale=90)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def shore_y(x):
    return 13.2 + 0.8 * math.sin(x * 0.21 + 0.5)


def g(x, y):
    """Metres above the sea: the island's sandy lanes level, dropping over the rocks to the sea behind."""
    return 1.4 * smooth((shore_y(x) - y) / 3.0)


def H(x, y):
    return g(x / S + PL.ox, y / S + PL.oy) * S


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if z < 0.05 * S:
        return 2
    if my > shore_y(mx) - 3.2:
        return 3
    if -6.8 < mx < 6.8 and -7.0 < my < 4.0:
        return 1
    return 0


land = ground_tile(H, [M['grSand'], M['grPave'], M['grSea'], M['grRock']], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
Z0 = 1.4

# ------------------------------------------------------------------ the house: the back block and the two wings round the courtyard
BX, BY0, BY1 = 10.5, 4.0, 11.0
WX0, WY0 = 6.6, -7.0
ZF, ZE = 4.1, 8.4                         # the upper floor, the eaves
K.box('wall', -BX, BY0, BX, BY1, Z0 - 0.5, Z0 + ZE)
for sx in (-1, 1):
    K.box('wall', sx * WX0, WY0, sx * BX, BY0 + 0.01, Z0 - 0.5, Z0 + ZE)
OUT = [(-BX, WY0), (-WX0, WY0), (-WX0, BY0), (WX0, BY0), (WX0, WY0), (BX, WY0), (BX, BY1), (-BX, BY1)]
K.band('trim', OUT, Z0 + ZF - 0.15, Z0 + ZF + 0.2, 0.12)
K.band('trim', OUT, Z0 + ZE - 0.35, Z0 + ZE, 0.2)
K.band('trim', OUT, Z0 - 0.5, Z0 + 0.35, 0.1)
K.hip('tile', -BX - 0.5, BY0 - 0.5, BX + 0.5, BY1 + 0.5, Z0 + ZE, 3.2, over=0.0)
for sx in (-1, 1):
    x0, x1 = sorted((sx * (WX0 - 0.5), sx * (BX + 0.5)))
    K.hip('tile', x0, WY0 - 0.5, x1, BY0 + 1.0, Z0 + ZE - 0.02, 2.4, over=0.0)

# ------------------------------------------------------------------ the gallery along the back block's upper floor, its balustrade
GY0 = BY0 - 1.5
K.box('trim', -WX0, GY0, WX0, BY0, Z0 + ZF - 0.3, Z0 + ZF)
for x in [-WX0 + 0.2 + k * 0.62 for k in range(22)]:
    if abs(x) > 1.5:
        K.box('trim', x - 0.07, GY0 + 0.05, x + 0.07, GY0 + 0.2, Z0 + ZF, Z0 + ZF + 1.0)
for x0, x1 in ((-WX0, -1.4), (1.4, WX0)):
    K.box('trim', x0, GY0, x1, GY0 + 0.25, Z0 + ZF + 0.95, Z0 + ZF + 1.15)
for x in (-WX0 + 0.2, -3.4, 3.4, WX0 - 0.2):
    K.box('wood', x - 0.14, GY0 + 0.05, x + 0.14, GY0 + 0.33, Z0 + ZF, Z0 + ZE - 0.6)
K.prism_x('tile', -WX0, WX0, [(GY0 - 0.4, Z0 + ZE - 0.75), (BY0, Z0 + ZE - 0.1), (BY0, Z0 + ZE + 0.15), (GY0 - 0.4, Z0 + ZE - 0.5)])

# ------------------------------------------------------------------ the two stairs, curving up from the courtyard to meet at the gallery
STEPS, RAD, CY = 14, 3.7, -0.9
for sx in (-1, 1):
    cx = sx * 1.4
    for k in range(STEPS):
        a0, a1 = math.pi / 2 * k / STEPS, math.pi / 2 * (k + 1) / STEPS
        am = (a0 + a1) / 2
        x, y = cx + sx * RAD * math.cos(am), CY + RAD * math.sin(am)
        z = Z0 + ZF * (k + 1) / STEPS
        ang = am + math.pi / 2 if sx > 0 else math.pi / 2 - am
        K.turned_box('wall', x, y, 1.35, RAD * (a1 - a0) + 0.06, Z0 - 0.3, z - 0.18, ang)
        K.turned_box('trim', x, y, 1.35, RAD * (a1 - a0) + 0.06, z - 0.18, z, ang)
        ox, oy = cx + sx * (RAD + 0.75) * math.cos(am), CY + (RAD + 0.75) * math.sin(am)
        K.turned_box('wall', ox, oy, 0.2, RAD * (a1 - a0) * 1.2 + 0.08, z - 0.2, z + 0.9, ang)
        K.turned_box('trim', ox, oy, 0.28, RAD * (a1 - a0) * 1.2 + 0.08, z + 0.9, z + 1.05, ang)
K.box('trim', -1.45, CY + RAD - 0.68, 1.45, GY0 + 0.01, Z0 + ZF - 0.3, Z0 + ZF)

# ------------------------------------------------------------------ the passage to the Door of No Return, the cells' doors, the windows
K.opening('trim', 0.0, BY0, Z0 - 0.05, 2.0, 2.9, 0.0, -1.0, 'round', 0.24)
K.opening('shade', 0.0, BY0, Z0, 1.5, 2.6, 0.0, -1.0, 'round', 0.3)
K.opening('shade', 0.0, BY1, Z0, 1.1, 2.0, 0.0, 1.0, 'rect', 0.3)
for x in (-5.2, 5.2):
    K.opening('wood', x, BY0, Z0, 1.0, 1.9, 0.0, -1.0, 'rect', 0.28)
for sx in (-1, 1):
    for y in (-4.8, -0.8):
        K.opening('wood', sx * WX0, y, Z0, 1.0, 1.9, -float(sx), 0.0, 'rect', 0.28)
        K.window(sx * WX0, y, Z0 + ZF + 1.0, 1.1, 1.8, -float(sx), 0.0, shape='rect', frame='trim', glass='wood', bars=True, sill=True)
    for x in (sx * 7.6, sx * 9.6):
        K.window(x, WY0, Z0 + ZF + 1.0, 1.0, 1.8, 0.0, -1.0, shape='rect', frame='trim', glass='wood', bars=True, sill=True)
        K.window(x, WY0, Z0 + 1.2, 0.9, 1.5, 0.0, -1.0, shape='rect', frame='trim', glass='wood', bars=True, sill=True)
    K.window(sx * BX, 7.5, Z0 + ZF + 1.0, 1.1, 1.8, float(sx), 0.0, shape='rect', frame='trim', glass='wood', bars=True, sill=True)
for x in (-4.0, -1.6, 1.6, 4.0):
    K.window(x, BY0, Z0 + ZF + 0.9, 1.0, 2.2, 0.0, -1.0, shape='rect', frame='trim', glass='wood', bars=True, sill=False)

# ------------------------------------------------------------------ the low wall and the gate to the street
for x0, x1 in ((-WX0, -1.6), (1.6, WX0)):
    K.box('wall', x0, WY0 - 0.35, x1, WY0 + 0.05, Z0 - 0.4, Z0 + 1.4)
    K.box('trim', x0, WY0 - 0.45, x1, WY0 + 0.15, Z0 + 1.4, Z0 + 1.6)
for x in (-1.6, 1.6):
    K.box('wall', x - 0.4, WY0 - 0.45, x + 0.4, WY0 + 0.15, Z0 - 0.4, Z0 + 2.6)
    K.box('trim', x - 0.5, WY0 - 0.55, x + 0.5, WY0 + 0.25, Z0 + 2.6, Z0 + 2.85)

# ------------------------------------------------------------------ the baobab: its fat trunk, its bare branches, little crowns
TX, TY = -14.2, -3.0
lathe('baobab', M['grBark'], [(1.9 * S, 0.0), (1.8 * S, 1.5 * S), (1.45 * S, 4.2 * S), (1.0 * S, 5.6 * S), (0.0, 5.7 * S)], PL.p(TX, TY, g(TX, TY) - 0.3), segs=20, smooth=True)
blobs = []
for k in range(7):
    a = 2 * math.pi * k / 7 + 0.4
    z0 = g(TX, TY) + 5.0
    p0 = (TX + 0.5 * math.cos(a), TY + 0.5 * math.sin(a), z0)
    p1 = (TX + 2.6 * math.cos(a), TY + 2.6 * math.sin(a), z0 + 2.0 + 0.5 * (k % 2))
    p2 = (TX + 3.9 * math.cos(a + 0.25), TY + 3.9 * math.sin(a + 0.25), z0 + 3.4 + 0.5 * (k % 3))
    bar(f'baobabBranch{k}', M['grBark'], PL.p(*p0), PL.p(*p1), 0.75 * S)
    bar(f'baobabTwig{k}', M['grBark'], PL.p(*p1), PL.p(*p2), 0.42 * S)
    blobs.append((PL.p(*p2), 1.5 * S, 0.6))
    blobs.append((PL.p((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, p2[2] - 0.2), 1.15 * S, 0.6))
blob_cloud('baobabCrown', M['grLeaf'], blobs, subdivisions=2)

# ------------------------------------------------------------------ bougainvillea over the walls, people
flowers = []
for (x, y, z, r) in ((-BX - 0.3, WY0 + 1.0, 3.2, 1.3), (-BX - 0.4, WY0 + 2.6, 2.0, 1.1), (WX0 + 0.3, WY0 - 0.6, 1.6, 1.0), (-WX0 - 0.2, WY0 - 0.6, 1.9, 1.2),
                     (BX + 0.3, WY0 + 0.8, 2.6, 1.2)):
    flowers.append((PL.p(x, y, Z0 + z), r * S, 0.8))
    flowers.append((PL.p(x + 0.5, y - 0.3, Z0 + z - 0.9), r * 0.8 * S, 0.8))
blob_cloud('bougainvillea', M['grFlower'], flowers, subdivisions=2)
K.people([(rng.uniform(-5.0, 5.0), rng.uniform(-5.5, -2.0), Z0) for _ in range(4)] + [(rng.uniform(-4.5, 4.5), GY0 + 0.6, Z0 + ZF) for _ in range(2)]
         + [(rng.uniform(-8.0, 8.0), rng.uniform(-12.0, -9.0), Z0) for _ in range(3)], PL.people_scale(), seed=5305)

K.build({'wall': M['grWall'], 'trim': M['grTrim'], 'tile': M['grTile'], 'wood': M['grWood'], 'shade': M['shadow'], 'glass': M['glass'], 'door': M['grWood']})

R = Matrix.Rotation(math.radians(-27.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('goree')
