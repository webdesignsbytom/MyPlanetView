# Chogha Zanbil in the high-quality look (hq.py), laid out in metres: the Elamite ziggurat of baked
# brick over its mud-brick core, its two lower storeys standing square with rows of buttresses on every
# face and an arched gateway in the middle of each side, the staircase climbing the front to the first
# terrace, and above them the upper storeys worn down by three thousand years into a rounded mound; the
# brick-paved court round it inside the ruined enclosure wall with its gates, the low walls of the
# temples' foundations in its corners; round about the dry plain with tamarisks, and visitors.
# Run: blender -b --factory-startup -P chogha-zanbil.py -- chogha-zanbil-1024.png 1024 chogha-zanbil.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='sand')
rng = random.Random(4523)
M['czPlain'] = material('czPlain', '#cdb48c', 0.92, vary='#bea47b', vary_scale=4, bump=0.25, bump_scale=300)
M['czBrick'] = masonry('czBrick', '#c39d72', '#9c7b55', scale=125.0, vary='#b89167')
M['czBrickDark'] = masonry('czBrickDark', '#b18a61', '#8c6c4a', scale=125.0, vary='#a68058')
M['czEroded'] = material('czEroded', '#bf9d74', 0.95, vary='#ad8b63', vary_scale=6, bump=0.6, bump_scale=140)
M['czCourt'] = material('czCourt', '#d4b88f', 0.9, vary='#c6a97f', vary_scale=10, bump=0.2, bump_scale=300)
M['czShrub'] = material('czShrub', '#7f8a55', 0.85, vary='#6d7848', vary_scale=14, bump=0.35, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['czPlain']

S = 0.0204              # metres to the tile's units
CX0, CY0 = 0.0, -4.0
RC = (PLINTH_R - 0.006) / S
LV = [(33.0, 0.0, 12.0), (24.0, 12.0, 24.0)]      # the standing storeys: half width, foot, top
RISE, RUN = 0.75, 0.62                            # the front stair's steps


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


BEFORE = set(bpy.data.objects)
BR, BD, CT = bmesh.new(), bmesh.new(), bmesh.new()


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


WIN = []


def win(x, y, z0, w, h, nx, ny, shape='rect'):
    q = P(x, y, z0)
    WIN.append((q.x, q.y, q.z, w * S, h * S, (nx, ny), shape))


# ------------------------------------------------------------------ the two standing storeys, their buttresses and gateways
for i, (hw, z0, z1) in enumerate(LV):
    box3(BR, -hw, -hw, hw, hw, z0 - 0.3, z1)
    n = int(2 * hw // 4.4)
    for side in range(4):
        for k in range(n + 1):
            u = -hw + 2 * hw * k / n
            if abs(u) < (7.5 if i == 0 else 5.0):
                continue
            x0, x1 = u - 0.6, u + 0.6
            if side == 0:
                box3(BD, x0, -hw - 0.4, x1, -hw + 0.01, z0 - 0.3, z1 - 0.6)
            elif side == 1:
                box3(BD, x0, hw - 0.01, x1, hw + 0.4, z0 - 0.3, z1 - 0.6)
            elif side == 2:
                box3(BD, -hw - 0.4, x0, -hw + 0.01, x1, z0 - 0.3, z1 - 0.6)
            else:
                box3(BD, hw - 0.01, x0, hw + 0.4, x1, z0 - 0.3, z1 - 0.6)
    box3(BD, -hw - 0.3, -hw - 0.3, hw + 0.3, hw + 0.3, z1 - 0.6, z1 - 0.2)       # a band under the top
# the gateways in the middle of each side of the first storey (the front has the stair)
for nx, ny in ((0.0, 1.0), (-1.0, 0.0), (1.0, 0.0)):
    hw = LV[0][0]
    cx, cy = nx * (hw + 1.0), ny * (hw + 1.0)
    if nx == 0.0:
        box3(BR, -5.0, cy - 1.0, 5.0, cy + 1.0, 0.0, 12.6)
    else:
        box3(BR, cx - 1.0, -5.0, cx + 1.0, 5.0, 0.0, 12.6)
    win(nx * (hw + 2.02), ny * (hw + 2.02), 0.0, 3.8, 7.4, nx, ny, 'round')
# the front stair to the first terrace, with its side walls, and the gate into the second storey
HW0 = LV[0][0]
NS = 16
for k in range(NS):
    y1 = -HW0 + 0.2 - (NS - 1 - k) * RUN
    box3(CT, -2.98, y1 - RUN, 2.98, -HW0 + 0.4, 0.0, RISE * (k + 1))


def stair_z(y):
    k = math.floor((y - (-HW0 + 0.2 - NS * RUN)) / RUN)
    return RISE * (min(NS - 1, max(0, k)) + 1)
for sx in (-1, 1):
    out = [(-HW0 - NS * RUN - 0.6, 0.0), (-HW0 + 0.4, 0.0), (-HW0 + 0.4, 12.9), (-HW0 - 0.6, 12.9), (-HW0 - NS * RUN - 0.6, 1.5)]
    x0, x1 = sorted((sx * 3.0, sx * 4.4))
    add_prism(BR, [BR.verts.new(P(x0, y, z)) for y, z in out], [BR.verts.new(P(x1, y, z)) for y, z in out])
hw2 = LV[1][0]
box3(BR, -4.4, -hw2 - 2.0, 4.4, -hw2 + 0.5, 12.0, 24.6)
win(0.0, -hw2 - 2.02, 12.0, 3.6, 7.2, 0.0, -1.0, 'round')
for nx, ny in ((0.0, 1.0), (-1.0, 0.0), (1.0, 0.0)):
    win(nx * (hw2 + 0.02), ny * (hw2 + 0.02), 12.0, 3.2, 6.4, nx, ny, 'round')

# ------------------------------------------------------------------ the worn upper storeys


def rounded_square(hw, z, r, n=12):
    pts = []
    c = max(0.0, hw - r)
    for qx, qy, a0 in ((1, 1, 0.0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, 1.5 * math.pi)):
        for k in range(n + 1):
            a = a0 + (math.pi / 2) * k / n
            x, y = qx * c + r * math.cos(a), qy * c + r * math.sin(a)
            wear = 1.0 + 0.035 * math.sin(math.atan2(y, x) * 9.0 + z * 0.7) + 0.025 * math.sin(math.atan2(y, x) * 23.0 - z * 1.3)
            if z < 24.5:
                wear = 1.0
            pts.append(P(x * wear, y * wear, z))
    return pts


RINGS = [(23.0, 23.6, 1.5), (17.0, 24.0, 2.0), (16.6, 28.5, 2.5), (15.8, 30.8, 3.0), (14.2, 32.2, 4.0), (11.6, 33.0, 4.0),
         (10.9, 36.0, 4.0), (10.0, 38.0, 4.5), (8.0, 39.6, 4.8), (5.0, 40.6, 4.2), (1.0, 41.0, 0.9)]
loft('worn', M['czEroded'], [rounded_square(hw, z, r) for hw, z, r in RINGS], smooth=True)

# ------------------------------------------------------------------ the court, the enclosure wall and the temples' foundations
E = 47.5
box3(CT, -E + 1.3, -E + 1.3, E - 1.3, E - 1.3, 0.0, 0.12)
for (ax, ay, bx, by) in ((-E, -E, E, -E), (E, -E, E, E), (E, E, -E, E), (-E, E, -E, -E)):
    L = math.hypot(bx - ax, by - ay)
    tx, ty = (bx - ax) / L, (by - ay) / L
    nx, ny = ty, -tx
    pos = 0.0
    while pos < L - 0.5:
        seg = rng.uniform(5.0, 11.0)
        end = min(L, pos + seg)
        mid = (pos + end) / 2
        if abs(mid - L / 2) < 5.0:                                               # the gate in each side
            pos = end + 1.0
            continue
        h = rng.uniform(1.2, 3.2)
        pts = [(ax + tx * u + nx * v, ay + ty * u + ny * v) for u, v in ((pos, 1.3), (end, 1.3), (end, -1.3), (pos, -1.3))]
        add_prism(BD, [BD.verts.new(P(x, y, 0.0)) for x, y in pts], [BD.verts.new(P(x, y, h)) for x, y in pts])
        pos = end + rng.uniform(0.0, 1.4)
    for sv in (-1, 1):                                                           # the gate's jambs
        u = L / 2 + sv * 4.0
        pts = [(ax + tx * (u + du) + nx * v, ay + ty * (u + du) + ny * v) for du, v in ((-1.2, 1.8), (1.2, 1.8), (1.2, -1.8), (-1.2, -1.8))]
        add_prism(BR, [BR.verts.new(P(x, y, 0.0)) for x, y in pts], [BR.verts.new(P(x, y, 4.2)) for x, y in pts])
for x0, y0, x1, y1 in ((-44.5, 34.0, -36.0, 44.5), (-44.5, -44.5, -37.5, -37.0), (36.0, 35.0, 44.5, 44.5), (37.5, -44.0, 44.5, -37.5)):
    for (a, b, c, d) in ((x0, y0, x1, y0 + 1.0), (x0, y1 - 1.0, x1, y1), (x0, y0, x0 + 1.0, y1), (x1 - 1.0, y0, x1, y1), ((x0 + x1) / 2 - 0.5, y0, (x0 + x1) / 2 + 0.5, y1)):
        box3(BD, a, b, c, d, 0.0, rng.uniform(0.6, 1.4))

# ------------------------------------------------------------------ tamarisks on the plain, and visitors
CROWNS = []
SHRUBS = []
for _ in range(3000):
    x, y = rng.uniform(-RC, RC) + CX0, rng.uniform(-RC, RC) + CY0
    if rad(x, y) > RC - 3.0 or len(SHRUBS) >= 34:
        continue
    if abs(x) < E + 4.0 and abs(y) < E + 4.0:
        continue
    if any(math.hypot(x - a, y - b) < 5.5 for a, b in SHRUBS):
        continue
    SHRUBS.append((x, y))
for x, y in SHRUBS:
    big = rng.random() < 0.35
    for j in range(5 if big else 3):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0.0, 1.6 if big else 0.9)
        CROWNS.append((P(x + d * math.cos(a), y + d * math.sin(a), rng.uniform(0.6, 2.2 if big else 1.0)).to_tuple(), rng.uniform(0.9, 1.6) * S, 0.7))
blob_cloud('tamarisks', M['czShrub'], CROWNS, subdivisions=2)

SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(rng.uniform(-1.8, 1.8), y, stair_z(y)) for y in (-34.3, -37.4, -40.5)]
SPOTS += [(rng.uniform(-28.0, 28.0), rng.uniform(-45.0, -36.0), 0.12) for _ in range(9)]
SPOTS += [(rng.uniform(-44.0, -36.0), rng.uniform(-20.0, 20.0), 0.12) for _ in range(4)]
SPOTS += [(rng.uniform(-14.0, 14.0), rng.uniform(-31.5, -26.5), 12.0) for _ in range(4)]

for k, (x, y, z) in enumerate(SPOTS):
    if rad(x, y) > RC - 3.0 or (z == 12.0 and abs(x) < 5.0):

        continue
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.0015)

windows('gates', M['shadow'], WIN, depth=0.004)
finish('brick', BR, M['czBrick'], smooth_sides=False)
finish('brickDark', BD, M['czBrickDark'], smooth_sides=False)
finish('court', CT, M['czCourt'], smooth_sides=False)

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('chogha-zanbil')
