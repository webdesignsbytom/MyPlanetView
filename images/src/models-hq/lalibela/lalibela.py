# Lalibela in the high-quality look (hq.py), laid out in metres: the Church of St George, Bete Giyorgis,
# cut down into the rose-red rock: the deep square pit with its sheer walls (its front cut away to show it), and standing in it the
# church carved out of one block as a cross, on its stepped plinth, its lower row of plain windows and its
# upper row of ornate ones, the nested crosses carved on its flat roof; the trench sloping down into the
# pit; the rock round it with its grass and junipers, and pilgrims in white.
# Run: blender -b --factory-startup -P lalibela.py -- lalibela-1024.png 1024 lalibela.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(base=False)
rng = random.Random(1200)
M['tuff'] = material('lalibelaTuff', '#b57a5a', 0.9, vary='#a86d4e', vary_scale=20, bump=0.3, bump_scale=200)
M['tuffDark'] = material('lalibelaTuffDark', '#97614a', 0.9, vary='#8a5742', vary_scale=20, bump=0.3, bump_scale=200)
M['lichen'] = material('lalibelaLichen', '#8f7a5a', 0.9, vary='#7d8a5a', vary_scale=14, bump=0.3, bump_scale=200)
M['grassL'] = material('lalibelaGrass', '#8a9a52', 0.9, vary='#7c8c48', vary_scale=14, bump=0.3, bump_scale=200)
M['recessL'] = material('lalibelaWindow', '#3a2418', 0.9)
M['juniper'] = material('juniper', '#3f6a38', 0.85, vary='#4c7842', vary_scale=14, bump=0.3, bump_scale=90)

S = 0.056               # metres to the tile's units
Z0 = G + 0.004
TOP = 12.0              # the rock's surface, above the pit's floor
PIT = 12.5              # the pit's half-width


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cross(a, b):
    """A Greek cross's outline: arms of half-width a, reaching b from the middle."""
    return [(-a, -b), (a, -b), (a, -a), (b, -a), (b, a), (a, a), (a, b), (-a, b), (-a, a), (-b, a), (-b, -a), (-a, -a)]


def prism(name, mat, poly, z0, z1):
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new(P(x, y, z1)) for x, y in poly], [bm.verts.new(P(x, y, z0)) for x, y in poly])
    return finish(name, bm, mat, smooth_sides=False)


BEFORE = set(bpy.data.objects)
# ------------------------------------------------------------------ the rock round the pit, the trench, the grass at its foot
# The rock, the pit cut into it and the base are one piece (ground_tile): the rock's top reaches out to R1 round the pit,
# its sides falling to the grass inside the rim, so the grass meets the edge at the turf's top and wraps over it (23 Dec
# 2026, the user's rule: never a raised block with cut faces at the rim).
E = PIT
R1, R2 = 16.5, 25.0     # the rock's top out to R1 (metres from the pit's middle), its sides down to the grass by R2
FRONT = 2.5             # the rock in front of the pit, cut away to show the church


def ramp_top(x):
    """The trench's floor at x metres out, rising from the pit towards the rock's surface."""
    return 0.6 + (TOP + 0.02 - 0.6) * (x - E) / 12.0


def rock(x, y):
    """The rock's surface in metres above the pit's floor, before the pit and the trench are cut."""
    return (FRONT if y < -E else TOP) * (1.0 - sst(R1, R2, math.hypot(x, y)))


def in_trench(x, y):
    return x >= E and abs(y) < 3.0 and ramp_top(x) < rock(x, y)


def ground_m(x, y):
    """The ground in metres above the pit's floor: the floor, the trench's slope, the rock, the grass."""
    if abs(x) < E and abs(y) < E:
        return 0.0
    return ramp_top(x) if in_trench(x, y) else rock(x, y)


def rock_pick(z, nz, x, y):
    X, Y = x / S, y / S
    if nz < 0.5:
        return 0                                                          # the pit's and the trench's sheer walls, the rock's sides
    if (abs(X) < E and abs(Y) < E) or in_trench(X, Y):
        return 1
    a = math.atan2(Y, X)
    if ground_m(X, Y) < 0.6 + 0.3 * math.sin(5.0 * a) + 0.2 * math.sin(11.0 * a + 1.0):
        return 2
    return 0


land = ground_tile(lambda x, y: (Z0 - G) * (1.0 - sst(1.4, 1.48, math.hypot(x, y))) + ground_m(x / S, y / S) * S, [M['tuff'], M['tuffDark'], M['grassL']], rock_pick, rings=420, segs=1300)
for f in land.data.polygons:                                              # flat-shaded, so the pit's edges stay crisp
    f.use_smooth = False
GRASS = []
for k in range(110):
    x, y = rng.uniform(-26.0, 26.0), rng.uniform(-26.0, 26.0)
    if max(abs(x), abs(y)) < E + 1.5 or math.hypot(x, y) * S > 1.38 or (x > E and abs(y) < 5.0) or y < -E:
        continue
    GRASS.append((P(x, y, ground_m(x, y) + 0.1).to_tuple(), rng.uniform(0.4, 0.9) * S, 0.6))
blob_cloud('grass', M['grassL'], GRASS)

# ------------------------------------------------------------------ the church: plinth, cross-shaped walls, windows, the carved roof
for k, (a, b, z0, z1) in enumerate(((5.2, 12.0, 0.0, 0.6), (4.8, 11.4, 0.6, 1.2), (4.4, 10.8, 1.2, 1.8))):
    prism(f'plinth{k}', M['tuffDark'] if k % 2 else M['tuff'], cross(a, b), z0, z1)
prism('church', M['tuff'], cross(4.0, 10.2), 1.8, 11.6)
prism('cornice', M['tuffDark'], cross(4.2, 10.4), 11.0, 11.6)
for k, (a, b, z) in enumerate(((3.4, 9.6, 11.6), (2.4, 8.6, 11.9), (1.2, 7.4, 12.2))):
    prism(f'roofCross{k}', M['lichen'] if k == 0 else M['tuff'], cross(a, b), z, z + 0.3)
WIN = []
for ang in (0.0, math.pi / 2, math.pi, -math.pi / 2):
    nx, ny = math.cos(ang), math.sin(ang)
    tx, ty = -ny, nx
    for u in (-2.0, 2.0):
        c = P(nx * 10.25 + tx * u, ny * 10.25 + ty * u, 0)
        WIN.append((c.x, c.y, Z0 + 3.4 * S, 1.2 * S, 2.0 * S, (nx, ny), 'rect'))
        WIN.append((c.x, c.y, Z0 + 7.0 * S, 1.2 * S, 2.6 * S, (nx, ny), 'round'))
    for s in (-1, 1):
        x, y = nx * 7.0 + tx * s * 4.05, ny * 7.0 + ty * s * 4.05
        c = P(x, y, 0)
        WIN.append((c.x, c.y, Z0 + 7.0 * S, 1.0 * S, 2.4 * S, (tx * s, ty * s), 'pointed'))
c = P(-10.25, 0.0, 0)
WIN.append((c.x, c.y, Z0 + 1.8 * S, 1.8 * S, 3.6 * S, (-1, 0), 'rect'))
glazed('windows', WIN, M['tuffDark'], glass=M['recessL'], depth=0.25 * S, bars=False)

# ------------------------------------------------------------------ junipers on the rock, pilgrims
TREES = []
for k, (x, y) in enumerate(((-18.0, 16.0), (-20.0, 2.0), (18.0, 16.0), (6.0, 20.0))):
    if math.hypot(x, y) * S > 1.34:
        continue
    zg = ground_m(x, y)
    tube(f'juniperTrunk{k}', M['trunk'], [P(x, y, zg - 0.3), P(x, y, zg + 2.4)], 0.25 * S)
    TREES += [(P(x + rng.uniform(-1.2, 1.2), y + rng.uniform(-1.2, 1.2), zg + 4.0 + rng.uniform(-0.4, 0.6)).to_tuple(), rng.uniform(1.4, 2.0) * S, 0.85) for _ in range(5)]
blob_cloud('junipers', M['juniper'], TREES)
for k, (x, y) in enumerate(((-6.0, -16.0), (-3.0, -17.0), (2.0, -16.4), (-11.0, -11.0), (11.5, 8.0), (18.0, 0.0))):
    c = P(x, y, ground_m(x, y))
    person(f'pilgrim{k}', c.x, c.y, rng.random() * 6, 'white', z=c.z + 0.01 * S, scale=0.55)

R = Matrix.Rotation(math.radians(-32.0 + 22.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('lalibela')
