# Jewish-Medieval Heritage of Erfurt, Germany, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres
# with the river Gera to the east (right), as a museum model. The Old Synagogue, the tall medieval hall of rough
# limestone under its steep tiled roof, its west gable to the camera with the five stepped lancets and the rose window
# over them, dressed quoins up its corners and stone coping on its verges; down its side the tall lancets and the
# pointed portal, and the lower rendered annex against it under a lean-to roof. Beside it the Stone House, the Gothic
# stone townhouse with its paired pointed windows and its stepped gable; on the bank of the Gera the low pavilion over
# the mikveh. Round them the old town's houses packed in rows, half-timbered and jettied over rendered ground floors or
# rendered all over, gables and eaves to the streets under steep red roofs, with dormers and chimneys; the cobbled
# streets and the flagged square before the synagogue fading out short of the rim; the river meandering past on its
# grassy banks with groups of trees along them, a garden with its trees between the synagogue and the river. The town
# is far smaller than the real one; the Kraemerbruecke and the churches are left out.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P jewish-medieval-heritage-of-erfurt.py -- out-1024.png 1024 out.blend 256
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import scenery

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.031, origin=(0.0, 0.0))
S = PL.S
RIVER_LINE = [(28.5, 62.0), (28.5, 32.0), (28.0, 6.0), (33.0, -14.0), (43.0, -32.0), (52.0, -46.0)]   # the Gera's general line (metres):
# in at the back on the right, bending in towards the town, out at the front on the right
SYN = (-7.0, -11.0, 7.0, 15.0)                       # the synagogue's hall, its west gable at the front
SYN_H, SYN_PITCH = 13.5, 1.5                         # its walls' height and its roof's pitch (rise a metre)
ANNEX = (-13.5, 3.5, -7.0, 15.0)
STONE = (9.0, -14.0, 18.0, -5.0)                     # the Stone House
STREETS = [(-34.0, -29.5, 18.0, -25.5), (-37.0, -25.5, -15.0, -22.0), (-17.0, -14.0, -13.5, 25.0), (-42.0, -14.0, -13.5, -6.0),
           (-42.0, 2.0, -17.0, 10.0), (-36.0, 17.0, 20.0, 22.0), (-36.0, 22.0, -6.0, 25.0), (-4.0, 29.0, 16.0, 34.0),
           (-13.5, 15.0, 7.0, 17.0), (7.0, -11.0, 9.0, 17.0)]
SQUARES = [(-20.0, -25.5, 9.0, -11.0), (-14.0, -40.0, -1.0, -29.5)]
WALLS = ('#efe5cf', '#e9d6a4', '#dcc59e', '#dfe2d5', '#d3dad9', '#f3efe6', '#e6c896')
ROOFS = ('#7c3b2b', '#9c4632', '#b5683e', '#a35a36')   # deep red-brown to a weathered light red
ROWS = [  # each row of houses: its front and back (y), where it starts (x), and its houses (width, height, gable front, half-timbered)
    (-36.0, -29.5, -24.0, [(5.0, 7.5, True, True), (5.0, 6.5, False, False)]),
    (-36.0, -29.5, -1.0, [(5.5, 6.5, False, True), (4.5, 7.0, True, False), (5.0, 6.5, False, False)]),
    (-22.0, -14.0, -37.0, [(6.0, 8.5, False, False), (5.0, 7.5, True, True), (6.0, 9.0, False, True)]),
    (-6.0, 2.0, -43.0, [(6.0, 9.0, True, False), (7.0, 8.5, False, True), (5.0, 9.5, True, True), (8.0, 8.5, False, False)]),
    (10.0, 17.0, -40.0, [(6.0, 9.5, False, True), (5.5, 10.0, True, False), (6.0, 9.0, True, True), (5.5, 9.5, False, False)]),
    (25.0, 32.0, -29.0, [(6.0, 9.5, True, True), (5.0, 9.0, False, False), (7.0, 10.0, False, True), (5.0, 9.0, True, False)]),
    (22.0, 29.0, -4.0, [(5.5, 8.5, False, False), (5.0, 8.5, True, True), (4.5, 7.5, False, True), (5.0, 8.5, True, False)]),
    (34.0, 40.0, -12.0, [(6.0, 9.5, True, False), (5.0, 9.0, False, True), (5.5, 10.0, True, True), (5.0, 9.0, False, False),
                         (4.5, 9.5, True, False)]),
]


def base(x, y):
    """The old town's floor, nearly level (tile units in and out)."""
    return 0.003 * scenery._nz(x * 1.5, y * 1.5, 2.2)


class Town:
    """The old town's cobbled streets and the flagged squares, fading into the grass short of the rim."""
    order = 1

    def __init__(self, land_):
        self.mats = [land_.mat(material('erCobbles', '#8a8680', 0.92, vary='#7d7973', vary_scale=90.0, bump=0.35, bump_scale=700.0)),
                     land_.mat(material('erFlags', '#a29d94', 0.9, vary='#959088', vary_scale=40.0, bump=0.2, bump_scale=300.0))]

    @staticmethod
    def kind(x, y, r=0.0):
        """Which surface lies within r metres of (x, y) metres: 0 the cobbles, 1 the flagstones, or None."""
        if math.hypot(x, y) - r > 41.0 + 2.0 * scenery._nz(x * 0.3, y * 0.3, 3.3):
            return None
        for k, rects in ((1, SQUARES), (0, STREETS)):
            for x0, y0, x1, y1 in rects:
                if x0 - r < x < x1 + r and y0 - r < y < y1 + r:
                    return k
        return None

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        k = self.kind(x / S, y / S)
        if k is None:
            return None
        return self.mats[k]

    def clear(self, x, y, r):
        return self.kind(x / S, y / S, r / S) is None

    def dress(self):
        """Nothing to lay: each surface is its colour."""


land = Land(base=base)
land.add(Town(land))
RIVER = meander_river(land, [(x * S, y * S) for x, y in RIVER_LINE],
                      width=0.26, depth=0.03, level=-0.025, wiggle=0.2, seed=19, bar='pebble', reeds=30, riffles=0)
INSIDE = [(px / S, py / S) for px, py in RIVER.P if math.hypot(px, py) < PLINTH_R]
MX = min(INSIDE, key=lambda q: abs(q[1] + 23.0))[0] - 8.0           # the mikveh's pavilion on the river's bank, its river end
MIKVEH = (MX - 7.0, -26.0, MX, -20.0)
SQUARES.append((9.0, -25.5, MX - 7.0, -14.0))                            # the way to it past the Stone House
land.build()
K = Kit(PL)


def gz(x, y):
    """The ground's height in metres at (x, y) metres."""
    return land.z(x * S, y * S) / S


def zrange(x0, y0, x1, y1):
    zs = [gz(x0 + (x1 - x0) * i / 4, y0 + (y1 - y0) * j / 4) for i in range(5) for j in range(5)]
    return min(zs), max(zs)


def keep_rect(x0, y0, x1, y1):
    """Keeps trees and grass off a rectangle, metres."""
    nx, ny = max(1, int((x1 - x0) / 3.0)), max(1, int((y1 - y0) / 3.0))
    for i in range(nx + 1):
        for j in range(ny + 1):
            land.occupy((x0 + (x1 - x0) * i / nx) * S, (y0 + (y1 - y0) * j / ny) * S, 2.2 * S)


def lift(before, z):
    """Sets everything made since `before` up by z metres."""
    M_ = Matrix.Translation(Vector((0.0, 0.0, z * S)))
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = M_ @ ob.matrix_world


def ring(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rect(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def roof(K_, role, along, a0, a1, w0, w1, h, pitch, o=0.45, t=0.32):
    """A pitched roof as one slab t thick over walls from w0 to w1 across and h high, its ridge along `along` ('x' or
    'y') from a0 to a1, rising `pitch` metres a metre, its eaves o beyond the walls. Returns its ridge's height."""
    c, half = (w0 + w1) / 2, (w1 - w0) / 2 + o
    z = h + t - pitch * o - 0.05                     # the slab's underside meets the walls' top at the wall line
    top = z + pitch * half
    prof = [(w0 - o, z - t), (w0 - o, z), (c, top), (w1 + o, z), (w1 + o, z - t), (c, top - t)]
    if along == 'x':
        K_.prism_x(role, a0, a1, prof)
    else:
        K_.prism_y(role, a0, a1, prof)
    return top


def attic(K_, role, along, a0, a1, w0, w1, h, pitch):
    """The gable walls' triangle under such a roof, its top just inside the roof's slab."""
    c = (w0 + w1) / 2
    prof = [(w0, h - 0.1), (w0, h + 0.1), (c, h + 0.1 + pitch * (c - w0)), (w1, h + 0.1), (w1, h - 0.1)]
    if along == 'x':
        K_.prism_x(role, a0, a1, prof)
    else:
        K_.prism_y(role, a0, a1, prof)


def quoins(K_, role, cx, cy, sx, sy, z0, z1, h=0.55):
    """Long and short dressed blocks in turn up the corner at (cx, cy), its walls running off towards sx and sy."""
    k, z = 0, z0
    while z + h <= z1:
        a, b = (1.15, 0.6) if k % 2 == 0 else (0.6, 1.15)
        K_.box(role, cx - sx * 0.06, cy - sy * 0.06, cx + sx * a, cy + sy * b, z, z + h - 0.07)
        z += h
        k += 1


# ------------------------------------------------------------------ materials
SYNQ = cavity(material('erSynQuoin', '#d6cbb1', 0.75, vary='#cbbfa4', vary_scale=30, bump=0.15, bump_scale=300), 0.015, 0.5)
GLASS = material('erGlass', '#36444c', 0.3)
ROLES = {'syn': rubble('erSyn', '#c2b08e', '#8a7d66', 1.0, 0.5, S, vary='#b3a17f'), 'synQ': SYNQ,
         'synShade': material('erSynShade', '#a89a80', 0.85), 'synRoof': cavity(material('erSynRoof', '#874534', 0.7, vary='#7a3e2f',
                                                                                       vary_scale=14, bump=0.3, bump_scale=300), 0.02, 0.5),
         'annex': material('erAnnex', '#e4dac6', 0.85, vary='#d9cfba', vary_scale=16, bump=0.06, bump_scale=220),
         'stone': rubble('erStone', '#c9bb9b', '#918670', 1.2, 0.6, S, vary='#baac8c'), 'stTrim': SYNQ,
         'stRoof': cavity(material('erStRoof', '#934a33', 0.7, vary='#844230', vary_scale=14, bump=0.3, bump_scale=300), 0.02, 0.5),
         'mik': material('erMikveh', '#d8d1c2', 0.75, vary='#cec7b8', vary_scale=20, bump=0.08, bump_scale=200),
         'mikGlass': material('erMikGlass', '#4a5d65', 0.2), 'zinc': material('erZinc', '#5d6266', 0.5, metallic=0.3),
         'sock': material('erSock', '#a39b8d', 0.85, vary='#968e80', vary_scale=40, bump=0.2, bump_scale=300),
         'infill': material('erInfill', '#f1ebdd', 0.85, vary='#e9e2d2', vary_scale=16, bump=0.05, bump_scale=220),
         'timber': material('erTimber', '#5a4232', 0.75, vary='#4f3a2c', vary_scale=40),
         'trim': material('erTrim', '#f4f0e7', 0.6), 'glass': GLASS, 'door': material('erDoor', '#5b4331', 0.7),
         'chim': material('erChimney', '#8c7d70', 0.85, vary='#7f7165', vary_scale=30)}
for k, c in enumerate(WALLS):
    ROLES[f'wall{k}'] = material(f'erWall{k}', c, 0.85, vary=c, vary_scale=16, bump=0.06, bump_scale=220)
for k, c in enumerate(ROOFS):
    ROLES[f'roof{k}'] = cavity(material(f'erRoof{k}', c, 0.7, vary=scenery._shade(c, 0.88), vary_scale=14, bump=0.3, bump_scale=300), 0.02, 0.5)

# ------------------------------------------------------------------ the Old Synagogue and its annex
X0, Y0, X1, Y1 = SYN
AX0, AY0, AX1, AY1 = ANNEX
LO, HI = zrange(AX0, Y0, X1, Y1)
SB = set(bpy.data.objects)
KS = Kit(PL)
DOWN = LO - HI - 0.5
KS.box('syn', X0, Y0, X1, Y1, DOWN, SYN_H)
KS.band('synQ', ring(X0, Y0, X1, Y1), DOWN, 0.6, 0.16)
for cx, cy, sx, sy in ((X0, Y0, 1.0, 1.0), (X1, Y0, -1.0, 1.0), (X0, Y1, 1.0, -1.0)):
    quoins(KS, 'synQ', cx, cy, sx, sy, 0.6, SYN_H)
roof(KS, 'synRoof', 'y', Y0 + 0.3, Y1 + 0.35, X0, X1, SYN_H, SYN_PITCH, o=0.35)
attic(KS, 'syn', 'y', Y0, Y1, X0, X1, SYN_H, SYN_PITCH)
APEX = SYN_H + 0.1 + SYN_PITCH * (X1 - X0) / 2
KS.relief('synQ', 0.0, Y0, 0.0, -1.0, -0.4, 0.14, [(X0 - 0.25, SYN_H - 0.05), (0.0, APEX + 0.5), (X1 + 0.25, SYN_H - 0.05),
                                                  (X1 + 0.25, SYN_H - 0.6), (0.0, APEX - 0.05), (X0 - 0.25, SYN_H - 0.6)])   # the verges' coping
for k, hh in enumerate((4.6, 5.3, 6.0, 5.3, 4.6)):                  # the west front: five stepped lancets, the rose over them
    u = (k - 2) * 1.7
    KS.opening('synQ', u, Y0, 6.4, 1.4, hh + 0.4, 0.0, -1.0, 'pointed', 0.3)
    KS.opening('glass', u, Y0, 6.6, 0.9, hh, 0.0, -1.0, 'pointed', 0.36)
KS.relief('synQ', 0.0, Y0, 0.0, -1.0, -0.1, 0.26, rect(-4.9, 6.05, 4.9, 6.4))
KS.rose(0.0, Y0, 16.6, 1.7, 0.0, -1.0, SYNQ, GLASS, spokes=12, name='synRose')
for u in (-4.4, 4.4):
    KS.window(u, Y0, 2.0, 0.6, 1.0, 0.0, -1.0, frame='synQ', glass='glass', sill=False, bars=False, depth=0.3)
for py in (-8.5, -5.0, -1.5):                                         # down its side: tall lancets, slits, the portal
    KS.opening('synQ', X0, py, 6.8, 1.5, 4.8, -1.0, 0.0, 'pointed', 0.3)
    KS.opening('glass', X0, py, 7.0, 1.0, 4.3, -1.0, 0.0, 'pointed', 0.36)
for py in (-8.5, -5.0):
    KS.opening('synQ', X0, py, 2.2, 0.8, 1.2, -1.0, 0.0, 'pointed', 0.3)
    KS.opening('glass', X0, py, 2.35, 0.4, 0.9, -1.0, 0.0, 'pointed', 0.36)
for py in (7.0, 11.5):
    KS.opening('synQ', X0, py, 10.0, 1.1, 2.2, -1.0, 0.0, 'pointed', 0.3)
    KS.opening('glass', X0, py, 10.15, 0.7, 1.8, -1.0, 0.0, 'pointed', 0.36)
KS.portal(X0, 1.2, 0.0, 1.4, 2.8, -1.0, 0.0, orders=2, shape='pointed', frame='synQ', inner='synShade', door='door')
LEAN = (8.6 - 5.9) / (AX1 - AX0)                                     # the annex: rendered, under its lean-to roof
KS.prism_y('annex', AY0, AY1, [(AX0, DOWN), (AX1, DOWN), (AX1, 8.6), (AX0, 5.9)])
KS.prism_y('roof1', AY0 - 0.4, AY1 + 0.4, [(AX0 - 0.45, 5.9 - 0.45 * LEAN), (AX1, 8.6), (AX1, 8.94), (AX0 - 0.45, 6.24 - 0.45 * LEAN)])
KS.band('synQ', ring(AX0, AY0, AX1, AY1), DOWN, 0.6, 0.12)
quoins(KS, 'synQ', AX0, AY0, 1.0, 1.0, 0.6, 5.9)
KS.opening('trim', -9.0, AY0, -0.05, 1.5, 2.6, 0.0, -1.0, 'rect', 0.2)
KS.opening('door', -9.0, AY0, 0.0, 1.1, 2.3, 0.0, -1.0, 'rect', 0.25)
KS.window(-11.9, AY0, 1.3, 0.9, 1.3, 0.0, -1.0, frame='trim', glass='glass', depth=0.22)
KS.window(-9.0, AY0, 4.4, 0.9, 1.1, 0.0, -1.0, frame='trim', glass='glass', depth=0.22)
for py in (6.0, 9.25, 12.5):
    for z in (1.3, 3.8):
        KS.window(AX0, py, z, 0.9, 1.1, -1.0, 0.0, frame='trim', glass='glass', depth=0.22)
KS.build(ROLES, name='syn')
lift(SB, HI + 0.05)
keep_rect(AX0 - 1.0, Y0 - 1.0, X1 + 1.0, Y1 + 1.0)

# ------------------------------------------------------------------ the Stone House
X0, Y0, X1, Y1 = STONE
LO, HI = zrange(X0, Y0, X1, Y1)
SB = set(bpy.data.objects)
KT = Kit(PL)
SH_H = 10.5
KT.box('stone', X0, Y0, X1, Y1, LO - HI - 0.5, SH_H)
KT.band('stTrim', ring(X0, Y0, X1, Y1), LO - HI - 0.5, 0.6, 0.15)
for z in (3.7, 7.25):
    KT.string_course('stTrim', ring(X0, Y0, X1, Y1), z, out=0.15, h=0.28)
for cx, cy, sx, sy in ((X0, Y0, 1.0, 1.0), (X1, Y0, -1.0, 1.0), (X0, Y1, 1.0, -1.0)):
    quoins(KT, 'stTrim', cx, cy, sx, sy, 0.6, SH_H)
KT.stepped_gable('stone', X0, Y0, X1, Y0, SH_H, 7.0, steps=4, d0=-0.4, d1=0.06, coping='stTrim')
roof(KT, 'stRoof', 'y', Y0 + 0.3, Y1 + 0.3, X0, X1, SH_H, 1.2, o=0.3)
attic(KT, 'stone', 'y', Y0, Y1, X0, X1, SH_H, 1.2)
KT.portal(15.6, Y0, 0.0, 1.4, 2.6, 0.0, -1.0, orders=2, shape='pointed', frame='stTrim', inner='synShade', door='door')
for x in (10.8, 12.6):
    KT.window(x, Y0, 1.3, 0.75, 1.1, 0.0, -1.0, frame='stTrim', glass='glass', depth=0.3)
for x in (11.3, 15.7):
    KT.gothic_window(x, Y0, 4.3, 1.3, 2.2, 0.0, -1.0, lights=2, frame='stTrim', glass='glass')
for x in (10.7, 13.5, 16.3):
    KT.window(x, Y0, 7.8, 0.85, 1.2, 0.0, -1.0, frame='stTrim', glass='glass', depth=0.3)
for x in (12.2, 14.8):
    KT.opening('stTrim', x, Y0, 11.3, 0.8, 1.9, 0.0, -1.0, 'pointed', 0.3)
    KT.opening('glass', x, Y0, 11.45, 0.45, 1.6, 0.0, -1.0, 'pointed', 0.36)
KT.window(13.5, Y0, 14.0, 0.6, 0.9, 0.0, -1.0, frame='stTrim', glass='glass', sill=False, bars=False, depth=0.3)
for py in (-11.5, -8.0):
    KT.window(X0, py, 1.3, 0.75, 1.1, -1.0, 0.0, frame='stTrim', glass='glass', depth=0.3)
KT.gothic_window(X0, -9.5, 4.3, 1.2, 2.1, -1.0, 0.0, lights=2, frame='stTrim', glass='glass')
for py in (-11.5, -7.5):
    KT.window(X0, py, 7.8, 0.85, 1.2, -1.0, 0.0, frame='stTrim', glass='glass', depth=0.3)
KT.build(ROLES, name='stoneHouse')
lift(SB, HI + 0.05)
keep_rect(X0 - 1.0, Y0 - 1.0, X1 + 1.0, Y1 + 1.0)

# ------------------------------------------------------------------ the pavilion over the mikveh, on the river's bank
X0, Y0, X1, Y1 = MIKVEH
LO, HI = zrange(X0, Y0, X1, Y1)
SB = set(bpy.data.objects)
KM = Kit(PL)
KM.box('mik', X0, Y0, X1, Y1, LO - HI - 0.5, 3.1)
KM.box('zinc', X0 - 0.35, Y0 - 0.35, X1 + 0.35, Y1 + 0.35, 3.1, 3.42)
KM.box('mikGlass', X0 + 2.0, Y0 + 1.7, X1 - 2.0, Y1 - 1.7, 3.42, 3.95)       # its roof light
KM.box('zinc', X0 + 1.85, Y0 + 1.55, X1 - 1.85, Y1 - 1.55, 3.95, 4.08)
KM.opening('mikGlass', (X0 + X1) / 2, Y0, 0.5, X1 - X0 - 1.2, 2.1, 0.0, -1.0, 'rect', 0.16)
for i in range(5):
    KM.opening('zinc', X0 + 0.6 + i * (X1 - X0 - 1.2) / 4, Y0, 0.5, 0.12, 2.1, 0.0, -1.0, 'rect', 0.22)
KM.opening('mikGlass', X0, (Y0 + Y1) / 2, 0.5, Y1 - Y0 - 1.2, 2.1, -1.0, 0.0, 'rect', 0.16)
for i in range(4):
    KM.opening('zinc', X0, Y0 + 0.6 + i * (Y1 - Y0 - 1.2) / 3, 0.5, 0.12, 2.1, -1.0, 0.0, 'rect', 0.22)
KM.build(ROLES, name='mikveh')
lift(SB, HI + 0.05)
keep_rect(X0 - 1.0, Y0 - 1.0, X1 + 1.0, Y1 + 1.0)


# ------------------------------------------------------------------ the old town's houses
def sill(st):
    """How high over its floor an upper storey's windows start, centring them in a storey st high."""
    return (st - 1.45) / 2 - 0.1


def stick(K_, yf, pts):
    """A timber of a frame on the front at yf, as (x, z) points."""
    K_.relief('timber', 0.0, yf, 0.0, -1.0, -0.03, 0.08, pts)


def timbering(K_, x0, x1, yf, st, h, nw, floors):
    """The upper floors' frame: sill beams, the rails over the windows, posts at the corners and either side of each
    window, a brace across each space between them wide enough, the top plate."""
    W = x1 - x0
    lintel = sill(st) + 1.68                         # the rail just over the windows' frames
    for f in range(1, floors):
        zf = f * st
        stick(K_, yf, rect(x0, zf, x1, zf + 0.24))
        stick(K_, yf, rect(x0, zf + lintel, x1, zf + lintel + 0.16))
        posts = [x0 + 0.13, x1 - 0.13]
        for k in range(nw):
            px = x0 + W * (k + 0.5) / nw
            posts += [px - 0.77, px + 0.77]
        posts.sort()
        for p in posts:
            stick(K_, yf, rect(p - 0.1, zf + 0.24, p + 0.1, zf + st))
        for k, (a, b) in enumerate(zip(posts[0::2], posts[1::2])):
            if b - a < 0.55:
                continue
            za, zb = zf + 0.24, zf + lintel
            if (k + f) % 2:
                stick(K_, yf, [(a + 0.1, za), (a + 0.32, za), (b - 0.1, zb), (b - 0.32, zb)])
            else:
                stick(K_, yf, [(b - 0.32, za), (b - 0.1, za), (a + 0.32, zb), (a + 0.1, zb)])
    stick(K_, yf, rect(x0, h - 0.24, x1, h))


def gable_front(K_, x0, x1, yf, h, timbered):
    """A street gable's windows, and its frame when half-timbered."""
    W, c = x1 - x0, (x0 + x1) / 2
    peak = h + 0.1 + 1.35 * W / 2
    if W >= 6.5:
        for s in (-1.0, 1.0):
            K_.window(c + s * W * 0.22, yf, h + 0.45, 0.7, 1.15, 0.0, -1.0, frame='trim', glass='glass', depth=0.2)
        K_.window(c, yf, h + 2.5, 0.5, 0.75, 0.0, -1.0, frame='trim', glass='glass', sill=False, bars=False, depth=0.2)
    else:
        K_.window(c, yf, h + 0.45, 0.8, 1.2, 0.0, -1.0, frame='trim', glass='glass', depth=0.2)
    if timbered:
        zc = h + 2.0
        half = (peak - zc - 0.17) / 1.35 - 0.05
        stick(K_, yf, rect(c - half, zc, c + half, zc + 0.17))
        stick(K_, yf, rect(c - 0.1, zc + 0.17, c + 0.1, peak - 0.35))
        stick(K_, yf, [(x0 + 0.2, h + 0.2), (x0 + 0.42, h + 0.2), (c - 0.65, zc), (c - 0.87, zc)])
        stick(K_, yf, [(c + 0.87, zc), (c + 0.65, zc), (x1 - 0.42, h + 0.2), (x1 - 0.2, h + 0.2)])
    else:
        K_.relief('trim', 0.0, yf, 0.0, -1.0, -0.1, 0.2, rect(x0, h - 0.3, x1, h))


def house(n, x0, y0, x1, y1, h, gable, timbered, first):
    """A house of the old town, its front to the camera: a rendered ground floor on a stone sill; above it rendered,
    or half-timbered and jettied out; its gable or its eaves to the street under a steep tiled roof, dormers, a chimney."""
    rng = random.Random(700 + 13 * n)
    lo, hi = zrange(x0, y0, x1, y1)
    before = set(bpy.data.objects)
    KH = Kit(PL)
    wall, red = f'wall{rng.randrange(len(WALLS))}', f'roof{rng.randrange(len(ROOFS))}'
    W, D = x1 - x0, y1 - y0
    floors = max(2, int(h / 2.7))
    st = h / floors
    yf = y0 - 0.35 if timbered else y0                # the upper floors' face, jettied out when half-timbered
    upper = 'infill' if timbered else wall
    KH.box('sock', x0 - 0.08, y0 - 0.08, x1, y1, lo - hi - 0.5, 0.45)
    KH.box(wall, x0, y0, x1, y1, 0.0, st)
    KH.box(upper, x0, yf, x1, y1, st, h)
    nw = max(2, int(W / 2.1))
    door = rng.choice((0, nw - 1))
    for f in range(floors):
        face, zw = (y0, 0.95) if f == 0 else (yf, f * st + sill(st))
        for k in range(nw):
            px = x0 + W * (k + 0.5) / nw
            if f == 0 and k == door:
                shape = 'round' if gable else 'rect'
                KH.opening('trim', px, y0, -0.05, 1.5, 2.6, 0.0, -1.0, shape, 0.2)
                KH.opening('door', px, y0, 0.0, 1.1, 2.3, 0.0, -1.0, shape, 0.25)
            else:
                KH.window(px, face, zw, 0.95, 1.45, 0.0, -1.0, frame='trim', glass='glass', depth=0.22)
    if first:                                         # the row's end wall, seen from the camera
        ns = max(1, int(D / 2.6))
        for f in range(floors):
            for k in range(ns):
                KH.window(x0, y0 + 0.4 + (D - 0.4) * (k + 0.5) / ns, f * st + (0.95 if f == 0 else sill(st)), 0.9, 1.35, -1.0, 0.0,
                          frame='trim', glass='glass', depth=0.22)
    if timbered:
        timbering(KH, x0, x1, yf, st, h, nw, floors)
    else:
        KH.relief('trim', 0.0, y0, 0.0, -1.0, -0.1, 0.18, rect(x0, st - 0.15, x1, st + 0.1))
    if gable:
        top = roof(KH, red, 'y', yf - 0.25, y1 + 0.3, x0, x1, h, 1.35, o=0.3)
        attic(KH, upper, 'y', yf, y1, x0, x1, h, 1.35)
        gable_front(KH, x0, x1, yf, h, timbered)
        KH.chimney((x0 + x1) / 2 + 0.55, y1 - 2.0, top - 1.2, 2.0, w=0.6, role='chim', cap='trim')
    else:
        top = roof(KH, red, 'x', x0 - (0.3 if first else 0.0), x1, yf, y1, h, 1.1)
        attic(KH, upper, 'x', x0, x1, yf, y1, h, 1.1)
        if not timbered:
            KH.relief('trim', 0.0, y0, 0.0, -1.0, -0.1, 0.22, rect(x0, h - 0.35, x1, h))
        nd = 2 if W >= 5.5 else 1
        for k in range(nd):
            KH.dormer(x0 + W * (k + 0.5) / nd, yf + 1.9, h + 1.46, 1.2, 1.1, 0.0, -1.0, wall='trim', roof=red, glass='glass', out=1.0)
        KH.chimney(x0 + W * rng.uniform(0.25, 0.75), (yf + y1) / 2 + 0.5, top - 1.2, 2.0, w=0.6, role='chim', cap='trim')
    KH.build(ROLES, name=f'house{n}')
    lift(before, hi + 0.05)
    keep_rect(x0 - 0.8, yf - 0.8, x1 + 0.8, y1 + 0.8)


def free(x0, y0, x1, y1):
    """Whether a house's footprint keeps off the river's banks and inside the rim."""
    pts = [(x, y) for x in (x0, x1) for y in (y0, y1)] + [((x0 + x1) / 2, (y0 + y1) / 2)]
    return all(math.hypot(x, y) < 44.5 and RIVER.clear(x * S, y * S, 0.5 * S) for x, y in pts)


N = 0
for y0, y1, xs, houses in ROWS:
    for k, (w, h, gable, timbered) in enumerate(houses):
        if free(xs, y0, xs + w, y1):
            house(N, xs, y0, xs + w, y1, h, gable, timbered, k == 0)
        else:
            print('HOUSE LEFT OUT', N, xs, y0)
        N += 1
        xs += w


# ------------------------------------------------------------------ trees along the river's banks and in the gardens, grass
def avoid(x, y, r):
    return not land.clear(x, y, r)


def banks(x, y):
    """The river's banks, keeping clear of the mikveh's front."""
    X, Y = x / S, y / S
    if MX - 9.0 < X < MX + 6.0 and Y < -25.0:
        return -1.0
    hit = RIVER.kd.find((x, y, 0.0))
    return (RIVER.reach[hit[1]] + 9.0 * S - hit[2]) / (4.0 * S)


wood(land, banks, kind='broadleaf', size=0.05, density=2.6, cap=170, seed=31, edge=0.25, gaps=0.3, colours=('#5f8f3f', '#6e9c48', '#557f38'), avoid=avoid)
for k, (x, y, r, cap) in enumerate(((14.0, 5.0, 4.5, 10), (12.5, 14.0, 3.0, 6), (-18.0, 36.5, 3.5, 7), (-37.0, 21.0, 2.8, 5),
                                         (-27.0, -32.0, 2.5, 5), (6.0, -41.0, 2.5, 5))):
    wood(land, (x * S, y * S, r * S), kind='broadleaf', size=0.05, density=2.0, cap=cap, seed=41 + k, edge=0.05, gaps=0.0, avoid=avoid)
for j, k in enumerate(range(20, len(RIVER.P), 48)):                   # groups of trees along the tops of both banks, side by side in turn
    f, side = RIVER.F[k], 1 - 2 * (j % 2)
    d = 0.85 * RIVER.reach[k] + 2.8 * S
    cx, cy = f[0] + f[2] * d * side, f[1] + f[3] * d * side
    if math.hypot(cx, cy) < 42.0 * S and banks(cx, cy) > -1.0:
        wood(land, (cx, cy, 3.2 * S), kind='broadleaf', size=0.05, density=2.2, cap=5, seed=60 + j, edge=0.05, gaps=0.0,
             colours=('#5f8f3f', '#6e9c48', '#557f38'), avoid=avoid)
grass_drifts(land, None, size=0.026, density=1.6, cap=620, seed=47, avoid=avoid)

# ------------------------------------------------------------------ people in the square and the streets
SPOTS = [(-6.0, -18.0), (-2.5, -21.0), (3.0, -15.5), (5.0, -23.0), (-10.5, -13.0), (-22.0, -27.5), (8.0, -27.5), (-15.0, -3.0),
         (MX - 8.5, -24.0), (-30.0, 6.0), (-25.0, 21.0)]
K.people([(x, y, gz(x, y)) for x, y in SPOTS], PL.people_scale(1.5), seed=1207)
K.build(ROLES)

R_TURN = Matrix.Rotation(math.radians(-12.0), 4, 'Z')   # the west gable nearly square to the camera, the side with the annex in view
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('jewish-medieval-heritage-of-erfurt')
