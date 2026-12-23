# Portobelo (the Fortifications on the Caribbean Side of Panama: Portobelo and San Lorenzo), in the
# high-quality look (hq.py, parts.py, scenery.py), laid out in metres: Fort San Jerónimo on the shore of
# the bay, its sea rampart of grey coral stone with the parapet's embrasures and the iron cannon behind
# them on their wooden carriages, its lower side and back walls, the gate with its pediment, the roofless
# barracks and the vaulted powder magazine inside; the Real Aduana with its arcade and red roof; the
# white church of San Felipe with its bell tower; the beach with palms, the bay with two painted boats,
# the jungle behind (scenery's Land and wood), people.
# Run: blender -b --factory-startup -P portobelo-and-san-lorenzo.py -- portobelo-and-san-lorenzo-1024.png 1024 portobelo-and-san-lorenzo.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import wood_material
from scenery import Land, wood
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1597)
PL = Plan(0.033, origin=(8.0, 6.0))
S = PL.S
M['pbCoral'] = cavity(rubble('pbCoral', '#8e8b82', '#b3ada0', 0.7, 0.45, S, vary='#7b786f', joint=0.05), 0.03, 0.5)
M['pbStone'] = cavity(material('pbStone', '#c3bcac', 0.85, vary='#b6ae9d', vary_scale=20, bump=0.2, bump_scale=200), 0.04, 0.45)
M['pbWhite'] = cavity(material('pbWhite', '#f2eee6', 0.85, vary='#e8e3d8', vary_scale=15), 0.04, 0.5)
M['pbTile'] = cavity(banded(material('pbTile', '#b0583a', 0.8, vary='#9c4c33', vary_scale=30, bump=0.5, bump_scale=300), 'Z', 1.0 / (0.4 * S), 0.6), 0.02, 0.45)
M['pbWood'] = wood_material('pbWood', '#7a5a3c', '#5a4129')
M['pbDark'] = material('pbDark', '#2a2420', 0.95)
M['pbShade'] = material('pbShade', '#8f897c', 0.9)
M['pbDoor'] = material('pbDoor', '#4f3a2a', 0.7)
M['pbPalm'] = material('pbPalm', '#3f7d35', 0.7, vary='#356c2d', vary_scale=20)
M['pbHull'] = material('pbHull', '#f1eee6', 0.5)
M['pbHullBlue'] = material('pbHullBlue', '#2f6f9a', 0.5)
M['pbHullYellow'] = material('pbHullYellow', '#e2b93b', 0.5)
M['pbGun'] = material('pbGun', '#1c1d20', 0.45)
M['pbCanopy'] = material('pbCanopy', '#3b8f86', 0.6)
M['pbWater'] = material('pbWater', '#2f7f93', 0.06, vary='#3a8ea2', vary_scale=3, bump=0.04, bump_scale=40, coat=0.8)
M['pbSand'] = material('pbSand', '#d9c79c', 0.92, vary='#cdb98d', vary_scale=60, bump=0.4, bump_scale=500)
M['pbPath'] = material('pbPath', '#b9a57f', 0.9, vary='#ab9772', vary_scale=60, bump=0.3, bump_scale=700)


# ------------------------------------------------------------------ the ground: the bay, the beach, the land
def shore_y(xm):
    return -13.0 + 0.002 * (xm - 8.0) ** 2


def shore_d(xm, ym):
    """How far into the water a point lies, in metres (above 0 in the bay)."""
    return shore_y(xm) - ym + 1.0 * math.sin(xm / 7.0) + 0.6 * math.sin(xm / 3.1 + 1.0)


WL = -0.012                                          # the water's level above G, in tile units


def to_m(x, y):
    return x / S + PL.ox, y / S + PL.oy


def ground_h(x, y):
    d = shore_d(*to_m(x, y))
    land = 0.004 + 0.003 * mnoise.noise(Vector((x * 2.2, y * 2.2, 0.7)))
    if d >= 0.0:
        return WL
    return WL + (land - WL) * sst(0.0, 1.0, -d / 3.0)


class Shores(Land):
    def pick(self, z, nzv, x, y):
        if z < WL + 0.0008:
            return IW
        if shore_d(*to_m(x, y)) > -5.0 and math.hypot(x, y) < PLINTH_R - 0.03:
            return IS
        return Land.pick(self, z, nzv, x, y)


land = Shores(base=ground_h, grass=('#5f9a3e', '#6aa446'))
IW = land.mat(M['pbWater'])
IS = land.mat(M['pbSand'])
land.build()
K = Kit(PL)
LEVEL = WL / S                                       # the water's level in metres
BUILT = []


# ------------------------------------------------------------------ Fort San Jerónimo
FX0, FX1, FY0, FY1 = -23.0, 23.0, -6.0, 22.0
RD, RH = 6.0, 4.5                                    # the sea rampart's depth and height
K.box('coral', FX0, FY0, FX1, FY0 + RD, -0.8, RH)
K.band('stone', [(FX0, FY0), (FX1, FY0), (FX1, FY0 + RD), (FX0, FY0 + RD)], -0.8, 0.6, 0.35)
NE, GAP = 11, 1.1                                    # embrasures in the parapet
STEP = (FX1 - FX0) / NE
EMB = [FX0 + STEP * (k + 0.5) for k in range(NE)]
edges = [FX0] + [e for c in EMB for e in (c - GAP / 2, c + GAP / 2)] + [FX1]
for a, b in zip(edges[0::2], edges[1::2]):
    K.box('coral', a, FY0, b, FY0 + 1.3, RH - 0.05, RH + 1.35)
    K.box('stone', a - 0.03, FY0 - 0.03, b + 0.03, FY0 + 1.33, RH + 1.3, RH + 1.5)
for k, x in enumerate(EMB):
    if k in (3, 8):
        continue
    K.box('wood', x - 0.6, FY0 + 2.0, x + 0.6, FY0 + 3.8, RH - 0.05, RH + 0.55)
    for sx in (-1.0, 1.0):
        lathe(f'pbWheel{k}{int(sx)}', M['pbGun'], [(0.55 * S, -0.1 * S), (0.55 * S, 0.1 * S), (0.0, 0.1 * S)], (0.0, 0.0, 0.0), segs=16,
              matrix=Matrix.Translation(PL.p(x + sx * 0.72, FY0 + 2.4, RH + 0.5)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    tube(f'pbCannon{k}', M['pbGun'], [PL.p(x, FY0 + 4.2, RH + 0.85), PL.p(x, FY0 + 1.6, RH + 0.9), PL.p(x, FY0 - 0.9, RH + 0.95)], 0.36 * S)
    tube(f'pbBreech{k}', M['pbGun'], [PL.p(x, FY0 + 4.3, RH + 0.85), PL.p(x, FY0 + 3.0, RH + 0.87)], 0.44 * S)

for sx in (-1.0, 1.0):                               # the lower side walls and the back wall with its gate
    x0, x1 = sorted((sx * FX1, sx * (FX1 - 1.6)))
    K.box('coral', x0, FY0 + RD, x1, FY1 - 1.6, -0.6, 4.0)
    K.box('stone', x0 - 0.05, FY0 + RD, x1 + 0.05, FY1 - 1.6, 3.95, 4.2)
K.box('coral', FX0, FY1 - 1.6, -3.4, FY1, -0.6, 4.0)
K.box('coral', 3.4, FY1 - 1.6, FX1, FY1, -0.6, 4.0)
K.box('stone', FX0 - 0.05, FY1 - 1.65, -3.4, FY1 + 0.05, 3.95, 4.2)
K.box('stone', 3.4, FY1 - 1.65, FX1 + 0.05, FY1 + 0.05, 3.95, 4.2)
K.box('coral', -3.5, FY1 - 2.0, 3.5, FY1 + 0.4, -0.6, 6.0)
K.band('stone', [(-3.5, FY1 - 2.0), (3.5, FY1 - 2.0), (3.5, FY1 + 0.4), (-3.5, FY1 + 0.4)], 5.6, 6.0, 0.25)
K.pediment(3.5, FY1 - 2.0, -3.5, FY1 - 2.0, 6.0, 1.6, out=0.35, role='stone', fill='coral')
K.relief('stone', 0.0, FY1 - 2.0, 0.0, -1.0, -0.1, 0.3, [(-0.7, 4.3), (0.7, 4.3), (0.7, 5.5), (-0.7, 5.5)])
K.opening('dark', 0.0, FY1 - 2.0, 0.0, 2.4, 3.4, 0.0, -1.0, 'round', 0.5)
K.opening('dark', 0.0, FY1 + 0.4, 0.0, 2.4, 3.4, 0.0, 1.0, 'round', 0.5)
BUILT.append((FX0 - 1.0, FY0 - 1.0, FX1 + 1.0, FY1 + 1.5))


def ruin_wall(ax, ay, bx, by, th, hmin, hmax, seg=1.2, gaps=()):
    L = math.hypot(bx - ax, by - ay)
    a = math.atan2(by - ay, bx - ax)
    n = max(1, round(L / seg))
    h = rng.uniform(hmin, hmax)
    for k in range(n):
        if any(g0 < (k + 0.5) / n * L < g1 for g0, g1 in gaps):
            continue
        h = min(hmax, max(hmin, h + rng.uniform(-0.7, 0.7)))
        t = (k + 0.5) / n
        K.turned_box('coral', ax + (bx - ax) * t, ay + (by - ay) * t, L / n + 0.04, th - 0.08 * (k % 2), -0.4, h, a)


for ax, ay, bx, by, th in ((-16.0, 11.0, 4.0, 11.0, 0.7), (4.0, 11.0, 4.0, 18.0, 0.7), (4.0, 18.0, -16.0, 18.0, 0.7),
                           (-16.0, 18.0, -16.0, 11.0, 0.7), (-6.0, 11.4, -6.0, 17.6, 0.5)):      # the barracks: footings on the grass
    ruin_wall(ax, ay, bx, by, th, 0.45, 0.85)
for k, (x, y, w, d, h) in enumerate(((-16.0, 11.0, 1.6, 0.8, 2.8), (4.0, 11.0, 0.8, 2.2, 3.2), (4.0, 18.0, 1.8, 0.8, 2.4),
                                     (-11.0, 18.0, 2.4, 0.8, 2.0), (-16.0, 15.0, 0.8, 1.6, 2.2))):            # a few stubs still standing
    K.box('coral', x - w / 2, y - d / 2, x + w / 2, y + d / 2, -0.4, h)
MX0, MX1, MY0, MY1 = 9.0, 16.0, 11.0, 18.0          # the powder magazine under its vault
K.box('coral', MX0, MY0, MX1, MY1, -0.4, 3.4)
vault = [(MX0 - 0.3, 3.35)] + [((MX0 + MX1) / 2 - (MX1 - MX0 + 0.6) / 2 * math.cos(math.pi * k / 12), 3.35 + 1.7 * math.sin(math.pi * k / 12)) for k in range(1, 12)] + [(MX1 + 0.3, 3.35)]
K.prism_y('stone', MY0 - 0.3, MY1 + 0.3, vault)
K.opening('dark', (MX0 + MX1) / 2, MY0, 0.0, 1.2, 2.2, 0.0, -1.0, 'rect', 0.3)

# ------------------------------------------------------------------ the Real Aduana, the church of San Felipe
AX0, AX1, AY0, AY1, AH = 27.0, 43.0, 6.0, 18.0, 8.5
K.box('stone', AX0, AY0, AX1, AY1, -0.4, AH)
AO = [(AX0, AY0), (AX1, AY0), (AX1, AY1), (AX0, AY1)]
K.band('white', AO, 4.1, 4.5, 0.25)
K.band('white', AO, AH - 0.4, AH, 0.3)
K.hip('tile', AX0, AY0, AX1, AY1, AH - 0.05, 3.4, 0.6)
for k in range(5):
    x = AX0 + (AX1 - AX0) * (k + 0.5) / 5
    K.opening('shade', x, AY0, 0.0, 2.4, 3.2, 0.0, -1.0, 'round', 0.6)
    K.window(x, AY0, 5.2, 1.1, 2.0, 0.0, -1.0, frame='white', glass='dark', sill=True, bars=False, depth=0.2)
    K.balcony(x, AY0, 5.1, 1.8, 0.0, -1.0, depth=0.8, slab='white', rail='iron')
for k in range(3):
    y = AY0 + (AY1 - AY0) * (k + 0.5) / 3
    K.opening('shade', AX0, y, 0.0, 2.2, 3.0, -1.0, 0.0, 'round', 0.5)
    K.window(AX0, y, 5.2, 1.1, 2.0, -1.0, 0.0, frame='white', glass='dark', sill=True, bars=False, depth=0.2)
BUILT.append((AX0 - 1.0, AY0 - 1.5, AX1 + 1.0, AY1 + 1.0))

CX0, CX1, CY0, CY1, CH = -11.0, -1.0, 30.0, 42.0, 8.0
CM = (CX0 + CX1) / 2
K.box('white', CX0, CY0, CX1, CY1, -0.4, CH)
K.band('stone', [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)], CH - 0.4, CH, 0.25)
K.prism_y('white', CY0, CY1, [(CX0, CH - 0.05), (CX1, CH - 0.05), (CM, CH + 3.6)])
K.prism_y('tile', CY0 - 0.4, CY1 + 0.4, [(CX0 - 0.45, CH - 0.25), (CM, CH + 4.0), (CX1 + 0.45, CH - 0.25), (CX1 + 0.45, CH + 0.15), (CM, CH + 4.4), (CX0 - 0.45, CH + 0.15)])
K.pediment(CX1, CY0, CX0, CY0, CH, 3.6, out=0.4, role='stone', fill='white')
K.portal(CM, CY0, 0.0, 1.8, 3.2, 0.0, -1.0, orders=1, shape='round', frame='stone', inner='shade', door='door', step=0.4)
K.window(CM, CY0, 5.0, 1.0, 1.4, 0.0, -1.0, shape='round', frame='stone', glass='dark', sill=False, bars=False, depth=0.2)
for y in (33.0, 36.0, 39.0):
    K.window(CX0, y, 3.5, 0.9, 2.0, -1.0, 0.0, shape='round', frame='stone', glass='dark', sill=False, bars=False, depth=0.2)
BX0, BX1, BY0, BY1, BH = -14.6, -11.0, 30.0, 33.6, 16.0         # the bell tower beside the front
K.box('white', BX0, BY0, BX1, BY1, -0.4, BH)
BO = [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)]
for z in (CH, 12.0):
    K.string_course('stone', BO, z, 0.2, 0.35)
K.cornice('stone', BO, BH, 0.35, 0.6)
for nx, ny, fx, fy in ((0.0, -1.0, (BX0 + BX1) / 2, BY0), (-1.0, 0.0, BX0, (BY0 + BY1) / 2)):
    K.opening('dark', fx, fy, 12.8, 1.1, 2.2, nx, ny, 'round', 0.3)
K.hip('tile', BX0, BY0, BX1, BY1, BH - 0.05, 2.6, 0.35)
K.box('gold', (BX0 + BX1) / 2 - 0.07, (BY0 + BY1) / 2 - 0.07, (BX0 + BX1) / 2 + 0.07, (BY0 + BY1) / 2 + 0.07, BH + 2.4, BH + 4.0)
K.box('gold', (BX0 + BX1) / 2 - 0.07, (BY0 + BY1) / 2 - 0.45, (BX0 + BX1) / 2 + 0.07, (BY0 + BY1) / 2 + 0.45, BH + 3.3, BH + 3.45)
BUILT.append((BX0 - 1.0, CY0 - 1.5, CX1 + 1.0, CY1 + 1.0))
slab('pbLane', M['pbPath'], [PL.xy(x, y) for x, y in ((-2.0, FY1 + 0.5), (2.0, FY1 + 0.5), (-4.0, CY0 - 0.3), (-8.0, CY0 - 0.3))], G - 0.002, G + 0.0015, margin=0.006, ground=False)
slab('pbLane2', M['pbPath'], [PL.xy(x, y) for x, y in ((FX1 + 0.5, 9.0), (AX0, 9.0), (AX0, 11.5), (FX1 + 0.5, 11.5))], G - 0.0021, G + 0.0014, margin=0.006, ground=False)


# ------------------------------------------------------------------ the boats in the bay, the palms
def hull(x, y, a, length, width, depth, name, band_mat, canopy=False):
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
    loft(name, M['pbHull'], rings, cap=True, smooth=False)
    loft(name + 'Band', band_mat, band, cap=True, smooth=False)
    if canopy:
        for su in (-0.15, 0.2):
            for sv in (-1.0, 1.0):
                px, py = x + c * su * length - s_ * sv * width * 0.3, y + s_ * su * length + c * sv * width * 0.3
                K.box('wood', px - 0.06, py - 0.06, px + 0.06, py + 0.06, LEVEL + 0.3, LEVEL + 2.0)
        K.turned_box('canopy', x + c * 0.025 * length, y + s_ * 0.025 * length, length * 0.45, width * 0.75, LEVEL + 2.0, LEVEL + 2.15, a)


hull(-8.0, -24.0, 0.35, 8.0, 2.2, 0.9, 'pbBoat0', M['pbHullBlue'], canopy=True)
hull(20.0, -29.0, -0.5, 6.5, 1.9, 0.8, 'pbBoat1', M['pbHullYellow'])
for k, (x, dy, h) in enumerate(((-33.0, 2.6, 7.5), (-28.0, 2.2, 8.5), (-24.5, 3.0, 7.0), (26.5, 2.4, 8.0), (30.5, 2.0, 7.0), (36.0, 2.6, 8.5), (41.0, 2.2, 7.5))):
    y = shore_y(x) + dy
    if PL.r(x, y) < PL.reach - 3.0:
        K.palm(x, y, h, 0.1, f'pbPalm{k}')

# ------------------------------------------------------------------ the jungle behind, people
def keep_clear(x, y, r):
    xm, ym = x / S + PL.ox, y / S + PL.oy
    m = r / S + 0.8
    if any(p - m < xm < q + m and s - m < ym < t + m for p, s, q, t in BUILT):
        return True
    return ym < shore_y(xm) + 7.0 + m or (-9.0 - m < xm < 4.0 + m and FY1 - m < ym < CY0 + m)


wood(land, area=None, kind='broadleaf', size=0.065, cap=170, seed=23, colours=('#2f6a2c', '#3b7a33', '#28552a'), avoid=keep_clear, gaps=0.15, density=1.4)
spots = [(-12.0, -7.5), (-3.0, -8.0), (6.0, -7.2), (15.0, -7.8), (0.0, 6.0), (-10.0, 8.0), (12.0, 7.0), (31.0, 3.5), (36.0, 4.0), (0.0, FY1 + 3.0),
         (-14.0, FY0 + 3.5, RH), (10.5, FY0 + 3.5, RH)]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1597)

K.build({'coral': M['pbCoral'], 'stone': M['pbStone'], 'white': M['pbWhite'], 'tile': M['pbTile'], 'wood': M['pbWood'], 'dark': M['pbDark'],
         'shade': M['pbShade'], 'door': M['pbDoor'], 'iron': M['iron'], 'gold': M['gold'], 'palm': M['pbPalm'], 'canopy': M['pbCanopy']})

R = Matrix.Rotation(math.radians(10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('portobelo-and-san-lorenzo')
