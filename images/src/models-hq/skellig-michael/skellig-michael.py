# Skellig Michael off Kerry in the high-quality look (hq.py), laid out in metres (the rock far smaller
# than it is and its peaks steeper, the monastery and Little Skellig brought close): the dark sandstone
# rock rising sheer out of the Atlantic in its two peaks, the Needle and the north-east peak, Christ's
# Saddle between them, grass and sea pinks on its ledges; the early monks' terrace held up by its
# dry-stone walls, the six corbelled beehive huts with their lintelled doors and jutting stones, the
# boat-shaped oratory, the roofless medieval church, the cross-slabs of the monks' graveyard; the stone
# steps zigzagging up from the lighthouse road, the road on its ledge along the cliff with its
# parapet, the lower lighthouse and its keepers' house, the landing in Blind Man's Cove and a boat;
# Little Skellig white with its gannets, puffins, the surf round the rocks, visitors. The sea is one piece
# with the base's rim, level with the turf's top, wrapping its edge, matte, down to the wood; Little
# Skellig's far side drops into it inside the rim.
# Run: blender -b --factory-startup -P skellig-michael.py -- skellig-michael-1024.png 1024 skellig-michael.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(base=False)
rng = random.Random(588)
S = 0.034
TURN = math.radians(-24.0)

M['skRock'] = material('skelligRock', '#5d5955', 0.85, vary='#6c6762', vary_scale=7, bump=0.6, bump_scale=110)
M['skRock2'] = material('skelligRock2', '#6e6862', 0.85, vary='#7b756e', vary_scale=7, bump=0.6, bump_scale=110)
M['skGrass'] = material('skelligGrass', '#6b9b45', 0.85, vary='#7aa851', vary_scale=10, bump=0.35, bump_scale=200)
M['atlantic'] = material('skelligSea', '#285a78', 0.08, vary='#326a88', vary_scale=6, bump=0.06, bump_scale=30, coat=0.6)
M['foam'] = material('skelligFoam', '#eef4f4', 0.6, vary='#dfe9ea', vary_scale=40)
M['dry'] = masonry('skelligDryStone', '#8d877d', '#47433e', scale=1 / (0.42 * S), rough=0.9, vary='#7c766d')
M['mortared'] = masonry('skelligChurch', '#9c968b', '#6d675f', scale=1 / (0.5 * S), rough=0.9, vary='#8e887d')
M['steps'] = material('skelligSteps', '#8b867d', 0.85, vary='#7d786f', vary_scale=40, bump=0.3, bump_scale=300)
M['road'] = material('lighthouseRoad', '#9c978d', 0.85, vary='#8f8a80', vary_scale=40, bump=0.2, bump_scale=300)
M['recessS'] = material('hutDoorway', '#24211f', 0.9)
M['lhWhite'] = material('lighthouseWhite', '#f3f1ec', 0.5, vary='#e9e6df', vary_scale=40)
M['lhSlate'] = material('keepersSlate', '#4b525a', 0.6, vary='#424850', vary_scale=40)
M['lantern'] = material('lanternGlass', '#3c5566', 0.15, metallic=0.3, coat=0.6)
M['lhRed'] = material('lanternRed', '#b4362c', 0.5)
M['thrift'] = material('seaPinks', '#e48ab6', 0.7, vary='#d877a6', vary_scale=60)
M['guano'] = material('gannetWhite', '#ecebe4', 0.8, vary='#dcdad0', vary_scale=20, bump=0.3, bump_scale=200)
M['puffinBlack'] = material('puffinBlack', '#24222a', 0.6)
M['beak'] = material('puffinBeak', '#ee7b2a', 0.5)
M['hullS'] = material('boatHull', '#2f5f9c', 0.5)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))           # z over the sea, whose surface is the turf's top


def Z(z):
    return G + z * S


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


def path_place(x, y, pts):
    """The nearest point of a path of (x, y, z) points: (distance, its z there)."""
    best = (1e9, 0.0)
    for (ax, ay, az), (bx, by, bz) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        d = math.hypot(x - ax - t * dx, y - ay - t * dy)
        if d < best[0]:
            best = (d, az + (bz - az) * t)
    return best


# ------------------------------------------------------------------ the rock: its coast, its two peaks and the saddle, the ledges cut into it
NEEDLE, NEPEAK = (-12.0, 7.0, 38.0, 17.0), (12.0, 7.5, 29.0, 16.0)       # (x, y, height, reach)
TX, TY, TW, TD, TZ = 3.0, -5.0, 9.5, 4.5, 15.0       # the monks' terrace: its middle, half width and depth, its level
GX, GY, GW, GD, GZ = 14.5, -8.0, 3.8, 2.6, 12.5      # the monks' garden, lower down to the right
LHX, LHY, LHZ = -25.0, -10.0, 7.5                     # the lower lighthouse's ledge
ROAD = [(28.0, -14.0, 2.2), (17.0, -18.5, 3.4), (6.0, -20.5, 4.6), (-8.0, -19.5, 6.0), (-17.0, -15.5, 7.0), (-22.0, -12.0, LHZ)]
STEPS = [(1.0, -19.8, 5.0), (-3.0, -16.8, 7.8), (3.0, -14.0, 10.4), (-1.5, -11.4, 13.0), (2.5, -9.4, TZ)]
SADDLE_STEPS = [(8.0, -0.6, TZ), (3.0, 3.5, 18.0), (0.0, 7.5, 21.0)]
LSX, LSY = 31.0, 25.0                                 # Little Skellig


def coast_q(x, y):
    """Under 1 on the rock: its outline, an uneven ellipse."""
    a = math.atan2(y, x)
    return math.hypot(x / 36.0, y / 24.0) * (1.0 + 0.06 * math.sin(5 * a + 0.4) + 0.04 * math.sin(9 * a + 1.7) + 0.03 * vnoise(x / 5.0, y / 5.0))


def peak(x, y, p):
    cx, cy, h, reach = p
    return h * max(0.0, 1.0 - math.hypot(x - cx, y - cy) / reach) ** 1.25


def rock(x, y):
    """The rock's height over the sea before the ledges are cut: cliffs from below the sea, then the peaks."""
    q = coast_q(x, y)
    if q > 1.15:
        return -4.0
    inland = smooth((1.0 - q) / 0.09)
    t = max(0.0, min(1.0, (x + 12.0) / 24.0))
    saddle = 11.0 * math.exp(-((y - 7.0) / 7.0) ** 2) * smooth(t * 4.0) * smooth((1.0 - t) * 4.0)
    high = max(peak(x, y, NEEDLE), peak(x, y, NEPEAK), saddle)
    rough = 5.0 * smooth(high / 6.0) * (ridged(x, y, 5.5, 1.3) - 0.35) + 2.0 * smooth(high / 4.0) * (ridged(x, y, 2.4, 5.1) - 0.35) + 0.8 * (ridged(x, y, 1.6, 2.9) - 0.35)
    return -4.0 + inland * (13.0 + high + rough)


LS_FADE = (40.5, 42.8)    # Little Skellig's far flank sinks into the sea between these distances from the middle, inside the rim


def little_skellig(x, y):
    d = math.hypot((x - LSX) / 7.0, (y - LSY) / 5.5) * (1.0 + 0.08 * math.sin(5 * math.atan2(y - LSY, x - LSX)))
    keep = 1.0 - smooth((math.hypot(x, y) - LS_FADE[0]) / (LS_FADE[1] - LS_FADE[0]))
    return -4.0 + keep * smooth((1.0 - d) / 0.25) * (4.0 + 17.0 * max(0.0, 1.0 - d) ** 1.2 + 2.5 * (ridged(x, y, 3.0, 2.2) - 0.3))


def rect_d(x, y, cx, cy, w, d):
    """How far outside a rounded rectangle (negative inside)."""
    qx, qy = abs(x - cx) - w + 2.0, abs(y - cy) - d + 2.0
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - 2.0


def height(x, y):
    """Metres over the sea, the ledges and the steps' path cut in."""
    h = max(rock(x, y), little_skellig(x, y))
    for cx, cy, w, d, z in ((TX, TY, TW, TD, TZ), (GX, GY, GW, GD, GZ)):
        e = rect_d(x, y, cx, cy, w, d)
        if e < 0.6:
            h += (z - 0.05 - h) * smooth((0.6 - e) / 1.2)
        h = max(h, z - 1.6 - 1.2 * max(0.0, e - 0.6))     # the fill below the retaining wall, sloping away
    e = math.hypot(x - LHX, y - LHY) - 6.0
    if e < 1.0:
        h += (LHZ - 0.05 - h) * smooth((1.0 - e) / 1.5)
    for pts, half in ((ROAD, 1.8), (STEPS, 1.1), (SADDLE_STEPS, 1.0)):
        d, z = path_place(x, y, pts)
        if d < half + 1.5:
            h += (z - 0.15 - h) * smooth((half + 1.5 - d) / 1.5)
    return h


def on_ledge(x, y):
    return (rect_d(x, y, TX, TY, TW, TD) < 0.1 or rect_d(x, y, GX, GY, GW, GD) < 0.1 or math.hypot(x - LHX, y - LHY) < 6.0
            or path_place(x, y, ROAD)[0] < 1.8)


def pick(z, nz, x, y):
    xm, ym = x / S, y / S
    if height(xm, ym) <= 0.0 and z < 0.3 * S:      # the shoreline: the sea outside the rock's coast
        return 5
    if nz > 0.75 and (path_place(xm, ym, ROAD)[0] < 1.8 or math.hypot(xm - LHX, ym - LHY) < 6.0):
        return 3
    if little_skellig(xm, ym) > rock(xm, ym) and z > 6.0 * S and nz > 0.55:
        return 4
    if nz > 0.42 + 0.3 * vnoise(xm / 3.0 + 7.0, ym / 3.0) and z > 3.0 * S:
        return 2
    return 1 if vnoise(xm / 4.0, ym / 4.0) > 0.25 else 0


land = ground_tile(lambda x, y: max(0.0, height(x / S, y / S)) * S, [M['skRock'], M['skRock2'], M['skGrass'], M['road'], M['guano'], M['atlantic']],
                   pick, rings=240, segs=720)
BEFORE = set(bpy.data.objects)
DRY, MORT, STEP, WHITE, SLATE = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
DARK, WIN = [], []


def ground_min(x, y, r):
    return min(height(x + r * math.cos(a), y + r * math.sin(a)) for a in (2 * math.pi * k / 8 for k in range(8)))


# ------------------------------------------------------------------ the retaining walls under the terraces, the low walls round them
def edge_wall(cx, cy, w, d, z, sides, parapet=0.5):
    """Dry-stone walls along the rectangle's chosen sides ('front', 'left', 'right', 'back'): each from the
    ground below up past the ledge's level, a parapet over it."""
    corners = {'front': ((cx - w, cy - d), (cx + w, cy - d)), 'back': ((cx + w, cy + d), (cx - w, cy + d)),
               'left': ((cx - w, cy + d), (cx - w, cy - d)), 'right': ((cx + w, cy - d), (cx + w, cy + d))}
    for side in sides:
        (ax, ay), (bx, by) = corners[side]
        n = max(1, round(math.hypot(bx - ax, by - ay) / 1.5))
        nx, ny = (by - ay) / math.hypot(bx - ax, by - ay), -(bx - ax) / math.hypot(bx - ax, by - ay)
        for k in range(n):
            p0 = (ax + (bx - ax) * k / n, ay + (by - ay) * k / n)
            p1 = (ax + (bx - ax) * (k + 1) / n, ay + (by - ay) * (k + 1) / n)
            low = min(height(p[0] + nx * 1.2, p[1] + ny * 1.2) for p in (p0, p1)) - 0.6
            seg_box(DRY, (p0[0] + nx * 0.35, p0[1] + ny * 0.35), (p1[0] + nx * 0.35, p1[1] + ny * 0.35), min(low, z - 0.5), z + parapet, 0.9)


edge_wall(TX, TY, TW, TD, TZ, ('front', 'left', 'right'))
edge_wall(GX, GY, GW, GD, GZ, ('front', 'right', 'left'))


# ------------------------------------------------------------------ the beehive huts, the oratory, the church, the graveyard
def clochan(name, x, y, r, h, door_a):
    """A corbelled beehive hut: a dome of dry stone, rows of jutting stones, a lintelled doorway facing door_a."""
    prof = [(r, 0.0), (r * 0.98, h * 0.16), (r * 0.9, h * 0.38), (r * 0.75, h * 0.58), (r * 0.54, h * 0.76), (r * 0.28, h * 0.91), (0.0, h)]
    lathe(name, M['dry'], [(a * S, b * S) for a, b in prof], P(x, y, TZ - 0.1), segs=32, smooth=True)
    for zf, rf, n in ((0.3, 0.86, 11), (0.52, 0.7, 9)):
        for k in range(n):
            a = 2 * math.pi * (k + 0.3) / n
            if abs(math.atan2(math.sin(a - door_a), math.cos(a - door_a))) < 0.5:
                continue
            rr = r * rf + 0.12
            cube(DRY, x + rr * math.cos(a), y + rr * math.sin(a), TZ + h * zf, 0.5, 0.28, 0.2, rot=a)
    dx, dy = math.cos(door_a), math.sin(door_a)
    rr = r * 0.97
    DARK.append((*xy(x + dx * (rr + 0.04), y + dy * (rr + 0.04)), Z(TZ - 0.05), 0.85 * S, 1.35 * S, (dx, dy), 'rect'))
    cube(DRY, x + dx * (rr + 0.12), y + dy * (rr + 0.12), TZ + 1.42, 1.4, 0.4, 0.22, rot=door_a + math.pi / 2)
    for s in (-1, 1):
        cube(DRY, x + dx * (rr + 0.1) - dy * s * 0.6, y + dy * (rr + 0.1) + dx * s * 0.6, TZ + 0.65, 0.4, 0.34, 1.4, rot=door_a + math.pi / 2)


def boat_oratory(name, x, y, z, length, width, h, rot):
    """A boat-shaped oratory of corbelled dry stone, its ridge shorter than its foot, a doorway in its front end."""
    c, s_ = math.cos(rot), math.sin(rot)
    rings = []
    for zf, lf, wf in ((0.0, 1.0, 1.0), (0.35, 0.96, 0.86), (0.7, 0.88, 0.52), (1.0, 0.78, 0.08)):
        hl, hw = length / 2 * lf, width / 2 * wf
        rings.append([P(x + c * u - s_ * v, y + s_ * u + c * v, z - 0.1 + h * zf).to_tuple() for u, v in ((-hl, -hw), (hl, -hw), (hl, hw), (-hl, hw))])
    loft(name, M['dry'], rings, smooth=False)
    ex, ey = x - c * length / 2, y - s_ * length / 2
    DARK.append((*xy(ex - c * 0.03, ey - s_ * 0.03), Z(z - 0.05), 0.75 * S, 1.4 * S, (-c, -s_), 'rect'))
    cube(DRY, ex - c * 0.12, ey - s_ * 0.12, z + 1.45, 0.3, 1.3, 0.2, rot=rot)


HUTS = [(-1.6, 1.6, 2.4, 4.8), (3.4, 1.8, 2.5, 5.0), (8.0, 0.6, 2.2, 4.4), (-6.8, -2.4, 2.0, 4.0), (-2.6, -3.2, 1.9, 3.8), (7.4, -3.4, 1.8, 3.6)]
for k, (dx, dy, r, h) in enumerate(HUTS):
    x, y = TX + dx, TY + dy
    clochan(f'clochan{k}', x, y, r, h, math.atan2(TY - 1.0 - y, TX + 0.5 - x))
boat_oratory('oratory', GX - 0.6, GY + 0.4, GZ, 4.4, 3.4, 4.0, math.radians(20.0))
# the roofless church: its walls, the east gable still standing, a door and its window
CX0, CX1, CY0, CY1, CW, CH = TX - 9.5, TX - 4.0, TY + 0.6, TY + 4.2, 0.7, 3.0
for a, b in (((CX0, CY0), (CX0 + 2.0, CY0)), ((CX0 + 3.3, CY0), (CX1, CY0)), ((CX1, CY0), (CX1, CY1)), ((CX1, CY1), (CX0, CY1)), ((CX0, CY1), (CX0, CY0))):
    seg_box(MORT, a, b, TZ - 0.3, TZ + CH, CW)
add_prism(MORT, [MORT.verts.new(P(CX1 + CW / 2, y, z)) for y, z in ((CY0 - CW / 2, TZ + CH), (CY1 + CW / 2, TZ + CH), ((CY0 + CY1) / 2, TZ + CH + 2.4))],
          [MORT.verts.new(P(CX1 - CW / 2, y, z)) for y, z in ((CY0 - CW / 2, TZ + CH), (CY1 + CW / 2, TZ + CH), ((CY0 + CY1) / 2, TZ + CH + 2.4))])
DARK.append((*xy(CX0 + 2.65, CY0 - CW / 2 - 0.02), Z(TZ - 0.1), 1.3 * S, 2.5 * S, (0, -1), 'round'))
DARK.append((*xy(CX1 + CW / 2 + 0.02, (CY0 + CY1) / 2), Z(TZ + 2.6), 0.5 * S, 1.6 * S, (1, 0), 'round'))
# the graveyard's cross-slabs, and the great cross by the huts
SLABS = bmesh.new()
for k in range(9):
    x, y = TX - 3.0 + 1.15 * (k % 5) + 4.6 * (k // 5), TY - 2.3 - 0.9 * (k // 5)
    hh = rng.uniform(0.7, 1.2)
    cube(SLABS, x, y, TZ + hh / 2 - 0.1, 0.55, 0.14, hh, rot=rng.uniform(-0.15, 0.15))
    if k % 3 == 0:
        cube(SLABS, x, y, TZ + hh + 0.05, 0.6, 0.12, 0.14)
cube(SLABS, TX + 3.2, TY - 3.6, TZ + 1.1, 0.75, 0.2, 2.4)
cube(SLABS, TX + 3.2, TY - 3.6, TZ + 1.75, 1.6, 0.18, 0.3)
finish('crossSlabs', SLABS, M['skRock2'], smooth_sides=False)

# ------------------------------------------------------------------ the stone steps up from the road, and on towards the saddle
def stairs(pts, width):
    for (ax, ay, az), (bx, by, bz) in zip(pts, pts[1:]):
        length = math.hypot(bx - ax, by - ay)
        n = max(2, int(abs(bz - az) / 0.3))
        ang = math.atan2(by - ay, bx - ax)
        for k in range(n):
            t = (k + 0.5) / n
            x, y, z = ax + (bx - ax) * t, ay + (by - ay) * t, az + (bz - az) * (k + 1) / n
            g = height(x, y)
            cube(STEP, x, y, (min(g, z - 0.3) - 0.3 + z) / 2, length / n + 0.06, width, z - min(g, z - 0.3) + 0.3, rot=ang)


stairs(STEPS, 1.5)
stairs(SADDLE_STEPS, 1.2)

# ------------------------------------------------------------------ the lighthouse road on its ledge, its parapet, the lower lighthouse
for (ax, ay, az), (bx, by, bz) in zip(ROAD, ROAD[1:]):
    length = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / length, -(bx - ax) / length               # towards the sea, on the road's right going west
    n = max(1, round(length / 2.0))
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        p0 = (ax + (bx - ax) * t0 + nx * 1.9, ay + (by - ay) * t0 + ny * 1.9)
        p1 = (ax + (bx - ax) * t1 + nx * 1.9, ay + (by - ay) * t1 + ny * 1.9)
        z = az + (bz - az) * (t0 + t1) / 2
        seg_box(WHITE, p0, p1, z - 1.2, z + 0.75, 0.35)
cylinder('lighthouse', M['lhWhite'], 2.3 * S, 9.0 * S, P(LHX - 1.5, LHY + 1.0, LHZ - 0.2), segs=32, r2=1.9 * S)
cylinder('lighthouseGallery', M['lhWhite'], 2.5 * S, 0.4 * S, P(LHX - 1.5, LHY + 1.0, LHZ + 8.8), segs=32)
cylinder('lanternGlass', M['lantern'], 1.4 * S, 2.0 * S, P(LHX - 1.5, LHY + 1.0, LHZ + 9.2), segs=16)
lathe('lanternDome', M['lhRed'], [(1.55 * S, 0.0), (1.4 * S, 0.5 * S), (0.8 * S, 1.1 * S), (0.0, 1.35 * S)], P(LHX - 1.5, LHY + 1.0, LHZ + 11.2), segs=24, smooth=True)
annulus('galleryRail', M['puffinBlack'], 2.5 * S, 2.42 * S, Z(LHZ + 9.2), Z(LHZ + 10.0), segs=32, center=xy(LHX - 1.5, LHY + 1.0))
for k in range(3):
    WIN.append((*xy(LHX - 1.5 + 2.15 * math.cos(-1.9), LHY + 1.0 + 2.15 * math.sin(-1.9)), Z(LHZ + 1.5 + 2.4 * k), 0.6 * S, 1.0 * S, (math.cos(-1.9), math.sin(-1.9)), 'rect'))
cube(WHITE, LHX + 2.5, LHY - 1.5, LHZ + 1.45, 7.0, 4.5, 3.3)
gable_roof('keepersRoof', M['lhSlate'], (LHX - 1.0) * S, (LHX + 6.0) * S, (LHY - 3.75) * S, (LHY + 0.75) * S, Z(LHZ + 3.1), 1.8 * S, over=0.3 * S, along='x')
for k in range(3):
    WIN.append((*xy(LHX + 0.5 + 2.2 * k, LHY - 3.77), Z(LHZ + 1.0), 0.9 * S, 1.2 * S, (0, -1), 'rect'))
cube(WHITE, LHX + 2.5, LHY - 3.8, LHZ + 0.4, 9.0, 0.3, 1.0)

# ------------------------------------------------------------------ the landing in Blind Man's Cove and a boat
cube(WHITE, 30.6, -15.4, 0.2, 3.4, 6.5, 3.4, rot=math.radians(-35.0))
BXb, BYb, BA = 34.2, -19.6, math.radians(-35.0)
hull = []
for k, (u, w, z0) in enumerate(((-4.2, 0.2, 0.6), (-3.6, 1.2, 0.0), (-1.5, 1.6, -0.3), (1.8, 1.6, -0.3), (3.6, 1.3, 0.0), (4.0, 0.9, 0.4))):
    hull.append([P(BXb + math.cos(BA) * u - math.sin(BA) * v, BYb + math.sin(BA) * u + math.cos(BA) * v, zz).to_tuple()
                 for v, zz in ((-w, 1.4), (-w * 0.8, z0 + 0.2), (0.0, z0), (w * 0.8, z0 + 0.2), (w, 1.4))])
loft('boatHull', M['hullS'], hull, smooth=True)
box_m('boatCabin', M['lhWhite'], Matrix.Translation(P(BXb + 0.6, BYb - 0.4, 2.2)) @ Matrix.Rotation(BA, 4, 'Z'), (2.6 * S, 2.2 * S, 1.6 * S))
box_m('boatDeck', M['lhWhite'], Matrix.Translation(P(BXb, BYb, 1.35)) @ Matrix.Rotation(BA, 4, 'Z'), (7.6 * S, 2.8 * S, 0.12 * S))

finish('dryStone', DRY, M['dry'], smooth_sides=False)
finish('church', MORT, M['mortared'], smooth_sides=False)
finish('steps', STEP, M['steps'], smooth_sides=False)
finish('whitewash', WHITE, M['lhWhite'], smooth_sides=False)

# ------------------------------------------------------------------ puffins on the grassy ledges, sea pinks, gannets on Little Skellig, the surf
grassy = scatter_on(land, 5000, (-1.4, 1.4, -1.0, 1.0), lambda p, m: m == 2 and not on_ledge(p.x / S, p.y / S), seed=12)
PUFF_B, PUFF_W, BEAKS, PINKS = [], [], bmesh.new(), []
for k, p in enumerate(grassy):
    if k % 4 == 0 and len(PUFF_B) < 70:
        x, y, z = p.x, p.y, p.z
        a = rng.uniform(0, 2 * math.pi)
        PUFF_B.append(((x, y, z + 0.33 * S), 0.24 * S, 1.6))
        PUFF_W.append(((x - 0.12 * S * math.sin(a), y + 0.12 * S * math.cos(a), z + 0.3 * S), 0.17 * S, 1.6))
        PUFF_B.append(((x, y, z + 0.72 * S), 0.17 * S, 1.0))
        bmesh.ops.create_cone(BEAKS, cap_ends=True, cap_tris=False, segments=6, radius1=0.07 * S, radius2=0.0, depth=0.22 * S,
                              matrix=Matrix.Translation((x - 0.22 * S * math.sin(a), y + 0.22 * S * math.cos(a), z + 0.7 * S)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(-math.pi / 2, 4, 'X'))
    elif k % 5 == 1:
        PINKS.append(((p.x, p.y, p.z + 0.1 * S), rng.uniform(0.18, 0.32) * S, 0.6))
blob_cloud('puffins', M['puffinBlack'], PUFF_B, subdivisions=1)
blob_cloud('puffinFaces', M['white'], PUFF_W, subdivisions=1)
finish('puffinBeaks', BEAKS, M['beak'], smooth_sides=False)
blob_cloud('seaPinks', M['thrift'], PINKS, subdivisions=1)
GANNETS = [((p.x, p.y, p.z + 0.25 * S), 0.28 * S, 0.8) for p in scatter_on(land, 1500, ((LSX - 11) * S, (LSX + 11) * S, (LSY - 9) * S, (LSY + 9) * S),
                                                                              lambda p, m: m == 4, seed=5)]
blob_cloud('gannets', M['white'], GANNETS, subdivisions=1)
FOAM = []
for k in range(260):
    a = 2 * math.pi * k / 260
    for r in range(70, 140):                          # walk out from the middle to the coast
        x, y = math.cos(a) * r * 0.35, math.sin(a) * r * 0.35
        if coast_q(x, y) >= 1.0:
            FOAM.append((P(x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.6, 0.6), 0.0).to_tuple(), rng.uniform(1.0, 1.9) * S, 0.22))
            break
for k in range(60):
    a = 2 * math.pi * k / 60
    d = 1.0 + 0.08 * math.sin(5 * a)
    FOAM.append((P(LSX + 10.4 * d * math.cos(a), LSY + 8.3 * d * math.sin(a), 0.0).to_tuple(), rng.uniform(0.9, 1.5) * S, 0.22))
blob_cloud('surf', M['foam'], [f for f in FOAM if math.hypot(f[0][0], f[0][1]) < 1.44], subdivisions=1)

# ------------------------------------------------------------------ visitors
SPOTS = [(TX - 1.0, TY - 2.0, TZ), (TX + 4.5, TY - 2.6, TZ), (TX - 5.0, TY - 3.6, TZ), (-0.4, -12.6, 12.0), (1.6, -18.6, 6.0), (12.0, -19.4, 3.9),
         (GX + 1.8, GY - 1.2, GZ), (24.0, -15.4, 2.6)]
for k, (x, y, z) in enumerate(SPOTS):
    person(f'p{k}', *xy(x, y), rng.random() * 6, ('red', 'yellow', 'blue', 'green', 'white', 'denim')[k % 6], scale=0.85, z=Z(z) + 0.0006)

windows('doorways', M['recessS'], DARK, depth=0.12 * S)
glazed('windows', WIN, M['lhWhite'], depth=0.1 * S)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
land.matrix_world = R @ land.matrix_world
render('skellig-michael')
