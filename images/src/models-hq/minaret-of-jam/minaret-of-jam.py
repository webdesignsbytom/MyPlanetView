# The Minaret of Jam in Afghanistan in the high-quality look (hq.py), laid out in metres (the valley
# narrower than it is and the mountains lower): the Ghurid sultan's brick minaret on its octagonal
# base, its first storey wrapped in a lattice of raised brick strapwork between vertical ribbons, the
# bands of script, the turquoise-glazed inscription near its top, the stepped muqarnas corbels under
# its balconies, the second storey's blind arches, the third's arched openings and the open lantern
# at the top; the gabion walls along the banks where the Jam Rud meets the Hari Rud at its foot, the
# hanging footbridge, the guards' mud-brick house, the ruined towers of Firozkoh on the bare, rugged
# mountains round the valley, poplars, scrub, people.
# Run: blender -b --factory-startup -P minaret-of-jam.py -- minaret-of-jam-1024.png 1024 minaret-of-jam.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import TURF

setup(top='sand')
rng = random.Random(1190)
S = 0.031
TURN = math.radians(-25.0)
L0 = 2.4                                              # the valley floor over the turf: the rivers sink below it
WATER = 0.15                                          # the rivers' surface over the turf: low, so the banks meet it where they slope down at the rim
ZW = WATER - L0                                       # the rivers' surface in the model's heights
ZBED = -L0 - 0.1                                      # just under the river bed: walls and posts start here

M['brickJ'] = cavity(material('jamBrick', '#cfa271', 0.85, vary='#c29466', vary_scale=40, bump=0.15, bump_scale=500), 0.03, 0.55)
M['relief'] = cavity(material('jamRelief', '#ddb886', 0.8, vary='#d3ac7a', vary_scale=40, bump=0.1, bump_scale=500), 0.02, 0.6)
M['turquoise'] = material('jamTurquoise', '#2f9fb0', 0.35, vary='#3cb0bf', vary_scale=60)
M['recessJ'] = material('jamRecess', '#5a3f2c', 0.9)
M['valley'] = material('jamValley', '#cdb68c', 0.9, vary='#c2aa7f', vary_scale=40, bump=0.25, bump_scale=300)
M['gravelJ'] = material('jamGravel', '#b3a895', 0.9, vary='#a59a86', vary_scale=60, bump=0.35, bump_scale=500)
M['rockJ'] = material('jamRock', '#7c6c5f', 0.9, vary='#6a5c51', vary_scale=9, bump=0.6, bump_scale=120)
M['rockJ2'] = material('jamRock2', '#86705f', 0.9, vary='#7b6556', vary_scale=9, bump=0.6, bump_scale=120)
M['scree'] = material('jamScree', '#9d8a76', 0.9, vary='#8c7a68', vary_scale=14, bump=0.45, bump_scale=200)
M['track'] = material('jamTrack', '#dccaa4', 0.9, vary='#d0bd95', vary_scale=60, bump=0.2, bump_scale=400)
M['river'] = material('jamRiver', '#4c8ea2', 0.08, vary='#5a9db0', vary_scale=3, bump=0.04, bump_scale=40, coat=0.8)
M['gabion'] = masonry('gabion', '#9c968c', '#5e5a54', scale=1 / (0.35 * S), rough=0.9, vary='#8c867c')
M['wire'] = material('gabionWire', '#6d6d6a', 0.5, metallic=0.6)
M['mud'] = cavity(material('jamMud', '#c3a47a', 0.9, vary='#b6976d', vary_scale=40, bump=0.2, bump_scale=300), 0.02, 0.6)
M['plasterJ'] = material('jamPlaster', '#e2d0aa', 0.85, vary='#d8c59e', vary_scale=40, bump=0.1, bump_scale=300)
M['ruinJ'] = material('firozkohRuin', '#b3946c', 0.9, vary='#a3855e', vary_scale=30, bump=0.4, bump_scale=200)
M['timberJ'] = material('jamTimber', '#6b4c32', 0.8, vary='#5a3f28', vary_scale=40, bump=0.2, bump_scale=300)
M['blueDoor'] = material('jamBlueDoor', '#3f6fa3', 0.6)
M['cable'] = material('bridgeCable', '#3a3a3c', 0.5, metallic=0.5)
M['poplar'] = material('poplar', '#87a548', 0.8, vary='#7a9a3e', vary_scale=14, bump=0.4, bump_scale=90)
M['wheat'] = material('jamWheat', '#8fb04c', 0.85, vary='#7ea042', vary_scale=60, bump=0.4, bump_scale=600)
M['ripe'] = material('jamRipe', '#d6b65c', 0.85, vary='#c9a74e', vary_scale=60, bump=0.4, bump_scale=600)
M['scrub'] = material('scrub', '#6f7a3f', 0.85, vary='#7d8648', vary_scale=14, bump=0.4, bump_scale=90)


def P(x, y, z):
    return Vector((x * S, y * S, G + (z + L0) * S))


def Z(z):
    return G + (z + L0) * S


def xy(x, y):
    return (x * S, y * S)


def cube(bm, x, y, z, sx, sy, sz, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


def seg_box(bm, a, b, z0, z1, w):
    """A beam from (x, y) point a to b, w across, from z0 to z1."""
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    m = Matrix.Translation(P((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (z0 + z1) / 2)) @ Matrix.Rotation(ang, 4, 'Z')
    bmesh.ops.create_cube(bm, size=1.0, matrix=m @ Matrix.Diagonal((length * S, w * S, (z1 - z0) * S, 1)))


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def line_dist(x, y, pts):
    return min(seg_dist(x, y, *a, *b) for a, b in zip(pts, pts[1:]))


# ------------------------------------------------------------------ the ground: the valley floor, the two rivers, the mountains round it
MX, MY = 2.0, -7.0                                     # the minaret
HARI = [(60.0, -18.0), (34.0, -23.0), (14.0, -28.5), (-8.0, -28.5), (-26.0, -25.0), (-40.0, -24.0), (-60.0, -28.0)]
JAM = [(-40.0, 62.0), (-30.0, 44.0), (-24.0, 26.0), (-18.0, 8.0), (-16.0, -1.0), (-16.0, -19.0), (-14.0, -27.0)]
HW_H, HW_J = 7.5, 4.5                                 # the rivers' half widths
BX, BY0, BY1 = 25.0, -16.5, -34.5                      # the footbridge across the Hari
HX, HY = 26.0, 1.0                                   # the guards' house
LEDGE = 3.2                                           # the height of the rock's beds
PEAKS = [(-42.0, -6.0, 22.0, 10.0, 16.0), (-38.0, 14.0, 28.0, 11.0, 14.0), (-6.0, 32.0, 40.0, 11.0, 9.0), (14.0, 28.0, 32.0, 13.0, 8.0), (34.0, 16.0, 48.0, 11.0, 12.0),
         (44.0, -12.0, 24.0, 7.0, 9.0), (-44.0, 26.0, 30.0, 8.0, 10.0)]
FLATS = [(MX, MY, 13.0), (HX, HY, 11.0), (BX, BY1 - 1.0, 8.0)]   # level ground kept round the minaret, the house and the bridge's far end


def wet(x, y):
    """Under 1 in the rivers: the two joined by a soft minimum, so the confluence runs smoothly."""
    k = 0.12
    es = ((line_dist(x, y, HARI) / HW_H) ** 4, (line_dist(x, y, JAM) / HW_J) ** 4)
    lo = min(es)
    return lo - k * math.log(sum(math.exp((lo - e) / k) for e in es))


def lattice(i, j):
    v = math.sin(i * 127.1 + j * 311.7) * 43758.5453
    return v - math.floor(v)


def vnoise(x, y):
    """Smooth value noise in -1..1."""
    i, j = math.floor(x), math.floor(y)
    fx, fy = x - i, y - j
    sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = lattice(i, j) + (lattice(i + 1, j) - lattice(i, j)) * sx
    b = lattice(i, j + 1) + (lattice(i + 1, j + 1) - lattice(i, j + 1)) * sx
    return 2.0 * (a + (b - a) * sy) - 1.0


def ridged(x, y, f, o):
    """Sharp crests and gullies, about f metres apart: folded noise, 0..1."""
    return (1.0 - abs(vnoise(x / f + o, y / f - o))) ** 2


def mountains(x, y):
    mass = sum(p * math.exp(-((x - cx) / sx) ** 2 - ((y - cy) / sy) ** 2) for cx, cy, p, sx, sy in PEAKS)
    if mass < 0.05:
        return 0.0
    h = mass * (0.55 + 0.3 * ridged(x, y, 13.0, 0.0) + 0.15 * ridged(x, y, 6.0, 3.7)) + 2.6 * smooth(mass / 8.0) * (ridged(x, y, 2.6, 7.1) - 0.4)
    t = max(0.0, h) / LEDGE                           # the rock's beds: ledges of scree, steep faces between
    h = LEDGE * (math.floor(t) + (t - math.floor(t)) ** 3) * 0.65 + max(0.0, h) * 0.35
    keep = min(smooth((line_dist(x, y, HARI) - HW_H - 3.0) / 14.0), smooth((line_dist(x, y, JAM) - HW_J - 3.0) / 12.0),
               *(smooth((math.hypot(x - fx, y - fy) - r) / 10.0) for fx, fy, r in FLATS))
    return max(0.0, h) * keep * smooth((1.47 - math.hypot(x * S, y * S)) / 0.32)


def ground(x, y):
    """Metres over the turf."""
    rim = smooth((PLINTH_R * 0.985 - math.hypot(x * S, y * S)) / 0.14)
    floor = L0 * (1.0 - smooth((1.05 - wet(x, y)) / 0.5)) * rim
    return floor + mountains(x, y)


def Zg(x, y):
    """The ground's height in the model's heights."""
    return ground(x, y) - L0


TRACKS = [[(BX, BY0), (BX - 2.0, BY0 + 3.5), (MX + 9.0, MY - 4.0)], [(BX, BY0 + 1.0), (HX - 2.0, HY - 6.0)],
          [(BX, BY1), (BX - 10.0, -41.0), (-6.0, -42.5), (-22.0, -41.0), (-40.0, -38.0)], [(BX, BY1), (40.0, -35.0), (52.0, -33.0)]]
FIELDS = [(-22.0, -14.0, -40.2, -37.6, 0), (-13.4, -6.0, -40.4, -37.4, 1), (-5.4, 3.0, -40.6, -37.2, 0), (3.6, 11.0, -40.6, -37.0, 1), (11.6, 18.5, -40.4, -36.8, 0),
          (-12.0, -4.0, -46.0, -43.6, 1), (-3.4, 5.0, -46.0, -43.8, 0), (5.6, 13.0, -46.0, -43.6, 1), (31.0, 39.0, -33.0, -29.5, 0)]   # wheat, green or ripe, with bunds between


def on_track(x, y):
    return math.hypot(x - MX, y - MY) < 10.5 or any(line_dist(x, y, t) < 1.6 for t in TRACKS)


ROCK_BEDS = (2, 7)                                    # the two rocks' places in the ground's materials, bed by bed


def pick(z, nz, x, y):
    xm, ym = x / S, y / S
    if wet(xm, ym) < 1.15:
        return 1
    if on_track(xm, ym):
        return 4
    if mountains(xm, ym) > 1.5:
        return ROCK_BEDS[int(z / S / LEDGE) % 2] if nz < 0.8 else 3
    for x0, x1, y0, y1, ripe in FIELDS:
        if x0 < xm < x1 and y0 < ym < y1:
            return 5 + ripe
    return 0


land = terrain('ground', lambda x, y: ground(x / S, y / S) * S + 0.0006, [M['valley'], M['gravelJ'], M['rockJ'], M['scree'], M['track'], M['wheat'], M['ripe'], M['rockJ2']], pick, rings=230, segs=700)
bpy.data.objects.remove(bpy.data.objects['turf'], do_unlink=True)
lathe('turf', M['valley'], [(PLINTH_R, 0), (PLINTH_R, TURF - 0.012), (PLINTH_R - 0.003, TURF - 0.005), (PLINTH_R - 0.01, TURF - 0.001), (0.0, TURF)],
      (0, 0, G - TURF), segs=720)

# the rivers' water: a sheet over the polar grid where the rivers run, its edges dropped to the turf, so
# no gap shows where the banks slope down to it at the base's edge
RINGS, SEGS, RW = 200, 700, PLINTH_R * 0.995
bm = bmesh.new()
grid = [[bm.verts.new((RW * i / RINGS * math.cos(2 * math.pi * k / SEGS), RW * i / RINGS * math.sin(2 * math.pi * k / SEGS), G + WATER * S))
         for k in range(SEGS)] for i in range(1, RINGS + 1)]
for i in range(RINGS - 1):
    for k in range(SEGS):
        j = (k + 1) % SEGS
        a, b = grid[i][k].co, grid[i + 1][j].co
        if wet((a.x + b.x) / 2 / S, (a.y + b.y) / 2 / S) < 1.0:
            bm.faces.new((grid[i][k], grid[i + 1][k], grid[i + 1][j], grid[i][j]))
loose = [v for v in bm.verts if not v.link_faces]
bmesh.ops.delete(bm, geom=loose, context='VERTS')
for e in [e for e in bm.edges if len(e.link_faces) == 1]:
    v0, v1 = e.verts
    lo = [bm.verts.new((v.co.x, v.co.y, G + 0.0004)) for v in (v0, v1)]
    bm.faces.new((v1, v0, lo[0], lo[1]))
finish('rivers', bm, M['river'], smooth_sides=False)

BEFORE = set(bpy.data.objects)
NICHES, OPENINGS = [], []                             # dark niches and openings, as windows() takes them


# ------------------------------------------------------------------ the minaret
class Shaft:
    """A storey's tapering round shaft, from z0 (radius r0) to z1 (radius r1)."""

    def __init__(self, z0, z1, r0, r1):
        self.z0, self.z1, self.r0, self.r1 = z0, z1, r0, r1

    def r(self, z):
        return self.r0 + (self.r1 - self.r0) * (z - self.z0) / (self.z1 - self.z0)

    def v(self, bm, a, z, d):
        rr = self.r(z) + d
        return bm.verts.new(P(MX + rr * math.cos(a), MY + rr * math.sin(a), z))

    def body(self, name, mat):
        lathe(name, mat, [(self.r0 * S, 0.0), (self.r1 * S, (self.z1 - self.z0) * S)], P(MX, MY, self.z0), segs=96)

    def ring(self, name, mat, z0, z1, d):
        """A band round it, standing d out of its face."""
        lathe(name, mat, [((self.r(z0) + d) * S, 0.0), ((self.r(z1) + d) * S, (z1 - z0) * S)], P(MX, MY, z0), segs=96)

    def prism(self, bm, outline, d0, d1):
        """An outline of (angle, z) points on the face, standing out of it from d0 to d1."""
        add_prism(bm, [self.v(bm, a, z, d1) for a, z in outline], [self.v(bm, a, z, d0) for a, z in outline])

    def strip(self, bm, a1, z1, a2, z2, t, d0, d1, pieces=1):
        """A raised strip of brick t wide from (a1, z1) to (a2, z2), run on by half its width at each end,
        in pieces short enough to follow the curve of the face."""
        ra, rb = self.r(z1), self.r(z2)
        du, dz = (a2 - a1) * (ra + rb) / 2, z2 - z1
        length = math.hypot(du, dz)
        eu, ez = du / length * t / 2, dz / length * t / 2
        a1, z1, a2, z2 = a1 - eu / ra, z1 - ez, a2 + eu / rb, z2 + ez
        nu, nz = -ez, eu
        pts = [(a1 + (a2 - a1) * i / pieces, z1 + (z2 - z1) * i / pieces) for i in range(pieces + 1)]
        for (pa, pz), (qa, qz) in zip(pts, pts[1:]):
            rp, rq = self.r(pz), self.r(qz)
            self.prism(bm, [(pa - nu / rp, pz - nz), (qa - nu / rq, qz - nz), (qa + nu / rq, qz + nz), (pa + nu / rp, pz + nz)], d0, d1)

    def niche(self, kind, a, z, w, h, shape, d):
        rr = self.r(z) + d
        kind.append((*xy(MX + rr * math.cos(a), MY + rr * math.sin(a)), Z(z), w * S, h * S, (math.cos(a), math.sin(a)), shape))


RELIEF, LATTICE_A, LATTICE_B, TURQ = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()


def script_band(sh, bm, ground_mat, letter_mat, z0, z1, n, seed):
    """A band of tall Kufic letters (into bm, which is in letter_mat) on its ground: a baseline,
    upright strokes of different heights, a few hooks."""
    rs = random.Random(seed)
    sh.ring(f'scriptBase{z0}', ground_mat, z0, z1, 0.06)
    zb = z0 + 0.25
    lathe(f'scriptLine{z0}', letter_mat, [((sh.r(zb) + 0.15) * S, 0.0), ((sh.r(zb + 0.24) + 0.15) * S, 0.24 * S)], P(MX, MY, zb), segs=96)
    for k in range(n):
        a = 2 * math.pi * (k + rs.uniform(-0.2, 0.2)) / n
        top = zb + (z1 - z0 - 0.45) * rs.choice((0.45, 0.7, 0.95, 0.95))
        sh.strip(bm, a, zb, a, top, 0.24, 0.0, 0.17)
        if rs.random() < 0.35:
            sh.strip(bm, a, top - 0.12, a + 0.3 / sh.r(top), top - 0.12, 0.22, 0.0, 0.16)


# the octagonal base: blind pointed arches in frames, a band of script, its cornice
R8 = 5.4
ap = R8 * math.cos(math.pi / 8)
turn8 = Matrix.Translation(P(MX, MY, 0.0)) @ Matrix.Rotation(math.pi / 8, 4, 'Z')
cylinder('baseSocle', M['brickJ'], (R8 + 0.5) * S, 1.0 * S, (0, 0, -1.4 * S), segs=8, matrix=turn8)
cylinder('base', M['brickJ'], R8 * S, 6.0 * S, (0, 0, -0.4 * S), segs=8, matrix=turn8)
cylinder('baseCornice', M['relief'], (R8 + 0.25) * S, 0.5 * S, (0, 0, 5.2 * S), segs=8, matrix=turn8)
cylinder('baseCornice2', M['relief'], (R8 + 0.12) * S, 0.3 * S, (0, 0, 4.4 * S), segs=8, matrix=turn8)
for k in range(8):
    a = 2 * math.pi * k / 8
    cx, cy, nx, ny = MX + ap * math.cos(a), MY + ap * math.sin(a), math.cos(a), math.sin(a)
    tx, ty = -ny, nx
    half = R8 * math.sin(math.pi / 8)
    for u0, u1, z0, z1 in ((-half + 0.25, half - 0.25, 0.6, 0.95), (-half + 0.25, half - 0.25, 3.85, 4.2), (-half + 0.25, -half + 0.6, 0.95, 3.85), (half - 0.6, half - 0.25, 0.95, 3.85)):
        bmesh.ops.create_cube(RELIEF, size=1.0, matrix=Matrix.Translation(P(cx + tx * (u0 + u1) / 2 + nx * 0.06, cy + ty * (u0 + u1) / 2 + ny * 0.06, (z0 + z1) / 2))
                              @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((0.16 * S, (u1 - u0) * S, (z1 - z0) * S, 1)))
    NICHES.append((*xy(cx + nx * 0.02, cy + ny * 0.02), Z(1.1), 2.6 * S, 2.6 * S, (nx, ny), 'pointed'))

# the first storey: a lattice of strapwork between eight upright ribbons, its bands of script
S1 = Shaft(5.7, 40.0, 4.3, 3.35)
S1.body('storey1', M['brickJ'])
script_band(S1, RELIEF, M['brickJ'], M['relief'], 6.0, 7.7, 64, 3)
S1.ring('band1a', M['relief'], 7.9, 8.2, 0.14)
RIB = 0.36                                            # the ribbons' half width
LZ0, ROWS, HD = 8.2, 5, 4.6
for k in range(8):
    a = 2 * math.pi * k / 8 + math.pi / 2
    S1.prism(RELIEF, [(a - RIB / S1.r(LZ0), LZ0), (a + RIB / S1.r(LZ0), LZ0), (a + RIB / S1.r(31.4), 31.4), (a - RIB / S1.r(31.4), 31.4)], 0.0, 0.18)
    ac = a + math.pi / 8
    w = math.pi / 8 - 0.44 / S1.r(20.0)               # the lattice's half width, as an angle
    for j in range(ROWS):
        zb = LZ0 + 0.25 + j * HD
        for s, bm, d1 in ((-1, LATTICE_A, 0.13), (1, LATTICE_B, 0.11)):
            S1.strip(bm, ac + s * w, zb, ac - s * w, zb + HD / 2, 0.24, -0.05, d1, pieces=5)
            S1.strip(bm, ac - s * w, zb + HD / 2, ac + s * w, zb + HD, 0.24, -0.05, d1, pieces=5)
        zc = zb + HD / 2
        boss = 0.42 / S1.r(zc)
        S1.prism(RELIEF, [(ac, zc - 0.42), (ac + boss, zc), (ac, zc + 0.42), (ac - boss, zc)], 0.0, 0.17)
        for s in (-1, 1):
            zq = zb + (HD / 4 if s < 0 else 3 * HD / 4)
            q = 0.16 / S1.r(zq)
            S1.prism(RELIEF, [(ac - q, zq - 0.16), (ac + q, zq - 0.16), (ac + q, zq + 0.16), (ac - q, zq + 0.16)], 0.0, 0.16)
S1.ring('band1b', M['relief'], 31.4, 31.9, 0.16)
script_band(S1, TURQ, M['relief'], M['turquoise'], 32.3, 35.5, 56, 7)                                  # the turquoise-glazed inscription
S1.ring('band1c', M['relief'], 35.8, 36.2, 0.14)
for k in range(16):
    S1.niche(NICHES, 2 * math.pi * (k + 0.5) / 16, 36.8, 0.7, 2.2, 'pointed', 0.02)
S1.ring('band1d', M['relief'], 39.5, 40.0, 0.1)


def corbel(name, z0, h, r_a, r_b, tiers):
    """Stepped muqarnas corbelling: tiers of brick flaring out from r_a to r_b, each with its row of little niches."""
    for i in range(tiers):
        zi = z0 + h * i / tiers
        ri = r_a + (r_b - r_a) * (i + 1) / tiers
        cylinder(f'{name}{i}', M['relief'] if i % 2 else M['brickJ'], ri * S, h / tiers * S, P(MX, MY, zi), segs=64)
        n = 20 + 4 * i
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * (i % 2)) / n
            NICHES.append((*xy(MX + (ri + 0.02) * math.cos(a), MY + (ri + 0.02) * math.sin(a)), Z(zi + 0.1), 2 * math.pi * ri / n * 0.5 * S,
                           h / tiers * 0.72 * S, (math.cos(a), math.sin(a)), 'pointed'))


def parapet(name, z, r_out, r_in, h):
    annulus(name, M['brickJ'], r_out * S, r_in * S, Z(z), Z(z + h), segs=64, center=xy(MX, MY))
    annulus(name + 'Coping', M['relief'], (r_out + 0.08) * S, (r_in - 0.08) * S, Z(z + h), Z(z + h + 0.18), segs=64, center=xy(MX, MY))


corbel('corbel1', 40.0, 2.6, 3.35, 4.35, 4)
parapet('balcony1', 42.6, 4.35, 4.05, 0.9)

# the second storey: ribbons and two tiers of blind pointed arches in raised frames
S2 = Shaft(42.6, 52.2, 2.95, 2.6)
S2.body('storey2', M['brickJ'])
S2.ring('band2a', M['relief'], 42.6, 43.1, 0.1)
for k in range(8):
    a = 2 * math.pi * k / 8 + math.pi / 2
    S2.prism(RELIEF, [(a - 0.24 / S2.r(43.1), 43.1), (a + 0.24 / S2.r(43.1), 43.1), (a + 0.24 / S2.r(51.6), 51.6), (a - 0.24 / S2.r(51.6), 51.6)], 0.0, 0.14)
    ac = a + math.pi / 8
    for z0, h in ((43.8, 3.3), (47.8, 3.3)):
        w = 0.62 * 2 * math.pi * S2.r(z0) / 8 * 0.5
        S2.niche(NICHES, ac, z0, w, h, 'pointed', 0.08)
        q = (w / 2 + 0.2) / S2.r(z0)
        S2.prism(RELIEF, [(ac - q, z0 - 0.25), (ac + q, z0 - 0.25), (ac + q, z0 + h + 0.25), (ac - q, z0 + h + 0.25)], -0.05, 0.08)
S2.ring('band2m', M['relief'], 47.25, 47.55, 0.1)
S2.ring('band2b', M['relief'], 51.6, 52.2, 0.1)
corbel('corbel2', 52.2, 1.6, 2.6, 3.25, 3)
parapet('balcony2', 53.8, 3.25, 3.0, 0.8)

# the third storey's band of arched openings, the open lantern at the top and its cupola
S3 = Shaft(53.8, 59.0, 2.3, 2.1)
S3.body('storey3', M['brickJ'])
S3.ring('band3a', M['relief'], 53.8, 54.3, 0.1)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8 + math.pi / 2
    S3.niche(OPENINGS, a, 55.0, 0.9, 2.8, 'round', 0.02)
S3.ring('band3b', M['relief'], 58.2, 59.0, 0.15)
cylinder('lanternFloor', M['relief'], 2.35 * S, 0.4 * S, P(MX, MY, 59.0), segs=48)
for k in range(6):                                    # the lantern's piers under its arches
    a = math.pi / 2 + 2 * math.pi * k / 6
    box_m(f'lanternPier{k}', M['brickJ'], Matrix.Translation(P(MX + 1.575 * math.cos(a), MY + 1.575 * math.sin(a), 60.5)) @ Matrix.Rotation(a, 4, 'Z'), (0.45 * S, 0.42 * S, 2.2 * S))
arcade_ring('lantern', M['brickJ'], 1.8 * S, 0.45 * S, Z(61.6), 1.4 * S, 6, 0.7 * S, phase=math.pi / 2, center=xy(MX, MY))
cylinder('lanternCap', M['relief'], 2.0 * S, 0.45 * S, P(MX, MY, 63.0), segs=48)
lathe('cupola', M['brickJ'], [(1.7 * S, 0.0), (1.62 * S, 0.7 * S), (1.2 * S, 1.5 * S), (0.55 * S, 2.0 * S), (0.0, 2.15 * S)], P(MX, MY, 63.45), segs=48, smooth=True)
finish('relief', RELIEF, M['relief'], smooth_sides=False)
finish('latticeA', LATTICE_A, M['relief'], smooth_sides=False)
finish('latticeB', LATTICE_B, M['relief'], smooth_sides=False)
finish('inscription', TURQ, M['turquoise'], smooth_sides=False)

# ------------------------------------------------------------------ the gabion walls along the banks round the minaret's foot
GAB = bmesh.new()


def gabions(x0, x1, y0, y1, z0, z1, along):
    """A row of wire baskets of stones filling the box, each about 2 m long, with a small gap between them."""
    span = (x1 - x0) if along == 'x' else (y1 - y0)
    n = max(1, round(span / 2.0))
    for k in range(n):
        a = (x0 if along == 'x' else y0) + span * k / n
        b = a + span / n - 0.08
        if along == 'x':
            cube(GAB, (a + b) / 2, (y0 + y1) / 2, (z0 + z1) / 2, b - a, y1 - y0, z1 - z0)
        else:
            cube(GAB, (x0 + x1) / 2, (a + b) / 2, (z0 + z1) / 2, x1 - x0, b - a, z1 - z0)


gabions(-12.6, 13.0, -21.9, -20.0, ZBED, -0.9, 'x')
gabions(-11.8, 13.0, -21.1, -19.6, -0.9, 0.2, 'x')
gabions(-12.2, -10.4, -19.95, 0.0, ZBED + 0.02, -0.93, 'y')
gabions(-11.4, -9.9, -19.55, 0.0, -0.93, 0.17, 'y')
finish('gabions', GAB, M['gabion'], smooth_sides=False)

# ------------------------------------------------------------------ the hanging footbridge across the Hari
BR, PLANK = bmesh.new(), bmesh.new()
YA, YB = BY0 - 1.0, BY1 + 1.0                         # the deck's near and far ends, on their abutments
TA, TB = YA + 0.6, YB - 0.6                           # the towers, on the abutments' land side
SAG = 1.0 if TB > TA else -1.0                        # the way along the bridge, near to far


def deck_z(y):
    t = (y - YA) / (YB - YA)
    return 0.6 - 0.8 * 4 * t * (1 - t)


def cable_z(y):
    """The main cables: hung from the towers' tops, anchored in the ground 4 m behind each."""
    t = (y - TA) / (TB - TA)
    if t < 0.0:
        return 4.2 + (Zg(BX, TA - 4.0 * SAG) - 4.2) * min(1.0, -t * abs(TB - TA) / 4.0)
    if t > 1.0:
        return 4.2 + (Zg(BX, TB + 4.0 * SAG) - 4.2) * min(1.0, (t - 1.0) * abs(TB - TA) / 4.0)
    return 4.2 - 3.4 * 4 * t * (1 - t)


for ty in (TA, TB):
    cube(BR, BX, ty, (ZBED + 0.6) / 2, 3.4, 2.4, 0.6 - ZBED)                               # the stone abutment
    for dx in (-1.05, 1.05):
        cube(BR, BX + dx, ty, 0.6 + 1.9, 0.3, 0.3, 3.8)                                    # the towers' posts
    cube(BR, BX, ty, 4.35, 2.5, 0.3, 0.3)
n = 60
for k in range(n):
    y = YA + (YB - YA) * (k + 0.5) / n
    cube(PLANK, BX, y, deck_z(y), 1.8, abs(YB - YA) / n - 0.08, 0.1)
for dx in (-0.8, 0.8):
    tube(f'stringer{dx}', M['timberJ'], [P(BX + dx, YA + (YB - YA) * i / 30, deck_z(YA + (YB - YA) * i / 30) - 0.12).to_tuple() for i in range(31)], 0.08 * S)
for dx in (-1.05, 1.05):
    ys = [TA - 4.0 * SAG] + [TA + (TB - TA) * i / 30 for i in range(31)] + [TB + 4.0 * SAG]
    tube(f'cable{dx}', M['cable'], [P(BX + dx, y, cable_z(y)).to_tuple() for y in ys], 0.06 * S)
    for i in range(1, 22):
        y = TA + (TB - TA) * i / 22
        cube(BR, BX + dx * 0.85, y, (deck_z(y) + cable_z(y)) / 2, 0.05, 0.05, cable_z(y) - deck_z(y))
    tube(f'handrail{dx}', M['cable'], [P(BX + dx * 0.85, YA + (YB - YA) * i / 30, deck_z(YA + (YB - YA) * i / 30) + 1.0).to_tuple() for i in range(31)], 0.04 * S)
    for ty in (TA - 4.0 * SAG, TB + 4.0 * SAG):
        cube(BR, BX + dx, ty, Zg(BX + dx, ty) + 0.2, 0.5, 0.5, 0.8)                         # the cables' stakes
finish('bridgeFrame', BR, M['timberJ'], smooth_sides=False)
finish('bridgeDeck', PLANK, M['wood'], smooth_sides=False)

# ------------------------------------------------------------------ the guards' mud-brick house in its walled yard
MUD, PLAST, TIMB = bmesh.new(), bmesh.new(), bmesh.new()
WIN, DOOR, BLUE = [], [], []
YX0, YX1, YY0, YY1 = HX - 8.0, HX + 8.0, HY - 6.5, HY + 6.5
for a, b in (((YX0, YY0), (HX - 2.5, YY0)), ((HX + 0.5, YY0), (YX1, YY0)), ((YX1, YY0), (YX1, YY1)), ((YX1, YY1), (YX0, YY1)), ((YX0, YY1), (YX0, YY0))):
    seg_box(MUD, a, b, -0.3, 2.0, 0.45)
    seg_box(PLAST, a, b, 2.0, 2.15, 0.55)
for x in (HX - 2.6, HX + 0.6):
    cube(MUD, x, YY0, 1.1, 0.6, 0.6, 2.8)
HB = (HX - 6.5, HX + 3.5, HY + 0.5, HY + 6.0, 3.6)   # the house against the back wall
cube(MUD, (HB[0] + HB[1]) / 2, (HB[2] + HB[3]) / 2, (HB[4] - 0.3) / 2, HB[1] - HB[0], HB[3] - HB[2], HB[4] + 0.3)
for x0, x1, y0, y1 in ((HB[0], HB[1], HB[2], HB[2] + 0.3), (HB[0], HB[1], HB[3] - 0.3, HB[3]), (HB[0], HB[0] + 0.3, HB[2], HB[3]), (HB[1] - 0.3, HB[1], HB[2], HB[3])):
    cube(PLAST, (x0 + x1) / 2, (y0 + y1) / 2, HB[4] + 0.3, x1 - x0, y1 - y0, 0.6)
for k in range(9):
    cube(TIMB, HB[0] + 0.6 + k * (HB[1] - HB[0] - 1.2) / 8, HB[2] - 0.15, HB[4] - 0.35, 0.18, 0.5, 0.18)
cube(MUD, HX + 5.0, HY + 3.5, 1.3, 4.6, 4.6, 3.2)
cube(PLAST, HX + 5.0, HY + 3.5, 2.95, 4.8, 4.8, 0.2)
for x in (HB[0] + 1.6, HB[0] + 4.2, HB[1] - 1.4):
    WIN.append((*xy(x, HB[2] - 0.04), Z(1.4), 0.8 * S, 1.0 * S, (0, -1), 'rect'))
BLUE.append((*xy(HB[0] + 6.6, HB[2] - 0.04), Z(0.0), 1.1 * S, 2.2 * S, (0, -1), 'rect'))
DOOR.append((*xy(HX + 5.0, HY + 1.18), Z(0.0), 1.0 * S, 2.0 * S, (0, -1), 'rect'))
for k in range(5):                                    # a stack of firewood by the gate
    cylinder(f'log{k}', M['timberJ'], 0.14 * S, 2.0 * S, (0, 0, 0), segs=8,
             matrix=Matrix.Translation(P(HX + 3.5, YY0 + 1.0 + 0.3 * (k % 3), 0.15 + 0.26 * (k // 3))) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
finish('houseMud', MUD, M['mud'], smooth_sides=False)
finish('housePlaster', PLAST, M['plasterJ'], smooth_sides=False)
finish('houseTimber', TIMB, M['timberJ'], smooth_sides=False)

# ------------------------------------------------------------------ the ruined towers and walls of Firozkoh on the slopes
RUIN = bmesh.new()


def foot(x, y, r):
    return min(Zg(x + r * math.cos(a), y + r * math.sin(a)) for a in (2 * math.pi * k / 8 for k in range(8))) - 0.4


def ruined_tower(x, y, r, h, seed):
    rs = random.Random(seed)
    z0 = foot(x, y, r)
    bmesh.ops.create_cone(RUIN, cap_ends=True, cap_tris=False, segments=16, radius1=(r + 0.3) * S, radius2=r * S, depth=(h + Zg(x, y) - z0) * S,
                          matrix=Matrix.Translation(P(x, y, (z0 + Zg(x, y) + h) / 2)))
    for k in range(10):                               # the broken top: stubs of wall of uneven height
        a = 2 * math.pi * k / 10 + rs.uniform(-0.1, 0.1)
        hk = rs.uniform(0.3, 2.4) if k % 3 else rs.uniform(0.0, 0.6)
        cube(RUIN, x + (r - 0.35) * math.cos(a), y + (r - 0.35) * math.sin(a), Zg(x, y) + h + hk / 2, 0.7, 1.05, hk, rot=a)
    cube(RUIN, x, y, Zg(x, y) + h - 0.6, 2 * r - 0.9, 2 * r - 0.9, 0.3)


def ruined_wall(pts, seed):
    rs = random.Random(seed)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(1, round(math.hypot(bx - ax, by - ay) / 2.0))
        for k in range(n):
            x0, y0 = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
            x1, y1 = ax + (bx - ax) * (k + 1) / n, ay + (by - ay) * (k + 1) / n
            z0 = min(Zg(x0, y0), Zg(x1, y1)) - 0.4
            top = max(Zg(x0, y0), Zg(x1, y1)) + rs.uniform(0.6, 2.4)
            seg_box(RUIN, (x0, y0), (x1, y1), z0, top, 0.9)


for k, (x, y, r, h) in enumerate(((-29.0, 2.0, 2.2, 5.5), (19.0, 17.0, 2.0, 4.5), (37.0, 3.0, 2.4, 5.5))):
    ruined_tower(x, y, r, h, 20 + k)
ruined_wall([(-29.0, 2.0), (-27.0, 8.0)], 31)
ruined_wall([(37.0, 3.0), (32.0, 7.0)], 32)
ruined_wall([(19.0, 17.0), (25.0, 14.5)], 33)
finish('ruins', RUIN, M['ruinJ'], smooth_sides=False)

# ------------------------------------------------------------------ poplars along the banks, scrub on the slopes, boulders in the riverbeds
POPLARS = [(-24.0, -35.0, 13.0), (-28.5, -35.5, 15.0), (-31.5, -32.0, 12.0), (-20.0, -37.0, 11.0), (36.0, 3.0, 14.0), (37.5, -2.0, 12.5),
           (-25.0, -11.0, 13.0), (-26.5, -16.5, 11.5), (-24.5, -5.0, 12.0)]
for k, (x, y, h) in enumerate(POPLARS):
    z = Zg(x, y)
    cylinder(f'poplarTrunk{k}', M['trunk'], 0.25 * S, h * 0.3 * S, P(x, y, z - 0.2), segs=8)
    lathe(f'poplar{k}', M['poplar'], [(0.0, 0.0), (1.2 * S, h * 0.1 * S), (1.75 * S, h * 0.35 * S), (1.5 * S, h * 0.62 * S), (0.75 * S, h * 0.86 * S), (0.0, h * S)],
          P(x, y, z + h * 0.18), segs=16, smooth=True)


def scrub_ok(p, m):
    x, y = p.x / S, p.y / S
    return (m == 3 or (m == 0 and rng.random() < 0.25)) and math.hypot(p.x, p.y) < 1.44 and math.hypot(x - MX, y - MY) > 14.0 and math.hypot(x - HX, y - HY) > 10.0 and not on_track(x, y)


blobs = []
for p in scatter_on(land, 1100, (-1.5, 1.5, -1.5, 1.5), scrub_ok, seed=9):
    r = rng.uniform(0.35, 0.7) * S
    blobs.append(((p.x, p.y, p.z + r * 0.35), r, 0.7))
blob_cloud('scrub', M['scrub'], blobs)
stones = []
for p in scatter_on(land, 900, (-1.5, 1.5, -1.5, 1.5), lambda p, m: m == 1 and p.z > G + 0.25 * L0 * S and math.hypot(p.x, p.y) < 1.46, seed=4):
    r = rng.uniform(0.3, 0.7) * S
    stones.append(((p.x, p.y, p.z), r, 0.6))
blob_cloud('boulders', M['rock'], stones)

for k, (x, y) in enumerate(((-11.0, -38.6), (-8.0, -39.2), (6.0, -38.4), (8.6, -39.4), (-9.5, -44.6))):   # stooks of cut wheat
    lathe(f'stook{k}', M['ripe'], [(0.0, 0.0), (0.6 * S, 0.0), (0.55 * S, 0.7 * S), (0.3 * S, 1.2 * S), (0.0, 1.4 * S)], P(x, y, Zg(x, y) - 0.05), segs=12, smooth=True)

# ------------------------------------------------------------------ people
SPOTS = [(MX - 7.0, MY - 7.0, 0.0), (MX + 7.5, MY - 5.5, 0.0), (MX + 3.0, MY - 9.0, 0.0), (MX - 8.5, MY + 3.0, 0.0), (BX, -24.0, deck_z(-24.0) + 0.05),
         (HX - 4.0, YY0 - 1.5, 0.0), (BX - 6.0, -40.5, Zg(BX - 6.0, -40.5)), (-7.0, -38.0, Zg(-7.0, -38.0))]
for k, (x, y, z) in enumerate(SPOTS):
    person(f'p{k}', *xy(x, y), rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], scale=0.88, z=Z(z) + 0.0006)

windows('niches', M['recessJ'], NICHES, depth=0.06 * S)
windows('openings', M['recessJ'], OPENINGS, depth=0.1 * S)
glazed('windows', WIN, M['timberJ'], depth=0.1 * S)
glazed('doors', DOOR, M['timberJ'], glass=M['door'], depth=0.1 * S, bars=False)
glazed('blueDoor', BLUE, M['timberJ'], glass=M['blueDoor'], depth=0.1 * S, bars=False)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
for ob in (land, bpy.data.objects['turf'], bpy.data.objects['rivers']):
    ob.matrix_world = R @ ob.matrix_world
render('minaret-of-jam')
