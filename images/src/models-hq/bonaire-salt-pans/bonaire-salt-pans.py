# The salt pans of Bonaire in the high-quality look (hq.py, parts.py), laid out in metres: the
# shallow evaporation pans of the Pekelmeer in their grid of low earth dikes, tinted soft pink, one of
# them crusted white; behind them the great white salt piles on the salt yard with the stacker's
# boom running up to the biggest; in front the coastal road and, between it and the shore, the row
# of tiny stone slave huts with their steep roofs coming down nearly to the ground and their low
# doors in the gable ends, and beside them the painted obelisk (orange) that told ships where to
# load. Flamingos wading in the pans, kadushi cacti and scrub on the dry ground, visitors at the
# huts, the white coral beach and a strip of the sea in front.
# The ground is one piece with the base, the water and the land cut straight at its edge.
# Run: blender -b --factory-startup -P bonaire-salt-pans.py -- bonaire-salt-pans-1024.png 1024 bonaire-salt-pans.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.036, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1863)

M['bsSea'] = material('bsSea', '#36a9c4', 0.05, vary='#48b9cc', vary_scale=3, coat=0.7, bump=0.08, bump_scale=40)
M['bsSand'] = material('bsSand', '#efe9da', 0.95, vary='#e6dfcc', vary_scale=60, bump=0.2, bump_scale=500)
M['bsDry'] = material('bsDry', '#d2c6a6', 0.95, vary='#c4b794', vary_scale=14, bump=0.3, bump_scale=300)
M['bsYard'] = material('bsYard', '#dcd5c5', 0.9, vary='#d1c9b7', vary_scale=18, bump=0.2, bump_scale=300)
M['bsPanA'] = banded(material('bsPanA', '#e889ab', 0.12, vary='#f0a2bf', vary_scale=22, coat=0.6, bump=0.15, bump_scale=160), 'Y', 6.0, 0.12, 'SIN')
M['bsPanB'] = banded(material('bsPanB', '#d9739a', 0.12, vary='#e48cad', vary_scale=22, coat=0.6, bump=0.15, bump_scale=160), 'X', 6.0, 0.12, 'SIN')
M['bsPanC'] = banded(material('bsPanC', '#f0a9c2', 0.12, vary='#f6c0d2', vary_scale=22, coat=0.6, bump=0.15, bump_scale=160), 'Y', 6.0, 0.12, 'SIN')
M['bsPanD'] = banded(material('bsPanD', '#d48bb6', 0.12, vary='#df9fc5', vary_scale=22, coat=0.6, bump=0.15, bump_scale=160), 'X', 6.0, 0.12, 'SIN')
M['bsCrust'] = material('bsCrust', '#f3eee8', 0.5, vary='#e7d9dc', vary_scale=18, bump=0.5, bump_scale=300)
M['bsCrustBand'] = material('bsCrustBand', '#f8f6f2', 0.6, vary='#ebe6e2', vary_scale=40, bump=0.6, bump_scale=300)
M['bsDike'] = material('bsDike', '#c7b28d', 0.95, vary='#b9a37e', vary_scale=14, bump=0.4, bump_scale=200)
M['bsSalt'] = material('bsSalt', '#f5f4ef', 0.45, vary='#dfe3ea', vary_scale=16, bump=1.0, bump_scale=420)
M['bsSteel'] = material('bsSteel', '#8f949a', 0.5, metallic=0.4)
M['bsRoad'] = material('bsRoad', '#9b968d', 0.9, vary='#8f8a81', vary_scale=20)
M['bsMark'] = material('bsMark', '#f2efe6', 0.7)
M['bsHut'] = material('bsHut', '#ece3cf', 0.9, vary='#ded3bb', vary_scale=30, bump=0.4, bump_scale=160)
M['bsHutRoof'] = material('bsHutRoof', '#a99b83', 0.9, vary='#9a8c74', vary_scale=30, bump=0.4, bump_scale=160)
M['bsShade'] = material('bsShade', '#3b3732', 0.9)
M['bsObelisk'] = material('bsObelisk', '#e98a2c', 0.6, vary='#de7f24', vary_scale=20)
M['bsPlinth'] = material('bsPlinth', '#e4ddce', 0.85)
M['bsFlamingo'] = material('bsFlamingo', '#f39cb0', 0.6)
M['bsBeak'] = material('bsBeak', '#2e2a2c', 0.6)
M['bsCactus'] = material('bsCactus', '#5f8a4a', 0.8, vary='#6e9a55', vary_scale=20, bump=0.3, bump_scale=200)
M['bsScrub'] = material('bsScrub', '#7d8f55', 0.9, vary='#8c9c62', vary_scale=12, bump=0.5, bump_scale=120)

WATER = -0.6


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def shore(X):
    """The water's edge, nearer the middle on the left so the sea is a strip along the front left."""
    return -33.0 - 0.06 * X + 1.2 * math.sin(X / 8.0)


def ground(X, Y):
    if Y < shore(X):
        return WATER
    return WATER * (1.0 - sst(0.0, 2.5, Y - shore(X)))


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y < shore(X) + 0.25:
        return 0
    if Y < shore(X) + 4.5:
        return 1
    if Y > 15.5:
        return 3
    return 2


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, [M['bsSea'], M['bsSand'], M['bsDry'], M['bsYard']], pick, rings=340, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the pans in their dikes
PAN_X = ((-52.0, -36.0), (-34.0, -18.0), (-16.0, 0.0), (2.0, 18.0), (20.0, 36.0), (38.0, 54.0))
PAN_Y = ((-7.0, 3.0), (5.0, 14.0))
SHADES = (('panA', 'panC', 'crust', 'panB', 'panD', 'panA'), ('crust', 'panB', 'panD', 'panC', 'panA', 'panB'))
CLUMPS = []
for j, (y0, y1) in enumerate(PAN_Y):
    for i, (x0, x1) in enumerate(PAN_X):
        K.clipped(SHADES[j][i], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], -0.1, 0.06)
        for (a0, b0, a1, b1) in ((x0, y0, x1, y0 + 0.7), (x0, y1 - 0.7, x1, y1), (x0, y0 + 0.7, x0 + 0.7, y1 - 0.7), (x1 - 0.7, y0 + 0.7, x1, y1 - 0.7)):   # white crust along the dikes
            K.clipped('crustBand', [(a0, b0), (a1, b0), (a1, b1), (a0, b1)], -0.1, 0.1)
for j, i in ((0, 2), (1, 0)):                                                              # crystal clumps on the crusted pans
    (x0, x1), (y0, y1) = PAN_X[i], PAN_Y[j]
    for k in range(70):
        x, y = rng.uniform(x0 + 1.0, x1 - 1.0), rng.uniform(y0 + 1.0, y1 - 1.0)
        if PL.r(x, y) < PL.reach - 1.5:
            CLUMPS.append((PL.p(x, y, 0.05), rng.uniform(0.18, 0.45) * S, 0.6))
    for x0 in (-36.0, -18.0, 0.0, 18.0, 36.0):                                            # the dikes across, between the pans
        K.clipped('dike', [(x0, y0), (x0 + 2.0, y0), (x0 + 2.0, y1), (x0, y1)], -0.1, 0.45)
for y0 in (-9.0, 3.0, 14.0):                                                              # and the dikes along
    K.clipped('dike', [(-60.0, y0), (60.0, y0), (60.0, y0 + 2.0), (-60.0, y0 + 2.0)], -0.1, 0.45)

# ------------------------------------------------------------------ the salt piles and the stacker
PILE = [(1.0, -0.2), (0.93, 0.06), (0.82, 0.17), (0.7, 0.3), (0.55, 0.45), (0.4, 0.61), (0.26, 0.76), (0.12, 0.9), (0.03, 0.985)]


def pile(name, x, y, r, h, sx, seed):
    """A salt pile: a cone at the salt's angle of rest, its sides lumpy where the stacker dropped it."""
    pr = random.Random(seed)
    bm = bmesh.new()
    rings = []
    for i, (fr, fz) in enumerate(PILE):
        ring = []
        for k in range(48):
            a = 2 * math.pi * k / 48
            lump = 1.0 + (0.05 * math.sin(3 * a + i * 0.7) + 0.035 * math.sin(7 * a + i * 1.9) + pr.uniform(-0.025, 0.025)) * min(1.0, 4.0 * fz)
            ring.append(bm.verts.new(PL.p(x + sx * fr * r * lump * math.cos(a), y + fr * r * lump * math.sin(a), fz * h)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(48):
            bm.faces.new((a[k], a[(k + 1) % 48], b[(k + 1) % 48], b[k]))
    tip = bm.verts.new(PL.p(x, y, h))
    for k in range(48):
        bm.faces.new((rings[-1][k], rings[-1][(k + 1) % 48], tip))
    bm.faces.new(list(reversed(rings[0])))
    finish(name, bm, M['bsSalt'], smooth_all=True)


DRIFTS = []
for k, (x, y, r, h, sx) in enumerate(((10.0, 25.0, 11.0, 13.0, 1.3), (-13.0, 27.0, 8.5, 10.5, 1.15), (-26.5, 21.5, 5.5, 7.0, 1.0))):
    pile(f'saltPile{k}', x, y, r, h, sx, 60 + k)
    for m in range(5):                                                                     # loose salt drifted at its foot
        a = math.radians(200.0 + 32.0 * m + rng.uniform(-10.0, 10.0))
        dx, dy = x + sx * (r + 0.6) * math.cos(a), y + (r + 0.6) * math.sin(a)
        DRIFTS.append((PL.p(dx, dy, 0.0), rng.uniform(1.2, 2.2) * S, 0.3))
blob_cloud('saltDrifts', M['bsSalt'], DRIFTS, subdivisions=2)
blob_cloud('saltClumps', M['bsSalt'], CLUMPS, subdivisions=1)
bar('stackerBoom', M['bsSteel'], PL.p(31.0, 17.0, 1.6), PL.p(17.0, 24.5, 13.4), 0.8 * S)
bar('stackerBelt', M['bsSteel'], PL.p(31.0, 17.5, 2.05), PL.p(17.0, 25.0, 13.85), 0.35 * S)
for k, (x, y) in enumerate(((22.5, 19.0), (25.5, 22.5))):                                   # its legs
    bar(f'stackerLeg{k}', M['bsSteel'], PL.p(x, y, 0.0), PL.p(23.6, 21.3, 8.0), 0.3 * S)
K.box('steel', 29.8, 15.8, 32.2, 18.2, 0.0, 2.0)                                            # the hopper at its foot

# ------------------------------------------------------------------ the coastal road
K.clipped('road', [(-60.0, -15.0), (60.0, -15.0), (60.0, -11.0), (-60.0, -11.0)], -0.1, 0.05)
x = -60.0
while x < 60.0:
    K.clipped('mark', [(x, -13.1), (x + 3.0, -13.1), (x + 3.0, -12.9), (x, -12.9)], -0.1, 0.07)
    x += 7.0

# ------------------------------------------------------------------ the slave huts in their row
HY0, HY1 = -24.0, -18.8
for k in range(8):
    x = -20.0 + 5.3 * k
    K.box('hut', x - 2.08, HY0, x + 2.08, HY1, -0.2, 1.69)
    K.prism_y('hut', HY0, HY1, [(x - 2.08, 1.69), (x + 2.08, 1.69), (x, 3.96)])
    K.prism_y('hutRoof', HY0 - 0.33, HY1 + 0.33, [(x - 2.4, 1.43), (x - 2.02, 1.43), (x, 3.9), (x + 2.02, 1.43), (x + 2.4, 1.43), (x, 4.35)])
    K.opening('shade', x, HY0, 0.0, 0.98, 1.95, 0.0, -1.0, depth=0.3)

# ------------------------------------------------------------------ the obelisk
OX, OY = 22.5, -21.5
K.box('plinth', OX - 1.4, OY - 1.4, OX + 1.4, OY + 1.4, -0.2, 0.9)


def square(h, z):
    return [PL.p(OX - h, OY - h, z), PL.p(OX + h, OY - h, z), PL.p(OX + h, OY + h, z), PL.p(OX - h, OY + h, z)]


loft('obelisk', M['bsObelisk'], [square(0.8, 0.9), square(0.5, 8.6), square(0.03, 10.0)], smooth=False)

# ------------------------------------------------------------------ flamingos wading in the front pans
for k, (x, y, a) in enumerate(((-28.0, -3.0, 0.4), (-25.5, -1.5, -0.6), (-9.0, 0.5, 2.8), (-6.5, -4.0, 0.2), (8.0, -2.0, 3.4), (11.0, 1.0, 2.2), (25.0, -4.5, 0.9))):
    c, s = math.cos(a), math.sin(a)
    K.box('flamingo', x - 0.05, y - 0.05, x + 0.05, y + 0.05, 0.0, 0.85)
    K.blob('flamingo', x, y, 1.05, 0.42, 0.6)
    tube(f'flamingoNeck{k}', M['bsFlamingo'], [PL.p(x + 0.3 * c, y + 0.3 * s, 1.15), PL.p(x + 0.55 * c, y + 0.55 * s, 1.55), PL.p(x + 0.5 * c, y + 0.5 * s, 1.95)], 0.07 * S)
    K.blob('flamingo', x + 0.55 * c, y + 0.55 * s, 2.0, 0.14, 1.0)
    bar(f'flamingoBeak{k}', M['bsBeak'], PL.p(x + 0.62 * c, y + 0.62 * s, 2.0), PL.p(x + 0.82 * c, y + 0.82 * s, 1.88), 0.07 * S)

# ------------------------------------------------------------------ kadushi cacti and scrub on the dry ground, people
for k, (x, y, h) in enumerate(((-28.5, -19.0, 4.2), (-26.0, -22.5, 3.4), (-33.0, -17.0, 3.0), (27.0, -18.0, 4.0), (33.0, -18.5, 3.2), (-34.0, 14.0, 3.6))):
    for m, (dx, dy, f) in enumerate(((0.0, 0.0, 1.0), (0.55, 0.2, 0.75), (-0.45, 0.35, 0.6))):
        cylinder(f'cactus{k}{m}', M['bsCactus'], 0.26 * S, h * f * S, PL.p(x + dx, y + dy, -0.1), segs=10, r2=0.22 * S)
SCRUB = []
for x, y in ((-25.5, -16.8), (-31.0, -20.5), (25.0, -23.5), (31.0, -21.0), (-34.0, 18.0), (30.0, 20.0), (34.0, 17.5)):
    SCRUB.append((PL.p(x, y, 0.4), 1.4 * S, 0.6))
    SCRUB.append((PL.p(x + 1.2, y + 0.6, 0.3), 1.0 * S, 0.6))
blob_cloud('scrub', M['bsScrub'], SCRUB, subdivisions=3)
SPOTS = [(-22.6, -25.6, 0.0), (-12.0, -25.8, 0.0), (-6.6, -26.2, 0.0), (3.8, -25.7, 0.0), (9.2, -26.4, 0.0), (19.8, -25.6, 0.0), (25.5, -23.5, 0.0),
         (-24.0, -27.0, 0.0), (2.0, -17.5, 0.0), (15.0, -17.0, 0.0)]
K.people(SPOTS, PL.people_scale(), seed=1863)
K.build({'panA': M['bsPanA'], 'panB': M['bsPanB'], 'panC': M['bsPanC'], 'panD': M['bsPanD'], 'crust': M['bsCrust'], 'crustBand': M['bsCrustBand'], 'dike': M['bsDike'], 'steel': M['bsSteel'],
         'road': M['bsRoad'], 'mark': M['bsMark'], 'hut': M['bsHut'], 'hutRoof': M['bsHutRoof'], 'shade': M['bsShade'], 'plinth': M['bsPlinth'],
         'flamingo': M['bsFlamingo']})

# turned so the huts' gable ends and the pans face the camera
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('bonaire-salt-pans')
