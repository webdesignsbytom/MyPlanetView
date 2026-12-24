# Chichén Itzá (El Castillo, the Temple of Kukulcán) in the high-quality look (hq.py, parts.py, scenery.py), laid out
# in metres: the pyramid's nine terraces, each a sloping talud under a tablero of recessed panels framed in relief and a
# projecting string course; the four stairways of 91 real steps between their coped balustrades, the north one ending
# at its foot in the open-jawed, plumed serpent heads of Kukulcán; the temple on top on its base moulding, the north
# entrance divided by two serpent columns (heads at their feet, rattles under the lintel), single doorways on the other
# sides, wooden lintels over every doorway, the medial moulding, the frieze of framed panels with their masks, the
# stepped cornice and the roof crest. Limestone in weathered blocks. The Great Plaza's lawn, the white sacbe running
# north from the stairs, groups of low, broad-crowned Yucatán trees round it, and visitors.
# Run: blender -b --factory-startup -P chichen-itza.py -- chichen-itza-1024.png 1024 chichen-itza.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
S = 0.033
OX, OY = 0.0, -1.5                                                     # the tile's middle, in the plan's metres
PL = Plan(S, (OX, OY))
K = Kit(PL)
rng = random.Random(1100)
FACES = ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0))            # north (towards the camera), east, south, west

# ------------------------------------------------------------------ materials
LIME = cavity(ashlar('ciLime', '#cfc6ae', '#b9af96', '#c3b9a0', 1.4, 0.55, S), 0.02, 0.6)
STONE = cavity(material('ciStone', '#d0c7af', 0.88, vary='#c1b79e', vary_scale=1.0 / (2.5 * S), bump=0.35, bump_scale=1.0 / (0.06 * S)), 0.02, 0.6)
RUBBLE = rubble('ciRubble', '#c2b79d', '#958b75', 0.55, 0.35, S)
PANEL = cavity(material('ciPanel', '#a79b83', 0.9, vary='#9a8f78', vary_scale=1.0 / (1.0 * S), bump=0.35, bump_scale=1.0 / (0.05 * S)), 0.02, 0.6)
CARVED = cavity(material('ciCarved', '#cbc0a5', 0.85, vary='#b7ac92', vary_scale=1.0 / (0.3 * S), bump=0.5, bump_scale=1.0 / (0.04 * S)), 0.02, 0.55)
LINTEL = material('ciLintel', '#735540', 0.8, vary='#644835', vary_scale=1.0 / (0.3 * S), bump=0.4, bump_scale=1.0 / (0.04 * S))
SHADE = material('ciShade', '#6c6354', 0.9)
RISER = cavity(material('ciRiser', '#ada28a', 0.9, vary='#a09580', vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.05 * S)), 0.02, 0.6)
MATS = {'rubble': RUBBLE, 'lime': LIME, 'stone': STONE, 'riser': RISER, 'panel': PANEL, 'carved': CARVED, 'lintel': LINTEL, 'shade': SHADE}


def N(x, y, z=0.0):
    return mnoise.noise(Vector((x, y, z)))


def to_m(x, y):
    """A tile point in the plan's metres."""
    return x / S + OX, y / S + OY


def fpt(nx, ny, d, u):
    """The point d out from the pyramid's middle along the face normal (nx, ny), and u along the face."""
    return (nx * d - ny * u, ny * d + nx * u)


def sq(a):
    return [(-a, -a), (a, -a), (a, a), (-a, a)]


# ------------------------------------------------------------------ the pyramid's measures
B, NT, HT = 27.6, 9, 24.0                     # the half-width at the foot, the terraces, the platform's height
TH = HT / NT                                  # each terrace's height
A8 = 9.95
STEP = (B - A8) / (NT - 1)                    # how far each terrace stands in from the one below
SW, BW = 4.2, 1.1                             # the stairs' half-width, the balustrades' width
NSTEP = 91
RISE = (HT - 0.02) / NSTEP
RUN = 0.264
D_TOP = 9.8                                   # the platform's edge
D_FOOT = D_TOP + NSTEP * RUN                  # the stairs' foot, out from the middle
D_IN = 9.0
TW, WALL = 6.6, 1.2                           # the temple's half-width, its walls' thickness
TZ = HT

# ------------------------------------------------------------------ the ground: the plaza's lawn and the sacbe
SAC_HW, SAC_H = 3.3, 0.25
SAC_Y0 = -(D_FOOT - 0.3)
SAC_END = OY - (PL.reach - 3.5)


def sacbe(X, Y):
    """The sacbe's height above the lawn (metres): level on top, its sides and its far end battered."""
    side = 1.0 - sst(SAC_HW, SAC_HW + 0.5, abs(X))
    along = sst(SAC_END, SAC_END + 1.2, Y) * (1.0 - sst(SAC_Y0, SAC_Y0 + 0.4, Y))
    return SAC_H * side * along


def near_pyramid(X, Y, m):
    """True within m metres of the pyramid, its stairways or the serpent heads."""
    if max(abs(X), abs(Y)) < B + 1.0 + m:
        return True
    for nx, ny in FACES:
        d, u = X * nx + Y * ny, -X * ny + Y * nx
        reach = D_FOOT + (4.4 if ny < 0 else 1.2)
        if 0.0 < d < reach + m and abs(u) < SW + BW + 1.0 + m:
            return True
    return False


class Sacbe:
    """The white causeway running north from the foot of the north stairs, raised a little over the lawn."""
    order = 2

    def __init__(self, land):
        self.white = land.mat(material('ciSacbe', '#ddd5c1', 0.95, vary='#cec5b0', vary_scale=1.0 / (0.6 * S), bump=0.5, bump_scale=1.0 / (0.05 * S)))

    def shape(self, x, y, z):
        return z + S * sacbe(*to_m(x, y))

    def pick(self, z, nzv, x, y):
        if sacbe(*to_m(x, y)) > 0.012:
            return self.white
        return None

    def clear(self, x, y, r):
        X, Y = to_m(x, y)
        m = r / S
        return not (abs(X) < SAC_HW + 1.5 + m and Y < SAC_Y0 + 1.0) and not near_pyramid(X, Y, m)

    def dress(self):
        pass


land = Land(base=lambda x, y: S * 0.04 * N(x * 2.6, y * 2.6, 1.7), grass=('#7d9b49', '#87a452'), earth='#8a7458')
land.add(Sacbe(land))
land.build(rings=320, segs=960)


# ------------------------------------------------------------------ helpers
def frustum(role, rings):
    """A solid through square rings of (half-width, z) about the middle."""
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(sx * a, sy * a, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for a, z in rings]
    for r0, r1 in zip(vs, vs[1:]):
        for k in range(4):
            bm.faces.new((r0[k], r0[(k + 1) % 4], r1[(k + 1) % 4], r1[k]))
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[-1])


def cone(role, x, y, zc, r_low, r_high, h):
    bmesh.ops.create_cone(K.bm(role), cap_ends=True, cap_tris=False, segments=6, radius1=r_low * S, radius2=r_high * S, depth=h * S,
                          matrix=Matrix.Translation(PL.p(x, y, zc)))


def piece(role, nx, ny, d0, d1, u0, u1, z0, z1):
    """A block on face (nx, ny): d0 to d1 out from the middle, u0 to u1 along the face."""
    K.solid(role, [fpt(nx, ny, d0, u0), fpt(nx, ny, d1, u0), fpt(nx, ny, d1, u1), fpt(nx, ny, d0, u1)], z0, z1)


# ------------------------------------------------------------------ the nine terraces: talud, tablero of framed panels, string course
for k in range(NT):
    a, z = B - STEP * k, TH * k
    t, p = a - 0.25, a - 0.43                 # the tablero's frame, its panels' backs
    frustum('lime', [(a, -0.4 if k == 0 else z - 0.05), (a, z), (a - 0.3, z + 0.78)])         # the sloping talud
    K.box('panel', -p, -p, p, p, z + 0.72, z + 2.38)                                            # the panels' backs
    K.box('stone', -p, -p, p, p, z + 2.36, z + TH)                                             # the terrace's top, the walk
    K.band('lime', sq(p), z + 0.74, z + 0.94, 0.18)                                            # the frame's rails
    K.band('lime', sq(p), z + 2.12, z + 2.38, 0.18)
    K.band('lime', sq(p), z + 2.36, z + 2.52, 0.24)                                            # the string course, stepping out
    K.band('lime', sq(p), z + 2.5, z + TH, 0.28)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box('lime', sx * (p - 0.4), sy * (p - 0.4), sx * (t + 0.03), sy * (t + 0.03), z + 0.74, z + 2.38)
    L0 = SW + BW - 0.1
    n = max(1, round((p - 0.4 - L0) / 2.9))
    for nx, ny in FACES:
        for side in (-1.0, 1.0):
            for j in range(n):
                u = side * (L0 + (p - 0.4 - L0) * j / n)
                K.relief('lime', nx * p, ny * p, nx, ny, -0.05, 0.16, [(u - 0.22, z + 0.9), (u + 0.22, z + 0.9), (u + 0.22, z + 2.16), (u - 0.22, z + 2.16)])

# ------------------------------------------------------------------ the four stairways: 91 steps between coped balustrades
for nx, ny in FACES:
    for j in range(NSTEP):
        d0, zt = D_FOOT - RUN * j, RISE * (j + 1)
        K.relief('riser', 0.0, 0.0, nx, ny, D_IN, d0, [(-SW, -0.4), (SW, -0.4), (SW, zt - 0.03), (-SW, zt - 0.03)])
        K.relief('stone', 0.0, 0.0, nx, ny, d0 - RUN - 0.02, d0 + 0.03, [(-SW, zt - 0.07), (SW, zt - 0.07), (SW, zt), (-SW, zt)])   # the tread, its nosing
    for e in (-1.0, 1.0):
        u = e * (SW - 0.05 + BW / 2)
        x, y = -ny * u, nx * u
        K.side_prism('lime', x, y, nx, ny, BW, [(D_IN, -0.4), (D_FOOT + 0.6, -0.4), (D_FOOT + 0.6, 1.0), (D_FOOT + 0.1, 1.0), (D_TOP, HT + 0.9), (D_IN, HT + 0.9)])
        slope = (HT - 0.1) / (D_FOOT + 0.1 - D_TOP)
        top_a, top_b = 1.0, 1.0 + slope * (D_FOOT + 0.1 - D_TOP - 0.15)
        K.side_prism('stone', x, y, nx, ny, BW + 0.14, [(D_FOOT + 0.1, top_a - 0.06), (D_FOOT + 0.1, top_a + 0.16), (D_TOP + 0.15, top_b + 0.16), (D_TOP + 0.15, top_b - 0.06)])


# ------------------------------------------------------------------ the feathered serpent heads at the foot of the north stairs
def serpent_head(u, nx, ny, d0, k=1.3):
    """A feathered serpent's head on the ground at a balustrade's foot, k times life size: the skull and upper jaw,
    the lower jaw dropped open on the dark mouth, fangs, the tongue out, cheeks, brows, eyes, the curled nose and
    the plumes laid back over its head."""
    x, y = -ny * u, nx * u

    def P(pts):
        return [(d0 + k * d, k * z) for d, z in pts]

    def at(d, a):
        return fpt(nx, ny, d0 + k * d, u + k * a)
    K.side_prism('carved', x, y, nx, ny, 1.2 * k, P([(0.0, 0.5), (1.6, 0.55), (2.55, 0.6), (2.75, 0.8), (2.7, 1.05), (2.35, 1.35), (1.8, 1.55), (1.0, 1.72), (0.0, 1.85)]))
    K.side_prism('carved', x, y, nx, ny, 1.1 * k, P([(0.0, -0.08), (2.55, -0.08), (2.62, 0.08), (2.5, 0.2), (0.6, 0.42), (0.0, 0.46)]))
    K.side_prism('shade', x, y, nx, ny, 1.02 * k, P([(0.2, 0.3), (2.25, 0.12), (2.3, 0.72), (0.2, 0.72)]))
    K.side_prism('carved', x, y, nx, ny, 0.3 * k, P([(1.8, 0.2), (3.05, 0.04), (3.05, 0.12), (1.8, 0.3)]))
    K.side_prism('carved', x, y, nx, ny, 1.36 * k, P([(1.0, 1.52), (2.05, 1.38), (2.1, 1.6), (1.0, 1.8)]))
    for a in (-0.38, 0.38):
        cone('carved', *at(2.4, a), 0.47 * k, 0.0, 0.08 * k, 0.32 * k)
    for a in (-0.2, 0.2):
        cone('carved', *at(2.3, a), 0.3 * k, 0.07 * k, 0.0, 0.26 * k)
    for a in (-1.0, 1.0):
        K.blob('carved', *at(1.45, a * 0.56), 1.32 * k, 0.2 * k, 1.0)
        K.blob('shade', *at(1.5, a * 0.7), 1.32 * k, 0.09 * k, 1.0)
        K.blob('carved', *at(1.9, a * 0.5), 0.95 * k, 0.28 * k, 1.3)
        K.blob('carved', *at(2.55, a * 0.25), 1.12 * k, 0.13 * k, 1.0)
    K.blob('carved', *at(2.4, 0.0), 1.22 * k, 0.24 * k, 1.3)
    for i in range(4):
        K.side_prism('carved', x, y, nx, ny, (1.32 - 0.12 * i) * k, P([(-0.15 + 0.3 * i, 1.6), (0.25 + 0.3 * i, 1.6), (0.05 + 0.26 * i, 2.35 - 0.12 * i), (-0.3 + 0.26 * i, 2.25 - 0.12 * i)]))


for e in (-1.0, 1.0):
    serpent_head(e * (SW - 0.05 + BW / 2), 0.0, -1.0, D_FOOT + 0.3)
    K.box('rubble', e * (SAC_HW + 0.05), SAC_END + 1.2, e * (SAC_HW + 0.45), SAC_Y0 - 0.28, -0.4, SAC_H + 0.08)     # the sacbe's kerb walls

# ------------------------------------------------------------------ the temple on top
K.band('lime', sq(TW), TZ - 0.2, TZ + 0.5, 0.3)                                                 # its base moulding
K.box('stone', -TW - 0.1, -TW - 0.1, TW + 0.1, TW + 0.1, TZ - 0.2, TZ + 0.48)                    # its floor
DOOR_H = 2.5
DZ = TZ + 0.5 + DOOR_H
for nx, ny in FACES:
    doors = [(-2.7, 2.7)] if ny < 0 else [(-1.1, 1.1)]
    full = TW if ny else TW - WALL                                   # the north and south walls run the full width
    us = [-full] + [v for d in doors for v in d] + [full]
    for u0, u1 in zip(us[::2], us[1::2]):
        piece('lime', nx, ny, TW - WALL, TW, u0, u1, TZ + 0.3, TZ + 5.65)
    for u0, u1 in doors:
        piece('lime', nx, ny, TW - WALL, TW, u0, u1, DZ, TZ + 5.65)
        piece('lintel', nx, ny, TW - WALL - 0.05, TW + 0.1, u0 - 0.3, u1 + 0.3, DZ - 0.02, DZ + 0.35)

# the serpent columns dividing the north entrance: heads on the floor, jaws out; rattles bent out under the lintel
for u in (-0.95, 0.95):
    piece('carved', 0.0, -1.0, TW - 0.95, TW - 0.25, u - 0.35, u + 0.35, TZ + 0.45, DZ)
    for zz in (TZ + 1.4, TZ + 1.9, TZ + 2.4):
        piece('carved', 0.0, -1.0, TW - 0.99, TW - 0.21, u - 0.39, u + 0.39, zz, zz + 0.09)
    x, y = u, 0.0
    K.side_prism('carved', x, y, 0.0, -1.0, 0.78, [(TW - 0.5, TZ + 0.45), (TW + 0.3, TZ + 0.45), (TW + 0.3, TZ - 0.05), (TW + 0.85, TZ - 0.05),
                                                  (TW + 0.9, TZ + 0.35), (TW + 0.5, TZ + 0.85), (TW - 0.5, TZ + 1.05)])
    K.side_prism('shade', x, y, 0.0, -1.0, 0.5, [(TW + 0.3, TZ + 0.18), (TW + 0.72, TZ + 0.16), (TW + 0.74, TZ + 0.4), (TW + 0.3, TZ + 0.5)])
    for a in (-0.4, 0.4):
        K.blob('carved', u + a, -(TW + 0.35), TZ + 0.78, 0.12, 1.0)
    K.side_prism('carved', x, y, 0.0, -1.0, 0.7, [(TW - 0.6, DZ - 0.45), (TW + 0.42, DZ - 0.3), (TW + 0.5, DZ + 0.15), (TW - 0.6, DZ)])
    for i in range(3):
        K.blob('carved', u, -(TW + 0.1 + 0.14 * i), DZ - 0.36 + 0.04 * i, 0.15, 1.2)

# the medial moulding, the frieze of framed panels and masks, the stepped cornice, the roof and its crest
K.band('lime', sq(TW), TZ + 3.33, TZ + 3.48, 0.12)
K.band('lime', sq(TW), TZ + 3.46, TZ + 3.74, 0.3)
K.band('lime', sq(TW), TZ + 3.72, TZ + 3.88, 0.12)
K.band('lime', sq(TW), TZ + 3.9, TZ + 4.08, 0.14)
K.band('lime', sq(TW), TZ + 5.38, TZ + 5.6, 0.14)
for sx in (-1, 1):
    for sy in (-1, 1):
        K.box('lime', sx * (TW - 0.45), sy * (TW - 0.45), sx * (TW + 0.15), sy * (TW + 0.15), TZ + 4.0, TZ + 5.5)
PANELS = 5
for nx, ny in FACES:
    fx, fy = nx * TW, ny * TW
    span = 2 * (TW - 0.45) / PANELS
    for j in range(1, PANELS):
        u = -(TW - 0.45) + span * j
        K.relief('lime', fx, fy, nx, ny, -0.05, 0.12, [(u - 0.2, TZ + 4.04), (u + 0.2, TZ + 4.04), (u + 0.2, TZ + 5.42), (u - 0.2, TZ + 5.42)])
    for j in range(PANELS):
        uc = -(TW - 0.45) + span * (j + 0.5)
        K.relief('carved', fx, fy, nx, ny, -0.05, 0.22, [(uc - 0.62, TZ + 4.3), (uc + 0.62, TZ + 4.3), (uc + 0.62, TZ + 5.18), (uc - 0.62, TZ + 5.18)])
        K.relief('carved', fx, fy, nx, ny, -0.05, 0.44, [(uc - 0.14, TZ + 4.38), (uc + 0.14, TZ + 4.38), (uc + 0.17, TZ + 4.95), (uc - 0.17, TZ + 4.95)])
        for e in (-1.0, 1.0):
            K.relief('carved', fx, fy, nx, ny, -0.05, 0.32, [(uc + e * 0.3 - 0.13, TZ + 4.85), (uc + e * 0.3 + 0.13, TZ + 4.85), (uc + e * 0.3 + 0.13, TZ + 5.05), (uc + e * 0.3 - 0.13, TZ + 5.05)])
            K.relief('carved', fx, fy, nx, ny, -0.05, 0.3, [(uc + e * 0.62, TZ + 4.4), (uc + e * 0.8, TZ + 4.4), (uc + e * 0.8, TZ + 5.0), (uc + e * 0.62, TZ + 5.0)])
K.cornice('lime', sq(TW), TZ + 6.3, out=0.7, h=0.7)
K.box('stone', -TW - 0.1, -TW - 0.1, TW + 0.1, TW + 0.1, TZ + 5.62, TZ + 6.25)
CREST = sq(TW + 0.2)
for (ax, ay), (bx, by) in zip(CREST, CREST[1:] + CREST[:1]):
    length = math.hypot(bx - ax, by - ay)
    ang = math.atan2(by - ay, bx - ax)
    m = max(1, int(length / 1.25))
    for k in range(m):
        f = (k + 0.5) / m
        cx, cy = ax + (bx - ax) * f, ay + (by - ay) * f
        K.turned_box('lime', cx, cy, 0.62, 0.45, TZ + 6.2, TZ + 6.75, ang)
        K.turned_box('lime', cx, cy, 0.36, 0.32, TZ + 6.73, TZ + 7.15, ang)

K.build(MATS, name='ci')


# ------------------------------------------------------------------ the trees: low, broad-crowned groups round the plaza
def groves(groups):
    pts = [(*PL.xy(X, Y), r * S) for X, Y, r in groups]

    def mask(x, y):
        return max(1.0 - math.hypot(x - cx, y - cy) / r for cx, cy, r in pts) + 0.25 * N(x * 2.4, y * 2.4, 6.6)
    return mask


def keep_clear(x, y, r):
    X, Y = to_m(x, y)
    m = r / S
    return near_pyramid(X, Y, m + 0.4) or (Y < -20.0 and X < 6.0 and X > -36.0)


YUC = ('#4f6d2d', '#5c7b35', '#405d26')
wood(land, groves([(36.0, 19.0, 7.0), (19.0, 37.0, 7.0), (-34.0, 25.0, 6.0), (-22.0, 37.0, 5.5), (37.0, -12.0, 6.0), (31.0, -31.0, 4.5), (0.0, 41.0, 5.0),
                   (-38.0, 13.0, 5.0), (-11.0, 40.0, 5.0), (11.0, 40.0, 5.0), (39.0, 7.0, 5.0), (39.0, -22.0, 4.5), (24.0, -38.5, 3.5), (-39.0, -15.0, 3.5)]),
     kind='broadleaf', size=0.075, density=1.6, cap=130, seed=1101, colours=YUC, gaps=0.05, edge=0.15, avoid=keep_clear)

# ------------------------------------------------------------------ visitors on the plaza and the sacbe
SPOTS = [(1.0, -39.0, SAC_H), (-1.6, -41.0, SAC_H), (2.2, -36.0, SAC_H), (-7.0, -35.5), (7.5, -35.0), (-9.5, -38.0), (-13.0, -34.5), (10.0, -38.5),
         (14.0, -35.5), (-19.0, -33.0), (-24.0, -35.0), (-30.0, -30.5), (-37.0, -9.0), (-38.5, -2.5), (-36.0, 7.0), (16.0, -37.0)]
K.people(SPOTS, PL.people_scale(1.5), seed=1102)

render('chichen-itza')
