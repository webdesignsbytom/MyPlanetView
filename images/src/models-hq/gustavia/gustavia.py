# Gustavia in the high-quality look (hq.py, parts.py), laid out in metres: a small corner of St
# Barthélemy's harbour town from its Swedish years. On the terrace above the street stands the
# Swedish clock tower, its rubble-stone shaft with pale quoins and an arched doorway, the white board
# belfry with louvred openings and a clock on its faces, under a dark pyramid roof; beside it an old
# stone storehouse. Down on the quay, the long stone Wall House with its rows of shuttered windows,
# and a few little timber Creole houses with verandas, all under grey or dark roofs. A grassy bank
# with steps up to the tower, the white lighthouse on the terrace behind, palms and trees, and in
# front the stone quay with its bollards and a strip of the harbour with yachts moored stern-to and
# one at anchor. Strollers on the quay.
# The ground is one piece with the base, the water and the land cut straight at its edge.
# Run: blender -b --factory-startup -P gustavia.py -- gustavia-1024.png 1024 gustavia.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.045, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1785)

M['gvWater'] = material('gvWater', '#2f9ec0', 0.05, vary='#43b0cc', vary_scale=3, coat=0.7, bump=0.08, bump_scale=40)
M['gvPave'] = material('gvPave', '#cfc9bd', 0.9, vary='#c2bcaf', vary_scale=30, bump=0.2, bump_scale=300)
M['gvGrass'] = material('gvGrass', '#6ea548', 0.95, vary='#7db356', vary_scale=10, bump=0.3, bump_scale=200)
M['gvQuay'] = masonry('gvQuay', '#a49d90', '#8a8377', scale=1.0 / (0.9 * S), vary='#b1aa9d')
M['gvRubble'] = material('gvRubble', '#7a766e', 0.9, vary='#9a958b', vary_scale=90, bump=0.7, bump_scale=260)
M['gvStone'] = material('gvStone', '#a29888', 0.9, vary='#b6ad9e', vary_scale=60, bump=0.5, bump_scale=220)
M['gvQuoin'] = material('gvQuoin', '#e4ded2', 0.85, vary='#d8d1c3', vary_scale=40)
M['gvWhite'] = material('gvWhite', '#f4f2ec', 0.8)
M['gvBoardW'] = boarded(material('gvBoardW', '#f3f1ea', 0.8, vary='#e9e6dd', vary_scale=20), 0.22 * S, strength=0.25, gap=0.2)
M['gvBoardY'] = boarded(material('gvBoardY', '#f0dfa4', 0.8, vary='#e6d494', vary_scale=20), 0.22 * S, strength=0.25, gap=0.2)
M['gvBoardB'] = boarded(material('gvBoardB', '#bcd5e3', 0.8, vary='#aecad9', vary_scale=20), 0.22 * S, strength=0.25, gap=0.2)
M['gvRoofDark'] = banded(material('gvRoofDark', '#4a4e54', 0.7, vary='#43474d', vary_scale=30), 'Z', 14.0, 0.25)
M['gvRoofSlate'] = banded(material('gvRoofSlate', '#6b7179', 0.7, vary='#626870', vary_scale=30), 'Z', 14.0, 0.25)
M['gvShutG'] = material('gvShutG', '#3f6b52', 0.6)
M['gvShutB'] = material('gvShutB', '#3d6690', 0.6)
M['gvShade'] = material('gvShade', '#2f2c2a', 0.9)
M['gvGlass'] = material('gvGlass', '#3c4a57', 0.2, coat=0.5)
M['gvDoor'] = material('gvDoor', '#5b4636', 0.7)
M['gvIron'] = material('gvIron', '#3a3d42', 0.5, metallic=0.5)
M['gvHull'] = material('gvHull', '#f7f7f4', 0.3, coat=0.6)
M['gvDeck'] = material('gvDeck', '#c8a878', 0.7, vary='#b99a6b', vary_scale=60)
M['gvCover'] = material('gvCover', '#2f4f7a', 0.7)
M['gvLeaf'] = material('gvLeaf', '#4d8a3a', 0.85, vary='#5c9a45', vary_scale=12, bump=0.5, bump_scale=120)
M['gvPalm'] = material('gvPalm', '#5f9a3c', 0.8, vary='#6ea846', vary_scale=10, bump=0.3, bump_scale=120)
M['gvLantern'] = material('gvLantern', '#d9e6ea', 0.1, coat=0.8, emission=('#fff3c4', 0.4))

WATER = -1.2
QY = -14.0                    # the quay's edge
TZ = 3.0                      # the terrace above the street


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def ground(X, Y):
    if Y < QY:
        return WATER
    return TZ * sst(3.0, 8.5, Y) + 1.5 * sst(18.0, 30.0, Y)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y < QY - 0.3:
        return 0
    if Y < 3.0:
        return 1
    return 2


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, [M['gvWater'], M['gvPave'], M['gvGrass']], pick, rings=340, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
MATS = {'quay': M['gvQuay'], 'rubble': M['gvRubble'], 'stone': M['gvStone'], 'quoin': M['gvQuoin'], 'trim': M['gvWhite'], 'boardW': M['gvBoardW'],
        'boardY': M['gvBoardY'], 'boardB': M['gvBoardB'], 'roofDark': M['gvRoofDark'], 'roofSlate': M['gvRoofSlate'], 'shutG': M['gvShutG'],
        'shutB': M['gvShutB'], 'shade': M['gvShade'], 'glass': M['gvGlass'], 'door': M['gvDoor'], 'iron': M['gvIron'], 'hull': M['gvHull'],
        'deck': M['gvDeck'], 'cover': M['gvCover'], 'pave': M['gvPave'], 'palm': M['gvPalm'], 'clockFace': M['gvWhite'], 'clockHand': M['gvIron']}


def quoins(kit, x0, y0, x1, y1, z0, z1, step=0.75):
    """Pale dressed stones up a stone building's corners, long and short by turns."""
    for (cx, cy, sx, sy) in ((x0, y0, 1.0, 1.0), (x1, y0, -1.0, 1.0), (x0, y1, 1.0, -1.0), (x1, y1, -1.0, -1.0)):
        z = z0
        k = 0
        while z < z1 - 0.1:
            top = min(z + step, z1)
            long_x, long_y = 0.9 - 0.45 * (k % 2), 0.45 + 0.45 * (k % 2)
            kit.box('quoin', cx - sx * 0.06, cy - sy * 0.06, cx + sx * long_x, cy + sy * long_y, z + 0.03, top - 0.03)
            z = top
            k += 1


def veranda(x0, x1, y, depth, z, roof):
    """A front veranda: a plank floor, slim white posts and a lean-to roof."""
    K.box('deck', x0, y - depth, x1, y, -0.2, 0.35)
    n = max(2, int((x1 - x0) / 2.2) + 1)
    for k in range(n):
        px = x0 + 0.2 + (x1 - x0 - 0.4) * k / (n - 1)
        K.box('trim', px - 0.09, y - depth + 0.1, px + 0.09, y - depth + 0.28, 0.35, z - 0.45)
    K.box('trim', x0, y - depth + 0.05, x1, y - depth + 0.33, 0.95, 1.05)              # the rail
    K.prism_x(roof, x0 - 0.2, x1 + 0.2, [(y - depth - 0.35, z - 0.55), (y + 0.05, z + 0.25), (y + 0.05, z + 0.4), (y - depth - 0.35, z - 0.4)])


# ------------------------------------------------------------------ the quay, its bollards and the steps up the bank
K.clipped('quay', [(-60.0, QY - 0.5), (60.0, QY - 0.5), (60.0, QY + 0.1), (-60.0, QY + 0.1)], WATER - 0.3, 0.12)
for x in range(-26, 28, 6):
    cylinder(f'bollard{x}', M['gvIron'], 0.22 * S, 0.75 * S, PL.p(x + 0.5, QY + 0.7, -0.1), segs=14, r2=0.17 * S)
for k in range(6):
    K.box('pave', -3.5, 3.0 + 0.95 * k, -0.5, 3.0 + 0.95 * (k + 1), -0.3, TZ * (k + 1) / 6.0)

# ------------------------------------------------------------------ the houses on the quay
K.house(-24.0, -4.0, -17.0, 1.5, 4.0, 'boardW', roof='roofDark', trim='trim', roof_kind='hip', shutters='shutG', door='door')
veranda(-24.0, -17.0, -4.0, 1.8, 3.5, 'roofDark')
K.house(-15.0, -4.5, -9.0, 1.0, 6.8, 'boardY', roof='roofSlate', trim='trim', roof_kind='hip', shutters='shutB', door='door', storey=3.0)
K.house(-7.0, -4.0, -1.5, 1.5, 4.0, 'boardB', roof='roofDark', trim='trim', roof_kind='hip', shutters='shutG', door='door')
veranda(-7.0, -1.5, -4.0, 1.8, 3.5, 'roofDark')
K.house(4.0, -4.5, 20.0, 2.0, 7.2, 'stone', roof='roofSlate', trim='trim', roof_kind='hip', shutters='shutG', door='door', storey=3.0)   # the Wall House
quoins(K, 4.0, -4.5, 20.0, 2.0, 0.6, 6.75)

# ------------------------------------------------------------------ on the terrace: the clock tower and the old storehouse (built low, lifted)
UP = set(bpy.data.objects)
K2 = Kit(PL)
CX, CY = -2.0, 12.5
K2.box('rubble', CX - 2.1, CY - 2.1, CX + 2.1, CY + 2.1, -0.4, 7.5)
quoins(K2, CX - 2.1, CY - 2.1, CX + 2.1, CY + 2.1, -0.2, 7.3)
K2.opening('shade', CX, CY - 2.1, 0.0, 1.4, 2.7, 0.0, -1.0, 'round', 0.4)
K2.relief('quoin', CX, CY - 2.1, 0.0, -1.0, -0.05, 0.12, [(-1.05, 0.0), (-0.75, 0.0), (-0.75, 2.0), (-0.55, 2.55), (0.0, 2.78), (0.55, 2.55), (0.75, 2.0),
                                                             (0.75, 0.0), (1.05, 0.0), (1.05, 2.1), (0.75, 2.8), (0.0, 3.08), (-0.75, 2.8), (-1.05, 2.1)])
for (x, y, nx, ny) in ((CX, CY - 2.1, 0.0, -1.0), (CX - 2.1, CY, -1.0, 0.0)):
    K2.opening('shade', x, y, 4.4, 0.6, 1.0, nx, ny, 'rect', 0.3)
K2.band('trim', [(CX - 2.1, CY - 2.1), (CX + 2.1, CY - 2.1), (CX + 2.1, CY + 2.1), (CX - 2.1, CY + 2.1)], 7.2, 7.7, 0.22)
K2.box('belfry', CX - 1.8, CY - 1.8, CX + 1.8, CY + 1.8, 7.6, 11.6)
for (sx, sy) in ((-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0)):                      # its corner posts
    K2.box('trim', CX + sx * 1.86, CY + sy * 1.86, CX + sx * 1.56, CY + sy * 1.56, 7.6, 11.6)
K2.band('trim', [(CX - 1.8, CY - 1.8), (CX + 1.8, CY - 1.8), (CX + 1.8, CY + 1.8), (CX - 1.8, CY + 1.8)], 11.3, 11.6, 0.12)
for (x, y, nx, ny) in ((CX, CY - 1.8, 0.0, -1.0), (CX - 1.8, CY, -1.0, 0.0)):
    K2.opening('shade', x, y, 7.9, 1.3, 1.5, nx, ny, 'round', 0.25)
    for k in range(4):                                                                     # the louvres
        K2.relief('trim', x, y, nx, ny, -0.3, -0.05, [(-0.62, 8.05 + 0.32 * k), (0.62, 8.05 + 0.32 * k), (0.62, 8.15 + 0.32 * k), (-0.62, 8.15 + 0.32 * k)])
    K2.relief('clockFace', x, y, nx, ny, -0.05, 0.12, [(0.62 * math.cos(2 * math.pi * j / 20), 10.35 + 0.62 * math.sin(2 * math.pi * j / 20)) for j in range(20)])
    K2.relief('clockHand', x, y, nx, ny, -0.05, 0.17, [(-0.04, 10.3), (0.04, 10.3), (0.04, 10.8), (-0.04, 10.8)])
    K2.relief('clockHand', x, y, nx, ny, -0.05, 0.17, [(-0.04, 10.31), (0.42, 10.31), (0.42, 10.39), (-0.04, 10.39)])
K2.hip('roofDark', CX - 1.8, CY - 1.8, CX + 1.8, CY + 1.8, 11.55, 2.4, over=0.35)
K2.box('iron', CX - 0.05, CY - 0.05, CX + 0.05, CY + 0.05, 13.8, 14.9)
K2.blob('iron', CX, CY, 14.4, 0.16, 1.0)
K2.house(-20.0, 10.0, -12.0, 15.0, 4.6, 'stone', roof='roofDark', trim='trim', roof_kind='hip', shutters='shutB', door='door')   # the storehouse
quoins(K2, -20.0, 10.0, -12.0, 15.0, 0.6, 4.15)
K2.build(dict(MATS, belfry=M['gvBoardW']), name='up')
LIFT = Matrix.Translation((0.0, 0.0, TZ * S))
for ob in set(bpy.data.objects) - UP:
    ob.matrix_world = LIFT @ ob.matrix_world

# ------------------------------------------------------------------ the lighthouse on the terrace behind
LX, LY = 17.0, 16.5
lathe('lighthouse', M['gvWhite'], [(1.5 * S, 0.0), (1.25 * S, 7.0 * S), (0.0, 7.0 * S)], PL.p(LX, LY, TZ - 0.3), segs=28)
lathe('lighthouseGallery', M['gvIron'], [(1.6 * S, 0.0), (1.6 * S, 0.25 * S), (0.0, 0.25 * S)], PL.p(LX, LY, TZ + 6.9), segs=28)
lathe('lighthouseLantern', M['gvLantern'], [(0.8 * S, 0.0), (0.8 * S, 1.3 * S), (0.0, 1.3 * S)], PL.p(LX, LY, TZ + 7.1), segs=20)
lathe('lighthouseCap', M['gvIron'], [(1.0 * S, 0.0), (0.0, 0.9 * S)], PL.p(LX, LY, TZ + 8.4), segs=20)
K.opening('shade', LX, LY - 1.42, TZ, 0.8, 1.9, 0.0, -1.0, 'round', 0.2)


# ------------------------------------------------------------------ yachts in the harbour


def yacht(x, y, a, L, mast, name):
    """A yacht: its white hull and teak deck, the cabin, a mast with the sail furled on the boom under its cover."""
    c, s = math.cos(a), math.sin(a)
    w = L * 0.27

    def P(u, v):
        return (x + c * u - s * v, y + s * u + c * v)

    shape = ((-0.5, -0.4), (-0.1, -0.5), (0.25, -0.38), (0.5, 0.0), (0.25, 0.38), (-0.1, 0.5), (-0.5, 0.4))
    K.solid('hull', [P(u * L, v * w) for u, v in shape], WATER - 0.5, WATER + 1.1)
    K.solid('deck', [P(u * L * 0.92, v * w * 0.88) for u, v in shape], WATER + 1.1, WATER + 1.17)
    cu, cv = P(-0.12 * L, 0.0)
    K.turned_box('hull', cu, cv, 0.34 * L, 0.5 * w, WATER + 1.1, WATER + 1.85, a)
    mx, my = P(0.06 * L, 0.0)
    bar(f'{name}Mast', M['gvIron'], PL.p(mx, my, WATER + 1.1), PL.p(mx, my, WATER + 1.1 + mast), 0.13 * S)
    bx, by = P(-0.3 * L, 0.0)
    bar(f'{name}Sail', M['gvCover'], PL.p(mx, my, WATER + 2.45), PL.p(bx, by, WATER + 2.35), 0.32 * S)


def motor_yacht(x, y, a, L):
    c, s = math.cos(a), math.sin(a)
    w = L * 0.32

    def P(u, v):
        return (x + c * u - s * v, y + s * u + c * v)

    shape = ((-0.5, -0.45), (0.1, -0.5), (0.32, -0.36), (0.5, 0.0), (0.32, 0.36), (0.1, 0.5), (-0.5, 0.45))
    K.solid('hull', [P(u * L, v * w) for u, v in shape], WATER - 0.5, WATER + 1.4)
    cu, cv = P(-0.08 * L, 0.0)
    K.turned_box('hull', cu, cv, 0.5 * L, 0.72 * w, WATER + 1.4, WATER + 2.6, a)
    K.turned_box('glass', cu, cv, 0.46 * L, 0.74 * w, WATER + 1.85, WATER + 2.3, a)
    du, dv = P(-0.12 * L, 0.0)
    K.turned_box('hull', du, dv, 0.3 * L, 0.6 * w, WATER + 2.6, WATER + 3.4, a)
    K.turned_box('glass', du, dv, 0.26 * L, 0.62 * w, WATER + 2.8, WATER + 3.15, a)


yacht(-16.0, -21.0, -math.pi / 2, 12.0, 15.0, 'yachtA')
yacht(-7.0, -21.2, -math.pi / 2, 13.0, 16.5, 'yachtB')
motor_yacht(2.0, -20.5, -math.pi / 2, 11.0)
yacht(13.0, -22.0, math.radians(200.0), 12.0, 15.5, 'yachtC')

# ------------------------------------------------------------------ palms, trees, people
for k, (x, y, h) in enumerate(((-26.0, 3.5, 10.0), (27.0, -6.5, 10.5), (24.0, 6.0, 9.0), (10.0, 20.0, 10.0))):
    K.palm(x, y, h, z=ground(x, y), name=f'palm{k}')
CROWNS = []
for k, (x, y, r) in enumerate(((-10.0, 21.0, 2.8), (-24.0, 15.0, 2.6), (3.0, 23.0, 3.0), (12.0, 24.0, 2.6), (-17.0, 22.0, 2.8))):
    z = ground(x, y)
    cylinder(f'treeTrunk{k}', M['trunk'], 0.3 * S, 4.5 * S, PL.p(x, y, z - 0.2), segs=10, r2=0.2 * S)
    CROWNS.append((PL.p(x, y, z + 5.0), r * S, 0.8))
    for j in range(4):
        b = 2 * math.pi * j / 4 + k
        CROWNS.append((PL.p(x + 1.4 * math.cos(b), y + 1.4 * math.sin(b), z + 4.2 + 0.5 * (j % 2)), r * 0.7 * S, 0.8))
blob_cloud('trees', M['gvLeaf'], CROWNS, subdivisions=3)
SPOTS = [(-20.0, -8.0, 0.0), (-12.0, -9.5, 0.0), (-4.0, -7.0, 0.0), (2.0, -10.0, 0.0), (9.0, -8.5, 0.0), (16.0, -11.0, 0.0), (22.0, -8.0, 0.0),
         (-5.0, 9.4, TZ), (2.6, 10.0, TZ)]
K.people(SPOTS, PL.people_scale(), seed=1785)
K.build(MATS)

# turned a little so the fronts along the quay face the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('gustavia')
