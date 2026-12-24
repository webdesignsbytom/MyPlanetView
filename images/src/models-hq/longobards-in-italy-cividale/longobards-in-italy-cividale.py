# Longobards in Italy at Cividale del Friuli, Italy, in the high-quality look (hq.py, parts.py, scenery.py), laid out
# in metres and kept low, as a museum model: the Devil's Bridge (Ponte del Diavolo) in the middle, its two stone arches
# springing from the gorge's walls onto the central pier on its rock in the river, with the arch rings, the cutwaters,
# the humped roadway and its parapets; the green Natisone below it, meandering in its gorge between the grey
# conglomerate cliffs; on the cliff's edge upstream the Tempietto Longobardo, the small tall stone chapel under its
# steep tile roof, and round it the ranges and cloister of the Santa Maria in Valle monastery; behind, the old town's
# tile roofs and the cathedral's stone front with its three portals, its rose window and its campanile, and the square
# before it; the houses of Borgo di Ponte across the bridge, clumps of trees, the meadow, and people on the bridge and
# in the square.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P longobards-in-italy-cividale.py -- longobards-in-italy-cividale-1024.png 1024 longobards-in-italy-cividale.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import scenery as sc

setup(base=False)
BEFORE = set(bpy.data.objects)


class HPlan(Plan):
    """A Plan in metres from the tile's centre; set() puts a building's own frame (centre, turn, floor) in place."""

    def __init__(self, scale):
        super().__init__(scale)
        self.set()

    def set(self, cx=0.0, cy=0.0, a=0.0, z=0.0):
        self.cx, self.cy, self.c, self.s, self.zoff = cx, cy, math.cos(a), math.sin(a), z

    def xy(self, x, y):
        return ((self.cx + x * self.c - y * self.s) * self.S, (self.cy + x * self.s + y * self.c) * self.S)

    def p(self, x, y, z=0.0):
        X, Y = self.xy(x, y)
        return Vector((X, Y, G + (z + self.zoff) * self.S))

    def opening(self, lst, x, y, z, w, h, nx, ny, shape='rect'):
        q = self.p(x, y, z)
        lst.append((q.x, q.y, q.z, w * self.S, h * self.S, (nx * self.c - ny * self.s, nx * self.s + ny * self.c), shape))


PL = HPlan(0.016)
S = PL.S
K = Kit(PL)
CTR = [(-78.0, 140.0), (-46.0, 70.0), (-29.0, 28.0), (-14.0, -12.0), (-2.0, -50.0), (12.0, -90.0), (36.0, -150.0)]   # the Natisone's line, upstream to downstream
GW = 30.0                                                     # half the gorge's width between its brinks, metres
H_CL = 0.34                                                   # the cliffs' height, tile units


def east_of(pts, k):
    """The unit normal towards the town's bank (east) at point k of a line running downstream."""
    (ax, ay), (bx, by) = pts[max(0, k - 1)], pts[min(len(pts) - 1, k + 1)]
    L = math.hypot(bx - ax, by - ay)
    return (ay - by) / L, (bx - ax) / L


def side(x, y):
    """Metres east (+) or west (-) of the Natisone's line."""
    best = (1e9, 1.0)
    for (ax, ay), (bx, by) in zip(CTR, CTR[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        px, py = ax + dx * t, ay + dy * t
        d = math.hypot(x - px, y - py)
        if d < best[0]:
            best = (d, (x - px) * -dy + (y - py) * dx)
    return math.copysign(best[0], best[1])


# ------------------------------------------------------------------ the land: the gorge, its two cliffs and the Natisone
EAST = [(x + GW * e[0], y + GW * e[1]) for k, (x, y) in enumerate(CTR) for e in [east_of(CTR, k)]]
WEST = [(x - GW * e[0], y - GW * e[1]) for k, (x, y) in enumerate(CTR) for e in [east_of(CTR, k)]]
ROCK = ('#a49d8c', '#ada694', '#9d9685', '#a8a190')
land = Land(grass=('#618d47', '#568041'), earth='#5e8b46', cut='#5c8644')
cliff(land, [(x * S, y * S) for x, y in EAST], height=H_CL, seed=17, colours=ROCK, talus='#979080', fade=0.1, back=None)
cliff(land, [(x * S, y * S) for x, y in reversed(WEST[:5])], height=H_CL, seed=23, colours=ROCK, talus='#979080', fade=0.12, back=None)   # it lies back to a slope inside the tile
RIVER = meander_river(land, [(x * S, y * S) for x, y in CTR], width=0.17, depth=0.03, level=-0.025, wiggle=0.2, seed=8, bar='pebble', reeds=24,
                      riffles=0, colour='#3f8a7e')
land.build()
ZW = -0.025 / S                                               # the river's surface, metres
ZTOP = H_CL / S                                               # the plateaus' height over the gorge's floor, metres


def gz(x, y):
    """The ground's height in metres under (x, y) metres."""
    return land.z(x * S, y * S) / S


def framed(cx, cy, a, x, y):
    """The point (x, y) of a frame centred on (cx, cy) and turned a, in the tile's metres."""
    return cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)


def ground_under(cx, cy, a, x0, y0, x1, y1):
    """The lowest and highest ground, metres, under a rectangle of a frame."""
    zs = [gz(*framed(cx, cy, a, x, y)) for x in (x0, (x0 + x1) / 2, x1) for y in (y0, (y0 + y1) / 2, y1)]
    return min(zs), max(zs)


RES = []                                                      # the ground kept for the landmarks: (x, y, r) metres


def reserve(cx, cy, a, x0, y0, x1, y1, pad=1.5):
    """Keeps a frame's rectangle clear of the town's houses, the trees and the grass."""
    ni, nj = max(1, round((x1 - x0) / 4.0)), max(1, round((y1 - y0) / 4.0))
    r = 0.5 * math.hypot((x1 - x0) / ni, (y1 - y0) / nj)
    for i in range(ni + 1):
        for j in range(nj + 1):
            wx, wy = framed(cx, cy, a, x0 + (x1 - x0) * i / ni, y0 + (y1 - y0) * j / nj)
            RES.append((wx, wy, r + pad))
            land.occupy(wx * S, wy * S, r * S)


# ------------------------------------------------------------------ materials
BRIDGE = material('ldBridge', '#bdb29c', 0.88, vary='#b0a58f', vary_scale=70, bump=0.5, bump_scale=700)
RING = material('ldRing', '#b2aa98', 0.88, vary='#a7a08e', vary_scale=60, bump=0.5, bump_scale=700)
ROAD = material('ldRoad', '#8f897e', 0.9, vary='#847e73', vary_scale=90, bump=0.4, bump_scale=900)
TSTONE = material('ldTempietto', '#cdbfa3', 0.88, vary='#c0b295', vary_scale=60, bump=0.4, bump_scale=600)
TILE = material('ldTile', '#b0613f', 0.8, vary='#a25638', vary_scale=40, bump=0.3, bump_scale=500)
DSTONE = material('ldDuomo', '#e2d8c3', 0.8, vary='#d8cdb6', vary_scale=60, bump=0.2, bump_scale=500)
DTRIM = material('ldDuomoTrim', '#d2c7b0', 0.8)
CSTONE = material('ldCampanile', '#d4c8ae', 0.85, vary='#c9bca1', vary_scale=60, bump=0.3, bump_scale=600)
PAVE = material('ldPave', '#b9b0a0', 0.9, vary='#ada493', vary_scale=60, bump=0.2, bump_scale=500)
PAVE2 = material('ldPave2', '#aaa191', 0.9, vary='#9f9686', vary_scale=60, bump=0.2, bump_scale=500)
WALLS = ['#efe4cc', '#e8d5ad', '#f2e8d2', '#e3cfa6', '#ddd3c0']
ROOFS = ['#b4623f', '#a95a3b', '#bf6c48']
MATS = {'bridge': BRIDGE, 'ring': RING, 'road': ROAD, 'tstone': TSTONE, 'tile': TILE, 'dstone': DSTONE, 'dtrim': DTRIM, 'cstone': CSTONE,
        'pave': PAVE, 'pave2': PAVE2, 'trim': material('ldTrim', '#efe9dc', 0.75), 'recess': material('ldRecess', '#a59c8a', 0.85),
        'shut': material('ldShutter', '#6d7a62', 0.7), 'door': M['door'], 'glass': M['glass'], 'dark': material('ldDark', '#2b2926', 0.95)}
for k, c in enumerate(WALLS):
    MATS[f'w{k}'] = material(f'ldWall{k}', c, 0.85, vary=c, vary_scale=40, bump=0.15, bump_scale=600)
for k, c in enumerate(ROOFS):
    MATS[f'r{k}'] = material(f'ldRoof{k}', c, 0.8, vary=sc._shade(c, 0.92), vary_scale=40, bump=0.3, bump_scale=500)

# ------------------------------------------------------------------ the Devil's Bridge: two arches on the pier in the river
EX, EY = east_of(CTR, 3)
BA = math.atan2(EY, EX)                                       # the bridge's line, across the gorge towards the town
BX, BY = CTR[3]


def on_bridge(u):
    return BX + EX * u, BY + EY * u


UP = min((RIVER.local(*[c * S for c in on_bridge(0.5 * i)])[1], 0.5 * i) for i in range(-40, 41))[1]   # the pier where the river runs
PW = 3.6                                                      # half the pier's width
ZS = 4.0                                                      # where the arches spring


def face(sgn):
    """Where the gorge's wall rises to the springing, towards the town (+1) or Borgo di Ponte (-1)."""
    u = UP + sgn * (PW + 6.0)
    while gz(*on_bridge(u)) < ZS + 1.5 and abs(u - UP) < 60.0:
        u += sgn * 0.25
    return u + sgn * 0.6


UL, UR = face(-1), face(1)
ZL = max(gz(*on_bridge(UL - k)) for k in (5.0, 8.0, 11.0))
ZR = max(gz(*on_bridge(UR + k)) for k in (5.0, 8.0, 11.0))
DECK = max(ZL, ZR) + 0.7
UEL, UER = UL - 13.0, UR + 13.0
ZB, ZF = ZS - 2.5, ZW - 1.5


def deck(u):
    """The roadway's height along the bridge: humped over the river, easing down onto each bank."""
    if u < UL - 2.0:
        return ZL + 0.25 + (DECK - ZL - 0.25) * sst(UEL, UL - 2.0, u)
    if u > UR + 2.0:
        return ZR + 0.25 + (DECK - ZR - 0.25) * sst(UER, UR + 2.0, u)
    return DECK + 0.9 * max(0.0, 1.0 - ((u - UP) / max(UP - UL, UR - UP)) ** 2)


def arc(a, b, grow=0.0, n=28):
    """An arch's curve from a to b over the springing, `grow` metres beyond its intrados."""
    r, c = (b - a) / 2, (a + b) / 2
    rise = min(1.1 * r, DECK - 3.6 - ZS)
    return [(c + (r + grow) * math.cos(math.pi - math.pi * i / n), ZS + (rise + grow) * math.sin(math.pi - math.pi * i / n)) for i in range(n + 1)]


TOP = [(UEL + (UER - UEL) * i / 40, deck(UEL + (UER - UEL) * i / 40)) for i in range(41)]
PL.set(BX, BY, BA, 0.0)
K.relief('bridge', 0.0, 0.0, 0.0, -1.0, -3.0, 3.0, [(UEL, ZB), (UL, ZB)] + arc(UL, UP - PW) + [(UP - PW, ZF), (UP + PW, ZF)] + arc(UP + PW, UR)
         + [(UR, ZB), (UER, ZB)] + list(reversed(TOP)))
for a, b in ((UL, UP - PW), (UP + PW, UR)):                    # the arch rings, standing proud of both faces
    K.relief('ring', 0.0, 0.0, 0.0, -1.0, -3.15, 3.15, arc(a, b, -0.05) + list(reversed(arc(a, b, 1.2))))
PTOP = [(u, z) for u, z in TOP if UL - 6.0 <= u <= UR + 6.0]
K.relief('ring', 0.0, 0.0, 0.0, -1.0, -3.25, 3.25, [(u, z - 0.5) for u, z in PTOP] + [(u, z) for u, z in reversed(PTOP)])   # the cornice under the parapets
for d0, d1 in ((-3.0, -2.5), (2.5, 3.0)):                     # the parapets
    K.relief('bridge', 0.0, 0.0, 0.0, -1.0, d0, d1, PTOP + [(u, z + 1.05) for u, z in reversed(PTOP)])
K.relief('road', 0.0, 0.0, 0.0, -1.0, -2.5, 2.5, TOP + [(u, z + 0.08) for u, z in reversed(TOP)])
K.solid('bridge', [(UP - PW, -3.0), (UP, -7.5), (UP + PW, -3.0), (UP + PW, 3.0), (UP, 7.5), (UP - PW, 3.0)], ZF, ZS + 1.2)   # the cutwaters
K.solid('ring', [(UP - PW - 0.3, -3.2), (UP, -7.9), (UP + PW + 0.3, -3.2), (UP + PW + 0.3, 3.2), (UP, 7.9), (UP - PW - 0.3, 3.2)], ZS + 1.2, ZS + 1.6)
BV, BF = [], []
rng = random.Random(41)
for u, v, r in ((UP, 0.0, 7.5), (UP - 4.5, -6.5, 3.0), (UP + 5.0, 6.0, 3.4), (UP + 3.0, -8.0, 2.2), (UP - 5.5, 7.0, 2.4)):   # the rock under the pier
    x, y = PL.xy(u, v)
    sc._block(BV, BF, x, y, (ZW - 1.2) * S, r * S, rng)
sc._mesh('ldPierRock', BV, BF, [scenery_rock('ldRock', '#9d9685', scale=0.05, bump=0.6, ao=0.015)], smooth=False)
PL.set()
reserve(BX, BY, BA, UEL, -4.0, UER, 4.0)

# ------------------------------------------------------------------ the Tempietto Longobardo on the cliff's edge, and the monastery round it
EX2, EY2 = east_of(CTR, 2)
AT = math.atan2(EY2, EX2)
PX2, PY2 = CTR[2]


def brink(y, x_start):
    """How far east of the line through (PX2, PY2) the cliff's edge lies at y in the Tempietto's frame."""
    x = x_start
    while gz(*framed(PX2, PY2, AT, x, y)) > ZTOP * 0.82 and x > 0.0:
        x -= 0.25
    return x


TU = max(brink(y, GW + 14.0) for y in (-5.5, 0.0, 5.5)) + 2.5 + 4.0
TX, TY = framed(PX2, PY2, AT, TU, 0.0)
PL.set(TX, TY, AT, ground_under(TX, TY, AT, -4.0, -5.5, 4.0, 5.5)[0])
TO = [(-4.0, -5.5), (4.0, -5.5), (4.0, 5.5), (-4.0, 5.5)]
K.box('tstone', -4.0, -5.5, 4.0, 5.5, -1.5, 10.5)
K.band('tstone', TO, -1.5, 1.0, 0.3)
K.band('trim', TO, 10.0, 10.5, 0.3)
K.prism_y('tile', -5.9, 5.9, [(-4.5, 10.45), (4.5, 10.45), (0.0, 16.2)])
K.relief('tstone', 0.0, -5.5, 0.0, -1.0, -0.2, 0.45, [(-4.0, 10.4), (4.0, 10.4), (0.0, 15.6)])        # its front gable in stone
for y in (-3.0, 0.0, 3.0):                                     # the tall windows over the gorge
    K.window(-4.0, y, 4.5, 1.1, 3.0, -1.0, 0.0, shape='round', frame='trim', glass='glass', sill=False, bars=False, depth=0.3)
K.window(0.0, -5.5, 6.2, 1.1, 2.6, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=False, bars=False, depth=0.3)
K.opening('dark', 0.0, -5.95, 11.6, 1.2, 1.4, 0.0, -1.0, 'round', 0.3)
K.portal(0.0, -5.5, 0.0, 1.8, 3.2, 0.0, -1.0, orders=1, shape='round', frame='trim', inner='recess', door='door', step=0.3)
PL.set()
reserve(TX, TY, AT, -4.5, -6.0, 4.5, 6.0)
XD = max(brink(y, GW + 14.0) for y in (8.0, 20.0, 32.0)) + 2.5 - TU    # the long range on the cliff's edge, upstream
WINGS = [(XD, 7.0, XD + 9.0, 26.0, 10.5, (-1.0, 0.0), 'w0', 'r0'),     # each (x0, y0, x1, y1, height, front, wall, roof) in the Tempietto's frame
         (max(5.0, XD + 9.5), 6.5, 24.0, 14.5, 9.5, (0.0, -1.0), 'w2', 'r1'),
         (16.0, -13.0, 24.0, 6.5, 9.5, (-1.0, 0.0), 'w0', 'r2'),
         (5.0, -13.0, 16.0, -7.0, 8.5, (0.0, -1.0), 'w4', 'r0')]
for x0, y0, x1, y1, h, front, wall, roof in WINGS:
    PL.set(TX, TY, AT, ground_under(TX, TY, AT, x0, y0, x1, y1)[0])
    K.house(x0, y0, x1, y1, h, wall, roof=roof, trim='trim', front=front, roof_kind='hip', shutters='shut')
    PL.set()
    reserve(TX, TY, AT, x0 - 0.5, y0 - 0.5, x1 + 0.5, y1 + 0.5)
CX, CY = framed(TX, TY, AT, 10.5, -0.5)                          # the cloister's well
PL.set(CX, CY, AT, gz(CX, CY))
lathe('ldWell', TSTONE, [(0.0, 0.0), (1.1 * S, 0.0), (1.1 * S, 0.9 * S), (0.8 * S, 0.9 * S), (0.8 * S, 0.2 * S), (0.0, 0.2 * S)], PL.p(0.0, 0.0, 0.0), segs=20)
PL.set()

# ------------------------------------------------------------------ the cathedral: its stone front, the aisles, the campanile, the square
DX, DY = 48.0, 22.0
PL.set(DX, DY, 0.0, ground_under(DX, DY, 0.0, -9.5, -18.0, 9.5, 18.0)[0])
K.box('dstone', -4.6, -18.0, 4.6, 18.0, -1.0, 17.0)
for sx in (-1, 1):
    K.box('dstone', min(sx * 4.6, sx * 9.0), -18.0, max(sx * 4.6, sx * 9.0), 18.0, -1.0, 10.5)
    K.prism_y('r1', -18.0, 18.4, [(sx * 9.4, 10.45), (sx * 4.55, 10.45), (sx * 4.55, 13.4)])
    for y in (-10.0, -3.0, 4.0, 11.0):
        K.window(sx * 9.0, y, 4.0, 1.2, 3.6, float(sx), 0.0, shape='round', frame='dtrim', glass='glass', sill=False, bars=False, depth=0.3)
        K.window(sx * 4.6, y, 13.8, 1.0, 2.4, float(sx), 0.0, shape='round', frame='dtrim', glass='glass', sill=False, bars=False, depth=0.3)
K.prism_y('r0', -17.6, 18.4, [(-5.0, 16.95), (5.0, 16.95), (0.0, 20.4)])
K.box('dstone', -9.6, -18.9, 9.6, -18.0, -1.0, 11.6)                   # the front, standing proud
K.box('dstone', -5.0, -18.9, 5.0, -18.0, 11.0, 18.2)
K.pediment(-5.4, -18.9, 5.4, -18.9, 18.2, 3.6, out=0.5, role='dtrim')
K.relief('dstone', -7.3, -18.9, 0.0, -1.0, -0.2, 0.0, [(-2.3, 11.6), (2.3, 11.6), (2.3, 14.2)])   # the half-gables over the aisles
K.relief('dstone', 7.3, -18.9, 0.0, -1.0, -0.2, 0.0, [(-2.3, 11.6), (2.3, 11.6), (-2.3, 14.2)])
K.pilasters(-9.6, -18.9, -5.0, -18.9, 1, 0.0, 11.0, w=0.9, out=0.35, role='dtrim')
K.pilasters(5.0, -18.9, 9.6, -18.9, 1, 0.0, 11.0, w=0.9, out=0.35, role='dtrim')
K.relief('dtrim', 0.0, -18.9, 0.0, -1.0, -0.2, 0.4, [(-9.8, 10.9), (9.8, 10.9), (9.8, 11.6), (-9.8, 11.6)])   # the cornice across the front
K.portal(0.0, -18.9, 0.0, 3.4, 6.4, 0.0, -1.0, orders=3, shape='round', frame='dtrim', inner='recess', door='door', step=0.35)
for x in (-7.3, 7.3):
    K.portal(x, -18.9, 0.0, 1.8, 4.0, 0.0, -1.0, orders=1, shape='round', frame='dtrim', inner='recess', door='door', step=0.3)
    K.window(x, -18.9, 6.6, 1.1, 2.6, 0.0, -1.0, shape='round', frame='dtrim', glass='glass', sill=False, bars=False, depth=0.3)
K.rose(0.0, -18.9, 14.4, 2.0, 0.0, -1.0, DTRIM, M['glass'], spokes=12, name='ldRose')
for x0, x1 in ((-12.4, -9.6), (9.6, 12.4)):                     # the steps along the front
    K.box('pave2', x0, -21.0, x1, -18.0, -1.0, 0.3)
K.box('pave2', -9.6, -21.0, 9.6, -18.9, -1.0, 0.3)
PL.set()
reserve(DX, DY, 0.0, -12.5, -21.5, 9.6, 18.5)
CAX, CAY = DX - 13.5, DY - 9.0                                   # the campanile beside the front
PL.set(CAX, CAY, 0.0, ground_under(CAX, CAY, 0.0, -3.2, -3.2, 3.2, 3.2)[0])
CO = [(-3.2, -3.2), (3.2, -3.2), (3.2, 3.2), (-3.2, 3.2)]
K.box('cstone', -3.2, -3.2, 3.2, 3.2, -1.0, 31.0)
K.band('cstone', CO, -1.0, 1.4, 0.3)
for zb in (10.0, 20.0, 25.4, 30.6):
    K.band('dtrim', CO, zb, zb + 0.45, 0.25)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
    for u in (-1.2, 1.2):                                          # the belfry's paired openings
        K.opening('dark', nx * 3.2 - ny * u, ny * 3.2 + nx * u, 26.2, 1.4, 3.6, nx, ny, 'round', 0.4)
    K.window(nx * 3.2, ny * 3.2, 14.0, 0.8, 2.0, nx, ny, shape='round', frame='dtrim', glass='glass', sill=False, bars=False, depth=0.3)
K.hip('r2', -3.2, -3.2, 3.2, 3.2, 31.05, 5.2, over=0.5)
PL.set()
reserve(CAX, CAY, 0.0, -3.8, -3.8, 3.8, 3.8)
SQ = (DX - 14.0, DY - 38.0, DX + 14.0, DY - 21.5)                 # the square before the cathedral, and the street up from the bridge
NI, NJ = round((SQ[2] - SQ[0]) / 2.2), round((SQ[3] - SQ[1]) / 2.2)
FW, FD = (SQ[2] - SQ[0]) / NI, (SQ[3] - SQ[1]) / NJ
STONES = [(SQ[0] + FW * (i + 0.5), SQ[1] + FD * (j + 0.5), FW, FD) for i in range(NI) for j in range(NJ)]
SA, SB = on_bridge(UR + 4.0), (SQ[0] + 2.0, (SQ[1] + SQ[3]) / 2)
SL = math.hypot(SB[0] - SA[0], SB[1] - SA[1])
SNX, SNY = (SA[1] - SB[1]) / SL, (SB[0] - SA[0]) / SL
NS = max(2, round(SL / 2.1))
for k in range(1, NS):                                             # the street's setts, from the bridge's end to the square
    t = k / NS
    STONES += [(SA[0] + (SB[0] - SA[0]) * t + SNX * v, SA[1] + (SB[1] - SA[1]) * t + SNY * v, 2.0, 2.0) for v in (-2.1, 0.0, 2.1)]
for k, (x, y, w, d) in enumerate(STONES):
    z = gz(x, y)
    if z < ZTOP * 0.8:
        continue
    K.box('pave' if (3 * k) % 7 else 'pave2', x - w / 2 + 0.07, y - d / 2 + 0.07, x + w / 2 - 0.07, y + d / 2 - 0.07, z - 0.4, z + 0.07)
reserve(0.0, 0.0, 0.0, SQ[0], SQ[1], SQ[2], SQ[3])
for t in (0.25, 0.5, 0.75):
    RES.append((SA[0] + (SB[0] - SA[0]) * t, SA[1] + (SB[1] - SA[1]) * t, 5.0))

# ------------------------------------------------------------------ the old town on the cliff, and Borgo di Ponte across the bridge
HOUSES = []
hr = random.Random(77)


def try_house(cx, cy, w, d):
    corners = [(cx + sx * w / 2, cy + sy * d / 2) for sx in (-1, 1) for sy in (-1, 1)]
    if any(PL.r(x, y) > PL.reach - 13.0 for x, y in corners):
        return False
    if any(abs(side(x, y)) < GW - 2.0 for x, y in corners):            # right up to the brink, as Cividale's houses stand (the slope test keeps them on top)
        return False
    lo, hi = ground_under(cx, cy, 0.0, -w / 2, -d / 2, w / 2, d / 2)
    if hi - lo > 3.0 or lo < ZTOP * 0.6:
        return False
    rad = 0.5 * math.hypot(w, d)
    if any(math.hypot(cx - x, cy - y) < rad + r for x, y, r in RES):
        return False
    RES.append((cx, cy, rad + 0.6))
    land.occupy(cx * S, cy * S, rad * S)
    HOUSES.append((cx, cy, w, d, lo))
    return True


for y in [-84.0 + 9.5 * j for j in range(19)]:
    x = -90.0 + hr.uniform(0.0, 5.0)
    while x < 90.0:
        w, d = hr.uniform(7.0, 10.0), hr.uniform(6.5, 8.5)
        cx, cy = x + w / 2, y + hr.uniform(-1.0, 1.0)
        town = side(cx, cy) > 0.0 or (-60.0 < cy < 50.0)
        if town:
            try_house(cx, cy, w, d)
        x += w + hr.uniform(1.0, 2.2)
for cy in [-64.0 + 4.0 * j for j in range(30)]:                    # smaller houses in the gaps the rows left
    for cx in [-80.0 + 4.0 * i for i in range(41)]:
        if math.hypot(cx, cy) < 80.0 and (side(cx, cy) > 0.0 or -60.0 < cy < 50.0):
            try_house(cx + hr.uniform(-1.0, 1.0), cy + hr.uniform(-1.0, 1.0), hr.uniform(6.5, 8.5), hr.uniform(6.0, 7.5))
for k, (cx, cy, w, d, lo) in enumerate(HOUSES):
    PL.set(cx, cy, 0.0, lo)
    K.house(-w / 2, -d / 2, w / 2, d / 2, hr.choice((7.5, 8.5, 9.5, 11.0)), f'w{k % 5}', roof=f'r{(k * 7) % 3}', trim='trim', front=(0.0, -1.0),
            roof_kind='hip' if k % 3 == 0 else 'gable', shutters='shut')
PL.set()
K.build(MATS, 'ld')

# ------------------------------------------------------------------ the clumps of trees, the meadow and its grass


GRID = {}
for rx, ry, rr in RES:
    for i in range(int((rx - rr) // 10.0), int((rx + rr) // 10.0) + 1):
        for j in range(int((ry - rr) // 10.0), int((ry + rr) // 10.0) + 1):
            GRID.setdefault((i, j), []).append((rx, ry, rr))


def open_ground(x, y):
    """Above 0 on open ground, clear of the bridge, the buildings, the square and the houses (tile units in)."""
    X, Y = x / S, y / S
    near = GRID.get((int(X // 10.0), int(Y // 10.0)), ())
    return min([(PL.reach * S - 0.01 - math.hypot(x, y)) / 0.02] + [(math.hypot(X - rx, Y - ry) - rr) * S / 0.02 for rx, ry, rr in near])


for k, (cx, cy, r) in enumerate(((-72.0, 30.0, 12.0), (-40.0, 74.0, 10.0), (12.0, 74.0, 9.0), (64.0, 50.0, 8.0),
                                 (72.0, -40.0, 7.0), (-56.0, -44.0, 7.0), (60.0, -54.0, 6.5))):
    wood(land, lambda x, y, cx=cx, cy=cy, r=r: min(1.0 - math.hypot(x - cx * S, y - cy * S) / (r * S), open_ground(x, y)), kind='broadleaf', size=0.08,
         density=3.0, cap=16, gaps=0.02, edge=0.02, seed=130 + k, colours=('#4a7634', '#55803a', '#5e8a3e'))
grass_drifts(land, open_ground, size=0.03, cap=2600, seed=71, density=10.0, colours=('#598241', '#648e48', '#4f753b'))
grass_drifts(land, lambda x, y: min(open_ground(x, y), (math.hypot(x, y) - 1.3) / 0.03), size=0.018, cap=1000, seed=73, density=25.0,
             colours=('#598241', '#648e48', '#4f753b'))                 # short tufts out to the rim

# ------------------------------------------------------------------ people on the bridge, in the square and by the Tempietto
SPOTS = [(*on_bridge(u), deck(u) + 0.08) for u in (UP - 12.0, UP - 3.0, UP + 6.0, UP + 14.0)]
SPOTS += [(x, y, gz(x, y) + 0.07) for x, y in ((SQ[0] + 8.0, SQ[1] + 6.0), (SQ[0] + 18.0, SQ[1] + 11.0), (SQ[0] + 27.0, SQ[1] + 5.0),
                                               (DX - 3.0, DY - 23.0), framed(TX, TY, AT, 1.0, -8.5))]
K.people(SPOTS, PL.people_scale(1.5), seed=611)
R_TURN = Matrix.Rotation(math.radians(-24.0), 4, 'Z')   # the bridge's arches and the cathedral's front to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('longobards-in-italy-cividale')
