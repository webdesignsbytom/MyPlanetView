# Port Royal, Jamaica, in the high-quality look (hq.py, parts.py), laid out in metres: Fort Charles, the
# English brick fort of the 1650s at the end of the Palisadoes, standing for the old town the 1692
# earthquake drowned. Its red brick ramparts round the parade, the limestone cordon along their tops, the
# parapet cut with embrasures and the black cannon on their carriages looking out through them; the
# old artillery store inside, Nelson's Quarterdeck, the timber walk along the north wall; outside, the
# Giddy House, the little brick store the 1907 earthquake left tilted half into the sand; the sand and
# grass of the spit, palms, the harbour's water behind, people. The town's other remains are left out.
# The ground is one piece with the base (ground_tile): the harbour runs out over the edge.
# Run: blender -b --factory-startup -P port-royal.py -- port-royal-1024.png 1024 port-royal.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5307)
PL = Plan(0.027, origin=(4.0, 2.0))
S = PL.S
M['prBrick'] = masonry('prBrick', '#a5563c', '#7f402d', scale=90, rough=0.88, vary='#94492f')
M['prStone'] = material('prStone', '#e4dccb', 0.8, vary='#d6cdba', vary_scale=20, bump=0.2, bump_scale=200)
M['prTile'] = banded(material('prTile', '#8c4a36', 0.75, vary='#7d412f', vary_scale=14, bump=0.2, bump_scale=200), 'Z', 1.0 / (0.3 * S), strength=0.3)
M['prWood'] = material('prWood', '#6e5038', 0.8, vary='#5f4430', vary_scale=20)
M['prIron'] = material('prIron', '#26272a', 0.45, metallic=0.5)
M['prSand'] = material('prSand', '#dcc99e', 0.92, vary='#cfbb8e', vary_scale=24, bump=0.4, bump_scale=300)
M['prGrass'] = material('prGrass', '#8fae58', 0.9, vary='#7f9f4c', vary_scale=6, bump=0.3, bump_scale=200)
M['prParade'] = material('prParade', '#c9b893', 0.92, vary='#bcaa84', vary_scale=14, bump=0.4, bump_scale=400)
M['prSea'] = material('prSea', '#3f8496', 0.08, vary='#4a91a2', vary_scale=5, bump=0.05, bump_scale=30, coat=0.5)
M['palm'] = material('prPalm', '#4f8a3c', 0.8, vary='#457b34', vary_scale=8)
M['trunk'] = material('prTrunk', '#8a7458', 0.9, vary='#7b664c', vary_scale=10, bump=0.4, bump_scale=150)
Z0 = 0.2                                   # the spit's level, metres over the base

# the fort's outline: a pointed front to the old harbour mouth, bastioned corners (anticlockwise)
OUTER = [(-31.0, -19.0), (-6.0, -21.0), (0.0, -28.0), (6.0, -21.0), (31.0, -19.0), (35.0, 6.0), (16.0, 25.0), (-19.0, 24.0), (-35.0, 5.0)]
WALL = 7.0                                 # the ramparts' width
INNER = offset_outline(OUTER, -WALL)
ZR = Z0 + 5.6                              # the rampart walk
APRON = offset_outline(OUTER, 4.0)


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
    return 41.0 + 2.0 * math.sin(x * 0.09 + 1.0) + 1.0 * math.sin(x * 0.23)


def g(x, y):
    """Metres over the base: the spit level, sloping down a beach into the harbour behind."""
    return Z0 - 0.9 * smooth((y - shore(x) + 4.0) / 6.0)


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if z < 0.0:
        return 3
    if my > shore(mx) - 5.0:
        return 1
    if inside(INNER, mx, my):
        return 2
    if inside(APRON, mx, my) or (abs(my + 6.0) < 2.0 and 30.0 < mx < 40.0):
        return 1                                               # the sand trodden round the walls, the track to the Giddy House
    return 0


land = ground_tile(lambda x, y: g(x / S + PL.ox, y / S + PL.oy) * S, [M['prGrass'], M['prSand'], M['prParade'], M['prSea']], pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the ramparts, the cordon, the parapet and its embrasures
K.band('brick', INNER, Z0 - 0.4, ZR, WALL)
K.band('stone', OUTER, ZR - 0.9, ZR - 0.5, 0.3)
K.band('stone', OUTER, Z0 - 0.4, Z0 + 0.5, 0.35)
MER = offset_outline(OUTER, -0.6)
K.merlons(MER, ZR, closed=True, w=4.4, h=1.3, step=5.8, depth=1.2, role='brick')
K.band('stone', INNER, ZR - 0.3, ZR + 0.05, 0.4)
for ax, ay in OUTER:                                            # the limestone quoins at the corners
    K.box('stone', ax - 0.7, ay - 0.7, ax + 0.7, ay + 0.7, Z0 - 0.4, ZR + 1.35)
# the cannon in the embrasures, on their carriages, looking out
for (ax, ay), (bx, by) in zip(MER, MER[1:] + MER[:1]):
    length = math.hypot(bx - ax, by - ay)
    n = max(1, int(length / 5.8))
    nx, ny = (by - ay) / length, -(bx - ax) / length            # outward, the ring running anticlockwise
    a = math.atan2(by - ay, bx - ax)
    for k in range(1, n):
        x, y = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
        cx, cy = x - nx * 2.2, y - ny * 2.2
        K.turned_box('wood', cx, cy, 1.4, 2.4, ZR, ZR + 0.8, a)
        for sx in (-1, 1):
            K.turned_box('iron', cx + sx * 0.6 * math.cos(a) - nx * 0.6, cy + sx * 0.6 * math.sin(a) - ny * 0.6, 0.3, 0.9, ZR, ZR + 0.95, a)
        bar(f'gun{ax:.0f}_{k}', M['prIron'], PL.p(cx - nx * 1.3, cy - ny * 1.3, ZR + 1.05), PL.p(cx + nx * 2.1, cy + ny * 2.1, ZR + 1.25), 0.62 * S)

# ------------------------------------------------------------------ the old artillery store inside, Nelson's Quarterdeck along the north wall
AX0, AX1, AY0, AY1 = -14.0, 2.0, 2.0, 10.0
K.box('brick', AX0, AY0, AX1, AY1, Z0 - 0.3, Z0 + 5.0)
K.band('stone', [(AX0, AY0), (AX1, AY0), (AX1, AY1), (AX0, AY1)], Z0 + 4.6, Z0 + 5.0, 0.25)
K.hip('tile', AX0 - 0.5, AY0 - 0.5, AX1 + 0.5, AY1 + 0.5, Z0 + 5.0, 3.0, over=0.0)
for x in (-11.5, -8.0, -4.5, -1.0):
    K.window(x, AY0, Z0 + 1.6, 1.3, 2.0, 0.0, -1.0, shape='round', frame='stone', glass='glass', sill=True, bars=True)
K.opening('door', -6.2, AY0, Z0, 1.4, 2.6, 0.0, -1.0, 'round', 0.3)
QX0, QX1, QY = -14.0, 10.0, 15.0
K.box('wood', QX0, QY - 2.2, QX1, QY + 0.6, ZR - 0.3, ZR)
for x in [QX0 + 0.3 + k * 3.0 for k in range(9)]:
    K.box('wood', x - 0.2, QY - 2.1, x + 0.2, QY - 1.7, Z0, ZR - 0.3)
    K.box('wood', x - 0.08, QY - 2.15, x + 0.08, QY - 2.0, ZR, ZR + 1.0)
K.box('wood', QX0, QY - 2.2, QX1, QY - 2.0, ZR + 0.9, ZR + 1.05)
for k in range(8):                                              # the steps up to it
    K.box('wood', QX1 + 0.2 + k * 0.6, QY - 2.2, QX1 + 0.8 + k * 0.6, QY - 0.4, Z0, ZR - 0.3 - k * (ZR - Z0 - 0.3) / 8)
K.build({'brick': M['prBrick'], 'stone': M['prStone'], 'tile': M['prTile'], 'wood': M['prWood'], 'iron': M['prIron'],
         'glass': M['window'], 'door': M['prWood'], 'shade': M['shadow'], 'palm': M['palm'], 'trim': M['prStone']})

# ------------------------------------------------------------------ the Giddy House: the brick store tilted half into the sand
GH = Kit(PL)
HX, HY = 45.0, -6.0
GH.box('brick', HX - 6.0, HY - 3.5, HX + 6.0, HY + 3.5, Z0 - 2.5, Z0 + 4.2)
GH.band('stone', [(HX - 6.0, HY - 3.5), (HX + 6.0, HY - 3.5), (HX + 6.0, HY + 3.5), (HX - 6.0, HY + 3.5)], Z0 + 3.8, Z0 + 4.2, 0.25)
GH.hip('tile', HX - 6.5, HY - 4.0, HX + 6.5, HY + 4.0, Z0 + 4.2, 2.6, over=0.0)
for x in (HX - 3.0, HX + 3.0):
    GH.opening('shade', x, HY - 3.5, Z0 + 0.6, 1.4, 2.4, 0.0, -1.0, 'round', 0.4)
GH.opening('shade', HX + 6.0, HY, Z0 + 0.4, 1.6, 2.6, 1.0, 0.0, 'round', 0.4)
before_gh = set(bpy.data.objects)
GH.build({'brick': M['prBrick'], 'stone': M['prStone'], 'tile': M['prTile'], 'shade': M['shadow']}, name='giddy')
pivot = PL.p(HX - 6.0, HY, Z0)
T = Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(-24.0), 4, 'Y') @ Matrix.Translation(-pivot)
for ob in set(bpy.data.objects) - before_gh:
    ob.matrix_world = T @ ob.matrix_world

# ------------------------------------------------------------------ palms along the spit, people
P2 = Kit(PL)
for k, (x, y, h) in enumerate(((-41.0, -10.0, 9.0), (-42.0, 4.0, 8.0), (-34.0, 22.0, 9.5), (-16.0, 33.0, 8.5), (10.0, 34.0, 9.0),
                               (30.0, 28.0, 8.0), (42.0, 12.0, 9.0), (28.0, -32.0, 8.0), (-22.0, -32.0, 8.5))):
    P2.palm(x, y, h, z=g(x, y) - 0.2, name=f'palm{k}')
P2.people([(rng.uniform(-20.0, 20.0), rng.uniform(-12.0, 0.0), Z0) for _ in range(5)] + [(rng.uniform(-10.0, 8.0), QY - 1.2, ZR) for _ in range(3)]
          + [(rng.uniform(30.0, 40.0), rng.uniform(-30.0, -14.0), Z0) for _ in range(3)], PL.people_scale(), seed=5307)
P2.build({'palm': M['palm']})

# turned so the fort's point faces the camera
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('port-royal')
