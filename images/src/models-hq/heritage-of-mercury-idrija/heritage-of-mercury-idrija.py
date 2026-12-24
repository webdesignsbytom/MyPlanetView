# Heritage of Mercury: Idrija, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres:
# Gewerkenegg castle, the mine's seat, on its terrace above the town: white ranges round an arcaded
# courtyard under red tile roofs, three towers with pyramid roofs, painted grey quoins and window frames,
# the gate; the tall miners' houses of Idrija with their steep shingle roofs on the slopes either side;
# the lanes; the Idrijca river along the foot (meander_river), the wooded hill behind (wood), people.
# Run: blender -b --factory-startup -P heritage-of-mercury-idrija.py -- heritage-of-mercury-idrija-1024.png 1024 heritage-of-mercury-idrija.blend 256
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, meander_river, wood, grass_drifts, RIM_IN
from mathutils import noise as mnoise

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.027, origin=(0.0, -2.0))
S = PL.S
M['idWhite'] = cavity(material('idWhite', '#f3f0e9', 0.86, vary='#e9e5dc', vary_scale=15), 0.04, 0.5)
M['idCream'] = cavity(material('idCream', '#eee0bf', 0.86, vary='#e4d5b2', vary_scale=15), 0.04, 0.5)
M['idOchre'] = cavity(material('idOchre', '#e6c98a', 0.86, vary='#dcbd7c', vary_scale=15), 0.04, 0.5)
M['idPink'] = cavity(material('idPink', '#ead2c4', 0.86, vary='#dfc6b7', vary_scale=15), 0.04, 0.5)
M['idGrey'] = cavity(material('idGrey', '#a4a7a5', 0.85, vary='#999c9a', vary_scale=15), 0.03, 0.5)
M['idStone'] = cavity(rubble('idStone', '#9d968a', '#b9b2a5', 0.7, 0.45, S, vary='#8c867b', joint=0.05), 0.03, 0.5)
M['idTile'] = cavity(banded(material('idTile', '#ad553a', 0.8, vary='#9a4a33', vary_scale=30, bump=0.5, bump_scale=300), 'Z', 1.0 / (0.4 * S), 0.6), 0.02, 0.45)
M['idShingle'] = cavity(banded(material('idShingle', '#5f5852', 0.85, vary='#544e48', vary_scale=30, bump=0.5, bump_scale=300), 'Z', 1.0 / (0.3 * S), 0.55), 0.02, 0.45)
M['idDark'] = material('idDark', '#2a2a2c', 0.9)
M['idShade'] = material('idShade', '#8e8a82', 0.9)
M['idDoor'] = material('idDoor', '#5a3e2a', 0.7)
M['idCobble'] = material('idCobble', '#aaa294', 0.92, vary='#9d9587', vary_scale=60, bump=0.35, bump_scale=900)

HT = 6.5                                              # the castle's terrace above G
TX0, TX1, TY0, TY1 = -25.0, 25.0, -15.0, 27.0         # the terrace


# ------------------------------------------------------------------ the ground: the river's flat, the slopes, the hill
def lane_d(xm, ym):
    """How far outside the lanes a point lies (below 0 on a lane), in metres."""
    up = abs(xm - 3.0 * math.sin((ym + 40.0) / 9.0)) - 1.8 if -38.0 < ym < -9.0 else 9.0     # up to the gate
    sides = min(abs(xm - sx * 37.5) for sx in (-1.0, 1.0)) - 1.6 if -34.0 < ym < 22.0 else 9.0     # between the houses
    return min(up, sides)


def gm(xm, ym):
    rise = sst(-26.0, -14.5, ym)                     # flat by the river, so it cuts no tall bank; the slope above it
    base = 0.3 + 6.2 * rise + 5.0 * sst(28.0, 50.0, ym) + (0.08 + 0.42 * rise) * mnoise.noise(Vector((xm * 0.06, ym * 0.06, 0.3)))
    e = max(TX0 - xm, xm - TX1, TY0 - ym, ym - TY1, 0.0)
    return HT + (base - HT) * sst(0.0, 8.0, e)


class Paving:
    """The courtyard's and the lanes' cobbles, picked on the ground; trees kept off them."""
    order = 0

    def __init__(self, land):
        self.i = land.mat(M['idCobble'])

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        xm, ym = x / S + PL.ox, y / S + PL.oy
        if lane_d(xm, ym) < 0.0 or (-11.0 < xm < 11.0 and -1.0 < ym < 13.0):
            return self.i
        return None

    def clear(self, x, y, r):
        return lane_d(x / S + PL.ox, y / S + PL.oy) > r / S + 0.5

    def dress(self):
        pass


land = Land(base=lambda x, y: gm(x / S + PL.ox, y / S + PL.oy) * S, grass=('#6a9741', '#86a853'))
land.add(Paving(land))
meander_river(land, [PL.xy(-80.0, -56.0), PL.xy(-52.0, -50.0), PL.xy(-30.0, -44.5), PL.xy(-12.0, -51.0), PL.xy(8.0, -45.5), PL.xy(28.0, -44.5), PL.xy(75.0, -46.0)],
              width=0.15, depth=0.025, level=-0.006, wiggle=0.8, seed=1490,
              bar='pebble', reeds=40, riffles=2, colour='#4a857c')
land.build()
K = Kit(PL)


# ------------------------------------------------------------------ Gewerkenegg castle
CX0, CX1, CY0, CY1, D, HC = -19.0, 19.0, -9.0, 21.0, 8.0, 11.0
Z0, ZT = HT, HT + HC
IX0, IX1, IY0, IY1 = CX0 + D, CX1 - D, CY0 + D, CY1 - D       # the courtyard
for x0, y0, x1, y1 in ((CX0, CY0, CX1, IY0), (CX0, IY1, CX1, CY1), (CX0, IY0, IX0, IY1), (IX1, IY0, CX1, IY1)):
    K.box('white', x0, y0, x1, y1, Z0 - 1.5, ZT)
OUT = [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)]
K.band('grey', OUT, Z0 - 1.5, Z0 + 0.9, 0.15)
K.cornice('grey', OUT, ZT, 0.45, 0.6)
K.hip('tile', CX0, CY0, CX1, IY0, ZT - 0.05, 3.6, 0.6)
K.hip('tile', CX0, IY1, CX1, CY1, ZT - 0.05, 3.6, 0.6)
for x0, x1 in ((CX0, IX0), (IX1, CX1)):
    K.prism_y('tile', CY0 + D / 2, CY1 - D / 2, [(x0 - 0.6, ZT - 0.6), (x1 + 0.6, ZT - 0.6), ((x0 + x1) / 2, ZT + 3.55)])


def quoins(x, y, sx, sy, z0, z1):
    """Painted corner stones, long and short in turn, wrapping a corner whose outward diagonal is (sx, sy)."""
    k, z = 0, z0
    while z + 0.6 < z1:
        a, b = (1.2, 0.65) if k % 2 else (0.65, 1.2)
        K.box('grey', x - sx * a, y, x + sx * 0.06, y + sy * 0.06, z, z + 0.6)          # on the face turned to (0, sy)
        K.box('grey', x, y - sy * b, x + sx * 0.06, y + sy * 0.06, z, z + 0.6)          # on the face turned to (sx, 0)
        k, z = k + 1, z + 0.72


TOWERS = ((-23.0, -13.0, -14.0, -4.0, 18.0), (14.0, -13.0, 23.0, -4.0, 16.0), (-23.0, 16.0, -14.0, 25.0, 16.5))
for x0, y0, x1, y1, h in TOWERS:
    TO = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('white', x0, y0, x1, y1, Z0 - 1.5, Z0 + h)
    K.band('grey', TO, Z0 - 1.5, Z0 + 0.9, 0.15)
    K.cornice('grey', TO, Z0 + h, 0.45, 0.6)
    K.hip('tile', x0, y0, x1, y1, Z0 + h - 0.05, (x1 - x0) * 0.85, 0.6)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    K.box('gold', cx - 0.08, cy - 0.08, cx + 0.08, cy + 0.08, Z0 + h + (x1 - x0) * 0.85 - 0.3, Z0 + h + (x1 - x0) * 0.85 + 1.4)
    for z in (Z0 + 1.6, Z0 + 5.2, Z0 + 8.8, Z0 + 12.4):
        if z + 2.0 > Z0 + h - 0.8:
            continue
        for nx, ny, fx, fy in ((0.0, -1.0, cx, y0), (-1.0, 0.0, x0, cy), (1.0, 0.0, x1, cy), (0.0, 1.0, cx, y1)):
            K.window(fx, fy, z, 1.0, 1.7, nx, ny, frame='grey', glass='dark', sill=True, bars=False, depth=0.2)
    K.window(cx, y0, Z0 + h - 2.6, 1.2, 1.4, 0.0, -1.0, shape='round', frame='grey', glass='dark', sill=False, bars=False, depth=0.2)
    for qx, sx in ((x0, -1.0), (x1, 1.0)):
        for qy, sy in ((y0, -1.0), (y1, 1.0)):
            if not (CX0 < qx < CX1 and CY0 < qy < CY1):
                quoins(qx, qy, sx, sy, Z0 + 0.9, Z0 + h - 0.6)
quoins(CX1, CY1, 1.0, 1.0, Z0 + 0.9, ZT - 0.6)

FLOORS = (Z0 + 1.4, Z0 + 4.9, Z0 + 8.3)
for f, z in enumerate(FLOORS):                        # the outer windows
    for x in (-11.5, -8.0, -4.5, 4.5, 8.0, 11.5):
        K.window(x, CY0, z, 1.1, 1.9, 0.0, -1.0, frame='grey', glass='dark', sill=True, bars=False, depth=0.2)
    if f:
        K.window(0.0, CY0, z, 1.1, 1.9, 0.0, -1.0, frame='grey', glass='dark', sill=True, bars=False, depth=0.2)
    for y in (-0.5, 3.5, 7.5, 11.5):
        K.window(CX0, y, z, 1.1, 1.9, -1.0, 0.0, frame='grey', glass='dark', sill=True, bars=False, depth=0.2)
    for y in (-0.5, 3.5, 7.5, 11.5, 15.5, 19.0):
        K.window(CX1, y, z, 1.1, 1.9, 1.0, 0.0, frame='grey', glass='dark', sill=True, bars=False, depth=0.2)
    for x in (-10.0, -6.0, -2.0, 2.0, 6.0, 10.0, 14.5):
        K.window(x, CY1, z, 1.1, 1.9, 0.0, 1.0, frame='grey', glass='dark', sill=True, bars=False, depth=0.2)
K.portal(0.0, CY0, Z0, 2.8, 4.0, 0.0, -1.0, orders=1, shape='round', frame='grey', inner='shade', door='door', step=0.4)

for (ax, ay), (bx, by), (nx, ny) in (((IX0, IY1), (IX1, IY1), (0.0, -1.0)), ((IX1, IY0), (IX1, IY1), (-1.0, 0.0)),
                                     ((IX0, IY0), (IX1, IY0), (0.0, 1.0)), ((IX0, IY0), (IX0, IY1), (1.0, 0.0))):
    L = math.hypot(bx - ax, by - ay)                 # the courtyard's two storeys of arcades, windows above
    n = max(3, round(L / 3.6))
    for k in range(n):
        t = (k + 0.5) / n
        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
        K.opening('shade', px, py, Z0, 2.4, 3.3, nx, ny, 'round', 0.7)
        K.opening('shade', px, py, Z0 + 4.2, 2.2, 2.8, nx, ny, 'round', 0.7)
        K.window(px, py, Z0 + 8.3, 1.0, 1.7, nx, ny, frame='grey', glass='dark', sill=True, bars=False, depth=0.2)
lathe('idWell', M['idStone'], [(1.3 * S, 0.0), (1.3 * S, 1.0 * S), (1.0 * S, 1.0 * S), (1.0 * S, 0.2 * S)], PL.p(0.0, 6.0, Z0 - 0.1), segs=32)


# ------------------------------------------------------------------ the miners' houses: tall, steep shingle roofs, gables to the valley
def town_house(cx, cy, w, d, h, wall, side=False):
    """A miner's house: a stone basement on the slope, tall walls, a steep shingle roof; its gable to the
    valley, or with `side` its ridge along the slope and its eaves to the valley."""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    zs = [gm(x, y) for x in (x0, x1) for y in (y0, y1)]
    zf, zb = min(zs), max(zs) + 0.3                   # the ground at the front (downhill) and the walls' foot
    top = zb + h
    K.box('stone', x0, y0, x1, y1, zf - 0.8, zb)
    K.box(wall, x0, y0, x1, y1, zb - 0.05, top)
    K.band('grey', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], top - 0.35, top, 0.15)
    if side:
        rise = 0.75 * d
        K.prism_x(wall, x0, x1, [(y0, top - 0.05), (y1, top - 0.05), (cy, top + rise - 0.15)])
        K.prism_x('shingle', x0 - 0.5, x1 + 0.5, [(y0 - 0.45, top - 0.25), (cy, top + rise), (y1 + 0.45, top - 0.25), (y1 + 0.45, top + 0.15),
                                                   (cy, top + rise + 0.4), (y0 - 0.45, top + 0.15)])
        K.window(x0, cy, top + 0.5, 0.8, 1.1, -1.0, 0.0, frame='white', glass='dark', sill=True, bars=True, depth=0.2)
    else:
        rise = 0.75 * w
        K.prism_y(wall, y0, y1, [(x0, top - 0.05), (x1, top - 0.05), (cx, top + rise - 0.15)])
        K.prism_y('shingle', y0 - 0.5, y1 + 0.5, [(x0 - 0.45, top - 0.25), (cx, top + rise), (x1 + 0.45, top - 0.25), (x1 + 0.45, top + 0.15),
                                                   (cx, top + rise + 0.4), (x0 - 0.45, top + 0.15)])
        K.window(cx, y0, top + 0.5, 0.8, 1.1, 0.0, -1.0, frame='white', glass='dark', sill=True, bars=True, depth=0.2)
    floors = max(2, int(h / 2.9))
    for f in range(floors):
        z = zb + 0.8 + f * 2.9
        n = max(2, int(w / 2.6))
        for k in range(n):
            K.window(x0 + w * (k + 0.5) / n, y0, z, 0.9, 1.4, 0.0, -1.0, frame='white', glass='dark', sill=True, bars=True, depth=0.2)
        n = max(2, int(d / 2.6))
        for k in range(n):
            for fx, nx in ((x0, -1.0), (x1, 1.0)):
                K.window(fx, y0 + d * (k + 0.5) / n, z, 0.9, 1.4, nx, 0.0, frame='white', glass='dark', sill=True, bars=True, depth=0.2)
    K.opening('door', cx, y0, zf, 1.1, min(2.2, zb - zf + 2.0), 0.0, -1.0, 'rect', 0.25)
    HOUSES.append((x0, y0, x1, y1))


HOUSES = []
for cx, cy, w, d, h, wall, side in ((-30.5, -29.0, 7.5, 8.0, 7.0, 'cream', False), (-45.0, -17.0, 8.5, 9.0, 10.5, 'white', False),
                                    (-30.0, -14.0, 10.0, 7.5, 8.0, 'ochre', True), (-44.0, 2.0, 7.5, 8.5, 8.5, 'pink', False),
                                    (-30.5, 5.0, 8.0, 9.0, 11.0, 'white', False), (-44.0, 16.0, 9.0, 7.5, 7.0, 'cream', False),
                                    (-31.0, 20.0, 7.5, 8.0, 9.5, 'pink', False),
                                    (31.0, -30.0, 8.0, 8.0, 8.0, 'white', False), (44.5, -15.0, 7.5, 9.0, 9.0, 'pink', False),
                                    (30.5, -13.0, 8.5, 8.0, 11.5, 'cream', False), (45.0, 3.0, 9.5, 7.5, 7.5, 'ochre', True),
                                    (30.0, 7.0, 10.0, 7.5, 9.0, 'white', True), (43.0, 18.0, 8.0, 8.0, 10.0, 'cream', False),
                                    (31.0, 21.0, 7.5, 8.0, 8.0, 'pink', False)):
    town_house(cx, cy, w, d, h, wall, side)


# ------------------------------------------------------------------ the wooded hill, people
def keep_clear(x, y, r):
    xm, ym = x / S + PL.ox, y / S + PL.oy
    m = r / S + 1.5
    if TX0 - 2.0 - m < xm < TX1 + 2.0 + m and TY0 - 2.0 - m < ym < TY1 + 2.0 + m:
        return True
    if any(p - m < xm < q + m and s - m < ym < t + m for p, s, q, t in HOUSES):
        return True
    return (abs(xm) < 27.0 + m and ym < TY0) or (abs(xm) < 34.0 and ym < -38.0)


wood(land, area=None, kind='mixed', size=0.055, cap=180, seed=31, avoid=keep_clear, gaps=0.25, density=1.2)


def lawn_clear(x, y, r):
    xm, ym = x / S + PL.ox, y / S + PL.oy
    m = r / S + 1.0
    if abs(xm) < 15.0 + m and ym > -40.0 or lane_d(xm, ym) < m:
        return True
    return any(p - m < xm < q + m and s - m < ym < t + m for p, s, q, t in HOUSES)


for k, (gx, gy) in enumerate(((-21.0, -30.0), (21.5, -31.0))):   # broadleaf groups at the lawn's sides
    wood(land, area=(*PL.xy(gx, gy), 7.5 * S), kind='broadleaf', size=0.05, cap=12, seed=60 + k, avoid=lawn_clear, gaps=0.1, density=1.4)


def drift_clear(x, y, r):
    xm, ym = x / S + PL.ox, y / S + PL.oy
    m = r / S + 0.6
    if TX0 - m < xm < TX1 + m and TY0 - m < ym < TY1 + m or lane_d(xm, ym) < m:
        return True
    return any(p - m < xm < q + m and s - m < ym < t + m for p, s, q, t in HOUSES)


grass_drifts(land, area=None, size=0.026, density=1.0, cap=320, seed=33, avoid=drift_clear)
spots = [(3.0 * math.sin((y + 40.0) / 9.0), y, gm(3.0 * math.sin((y + 40.0) / 9.0), y)) for y in (-36.0, -29.0, -22.0, -17.5)]
spots += [(-6.0, 3.0, Z0), (5.0, 9.0, Z0), (-3.0, 11.0, Z0), (0.0, -12.0, gm(0.0, -12.0))]
spots += [(sx * 37.5, y, gm(sx * 37.5, y)) for sx, y in ((-1.0, -20.0), (-1.0, 0.0), (1.0, -24.0), (1.0, -4.0), (1.0, 14.0))]
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1490)

K.build({'white': M['idWhite'], 'cream': M['idCream'], 'ochre': M['idOchre'], 'pink': M['idPink'], 'grey': M['idGrey'], 'stone': M['idStone'],
         'tile': M['idTile'], 'shingle': M['idShingle'], 'dark': M['idDark'], 'shade': M['idShade'], 'door': M['idDoor'], 'gold': M['gold']})

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('heritage-of-mercury-idrija')
