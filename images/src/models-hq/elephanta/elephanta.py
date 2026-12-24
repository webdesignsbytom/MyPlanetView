# The Elephanta Caves in the high-quality look (hq.py, parts.py), laid out in metres: the great cave
# temple of Elephanta Island cut into a low hill of weathered dark basalt, seen close. The rock's
# face, cut straight and bold, runs across the tile in two tiers, with its darker bedding joints, a
# few fissures, broken ledges and the ferns growing on them; under its carved overhanging lip the
# wide opening of the pillared hall. Everything is cut from the same basalt: the front row of pillars
# stands in the opening in the sun on a rock threshold, square pedestals, fluted shafts, squat
# ribbed cushion capitals under square abaci carrying the beam under the lip; behind them the rows go
# back into the hall over its paler worn floor. A short flight of steps between low walls climbs a
# grass bank to the forecourt; rounded fallen boulders at the face's foot. A few small trees on the
# rock's top behind and at its sides, a few monkeys, visitors.
# The ground is one piece with the base, cut straight at its edge.
# Run: blender -b --factory-startup -P elephanta.py -- elephanta-1024.png 1024 elephanta.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.088, origin=(0.0, 4.5))
S = PL.S
rng = random.Random(1987)

M['elGrass'] = material('elGrass', '#6f9e47', 0.95, vary='#7cab52', vary_scale=10, bump=0.3, bump_scale=200)
M['elForest'] = material('elForest', '#5a7f3c', 0.95, vary='#687a48', vary_scale=10, bump=0.5, bump_scale=200)
M['elRock'] = banded(material('elRock', '#4b4743', 0.9, vary='#5c5650', vary_scale=24, bump=0.8, bump_scale=120), 'Z', 3.6, 0.5)
M['elFace'] = banded(material('elFace', '#524d47', 0.9, vary='#635c54', vary_scale=24, bump=0.8, bump_scale=140), 'Z', 3.6, 0.5)
M['elCourt'] = material('elCourt', '#958c7e', 0.9, vary='#877e71', vary_scale=30, bump=0.4, bump_scale=160)
M['elFloor'] = material('elFloor', '#958d81', 0.9, vary='#877f74', vary_scale=40, bump=0.4, bump_scale=160, emission=('#f3e6cf', 0.06))
M['elPillar'] = material('elPillar', '#6e675f', 0.9, vary='#7c746a', vary_scale=24, bump=0.8, bump_scale=140, emission=('#f3e6cf', 0.03))
M['elInner'] = material('elInner', '#857e74', 0.9, vary='#90897e', vary_scale=40, bump=0.3, bump_scale=200, emission=('#f3e6cf', 0.25))
M['elJoint'] = material('elJoint', '#423d38', 0.95, vary='#4a4540', vary_scale=24, bump=0.6, bump_scale=140)
M['elStep'] = material('elStep', '#a39b8e', 0.9, vary='#968e82', vary_scale=40, bump=0.3, bump_scale=200)
M['elLeaf'] = material('elLeaf', '#3f7a32', 0.85, vary='#4c8a3a', vary_scale=12, bump=0.5, bump_scale=120)
M['elFern'] = material('elFern', '#5b8f3a', 0.85, vary='#6a9c44', vary_scale=12, bump=0.5, bump_scale=120)
M['elMonkey'] = material('elMonkey', '#8c7a62', 0.9)

FZ = 2.0                                            # the forecourt and the hall's floor
HX, HY1 = 8.5, 10.5                                 # the hall: half its width, its back wall
HALL_H, TIER, ROCK = 6.5, 9.8, 12.5                 # the hall's height, the face's set-back ledge, the rock's height (all above the floor)
FACE_X = 15.0                                       # the face's ends
JUMP = 0.3                                          # where the ground steps up to the rock, inside the face


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def base(X, Y):
    if abs(X) < 2.9 and Y < -6.2:                   # the notch the steps climb through
        return 0.0
    edge = -8.2 + 0.01 * X * X + 0.3 * math.sin(X / 1.7)
    return FZ * sst(0.0, 1.0, (Y - edge) / 2.2)


def hill(X, Y):
    rough = 0.45 * math.sin(X / 2.1) * math.cos(Y / 2.6) + 0.3 * math.sin(X / 1.3 + 0.7)
    return (ROCK + rough) * (1.0 - sst(10.5, FACE_X, abs(X))) * (1.0 - sst(12.0, 19.0, Y)) * (1.0 - 0.4 * sst(2.0, 14.0, Y))


def in_hall(X, Y):
    return abs(X) < HX and -0.4 < Y < HY1


def ground(X, Y):
    if in_hall(X, Y) or Y < JUMP:
        return base(X, Y)
    return base(X, Y) + hill(X, Y)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if in_hall(X, Y):
        return 2
    if Y < JUMP and base(X, Y) < FZ - 0.05:
        return 0
    if nz < 0.8:
        return 1
    if hill(X, Y) > 1.0 and Y > JUMP:
        return 3
    if Y < 0.6 and abs(X) < FACE_X + 0.5:
        return 4
    return 0


land = ground_tile(lambda x, y: ground(*plan_of(x, y)) * S, [M['elGrass'], M['elRock'], M['elFloor'], M['elForest'], M['elCourt']], pick, rings=340, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def face_top(x):
    return FZ + hill(x, JUMP) - 0.05


# ------------------------------------------------------------------ the face: a lower slab, a set-back upper slab, the jambs, the hall's walls and ceiling
for x0, x1, z0 in ((-FACE_X, -HX - 0.4, FZ - 0.3), (-HX - 0.4, HX + 0.4, FZ + HALL_H), (HX + 0.4, FACE_X, FZ - 0.3)):
    xs = [x0 + (x1 - x0) * k / 40 for k in range(41)]
    K.prism_y('face', -0.4, 0.4, [(x1, z0), (x0, z0)] + [(x, min(FZ + TIER, face_top(x))) for x in xs])
UPPER = [-FACE_X + 0.25 * k for k in range(int(8 * FACE_X) + 1)]
UPPER = [x for x in UPPER if face_top(x) > FZ + TIER + 0.3]
K.prism_y('face', 0.0, 1.0, [(UPPER[-1], FZ + TIER - 0.3), (UPPER[0], FZ + TIER - 0.3)] + [(x, face_top(x)) for x in UPPER])
for sx in (-1.0, 1.0):
    K.box('face', sx * (HX - 0.4), -0.4, sx * (HX + 0.4), 0.6, FZ - 0.3, FZ + HALL_H)        # the jambs
    K.box('inner', sx * (HX - 0.4), 0.6, sx * (HX + 0.4), HY1 + 0.4, FZ - 0.3, FZ + HALL_H)
K.box('inner', -HX - 0.4, HY1 - 0.4, HX + 0.4, HY1 + 0.4, FZ - 0.3, FZ + HALL_H)
K.box('inner', -HX, -0.4, HX, HY1, FZ + HALL_H - 0.4, FZ + HALL_H)                         # the ceiling
K.box('face', -HX - 0.4, -2.2, HX + 0.4, -0.4, FZ - 0.3, FZ + 0.15)                       # the threshold
K.box('floor', -HX, -0.4, HX, HY1, FZ - 0.3, FZ + 0.15)                                    # the hall's floor
roof = bmesh.new()                                                                          # the hill's own surface over the hall
RV = [[roof.verts.new(PL.p(-HX + 2 * HX * i / 32, JUMP + (HY1 - JUMP) * j / 24, FZ + hill(-HX + 2 * HX * i / 32, JUMP + (HY1 - JUMP) * j / 24)))
       for j in range(25)] for i in range(33)]
for i in range(32):
    for j in range(24):
        roof.faces.new((RV[i][j], RV[i + 1][j], RV[i + 1][j + 1], RV[i][j + 1]))
finish('hallRoof', roof, M['elForest'], smooth_all=True)

# the carved lip over the opening, stepping out in three courses
for y0, z0, z1, over in ((-1.55, 0.0, 0.3, 0.6), (-1.8, 0.3, 0.7, 0.8), (-2.1, 0.7, 1.0, 1.0)):
    K.box('face', -HX - over, y0, HX + over, -0.3, FZ + HALL_H + z0, FZ + HALL_H + z1)
# broken ledges of the basalt's beds, on both slabs: chunks of uneven depth and thickness, a few missing
for yb, yf, z, spans in ((-0.3, -1.0, FZ + 3.6, ((-13.2, -9.4), (9.6, 12.6))), (-0.3, -0.9, FZ + 6.2, ((-12.0, -9.2), (9.2, 11.8))),
                         (0.1, -0.55, FZ + 11.3, ((-10.2, -4.8), (-3.4, 2.6), (4.0, 10.2)))):
    for x0, x1 in spans:
        x = x0
        while x < x1 - 0.3:
            xe = min(x + rng.uniform(1.2, 2.4), x1)
            if rng.random() > 0.1:
                front = [(x + (xe - x) * t, yf + 0.35 * (1.0 - math.sin(math.pi * t)) + rng.uniform(-0.08, 0.08)) for t in (0.08, 0.3, 0.5, 0.7, 0.92)]
                K.solid('face', [(x, yb)] + front + [(xe, yb)], z - rng.uniform(0.0, 0.06), z + rng.uniform(0.14, 0.26))
            x = xe + rng.uniform(0.0, 0.25)


def joint(y, x0, x1, z):
    """A bedding joint: a thin uneven band a little darker than the rock, drawn on the face."""
    us = [x0 + (x1 - x0) * k / 12 for k in range(13)]
    top = [(u, z + 0.05 + rng.uniform(-0.05, 0.05)) for u in us]
    low = [(u, z - 0.05 + rng.uniform(-0.04, 0.03)) for u in reversed(us)]
    K.relief('joint', 0.0, y, 0.0, -1.0, -0.05, 0.02, top + low)


def fissure(y, x, z0, z1, lean):
    """An irregular fissure, wider in its middle and closing at both ends."""
    ts = [k / 10 for k in range(11)]
    mid = [(x + lean * t + 0.12 * math.sin(5.0 * t + x), z0 + (z1 - z0) * t) for t in ts]
    w = [0.03 + 0.11 * math.sin(math.pi * t) for t in ts]
    K.relief('joint', 0.0, y, 0.0, -1.0, -0.05, 0.02, [(u - wk, z) for (u, z), wk in zip(mid, w)] + [(u + wk, z) for (u, z), wk in reversed(list(zip(mid, w)))])


for y, z, spans in ((-0.4, FZ + 1.8, ((-14.0, -11.6), (-11.0, -9.0), (9.0, 11.8), (12.3, 14.0))), (-0.4, FZ + 5.0, ((-12.6, -9.0), (9.0, 10.6), (11.2, 12.4))),
                    (-0.4, FZ + 8.55, ((-9.4, -3.6), (-2.8, 4.2), (5.0, 9.4))), (0.0, FZ + 10.5, ((-9.8, -6.0), (-5.2, 1.0), (1.8, 9.9)))):
    for x0, x1 in spans:
        joint(y, x0, x1, z)
for y, x, z0, z1, lean in ((-0.4, -11.3, FZ + 0.3, FZ + 3.4, 0.3), (-0.4, 11.0, FZ + 3.9, FZ + 6.0, -0.25), (-0.4, -4.6, FZ + 7.55, FZ + 9.6, 0.2),
                           (0.0, 3.0, FZ + 9.9, FZ + 11.2, -0.2), (0.0, -6.6, FZ + 10.8, FZ + 11.25, 0.1)):
    fissure(y, x, z0, z1, lean)
FERNS = []
for x, y, z, n in ((-12.2, -0.6, FZ + 3.9, 4), (10.9, -0.6, FZ + 3.9, 3), (-9.9, -0.55, FZ + 6.5, 3), (10.4, -0.55, FZ + 6.5, 4), (-7.2, -0.15, FZ + TIER, 4),
                   (2.6, -0.15, FZ + TIER, 3), (-1.0, -0.3, FZ + 11.6, 3), (7.6, -0.3, FZ + 11.6, 4), (-11.0, -0.6, FZ + 1.0, 3), (11.4, -0.6, FZ + 1.8, 3),
                   (-5.1, -0.55, FZ + 9.2, 2), (3.4, -0.55, FZ + 9.4, 2)):
    for j in range(n):                                                                      # a tuft in each fissure and on the ledges
        FERNS.append((PL.p(x + rng.uniform(-0.5, 0.5), y + rng.uniform(-0.1, 0.1), z + rng.uniform(0.05, 0.35)), rng.uniform(0.22, 0.45) * S, 0.7))
x = -13.2
while x < 13.2:                                                                             # scrub along the face's top edge, in clumps
    for j in range(3):
        u = x + rng.uniform(-0.6, 0.6)
        FERNS.append((PL.p(u, rng.uniform(0.5, 1.4), face_top(u) + rng.uniform(0.0, 0.3)), rng.uniform(0.35, 0.85) * S, 0.75))
    x += rng.uniform(1.4, 2.8)
blob_cloud('ferns', M['elFern'], FERNS, subdivisions=2)

# ------------------------------------------------------------------ the pillars, the front row standing in the opening


def pillar(x, y):
    K.box('pillar', x - 0.6, y - 0.6, x + 0.6, y + 0.6, FZ, FZ + 1.6)
    K.box('pillar', x - 0.68, y - 0.68, x + 0.68, y + 0.68, FZ + 1.45, FZ + 1.65)
    K.solid('pillar', [(x + (0.42 - 0.06 * (j % 2)) * math.cos(math.pi * j / 16), y + (0.42 - 0.06 * (j % 2)) * math.sin(math.pi * j / 16)) for j in range(32)],
            FZ + 1.65, FZ + 4.15)
    rings = []                                                                              # the cushion: a squat ribbed melon
    for z, r, rib in ((4.1, 0.42, 0.02), (4.2, 0.64, 0.06), (4.38, 0.8, 0.08), (4.58, 0.79, 0.08), (4.76, 0.6, 0.05), (4.86, 0.44, 0.02)):
        rings.append([PL.p(x + r * (1.0 + rib * math.cos(16 * math.pi * j / 24)) * math.cos(math.pi * j / 24),
                           y + r * (1.0 + rib * math.cos(16 * math.pi * j / 24)) * math.sin(math.pi * j / 24), FZ + z) for j in range(48)])
    loft(f'cushion{x}_{y}', M['elPillar'], rings, smooth=True)
    K.box('pillar', x - 0.4, y - 0.4, x + 0.4, y + 0.4, FZ + 4.85, FZ + 5.02)
    K.box('pillar', x - 0.84, y - 0.84, x + 0.84, y + 0.84, FZ + 5.02, FZ + 5.55)


for y in (-1.0, 3.6, 7.8):
    for x in (-6.2, -2.1, 2.1, 6.2):
        pillar(x, y)
    K.box('pillar', -HX, y - 0.42, HX, y + 0.42, FZ + 5.55, FZ + HALL_H - 0.25)
K.box('face', -HX - 0.4, -1.42, HX + 0.4, -0.3, FZ + HALL_H - 0.3, FZ + HALL_H)              # the front beam under the lip
for y in (3.6, 7.8):
    for sx in (-1.0, 1.0):                                                                    # the pilasters on the side walls
        K.box('pillar', sx * HX, y - 0.55, sx * (HX - 0.5), y + 0.55, FZ, FZ + HALL_H - 0.4)

# ------------------------------------------------------------------ the steps up to the forecourt, with their low walls, and fallen blocks at the face's foot
for k in range(6):
    y0 = -11.3 + 0.85 * k
    K.box('step', -2.5, y0, 2.5, y0 + 0.9, FZ * k / 6.0 - 0.5, FZ * (k + 1) / 6.0)
for sx in (-1.0, 1.0):
    K.prism_x('step', sx * 2.5, sx * 3.0, [(-11.6, -0.4), (-6.2, FZ - 0.4), (-6.2, FZ + 0.55), (-11.6, 0.55)])
for k, (x, y, r, squat) in enumerate(((-12.3, -1.9, 1.0, 0.7), (-11.0, -2.9, 0.6, 0.8), (12.6, -1.6, 1.1, 0.7), (11.5, -3.3, 0.55, 0.8))):
    rock = bmesh.new()                                                                      # a rounded boulder, its surface gently lumpy
    bmesh.ops.create_icosphere(rock, subdivisions=3, radius=1.0)
    for v in rock.verts:
        n = v.co.normalized()
        f = r * (1.0 + 0.12 * math.sin(3.1 * n.x + k) * math.cos(2.7 * n.y + 2 * k) + 0.06 * math.sin(5.3 * n.z + 3 * k))
        v.co = PL.p(x + f * n.x, y + f * n.y, FZ + 0.25 * r + f * squat * n.z)
    finish(f'boulder{k}', rock, M['elRock'], smooth_all=True)

# ------------------------------------------------------------------ a few small trees on the rock behind and at its sides, monkeys, visitors
CROWNS = []
for k, (x, y, h, r) in enumerate(((-12.5, 9.0, 4.0, 1.7), (12.5, 9.0, 4.2, 1.8), (-5.0, 11.5, 3.8, 1.7), (5.5, 12.0, 3.8, 1.7))):
    z = base(x, y) + hill(x, y)
    cylinder(f'trunk{k}', M['trunk'], 0.18 * S, (h - 1.0) * S, PL.p(x, y, z - 0.2), segs=10, r2=0.12 * S)
    CROWNS.append((PL.p(x, y, z + h), r * S, 0.8))
    for j in range(4):
        b = 2 * math.pi * j / 4 + k
        CROWNS.append((PL.p(x + 0.8 * math.cos(b), y + 0.8 * math.sin(b), z + h - 0.5 + 0.3 * (j % 2)), r * 0.7 * S, 0.8))
blob_cloud('trees', M['elLeaf'], CROWNS, subdivisions=3)


def step_top(y):
    return FZ * (int((y + 11.3) / 0.85) + 1) / 6.0


for k, (x, y, z, a) in enumerate(((2.75, -9.0, 0.55 + FZ * 2.6 / 5.4, 0.3), (-5.5, -4.0, FZ, 2.6), (-4.0, -0.2, FZ + TIER, 1.2))):
    c, s = math.cos(a), math.sin(a)
    K.blob('monkey', x, y, z + 0.3, 0.27, 0.9)
    K.blob('monkey', x + 0.27 * c, y + 0.27 * s, z + 0.62, 0.17, 1.0)
    bar(f'monkeyTail{k}', M['elMonkey'], PL.p(x - 0.22 * c, y - 0.22 * s, z + 0.25), PL.p(x - 0.6 * c, y - 0.6 * s, z + 0.65), 0.05 * S)
SPOTS = [(-0.8, -9.8, step_top(-9.8)), (1.2, -7.6, step_top(-7.6)), (-4.2, -4.0, FZ), (4.6, -3.4, FZ), (-0.2, -3.0, FZ), (3.9, 1.8, FZ + 0.15)]
K.people(SPOTS, PL.people_scale(), seed=1987)
K.build({'face': M['elFace'], 'inner': M['elInner'], 'floor': M['elFloor'], 'pillar': M['elPillar'], 'step': M['elStep'],
         'joint': M['elJoint'], 'monkey': M['elMonkey']})

# turned a little so the cave's opening faces the camera
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('elephanta')
