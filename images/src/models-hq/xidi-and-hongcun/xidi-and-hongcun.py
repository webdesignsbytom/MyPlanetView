# Xidi and Hongcun in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: Hongcun's
# South Lake, the scene the two Huizhou villages of southern Anhui are known by. An irregular crescent of
# still green water lies across the middle of the tile, its horns reaching forward. A stone dyke crosses
# it on the slant with a single-arched stone bridge at its middle, stairs over its hump and low parapets,
# the arch ringed in voussoirs and doubled into a circle by its reflection. On the north bank a stone
# embankment with washing steps runs in front of the village: white lime-washed houses with black-tiled
# roofs, their gables raised in stepped horse-head walls capped in tile with upturned ends, their fronts
# almost blind but for small windows under little tiled hoods and doorways under carved brick canopies;
# South Lake Academy stands in the middle with its hall behind. The houses climb the slope in two rows
# to a wooded hill behind; willows stand at the horns of the lake and on the south bank, where a path runs
# along the water, art students paint at their easels, lotus leaves float in the west of the lake, and
# two great old trees mark the village's entrance.
# Run: blender -b --factory-startup -P xidi-and-hongcun.py -- xidi-and-hongcun-1024.png 1024 xidi-and-hongcun.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts
from mathutils import noise

setup(base=False)
rng = random.Random(2000)


class RPlan(Plan):
    """A Plan turned on the tile, so the house fronts (facing -y) look at the camera."""

    def __init__(self, scale, angle, origin=(0.0, 0.0)):
        super().__init__(scale, origin)
        self.c, self.s = math.cos(angle), math.sin(angle)
        self.zoff = 0.0

    def xy(self, x, y):
        x, y = x - self.ox, y - self.oy
        return ((x * self.c - y * self.s) * self.S, (x * self.s + y * self.c) * self.S)

    def p(self, x, y, z=0.0):
        X, Y = self.xy(x, y)
        return Vector((X, Y, G + (z + self.zoff) * self.S))

    def back(self, X, Y):
        """Tile units to the plan's metres."""
        return (X * self.c + Y * self.s) / self.S + self.ox, (-X * self.s + Y * self.c) / self.S + self.oy

    def opening(self, lst, x, y, z, w, h, nx, ny, shape='rect'):
        q = self.p(x, y, z)
        lst.append((q.x, q.y, q.z, w * self.S, h * self.S, (nx * self.c - ny * self.s, nx * self.s + ny * self.c), shape))


PL = RPlan(0.034, math.radians(-20.0))
S = PL.S
K = Kit(PL)
RIN = (PLINTH_R - 0.01) / S                                            # where the ground tile's top meets its rounded edge, in metres
WL = -0.45                                                             # the lake's level


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def nz(a, b, c):
    return noise.noise(Vector((a, b, c)))


# ------------------------------------------------------------------ materials
M['xhWall'] = cavity(material('xhWall', '#efece4', 0.9, vary='#d6d0c3', vary_scale=1.0 / (2.5 * S), bump=0.15, bump_scale=1.0 / (0.05 * S)), 0.03, 0.75)
M['xhPlinth'] = material('xhPlinth', '#8e8b83', 0.9, vary='#7f7c75', vary_scale=1.0 / (0.5 * S), bump=0.35, bump_scale=1.0 / (0.04 * S))
M['xhTile'] = cavity(material('xhTile', '#4b4d50', 0.8, vary='#404245', vary_scale=1.0 / (1.5 * S), bump=0.4, bump_scale=1.0 / (0.08 * S)), 0.04, 0.6)
M['xhCap'] = material('xhCap', '#3c3e41', 0.75, vary='#36383b', vary_scale=1.0 / (0.6 * S))
M['xhStone'] = cavity(material('xhStone', '#9d988d', 0.85, vary='#8c877c', vary_scale=1.0 / (0.4 * S), bump=0.4, bump_scale=1.0 / (0.05 * S)), 0.03, 0.7)
M['xhBridge'] = cavity(material('xhBridge', '#8f897c', 0.88, vary='#827c70', vary_scale=1.0 / (0.7 * S), bump=0.5, bump_scale=1.0 / (0.06 * S)), 0.04, 0.65)
M['xhRing'] = material('xhRing', '#7b766b', 0.85, vary='#706b61', vary_scale=1.0 / (0.3 * S), bump=0.4, bump_scale=1.0 / (0.05 * S))
M['xhBrick'] = material('xhBrick', '#8d8981', 0.85, vary='#827e77', vary_scale=1.0 / (0.2 * S), bump=0.5, bump_scale=1.0 / (0.03 * S))
M['xhDoor'] = material('xhDoor', '#4d3a2b', 0.7, vary='#433226', vary_scale=1.0 / (0.3 * S))
M['xhShade'] = material('xhShade', '#2e2b28', 0.8)
M['xhLattice'] = material('xhLattice', '#6b4c33', 0.7)
M['xhPlaque'] = material('xhPlaque', '#3b2c21', 0.5, coat=0.3)
M['xhWater'] = material('xhWater', '#46695a', 0.12, vary='#3f6253', vary_scale=1.0 / (5.0 * S), bump=0.03, bump_scale=1.0 / (0.8 * S), coat=0.4)
M['xhLotus'] = material('xhLotus', '#5b8a3a', 0.6, vary='#6d9a44', vary_scale=1.0 / (0.8 * S))
M['xhCanvas'] = material('xhCanvas', '#f2efe6', 0.8)
M['xhEasel'] = material('xhEasel', '#6b4f36', 0.75)


# ------------------------------------------------------------------ South Lake: an irregular crescent, its horns reaching forward
XT = 24.0                                                              # its horns' tips, either side


def yc(x):
    return -17.0 - 0.016 * x * x


def hw(x):
    return 10.0 * max(0.0, 1.0 - (x / XT) ** 2) ** 0.55


def yb(x):
    """The north shore, the village's."""
    return yc(x) + hw(x) + (0.5 * nz(x * 0.13, 1.0, 0.3) + 0.2 * nz(x * 0.45, 1.5, 0.3)) * smooth(hw(x) / 1.5)


def yf(x):
    """The south shore."""
    return yc(x) - hw(x) + (0.8 * nz(x * 0.11, 4.0, 0.3) + 0.3 * nz(x * 0.4, 4.5, 0.3)) * smooth(hw(x) / 1.5)


def yv(x):
    """The village's line: its rows and terraces follow the shore's sweep."""
    return -7.5 - 0.016 * x * x


XS = [-XT + 2 * XT * k / 90 for k in range(91)]
SHORE_B = [(x, yb(x)) for x in XS]
LAKE = SHORE_B + [(x, yf(x)) for x in reversed(XS[1:-1])]


def seg_d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def inside(poly, px, py):
    hit = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
            hit = not hit
    return hit


GX0, GY0, GS, GNX, GNY = -28.0, -32.0, 0.5, 113, 61                    # the lake's distance field, on a grid
SDF = []
for j in range(GNY):
    row = []
    for i in range(GNX):
        px, py = GX0 + i * GS, GY0 + j * GS
        dist = min(seg_d(px, py, *a, *b) for a, b in zip(LAKE, LAKE[1:] + LAKE[:1]))
        row.append(dist if inside(LAKE, px, py) else -dist)
    SDF.append(row)


def lake_d(x, y):
    """How far (m) into the lake (negative on land), and whether the shore near here is the village's side."""
    back = y > yc(max(-XT, min(XT, x)))
    fx, fy = (x - GX0) / GS, (y - GY0) / GS
    if not (0.0 <= fx < GNX - 1 and 0.0 <= fy < GNY - 1):
        return -9.0, back
    i, j = int(fx), int(fy)
    tx, ty = fx - i, fy - j
    a = SDF[j][i] + (SDF[j][i + 1] - SDF[j][i]) * tx
    b = SDF[j + 1][i] + (SDF[j + 1][i + 1] - SDF[j + 1][i]) * tx
    return a + (b - a) * ty, back


# the dyke across the lake on the slant, the bridge at its middle (its arch faces the camera's way)
TX, TY = -math.sqrt(0.5), math.sqrt(0.5)                               # along the dyke, from the south bank to the north
NX_, NY_ = -math.sqrt(0.5), -math.sqrt(0.5)                            # its face towards the camera
CX, CY = 0.0, -17.0                                                    # the bridge's middle
DYKE, DYKE_B = 16.0, 13.0                                              # the dyke's length to the south bank, and to the north
SPAN = 9.0                                                             # the bridge's half-length along the dyke


def along_dyke(x, y):
    return (x - CX) * TX + (y - CY) * TY, (x - CX) * NX_ + (y - CY) * NY_


# ------------------------------------------------------------------ the ground: the lake's bed, the soft south bank, the north embankment, the village's terraces, the hill behind
def bed(d):
    return WL + 0.05 - 0.3 * smooth(d / 0.6) - smooth(d / 2.5)


def hill(x, y):
    s = y - yv(x)
    return 8.0 * smooth((s - 25.0) / 8.0) * (0.85 + 0.15 * nz(x * 0.1, y * 0.1, 7.0))


def terrace(x, y):
    """The second row's terrace, a metre up, ending with the village (no step out in the meadows either side)."""
    return smooth((y - yv(x) - 13.5) / 2.0) * smooth((31.0 - abs(x)) / 2.5)


def ground_raw(x, y):
    d, back = lake_d(x, y)
    soft = bed(d) if d > 0.0 else WL + 0.05 + (-WL - 0.05) * smooth(-d / 1.8)
    if back:
        hard = smooth((XT - 1.0 - abs(x)) / 1.0)
        firm = bed(d) if d > -0.3 else 0.0                              # the embankment's wall hides the step
        z = hard * firm + (1.0 - hard) * soft
        if d < -0.3:
            z += terrace(x, y)
    else:
        z = soft
    return z + hill(x, y) + 0.04 * nz(x * 0.4, y * 0.4, 3.0) * smooth(-d / 2.0)


EASE_N = 720                                                           # the ground eased down to the rim, the wider the higher it stands there
EASE_W = []
for k in range(EASE_N):
    e = ground_raw(RIN * math.cos(2 * math.pi * k / EASE_N), RIN * math.sin(2 * math.pi * k / EASE_N))
    EASE_W.append(min(max(1.3 * e, 2.5), 8.0))


def ground(x, y):
    z = ground_raw(x, y)
    r = math.hypot(x, y)
    f = (math.atan2(y, x) / (2 * math.pi)) % 1.0 * EASE_N
    k = int(f) % EASE_N
    w = EASE_W[k] + (EASE_W[(k + 1) % EASE_N] - EASE_W[k]) * (f - int(f))
    if r > RIN - w and z > 0.0:
        z *= smooth((RIN - r) / w)
    return z


class Ground(Land):
    def pick(self, z, nzv, x, y):
        mx, my = PL.back(x, y)
        d, back = lake_d(mx, my)
        if d > -0.05:
            return self.i['bed']
        if math.hypot(x, y) > PLINTH_R - 0.03:
            return 0
        if back and abs(mx) < 28.5 + 1.5 * nz(my * 0.2, 0.0, 5.0) and hill(mx, my) < 0.25 and (my > yv(mx) + 1.5 or d > -4.5):
            return self.i['pave']
        if not back and -3.0 < d < -1.7:
            return self.i['path']
        if not back and d > -0.9:
            return self.i['mud']
        if nzv < 0.45 and hill(mx, my) < 0.5:
            return 1
        return 0


land = Ground(base=lambda x, y: ground(*PL.back(x, y)) * S, grass=('#6d9842', '#77a148'), earth='#7a6247')
land.i = {'pave': land.mat(material('xhPave', '#a09c92', 0.9, vary='#8f8b82', vary_scale=1.0 / (1.2 * S), bump=0.3, bump_scale=1.0 / (0.06 * S))),
          'path': land.mat(material('xhPath', '#a59b86', 0.95, vary='#978d78', vary_scale=1.0 / (0.8 * S), bump=0.3, bump_scale=1.0 / (0.05 * S))),
          'mud': land.mat(material('xhMud', '#6e6450', 0.9, vary='#5f5644', vary_scale=1.0 / (0.6 * S), bump=0.3, bump_scale=1.0 / (0.05 * S))),
          'bed': land.mat(material('xhBed', '#4a4a3a', 0.9))}
land.build()


# ------------------------------------------------------------------ the water, the embankment, the washing steps, lotus
K.solid('water', [(-27.0, -29.0), (27.0, -29.0), (27.0, -4.0), (-27.0, -4.0)], WL - 0.3, WL)     # under the land but where the lake is

WALL = [p for p in SHORE_B if abs(p[0]) < XT - 0.7]


def shore_normal(k, pts):
    (ax, ay), (bx, by) = pts[max(0, k - 1)], pts[min(len(pts) - 1, k + 1)]
    length = math.hypot(bx - ax, by - ay)
    return (by - ay) / length, -(bx - ax) / length                      # to the right, out over the water


FACE = [(x + nx * 0.15, y + ny * 0.15) for k, (x, y) in enumerate(WALL) for nx, ny in [shore_normal(k, WALL)]]
INNER = [(x - nx * 0.6, y - ny * 0.6) for k, (x, y) in enumerate(WALL) for nx, ny in [shore_normal(k, WALL)]]
for k in range(len(WALL) - 1):
    K.solid('stone', [FACE[k], FACE[k + 1], INNER[k + 1], INNER[k]], -1.3, 0.12)

for sx in (-15.5, 12.5):                                               # washing steps down to the water
    k = min(range(len(WALL)), key=lambda i: abs(WALL[i][0] - sx))
    nx, ny = shore_normal(k, WALL)
    a = math.atan2(ny, nx) - math.pi / 2
    for step in range(3):
        out = 0.15 + 0.38 * (step + 0.5)
        K.turned_box('stone', WALL[k][0] + nx * out, WALL[k][1] + ny * out, 1.8, 0.42, -1.3, -0.05 - 0.17 * step, a)

LOTUS = []
for _ in range(400):                                                    # lotus leaves in the west of the lake
    if len(LOTUS) >= 48:
        break
    x, y = rng.uniform(-21.0, -9.0), rng.uniform(-24.0, -13.0)
    if math.hypot((x + 15.0) / 1.4, y + 19.0) > 3.8 + 0.8 * nz(x * 0.4, y * 0.4, 8.0) or lake_d(x, y)[0] < 0.9:
        continue
    if abs(along_dyke(x, y)[1]) < 3.0 or any(math.hypot(x - lx, y - ly) < 0.75 for lx, ly in LOTUS):
        continue
    LOTUS.append((x, y))
    K.blob('lotus', x, y, WL + 0.04, rng.uniform(0.32, 0.5), 0.12)


# ------------------------------------------------------------------ the dyke and the bridge
def dyke_quad(u0, u1, half):
    return [(CX + TX * u0 + NX_ * half, CY + TY * u0 + NY_ * half), (CX + TX * u1 + NX_ * half, CY + TY * u1 + NY_ * half),
            (CX + TX * u1 - NX_ * half, CY + TY * u1 - NY_ * half), (CX + TX * u0 - NX_ * half, CY + TY * u0 - NY_ * half)]


for u0, u1 in ((-DYKE, -SPAN + 0.3), (SPAN - 0.3, DYKE_B)):
    K.solid('stone', dyke_quad(u0, u1, 1.5), -1.4, 0.1)
    k0, k1 = (u0 + 0.15, u1) if u0 < -SPAN else (u0, u1 - 0.15)
    for side in (-1, 1):                                                # kerbs along its edges, a little proud of its sides
        q = dyke_quad(k0, k1, 1.55)
        inner = dyke_quad(k0, k1, 1.2)
        if side > 0:
            K.solid('bridge', [q[0], q[1], inner[1], inner[0]], 0.05, 0.24)
        else:
            K.solid('bridge', [inner[3], inner[2], q[2], q[3]], 0.05, 0.24)

R_ARC, Z_SPRING = 3.5, WL - 0.15


def deck(u):
    return 0.1 + 3.5 * max(0.0, 1.0 - (u / SPAN) ** 2) ** 0.9


prof = [(-SPAN, -1.6), (-R_ARC, -1.6), (-R_ARC, Z_SPRING)]
prof += [(R_ARC * math.cos(math.pi * (1 - k / 24)), Z_SPRING + R_ARC * math.sin(math.pi * (1 - k / 24))) for k in range(1, 24)]
prof += [(R_ARC, Z_SPRING), (R_ARC, -1.6), (SPAN, -1.6), (SPAN, 0.1)]
TREADS = 36
for k in range(TREADS):                                                # the stairs over the hump
    ua, ub = SPAN - 2 * SPAN * k / TREADS, SPAN - 2 * SPAN * (k + 1) / TREADS
    zt = deck((ua + ub) / 2)
    prof += [(ua, zt), (ub, zt)]
prof.append((-SPAN, 0.1))
K.relief('bridge', CX, CY, NX_, NY_, -1.7, 1.7, prof)
for side in (-1, 1):                                                   # the parapets, a little proud of the faces
    top = [(SPAN - 0.3 - 2 * (SPAN - 0.3) * k / 30, 0.0) for k in range(31)]
    pp = [(u, deck(u) + 0.62) for u, _ in top] + [(u, deck(u) - 0.25) for u, _ in reversed(top)]
    d0, d1 = (1.4, 1.78) if side > 0 else (-1.78, -1.4)
    K.relief('bridge', CX, CY, NX_, NY_, d0, d1, pp)
    for end in (-1, 1):                                                # the posts at its ends
        uc = end * (SPAN - 0.35)
        d0p, d1p = (1.3, 1.86) if side > 0 else (-1.86, -1.3)
        K.relief('stone', CX, CY, NX_, NY_, d0p, d1p, [(uc - 0.3, 0.0), (uc + 0.3, 0.0), (uc + 0.3, deck(uc) + 0.95), (uc - 0.3, deck(uc) + 0.95)])
        K.relief('cap', CX, CY, NX_, NY_, d0p - 0.05, d1p + 0.05, [(uc - 0.36, deck(uc) + 0.95), (uc + 0.36, deck(uc) + 0.95), (uc + 0.2, deck(uc) + 1.15), (uc - 0.2, deck(uc) + 1.15)])
VOUSS = 15
for k in range(VOUSS):                                                 # the arch's ring of voussoirs, the keystone proud
    a0, a1 = math.pi * k / VOUSS + 0.006, math.pi * (k + 1) / VOUSS - 0.006
    r0, r1 = R_ARC - 0.06, R_ARC + 0.48
    d1 = 1.84
    if k == VOUSS // 2:
        r1, d1 = R_ARC + 0.62, 1.92
    ring = [(r0 * math.cos(a0 + (a1 - a0) * j / 3), Z_SPRING + r0 * math.sin(a0 + (a1 - a0) * j / 3)) for j in range(4)]
    ring += [(r1 * math.cos(a1 - (a1 - a0) * j / 3), Z_SPRING + r1 * math.sin(a1 - (a1 - a0) * j / 3)) for j in range(4)]
    K.relief('ring', CX, CY, NX_, NY_, 1.6, d1, ring)


# ------------------------------------------------------------------ the Huizhou houses
HOUSES = []                                                            # footprints, for the trees and people to keep clear of


def roll(xa, ya, za, xb, yb_, zb, ax, ay):
    """A tile roll down a roof's slope from (xa, ya, za) to (xb, yb_, zb); (ax, ay) runs across it."""
    bm = K.bm('cap')
    ends = []
    for x, y, z in ((xa, ya, za), (xb, yb_, zb)):
        ends.append([bm.verts.new(PL.p(x - ax * 0.1, y - ay * 0.1, z - 0.03)), bm.verts.new(PL.p(x + ax * 0.1, y + ay * 0.1, z - 0.03)),
                     bm.verts.new(PL.p(x + ax * 0.06, y + ay * 0.06, z + 0.13)), bm.verts.new(PL.p(x - ax * 0.06, y - ay * 0.06, z + 0.13))])
    add_prism(bm, ends[0], ends[1])


def coping(x, y, nx, ny, w, z, dc, half, lift=0.0, rise=0.25):
    """A wall's tiled coping, w long, its top at z: a little gabled cap overhanging both faces."""
    K.side_prism('cap', x, y, nx, ny, w, [(dc - half, z - 0.03 + lift), (dc + half, z - 0.03 + lift), (dc + half, z + 0.07 + lift),
                                          (dc, z + rise + lift), (dc - half, z + 0.07 + lift)])


def horse_wall(cx, cy, nx, ny, half_w, foot, roofz, ridge, steps, t=0.5):
    """A horse-head gable wall on the house's face at (cx, cy), normal (nx, ny): it climbs in `steps` steps
    each side, each a little above the roof (roofz(u)) under it, to a top step over the ridge; every step
    capped in tile, its outer end turned up as a horse's head."""
    sw = half_w / (steps + 0.5)
    zs = [roofz(half_w - (i + 1) * sw) + 0.55 for i in range(steps)] + [ridge + 0.75]
    prof = [(-half_w, foot), (half_w, foot), (half_w, zs[0])]
    for i in range(steps):
        prof += [(half_w - (i + 1) * sw, zs[i]), (half_w - (i + 1) * sw, zs[i + 1])]
    prof.append((-(half_w - steps * sw), zs[steps]))
    for i in reversed(range(steps)):
        prof += [(-(half_w - (i + 1) * sw), zs[i]), (-(half_w - i * sw), zs[i])]
    K.relief('wall', cx, cy, nx, ny, -t, 0.05, prof)
    dc, half = (0.05 - t) / 2, (t + 0.05) / 2 + 0.14
    at = lambda u: (cx - ny * u, cy + nx * u)
    for i in range(steps):
        for s in (-1, 1):
            coping(*at(s * (half_w - (i + 0.5) * sw)), nx, ny, sw + 0.12, zs[i], dc, half)
    coping(*at(0.0), nx, ny, 2 * (half_w - steps * sw) + 0.12, zs[steps], dc, half)
    for i in range(steps + 1):
        for s in (-1, 1):
            coping(*at(s * (half_w - i * sw - 0.2)), nx, ny, 0.6, zs[i], dc, half + 0.04, lift=0.08, rise=0.34)


def gate(x, y, w=1.4, h=2.4, tiers=1):
    """A doorway in its stone frame, its leaves, a stone step, and over it a carved brick canopy under a tiled hood."""
    K.opening('stone', x, y, -0.05, w + 0.5, h + 0.3, 0.0, -1.0, 'rect', 0.36)
    K.opening('door', x, y, 0.0, w, h, 0.0, -1.0, 'rect', 0.28)
    K.opening('shade', x, y, 0.0, 0.05, h, 0.0, -1.0, 'rect', 0.3)
    K.box('stone', x - w / 2 - 0.45, y - 0.7, x + w / 2 + 0.45, y + 0.3, -0.25, 0.16)
    hb = w / 2 + 0.55
    z = h + 0.3
    for tier in range(tiers):
        K.relief('brick', x, y, 0.0, -1.0, -0.1, 0.26, [(-hb, z), (hb, z), (hb, z + 0.95), (-hb, z + 0.95)])
        for zz in (z + 0.25, z + 0.62):
            K.relief('stone', x, y, 0.0, -1.0, -0.1, 0.32, [(-hb + 0.1, zz), (hb - 0.1, zz), (hb - 0.1, zz + 0.09), (-hb + 0.1, zz + 0.09)])
        top = z + 0.95
        K.side_prism('cap', x, y, 0.0, -1.0, 2 * hb + 0.9, [(-0.1, top - 0.02), (0.85, top - 0.18), (0.85, top - 0.06), (-0.1, top + 0.35)])
        for s in (-1, 1):
            K.side_prism('cap', x + s * (hb + 0.35), y, 0.0, -1.0, 0.3, [(-0.1, top + 0.02), (0.92, top - 0.12), (0.92, top + 0.06), (-0.1, top + 0.48)])
        z = top + 0.45
        hb -= 0.35


def win(x, y, z, w=0.8, h=0.9, lattice=False):
    """A small window in a stone (or wooden) frame with a sill and bars, under a little tiled hood."""
    frame = 'lattice' if lattice else 'stone'
    K.window(x, y, z, w, h, 0.0, -1.0, shape='rect', frame=frame, glass='shade', sill=True, bars=False, depth=0.3)
    for k in range(1, 4 if lattice else 2):
        K.opening(frame, x - w / 2 + w * k / (4 if lattice else 2), y, z, 0.06, h, 0.0, -1.0, 'rect', 0.4)
    K.opening(frame, x, y, z + h * 0.55, w, 0.06, 0.0, -1.0, 'rect', 0.44)
    m = max(0.18, min(w, h) * 0.14)
    top = z + h + m + 0.12
    K.side_prism('cap', x, y, 0.0, -1.0, w + 2 * m + 0.6, [(-0.1, top - 0.02), (0.5, top - 0.12), (0.5, top - 0.02), (-0.1, top + 0.24)])


def huizhou(x0, y0, x1, y1, H, kind, steps=2, z0=0.0, door=0.5, wins=(), lattice=(), foot=-0.2, gate_w=1.4, tiers=1):
    """A Huizhou house: white walls on a stone base, a black-tiled roof between horse-head walls. kind 'gable':
    the ridge runs back from the front, which is a stepped gable wall; 'eave': the ridge runs along the front,
    whose wall rises to a coped parapet, the stepped walls at its ends. Its door at `door` across its front;
    wins: (across, z) small windows; lattice: (across, z) wooden lattice windows."""
    W, D = x1 - x0, y1 - y0
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    PL.zoff = z0
    HOUSES.append((x0, y0, x1, y1))
    K.box('wall', x0, y0, x1, y1, foot, H)
    K.band('plinth', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], foot, 0.55, 0.12)
    if kind == 'gable':
        ridge = H + 0.25 * W + 0.3
        half = W / 2 + 0.45
        roofz = lambda u: H - 0.1 + (ridge - H + 0.1) * (1 - abs(u) / half)
        zline = lambda x: H - 0.2 + (ridge - H + 0.2) * (1 - abs(x - xm) / half) + 0.06
        hwid = W / 2 + 0.5
        horse_wall(xm, y0, 0.0, -1.0, hwid, foot, roofz, ridge, steps)
        horse_wall(xm, y1, 0.0, 1.0, hwid, foot, roofz, ridge, steps)
        K.relief('plinth', xm, y0, 0.0, -1.0, 0.0, 0.14, [(-hwid - 0.04, foot), (hwid + 0.04, foot), (hwid + 0.04, 0.62), (-hwid - 0.04, 0.62)])
        K.prism_y('roof', y0 + 0.15, y1 - 0.15, coursed_profile(x0 - 0.45, x1 + 0.45, H - 0.2, xm, ridge, 7, 0.1))
        K.prism_y('cap', y0 + 0.15, y1 - 0.15, [(xm - 0.3, ridge - 0.12), (xm + 0.3, ridge - 0.12), (xm + 0.2, ridge + 0.22), (xm - 0.2, ridge + 0.22)])
        n = max(2, int((D - 1.0) / 0.65))
        for k in range(n):
            yr = y0 + 0.8 + (D - 1.6) * k / (n - 1)
            for s in (-1, 1):
                xe, xr = xm + s * (W / 2 + 0.35), xm + s * 0.3
                roll(xe, yr, zline(xe), xr, yr, zline(xr), 0.0, 1.0)
    else:
        ridge = H + 0.25 * D + 0.3
        roofz = lambda u: H - 0.1 + (ridge - H + 0.1) * (1 - abs(u) / (D / 2))
        zline = lambda y: H - 0.2 + (ridge - H + 0.2) * (y - y0 - 0.1) / (ym - y0 - 0.1) + 0.06
        for sx, nx in ((x0, -1.0), (x1, 1.0)):
            horse_wall(sx, ym, nx, 0.0, D / 2 + 0.5, foot, roofz, ridge, steps)
        K.relief('wall', xm, y0, 0.0, -1.0, -0.3, 0.05, [(-W / 2 + 0.2, foot), (W / 2 - 0.2, foot), (W / 2 - 0.2, H + 0.6), (-W / 2 + 0.2, H + 0.6)])
        coping(xm, y0, 0.0, -1.0, W - 0.6, H + 0.6, -0.125, 0.315)
        K.prism_x('roof', x0 + 0.2, x1 - 0.2, coursed_profile(y0 + 0.1, y1 + 0.45, H - 0.2, ym, ridge, 7, 0.1))
        K.prism_x('cap', x0 + 0.2, x1 - 0.2, [(ym - 0.3, ridge - 0.12), (ym + 0.3, ridge - 0.12), (ym + 0.2, ridge + 0.22), (ym - 0.2, ridge + 0.22)])
        n = max(2, int((W - 1.5) / 0.65))
        for k in range(n):
            xr = x0 + 0.75 + (W - 1.5) * k / (n - 1)
            roll(xr, y0 + 0.35, zline(y0 + 0.35), xr, ym - 0.3, zline(ym - 0.3), 1.0, 0.0)
    face = y0 - 0.05
    if door is not None:
        gate(x0 + W * door, face, gate_w, 2.4 if gate_w < 2.0 else 3.3, tiers)
    for a, z in wins:
        win(x0 + W * a, face, z)
    for a, z in lattice:
        win(x0 + W * a, face, z, 1.5, 1.05, lattice=True)
    PL.zoff = 0.0


def front_y(x0, x1):
    """A first-row house's front: behind the embankment wherever the shore runs in front of it."""
    return max(yb(max(-XT, min(XT, x0 + (x1 - x0) * k / 8))) for k in range(9)) + 3.2


# the first row along the embankment; South Lake Academy in the middle, where the dyke comes ashore
ROW1 = [(-27.5, -21.4, 'gable', 6.6, 2, 0.35, [(0.7, 4.2)], []), (-20.6, -16.4, 'eave', 6.4, 2, 0.5, [(0.25, 4.2)], []),
        (-15.6, -11.8, 'eave', 6.2, 2, 0.5, [], []), (1.8, 8.4, 'gable', 7.2, 3, 0.5, [(0.22, 4.5), (0.78, 4.5)], []),
        (9.2, 13.6, 'eave', 6.6, 2, 0.4, [], [(0.62, 4.0)]), (14.4, 19.4, 'gable', 6.8, 2, 0.6, [(0.25, 4.3)], []),
        (20.2, 25.5, 'eave', 6.4, 2, 0.5, [(0.25, 4.1), (0.75, 4.1)], [])]
for x0, x1, kind, H, st, dr, ws, lt in ROW1:
    y0 = front_y(x0, x1)
    huizhou(x0, y0, x1, min(y0 + 11.0, yv((x0 + x1) / 2) + 12.6), H, kind, st, door=dr, wins=ws, lattice=lt)

AX0, AX1 = -11.0, 1.0                                                  # South Lake Academy
AY0 = front_y(AX0, AX1)
huizhou(AX0, AY0, AX1, yv(-5.0) + 12.6, 8.0, 'eave', 3, door=0.5,
        lattice=[(0.12, 4.8), (0.88, 4.8)], wins=[(0.3, 5.0), (0.7, 5.0)], gate_w=2.3, tiers=2)
for a in (0.2, 0.8):                                                   # its side doors
    gate(AX0 + (AX1 - AX0) * a, AY0 - 0.05, 1.2, 2.3)
K.relief('stone', (AX0 + AX1) / 2, AY0 - 0.05, 0.0, -1.0, -0.1, 0.2, [(-1.5, 6.6), (1.5, 6.6), (1.5, 7.6), (-1.5, 7.6)])    # its name board
K.relief('plaque', (AX0 + AX1) / 2, AY0 - 0.05, 0.0, -1.0, -0.1, 0.27, [(-1.3, 6.75), (1.3, 6.75), (1.3, 7.45), (-1.3, 7.45)])
huizhou(-10.0, yv(-5.0) + 15.0, 0.0, yv(-5.0) + 24.0, 9.0, 'eave', 3, z0=1.0, foot=-1.4, door=0.5,
        lattice=[(0.25, 5.4), (0.5, 5.4), (0.75, 5.4)], gate_w=1.8)    # its hall behind, on the terrace

ROW2 = [(-27.5, -20.5, 'eave', 6.8, 2, [(0.3, 4.4), (0.7, 4.4)], []), (-19.7, -15.3, 'gable', 7.2, 2, [(0.5, 4.7)], []),
        (-14.5, -10.8, 'eave', 6.6, 2, [(0.5, 4.3)], []), (0.8, 7.6, 'gable', 7.6, 3, [(0.25, 4.9), (0.75, 4.9)], []),
        (8.4, 13.8, 'eave', 6.8, 2, [], [(0.5, 4.5)]), (14.6, 21.0, 'gable', 7.2, 2, [(0.5, 4.7)], []), (21.8, 27.0, 'eave', 6.6, 2, [(0.5, 4.3)], [])]
for x0, x1, kind, H, st, ws, lt in ROW2:
    y0 = yv((x0 + x1) / 2) + 15.0
    huizhou(x0, y0, x1, y0 + 8.5, H, kind, st, z0=1.0, foot=-1.4, door=0.5 if kind == 'eave' else 0.3, wins=ws, lattice=lt)
print('XIDI houses', len(HOUSES))


# ------------------------------------------------------------------ the south bank: easels, then trees and grass
EASELS = [(-6.5, -31.6, 0.25), (-3.4, -32.5, -0.15), (12.6, -32.2, 0.3)]
for ex, ey, a in EASELS:
    z = ground(ex, ey)
    PL.zoff = z
    K.turned_box('canvas', ex, ey, 0.75, 0.05, 0.95, 1.55, a)
    for lx, ly in ((-0.3, 0.08), (0.3, 0.08), (0.0, 0.45)):
        c, s_ = math.cos(a), math.sin(a)
        K.turned_box('easel', ex + c * lx - s_ * ly, ey + s_ * lx + c * ly, 0.05, 0.05, 0.0, 1.7, a)
    PL.zoff = 0.0


def avoid(x, y, r):
    """Keeps the trees off the houses, the lake, the dyke and the paths."""
    mx, my = PL.back(x, y)
    rm = r / S + 0.6
    if any(x0 - rm < mx < x1 + rm and y0 - rm - 1.0 < my < y1 + rm for x0, y0, x1, y1 in HOUSES):
        return True
    d, back = lake_d(mx, my)
    if d > -0.6 - rm:
        return True
    if not back and -3.4 - rm < d < -1.4:
        return True
    u, v = along_dyke(mx, my)
    return abs(u) < DYKE + 1.0 and abs(v) < 2.5 + rm


def off_dyke(x, y, r):
    u, v = along_dyke(*PL.back(x, y))
    return abs(u) < DYKE + 1.0 and abs(v) < 2.2 + r / S


def houses_only(x, y, r):
    """Keeps the willows off the houses and the dyke only: they lean out over the water."""
    mx, my = PL.back(x, y)
    rm = r / S + 0.4
    if any(x0 - rm < mx < x1 + rm and y0 - rm - 1.0 < my < y1 + rm for x0, y0, x1, y1 in HOUSES):
        return True
    if lake_d(mx, my)[0] > 0.3:
        return True
    u, v = along_dyke(mx, my)
    return abs(u) < DYKE + 1.0 and abs(v) < 2.5 + rm


def in_tile(fn):
    return lambda x, y: fn(*PL.back(x, y))


wood(land, in_tile(lambda x, y: (hill(x, y) - 0.6) / 2.0), kind='broadleaf', size=0.08, density=1.15, cap=190, seed=41, avoid=avoid, gaps=0.2)
wood(land, in_tile(lambda x, y: (hill(x, y) - 2.5) / 2.0 - 0.6 * nz(x * 0.15, y * 0.15, 9.0)), kind='broadleaf', size=0.06, density=1.3, cap=40, seed=43,
     avoid=avoid, colours=('#7f9e45', '#8ba84e', '#71923f'))                # bamboo groves, paler
WILLOWS = ('#7c9e48', '#8aa953', '#6c9040')
for k, (cx, cy, r) in enumerate(((-22.0, -32.0, 2.6), (22.0, -32.5, 2.6), (-27.0, -26.0, 2.6), (27.0, -25.5, 2.6), (-19.5, -15.5, 1.8),
                                 (19.0, -14.5, 1.8))):
    wood(land, (*PL.xy(cx, cy), r * S), kind='broadleaf', size=0.065, density=1.4, cap=5, seed=61 + k, colours=WILLOWS, avoid=houses_only,
         edge=0.15, gaps=0.0)
for k, (cx, cy) in enumerate(((-33.5, -16.0), (-34.0, -8.5))):         # the two great old trees at the village's entrance
    wood(land, (*PL.xy(cx, cy), 1.5 * S), kind='broadleaf', size=0.12, density=1.0, cap=1, seed=71 + k, colours=('#4f7a30', '#5d8536', '#456d2b'),
         edge=0.0, gaps=0.0)
for k, (cx, cy, r) in enumerate(((31.5, -12.0, 4.0), (32.0, 1.0, 3.5), (-32.0, 3.0, 3.5))):
    wood(land, (*PL.xy(cx, cy), r * S), kind='broadleaf', size=0.08, density=1.3, cap=8, seed=81 + k, avoid=avoid)
grass_drifts(land, in_tile(lambda x, y: 1.0 - abs(lake_d(x, y)[0] + 0.7) / 0.5 if not lake_d(x, y)[1] else -1.0), size=0.03, density=1.4, cap=260,
             seed=33, colours=('#6a9040', '#76984a', '#5f863a'), avoid=off_dyke)
grass_drifts(land, in_tile(lambda x, y: 0.4 if not lake_d(x, y)[1] and lake_d(x, y)[0] < -4.0 else -1.0), size=0.026, density=0.5, cap=160, seed=35,
             avoid=avoid, colours=('#6a9040', '#76984a', '#5f863a'))


# ------------------------------------------------------------------ people: on the path, at the easels, on the bridge and the dyke, on the embankment
def along(u, v=0.0):
    return CX + TX * u + NX_ * v, CY + TY * u + NY_ * v


SPOTS = [(-9.0, -29.6), (-1.5, -30.0), (14.5, -30.2), (18.5, -29.4), (-5.8, -32.3), (-2.8, -33.2), (13.3, -32.9)]
SPOTS = [(x, y, ground(x, y)) for x, y in SPOTS]
SPOTS += [(*along(0.3, 0.4), deck(0.3)), (*along(-3.6, -0.3), deck(3.6)), (*along(-10.5, 0.2), 0.1), (*along(10.5, -0.4), 0.1)]
for x in (-17.5, -12.0, -1.5, 5.5, 13.0):
    SPOTS.append((x, yb(x) + 1.6, 0.0))
SPOTS.append((-3.8, AY0 - 1.2, 0.0))
K.people(SPOTS, PL.people_scale(1.5), seed=1002)

K.build({'wall': M['xhWall'], 'plinth': M['xhPlinth'], 'roof': M['xhTile'], 'cap': M['xhCap'], 'stone': M['xhStone'], 'bridge': M['xhBridge'],
         'ring': M['xhRing'], 'brick': M['xhBrick'], 'door': M['xhDoor'], 'shade': M['xhShade'], 'lattice': M['xhLattice'], 'plaque': M['xhPlaque'],
         'water': M['xhWater'], 'lotus': M['xhLotus'], 'canvas': M['xhCanvas'], 'easel': M['xhEasel']}, name='xidi')
render('xidi-and-hongcun')
