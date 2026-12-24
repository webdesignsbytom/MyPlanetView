# Sulaiman-Too, the sacred mountain of Osh, Kyrgyzstan, in the high-quality look (hq.py, parts.py,
# scenery.py). The bare pale limestone ridge rises out of the middle of the city in its summits, the
# highest crowned by Babur's House, the little white shrine, a pilgrims' path zigzagging up to it from
# the square at the foot, where the Rabat Abdullah Khan mosque stands with its pointed portal, its
# turquoise dome and its minaret. All round, Osh: low houses under grey, teal and green metal roofs in a
# grid of streets, their gardens full of fruit trees, a row of five-storey Soviet blocks along the main
# avenue at the front, and the Ak-Buura river running down the east side.
# Run: blender -b --factory-startup -P sulaiman-too.py -- sulaiman-too-1024.png 1024 sulaiman-too.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(2009)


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


PL = HPlan(0.006)                                   # the town drawn large so its houses read
S = PL.S
K = Kit(PL)
GA = 0.1                                            # the street grid's turn
BX, BY, SW = 0.39, 0.3, 0.024                       # blocks and half a street, tile units
RIM_IN = 1.36                                       # the streets and houses stop here; grass and gardens run to the edge
AVE_J = -3                                          # the main avenue runs along this grid line


def nz(x, y, f=1.0, s=0.71):
    return mnoise.noise(Vector((x * f, y * f, s)))


def to_grid(x, y):
    c, s_ = math.cos(GA), math.sin(GA)
    return x * c + y * s_, -x * s_ + y * c


def from_grid(u, v):
    c, s_ = math.cos(GA), math.sin(GA)
    return u * c - v * s_, u * s_ + v * c


def seg_dist(x, y, pts):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


class Town:
    """The streets, the mosque's square and the pilgrims' path, painted on the flat and up the rock."""
    order = 3

    def __init__(self, land):
        self.land = land
        self.river = None
        self.path, self.square = [], None
        self.i_road = land.mat(material('suRoad', '#7d7b78', 0.85, vary='#73716e', vary_scale=40.0, bump=0.1, bump_scale=500.0))
        self.i_pave = land.mat(cavity(material('suPave', '#cfc6b4', 0.85, vary='#c4bba8', vary_scale=40.0, bump=0.2, bump_scale=500.0), 0.02, 0.6))
        self.i_track = land.mat(material('suTrack', '#d6ccb8', 0.9, vary='#cbc0aa', vary_scale=60.0, bump=0.25, bump_scale=500.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if self.path and seg_dist(x, y, self.path) < 0.0135:
            return self.i_track
        if self.square and abs(x - self.square[0]) < self.square[2] and abs(y - self.square[1]) < self.square[3]:
            return self.i_pave
        if z > 0.012 or math.hypot(x, y) > RIM_IN or (self.river and not self.river.clear(x, y, 0.012)):
            return None
        u, v = to_grid(x, y)
        du = abs(u - BX * round(u / BX))
        dv = abs(v - BY * round(v / BY))
        if du < SW or dv < SW or (abs(v - AVE_J * BY) < 2.0 * SW):
            return self.i_road
        return None

    def clear(self, x, y, r):
        u, v = to_grid(x, y)
        return abs(u - BX * round(u / BX)) > SW + r and abs(v - BY * round(v / BY)) > SW + r

    def dress(self):
        pass


land = Land(grass=('#839c4c', '#8ea556'))
town = land.add(Town(land))
mountain(land, (-0.38, 0.16), radius=0.5, height=0.5, seed=31, snowline=9.0, ribs=4, rock=('#a89d8a', '#aea38f'), scree='#b8ae9b')
mountain(land, (0.42, 0.24), radius=0.44, height=0.38, seed=50, snowline=9.0, ribs=4, rock=('#a69a86', '#ab9f8b'), scree='#b6ab97')
town.river = meander_river(land, [(1.2, 1.25), (1.18, 0.6), (1.22, 0.0), (1.12, -0.6), (0.98, -1.35)], width=0.07, wiggle=0.6, seed=9,
                           bar='pebble', reeds=50, colour='#4f8a8a')

# the summit, found on the ground itself, and the path up to it from the foot
best = (-1.0, 0.0, 0.0)
for i in range(96):
    for j in range(86):
        x, y = -0.86 + 0.01 * i, -0.15 + 0.01 * j
        z = land.z(x, y)
        if z > best[0]:
            best = (z, x, y)
TOPZ, TX, TY = best
fy = TY
while land.z(TX, fy) > 0.006 and fy > -0.9:
    fy -= 0.01
FX, FY = TX, fy - 0.03
PATH = [(FX, FY)]
for k in range(1, 8):
    t = k / 8
    PATH.append((TX + (0.09 if k % 2 else -0.09) * (1.0 - t), FY + (TY - 0.07 - FY) * t))
PATH.append((TX, TY - 0.07))
town.path = PATH
SQX, SQY = TX, FY - 0.08
town.square = (SQX, SQY, 0.15, 0.1)
print('SULAIMAN summit', round(TX, 3), round(TY, 3), round(TOPZ, 3), 'foot', round(FY, 3))
land.build()


def gz(X, Y):
    return land.z(X * S, Y * S) / S


def footing(X, Y, th, w, d):
    c, s_ = math.cos(th), math.sin(th)
    zs = [gz(X + u * c - v * s_, Y + u * s_ + v * c) for u in (-w / 2, 0.0, w / 2) for v in (-d / 2, d / 2)]
    return max(zs), min(zs)


# ------------------------------------------------------------------ Babur's House on the summit
SB = S * 1.75                                       # the shrine drawn larger still, so it shows on the summit
PLB = HPlan(SB)
KB = Kit(PLB)
BX0, BY0 = TX / SB, (TY - 0.02) / SB
zs = [land.z((BX0 + u) * SB, (BY0 + v) * SB) / SB for u in (-6.5, 0.0, 6.5) for v in (-4.5, 0.0, 4.5)]
z, zlo = max(zs), min(zs)
PLB.set(BX0, BY0, 0.0, z)
KB.box('rockBase', -7.5, -5.5, 7.5, 5.5, zlo - z - 1.5, 0.0)
KB.box('shrine', -6.0, -4.0, 6.0, 4.0, 0.0, 4.6)
for x0, y0, x1, y1 in ((-6.0, -4.0, 6.0, -3.6), (-6.0, 3.6, 6.0, 4.0), (-6.0, -4.0, -5.6, 4.0), (5.6, -4.0, 6.0, 4.0)):
    KB.box('shrine', x0, y0, x1, y1, 4.6, 5.3)
KB.box('shrineRoof', -5.6, -3.6, 5.6, 3.6, 4.6, 4.7)
KB.box('shrine', -2.0, -4.8, 2.0, -4.0, 0.0, 5.9)
KB.opening('dark', 0.0, -4.8, 0.0, 2.2, 3.6, 0.0, -1.0, 'pointed', 0.25)
for x in (-4.2, 4.2):
    KB.opening('dark', x, -4.0, 1.4, 0.9, 1.6, 0.0, -1.0, 'pointed', 0.15)
PLB.set()
KB.build({'rockBase': material('suRockBase', '#ab9f8b', 0.95, vary='#a0947f', vary_scale=40.0, bump=0.4, bump_scale=300.0),
          'shrine': cavity(material('suShrine', '#f6f4ee', 0.8, vary='#eeebe3', vary_scale=40.0), 0.02, 0.5),
          'shrineRoof': material('suShrineRoof', '#d8d2c6', 0.9),
          'dark': material('suShrineDark', '#2e2a27', 0.95)}, name='bh')

# ------------------------------------------------------------------ the Rabat Abdullah Khan mosque on its square at the foot
M['suDomeTile'] = material('suDomeTile', '#2f9aa0', 0.3, bump=0.2, bump_scale=900.0, coat=0.5)
M['suBrickM'] = cavity(rubble('suBrickM', '#c9a476', '#b8946a', 0.25, 0.08, S, vary='#bf9a6c'), 0.02, 0.5)
M['suGold'] = material('suGold', '#c9a44c', 0.3, metallic=0.8)
MX, MY = SQX / S, (SQY + 0.02) / S
z, zlo = footing(MX, MY, 0.0, 30.0, 22.0)
PL.set(MX, MY, 0.0, z)
K.box('brick', -13.0, -6.0, 13.0, 10.0, zlo - z - 0.6, 7.5)
K.box('brickTrim', -13.4, -6.4, 13.4, 10.4, 7.2, 8.0)
K.box('brick', -6.0, -9.0, 6.0, -5.0, zlo - z - 0.6, 13.5)                        # the pishtaq
K.box('brickTrim', -6.4, -9.4, 6.4, -4.6, 13.0, 14.0)
K.opening('turq', 0.0, -9.0, 0.0, 8.4, 11.6, 0.0, -1.0, 'pointed', 0.12)
K.opening('dark', 0.0, -9.0, 0.0, 6.0, 9.6, 0.0, -1.0, 'pointed', 0.3)
for x in (-10.0, 10.0):
    K.opening('dark', x, -6.0, 1.0, 1.8, 3.6, 0.0, -1.0, 'pointed', 0.2)
PL.set()
K.dome(MX, MY + 3.0, z + 8.0, 5.0, 5.6, M['suDomeTile'], drum=3.0, drum_mat=M['suBrickM'], finial='ball', finial_mat=M['suGold'], name='suDome')
mz = gz(MX - 11.0, MY + 8.0)
lathe('suMinaret', M['suBrickM'], [(2.3 * S, -1.0 * S), (2.0 * S, 18.0 * S), (2.6 * S, 18.6 * S), (2.6 * S, 20.0 * S), (1.7 * S, 20.0 * S),
                                    (1.6 * S, 23.0 * S), (0.0, 25.0 * S)], PL.p(MX - 11.0, MY + 8.0, mz), segs=24)
lathe('suMinaretBand', M['suDomeTile'], [(2.12 * S, 14.0 * S), (2.08 * S, 16.0 * S), (0.0, 16.0 * S)], PL.p(MX - 11.0, MY + 8.0, mz), segs=24)
RES = [(SQX, SQY, 0.16, 0.11)]

# ------------------------------------------------------------------ the town: Soviet blocks on the avenue, houses in their gardens
WALLS = ['wallWhite'] * 4 + ['wallCream'] * 3 + ['wallBlue'] * 2 + ['wallYellow'] * 2
ROOFS = ['roofGrey'] * 4 + ['roofTeal'] * 2 + ['roofGreen'] * 2 + ['roofBlue', 'roofBrown']
HOUSES = []


def flat_ok(x, y, w, d, a, rr):
    """The footprint (tile units) on level ground, off the rock and the river, inside the tile."""
    c, s_ = math.cos(a), math.sin(a)
    for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2), (0.0, 0.0)):
        px, py = x + u * c - v * s_, y + u * s_ + v * c
        if land.z(px, py) > 0.008 or math.hypot(px, py) > rr or not town.river.clear(px, py, 0.01):
            return False
    return not any(abs(x - rx) < rw + 0.5 * max(w, d) and abs(y - ry) < rh + 0.5 * max(w, d) for rx, ry, rw, rh in RES)


BLOCKS = 0
for i in range(-7, 7):
    for j in range(-9, 9):
        u0, u1 = i * BX + SW, (i + 1) * BX - SW
        v0, v1 = j * BY + SW, (j + 1) * BY - SW
        if j == AVE_J:
            v0 += SW
        if j == AVE_J - 1:
            v1 -= SW
        if j == AVE_J - 1 or (j == AVE_J and i % 2 == 0):      # a Soviet block facing the avenue
            vv = v1 - 7.0 * S if j == AVE_J - 1 else v0 + 7.0 * S
            L = (u1 - u0) - 8.0 * S
            cx, cy = from_grid((u0 + u1) / 2, vv)
            if flat_ok(cx, cy, L, 12.0 * S, GA, RIM_IN):
                X, Y = cx / S, cy / S
                z, zlo = footing(X, Y, GA, L / S, 12.0)
                PL.set(X, Y, GA, z)
                K.box('panel', -L / S / 2, -6.0, L / S / 2, 6.0, zlo - z - 0.5, 15.2)
                K.box('panelRoof', -L / S / 2 + 0.3, -5.7, L / S / 2 - 0.3, 5.7, 15.2, 15.45)
                n = int(L / S / 3.2)
                for f in range(5):
                    for k in range(n):
                        K.opening('dark', -L / S / 2 + (k + 0.5) * L / S / n, -6.0, 0.9 + 3.0 * f, 1.4, 1.4, 0.0, -1.0, 'rect', 0.08)
                for f in range(1, 5):
                    for k in range(2, n - 1, 4):
                        K.box('panelTrim', -L / S / 2 + (k + 0.5) * L / S / n - 1.6, -7.1, -L / S / 2 + (k + 0.5) * L / S / n + 1.6, -6.0,
                              3.0 * f - 0.2, 3.0 * f + 0.9)
                PL.set()
                RES.append((cx, cy, 0.5 * L, 6.0 * S))
                continue
        for row, vfront, front in ((0, v0, -1.0), (1, v1, 1.0)):
            u = u0 + rng.uniform(0.0, 4.0) * S
            while True:
                pw = rng.uniform(14.0, 19.0) * S
                if u + pw > u1:
                    break
                w, d = pw - rng.uniform(3.5, 6.0) * S, rng.uniform(8.0, 10.5) * S
                vc = vfront - front * (rng.uniform(1.5, 3.0) * S + d / 2)
                cx, cy = from_grid(u + pw / 2, vc)
                if flat_ok(cx, cy, w, d, GA, RIM_IN):
                    HOUSES.append((cx / S, cy / S, w / S, d / S, front))
                u += pw
        BLOCKS += 1
print('SULAIMAN houses', len(HOUSES), 'blocks', BLOCKS)

for X, Y, w, d, front in HOUSES:
    z, zlo = footing(X, Y, GA, w, d)
    PL.set(X, Y, GA, z)
    st = 2 if rng.random() < 0.2 else 1
    h = 3.2 * st
    K.house(-w / 2, -d / 2, w / 2, d / 2, h, rng.choice(WALLS), roof=rng.choice(ROOFS), trim='trim', front=(0.0, front),
            roof_kind='hip' if rng.random() < 0.6 else 'gable', door='door', glass='glass', storey=3.2)
    K.box('trim', -w / 2, -d / 2, w / 2, d / 2, zlo - z - 0.4, 0.0)
PL.set()


def garden(x, y):
    """The gardens: the middle of every block of houses, off the streets, the rock and the river."""
    u, v = to_grid(x, y)
    fu, fv = u / BX - math.floor(u / BX), v / BY - math.floor(v / BY)
    if land.z(x, y) > 0.01 or not town.river.clear(x, y, 0.02) or math.floor(v / BY) in (AVE_J, AVE_J - 1):
        return -1.0
    return 0.12 - abs(fv - 0.5) * BY + 0.03 * nz(x, y, 6.0) - (0.06 if fu < 0.08 or fu > 0.92 else 0.0)


HFOOT = [(X * S, Y * S, 0.5 * math.hypot(w, d) * S) for X, Y, w, d, f in HOUSES]


def avoid(x, y, r):
    return any(math.hypot(x - hx, y - hy) < hr + r for hx, hy, hr in HFOOT if abs(x - hx) < 0.06 and abs(y - hy) < 0.06) or \
        any(abs(x - rx) < rw + r and abs(y - ry) < rh + r for rx, ry, rw, rh in RES)


wood(land, garden, kind='broadleaf', size=0.04, density=1.25, cap=700, seed=17, avoid=avoid)


def foot_park(x, y):
    z = land.z(x, y)
    if not 0.003 < z < 0.03 or seg_dist(x, y, PATH) < 0.03 or y > TY:
        return -1.0
    return 0.2 + 0.4 * nz(x, y, 4.0, 1.3)


wood(land, foot_park, kind='broadleaf', size=0.042, density=1.0, cap=180, seed=18, avoid=avoid)

SC = PL.people_scale(exaggerate=1.5)
spots = [((x + rng.uniform(-0.006, 0.006)) / S, (y + rng.uniform(-0.006, 0.006)) / S) for x, y in PATH[1:-1] for k in range(2)]
spots += [((SQX + rng.uniform(-0.09, 0.09)) / S, (SQY - rng.uniform(0.02, 0.065)) / S) for k in range(12)]
spots += [((TX + rng.uniform(-0.02, 0.02)) / S, (TY - 0.035 + rng.uniform(-0.01, 0.0)) / S) for k in range(4)]
K.people([(x, y, gz(x, y)) for x, y in spots], SC, seed=41)

K.build({'brick': cavity(rubble('suBrick', '#c9a476', '#b8946a', 0.25, 0.08, S, vary='#bf9a6c'), 0.02, 0.5),
         'brickTrim': material('suBrickTrim', '#b8936a', 0.85),
         'turq': material('suTurq', '#2f9aa0', 0.35, coat=0.4),
         'panel': cavity(material('suPanel', '#d9d4c8', 0.85, vary='#cfc9bc', vary_scale=40.0), 0.02, 0.5),
         'panelRoof': material('suPanelRoof', '#8f8c86', 0.9),
         'panelTrim': material('suPanelTrim', '#c7c1b3', 0.85),
         'wallWhite': material('suWallW', '#efece4', 0.85, vary='#e7e3da', vary_scale=40.0),
         'wallCream': material('suWallC', '#e9dfc6', 0.85, vary='#e0d5ba', vary_scale=40.0),
         'wallBlue': material('suWallB', '#d3dde3', 0.85, vary='#c9d4db', vary_scale=40.0),
         'wallYellow': material('suWallY', '#eadba6', 0.85, vary='#e1d29b', vary_scale=40.0),
         'roofGrey': material('suRoofGrey', '#8b9196', 0.5, metallic=0.4, bump=0.2, bump_scale=900.0),
         'roofTeal': material('suRoofTeal', '#4e7f88', 0.5, metallic=0.3, bump=0.2, bump_scale=900.0),
         'roofGreen': material('suRoofGreen', '#61805a', 0.5, metallic=0.3, bump=0.2, bump_scale=900.0),
         'roofBlue': material('suRoofBlue', '#5a7598', 0.5, metallic=0.3, bump=0.2, bump_scale=900.0),
         'roofBrown': material('suRoofBrown', '#7d5d48', 0.55, metallic=0.3, bump=0.2, bump_scale=900.0),
         'trim': material('suTrim', '#cdc6b8', 0.85),
         'door': material('suDoor', '#5b4a3a', 0.7),
         'glass': material('suGlass', '#3a444d', 0.3),
         'dark': material('suDark', '#2e2a27', 0.95)})
render('sulaiman-too')
