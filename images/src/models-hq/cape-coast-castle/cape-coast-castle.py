# Cape Coast Castle in Ghana in the high-quality look (hq.py), laid out in metres (drawn a little more
# compact than it stands): the whitewashed castle on its rocks above the Atlantic, its curtain walls
# rising from the rock, the sea battery along its front with its row of black cannon in their embrasures,
# the pointed bastion to the west and the round one to the east; inside, the parade ground and the
# ranges of white buildings round it, three storeys at the back under the square tower, their windows in
# rows; the Door of No Return opening on to the rocks; the surf, the beach beside it with the fishermen's
# brightly painted canoes, palms, the town's houses under their rusty roofs behind, and people.
# Run: blender -b --factory-startup -P cape-coast-castle.py -- cape-coast-castle-1024.png 1024 cape-coast-castle.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1653)
S = 0.019               # metres to the tile's units
RC = 1.48 / S

M['ccWhite'] = cavity(material('ccWhite', '#f2efe7', 0.75, vary='#dcd8ce', vary_scale=22, bump=0.12, bump_scale=300), 0.015, 0.45)
M['ccShade'] = cavity(material('ccShade', '#d6d2c8', 0.8, vary='#c8c3b8', vary_scale=30), 0.015, 0.5)
M['ccTerrace'] = cavity(ashlar('ccTerrace', '#bdb7aa', '#9d978a', '#c7c1b4', 1.4, 1.0, S, rough=0.85), 0.02, 0.6)
M['ccRock'] = cavity(masonry('ccRock', '#5f5951', '#3f3a35', scale=1.0 / (1.6 * S), rough=0.9, vary='#6d665d'), 0.03, 0.45)
M['ccSea'] = material('ccSea', '#2b7d8c', 0.12, vary='#348a99', vary_scale=6, bump=0.06, bump_scale=40, coat=0.5)
M['ccFoam'] = material('ccFoam', '#e9f3f1', 0.6, vary='#d6e8e6', vary_scale=40)
M['ccSand'] = material('ccSand', '#e2cd99', 0.9, vary='#d6bf88', vary_scale=12, bump=0.2, bump_scale=500)
M['ccSoil'] = material('ccSoil', '#b98d5e', 0.92, vary='#a97f52', vary_scale=14, bump=0.2, bump_scale=400)
M['ccIron'] = material('ccIron', '#1f1e1d', 0.45, metallic=0.6)
M['ccShutter'] = material('ccShutter', '#4b3426', 0.7)
M['ccRust'] = cavity(banded(material('ccRust', '#9a5a36', 0.75, vary='#7d4a2e', vary_scale=18, bump=0.1, bump_scale=200), 'X', 900.0, strength=0.4), 0.015, 0.55)
M['palmTrunk'] = banded(material('ccPalmTrunk', '#8a6a48', 0.85, vary='#76593b', vary_scale=20), 'Z', 900.0, strength=0.3)
M['frond'] = material('ccFrond', '#4f8c37', 0.8, vary='#5d9a40', vary_scale=20)
HOUSES = [cavity(material(f'ccHouse{k}', c, 0.8, vary=c, vary_scale=30), 0.015, 0.5) for k, c in enumerate(('#e8d9b0', '#c9dbc4', '#efc9a8', '#d7e1ea', '#f0e6d2', '#e6b8a6'))]
CANOE = [striped(f'ccCanoe{k}', cs, 'Y', 1.0 / (1.1 * S), rough=0.5) for k, cs in enumerate((('#c8382d', '#f1c232', '#2e7d32'), ('#1f5fa8', '#f4f4f0', '#d33a2c'), ('#f1c232', '#2e7d32', '#1b1b1b'), ('#2e7d32', '#f1c232', '#c8382d')))]
bpy.data.objects['turf'].data.materials[0] = M['ccSea']

LAND = 0.012            # the land's top over the base's
Z0 = G + 0.003          # the sea's surface


def P(x, y, z):
    return Vector((x * S, y * S, G + LAND + z * S))


def cubes(bm, c, size, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((size[0], size[1], size[2], 1)))


def prism(bm, poly, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in poly], [bm.verts.new(P(x, y, z1)) for x, y in poly])


BEFORE = set(bpy.data.objects)
# ------------------------------------------------------------------ the sea, its surf, the land, the castle's rock
SH = [(-200.0, -10.0), (-62.0, -12.0), (-48.0, -15.0), (-44.0, -26.0), (-28.0, -40.0), (20.0, -42.0), (44.0, -26.0), (52.0, -8.0), (70.0, 4.0), (200.0, 10.0)]
slab('sea', M['ccSea'], [(x * S, y * S) for x, y in SH + [(200.0, -200.0), (-200.0, -200.0)]], G - 0.084, Z0, margin=-0.0015)
slab('land', M['ccSand'], [(x * S, y * S) for x, y in SH + [(200.0, 200.0), (-200.0, 200.0)]], G - 0.083, G + LAND, margin=-0.0015)
for a, b in zip(SH, SH[1:]):                            # the surf along the shore
    quad = [(a[0], a[1] - 1.6), (b[0], b[1] - 1.6), (b[0], b[1] - 3.4), (a[0], a[1] - 3.4)]
    slab(f'surf{a[0]:.0f}', M['ccFoam'], [(x * S, y * S) for x, y in quad], Z0 - 0.002, Z0 + 0.0006, margin=0.03)
FOAM = bmesh.new()                                      # and the breakers further out, broken into short crests
for off in (8.0, 14.0, 21.0):
    for a, b in zip(SH, SH[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        t = rng.uniform(0.0, 4.0)
        while t < L:
            ln = rng.uniform(3.0, 7.0)
            if rng.random() < 0.7:
                t0, t1 = t / L, min(t + ln, L) / L
                o = off + rng.uniform(-1.2, 1.2)
                p0 = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0 - o)
                p1 = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1 - o)
                if max(math.hypot(*p0), math.hypot(*p1)) < RC - 1.5:
                    w = rng.uniform(0.5, 0.9)
                    quad = [(p0[0], p0[1] + w), (p1[0], p1[1] + w), (p1[0], p1[1] - w), (p0[0], p0[1] - w)]
                    add_prism(FOAM, [FOAM.verts.new((x * S, y * S, Z0 - 0.001)) for x, y in quad], [FOAM.verts.new((x * S, y * S, Z0 + 0.0007)) for x, y in quad])
            t += ln + rng.uniform(2.0, 6.0)
finish('breakers', FOAM, M['ccFoam'], smooth_sides=False)
slab('soil', M['ccSoil'], [(x * S, y * S) for x, y in ((-200.0, 34.0), (200.0, 34.0), (200.0, 200.0), (-200.0, 200.0))], G + LAND - 0.002, G + LAND + 0.0008, margin=0.04)
CAST = [(-38.0, -18.0), (-20.0, -30.0), (18.0, -32.0), (38.0, -16.0), (34.0, 24.0), (-6.0, 30.0), (-36.0, 18.0)]
ROCK = [(-52.0, -24.0), (-30.0, -40.0), (20.0, -42.0), (46.0, -22.0), (44.0, 26.0), (-6.0, 34.0), (-46.0, 22.0), (-52.0, -4.0)]
bm = bmesh.new()
prism(bm, ROCK, -1.0, 2.2)
finish('rockBase', bm, M['ccRock'], smooth_sides=False)
RK = []
for a, b in zip(ROCK[:4], ROCK[1:5]):                   # boulders along the rock's sea face
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    for k in range(int(L / 2.2)):
        t = (k + rng.random() * 0.6) / int(L / 2.2)
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        nx, ny = (b[1] - a[1]) / L, -(b[0] - a[0]) / L
        d = rng.uniform(-0.5, 2.6)
        RK.append((P(x + nx * d, y + ny * d, rng.uniform(-0.8, 1.2)).to_tuple(), rng.uniform(1.2, 2.4) * S, rng.uniform(0.55, 0.8)))
blob_cloud('boulders', M['ccRock'], RK)

# ------------------------------------------------------------------ the curtain walls and the sea battery with its cannon
ZF = 2.2                # the castle's floor on its rock
WH = 12.0               # the walls' top
WHITE, SHADE, TER, IRON, WOOD, DARK, GL = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), [], []
prism(WHITE, CAST, ZF - 0.5, ZF + 1.0)
for i, (a, b) in enumerate(zip(CAST, CAST[1:] + CAST[:1])):
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = dy, -dx                                    # outward (the outline runs anticlockwise)
    sea = i < 3
    thick = 9.0 if sea else 3.0
    quad = [(a[0], a[1]), (b[0], b[1]), (b[0] - nx * thick, b[1] - ny * thick), (a[0] - nx * thick, a[1] - ny * thick)]
    dz = 0.025 * i
    prism(WHITE, quad, ZF - 0.5, WH + dz)
    prism(SHADE, [(a[0] + nx * 0.3, a[1] + ny * 0.3), (b[0] + nx * 0.3, b[1] + ny * 0.3), (b[0], b[1]), (a[0], a[1])], ZF - 0.5 - dz, ZF + 3.2 + dz)   # the wall's batter at its foot
    prism(SHADE, [(a[0] + nx * 0.35, a[1] + ny * 0.35), (b[0] + nx * 0.35, b[1] + ny * 0.35), (b[0] - nx * 0.1, b[1] - ny * 0.1), (a[0] - nx * 0.1, a[1] - ny * 0.1)], WH - 1.6 - dz, WH - 1.0 + dz)   # the cordon
    prism(TER, [(a[0] - nx * 0.6, a[1] - ny * 0.6), (b[0] - nx * 0.6, b[1] - ny * 0.6), (b[0] - nx * (thick - 0.2), b[1] - ny * (thick - 0.2)), (a[0] - nx * (thick - 0.2), a[1] - ny * (thick - 0.2))], WH - 0.2, WH + 0.06 + dz)
    n = int(L / (4.2 if sea else 3.2))
    for k in range(n + 1):                              # the parapet: merlons between embrasures
        t0, t1 = (k - 0.32) / n, (k + 0.32) / n
        t0, t1 = max(t0, 0.0), min(t1, 1.0)
        p0 = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0)
        p1 = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
        prism(WHITE, [p0, p1, (p1[0] - nx * 1.2, p1[1] - ny * 1.2), (p0[0] - nx * 1.2, p0[1] - ny * 1.2)], WH, WH + 1.6 + dz)
        if sea and 0 < k:                               # a cannon in each embrasure
            tm = (k - 0.5) / n
            cx, cy = a[0] + (b[0] - a[0]) * tm, a[1] + (b[1] - a[1]) * tm
            ang = math.atan2(ny, nx)
            cubes(WOOD, P(cx - nx * 1.6, cy - ny * 1.6, WH + 0.5), (2.2 * S, 1.4 * S, 0.9 * S), ang)
            cylinder(f'cannon{i}_{k}', M['ccIron'], 0.48 * S, 3.8 * S, (0, 0, 0), segs=10, r2=0.34 * S,
                     matrix=Matrix.Translation(P(cx - nx * 2.0, cy - ny * 2.0, WH + 1.1)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    for k in range(1, int(L / 6.0)):                    # loopholes and drains down the wall
        t = k / int(L / 6.0)
        q = P(a[0] + (b[0] - a[0]) * t + nx * 0.05, a[1] + (b[1] - a[1]) * t + ny * 0.05, 0)
        DARK.append((q.x, q.y, q.z + (ZF + 4.5) * S, 0.6 * S, 1.1 * S, (nx, ny), 'rect'))
# the bastions: the pointed one to the west, the round one to the east
bm = bmesh.new()
prism(bm, [(-38.0, -18.0), (-36.0, -6.0), (-46.0, -9.0), (-49.0, -22.0)], -1.0, WH + 1.0)
finish('westBastion', bm, M['ccWhite'], smooth_sides=False)
bm = bmesh.new()
prism(bm, [(-37.4, -17.4), (-36.6, -6.8), (-45.3, -9.6), (-47.6, -21.2)], WH + 0.94, WH + 1.06)
finish('westBastionTop', bm, M['ccTerrace'], smooth_sides=False)
lathe('eastBastion', M['ccWhite'], [(8.0 * S, 0.0), (8.0 * S, (WH + 2.0) * S), (0.0, (WH + 2.0) * S)], P(40.0, -14.0, -1.0), segs=32)
lathe('eastBastionFoot', M['ccShade'], [(8.4 * S, 0.0), (8.4 * S, 4.0 * S), (0.0, 4.0 * S)], P(40.0, -14.0, -1.0), segs=32)
lathe('eastBastionTop', M['ccTerrace'], [(7.3 * S, 0.0), (7.3 * S, 0.12 * S), (0.0, 0.12 * S)], P(40.0, -14.0, WH + 0.94), segs=32)
for j in range(12):                                     # their parapets and guns
    a = -1.6 + 2.6 * j / 11
    c = P(40.0 + 7.6 * math.cos(a), -14.0 + 7.6 * math.sin(a), WH + 1.0 + 0.8)
    cubes(WHITE, c, (1.2 * S, 1.6 * S, 1.6 * S), a)
    if j % 2:
        cylinder(f'eastGun{j}', M['ccIron'], 0.36 * S, 3.2 * S, (0, 0, 0), segs=10, r2=0.26 * S,
                 matrix=Matrix.Translation(P(40.0 + 5.4 * math.cos(a - 0.12), -14.0 + 5.4 * math.sin(a - 0.12), WH + 1.6)) @ Matrix.Rotation(a - 0.12, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
for (x0, y0), (x1, y1) in (((-49.0, -22.0), (-46.0, -9.0)), ((-38.0, -18.0), (-49.0, -22.0))):
    L = math.hypot(x1 - x0, y1 - y0)
    for k in range(int(L / 3.2) + 1):
        t = k / max(1, int(L / 3.2))
        cubes(WHITE, P(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, WH + 1.8), (1.3 * S, 1.3 * S, 1.6 * S), math.atan2(y1 - y0, x1 - x0))
# the Door of No Return, on to the rocks
a_, b_ = CAST[2], CAST[3]
L = math.hypot(b_[0] - a_[0], b_[1] - a_[1])
nx, ny = (b_[1] - a_[1]) / L, -(b_[0] - a_[0]) / L
t = 0.38
dc = P(a_[0] + (b_[0] - a_[0]) * t + nx * 0.4, a_[1] + (b_[1] - a_[1]) * t + ny * 0.4, 0)
windows('doorOfNoReturn', M['shadow'], [(dc.x, dc.y, G + LAND + (ZF - 0.4) * S, 1.8 * S, 3.2 * S, (nx, ny), 'round')], depth=0.3 * S)

# ------------------------------------------------------------------ the buildings round the parade ground, the tower
NB = [(-34.0, 16.0), (-6.0, 27.5), (32.0, 21.5)]          # the back range, along the back walls
for (a, b) in zip(NB, NB[1:]):
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = -dy, dx                                    # into the courtyard... the range's face
    depth = 10.0
    quad = [(a[0], a[1]), (b[0], b[1]), (b[0] - nx * depth, b[1] - ny * depth), (a[0] - nx * depth, a[1] - ny * depth)]
    prism(WHITE, quad, ZF, ZF + 15.0)
    prism(SHADE, [(a[0] - nx * (depth + 0.3), a[1] - ny * (depth + 0.3)), (b[0] - nx * (depth + 0.3), b[1] - ny * (depth + 0.3)), (b[0] - nx * (depth - 0.4), b[1] - ny * (depth - 0.4)), (a[0] - nx * (depth - 0.4), a[1] - ny * (depth - 0.4))], ZF + 14.4, ZF + 15.2)
    prism(TER, [(a[0] - nx * 0.5, a[1] - ny * 0.5), (b[0] - nx * 0.5, b[1] - ny * 0.5), (b[0] - nx * (depth - 0.5), b[1] - ny * (depth - 0.5)), (a[0] - nx * (depth - 0.5), a[1] - ny * (depth - 0.5))], ZF + 15.0, ZF + 15.1)
    for k in range(int(L / 3.6)):                       # its parapet
        t = (k + 0.5) / int(L / 3.6)
        cubes(WHITE, P(a[0] + (b[0] - a[0]) * t - nx * (depth - 0.4), a[1] + (b[1] - a[1]) * t - ny * (depth - 0.4), ZF + 15.9), (1.6 * S, 0.6 * S, 1.6 * S), math.atan2(dy, dx))
    fx, fy = -nx * (depth + 0.05), -ny * (depth + 0.05)
    n = int(L / 3.6)
    for k in range(n):                                  # its face to the courtyard: an arcade, then two rows of windows
        t = (k + 0.5) / n
        x, y = a[0] + (b[0] - a[0]) * t + fx, a[1] + (b[1] - a[1]) * t + fy
        q = P(x, y, 0)
        DARK.append((q.x, q.y, G + LAND + ZF * S, 2.2 * S, 3.8 * S, (-nx, -ny), 'round'))
        for z in (ZF + 6.0, ZF + 10.4):
            GL.append((q.x, q.y, G + LAND + z * S, 1.3 * S, 2.4 * S, (-nx, -ny), 'rect'))
            cubes(WOOD, P(x - dx * 1.1 - nx * 0.06, y - dy * 1.1 - ny * 0.06, z + 1.2), (0.55 * S, 0.12 * S, 2.4 * S), math.atan2(dy, dx))
            cubes(WOOD, P(x + dx * 1.1 - nx * 0.06, y + dy * 1.1 - ny * 0.06, z + 1.2), (0.55 * S, 0.12 * S, 2.4 * S), math.atan2(dy, dx))
TX_, TY_ = -8.0, 14.0                                   # the square tower over the back range
prism(WHITE, [(TX_ - 5.0, TY_ - 5.0), (TX_ + 5.0, TY_ - 5.0), (TX_ + 5.0, TY_ + 5.0), (TX_ - 5.0, TY_ + 5.0)], ZF, ZF + 23.0)
prism(SHADE, [(TX_ - 5.4, TY_ - 5.4), (TX_ + 5.4, TY_ - 5.4), (TX_ + 5.4, TY_ + 5.4), (TX_ - 5.4, TY_ + 5.4)], ZF + 22.2, ZF + 23.1)
prism(TER, [(TX_ - 4.6, TY_ - 4.6), (TX_ + 4.6, TY_ - 4.6), (TX_ + 4.6, TY_ + 4.6), (TX_ - 4.6, TY_ + 4.6)], ZF + 23.0, ZF + 23.12)
for j in range(12):
    side, u = divmod(j, 3)
    u = -3.6 + 3.6 * u
    nx, ny = ((0, -1), (1, 0), (0, 1), (-1, 0))[side]
    cubes(WHITE, P(TX_ + nx * 4.75 - ny * u, TY_ + ny * 4.75 + nx * u, ZF + 23.9), ((1.6 if ny else 0.6) * S, (0.6 if ny else 1.6) * S, 1.6 * S))
for nx, ny in ((0, -1), (-1, 0), (1, 0)):
    for z in (ZF + 16.6,):
        q = P(TX_ + nx * 5.05, TY_ + ny * 5.05, 0)
        GL.append((q.x, q.y, G + LAND + z * S, 1.3 * S, 2.6 * S, (nx, ny), 'round'))
q = P(TX_, TY_ - 5.05, 0)
cylinder('towerClock', M['white'], 1.3 * S, 0.3 * S, (0, 0, 0), segs=24, matrix=Matrix.Translation(Vector((q.x, q.y - 0.15 * S, G + LAND + (ZF + 20.4) * S))) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
EB = [(36.6, -12.0), (33.8, 20.6)]                       # the east range
bm_q = [(EB[0][0], EB[0][1]), (EB[1][0], EB[1][1]), (EB[1][0] - 8.0, EB[1][1] - 0.6), (EB[0][0] - 8.0, EB[0][1] + 1.6)]
prism(WHITE, bm_q, ZF, ZF + 10.0)
prism(TER, [(bm_q[0][0] - 0.4, bm_q[0][1] + 0.4), (bm_q[1][0] - 0.4, bm_q[1][1] - 0.4), (bm_q[2][0] + 0.4, bm_q[2][1] - 0.4), (bm_q[3][0] + 0.4, bm_q[3][1] + 0.4)], ZF + 10.0, ZF + 10.1)
for k in range(8):
    t = (k + 0.5) / 8
    x = bm_q[3][0] + (bm_q[2][0] - bm_q[3][0]) * t - 0.05
    y = bm_q[3][1] + (bm_q[2][1] - bm_q[3][1]) * t
    q = P(x, y, 0)
    GL.append((q.x, q.y, G + LAND + (ZF + 1.2) * S, 1.2 * S, 2.4 * S, (-1.0, 0.0), 'rect'))
    GL.append((q.x, q.y, G + LAND + (ZF + 5.8) * S, 1.2 * S, 2.4 * S, (-1.0, 0.0), 'rect'))
# the parade ground
bm = bmesh.new()
prism(bm, [(-30.0, -11.0), (-18.0, -21.0), (16.0, -23.0), (28.0, -12.0), (26.0, 8.0), (-28.0, 8.0)], ZF + 0.9, ZF + 1.12)
finish('paradeGround', bm, M['ccTerrace'], smooth_sides=False)
finish('walls', WHITE, M['ccWhite'], smooth_sides=False)
finish('shade', SHADE, M['ccShade'], smooth_sides=False)
finish('terraces', TER, M['ccTerrace'], smooth_sides=False)
finish('carriages', WOOD, M['ccShutter'], smooth_sides=False)
windows('openings', M['shadow'], DARK, depth=0.4 * S)
glazed('windows', GL, M['ccShutter'], depth=0.3 * S)

# ------------------------------------------------------------------ the beach and its canoes, palms, the town behind
for k in range(5):
    x = -71.0 + k * 4.4 + rng.uniform(-0.5, 0.5)
    y = -1.0 + rng.uniform(-1.0, 1.5)
    if math.hypot(x, y) > RC - 6.0:
        continue
    ang = math.pi / 2 + rng.uniform(-0.25, 0.25)
    L_ = rng.uniform(9.0, 12.0)
    prof = [(0.0, 0.0), (0.45, 0.06 * L_), (0.85, 0.2 * L_), (0.95, 0.5 * L_), (0.85, 0.8 * L_), (0.45, 0.94 * L_), (0.0, L_)]
    lathe(f'canoe{k}', CANOE[k % len(CANOE)], [(r * S, z * S) for r, z in prof], (0.0, 0.0, 0.0), segs=14, smooth=True, sx=1.0, sy=0.62,
          matrix=Matrix.Translation(P(x, y, 0.15)) @ Matrix.Rotation(ang - math.pi / 2, 4, 'Z') @ Matrix.Rotation(-math.pi / 2, 4, 'X') @ Matrix.Translation((0.0, 0.0, -L_ / 2 * S)))
TREES = []


def palm(name, x, y, h=10.0, lean=0.0):
    top = P(x + lean, y, h)
    lathe(name, M['palmTrunk'], [(0.45 * S, 0.0), (0.33 * S, h * 0.5 * S), (0.3 * S, h * S), (0.0, h * S)], P(x, y, -0.1), segs=10, smooth=True,
          matrix=None)
    for f in range(9):
        b = 2 * math.pi * f / 9 + x
        tube(f'{name}Frond{f}', M['frond'], [P(x, y, h), P(x + 2.2 * math.cos(b), y + 2.2 * math.sin(b), h + 0.9), P(x + 4.2 * math.cos(b), y + 4.2 * math.sin(b), h - 0.9)], 0.32 * S)


for k, (x, y, h) in enumerate(((-68.0, 12.0, 12.0), (-60.0, 14.0, 10.5), (-54.0, 18.0, 11.5), (-64.0, 26.0, 12.5), (54.0, 14.0, 11.0), (62.0, 22.0, 12.0), (48.0, 32.0, 10.0), (-46.0, 34.0, 11.0))):
    if math.hypot(x, y) + 4.5 < RC:
        palm(f'palm{k}', x, y, h)
RUST = bmesh.new()
k = 0
for (x0, y0, w, d, h) in ((-40.0, 40.0, 12.0, 9.0, 7.0), (-26.0, 44.0, 10.0, 8.0, 9.0), (-12.0, 42.0, 11.0, 9.0, 6.5), (2.0, 44.0, 12.0, 8.0, 8.0), (16.0, 40.0, 10.0, 9.0, 7.0),
                          (30.0, 38.0, 9.0, 8.0, 6.5), (42.0, 40.0, 9.0, 8.0, 7.0), (54.0, 30.0, 8.0, 7.0, 6.0), (-34.0, 56.0, 12.0, 8.0, 8.0), (-18.0, 58.0, 11.0, 8.0, 6.5), (-2.0, 58.0, 12.0, 8.0, 7.5), (14.0, 56.0, 10.0, 8.0, 7.0), (44.0, 44.0, 10.0, 8.0, 7.0)):
    corners = [(x0, y0), (x0 + w, y0), (x0 + w, y0 + d), (x0, y0 + d)]
    if max(math.hypot(cx, cy) for cx, cy in corners) > RC - 3.0:
        continue
    bm = bmesh.new()
    prism(bm, corners, -0.3, h)
    finish(f'house{k}', bm, HOUSES[k % len(HOUSES)], smooth_sides=False)
    hip_roof(f'houseRoof{k}', M['ccRust'], (x0 + w / 2) * S, (y0 + d / 2) * S, G + LAND + (h - 0.05) * S, (w + 1.0) * S, (d + 1.0) * S, 2.2 * S, over=0.0)
    for j in range(int(w / 3.0)):
        q = P(x0 + 1.5 + 3.0 * j, y0 - 0.05, 0)
        GL.append((q.x, q.y, G + LAND + 1.4 * S, 1.2 * S, 1.8 * S, (0.0, -1.0), 'rect'))
        if h > 7.5:
            GL.append((q.x, q.y, G + LAND + 4.8 * S, 1.2 * S, 1.8 * S, (0.0, -1.0), 'rect'))
    k += 1
glazed('houseWindows', [g for g in GL if g[1] > 36.0 * S], M['ccShutter'], depth=0.3 * S)
slab('road', M['ccTerrace'], [(x * S, y * S) for x, y in ((-200.0, 33.0), (200.0, 33.0), (200.0, 37.0), (-200.0, 37.0))], G + LAND - 0.002, G + LAND + 0.0012, margin=0.04)
for j in range(18):
    zone = rng.random()
    if zone < 0.45:
        x, y = rng.uniform(-74.0, -48.0), rng.uniform(-9.0, 6.0)
    elif zone < 0.75:
        x, y = rng.uniform(-24.0, 20.0), rng.uniform(-18.0, 4.0)
        z = ZF + 1.02
    else:
        x, y = rng.uniform(-40.0, 40.0), rng.uniform(33.5, 36.5)
    if math.hypot(x, y) > RC - 4.0:
        continue
    c = P(x, y, ZF + 1.12 if -24.0 <= x <= 20.0 and -18.0 <= y <= 4.0 else 0.0)
    person(f'p{j}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[j % 6], z=c.z, scale=0.85)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('cape-coast-castle')
