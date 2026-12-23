# The Assumption Monastery of Sviyazhsk, Russia, on its island hill in the Volga, in the high-quality look (hq.py,
# parts.py, scenery.py), laid out in metres and kept low, as a museum model: the white Assumption Cathedral in the
# middle, its pilastered walls with two tiers of arched windows, the four-pitched roof, the apse, the gallery on its
# west and the drum with its silver helmet dome and gilt Orthodox cross; the white Church of St Nicholas with its
# octagonal belfry under a green tent roof; the long range of monks' cells; the white wall round the monastery with
# its green coping and the holy gate; the path down the slope to a wooden landing stage and a boat on the river, lime
# clumps on the hill, the sandy shore, and people in the monastery's grounds.
# The ground is one piece with the base (ground_tile, through scenery.py's Land), its own surface wrapping over
# the rounded edge and down the side to the wooden band.
# Run: blender -b --factory-startup -P sviyazhsk-assumption-monastery.py -- sviyazhsk-assumption-monastery-1024.png 1024 sviyazhsk-assumption-monastery.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
import scenery as sc
import hq

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.04, origin=(0.0, 5.0))                  # the monastery's middle on the tile's middle
S = PL.S
LEVEL = -0.003                                      # the river's surface, tile units above G: level with the turf at the rim
ZW = LEVEL / S                                      # the same in metres
TOP = 9.0                                           # the island hill's top over the shore, metres
WATER_COLOUR = '#4d8aa0'


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def metres(x, y):
    """A tile point (x, y) in the plan's metres."""
    return x / S + PL.ox, y / S + PL.oy


def shore(x):
    """The waterline, its y at x, metres."""
    return -22.0 + 2.0 * math.sin(x / 10.0 + 0.6) + 0.04 * x


def wet(x, y):
    """Whether (x, y) metres lies on the river's side of the waterline."""
    return y - shore(x) < 0.5


def height(x, y):
    """The ground, metres: the island's hill with the monastery on its top, the beach and the river's bed; at the rim
    the land comes down to the turf top and the bed up to just under the water."""
    t = y - shore(x)
    if t > -0.25:
        z = ZW - 0.3 + 1.2 * smooth((t + 0.25) / 1.5) + TOP * smooth((t - 2.0) / 9.0) * smooth((40.0 - math.hypot(x * 0.95, y - 8.0)) / 12.0)
    else:
        z = ZW - 0.3 - 0.5 * smooth((-0.25 - t) / 0.4)
    d = PL.r(x, y)
    if z > 0.0:
        z *= smooth((PL.reach - 1.0 - d) / 8.0)
    if z < ZW - 0.1:
        z = ZW - 0.1 - (ZW - 0.1 - z) * smooth((PL.reach - 0.4 - d) / 3.0)
    return z


class River:
    """The Volga before the island: its bed, level water to the base's edge in a flat matte cut, the sand along the
    waterline."""
    order = 1

    def __init__(self, land_):
        self.i_side = land_.mat(material('svWaterSide', sc._shade(WATER_COLOUR, 0.85), 0.75))
        self.i_bed = land_.mat(material('svBed', '#8a8a70', 0.9, vary='#7f7f66', vary_scale=30.0))
        self.i_beach = land_.mat(material('svBeach', '#d8c9a0', 0.92, vary='#cdbd93', vary_scale=40.0, bump=0.25, bump_scale=420.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        X, Y = metres(x, y)
        if math.hypot(x, y) > sc.RIM_IN:
            if wet(X, Y):
                return self.i_side                      # the river's colour down the side only where it meets the rim
            return None
        if z < LEVEL + 0.002:
            return self.i_bed
        if Y - shore(X) < 3.2 + 0.5 * math.sin(X / 3.0):
            return self.i_beach                         # the beach: a strip along the waterline, by distance, not height
        return None

    def clear(self, x, y, r):
        X, Y = metres(x, y)
        R = r / S
        return min(height(X + i * R, Y + j * R) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))) > ZW + 1.0

    def dress(self):
        """The water, level from under the shore to the base's edge, and its section there down to the wood."""
        r_edge, nr, ns = PLINTH_R - 0.005, 200, 640
        bottom = -hq.TURF + 0.002
        mat = material('svWater', WATER_COLOUR, 0.1, vary=sc._shade(WATER_COLOUR, 1.1), vary_scale=7.0, bump=0.04, bump_scale=40.0, coat=0.5)
        cut = sc._water_cut('svWaterCut', WATER_COLOUR, LEVEL, bottom)
        V, F, idx, vid = [], [], [], {}

        def vert(i, j):
            key = (i, j % ns) if i else (0, 0)
            if key not in vid:
                r, a = r_edge * i / nr, 2 * math.pi * key[1] / ns
                vid[key] = len(V)
                V.append((r * math.cos(a), r * math.sin(a), G + LEVEL))
            return vid[key]
        edge = []
        for i in range(nr):
            r = r_edge * (i + 0.5) / nr
            for j in range(ns):
                a = 2 * math.pi * (j + 0.5) / ns
                if not wet(*metres(r * math.cos(a), r * math.sin(a))):
                    continue
                F.append((vert(0, 0), vert(1, j), vert(1, j + 1)) if i == 0 else (vert(i, j), vert(i + 1, j), vert(i + 1, j + 1), vert(i, j + 1)))
                idx.append(0)
                if i == nr - 1:
                    edge.append(j)
        for j in edge:
            a0, a1 = 2 * math.pi * j / ns, 2 * math.pi * (j + 1) / ns
            b0 = len(V)
            V += [(r_edge * math.cos(a0), r_edge * math.sin(a0), G + bottom), (r_edge * math.cos(a1), r_edge * math.sin(a1), G + bottom)]
            F.append((vert(nr, j), b0, b0 + 1, vert(nr, j + 1)))
            idx.append(1)
        sc._mesh('svRiver', V, F, [mat, cut], idx, smooth=False)


# ------------------------------------------------------------------ materials
WHITE = material('svWhite', '#f2efe8', 0.75, vary='#e9e5dc', vary_scale=60, bump=0.08, bump_scale=400)
TRIM = material('svTrim', '#e1dbcf', 0.7, vary='#d8d1c3', vary_scale=60)
ROOF = material('svRoof', '#3f7a5a', 0.45, vary='#386e51', vary_scale=150)
SILVER = material('svSilver', '#a7b0b4', 0.35, metallic=0.6)
DARK = material('svDark', '#2c2e33', 0.9)
RECESS = material('svRecess', '#d2cbbd', 0.85)
PATH = material('svPath', '#cbbf9f', 0.95, vary='#c0b493', vary_scale=40)
TIMBER = material('svTimber', '#7a5f44', 0.85, vary='#6e5540', vary_scale=60)
HULL = material('svHull', '#3f5f7a', 0.6)

# ------------------------------------------------------------------ the ground: the island hill and the river
land = Land(base=lambda x, y: height(*metres(x, y)) * S, grass=('#5f9440', '#54873a'), earth='#5c9140', cut='#5a8c3e')      # the steep banks in the grass's own tones
land.add(River(land))
land.build()
K = Kit(PL)


def gz(x, y):
    """The ground's height in metres under (x, y) metres."""
    return land.z(*PL.xy(x, y)) / S


def foot(x0, y0, x1, y1):
    """The lowest ground under a building's corners, metres."""
    return min(gz(x, y) for x in (x0, x1) for y in (y0, y1))


def cross(name, x, y, z, k):
    """A gilt Orthodox cross k metres tall standing at (x, y, z): its post, the two bars and the slanted foot bar."""
    bar(name + 'Post', M['gold'], PL.p(x, y, z), PL.p(x, y, z + k), 0.07 * k * S)
    bar(name + 'Bar', M['gold'], PL.p(x - 0.3 * k, y, z + 0.68 * k), PL.p(x + 0.3 * k, y, z + 0.68 * k), 0.06 * k * S)
    bar(name + 'Top', M['gold'], PL.p(x - 0.15 * k, y, z + 0.86 * k), PL.p(x + 0.15 * k, y, z + 0.86 * k), 0.05 * k * S)
    bar(name + 'Foot', M['gold'], PL.p(x - 0.2 * k, y, z + 0.3 * k), PL.p(x + 0.2 * k, y, z + 0.4 * k), 0.05 * k * S)


def onion(name, x, y, z, r, h, mat):
    """A small onion dome on its neck, r metres round and h high, its cross on top."""
    prof = [(0.0, 0.0), (r * 0.55, 0.0), (r * 0.55, 0.12 * h), (r * 0.95, 0.3 * h), (r, 0.45 * h), (r * 0.7, 0.68 * h), (r * 0.3, 0.86 * h),
            (r * 0.1, 0.96 * h), (0.0, h)]
    lathe(name, mat, [(a * S, b * S) for a, b in prof], PL.p(x, y, z), segs=24, smooth=True)
    cross(name + 'Cross', x, y, z + h - 0.1, max(1.2, h * 0.7))


# ------------------------------------------------------------------ the Assumption Cathedral: walls, windows, roof, apse, gallery, drum and dome
CX0, CY0, CX1, CY1 = -10.0, 2.0, 6.0, 18.0
CZ = foot(CX0, CY0, CX1, CY1)
CO = [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)]
K.box('white', CX0, CY0, CX1, CY1, CZ - 1.5, CZ + 13.0)
K.band('trim', CO, CZ - 1.0, CZ + 0.9, 0.3)
K.band('trim', CO, CZ + 12.3, CZ + 13.0, 0.45)
for (ax, ay), (bx, by) in zip(CO, CO[1:] + CO[:1]):
    K.pilasters(ax, ay, bx, by, 4, CZ + 0.9, CZ + 12.3, w=0.9, out=0.3, role='trim', capitals=True)
    nx, ny = (by - ay) / 16.0, (ax - bx) / 16.0
    for u in (1.0 / 6.0, 0.5, 5.0 / 6.0):
        x, y = ax + (bx - ax) * u, ay + (by - ay) * u
        K.window(x, y, CZ + 2.8, 1.0, 2.6, nx, ny, shape='round', frame='trim', glass='dark', sill=False, bars=False, depth=0.35)
        K.window(x, y, CZ + 8.2, 0.9, 2.3, nx, ny, shape='round', frame='trim', glass='dark', sill=False, bars=False, depth=0.35)
K.hip('roof', CX0, CY0, CX1, CY1, CZ + 13.0, 3.2, over=0.5)
lathe('svApse', WHITE, [(0.0, 0.0), (4.2 * S, 0.0), (4.2 * S, 11.0 * S), (0.0, 11.0 * S)], PL.p(CX1, (CY0 + CY1) / 2, CZ - 1.0), segs=32)
lathe('svApseRoof', ROOF, [(0.0, 0.0), (4.7 * S, 0.0), (0.0, 2.6 * S)], PL.p(CX1, (CY0 + CY1) / 2, CZ + 10.0), segs=32)
for a in (-50.0, 0.0, 50.0):
    nx, ny = math.cos(math.radians(a)), math.sin(math.radians(a))
    K.window(CX1 + 4.2 * nx, (CY0 + CY1) / 2 + 4.2 * ny, CZ + 4.0, 0.9, 2.4, nx, ny, shape='round', frame='trim', glass='dark', sill=False, bars=False,
             depth=0.35)
GO = [(-16.0, 3.0), (CX0, 3.0), (CX0, 17.0), (-16.0, 17.0)]
K.box('white', -16.0, 3.0, CX0, 17.0, CZ - 1.5, CZ + 6.5)
K.band('trim', GO, CZ + 6.0, CZ + 6.5, 0.3)
K.hip('roof', -16.0, 3.0, CX0 + 0.5, 17.0, CZ + 6.5, 2.0, over=0.4)
for y in (5.5, 8.5, 11.5, 14.5):
    K.opening('recess', -16.0, y, CZ + 1.0, 1.8, 3.4, -1.0, 0.0, 'round', 0.35)
K.portal(-13.0, 3.0, CZ, 2.0, 3.4, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='recess', door='door', step=0.35)
DX, DY = (CX0 + CX1) / 2, (CY0 + CY1) / 2
cylinder('svDrum', WHITE, 3.6 * S, 6.2 * S, PL.p(DX, DY, CZ + 14.4), segs=40)
cylinder('svDrumCornice', TRIM, 3.95 * S, 0.5 * S, PL.p(DX, DY, CZ + 20.3), segs=40)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    K.window(DX + 3.6 * math.cos(a), DY + 3.6 * math.sin(a), CZ + 16.4, 0.7, 2.2, math.cos(a), math.sin(a), shape='round', frame='trim', glass='dark',
             sill=False, bars=False, depth=0.3)
HELMET = [(0.0, 0.0), (3.9, 0.0), (4.5, 1.2), (4.6, 2.4), (4.1, 3.8), (2.8, 5.2), (1.2, 6.4), (0.35, 7.0), (0.0, 7.3)]
lathe('svDome', SILVER, [(a * S, b * S) for a, b in HELMET], PL.p(DX, DY, CZ + 20.7), segs=40, smooth=True)
cross('svDomeCross', DX, DY, CZ + 27.8, 3.4)

# ------------------------------------------------------------------ the Church of St Nicholas and its tent-roofed belfry
BX, BY = 9.0, -4.0
BZ = foot(BX - 3.0, BY - 3.0, BX + 3.0, BY + 3.0)
K.box('white', BX - 3.0, BY - 3.0, BX + 3.0, BY + 3.0, BZ - 1.5, BZ + 9.0)
BO = [(BX - 3.0, BY - 3.0), (BX + 3.0, BY - 3.0), (BX + 3.0, BY + 3.0), (BX - 3.0, BY + 3.0)]
K.band('trim', BO, BZ + 8.5, BZ + 9.2, 0.35)
K.portal(BX, BY - 3.0, BZ, 1.6, 2.8, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='recess', door='door', step=0.3)
K.window(BX, BY - 3.0, BZ + 5.0, 0.8, 1.8, 0.0, -1.0, shape='round', frame='trim', glass='dark', sill=False, bars=False, depth=0.3)
lathe('svBelfry', WHITE, [(0.0, 0.0), (3.25 * S, 0.0), (3.25 * S, 6.0 * S), (0.0, 6.0 * S)], PL.p(BX, BY, BZ + 9.0), segs=8)
lathe('svBelfryCornice', TRIM, [(0.0, 0.0), (3.6 * S, 0.0), (3.6 * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(BX, BY, BZ + 14.9), segs=8)
for k in range(8):
    a = 2 * math.pi * k / 8 + math.pi / 8
    r = 3.25 * math.cos(math.pi / 8)
    K.opening('dark', BX + r * math.cos(a), BY + r * math.sin(a), BZ + 10.3, 1.2, 3.2, math.cos(a), math.sin(a), 'round', 0.4)
K.spire(BX, BY, BZ + 15.3, 3.4, 10.5, ROOF, sides=8, finial='ball', finial_mat=ROOF, name='svTent')
onion('svTentOnion', BX, BY, BZ + 25.4, 0.8, 1.8, ROOF)
NX0, NY0, NX1, NY1 = BX + 3.0, -8.0, 19.5, 0.0
NZ = foot(NX0, NY0, NX1, NY1)
K.box('white', NX0, NY0, NX1, NY1, NZ - 1.5, NZ + 8.0)
K.band('trim', [(NX0, NY0), (NX1, NY0), (NX1, NY1), (NX0, NY1)], NZ + 7.5, NZ + 8.0, 0.35)
K.hip('roof', NX0, NY0, NX1, NY1, NZ + 8.0, 2.6, over=0.4)
for x in (14.0, 16.5):
    K.window(x, NY0, NZ + 3.0, 0.9, 2.2, 0.0, -1.0, shape='round', frame='trim', glass='dark', sill=False, bars=False, depth=0.3)
cylinder('svNicDrum', WHITE, 1.3 * S, 2.4 * S, PL.p((NX0 + NX1) / 2, (NY0 + NY1) / 2, NZ + 9.6), segs=24)
onion('svNicOnion', (NX0 + NX1) / 2, (NY0 + NY1) / 2, NZ + 12.0, 1.6, 3.2, ROOF)

# ------------------------------------------------------------------ the monks' cells
MX0, MY0, MX1, MY1 = -20.0, 19.5, -5.0, 25.0
MZ = foot(MX0, MY0, MX1, MY1)
K.box('white', MX0, MY0, MX1, MY1, MZ - 1.5, MZ + 7.5)
K.band('trim', [(MX0, MY0), (MX1, MY0), (MX1, MY1), (MX0, MY1)], MZ + 3.6, MZ + 3.9, 0.15)
K.prism_x('roof', MX0 - 0.4, MX1 + 0.4, coursed_profile(MY0 - 0.6, MY1 + 0.6, MZ + 7.4, (MY0 + MY1) / 2, MZ + 9.8, 7, lip=0.1))
for k in range(6):
    x = MX0 + (MX1 - MX0) * (k + 0.5) / 6
    for z in (1.2, 4.8):
        K.window(x, MY0, MZ + z, 0.9, 1.6, 0.0, -1.0, shape='rect', frame='trim', glass='dark', sill=True, bars=False, depth=0.3)

# ------------------------------------------------------------------ the monastery's wall and holy gate
WX0, WY0, WX1, WY1 = -22.0, -11.0, 21.5, 27.0
GX = -2.0


def wall_run(ax, ay, bx, by):
    """The wall from (ax, ay) to (bx, by): one slab, its top a straight line over the ground from end to end and its
    green coping along it, its footing below the lowest ground, broken only by the holy gate."""
    spans = [(ax, ay, bx, by)]
    if ay == by and min(ax, bx) < GX < max(ax, bx):
        spans = [(min(ax, bx), ay, GX - 4.0, by), (GX + 4.0, ay, max(ax, bx), by)]
    for xa, ya, xb, yb in spans:
        length = math.hypot(xb - xa, yb - ya)
        dx, dy = (xb - xa) / length, (yb - ya) / length
        n = max(2, int(length / 1.5))
        za, zb = gz(xa, ya), gz(xb, yb)
        ground = [gz(xa + dx * length * k / n, ya + dy * length * k / n) for k in range(n + 1)]
        lift = max(gr - (za + (zb - za) * k / n) for k, gr in enumerate(ground))
        lo = min(ground) - 1.5
        ta, tb = za + lift + 3.4, zb + lift + 3.4
        K.relief('white', xa, ya, dy, -dx, -0.5, 0.5, [(-0.5, lo), (length + 0.5, lo), (length + 0.5, tb), (-0.5, ta)])
        K.relief('roof', xa, ya, dy, -dx, -0.65, 0.65, [(-0.65, ta - 0.05), (length + 0.65, tb - 0.05), (length + 0.65, tb + 0.35), (-0.65, ta + 0.35)])


wall_run(WX0, WY0, WX1, WY0)
wall_run(WX1, WY0, WX1, WY1)
wall_run(WX1, WY1, WX0, WY1)
wall_run(WX0, WY1, WX0, WY0)
GZ = foot(GX - 4.0, WY0 - 1.5, GX + 4.0, WY0 + 1.5)
K.box('white', GX - 4.0, WY0 - 1.5, GX + 4.0, WY0 + 1.5, GZ - 1.5, GZ + 7.0)
K.band('trim', [(GX - 4.0, WY0 - 1.5), (GX + 4.0, WY0 - 1.5), (GX + 4.0, WY0 + 1.5), (GX - 4.0, WY0 + 1.5)], GZ + 6.5, GZ + 7.0, 0.3)
K.portal(GX, WY0 - 1.5, GZ, 2.4, 3.6, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='recess', door='dark', step=0.35)
K.hip('roof', GX - 4.0, WY0 - 1.5, GX + 4.0, WY0 + 1.5, GZ + 7.0, 1.8, over=0.4)
onion('svGateOnion', GX, WY0, GZ + 8.4, 1.0, 2.2, ROOF)
K.box('path', GX - 1.3, WY0 + 1.5, GX + 1.3, CY0, GZ - 0.2, GZ + 0.12)

# ------------------------------------------------------------------ the path down the slope, the landing stage and a boat on the river
PX = 13.0
PY0 = shore(PX) + 2.0
PATH_PTS = [(GX, WY0 - 1.5), (-11.0, -14.5), (3.0, -17.5), (PX - 0.5, PY0 + 0.5)]
for (ax, ay), (bx, by) in zip(PATH_PTS, PATH_PTS[1:]):
    n = max(1, int(math.hypot(bx - ax, by - ay) / 1.2))
    for k in range(n):
        x, y = ax + (bx - ax) * (k + 0.5) / n, ay + (by - ay) * (k + 0.5) / n
        K.turned_box('path', x, y, math.hypot(bx - ax, by - ay) / n + 0.3, 2.2, gz(x, y) - 0.4, gz(x, y) + 0.12, math.atan2(by - ay, bx - ax))
for k in range(3):
    y = PY0 - 2.5 * k
    for x in (PX - 1.1, PX + 1.1):
        K.box('timber', x - 0.15, y - 0.15, x + 0.15, y + 0.15, ZW - 1.2, ZW + 1.0)
K.box('timber', PX - 1.4, PY0 - 6.5, PX + 1.4, PY0 + 0.5, ZW + 0.9, ZW + 1.15)
K.boat(PX - 4.5, PY0 - 5.0, 0.2, length=6.5, hull='hull', cabin='white')
K.build({'white': WHITE, 'trim': TRIM, 'roof': ROOF, 'dark': DARK, 'recess': RECESS, 'door': M['door'], 'glass': M['glass'], 'path': PATH,
         'timber': TIMBER, 'hull': HULL}, 'sv')

# ------------------------------------------------------------------ lime clumps on the slopes and in the grounds, and the grass
BUILT = [(-17.0, 1.0, 11.0, 19.0), (5.5, -8.5, 20.0, 0.5), (MX0 - 0.5, MY0 - 0.5, MX1 + 0.5, MY1 + 0.5), (GX - 4.5, WY0 - 2.0, GX + 4.5, CY0),
         (PX - 8.5, PY0 - 8.5, PX + 2.0, PY0 + 1.0)]


def outside(x, y, bx0, by0, bx1, by1):
    """How far tile point (x, y) is outside a rectangle given in metres, tile units."""
    X, Y = metres(x, y)
    return max(bx0 - X, X - bx1, by0 - Y, Y - by1) * S


def walls(x, y):
    """How far tile point (x, y) is from the monastery's wall, tile units."""
    return abs(outside(x, y, WX0, WY0, WX1, WY1))


def path_gap(x, y):
    """How far tile point (x, y) is from the edge of the path down to the landing stage, tile units."""
    X, Y = metres(x, y)
    best = 1e9
    for (ax, ay), (bx, by) in zip(PATH_PTS, PATH_PTS[1:]):
        t = max(0.0, min(1.0, ((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
        best = min(best, math.hypot(X - ax - t * (bx - ax), Y - ay - t * (by - ay)))
    return (best - 1.8) * S


def open_ground(x, y):
    """Above 0 on dry open ground, clear of the buildings, the wall, the path and the landing stage."""
    X, Y = metres(x, y)
    return min([(PL.reach * S - 0.01 - math.hypot(x, y)) / 0.02, (Y - shore(X) - 4.0) * S / 0.02, (walls(x, y) - 1.2 * S) / 0.02,
                path_gap(x, y) / 0.02] + [outside(x, y, *b) / 0.02 for b in BUILT])


def slopes(x, y):
    """Above 0 on the hill's slopes outside the monastery's wall."""
    return min(open_ground(x, y), outside(x, y, WX0 - 2.0, WY0 - 2.0, WX1 + 2.0, WY1 + 2.0) / 0.02)


def clump(cx, cy, r, area):
    """A mask: inside the circle of r metres round (cx, cy) metres, and inside `area`."""
    return lambda x, y: min(1.0 - math.hypot(metres(x, y)[0] - cx, metres(x, y)[1] - cy) / r, area(x, y))


for k, (cx, cy, r) in enumerate(((-28.0, 4.0, 6.0), (-25.0, 22.0, 6.0), (27.0, 3.0, 6.0), (26.0, 20.0, 6.0), (-6.0, 34.0, 6.0), (12.0, 33.0, 5.5),
                                 (-24.0, -13.5, 5.0), (-14.0, -18.5, 4.0), (10.0, -13.5, 4.0), (23.0, -14.0, 5.0),
                                 (-30.0, -5.0, 5.0), (31.0, -4.0, 5.0), (-20.0, -16.5, 3.5), (17.0, -17.0, 3.5), (-32.0, 13.0, 4.5), (32.0, 12.0, 4.5))):
    wood(land, clump(cx, cy, r, slopes), kind='broadleaf', size=0.065, density=3.0, cap=12, gaps=0.02, edge=0.02, seed=80 + k,
         colours=('#4a7634', '#55803a', '#5e8a3e'))
for k, (cx, cy, r) in enumerate(((-18.5, -5.0, 3.0), (17.0, 12.0, 4.0), (13.0, 21.5, 3.5))):
    wood(land, clump(cx, cy, r, open_ground), kind='broadleaf', size=0.055, density=2.6, cap=5, gaps=0.02, edge=0.02, seed=95 + k,
         colours=('#4a7634', '#55803a', '#3f6b2e'))
grass_drifts(land, open_ground, size=0.03, cap=3400, seed=61, density=14.0, colours=('#57893a', '#629640', '#4d7d33'))
grass_drifts(land, lambda x, y: min(open_ground(x, y), (math.hypot(x, y) - 1.3) / 0.03), size=0.018, cap=1200, seed=63, density=25.0,
             colours=('#57893a', '#629640', '#4d7d33'))                 # short tufts out to the rim

# ------------------------------------------------------------------ people in the monastery's grounds and on the path
SPOTS = [(-4.0, -5.0), (0.5, -2.0), (-8.0, -1.0), (12.0, 4.0), (-14.0, 21.0), (4.0, 22.0), (-6.0, -13.5), (5.0, -18.0), (PX, PY0 - 3.0)]
K.people([(x, y, gz(x, y) + 0.12 if y > shore(x) + 2.0 else ZW + 1.15) for x, y in SPOTS], PL.people_scale(1.5), seed=1551)
R_TURN = Matrix.Rotation(math.radians(-24.0), 4, 'Z')   # the cathedral's front and the holy gate to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world
render('sviyazhsk-assumption-monastery')
