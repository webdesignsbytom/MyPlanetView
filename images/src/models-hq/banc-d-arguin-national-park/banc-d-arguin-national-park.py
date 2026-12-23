# Banc d'Arguin National Park, Mauritania, in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres
# and kept low: where the Sahara meets the Atlantic, as a museum model. Golden dunes run down to a pale beach and a
# shallow green-blue sea where low sandbanks lie awash, crowded with white pelicans, grey herons and cormorants. In
# the shallows the Imraguen fishermen wade in an arc behind their net as dolphins drive the mullet in to them; a lanche,
# the Imraguen sailing boat, runs past under its lateen sail and two more are drawn up below the village of low
# whitewashed houses and nomad tents. Camels rest by the tents on the dunes.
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
PL = Plan(0.05, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(5395)
LEVEL = -0.02                                       # the sea's surface, tile units above G
ZW = LEVEL / S                                      # the same in metres
WATER_COLOUR = '#3f9e98'
VX, VY = 12.0, 11.0                                 # the village's heart


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def shore(x):
    """The waterline, its y at x, metres."""
    return 1.0 + 2.5 * math.sin(x / 9.0 + 0.5) + 0.06 * x


# the sandbanks: centre, half-lengths, top above the water (m), seed
ISLES = [(-12.0, -13.0, 7.5, 2.4, 0.35, 1.0), (9.0, -19.0, 6.5, 2.2, 0.35, 2.0), (21.0, -7.0, 4.2, 1.8, 0.3, 3.0)]


def isle_f(x, y, isle):
    u, v = (x - isle[0]) / isle[2], (y - isle[1]) / isle[3]
    a, seed = math.atan2(v, u), isle[5]
    return 1.0 - math.hypot(u, v) / (1.0 + 0.1 * math.sin(3.0 * a + seed) + 0.06 * math.sin(5.0 * a + 2.0 * seed))


def main_f(x, y):
    return min(1.0, (y - shore(x)) / 6.0)


def landness(x, y):
    return max([main_f(x, y)] + [isle_f(x, y, i) for i in ISLES])


def on_bank(x, y):
    return max(isle_f(x, y, i) for i in ISLES) > main_f(x, y)


def dunes(x, y):
    """The land's top above the water (m): a flat beach, then dune ridges rising behind, gentler round the village."""
    t = y - shore(x)
    ridge = 0.5 + 0.5 * math.sin(y / 3.4 + 0.7 * math.sin(x / 6.0) + 0.3 * math.sin(x / 2.3))
    calm = 1.0 - 0.8 * smooth(1.0 - math.hypot(x - VX, y - VY) / 10.0)
    return 0.9 + smooth((t - 5.0) / 8.0) * (0.8 + 2.4 * calm * ridge * ridge * (0.75 + 0.25 * math.sin(x / 11.0)))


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
        z *= smooth((PL.reach - 1.0 - d) / 6.0)
    if z < ZW - 0.15:
        z = ZW - 0.15 - (ZW - 0.15 - z) * smooth((PL.reach - 0.5 - d) / 5.0)
    return z


class Sea:
    """The shallow sea: its bed, level water to the base's edge in a flat matte cut, the pale beach, the wet sand of
    the banks."""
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
        if on_bank(x / S, y / S):
            return self.i_bank
        if z < LEVEL + 1.3 * S:
            return self.i_beach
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


land = Land(base=lambda x, y: height(x / S, y / S) * S, grass=('#e0b779', '#d8ad6f'), earth='#c99f68')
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
SAIL = material('baSail', '#f1ece0', 0.85)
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


def blob(mat, x, y, z, r, squash=1.0):
    BLOBS.setdefault(mat, []).append((PL.p(x, y, z), r * S, squash))


# ------------------------------------------------------------------ the village: low whitewashed houses, nomad tents
for hx, hy, w, d, h, role in ((7.0, 9.0, 5.0, 4.0, 3.0, 'wall'), (12.5, 8.6, 4.5, 4.0, 2.8, 'ochre'), (17.0, 10.0, 4.0, 3.5, 2.8, 'wall'),
                              (9.5, 13.8, 5.0, 4.0, 3.0, 'ochre'), (14.8, 14.6, 4.0, 3.5, 2.6, 'wall')):
    z0 = gz(hx, hy, 0.6 * max(w, d))
    K.box(role, hx - w / 2, hy - d / 2, hx + w / 2, hy + d / 2, z0 - 0.6, z0 + h)
    K.box(role, hx - w / 2 - 0.1, hy - d / 2 - 0.1, hx + w / 2 + 0.1, hy + d / 2 + 0.1, z0 + h, z0 + h + 0.3)
    K.box(role, hx - w / 2 + 0.25, hy - d / 2 + 0.25, hx + w / 2 - 0.25, hy + d / 2 - 0.25, z0 + h - 0.1, z0 + h + 0.31)
    K.opening('dark', hx - 0.2 * w, hy - d / 2, z0, 0.9, 1.9, 0.0, -1.0, 'rect', 0.25)
    K.opening('dark', hx + 0.25 * w, hy - d / 2, z0 + 1.2, 0.6, 0.6, 0.0, -1.0, 'rect', 0.25)
    land.occupy(hx * S, hy * S, 0.7 * max(w, d) * S)
SPOTS += [(10.0, 6.4, gz(10.0, 6.4)), (14.6, 11.8, gz(14.6, 11.8)), (5.0, 11.5, gz(5.0, 11.5))]

for tx, ty in ((1.5, 9.5), (4.0, 14.5)):
    zt = gz(tx, ty, 2.5)
    K.prism_x('tent', tx - 2.8, tx + 2.8, [(ty - 2.2, zt - 0.2), (ty + 2.2, zt - 0.2), (ty, zt + 1.9)])
    K.prism_x('tentDark', tx - 2.82, tx - 2.78, [(ty - 0.7, zt - 0.1), (ty + 0.7, zt - 0.1), (ty, zt + 1.3)])
    land.occupy(tx * S, ty * S, 3.0 * S)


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


camel(-2.5, 13.0, 0.4, True)
camel(-6.0, 11.0, -0.3, False)
SPOTS += [(-4.3, 12.5, gz(-4.3, 12.5))]


# ------------------------------------------------------------------ lanches: two drawn up, one under sail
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


for k, (bx, ba) in enumerate(((5.5, -1.35), (9.0, -1.75))):           # drawn up on the beach, sails furled along their yards
    by = shore(bx) + 1.6
    zb = gz(bx, by, 1.0) + 0.3
    hull(f'lancheBeached{k}', bx, by, ba, 8.0, 2.2, 1.0, 0.6, zb)
    mx, my = local(bx, by, ba, 0.8, 0.0)
    tube(f'lancheMast{k}', WOODM, [PL.p(mx, my, zb), PL.p(mx, my, zb + 5.0)], 0.1 * S)
    ax, ay = local(bx, by, ba, 3.4, 0.2)
    cx, cy = local(bx, by, ba, -3.0, 0.2)
    tube(f'lancheYard{k}', WOODM, [PL.p(ax, ay, zb + 1.2), PL.p(cx, cy, zb + 5.6)], 0.07 * S)
    tube(f'lancheFurled{k}', SAIL, [PL.p(*local(bx, by, ba, 2.6, 0.32), zb + 1.6), PL.p(*local(bx, by, ba, -2.2, 0.32), zb + 5.0)], 0.18 * S)
    land.occupy(bx * S, by * S, 3.0 * S)
SPOTS += [(7.5, shore(7.5) + 0.6, gz(7.5, shore(7.5) + 0.6))]

LX, LY, LA = -5.0, -21.0, math.pi + 0.2
hull('lancheSailing', LX, LY, LA, 8.0, 2.2, 1.0, 0.6, ZW)
mx, my = local(LX, LY, LA, 0.8, 0.0)
tube('lancheSailingMast', WOODM, [PL.p(mx, my, ZW), PL.p(mx, my, ZW + 5.5)], 0.1 * S)
tack, peak, clew = (local(LX, LY, LA, 3.3, 0.0), ZW + 1.3), (local(LX, LY, LA, -2.8, 0.6), ZW + 7.8), (local(LX, LY, LA, -3.3, 0.6), ZW + 1.6)
tube('lancheSailingYard', WOODM, [PL.p(*tack[0], tack[1]), PL.p(*peak[0], peak[1] + 0.2)], 0.07 * S)
sc._mesh('lateenSail', [tuple(PL.p(*c[0], c[1])) for c in (tack, peak, clew)], [(0, 1, 2)], [SAIL], smooth=False)
SPOTS += [(*local(LX, LY, LA, -2.4, 0.0), ZW + 0.2), (*local(LX, LY, LA, 1.8, 0.0), ZW + 0.2)]

# ------------------------------------------------------------------ the Imraguen fishing with the dolphins
NX, NY, NR = 1.0, -8.0, 4.5
for k in range(15):                                 # the net's floats in an arc on the seaward side
    a = math.pi + math.pi * k / 14
    blob(FLOAT, NX + NR * math.cos(a), NY + NR * math.sin(a), ZW - 0.05, 0.22, 0.8)
for x, y in ((-3.0, -2.2), (-0.8, -3.6), (1.4, -4.2), (3.6, -3.8), (5.4, -2.6)):
    SPOTS.append((x, y, ZW - 0.75))                 # the fishermen wade waist deep behind the net
for k in range(10):                                 # mullet leaping inside the net
    a, r = rng.uniform(math.pi, 2 * math.pi), rng.uniform(0.5, 3.6)
    blob(FISH, NX + r * math.cos(a), NY + r * math.sin(a), ZW + rng.uniform(0.2, 0.9), 0.17, 0.5)
for k, (x, y, a) in enumerate(((-1.5, -13.5, 0.3), (3.5, -14.0, 2.6), (6.5, -11.5, 2.0))):   # dolphins driving the shoal shoreward
    for u, r, rise in ((-0.9, 0.3, 0.05), (-0.4, 0.45, 0.25), (0.15, 0.5, 0.35), (0.7, 0.4, 0.25), (1.1, 0.24, 0.05)):
        blob(DOLPHIN, *local(x, y, a, u, 0.0), ZW + rise, r, 0.8)
    fx, fy = local(x, y, a, -0.05, 0.0)
    K.turned_box('fin', fx, fy, 0.5, 0.08, ZW + 0.5, ZW + 1.05, a)

# ------------------------------------------------------------------ the birds on the sandbanks
NECKS = []


def bird_on(isle, n, kind, seed):
    """`n` birds of a kind standing on a sandbank, clear of each other."""
    pr = random.Random(seed)
    placed, tries = [], 0
    while len(placed) < n and tries < 60 * n:
        x, y = isle[0] + pr.uniform(-0.8, 0.8) * isle[2], isle[1] + pr.uniform(-0.7, 0.7) * isle[3]
        tries += 1
        if isle_f(x, y, isle) > 0.3 and all(math.hypot(x - px, y - py) > 0.9 for px, py in placed):
            placed.append((x, y))
            z, a = gz(x, y), pr.uniform(0.0, 2 * math.pi)
            if kind == 'pelican':
                blob(WHITE, x, y, z + 0.55, 0.5, 0.75)
                blob(WHITE, *local(x, y, a, 0.45, 0.0), z + 1.0, 0.2)
                NECKS.append((BILL, [PL.p(*local(x, y, a, 0.55, 0.0), z + 0.98), PL.p(*local(x, y, a, 1.05, 0.0), z + 0.85)], 0.07 * S))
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


bird_on(ISLES[1], 14, 'pelican', 61)
bird_on(ISLES[2], 8, 'pelican', 62)
bird_on(ISLES[0], 9, 'cormorant', 63)
bird_on(ISLES[0], 4, 'heron', 64)
for mat, els in BLOBS.items():
    blob_cloud(f'{mat.name}Blobs', mat, els, subdivisions=2)
for k, (mat, pts, r) in enumerate(NECKS):
    tube(f'birdNeck{k}', mat, pts, r)

# ------------------------------------------------------------------ dune grass, a few acacias
wood(land, (-0.95, 0.55, 0.14), kind='broadleaf', size=0.05, cap=4, seed=71, colours=('#7d8a4a', '#8a9652', '#717f43'))
wood(land, (0.2, 1.1, 0.12), kind='broadleaf', size=0.05, cap=3, seed=72, colours=('#7d8a4a', '#8a9652', '#717f43'))
grass_drifts(land, lambda x, y: (y / S - shore(x / S) - 4.0) / 6.0, size=0.026, cap=220, seed=73, colours=('#b9b07a', '#a8a06c', '#c4ba84'))

K.people(SPOTS, PL.people_scale(1.5), seed=5395)
K.build({'wall': material('baWall', '#ebe1cc', 0.85, vary='#e2d6bf', vary_scale=40), 'ochre': material('baOchre', '#d4b27c', 0.85, vary='#c9a671',
                                                                                                    vary_scale=40),
         'dark': material('baDark', '#2b2622', 0.85), 'tent': material('baTent', '#d9cdb6', 0.9, vary='#cfc2a9', vary_scale=60),
         'tentDark': material('baTentDoor', '#3a3128', 0.9), 'fin': DOLPHIN})

R_TURN = Matrix.Rotation(math.radians(-32.0), 4, 'Z')   # the sea and its banks to the camera, the dunes behind
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('banc-d-arguin-national-park')
