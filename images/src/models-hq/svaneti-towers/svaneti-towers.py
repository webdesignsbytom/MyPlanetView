# Svaneti's towers at Ushguli in the high-quality look (hq.py), laid out in metres with north up: the
# medieval Svan defence towers standing among the village's houses, each a tall square shaft of grey
# fieldstone narrowing as it rises, its slit windows, the corbelled top storey a little wider with its
# small arched openings, and a pitched roof of slate; the stone houses joined to them under slate roofs,
# some with a wooden balcony; Lamaria church on its rise above the village, the tower beside it and the
# wall round them; the Enguri running down the valley in its stony bed, the wooden bridge over it, the
# track up through the village, the dry-stone walls round the meadows, haystacks on their poles; and
# Shkhara's rock and snow rising behind to the north (scenery.py's massifs), drawn much nearer and lower
# than the real one (5,193 metres, about seven kilometres away). The ground is one piece with the base's
# rim: the meadows wrap its edge, the Enguri runs off it as matte water, the mountains stand inside it.
# Run: blender -b --factory-startup -P svaneti-towers.py -- svaneti-towers-1024.png 1024 svaneti-towers.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from scenery import *
from scenery import _nz

setup(base=False)
rng = random.Random(1567)
S = 0.0165              # metres to the tile's units
TURN = -12.0            # seen from the south-south-west, up the village to the mountain
RC = PLINTH_R * 0.995 / S
PS = 1.7 * S / 0.077    # a person's scale

M['stone'] = cavity(masonry('svanStone', '#9c9182', '#6f665a', scale=190.0, rough=0.9, vary='#a99e8e'), 0.02, 0.45)
M['stoneDark'] = cavity(masonry('svanStoneDark', '#857a6c', '#5d554b', scale=190.0, rough=0.9, vary='#918677'), 0.02, 0.45)
M['slate'] = cavity(banded(material('svanSlate', '#57585a', 0.6, vary='#636466', vary_scale=24, bump=0.15, bump_scale=300), 'Z', 0.314 / (0.3 * S), strength=0.4), 0.02, 0.6)
M['timber'] = banded(material('svanTimber', '#6e5038', 0.8, vary='#5e4430', vary_scale=30, bump=0.1, bump_scale=300), 'Z', 0.314 / (0.25 * S), strength=0.4)
M['dark'] = material('svanOpening', '#211e1b', 0.85)
M['meadow'] = material('svanMeadow', '#6fab4a', 0.85, vary='#64a043', vary_scale=7, bump=0.15, bump_scale=420)
M['track'] = material('svanTrack', '#8f7659', 0.95, vary='#806a4f', vary_scale=20, bump=0.3, bump_scale=300)
M['shingle'] = material('enguriShingle', '#a7a29a', 0.9, vary='#96918a', vary_scale=40, bump=0.4, bump_scale=500)
M['enguri'] = material('enguri', '#6f9eab', 0.08, vary='#7fadb9', vary_scale=4, coat=0.6, bump=0.15, bump_scale=60)
M['cowBrown'] = material('svanCowBrown', '#7a5236', 0.8, vary='#6a4630', vary_scale=40)
M['cowBlack'] = material('svanCowBlack', '#2f2a26', 0.8)
M['hay'] = material('svanHay', '#c8a65a', 0.9, vary='#b8954a', vary_scale=30, bump=0.4, bump_scale=300)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the ground: the meadows, the Enguri, Shkhara behind
def river_y(x):
    """The Enguri's middle line, flowing east to west below the village."""
    return -58.0 + 0.16 * x + 6.0 * math.sin(x / 26.0)


WATER = 0.9             # the river's surface over the base
RIVER = 4.5             # its half-width


def meadow(x, y):
    return max(2.4, 3.2 + 0.085 * (y + 50.0)) + 1.6 * math.sin(x / 37.0 + 0.4) * math.cos(y / 29.0)


def ground_raw(x, y):
    """The meadows and the Enguri's bed, in metres (the mountains are scenery.py's, added below)."""
    d = abs(y - river_y(x))
    bed = smooth((RIVER + 3.0 - d) / 3.0)
    return meadow(x, y) * (1.0 - bed)


def wet(x, y):
    """The shoreline test: inside it the Enguri's surface lies over its bed (only in the river's valley, not
    where the meadow's swell dips low)."""
    return abs(y - river_y(x)) < RIVER + 3.0 and ground_raw(x, y) < WATER


# the river folded into the ground: its surface the ground's height wherever it covers the bed, so it runs
# off the tile's front down the base's side as matte water
land = Land(base=lambda xs, ys: (WATER if wet(xs / S, ys / S) else ground_raw(xs / S, ys / S)) * S)
land.mats[0] = M['meadow']
SUMMIT = mountain(land, (-0.05, 0.95), 0.39, 0.82, seed=15, snowline=0.28, ribs=8)   # Shkhara's summit
WEST = mountain(land, (-0.68, 0.72), 0.34, 0.6, seed=23, snowline=0.3)             # its western shoulder
EAST = mountain(land, (0.55, 0.93), 0.28, 0.56, seed=31, snowline=0.3)             # and the eastern
I_WATER, I_SHINGLE, I_TRACK = land.mat(M['enguri']), land.mat(M['shingle']), land.mat(M['track'])


RIN = PLINTH_R - 0.01    # where ground_tile's rounded edge starts


def ground(x, y):
    """The finished ground's height in metres as ground_tile lays it: the mountains included, and brought
    down to the rim's height over a band inside the edge (hq.py's formula), so the walls, haystacks,
    cows and firs near the edge sit on it."""
    xs, ys = x * S, y * S
    h, r = land.z(xs, ys), math.hypot(xs, ys)
    if r > 1e-6:
        e = land.z(xs * RIN / r, ys * RIN / r)
        if e > 0.0:
            t = min(1.0, max(0.0, (RIN - r) / min(max(1.2 * e, 0.04), 0.3)))
            h -= e * (1.0 - t * t * (3 - 2 * t))
    return h / S


def mtn(x, y):
    """How far the mountains stand over the meadow here, in metres."""
    return (land.z(x * S, y * S) - land.base(x * S, y * S)) / S


TRACKS = [[(-14.0, -61.0), (-12.0, -40.0), (-4.0, -22.0), (-2.0, -6.0), (6.0, 10.0), (22.0, 20.0), (40.0, 26.0)],
          [(-100.0, -60.0), (-60.0, -48.0), (-30.0, -44.0), (-12.0, -40.0)],
          [(100.0, -30.0), (70.0, -28.0), (40.0, -26.0), (20.0, -28.0), (-4.0, -22.0)],
          [(-2.0, -6.0), (-36.0, -8.0), (-48.0, -6.0), (-66.0, 4.0)]]


def seg_dist(px, py, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - a[0] - t * dx, py - a[1] - t * dy)


def on_track(x, y):
    return min(seg_dist(x, y, a, b) for line in TRACKS for a, b in zip(line, line[1:])) < 1.8


LAND_PICK = land.pick


def summit_snow(nz, x, y):
    """The summit's own snow and rock, from noise, slope and height rather than its ledges (whose shelves
    drew the snow in parallel stripes): a full cap over its upper third with a ragged lower edge, irregular
    patches and filled couloirs below it, bare rock only on the steepest crags; None where it isn't the
    summit's ground."""
    mz, gully = SUMMIT.field(x, y)
    if mz < 0.02 * SUMMIT.Hh or WEST.field(x, y)[0] + EAST.field(x, y)[0] > mz:
        return None
    rel = mz / SUMMIT.Hh
    if rel > 0.64 + 0.1 * _nz(x * 3.0, y * 3.0, 71.0) + 0.04 * _nz(x * 11.0, y * 11.0, 72.0) and nz > 0.12:
        return SUMMIT.i_snow
    patch = _nz(x * 3.5, y * 3.5, 73.0) + 0.4 * _nz(x * 10.0, y * 10.0, 74.0)
    if rel > 0.3 and nz > 0.1 and patch > 0.18 - 0.4 * (rel - 0.3):
        return SUMMIT.i_snow
    if gully > 0.45 and rel > 0.34 and nz > 0.15 and _nz(x * 4.0, y * 4.0, 75.0) > 0.05:   # some couloirs, never every one
        return SUMMIT.i_snow
    if nz < 0.82:
        return SUMMIT.i_rock if _nz(x * 2.5, y * 2.5, 38.0) > -0.1 else SUMMIT.i_rock2
    return SUMMIT.i_scree if rel > 0.18 else None


def pick(z, nz, x, y):
    X, Y = x / S, y / S
    if wet(X, Y):
        return I_WATER
    i = summit_snow(nz, x, y)
    if i is not None:
        return i
    i = LAND_PICK(z, nz, x, y)            # the shoulders' rock, scree and snow; else meadow, or bare earth on the steep
    if i not in (0, 1):
        return i
    if abs(Y - river_y(X)) < RIVER + 3.4:
        return I_SHINGLE
    if on_track(X, Y) and math.hypot(x, y) < PLINTH_R - 0.03:
        return I_TRACK
    return i


land.pick = pick
land.build(rings=360, segs=1200)

BEFORE = set(bpy.data.objects)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def spec(x, y, z, w, h, normal, shape='rect'):
    q = P(x, y, z)
    return (q.x, q.y, q.z, w * S, h * S, normal, shape)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def corners(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def lowest(x, y, w, d):
    return min(ground(x + u, y + v) for u in (-w / 2, w / 2) for v in (-d / 2, d / 2))


STONE, STONED, SLATE, TIMBER = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
DARK = []
FACES = ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0))


def gable(bm, x, y, z, w, d, rise, along):
    """A pitched roof on a w x d rectangle (metres) at height z, its ridge along x or y."""
    if along == 'x':
        tri = [(y - d / 2, z), (y + d / 2, z), (y, z + rise)]
        add_prism(bm, [bm.verts.new(P(x - w / 2, yy, zz)) for yy, zz in tri], [bm.verts.new(P(x + w / 2, yy, zz)) for yy, zz in tri])
    else:
        tri = [(x - w / 2, z), (x + w / 2, z), (x, z + rise)]
        add_prism(bm, [bm.verts.new(P(xx, y - d / 2, zz)) for xx, zz in tri], [bm.verts.new(P(xx, y + d / 2, zz)) for xx, zz in tri])


# ------------------------------------------------------------------ the towers
def tower(x, y, h, along):
    """A Svan tower h metres to its top storey's foot, standing on the slope at (x, y)."""
    z = lowest(x, y, 5.2, 5.2) - 0.6
    w0, w1 = 5.0, 4.1
    bm = STONE
    add_prism(bm, [bm.verts.new(P(x + sx * w0 / 2, y + sy * w0 / 2, z - 1.0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
              [bm.verts.new(P(x + sx * w1 / 2, y + sy * w1 / 2, z + h)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    prism(STONED, corners(x - w1 / 2 - 0.35, x + w1 / 2 + 0.35, y - w1 / 2 - 0.35, y + w1 / 2 + 0.35), z + h, z + h + 0.5)   # the corbels
    top = w1 + 0.5
    prism(STONE, corners(x - top / 2, x + top / 2, y - top / 2, y + top / 2), z + h + 0.5, z + h + 3.6)
    prism(STONED, corners(x - top / 2 - 0.15, x + top / 2 + 0.15, y - top / 2 - 0.15, y + top / 2 + 0.15), z + h + 3.6, z + h + 3.9)
    gable(SLATE, x, y, z + h + 3.9, top + 0.6, top + 0.6, 2.6, along)
    for nx, ny in FACES:
        for u in (-1.0, 0.0, 1.0):                                                   # the top storey's arched openings
            DARK.append(spec(x + nx * top / 2 + ny * u, y + ny * top / 2 - nx * u, z + h + 1.0, 0.5, 1.6, (nx, ny), 'round'))
        for k in range(rng.randint(2, 4)):                                           # the slits down the shaft
            f = rng.uniform(0.25, 0.85)
            half = (w0 + (w1 - w0) * f) / 2
            u = rng.uniform(-1.0, 1.0)
            DARK.append(spec(x + nx * half + ny * u, y + ny * half - nx * u, z + h * f, 0.35, 1.0, (nx, ny), 'round'))
    DARK.append(spec(x, y - (w0 + (w1 - w0) * 0.2) / 2, z + h * 0.2, 0.9, 1.6, (0.0, -1.0), 'round'))   # the door, high up


def house(x, y, w, d, along, balcony):
    """A Svan house of two storeys under slate, its ridge along x or y."""
    z = lowest(x, y, w, d) - 0.5
    prism(STONED, corners(x - w / 2, x + w / 2, y - d / 2, y + d / 2), z - 1.0, z + 6.4)
    span = d if along == 'x' else w
    gable(SLATE, x, y, z + 6.3, w + 0.8, d + 0.8, span * 0.32, along)
    for nx, ny in FACES:
        length = w if nx == 0.0 else d
        half = (d if nx == 0.0 else w) / 2
        for k in range(max(1, int(length / 4.0))):
            u = -length / 2 + length * (k + 0.5) / max(1, int(length / 4.0))
            DARK.append(spec(x + nx * half + ny * u, y + ny * half - nx * u, z + 3.8, 0.8, 1.1, (nx, ny)))
    DARK.append(spec(x - 1.5, y - d / 2, z + 0.3, 1.3, 2.2, (0.0, -1.0)))
    if balcony:
        prism(TIMBER, corners(x - w / 2 + 1.0, x + w / 2 - 1.0, y - d / 2 - 1.4, y - d / 2), z + 3.2, z + 3.45)
        prism(TIMBER, corners(x - w / 2 + 1.0, x + w / 2 - 1.0, y - d / 2 - 1.4, y - d / 2 - 1.25), z + 3.45, z + 4.4)
        for k in range(5):
            px = x - w / 2 + 1.2 + (w - 2.4) * k / 4
            prism(TIMBER, corners(px - 0.12, px + 0.12, y - d / 2 - 1.35, y - d / 2 - 1.15), z, z + 3.2)


TOWERS = [(-22.0, -12.0, 21.0), (-8.0, 2.0, 19.0), (6.0, -16.0, 22.0), (16.0, 6.0, 18.5), (-32.0, 10.0, 17.5), (28.0, -6.0, 20.0),
          (-62.0, -16.0, 18.5), (-50.0, 2.0, 21.0), (-70.0, 12.0, 17.0), (52.0, -18.0, 19.5), (64.0, -2.0, 17.5), (-2.0, 22.0, 18.0)]
HOUSES = [(-14.0, -14.0, 10.0, 8.0, 'x'), (-24.0, -2.0, 8.0, 10.0, 'y'), (-2.0, -4.0, 9.0, 8.0, 'x'), (14.0, -18.0, 10.0, 8.0, 'x'),
          (6.0, 6.0, 8.0, 9.0, 'y'), (24.0, 4.0, 10.0, 8.0, 'x'), (-40.0, 12.0, 9.0, 8.0, 'x'), (36.0, -8.0, 8.0, 10.0, 'y'),
          (-54.0, -14.0, 9.0, 8.0, 'x'), (-60.0, 2.0, 8.0, 9.0, 'y'), (-42.0, -4.0, 10.0, 8.0, 'x'), (-62.0, 14.0, 10.0, 8.0, 'x'),
          (44.0, -16.0, 9.0, 8.0, 'x'), (58.0, -12.0, 8.0, 9.0, 'y'), (56.0, 6.0, 10.0, 8.0, 'x'), (6.0, 22.0, 9.0, 8.0, 'x'),
          (-12.0, 16.0, 8.0, 9.0, 'y'), (-30.0, -20.0, 9.0, 8.0, 'x'), (-80.0, -2.0, 9.0, 8.0, 'x'), (74.0, -16.0, 8.0, 9.0, 'y')]
for k, (x, y, h) in enumerate(TOWERS):
    tower(x, y, h, ('x', 'y')[k % 2])
for k, (x, y, w, d, along) in enumerate(HOUSES):
    if math.hypot(x, y) < RC - 8.0:
        house(x, y, w, d, along, k % 3 == 0)

# ------------------------------------------------------------------ Lamaria church on its rise, its tower and its wall
LX, LY = 46.0, 30.0
LZ = lowest(LX, LY, 14.0, 8.0) - 0.5
prism(STONE, corners(LX - 7.0, LX + 7.0, LY - 4.0, LY + 4.0), LZ - 1.0, LZ + 6.5)
gable(SLATE, LX, LY, LZ + 6.4, 15.0, 9.0, 3.2, 'x')
prism(STONE, corners(LX + 7.0, LX + 9.4, LY - 2.6, LY + 2.6), LZ - 1.0, LZ + 5.2)              # the apse's end
gable(SLATE, LX + 8.2, LY, LZ + 5.1, 2.8, 6.0, 2.2, 'x')
DARK.append(spec(LX - 2.0, LY - 4.0, LZ, 1.4, 2.6, (0.0, -1.0), 'round'))
for dx in (-4.5, 2.0, 5.0):
    DARK.append(spec(LX + dx, LY - 4.0, LZ + 3.4, 0.5, 1.4, (0.0, -1.0), 'round'))
tower(LX - 11.0, LY + 1.0, 17.0, 'y')
for x0, x1, y0, y1 in ((LX - 16.0, LX + 13.0, LY - 9.0, LY - 8.2), (LX - 16.0, LX + 13.0, LY + 8.2, LY + 9.0), (LX - 16.0, LX - 15.2, LY - 9.0, LY + 9.0), (LX + 12.2, LX + 13.0, LY - 9.0, LY + 9.0)):
    n = max(1, int(max(x1 - x0, y1 - y0) / 2.0))
    for k in range(n):
        if x1 - x0 > y1 - y0:
            a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
            if not (y0 < LY and LX - 3.5 < a < LX - 0.5):                           # the gate
                prism(STONED, corners(a, b, y0, y1), ground((a + b) / 2, y0) - 0.8, ground((a + b) / 2, y0) + 1.8)
        else:
            a, b = y0 + (y1 - y0) * k / n, y0 + (y1 - y0) * (k + 1) / n
            prism(STONED, corners(x0, x1, a, b), ground(x0, (a + b) / 2) - 0.8, ground(x0, (a + b) / 2) + 1.8)

# ------------------------------------------------------------------ the dry-stone walls round the meadows, the bridge, the haystacks
WALLS = [[(-100.0, -34.0), (-80.0, -30.0), (-60.0, -32.0), (-40.0, -30.0), (-24.0, -32.0)], [(66.0, -38.0), (84.0, -36.0), (100.0, -34.0)],
         [(-100.0, 22.0), (-84.0, 26.0), (-62.0, 28.0), (-44.0, 26.0)], [(70.0, 12.0), (84.0, 20.0), (100.0, 26.0)], [(10.0, -38.0), (36.0, -36.0), (60.0, -38.0)],
         [(-80.0, -86.0), (-60.0, -78.0), (-40.0, -76.0), (-20.0, -78.0)], [(30.0, -100.0), (40.0, -78.0), (60.0, -70.0), (100.0, -62.0)]]
WALL_R = RC - 0.8


def inside(p, q):
    """q moved back along p -> q to the circle WALL_R, when it lies beyond it (p inside)."""
    if math.hypot(*q) <= WALL_R:
        return q
    lo, hi = 0.0, 1.0
    for _ in range(30):
        mid = (lo + hi) / 2
        if math.hypot(p[0] + (q[0] - p[0]) * mid, p[1] + (q[1] - p[1]) * mid) <= WALL_R:
            lo = mid
        else:
            hi = mid
    return (p[0] + (q[0] - p[0]) * lo, p[1] + (q[1] - p[1]) * lo)


for line in WALLS:
    for a, b in zip(line, line[1:]):
        n = int(math.dist(a, b) / 2.0)
        tx, ty = (b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)
        for k in range(n):
            p0 = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)
            p1 = (a[0] + (b[0] - a[0]) * (k + 1) / n, a[1] + (b[1] - a[1]) * (k + 1) / n)
            if math.hypot(*p0) > WALL_R and math.hypot(*p1) > WALL_R:
                continue
            p0, p1 = inside(p1, p0), inside(p0, p1)
            if abs(p0[1] - river_y(p0[0])) < RIVER + 4.0 or on_track(*p0) or on_track(*p1):
                continue
            z = ground((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
            prism(STONED, [(p0[0] + ty * 0.45, p0[1] - tx * 0.45), (p1[0] + ty * 0.45, p1[1] - tx * 0.45), (p1[0] - ty * 0.45, p1[1] + tx * 0.45), (p0[0] - ty * 0.45, p0[1] + tx * 0.45)],
                  z - 0.6, z + 1.2)
BRX = -14.0
BRY = river_y(BRX)
prism(TIMBER, corners(BRX - 1.6, BRX + 1.6, BRY - RIVER - 4.0, BRY + RIVER + 4.0), WATER + 1.4, WATER + 1.8)
for sy in (-1, 1):
    prism(TIMBER, corners(BRX - 1.6, BRX - 1.45, BRY - RIVER - 3.0, BRY + RIVER + 3.0), WATER + 1.8, WATER + 2.8)
    prism(TIMBER, corners(BRX + 1.45, BRX + 1.6, BRY - RIVER - 3.0, BRY + RIVER + 3.0), WATER + 1.8, WATER + 2.8)
    prism(STONED, corners(BRX - 2.0, BRX + 2.0, BRY + sy * (RIVER + 1.0) - 1.0, BRY + sy * (RIVER + 1.0) + 1.0), -0.5, WATER + 1.4)
HAY = bmesh.new()
k = 0
while k < 16:
    x, y = rng.uniform(-90.0, 90.0), rng.uniform(-90.0, 40.0)
    if math.hypot(x, y) > RC - 6.0 or abs(y - river_y(x)) < RIVER + 6.0 or on_track(x, y) or mtn(x, y) > 3.0:
        continue
    if any(math.hypot(x - tx, y - ty) < 12.0 for tx, ty, _ in TOWERS) or any(math.hypot(x - hx, y - hy) < 10.0 for hx, hy, _, _, _ in HOUSES) or math.hypot(x - LX, y - LY) < 18.0:
        continue
    z = ground(x, y)
    bmesh.ops.create_cone(HAY, cap_ends=True, cap_tris=False, segments=14, radius1=1.7 * S, radius2=0.25 * S, depth=3.2 * S, matrix=Matrix.Translation(P(x, y, z + 1.9)))
    bmesh.ops.create_cone(HAY, cap_ends=True, cap_tris=False, segments=14, radius1=1.2 * S, radius2=1.7 * S, depth=0.9 * S, matrix=Matrix.Translation(P(x, y, z)))
    bmesh.ops.create_cone(TIMBER, cap_ends=True, cap_tris=False, segments=6, radius1=0.09 * S, radius2=0.07 * S, depth=1.2 * S, matrix=Matrix.Translation(P(x, y, z + 3.8)))
    k += 1

# the cows grazing the meadows: a body, a head, four legs and two horns
COWS = (bmesh.new(), bmesh.new())


def block(bm, place, size):
    bmesh.ops.create_cube(bm, size=1.0, matrix=place @ Matrix.Diagonal((size[0] * S, size[1] * S, size[2] * S, 1.0)))


for k, (x, y, turn) in enumerate(((-56.0, -38.0, 0.4), (-48.0, -42.0, 2.6), (-70.0, -40.0, 1.3), (30.0, -46.0, 4.0), (40.0, -44.0, 0.9),
                                  (-36.0, -84.0, 5.2), (54.0, -80.0, 2.0), (62.0, -32.0, 3.3), (-78.0, 18.0, 0.2))):
    if math.hypot(x, y) > RC - 4.0 or abs(y - river_y(x)) < RIVER + 4.0:
        continue
    bm = COWS[k % 2]
    base = Matrix.Translation(P(x, y, ground(x, y))) @ Matrix.Rotation(turn, 4, 'Z')
    block(bm, base @ Matrix.Translation((0.0, 0.0, 1.05 * S)), (1.7, 0.62, 0.66))                 # the body
    block(bm, base @ Matrix.Translation((1.0 * S, 0.0, 1.22 * S)), (0.48, 0.36, 0.42))              # the head
    for lx in (-0.65, 0.6):
        for ly in (-0.2, 0.2):
            block(bm, base @ Matrix.Translation((lx * S, ly * S, 0.38 * S)), (0.16, 0.16, 0.76))
    for ly in (-0.22, 0.22):
        block(bm, base @ Matrix.Translation((1.1 * S, ly * S, 1.48 * S)), (0.08, 0.08, 0.16))

# ------------------------------------------------------------------ everything gathered by material, the openings
finish('towersStone', STONE, M['stone'], smooth_sides=False)
finish('housesStone', STONED, M['stoneDark'], smooth_sides=False)
finish('slateRoofs', SLATE, M['slate'], smooth_sides=False)
finish('timber', TIMBER, M['timber'], smooth_sides=False)
finish('haystacks', HAY, M['hay'], smooth_sides=True)
finish('cowsBrown', COWS[0], M['cowBrown'], smooth_sides=False)
finish('cowsBlack', COWS[1], M['cowBlack'], smooth_sides=False)
windows('openings', M['dark'], DARK, depth=0.6 * S)

# ------------------------------------------------------------------ a few firs on the lower slopes, people on the track
for k, (x, y) in enumerate(((-74.0, 38.0), (-82.0, 30.0), (-64.0, 44.0), (74.0, 34.0), (66.0, 42.0), (80.0, 24.0), (-30.0, 44.0), (18.0, 42.0), (-84.0, -20.0), (84.0, -8.0))):
    if math.hypot(x, y) < RC - 5.0:
        fh = rng.uniform(9.0, 13.0)
        if mtn(x, y) < 4.0:               # on the meadow or the mountains' foot, never up their faces
            fir(f'fir{k}', x * S, y * S, fh * S, 2.6 * S, z=P(x, y, ground(x, y)).z - 0.3 * S)
SHIRTS = ('red', 'blue', 'yellow', 'white', 'green')
for k in range(18):
    line = TRACKS[k % len(TRACKS)]
    a, b = line[k % (len(line) - 1)], line[k % (len(line) - 1) + 1]
    t = rng.random()
    x, y = a[0] + (b[0] - a[0]) * t + rng.uniform(-1.0, 1.0), a[1] + (b[1] - a[1]) * t + rng.uniform(-1.0, 1.0)
    if abs(y - river_y(x)) > RIVER + 3.0 and math.hypot(x, y) < RC - 3.0:
        person(f'p{k}', x * S, y * S, rng.random() * 6.28, SHIRTS[k % 5], scale=PS, z=P(x, y, ground(x, y)).z)

R = Matrix.Rotation(math.radians(TURN), 4, 'Z')
for ob in [land.ob] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('svaneti-towers')
