# Sian Ka'an, Quintana Roo, Mexico, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and kept
# low: the Muyil corner of the biosphere reserve as a museum model. Out of the tropical forest rises the Castillo of
# Muyil, its steep stepped pyramid with rounded corners, its stair and the little temple on top with its round turret;
# low ruined platforms stand round the plaza. A boardwalk runs from the ruins past the wooden lookout tower and
# through the mangroves to a jetty on the clear turquoise lagoon. The old Maya canal winds in through sawgrass and
# mangrove to the lagoon, where mangrove islets (petenes) float; tour boats under their sun canopies cross it,
# egrets and a heron stand at the water's edge and a crocodile basks on the bank. Chit palms grow round the clearing.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P sian-ka-an.py -- sian-ka-an-1024.png 1024 sian-ka-an.blend [samples]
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
PL = Plan(0.04, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(5597)
LEVEL = -0.02                                       # the lagoon's surface, tile units above G
ZW = LEVEL / S                                      # the same in metres
WATER_COLOUR = '#3fabb0'
PX, PY = -13.0, 10.0                                # the Castillo
TWX, TWY = 2.5, 7.5                                 # the lookout tower
PATH = [(-3.5, 7.0), (-1.0, 4.0), (1.5, 1.5), (3.2, -0.8), (5.5, -5.0)]
RUINS = [(-25.0, -1.0, 8.0, 6.0), (-1.0, 21.0, 7.0, 5.5)]
CS = 1.2                                            # the Castillo drawn 1.2 times its size, to lead the tile


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def shore(x):
    """The lagoon's waterline, its y at x, metres: the land runs down to the front at the left."""
    return -6.0 + 0.55 * x + 2.5 * math.sin(x / 6.0)


# the mangrove islets: centre, half-lengths, seed
ISLES = [(10.0, -20.0, 5.0, 3.4, 1.0), (24.0, -10.0, 4.4, 3.2, 2.0), (-10.0, -26.0, 4.0, 2.8, 3.0), (8.0, -30.0, 3.6, 2.4, 4.0)]


def isle_f(x, y, isle):
    u, v = (x - isle[0]) / isle[2], (y - isle[1]) / isle[3]
    a, seed = math.atan2(v, u), isle[4]
    return 1.0 - math.hypot(u, v) / (1.0 + 0.12 * math.sin(3.0 * a + seed) + 0.08 * math.sin(5.0 * a + 2.0 * seed))


def main_f(x, y):
    return min(1.0, (y - shore(x)) / 8.0)


def landness(x, y):
    return max([main_f(x, y)] + [isle_f(x, y, i) for i in ISLES])


def profile(f, top):
    """The height (m) across a shore: the lagoon's floor shelving up to the waterline, the land rising to its top."""
    if f > -0.25:
        return ZW - 0.3 + (top + 0.3) * smooth((f + 0.25) / 0.75)
    return ZW - 0.3 - 0.6 * smooth((-0.25 - f) / 0.4)


def height(x, y):
    """The ground, metres: the low limestone land, the islets and the lagoon's floor; down to the turf top at the rim."""
    top = 1.1 + 0.6 * smooth((y - shore(x) - 10.0) / 20.0) + 0.3 * math.sin(x / 7.0) * math.sin(y / 5.0)
    z = max([profile(main_f(x, y), top)] + [profile(isle_f(x, y, i), 0.7) for i in ISLES])
    if z > 0.0:
        z *= smooth((PL.reach - 1.0 - math.hypot(x, y)) / 6.0)
    return z


class Lagoon:
    """The lagoon: its floor, level water to the base's edge in a flat matte cut, a pale marl beach along the shore."""
    order = 2

    def __init__(self, land_):
        self.i_side = land_.mat(material('skWaterSide', sc._shade(WATER_COLOUR, 0.85), 0.75))
        self.i_bed = land_.mat(material('skBed', '#c9c2a0', 0.9, vary='#bdb594', vary_scale=30.0))
        self.i_marl = land_.mat(material('skMarl', '#d9cfae', 0.92, vary='#cec3a0', vary_scale=40.0, bump=0.25, bump_scale=420.0))
        self.i_mud = land_.mat(material('skMud', '#5b5040', 0.9, vary='#51473a', vary_scale=40.0, bump=0.4, bump_scale=500.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        rim = math.hypot(x, y) > sc.RIM_IN
        if z < LEVEL + (0.004 if rim else 0.002):
            return self.i_side if rim else self.i_bed
        if not rim and z < LEVEL + 0.35 * S:
            X, Y = x / S, y / S
            if main_f(X, Y) >= max(isle_f(X, Y, i) for i in ISLES):
                return self.i_marl                     # the pale marl beach of the main shore
            if z < LEVEL + 0.15 * S:
                return self.i_mud                      # the islets' narrow fringe of mud among the mangrove roots
        return None

    def clear(self, x, y, r):
        return height(x / S, y / S) > ZW + 0.25 + 0.3 * r / S

    def dress(self):
        """The water, level from under the shores to the base's edge, and its section there down to the wood."""
        r_edge, nr, ns = PLINTH_R - 0.005, 200, 640
        bottom = -hq.TURF + 0.002
        mat = material('skWater', WATER_COLOUR, 0.1, vary=sc._shade(WATER_COLOUR, 1.1), vary_scale=7.0, bump=0.04, bump_scale=40.0, coat=0.5)
        cut = sc._water_cut('skWaterCut', WATER_COLOUR, LEVEL, bottom)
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
        sc._mesh('lagoon', V, F, [mat, cut], idx, smooth=False)


land = Land(base=lambda x, y: height(x / S, y / S) * S, grass=('#7f9a4c', '#759048'), earth='#8a7a5a')
meander_river(land, [(1.0, 1.15), (0.62, 0.62), (0.38, 0.22), (0.27, -0.16)], width=0.1, depth=0.03, level=LEVEL - 0.0005,
              wiggle=0.8, seed=41, bar='sand', reeds=110, riffles=0, colour=WATER_COLOUR)
land.add(Lagoon(land))
land.build()
K = Kit(PL)


def gz(x, y, r=0.0):
    return land.ground(x * S, y * S, r * S) / S


def local(x0, y0, a, u, v):
    return x0 + u * math.cos(a) - v * math.sin(a), y0 + u * math.sin(a) + v * math.cos(a)


def edge_at(x, y_from):
    """The first dry ground walking inland (+y) from y_from at x: where a bird or a crocodile stands at the water."""
    y = y_from
    while gz(x, y) < ZW + 0.12 and y < y_from + 20.0:
        y += 0.25
    return y


# ------------------------------------------------------------------ materials
LIME = cavity(material('skLimestone', '#d8cfb9', 0.92, vary='#cbc1a9', vary_scale=40, bump=0.6, bump_scale=300), 0.04, 0.55)
WOODM = material('skWood', '#7a5f43', 0.85, vary='#6e553c', vary_scale=60)
HULL = material('skHull', '#f0eee8', 0.4, coat=0.3)
BIRD = material('skEgret', '#f4f3ee', 0.7)
HERON = material('skHeron', '#7d8790', 0.75)
LEGS = material('skLegs', '#2f2c28', 0.8)
CROC = material('skCroc', '#4f5a3b', 0.7, vary='#46512f', vary_scale=200, bump=0.5, bump_scale=900)
SPOTS = []


def chamfered(x, y, w, d, c):
    return [(x - w / 2 + c, y - d / 2), (x + w / 2 - c, y - d / 2), (x + w / 2, y - d / 2 + c), (x + w / 2, y + d / 2 - c),
            (x + w / 2 - c, y + d / 2), (x - w / 2 + c, y + d / 2), (x - w / 2, y + d / 2 - c), (x - w / 2, y - d / 2 + c)]


# ------------------------------------------------------------------ the Castillo of Muyil
z0 = gz(PX, PY, 7.5 * CS)
z = z0 - 0.6
for w, h in ((13.0, 2.0), (11.6, 1.8), (10.2, 1.8), (8.8, 1.7), (7.4, 1.6), (6.2, 1.4), (5.2, 1.2)):
    K.solid('lime', chamfered(PX, PY, CS * w, CS * w, 0.2 * CS * w), z, z + CS * h)
    z += CS * h
ZT = z
K.prism_x('lime', PX - 1.7 * CS, PX + 1.7 * CS, [(PY - 8.3 * CS, z0 - 0.6), (PY - 2.4 * CS, ZT), (PY - 2.4 * CS, z0 - 0.6)])   # the stair
for i in range(24):
    t = (i + 1) / 24
    yy, zz = PY - 8.3 * CS + 5.9 * CS * t, z0 - 0.6 + (ZT - z0 + 0.6) * t
    K.box('limeDark', PX - 1.55 * CS, yy - 0.3, PX + 1.55 * CS, yy, zz - 0.14, zz + 0.04)
K.box('lime', PX - 2.2 * CS, PY - 1.8 * CS, PX + 2.2 * CS, PY + 1.8 * CS, ZT, ZT + 2.4 * CS)                 # the temple on top
K.opening('dark', PX, PY - 1.8 * CS, ZT, CS, 1.7 * CS, 0.0, -1.0, 'rect', 0.3)
K.box('limeDark', PX - 2.4 * CS, PY - 2.0 * CS, PX + 2.4 * CS, PY + 2.0 * CS, ZT + 2.4 * CS, ZT + 2.8 * CS)
cylinder('castilloTurret', LIME, 0.9 * CS * S, 1.3 * CS * S, PL.p(PX, PY + 0.3 * CS, ZT + 2.8 * CS), segs=16)
land.occupy(PX * S, PY * S, 8.5 * S)
SPOTS += [(PX - 1.5, PY - 11.2, gz(PX - 1.5, PY - 11.2)), (PX + 2.6, PY - 11.6, gz(PX + 2.6, PY - 11.6))]

# low ruined platforms round the plaza, the stumps of their rooms' walls
for rx, ry, w, d in RUINS:
    zr = gz(rx, ry, 4.5)
    K.solid('lime', chamfered(rx, ry, w, d, 0.6), zr - 0.5, zr + 1.3)
    K.box('lime', rx - w / 2 + 0.6, ry - d / 2 + 0.6, rx + w / 2 - 0.6, ry - d / 2 + 1.2, zr + 1.3, zr + 2.4)
    K.box('lime', rx - w / 2 + 0.6, ry - d / 2 + 0.6, rx - w / 2 + 1.2, ry + d / 2 - 0.6, zr + 1.3, zr + 2.1)
    K.box('lime', rx + 0.4, ry - d / 2 + 0.6, rx + 1.0, ry + d / 2 - 0.6, zr + 1.3, zr + 1.8)
    land.occupy(rx * S, ry * S, 4.5 * S)
SPOTS += [(-17.0, 0.8, gz(-17.0, 0.8))]


# ------------------------------------------------------------------ the boardwalk, the lookout tower, the jetty
def path_d(x, y):
    """The distance (m) from the boardwalk's line."""
    best = 1e9
    for (ax, ay), (bx, by) in zip(PATH, PATH[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


for (ax, ay), (bx, by) in zip(PATH, PATH[1:]):
    n = int(math.hypot(bx - ax, by - ay) / 1.2) + 1
    a = math.atan2(by - ay, bx - ax)
    for i in range(n):
        x, y = ax + (bx - ax) * (i + 0.5) / n, ay + (by - ay) * (i + 0.5) / n
        zd = max(gz(x, y), ZW) + 0.9
        K.turned_box('deck', x, y, math.hypot(bx - ax, by - ay) / n + 0.05, 1.7, zd - 0.15, zd, a)
        if i % 2 == 0:
            for s in (-1, 1):
                px, py = local(x, y, a, 0.0, 0.75 * s)
                K.box('deck', px - 0.09, py - 0.09, px + 0.09, py + 0.09, min(gz(px, py), ZW) - 0.4, zd + 0.9)
        land.occupy(x * S, y * S, 1.4 * S)
SPOTS += [(-0.5, 3.5, max(gz(-0.5, 3.5), ZW) + 0.9), (4.6, -3.4, ZW + 0.9)]

zt = gz(TWX, TWY, 2.6)
for cx in (-1.7, 1.7):
    for cy in (-1.7, 1.7):
        K.box('deck', TWX + cx - 0.18, TWY + cy - 0.18, TWX + cx + 0.18, TWY + cy + 0.18, zt - 0.5, zt + 10.2)
for zz in (3.4, 6.8, 10.0):
    K.box('deck', TWX - 2.0, TWY - 2.0, TWX + 2.0, TWY + 2.0, zt + zz - 0.2, zt + zz)
    for x0, y0, x1, y1 in ((-2.0, -2.0, 2.0, -1.9), (-2.0, 1.9, 2.0, 2.0), (-2.0, -2.0, -1.9, 2.0), (1.9, -2.0, 2.0, 2.0)):   # the rails
        K.box('deck', TWX + x0, TWY + y0, TWX + x1, TWY + y1, zt + zz, zt + zz + 1.0)
for k in range(4):                                 # X braces on the faces between the floors
    a = math.pi / 2 * k
    ux, uy = math.cos(a), math.sin(a)
    for z1, z2 in ((0.0, 3.4), (3.4, 6.8)):
        for s in (-1, 1):
            tube(f'towerBrace{k}_{z1:.0f}_{s}', WOODM, [PL.p(TWX + 1.75 * ux - 1.7 * s * uy, TWY + 1.75 * uy + 1.7 * s * ux, zt + z1),
                                                     PL.p(TWX + 1.75 * ux + 1.7 * s * uy, TWY + 1.75 * uy - 1.7 * s * ux, zt + z2)], 0.07 * S)
K.hip('thatch', TWX - 2.0, TWY - 2.0, TWX + 2.0, TWY + 2.0, zt + 11.2, 2.2, over=0.6)
for cx in (-1.7, 1.7):
    for cy in (-1.7, 1.7):
        K.box('deck', TWX + cx - 0.1, TWY + cy - 0.1, TWX + cx + 0.1, TWY + cy + 0.1, zt + 10.0, zt + 11.25)
land.occupy(TWX * S, TWY * S, 3.0 * S)
SPOTS += [(TWX - 0.8, TWY - 0.6, zt + 10.0), (TWX + 0.9, TWY + 0.4, zt + 10.0), (TWX + 0.3, TWY - 1.0, zt + 6.8)]


# ------------------------------------------------------------------ tour boats under their sun canopies
def lancha(name, x, y, a, zb, riders):
    """A tour boat: its white hull with a raised bow, the sun canopy on four posts, its visitors seated."""
    L, B, D = 7.5, 2.0, 0.8
    rings = []
    for i in range(15):
        t = -1.0 + 2.0 * i / 14
        w = max(0.08, 0.5 * B * (1.0 - max(0.0, t) ** 2) ** 0.5 * (1.0 - 0.15 * max(0.0, -t)))
        sheer = zb + 0.6 * D + 0.35 * max(0.0, t) ** 3
        keel = zb - 0.4 * D + 0.3 * D * max(0.0, t) ** 2
        inner = max(0.03, w - 0.1)
        pts = [(w, sheer), (0.9 * w, keel + 0.3 * (sheer - keel)), (0.0, keel), (-0.9 * w, keel + 0.3 * (sheer - keel)), (-w, sheer),
               (-inner, sheer), (0.0, keel + 0.3 * D), (inner, sheer)]
        rings.append([PL.p(*local(x, y, a, 0.5 * L * t, v), zz) for v, zz in pts])
    loft(name, HULL, rings, cap=True, smooth=False)
    for u in (-2.2, 1.4):
        for v in (-0.8, 0.8):
            px, py = local(x, y, a, u, v)
            K.box('canopyPost', px - 0.05, py - 0.05, px + 0.05, py + 0.05, zb + 0.1, zb + 2.1)
    cx, cy = local(x, y, a, -0.4, 0.0)
    K.turned_box('canopy', cx, cy, 4.3, 2.0, zb + 2.05, zb + 2.2, a)
    for k in range(riders):
        u = -2.4 + k
        SPOTS.append((*local(x, y, a, u, 0.45 if k % 2 else -0.45), zb + 0.05))


lancha('lanchaCanal', 13.0, -9.5, 1.95, ZW, 4)
lancha('lanchaLagoon', 0.0, -22.0, 0.15, ZW, 5)

# ------------------------------------------------------------------ egrets, a heron, a crocodile on the bank
NECKS = []
BODIES = {BIRD: [], HERON: []}


def wader(x, y, a, mat, size):
    """A wading bird: its body, the S of its neck, its head, its two long legs."""
    z = gz(x, y)
    hx, hy = local(x, y, a, 0.3 * size, 0.0)
    BODIES[mat].append((PL.p(x, y, z + 0.75 * size), 0.26 * size * S, 0.75))
    BODIES[mat].append((PL.p(*local(x, y, a, 0.38 * size, 0.0), z + 1.28 * size), 0.09 * size * S, 1.0))
    NECKS.append((mat, [PL.p(hx, hy, z + 0.85 * size), PL.p(*local(x, y, a, 0.2 * size, 0.0), z + 1.05 * size), PL.p(*local(x, y, a, 0.36 * size, 0.0),
                                                                                                                  z + 1.25 * size)], 0.05 * size * S))
    for s in (-1, 1):
        lx, ly = local(x, y, a, -0.05 * size, 0.08 * s * size)
        NECKS.append((LEGS, [PL.p(lx, ly, z - 0.1), PL.p(lx, ly, z + 0.7 * size)], 0.025 * size * S))
    land.occupy(x * S, y * S, 0.8 * S)


for x, a in ((-6.0, 1.2), (-3.0, 2.0), (-9.0, -0.6), (16.0, 2.6)):
    wader(x, edge_at(x, shore(x) - 4.0) - 0.6, a, BIRD, 1.3)
for k, isle in enumerate(ISLES):                    # one at the front edge of each mangrove islet
    x = isle[0] + 0.8
    wader(x, edge_at(x, isle[1] - isle[3] - 2.0) + 0.3, 0.6 + 1.3 * k, BIRD, 1.3)
wader(-14.5, edge_at(-14.5, shore(-14.5) - 4.0) - 0.5, 0.9, HERON, 1.7)
for mat, els in BODIES.items():
    blob_cloud(f'{mat.name}Birds', mat, els, subdivisions=2)
for k, (mat, pts, r) in enumerate(NECKS):
    tube(f'birdNeck{k}', mat, pts, r)

CX = 8.0
CY = edge_at(CX, shore(CX) - 4.0) + 0.6
blob_cloud('crocodile', CROC, [(PL.p(*local(CX, CY, 0.25, u, 0.0), gz(CX, CY) + 0.12), r * S, 0.4)
                               for u, r in ((-1.9, 0.14), (-1.4, 0.22), (-0.8, 0.32), (-0.1, 0.4), (0.6, 0.38), (1.2, 0.26), (1.7, 0.2))], subdivisions=2)
land.occupy(CX * S, CY * S, 2.0 * S)

# ------------------------------------------------------------------ chit palms, the forest, the mangroves, the sawgrass
for x, y in ((-23.0, 13.0), (-2.5, 13.5), (-6.0, -1.0), (-19.0, -5.0), (7.0, 3.0), (-15.0, 23.0)):
    zp = gz(x, y, 0.6)
    K.palm(x, y, rng.uniform(6.5, 8.5), zp, name=f'chit{int(x)}_{int(y)}')
    land.occupy(x * S, y * S, 2.0 * S)


def forest(x, y):
    X, Y = x / S, y / S
    return min([(Y - shore(X) - 9.0) / 6.0, (math.hypot(X - PX, Y - PY) - 13.5) / 4.0, (path_d(X, Y) - 3.5) / 3.0,
                (math.hypot(X - TWX, Y - TWY) - 4.0) / 2.0] + [(math.hypot(X - rx, Y - ry) - 0.6 * (w + d)) / 2.0 for rx, ry, w, d in RUINS])


def mangrove_belt(x, y):
    X, Y = x / S, y / S
    return min((4.0 - abs(Y - shore(X) - 3.0)) / 4.0, (path_d(X, Y) - 3.0) / 2.0)


JUNGLE = ('#3d6a2c', '#4a7833', '#335d27')
MANGROVE = ('#2f5e34', '#386a3a', '#2a5530')
wood(land, forest, kind='broadleaf', size=0.085, cap=170, density=1.6, seed=61, colours=JUNGLE)
wood(land, mangrove_belt, kind='broadleaf', size=0.06, cap=70, seed=62, colours=MANGROVE, edge=0.2, trunks=False)
for k, isle in enumerate(ISLES):
    wood(land, (isle[0] * S, isle[1] * S, 0.9 * max(isle[2], isle[3]) * S), kind='broadleaf', size=0.06, cap=14, density=2.0, seed=70 + k,
         colours=MANGROVE, trunks=False)
grass_drifts(land, lambda x, y: (y / S - shore(x / S) - 4.0) / 6.0, size=0.04, cap=300, seed=64, colours=('#a3a060', '#8f9152', '#b0a868'))

K.people(SPOTS, PL.people_scale(1.5), seed=5597)
K.build({'lime': LIME, 'limeDark': cavity(material('skLimestoneDark', '#bfb59c', 0.92, vary='#b3a98f', vary_scale=40), 0.04, 0.55),
         'dark': material('skDark', '#2a2620', 0.85), 'deck': WOODM, 'thatch': cavity(material('skThatch', '#b59a5e', 0.95, vary='#a68b52',
                                                                                                vary_scale=200, bump=0.8, bump_scale=900), 0.02, 0.5),
         'canopyPost': material('skPost', '#c9c9c4', 0.5), 'canopy': material('skCanopy', '#2f6f9a', 0.7),
         'palm': material('skChit', '#5f8a3d', 0.8, vary='#6c9646', vary_scale=60)})

R_TURN = Matrix.Rotation(math.radians(-32.0), 4, 'Z')   # the lagoon to the front, the Castillo over the forest behind
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('sian-ka-an')
