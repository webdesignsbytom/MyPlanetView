# The old town of Caceres in the high-quality look (hq.py, parts.py, scenery.py): the walled town on its hill,
# its wall of rammed earth and stone running across the tile with square towers, crenellated, storks nesting on
# their tops. On the wall over the Plaza Mayor the Bujaco tower and beside it the Arco de la Estrella, the gate
# its steps climb through. Within, packed houses under faded tile roofs; the co-cathedral of Santa Maria, a
# granite hall church with its apse and its tower's stone spire; the palace towers: the Torre de las Ciguenas,
# the round tower of the Carvajal palace, the Golfines; at the back the white twin towers of San Francisco
# Javier. Below the wall the Plaza Mayor, arcaded houses down its sides, visitors. Drawn closer than they stand.
# Run: blender -b --factory-startup -P caceres.py -- caceres-1024.png 1024 caceres.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN
from mathutils import noise as mnoise

setup(base=False)
S = 0.0186
PK = Plan(S)
TH = math.radians(-8.0)
CT, ST = math.cos(TH), math.sin(TH)
OX, OY = 0.0, 0.0
LIFT = 4.0                                    # the town's hill above the plaza, metres
WALL = [(-66.0, -10.0), (-40.0, -17.0), (-14.0, -24.0), (18.0, -22.0), (44.0, -14.0), (66.0, -2.0)]
GATE = (2.0, -23.25)
PLAZA = (-28.0, 30.0, -46.0)                  # u from, u to, front edge v (the wall is its back)
ARC_L = (-38.0, -28.0, -46.0, -25.0)
ARC_R = (29.0, 40.0, -47.0, -25.0)
MONUMENTS = [(-30.0, 38.0, 14.0, 40.0),       # Santa Maria and its tower
             (-30.0, 30.0, 3.0, 14.0),        # the square before it
             (-60.0, -36.0, 4.0, 19.0),       # the Ciguenas palace and tower
             (36.0, 66.0, 8.0, 25.0),         # the Carvajal palace and round tower
             (-40.0, -14.0, -14.0, 2.0),      # the Golfines
             (-38.0, -10.0, 38.0, 64.0),      # San Francisco Javier and its square
             (-12.0, 16.0, -20.0, 3.0)]       # inside the gate


def to_tile(u, v):
    return (OX + (u * CT - v * ST) * S, OY + (u * ST + v * CT) * S)


def to_local(x, y):
    u, v = (x - OX) / S, (y - OY) / S
    return (u * CT + v * ST, -u * ST + v * CT)


def in_rect(u, v, r, m=0.0):
    return r[0] - m < u < r[1] + m and r[2] - m < v < r[3] + m


def seg_d(u, v, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((u - a[0]) * dx + (v - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(u - a[0] - t * dx, v - a[1] - t * dy)


def wall_v(u):
    if u <= WALL[0][0]:
        return WALL[0][1]
    for (a, b), (c, d) in zip(WALL, WALL[1:]):
        if u <= c:
            return b + (d - b) * (u - a) / (c - a)
    return WALL[-1][1]


def wall_d(u, v):
    return min(seg_d(u, v, a, b) for a, b in zip(WALL, WALL[1:]))


def in_town(u, v, x, y):
    return v > wall_v(u) - 1.0 and math.hypot(x, y) < 1.25 + 0.03 * mnoise.noise(Vector((x * 4.0, y * 4.0, 2.2)))


def in_plaza(u, v, x, y):
    front = PLAZA[2] + 2.0 * mnoise.noise(Vector((x * 5.0, y * 5.0, 4.4)))
    return PLAZA[0] < u < PLAZA[1] and front < v < wall_v(u) - 1.0


def on_path(u, v):
    """The lane out of the plaza's front, narrowing to nothing before the rim."""
    if v > PLAZA[2] + 1.0 or v < -66.0:
        return False
    return abs(u - 0.15 * (v + 46.0)) < 2.4 * (v + 66.0) / 20.0


class Site:
    """The town's hill (its step hidden in the wall), its cobbled lanes, the plaza's flags, the lane out."""
    order = 0

    def __init__(self, land):
        self.cobble = land.mat(ashlar('ccCobble', '#b9ac95', '#9e927d', '#c3b69f', 0.5, 0.35, S))
        self.slabs = land.mat(ashlar('ccSlabs', '#b6aa93', '#998e79', '#bfb39c', 1.4, 1.0, S))

    def shape(self, x, y, z):
        u, v = to_local(x, y)
        return z + LIFT * S * sst(-1.4, 1.4, v - wall_v(u)) * (1.0 - sst(1.22, 1.44, math.hypot(x, y)))

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        u, v = to_local(x, y)
        if in_town(u, v, x, y):
            return self.cobble
        if in_plaza(u, v, x, y) or on_path(u, v):
            return self.slabs
        return None

    def clear(self, x, y, r):
        u, v = to_local(x, y)
        m = r / S + 1.0
        if in_town(u, v, x, y) or in_plaza(u, v, x, y) or on_path(u, v) or wall_d(u, v) < 6.0 + m:
            return False
        return not (in_rect(u, v, ARC_L, 2.0 + m) or in_rect(u, v, ARC_R, 2.0 + m))

    def dress(self):
        pass


land = Land(grass=('#7c9a4a', '#91a958'), earth='#8a7152')
site = land.add(Site(land))
land.build(rings=340, segs=1080)

# ------------------------------------------------------------------ materials
GRANITE = ashlar('ccGranite', '#c4b496', '#a6977b', '#cdbea0', 0.9, 0.45, S)
TAPIA = ashlar('ccTapia', '#c8ad88', '#ab9270', '#d0b692', 2.2, 0.9, S)
WHITE = cavity(material('ccWhite', '#ece5d6', 0.85, vary='#e1d9c8', vary_scale=1.0 / (2.0 * S), bump=0.15, bump_scale=1.0 / (0.25 * S)), 0.02, 0.6)
OCHRE = cavity(material('ccOchre', '#dbc49e', 0.85, vary='#d0b890', vary_scale=1.0 / (2.0 * S), bump=0.15, bump_scale=1.0 / (0.25 * S)), 0.02, 0.6)
TILE = material('ccTile', '#93604c', 0.75, vary='#84563f', vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.2 * S))
TILE2 = material('ccTile2', '#8d6452', 0.75, vary='#7f5a49', vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.2 * S))
NEST = material('ccNest', '#5e4c3b', 0.95, vary='#4f3f31', vary_scale=1.0 / (0.3 * S), bump=0.8, bump_scale=1.0 / (0.08 * S))
STORK = material('ccStork', '#f3f1ec', 0.6)
SHADE = material('ccShade', '#2b2724', 0.95)
MATS = {'granite': GRANITE, 'tapia': TAPIA, 'white': WHITE, 'ochre': OCHRE, 'tile': TILE, 'tile2': TILE2, 'nest': NEST,
        'stork': STORK, 'shade': SHADE, 'dark': SHADE, 'trim': GRANITE, 'glass': SHADE}


def lathe_m(name, mat, prof, cx, cy, segs=8, rot=22.5, smooth=False):
    base = PK.p(cx, cy, 0.0)
    m = Matrix.Translation(base) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Translation(-base)
    lathe(name, mat, [(r * S, z * S) for r, z in prof], base, segs=segs, matrix=m, smooth=smooth)


def pyramid(name, mat, cx, cy, z0, z1, R0, course, lip, segs=4, rot=45.0):
    """A stone spire laid in courses, each course's foot a lip proud of the one above."""
    n = max(3, int(round((z1 - z0) / course)))
    prof = []
    for j in range(n):
        za, zb = z0 + (z1 - z0) * j / n, z0 + (z1 - z0) * (j + 1) / n
        prof += [(R0 * (1.0 - j / n) + lip, za), (R0 * (1.0 - (j + 1) / n) + 0.02, zb)]
    prof.append((0.0, z1))
    lathe_m(name, mat, prof, cx, cy, segs=segs, rot=rot)


def nest(K, x, y, z):
    """A stork's nest of sticks on a tower's top, the stork standing in it."""
    K.blob('nest', x, y, z + 0.4, 1.35, 0.45)
    K.blob('stork', x + 0.2, y, z + 1.2, 0.42, 1.5)


def crenel(K, x0, y0, x1, y1, z, role, nests=()):
    """A parapet ring round a rectangle's top at z, square merlons on it, gaps between; nests on corners."""
    t = 0.7
    for a0, b0, a1, b1 in ((x0, y0, x1, y0 + t), (x0, y1 - t, x1, y1), (x0, y0, x0 + t, y1), (x1 - t, y0, x1, y1)):   # a ring, never a lid
        K.box(role, a0, b0, a1, b1, z, z + 1.0)
    for (ax, ay), (bx, by) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        L = math.hypot(bx - ax, by - ay)
        n = max(2, int(round(L / 2.0)))
        for i in range(n + 1):
            if 0 < i < n and i % 2:
                continue
            px, py = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
            K.box(role, px - 0.45, py - 0.45, px + 0.45, py + 0.45, z + 1.0, z + 2.1)
    for cx, cy in nests:
        nest(K, cx, cy, z + 2.1)


def place(build, u, v, a=0.0, r=0.0, z=None):
    """Builds a piece round its own origin, turns it by a in the scene's frame and sets it at (u, v) on the
    lowest ground under its footprint (radius r metres), or at z."""
    before = set(bpy.data.objects)
    build()
    x, y = to_tile(u, v)
    zz = land.ground(x, y, r * S) if z is None else z
    mw = Matrix.Translation((x, y, zz)) @ Matrix.Rotation(TH + a, 4, 'Z')
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = mw @ ob.matrix_world


def plaza_z(u, v):
    return land.z(*to_tile(u, v - 4.0))


# ------------------------------------------------------------------ the wall, its towers, the Bujaco and the gate
HW = LIFT + 8.0


def wall_seg(L, skip=None):
    def build():
        K = Kit(PK)
        K.box('tapia', 0.0, -2.0, L, 2.0, -1.5, HW)
        K.box('tapia', 0.0, 1.4, L, 2.0, HW, HW + 0.9)                  # the low parapet within
        n = max(2, int(L / 2.0))
        for i in range(n):
            x = (i + 0.5) * L / n
            if skip and skip[0] < x < skip[1]:
                continue
            K.box('tapia', x - 0.5, -2.0, x + 0.5, -1.3, HW, HW + 1.3)   # merlons on the field side
        K.build(MATS, 'ccWall')
    return build


def sq_tower(w, h, role='tapia', nests=1, slits=True):
    def build():
        K = Kit(PK)
        K.box(role, -w / 2, -w / 2, w / 2, w / 2, -1.5, h)
        if slits:
            for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0)):
                for z in (h * 0.45, h * 0.75):
                    K.opening('shade', nx * w / 2, ny * w / 2, z, 0.5, 1.4, nx, ny, 'rect', 0.3)
        spots = [(w / 2 - 0.6, w / 2 - 0.6), (-w / 2 + 0.6, w / 2 - 0.6)][:nests]
        crenel(K, -w / 2 - 0.3, -w / 2 - 0.3, w / 2 + 0.3, w / 2 + 0.3, h, role, spots)
        K.build(MATS, 'ccTower')
    return build


def bujaco():
    K = Kit(PK)
    w, h = 10.0, LIFT + 24.0
    K.box('granite', -w / 2, -w / 2, w / 2, w / 2, -1.5, h)
    K.box('granite', -w / 2 - 0.3, -w / 2 - 0.3, w / 2 + 0.3, w / 2 + 0.3, h - 9.0, h - 8.5)     # a string course
    K.box('granite', -2.0, -w / 2 - 1.6, 2.0, -w / 2, h - 7.0, h - 4.2)                        # the balcony on its corbels
    K.box('granite', -2.0, -w / 2 - 1.6, 2.0, -w / 2 - 1.3, h - 4.2, h - 3.4)
    K.opening('shade', 0.0, -w / 2, h - 4.2, 1.2, 2.2, 0.0, -1.0, 'round', 0.4)
    for nx, ny in ((-1.0, 0.0), (1.0, 0.0)):
        K.opening('shade', nx * w / 2, 0.0, h - 5.5, 0.9, 2.0, nx, ny, 'round', 0.3)
        K.opening('shade', nx * w / 2, 0.0, h * 0.45, 0.5, 1.4, nx, ny, 'rect', 0.3)
    crenel(K, -w / 2 - 0.3, -w / 2 - 0.3, w / 2 + 0.3, w / 2 + 0.3, h, 'granite', [(w / 2 - 0.6, w / 2 - 0.6), (-w / 2 + 0.6, -w / 2 + 0.6)])
    K.build(MATS, 'ccBujaco')


def gate():
    """The Arco de la Estrella: a granite front in the wall, its arch reached by steps from the plaza, a
    shrine and pinnacles over it."""
    K = Kit(PK)
    K.box('granite', -6.0, -3.0, 6.0, 2.0, -1.5, HW + 1.0)
    K.box('granite', -6.3, -3.3, 6.3, 2.3, HW + 1.0, HW + 1.6)
    K.opening('shade', 0.0, -3.0, LIFT - 0.2, 4.4, 6.8, 0.0, -1.0, 'round', 0.6)
    for k in range(8):                                                 # the steps up from the plaza
        K.box('granite', -2.8, -3.0 - 1.0 * (k + 1), 2.8, -3.0 - 1.0 * k, -1.0, LIFT - 0.2 - 0.5 * k)
    K.box('granite', -1.4, -3.4, 1.4, -2.2, HW + 1.6, HW + 4.2)          # the shrine of the Virgin of the Star
    K.prism_x('granite', -1.6, 1.6, [(-3.5, HW + 4.2), (-2.0, HW + 4.2), (-2.75, HW + 5.0)])
    K.opening('shade', 0.0, -3.4, HW + 2.0, 1.0, 1.7, 0.0, -1.0, 'round', 0.3)
    for x in (-5.4, -3.2, 3.2, 5.4):
        K.box('granite', x - 0.35, -3.0, x + 0.35, -2.3, HW + 1.6, HW + 2.6)
        K.blob('granite', x, -2.65, HW + 2.9, 0.45)
    K.build(MATS, 'ccGate')


# ------------------------------------------------------------------ Santa Maria
def santa_maria():
    K = Kit(PK)
    H = 16.0
    K.box('granite', -20.0, -10.0, 18.0, 10.0, -1.5, H)
    K.box('granite', -20.4, -10.4, 18.4, 10.4, H - 0.4, H + 0.3)
    for x in (-15.0, -7.5, 0.0, 7.5, 14.5):                            # buttresses, their tops stepped
        for y0, y1 in ((-11.8, -10.0), (10.0, 11.8)):
            K.box('granite', x - 0.8, y0, x + 0.8, y1, -1.5, H - 3.0)
            K.box('granite', x - 0.8, (y0 + y1) / 2 - 0.4 if y0 < 0 else y0, x + 0.8, y1 if y0 > 0 else (y0 + y1) / 2 + 0.4, H - 3.0, H - 1.0)
    for x in (-11.25, -3.75, 3.75, 11.0):
        K.window(x, -10.0, 6.5, 1.8, 5.5, 0.0, -1.0, 'round', frame='trim', glass='glass', sill=True, bars=False)
    K.opening('shade', -3.75, -10.0, 0.0, 3.0, 5.5, 0.0, -1.0, 'round', 0.8)            # the south portal
    K.box('granite', -6.0, -10.9, -1.5, -10.0, -1.5, 7.4)
    K.prism_x('tile', -20.3, 18.3, [(-10.8, H + 0.2), (10.8, H + 0.2), (0.0, H + 4.2)])
    K.apse(18.0, 0.0, 8.0, H - 1.0, 3.2, 0.0, wall='granite', roof='tile', trim='granite', recess='shade', sides=5, windows=(-36.0, 0.0, 36.0))
    # the tower at the west end, its belfry, balustrade and coursed stone spire
    x0, y0, x1, y1, T = -29.0, -10.0, -20.0, -1.0, 27.0
    K.box('granite', x0, y0, x1, y1, -1.5, T)
    K.box('granite', x0 - 0.3, y0 - 0.3, x1 + 0.3, y1 + 0.3, T - 0.4, T + 0.3)
    K.box('granite', x0 + 0.6, y0 + 0.6, x1 - 0.6, y1 - 0.6, T, T + 6.0)
    for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
        cx, cy = (x0 + x1) / 2 + nx * (x1 - x0 - 1.2) / 2, (y0 + y1) / 2 + ny * (y1 - y0 - 1.2) / 2
        K.opening('shade', cx, cy, T + 1.2, 2.2, 3.8, nx, ny, 'round', 0.5)
        K.opening('shade', (x0 + x1) / 2 + nx * (x1 - x0) / 2, (y0 + y1) / 2 + ny * (y1 - y0) / 2, 12.0, 0.8, 2.0, nx, ny, 'round', 0.3)
    K.box('granite', x0 + 0.3, y0 + 0.3, x1 - 0.3, y1 - 0.3, T + 6.0, T + 6.6)
    for px, py in ((x0 + 0.6, y0 + 0.6), (x1 - 0.6, y0 + 0.6), (x0 + 0.6, y1 - 0.6), (x1 - 0.6, y1 - 0.6)):
        K.box('granite', px - 0.4, py - 0.4, px + 0.4, py + 0.4, T + 6.6, T + 7.8)
        K.blob('granite', px, py, T + 8.1, 0.45)
    pyramid('ccSMSpire', GRANITE, (x0 + x1) / 2, (y0 + y1) / 2, T + 6.5, T + 15.0, 3.6, 1.4, 0.3)
    nest(K, x1 - 0.6, y1 - 0.6, T + 7.8)
    K.build(MATS, 'ccSantaMaria')


# ------------------------------------------------------------------ the palaces and their towers
def ciguenas():
    """The Palacio de las Ciguenas, its tall tower the one left crenellated, storks on it."""
    K = Kit(PK)
    K.box('granite', -16.0, -6.0, -3.0, 6.0, -1.5, 11.0)
    K.hip('tile2', -16.0, -6.0, -3.0, 6.0, 11.0, 2.8, over=0.5)
    for x in (-13.0, -9.0):
        for z in (2.5, 7.0):
            K.window(x, -6.0, z, 1.1, 1.9, 0.0, -1.0, 'rect', frame='trim', glass='glass', sill=True, bars=False)
    K.opening('shade', -6.0, -6.0, 0.0, 2.0, 3.6, 0.0, -1.0, 'round', 0.6)
    w, h = 7.0, 27.0
    K.box('granite', -w / 2, -w / 2, w / 2, w / 2, -1.5, h)
    for nx, ny in ((0.0, -1.0), (1.0, 0.0)):
        for z in (9.0, 16.0, 22.0):
            K.opening('shade', nx * w / 2, ny * w / 2, z, 0.8, 1.6, nx, ny, 'round', 0.3)
    for i in range(6):                                                # corbels under the parapet
        t = -w / 2 + 0.6 + i * (w - 1.2) / 5
        K.box('granite', t - 0.25, -w / 2 - 0.5, t + 0.25, -w / 2, h - 1.0, h)
        K.box('granite', w / 2, t - 0.25, w / 2 + 0.5, t + 0.25, h - 1.0, h)
    crenel(K, -w / 2 - 0.5, -w / 2 - 0.5, w / 2 + 0.5, w / 2 + 0.5, h, 'granite', [(w / 2 - 0.2, w / 2 - 0.2), (-w / 2 + 0.2, w / 2 - 0.2), (w / 2 - 0.2, -w / 2 + 0.2)])
    K.build(MATS, 'ccCiguenas')


def carvajal():
    """The Carvajal palace and its round tower."""
    K = Kit(PK)
    K.box('granite', 4.0, -7.0, 20.0, 7.0, -1.5, 11.0)
    K.hip('tile', 4.0, -7.0, 20.0, 7.0, 11.0, 3.0, over=0.5)
    for x in (8.0, 12.0, 16.0):
        for z in (2.5, 7.0):
            K.window(x, -7.0, z, 1.1, 1.9, 0.0, -1.0, 'rect', frame='trim', glass='glass', sill=True, bars=False)
    r, h = 4.6, 19.0
    lathe_m('ccCarvajal', GRANITE, [(r, -1.5), (r, h), (r + 0.5, h), (r + 0.5, h + 1.0), (0.0, h + 1.0)], 0.0, 0.0, segs=24, rot=0.0)
    for i in range(12):
        a = 2 * math.pi * i / 12
        K.turned_box('granite', (r + 0.15) * math.cos(a), (r + 0.15) * math.sin(a), 0.95, 0.7, h + 1.0, h + 2.1, a + math.pi / 2)
    for a in (-100.0, -150.0, -50.0):
        ar = math.radians(a)
        K.opening('shade', r * math.cos(ar), r * math.sin(ar), 10.0, 0.8, 1.6, math.cos(ar), math.sin(ar), 'round', 0.3)
    nest(K, -1.2, 1.2, h + 1.0)
    K.build(MATS, 'ccCarvajal')


def golfines():
    """The Golfines de Abajo: a granite front crenellated along its top, its tower at the corner."""
    K = Kit(PK)
    K.box('granite', -12.0, -5.0, 8.0, 5.0, -1.5, 12.0)
    K.hip('tile', -11.4, -4.4, 7.4, 4.4, 12.0, 2.2, over=0.0)
    crenel(K, -12.0, -5.0, 8.0, 5.0, 12.0, 'granite')
    K.opening('shade', -2.0, -5.0, 0.0, 2.4, 4.0, 0.0, -1.0, 'round', 0.6)
    for x in (-8.0, 4.0):
        K.window(x, -5.0, 6.5, 1.3, 2.2, 0.0, -1.0, 'round', frame='trim', glass='glass', sill=True, bars=False)
    K.box('granite', 8.0, -5.0, 14.0, 1.0, -1.5, 19.0)
    K.opening('shade', 11.0, -5.0, 14.0, 0.8, 1.6, 0.0, -1.0, 'round', 0.3)
    crenel(K, 7.7, -5.3, 14.3, 1.3, 19.0, 'granite', [(13.7, 0.7)])
    K.build(MATS, 'ccGolfines')


def san_francisco_javier():
    """The white baroque front of San Francisco Javier between its twin towers, stone spires on them."""
    K = Kit(PK)
    K.box('white', -5.0, -1.0, 5.0, 16.0, -1.5, 16.0)                   # the nave
    K.prism_y('tile', -1.0, 16.4, [(-5.6, 16.0), (5.6, 16.0), (0.0, 19.2)])
    K.box('white', -5.5, -2.0, 5.5, -1.0, -1.5, 20.0)                   # the front and its pediment
    K.prism_y('white', -2.0, -1.0, [(-5.5, 20.0), (5.5, 20.0), (0.0, 23.0)])
    K.box('granite', -5.8, -2.3, 5.8, -0.8, 19.6, 20.2)
    K.opening('shade', 0.0, -2.0, 0.0, 2.6, 5.0, 0.0, -1.0, 'round', 0.6)
    K.window(0.0, -2.0, 9.5, 1.6, 2.6, 0.0, -1.0, 'round', frame='trim', glass='glass', sill=True, bars=False)
    for tx in (-8.5, 8.5):
        K.box('white', tx - 3.0, -3.0, tx + 3.0, 3.0, -1.5, 22.0)
        K.box('granite', tx - 3.3, -3.3, tx + 3.3, 3.3, 21.6, 22.2)
        K.box('white', tx - 2.5, -2.5, tx + 2.5, 2.5, 22.2, 27.0)
        K.box('granite', tx - 2.8, -2.8, tx + 2.8, 2.8, 26.8, 27.4)
        for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
            K.opening('shade', tx + 2.5 * nx, 2.5 * ny, 23.0, 1.6, 2.8, nx, ny, 'round', 0.4)
            K.opening('shade', tx + 3.0 * nx, 3.0 * ny, 12.0, 0.9, 1.8, nx, ny, 'round', 0.3)
        pyramid(f'ccSFJSpire{int(tx)}', GRANITE, tx, 0.0, 27.3, 32.5, 3.4, 1.0, 0.25)
        K.blob('granite', tx, 0.0, 32.9, 0.5)
    nest(K, 8.5 + 2.2, 2.2, 27.4)
    K.build(MATS, 'ccSFJ')


# ------------------------------------------------------------------ houses
def house(w, d, h, wall, roof, seed, front=(0.0, -1.0)):
    def build():
        rng = random.Random(seed)
        K = Kit(PK)
        K.box(wall, -w / 2, -d / 2, w / 2, d / 2, -1.5, h)
        K.hip(roof, -w / 2, -d / 2, w / 2, d / 2, h, 0.24 * min(w, d), over=0.5)
        floors = max(1, int(h / 3.4))
        for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0)):
            L = w if nx == 0.0 else d
            n = max(1, int(L / 3.3))
            for i in range(n):
                t = -L / 2 + (i + 0.5) * L / n + rng.uniform(-0.3, 0.3)
                for f in range(floors):
                    if f == 0 and i == n // 2 and nx == 0.0:
                        K.opening('shade', t, -d / 2, 0.0, 1.3, 2.4, 0.0, -1.0, 'round', 0.3)
                        continue
                    x, y = (t, ny * d / 2) if nx == 0.0 else (nx * w / 2, t)
                    K.opening('shade', x, y, 0.9 + 3.4 * f, 0.8, 1.4, nx, ny, 'rect', 0.25)
        K.build(MATS, f'ccHouse{seed}')
    return build


def arcade_row(units, seed):
    """Houses along the plaza, an arcade down the ground floor, balconied windows above."""
    def build():
        rng = random.Random(seed)
        K = Kit(PK)
        x = 0.0
        for k, (L, h) in enumerate(units):
            wall = ('white', 'ochre', 'white')[k % 3]
            K.box(wall, x, 0.0, x + L, 9.0, -1.5, h)
            K.hip('tile' if k % 2 else 'tile2', x, 0.0, x + L, 9.0, h, 2.0, over=0.5)
            n = max(2, int(L / 3.4))
            for i in range(n):
                t = x + (i + 0.5) * L / n
                K.opening('shade', t, 0.0, 0.0, 2.3, 3.0, 0.0, -1.0, 'round', 1.6)
                for f in range(int((h - 4.0) / 3.2)):
                    K.window(t, 0.0, 4.6 + 3.2 * f, 0.9, 1.8, 0.0, -1.0, 'rect', frame='trim', glass='glass', sill=True, bars=False)
            x += L + rng.uniform(-0.2, 0.2)
        K.build(MATS, f'ccArcade{seed}')
    return build


# ------------------------------------------------------------------ placing it all
def z_out(u):
    return land.z(*to_tile(u, wall_v(u) - 4.0))


angles = [math.atan2(b[1] - a[1], b[0] - a[0]) for a, b in zip(WALL, WALL[1:])]
for k, (a, b) in enumerate(zip(WALL, WALL[1:])):
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    skip = (math.hypot(GATE[0] - a[0], GATE[1] - a[1]) - 6.5, math.hypot(GATE[0] - a[0], GATE[1] - a[1]) + 6.5) if k == 2 else None
    place(wall_seg(L, skip), a[0], a[1], angles[k], z=min(z_out(a[0]), z_out(b[0])))
for k, ((u, v), w, h, n) in enumerate(zip(WALL, (8.0, 8.0, 0.0, 7.0, 8.0, 8.0), (HW + 2.0, HW + 3.0, 0.0, HW + 2.0, HW + 3.0, HW + 2.0), (1, 1, 0, 0, 1, 1))):
    a = angles[min(k, len(angles) - 1)] if k in (0, len(WALL) - 1) else 0.5 * (angles[k - 1] + angles[k])
    if k == 2:
        place(bujaco, u, v, a, z=z_out(u))
    else:
        place(sq_tower(w, h, nests=n), u, v, a, z=z_out(u))
place(gate, GATE[0], GATE[1], angles[2], z=z_out(GATE[0]))

place(santa_maria, 6.0, 26.0, 0.0, r=24.0)
place(ciguenas, -40.0, 12.0, 0.0, r=10.0)
place(carvajal, 42.0, 16.0, 0.0, r=10.0)
place(golfines, -26.0, -6.0, 0.0, r=9.0)
place(san_francisco_javier, -24.0, 46.0, 0.0, r=12.0)
place(arcade_row([(10.0, 10.0), (10.0, 9.0)], 2), 30.0, -26.0, -math.pi / 2, r=10.0)
for k, (v, w, d, h, wall) in enumerate(((-30.0, 9.0, 8.5, 9.5, 'white'), (-39.5, 8.5, 9.0, 8.5, 'ochre'))):   # the plaza's west side
    place(house(w, d, h, wall, ('tile', 'tile2')[k], 80 + k), -33.0, v, 0.0, r=6.0)

rng = random.Random(9757828)
for j in range(-2, 9):
    for i in range(-8, 9):
        u = i * 10.5 + rng.uniform(-1.2, 1.2) + (5.0 if j % 2 else 0.0)
        v = j * 10.5 + rng.uniform(-1.2, 1.2)
        x, y = to_tile(u, v)
        if v < wall_v(u) + 7.5 or math.hypot(x, y) > 1.2 or any(in_rect(u, v, m, 4.5) for m in MONUMENTS):
            continue
        if mnoise.noise(Vector((u * 0.05, v * 0.05, 1.1))) < -0.62:     # a yard here and there
            continue
        w, d = rng.uniform(7.6, 9.4), rng.uniform(7.6, 9.4)
        wall = rng.choice(('white', 'white', 'ochre', 'granite'))
        place(house(w, d, rng.uniform(7.0, 11.0), wall, rng.choice(('tile', 'tile2')), 100 + len(MONUMENTS) * j + i),
              u, v, rng.uniform(-0.06, 0.06), r=6.0)


# ------------------------------------------------------------------ holm oaks in clumps, grass, visitors
def clumps(x, y):
    u, v = to_local(x, y)
    if in_town(u, v, x, y) or in_plaza(u, v, x, y) or on_path(u, v) or wall_d(u, v) < 8.0:
        return -1.0
    if in_rect(u, v, ARC_L, 4.0) or in_rect(u, v, ARC_R, 4.0) or (y < -0.85 and abs(x) < 0.6) or in_rect(u, v, (-62.0, -18.0, -80.0, -24.0)):
        return -1.0
    return (mnoise.noise(Vector((x * 1.2, y * 1.2, 3.3))) + 0.3) * 7.0


wood(land, clumps, kind='broadleaf', size=0.055, density=3.2, cap=360, seed=31, colours=('#56693a', '#617340', '#4b5e33'), gaps=0.05, edge=0.0)
grass_drifts(land, None, size=0.026, density=1.8, cap=900, seed=13, colours=('#76924a', '#8ca355', '#6c8843'))
grass_drifts(land, None, size=0.02, density=1.6, cap=600, seed=37, colours=('#869f52', '#9aae5e', '#7a9548'))

KP = Kit(PK)
spots = []
for u, v in ((-15.0, -35.0), (-13.5, -36.5), (12.0, -34.0), (22.0, -41.0), (-4.0, -42.0), (-22.0, -30.0),
             (-6.0, 8.0), (14.0, 6.0), (20.0, 10.0), (-24.0, 41.0)):
    x, y = to_tile(u, v)
    spots.append((x / S, y / S, land.z(x, y) / S))
KP.people(spots, PK.people_scale(1.5), seed=9757828)
KP.build({'dark': SHADE}, 'ccPeople')

render('caceres')
