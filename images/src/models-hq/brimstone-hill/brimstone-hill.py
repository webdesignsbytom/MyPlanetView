# Brimstone Hill Fortress, St Kitts, in the high-quality look (hq.py, parts.py), laid out in metres: Fort
# George, the citadel on the hill's top, standing for the fortress. Its bastioned walls of dark volcanic
# stone with the pale limestone quoins and cordon, the parapet cut with embrasures, the cannon in them;
# inside, the officers' quarters of two storeys, their arched openings; the lower wall ringing the slope
# below; the hill itself kept low, its grass and scrub, palms at its foot, the Caribbean in front, people.
# The fortress's other bastions, barracks and ruins down the hill are left out.
# The ground is one piece with the base (ground_tile): the sea runs out over the edge.
# Run: blender -b --factory-startup -P brimstone-hill.py -- brimstone-hill-1024.png 1024 brimstone-hill.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5310)
PL = Plan(0.034, origin=(0.0, 2.0))
S = PL.S
M['bhStone'] = masonry('bhStone', '#5e5852', '#45403b', scale=70, rough=0.9, vary='#534d47')
M['bhLime'] = material('bhLime', '#d8ccae', 0.8, vary='#cbbe9e', vary_scale=20, bump=0.2, bump_scale=200)
M['bhRoof'] = material('bhRoof', '#6d6a64', 0.8, vary='#615e58', vary_scale=14)
M['bhGrass'] = material('bhGrass', '#6f9f45', 0.9, vary='#62903c', vary_scale=7, bump=0.3, bump_scale=200)
M['bhRock'] = material('bhRock', '#7d756b', 0.9, vary='#6e665c', vary_scale=10, bump=0.6, bump_scale=120)
M['bhParade'] = material('bhParade', '#b7ab90', 0.92, vary='#aa9e83', vary_scale=14, bump=0.4, bump_scale=400)
M['bhSand'] = material('bhSand', '#dccaa0', 0.92, vary='#cfbc91', vary_scale=24, bump=0.4, bump_scale=300)
M['bhSea'] = material('bhSea', '#2f8aa0', 0.08, vary='#3a97ac', vary_scale=5, bump=0.05, bump_scale=30, coat=0.5)
M['bhWood'] = material('bhWood', '#5d4431', 0.8)
M['bhIron'] = material('bhIron', '#25262a', 0.45, metallic=0.5)
M['palm'] = material('bhPalm', '#4f8a3c', 0.8, vary='#457b34', vary_scale=8)
M['trunk'] = material('bhTrunk', '#8a7458', 0.9, vary='#7b664c', vary_scale=10, bump=0.4, bump_scale=150)
M['bhScrub'] = material('bhScrub', '#4f7d35', 0.85, vary='#45702e', vary_scale=8, bump=0.3, bump_scale=90)

HILL = 15.0                                # the hill's top, kept low, metres over the shore
R0, R1 = 26.0, 43.0                        # the level top's radius; where the slope meets the shore

A, B, C = 11.0, 18.0, 5.0                  # the square's half side, the bastions' point, the curtain's end
OUTER = []
for k in range(4):
    ca, sa = math.cos(math.pi / 2 * k), math.sin(math.pi / 2 * k)
    for px, py in ((A - C, -A), (A - C + 1.0, -A - 4.0), (B, -B), (A + 4.0, -A + C - 1.0), (A, -A + C)):
        OUTER.append((px * ca - py * sa, px * sa + py * ca))
WALL = 4.5
INNER = offset_outline(OUTER, -WALL)


def inside(poly, x, y):
    c = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            c = not c
    return c


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def shore(x):
    return -31.0 + 2.0 * math.sin(x * 0.11 + 0.4) + 1.0 * math.sin(x * 0.29)


def g(x, y):
    """Metres over the base: the hill's level top, its slope, the shore, the sea in front."""
    r = math.hypot(x, y)
    land = 0.4 + HILL * smooth((R1 - r) / (R1 - R0)) + 0.6 * math.sin(x * 0.21) * math.sin(y * 0.17) * smooth((r - R0) / 6.0) * smooth((R1 - r) / 6.0)
    sea = smooth((shore(x) + 2.0 - y) / 4.0)
    return land * (1.0 - sea) - 0.6 * sea


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    zm = z / S
    if zm < 0.0:
        return 4
    if my < shore(mx) + 6.0 and zm < 1.3:
        return 3                                               # the beach, only down at the water
    if inside(INNER, mx, my):
        return 2
    return 1 if nz < 0.6 else 0


land = ground_tile(lambda x, y: g(x / S + PL.ox, y / S + PL.oy) * S, [M['bhGrass'], M['bhRock'], M['bhParade'], M['bhSand'], M['bhSea']], pick, rings=330, segs=920)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
ZG = HILL + 0.4                            # the citadel's ground

# ------------------------------------------------------------------ Fort George: a square with a bastion at each corner (anticlockwise)
ZR = ZG + 7.0
K.band('stone', INNER, ZG - 3.0, ZR, WALL)
K.band('lime', OUTER, ZR - 1.0, ZR - 0.6, 0.3)
K.band('stone', offset_outline(OUTER, 0.0), ZG - 3.0, ZG + 1.2, 0.8)
for ax, ay in OUTER:
    K.box('lime', ax - 0.6, ay - 0.6, ax + 0.6, ay + 0.6, ZG - 3.0, ZR + 1.3)
MER = offset_outline(OUTER, -0.6)
K.merlons(MER, ZR, closed=True, w=3.6, h=1.3, step=5.0, depth=1.2, role='stone')
K.band('lime', INNER, ZR - 0.3, ZR + 0.05, 0.4)
for (ax, ay), (bx, by) in zip(MER, MER[1:] + MER[:1]):
    length = math.hypot(bx - ax, by - ay)
    n = max(1, int(length / 5.0))
    nx, ny = (by - ay) / length, -(bx - ax) / length
    a = math.atan2(by - ay, bx - ax)
    for k in range(1, n):
        x, y = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
        cx, cy = x - nx * 2.0, y - ny * 2.0
        K.turned_box('wood', cx, cy, 1.3, 2.2, ZR, ZR + 0.75, a)
        bar(f'gun{ax:.0f}_{ay:.0f}_{k}', M['bhIron'], PL.p(cx - nx * 1.2, cy - ny * 1.2, ZR + 1.0), PL.p(cx + nx * 2.0, cy + ny * 2.0, ZR + 1.2), 0.6 * S)

# ------------------------------------------------------------------ the officers' quarters inside: two storeys of arches
QX0, QX1, QY0, QY1 = -5.5, 5.5, 1.0, 6.0
K.box('stone', QX0, QY0, QX1, QY1, ZG - 0.3, ZG + 7.6)
OUTQ = [(QX0, QY0), (QX1, QY0), (QX1, QY1), (QX0, QY1)]
K.band('lime', OUTQ, ZG + 3.6, ZG + 4.0, 0.25)
K.band('lime', OUTQ, ZG + 7.2, ZG + 7.6, 0.3)
K.hip('roof', QX0 - 0.3, QY0 - 0.3, QX1 + 0.3, QY1 + 0.3, ZG + 7.6, 1.6, over=0.0)
for x in [QX0 + 1.4 + k * 2.75 for k in range(4)]:
    K.opening('lime', x, QY0, ZG - 0.05, 1.9, 2.9, 0.0, -1.0, 'round', 0.2)
    K.opening('shade', x, QY0, ZG, 1.4, 2.6, 0.0, -1.0, 'round', 0.8)
    K.window(x, QY0, ZG + 4.6, 1.1, 1.9, 0.0, -1.0, shape='round', frame='lime', glass='shade', sill=True, bars=False)
K.box('lime', -0.8, -4.8, 0.8, -3.2, ZG, ZG + 0.6)                     # the flagstaff's step
bar('flagstaff', M['white'], PL.p(0.0, -4.0, ZG + 0.6), PL.p(0.0, -4.0, ZG + 13.0), 0.2 * S)

# ------------------------------------------------------------------ the lower wall ringing the slope, broken where the road climbs
for k in range(40):
    a0, a1 = math.radians(150 + k * 6.0), math.radians(150 + (k + 1) * 6.0)
    if 232 < 150 + k * 6.0 < 308:                              # none across the front, where the hill drops to the sea
        continue
    am = (a0 + a1) / 2
    rr = 31.0
    x, y = rr * math.cos(am), rr * math.sin(am)
    zg = g(x, y)
    K.turned_box('stone', x, y, 1.1, rr * (a1 - a0) + 0.12, zg - 1.5, zg + 1.5 + 0.02 * k, am)
    K.turned_box('lime', x, y, 1.3, rr * (a1 - a0) + 0.12, zg + 1.5 + 0.02 * k, zg + 1.75 + 0.02 * k, am)

# ------------------------------------------------------------------ scrub on the slope, palms at the shore, people
for k in range(30):
    a = rng.uniform(0, 2 * math.pi)
    r = rng.uniform(R0 + 2.0, R1 - 1.0)
    x, y = r * math.cos(a), r * math.sin(a)
    if abs(r - 31.0) > 1.8 and math.hypot(x, y - 2.0) < 39.0 and y > shore(x) + 6.0:
        K.blob('scrub', x, y, g(x, y) + 0.4, rng.uniform(1.0, 1.8), 0.8)
for k, x in enumerate((-20.0, -8.0, 9.0, 21.0)):
    y = shore(x) + 3.2 + rng.uniform(0.0, 0.8)                     # on the beach
    K.palm(x, y, 8.0 + rng.uniform(0, 2), z=g(x, y) - 0.2, name=f'palm{k}')
K.people([(rng.uniform(-4.5, 4.5), rng.uniform(-5.5, -1.0), ZG) for _ in range(4)] + [(rng.uniform(-16.0, 16.0), shore(0.0) + 5.0, 0.4) for _ in range(3)],
         PL.people_scale(), seed=5310)
K.build({'stone': M['bhStone'], 'lime': M['bhLime'], 'roof': M['bhRoof'], 'wood': M['bhWood'], 'shade': M['shadow'],
         'glass': M['shadow'], 'scrub': M['bhScrub'], 'palm': M['palm'], 'trim': M['bhLime']})

# turned a little so a bastion's point leads towards the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('brimstone-hill')
