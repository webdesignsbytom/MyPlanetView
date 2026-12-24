# Taputapuātea in the high-quality look (hq.py, parts.py), laid out in metres: the great marae on
# Raiatea's point by the lagoon, its long ahu platform faced in upright slabs of pale coral limestone with
# dark basalt ones among them, uneven along the top, its top laid with rubble; before it the wide paved
# court of basalt cobbles in its kerb of small coral uprights, the backrest stones of the chiefs standing
# in the court, and at the right end the smaller marae with its tall upright stone. Coconut palms at the
# sides, a great banyan with its hanging roots and the bush behind on the gently rising ground, the white
# beach and a strip of the turquoise lagoon in front with a double-hulled voyaging canoe under its
# crab-claw sail and an outrigger canoe drawn up on the sand. Visitors about.
# The ground is one piece with the base, the water and the land cut straight at its edge.
# Run: blender -b --factory-startup -P taputapuatea.py -- taputapuatea-1024.png 1024 taputapuatea.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.048, origin=(3.0, 1.0))
S = PL.S
rng = random.Random(1995)

M['tpCoral'] = material('tpCoral', '#dcd7c9', 0.9, vary='#c4bfb1', vary_scale=22, bump=0.5, bump_scale=180)
M['tpBasalt'] = material('tpBasalt', '#4b4945', 0.85, vary='#3d3b38', vary_scale=22, bump=0.45, bump_scale=180)
M['tpRubble'] = masonry('tpRubble', '#8f897e', '#5c574f', scale=1.0 / (0.7 * S), vary='#a29b8f')
M['tpCourt'] = masonry('tpCourt', '#6c675f', '#47433d', scale=1.0 / (0.6 * S), vary='#7a756c')
M['tpSand'] = material('tpSand', '#eadfbf', 0.95, vary='#e0d3af', vary_scale=60, bump=0.2, bump_scale=500)
M['tpGrass'] = material('tpGrass', '#68a346', 0.95, vary='#78b152', vary_scale=12, bump=0.3, bump_scale=200)
M['tpWater'] = material('tpWater', '#46b0b4', 0.05, vary='#5cc0bf', vary_scale=3, coat=0.7, bump=0.08, bump_scale=40)
M['tpHull'] = material('tpHull', '#7a5434', 0.7, vary='#6a482b', vary_scale=40)
M['tpSail'] = material('tpSail', '#e6d6ad', 0.85, vary='#d9c69a', vary_scale=30)
M['tpPalm'] = material('tpPalm', '#5f9a3c', 0.8, vary='#6ea846', vary_scale=10, bump=0.3, bump_scale=120)
M['tpBush'] = material('tpBush', '#3f7a32', 0.85, vary='#4c8a3a', vary_scale=12, bump=0.5, bump_scale=120)
M['tpBanyan'] = material('tpBanyan', '#477f35', 0.85, vary='#55903f', vary_scale=12, bump=0.5, bump_scale=120)

WATER = -0.6


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def shore(X):
    """The water's edge: a gentle curve along the front."""
    return -22.5 + 1.5 * math.sin(X / 9.0)


def ground(X, Y):
    beach = sst(0.0, 6.0, Y - shore(X))                     # 0 at the water's edge, 1 up on the grass
    back = 2.2 * sst(16.0, 34.0, Y)
    if Y < shore(X):
        return WATER
    return WATER * (1.0 - sst(0.0, 2.0, Y - shore(X))) + 0.15 * beach + back


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y < shore(X) + 0.3:
        return 0
    if Y < shore(X) + 6.5:
        return 1
    return 2


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, [M['tpWater'], M['tpSand'], M['tpGrass']], pick, rings=340, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def slabs(x0, x1, face_y, ny, h0, h1, seed, z0=-0.3):
    """A row of upright facing slabs along x at face_y, standing out towards ny, pale coral with basalt among them."""
    sr = random.Random(seed)
    x = x0
    k = 0
    while x < x1 - 0.4:
        w = min(sr.uniform(1.0, 2.5), x1 - x)
        role = 'coral'
        if k % 4 == 2 or sr.random() < 0.12:
            role = 'basalt'
        K.box(role, x + 0.04, face_y, x + w - 0.04, face_y + ny * sr.uniform(0.25, 0.4), z0, sr.uniform(h0, h1))
        x += w
        k += 1


def end_slabs(y0, y1, face_x, nx, h0, h1, seed, z0=-0.3):
    """The same along y, for a platform's ends."""
    sr = random.Random(seed)
    y = y0
    k = 0
    while y < y1 - 0.4:
        w = min(sr.uniform(1.0, 2.2), y1 - y)
        role = 'coral'
        if k % 3 == 1:
            role = 'basalt'
        K.box(role, face_x, y + 0.04, face_x + nx * sr.uniform(0.25, 0.4), y + w - 0.04, z0, sr.uniform(h0, h1))
        y += w
        k += 1


# ------------------------------------------------------------------ the court, its kerb and backrest stones
CX0, CY0, CX1, CY1, CZ = -24.0, -11.0, 24.0, 6.0, 0.3
K.box('court', CX0, CY0, CX1, CY1, -0.4, CZ)
for x in range(int(CX0), int(CX1)):                                                       # the kerb of small coral uprights
    K.box('coral', x + 0.06, CY0 - 0.35, x + 0.94, CY0 + 0.05, -0.3, CZ + rng.uniform(0.35, 0.6))
for y in range(int(CY0), int(CY1)):
    K.box('coral', CX0 - 0.35, y + 0.06, CX0 + 0.05, y + 0.94, -0.3, CZ + rng.uniform(0.35, 0.6))
    K.box('coral', CX1 - 0.05, y + 0.06, CX1 + 0.35, y + 0.94, -0.3, CZ + rng.uniform(0.35, 0.6))
for k, x in enumerate((-16.0, -11.0, -6.0, -1.0, 4.0, 9.0, 14.0)):                         # the backrest stones
    role = 'basalt'
    if k % 3 == 1:
        role = 'coral'
    K.box(role, x - 0.35, -2.2, x + 0.35, -1.9, CZ - 0.1, CZ + rng.uniform(1.1, 1.6))
for x in (-13.5, -3.5, 6.5):
    K.box('basalt', x - 0.3, -6.4, x + 0.3, -6.1, CZ - 0.1, CZ + rng.uniform(0.9, 1.3))

# ------------------------------------------------------------------ the great ahu
AX0, AY0, AX1, AY1, AZ = -21.0, 6.0, 21.0, 13.0, 2.8
K.box('rubble', AX0, AY0, AX1, AY1, -0.3, AZ)
slabs(AX0, AX1, AY0, -1.0, AZ - 0.2, AZ + 0.45, 11)
end_slabs(AY0 - 0.4, AY1, AX0, -1.0, AZ - 0.2, AZ + 0.3, 12)
end_slabs(AY0 - 0.4, AY1, AX1, 1.0, AZ - 0.2, AZ + 0.3, 13)
slabs(AX0, AX1, AY1, 1.0, AZ - 0.3, AZ + 0.2, 14)
for k in range(9):                                                                         # loose stones on its top
    K.blob('basalt', rng.uniform(AX0 + 1.5, AX1 - 1.5), rng.uniform(AY0 + 1.5, AY1 - 1.5), AZ + 0.1, rng.uniform(0.3, 0.5), 0.6)

# the smaller marae at the right end, and its tall upright stone
BX0, BY0, BX1, BY1, BZ = 25.0, -3.0, 32.0, 4.0, 1.4
K.box('rubble', BX0, BY0, BX1, BY1, -0.3, BZ)
slabs(BX0, BX1, BY0, -1.0, BZ - 0.15, BZ + 0.35, 21)
end_slabs(BY0 - 0.4, BY1, BX0, -1.0, BZ - 0.15, BZ + 0.3, 22)
end_slabs(BY0 - 0.4, BY1, BX1, 1.0, BZ - 0.15, BZ + 0.3, 23)
K.box('basalt', 28.0, -5.4, 29.0, -5.0, -0.3, 2.9)

# ------------------------------------------------------------------ the voyaging canoe in the lagoon, an outrigger on the beach


def hull(role, x0, x1, y, w, z0, z1, rise):
    """A canoe hull along x: pointed at both ends, its ends swept up by `rise`."""
    xm0, xm1 = x0 + (x1 - x0) * 0.18, x1 - (x1 - x0) * 0.18
    K.solid(role, [(x0, y), (xm0, y - w / 2), (xm1, y - w / 2), (x1, y), (xm1, y + w / 2), (xm0, y + w / 2)], z0, z1)
    for xe, sx in ((x0, 1.0), (x1, -1.0)):
        K.side_prism(role, xe, y, -sx, 0.0, w * 0.5, [(-0.3, z1 - 0.1), (-1.2, z1 - 0.1), (0.0, z1 + rise), (0.25, z1 + rise)])


VX, VY = 8.0, -25.5
for dy in (-1.6, 1.6):
    hull('hull', VX - 4.2, VX + 4.2, VY + dy, 0.9, WATER - 0.3, WATER + 0.55, 0.9)
K.box('hull', VX - 2.2, VY - 2.0, VX + 2.2, VY + 2.0, WATER + 0.55, WATER + 0.7)                  # the deck between the hulls
K.box('sail', VX - 1.2, VY - 0.9, VX + 0.4, VY + 0.9, WATER + 0.7, WATER + 1.6)                  # the little shelter on the deck
bar('canoeMast', M['tpHull'], PL.p(VX + 0.9, VY, WATER + 0.6), PL.p(VX + 1.4, VY, WATER + 7.2), 0.1 * S)
K.relief('sail', VX + 1.0, VY, 0.0, -1.0, -0.04, 0.04, [(0.0, WATER + 1.4), (-0.6, WATER + 4.2), (-1.6, WATER + 7.4), (-0.4, WATER + 6.2),
                                                       (0.5, WATER + 7.6), (0.4, WATER + 4.4)])
OY = shore(-9.0) + 3.4
hull('hull', -12.0, -6.5, OY, 0.7, -0.05, 0.55, 0.5)                                         # the outrigger on the sand
K.box('hull', -10.4, OY + 0.2, -10.1, OY + 2.2, 0.45, 0.6)
K.box('hull', -8.4, OY + 0.2, -8.1, OY + 2.2, 0.45, 0.6)
K.box('hull', -11.0, OY + 2.1, -7.5, OY + 2.5, 0.1, 0.35)

# ------------------------------------------------------------------ palms, the banyan and the bush behind, people
for j, (x, y, h) in enumerate(((-18.0, 15.5, 12.5), (-11.5, 18.0, 13.5), (-4.0, 16.5, 11.5), (24.0, 9.5, 12.0), (22.5, 15.0, 13.0), (17.5, 17.5, 11.0))):
    if PL.r(x, y) + 3.6 < PL.reach - 0.6:
        K.palm(x, y, h, z=ground(x, y), name=f'palm{j}')
BAN = (7.0, 21.5)
z = ground(*BAN)
lathe('banyanTrunk', M['trunk'], [(2.0 * S, 0.0), (1.3 * S, 1.5 * S), (1.1 * S, 6.0 * S), (1.6 * S, 8.0 * S), (0.0, 8.4 * S)], PL.p(BAN[0], BAN[1], z - 0.3), segs=14)
for k in range(10):                                                                        # its hanging roots
    a = 2 * math.pi * k / 10
    rx, ry = BAN[0] + 3.6 * math.cos(a), BAN[1] + 3.0 * math.sin(a)
    bar(f'banyanRoot{k}', M['trunk'], PL.p(rx, ry, ground(rx, ry) - 0.2), PL.p(rx * 0.7 + BAN[0] * 0.3, ry * 0.7 + BAN[1] * 0.3, z + 8.0), 0.22 * S)
CROWN = [(PL.p(BAN[0], BAN[1], z + 10.0), 4.6 * S, 0.6)]
for k in range(9):
    a = 2 * math.pi * k / 9
    CROWN.append((PL.p(BAN[0] + 5.2 * math.cos(a), BAN[1] + 4.2 * math.sin(a), z + 9.0 + 0.5 * (k % 2)), 3.3 * S, 0.6))
blob_cloud('banyanCrown', M['tpBanyan'], CROWN, subdivisions=3)
BUSH = []
for k in range(14):                                                                        # the bush on the rising ground behind
    x = -24.0 + 3.4 * k + rng.uniform(-0.8, 0.8)
    y = 22.5 - 0.004 * x * x + rng.uniform(-1.0, 1.0)
    if PL.r(x, y) + 3.2 < PL.reach - 0.6 and math.hypot(x - BAN[0], y - BAN[1]) > 8.0:
        BUSH.append((PL.p(x, y, ground(x, y) + 1.8), 2.8 * S, 0.8))
        BUSH.append((PL.p(x + 1.2, y + 1.0, ground(x, y) + 3.0), 2.0 * S, 0.8))
blob_cloud('bush', M['tpBush'], BUSH, subdivisions=3)
SPOTS = [(-9.0, -5.0, CZ), (-7.5, -4.2, CZ), (3.0, -7.0, CZ), (12.0, -4.5, CZ), (19.0, -8.0, CZ), (-19.0, -7.0, CZ), (-3.0, -15.0, 0.1),
         (6.0, -17.5, 0.05), (16.0, -14.0, 0.15), (-14.0, -16.0, 0.1), (27.0, -8.0, 0.15)]
K.people(SPOTS, PL.people_scale(), seed=1994)
K.build({'coral': M['tpCoral'], 'basalt': M['tpBasalt'], 'rubble': M['tpRubble'], 'court': M['tpCourt'], 'hull': M['tpHull'], 'sail': M['tpSail'],
         'palm': M['tpPalm']})

# turned a little so the ahu's long front and the court face the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('taputapuatea')
