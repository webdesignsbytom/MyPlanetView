# Banc d'Arguin National Park, Mauritania, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres
# and kept low: where the Sahara meets the Atlantic, as a museum model. Orange dunes run down to a pale beach and a
# shallow green-blue sea where low sandbanks lie awash with grey herons and cormorants, and white pelicans float in
# big rafts. Two lanches, the Imraguen sailing boats, run before the wind under their white lateen sails. In the
# shallows the Imraguen fishermen wade in an arc behind their net as dolphins drive the mullet in to them; two more
# lanches are drawn up on the beach below the village of low whitewashed houses and nomad tents, camels resting by.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P banc-d-arguin-national-park.py -- banc-d-arguin-national-park-1024.png 1024 banc-d-arguin-national-park.blend [samples]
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
PL = Plan(0.08, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(5395)
LEVEL = -0.02                                       # the sea's surface, tile units above G
ZW = LEVEL / S                                      # the same in metres
WATER_COLOUR = '#3f9e98'
VX, VY = 2.5, 8.5                                   # the village's heart


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def shore(x):
    """The waterline, its y at x, metres."""
    return 1.0 + 1.5 * math.sin(x / 6.0 + 0.5) + 0.05 * x


# the sandbanks: centre, half-lengths, top above the water (m), seed
ISLES = [(-9.5, -6.0, 4.0, 1.5, 0.3, 1.0), (5.0, -12.5, 3.6, 1.3, 0.3, 2.0), (13.0, -3.5, 2.4, 1.1, 0.25, 3.0)]


def isle_f(x, y, isle):
    u, v = (x - isle[0]) / isle[2], (y - isle[1]) / isle[3]
    a, seed = math.atan2(v, u), isle[5]
    return 1.0 - math.hypot(u, v) / (1.0 + 0.1 * math.sin(3.0 * a + seed) + 0.06 * math.sin(5.0 * a + 2.0 * seed))


def main_f(x, y):
    return min(1.0, (y - shore(x)) / 4.0)


def landness(x, y):
    return max([main_f(x, y)] + [isle_f(x, y, i) for i in ISLES])


def on_bank(x, y):
    return max(isle_f(x, y, i) for i in ISLES) > main_f(x, y)


def dunes(x, y):
    """The land's top above the water (m): a flat beach, then crested dune ridges rising behind, calm round the village."""
    t = y - shore(x)
    ridge = 0.5 + 0.5 * math.sin(y / 2.2 + 0.7 * math.sin(x / 4.0) + 0.3 * math.sin(x / 1.7))
    calm = 1.0 - 0.6 * smooth(1.0 - math.hypot(x - VX, y - VY) / 7.0)
    return 0.5 + smooth((t - 2.5) / 4.0) * (0.6 + 4.6 * calm * ridge * ridge * (0.75 + 0.25 * math.sin(x / 7.0)))


def profile(f, top):
    """The height (m) across a shore: the seabed shelving up to the waterline, the land rising to its top."""
    if f > -0.25:
        return ZW - 0.3 + (top + 0.3) * smooth((f + 0.25) / 0.75)
    return ZW - 0.3 - 0.5 * smooth((-0.25 - f) / 0.4)


def height(x, y):
    """The ground, metres: dunes and beach, the sandbanks and the seabed; at the rim the land comes down to the turf
    top and the seabed up to just under the water, inside the turf's band."""
    z = max([profile(main_f(x, y), dunes(x, y))] + [profile(isle_f(x, y, i), i[4]) for i in ISLES])
    d = math.hypot(x, y)
    if z > 0.0:
        z *= smooth((PL.reach - 1.0 - d) / 4.0)
    if z < ZW - 0.1:
        z = ZW - 0.1 - (ZW - 0.1 - z) * smooth((PL.reach - 0.4 - d) / 3.0)
    return z


class Sea:
    """The shallow sea: its bed, level water to the base's edge in a flat matte cut, the pale beach along the
    waterline, the wet sand of the banks."""
    order = 1

    def __init__(self, land_):
        self.i_side = land_.mat(material('baWaterSide', sc._shade(WATER_COLOUR, 0.85), 0.75))
        self.i_bed = land_.mat(material('baBed', '#b8b08a', 0.9, vary='#ada47f', vary_scale=30.0))
        self.i_beach = land_.mat(material('baBeach', '#ecdcb6', 0.92, vary='#e2d0a8', vary_scale=40.0, bump=0.25, bump_scale=420.0))
        self.i_bank = land_.mat(material('baBank', '#d6c59a', 0.9, vary='#cbb98d', vary_scale=40.0, bump=0.3, bump_scale=420.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        rim = math.hypot(x, y) > sc.RIM_IN
        if z < LEVEL + (0.004 if rim else 0.002):
            return self.i_side if rim else self.i_bed
        if rim:
            return None
        X, Y = x / S, y / S
        if on_bank(X, Y):
            return self.i_bank
        if Y - shore(X) < 3.0 + 0.6 * math.sin(X / 2.5):
            return self.i_beach                         # the beach: a strip along the waterline, by distance, not height
        return None

    def clear(self, x, y, r):
        X, Y, R = x / S, y / S, r / S
        return min(height(X + i * R, Y + j * R) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))) > ZW + 1.0

    def dress(self):
        """The water, level from under the shores to the base's edge, and its section there down to the wood."""
        r_edge, nr, ns = PLINTH_R - 0.005, 200, 640
        bottom = -hq.TURF + 0.002
        mat = material('baWater', WATER_COLOUR, 0.1, vary=sc._shade(WATER_COLOUR, 1.1), vary_scale=7.0, bump=0.04, bump_scale=40.0, coat=0.5)
        cut = sc._water_cut('baWaterCut', WATER_COLOUR, LEVEL, bottom)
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


land = Land(base=lambda x, y: height(x / S, y / S) * S, grass=('#e3a965', '#d99f5d'), earth='#c98f52')
land.add(Sea(land))
land.build()
K = Kit(PL)


def gz(x, y, r=0.0):
    return land.ground(x * S, y * S, r * S) / S


def local(x0, y0, a, u, v):
    return x0 + u * math.cos(a) - v * math.sin(a), y0 + u * math.sin(a) + v * math.cos(a)


# ------------------------------------------------------------------ materials
HULL = material('baHull', '#3f6f8f', 0.6, vary='#386582', vary_scale=60)
WOODM = material('baWood', '#8a6a48', 0.85, vary='#7e6040', vary_scale=60)
SAIL = material('baSail', '#f4f0e6', 0.85)
WHITE = material('baPelican', '#f3f1ea', 0.75)
BILL = material('baBill', '#e2a640', 0.7)
CORMORANT = material('baCormorant', '#2d2f30', 0.7)
HERON = material('baHeron', '#808a92', 0.75)
DOLPHIN = material('baDolphin', '#6c7378', 0.45, coat=0.3)
FLOAT = material('baFloat', '#f1d24a', 0.6)
FISH = material('baMullet', '#c9d0d3', 0.35, coat=0.4)
CAMEL = material('baCamel', '#b88a55', 0.9, vary='#ab7e4b', vary_scale=200, bump=0.4, bump_scale=900)
SPOTS = []
BLOBS = {}
NECKS = []


def blob(mat, x, y, z, r, squash=1.0):
    BLOBS.setdefault(mat, []).append((PL.p(x, y, z), r * S, squash))


# ------------------------------------------------------------------ the village: low whitewashed houses, nomad tents
for hx, hy, w, d, h, role in ((-1.5, 6.0, 4.0, 3.2, 2.6, 'wall'), (3.0, 5.8, 3.8, 3.2, 2.5, 'ochre'), (7.3, 6.4, 3.8, 3.0, 2.5, 'wall'),
                              (0.8, 10.0, 4.0, 3.2, 2.6, 'ochre'), (5.3, 10.2, 3.8, 3.2, 2.4, 'wall'), (-4.5, 10.5, 3.6, 3.0, 2.4, 'wall')):
    z0 = gz(hx, hy, 0.6 * max(w, d))
    K.box(role, hx - w / 2, hy - d / 2, hx + w / 2, hy + d / 2, z0 - 0.6, z0 + h)
    K.box(role, hx - w / 2 - 0.1, hy - d / 2 - 0.1, hx + w / 2 + 0.1, hy + d / 2 + 0.1, z0 + h, z0 + h + 0.3)
    K.box(role, hx - w / 2 + 0.25, hy - d / 2 + 0.25, hx + w / 2 - 0.25, hy + d / 2 - 0.25, z0 + h - 0.1, z0 + h + 0.31)
    K.opening('dark', hx - 0.2 * w, hy - d / 2, z0, 0.9, 1.9, 0.0, -1.0, 'rect', 0.25)
    K.opening('dark', hx + 0.25 * w, hy - d / 2, z0 + 1.2, 0.6, 0.6, 0.0, -1.0, 'rect', 0.25)
    land.occupy(hx * S, hy * S, 0.7 * max(w, d) * S)
SPOTS += [(1.0, 4.0, gz(1.0, 4.0)), (5.3, 8.0, gz(5.3, 8.0)), (-3.4, 8.2, gz(-3.4, 8.2))]

for tx, ty in ((-8.0, 6.5), (-7.0, 10.8)):
    zt = gz(tx, ty, 2.0)
    K.prism_x('tent', tx - 2.2, tx + 2.2, [(ty - 1.8, zt - 0.2), (ty + 1.8, zt - 0.2), (ty, zt + 1.6)])
    K.prism_x('tentDark', tx - 2.22, tx - 2.18, [(ty - 0.6, zt - 0.1), (ty + 0.6, zt - 0.1), (ty, zt + 1.1)])
    land.occupy(tx * S, ty * S, 2.5 * S)


# ------------------------------------------------------------------ camels resting by the tents
def camel(x, y, a, couched):
    """A dromedary, couched with its legs folded under it or standing: its body, the hump, the long neck, its head."""
    z = gz(x, y, 1.0)
    zb = z + (0.7 if couched else 1.9)
    blob(CAMEL, x, y, zb, 0.95, 0.72)
    blob(CAMEL, *local(x, y, a, -0.1, 0.0), zb + 0.75, 0.55, 0.8)
    nx, ny = local(x, y, a, 1.0, 0.0)
    hx, hy = local(x, y, a, 1.75, 0.0)
    tube(f'camelNeck{x:.0f}', CAMEL, [PL.p(nx, ny, zb + 0.1), PL.p(*local(x, y, a, 1.5, 0.0), zb + 0.4), PL.p(hx, hy, zb + 1.2)], 0.2 * S)
    blob(CAMEL, *local(x, y, a, 1.95, 0.0), zb + 1.2, 0.3, 0.75)
    if not couched:
        for u in (-0.6, 0.6):
            for v in (-0.3, 0.3):
                lx, ly = local(x, y, a, u, v)
                tube(f'camelLeg{x:.0f}_{u:.1f}_{v:.1f}', CAMEL, [PL.p(lx, ly, z - 0.1), PL.p(lx, ly, zb - 0.3)], 0.1 * S)
    land.occupy(x * S, y * S, 1.8 * S)


camel(-10.5, 3.5, 0.5, True)
camel(-3.0, 13.5, -0.3, False)
SPOTS += [(-9.0, 2.2, gz(-9.0, 2.2))]


# ------------------------------------------------------------------ lanches: two under sail, two drawn up on the beach
def hull(name, x, y, a, L, B, D, rise, zb):
    """A lanche's wooden hull, pointed at both ends, its sheer sweeping up to bow and stern, open inside; floating
    with its waterline at zb (m)."""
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


def lanche_sailing(name, x, y, a, crew):
    """A lanche running under its lateen sail: the long yard slung from the mast, low at the bow and high aft, the
    great white triangle of the sail between yard and clew."""
    hull(name, x, y, a, 8.0, 2.2, 1.0, 0.6, ZW)
    mx, my = local(x, y, a, 0.8, 0.0)
    tube(f'{name}Mast', WOODM, [PL.p(mx, my, ZW), PL.p(mx, my, ZW + 5.8)], 0.11 * S)
    tack, peak, clew = (local(x, y, a, 3.6, 0.0), ZW + 1.2), (local(x, y, a, -3.0, 0.7), ZW + 8.4), (local(x, y, a, -3.4, 0.7), ZW + 1.5)
    tube(f'{name}Yard', WOODM, [PL.p(*tack[0], tack[1]), PL.p(*peak[0], peak[1] + 0.2)], 0.08 * S)
    sc._mesh(f'{name}Sail', [tuple(PL.p(*c[0], c[1])) for c in (tack, peak, clew)], [(0, 1, 2)], [SAIL], smooth=False)
    SPOTS.extend((*local(x, y, a, u, 0.0), ZW + 0.2) for u in crew)


lanche_sailing('lancheWest', -4.5, -13.5, math.pi + 0.25, (-2.4, 1.8))
lanche_sailing('lancheNorth', 9.5, -8.5, 2.5, (-2.2,))

BX, BA = 11.5, 0.15                                 # a third lanche drawn up side-on along the beach, its sail furled on the yard
BY = shore(BX) + 1.4
zb = gz(BX, BY, 1.0) + 0.3
hull('lancheBeached', BX, BY, BA, 6.5, 2.0, 0.9, 0.5, zb)
mx, my = local(BX, BY, BA, 0.7, 0.0)
tube('lancheBeachedMast', WOODM, [PL.p(mx, my, zb), PL.p(mx, my, zb + 4.4)], 0.1 * S)
tube('lancheBeachedYard', WOODM, [PL.p(*local(BX, BY, BA, 2.9, 0.2), zb + 1.1), PL.p(*local(BX, BY, BA, -2.6, 0.2), zb + 4.9)], 0.07 * S)
tube('lancheFurled', SAIL, [PL.p(*local(BX, BY, BA, 2.3, 0.32), zb + 1.5), PL.p(*local(BX, BY, BA, -1.9, 0.32), zb + 4.4)], 0.17 * S)
land.occupy(BX * S, BY * S, 2.6 * S)
SPOTS += [(9.4, shore(9.4) + 0.8, gz(9.4, shore(9.4) + 0.8))]

# ------------------------------------------------------------------ the Imraguen fishing with the dolphins
NX, NY, NR = -0.5, -4.0, 3.0
for k in range(13):                                 # the net's floats in an arc on the seaward side
    a = math.pi + math.pi * k / 12
    blob(FLOAT, NX + NR * math.cos(a), NY + NR * math.sin(a), ZW - 0.05, 0.2, 0.8)
for x, y in ((-3.2, -1.0), (-1.6, -1.9), (0.2, -2.2), (2.0, -1.9), (3.4, -1.0)):
    SPOTS.append((x, y, ZW - 0.55))                 # the fishermen wade waist deep behind the net
for k in range(10):                                 # mullet leaping inside the net
    a, r = rng.uniform(math.pi, 2 * math.pi), rng.uniform(0.4, 2.5)
    blob(FISH, NX + r * math.cos(a), NY + r * math.sin(a), ZW + rng.uniform(0.2, 0.8), 0.15, 0.5)
for k, (x, y, a) in enumerate(((-2.5, -8.4, 0.4), (1.5, -9.0, 2.7), (4.2, -6.6, 2.1))):    # dolphins arching as they drive the shoal in
    for u, r, rise in ((-1.3, 0.24, -0.1), (-0.8, 0.4, 0.25), (-0.2, 0.55, 0.55), (0.45, 0.58, 0.62), (1.0, 0.45, 0.4), (1.45, 0.25, 0.0)):
        blob(DOLPHIN, *local(x, y, a, u, 0.0), ZW + rise, r, 0.8)
    fx, fy = local(x, y, a, 0.05, 0.0)
    K.turned_box('fin', fx, fy, 0.6, 0.1, ZW + 0.9, ZW + 1.6, a)
    tx, ty = local(x, y, a, -1.6, 0.0)
    K.turned_box('fin', tx, ty, 0.3, 1.3, ZW - 0.05, ZW + 0.2, a)


# ------------------------------------------------------------------ the birds: rafts of pelicans, the banks' herons and cormorants
def pelican(x, y, z, a, afloat):
    """A great white pelican, drawn large: its body, the black wingtips folded at its tail, its head, the long
    yellow bill."""
    zb = z + (0.2 if afloat else 0.8)
    blob(WHITE, x, y, zb, 0.85, 0.68)
    blob(CORMORANT, *local(x, y, a, -0.75, 0.0), zb + 0.2, 0.3, 0.6)
    hx, hy = local(x, y, a, 0.75, 0.0)
    blob(WHITE, hx, hy, zb + 0.75, 0.32)
    NECKS.append((BILL, [PL.p(*local(x, y, a, 0.95, 0.0), zb + 0.72), PL.p(*local(x, y, a, 1.75, 0.0), zb + 0.5)], 0.12 * S))


def flock(cx, cy, n, spread, seed, place, gap=1.0):
    """`n` birds packed close round (cx, cy), `gap` apart, each set down by `place(x, y, a)` where it finds room."""
    pr = random.Random(seed)
    placed, tries = [], 0
    while len(placed) < n and tries < 80 * n:
        x, y = cx + pr.gauss(0.0, spread), cy + pr.gauss(0.0, 0.7 * spread)
        tries += 1
        if place(x, y, None) and all(math.hypot(x - px, y - py) > gap for px, py in placed):
            placed.append((x, y))
            place(x, y, pr.uniform(0.0, 2 * math.pi))


def raft(x, y, a):
    ok = landness(x, y) < -0.15 and PL.r(x, y) < PL.reach - 1.2
    if ok and a is not None:
        pelican(x, y, ZW, a, True)
    return ok


def bank_bird(isle, kind):
    def place(x, y, a):
        ok = isle_f(x, y, isle) > 0.3
        if ok and a is not None:
            z = gz(x, y)
            if kind == 'pelican':
                pelican(x, y, z, a, False)
            elif kind == 'cormorant':
                blob(CORMORANT, x, y, z + 0.5, 0.3, 0.9)
                blob(CORMORANT, *local(x, y, a, 0.12, 0.0), z + 0.95, 0.13)
            else:
                blob(HERON, x, y, z + 0.9, 0.32, 0.8)
                blob(HERON, *local(x, y, a, 0.3, 0.0), z + 1.5, 0.12)
                NECKS.append((HERON, [PL.p(*local(x, y, a, 0.18, 0.0), z + 1.05), PL.p(*local(x, y, a, 0.3, 0.0), z + 1.45)], 0.05 * S))
                for s in (-1, 1):
                    lx, ly = local(x, y, a, 0.0, 0.08 * s)
                    NECKS.append((CORMORANT, [PL.p(lx, ly, z - 0.05), PL.p(lx, ly, z + 0.7)], 0.025 * S))
        return ok
    return place


flock(-8.0, -11.0, 7, 1.2, 61, raft, gap=1.8)                     # fewer, bigger pelicans in tight rafts
flock(2.5, -16.0, 6, 1.1, 62, raft, gap=1.8)
flock(5.0, -12.5, 5, 1.4, 63, bank_bird(ISLES[1], 'pelican'), gap=1.8)
flock(13.0, -3.5, 3, 0.9, 64, bank_bird(ISLES[2], 'pelican'), gap=1.8)
flock(-9.5, -6.0, 7, 1.8, 65, bank_bird(ISLES[0], 'cormorant'))
flock(-10.5, -6.2, 3, 1.6, 66, bank_bird(ISLES[0], 'heron'))
for mat, els in BLOBS.items():
    blob_cloud(f'{mat.name}Blobs', mat, els, subdivisions=2)
for k, (mat, pts, r) in enumerate(NECKS):
    tube(f'birdNeck{k}', mat, pts, r)

# ------------------------------------------------------------------ dune grass, a few acacias
ACACIA = ('#7d8a4a', '#8a9652', '#717f43')
wood(land, (-0.75, 0.75, 0.1), kind='broadleaf', size=0.06, cap=3, seed=71, colours=ACACIA)
wood(land, (0.9, 0.55, 0.09), kind='broadleaf', size=0.06, cap=2, seed=72, colours=ACACIA)
grass_drifts(land, lambda x, y: (y / S - shore(x / S) - 3.5) / 3.0, size=0.03, cap=200, seed=73, colours=('#b9b07a', '#a8a06c', '#c4ba84'))

K.people(SPOTS, PL.people_scale(1.0), seed=5395)
K.build({'wall': material('baWall', '#ebe1cc', 0.85, vary='#e2d6bf', vary_scale=40),
         'ochre': material('baOchre', '#d4b27c', 0.85, vary='#c9a671', vary_scale=40),
         'dark': material('baDark', '#2b2622', 0.85), 'tent': material('baTent', '#d9cdb6', 0.9, vary='#cfc2a9', vary_scale=60),
         'tentDark': material('baTentDoor', '#3a3128', 0.9), 'fin': DOLPHIN})

R_TURN = Matrix.Rotation(math.radians(-32.0), 4, 'Z')   # the sea, its banks and boats to the camera, the dunes behind
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('banc-d-arguin-national-park')
