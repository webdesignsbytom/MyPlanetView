# Geghard Monastery in the high-quality look (hq.py), laid out in metres from OpenStreetMap's outlines
# (north up, the monastery's middle at 0, 0): the Katoghike church of 1215 in its grey-pink tuff, its
# cross of gabled arms, the low roofs of its corners, the tall sixteen-sided drum with its colonettes
# and windows and the cone roof; the square gavit before its west front, its low pyramid roof and the
# open lantern of its oculus, its porch; the rock behind them into which the chapels are cut, its
# cave cells and carved cross-stones; the monks' cells round the courtyard, cut by the base's edge, the
# wall climbing the hill behind; cross-stones (khachkars) in the courtyard; the Goght stream in its
# gorge below to the east and south, and the gorge's far wall. The stream is drawn 20 metres nearer than
# it runs, the gorge shallower and the hill behind lower. The base's rim is cut through the rock where
# the ground stands above it.
# Run: blender -b --factory-startup -P geghard.py -- geghard-1024.png 1024 geghard.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import TURF

setup()
rng = random.Random(1215)
S = 0.026               # metres to the tile's units
OX, OY = -4.0, -10.0    # the tile's middle in the map's metres
TURN = 10.0             # seen from the south-west, through the courtyard to the church and the rock
RC = PLINTH_R * 0.995 / S
PS = 1.7 * S / 0.077    # a person's scale
Z0 = 6.0                # the courtyard's terrace over the stream

M['tuff'] = cavity(ashlar('geghardTuff', '#bba79a', '#ab998d', '#c7b3a6', 1.9, 0.75, S, rough=0.84), 0.02, 0.45)
M['roofTuff'] = cavity(banded(material('geghardRoof', '#8d7c73', 0.8, vary='#9a887e', vary_scale=20, bump=0.15, bump_scale=260), 'Z', 0.314 / (0.45 * S), strength=0.45), 0.02, 0.55)
M['rubble'] = cavity(masonry('geghardRubble', '#a99889', '#7a6c61', scale=170.0, rough=0.9, vary='#b5a495'), 0.02, 0.45)
M['khachkar'] = cavity(material('khachkarTuff', '#b98065', 0.85, vary='#a97058', vary_scale=30, bump=0.2, bump_scale=300), 0.015, 0.5)
M['dark'] = material('geghardOpening', '#211b19', 0.85)
M['iron'] = material('geghardIron', '#2d2b2a', 0.45, metallic=0.6)
M['grassAM'] = material('azatGrass', '#86a64e', 0.88, vary='#97ab58', vary_scale=9, bump=0.15, bump_scale=420)
M['rock'] = material('azatRock', '#9a8a7c', 0.9, vary='#857668', vary_scale=11, bump=0.55, bump_scale=80)
M['path'] = material('geghardPath', '#c4b294', 0.92, vary='#b5a386', vary_scale=24, bump=0.25, bump_scale=360)
M['shingle'] = material('goghtShingle', '#a39c92', 0.9, vary='#938c83', vary_scale=40, bump=0.4, bump_scale=500)
M['goght'] = material('goght', '#6d9aa3', 0.08, vary='#7caab2', vary_scale=4, coat=0.6, bump=0.15, bump_scale=60)
M['strata'] = banded(material('azatStrata', '#8f8073', 0.9, vary='#7d6f63', vary_scale=10, bump=0.4, bump_scale=100), 'Z', 0.314 / (1.4 * S), strength=0.5)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def nearest(px, py, line):
    """The distance from (px, py) to a polyline, and which side: positive to the left of its direction."""
    best, side = 1e9, 1.0
    for a, b in zip(line, line[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / (dx * dx + dy * dy)))
        d = math.hypot(px - a[0] - t * dx, py - a[1] - t * dy)
        if d < best:
            best, side = d, dx * (py - a[1]) - dy * (px - a[0])
    return best, side


def chaikin(line, rounds):
    for _ in range(rounds):
        out = [line[0]]
        for a, b in zip(line, line[1:]):
            out += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        line = out + [line[-1]]
    return line


# ------------------------------------------------------------------ the ground: the terrace, the rock behind, the Goght's gorge
CLIFF = [(-110.0, -40.0), (-84.0, -26.0), (-72.0, -8.0), (-58.0, 4.0), (-36.0, 6.0), (-21.0, 3.2), (-4.0, 3.2), (9.5, 5.0), (16.0, 9.0),
         (22.0, 16.0), (36.0, 32.0), (54.0, 56.0), (70.0, 84.0)]                     # the rock's foot, the rock to its left
TERRACE = [(-140.0, -10.0), (-90.0, -44.0), (-68.7, -59.3), (-48.3, -57.0), (23.4, -31.2), (35.3, -21.6), (60.0, -10.0), (200.0, 10.0)]
GOGHT = [(135.7, 176.3), (118.7, 142.6), (109.1, 127.2), (105.5, 115.9), (104.4, 103.7), (100.8, 89.8), (90.0, 78.9), (87.1, 69.3), (90.0, 54.8),
         (85.2, 46.7), (73.5, 34.8), (63.1, 19.8), (60.6, 3.6), (63.1, -20.4), (57.7, -37.3), (40.2, -56.5), (32.0, -58.5), (31.1, -65.8),
         (14.2, -85.0), (16.9, -94.6), (13.2, -103.2), (2.0, -107.7), (-7.3, -109.1), (-10.6, -110.9), (-28.5, -136.7), (-38.6, -150.3)]
GOGHT = [(x - 14.0, y + 14.0) for x, y in chaikin(GOGHT, 2)]                       # drawn nearer, along the same course
GOGHT = [p for p in GOGHT if math.hypot(p[0] - OX, p[1] - OY) < RC + 40.0]
RIVER = 3.5


def rock(x, y):
    sd, side = nearest(x, y, CLIFF)
    sd = sd if side > 0 else -sd
    crag = 2.2 * smooth(sd / 8.0) * math.sin(x / 5.3 + 0.4) * math.sin(y / 4.1)
    return 13.0 * smooth(sd / 3.5) + 10.0 * smooth((sd - 6.0) / 40.0) + crag


def ground(x, y):
    dr, side = nearest(x, y, GOGHT)
    lip = 0.8 * smooth((dr - RIVER + 0.3) / 1.2)
    if side > 0:                                                                     # the gorge's far wall
        far = 2.0 * smooth((dr - RIVER) / 3.0) + 12.0 * smooth((dr - RIVER - 3.0) / 10.0)
        return max(lip, far + 1.8 * smooth((dr - RIVER - 3.0) / 6.0) * math.sin(x / 4.3) * math.sin(y / 3.7))
    out, edge = nearest(x, y, TERRACE)
    below = out if edge < 0 else 0.0
    plateau = Z0 - 4.5 * smooth(below / 30.0) + 0.3 * math.sin(x / 9.0) * math.cos(y / 7.0)
    crag = rock(x, y)
    fall = smooth((math.hypot(x - OX, y - OY) - RC + 16.0) / 14.0) * (1.0 - smooth(crag / 4.0))   # down towards the road below, but not the rock
    return max(lip, (plateau - (plateau - 1.2) * fall + crag) * smooth((dr - RIVER) / 12.0))


PATHS = [[(-50.9, -26.5), (-33.5, -21.5), (-31.2, -20.6), (-19.9, -15.7), (-14.3, -13.4), (-9.1, -13.0), (1.7, -12.2), (12.6, -12.4), (15.4, -9.4), (22.9, -7.0)],
         [(-19.9, -15.7), (-21.5, -8.0), (-20.0, -5.3)], [(3.4, -12.4), (3.4, -11.0)]]


def on_path(x, y):
    return min(nearest(x, y, line)[0] for line in PATHS) < 1.0


def pick(z, nz, x, y):
    X, Y = x / S + OX, y / S + OY
    dr = nearest(X, Y, GOGHT)[0]
    if dr < RIVER + 2.2:
        return 3
    if nz < 0.78:
        return 1
    if on_path(X, Y):
        return 2
    return 0


def P(x, y, z):
    return Vector(((x - OX) * S, (y - OY) * S, G + z * S))


land = terrain('ground', lambda x, y: ground(x / S + OX, y / S + OY) * S + 0.0006, [M['grassAM'], M['rock'], M['path'], M['shingle']], pick, rings=360, segs=1250)


def offset(line, d):
    pts = []
    for k, p in enumerate(line):
        a, b = line[max(0, k - 1)], line[min(len(line) - 1, k + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        n = math.hypot(tx, ty)
        pts.append((p[0] - ty / n * d, p[1] + tx / n * d))
    return pts


near = [p for p in GOGHT if math.hypot(p[0] - OX, p[1] - OY) < RC + 30.0]
water = offset(near, RIVER + 0.6) + list(reversed(offset(near, -(RIVER + 0.6))))
goght = slab('goght', M['goght'], [P(x, y, 0.0).xy[:] for x, y in water], G - 0.002, G + 0.35 * S, margin=0.006)
# the turf again, the stream's colour where it meets the rim
bpy.data.objects.remove(bpy.data.objects['turf'], do_unlink=True)
turf = lathe('turf', M['lawn'], [(PLINTH_R, 0), (PLINTH_R, TURF - 0.012), (PLINTH_R - 0.003, TURF - 0.005), (PLINTH_R - 0.01, TURF - 0.001), (0.0, TURF)], (0, 0, G - TURF), segs=720)
turf.data.materials.append(M['goght'])
for poly in turf.data.polygons:
    c = sum((turf.data.vertices[i].co for i in poly.vertices), Vector()) / len(poly.vertices)
    poly.material_index = 1 if nearest(c.x / S + OX, c.y / S + OY, GOGHT)[0] < RIVER and c.z > G - TURF + 0.001 else 0
# the cut down the base's rim where the ground stands above it
RIM = PLINTH_R * 0.995
bm = bmesh.new()
ring = []
for k in range(1441):
    a = 2 * math.pi * k / 1440
    x, y = RIM * math.cos(a), RIM * math.sin(a)
    ring.append((x, y, max(0.0, ground(x / S + OX, y / S + OY) * S + 0.0006)))
for (x0, y0, h0), (x1, y1, h1) in zip(ring, ring[1:]):
    if h0 > 0.001 or h1 > 0.001:
        bm.faces.new((bm.verts.new((x0, y0, G)), bm.verts.new((x1, y1, G)), bm.verts.new((x1, y1, G + h1)), bm.verts.new((x0, y0, G + h0))))
rim_cut = finish('rimCut', bm, M['strata'], smooth_sides=False)

BEFORE = set(bpy.data.objects)


def spec(x, y, z, w, h, normal, shape='rect'):
    q = P(x, y, z)
    return (q.x, q.y, q.z, w * S, h * S, normal, shape)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def corners(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def inside(x, y, margin):
    return math.hypot(x - OX, y - OY) < RC - margin


def block(bm, place, size):
    bmesh.ops.create_cube(bm, size=1.0, matrix=place @ Matrix.Diagonal((size[0] * S, size[1] * S, size[2] * S, 1.0)))


TUFF, ROOF, RUBBLE, KHACH, IRON = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
DARK, DEEP = [], []                                                          # openings in walls; caves cut deep into the rock


def gabled_arm(x0, x1, y0, y1, z, rise, along):
    """Two slabs of stone roof meeting at a ridge along x or y over the rectangle, the stone gables at its ends."""
    if along == 'x':
        yc = (y0 + y1) / 2
        for ye in (y0 - 0.35, y1 + 0.35):
            sec = [(ye, z - 0.1), (yc, z + rise), (yc, z + rise + 0.35), (ye, z + 0.25)]
            add_prism(ROOF, [ROOF.verts.new(P(x0 - 0.2, a, b)) for a, b in sec], [ROOF.verts.new(P(x1 + 0.2, a, b)) for a, b in sec])
        tri = [(y0, z), (y1, z), (yc, z + rise)]
        for xa, xb in ((x0, x0 + 0.6), (x1 - 0.6, x1)):
            add_prism(TUFF, [TUFF.verts.new(P(xa, a, b)) for a, b in tri], [TUFF.verts.new(P(xb, a, b)) for a, b in tri])
    else:
        xc = (x0 + x1) / 2
        for xe in (x0 - 0.35, x1 + 0.35):
            sec = [(xe, z - 0.1), (xc, z + rise), (xc, z + rise + 0.35), (xe, z + 0.25)]
            add_prism(ROOF, [ROOF.verts.new(P(a, y0 - 0.2, b)) for a, b in sec], [ROOF.verts.new(P(a, y1 + 0.2, b)) for a, b in sec])
        tri = [(x0, z), (x1, z), (xc, z + rise)]
        for ya, yb in ((y0, y0 + 0.6), (y1 - 0.6, y1)):
            add_prism(TUFF, [TUFF.verts.new(P(a, ya, b)) for a, b in tri], [TUFF.verts.new(P(a, yb, b)) for a, b in tri])


def cross(bm, x, y, z, h, facing):
    """An iron cross standing h metres tall, its arms across `facing` (an angle)."""
    place = Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(facing, 4, 'Z')
    block(bm, place @ Matrix.Translation((0.0, 0.0, h / 2 * S)), (0.12, 0.12, h))
    block(bm, place @ Matrix.Translation((0.0, 0.0, h * 0.68 * S)), (0.12, h * 0.55, 0.12))


# ------------------------------------------------------------------ the Katoghike: walls, the arms' gables, the corners' roofs, the drum and its cone
KX0, KX1, KY0, KY1 = -2.5, 9.2, -10.7, 4.5
CX, CY = (KX0 + KX1) / 2, (KY0 + KY1) / 2
EAVES, ARMS = 11.0, 12.6
prism(TUFF, corners(KX0, KX1, KY0, KY1), Z0 - 1.0, Z0 + EAVES)
prism(TUFF, corners(KX0 - 0.2, KX1 + 0.2, KY0 - 0.2, KY1 + 0.2), Z0 + EAVES - 0.35, Z0 + EAVES - 0.02)        # the cornice
prism(TUFF, corners(KX0, KX1, CY - 3.2, CY + 3.2), Z0 + EAVES, Z0 + ARMS)
prism(TUFF, corners(CX - 3.0, CX + 3.0, KY0, KY1), Z0 + EAVES, Z0 + ARMS)
gabled_arm(KX0, KX1, CY - 3.2, CY + 3.2, Z0 + ARMS, 2.6, 'x')
gabled_arm(CX - 3.0, CX + 3.0, KY0, KY1, Z0 + ARMS, 2.6, 'y')
for x0, x1 in ((KX0, CX - 3.0), (CX + 3.0, KX1)):
    for y0, y1 in ((KY0, CY - 3.2), (CY + 3.2, KY1)):
        hip_roof(f'corner{x0}{y0}', M['roofTuff'], (x0 + x1 - 2 * OX) / 2 * S, (y0 + y1 - 2 * OY) / 2 * S, G + (Z0 + EAVES) * S, (x1 - x0) * S, (y1 - y0) * S, 1.3 * S, over=0.3 * S)
prism(TUFF, corners(CX - 3.3, CX + 3.3, CY - 3.3, CY + 3.3), Z0 + ARMS, Z0 + 15.7)                            # the drum's square foot
prism(TUFF, corners(CX - 3.5, CX + 3.5, CY - 3.5, CY + 3.5), Z0 + 15.7, Z0 + 16.0)
DRUM = 3.05
cylinder('drum', M['tuff'], DRUM * S, 8.4 * S, P(CX, CY, Z0 + 16.0), segs=16)
annulus('drumCornice', M['tuff'], (DRUM + 0.28) * S, (DRUM - 0.2) * S, G + (Z0 + 24.1) * S, G + (Z0 + 24.45) * S, segs=16, center=P(CX, CY, 0.0).xy[:])
cylinder('cone', M['roofTuff'], (DRUM + 0.4) * S, 5.6 * S, P(CX, CY, Z0 + 24.4), segs=16, r2=0.0)
for k in range(16):
    a = 2 * math.pi * k / 16
    cylinder(f'colonette{k}', M['tuff'], 0.13 * S, 7.7 * S, P(CX + DRUM * math.cos(a), CY + DRUM * math.sin(a), Z0 + 16.3), segs=8)
    if k % 2 == 0:
        b = a + math.pi / 16
        rr = DRUM * math.cos(math.pi / 16)
        DARK.append(spec(CX + rr * math.cos(b), CY + rr * math.sin(b), Z0 + 18.4, 0.5, 2.6, (math.cos(b), math.sin(b)), 'round'))
cross(IRON, CX, CY, Z0 + 29.9, 2.2, 0.0)
# the south portal, its window; the east front's two tall niches and window
prism(TUFF, corners(CX - 1.9, CX + 1.9, KY0 - 0.3, KY0), Z0 - 0.5, Z0 + 5.4)
prism(TUFF, corners(CX - 2.1, CX + 2.1, KY0 - 0.45, KY0), Z0 + 5.4, Z0 + 5.8)
DARK.append(spec(CX, KY0 - 0.3, Z0, 1.6, 3.2, (0.0, -1.0), 'round'))
DARK.append(spec(CX, KY0 - 0.3, Z0 + 3.5, 2.6, 1.3, (0.0, -1.0), 'round'))                                   # the tympanum, deep in its arch
prism(TUFF, corners(CX - 0.7, CX + 0.7, KY0 - 0.18, KY0), Z0 + 7.0, Z0 + 9.8)
DARK.append(spec(CX, KY0 - 0.18, Z0 + 7.4, 0.5, 1.9, (0.0, -1.0), 'round'))
for dy in (-2.3, 2.3):
    DARK.append(spec(KX1, CY + dy, Z0 + 2.0, 0.7, 6.8, (1.0, 0.0), 'pointed'))
DARK.append(spec(KX1, CY, Z0 + 5.6, 0.55, 1.9, (1.0, 0.0), 'round'))
for x in (KX0 + 1.4, KX1 - 1.4):
    DARK.append(spec(x, KY0, Z0 + 6.4, 0.4, 1.3, (0.0, -1.0), 'round'))

# ------------------------------------------------------------------ the gavit, its pyramid roof and open lantern, its porch
GX0, GX1, GY0, GY1 = -17.5, -2.5, -12.2, 2.8
prism(TUFF, corners(GX0, GX1, GY0, GY1), Z0 - 1.0, Z0 + 8.0)
prism(TUFF, corners(GX0 - 0.2, GX1, GY0 - 0.2, GY1), Z0 + 7.65, Z0 + 7.98)
hip_roof('gavitRoof', M['roofTuff'], ((GX0 + GX1) / 2 - OX) * S, ((GY0 + GY1) / 2 - OY) * S, G + (Z0 + 8.0) * S, (GX1 - GX0) * S, (GY1 - GY0) * S, 2.4 * S, over=0.3 * S)
GC = P((GX0 + GX1) / 2, (GY0 + GY1) / 2, 0.0).xy[:]
annulus('lantern', M['tuff'], 2.0 * S, 1.35 * S, G + (Z0 + 9.3) * S, G + (Z0 + 11.2) * S, segs=8, center=GC)
cylinder('oculus', M['dark'], 1.36 * S, 0.1 * S, P((GX0 + GX1) / 2, (GY0 + GY1) / 2, Z0 + 10.6), segs=8)
prism(TUFF, corners(-19.8, GX0, -7.0, -3.6), Z0 - 1.0, Z0 + 5.0)
gabled_arm(-19.8, GX0 + 0.3, -7.0, -3.6, Z0 + 5.0, 1.2, 'x')
DARK.append(spec(-19.8, -5.3, Z0, 1.4, 2.8, (-1.0, 0.0), 'round'))
DARK.append(spec(GX0, -5.3, Z0 + 5.8, 0.55, 1.5, (-1.0, 0.0), 'round'))
for x in (-14.0, -6.0):
    DARK.append(spec(x, GY0, Z0 + 4.2, 0.5, 1.5, (0.0, -1.0), 'round'))
DARK.append(spec(GX0, 0.0, Z0 + 4.2, 0.5, 1.5, (-1.0, 0.0), 'round'))

# ------------------------------------------------------------------ the monks' cells round the courtyard, the gate through the west range
CELLS = [(30.9, 18.5), (31.3, 12.0), (31.1, -6.5), (31.0, -18.7), (13.9, -21.4), (-23.5, -32.3), (-25.4, -33.3), (-54.0, -47.1), (-57.6, -37.7),
         (-60.5, -30.8), (-62.4, -26.4), (-52.8, -22.0), (-50.9, -26.5), (-49.7, -29.4), (-47.6, -34.6), (-29.1, -25.4), (-25.9, -23.8),
         (11.4, -14.9), (24.0, -13.4), (24.1, -6.9), (24.3, 11.8), (23.3, 18.5)]
CUT = clip_to_plinth(list(reversed(CELLS)), 0.4, center=(OX, OY), radius=RC)
low = min(ground(x, y) for x, y in CUT)
prism(RUBBLE, CUT, low - 1.0, Z0 + 4.5)
for k, (a, b) in enumerate(zip(CELLS, CELLS[1:] + CELLS[:1])):
    length = math.dist(a, b)
    nx, ny = -(b[1] - a[1]) / length, (b[0] - a[0]) / length                         # outwards
    if 14 <= k <= 20:
        n = int(length / 3.8)
        for j in range(n):
            t = (j + 0.5) / n
            if inside(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 2.0):
                DARK.append(spec(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, Z0, 1.1, 2.3, (nx, ny), 'round'))
    elif k <= 8:
        n = int(length / 6.0)
        for j in range(n):
            t = (j + 0.5) / n
            if inside(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 2.0):
                DARK.append(spec(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, Z0 + 2.6, 0.5, 0.7, (nx, ny)))


def wall(line, height, thick):
    """A wall of rubble along a line, in pieces of about two metres following the ground."""
    for a, b in zip(line, line[1:]):
        n = max(1, int(math.dist(a, b) / 2.0))
        tx, ty = (b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)
        for k in range(n):
            p0 = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)
            p1 = (a[0] + (b[0] - a[0]) * (k + 1) / n, a[1] + (b[1] - a[1]) * (k + 1) / n)
            if not (inside(*p0, 1.5) and inside(*p1, 1.5)):
                continue
            g = [ground(p[0] + ty * s, p[1] - tx * s) for p in (p0, p1) for s in (-thick, thick)]
            prism(RUBBLE, [(p0[0] + ty * thick / 2, p0[1] - tx * thick / 2), (p1[0] + ty * thick / 2, p1[1] - tx * thick / 2),
                           (p1[0] - ty * thick / 2, p1[1] + tx * thick / 2), (p0[0] - ty * thick / 2, p0[1] + tx * thick / 2)], min(g) - 0.8, max(g) + height)


wall([(-70.8, 17.1), (-38.7, 37.0), (10.3, 32.1), (17.7, 31.4), (28.4, 33.8), (30.9, 18.5)], 2.6, 1.0)          # up the hill behind
wall([(-52.8, -22.0), (-57.0, -10.0), (-62.0, 2.0), (-65.0, 8.0)], 3.2, 1.0)                                   # the west wall to the rock

# ------------------------------------------------------------------ the cross-stones by the path and in the courtyard, and those cut into the rock


def khachkar(x, y, facing):
    """A cross-stone on its plinth, its cross carved on the face turned towards `facing` (an angle)."""
    place = Matrix.Translation(P(x, y, ground(x, y) - 0.2)) @ Matrix.Rotation(facing, 4, 'Z')
    block(RUBBLE, place @ Matrix.Translation((0.0, 0.0, 0.3 * S)), (0.8, 1.4, 0.6))
    block(KHACH, place @ Matrix.Translation((0.0, 0.0, 1.65 * S)), (0.24, 1.0, 2.1))
    block(KHACH, place @ Matrix.Translation((0.0, 0.0, 2.8 * S)), (0.38, 1.12, 0.2))
    block(RUBBLE, place @ Matrix.Translation((0.14 * S, 0.0, 1.85 * S)), (0.06, 0.18, 1.3))
    block(RUBBLE, place @ Matrix.Translation((0.14 * S, 0.0, 2.15 * S)), (0.06, 0.72, 0.18))


for x, y in ((-24.5, -16.5), (-26.5, -17.4), (-36.0, -20.6), (-38.5, -21.6), (-22.6, -2.0), (-23.0, 0.6), (13.0, -10.0), (15.5, -11.5), (17.6, -12.6)):
    khachkar(x, y, math.pi)
CLIFF_MARKS = [(-38.0, 2.5, 'cave', 1.4, 2.0), (-33.0, 6.5, 'cave', 1.2, 1.8), (-29.0, 1.5, 'cross', 0.9, 1.6), (-26.0, 9.0, 'cave', 1.0, 1.6),
               (-23.0, 4.0, 'cross', 0.9, 1.6), (-21.0, 10.5, 'cave', 1.6, 2.2), (-15.0, 11.5, 'cave', 1.2, 1.8), (-10.0, 10.0, 'cross', 0.9, 1.6),
               (-6.0, 11.8, 'cave', 1.0, 1.5), (0.0, 12.2, 'cave', 1.3, 2.0), (6.0, 12.0, 'cross', 0.9, 1.6), (12.0, 9.0, 'cave', 1.2, 1.8),
               (-44.0, 8.0, 'cave', 1.0, 1.6), (-48.0, 3.0, 'cross', 0.9, 1.6)]
for x, h, kind, w, tall in CLIFF_MARKS:
    lo, hi = -12.0, 40.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if ground(x, mid) < Z0 + h:
            lo = mid
        else:
            hi = mid
    if kind == 'cave':
        DEEP.append(spec(x, lo, Z0 + h - tall / 2, w, tall, (0.0, -1.0), 'round'))
    else:
        block(KHACH, Matrix.Translation(P(x, lo, Z0 + h)), (w, 1.4, tall))
        block(RUBBLE, Matrix.Translation(P(x, lo - 0.72, Z0 + h)), (0.16, 0.08, tall * 0.62))
        block(RUBBLE, Matrix.Translation(P(x, lo - 0.72, Z0 + h + tall * 0.12)), (w * 0.6, 0.08, 0.16))

# ------------------------------------------------------------------ everything gathered by material, the openings
finish('tuff', TUFF, M['tuff'], smooth_sides=False)
finish('roofs', ROOF, M['roofTuff'], smooth_sides=False)
finish('rubble', RUBBLE, M['rubble'], smooth_sides=False)
finish('khachkars', KHACH, M['khachkar'], smooth_sides=False)
finish('crosses', IRON, M['iron'], smooth_sides=False)
windows('openings', M['dark'], DARK, depth=0.5 * S)
windows('caves', M['dark'], DEEP, depth=1.6 * S)

# ------------------------------------------------------------------ trees on the slopes and by the stream, kept from the church; people on the paths
TREES = [(-40.0, -50.0), (-24.0, -48.0), (-8.0, -46.0), (8.0, -40.0), (-50.0, -56.0), (36.0, -26.0), (38.0, -8.0), (37.0, 8.0), (-48.0, 24.0),
         (-34.0, 30.0), (-8.0, 34.0), (14.0, 38.0), (40.0, 26.0), (-30.0, -58.0), (22.0, -44.0)]
for k, (x, y) in enumerate(TREES):
    if inside(x, y, 6.0) and nearest(x, y, GOGHT)[0] > RIVER + 4.0 and not on_path(x, y):
        z = P(x, y, ground(x, y)).z - 0.3 * S
        if k % 3 == 0:
            cypress(f'poplar{k}', (x - OX) * S, (y - OY) * S, rng.uniform(13.0, 16.0) * S, 1.6 * S, z=z)
        else:
            tree(f'tree{k}', (x - OX) * S, (y - OY) * S, rng.uniform(7.0, 9.5) * S, rng.uniform(3.0, 3.8) * S, ('leaf', 'leafDark')[k % 2], z=z)
for k in range(36):
    x, y = rng.uniform(-60.0, 50.0), rng.uniform(8.0, 50.0)
    if inside(x, y, 3.0) and rock(x, y) > 14.0 and abs(ground(x + 1.0, y) - ground(x - 1.0, y)) < 1.4 and abs(ground(x, y + 1.0) - ground(x, y - 1.0)) < 1.4:
        tree(f'shrub{k}', (x - OX) * S, (y - OY) * S, rng.uniform(1.8, 2.8) * S, rng.uniform(1.0, 1.6) * S, 'leafDark', z=P(x, y, ground(x, y)).z - 0.2 * S)
SHIRTS = ('red', 'blue', 'yellow', 'white', 'green')
k = 0
while k < 22:
    line = PATHS[k % 2]
    j = rng.randrange(len(line) - 1)
    t = rng.random()
    x = line[j][0] + (line[j + 1][0] - line[j][0]) * t + rng.uniform(-0.8, 0.8)
    y = line[j][1] + (line[j + 1][1] - line[j][1]) * t + rng.uniform(-0.8, 0.8)
    if inside(x, y, 3.0):
        person(f'p{k}', (x - OX) * S, (y - OY) * S, rng.random() * 6.28, SHIRTS[k % 5], scale=PS, z=P(x, y, ground(x, y)).z)
        k += 1

R = Matrix.Rotation(math.radians(TURN), 4, 'Z')
for ob in [land, turf, goght, rim_cut] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('geghard')
