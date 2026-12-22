# Ghadames, Libya, in the high-quality look (hq.py, parts.py), laid out in metres (drawn much smaller, to
# fit): the old oasis town of the Sahara, its mud-brick houses packed wall to wall in stepped blocks, the
# upper storeys and roof-terrace parapets whitewashed, the parapets' pointed corner horns; the lanes
# running into the dark covered passages under the houses; the old mosque with its tapering whitewashed
# minaret; the spring of Ain al-Faras in its square stone basin with the water channel leading off to
# the gardens; the walled palm gardens round the town, their date palms and green plots; the sand dunes
# beyond; people in the lanes.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P ghadames.py -- ghadames-1024.png 1024 ghadames.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(907)
PL = Plan(0.052, origin=(0.0, 2.0))
S = PL.S

M['gdMud'] = cavity(material('gdMud', '#c59a68', 0.9, vary='#b88c5b', vary_scale=12, bump=0.25, bump_scale=160), 0.03, 0.5)
M['gdWhite'] = cavity(material('gdWhite', '#f1ece0', 0.75, vary='#e6e0d2', vary_scale=14, bump=0.08, bump_scale=200), 0.02, 0.5)
M['gdRoof'] = material('gdRoof', '#e2d6bf', 0.85, vary='#d8cbb2', vary_scale=14, bump=0.1, bump_scale=200)
M['gdSand'] = material('gdSand', '#e0bd85', 0.95, vary='#d6b077', vary_scale=6, bump=0.25, bump_scale=90)
M['gdLane'] = material('gdLane', '#cfae80', 0.95, vary='#c4a373', vary_scale=14, bump=0.2, bump_scale=200)
M['gdCrop'] = material('gdCrop', '#6f8a3c', 0.95, vary='#7f9a44', vary_scale=18, bump=0.5, bump_scale=240)
M['gdSoil'] = material('gdSoil', '#9a7650', 0.95, vary='#8d6b47', vary_scale=14, bump=0.4, bump_scale=200)
M['gdWater'] = material('gdWater', '#4f8a8e', 0.06, vary='#5b9699', vary_scale=4, coat=0.8)
M['gdLeaf'] = material('gdLeaf', '#5f7f35', 0.8, vary='#6e8d3d', vary_scale=10, bump=0.3, bump_scale=120)
M['gdWood'] = material('gdWood', '#6b4a2c', 0.7, vary='#5c3f25', vary_scale=30)

CELL = 4.6
TX0, TY0, NX, NY = -16.1, -9.0, 7, 5           # the town's blocks: NX by NY cells of CELL metres
LANE_X = 2                                     # the open lane running up the town, between cell columns 2 and 3
MOSQUE = {(4, 2), (5, 2), (4, 3), (5, 3)}      # the cells the old mosque takes
SPRING = (-10.0, -16.0)                        # Ain al-Faras's basin


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def gh(X, Y):
    dune = ease((Y - 18.0) / 9.0) * (2.6 + 1.2 * math.sin(X * 0.21 + 0.6) + 0.6 * math.sin(X * 0.47 - Y * 0.2))
    side = ease((abs(X) - 24.0) / 6.0) * (1.2 + 0.6 * math.sin(Y * 0.3))
    return dune + side + 0.15 * math.sin(X * 0.6 + Y * 0.4)


TX1, TY1 = TX0 + NX * CELL + 1.0, TY0 + NY * CELL


def in_town(X, Y):
    return TX0 - 1.0 < X < TX1 + 1.0 and TY0 - 1.0 < Y < TY1 + 1.0


def garden(X, Y):
    """The walled palm gardens: plots in front of the town and down its sides."""
    if in_town(X, Y) or Y > 17.5:
        return None
    if math.hypot(X, Y - 2.0) > 28.0 or Y < -26.0:
        return None
    if math.hypot(X - SPRING[0], Y - SPRING[1]) < 3.6:
        return None
    if abs(X - SPRING[0]) < 0.9 and -22.5 < Y < SPRING[1]:
        return None
    if abs(X - (TX0 + (LANE_X + 1) * CELL + 0.5)) < 1.6 and Y < TY0:
        return None
    ix, iy = math.floor((X + 27.0) / 7.0), math.floor((Y + 26.0) / 6.0)
    return 3 if (ix * 37 + iy * 61) % 7 in (0, 3) else 2


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if in_town(X, Y):
        return 1
    g = garden(X, Y)
    if g is not None:
        return g
    if math.hypot(X - SPRING[0], Y - SPRING[1]) < 3.6 or Y < -12.0 and math.hypot(X, Y - 2.0) < 28.0:
        return 1
    return 0


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M['gdSand'], M['gdLane'], M['gdCrop'], M['gdSoil']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def horns(x0, y0, x1, y1, z, size=0.55, tall=1.1):
    """The pointed whitewashed horns standing on a parapet's corners."""
    bm = K.bm('white')
    for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        p = PL.p(x, y, z + tall / 2)
        bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=size * S, radius2=0.0, depth=tall * S,
                              matrix=Matrix.Translation(p) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))


def house(x0, y0, x1, y1, h, front=False, side=None):
    """A house: its mud walls, the whitewashed top storey and parapet, the roof terrace, the horns."""
    g0 = min(gh(x0, y0), gh(x1, y0), gh(x0, y1), gh(x1, y1)) - 0.5
    top = max(gh(x0, y0), gh(x1, y0), gh(x0, y1), gh(x1, y1)) + h
    band = top - rng.uniform(1.6, 2.6)
    K.box('mud', x0, y0, x1, y1, g0, band)
    K.box('white', x0, y0, x1, y1, band, top)
    K.box('roof', x0 + 0.3, y0 + 0.3, x1 - 0.3, y1 - 0.3, top, top + 0.08)
    for a0, b0, a1, b1 in ((x0, y0, x1, y0 + 0.3), (x0, y1 - 0.3, x1, y1), (x0, y0 + 0.3, x0 + 0.3, y1 - 0.3), (x1 - 0.3, y0 + 0.3, x1, y1 - 0.3)):
        K.box('white', a0, b0, a1, b1, top, top + 0.9)
    horns(x0 + 0.15, y0 + 0.15, x1 - 0.15, y1 - 0.15, top + 0.9)
    if front:
        z = gh((x0 + x1) / 2, y0)
        # the small windows of the upper storey, the triangle holes of the parapet, a door low down
        for k in range(2):
            K.opening('shade', x0 + (x1 - x0) * (0.3 + 0.4 * k), y0, band + 0.4, 0.45, 0.7, 0.0, -1.0, 'rect', 0.2)
        for k in range(3):
            K.opening('shade', x0 + (x1 - x0) * (0.25 + 0.25 * k), y0, top + 0.25, 0.3, 0.35, 0.0, -1.0, 'rect', 0.2)
        if rng.random() < 0.5:
            K.portal((x0 + x1) / 2 + rng.uniform(-0.6, 0.6), y0, z, 1.0, 2.0, 0.0, -1.0, orders=1, shape='round', frame='white', inner='shade', door='wood')
    if side is not None:
        nx, xs = side
        for k in range(2):
            K.opening('shade', xs, y0 + (y1 - y0) * (0.3 + 0.4 * k), band + 0.4, 0.45, 0.7, nx, 0.0, 'rect', 0.2)
    return top


# ------------------------------------------------------------------ the town: houses packed wall to wall, the open lane, the covered passages
tops = {}
for i in range(NX):
    for j in range(NY):
        if (i, j) in MOSQUE:
            continue
        x0 = TX0 + i * CELL + (1.0 if i > LANE_X else 0.0)
        y0 = TY0 + j * CELL
        x1, y1 = x0 + CELL - 0.08, y0 + CELL - 0.08
        h = rng.uniform(5.4, 10.2) - 0.5 * j / NY
        side = None
        if i == LANE_X:
            side = (1.0, x1)
        elif i == LANE_X + 1:
            side = (-1.0, x0)
        elif i == 0:
            side = (-1.0, x0)
        elif i == NX - 1:
            side = (1.0, x1)
        tops[(i, j)] = house(x0, y0, x1, y1, h, front=(j == 0), side=side)

# the covered passages: the dark mouths of the lanes running in under the houses, and rooms bridging the open lane
for i in (0, 4, 6):
    x = TX0 + i * CELL + (1.0 if i > LANE_X else 0.0) + CELL / 2
    K.portal(x, TY0, gh(x, TY0), 1.8, 2.8, 0.0, -1.0, orders=1, shape='round', frame='white', inner='shade', door='shade')
LX0 = TX0 + (LANE_X + 1) * CELL - 0.08
LX1 = LX0 + 1.08
for j in (1, 3):
    y0, y1 = TY0 + j * CELL + 0.6, TY0 + j * CELL + 3.4
    z = gh((LX0 + LX1) / 2, y0)
    t = min(tops[(LANE_X, j)], tops[(LANE_X + 1, j)])
    K.box('mud', LX0, y0, LX1, y1, z + 3.0, t - 1.6)
    K.box('white', LX0, y0, LX1, y1, t - 1.6, t)
    K.opening('shade', (LX0 + LX1) / 2, y0, z, 1.0, 3.0, 0.0, -1.0, 'round', 0.3)

# ------------------------------------------------------------------ the old mosque and its tapering minaret
mx0, my0 = TX0 + 4 * CELL + 1.0, TY0 + 2 * CELL
mx1, my1 = mx0 + 2 * CELL - 0.08, my0 + 2 * CELL - 0.08
mt = house(mx0, my0, mx1, my1, 5.6)
for k in range(3):
    K.dome(mx0 + 2.0 + k * 2.6, my1 - 2.2, mt + 0.08, 1.0, 0.9, M['gdWhite'], name=f'mosqueDome{k}')
MNX, MNY = mx0 + 1.8, my0 + 1.8
mz = gh(MNX, MNY) - 0.5
bm = K.bm('white')
rings = []
for z, half in ((0.0, 1.9), (19.0, 1.2)):
    rings.append([bm.verts.new(PL.p(MNX + sx * half, MNY + sy * half, mz + z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
add_prism(bm, rings[0], rings[1])
K.box('white', MNX - 1.45, MNY - 1.45, MNX + 1.45, MNY + 1.45, mz + 19.0, mz + 19.9)
horns(MNX - 1.25, MNY - 1.25, MNX + 1.25, MNY + 1.25, mz + 19.9, 0.45, 1.2)
bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=1.0 * S, radius2=0.0, depth=2.4 * S,
                      matrix=Matrix.Translation(PL.p(MNX, MNY, mz + 21.1)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
for z in (8.0, 12.5):
    K.opening('shade', MNX, MNY - 1.9 + 0.7 * z / 19.0, mz + z, 0.5, 0.9, 0.0, -1.0, 'rect', 0.2)
K.opening('shade', MNX, MNY - 1.25, mz + 17.6, 0.7, 0.8, 0.0, -1.0, 'round', 0.2)

# ------------------------------------------------------------------ Ain al-Faras: the spring's basin and the channel to the gardens
sx, sy = SPRING
sz = gh(sx, sy)
for a0, b0, a1, b1 in ((sx - 2.6, sy - 2.6, sx + 2.6, sy - 2.1), (sx - 2.6, sy + 2.1, sx + 2.6, sy + 2.6), (sx - 2.6, sy - 2.1, sx - 2.1, sy + 2.1), (sx + 2.1, sy - 2.1, sx + 2.6, sy + 2.1)):
    K.box('mud', a0, b0, a1, b1, sz - 0.5, sz + 0.6)
K.box('water', sx - 2.1, sy - 2.1, sx + 2.1, sy + 2.1, sz - 0.5, sz + 0.25)
K.box('mud', sx - 0.9, -22.5, sx - 0.6, sy - 2.6, sz - 0.4, sz + 0.3)
K.box('mud', sx + 0.6, -22.5, sx + 0.9, sy - 2.6, sz - 0.4, sz + 0.3)
K.box('water', sx - 0.6, -22.5, sx + 0.6, sy - 2.6, sz - 0.4, sz + 0.15)

# ------------------------------------------------------------------ the walled gardens and their date palms
walls = []
for X0 in range(-27, 27, 7):
    for Y0 in range(-26, 18, 6):
        cx, cy = X0 + 3.5, Y0 + 3.0
        if garden(cx, cy) is None:
            continue
        walls.append((X0, Y0))
        z = gh(cx, cy)
        # the plot's front and left walls, each only where it stays in the gardens and well inside the base
        fits = lambda pts: all(garden(x, y) is not None and math.hypot(x, y - 2.0) < 26.4 for x, y in pts)
        if fits([(X0 + 0.2, Y0 + 0.2), (X0 + 6.8, Y0 + 0.55)]):
            K.box('mudwall', X0 + 0.2, Y0 + 0.2, X0 + 6.8, Y0 + 0.55, z - 0.4, z + 1.1)
        if fits([(X0 + 0.2, Y0 + 0.55), (X0 + 0.55, Y0 + 5.8)]):
            K.box('mudwall', X0 + 0.2, Y0 + 0.55, X0 + 0.55, Y0 + 5.8, z - 0.4, z + 1.1)
palms = []
for X0, Y0 in walls:
    front_of_town = Y0 < TY0 - 1.0 and TX0 - 2.0 < X0 + 3.5 < TX1 + 2.0
    beside_town = X0 + 3.5 < TX0 and TY0 - 3.0 < Y0 < TY1
    n = 1 if front_of_town or beside_town else 2
    for k in range(n):
        x, y = X0 + rng.uniform(1.4, 5.6), Y0 + rng.uniform(1.4, 4.6)
        if front_of_town and y > -20.0 or math.hypot(x, y - 2.0) > 23.8 or min(math.hypot(x - a, y - b) for a, b in palms + [(99.0, 99.0)]) < 3.5:
            continue
        palms.append((x, y))
# the grove behind the town, framing it, and the palms down its sides
for X in (-19.5, -15.5, -11.0, -6.5, 7.5, 12.0, 16.0, 19.5):
    palms.append((X + rng.uniform(-0.8, 0.8), 16.2 + rng.uniform(-0.8, 0.8)))
for X, Y in ((-22.5, 9.5), (22.5, 8.5), (-21.5, 3.0), (21.5, 1.5), (-20.5, -4.0), (21.0, -5.0)):
    palms.append((X, Y))
for k, (x, y) in enumerate(palms):
    K.palm(x, y, rng.uniform(7.5, 10.5), gh(x, y), name=f'palm{k}')
for k in range(14):
    X0, Y0 = walls[rng.randrange(len(walls))]
    x, y = X0 + rng.uniform(1.5, 5.5), Y0 + rng.uniform(1.5, 4.5)
    if math.hypot(x, y - 2.0) < 25.5:
        K.blob('palm', x, y, gh(x, y) + 0.5, rng.uniform(0.7, 1.1), 1.4)

spots = [(LX0 + 0.5, TY0 - 1.5), (LX0 + 0.3, TY0 + 6.0), (sx + 3.4, sy + 0.5), (sx - 3.2, sy - 1.5), (-2.0, -14.0), (8.0, -12.5), (sx + 1.6, sy - 4.5)]
K.people([(x, y, gh(x, y)) for x, y in spots], PL.people_scale(), seed=907)
K.build({'mud': M['gdMud'], 'mudwall': M['gdMud'], 'white': M['gdWhite'], 'roof': M['gdRoof'], 'water': M['gdWater'], 'palm': M['gdLeaf'],
         'wood': M['gdWood'], 'door': M['gdWood'], 'shade': M['shadow'], 'trim': M['gdWhite'], 'dark': M['shadow'], 'glass': M['shadow']})

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('ghadames')
