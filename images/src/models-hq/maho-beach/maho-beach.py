# Maho Beach in the high-quality look (hq.py, parts.py), laid out in metres: the beach on Sint
# Maarten at the end of Princess Juliana Airport's runway. In front a strip of the turquoise sea with
# its line of surf and a couple of swimmers; the white sand with bathers, towels and umbrellas, the
# beach bar at the left end with its surfboard sign and palms by it; the low kerb, Beacon Hill Road
# with its lines, the airport's tall wire fence along it, the approach lights on their crossbars on
# the grass beyond, and the runway's end with its threshold stripes and edge and centre lines. Low
# over the beach an airliner comes in to land, wheels down: white with a blue tail and blue
# winglets, its engines under the wings, its shadow on the sand.
# The ground is one piece with the base, the water and the land cut straight at its edge.
# Run: blender -b --factory-startup -P maho-beach.py -- maho-beach-1024.png 1024 maho-beach.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.035, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1943)

M['mbSea'] = material('mbSea', '#2fb0c6', 0.05, vary='#46c1cf', vary_scale=3, coat=0.7, bump=0.08, bump_scale=40)
M['mbSand'] = material('mbSand', '#f1e6c8', 0.95, vary='#e8dbb9', vary_scale=40, bump=0.2, bump_scale=500)
M['mbGrass'] = material('mbGrass', '#7aa852', 0.95, vary='#88b55e', vary_scale=10, bump=0.3, bump_scale=200)
M['mbFoam'] = material('mbFoam', '#f6fbfb', 0.5)
M['mbRoad'] = material('mbRoad', '#5d6064', 0.85, vary='#55585c', vary_scale=30)
M['mbRunway'] = material('mbRunway', '#4f5256', 0.85, vary='#484b4f', vary_scale=40, bump=0.1, bump_scale=300)
M['mbPaint'] = material('mbPaint', '#f2f2ee', 0.6)
M['mbKerb'] = material('mbKerb', '#cfcbc2', 0.85)
M['mbFence'] = material('mbFence', '#9ea4aa', 0.4, metallic=0.6)
M['mbLamp'] = material('mbLamp', '#fff6d8', 0.3, emission=('#fff3c4', 1.2))
M['mbPlane'] = material('mbPlane', '#f5f6f8', 0.3, coat=0.4)
M['mbBelly'] = material('mbBelly', '#c9cdd3', 0.4)
M['mbBlue'] = material('mbBlue', '#1f5fa8', 0.4, coat=0.3)
M['mbEngine'] = material('mbEngine', '#d3d6db', 0.35, metallic=0.3)
M['mbDark'] = material('mbDark', '#24282e', 0.4)
M['mbBarWall'] = material('mbBarWall', '#f3efe6', 0.85)
M['mbBarRoof'] = material('mbBarRoof', '#5c6168', 0.7)
M['mbDeck'] = material('mbDeck', '#a5825c', 0.8, vary='#977552', vary_scale=60)
M['mbBoard'] = material('mbBoard', '#f6f3ea', 0.5)
M['mbUmbBlue'] = material('mbUmbBlue', '#2e78c2', 0.7)
M['mbUmbYellow'] = material('mbUmbYellow', '#f2c53d', 0.7)
M['mbUmbTeal'] = material('mbUmbTeal', '#2fae9a', 0.7)
M['mbPalm'] = material('mbPalm', '#5f9a3c', 0.8, vary='#6ea846', vary_scale=10, bump=0.3, bump_scale=120)

WATER = -0.6


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy
WATER = -0.6


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def shore(Y):
    """The water's edge along the left, the sea beyond it."""
    return -24.0 + 2.0 * math.sin(Y / 12.0)


def ground(X, Y):
    if X < shore(Y):
        return WATER
    return WATER * (1.0 - sst(0.0, 5.0, X - shore(Y)))


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if X < shore(Y) + 0.2:
        return 0
    if X < -4.5:
        return 1
    return 2


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, [M['mbSea'], M['mbSand'], M['mbGrass']], pick, rings=340, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the surf, the kerb, the road
FOAM = [(shore(y) - 0.9, y) for y in range(-50, 51, 2)] + [(shore(y) - 0.1, y) for y in range(50, -51, -2)]
K.clipped('foam', FOAM, WATER - 0.1, WATER + 0.05)
FOAM2 = [(shore(y) - 4.2 + 0.6 * math.sin(y / 4.0), y) for y in range(-50, 51, 2)] + [(shore(y) - 3.6 + 0.6 * math.sin(y / 4.0), y) for y in range(50, -51, -2)]
K.clipped('foam', FOAM2, WATER - 0.1, WATER + 0.03)
K.clipped('kerb', [(-4.9, -60.0), (-4.2, -60.0), (-4.2, 60.0), (-4.9, 60.0)], -0.2, 0.35)
K.clipped('road', [(-4.2, -60.0), (3.4, -60.0), (3.4, 60.0), (-4.2, 60.0)], -0.2, 0.05)
for x in (-3.7, 2.9):
    K.clipped('paint', [(x - 0.08, -60.0), (x + 0.08, -60.0), (x + 0.08, 60.0), (x - 0.08, 60.0)], -0.2, 0.07)
y = -60.0
while y < 60.0:
    K.clipped('paint', [(-0.48, y), (-0.32, y), (-0.32, y + 3.0), (-0.48, y + 3.0)], -0.2, 0.07)
    y += 7.0

# ------------------------------------------------------------------ the airport fence
FX = 4.6
y = -50.0
while y < 50.0:
    if PL.r(FX, y) < PL.reach - 1.0:
        K.box('fence', FX - 0.03, y - 0.03, FX + 0.03, y + 0.03, 0.0, 3.0)
    y += 0.5
y = -50.0
while y < 50.0:
    if PL.r(FX, y) < PL.reach - 1.0:
        K.box('fence', FX - 0.08, y - 0.08, FX + 0.08, y + 0.08, -0.2, 3.2)
    y += 3.0
for z in (0.2, 1.6, 3.0):
    K.clipped('fence', [(FX - 0.06, -60.0), (FX + 0.06, -60.0), (FX + 0.06, 60.0), (FX - 0.06, 60.0)], z - 0.06, z + 0.06)

# ------------------------------------------------------------------ the approach lights and the runway's end
RY = -8.0                     # the runway's centre line
for x in (8.0, 11.0, 14.0):
    K.box('fence', x - 0.12, RY - 0.12, x + 0.12, RY + 0.12, -0.2, 1.7)
    K.box('fence', x - 0.1, RY - 4.2, x + 0.1, RY + 4.2, 1.6, 1.8)
    for k in range(7):
        ly = RY - 3.6 + 1.2 * k
        K.box('lamp', x - 0.3, ly - 0.2, x + 0.05, ly + 0.2, 1.8, 2.15)
K.clipped('runway', [(17.0, RY - 22.5), (70.0, RY - 22.5), (70.0, RY + 22.5), (17.0, RY + 22.5)], -0.2, 0.06)
for k in range(8):                                                                          # the threshold's stripes
    for sy in (-1.0, 1.0):
        y0 = RY + sy * (2.6 + 2.3 * k)
        K.clipped('paint', [(19.0, y0), (39.0, y0), (39.0, y0 + sy * 1.6), (19.0, y0 + sy * 1.6)], -0.2, 0.08)
for sy in (-1.0, 1.0):                                                                      # its edge lines and the bar across
    K.clipped('paint', [(17.5, RY + sy * 21.4), (70.0, RY + sy * 21.4), (70.0, RY + sy * 22.1), (17.5, RY + sy * 22.1)], -0.2, 0.08)
K.clipped('paint', [(17.5, RY - 22.1), (18.3, RY - 22.1), (18.3, RY + 22.1), (17.5, RY + 22.1)], -0.2, 0.08)

# ------------------------------------------------------------------ the beach bar and its surfboard sign
BX0, BY0, BX1, BY1 = -19.0, -31.0, -11.0, -24.0
K.box('deck', BX0, BY0 - 2.5, BX1 + 0.6, BY1, -0.2, 0.6)
K.box('barWall', BX0, BY0, BX1, BY1, 0.6, 3.6)
K.opening('dark', (BX0 + BX1) / 2, BY0, 1.6, 5.5, 1.4, 0.0, -1.0, 'rect', 0.4)
K.opening('dark', BX1, (BY0 + BY1) / 2, 1.6, 4.5, 1.4, 1.0, 0.0, 'rect', 0.4)
for k in range(4):
    px = BX0 + 0.2 + (BX1 - BX0 - 0.4) * k / 3.0
    K.box('barWall', px - 0.12, BY0 - 2.3, px + 0.12, BY0 - 2.06, 0.6, 3.5)
K.hip('barRoof', BX0, BY0 - 2.6, BX1 + 0.4, BY1, 3.6, 1.6, over=0.5)
SX, SY = -8.0, -21.0
for dx in (-1.1, 1.1):
    K.box('deck', SX + dx - 0.12, SY - 0.12, SX + dx + 0.12, SY + 0.12, -0.2, 2.2)
K.relief('board', SX, SY - 0.13, 0.0, -1.0, -0.06, 0.06, [(-0.55, 1.4), (0.55, 1.4), (0.68, 2.6), (0.66, 4.6), (0.45, 5.6), (0.0, 6.1), (-0.45, 5.6), (-0.66, 4.6),
                                                          (-0.68, 2.6)])
K.relief('blue', SX, SY - 0.13, 0.0, -1.0, -0.1, 0.1, [(-0.66, 3.3), (0.66, 3.3), (0.66, 3.6), (-0.66, 3.6)])
for k in range(4):
    K.relief('dark', SX, SY - 0.13, 0.0, -1.0, -0.1, 0.1, [(-0.4, 2.0 + 0.3 * k), (0.4, 2.0 + 0.3 * k), (0.4, 2.12 + 0.3 * k), (-0.4, 2.12 + 0.3 * k)])

# ------------------------------------------------------------------ umbrellas, towels and palms
for k, (x, y, mat) in enumerate(((-17.0, -20.0, 'mbUmbBlue'), (-13.0, -6.0, 'mbUmbYellow'), (-18.0, 7.0, 'mbUmbTeal'), (-9.0, 20.0, 'mbUmbBlue'))):
    z = ground(x, y)
    cylinder(f'umbPole{k}', M['mbFence'], 0.05 * S, 2.3 * S, PL.p(x, y, z - 0.2), segs=8)
    lathe(f'umbrella{k}', M[mat], [(1.5 * S, 0.0), (1.1 * S, 0.3 * S), (0.05 * S, 0.55 * S), (0.0, 0.6 * S)], PL.p(x, y, z + 1.9), segs=16)
for x, y, role in ((-15.5, -18.5, 'blue'), (-11.0, -4.5, 'towelY'), (-16.0, 8.5, 'towelG'), (-19.0, -9.0, 'blue'), (-9.0, -15.0, 'towelY')):
    K.turned_box(role, x, y, 0.9, 1.8, ground(x, y) - 0.1, ground(x, y) + 0.04, rng.uniform(-0.3, 0.3))
for k, (x, y, h) in enumerate(((-20.0, 31.0, 10.0), (-8.0, 33.0, 11.0), (-6.0, 26.0, 9.0), (26.0, 28.0, 10.0))):
    K.palm(x, y, h, z=ground(x, y), name=f'palm{k}')

# ------------------------------------------------------------------ the airliner, low on its approach, wheels down
PX, PY, PZ = -9.0, RY, 14.5
PITCH = math.radians(2.0)


def fus(u, v, w):
    """A point of the airliner: u metres forward of its middle, v to its right, w up, the nose a little raised."""
    return PL.p(PX + u * math.cos(PITCH), PY - v, PZ + w + u * math.sin(PITCH))


STATIONS = ((-19.3, 0.25, 1.5), (-17.5, 0.9, 1.15), (-14.5, 1.7, 0.5), (-10.0, 2.0, 0.12), (10.0, 2.0, 0.0), (13.8, 1.88, -0.12), (16.2, 1.5, -0.3),
            (17.9, 0.95, -0.45), (18.9, 0.4, -0.55), (19.2, 0.08, -0.58))
loft('fuselage', M['mbPlane'], [[fus(u, r * math.cos(2 * math.pi * j / 24), zc + 1.05 * r * math.sin(2 * math.pi * j / 24)) for j in range(24)]
                                for u, r, zc in STATIONS])
for sv in (-1.0, 1.0):
    for j in range(26):                                                                    # the cabin windows
        u = -11.0 + 0.85 * j
        K.box('dark', PX + u - 0.18, PY - sv * 1.93 - 0.06, PX + u + 0.18, PY - sv * 1.93 + 0.06, PZ + 0.48 + u * 0.035, PZ + 0.86 + u * 0.035)
    K.blob('dark', PX + 16.6, PY - sv * 0.75, PZ + 1.45, 0.32, 0.6)                          # the cockpit windows
    K.box('blue', PX - 10.0, PY - sv * 1.96 - 0.06, PX + 10.0, PY - sv * 1.96 + 0.06, PZ - 0.02, PZ + 0.22)
WING = [(1.8, 3.2), (17.2, -6.4), (17.2, -8.6), (1.8, -4.2)]
for sv in (-1.0, 1.0):
    K.solid('plane', [(PX + u, PY - sv * v) for v, u in WING], PZ - 1.42, PZ - 1.08)
    K.relief('blue', PX - 7.4, PY - sv * 17.1, 0.0, -1.0, -0.1, 0.1, [(-1.2, PZ - 1.1), (1.0, PZ - 1.1), (0.1, PZ + 1.2), (-0.9, PZ + 1.2)])   # winglet
    K.solid('plane', [(PX - 14.6, PY - sv * 1.0), (PX - 18.2, PY - sv * 7.2), (PX - 19.1, PY - sv * 7.2), (PX - 18.0, PY - sv * 1.0)], PZ + 1.1, PZ + 1.32)
    ey = PY - sv * 6.0
    K.box('belly', PX - 2.4, ey - 0.15, PX + 0.8, ey + 0.15, PZ - 1.9, PZ - 1.2)               # the pylon
    lathe(f'engine{sv}', M['mbEngine'], [(0.6 * S, 0.0), (0.95 * S, 0.7 * S), (1.05 * S, 2.0 * S), (1.0 * S, 4.2 * S), (0.92 * S, 5.0 * S)], (0.0, 0.0, 0.0), segs=24,
          matrix=Matrix.Translation(PL.p(PX - 3.6, ey, PZ - 2.6)) @ Matrix.Rotation(math.radians(90.0), 4, 'Y'), smooth=True)
    gy = PY - sv * 3.0
    bar(f'mainGear{sv}', M['mbBelly'], PL.p(PX - 2.4, gy, PZ - 1.4), PL.p(PX - 2.4, gy, PZ - 3.9), 0.25 * S)
    for du in (-0.55, 0.55):
        K.blob('tyre', PX - 2.4 + du, gy, PZ - 4.25, 0.55, 1.0)
K.relief('blue', PX, PY, 0.0, -1.0, -0.18, 0.18, [(-12.6, PZ + 1.0), (-9.0, PZ + 1.6), (-15.2, PZ + 9.6), (-17.8, PZ + 9.6), (-18.8, PZ + 1.0)])   # the fin
bar('noseGear', M['mbBelly'], fus(15.2, 0.0, -1.6), fus(15.2, 0.0, -3.7), 0.2 * S)
K.blob('tyre', PX + 15.2, PY, PZ - 3.5, 0.45, 1.0)
K.solid('belly', [(PX + 4.0, PY - 1.6), (PX + 4.0, PY + 1.6), (PX - 6.0, PY + 1.6), (PX - 6.0, PY - 1.6)], PZ - 2.1, PZ - 1.3)   # the wing fairing

# ------------------------------------------------------------------ people on the sand, at the fence and in the water
BEACH = ((-8.5, -26.0), (-19.5, -15.0), (-9.5, -21.0), (-14.0, -11.0), (-15.2, -9.5), (-12.5, 0.5), (-16.0, 3.5), (-11.0, 9.0), (-19.5, 11.0),
         (-12.5, 16.0), (-20.5, -21.5), (-8.0, -8.0), (-21.0, -3.0), (-7.0, 5.0))
SPOTS = [(x, y, ground(x, y)) for x, y in BEACH] + [(4.0, -12.0, 0.0), (4.0, 8.0, 0.0), (4.0, -22.0, 0.0), (-29.0, -6.0, WATER - 0.6), (-28.0, 12.0, WATER - 0.6)]
K.people(SPOTS, PL.people_scale(), seed=1943)
K.build({'foam': M['mbFoam'], 'kerb': M['mbKerb'], 'road': M['mbRoad'], 'paint': M['mbPaint'], 'fence': M['mbFence'], 'lamp': M['mbLamp'],
         'runway': M['mbRunway'], 'deck': M['mbDeck'], 'barWall': M['mbBarWall'], 'barRoof': M['mbBarRoof'], 'dark': M['mbDark'], 'board': M['mbBoard'],
         'blue': M['mbBlue'], 'towelY': M['mbUmbYellow'], 'towelG': M['mbUmbTeal'], 'palm': M['mbPalm'], 'plane': M['mbPlane'], 'belly': M['mbBelly'],
         'tyre': M['mbDark']})

# turned so the airliner is seen side-on, flying across to the runway on the right
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('maho-beach')
