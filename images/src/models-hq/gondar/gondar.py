# Fasilides' Castle in Fasil Ghebbi, Gondar, in the high-quality look (hq.py, parts.py), laid out in metres:
# the castle Emperor Fasilides built about 1640, of rough brown basalt in lime mortar dressed with red tuff.
# The two-storey main block with its plinth, string course and crenellated parapet of rounded merlons; its
# round-arched windows and doors framed in red tuff, the arched loggia of the upper floor, the portal at the
# head of its stair; the three round corner towers, each with its own merlons and its stone dome and finial;
# the tall square keep rising three storeys more over the back corner, its windows, its balcony on corbels,
# its merlons and its little domed watch turret; the stair tower; a stretch of the compound's wall with its
# merlons, the lawn and paths, the old trees and people. The compound's other castles are left out.
# Run: blender -b --factory-startup -P gondar.py -- gondar-1024.png 1024 gondar.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(1640)
PL = Plan(0.053, origin=(1.0, 2.0))
S = PL.S
bpy.data.objects['turf'].data.materials[0] = M['lawn']   # hq.py paints the rim as the ground meeting it
M['gdBasalt'] = cavity(masonry('gdBasalt', '#7a6656', '#4f433a', scale=46.0, rough=0.92, vary='#6d5a4c'), 0.03, 0.4)
M['gdTuff'] = cavity(material('gdTuff', '#a8573b', 0.85, vary='#94492f', vary_scale=12, bump=0.3, bump_scale=200), 0.02, 0.45)
M['gdDome'] = cavity(masonry('gdDome', '#8e6250', '#5f4538', scale=70.0, rough=0.9, vary='#7f5546'), 0.03, 0.45)
M['gdPath'] = material('gdPath', '#cdb796', 0.9, vary='#bea783', vary_scale=20, bump=0.2, bump_scale=300)
M['gdDoor'] = material('gdDoor', '#4a3423', 0.8, vary='#3c2a1c', vary_scale=40, bump=0.1)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

X0, X1, Y0, Y1 = -15.0, 13.0, -8.0, 8.0     # the main block
ZT = 13.0                                   # its parapet's foot
MAIN = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]


def gondar_merlons(pts, z, closed=True, w=0.85, h=1.1, step=1.6, depth=0.6, role='basalt'):
    """The Gondarine crenellations: square merlons, each with a rounded cap."""
    segs = list(zip(pts, pts[1:])) + ([(pts[-1], pts[0])] if closed else [])
    for (ax, ay), (bx, by) in segs:
        length = math.hypot(bx - ax, by - ay)
        a = math.atan2(by - ay, bx - ax)
        n = max(1, int(length / step))
        for k in range(n):
            t = (k + 0.5) / n
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            K.turned_box(role, x, y, w, depth, z - 0.1, z + h, a)
            K.blob('tuff', x, y, z + h, w * 0.52, 0.75)


def round_tower(name, cx, cy, r, h):
    lathe(name, M['gdBasalt'], [(r * S, 0.0), (r * S, h * S)], PL.p(cx, cy, -0.2), segs=32)
    lathe(name + 'Plinth', M['gdTuff'], [((r + 0.3) * S, 0.0), ((r + 0.3) * S, 1.2 * S), ((r + 0.15) * S, 1.5 * S), (0.0, 1.5 * S)], PL.p(cx, cy, -0.2), segs=32)
    for z in (6.4, h - 0.6):
        lathe(f'{name}Band{z:.0f}', M['gdTuff'], [((r + 0.25) * S, 0.0), ((r + 0.25) * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(cx, cy, z - 0.25), segs=32)
    ring = [(cx + (r - 0.3) * math.cos(2 * math.pi * k / 10), cy + (r - 0.3) * math.sin(2 * math.pi * k / 10)) for k in range(10)]
    gondar_merlons(ring, h + 0.2, w=0.8, h=1.0, step=1.8, depth=0.5)
    lathe(name + 'Drum', M['gdBasalt'], [((r - 0.9) * S, 0.0), ((r - 0.9) * S, 1.6 * S), (0.0, 1.6 * S)], PL.p(cx, cy, h), segs=28)
    prof = [((r - 0.9) * math.cos(t * math.pi / 2) ** 0.8, (r - 0.6) * 1.05 * math.sin(t * math.pi / 2)) for t in [k / 10 for k in range(11)]]
    lathe(name + 'Dome', M['gdDome'], [(max(rr, 0.0) * S, zz * S) for rr, zz in prof], PL.p(cx, cy, h + 1.6), segs=32, smooth=True)
    top = h + 1.6 + (r - 0.6) * 1.05
    lathe(name + 'Finial', M['gdTuff'], [(0.35 * S, 0.0), (0.45 * S, 0.4 * S), (0.2 * S, 0.8 * S), (0.3 * S, 1.2 * S), (0.0, 1.9 * S)], PL.p(cx, cy, top - 0.15),
          segs=10, smooth=True)
    for k in range(5):                                                                                # its arched windows, two storeys
        a = math.radians(150 + 32 * k)
        c, s_ = math.cos(a), math.sin(a)
        for z, wh in ((2.6, 2.4), (8.0, 2.8)):
            K.opening('tuff', cx + r * c, cy + r * s_, z - 0.35, 1.7, wh + 0.6, c, s_, 'round', 0.32)
            K.opening('dark', cx + r * c, cy + r * s_, z, 1.0, wh, c, s_, 'round', 0.42)


# ------------------------------------------------------------------ the compound: lawn, paths, the wall behind
slab('path', M['gdPath'], [PL.xy(x, y) for x, y in ((-3.2, -40.0), (3.2, -40.0), (3.2, Y0 - 3.2), (-3.2, Y0 - 3.2))], G - 0.002, G + 0.0006, margin=0.006)
slab('apron', M['gdPath'], [PL.xy(x, y) for x, y in ((X0 - 3.0, Y0 - 3.2), (X1 + 3.0, Y0 - 3.2), (X1 + 3.0, Y0 + 0.1), (X0 - 3.0, Y0 + 0.1))], G - 0.002, G + 0.0007,
     margin=0.006)
WY = 18.5
for k in range(6):
    x0 = -15.0 + k * 5.4
    if PL.r(x0 + 2.7, WY) < PL.reach - 3.0:
        K.box('basalt', x0, WY, x0 + 5.4, WY + 1.4, -0.2, 4.2)
        gondar_merlons([(x0, WY + 0.7), (x0 + 5.4, WY + 0.7)], 4.2, closed=False, step=1.8)

# ------------------------------------------------------------------ the main block
K.solid('basalt', MAIN, -0.2, ZT)
K.plinth('tuff', MAIN, h=1.0, out=0.3)
K.string_course('tuff', MAIN, 6.4, out=0.25, h=0.4)
K.band('tuff', MAIN, ZT - 0.5, ZT, 0.35)
gondar_merlons(MAIN, ZT)
K.box('basalt', X0 + 0.6, Y0 + 0.6, X1 - 0.6, Y1 - 0.6, ZT - 0.2, ZT + 0.15)                   # the flat roof
FRONT_X = [X0 + 3.4 + k * 3.4 for k in range(8)]
for k, x in enumerate(FRONT_X):
    if abs(x - (-1.0)) < 2.0:
        continue
    K.opening('tuff', x, Y0, 2.2, 1.9, 3.1, 0.0, -1.0, 'round', 0.32)
    K.opening('dark', x, Y0, 2.5, 1.2, 2.5, 0.0, -1.0, 'round', 0.42)
for k, x in enumerate(FRONT_X):                                                                   # the upper floor's arched loggia
    K.opening('tuff', x, Y0, 7.6, 2.4, 4.0, 0.0, -1.0, 'round', 0.32)
    K.opening('dark', x, Y0, 7.9, 1.7, 3.5, 0.0, -1.0, 'round', 0.5)
    K.relief('tuff', x, Y0, 0.0, -1.0, -0.2, 0.5, [(-1.4, 7.4), (1.4, 7.4), (1.4, 7.75), (-1.4, 7.75)])
for y in (-3.6, 0.4, 4.4):                                                                       # the side's windows
    for z, h in ((2.5, 2.5), (7.9, 3.0)):
        K.opening('tuff', X0, y, z - 0.3, 1.8, h + 0.6, -1.0, 0.0, 'round', 0.32)
        K.opening('dark', X0, y, z, 1.1, h, -1.0, 0.0, 'round', 0.42)
# the portal at the head of its stair
PX = -1.0
K.portal(PX, Y0, 2.4, 2.2, 3.6, 0.0, -1.0, orders=2, shape='round', frame='tuff', inner='basalt', door='door', step=0.45)
for k in range(6):
    K.box('tuff', PX - 2.6, Y0 - 1.1 - (5 - k) * 0.55, PX + 2.6, Y0 - 0.5, -0.2, 0.4 * (k + 1))
K.box('basalt', PX - 3.2, Y0 - 4.4, PX - 2.6, Y0 - 0.5, -0.2, 2.8)
K.box('basalt', PX + 2.6, Y0 - 4.4, PX + 3.2, Y0 - 0.5, -0.2, 2.8)

# ------------------------------------------------------------------ the corner towers
for name, (cx, cy) in (('towerSW', (X0, Y0)), ('towerSE', (X1, Y0)), ('towerNW', (X0, Y1))):
    round_tower(name, cx, cy, 3.4, 16.5)

# ------------------------------------------------------------------ the tall keep over the back corner, its watch turret
KX0, KX1, KY0, KY1 = X1 - 7.5, X1 + 1.5, Y1 - 6.5, Y1 + 2.0
KEEP = [(KX0, KY0), (KX1, KY0), (KX1, KY1), (KX0, KY1)]
ZK = 29.0
K.solid('basalt', KEEP, -0.2, ZK)
K.plinth('tuff', KEEP, h=1.0, out=0.3)
for z in (6.4, 14.0, 21.5):
    K.string_course('tuff', KEEP, z, out=0.25, h=0.4)
K.band('tuff', KEEP, ZK - 0.5, ZK, 0.35)
gondar_merlons(KEEP, ZK)
K.box('basalt', KX0 + 0.6, KY0 + 0.6, KX1 - 0.6, KY1 - 0.6, ZK - 0.2, ZK + 0.15)
for (px, py, nx, ny, span) in (((KX0 + KX1) / 2, KY0, 0.0, -1.0, KX1 - KX0), (KX0, (KY0 + KY1) / 2, -1.0, 0.0, KY1 - KY0)):
    tx, ty = -ny, nx
    for z, h in ((15.2, 3.4), (22.8, 3.6)):
        for off in (-span / 4, span / 4):
            K.opening('tuff', px + tx * off, py + ty * off, z - 0.35, 2.0, h + 0.6, nx, ny, 'round', 0.32)
            K.opening('dark', px + tx * off, py + ty * off, z, 1.3, h, nx, ny, 'round', 0.42)
# the balcony on its corbels on the keep's front
BZ = 20.2
K.box('tuff', KX0 + 1.0, KY0 - 1.6, KX1 - 1.0, KY0 + 0.1, BZ, BZ + 0.45)
for x in (KX0 + 1.6, (KX0 + KX1) / 2, KX1 - 1.6):
    K.side_prism('tuff', x, KY0, 0.0, -1.0, 0.6, [(-0.2, BZ - 1.6), (0.2, BZ - 1.6), (1.5, BZ), (-0.2, BZ)])
K.parapet([(KX0 + 1.0, KY0 - 1.4), (KX1 - 1.0, KY0 - 1.4)], BZ + 0.45, h=1.0, spacing=0.7, role='tuff')
K.opening('door', (KX0 + KX1) / 2, KY0, BZ + 0.45, 1.1, 2.4, 0.0, -1.0, 'round', 0.3)
# the watch turret on the keep's roof
TX, TY = KX0 + 2.6, KY0 + 2.6
lathe('turret', M['gdBasalt'], [(1.7 * S, 0.0), (1.7 * S, 3.6 * S)], PL.p(TX, TY, ZK), segs=24)
lathe('turretBand', M['gdTuff'], [(1.95 * S, 0.0), (1.95 * S, 0.45 * S), (0.0, 0.45 * S)], PL.p(TX, TY, ZK + 3.4), segs=24)
lathe('turretDome', M['gdDome'], [(1.7 * math.cos(t * math.pi / 2) ** 0.8 * S, 1.9 * math.sin(t * math.pi / 2) * S) for t in [k / 10 for k in range(11)]],
      PL.p(TX, TY, ZK + 3.8), segs=24, smooth=True)
lathe('turretFinial', M['gdTuff'], [(0.25 * S, 0.0), (0.32 * S, 0.3 * S), (0.12 * S, 0.6 * S), (0.0, 1.3 * S)], PL.p(TX, TY, ZK + 5.6), segs=8, smooth=True)
for k in range(4):
    a = math.radians(200 + 45 * k)
    K.opening('dark', TX + 1.7 * math.cos(a), TY + 1.7 * math.sin(a), ZK + 1.0, 0.7, 1.6, math.cos(a), math.sin(a), 'round', 0.3)

# ------------------------------------------------------------------ the stair tower on the left side
SX, SY = X0 - 1.6, Y1 - 3.0
SQ = [(SX - 2.2, SY - 2.2), (SX + 1.0, SY - 2.2), (SX + 1.0, SY + 2.2), (SX - 2.2, SY + 2.2)]
K.solid('basalt', SQ, -0.2, ZT + 2.6)
K.plinth('tuff', SQ, h=1.0, out=0.3)
K.band('tuff', SQ, ZT + 2.1, ZT + 2.6, 0.3)
gondar_merlons(SQ, ZT + 2.6, step=1.4)
for z in (3.0, 7.0, 11.0):
    K.opening('tuff', SX - 2.2, SY, z - 0.25, 1.1, 2.0, -1.0, 0.0, 'round', 0.32)
    K.opening('dark', SX - 2.2, SY, z, 0.6, 1.5, -1.0, 0.0, 'round', 0.42)

# ------------------------------------------------------------------ old trees and people
LEAVES = []
for k, (x, y, h, r) in enumerate(((-24.0, 12.0, 11.0, 5.0), (22.0, 14.0, 12.0, 5.2), (-26.0, -10.0, 9.0, 4.2), (24.0, -12.0, 9.5, 4.4))):
    if PL.r(x, y) + r < PL.reach - 1.0:
        tube(f'trunk{k}', M['trunk'], [PL.p(x, y, -0.2), PL.p(x + 0.4, y, h * 0.4), PL.p(x - 0.3, y + 0.4, h * 0.7)], 0.55 * S)
        for j in range(26):
            a = rng.uniform(0.0, 6.283)
            d = rng.uniform(0.0, r * 0.85)
            LEAVES.append((PL.p(x + d * math.cos(a), y + d * math.sin(a), h * 0.78 + rng.uniform(-1.2, 1.6)).to_tuple(), rng.uniform(1.6, 2.3) * S, 0.75))
blob_cloud('crowns', M['leafDark'], LEAVES, subdivisions=3)
K.people([(rng.uniform(-10.0, 10.0), rng.uniform(-26.0, -13.0)) for _ in range(9)], PL.people_scale(), seed=1640)

K.build({'basalt': M['gdBasalt'], 'tuff': M['gdTuff'], 'dark': M['shadow'], 'door': M['gdDoor']})

R = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('gondar')
