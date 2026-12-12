# Sukhothai's Wat Mahathat in the high-quality look (hq.py), laid out in metres: the great lotus-bud chedi on its
# three-tiered laterite base, the frieze of niches round its plinth, its cell with a niche on each face, the
# receding tiers and the bud on top with its spire; the eight smaller towers round it, Khmer prangs in brick at the
# corners and Sri Lankan bells between; in front the ruined assembly hall, its brick platform and rows of laterite
# columns standing to different heights, with the great seated Buddha on his lotus pedestal at its far end; a
# smaller ruined hall with its own Buddha, small chedis, a lotus pond, the park's mown lawns and paths, the
# enclosure's laterite wall, big old trees and visitors with a monk.
# Sourced stand-in: both Buddhas are a CC0 scan of a seated Burmese Buddha (_sources/artsmia-buddha/), in weathered
# stucco; no open scan of Sukhothai's own was found.
# Run: blender -b --factory-startup -P sukhothai.py -- sukhothai-1024.png 1024 sukhothai.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import TURF

setup()
rng = random.Random(4117)
S = 0.03                # metres to the tile's units
TURN = -20.0
BUDDHA_TURN = 0.0       # turns the scan to face down the hall (-y)
PS = 1.7 * S / 0.077    # a person's scale

M['laterite'] = banded(material('laterite', '#8a614b', 0.95, vary='#6b4a3a', vary_scale=40, bump=0.5, bump_scale=500), 'Z', 0.314 / (0.5 * S), strength=0.6)
M['sukBrick'] = ashlar('sukBrick', '#b36a4a', '#86624f', '#9e5a3f', 0.45, 0.14, S, rough=0.9)
M['stuccoOld'] = material('stuccoOld', '#bfb8a8', 0.85, vary='#7f7a71', vary_scale=12, bump=0.15, bump_scale=260)
M['buddhaStucco'] = material('buddhaStucco', '#c9c3b6', 0.8, vary='#918c81', vary_scale=22, bump=0.12, bump_scale=220)
M['recessS'] = material('sukRecess', '#3d332c', 0.9)
M['walk'] = ashlar('sukWalk', '#c5a582', '#9a7d62', '#b4936f', 1.2, 0.6, S, rough=0.9)
M['pondWater'] = material('lotusPond', '#3f6f63', 0.25, vary='#4b7d6c', vary_scale=6, coat=0.3)
M['lotusPad'] = material('lotusPad', '#4a8f3d', 0.55, vary='#5ca34a', vary_scale=40)
M['lotusPink'] = material('lotusPink', '#ee8db6', 0.6, vary='#f6b3cf', vary_scale=60)
M['saffron'] = material('saffron', '#e0822a', 0.7)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


LAWN = 1.0              # the lawns' height over the base's turf: the pond sinks below it


def P(x, y, z=0.0):
    """A point in metres, z over the lawn."""
    return Vector((x * S, y * S, G + (LAWN + z) * S))


def boxm(name, mat, x0, x1, y0, y1, z0, z1):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=0)


# ------------------------------------------------------------------ the park's lawn, the lotus pond sunk into it, the walks
PC, PA, PB = (-29.0, -22.0), 13.0, 8.5
WATER = -0.5            # the pond's surface, under the lawn


def pond_e(X, Y):
    return math.hypot((X - PC[0]) / PA, (Y - PC[1]) / PB)


def ground(X, Y):
    g = LAWN * (1.0 - smooth((1.05 - pond_e(X, Y)) / 0.5))
    return g * smooth((PLINTH_R * 0.985 - math.hypot(X * S, Y * S)) / 0.1)


def on_path(X, Y):
    """The hall's walk out to the front and the park's walk across it, both to the base's edge."""
    return (abs(X) < 2.2 and Y < -40.3) or -47.2 < Y < -43.8


land = terrain('park', lambda x, y: ground(x / S, y / S) * S + 0.0006, [M['lawn'], M['walk']],
               lambda z, nz, x, y: 1 if on_path(x / S, y / S) else 0, rings=220, segs=900)
bpy.data.objects.remove(bpy.data.objects['turf'], do_unlink=True)
turf = lathe('turf', M['lawn'], [(PLINTH_R, 0), (PLINTH_R, TURF - 0.012), (PLINTH_R - 0.003, TURF - 0.005), (PLINTH_R - 0.01, TURF - 0.001), (0.0, TURF)],
             (0, 0, G - TURF), segs=720)
turf.data.materials.append(M['walk'])
for poly in turf.data.polygons:
    pts = [turf.data.vertices[i].co for i in poly.vertices]
    rim = [q for q in pts if math.hypot(q.x, q.y) > PLINTH_R - 0.02] or pts
    mx, my = sum(q.x for q in rim) / len(rim), sum(q.y for q in rim) / len(rim)
    poly.material_index = 1 if on_path(mx / S, my / S) else 0
BEFORE = set(bpy.data.objects)

slab('pond', M['pondWater'], [((PC[0] + 0.95 * PA * math.cos(t)) * S, (PC[1] + 0.95 * PB * math.sin(t)) * S) for t in (2 * math.pi * k / 72 for k in range(72))], G, P(0, 0, WATER).z, margin=0.02)
bm = bmesh.new()
pads = 0
while pads < 70:
    t, e = rng.uniform(0, 2 * math.pi), math.sqrt(rng.random()) * 0.72
    x, y = PC[0] + e * PA * math.cos(t), PC[1] + e * PB * math.sin(t)
    r = rng.uniform(0.5, 1.1)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=18, radius1=r * S, radius2=r * S, depth=0.05 * S, matrix=Matrix.Translation(P(x, y, WATER + 0.03 + pads * 0.004)))
    pads += 1
    if pads % 5 == 0:
        lathe(f'lotus{pads}', M['lotusPink'], [(0.04 * S, 0), (0.22 * S, 0.12 * S), (0.3 * S, 0.3 * S), (0.14 * S, 0.46 * S), (0.0, 0.52 * S)], P(x + 0.2, y, WATER + 0.25), segs=10, smooth=True)
        bar(f'lotusStem{pads}', M['lotusPad'], P(x + 0.2, y, WATER), P(x + 0.2, y, WATER + 0.3), 0.05 * S)
finish('lotusPads', bm, M['lotusPad'], smooth_sides=False)

# the enclosure's laterite wall behind the chedi, edge to edge, its foot down to the base's rim
slab('enclosure', M['laterite'], [(-60.0 * S, 40.5 * S), (60.0 * S, 40.5 * S), (60.0 * S, 41.5 * S), (-60.0 * S, 41.5 * S)], G - 0.004, P(0, 0, 1.4).z, margin=0.008)
slab('enclosureCap', M['laterite'], [(-60.0 * S, 40.3 * S), (60.0 * S, 40.3 * S), (60.0 * S, 41.7 * S), (-60.0 * S, 41.7 * S)], P(0, 0, 1.4).z, P(0, 0, 1.7).z, margin=0.008)


# ------------------------------------------------------------------ towers on the Thai indented-square plan
def redent_plan(steps=2, d=0.12):
    """A square of half-width 1 with each corner stepped in `steps` times by `d`, anticlockwise."""
    quarter = [(1.0, 1.0 - steps * d)]
    for i in range(1, steps + 1):
        quarter += [(1.0 - i * d, 1.0 - (steps - i + 1) * d), (1.0 - i * d, 1.0 - (steps - i) * d)]
    plan = []
    for k in range(4):
        c, s = math.cos(k * math.pi / 2), math.sin(k * math.pi / 2)
        plan += [(c * x - s * y, s * x + c * y) for x, y in quarter]
    return plan


def tower(name, mat, cx, cy, profile, steps=2, d=0.12):
    """A solid on the indented plan through (z, half-width) metres from the foot up; a last half-width of 0
    ends it in a point. Smooth up its curves, sharp at its corners and steps."""
    plan = redent_plan(steps, d)
    n = len(plan)
    body = profile[:-1] if profile[-1][1] == 0 else profile
    bm = bmesh.new()
    rings = [[bm.verts.new(P(cx + x * w, cy + y * w, z)) for x, y in plan] for z, w in body]
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    if profile[-1][1] == 0:
        apex = bm.verts.new(P(cx, cy, profile[-1][0]))
        for k in range(n):
            bm.faces.new((rings[-1][k], rings[-1][(k + 1) % n], apex))
    else:
        bm.faces.new(rings[-1])
    ob = finish(name, bm, mat, smooth_all=True)
    mod = ob.modifiers.new('split', 'EDGE_SPLIT')
    mod.split_angle = math.radians(35)
    return ob


def niches(name, cx, cy, hw, specs, frame):
    """Arched niches on the four faces of a square of half-width hw: specs of (offset along the face, z, w, h, shape)."""
    out = []
    for nx, ny in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        for u, z, w, h, shape in specs:
            out.append(((cx + nx * hw - ny * u) * S, (cy + ny * hw + nx * u) * S, G + (LAWN + z) * S, w * S, h * S, (nx, ny), shape))
    glazed(name, out, frame, glass=M['recessS'], depth=0.3 * S, bars=False)


def moulding(name, mat, cx, cy, z, hx, hy, profile):
    """A square-cornered moulding (a pedestal's lotus band): profile of (share of the half-widths, metres up)."""
    m = Matrix.Translation(P(cx, cy, z)) @ Matrix.Diagonal((hx * S, hy * S, S, 1.0)) @ Matrix.Rotation(math.pi / 4, 4, 'Z')
    return lathe(name, mat, [(k * math.sqrt(2), dz) for k, dz in profile], (0, 0, 0), segs=4, matrix=m)


def spire(name, cx, cy, z0, k, mat):
    prof = [(0.42, 0), (0.42, 0.35), (0.3, 0.35), (0.34, 0.6), (0.26, 0.6), (0.28, 0.85), (0.2, 0.85), (0.13, 2.6), (0.06, 3.6), (0.0, 3.9)]
    lathe(name, mat, [(r * k * S, z * k * S) for r, z in prof], P(cx, cy, z0), segs=16)


def prang(name, cx, cy, k, mat):
    """A Khmer-style corner tower: a moulded foot, the cell with a door on each face, the corn-cob top."""
    prof = [(-0.2, 3.1 * k), (0.9 * k, 3.1 * k), (0.9 * k, 2.7 * k), (1.3 * k, 2.3 * k), (6.2 * k, 2.3 * k), (6.2 * k, 2.65 * k), (6.7 * k, 2.65 * k), (6.7 * k, 2.2 * k)]
    z, w = 6.7 * k, 2.2 * k
    for j in range(6):
        prof += [(z + 0.95 * k, w * 0.97), (z + 0.95 * k, w * 0.86)]
        z, w = z + 0.95 * k, w * 0.86
    prof += [(z + 1.6 * k, w * 0.35), (z + 2.3 * k, 0.0)]
    tower(name, mat, cx, cy, prof, steps=2, d=0.14)
    niches(name + 'Doors', cx, cy, 2.3 * k, [(0.0, 1.6 * k, 1.1 * k, 3.4 * k, 'pointed')], M['stuccoOld'])


def bell(name, cx, cy, k, mat):
    """A Sri Lankan bell chedi: a square laterite foot, round mouldings, the bell, the box above it and the spire."""
    boxm(name + 'Foot', M['laterite'], cx - 3.3 * k, cx + 3.3 * k, cy - 3.3 * k, cy + 3.3 * k, -0.2, 0.9 * k)
    boxm(name + 'Foot2', M['laterite'], cx - 2.9 * k, cx + 2.9 * k, cy - 2.9 * k, cy + 2.9 * k, 0.9 * k, 1.5 * k)
    ring = [(2.6, 0), (2.6, 0.35), (2.3, 0.35), (2.3, 0.7), (2.5, 0.7), (2.5, 1.0), (2.15, 1.0), (2.15, 1.25), (2.35, 1.25), (2.35, 1.45)]
    lathe(name + 'Rings', mat, [(r * k * S, z * k * S) for r, z in ring], P(cx, cy, 1.5 * k), segs=40)
    dome = [(2.35, 0), (2.45, 0.8), (2.3, 1.9), (1.9, 2.8), (1.3, 3.4), (0.85, 3.6), (0.0, 3.65)]
    lathe(name, mat, [(r * k * S, z * k * S) for r, z in dome], P(cx, cy, 2.95 * k), segs=40, smooth=True)
    boxm(name + 'Box', mat, cx - 1.0 * k, cx + 1.0 * k, cy - 1.0 * k, cy + 1.0 * k, 6.3 * k, 7.3 * k)
    boxm(name + 'BoxCap', mat, cx - 1.2 * k, cx + 1.2 * k, cy - 1.2 * k, cy + 1.2 * k, 7.3 * k, 7.55 * k)
    spire(name + 'Spire', cx, cy, 7.55 * k, k * 1.1, mat)


BUD = [(15.4, 5.6), (16.0, 5.6), (16.0, 4.9), (16.9, 4.9), (16.9, 4.3), (17.8, 4.3), (17.8, 3.7), (18.6, 3.7), (18.6, 2.7), (19.4, 2.5),
       (20.2, 3.2), (21.4, 3.5), (23.0, 3.35), (24.8, 2.9), (26.6, 2.2), (28.4, 1.4), (29.9, 0.7), (31.0, 0.25), (31.6, 0.0)]


def lotus_bud(name, cx, cy, k, mat, base_mat):
    """A smaller lotus-bud chedi: a square foot, the plinth and cell, and the bud as the great one's."""
    boxm(name + 'Foot', base_mat, cx - 3.6 * k, cx + 3.6 * k, cy - 3.6 * k, cy + 3.6 * k, -0.2, 1.4 * k)
    tower(name + 'Cell', mat, cx, cy, [(1.4 * k, 3.0 * k), (2.0 * k, 3.0 * k), (2.0 * k, 2.6 * k), (8.0 * k, 2.6 * k), (8.0 * k, 3.0 * k), (8.6 * k, 3.0 * k)])
    tower(name, mat, cx, cy, [(8.6 * k + (z - 15.4) * k * 0.62, w * k * 0.62) for z, w in BUD])
    niches(name + 'Niche', cx, cy, 2.6 * k, [(0.0, 3.0 * k, 1.4 * k, 3.6 * k, 'pointed')], M['stuccoOld'])


# ------------------------------------------------------------------ the great lotus-bud chedi
CX, CY = 0.0, 14.0
for j, (hw, z0, z1) in enumerate(((13.0, -0.3, 1.5), (11.3, 1.5, 3.0), (9.7, 3.0, 4.5))):
    boxm(f'chediTier{j}', M['laterite'], CX - hw, CX + hw, CY - hw, CY + hw, z0, z1)
    boxm(f'chediTierLip{j}', M['stuccoOld'], CX - hw - 0.25, CX + hw + 0.25, CY - hw - 0.25, CY + hw + 0.25, z1 - 0.3, z1 + 0.04)
for s in (-1, 1):
    for j in range(6):
        boxm(f'chediStair{s}{j}', M['laterite'], CX - 2.2, CX + 2.2, CY + s * (13.0 + 1.2) - 0.75 * s * j - 0.4, CY + s * (13.0 + 1.2) - 0.75 * s * j + 0.4, -0.3, 0.75 * (j + 1) + 0.08)
tower('chediPlinth', M['stuccoOld'], CX, CY, [(4.5, 8.4), (4.9, 8.4), (4.9, 8.0), (5.3, 7.7), (7.9, 7.7), (8.2, 8.0), (8.6, 8.0), (8.6, 7.4), (8.9, 7.4)])
niches('chediFrieze', CX, CY, 7.7, [(u, 5.6, 1.05, 1.9, 'round') for u in (-4.8, -3.2, -1.6, 0.0, 1.6, 3.2, 4.8)], M['stuccoOld'])
tower('chediCell', M['stuccoOld'], CX, CY, [(8.9, 5.7), (9.4, 5.7), (9.4, 5.3), (14.6, 5.3), (14.6, 5.7), (15.4, 5.7)])
niches('chediNiche', CX, CY, 5.3, [(0.0, 9.9, 2.4, 4.2, 'pointed')], M['stuccoOld'])
tower('chediBud', M['stuccoOld'], CX, CY, BUD)
spire('chediSpire', CX, CY, 30.9, 1.25, M['stuccoOld'])

# the eight towers round it: prangs at the corners, bells between
for sx in (-1, 1):
    for sy in (-1, 1):
        prang(f'prang{sx}{sy}', CX + sx * 17.5, CY + sy * 17.5, 1.0, M['sukBrick'])
for k, (x, y) in enumerate(((CX - 17.5, CY), (CX + 17.5, CY), (CX, CY + 17.5))):
    bell(f'bell{k}', x, y, 0.95, M['stuccoOld'])

# ------------------------------------------------------------------ the assembly hall: platform, columns, the Buddha
VX, VY0, VY1, VH = 10.0, -38.0, -4.0, 1.2
boxm('hallFoot', M['laterite'], -VX - 0.4, VX + 0.4, VY0 - 0.4, VY1 + 0.4, -0.3, 0.4)
boxm('hallPlatform', M['sukBrick'], -VX, VX, VY0, VY1, 0.4, VH - 0.25)
boxm('hallCoping', M['laterite'], -VX - 0.2, VX + 0.2, VY0 - 0.2, VY1 + 0.2, VH - 0.25, VH)
for k in range(5):
    boxm(f'hallStep{k}', M['laterite'], -3.6, 3.6, VY0 - 2.5 + k * 0.5, VY0, -0.2, (k + 1) * 0.24)
for s in (-1, 1):
    boxm(f'hallStepCheek{s}', M['sukBrick'], s * 3.6 - 0.45, s * 3.6 + 0.45, VY0 - 2.6, VY0, -0.2, VH + 0.3)
    for j, (y0, y1) in enumerate(((-37.4, -30.0), (-28.2, -20.6), (-18.8, -11.0))):
        boxm(f'hallWall{s}{j}', M['sukBrick'], s * (VX - 0.6) - 0.35, s * (VX - 0.6) + 0.35, y0, y1, VH, VH + rng.uniform(0.7, 1.4))
for j, (x0, x1, h) in enumerate(((-8.6, -4.6, 3.4), (-4.6, 4.6, 5.2), (4.6, 8.6, 2.8))):
    boxm(f'hallBackWall{j}', M['sukBrick'], x0, x1, VY1 - 0.9, VY1 - 0.1, VH, VH + h)

COLS = bmesh.new()
for x in (-8.0, -4.6, 4.6, 8.0):
    for j in range(8):
        y = -35.0 + j * 3.2
        if abs(x) < 5.0:
            h = rng.uniform(6.4, 7.8)
        else:
            h = rng.uniform(3.0, 6.0)
        if rng.random() < 0.16:
            h = rng.uniform(1.2, 2.6)
        bmesh.ops.create_cone(COLS, cap_ends=True, segments=8, radius1=0.5 * S, radius2=0.45 * S, depth=h * S, matrix=Matrix.Translation(P(x, y, VH + h / 2)))
finish('hallColumns', COLS, M['laterite'], smooth_sides=False)

# the pedestal: brick, a plastered waist, the lotus band, the seat
BY = -7.9
boxm('pedestal', M['sukBrick'], -4.6, 4.6, BY - 2.9, BY + 2.9, VH, VH + 0.9)
boxm('pedestalLip', M['stuccoOld'], -4.8, 4.8, BY - 3.1, BY + 3.1, VH + 0.9, VH + 1.15)
boxm('pedestalWaist', M['stuccoOld'], -4.0, 4.0, BY - 2.5, BY + 2.5, VH + 1.15, VH + 1.75)
moulding('pedestalLotus', M['stuccoOld'], 0.0, BY, VH + 1.75, 4.3, 2.8, [(0.9, 0), (1.0, 0.25), (1.06, 0.55), (0.98, 0.8), (0.94, 0.9)])
boxm('pedestalSeat', M['stuccoOld'], -4.3, 4.3, BY - 2.8, BY + 2.8, VH + 2.65, VH + 2.9)
src = import_model('artsmia-buddha', 'buddhaSource')
stand_sourced(src, cut=0.06, turn=BUDDHA_TURN, height=9.0 * S, z=0.0, mat=M['buddhaStucco'], report=False)
src.matrix_world = Matrix.Translation(P(0.0, BY, VH + 2.9))

# ------------------------------------------------------------------ the smaller ruined hall to the right, with its Buddha
boxm('hall2Foot', M['laterite'], 23.6, 36.4, -27.4, -8.6, -0.3, 0.3)
boxm('hall2Platform', M['sukBrick'], 24.0, 36.0, -27.0, -9.0, 0.3, 0.9)
COLS2 = bmesh.new()
for x in (27.0, 33.0):
    for j in range(5):
        h = rng.uniform(1.4, 4.6)
        bmesh.ops.create_cone(COLS2, cap_ends=True, segments=8, radius1=0.42 * S, radius2=0.38 * S, depth=h * S, matrix=Matrix.Translation(P(x, -24.5 + j * 2.6, 0.9 + h / 2)))
finish('hall2Columns', COLS2, M['laterite'], smooth_sides=False)
boxm('hall2Pedestal', M['sukBrick'], 28.0, 32.0, -12.6, -9.6, 0.9, 1.8)
boxm('hall2PedestalTop', M['stuccoOld'], 27.8, 32.2, -12.8, -9.4, 1.8, 2.05)
small = bpy.data.objects.new('buddhaSmall', src.data)
bpy.context.scene.collection.objects.link(small)
small.matrix_world = Matrix.Translation(P(30.0, -11.1, 2.05)) @ Matrix.Scale(0.4, 4)

# ------------------------------------------------------------------ small chedis and ruins round the park
bell('bellSmall', 30.0, -2.0, 0.55, M['stuccoOld'])
bell('bellLeft', -30.0, 2.0, 0.6, M['stuccoOld'])
lotus_bud('budRight', 26.0, 21.0, 0.45, M['stuccoOld'], M['laterite'])
prang('prangLeft', -27.0, 30.0, 0.55, M['sukBrick'])
boxm('ruinLeft', M['sukBrick'], -30.0, -26.0, 14.0, 18.0, -0.2, 1.1)
boxm('ruinLeftTop', M['sukBrick'], -29.4, -26.6, 14.6, 17.4, 1.1, 1.8)
for k, (x, y, h) in enumerate(((17.0, -34.0, 2.6), (-13.5, -38.5, 1.8), (40.0, -18.0, 3.2))):
    # a ruined chedi: its square foot and the broken stump of its bell
    boxm(f'ruinFoot{k}', M['laterite'], x - 2.4, x + 2.4, y - 2.4, y + 2.4, -0.2, 0.7)
    boxm(f'ruinFoot{k}b', M['sukBrick'], x - 1.9, x + 1.9, y - 1.9, y + 1.9, 0.7, 1.2)
    lathe(f'ruinStump{k}', M['sukBrick'], [(1.55 * S, 0), (1.6 * S, 0.5 * S), (1.45 * S, h * S), (1.1 * S, (h + 0.3) * S), (0.0, (h + 0.35) * S)], P(x, y, 1.2), segs=28)

# ------------------------------------------------------------------ old trees round the edge, people
for k, (x, y, h, r) in enumerate(((-40.0, 14.0, 13.0, 5.5), (41.0, 4.0, 12.0, 5.0), (35.0, 25.0, 12.0, 4.5), (24.0, -36.0, 10.0, 4.0), (-36.0, -6.0, 8.0, 3.2), (-13.0, -34.0, 6.0, 2.4))):
    tree(f'tree{k}', x * S, y * S, h * S, r * S, mat=('leaf', 'leafDark')[k % 2], z=P(x, y).z)

for k, (x, y, z, shirt) in enumerate(((1.2, -46.0, 0.08, 'saffron'), (-0.6, -42.4, 0.08, 'blue'), (12.0, -45.2, 0.08, 'red'), (-18.0, -45.8, 0.08, 'white'),
                                      (-1.8, -30.0, VH, 'yellow'), (2.4, -27.5, VH, 'red'), (0.8, -14.0, VH, 'white'), (-12.0, -1.0, 0.0, 'blue'))):
    person(f'p{k}', x * S, y * S, rng.random() * 6.28, shirt, scale=PS, z=P(x, y, z).z)

R = Matrix.Rotation(math.radians(TURN), 4, 'Z')
for ob in [land, turf] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('sukhothai')
