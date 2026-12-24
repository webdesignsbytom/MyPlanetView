# The Vega Archipelago (Vegaøyan), Nordland, Norway, in the high-quality look (hq.py, parts.py, scenery.py), laid out
# in metres and kept low: a corner of the archipelago just south of the Arctic Circle as a museum model. Low green
# islands and skerries lie in a cold blue-green sea under the grey granite fell of Vega. On the near islet stand the
# eider houses, little huts of grey boards where the wild eider ducks nest and their down is gathered; eiders sit at
# the doors and rafts of them float in the sounds. Across the sound lies the fishing village: a stone quay with its
# warehouse, tarred boathouses at the shore, white and ochre wooden houses, the white church with its tower and spire,
# a barn, hay drying on its racks and sheep on the meadow. A Nordland boat sails through under its square sail, and a
# white lighthouse keeps the rocky skerry at the right.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P vega-archipelago.py -- vega-archipelago-1024.png 1024 vega-archipelago.blend [samples]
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
PL = Plan(0.05, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(8290)
LEVEL = -0.02                                       # the sea's surface, tile units above G
ZW = LEVEL / S                                      # the same in metres
WATER_COLOUR = '#3b7a8a'


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def coast(x):
    """The main island's waterline, its y at x, metres."""
    return 2.5 + 2.2 * math.sin(x / 7.0 + 1.0) + 1.2 * math.sin(x / 3.1)


# the islets: centre, half-lengths, top above the water (m), bare rock or grass, seed
ISLES = [(-10.0, -11.0, 9.0, 6.0, 1.6, False, 1.0), (14.0, -14.0, 4.5, 4.0, 2.2, True, 2.0), (3.0, -21.0, 2.6, 2.0, 1.0, True, 3.0),
         (23.0, -4.0, 3.5, 2.6, 1.2, False, 4.0), (-22.0, -7.0, 3.0, 2.4, 1.0, False, 5.0)]


def isle_f(x, y, isle):
    """Above 0 on the islet, 1 at its heart, its outline wavering."""
    u, v = (x - isle[0]) / isle[2], (y - isle[1]) / isle[3]
    a, seed = math.atan2(v, u), isle[6]
    return 1.0 - math.hypot(u, v) / (1.0 + 0.12 * math.sin(3.0 * a + seed) + 0.07 * math.sin(5.0 * a + 2.0 * seed))


def main_f(x, y):
    return min(1.0, (y - coast(x)) / 7.0)


def main_top(x, y):
    return 1.4 + 2.0 * smooth((y - 6.0) / 16.0) + 0.4 * math.sin(x / 5.0) * math.sin(y / 4.0 + 1.0)


def profile(f, top):
    """The height (m) across a shore: the seabed shelving up to the waterline, the land rising to its top."""
    if f > -0.25:
        return ZW - 0.4 + (top + 0.4) * smooth((f + 0.25) / 0.75)
    return ZW - 0.4 - 0.5 * smooth((-0.25 - f) / 0.4)


def landness(x, y):
    return max([main_f(x, y)] + [isle_f(x, y, i) for i in ISLES])


def rocky(x, y):
    return any(i[5] and isle_f(x, y, i) > 0.05 for i in ISLES)


def height(x, y):
    """The ground, metres: the islands and the seabed between; the land comes down to the turf top at the rim."""
    z = max([profile(main_f(x, y), main_top(x, y))] + [profile(isle_f(x, y, i), i[4]) for i in ISLES])
    d = math.hypot(x, y)
    if z > 0.0:
        z *= smooth((PL.reach - 1.0 - d) / 6.0)
    if z < ZW - 0.15:                               # the seabed comes up to just under the water at the rim, inside the turf's band
        z = ZW - 0.15 - (ZW - 0.15 - z) * smooth((PL.reach - 0.5 - d) / 5.0)
    return z


class Sea:
    """The sea between the islands: its bed, level water over it to the base's edge in a flat matte cut, bare grey
    rock along every shore and on the skerries."""
    order = 1

    def __init__(self, land_):
        self.i_side = land_.mat(material('vgWaterSide', sc._shade(WATER_COLOUR, 0.85), 0.75))
        self.i_bed = land_.mat(material('vgBed', '#58685f', 0.9, vary='#4f5f57', vary_scale=30.0))
        self.i_shore = land_.mat(scenery_rock('vgShoreRock', '#8f897d'))
        self.i_rock = land_.mat(scenery_rock('vgSkerry', '#86827a'))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        rim = math.hypot(x, y) > sc.RIM_IN                 # at the rim only the water's or the land's own colour
        if z < LEVEL + (0.004 if rim else 0.002):
            return self.i_side if rim else self.i_bed
        if rim:
            return None
        if rocky(x / S, y / S):
            return self.i_rock
        if z / S < ZW + 0.5:
            return self.i_shore
        return None

    def clear(self, x, y, r):
        X, Y, R = x / S, y / S, r / S
        return not rocky(X, Y) and min(height(X + i * R, Y + j * R) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))) > ZW + 0.7

    def dress(self):
        """The water, level from under the shores to the base's edge, and its section there down to the wood."""
        r_edge, nr, ns = PLINTH_R - 0.005, 200, 640
        bottom = -hq.TURF + 0.002
        mat = material('vgWater', WATER_COLOUR, 0.1, vary=sc._shade(WATER_COLOUR, 1.12), vary_scale=7.0, bump=0.04, bump_scale=40.0, coat=0.5)
        cut = sc._water_cut('vgWaterCut', WATER_COLOUR, LEVEL, bottom)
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
                if landness(r * math.cos(a) / S, r * math.sin(a) / S) > 0.12:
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
        sc._mesh('sea', V, F, [mat, cut], idx, smooth=False)


land = Land(base=lambda x, y: height(x / S, y / S) * S, grass=('#7c9f4c', '#729547'), earth='#7f7868')
land.add(Sea(land))
mountain(land, (-0.72, 0.8), radius=0.3, height=0.16, seed=29, snowline=1.3, ribs=3, rock=('#77736b', '#837e75'), scree='#8b877e')   # a broad low fell
land.build()
K = Kit(PL)


def gz(x, y, r=0.0):
    return land.ground(x * S, y * S, r * S) / S


def local(x0, y0, a, u, v):
    return x0 + u * math.cos(a) - v * math.sin(a), y0 + u * math.sin(a) + v * math.cos(a)


# ------------------------------------------------------------------ materials
WHITE = material('vgWhite', '#eeece4', 0.8, vary='#e6e3da', vary_scale=40)
HULL = material('vgHull', '#6a4f37', 0.7, vary='#5f4631', vary_scale=60)
LANTERN = material('vgLantern', '#3d4348', 0.6)
GLASS = material('vgGlass', '#2f3d45', 0.2, coat=0.5)
ROOF = material('vgRoof', '#454a4f', 0.8, vary='#3e4348', vary_scale=60, bump=0.3, bump_scale=600)
WOOL = material('vgWool', '#ece8dd', 0.95, bump=0.6, bump_scale=900)
DARK = material('vgDark', '#2b2826', 0.8)
EIDER_W = material('vgEiderWhite', '#f1f0ea', 0.7)
EIDER_F = material('vgEiderBrown', '#7a5c40', 0.85)
TAKEN = []
SPOTS = []


# ------------------------------------------------------------------ wooden houses
def gable(wall, roof, x, y, w, d, h, ridge_x=True, rise=0.5, over=0.35, base=None):
    """A house of boards: its walls, the gable ends in the walls' colour, a roof of two thin slopes with eaves over.
    Stands on the lowest ground under it, or on `base` (m)."""
    z0 = gz(x, y, 0.55 * max(w, d)) if base is None else base
    x0, x1, y0, y1 = x - w / 2, x + w / 2, y - d / 2, y + d / 2
    K.box(wall, x0, y0, x1, y1, z0 - 0.8, z0 + h)
    e, t = z0 + h - 0.05, 0.22
    if ridge_x:
        r, low = e + rise * d, e - 2.0 * rise * over
        K.prism_x(wall, x0, x1, [(y0, e), (y1, e), (y, r - 0.1)])
        K.prism_x(roof, x0 - over, x1 + over, [(y0 - over, low), (y, r), (y, r + t), (y0 - over, low + t)])
        K.prism_x(roof, x0 - over, x1 + over, [(y, r), (y1 + over, low), (y1 + over, low + t), (y, r + t)])
    else:
        r, low = e + rise * w, e - 2.0 * rise * over
        K.prism_y(wall, y0, y1, [(x0, e), (x1, e), (x, r - 0.1)])
        K.prism_y(roof, y0 - over, y1 + over, [(x0 - over, low), (x, r), (x, r + t), (x0 - over, low + t)])
        K.prism_y(roof, y0 - over, y1 + over, [(x, r), (x1 + over, low), (x1 + over, low + t), (x, r + t)])
    TAKEN.append((x, y, 0.6 * max(w, d)))
    land.occupy(x * S, y * S, 0.65 * max(w, d) * S)
    return z0


def facade(x, y0, w, z0, h):
    """Windows in white frames across the front, the door in the middle."""
    n = max(2, int(w / 2.0))
    for f in range(2 if h > 4.5 else 1):
        for k in range(n):
            px = x - w / 2 + (k + 0.5) * w / n
            if f == 0 and k == n // 2:
                K.opening('door', px, y0, z0, 1.0, 2.1, 0.0, -1.0, 'rect', 0.25)
                continue
            K.window(px, y0, z0 + 0.9 + 2.4 * f, 0.8, 1.2, 0.0, -1.0, frame='trim', glass='glass', depth=0.2)


# the stone quay with its warehouse, gable to the sea
QY = coast(9.0)
ZQ = ZW + 1.1
K.box('stone', 6.0, QY - 4.5, 12.5, QY + 3.0, ZW - 1.2, ZQ)
gable('ochre', 'roof', 9.25, QY - 0.5, 5.0, 6.0, 4.2, ridge_x=False, rise=0.55, base=ZQ)
K.opening('door', 9.25, QY - 3.5, ZQ, 1.8, 2.4, 0.0, -1.0, 'rect', 0.25)
K.window(9.25, QY - 3.5, ZQ + 3.0, 0.9, 1.1, 0.0, -1.0, frame='trim', glass='glass', depth=0.2)
for bx in (6.6, 8.2, 10.6, 12.0):
    K.box('roof', bx - 0.18, QY - 4.3, bx + 0.18, QY - 3.94, ZQ, ZQ + 0.6)
SPOTS += [(7.0, QY - 3.0, ZQ), (11.6, QY - 2.4, ZQ), (11.9, QY - 0.5, ZQ)]

# tarred boathouses at the shore, their big doors to the sea
for bx in (-4.0, 17.5):
    by = coast(bx) + 2.0
    zb = gable('tar', 'oldroof', bx, by, 4.2, 7.0, 2.6, ridge_x=False, rise=0.6, over=0.25, base=max(gz(bx, by, 1.5), ZW + 0.15))
    K.opening('door', bx, by - 3.5, zb, 2.6, 2.0, 0.0, -1.0, 'rect', 0.2)

# the houses and the barn
for hx, hy, w, d, h, wall in ((-10.0, 8.0, 6.0, 4.5, 4.4, 'white'), (-2.5, 10.5, 7.0, 5.0, 4.8, 'white'), (13.0, 10.0, 7.0, 5.0, 4.6, 'ochre'),
                              (20.0, 9.0, 5.5, 4.5, 4.2, 'white')):
    z0 = gable(wall, 'roof', hx, hy, w, d, h)
    facade(hx, hy - d / 2, w, z0, h)
    K.chimney(hx + 0.22 * w, hy + 0.4, z0 + h + 0.25 * d, 2.2, 0.8, role='roof', cap='trim')
zb = gable('barn', 'roof', 15.5, 18.5, 7.0, 5.0, 4.4)
K.opening('door', 15.5, 16.0, zb, 2.6, 2.8, 0.0, -1.0, 'rect', 0.2)

# the white church: nave, chancel, the west tower and its spire
CX, CY = 3.0, 16.5
zc = gable('white', 'roof', CX, CY, 11.0, 6.5, 5.2, rise=0.55)
gable('white', 'roof', CX + 7.0, CY, 3.0, 4.5, 4.2, rise=0.55)
for k in range(4):
    K.window(CX - 4.0 + 2.7 * k, CY - 3.25, zc + 1.6, 1.0, 2.2, 0.0, -1.0, shape='round', frame='trim', glass='glass', bars=False, depth=0.2)
TX = CX - 7.3
zt = gz(TX, CY, 2.2)
K.box('white', TX - 1.8, CY - 1.8, TX + 1.8, CY + 1.8, zt - 0.8, zt + 11.0)
K.box('trim', TX - 2.0, CY - 2.0, TX + 2.0, CY + 2.0, zt + 10.7, zt + 11.1)
K.opening('glass', TX, CY - 1.8, zt + 8.2, 0.9, 1.5, 0.0, -1.0, 'round', 0.2)
K.opening('glass', TX - 1.8, CY, zt + 8.2, 0.9, 1.5, -1.0, 0.0, 'round', 0.2)
K.opening('door', TX - 1.8, CY, zt, 1.2, 2.4, -1.0, 0.0, 'round', 0.25)
K.hip('roof', TX - 2.0, CY - 2.0, TX + 2.0, CY + 2.0, zt + 11.1, 6.5, over=0.15)                         # the spire, a square pyramid
lathe('churchFinial', WHITE, [(0.0, 0.0), (0.3 * S, 0.15 * S), (0.3 * S, 0.4 * S), (0.0, 0.6 * S)], PL.p(TX, CY, zt + 17.5), segs=12, smooth=True)
TAKEN.append((TX, CY, 2.6))
land.occupy(TX * S, CY * S, 2.8 * S)
SPOTS += [(TX - 3.2, CY - 0.6, gz(TX - 3.2, CY - 0.6))]


# ------------------------------------------------------------------ hay on its racks, sheep on the meadow
def hay_rack(x0, x1, y):
    """A hesje: hay hung to dry over the wires between posts, in a long low ridge following the ground."""
    for k in range(int((x1 - x0) / 1.5)):
        a, b = x0 + 1.5 * k, x0 + 1.5 * (k + 1)
        z = gz(0.5 * (a + b), y, 0.6)
        K.box('hay', a, y - 0.32, b + 0.05, y + 0.32, z - 0.2, z + 1.45)
        K.box('hay', a + 0.1, y - 0.18, b - 0.05, y + 0.18, z + 1.4, z + 1.75)
        K.box('tar', a - 0.06, y - 0.06, a + 0.06, y + 0.06, z - 0.2, z + 1.95)
    land.occupy(0.5 * (x0 + x1) * S, y * S, 0.5 * (x1 - x0) * S)
    TAKEN.append((0.5 * (x0 + x1), y, 0.5 * (x1 - x0)))


hay_rack(-1.0, 8.0, 22.5)
hay_rack(-1.0, 8.0, 25.5)
SPOTS += [(4.0, 24.0, gz(4.0, 24.0))]

WOOLS, HEADS = [], []
n_sheep, tries = 0, 0
while n_sheep < 7 and tries < 600:
    x, y = rng.uniform(8.0, 18.0), rng.uniform(17.5, 26.0)
    tries += 1
    if PL.r(x, y) < PL.reach - 2.5 and all(math.hypot(x - tx, y - ty) > tr + 0.8 for tx, ty, tr in TAKEN):
        a = rng.uniform(0.0, 2 * math.pi)
        z = gz(x, y, 0.8)
        WOOLS.append((PL.p(x, y, z + 0.7), 0.72 * S, 0.8))
        hx, hy = local(x, y, a, 0.85, 0.0)
        HEADS.append((PL.p(hx, hy, z + 0.95), 0.3 * S, 1.0))
        TAKEN.append((x, y, 0.9))
        n_sheep += 1
blob_cloud('sheep', WOOL, WOOLS, subdivisions=2)
blob_cloud('sheepHeads', DARK, HEADS, subdivisions=2)

# ------------------------------------------------------------------ the eider houses on the near islet
WHITES, BROWNS, BLACKS = [], [], []


def eider(x, y, z, a, male):
    """An eider at rest: the drake white above and black below and behind, the duck all mottled brown."""
    hx, hy = local(x, y, a, 0.5, 0.0)
    tx, ty = local(x, y, a, -0.35, 0.0)
    if male:
        WHITES.append((PL.p(x, y, z + 0.22), 0.45 * S, 0.62))
        BLACKS.append((PL.p(tx, ty, z + 0.12), 0.36 * S, 0.62))
        WHITES.append((PL.p(hx, hy, z + 0.5), 0.22 * S, 1.0))
    else:
        BROWNS.append((PL.p(x, y, z + 0.22), 0.45 * S, 0.62))
        BROWNS.append((PL.p(hx, hy, z + 0.48), 0.21 * S, 1.0))


for k, (x, y) in enumerate(((-15.0, -11.0), (-12.0, -14.0), (-8.0, -14.5), (-4.8, -11.8), (-13.5, -7.6), (-9.5, -9.0), (-5.8, -8.2))):
    ridge = k % 3 != 1
    z0 = gable('plank', 'oldroof', x, y, 3.4 if ridge else 2.7, 2.7 if ridge else 3.4, 1.6, ridge_x=ridge, rise=0.45, over=0.25)
    y0 = y - (1.35 if ridge else 1.7)
    K.opening('door', x - 0.4, y0, z0, 0.8, 1.0, 0.0, -1.0, 'rect', 0.2)
    eider(x + 0.7, y0 - 0.6, gz(x + 0.7, y0 - 0.6), rng.uniform(-2.0, -1.0), False)
    eider(x - 0.9, y0 - 0.9, gz(x - 0.9, y0 - 0.9), rng.uniform(-2.0, -1.0), k % 2 == 0)
SPOTS += [(-11.0, -11.8, gz(-11.0, -11.8))]


# ------------------------------------------------------------------ the boats
def hull(name, x, y, a, L, B, D, rise, zb):
    """A clinker boat's hull, pointed at both ends, its sheer sweeping up to a high stem and stern, open inside;
    floating with its waterline at zb (m)."""
    rings = []
    for i in range(15):
        t = -1.0 + 2.0 * i / 14
        w = max(0.06, 0.5 * B * (1.0 - t * t) ** 0.6)
        sheer = zb + 0.6 * D + rise * t ** 4
        keel = zb - 0.4 * D + 0.25 * D * t * t
        inner = max(0.02, w - 0.12)
        pts = [(w, sheer), (0.8 * w, keel + 0.45 * (sheer - keel)), (0.0, keel), (-0.8 * w, keel + 0.45 * (sheer - keel)), (-w, sheer),
               (-inner, sheer), (0.0, keel + 0.3 * D), (inner, sheer)]
        rings.append([PL.p(*local(x, y, a, 0.5 * L * t, v), zz) for v, zz in pts])
    loft(name, HULL, rings, cap=True, smooth=False)


# a Nordland boat under its square sail, coming down the sound
NBX, NBY, NBA = 4.0, -10.0, -1.2
hull('nordlandBoat', NBX, NBY, NBA, 9.0, 2.2, 1.0, 0.9, ZW)
tube('nordlandMast', HULL, [PL.p(NBX, NBY, ZW), PL.p(NBX, NBY, ZW + 7.4)], 0.12 * S)
ux, uy = math.cos(NBA + math.pi / 2 + 0.3), math.sin(NBA + math.pi / 2 + 0.3)
tube('nordlandYard', HULL, [PL.p(NBX - 2.4 * ux, NBY - 2.4 * uy, ZW + 6.9), PL.p(NBX + 2.4 * ux, NBY + 2.4 * uy, ZW + 6.9)], 0.08 * S)
K.turned_box('sail', NBX + 0.25 * math.cos(NBA), NBY + 0.25 * math.sin(NBA), 0.1, 4.6, ZW + 2.3, ZW + 6.85, NBA + 0.3)
SPOTS += [(*local(NBX, NBY, NBA, -2.8, 0.0), ZW + 0.2), (*local(NBX, NBY, NBA, 1.6, 0.2), ZW + 0.2)]

# a rowing boat at the quay, another drawn up on the eider islet
hull('quayBoat', 13.6, QY - 2.5, math.pi / 2, 4.5, 1.3, 0.6, 0.35, ZW)
SPOTS += [(13.6, QY - 2.0, ZW + 0.1)]
hull('isletBoat', -1.6, -11.6, 0.35, 4.5, 1.3, 0.6, 0.35, gz(-1.6, -11.6, 1.0) + 0.25)

# ------------------------------------------------------------------ the lighthouse on its skerry, the keeper's shed
LX, LY = 14.0, -13.6
zl = gz(LX, LY, 1.6)
lathe('lighthouse', WHITE, [(0.0, -0.4 * S), (1.6 * S, -0.4 * S), (1.5 * S, 0.3 * S), (1.15 * S, 6.0 * S), (0.0, 6.0 * S)], PL.p(LX, LY, zl), segs=32)
cylinder('lighthouseGallery', LANTERN, 1.55 * S, 0.25 * S, PL.p(LX, LY, zl + 6.0), segs=32)
cylinder('lighthouseLantern', GLASS, 0.95 * S, 1.3 * S, PL.p(LX, LY, zl + 6.25), segs=16)
lathe('lighthouseDome', LANTERN, [(1.05 * S, 0.0), (S, 0.3 * S), (0.7 * S, 0.7 * S), (0.3 * S, 0.95 * S), (0.0, S)],
      PL.p(LX, LY, zl + 7.55), segs=32, smooth=True)
lathe('lighthouseBall', LANTERN, [(0.0, 0.0), (0.22 * S, 0.12 * S), (0.22 * S, 0.3 * S), (0.0, 0.45 * S)], PL.p(LX, LY, zl + 8.5), segs=12, smooth=True)
land.occupy(LX * S, LY * S, 1.8 * S)
gable('white', 'roof', 16.6, -15.8, 3.0, 2.4, 2.2)
SPOTS += [(15.2, -16.4, gz(15.2, -16.4))]

# ------------------------------------------------------------------ rafts of eiders in the sounds
BOATS = [(NBX, NBY, 6.0), (13.6, QY - 2.5, 3.0)]
for rx, ry, n in ((-1.5, -2.5, 6), (-4.0, -19.5, 6)):                    # two tight rafts off the eider islet
    placed, tries = 0, 0
    while placed < n and tries < 40 * n:
        x, y = rx + rng.gauss(0.0, 0.9), ry + rng.gauss(0.0, 0.7)
        tries += 1
        if landness(x, y) < -0.15 and PL.r(x, y) < PL.reach - 1.5 and all(math.hypot(x - bx, y - by) > br for bx, by, br in BOATS):
            eider(x, y, ZW - 0.12, rng.uniform(0.0, 2 * math.pi), rng.random() < 0.55)
            placed += 1
blob_cloud('eiderWhite', EIDER_W, WHITES, subdivisions=2)
blob_cloud('eiderBlack', DARK, BLACKS, subdivisions=2)
blob_cloud('eiderBrown', EIDER_F, BROWNS, subdivisions=2)

# ------------------------------------------------------------------ birch clumps, grass
BIRCH = ('#5f8a3c', '#6d9645', '#557d36')
wood(land, (-0.2, 1.3, 0.12), kind='broadleaf', size=0.05, cap=8, seed=81, colours=BIRCH)
wood(land, (1.05, 0.3, 0.12), kind='broadleaf', size=0.05, cap=6, seed=82, colours=BIRCH)
wood(land, (-0.95, -0.15, 0.1), kind='broadleaf', size=0.045, cap=5, seed=83, colours=BIRCH)
grass_drifts(land, None, size=0.026, cap=380, seed=84, colours=('#6f9244', '#7f9f4c', '#65873e'))

K.people(SPOTS, PL.people_scale(1.5), seed=8290)
K.build({'white': WHITE, 'ochre': material('vgOchre', '#d4a54e', 0.85, vary='#c99b47', vary_scale=40),
         'barn': material('vgBarn', '#7e6c5a', 0.9, vary='#74634f', vary_scale=40), 'tar': material('vgTar', '#4b3b2f', 0.85, vary='#433429', vary_scale=40),
         'roof': ROOF, 'oldroof': material('vgOldRoof', '#5f5d58', 0.9, vary='#56544f', vary_scale=60),
         'plank': cavity(material('vgPlank', '#978e80', 0.9, vary='#8a8174', vary_scale=60, bump=0.4, bump_scale=500), 0.02, 0.5),
         'stone': cavity(material('vgQuay', '#8b867d', 0.9, vary='#7f7a71', vary_scale=40, bump=0.6, bump_scale=300), 0.03, 0.5),
         'trim': material('vgTrim', '#f4f3ee', 0.7), 'glass': GLASS, 'door': material('vgDoor', '#3a3530', 0.8),
         'hay': cavity(material('vgHay', '#b9a159', 0.95, vary='#ab9350', vary_scale=200, bump=0.8, bump_scale=800), 0.02, 0.5),
         'sail': material('vgSail', '#ece3cc', 0.85)})

R_TURN = Matrix.Rotation(math.radians(-32.0), 4, 'Z')   # the village and the eider islet to the camera
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('vega-archipelago')
