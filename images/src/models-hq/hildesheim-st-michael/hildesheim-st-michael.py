# Hildesheim's St Michael's Church in the high-quality look (hq.py, parts.py, scenery.py), laid out in
# metres: Bishop Bernward's Ottonian church of 1010-1033, half of the World Heritage site with the cathedral,
# drawn alone and big for its outline. A double-ended basilica: the nave with its aisles between two
# transepts, each transept carrying a square crossing tower under a steep pyramid roof and a round stair
# turret at each end under its cone, six towers in all; the west choir raised over its crypt, its apse
# ringed by the low ambulatory; the small east choir and apse. Pale sandstone rubble walls, round-arched
# windows, cornices at the eaves, slate roofs. Lawn round it on the Michaelishügel, a gravel path to the
# south door, lime trees, visitors. The camera looks at the south side and the west end.
# Run: blender -b --factory-startup -P hildesheim-st-michael.py -- hildesheim-st-michael-1024.png 1024 hildesheim-st-michael.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *

setup(base=False)
PL = Plan(0.033, origin=(0.0, 0.0))
S = PL.S
K = Kit(PL)
OX = 3.5                                          # the church's plan shifted east, so its long length sits centred


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def X(x):
    return x + OX


# ------------------------------------------------------------------ the plan, in metres (x east, y north)
RECTS = [(-14, -9.5, 14, 9.5), (-24, -18, -14, 18), (14, -18, 24, 18), (-34, -6, -24, 6), (24, -5, 28, 5),
         (-44, -9.5, -34, 9.5), (28, -4.5, 33, 4.5), (-22, -23, -16, -17), (-22, 17, -16, 23), (16, -23, 22, -17), (16, 17, 22, 23)]
PATHS = [[(X(0.0), -46.0), (X(0.0), -10.5)], [(X(-30.0), -27.0), (X(0.0), -25.0), (X(30.0), -27.0)]]


def seg_d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def near_church(Xm, Ym, m):
    return any(X(x0) - m < Xm < X(x1) + m and y0 - m < Ym < y1 + m for x0, y0, x1, y1 in RECTS)


def path_d(Xm, Ym):
    return min(seg_d(Xm, Ym, *a, *b) for p in PATHS for a, b in zip(p, p[1:]))


class Site:
    """The church's ground: a gravel strip at its foot and the gravel paths; nothing grows there."""
    order = 0

    def __init__(self, land):
        self.gravel = land.mat(material('hiGravel', '#cfc4a8', 0.95, vary='#bfb396', vary_scale=1.0 / (1.0 * S), bump=0.4, bump_scale=1.0 / (0.08 * S)))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        Xm, Ym = x / S, y / S
        if near_church(Xm, Ym, 1.4) or path_d(Xm, Ym) < 1.6 + 0.15 * math.sin(0.4 * Xm + 0.7 * Ym):
            return self.gravel
        return None

    def clear(self, x, y, r):
        Xm, Ym, R = x / S, y / S, r / S
        return not near_church(Xm, Ym, R + 2.5) and path_d(Xm, Ym) > R + 2.5

    def dress(self):
        pass


land = Land(grass=('#6d9a42', '#78a44a'))
land.add(Site(land))
land.build()

# ------------------------------------------------------------------ materials
WALL = cavity(rubble('hiRubble', '#d4c8ab', '#a99d82', 0.6, 0.3, S, vary='#c3b697'), 0.02, 0.5)
TRIM = cavity(material('hiTrim', '#c9b48e', 0.8, vary='#bba680', vary_scale=1.0 / (1.0 * S), bump=0.2, bump_scale=1.0 / (0.1 * S)), 0.02, 0.5)
SLATE = material('hiSlate', '#5b6470', 0.7, vary='#525a66', vary_scale=1.0 / (3.0 * S), bump=0.3, bump_scale=1.0 / (0.15 * S))
SHADE = material('hiShade', '#2c2a28', 0.95)
GLASS = material('hiGlass', '#3a3e44', 0.3)
DOOR = material('hiDoor', '#5a3b26', 0.7, vary='#4b311f', vary_scale=1.0 / (0.3 * S))


def outline(x0, y0, x1, y1):
    return [(X(x0), y0), (X(x1), y0), (X(x1), y1), (X(x0), y1)]


def block(x0, y0, x1, y1, h, plinth=True):
    K.box('wall', X(x0), y0, X(x1), y1, -0.4, h)
    if plinth:
        K.plinth('trim', outline(x0, y0, x1, y1), h=0.9, out=0.3)
    K.cornice('trim', outline(x0, y0, x1, y1), h, out=0.45, h=0.7)


# ------------------------------------------------------------------ the nave and aisles
block(-14, -4.5, 14, 4.5, 17.0, plinth=False)
K.prism_x('roof', X(-14), X(14), coursed_profile(-5.2, 5.2, 16.8, 0.0, 24.2, 8, lip=0.15))
for s in (-1.0, 1.0):
    y0, y1 = (-9.5, -4.5) if s < 0 else (4.5, 9.5)
    block(-14, y0, 14, y1, 8.0)
    yo = s * 10.1
    K.prism_x('roof', X(-14), X(14), [(yo, 7.8), (s * 4.5, 11.7), (s * 4.5, 12.1), (yo, 8.2)] if s < 0 else [(s * 4.5, 11.7), (yo, 7.8), (yo, 8.2), (s * 4.5, 12.1)])
    for x in (-11.0, -6.5, -2.0, 2.5, 7.0, 11.5):     # the clerestory
        K.window(X(x), s * 4.5, 12.9, 1.2, 2.6, 0.0, s, shape='round', frame='trim', glass='glass', sill=True, bars=False)
    for x in (-11.0, -7.0, -3.5, 3.5, 7.0, 11.0):     # the aisle
        K.window(X(x), s * 9.5, 3.6, 1.1, 2.3, 0.0, s, shape='round', frame='trim', glass='glass', sill=True, bars=False)
K.opening('door', X(0.0), -9.5, 0.0, 1.8, 3.4, 0.0, -1.0, 'round', 0.3)          # the south door in its arch
K.relief('trim', X(0.0), -9.5, 0.0, -1.0, -0.1, 0.3, [(u, v) for u, v in K.arch_band(2.6, 3.9, 1.8, 3.4, 'round')])
K.box('trim', X(-1.8), -11.0, X(1.8), -9.5, -0.4, 0.3)

# ------------------------------------------------------------------ the transepts, their crossing towers and stair turrets
CONE = []


def cone_roof(name, x, y, z, r, h, courses=6):
    """A turret's cone roof in courses of slate, each course's foot standing proud, a ball on its point."""
    prof = [(r * S, 0.0)]
    for i in range(1, courses + 1):
        t = i / courses
        rr = r * (1.0 - t) + 0.02
        prof.append((rr * S, h * t * S))
        if i < courses:
            prof.append(((rr + 0.18) * S, h * t * S))
    prof.append((0.0, h * S))
    lathe(name, SLATE, prof, PL.p(x, y, z), segs=40)
    CONE.append((PL.p(x, y, z + h + 0.3), 0.35 * S, 1.0))


for k, (xa, xb) in enumerate(((-24, -14), (14, 24))):
    xc = (xa + xb) / 2
    block(xa, -18, xb, 18, 17.0)
    K.prism_y('wall', -18, 18, [(X(xa), 16.95), (X(xb), 16.95), (X(xc), 23.8)])
    K.prism_y('roof', -18.6, 18.6, coursed_profile(X(xa) - 0.7, X(xb) + 0.7, 16.8, X(xc), 24.2, 8, lip=0.15))
    top = 31.0 if k == 0 else 29.5                # the crossing tower, the west one the taller
    block(xa, -5, xb, 5, top, plinth=False)
    K.hip('roof', X(xa), -5, X(xb), 5, top, 8.5 if k == 0 else 7.5, over=0.6)
    CONE.append((PL.p(X(xc), 0.0, top + (8.5 if k == 0 else 7.5) + 0.4), 0.4 * S, 1.0))
    for nx, ny, cx, cy in ((0.0, -1.0, xc, -5.0), (-1.0, 0.0, xa, 0.0), (0.0, 1.0, xc, 5.0), (1.0, 0.0, xb, 0.0)):
        for d in (-1.25, 1.25):                   # twin round-arched belfry openings on every face
            K.opening('shade', X(cx) - ny * d, cy + nx * d, top - 5.2, 1.3, 3.0, nx, ny, 'round', 0.3)
        K.relief('trim', X(cx), cy, nx, ny, -0.1, 0.22, [(-3.0, top - 5.5), (3.0, top - 5.5), (3.0, top - 5.2), (-3.0, top - 5.2)])
    for s in (-1.0, 1.0):                         # the stair turrets at the transept's ends
        ty = s * 20.0
        lathe(f'hiTurret{k}{int(s)}', WALL, [(2.7 * S, -0.4 * S), (2.7 * S, 29.0 * S)], PL.p(X(xc), ty, 0.0), segs=40)
        lathe(f'hiTurretBand{k}{int(s)}', TRIM, [(3.0 * S, 28.3 * S), (3.0 * S, 29.0 * S), (2.75 * S, 29.3 * S)], PL.p(X(xc), ty, 0.0), segs=40)
        cone_roof(f'hiTurretRoof{k}{int(s)}', X(xc), ty, 29.2, 3.1, 7.5)
        for z, a in ((4.0, -90.0), (10.0, -130.0), (16.0, -60.0), (22.0, -110.0), (10.0, -30.0), (22.0, 150.0)):
            ar = math.radians(a if s < 0 else -a)
            K.opening('shade', X(xc) + 2.7 * math.cos(ar), ty + 2.7 * math.sin(ar), z, 0.45, 1.4, math.cos(ar), math.sin(ar), 'round', 0.3)
        for xw in (xa + 1.3, xb - 1.3):           # the gable's windows either side of the turret
            K.window(X(xw), s * 18.0, 9.0, 1.1, 3.2, 0.0, s, shape='round', frame='trim', glass='glass', sill=True, bars=False)
        for yw in (s * 9.0, s * 13.5):            # and down the transept's sides
            for xx, nx in ((xa, -1.0), (xb, 1.0)):
                K.window(X(xx), yw, 9.0, 1.3, 3.4, nx, 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)
                K.window(X(xx), yw, 2.8, 1.0, 2.0, nx, 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False)

# ------------------------------------------------------------------ the west choir over its crypt, its apse in the ambulatory; the east choir
block(-34, -6, -24, 6, 15.0)
K.prism_x('wall', X(-34), X(-24), [(-6.0, 14.95), (6.0, 14.95), (0.0, 20.8)])
K.prism_x('roof', X(-34), X(-24), coursed_profile(-6.7, 6.7, 14.8, 0.0, 21.2, 6, lip=0.15))
for x in (-31.0, -27.0):
    for s in (-1.0, 1.0):
        K.window(X(x), s * 6.0, 8.5, 1.2, 3.0, 0.0, s, shape='round', frame='trim', glass='glass', sill=True, bars=False)
K.apse(X(-34), 0.0, 5.6, 15.0, 4.0, 180.0, wall='wall', roof='roof', trim='trim', recess='shade', windows=(-45.0, 0.0, 45.0), window_w=1.3, window_h=3.0, plinth=0.9)
K.apse(X(-34), 0.0, 9.3, 6.8, 2.6, 180.0, wall='wall', roof='roof', trim='trim', recess='shade', windows=(-60.0, -20.0, 20.0, 60.0), window_w=1.0, window_h=1.8, plinth=0.9)
block(24, -5, 28, 5, 13.0)
K.prism_x('wall', X(24), X(28), [(-5.0, 12.95), (5.0, 12.95), (0.0, 17.8)])
K.prism_x('roof', X(24), X(28), coursed_profile(-5.6, 5.6, 12.8, 0.0, 18.2, 5, lip=0.15))
K.apse(X(28), 0.0, 4.2, 12.0, 3.2, 0.0, wall='wall', roof='roof', trim='trim', recess='shade', windows=(-40.0, 0.0, 40.0), window_w=1.0, window_h=2.6, plinth=0.9)

K.build({'wall': WALL, 'trim': TRIM, 'roof': SLATE, 'shade': SHADE, 'dark': SHADE, 'glass': GLASS, 'door': DOOR}, 'hi')
blob_cloud('hiFinials', material('hiGilt', '#b8954a', 0.4, metallic=0.6), CONE, subdivisions=2)

# ------------------------------------------------------------------ the hill's lime trees and the visitors
wood(land, (-0.85, 1.12, 0.3), kind='broadleaf', size=0.06, seed=3, cap=40)
wood(land, (0.6, 1.15, 0.3), kind='broadleaf', size=0.06, seed=5, cap=40)
wood(land, (1.2, -0.65, 0.22), kind='broadleaf', size=0.055, seed=7, cap=20)
wood(land, (-1.18, -0.6, 0.2), kind='broadleaf', size=0.055, seed=9, cap=14)
spots = [(X(x), y, 0.0) for x, y in ((-1.5, -12.2), (1.2, -12.8), (0.6, -20.0), (-0.8, -27.0), (-14.0, -26.2), (12.0, -25.6), (-26.0, -26.8))]
K.people(spots, PL.people_scale(1.5), seed=9710075)

render('hildesheim-st-michael')
