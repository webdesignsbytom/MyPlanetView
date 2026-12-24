# Zagori in the high-quality look (hq.py, parts.py, scenery.py): the Kalogeriko (Plakida) bridge near Kipoi,
# the region's best-known bridge, three round arches of grey schist rubble across the Bagiotikos, its deck
# humping up over each arch and dipping over the piers, the voussoirs of each ring standing proud of the
# coursed spandrels, low kerb parapets, the cobbled treads of the kalderimi running over it and on up the
# banks; the turquoise stream winding through its wide pale pebble bed with boulders in groups; rocky banks
# where the abutments sit; plane trees by the water and oak and black pine on the slopes in groves; a stone
# house with its slate roof on the bank; walkers on the bridge and the paths.
# The ground is one piece with the base.
# Run: blender -b --factory-startup -P zagori.py -- zagori-1024.png 1024 zagori.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from scenery import RIM_IN
from mathutils import noise as mnoise

import time
T0 = time.time()
setup(base=False)
S = 0.034
PK = Plan(S)
TH = math.radians(-18.0)                      # the bridge's line, its downstream face turned to the camera
CT, ST = math.cos(TH), math.sin(TH)
rng = random.Random(2712111)

SPRING = 1.5                                  # the arches spring this high (metres above the base's top)
RING = 0.9                                    # the voussoirs' depth
HALF_W = 1.5                                  # half the bridge's width
ARCHES = [(-17.2, 6.75, 9.75), (0.0, 7.25, 10.25), (17.2, 6.75, 9.75)]   # middle, half span, deck height over its crown
PIERS = [(-10.45, -7.25), (7.25, 10.45)]
END = 31.0                                    # the bridge's body runs into the banks to here


def to_tile(u, v):
    return ((u * CT - v * ST) * S, (u * ST + v * CT) * S)


def to_local(x, y):
    u, v = x / S, y / S
    return (u * CT + v * ST, -u * ST + v * CT)


def N(x, y, z=0.0):
    return mnoise.noise(Vector((x, y, z)))


def deck(u):
    """The deck's height: a hump over each arch, dipping over the piers, ramping down onto the banks."""
    hump = max(z - 2.3 * ((u - c) / r) ** 2 for c, r, z in ARCHES)
    return max(hump, 6.4 + (END - abs(u)) * 0.15)


# ------------------------------------------------------------------ the ground: banks, pebble bed, kalderimi
def bank(u, v):
    """Metres above the base's top: the pebble bed, the rocky banks where the abutments sit, the slopes above."""
    d = abs(u) + 3.5 * N(v * 0.05, u * 0.01, 1.0) * sst(6.0, 20.0, abs(v))
    w = 5.5 + 9.0 * sst(8.0, 25.0, abs(v))                # steep and rocky where the abutments sit, softer slopes away from them
    z = 0.6 + 6.0 * sst(23.5, 23.5 + w, d) + 3.5 * sst(29.0, 40.0, d) + 0.25 * N(u * 0.15, v * 0.15, 2.0) * sst(20.0, 30.0, d)
    return z


def base(x, y):
    u, v = to_local(x, y)
    return S * bank(u, v) * (1.0 - sst(1.2, 1.45, math.hypot(x, y)))


PATHS = [[(-END + 1.0, 0.0), (-36.0, 1.5), (-41.0, 6.0)], [(END - 1.0, 0.0), (36.0, -1.0), (42.0, -6.5)]]


def seg_d(u, v, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((u - a[0]) * dx + (v - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(u - a[0] - t * dx, v - a[1] - t * dy), t


def path_in(u, v, x, y):
    """How far inside a kalderimi's edge (metres): 1.2 m half-wide, tapering out before the rim."""
    w = 1.2 * (1.0 - sst(1.12, 1.32, math.hypot(x, y)))
    return max(w - seg_d(u, v, a, b)[0] for p in PATHS for a, b in zip(p, p[1:]))


class Site:
    """The pale pebble bed between the banks, bare rock on the steep banks, the kalderimi's cobbles."""
    order = 0

    def __init__(self, land):
        self.pebble = land.mat(material('zgPebbles', '#c9c4b8', 0.95, vary='#b5afa2', vary_scale=1.0 / (0.6 * S), bump=0.6, bump_scale=1.0 / (0.08 * S)))
        self.rock = land.mat(scenery_rock('zgBankRock', '#8f877b', dark='#81796d', scale=0.05, bump=0.7))
        self.cobble = land.mat(masonry('zgCobble', '#a29d92', '#6c675f', scale=1.0 / (0.35 * S), vary='#b2ada2'))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if math.hypot(x, y) > RIM_IN:
            return None
        u, v = to_local(x, y)
        if path_in(u, v, x, y) > 0.0:
            return self.cobble
        if nzv < 0.72:
            return self.rock
        if z < S * 1.1 and river.local(x, y)[1] < 0.3 + 0.05 * N(x * 4.0, y * 4.0, 4.0):
            return self.pebble
        return None

    def clear(self, x, y, r):
        u, v = to_local(x, y)
        m = r / S
        if river.local(x, y)[1] < 0.36 + r:
            return False                                  # the stream and its pebbles
        if abs(v) < HALF_W + 4.0 + m and abs(u) < END + 1.0:
            return False                                  # the bridge
        return path_in(u, v, x, y) < -(1.0 + m)

    def dress(self):
        pass


land = Land(base=base, grass=('#6f8f45', '#7b9a4f'), earth='#7d6a52')
site = land.add(Site(land))
river = meander_river(land, [to_tile(4.0, 45.0), to_tile(1.0, 14.0), to_tile(0.0, 0.0), to_tile(-2.0, -16.0), to_tile(-6.0, -45.0)],
                      width=0.3, depth=0.03, level=-0.02, wiggle=0.45, seed=27, bar='pebble', reeds=30, riffles=2, colour='#4f9089')
land.build(rings=340, segs=1100)
print('STAGE built', round(time.time() - T0, 1))


def zg(u, v):
    return land.z(*to_tile(u, v)) / S


# ------------------------------------------------------------------ materials
RUBBLE = cavity(rubble('zgRubble', '#8c8478', '#4f4a43', 0.7, 0.28, S, vary='#a0978a'), 0.025, 0.55)
VOUSSOIRS = [cavity(material(f'zgVoussoir{k}', c, 0.85, vary=v, vary_scale=1.0 / (0.6 * S), bump=0.4, bump_scale=1.0 / (0.06 * S)), 0.02, 0.55)
             for k, (c, v) in enumerate((('#9a9285', '#918a7d'), ('#888073', '#7f7869'), ('#a59d90', '#9c9487')))]
KERB = cavity(material('zgKerb', '#958d80', 0.85, vary='#8a8276', vary_scale=1.0 / (0.6 * S), bump=0.4, bump_scale=1.0 / (0.06 * S)), 0.02, 0.55)
COBBLE = masonry('zgDeckCobble', '#9f998d', '#625d55', scale=1.0 / (0.3 * S), vary='#aea89c')
SLATE = cavity(rubble('zgSlate', '#77746e', '#4a4744', 0.9, 0.45, S, vary='#8a8781', joint=0.1), 0.02, 0.5)
WOOD = cavity(material('zgWood', '#5e4430', 0.8, vary='#523b2a', vary_scale=1.0 / (0.5 * S)), 0.02, 0.5)
GLASS = material('zgGlass', '#2c3034', 0.4)
MATS = {'rubble': RUBBLE, 'kerb': KERB, 'cobble': COBBLE, 'slate': SLATE, 'wood': WOOD, 'glass': GLASS, 'door': WOOD}


def place(build, z=0.0):
    """Builds a piece in the bridge's own frame, turns it into the scene's and sets it z (tile units) up."""
    before = set(bpy.data.objects)
    build()
    mw = Matrix.Translation((0.0, 0.0, z)) @ Matrix.Rotation(TH, 4, 'Z')
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = mw @ ob.matrix_world


# ------------------------------------------------------------------ the bridge
def bridge():
    K = Kit(PK)
    # the body in elevation, its arches cut at the backs of the rings, the piers and abutments running down into the bed
    outline = [(-END, -2.0), (-23.95, -2.0), (-23.95, SPRING)]
    for i, (c, r, _) in enumerate(ARCHES):
        ro = r + RING
        if i:
            outline += [(c - r, -2.0), (c - r, SPRING)]
        outline += [(c - ro, SPRING)] + [(c - ro * math.cos(math.pi * k / 40), SPRING + ro * math.sin(math.pi * k / 40)) for k in range(1, 40)] + [(c + ro, SPRING)]
        outline += [(c + r, SPRING), (c + r, -2.0)]
    outline += [(END, -2.0)]
    us = [END - 0.5 * k for k in range(int(2 * END / 0.5) + 1)]
    outline += [(u, deck(u) - 0.25) for u in us]
    K.prism_y('rubble', -HALF_W, HALF_W, outline)
    K.build(MATS)
    # the voussoirs of each ring, standing a little proud of both faces, three shades of stone
    rings = [bmesh.new(), bmesh.new(), bmesh.new()]
    for c, r, _ in ARCHES:
        n = 29
        for i in range(n):
            a0, a1 = math.pi * (i + 0.05) / n, math.pi * (i + 0.95) / n
            ro = r + RING * rng.uniform(0.92, 1.0)
            bm = rings[rng.randrange(3)]
            pts = [PK.p(c - rr * math.cos(a), yy, SPRING + rr * math.sin(a)) for yy in (-HALF_W - 0.08, HALF_W + 0.08)
                   for a, rr in ((a0, r), (a1, r), (a1, ro), (a0, ro))]
            vs = [bm.verts.new(p) for p in pts]
            for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                bm.faces.new([vs[j] for j in f])
    for k, bm in enumerate(rings):
        finish(f'zgRing{k}', bm, VOUSSOIRS[k], smooth_sides=False)
    # the low kerb parapets along both edges, following the deck
    ks = [u for u in us if abs(u) < END - 2.5]
    for k, s_ in enumerate((-1.0, 1.0)):
        loft(f'zgKerb{k}', KERB, [[PK.p(u, s_ * (HALF_W + 0.04), deck(u) - 0.35), PK.p(u, s_ * (HALF_W - 0.34), deck(u) - 0.35),
                                    PK.p(u, s_ * (HALF_W - 0.34), deck(u) + 0.42), PK.p(u, s_ * (HALF_W + 0.04), deck(u) + 0.42)] for u in ks],
             cap=True, smooth=False)
    # the cobbled treads of the kalderimi
    K2 = Kit(PK)
    u = -END + 2.5
    while u < END - 2.5 - 0.01:
        z = deck(u + 0.35) - 0.05
        K2.box('cobble', u, -HALF_W + 0.37, u + 0.7, HALF_W - 0.37, z - 0.6, z)
        u += 0.7
    K2.build(MATS)


place(bridge)
print('STAGE bridge', round(time.time() - T0, 1))


# ------------------------------------------------------------------ a stone house with its slate roof on the left bank, behind
def house():
    K = Kit(PK)
    u0, u1, v0, v1 = -33.5, -27.5, 10.0, 15.0
    z0 = min(zg(u, v) for u in (u0, u1) for v in (v0, v1)) - 0.8
    eave = max(zg(u, v) for u in (u0, u1) for v in (v0, v1)) + 5.2
    K.box('rubble', u0, v0, u1, v1, z0, eave)
    K.hip('slate', u0, v0, u1, v1, eave, 2.2, over=0.45)
    K.box('rubble', u1 - 2.1, v0 + 3.2, u1 - 1.2, v0 + 4.1, eave, eave + 2.9)
    K.window((u0 + u1) / 2 - 1.5, v0, zg((u0 + u1) / 2 - 1.5, v0), 1.0, 2.0, 0.0, -1.0, frame='wood', glass='door', sill=False, bars=False)
    for uw in ((u0 + u1) / 2 + 1.3, (u0 + u1) / 2 - 1.5):
        K.window(uw, v0, z0 + 3.9, 0.8, 1.0, 0.0, -1.0, frame='wood', glass='glass', sill=True, bars=True)
    K.window(u0, (v0 + v1) / 2, z0 + 3.9, 0.8, 1.0, -1.0, 0.0, frame='wood', glass='glass', sill=True, bars=True)
    K.build(MATS)


place(house)
print('STAGE house', round(time.time() - T0, 1))


# ------------------------------------------------------------------ boulders in groups in the bed
BOULDERS = [bmesh.new(), bmesh.new()]


def boulder(bm, u, v, s):
    z = zg(u, v) - 0.35 * s
    verts = []
    while len(verts) < 14:
        a, b, f = rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.random()
        shrink = 1.0 - 0.35 * (abs(a) + abs(b)) * f
        verts.append(bm.verts.new(PK.p(u + a * s * shrink, v + b * 0.8 * s * shrink, z + f * 0.7 * s)))
    hull = bmesh.ops.convex_hull(bm, input=verts)
    spare = dict.fromkeys(g for g in hull['geom_interior'] + hull['geom_unused'] if isinstance(g, bmesh.types.BMVert))
    bmesh.ops.delete(bm, geom=list(spare), context='VERTS')


for gu, gv, n in ((-16.0, 12.0, 5), (14.0, -11.0, 4), (19.0, 15.0, 4), (-19.0, -13.0, 5), (-5.0, 22.0, 3)):
    for k in range(n):
        u, v = gu + rng.uniform(-3.0, 3.0), gv + rng.uniform(-2.5, 2.5)
        x, y = to_tile(u, v)
        if math.hypot(x, y) < 1.2:
            boulder(BOULDERS[k % 2], u, v, rng.uniform(0.8, 2.0))
finish('zgBoulders', BOULDERS[0], material('zgBoulder', '#aaa59a', 0.85, vary='#9c978c', vary_scale=20, bump=0.6, bump_scale=200), smooth_sides=False)
finish('zgBouldersDark', BOULDERS[1], material('zgBoulderDark', '#8f8a80', 0.85, vary='#837e75', vary_scale=20, bump=0.6, bump_scale=200), smooth_sides=False)


# ------------------------------------------------------------------ plane trees by the water, oak and black pine on the slopes, the meadow, the walkers
def groves(groups):
    pts = [(*to_tile(u, v), r * S) for u, v, r in groups]

    def mask(x, y):
        return max(1.0 - math.hypot(x - cx, y - cy) / r for cx, cy, r in pts) + 0.25 * N(x * 2.4, y * 2.4, 6.6)
    return mask


PLANE = ('#6e9a45', '#7ea84f', '#5f8a3d')
OAK = ('#46682f', '#557637', '#3c5c2a')
PINE = ('#2f4b30', '#38573a', '#2a4334')
wood(land, groves([(-25.0, 21.0, 5.0), (27.0, 15.0, 5.0), (-14.0, 24.0, 5.0), (16.0, 22.0, 4.5), (-20.0, -29.0, 4.0), (18.0, -30.0, 4.0)]), kind='broadleaf', size=0.1, density=1.6, cap=90, seed=71, colours=PLANE, gaps=0.05, edge=0.0)
wood(land, groves([(-36.0, 4.0, 4.0), (-6.0, 32.0, 7.0), (12.0, 31.0, 6.0), (34.0, 6.0, 4.0)]), kind='broadleaf', size=0.08, density=1.8, cap=90, seed=72, colours=OAK, gaps=0.05, edge=0.0)
wood(land, groves([(-18.0, 30.0, 5.0), (24.0, 26.0, 5.0)]), kind='conifer', size=0.08, density=1.6, cap=40, seed=73, colours=PINE, gaps=0.05, edge=0.0)
wood(land, groves([(-33.0, -14.0, 3.5), (30.0, -16.0, 3.5)]), kind='broadleaf', size=0.06, density=2.2, cap=40, seed=74, colours=OAK, gaps=0.05, edge=0.0)
grass_drifts(land, None, size=0.016, density=2.0, cap=800, seed=31, colours=('#62833d', '#71904a', '#5a7a38'))
print('STAGE woods', round(time.time() - T0, 1))

KP = Kit(PK)
spots = []
for u, v in ((-1.5, 0.3), (1.0, -0.4), (-17.5, 0.2), (-36.0, 1.5), (35.5, -0.8), (-24.0, -9.0)):
    x, y = to_tile(u, v)
    z = deck(u) - 0.05 if abs(u) < END - 2.5 else land.z(x, y) / S
    spots.append((x / S, y / S, z))
KP.people(spots, PK.people_scale(1.5), seed=2712111)

render('zagori')
