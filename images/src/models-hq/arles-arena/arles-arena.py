# The Arles Amphitheatre in the high-quality look (hq.py), laid out in metres (drawn a little smaller than
# it is, to fit): the Roman arena's two storeys of sixty arches in golden limestone, pilasters on the
# lower storey and half-columns on the upper, the cornices between them; the dark galleries behind the
# arches; three of the square towers the Middle Ages built on its top; the stepped seating falling to the
# sandy arena; the setts of the Rond-point des Arènes round it, the old town's houses at its back, and
# people.
# Run: blender -b --factory-startup -P arles-arena.py -- arles-arena-1024.png 1024 arles-arena.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(90)
S = 0.0182              # metres to the tile's units
M['arles'] = cavity(ashlar('arlesStone', '#dbc8a2', '#a8946f', '#cdb990', 1.3, 0.6, S, rough=0.82), 0.02, 0.35)
M['arlesDark'] = cavity(material('arlesStoneDark', '#bba985', 0.84, vary='#a8977a', vary_scale=24, bump=0.2, bump_scale=200), 0.02, 0.4)
M['gallery'] = material('arlesGallery', '#5d5244', 0.9, vary='#51473a', vary_scale=20)
M['seats'] = cavity(material('arlesSeats', '#c9b896', 0.85, vary='#b9a886', vary_scale=40, bump=0.2, bump_scale=200), 0.02, 0.5)
M['sandA'] = material('arlesSand', '#d6b07a', 0.95, vary='#c9a26d', vary_scale=20)
M['setts'] = cavity(ashlar('arlesSetts', '#8d8579', '#6c655b', '#968e82', 0.9, 0.5, S, rough=0.85), 0.02, 0.6)
M['tileA'] = banded(material('arlesTile', '#b9603e', 0.7, vary='#a65235', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 380.0, strength=0.3)
M['shutterBlue'] = material('arlesShutter', '#5f8aa0', 0.6)
HOUSES = [cavity(material(f'arlesHouse{k}', c, 0.8, vary=c, vary_scale=30, bump=0.05, bump_scale=200), 0.015, 0.5)
          for k, c in enumerate(('#e8d6b4', '#e2c08f', '#efe3cc', '#d9b48a', '#e9cfa3'))]
bpy.data.objects['turf'].data.materials[0] = M['setts']

Z0 = G + 0.004
AX, AY = 68.0, 54.0     # the outer ring's half-axes
H1, H2 = 10.6, 10.4     # its two storeys
NB = 60


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def ellipse(a, b, n=120):
    return [(a * math.cos(2 * math.pi * k / n), b * math.sin(2 * math.pi * k / n)) for k in range(n)]


def normal_at(t):
    nx, ny = math.cos(t) / AX, math.sin(t) / AY
    return math.atan2(ny, nx)


BEFORE = set(bpy.data.objects)
slab('rondPoint', M['setts'], [(-2.0, -2.0), (2.0, -2.0), (2.0, 2.0), (-2.0, 2.0)], Z0 - 0.003, Z0, margin=0.0)

# ------------------------------------------------------------------ the two storeys of arches, their piers, pilasters and half-columns
mat_ = Matrix.Translation((0, 0, Z0)) @ Matrix.Diagonal((S, S, S, 1.0))
PIL = bmesh.new()
for st, (z0, spring, top) in enumerate(((0.0, 6.4, H1), (H1, H1 + 6.2, H1 + H2))):
    for k in range(NB):
        t = 2 * math.pi * (k + 0.5) / NB                     # the piers stand between the arches
        x, y = AX * math.cos(t), AY * math.sin(t)
        a = normal_at(t)
        box(f'pier{st}_{k}', M['arles'], P(x * 0.982, y * 0.982, (z0 + spring) / 2), (2.2 * S, 2.6 * S, (spring - z0) * S), rot_z=a, bevel=0)
        # on the outer face: a pilaster below, a half-column above, up to the cornice
        c = P(x * 1.003, y * 1.003, 0)
        if st == 0:
            bmesh.ops.create_cube(PIL, size=1.0, matrix=Matrix.Translation(Vector((c.x, c.y, Z0 + (z0 + top - 1.3) / 2 * S))) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((0.8 * S, 1.1 * S, (top - 1.3 - z0) * S, 1)))
        else:
            bmesh.ops.create_cone(PIL, cap_ends=True, segments=10, radius1=0.55 * S, radius2=0.48 * S, depth=(top - 1.5 - z0 - 0.6) * S,
                                  matrix=Matrix.Translation(Vector((c.x, c.y, Z0 + (z0 + 0.6 + (top - 1.5 - z0 - 0.6) / 2) * S))))
            for zc, hh in ((z0 + 0.3, 0.6), (top - 1.5 - 0.25, 0.5)):
                bmesh.ops.create_cube(PIL, size=1.0, matrix=Matrix.Translation(Vector((c.x, c.y, Z0 + zc * S))) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((1.0 * S, 1.4 * S, hh * S, 1)))
    arcade_ring(f'ring{st}', M['arles'], AX, 2.6, spring, top - spring, NB, 2.05, sx=1.0, sy=AY / AX, matrix=mat_)
    # the impost band at the springing line
    rings = [[P(x * 1.004, y * 1.004, spring - 0.4).to_tuple() for x, y in ellipse(AX, AY)],
             [P(x * 1.004, y * 1.004, spring).to_tuple() for x, y in ellipse(AX, AY)],
             [P(x * 0.97, y * 0.97, spring).to_tuple() for x, y in ellipse(AX, AY)],
             [P(x * 0.97, y * 0.97, spring - 0.4).to_tuple() for x, y in ellipse(AX, AY)]]
    loft(f'impost{st}', M['arlesDark'], rings, cap=False, smooth=False)
finish('pilasters', PIL, M['arles'], smooth_sides=False)
for k, (z0, z1, out) in enumerate(((H1 - 1.3, H1 - 0.2, 1.018), (H1 + H2 - 1.5, H1 + H2 + 0.25, 1.022))):     # the cornices
    rings = [[P(x * 1.002, y * 1.002, z0).to_tuple() for x, y in ellipse(AX, AY)],
             [P(x * out, y * out, z0 + 0.5).to_tuple() for x, y in ellipse(AX, AY)],
             [P(x * out, y * out, z1).to_tuple() for x, y in ellipse(AX, AY)],
             [P(x * 0.955, y * 0.955, z1).to_tuple() for x, y in ellipse(AX, AY)],
             [P(x * 0.955, y * 0.955, z0).to_tuple() for x, y in ellipse(AX, AY)]]
    loft(f'cornice{k}', M['arlesDark'], rings, cap=False, smooth=False)
# the galleries behind the arches: their dark inner wall, their floors
for k, (z0, z1) in enumerate(((0.0, H1 + H2 - 1.0),)):
    rings = [[P(x * 0.9, y * 0.9, z).to_tuple() for x, y in ellipse(AX, AY)] for z in (z0, z1)]
    loft('galleryWall', M['gallery'], rings, cap=False, smooth=False)
rings = [[P(x * f, y * f, z).to_tuple() for x, y in ellipse(AX, AY)] for f, z in ((0.985, H1 - 0.6), (0.985, H1 - 0.25), (0.895, H1 - 0.25), (0.895, H1 - 0.6))]
loft('galleryFloor', M['arlesDark'], rings, cap=False, smooth=False)
rings = [[P(x * f, y * f, z).to_tuple() for x, y in ellipse(AX, AY)] for f, z in ((0.96, H1 + H2 - 1.6), (0.96, H1 + H2 - 0.45), (0.885, H1 + H2 - 0.45), (0.885, H1 + H2 - 1.6))]
loft('topWalk', M['arlesDark'], rings, cap=False, smooth=False)        # the walk along the top, over the galleries

# ------------------------------------------------------------------ the towers the Middle Ages put on it
for j, ang in enumerate((205.0, 262.0, 330.0)):
    t = math.radians(ang)
    x, y = AX * 0.93 * math.cos(t), AY * 0.93 * math.sin(t)
    a = normal_at(t)
    box(f'tower{j}', M['arles'], P(x, y, H1 + H2 + 6.0), (8.5 * S, 8.5 * S, 14.0 * S), rot_z=a, bevel=0.0004)
    box(f'towerCornice{j}', M['arlesDark'], P(x, y, H1 + H2 + 13.3), (9.3 * S, 9.3 * S, 0.6 * S), rot_z=a, bevel=0)
    MER = bmesh.new()
    for u in (-1, 1):
        for v in (-3.3, -1.1, 1.1, 3.3):
            for sw in (0, 1):
                off = Vector((u * 4.25, v, 0)) if sw == 0 else Vector((v, u * 4.25, 0))
                off.rotate(Matrix.Rotation(a, 3, 'Z'))
                c = P(x + off.x, y + off.y, H1 + H2 + 14.4)
                bmesh.ops.create_cube(MER, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((1.0 * S, 1.0 * S, 1.4 * S, 1)))
    finish(f'towerMerlons{j}', MER, M['arles'], smooth_sides=False)
    W = []
    for sgn in (1, -1):
        n = Vector((math.cos(a), math.sin(a), 0)) * sgn
        tg = Vector((-n.y, n.x, 0))
        for z in (H1 + H2 + 4.0, H1 + H2 + 9.0):
            c = P(x, y, 0) + n * 4.27 * S
            W.append((c.x, c.y, Z0 + z * S, 1.0 * S, 1.8 * S, (n.x, n.y), 'round'))
            c2 = P(x, y, 0) + tg * 4.27 * S
            W.append((c2.x, c2.y, Z0 + z * S, 1.0 * S, 1.8 * S, (tg.x, tg.y), 'round'))
    windows(f'towerSlits{j}', M['gallery'], W, depth=0.3 * S)

# ------------------------------------------------------------------ the seating falling to the arena's sand, the podium wall round it
rings = []
n_steps = 18
AI, BI = 34.0, 20.0                      # the arena's half-axes
for k in range(n_steps + 1):
    f = k / n_steps
    a, b = (AX * 0.9) - (AX * 0.9 - AI - 2.0) * f, (AY * 0.9) - (AY * 0.9 - BI - 2.0) * f
    z = (H1 + H2 - 1.0) - (H1 + H2 - 1.0 - 4.0) * f
    rings.append([P(x, y, z).to_tuple() for x, y in ellipse(a, b)])
    if k < n_steps:
        z2 = (H1 + H2 - 1.0) - (H1 + H2 - 1.0 - 4.0) * (k + 1) / n_steps
        rings.append([P(x, y, z2).to_tuple() for x, y in ellipse(a, b)])
loft('cavea', M['seats'], rings, cap=False, smooth=False)
rings = [[P(x, y, z).to_tuple() for x, y in ellipse(AI + 2.0, BI + 2.0)] for z in (4.0, 0.0)]
rings += [[P(x, y, 0.0).to_tuple() for x, y in ellipse(AI, BI)]]
loft('podium', M['arlesDark'], rings, cap=False, smooth=False)
slab('arena', M['sandA'], [(x * S, y * S) for x, y in ellipse(AI + 0.5, BI + 0.5, 72)], Z0, Z0 + 0.5 * S, margin=0.03)
rings = [[P(x * 1.0, y * 1.0, z).to_tuple() for x, y in ellipse(AI + 2.0, BI + 2.0)] for z in (4.0, 5.0)]     # the barrier round the sand
rings += [[P(x, y, 5.0).to_tuple() for x, y in ellipse(AI + 2.4, BI + 2.4)], [P(x, y, 4.0).to_tuple() for x, y in ellipse(AI + 2.4, BI + 2.4)]]
loft('barrier', M['white'], rings, cap=False, smooth=False)

# ------------------------------------------------------------------ the old town's houses at its back
HROOF = []
for k in range(20):
    t = math.radians(28.0 + 7.6 * k)
    rr = 1.37 / S
    x, y = rr * math.cos(t) * 1.0, rr * math.sin(t) * 0.98
    if math.hypot(x / AX, y / AY) < 1.17:
        continue
    w, d, h = rng.uniform(8.0, 11.0), 10.0, rng.choice((9.0, 12.0, 12.0, 15.0))
    a = math.atan2(y, x) + math.pi / 2
    mat = HOUSES[k % len(HOUSES)]
    box(f'house{k}', mat, P(x, y, h / 2 - 0.5), (w * S, d * S, (h + 1.0) * S), rot_z=a, bevel=0.0004)
    lathe(f'houseRoof{k}', M['tileA'], [(1.0, 0.0), (0.0, 1.0)], (0, 0, 0), segs=4,
          matrix=Matrix.Translation(P(x, y, h - 0.05)) @ Matrix.Rotation(a + math.pi / 4, 4, 'Z') @ Matrix.Diagonal((w * 0.74 * S, d * 0.74 * S, 2.6 * S, 1)))
    W, SH = [], []
    n = Vector((math.cos(a - math.pi / 2), math.sin(a - math.pi / 2), 0)) * -1      # the face towards the arena
    tg = Vector((-n.y, n.x, 0))
    for fl in range(int(h / 3.0)):
        for u in (-w / 4, w / 4):
            c = P(x, y, 0) + n * (d / 2 + 0.05) * S + tg * u * S
            W.append((c.x, c.y, Z0 + (1.0 + 3.0 * fl) * S, 1.1 * S, (2.0 if fl else 2.4) * S, (n.x, n.y), 'rect'))
            for s_ in (-1, 1):
                cs = c + tg * s_ * 0.95 * S
                SH.append((cs.x, cs.y, Z0 + (1.0 + 3.0 * fl) * S, 0.55 * S, (2.0 if fl else 2.4) * S, (n.x, n.y), 'rect'))
    glazed(f'houseWindows{k}', W, M['arlesDark'], depth=0.25 * S)
    windows(f'houseShutters{k}', M['shutterBlue'], SH, depth=0.3 * S)

# ------------------------------------------------------------------ people on the setts and in the arena
for j in range(18):
    while True:
        t = rng.uniform(0, 2 * math.pi)
        f = rng.uniform(1.06, 1.16)
        x, y = AX * f * math.cos(t), AY * f * math.sin(t)
        if math.hypot(x, y) * S < 1.33 and math.sin(t) < 0.3:
            break
    c = P(x, y, 0.0)
    person(f'p{j}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[j % 6], z=c.z, scale=0.75)
for j in range(4):
    c = P(rng.uniform(-20, 20), rng.uniform(-10, 10), 0.5)
    person(f'a{j}', c.x, c.y, rng.random() * 6, ('white', 'red')[j % 2], z=c.z, scale=0.75)

R = Matrix.Rotation(math.radians(-32.0 + 10.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('arles-arena')
