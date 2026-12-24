# Birka and Hovgården, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: Björkö in
# Lake Mälaren, where the Viking town of Birka stood: the hill with Ansgar's granite cross on its top and
# granite knolls on its flanks, the reed-thatched houses of the town by the shore, the grave mounds of the
# Hemlanden field behind, the wooden jetty with a longship moored at it (shields along her sides, her
# sail furled on the yard), the lake, granite shore, pines and birches (scenery's Land, wood,
# grass_drifts), people.
# Run: blender -b --factory-startup -P birka-and-hovgarden.py -- birka-and-hovgarden-1024.png 1024 birka-and-hovgarden.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import wood_material
from scenery import Land, wood, grass_drifts, scenery_rock
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.03, origin=(2.0, 2.0))
S = PL.S
M['bkWattle'] = cavity(banded(material('bkWattle', '#8a6a47', 0.9, vary='#7b5d3e', vary_scale=40, bump=0.5, bump_scale=500), 'Z', 1.0 / (0.25 * S), 0.4), 0.03, 0.5)
M['bkThatch'] = cavity(banded(material('bkThatch', '#a48d5d', 0.95, vary='#957f52', vary_scale=40, bump=0.7, bump_scale=700), 'Z', 1.0 / (0.3 * S), 0.35), 0.03, 0.45)
M['bkGranite'] = cavity(material('bkGranite', '#b9b3ab', 0.85, vary='#aca59c', vary_scale=15, bump=0.25, bump_scale=200), 0.03, 0.5)
M['bkWood'] = wood_material('bkWood', '#6f5438', '#55402a')
M['bkHull'] = wood_material('bkHull', '#5a4330', '#45331f')
M['bkDark'] = material('bkDark', '#2b2520', 0.9)
M['bkDoor'] = material('bkDoor', '#4a3828', 0.8)
M['bkSail'] = material('bkSail', '#e8dec6', 0.9)
M['bkYellow'] = material('bkYellow', '#e2b93b', 0.6)
M['bkBlue'] = material('bkBlue', '#2f5f9a', 0.6)
M['bkWhite'] = material('bkWhite', '#efe9dc', 0.7)
M['bkGreen'] = material('bkGreen', '#3f6e45', 0.7)
M['bkWater'] = material('bkWater', '#2f6f86', 0.06, vary='#397c92', vary_scale=3, bump=0.04, bump_scale=40, coat=0.8)

WL = -0.012                                          # the lake's level above G, in tile units
LEVEL = WL / S
HX, HY, HR, HH = -20.0, 18.0, 20.0, 9.0              # the hill: centre, radius, height
MOUNDS = ((10.0, 20.0, 4.0, 1.9), (18.0, 24.5, 5.0, 2.5), (26.0, 19.0, 3.5, 1.6), (13.5, 30.5, 4.5, 2.2), (24.0, 31.0, 3.5, 1.7),
          (31.5, 25.5, 3.0, 1.4), (5.5, 28.0, 3.5, 1.6), (16.0, 15.5, 3.0, 1.3), (30.0, 14.0, 3.0, 1.4), (2.0, 19.0, 3.0, 1.4))


# ------------------------------------------------------------------ the ground: the lake, the shore, the hill, the mounds
def shore_d(xm, ym):
    """How far into the lake a point lies, in metres (above 0 in the lake)."""
    return -30.0 + 0.004 * (xm + 5.0) ** 2 - ym + 0.8 * math.sin(xm / 5.0) + 0.5 * math.sin(ym / 3.3 + 0.7)


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


def gm(xm, ym):
    d = shore_d(xm, ym)
    if d >= 0.0:
        return LEVEL
    h = 0.4 + 0.25 * mnoise.noise(Vector((xm * 0.08, ym * 0.08, 0.6)))
    e = math.hypot(xm - HX, ym - HY) / HR
    if e < 1.0:
        h += HH * (1.0 - e * e) ** 2
    for mx, my, mr, mh in MOUNDS:
        e = math.hypot(xm - mx, ym - my) / mr
        if e < 1.0:
            h += mh * (1.0 - e * e) ** 1.5
    return min(h, LEVEL + 0.15 - 0.5 * d)


class Island(Land):
    def pick(self, z, nzv, x, y):
        if z < WL + 0.0008:
            return IW
        d = shore_d(*to_m(x, y))
        if d > -1.0 and math.hypot(x, y) < PLINTH_R - 0.03:
            return IG
        return Land.pick(self, z, nzv, x, y)


land = Island(base=lambda x, y: gm(*to_m(x, y)) * S, grass=('#6b9944', '#84a853'))
IW = land.mat(M['bkWater'])
IG = land.mat(scenery_rock('bkShore', '#857c74', '#71695f'))
land.build()
K = Kit(PL)

# ------------------------------------------------------------------ Ansgar's cross on the hilltop
CZ = gm(HX, HY)
for h0, h1, r in ((-1.0, 0.75, 3.3), (0.7, 1.5, 2.4), (1.45, 5.4, 1.5)):       # the stepped base and the pedestal
    K.box('granite', HX - r, HY - r, HX + r, HY + r, CZ + h0, CZ + h1)
K.box('granite', HX - 1.7, HY - 1.7, HX + 1.7, HY + 1.7, CZ + 5.35, CZ + 5.8)
K.box('granite', HX - 0.68, HY - 0.68, HX + 0.68, HY + 0.68, CZ + 5.75, CZ + 18.0)
K.box('granite', HX - 3.0, HY - 0.65, HX + 3.0, HY + 0.65, CZ + 14.1, CZ + 15.45)


# ------------------------------------------------------------------ the town's thatched houses
def viking_house(cx, cy, L, D, a, wall_h=1.8):
    nx, ny = -math.sin(a), math.cos(a)               # the house's side, square to its ridge
    zb = min(gm(cx + ux * L / 2 + vx * D / 2, cy + uy * L / 2 + vy * D / 2)
             for ux, uy in ((math.cos(a), math.sin(a)), (-math.cos(a), -math.sin(a))) for vx, vy in ((nx, ny), (-nx, -ny)))
    K.turned_box('wattle', cx, cy, L, D, zb - 0.6, zb + wall_h, a)
    ridge = zb + wall_h + 0.7 * D
    K.side_prism('wattle', cx, cy, nx, ny, L, [(-D / 2, zb + wall_h - 0.05), (D / 2, zb + wall_h - 0.05), (0.0, ridge - 0.25)])
    K.side_prism('thatch', cx, cy, nx, ny, L + 1.0, [(-D / 2 - 0.6, zb + 1.2), (0.0, ridge), (D / 2 + 0.6, zb + 1.2), (D / 2 + 0.6, zb + 1.65),
                                                    (0.0, ridge + 0.5), (-D / 2 - 0.6, zb + 1.65)])
    K.opening('door', cx - nx * D / 2, cy - ny * D / 2, zb, 1.0, 1.55, -nx, -ny, 'rect', 0.3)
    HOUSES.append((cx, cy, max(L, D) / 2 + 1.0))


HOUSES = []
for cx, cy, L, D, a in ((6.0, -14.0, 16.0, 6.5, 0.3), (21.0, -10.0, 9.0, 5.0, -0.2), (-6.0, -6.0, 8.0, 5.0, 0.5), (-8.0, -20.0, 9.0, 5.5, 0.15),
                        (19.0, 4.0, 7.0, 4.5, -0.35), (5.0, 2.0, 7.0, 4.5, 0.1)):
    viking_house(cx, cy, L, D, a)

# ------------------------------------------------------------------ the jetty and the longship
JX0, JX1, JY0, JY1 = -2.0, 0.6, -42.0, -26.5         # the jetty's stem from the shore
PX0, PX1 = JX0, 21.0                                 # its head, running along the shore
DZ = LEVEL + 0.9
K.box('wood', JX0, JY0, JX1, JY1, DZ - 0.2, DZ)
K.box('wood', PX0, JY0, PX1, JY0 + 2.6, DZ - 0.2, DZ)
for y in [JY0 + 2.9 + 2.4 * k for k in range(5)]:
    for x in (JX0 + 0.2, JX1 - 0.2):
        K.box('wood', x - 0.15, y - 0.15, x + 0.15, y + 0.15, LEVEL - 0.6, DZ - 0.15)
for x in [PX0 + 0.3 + 2.4 * k for k in range(10)]:
    for y in (JY0 + 0.2, JY0 + 2.4):
        K.box('wood', x - 0.15, y - 0.15, x + 0.15, y + 0.15, LEVEL - 0.6, DZ - 0.15)

SX, SY, SL, SB, F = 12.0, -36.3, 19.6, 5.0, 1.4      # the longship, her keel along x, everything 1.4 times
rings = []
for i in range(17):
    t = -0.97 + 1.94 * i / 16
    w = max(0.08, SB / 2 * (1.0 - abs(t) ** 2.2) ** 0.7)
    bottom = LEVEL - 0.6 * F * (1.0 - t * t)
    top = LEVEL + (0.9 + 1.4 * abs(t) ** 5) * F
    dd = top - bottom
    u = t * SL / 2
    sec = [(-w, top), (-0.85 * w, top - 0.45 * dd), (-0.45 * w, bottom + 0.15 * F), (0.0, bottom), (0.45 * w, bottom + 0.15 * F), (0.85 * w, top - 0.45 * dd), (w, top)]
    rings.append([PL.p(SX + u, SY + v, z) for v, z in sec])
loft('bkLongship', M['bkHull'], rings, cap=True, smooth=False)
for sgn in (-1.0, 1.0):                               # the stems rising and curling at both ends
    e = SX + sgn * SL / 2 * 0.97
    tube(f'bkStem{int(sgn)}', M['bkHull'], [PL.p(e - sgn * 0.3 * F, SY, LEVEL + 2.1 * F), PL.p(e + sgn * 0.4 * F, SY, LEVEL + 3.0 * F),
                                           PL.p(e + sgn * 0.5 * F, SY, LEVEL + 3.9 * F), PL.p(e + sgn * 0.1 * F, SY, LEVEL + 4.3 * F)], 0.16 * F * S)
SHIELD = (M['bkYellow'], M['bkWhite'], M['bkBlue'], M['bkGreen'])
for side in (-1.0, 1.0):
    for k in range(9):
        t = -0.62 + 1.24 * k / 8
        w = SB / 2 * (1.0 - abs(t) ** 2.2) ** 0.7
        lathe(f'bkShield{int(side)}{k}', SHIELD[k % 4], [(0.42 * F * S, -0.05 * S), (0.42 * F * S, 0.05 * S), (0.0, 0.05 * S)], (0.0, 0.0, 0.0), segs=16,
              matrix=Matrix.Translation(PL.p(SX + t * SL / 2, SY + side * (w + 0.07), LEVEL + (0.7 + 1.4 * abs(t) ** 5) * F)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
K.box('wood', SX - 0.18, SY - 0.18, SX + 0.18, SY + 0.18, LEVEL + 0.2, LEVEL + 9.5 * F)
K.box('wood', SX - 0.14, SY - 3.6 * F, SX + 0.14, SY + 3.6 * F, LEVEL + 8.6 * F, LEVEL + 8.8 * F)
tube('bkSail', M['bkSail'], [PL.p(SX, SY - 3.4 * F, LEVEL + 8.4 * F), PL.p(SX, SY, LEVEL + 8.35 * F), PL.p(SX, SY + 3.4 * F, LEVEL + 8.4 * F)], 0.32 * F * S)

# ------------------------------------------------------------------ pines and birches, meadow, people
CLEAR = [(HX, HY, 5.0)] + HOUSES + [(mx, my, mr + 0.5) for mx, my, mr, mh in MOUNDS]


def keep_clear(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S + 1.0
    if any(math.hypot(xm - cx, ym - cy) < cr + m for cx, cy, cr in CLEAR):
        return True
    if JX0 - 3.0 - m < xm < PX1 + 3.0 + m and ym < JY1 + 3.0 + m:
        return True
    if -14.0 < xm < 32.0 and -26.0 < ym < 36.0:     # the town's and the mound field's open ground
        return True
    return shore_d(xm, ym) > -4.0 - m


for k, (gx, gy, gr, cap) in enumerate(((-22.0, 36.0, 15.0, 70), (-42.0, 4.0, 11.0, 45), (-34.0, -18.0, 8.0, 25), (22.0, 44.0, 10.0, 35),
                                       (42.0, 22.0, 9.0, 30))):   # a few big woods round the edges and behind the cross
    wood(land, area=(*PL.xy(gx, gy), gr * S), kind='mixed', size=0.05, cap=cap, seed=29 + k, avoid=keep_clear, gaps=0.08, density=1.8, edge=0.12)


def drift_clear(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S + 0.5
    if shore_d(xm, ym) > -0.8:
        return True
    return any(math.hypot(xm - cx, ym - cy) < cr + m for cx, cy, cr in [(HX, HY, 4.0)] + HOUSES)


grass_drifts(land, area=None, size=0.026, density=1.0, cap=300, seed=35, avoid=drift_clear)
spots = [(-0.7, -31.0, DZ), (8.0, -40.7, DZ), (HX + 3.0, HY - 2.0, gm(HX + 3.0, HY - 2.0)), (HX - 2.5, HY - 3.0, gm(HX - 2.5, HY - 3.0))]
spots += [(x, y, gm(x, y)) for x, y in ((2.0, -22.0), (14.0, -20.0), (-2.0, -11.0), (12.0, -4.0), (26.0, -16.0), (16.0, 20.5))]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=829)

K.build({'granite': M['bkGranite'], 'wattle': M['bkWattle'], 'thatch': M['bkThatch'], 'door': M['bkDoor'], 'wood': M['bkWood']})

R = Matrix.Rotation(math.radians(5.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('birka-and-hovgarden')
