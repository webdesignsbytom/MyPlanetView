# Naval Port of Karlskrona, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: the
# round harbour of Kungsholm fort at the mouth of the naval port, its basin ringed by a granite quay wall
# with arched casemates in its inner face and a parapet along its top, the grassed rampart round it with a
# gravel walk and cannon looking out to sea, the two piers of the entrance with lamps on their round heads;
# the fort's ochre barracks, a red wooden house, the Swedish flag on the rampart; a grey naval launch in the
# basin and a motor boat at sea; granite shores and skerries, pines and birches (scenery's Land and wood),
# people.
# Run: blender -b --factory-startup -P naval-port-of-karlskrona.py -- naval-port-of-karlskrona-1024.png 1024 naval-port-of-karlskrona.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, mountain, scenery_rock
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.025, origin=(4.0, -3.0))
S = PL.S
M['ksGranite'] = cavity(ashlar('ksGranite', '#aaa29a', '#8a837b', '#9d958d', 1.8, 0.75, S), 0.03, 0.5)
M['ksOchre'] = cavity(material('ksOchre', '#dcae55', 0.85, vary='#d2a24a', vary_scale=15), 0.04, 0.5)
M['ksRed'] = cavity(material('ksRed', '#97392c', 0.85, vary='#8a3328', vary_scale=15), 0.04, 0.5)
M['ksWhite'] = cavity(material('ksWhite', '#f1eee6', 0.85, vary='#e8e3d8', vary_scale=15), 0.04, 0.5)
M['ksTile'] = cavity(banded(material('ksTile', '#a9503a', 0.8, vary='#964532', vary_scale=30, bump=0.5, bump_scale=300), 'Z', 1.0 / (0.4 * S), 0.6), 0.02, 0.45)
M['ksRoofDark'] = cavity(banded(material('ksRoofDark', '#4c4f54', 0.8, vary='#42454a', vary_scale=30, bump=0.4, bump_scale=300), 'Z', 1.0 / (0.35 * S), 0.5), 0.02, 0.45)
M['ksDark'] = material('ksDark', '#23272b', 0.95)
M['ksDoor'] = material('ksDoor', '#3f4a3a', 0.7)
M['ksGun'] = material('ksGun', '#1c1d20', 0.45)
M['ksCarriage'] = material('ksCarriage', '#5b4632', 0.8)
M['ksBlue'] = material('ksBlue', '#1f5aa6', 0.6)
M['ksYellow'] = material('ksYellow', '#f2c318', 0.6)
M['ksLampGlass'] = material('ksLampGlass', '#f6efd5', 0.3)
M['ksHullGrey'] = material('ksHullGrey', '#7c858e', 0.5)
M['ksHullDark'] = material('ksHullDark', '#454c54', 0.5)
M['ksHullLight'] = material('ksHullLight', '#c9cdd1', 0.6)
M['ksHull'] = material('ksHull', '#f1eee6', 0.5)
M['ksWater'] = material('ksWater', '#2c6f86', 0.06, vary='#367d93', vary_scale=3, bump=0.04, bump_scale=40, coat=0.8)
M['ksGravel'] = material('ksGravel', '#c8bea9', 0.92, vary='#bab09a', vary_scale=60, bump=0.4, bump_scale=600)

WL = -0.012                                          # the water's level above G, in tile units
LEVEL = WL / S                                       # the same in metres
RI, RO, RT = 30.0, 32.2, 4.75                        # the quay wall's inner and outer radius and its top
TOP = 4.6                                            # the rampart's top
GAP = math.degrees(math.asin(5.0 / RI))              # half the entrance, in degrees either side of due south
SKERRIES = ((-20.0, -49.0, 3.4, 2.2, 41), (24.0, -51.0, 3.8, 2.8, 42), (28.5, -47.5, 2.6, 1.7, 43))   # x, y, radius, height (m), seed


# ------------------------------------------------------------------ the ground: the basin, the rampart, the shore
def shore_y(xm):
    return -42.0 + 0.009 * xm * xm


def shore_d(xm, ym):
    """How far into the sea a point lies, in metres (above 0 in the sea)."""
    return shore_y(xm) - ym + 0.9 * math.sin(xm / 6.0) + 0.5 * math.sin(xm / 2.7 + 1.3)


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


def gm(xm, ym):
    """The ground's height in metres (the water's level in the basin, the entrance and the sea)."""
    r = math.hypot(xm, ym)
    if r < RI + 1.0 or (abs(xm) < 5.4 and ym < 0.0):
        return LEVEL
    d = shore_d(xm, ym)
    if d >= 0.0:
        h = LEVEL
    else:
        ring = TOP - (TOP - 0.4) * sst(36.0, 42.0, r)
        h = max(ring, 0.4 + 0.3 * mnoise.noise(Vector((xm * 0.09, ym * 0.09, 0.4))))
        h = min(h, LEVEL + 0.15 - 0.75 * d)
    return h


def ground_h(x, y):
    return gm(*to_m(x, y)) * S


class Harbour(Land):
    def pick(self, z, nzv, x, y):
        if z < WL + 0.0008:
            return IW
        xm, ym = to_m(x, y)
        r = math.hypot(xm, ym)
        d = shore_d(xm, ym)
        if d > 0.3:                                  # out in the sea: the skerries' rock, never grass
            i = Land.pick(self, z, nzv, x, y)
            return IG if i in (0, 1) else i
        if math.hypot(x, y) < PLINTH_R - 0.03:
            if 32.6 < r < 34.0 and z > (TOP - 0.3) * S:
                return IP
            if abs(ym) < 1.5 and 35.5 < xm < 44.0:
                return IP
            if d > -1.0:
                return IG
        return Land.pick(self, z, nzv, x, y)


land = Harbour(base=ground_h, grass=('#689a44', '#74a54b'))
IW = land.mat(M['ksWater'])
IP = land.mat(M['ksGravel'])
IG = land.mat(scenery_rock('ksShore', '#857c74', '#71695f'))
for sx, sy, sr, sh, sd in SKERRIES:                  # the skerries: low granite islands, rough
    mountain(land, PL.xy(sx, sy), radius=sr * S, height=sh * S, seed=sd, snowline=5.0, ribs=5, rock=('#6f6862', '#7b736b'), scree='#857d74')
land.build()
K = Kit(PL)


# ------------------------------------------------------------------ the round harbour: quay wall, parapet, casemates, piers
def arc(r0, r1, z0, z1, a0, a1, step=2.0):
    n = max(2, int(abs(a1 - a0) / step) + 1)
    rings = []
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n)
        c, s_ = math.cos(a), math.sin(a)
        rings.append([PL.p(r * c, r * s_, z) for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))])
    return rings


A0, A1 = -90.0 + GAP, 270.0 - GAP
loft('ksQuay', M['ksGranite'], arc(RI, RO, LEVEL - 0.6, RT, A0, A1), cap=True, smooth=False)
loft('ksParapet', M['ksGranite'], arc(RI - 0.05, RI + 0.75, RT - 0.1, RT + 0.95, A0, A1), cap=True, smooth=False)
NC = 34
for k in range(NC):
    a = math.radians(A0 + 4.0 + (A1 - A0 - 8.0) * (k + 0.5) / NC)
    c, s_ = math.cos(a), math.sin(a)
    K.opening('dark', RI * c, RI * s_, 0.9, 1.5, 2.3, -c, -s_, 'round', 0.4)

for sx in (-1.0, 1.0):
    x0, x1 = sorted((sx * 5.0, sx * 7.4))
    K.box('granite', x0, -38.0, x1, -30.0, LEVEL - 0.6, RT)
    K.box('granite', x0, -46.0, x1, -37.9, LEVEL - 0.6, 2.6)
    cylinder(f'ksHead{int(sx)}', M['ksGranite'], 1.5 * S, (2.75 - LEVEL + 0.6) * S, PL.p(sx * 6.2, -46.0, LEVEL - 0.6), segs=32)
    K.lamp(sx * 6.2, -46.0, 5.4)

# ------------------------------------------------------------------ cannon on the rampart, the flag
for k, deg in enumerate((-25.0, -42.0, -58.0, -122.0, -138.0, -155.0)):
    a = math.radians(deg)
    c, s_ = math.cos(a), math.sin(a)
    tx, ty = -s_, c
    cx, cy = 35.0 * c, 35.0 * s_
    K.turned_box('carriage', cx, cy, 1.4, 1.4, TOP - 0.05, TOP + 0.6, a)
    for sw in (-1.0, 1.0):
        lathe(f'ksWheel{k}{int(sw)}', M['ksGun'], [(0.55 * S, -0.1 * S), (0.55 * S, 0.1 * S), (0.0, 0.1 * S)], (0.0, 0.0, 0.0), segs=16,
              matrix=Matrix.Translation(PL.p(cx + tx * 0.8 * sw, cy + ty * 0.8 * sw, TOP + 0.5)) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    tube(f'ksCannon{k}', M['ksGun'], [PL.p(cx - c * 1.6, cy - s_ * 1.6, TOP + 0.85), PL.p(cx + c * 0.4, cy + s_ * 0.4, TOP + 0.9), PL.p(cx + c * 2.4, cy + s_ * 2.4, TOP + 0.95)], 0.34 * S)
    tube(f'ksBreech{k}', M['ksGun'], [PL.p(cx - c * 1.7, cy - s_ * 1.7, TOP + 0.85), PL.p(cx - c * 0.6, cy - s_ * 0.6, TOP + 0.87)], 0.42 * S)

FX, FY = -6.0, 34.5
K.box('white', FX - 0.12, FY - 0.12, FX + 0.12, FY + 0.12, TOP - 0.1, TOP + 13.0)
K.box('white', FX - 0.22, FY - 0.22, FX + 0.22, FY + 0.22, TOP + 13.0, TOP + 13.35)
FZ = TOP + 10.0
K.box('flagBlue', FX + 0.1, FY - 0.04, FX + 4.92, FY + 0.04, FZ, FZ + 3.0)
K.box('flagYellow', FX + 1.62, FY - 0.06, FX + 2.22, FY + 0.06, FZ - 0.01, FZ + 3.01)
K.box('flagYellow', FX + 0.11, FY - 0.06, FX + 4.93, FY + 0.06, FZ + 1.2, FZ + 1.8)

# ------------------------------------------------------------------ the barracks, the red house
BX0, BX1, BY0, BY1, BH = 44.0, 53.0, -12.0, 12.0, 7.4
K.house(BX0, BY0, BX1, BY1, BH, 'ochre', roof='tile', trim='white', front=(-1.0, 0.0), roof_kind='hip', door='door', storey=3.3, glass='dark')
for f in range(2):
    for x in (46.0, 48.5, 51.0):
        K.window(x, BY0, 0.9 + f * 3.3, 1.0, 1.6, 0.0, -1.0, frame='white', glass='dark', depth=0.2)
for y in (-6.0, 6.0):
    K.chimney(48.5, y, BH, 3.6, 0.9, 'white', 'white')
HX0, HX1, HY0, HY1 = -44.0, -37.0, -22.0, -17.0
K.house(HX0, HY0, HX1, HY1, 4.2, 'red', roof='roofDark', trim='white', front=(0.0, -1.0), roof_kind='gable', door='door', storey=3.3, glass='dark')
K.chimney(-39.0, -19.5, 4.2, 2.6, 0.7, 'white', 'white')


# ------------------------------------------------------------------ the boats
def hull(x, y, a, length, width, depth, name, body, band_mat):
    c, s_ = math.cos(a), math.sin(a)
    rings, band = [], []
    for i in range(11):
        t = -0.96 + 1.92 * i / 10
        w = width / 2 * (1 - t * t) ** 0.55
        top = LEVEL + 0.45 + 0.35 * t * t
        u = t * length / 2
        sec = [(-w, top), (-0.9 * w, top - 0.55 * depth), (-0.55 * w, top - 0.9 * depth), (0.0, top - depth), (0.55 * w, top - 0.9 * depth), (0.9 * w, top - 0.55 * depth), (w, top)]
        rings.append([PL.p(x + c * u - s_ * v, y + s_ * u + c * v, z) for v, z in sec])
        wb = w + 0.03
        band.append([PL.p(x + c * u - s_ * v, y + s_ * u + c * v, z) for v, z in ((-wb, top - 0.12), (-wb * 0.98, top - 0.3), (wb * 0.98, top - 0.3), (wb, top - 0.12))])
    loft(name, body, rings, cap=True, smooth=False)
    loft(name + 'Band', band_mat, band, cap=True, smooth=False)


LX, LY, LA, LL = 4.0, 7.0, 0.5, 15.0                 # the naval launch in the basin
hull(LX, LY, LA, LL, 3.8, 1.3, 'ksLaunch', M['ksHullGrey'], M['ksHullDark'])
CBX, CBY = LX - math.cos(LA), LY - math.sin(LA)      # the launch's cabin, a metre aft of its middle
K.turned_box('hullLight', CBX, CBY, 5.0, 2.6, LEVEL + 0.5, LEVEL + 2.7, LA)
K.turned_box('dark', CBX, CBY, 5.06, 2.66, LEVEL + 1.8, LEVEL + 2.3, LA)
K.turned_box('hullLight', CBX, CBY, 5.3, 2.9, LEVEL + 2.7, LEVEL + 2.9, LA)
K.box('hullDark', LX - math.cos(LA) * 2.0 - 0.08, LY - math.sin(LA) * 2.0 - 0.08, LX - math.cos(LA) * 2.0 + 0.08, LY - math.sin(LA) * 2.0 + 0.08, LEVEL + 2.9, LEVEL + 6.0)
hull(-10.0, -50.0, -0.4, 6.5, 2.0, 0.8, 'ksBoat', M['ksHull'], M['ksBlue'])
hull(-13.0, -9.0, 2.3, 5.5, 1.9, 0.7, 'ksBoat2', M['ksHull'], M['ksYellow'])

# ------------------------------------------------------------------ pines and birches, people
BUILT = [(BX0, BY0, BX1, BY1), (HX0, HY0, HX1, HY1), (FX - 1.0, FY - 1.0, FX + 6.0, FY + 1.0)]


def keep_clear(x, y, r):
    xm, ym = to_m(x, y)
    m = r / S + 1.5
    if any(p - m < xm < q + m and s - m < ym < t + m for p, s, q, t in BUILT):
        return True
    if math.hypot(xm, ym) < 43.5 + m or (abs(ym) < 2.5 + m and 35.0 < xm < 45.0):
        return True
    return shore_d(xm, ym) > -4.0 - m


wood(land, area=None, kind='mixed', size=0.05, cap=170, seed=17, avoid=keep_clear, gaps=0.2, density=1.3)
spots = [(33.3 * math.cos(math.radians(d)), 33.3 * math.sin(math.radians(d)), TOP) for d in (-8.0, 28.0, 64.0, 152.0, 196.0, 232.0)]
spots += [(6.2, -33.0, RT), (-6.2, -35.0, RT)]
spots += [(x, y, gm(x, y)) for x, y in ((42.3, -5.0), (42.0, 4.0), (39.0, 0.6), (-40.5, -24.0), (-16.0, -33.5), (17.0, -33.0))]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1680)

K.build({'granite': M['ksGranite'], 'dark': M['ksDark'], 'iron': M['iron'], 'lampGlass': M['ksLampGlass'], 'carriage': M['ksCarriage'],
         'white': M['ksWhite'], 'flagBlue': M['ksBlue'], 'flagYellow': M['ksYellow'], 'ochre': M['ksOchre'], 'tile': M['ksTile'],
         'door': M['ksDoor'], 'red': M['ksRed'], 'roofDark': M['ksRoofDark'], 'hullLight': M['ksHullLight'], 'hullDark': M['ksHullDark']})

R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('naval-port-of-karlskrona')
