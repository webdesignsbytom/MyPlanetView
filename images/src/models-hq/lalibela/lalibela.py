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
from mathutils import noise as mnoise
from scenery import grass_drifts

setup(base=False)
rng = random.Random(1200)
M['tuff'] = material('lalibelaTuff', '#b57a5a', 0.9, vary='#a86d4e', vary_scale=20, bump=0.3, bump_scale=200)
M['tuffDark'] = material('lalibelaTuffDark', '#97614a', 0.9, vary='#8a5742', vary_scale=20, bump=0.3, bump_scale=200)
M['lichen'] = material('lalibelaLichen', '#8f7a5a', 0.9, vary='#7d8a5a', vary_scale=14, bump=0.3, bump_scale=200)
M['tuffMottle'] = material('lalibelaTuffMottle', '#a86f51', 0.9, vary='#c2896a', vary_scale=5.5, bump=0.3, bump_scale=200)
for nd in M['tuffMottle'].node_tree.nodes:                             # a crisp two-tone mottle on the rock, not a soft blend
    if nd.type == 'VAL_TO_RGB':
        nd.color_ramp.elements[0].position, nd.color_ramp.elements[1].position = 0.5, 0.58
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


def rock0(x, y, shift=0.0):
    """The rock's smooth mound in metres above the pit's floor; shift pulls its slope in by that many metres."""
    return (FRONT if y < -E else TOP) * (1.0 - sst(R1, R2, math.hypot(x, y) + shift))


def rough_w(x, y):
    """How much relief the rock takes: none at the pit's, the trench's and the front cut's edges (their walls stay as cut)."""
    w = sst(E + 0.5, E + 3.0, max(abs(x), abs(y))) * sst(0.5, 2.5, abs(y + E))
    if x > E - 1.0:
        w *= sst(3.5, 6.0, abs(y))
    return w


def rock(x, y):
    """The rock's surface before the pit and the trench are cut: the mound with a ragged foot and gentle relief."""
    w = rough_w(x, y)
    if w <= 0.0:
        return rock0(x, y)
    v = Vector((x, y, 0.0))
    shift = w * max(0.0, 1.6 * (mnoise.noise(v * 0.08 + Vector((0.0, 0.0, 11.3))) + 0.6))
    base = rock0(x, y, shift)
    bump = 0.8 * mnoise.noise(v * 0.1 + Vector((0.0, 0.0, 3.1))) + 0.35 * mnoise.noise(v * 0.3 + Vector((0.0, 0.0, 7.7)))
    return max(0.0, base + w * (base / TOP) * bump)


def in_trench(x, y):
    return x >= E and abs(y) < 3.0 and ramp_top(x) < rock0(x, y)


def ground_m(x, y):
    """The ground in metres above the pit's floor: the floor, the trench's slope, the rock, the grass."""
    if abs(x) < E and abs(y) < E:
        return 0.0
    return ramp_top(x) if in_trench(x, y) else rock(x, y)


def rock_pick(z, nz, x, y):
    X, Y = x / S, y / S
    if nz < 0.5 and (max(abs(X), abs(Y)) < E + 1.0 or (X > E - 1.0 and abs(Y) < 4.0) or abs(Y + E) < 1.0):
        return 0                                                          # the pit's, the trench's and the front cut's sheer walls
    if (abs(X) < E and abs(Y) < E) or in_trench(X, Y):
        return 1
    a = math.atan2(Y, X)
    if ground_m(X, Y) < 0.6 + 0.3 * math.sin(5.0 * a) + 0.2 * math.sin(11.0 * a + 1.0):
        return 2
    return 3                                                              # the rock's top and sides, mottled


def H(x, y):
    """The ground's height above the turf's top, in the tile's units."""
    return (Z0 - G) * (1.0 - sst(1.4, 1.48, math.hypot(x, y))) + ground_m(x / S, y / S) * S


class RockLand:
    """The ground as grass_drifts() reads it: its height, its slope, and where tussocks may grow (off the pit, the trench and the front)."""
    flat = False

    def z(self, x, y):
        return H(x, y)

    def slope(self, x, y, e=0.008):
        return math.hypot(H(x + e, y) - H(x - e, y), H(x, y + e) - H(x, y - e)) / (2 * e)

    def clear(self, x, y, r=0.0):
        X, Y = x / S, y / S
        return math.hypot(x, y) + r < 1.38 and max(abs(X), abs(Y)) > E + 2.0 and not (X > E - 1.0 and abs(Y) < 5.0) and Y > -E


land = ground_tile(H, [M['tuff'], M['tuffDark'], M['grassL'], M['tuffMottle']], rock_pick, rings=420, segs=1300)
for f in land.data.polygons:                                              # flat-shaded, so the pit's edges stay crisp
    f.use_smooth = False
grass_drifts(RockLand(), size=0.026, cap=120, seed=12, colours=('#8a9a52', '#9aa05a', '#74884a'))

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
JUNIPERS = [(-18.0, 16.0, 1.0), (-20.0, 2.0, 1.0), (18.0, 16.0, 1.0), (6.0, 20.0, 1.0),
            (-19.0, -6.5, 1.0), (-20.6, -4.4, 0.8), (-17.8, -8.9, 0.7),   # two groups on the slopes either side, facing the front
            (19.4, -7.4, 0.95), (21.0, -9.6, 0.75), (17.6, -9.8, 0.7)]
for k, (x, y, sc) in enumerate(JUNIPERS):
    if math.hypot(x, y) * S > 1.34:
        continue
    zg = ground_m(x, y)
    tube(f'juniperTrunk{k}', M['trunk'], [P(x, y, zg - 0.3), P(x, y, zg + 2.4 * sc)], 0.25 * S * sc)
    TREES += [(P(x + sc * rng.uniform(-1.2, 1.2), y + sc * rng.uniform(-1.2, 1.2), zg + sc * (4.0 + rng.uniform(-0.4, 0.6))).to_tuple(), sc * rng.uniform(1.4, 2.0) * S, 0.85) for _ in range(5)]
blob_cloud('junipers', M['juniper'], TREES)
for k, (x, y) in enumerate(((-6.0, -16.0), (-3.0, -17.0), (2.0, -16.4), (-11.0, -11.0), (11.5, 8.0), (18.0, 0.0))):
    c = P(x, y, ground_m(x, y))
    person(f'pilgrim{k}', c.x, c.y, rng.random() * 6, 'white', z=c.z + 0.01 * S, scale=0.55)

R = Matrix.Rotation(math.radians(-32.0 + 22.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('lalibela')
