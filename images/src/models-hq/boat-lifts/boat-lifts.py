# The hydraulic boat lifts of the Canal du Centre in the high-quality look (hq.py, parts.py), laid out in
# metres: Lift no. 1 at Houdeng-Goegnies (1888), lifting barges 15.4 metres in two riveted steel caissons
# side by side, each carried on one great hydraulic ram: one caisson up, level with the upper reach, its
# ram shining below it; the other down in the lower dock with a barge in it; the steel lattice guide
# towers between and beside them, joined by girders at the top; the masonry head wall and the upper reach
# coming in on its high masonry bank with blind arches; the brick machine house; the lower reach's
# copings, a few trees and people.
# Run: blender -b --factory-startup -P boat-lifts.py -- boat-lifts-1024.png 1024 boat-lifts.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(444)
PL = Plan(0.04, origin=(-3.0, 2.0))
S = PL.S
M['blSteel'] = material('blSteel', '#56656b', 0.55, vary='#4e5d63', vary_scale=20, bump=0.05, bump_scale=200)
M['blCaisson'] = banded(material('blCaisson', '#5c6d74', 0.55, vary='#55666d', vary_scale=14), 'X', 1.0 / (1.2 * S), strength=0.15)
M['blGate'] = material('blGate', '#3f4c52', 0.55)
M['blRam'] = material('blRam', '#cfd3d6', 0.22)
M['blStone'] = cavity(masonry('blStone', '#a59d8e', '#857d6f', scale=80.0, vary='#9a9283'), 0.02, 0.45)
M['blBrick'] = cavity(masonry('blBrick', '#9c5a43', '#7a4433', scale=220.0, vary='#8f513c'), 0.02, 0.45)
M['blSlate'] = banded(material('blSlate', '#4b5058', 0.6, vary='#444950', vary_scale=14), 'Z', 1.0 / (0.35 * S), strength=0.2)
M['blHull'] = material('blHull', '#2c3b50', 0.6)
M['blCabin'] = material('blCabin', '#efebe2', 0.7)
M['blPath'] = material('blPath', '#c9c0ad', 0.9, vary='#bdb3a0', vary_scale=40, bump=0.1, bump_scale=300)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def zs(z):
    return PL.p(0.0, 0.0, z).z


def poly(x0, y0, x1, y1):
    return [PL.xy(x, y) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]


def strut(role, a, b, t):
    """A square steel member t metres thick from point a to point b (x, y, z in metres)."""
    p0, p1 = PL.p(*a), PL.p(*b)
    d = (p1 - p0).normalized()
    u = d.cross(Vector((0.0, 0.0, 1.0))) if abs(d.z) < 0.9 else d.cross(Vector((1.0, 0.0, 0.0)))
    u.normalize()
    v = d.cross(u)
    h = t * S / 2
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(p0 + (u * sx + v * sy) * h) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
              [bm.verts.new(p1 + (u * sx + v * sy) * h) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])


# ------------------------------------------------------------------ the lower reach and its dock, the copings
WZ = 0.05
slab('lowerReach', M['water'], poly(-9.6, -45.0, 9.6, 21.8), G - 0.003, zs(WZ), margin=0.02)
for x0, x1 in ((-10.6, -9.6), (9.6, 10.6)):
    slab(f'coping{x0:.0f}', M['blStone'], poly(x0, -45.0, x1, 21.8), G - 0.004, zs(0.8), margin=0.02)
slab('towpathW', M['blPath'], poly(-14.0, -45.0, -10.6, 10.0), G - 0.003, G + 0.0015, margin=0.02)

# ------------------------------------------------------------------ the head wall and the upper reach on its masonry bank
UZ = 16.0
K.box('stone', -10.6, 21.8, 10.6, 24.0, -0.2, UZ + 0.6)
K.cornice('stone', [(-10.6, 21.8), (10.6, 21.8), (10.6, 24.0), (-10.6, 24.0)], UZ + 0.6, out=0.4, h=0.6)
slab('bankFloor', M['blStone'], poly(-11.0, 24.0, 11.0, 60.0), G - 0.004, zs(UZ - 0.4), margin=0.02)
slab('upperReach', M['water'], poly(-9.0, 24.0, 9.0, 60.0), zs(UZ - 0.4), zs(UZ), margin=0.02)
for x0, x1 in ((-11.0, -9.0), (9.0, 11.0)):
    slab(f'towpath{x0:.0f}', M['blPath'], poly(x0, 24.0, x1, 60.0), zs(UZ - 0.4), zs(UZ + 0.6), margin=0.02)
K.row('shade', -11.0, 33.5, -11.0, 24.5, 3, 1.5, 2.4, 10.5, shape='round', depth=0.3)
for y in (24.0, 27.5, 31.0, 34.0):                                                              # its pilaster strips
    K.box('stone', -11.3, y - 0.4, -11.0, y + 0.4, 0.0, UZ + 0.6)
for x in (-8.0, 8.0):                                                                          # the upper gates' frames
    K.box('steel', x - 0.5, 21.4, x + 0.5, 21.8, UZ - 3.6, UZ + 4.0)
K.box('steel', -8.5, 21.4, 8.5, 21.8, UZ + 3.4, UZ + 4.2)


# ------------------------------------------------------------------ the two caissons, one up and one down, and the ram
def caisson(cx, z0):
    """A riveted steel caisson 43 m long round x = cx, its floor at z0: walls, floor, the water in it,
    ribs on its sides, its gates at the ends and the steel cradle under it."""
    inner = [(cx - 2.9, -21.4), (cx + 2.9, -21.4), (cx + 2.9, 21.4), (cx - 2.9, 21.4)]
    K.band('caisson', inner, z0, z0 + 3.4, 0.3)
    K.box('caisson', cx - 2.9, -21.4, cx + 2.9, 21.4, z0, z0 + 0.4)
    K.box('water', cx - 2.9, -21.4, cx + 2.9, 21.4, z0 + 0.4, z0 + 2.9)
    for k in range(-10, 11):
        y = 2.0 * k
        for side in (-1, 1):
            x = cx + side * 3.2
            K.box('caisson', x - 0.12 + side * 0.06, y - 0.15, x + 0.12 + side * 0.06, y + 0.15, z0 - 0.3, z0 + 3.5)
    K.box('caisson', cx - 3.4, -21.7, cx + 3.4, 21.7, z0 + 3.4, z0 + 3.6)
    for y0, y1 in ((-21.9, -21.7), (21.7, 21.9)):
        K.box('gate', cx - 2.6, y0, cx + 2.6, y1, z0 + 0.2, z0 + 3.9)
    K.box('steel', cx - 2.2, -18.0, cx + 2.2, 18.0, z0 - 1.6, z0)
    for y in (-16.0, -8.0, 0.0, 8.0, 16.0):
        K.box('steel', cx - 3.0, y - 0.3, cx + 3.0, y + 0.3, z0 - 1.4, z0)


DOWN, UP = -3.9, 3.9
caisson(DOWN, WZ - 2.9)
caisson(UP, UZ - 2.9)
lathe('ram', M['blRam'], [(1.0 * S, 0.0), (1.0 * S, (UZ - 4.5 - WZ) * S), (0.0, (UZ - 4.5 - WZ) * S)], PL.p(UP, 0.0, WZ), segs=32, smooth=True)
lathe('ramGland', M['blSteel'], [(1.5 * S, 0.0), (1.5 * S, 1.2 * S), (0.0, 1.2 * S)], PL.p(UP, 0.0, WZ - 0.2), segs=32)

# ------------------------------------------------------------------ a barge in the lower caisson
K.box('hull', DOWN - 2.3, -15.0, DOWN + 2.3, 15.0, -0.6, 0.75)
K.prism_y('hull', -17.0, -15.0, [(DOWN - 2.3, -0.6), (DOWN + 2.3, -0.6), (DOWN + 2.3, 0.75), (DOWN - 2.3, 0.75)])
K.box('cabin', DOWN - 1.9, 10.0, DOWN + 1.9, 14.5, 0.75, 2.6)
K.box('cabin', DOWN - 1.3, 11.5, DOWN + 1.3, 14.0, 2.6, 4.0)
K.box('hull', DOWN - 2.0, 10.0, DOWN + 2.0, 14.8, 2.6, 2.75)
for y in (11.0, 12.5, 14.0):
    K.opening('glass', DOWN - 1.9, y, 1.4, 0.8, 0.7, -1.0, 0.0, 'rect', 0.2)
K.box('hull', DOWN - 2.0, -14.0, DOWN + 2.0, 9.0, 0.75, 1.1)


# ------------------------------------------------------------------ the steel lattice guide towers and the girders over them
TOP = 25.0


def tower(cx, cy, w):
    """A lattice tower w metres square: four corner posts, braces every 3 m and crossed diagonals in
    each face, from the water to TOP."""
    h = w / 2
    corners = [(cx - h, cy - h), (cx + h, cy - h), (cx + h, cy + h), (cx - h, cy + h)]
    for x, y in corners:
        K.box('steel', x - 0.2, y - 0.2, x + 0.2, y + 0.2, -0.2, TOP)
    K.box('stone', cx - h - 0.5, cy - h - 0.5, cx + h + 0.5, cy + h + 0.5, -0.2, 1.2)
    levels = [1.2 + 3.0 * k for k in range(9)] + [TOP]
    for (xa, ya), (xb, yb) in zip(corners, corners[1:] + corners[:1]):
        for k, z in enumerate(levels[:-1]):
            z1 = levels[k + 1]
            strut('steel', (xa, ya, z), (xb, yb, z), 0.18)
            strut('steel', (xa, ya, z), (xb, yb, z1), 0.12)
            strut('steel', (xb, yb, z), (xa, ya, z1), 0.12)
    K.box('steel', cx - h - 0.3, cy - h - 0.3, cx + h + 0.3, cy + h + 0.3, TOP, TOP + 0.4)


def girder(a, b):
    """A lattice girder at the towers' tops from (x, y) a to b: two chords and a zigzag of diagonals."""
    (xa, ya), (xb, yb) = a, b
    n = max(2, int(math.hypot(xb - xa, yb - ya) / 2.4))
    strut('steel', (xa, ya, TOP - 2.2), (xb, yb, TOP - 2.2), 0.3)
    strut('steel', (xa, ya, TOP), (xb, yb, TOP), 0.3)
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        z0, z1 = (TOP - 2.2, TOP) if k % 2 == 0 else (TOP, TOP - 2.2)
        strut('steel', (xa + (xb - xa) * t0, ya + (yb - ya) * t0, z0), (xa + (xb - xa) * t1, ya + (yb - ya) * t1, z1), 0.16)


ROWS = (-8.4, 0.0, 8.4)
for x in ROWS:
    for y in (-12.0, 12.0):
        tower(x, y, 1.2 if x == 0.0 else 1.6)
    girder((x, -12.0), (x, 12.0))
for y in (-12.0, 12.0):
    girder((-8.4, y), (8.4, y))

# ------------------------------------------------------------------ the brick machine house
HX0, HX1, HY0, HY1 = 12.5, 21.0, -20.0, -9.0
HC = (HX0 + HX1) / 2
K.box('brick', HX0, HY0, HX1, HY1, -0.2, 8.0)
K.band('stone', [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)], -0.2, 0.9, 0.15)
K.cornice('stone', [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)], 8.0, out=0.4, h=0.5)
K.prism_y('slate', HY0 - 0.5, HY1 + 0.5, [(HX0 - 0.6, 7.9), (HX1 + 0.6, 7.9), (HC, 11.8)])
K.relief('brick', HC, HY0, 0.0, -1.0, -0.4, 0.0, [(-4.25, 8.0), (4.25, 8.0), (0.0, 11.4)])
K.relief('brick', HC, HY1, 0.0, 1.0, -0.4, 0.0, [(4.25, 8.0), (-4.25, 8.0), (0.0, 11.4)])
for y in (-17.5, -14.5, -11.5):
    K.window(HX0, y, 2.2, 1.6, 3.6, -1.0, 0.0, shape='round')
for x in (HC - 2.6, HC + 2.6):
    K.window(x, HY0, 2.2, 1.5, 3.6, 0.0, -1.0, shape='round')
K.portal(HC, HY0, 0.0, 1.8, 3.2, 0.0, -1.0, orders=1, shape='round')
K.opening('shade', HC, HY0, 8.8, 1.2, 1.2, 0.0, -1.0, 'round', 0.3)
K.box('brick', 18.0, -12.5, 19.5, -11.0, 10.0, 13.5)                                              # its chimney
slab('houseYard', M['blPath'], poly(11.0, -26.0, 23.0, -20.0), G - 0.003, G + 0.0015, margin=0.02)

# ------------------------------------------------------------------ trees and people
for x, y in ((-24.0, -14.0), (-27.0, -6.0), (24.0, -2.0), (26.0, -12.0), (16.0, 3.0)):
    if PL.r(x, y) + 3.0 < PL.reach - 0.3:
        tree(f'tree{x:.0f}{y:.0f}', *PL.xy(x, y), h=rng.uniform(7.0, 9.0) * S, r=3.0 * S, mat='leaf')
K.people([(rng.uniform(-13.5, -11.0), rng.uniform(-28.0, 0.0)) for _ in range(5)] + [(rng.uniform(13.0, 20.0), rng.uniform(-24.0, -21.0)) for _ in range(3)]
         + [(-10.1, y, 0.8) for y in (-20.0, -14.0)], PL.people_scale(), seed=444)

K.build({'steel': M['blSteel'], 'caisson': M['blCaisson'], 'gate': M['blGate'], 'water': M['water'], 'stone': M['blStone'], 'brick': M['blBrick'],
         'slate': M['blSlate'], 'hull': M['blHull'], 'cabin': M['blCabin'], 'glass': M['window'], 'shade': M['shadow'], 'dark': M['shadow'],
         'trim': M['blStone'], 'door': M['door']})

R = Matrix.Rotation(math.radians(25.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('boat-lifts')
