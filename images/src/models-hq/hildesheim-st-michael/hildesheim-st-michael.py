# Hildesheim's St Michael's Church in the high-quality look (hq.py, parts.py, scenery.py), laid out in
# metres: Bishop Bernward's Ottonian church of 1010-1033, half of the World Heritage site with the cathedral,
# drawn alone and big for its outline. A double-ended basilica: the nave with its aisles between two
# transepts, each transept carrying a square crossing tower under a steep pyramid roof and a round stair
# turret at each end under its cone, six towers in all; the west choir raised over its crypt, its apse
# ringed by the low ambulatory; the small east choir and apse. Walls of warm sandstone ashlar, pilaster
# strips and arched corbel friezes under the eaves, round-arched windows set back in their reveals inside
# dressed arches, twin belfry openings on their colonnettes, string courses and friezes round the turrets,
# roofs of slate laid in courses. The church on the flat top of the Michaelishuegel, its grassy slopes
# falling away to the rim, a gravel path down to the south door, groups of lime trees and shrubs on the
# slopes, visitors. The camera looks at the south side and the west end.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P hildesheim-st-michael.py -- hildesheim-st-michael-1024.png 1024 hildesheim-st-michael.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import scenery

setup(base=False)
PL = Plan(0.033, origin=(0.0, 0.0))
S = PL.S
OX = 3.5                                          # the church's plan shifted east, so its long length sits centred
HILL = 4.0                                        # the hill's top over the town (metres)


def X(x):
    return x + OX


# ------------------------------------------------------------------ the plan, in metres (x east, y north)
RECTS = [(-14, -9.5, 14, 9.5), (-24, -18, -14, 18), (14, -18, 24, 18), (-34, -6, -24, 6), (24, -5, 28, 5),
         (-44, -9.5, -34, 9.5), (28, -4.5, 33, 4.5), (-22, -23, -16, -17), (-22, 17, -16, 23), (16, -23, 22, -17), (16, 17, 22, 23)]
PATHS = [[(X(0.0), -44.0), (X(0.0), -10.5)], [(X(-30.0), -26.0), (X(0.0), -25.0), (X(30.0), -26.0)]]


def base(x, y):
    """The Michaelishuegel: a low hill, its top flat under the church, its slopes falling to the town's level short of
    the rim (tile units in and out)."""
    e = math.hypot(x / S / 44.0, y / S / 29.0) + 0.05 * scenery._nz(x * 1.1, y * 1.1, 4.4)
    rim = 1.0 - sst(PLINTH_R - 0.17, PLINTH_R - 0.03, math.hypot(x, y))
    return HILL * S * (1.0 - sst(0.92, 1.28, e)) * rim + 0.002 * scenery._nz(x * 2.0, y * 2.0, 1.3)


def seg_d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def near_church(Xm, Ym, m):
    return any(X(x0) - m < Xm < X(x1) + m and y0 - m < Ym < y1 + m for x0, y0, x1, y1 in RECTS)


def path_d(Xm, Ym):
    return min(seg_d(Xm, Ym, *a, *b) for p in PATHS for a, b in zip(p, p[1:]))


class Site:
    """The church's ground: a gravel strip at its foot and the gravel paths, fading into the grass short of the rim;
    nothing grows there."""
    order = 0

    def __init__(self, land_):
        self.gravel = land_.mat(material('hiGravel', '#cfc4a8', 0.95, vary='#bfb396', vary_scale=1.0 / S, bump=0.4, bump_scale=1.0 / (0.08 * S)))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        Xm, Ym = x / S, y / S
        if near_church(Xm, Ym, 1.4):
            return self.gravel
        if path_d(Xm, Ym) < 1.6 + 0.15 * math.sin(0.4 * Xm + 0.7 * Ym) and math.hypot(Xm, Ym) < 38.0 + 2.5 * scenery._nz(x * 0.4, y * 0.4, 6.6):
            return self.gravel
        return None

    def clear(self, x, y, r):
        Xm, Ym, R = x / S, y / S, r / S
        return not near_church(Xm, Ym, R + 2.5) and path_d(Xm, Ym) > R + 2.5

    def dress(self):
        """Nothing to lay: the gravel is its colour."""


land = Land(base=base, grass=('#6d9a42', '#78a44a'))
land.add(Site(land))
land.build()


def gz(x, y):
    """The ground's height in metres at (x, y) metres."""
    return land.z(x * S, y * S) / S


FLOOR = max(gz(X(x0) + (x1 - x0) * i / 4, y0 + (y1 - y0) * j / 4) for x0, y0, x1, y1 in RECTS for i in range(5) for j in range(5)) + 0.05
CB = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ materials
WALL = cavity(ashlar('hiAshlar', '#d3b98e', '#8f7a5a', '#c2a679', 1.1, 0.45, S), 0.02, 0.45)
TRIM = cavity(material('hiTrim', '#e0cda6', 0.75, vary='#d3bf96', vary_scale=1.0 / S, bump=0.2, bump_scale=1.0 / (0.1 * S)), 0.02, 0.5)
REVEAL = material('hiReveal', '#a68d66', 0.85, vary='#977f5c', vary_scale=1.0 / S)
SLATE = cavity(material('hiSlate', '#4d5662', 0.62, vary='#3f4752', vary_scale=1.0 / (0.9 * S), bump=0.45, bump_scale=1.0 / (0.3 * S)), 0.02, 0.5)
SHADE = material('hiShade', '#2c2a28', 0.95)
GLASS = material('hiGlass', '#353a42', 0.3)
DOOR = material('hiDoor', '#5a3b26', 0.7, vary='#4b311f', vary_scale=1.0 / (0.3 * S))
ROLES = {'wall': WALL, 'trim': TRIM, 'reveal': REVEAL, 'recess': REVEAL, 'roof': SLATE, 'shade': SHADE, 'dark': SHADE, 'glass': GLASS, 'door': DOOR}


def outline(x0, y0, x1, y1):
    return [(X(x0), y0), (X(x1), y0), (X(x1), y1), (X(x0), y1)]


def rect(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def block(x0, y0, x1, y1, h, plinth=True):
    K.box('wall', X(x0), y0, X(x1), y1, -0.8, h)
    if plinth:
        K.plinth('trim', outline(x0, y0, x1, y1), h=0.9, out=0.3)
    K.cornice('trim', outline(x0, y0, x1, y1), h, out=0.45, h=0.7)


def arched(x, y, z, w, h, nx, ny):
    """A round-arched window set back in its reveal: the dressed arch round it standing out, the reveal's shadowed
    stone, the glass deepest in, and its sill."""
    K.relief('trim', x, y, nx, ny, -0.15, 0.34, [(u, z - 0.3 + v) for u, v in K.arch_band(w + 0.9, h + 0.75, w + 0.3, h + 0.45, 'round')])
    K.relief('reveal', x, y, nx, ny, -0.15, 0.2, [(u, z - 0.3 + v) for u, v in K.arch_band(w + 0.3, h + 0.45, w, h + 0.3, 'round')])
    K.relief('reveal', x, y, nx, ny, -0.15, 0.2, rect(-(w + 0.3) / 2, z - 0.3, (w + 0.3) / 2, z))
    K.opening('glass', x, y, z, w, h, nx, ny, 'round', 0.1)
    K.relief('trim', x, y, nx, ny, -0.1, 0.4, rect(-(w + 1.1) / 2, z - 0.55, (w + 1.1) / 2, z - 0.3))


def lesene(x, y, nx, ny, z0, z1, w=0.75):
    """A pilaster strip up a wall."""
    K.relief('trim', x, y, nx, ny, -0.15, 0.2, rect(-w / 2, z0, w / 2, z1))


def coursed_lean(y0, z0, y1, z1, courses, lip, t):
    """A lean-to roof's end profile as (across, z) points, from its eaves at (y0, z0) up to the wall at (y1, z1),
    stepped in courses of slate, t thick."""
    pts = [(y0, z0 - t), (y0, z0)]
    for i in range(courses):
        t0, t1 = i / courses, (i + 1) / courses
        pts.append((y0 + (y1 - y0) * t0, z0 + (z1 - z0) * t0 + lip))
        pts.append((y0 + (y1 - y0) * t1, z0 + (z1 - z0) * t1))
    return pts + [(y1, z1 - t)]


CONE = []


def cone_roof(name, x, y, z, r, h, courses=10):
    """A turret's cone roof in courses of slate, each course's foot standing proud, a ball on its point."""
    prof = [(r * S, 0.0)]
    for i in range(1, courses + 1):
        t = i / courses
        rr = r * (1.0 - t) + 0.02
        prof.append((rr * S, h * t * S))
        if i < courses:
            prof.append(((rr + 0.16) * S, h * t * S))
    prof.append((0.0, h * S))
    lathe(name, SLATE, prof, PL.p(x, y, z), segs=40)
    CONE.append((PL.p(x, y, z + h + 0.3), 0.35 * S, 1.0))


def pyramid_roof(name, x, y, z, half, h, courses=12):
    """A tower's pyramid roof square on the tower, in courses of slate, each course's foot standing proud."""
    R = half * math.sqrt(2.0)
    prof = [(R * S, 0.0)]
    for i in range(1, courses + 1):
        t = i / courses
        rr = R * (1.0 - t) + 0.02
        prof.append((rr * S, h * t * S))
        if i < courses:
            prof.append(((rr + 0.22) * S, h * t * S))
    prof.append((0.0, h * S))
    lathe(name, SLATE, prof, (0.0, 0.0, 0.0), segs=4, matrix=Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))
    CONE.append((PL.p(x, y, z + h + 0.4), 0.4 * S, 1.0))


def round_frieze(cx, cy, r, z, m, h=0.7):
    """m little arches in relief hanging under z round a turret."""
    w = 2 * math.pi * r / m
    for k in range(m):
        a = 2 * math.pi * (k + 0.5) / m
        c, s_ = math.cos(a), math.sin(a)
        K.relief('trim', cx + r * c, cy + r * s_, c, s_, -0.1, 0.16, [(u, z - h + zz) for u, zz in K.arch_band(w, h, w - 0.3, h - 0.15, 'round')])
        K.opening('reveal', cx + r * c, cy + r * s_, z - h, w - 0.3, h - 0.15, c, s_, 'round', 0.1)


# ------------------------------------------------------------------ the nave and aisles
block(-14, -4.5, 14, 4.5, 17.0, plinth=False)
K.prism_x('roof', X(-14), X(14), coursed_profile(-5.2, 5.2, 16.8, 0.0, 24.2, 14, lip=0.14))
for s in (-1.0, 1.0):
    y0, y1 = sorted((s * 4.5, s * 9.5))
    block(-14, y0, 14, y1, 8.0)
    K.prism_x('roof', X(-14), X(14), coursed_lean(s * 10.1, 7.8, s * 4.5, 11.7, 6, 0.12, 0.4))
    for x in (-11.0, -6.5, -2.0, 2.5, 7.0, 11.5):     # the clerestory
        arched(X(x), s * 4.5, 12.9, 1.1, 2.4, 0.0, s)
    for x in (-11.0, -7.0, -3.5, 3.5, 7.0, 11.0):     # the aisle
        arched(X(x), s * 9.5, 3.4, 1.0, 2.2, 0.0, s)
K.arch_frieze(X(-14), -4.5, X(14), -4.5, 16.3, 24, 0.7, 'trim', 'reveal')
K.arch_frieze(X(-14), -9.5, X(14), -9.5, 7.3, 24, 0.7, 'trim', 'reveal')
for x in (-13.6, -8.75, -4.25, 0.25, 4.75, 9.25, 13.6):
    lesene(X(x), -4.5, 0.0, -1.0, 12.2, 15.6)
for x in (-13.3, -9.0, -5.25, 5.25, 9.0, 13.3):
    lesene(X(x), -9.5, 0.0, -1.0, 0.9, 6.6)
K.portal(X(0.0), -9.5, 0.0, 1.8, 3.4, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='reveal', door='door')   # the south door
K.box('trim', X(-2.2), -11.0, X(2.2), -9.5, -0.8, 0.25)

# ------------------------------------------------------------------ the transepts, their crossing towers and stair turrets
for k, ((xa, xb), (top, rise)) in enumerate(zip(((-24, -14), (14, 24)), ((31.0, 8.5), (29.5, 7.5)))):
    xc = (xa + xb) / 2
    block(xa, -18, xb, 18, 17.0)
    K.prism_y('wall', -18, 18, [(X(xa), 16.95), (X(xb), 16.95), (X(xc), 23.8)])
    K.prism_y('roof', -17.7, 17.7, coursed_profile(X(xa) - 0.7, X(xb) + 0.7, 16.8, X(xc), 24.2, 14, lip=0.14))
    K.arch_frieze(X(xa), 18.0, X(xa), -18.0, 16.3, 30, 0.7, 'trim', 'reveal')            # down its west side
    K.arch_frieze(X(xa), -18.0, X(xb), -18.0, 16.3, 8, 0.7, 'trim', 'reveal')            # along its south gable's foot
    for y in (-17.6, -11.5, 11.5, 17.6):
        lesene(X(xa), y, -1.0, 0.0, 0.9, 15.6)
    for x in (xa + 0.4, xb - 0.4):
        lesene(X(x), -18.0, 0.0, -1.0, 0.9, 15.6)
    block(xa, -5, xb, 5, top, plinth=False)       # the crossing tower, the west one the taller
    pyramid_roof(f'hiTowerRoof{k}', X(xc), 0.0, top - 0.1, 5.6, rise)
    K.arch_frieze(X(xa), -5.0, X(xb), -5.0, top - 0.7, 8, 0.7, 'trim', 'reveal')
    K.arch_frieze(X(xa), 5.0, X(xa), -5.0, top - 0.7, 8, 0.7, 'trim', 'reveal')
    for u in (-4.6, 4.6):
        lesene(X(xc + u), -5.0, 0.0, -1.0, 23.0, top - 1.4)
        lesene(X(xa), u, -1.0, 0.0, 23.0, top - 1.4)
    for nx, ny, cx, cy in ((0.0, -1.0, xc, -5.0), (-1.0, 0.0, xa, 0.0), (0.0, 1.0, xc, 5.0), (1.0, 0.0, xb, 0.0)):
        for d in (-1.15, 1.15):                   # twin round-arched belfry openings on every face, a colonnette between
            ox, oy = X(cx) - ny * d, cy + nx * d
            K.relief('trim', ox, oy, nx, ny, -0.15, 0.3, [(u, top - 5.6 + v) for u, v in K.arch_band(1.9, 3.6, 1.2, 3.1, 'round')])
            K.opening('shade', ox, oy, top - 5.6, 1.2, 3.1, nx, ny, 'round', 0.3)
        K.relief('trim', X(cx), cy, nx, ny, -0.15, 0.3, rect(-0.2, top - 5.6, 0.2, top - 3.4))
        K.relief('trim', X(cx), cy, nx, ny, -0.1, 0.25, rect(-3.2, top - 5.95, 3.2, top - 5.6))
    for j, s in enumerate((-1.0, 1.0)):           # the stair turrets at the transept's ends
        ty, cx = s * 20.0, X(xc)
        lathe(f'hiTurret{k}{j}', WALL, [(2.7 * S, -0.8 * S), (2.7 * S, 29.0 * S)], PL.p(cx, ty, 0.0), segs=48)
        lathe(f'hiTurretBand{k}{j}', TRIM, [(3.0 * S, 28.3 * S), (3.0 * S, 29.0 * S), (2.75 * S, 29.3 * S)], PL.p(cx, ty, 0.0), segs=48)
        for i, z in enumerate((0.9, 9.6, 19.2)):
            lathe(f'hiTurretCourse{k}{j}{i}', TRIM, [(2.92 * S, (z - 0.3) * S), (2.92 * S, z * S)], PL.p(cx, ty, 0.0), segs=48)
        round_frieze(cx, ty, 2.7, 28.3, 16)
        cone_roof(f'hiTurretRoof{k}{j}', cx, ty, 29.2, 3.1, 7.5)
        for z, a in ((4.0, -90.0), (10.0, -130.0), (16.0, -60.0), (22.0, -110.0), (10.0, -30.0), (22.0, 150.0)):
            ar = math.radians(a * -s)
            px, py = cx + 2.7 * math.cos(ar), ty + 2.7 * math.sin(ar)
            K.opening('trim', px, py, z - 0.2, 0.8, 1.8, math.cos(ar), math.sin(ar), 'round', 0.24)
            K.opening('shade', px, py, z, 0.45, 1.4, math.cos(ar), math.sin(ar), 'round', 0.3)
        for xw in (xa + 1.5, xb - 1.5):           # the gable's windows either side of the turret
            arched(X(xw), s * 18.0, 9.0, 1.1, 3.0, 0.0, s)
        for yw in (s * 9.0, s * 13.5):            # and down the transept's sides
            for xx, nx in ((xa, -1.0), (xb, 1.0)):
                arched(X(xx), yw, 9.0, 1.2, 3.2, nx, 0.0)
                arched(X(xx), yw, 2.8, 0.9, 1.9, nx, 0.0)

# ------------------------------------------------------------------ the west choir over its crypt, its apse in the ambulatory; the east choir
block(-34, -6, -24, 6, 15.0)
K.prism_x('wall', X(-34), X(-24), [(-6.0, 14.95), (6.0, 14.95), (0.0, 20.8)])
K.prism_x('roof', X(-33.7), X(-24), coursed_profile(-6.7, 6.7, 14.8, 0.0, 21.2, 10, lip=0.14))
K.arch_frieze(X(-34), -6.0, X(-24), -6.0, 14.3, 8, 0.7, 'trim', 'reveal')
lesene(X(-29.0), -6.0, 0.0, -1.0, 0.9, 13.6)
for x in (-31.5, -26.5):
    for s in (-1.0, 1.0):
        arched(X(x), s * 6.0, 8.5, 1.1, 2.8, 0.0, s)
K.apse(X(-34), 0.0, 5.6, 15.0, 4.0, 180.0, wall='wall', roof='roof', trim='trim', recess='reveal', bays=5, frieze=2, plinth=0.9)
for a in (-45.0, 0.0, 45.0):                      # the apse's windows, over the ambulatory's roof
    ar = math.radians(180.0 + a)
    arched(X(-34) + 5.6 * math.cos(ar), 5.6 * math.sin(ar), 10.3, 1.0, 2.5, math.cos(ar), math.sin(ar))
K.apse(X(-34), 0.0, 9.3, 6.8, 2.6, 180.0, wall='wall', roof='roof', trim='trim', recess='reveal', bays=7, frieze=2,
       windows=(-60.0, -20.0, 20.0, 60.0), window_w=1.0, window_h=1.8, plinth=0.9)
block(24, -5, 28, 5, 13.0)
K.prism_x('wall', X(24), X(28), [(-5.0, 12.95), (5.0, 12.95), (0.0, 17.8)])
K.prism_x('roof', X(24), X(27.7), coursed_profile(-5.6, 5.6, 12.8, 0.0, 18.2, 8, lip=0.14))
K.arch_frieze(X(24), -5.0, X(28), -5.0, 12.3, 3, 0.7, 'trim', 'reveal')
K.apse(X(28), 0.0, 4.2, 12.0, 3.2, 0.0, wall='wall', roof='roof', trim='trim', recess='reveal', bays=3, frieze=2, windows=(-40.0, 0.0, 40.0),
       window_w=1.0, window_h=2.6, plinth=0.9)

K.build(ROLES, 'hi')
blob_cloud('hiFinials', material('hiGilt', '#b8954a', 0.4, metallic=0.6), CONE, subdivisions=2)
M_ = Matrix.Translation(Vector((0.0, 0.0, FLOOR * S)))         # the whole church set on the hill's top
for ob in set(bpy.data.objects) - CB:
    ob.matrix_world = M_ @ ob.matrix_world


# ------------------------------------------------------------------ groups of lime trees and shrubs on the hill's slopes, grass, visitors
def avoid(x, y, r):
    return not land.clear(x, y, r)


def slopes(x, y):
    """The band of the hill's slopes."""
    e = math.hypot(x / S / 44.0, y / S / 29.0)
    return min(e - 0.95, 1.22 - e) * 8.0


for k, (x, y, r, cap) in enumerate(((-1.05, -0.95, 0.24, 16), (1.08, -0.88, 0.26, 18), (-1.05, 0.98, 0.28, 22), (1.0, 1.02, 0.3, 24))):
    wood(land, (x, y, r), kind='broadleaf', size=0.058, density=1.6, cap=cap, seed=3 + 2 * k, edge=0.1, gaps=0.15, avoid=avoid)
wood(land, slopes, kind='broadleaf', size=0.03, density=0.9, cap=40, seed=17, edge=0.3, gaps=0.6, colours=('#5d8a3c', '#6b9844', '#527a35'), avoid=avoid)
grass_drifts(land, None, size=0.026, density=1.5, cap=600, seed=23, avoid=avoid)
SPOTS = [(-1.5, -12.2), (1.2, -12.8), (0.6, -20.0), (-0.8, -27.0), (-14.0, -26.0), (12.0, -25.4), (-26.0, -26.4), (0.4, -33.0)]
K.people([(X(x), y, gz(X(x), y)) for x, y in SPOTS], PL.people_scale(1.5), seed=9710075)

render('hildesheim-st-michael')
