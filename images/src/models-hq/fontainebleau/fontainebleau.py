# The Palace of Fontainebleau in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres
# (the Cour du Cheval Blanc drawn smaller than it is, so the palace fills the tile): the head range across
# the court and its two wings reaching forward, of salmon brick dressed in cream stone (pilasters between
# the bays, string courses, the cornice, the windows' surrounds, long-and-short quoins at the pavilions'
# corners), under tall coursed blue slate roofs with stone dormers and tall brick chimneys; the corner
# and end pavilions standing up under their own steep pavilion roofs, the central pavilion with its clock
# dormer and lantern; in front of it the horseshoe staircase, its two curving flights with their
# balustrades sweeping down from the landing over the arched passage to the court; the court in gravel
# with its four lawn parterres in clipped box, the iron grille across its mouth, a little gravel before
# it; grass, grouped trees and people round about.
# Run: blender -b --factory-startup -P fontainebleau.py -- fontainebleau-1024.png 1024 fontainebleau.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(1528)


class HPlan(Plan):
    """A Plan in metres; set() puts a frame (origin in tile metres, turn, floor) in place."""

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


PL = HPlan(0.0236)
S = PL.S
K = Kit(PL)
R_M = (PLINTH_R - 0.006) / S                              # the base's radius in metres


def nz(x, y, f=1.0, s=0.29):
    return mnoise.noise(Vector((x * f, y * f, s)))


TA = -math.pi / 4                                         # the frame whose x runs across the picture, -y toward the camera
BA = TA - math.radians(12.0)                              # turned a little, so the left wing's court front shows
CB, SB = math.cos(BA), math.sin(BA)
YC = 14.5                                                 # the frame's y at the tile's centre (the palace's middle)


def T(x, y):
    """The palace's frame (metres) to tile units."""
    return (x * CB - (y - YC) * SB) * S, (x * SB + (y - YC) * CB) * S


def F(x, y):
    """Tile units to the palace's frame (metres)."""
    X, Y = x / S, y / S
    return X * CB + Y * SB, -X * SB + Y * CB + YC


# ------------------------------------------------------------------ the plan (frame metres, y away from the camera)
Z1, ZE, RR = 5.6, 12.4, 8.0                                # the first floor, the ranges' eaves, their roofs' rise
HY0, HY1 = 32.0, 44.0                                      # the head range's court front and back
WX0, WX1 = 36.0, 48.0                                      # the wings' court fronts and outer faces (each side)
CP = (-8.0, 29.5, 8.0, 46.0)                               # the central pavilion
KP = [(-50.0, 30.0, -34.0, 46.0), (34.0, 30.0, 50.0, 46.0)]  # the corner pavilions
FP = [(-49.5, -17.0, -34.5, -4.0), (34.5, -17.0, 49.5, -4.0)]  # the wings' end pavilions
YM = -14.5                                                 # the court's mouth, its grille
BEDS = [(sx * a, sx * b) for sx in (-1, 1) for a, b in ((8.0, 20.5), (22.5, 33.5))]
BED_Y = (-11.0, 12.0)                                      # the parterres' front and back
FOOT = []


def bed_rect(k):
    a, b = sorted(BEDS[k])
    return a, BED_Y[0], b, BED_Y[1]


def in_bed(fx, fy, m=0.0):
    for k in range(len(BEDS)):
        x0, y0, x1, y1 = bed_rect(k)
        if x0 - m < fx < x1 + m and y0 - m < fy < y1 + m:
            return True
    return False


def in_foot(x, y, m):
    for x0, y0, x1, y1 in FOOT:
        if x0 - m < x < x1 + m and y0 - m < y < y1 + m:
            return True
    return False


class Court:
    """The court's gravel and a little of it before the grille; the parterres' lawns left in grass."""
    order = 5

    def __init__(self, land):
        self.i = land.mat(cavity(material('fbGravel', '#c3b192', 0.92, vary='#b2a081', vary_scale=120.0, bump=0.45, bump_scale=1400.0), 0.01, 0.8))

    def shape(self, x, y, z):
        return z

    def gravel(self, x, y):
        fx, fy = F(x, y)
        if in_bed(fx, fy, -0.2):
            return False
        if -WX0 - 1.0 < fx < WX0 + 1.0 and YM - 0.5 < fy < HY0 + 1.0:
            return True
        n = 1.6 * nz(x, y, 3.0, 2.2) + 0.6 * nz(x, y, 11.0)
        return -24.0 + n < fx < 24.0 - n and -21.0 + n < fy < YM + 1.0

    def pick(self, z, nzv, x, y):
        return self.i if self.gravel(x, y) else None

    def clear(self, x, y, r):
        fx, fy = F(x, y)
        return not (self.gravel(x, y) or in_bed(fx, fy, 1.2))

    def dress(self):
        pass


land = Land(base=lambda x, y: 0.0006 * nz(x, y, 1.3) + 0.0002 * nz(x, y, 6.0), grass=('#79a047', '#83a84f'), earth='#79a047', cut='#79a047')
COURT = land.add(Court(land))
land.build()
ZC = land.z(0.0, 0.0) / S
PL.set(YC * SB, -YC * CB, BA, ZC)

MATS = {'brick': cavity(material('fbBrick', '#c2765b', 0.85, vary='#b2674f', vary_scale=90.0, bump=0.2, bump_scale=700.0), 0.02, 0.6),
        'stone': cavity(material('fbStone', '#ebe2cc', 0.8, vary='#e2d8bf', vary_scale=40.0, bump=0.15, bump_scale=500.0), 0.02, 0.55),
        'step': cavity(material('fbStep', '#d6ccb5', 0.85, vary='#cbc0a8', vary_scale=40.0, bump=0.15, bump_scale=500.0), 0.03, 0.45),
        'quoin': cavity(material('fbQuoin', '#f2ead7', 0.8, vary='#e9e0ca', vary_scale=40.0, bump=0.15, bump_scale=500.0), 0.02, 0.55),
        'slate': cavity(banded(material('fbSlate', '#56606e', 0.55, vary='#4b5563', vary_scale=14.0, bump=0.12, bump_scale=220.0), 'Z', 0.314 / (0.45 * S), strength=0.3), 0.02, 0.55),
        'lead': material('fbLead', '#6d7480', 0.45, metallic=0.4),
        'glass': material('fbGlass', '#3a434b', 0.3),
        'door': material('fbDoor', '#4e3b2c', 0.7),
        'shade': material('fbShade', '#2e2a26', 0.9),
        'iron': material('fbIron', '#2c2e30', 0.5, metallic=0.5),
        'gold': material('fbGold', '#d6aa45', 0.3, metallic=0.85),
        'clock': material('fbClock', '#efe9da', 0.5),
        'hedge': material('fbHedge', '#3f6a2f', 0.85, vary='#4a7535', vary_scale=60.0, bump=0.5, bump_scale=300.0),
        'shrub': material('fbShrub', '#46703a', 0.85, vary='#527c40', vary_scale=60.0, bump=0.4, bump_scale=300.0)}


def gz(fx, fy):
    return land.z(*T(fx, fy)) / S - ZC


# ------------------------------------------------------------------ the ranges and pavilions
def quoins(x, y, sx, sy, z0, z1, a=1.3, b=0.75):
    """Long-and-short stone quoins up a corner at (x, y), sx and sy pointing out of the building."""
    for k in range(int((z1 - z0) / 0.9)):
        la, lb = (a, b) if k % 2 == 0 else (b, a)
        xs = sorted((x - sx * la, x + sx * 0.08))
        ys = sorted((y - sy * lb, y + sy * 0.08))
        K.box('quoin', xs[0], ys[0], xs[1], ys[1], z0 + k * 0.9, z0 + k * 0.9 + 0.82)


def dressings(outline, ze):
    """The stone plinth, the string course at the first floor and the cornice under the eaves."""
    K.band('stone', outline, -0.3, 1.0, 0.25)
    K.string_course('stone', outline, Z1 + 0.15, out=0.2, h=0.4)
    K.cornice('stone', outline, ze, out=0.6, h=0.9)


def bays(x0, y0, x1, y1, n, ze, dormers, attic=False):
    """A brick face's bays from (x0, y0) to (x1, y1), its normal to the right of that line: stone
    pilasters between them, two storeys of windows in stone surrounds, dormers over every other bay."""
    L = math.hypot(x1 - x0, y1 - y0)
    tx, ty = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = ty, -tx
    K.pilasters(x0, y0, x1, y1, n, 1.0, ze - 0.9, w=0.75, out=0.16, role='stone', capitals=False)
    for i in range(n):
        t = (i + 0.5) / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        K.window(x, y, 1.35, 1.5, 2.8, nx, ny, frame='stone', glass='glass', sill=True, bars=True, depth=0.3)
        K.window(x, y, Z1 + 0.9, 1.5, 3.3, nx, ny, frame='stone', glass='glass', sill=True, hood='cornice', bars=True, depth=0.3)
        if attic:
            K.window(x, y, ze - 2.6, 1.2, 1.3, nx, ny, frame='stone', glass='glass', sill=True, bars=True, depth=0.3)
        if dormers and i % 2 == 0:
            K.dormer(x - nx * 1.2, y - ny * 1.2, ze + 0.6, 1.4, 1.9, nx, ny, wall='stone', roof='stone', glass='glass', out=1.2)


def range_roof(axis, a0, a1, b0, b1, ze):
    """A range's tall slate roof, coursed, its ends hidden in the pavilions."""
    prof = coursed_profile(b0 - 0.6, b1 + 0.6, ze, (b0 + b1) / 2, ze + RR, 9, lip=0.14)
    if axis == 'x':
        K.prism_x('slate', a0, a1, prof)
    else:
        K.prism_y('slate', a0, a1, prof)


def stack(x, y, z0, h, along='x'):
    """A tall brick chimney with its stone cap."""
    w, d = (3.0, 1.1) if along == 'x' else (1.1, 3.0)
    K.box('brick', x - w / 2, y - d / 2, x + w / 2, y + d / 2, z0, z0 + h)
    K.box('stone', x - w / 2 - 0.2, y - d / 2 - 0.2, x + w / 2 + 0.2, y + d / 2 + 0.2, z0 + h, z0 + h + 0.45)
    K.box('stone', x - w / 2 - 0.1, y - d / 2 - 0.1, x + w / 2 + 0.1, y + d / 2 + 0.1, z0 + h * 0.55, z0 + h * 0.55 + 0.3)


def pavilion(x0, y0, x1, y1, ze, rise, faces, attic=True):
    """A pavilion: brick between stone quoins, its windows by storey, its tall slate roof with a lead finial."""
    ol = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('brick', x0, y0, x1, y1, -0.3, ze)
    dressings(ol, ze)
    for cx, cy, sx, sy in ((x0, y0, -1, -1), (x1, y0, 1, -1), (x1, y1, 1, 1), (x0, y1, -1, 1)):
        quoins(cx, cy, sx, sy, 1.0, ze - 1.0)
    for side in faces:
        if side in ('S', 'N'):
            yy, ny = (y0, -1.0) if side == 'S' else (y1, 1.0)
            ends = (x0, x1) if side == 'S' else (x1, x0)
        else:
            xx, nx = (x1, 1.0) if side == 'E' else (x0, -1.0)
            ends = (y0, y1) if side == 'E' else (y1, y0)
        n = max(2, int(abs(ends[1] - ends[0]) / 4.6))
        for i in range(n):
            t = ends[0] + (ends[1] - ends[0]) * (i + 0.5) / n
            x, y, nx_, ny_ = (t, yy, 0.0, ny) if side in ('S', 'N') else (xx, t, nx, 0.0)
            K.window(x, y, 1.35, 1.5, 2.8, nx_, ny_, frame='stone', glass='glass', sill=True, bars=True, depth=0.3)
            K.window(x, y, Z1 + 0.9, 1.5, 3.3, nx_, ny_, frame='stone', glass='glass', sill=True, hood='cornice', bars=True, depth=0.3)
            if attic:
                K.window(x, y, ze - 2.7, 1.3, 1.5, nx_, ny_, frame='stone', glass='glass', sill=True, bars=True, depth=0.3)
    K.hip('slate', x0, y0, x1, y1, ze + 0.02, rise, over=0.7)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hw = abs((x1 - x0) - (y1 - y0)) / 2 + 0.1
    if x1 - x0 >= y1 - y0:
        K.box('lead', cx - hw, cy - 0.15, cx + hw, cy + 0.15, ze + rise - 0.2, ze + rise + 0.25)
        tops = ((cx - hw, cy), (cx + hw, cy))
    else:
        K.box('lead', cx - 0.15, cy - hw, cx + 0.15, cy + hw, ze + rise - 0.2, ze + rise + 0.25)
        tops = ((cx, cy - hw), (cx, cy + hw))
    for tx, ty in tops:
        K.box('lead', tx - 0.12, ty - 0.12, tx + 0.12, ty + 0.12, ze + rise, ze + rise + 2.2)
        K.blob('lead', tx, ty, ze + rise + 2.3, 0.3, 1.3)
    FOOT.append((x0 - 1.0, y0 - 1.0, x1 + 1.0, y1 + 1.0))


# the head range, either side of the central pavilion
for xa, xb in ((-34.0, -8.0), (8.0, 34.0)):
    ol = [(xa, HY0), (xb, HY0), (xb, HY1), (xa, HY1)]
    K.box('brick', xa, HY0, xb, HY1, -0.3, ZE)
    dressings(ol, ZE)
    bays(xa, HY0, xb, HY0, 6, ZE, True)
    bays(xb, HY1, xa, HY1, 6, ZE, False)
    range_roof('x', xa, xb, HY0, HY1, ZE)
    for x in (xa + 6.5, xb - 6.5):
        stack(x, (HY0 + HY1) / 2, ZE + RR - 3.0, 6.0)
    FOOT.append((xa, HY0 - 1.0, xb, HY1 + 1.0))
# the wings, from the corner pavilions to the end pavilions
for sx in (-1.0, 1.0):
    xi, xo = sx * WX0, sx * WX1
    ya, yb = -4.0, 30.0
    xa, xb = sorted((xi, xo))
    ol = [(xa, ya), (xb, ya), (xb, yb), (xa, yb)]
    K.box('brick', xa, ya, xb, yb, -0.3, ZE)
    dressings(ol, ZE)
    if sx < 0:
        bays(xi, ya, xi, yb, 8, ZE, True)                  # the court front, facing +x
        bays(xo, yb, xo, ya, 8, ZE, False)
    else:
        bays(xi, yb, xi, ya, 8, ZE, True)                  # the court front, facing -x
        bays(xo, ya, xo, yb, 8, ZE, False)
    range_roof('y', ya, yb, xa, xb, ZE)
    for y in (3.0, 15.0, 25.0):
        stack(sx * (WX0 + WX1) / 2, y, ZE + RR - 3.0, 6.0, along='y')
    FOOT.append((xa - 1.0, ya, xb + 1.0, yb))
for p in KP:
    pavilion(*p, ze=14.8, rise=11.0, faces='SENW')
for p in FP:
    pavilion(*p, ze=14.8, rise=10.5, faces='SENW')

# the central pavilion: its door on the landing in a stone frame under a pediment, its clock dormer, its lantern
x0, y0, x1, y1 = CP
ZEC = 16.4
pavilion(x0, y0, x1, y1, ze=ZEC, rise=12.0, faces='N', attic=False)
for u in (-5.2, 5.2):
    K.window(u, y0, 1.35, 1.5, 2.8, 0.0, -1.0, frame='stone', glass='glass', sill=True, bars=True, depth=0.3)
    K.window(u, y0, Z1 + 0.9, 1.5, 3.3, 0.0, -1.0, frame='stone', glass='glass', sill=True, hood='cornice', bars=True, depth=0.3)
    K.window(u, y0, ZEC - 3.2, 1.3, 1.8, 0.0, -1.0, frame='stone', glass='glass', sill=True, bars=True, depth=0.3)
K.pilasters(-3.6, y0, 3.6, y0, 1, Z1 + 0.6, ZEC - 1.2, w=0.9, out=0.35, role='stone', capitals=True)   # the door's frame of columns
K.window(0.0, y0, Z1 + 0.65, 2.4, 4.4, 0.0, -1.0, shape='round', frame='stone', glass='door', sill=False, bars=False, depth=0.35)
K.pediment(-4.2, y0, 4.2, y0, Z1 + 5.6, 1.9, out=0.7, role='stone')
K.window(0.0, y0, ZEC - 3.2, 1.3, 1.8, 0.0, -1.0, frame='stone', glass='glass', sill=True, bars=True, depth=0.3)
ZD = ZEC + 0.4                                             # the clock dormer
K.box('stone', -2.3, y0 - 0.1, 2.3, y0 + 2.6, ZEC - 0.3, ZD + 4.6)
K.prism_x('slate', -2.7, 2.7, [(y0 - 0.35, ZD + 4.5), (y0 + 3.2, ZD + 4.5), (y0 + 1.4, ZD + 6.4)])
K.relief('stone', 0.0, y0 - 0.1, 0.0, -1.0, 0.0, 0.4, [(-2.7, ZD + 4.5), (2.7, ZD + 4.5), (0.0, ZD + 6.5)])

def disc(role, x, y, nx, ny, uc, zc, r, d1, n=28, d0=0.0):
    K.relief(role, x, y, nx, ny, d0, d1, [(uc + r * math.cos(2 * math.pi * k / n), zc + r * math.sin(2 * math.pi * k / n)) for k in range(n)])


disc('gold', 0.0, y0 - 0.1, 0.0, -1.0, 0.0, ZD + 2.3, 1.45, 0.12, n=32)
disc('clock', 0.0, y0 - 0.1, 0.0, -1.0, 0.0, ZD + 2.3, 1.25, 0.16, n=32)
for k in range(12):
    a = 2 * math.pi * k / 12
    K.relief('iron', 0.0, y0 - 0.1, 0.0, -1.0, 0.0, 0.18, [(0.95 * math.cos(a) - 0.05, ZD + 2.3 + 0.95 * math.sin(a) - 0.05), (0.95 * math.cos(a) + 0.05, ZD + 2.3 + 0.95 * math.sin(a) - 0.05),
                                                         (0.95 * math.cos(a) + 0.05, ZD + 2.3 + 0.95 * math.sin(a) + 0.05), (0.95 * math.cos(a) - 0.05, ZD + 2.3 + 0.95 * math.sin(a) + 0.05)])
K.relief('iron', 0.0, y0 - 0.1, 0.0, -1.0, 0.0, 0.2, [(-0.06, ZD + 2.3), (0.06, ZD + 2.3), (0.06, ZD + 3.25), (-0.06, ZD + 3.25)])
K.relief('iron', 0.0, y0 - 0.1, 0.0, -1.0, 0.0, 0.21, [(0.0, ZD + 2.24), (0.7, ZD + 2.6), (0.66, ZD + 2.7), (0.0, ZD + 2.36)])
ZL = ZEC + 12.0                                            # the lantern on the roof's top
cylinder('fbLanternBase', MATS['stone'], 1.6 * S, 2.6 * S, PL.p(0.0, (y0 + y1) / 2, ZL - 1.2), segs=8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    K.window(1.6 * math.cos(a), (y0 + y1) / 2 + 1.6 * math.sin(a), ZL - 0.7, 0.6, 1.4, math.cos(a), math.sin(a), shape='round', frame='stone', glass='shade', sill=False, bars=False, depth=0.2)
lathe('fbLanternDome', MATS['lead'], [(1.85 * S, 0.0), (1.7 * S, 0.5 * S), (1.0 * S, 1.7 * S), (0.25 * S, 2.5 * S), (0.0, 3.4 * S)], PL.p(0.0, (y0 + y1) / 2, ZL + 1.4), segs=24, smooth=True)
K.blob('gold', 0.0, (y0 + y1) / 2, ZL + 5.0, 0.3)
for sx in (-1.0, 1.0):
    stack(sx * 5.0, (y0 + y1) / 2 + 3.0, ZEC + 5.0, 6.5, along='y')

# ------------------------------------------------------------------ the horseshoe staircase: the landing over its arched passage, two curving flights
ZL0 = Z1 + 0.4
LY0 = y0 - 5.0
K.box('stone', -5.6, LY0, 5.6, y0, -0.3, ZL0)
K.band('stone', [(-5.6, LY0), (5.6, LY0), (5.6, y0), (-5.6, y0)], ZL0 - 0.45, ZL0, 0.2)
K.relief('shade', 0.0, LY0, 0.0, -1.0, 0.0, 0.03, [(-1.6, 0.0), (1.6, 0.0)] + [(1.6 * math.cos(math.pi * j / 12), 2.8 + 1.6 * math.sin(math.pi * j / 12)) for j in range(13)])
K.relief('stone', 0.0, LY0, 0.0, -1.0, 0.0, 0.12, [(-2.1, 0.0), (-1.6, 0.0)] + [(-1.6 * math.cos(math.pi * j / 12), 2.8 + 1.6 * math.sin(math.pi * j / 12)) for j in range(13)] +
         [(1.6, 0.0), (2.1, 0.0)] + [(2.1 * math.cos(math.pi * j / 12), 2.8 + 2.1 * math.sin(math.pi * j / 12)) for j in range(13)])
FW = 3.6                                                   # the flights' width


def flight_path(sx):
    """A flight's centre line, from the landing's side out round and down to its foot facing the court."""
    xs, ys, R = 5.5, (LY0 + y0) / 2, 5.6
    cx, cy = xs, ys - R
    pts = []
    for j in range(25):
        a = math.radians(90.0 - 130.0 * j / 24)
        pts.append((sx * (cx + R * math.cos(a)), cy + R * math.sin(a)))
    a = math.radians(-40.0)
    ex, ey = cx + R * math.cos(a), cy + R * math.sin(a)
    tx, ty = math.sin(a), -math.cos(a)
    for j in range(1, 4):
        pts.append((sx * (ex + tx * 0.7 * j), ey + ty * 0.7 * j))
    return pts


bmS = K.bm('quoin')


def sloped(bm, pa, pb, k0, k1, za0, za1, zb0, zb1, na, nb):
    """A prism along a flight from cross-section a to cross-section b, k0..k1 across it."""
    fa = [bm.verts.new(PL.p(pa[0] + na[0] * k, pa[1] + na[1] * k, z)) for k, z in ((k0, za0), (k1, za0), (k1, za1), (k0, za1))]
    fb = [bm.verts.new(PL.p(pb[0] + nb[0] * k, pb[1] + nb[1] * k, z)) for k, z in ((k0, zb0), (k1, zb0), (k1, zb1), (k0, zb1))]
    add_prism(bm, fa, fb)


for sx in (-1.0, 1.0):
    pts = flight_path(sx)
    n = len(pts) - 1
    nrm = []
    for i in range(n + 1):
        (ax, ay), (bx, by) = pts[max(0, i - 1)], pts[min(n, i + 1)]
        L = math.hypot(bx - ax, by - ay)
        nrm.append((-(by - ay) / L, (bx - ax) / L))
    zt = [ZL0 * (1.0 - i / n) for i in range(n + 1)]
    for i in range(n):                                     # the steps, each a tread a little lower than the last
        quad = [(pts[i][0] + nrm[i][0] * k, pts[i][1] + nrm[i][1] * k) for k in (-FW / 2, FW / 2)]
        quad += [(pts[i + 1][0] + nrm[i + 1][0] * k, pts[i + 1][1] + nrm[i + 1][1] * k) for k in (FW / 2, -FW / 2)]
        K.solid('step', quad, -0.3, zt[i] - 0.02)
    for side in (-1.0, 1.0):                               # the strings and the balustrades on them
        k0, k1 = sorted((side * (FW / 2 - 0.05), side * (FW / 2 + 0.3)))
        for i in range(n):
            sloped(bmS, pts[i], pts[i + 1], k0, k1, -0.3, zt[i] + 0.25, -0.3, zt[i + 1] + 0.25, nrm[i], nrm[i + 1])
            sloped(bmS, pts[i], pts[i + 1], k0 + 0.02, k1 - 0.02, zt[i] + 1.05, zt[i] + 1.25, zt[i + 1] + 1.05, zt[i + 1] + 1.25, nrm[i], nrm[i + 1])
        km = (k0 + k1) / 2
        for i in range(0, n, 1):
            px, py = pts[i][0] + nrm[i][0] * km, pts[i][1] + nrm[i][1] * km
            K.box('stone', px - 0.09, py - 0.09, px + 0.09, py + 0.09, zt[i] + 0.25, zt[i] + 1.05)
        px, py = pts[n][0] + nrm[n][0] * km, pts[n][1] + nrm[n][1] * km
        K.box('stone', px - 0.3, py - 0.3, px + 0.3, py + 0.3, -0.3, 1.5)               # the newel at its foot
        K.blob('stone', px, py, 1.75, 0.3, 1.0)
K.parapet([(-5.5, LY0 + 0.25), (5.5, LY0 + 0.25)], ZL0, h=1.25, spacing=0.4, role='stone')   # the landing's balustrade
FOOT.append((-15.0, 15.0, 15.0, y0))

# ------------------------------------------------------------------ the court: its parterres in clipped box, the grille across its mouth
def hedge_x(x0, x1, y, h=0.75, w=0.55):
    K.prism_x('hedge', x0, x1, [(y - w, -0.1), (y + w, -0.1), (y + w, h - 0.2), (y + w - 0.15, h), (y - w + 0.15, h), (y - w, h - 0.2)])


def hedge_y(y0, y1, x, h=0.75, w=0.55):
    K.prism_y('hedge', y0, y1, [(x - w, -0.1), (x + w, -0.1), (x + w, h - 0.2), (x + w - 0.15, h), (x - w + 0.15, h), (x - w, h - 0.2)])


for k in range(len(BEDS)):
    x0, y0_, x1, y1_ = bed_rect(k)
    hedge_x(x0, x1, y0_)
    hedge_x(x0, x1, y1_)
    hedge_y(y0_ + 0.55, y1_ - 0.55, x0)
    hedge_y(y0_ + 0.55, y1_ - 0.55, x1)
    for cx, cy in ((x0, y0_), (x1, y0_), (x0, y1_), (x1, y1_)):
        K.blob('shrub', cx, cy, 1.15, 0.95, 1.05)        # a clipped ball at each corner
    xm, ym = (x0 + x1) / 2, (y0_ + y1_) / 2
    K.blob('shrub', xm, ym, 0.9, 1.25, 0.85)             # and a bigger one in the middle of the lawn
    FOOT.append((x0 - 0.8, y0_ - 0.8, x1 + 0.8, y1_ + 0.8))

GX = WX0 - 1.5                                             # the grille: iron bars between stone piers, the gate in the middle
for xa, xb in ((-GX, -4.2), (4.2, GX)):
    n = int((xb - xa) / 0.36)
    for i in range(n + 1):
        x = xa + (xb - xa) * i / n
        K.box('iron', x - 0.04, YM - 0.04, x + 0.04, YM + 0.04, -0.2, 2.6)
    K.box('iron', xa, YM - 0.06, xb, YM + 0.06, 0.3, 0.42)
    K.box('iron', xa, YM - 0.06, xb, YM + 0.06, 2.25, 2.37)
for x in (-GX, -4.2, 4.2, GX):
    K.box('stone', x - 0.55, YM - 0.55, x + 0.55, YM + 0.55, -0.3, 3.4)
    K.box('stone', x - 0.7, YM - 0.7, x + 0.7, YM + 0.7, 3.4, 3.7)
    K.blob('stone', x, YM, 4.05, 0.42, 1.1)
FOOT.append((-GX - 1.0, YM - 1.0, GX + 1.0, YM + 1.0))

# ------------------------------------------------------------------ grass and grouped trees round about, people in the court
PL.set()
CLUMPS = ((-30.0, -27.0, 6.0), (31.0, -28.0, 6.5), (-57.0, 3.0, 4.5), (57.0, 20.0, 4.5), (-56.0, 32.0, 3.5))   # separate groups (frame x, y, radius)


def trees(x, y):
    fx, fy = F(x, y)
    return max((rc - math.hypot(fx - cx, fy - cy)) / 2.6 for cx, cy, rc in CLUMPS) + 0.5 * nz(x, y, 3.0, 6.3)


def keep_off(x, y, r):
    fx, fy = F(x, y)
    return in_foot(fx, fy, r / S + 0.8) or COURT.gravel(x, y) or in_bed(fx, fy, 1.2)


wood(land, trees, kind='broadleaf', size=0.05, density=2.2, cap=180, seed=29, gaps=0.1, colours=('#3f6a2c', '#4b7532', '#5a8238'), avoid=keep_off)
grass_drifts(land, None, size=0.026, density=1.1, cap=260, seed=33, colours=('#6d9841', '#7da24a', '#64903c'), avoid=keep_off)
grass_drifts(land, lambda x, y: math.hypot(x, y) - 1.1, size=0.024, density=1.2, cap=150, seed=35, colours=('#6d9841', '#7da24a', '#64903c'), avoid=keep_off)

SC = PL.people_scale(exaggerate=1.5)
spots = [(-2.0, 8.0), (2.5, 4.0), (-1.0, -2.0), (3.0, -8.5), (-3.5, -12.5), (1.5, -17.5), (-6.0, -19.5), (6.5, -16.0), (0.5, 13.5),
         (-14.0, 15.0), (16.0, 14.5), (-27.0, 15.5), (28.0, 17.0), (-21.5, -13.0), (20.0, -13.5), (-34.0, -6.0), (33.5, 2.0), (12.0, -19.0), (-12.5, -18.5)]
pts = []
for x, y in spots:
    X, Y = T(x, y)
    if math.hypot(X, Y) < 1.3:
        pts.append((X / S, Y / S, land.z(X, Y) / S))
K.people(pts, SC, seed=23)
K.build(MATS)
render('fontainebleau')
