# The Tower of Hercules in A Coruña in the high-quality look (hq.py), laid out in metres: the Roman
# lighthouse still lit after nineteen centuries, its tall square tower of granite in the 1791 dress, the
# corner pilasters and the slanting band of the old outside ramp winding up round it, its small windows,
# the cornice and balustrade with urns at its top, the two octagonal stages over it and the lantern under
# its stone dome; on the paved platform and stair at its foot, on the green headland's top, with the
# compass rose of the winds laid in the grass, the path up, the rocks of the shore and the Atlantic
# round about, and visitors. Turned a little towards the camera.
# Run: blender -b --factory-startup -P tower-of-hercules.py -- tower-of-hercules-1024.png 1024 tower-of-hercules.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1791)
S = 0.022               # metres to the tile's units
CY0 = -6.0              # the plan's middle
RC = (PLINTH_R - 0.04) / S

M['thGranite'] = cavity(ashlar('thGranite', '#bdb6a6', '#9c9586', '#b1aa9a', 1.2, 0.6, S), 0.02, 0.5)
M['thBand'] = cavity(ashlar('thBand', '#cfc8b8', '#aaa394', '#c5beae', 1.6, 0.55, S), 0.02, 0.5)
M['thBase'] = cavity(ashlar('thBase', '#a39d8f', '#827c70', '#989284', 1.4, 0.7, S), 0.02, 0.5)
M['thPave'] = ashlar('thPave', '#c8c3b8', '#a7a196', '#bdb7ab', 1.4, 1.0, S, rough=0.8)
M['thGrass'] = material('thGrass', '#6fa24a', 0.9, vary='#5f9440', vary_scale=10, bump=0.3, bump_scale=300)
M['thRock'] = material('thRock', '#8c8578', 0.9, vary='#77716a', vary_scale=18, bump=0.6, bump_scale=120)
M['thPath'] = material('thPath', '#cdbf9f', 0.9, vary='#bfb090', vary_scale=40, bump=0.3, bump_scale=400)
M['thDark'] = material('thDark', '#5b5f63', 0.6)
M['thLamp'] = material('thLamp', '#ffe7a3', 0.3, emission=('#ffd77a', 2.0))
bpy.data.objects['turf'].data.materials[0] = M['water']


def P(x, y, z):
    return Vector((x * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x, y - CY0)


def ellip(x, y):
    return math.hypot((x + 6.0) / 52.0, (y + 12.0) / 50.0)


ZT = 10.0                    # the headland's top
SEA = 1.2                    # the sea's level


def hm(x, y):
    e = ellip(x, y)
    wob = 0.04 * math.sin(math.atan2(y + 12.0, x + 6.0) * 5.0 + 0.7) + 0.03 * math.sin(math.atan2(y + 12.0, x + 6.0) * 11.0)
    e = e * (1.0 - wob)
    return 3.0 + (ZT - 3.0) * (1.0 - sst(0.45, 1.0, e)) - 3.0 * sst(1.0, 1.08, e)


def H(xt, yt):
    rim = sst(0.0, 0.25, 1.48 - math.hypot(xt, yt))
    return max(0.0, hm(xt / S, yt / S + CY0)) * S * rim


PATH = [(-30.0, -68.0), (-20.0, -48.0), (-8.0, -32.0), (0.0, -20.0)]


def near_path(x, y):
    best = 99.0
    for (ax, ay), (bx, by) in zip(PATH, PATH[1:]):
        d = Vector((bx - ax, by - ay))
        t = max(0.0, min(1.0, Vector((x - ax, y - ay)).dot(d) / d.length_squared))
        best = min(best, (Vector((x, y)) - Vector((ax + d.x * t, ay + d.y * t))).length)
    return best


def pick(z, nz, x, y):
    mx, my = x / S, y / S + CY0
    if z < SEA * 0.6 * S:
        return 3              # under the sea: water, so no rock shows at the rim
    if z < (SEA + 1.4) * S or nz < 0.72:
        return 1
    if near_path(mx, my) < 1.6:
        return 2
    return 0


BEFORE = set(bpy.data.objects)
land = terrain('headland', H, [M['thGrass'], M['thRock'], M['thPath'], M['water']], pick, rings=150, segs=360)
slab('sea', M['water'], [(math.cos(a) * 2.0, math.sin(a) * 2.0) for a in [2 * math.pi * k / 64 for k in range(64)]], G - 0.002, G + SEA * S, margin=0.012)   # out to the rim
# rocks along the shore, half in the sea
ROCKS = []
for k in range(420):
    a = rng.uniform(0, 2 * math.pi)
    e = rng.uniform(0.98, 1.13)
    x, y = -6.0 + 52.0 * e * math.cos(a), -12.0 + 50.0 * e * math.sin(a)
    if rad(x, y) > RC - 2.5:
        continue
    r = rng.uniform(0.7, 2.0)
    ROCKS.append((P(x, y, max(SEA - 0.4, hm(x, y) - 0.3)), r * S, rng.uniform(0.4, 0.7)))
blob_cloud('rocks', M['thRock'], ROCKS, subdivisions=1)

# ------------------------------------------------------------------ the platform, its stair and the paving round it
Z0 = ZT
slab('plaza', M['thPave'], [(x * S, (y - CY0) * S) for x, y in ((-17.0, -17.0), (17.0, -17.0), (17.0, 17.0), (-17.0, 17.0))], G + (Z0 - 0.6) * S, G + (Z0 + 0.06) * S)
ZP = Z0 + 1.8
box('platform', M['thBase'], P(0.0, 0.0, (Z0 + ZP) / 2 - 0.3), (21.0 * S, 21.0 * S, (ZP - Z0 + 0.6) * S), bevel=0.0006)
box('platformCap', M['thBand'], P(0.0, 0.0, ZP - 0.15), (21.6 * S, 21.6 * S, 0.3 * S), bevel=0.0004)
for k in range(6):
    box(f'step{k}', M['thBase'], P(0.0, -10.5 - 0.45 * (k + 0.5), Z0 + (ZP - Z0) * (1 - (k + 1) / 7) / 2), (7.0 * S, 0.9 * S, (ZP - Z0) * (1 - (k + 1) / 7) * S), bevel=0.0003)

# ------------------------------------------------------------------ the square tower
HW = 5.9                     # half its width
ZB0, ZB1 = ZP, ZP + 33.5     # its body, from the platform to the cornice
box('body', M['thGranite'], P(0.0, 0.0, (ZB0 + ZB1) / 2), (2 * HW * S, 2 * HW * S, (ZB1 - ZB0) * S), bevel=0.0004)
box('plinthCourse', M['thBand'], P(0.0, 0.0, ZB0 + 0.6), ((2 * HW + 0.8) * S, (2 * HW + 0.8) * S, 1.2 * S), bevel=0.0003)
for sx in (-1, 1):
    for sy in (-1, 1):
        box(f'pilaster{sx}{sy}', M['thBand'], P(sx * (HW - 0.55), sy * (HW - 0.55), (ZB0 + ZB1) / 2), (1.5 * S, 1.5 * S, (ZB1 - ZB0) * S), bevel=0.0003)
# the band of the old ramp, winding up round the four faces
BAND = bmesh.new()
FACES = [((-1, -1), (1, -1), (0, -1)), ((1, -1), (1, 1), (1, 0)), ((1, 1), (-1, 1), (0, 1)), ((-1, 1), (-1, -1), (-1, 0))]
RISE = 2.0                   # metres up along each face
z = ZB0 + 3.0
lap = 0
while z + RISE < ZB1 - 1.2:
    for (ax, ay), (bx, by), (nx, ny) in FACES:
        if z + RISE > ZB1 - 1.2:
            break
        o0, o1 = HW + 0.12, HW + 0.62
        quad = []
        for off in (o0, o1):
            for (cx, cy), zz in (((ax, ay), z), ((bx, by), z + RISE)):
                # each end pushed out to the corner of the offset square
                quad.append((cx * off, cy * off, zz))
        lo = [BAND.verts.new(P(px, py, pz)) for px, py, pz in (quad[0], quad[1], quad[3], quad[2])]
        hi = [BAND.verts.new(P(px, py, pz + 0.6)) for px, py, pz in (quad[0], quad[1], quad[3], quad[2])]
        add_prism(BAND, lo, hi)
        z += RISE
    lap += 1
finish('rampBand', BAND, M['thBand'], smooth_sides=False)
# windows up the middle of each face, the door at its foot
WIN = []
for (ax, ay), (bx, by), (nx, ny) in FACES:
    for k, zz in enumerate((7.5, 13.5, 19.5, 25.5, 31.0)):
        c = P(nx * (HW + 0.06), ny * (HW + 0.06), ZB0 + zz)
        WIN.append((c.x, c.y, c.z, 0.9 * S, 1.7 * S, (nx, ny), 'rect'))
windows('windows', M['shadow'], WIN, depth=0.12 * S)
c = P(0.0, -(HW + 0.07), ZB0)
glazed('door', [(c.x, c.y, c.z, 1.8 * S, 3.2 * S, (0.0, -1.0), 'round')], M['thBand'], glass=M['shadow'], depth=0.2 * S)
# the cornice, the balustrade and urns round the top
box('cornice', M['thBand'], P(0.0, 0.0, ZB1 + 0.3), ((2 * HW + 1.4) * S, (2 * HW + 1.4) * S, 0.6 * S), bevel=0.0004)
box('corniceTop', M['thGranite'], P(0.0, 0.0, ZB1 + 0.7), ((2 * HW + 0.9) * S, (2 * HW + 0.9) * S, 0.25 * S), bevel=0.0003)
BAL = bmesh.new()
hb = HW + 0.25
for (ax, ay), (bx, by), (nx, ny) in FACES:
    for j in range(11):
        t = -1 + 2 * (j + 0.5) / 11
        px, py = (ax + bx) / 2 * hb + (bx - ax) / 2 * hb * t, (ay + by) / 2 * hb + (by - ay) / 2 * hb * t
        bmesh.ops.create_cube(BAL, size=1.0, matrix=Matrix.Translation(P(px, py, ZB1 + 1.3)) @ Matrix.Diagonal((0.28 * S, 0.28 * S, 0.9 * S, 1)))
    L = 2 * hb
    mx, my = (ax + bx) / 2 * hb, (ay + by) / 2 * hb
    bmesh.ops.create_cube(BAL, size=1.0, matrix=Matrix.Translation(P(mx, my, ZB1 + 1.85)) @ Matrix.Rotation(math.atan2(by - ay, bx - ax), 4, 'Z') @ Matrix.Diagonal(((L + 0.4) * S, 0.42 * S, 0.22 * S, 1)))
finish('balustrade', BAL, M['thBand'], smooth_sides=False)
for sx in (-1, 1):
    for sy in (-1, 1):
        box(f'urnBase{sx}{sy}', M['thBand'], P(sx * hb, sy * hb, ZB1 + 1.3), (0.8 * S, 0.8 * S, 1.2 * S), bevel=0.0002)
        lathe(f'urn{sx}{sy}', M['thBand'], [(r * S, zz * S) for r, zz in ((0.32, 0.0), (0.45, 0.35), (0.3, 0.7), (0.18, 0.95), (0.0, 1.3))], P(sx * hb, sy * hb, ZB1 + 1.9), segs=16, smooth=True)

# ------------------------------------------------------------------ the two octagonal stages, the lantern and its dome
OCT = Matrix.Rotation(math.pi / 8, 4, 'Z')


def octa(name, mat, rf, z0, z1, top=None):
    rv = rf / math.cos(math.pi / 8)
    rt = rv if top is None else top / math.cos(math.pi / 8)
    lathe(name, mat, [(rv * S, 0.0), (rt * S, (z1 - z0) * S), (0.0, (z1 - z0) * S)], (0, 0, 0), segs=8, matrix=Matrix.Translation(P(0.0, 0.0, z0)) @ OCT)


Z2 = ZB1 + 0.85
octa('stage1', M['thGranite'], 4.4, Z2, Z2 + 6.6)
octa('stage1Cornice', M['thBand'], 5.0, Z2 + 6.6, Z2 + 7.2)
octa('stage1Base', M['thBand'], 4.7, Z2, Z2 + 0.6)
SWIN = []
for k in range(8):
    a = 2 * math.pi * k / 8
    rf = 4.4
    c = P(rf * 1.012 * math.cos(a), rf * 1.012 * math.sin(a), Z2 + 1.8)
    SWIN.append((c.x, c.y, c.z, 1.0 * S, 2.4 * S, (math.cos(a), math.sin(a)), 'round'))
    # a pilaster strip at each corner
    ca = a + math.pi / 8
    rv = rf / math.cos(math.pi / 8)
    box(f'stage1Pilaster{k}', M['thBand'], P(rv * math.cos(ca), rv * math.sin(ca), Z2 + 3.3), (0.7 * S, 0.7 * S, 6.6 * S), rot_z=ca, bevel=0.0002)
Z3 = Z2 + 7.2
octa('stage2', M['thGranite'], 2.9, Z3, Z3 + 4.6)
octa('stage2Cornice', M['thBand'], 3.4, Z3 + 4.6, Z3 + 5.1)
for k in range(8):
    a = 2 * math.pi * k / 8
    c = P(2.9 * 1.015 * math.cos(a), 2.9 * 1.015 * math.sin(a), Z3 + 1.2)
    SWIN.append((c.x, c.y, c.z, 0.9 * S, 2.2 * S, (math.cos(a), math.sin(a)), 'round'))
windows('stageWindows', M['shadow'], SWIN, depth=0.12 * S)
# the low balustrade round the first stage's top
for k in range(16):
    a = 2 * math.pi * (k + 0.5) / 16
    box(f'stageBaluster{k}', M['thBand'], P(4.75 * math.cos(a), 4.75 * math.sin(a), Z3 + 0.45), (0.3 * S, 0.3 * S, 0.9 * S), bevel=0.0001)
annulus('stageRail', M['thBand'], 5.0 * S, 4.5 * S, P(0, 0, Z3 + 0.9).z, P(0, 0, Z3 + 1.1).z, segs=16, center=(0.0, P(0, 0, 0).y))
ZL = Z3 + 5.1
cylinder('lanternFloor', M['thGranite'], 2.3 * S, 0.4 * S, P(0.0, 0.0, ZL), segs=24)
cylinder('lantern', M['thLamp'], 1.75 * S, 2.6 * S, P(0.0, 0.0, ZL + 0.4), segs=24)
for k in range(8):
    a = 2 * math.pi * k / 8
    bar(f'mullion{k}', M['thDark'], P(1.8 * math.cos(a), 1.8 * math.sin(a), ZL + 0.4), P(1.8 * math.cos(a), 1.8 * math.sin(a), ZL + 3.0), 0.12 * S)
lathe('dome', M['thBand'], [(r * S, zz * S) for r, zz in ((2.4, 0.0), (2.4, 0.25), (2.15, 0.6), (1.7, 1.3), (1.0, 1.9), (0.35, 2.2), (0.0, 2.25))], P(0.0, 0.0, ZL + 3.0), segs=32, smooth=True)
lathe('finial', M['thDark'], [(r * S, zz * S) for r, zz in ((0.25, 0.0), (0.32, 0.25), (0.12, 0.5), (0.05, 1.4), (0.0, 1.5))], P(0.0, 0.0, ZL + 5.2), segs=12, smooth=True)

# ------------------------------------------------------------------ the compass rose of the winds in the grass
RX, RY, RR = -24.0, -20.0, 7.5
zr = hm(RX, RY)
annulus('roseRing', M['thPave'], RR * S, (RR - 0.9) * S, G + (zr - 0.3) * S, G + (zr + 0.12) * S, segs=64, center=(RX * S, (RY - CY0) * S))
bm = bmesh.new()
pts = []
for k in range(16):
    a = math.pi / 2 + 2 * math.pi * k / 16
    r = (RR - 1.2) if k % 4 == 0 else ((RR - 2.8) if k % 2 == 0 else 1.4)
    pts.append((RX + r * math.cos(a), RY + r * math.sin(a)))
add_prism(bm, [bm.verts.new(P(px, py, zr - 0.3)) for px, py in pts], [bm.verts.new(P(px, py, zr + 0.13)) for px, py in pts])
finish('roseStar', bm, M['thDark'], smooth_sides=False)
cylinder('roseHub', M['thPave'], 0.9 * S, 0.45 * S, P(RX, RY, zr - 0.3), segs=24)

# ------------------------------------------------------------------ visitors
SC = 1.75 * S / 0.075 * 1.5
k = 0
for _ in range(500):
    zone = rng.random()
    if zone < 0.5:
        i = rng.randrange(len(PATH) - 1)
        t = rng.random()
        x = PATH[i][0] + (PATH[i + 1][0] - PATH[i][0]) * t + rng.uniform(-0.8, 0.8)
        y = PATH[i][1] + (PATH[i + 1][1] - PATH[i][1]) * t + rng.uniform(-0.8, 0.8)
        z = hm(x, y)
    elif zone < 0.75:
        x, y = rng.uniform(-16.0, 16.0), rng.uniform(-16.5, -11.5)
        if abs(x) < 4.5:
            continue
        z = Z0 + 0.06
    else:
        a = rng.uniform(0, 2 * math.pi)
        x, y = RX + math.cos(a) * rng.uniform(RR + 0.8, RR + 3.0), RY + math.sin(a) * rng.uniform(RR + 0.8, RR + 3.0)
        z = hm(x, y)
    if rad(x, y) > RC - 2.0 or z < SEA + 0.5:
        continue
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.001)
    k += 1
    if k >= 20:
        break

R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('tower-of-hercules')
