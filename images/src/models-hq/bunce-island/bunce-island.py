# Bunce Island in the Sierra Leone River, in the high-quality look (hq.py, parts.py), laid out in metres: the
# ruins of the slave-trade fort on the small island, kept as a place of memory. Along the river front the
# broken battery wall of brown stone with its embrasures and the old iron cannon lying in them; behind, the
# roofless two-storey shell of the factor's house with its empty doors and windows, a tree grown up inside
# it; the little vaulted powder magazine, still whole; the low ruined walls of the yards behind; the stump
# of a bastion at the battery's end. Around them the island's grass, its sandy shore and mangroves, big
# trees, the wooden jetty with a pirogue, and the river all round. The ground is one piece with the base.
# Run: blender -b --factory-startup -P bunce-island.py -- bunce-island-1024.png 1024 bunce-island.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1670)
PL = Plan(0.0564, origin=(0.0, 1.0))
S = PL.S
M['biStone'] = masonry('biStone', '#8f7b66', '#6b5d4f', scale=70, rough=0.9, vary='#83705c')
M['biLime'] = cavity(material('biLime', '#cdbfa3', 0.85, vary='#c1b394', vary_scale=20, bump=0.2, bump_scale=200), 0.02, 0.5)
M['biIron'] = material('biIron', '#463a31', 0.6, vary='#3c322b', vary_scale=30, metallic=0.4)
M['biWood'] = material('biWood', '#7a6048', 0.85, vary='#6e5640', vary_scale=20)
M['biBoat'] = material('biBoat', '#3f78a8', 0.6)
M['biBoatTrim'] = material('biBoatTrim', '#efc54a', 0.6)
M['biShade'] = material('biShade', '#3d3832', 0.9)
M['biLeaf'] = material('biLeaf', '#3f7a38', 0.8, vary='#4a8642', vary_scale=14, bump=0.3, bump_scale=160)
M['biMangrove'] = material('biMangrove', '#2f5f33', 0.85, vary='#386b3b', vary_scale=12, bump=0.3, bump_scale=160)
M['biTrunk'] = material('biTrunk', '#9a8a76', 0.9, vary='#8c7c68', vary_scale=10, bump=0.4, bump_scale=120)
M['biRoot'] = material('biRoot', '#5e5040', 0.9)

M['biGrass'] = material('biGrass', '#78a74a', 0.9, vary='#6b9a43', vary_scale=8, bump=0.3, bump_scale=200)
M['biEarth'] = material('biEarth', '#b49a76', 0.92, vary='#a88e6a', vary_scale=18, bump=0.4, bump_scale=300)
M['biSand'] = material('biSand', '#d8c49c', 0.92, vary='#ccb88f', vary_scale=24, bump=0.4, bump_scale=300)
M['biMud'] = material('biMud', '#8c7a5c', 0.9, vary='#807052', vary_scale=14)
M['biRiver'] = material('biRiver', '#4f8794', 0.08, vary='#5a929e', vary_scale=5, bump=0.05, bump_scale=30, coat=0.5)

ZI = 0.9                                         # the island's ground
ZW = -0.5                                        # the river
AX, AY, CY = 24.0, 16.0, 1.5                     # the island's half length and width, its middle


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def shape(x, y):
    """Under 1 on the island, 1 at its shore."""
    return (abs(x / AX) ** 2.4 + abs((y - CY) / AY) ** 2.4) ** (1 / 2.4) - 0.03 * math.sin(x * 0.35 + 0.6) * math.cos(y * 0.3)


def g(x, y):
    return ZW + (ZI - ZW) * smooth((1.0 - shape(x, y)) / 0.13)


def on_path(x, y):
    return abs(x - 8.8) < 1.1 and -12.0 < y < -8.5 or abs(y + 9.6) < 1.0 and -2.0 < x < 9.6 or abs(x + 1.0) < 1.0 and -9.6 < y < 2.0


NAMES = ['biGrass', 'biEarth', 'biSand', 'biMud', 'biRiver']
GRASS, EARTH, SAND, MUD, RIVER = range(len(NAMES))


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    zm = z / S
    if zm < ZW + 0.12:
        return RIVER
    if zm < ZW + 0.55:
        return MUD
    if zm < ZI - 0.2:
        return SAND
    if on_path(mx, my) or -7.6 < my < -3.0 and -15.0 < mx < 14.0:
        return EARTH
    return GRASS


land = ground_tile(lambda x, y: g(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in NAMES], pick, rings=330, segs=920)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def ruin_wall(x0, y0, x1, y1, t, top, holes=(), ragged=0.5, chunk=1.4, role='stone', z0=ZI - 0.4):
    """A ruined wall t thick from (x0, y0) to (x1, y1), its face to the right of that line, its top broken
    into uneven lengths about `top`, and cut right through by holes given as (u along it, sill, width, height)."""
    length = math.hypot(x1 - x0, y1 - y0)
    a = math.atan2(y1 - y0, x1 - x0)
    dx, dy = (x1 - x0) / length, (y1 - y0) / length
    nx, ny = dy, -dx
    tops = [top + rng.uniform(-ragged, ragged) for _ in range(int(length / chunk) + 2)]
    cuts = {0.0, length} | {round(k * chunk, 4) for k in range(1, int(length / chunk) + 1) if k * chunk < length}
    for u, sill, w, h in holes:
        cuts |= {u - w / 2, u + w / 2}
    cuts = sorted(c for c in cuts if 0.0 <= c <= length)
    for ua, ub in zip(cuts, cuts[1:]):
        if ub - ua < 1e-3:
            continue
        um = (ua + ub) / 2
        zt = tops[int(um / chunk)]
        spans, z = [], z0
        for u, sill, w, h in sorted(holes, key=lambda hole: hole[1]):
            if u - w / 2 <= ua + 1e-6 and ub - 1e-6 <= u + w / 2:
                if sill > z + 0.05:
                    spans.append((z, sill))
                z = max(z, sill + h)
        if zt > z + 0.15:
            spans.append((z, zt))
        cx, cy = x0 + dx * um - nx * t / 2, y0 + dy * um - ny * t / 2
        for za, zb in spans:
            K.turned_box(role, cx, cy, ub - ua, t, za, zb, a)


def cannon(x, y, a, name):
    """An old iron gun lying on a low stone block, its muzzle to the river."""
    K.turned_box('lime', x, y, 0.9, 1.4, ZI - 0.3, ZI + 0.35, a)
    prof = [(0.0, -0.35), (0.11, -0.33), (0.07, -0.22), (0.25, -0.12), (0.28, 0.0), (0.28, 0.55), (0.25, 0.62), (0.24, 1.3), (0.22, 1.36),
            (0.19, 2.35), (0.23, 2.45), (0.2, 2.6), (0.09, 2.6), (0.09, 2.3), (0.0, 2.3)]
    lathe(name, M['biIron'], [(r * S, z * S) for r, z in prof], (0, 0, 0), segs=16,
          matrix=Matrix.Translation(PL.p(x, y, ZI + 0.62)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((0.0, 0.9 * S, 0.0)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))


# ------------------------------------------------------------------ the battery along the river: its broken wall, embrasures and cannon
GUNS = [-13.8, -9.8, -5.8, 3.4, 7.4, 11.2]
ruin_wall(-17.0, -7.6, 14.5, -7.6, 1.3, ZI + 2.5, holes=[(u + 17.0, ZI + 0.95, 1.4, 10.0) for u in GUNS] + [(16.0, ZI - 0.4, 2.0, 10.0)], ragged=0.55)
for k, x in enumerate(GUNS):
    cannon(x, -8.9, 0.0, f'gun{k}')
for k in range(9):                                                   # the stump of a round bastion at the battery's end
    a0, a1 = math.radians(60 + 33 * k), math.radians(60 + 33 * (k + 1))
    p0 = (-17.8 + 3.0 * math.cos(a0), -4.6 + 3.0 * math.sin(a0))
    p1 = (-17.8 + 3.0 * math.cos(a1), -4.6 + 3.0 * math.sin(a1))
    ruin_wall(p1[0], p1[1], p0[0], p0[1], 1.0, ZI + 1.6, ragged=0.6, chunk=0.95, z0=-0.8)
ruin_wall(14.5, -7.6, 14.5, -3.6, 1.3, ZI + 2.0, ragged=0.6)
WP = [(14.6, -9.4), (17.3, -9.4), (17.3, -6.6), (14.6, -6.6)]           # the stump of the watch platform
for (ax, ay), (bx, by) in zip(WP, WP[1:] + WP[:1]):
    ruin_wall(bx, by, ax, ay, 0.8, ZI + 2.6, ragged=0.7, chunk=1.0, z0=-0.8)

# ------------------------------------------------------------------ the factor's house: a roofless two-storey shell, a tree grown up inside
HX0, HX1, HY0, HY1, T = -8.0, 8.0, 1.5, 9.5, 0.75
LOW, UP = ZI + 1.0, ZI + 4.7
BAYS = [16.0 * (k + 0.5) / 7 for k in range(7)]
front = [(u, LOW, 1.05, 1.8) for u in BAYS if abs(u - 8.0) > 0.1] + [(8.0, ZI - 0.4, 1.4, 3.2)] + [(u, UP, 1.05, 1.8) for u in BAYS]
ruin_wall(HX0, HY0, HX1, HY0, T, ZI + 8.2, holes=front, ragged=0.55)
ruin_wall(HX1, HY1, HX0, HY1, T, ZI + 5.6, holes=[(u, LOW, 1.05, 1.8) for u in (3.0, 8.0, 13.0)] + [(8.0, UP, 1.05, 1.8)], ragged=1.2)
side = [(u, z, 1.05, 1.8) for u in (2.8, 5.2) for z in (LOW, UP)]
ruin_wall(HX0, HY1, HX0, HY0, T, ZI + 7.0, holes=side, ragged=0.9)
ruin_wall(HX1, HY0, HX1, HY1, T, ZI + 7.6, holes=side, ragged=0.6)
K.band('lime', [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)], ZI + 4.1, ZI + 4.35, 0.12)        # the string course between the floors
for x in (HX0 + 0.9, 0.0, HX1 - 0.9):
    K.box('stone', x - 0.35, HY0 + 0.6, x + 0.35, HY1 - 0.6, ZI - 0.4, ZI + 0.25)                 # the floor's sleeper walls

# ------------------------------------------------------------------ the powder magazine, vaulted and still whole
MX0, MX1, MY0, MY1 = 10.6, 16.8, 2.8, 7.4
K.box('stone', MX0, MY0, MX1, MY1, ZI - 0.4, ZI + 2.8)
K.prism_x('stone', MX0 - 0.15, MX1 + 0.15, [(MY0 - 0.15, ZI + 2.75)] + [((MY0 + MY1) / 2 - 2.45 * math.cos(math.pi * k / 10), ZI + 2.75 + 1.6 * math.sin(math.pi * k / 10)) for k in range(1, 10)] + [(MY1 + 0.15, ZI + 2.75)])
K.opening('lime', 13.7, MY0, ZI - 0.2, 1.6, 2.4, 0.0, -1.0, 'arch', 0.3)
K.opening('shade', 13.7, MY0, ZI - 0.1, 1.1, 2.1, 0.0, -1.0, 'arch', 0.4)

# ------------------------------------------------------------------ the yards behind: low broken walls
ruin_wall(-15.0, 15.5, -15.0, 11.0, 0.8, ZI + 1.5, ragged=0.5)
ruin_wall(-15.0, 11.0, -9.0, 11.0, 0.8, ZI + 1.6, ragged=0.5)
ruin_wall(8.5, 11.0, 14.5, 11.0, 0.8, ZI + 1.5, ragged=0.5)
ruin_wall(14.5, 11.0, 14.5, 15.0, 0.8, ZI + 1.4, ragged=0.5)
ruin_wall(-6.0, 16.0, 6.0, 16.0, 0.8, ZI + 1.2, ragged=0.5)

# ------------------------------------------------------------------ trees, mangroves, the jetty and a pirogue


def big_tree(x, y, h, r):
    """A broad tree: its pale trunk and a crown of soft blobs."""
    cylinder(f'tree{x:+.0f}{y:+.0f}', M['biTrunk'], 0.45 * S, h * 0.6 * S, PL.p(x, y, ZI - 0.2), segs=10, r2=0.3 * S)
    K.blob('leaf', x, y, h * 0.78, r, 0.62)
    for k in range(5):
        a = 2 * math.pi * k / 5 + rng.uniform(-0.3, 0.3)
        K.blob('leaf', x + r * 0.62 * math.cos(a), y + r * 0.62 * math.sin(a), h * 0.72 + rng.uniform(-0.3, 0.5), r * 0.55, 0.8)


for x, y, h, r in ((-12.5, 13.5, 11.0, 3.8), (11.0, 13.5, 10.0, 3.4), (-19.0, 4.0, 8.5, 2.8), (19.0, 8.0, 8.0, 2.6), (5.0, 7.6, 12.0, 3.2)):
    big_tree(x, y, h, r)


def mangrove(x, y):
    """A mangrove at the water's edge: a low dark crown up on arching roots."""
    z = g(x, y)
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.3
        bar(f'mroot{x:+.1f}{y:+.1f}{k}', M['biRoot'], PL.p(x + 1.1 * math.cos(a), y + 1.1 * math.sin(a), z - 0.3), PL.p(x, y, z + 1.3), 0.12 * S)
    K.blob('mangrove', x, y, z + 2.0, 1.6, 0.6)


for x, y in ((-21.0, -3.5), (-20.2, -8.0), (-16.5, -11.2), (20.5, -2.0), (19.8, -6.0), (-21.5, 8.0), (21.5, 3.5)):
    mangrove(x, y)
for x, y in ((8.8, -11.5), (8.8, -14.0), (8.8, -16.5), (8.8, -19.0)):
    for s in (-1, 1):
        cylinder(f'post{y:+.0f}{s}', M['biWood'], 0.14 * S, 2.6 * S, PL.p(x + s * 0.75, y, ZW - 1.2), segs=8)
K.box('wood', 8.0, -19.6, 9.6, -10.5, ZI - 0.12, ZI + 0.06)
bm = K.bm('boat')
hull = [(10.6, -18.6), (11.4, -17.6), (11.5, -14.8), (11.0, -13.6), (10.5, -14.8), (10.4, -17.6)]
keel = [(10.8, -18.3), (11.2, -17.5), (11.25, -15.0), (11.0, -14.0), (10.75, -15.0), (10.65, -17.5)]
add_prism(bm, [bm.verts.new(PL.p(x, y, ZW + 0.55)) for x, y in hull], [bm.verts.new(PL.p(x, y, ZW - 0.25)) for x, y in keel])
K.band('boatTrim', hull, ZW + 0.45, ZW + 0.6, 0.04)

SPOTS = [(-11.5, -10.0), (-4.0, -10.4), (1.2, -9.8), (5.4, -10.8), (-1.0, -1.0), (2.5, -4.5), (8.8, -15.5, ZI + 0.06), (8.6, -12.0, ZI + 0.06), (-11.0, 5.5)]
K.people(SPOTS, PL.people_scale(), seed=1670)
K.build({'stone': M['biStone'], 'lime': M['biLime'], 'wood': M['biWood'], 'shade': M['biShade'], 'leaf': M['biLeaf'], 'mangrove': M['biMangrove'],
         'boat': M['biBoat'], 'boatTrim': M['biBoatTrim']})

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('bunce-island')
