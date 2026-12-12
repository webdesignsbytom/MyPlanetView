# Hashima (Battleship Island) in the high-quality look (hq.py), laid out in metres: the long island off
# Nagasaki in the open sea, ringed by its tall grey sea wall rising straight from the water with the
# surf at its foot; the rock ridge down its middle with the little lighthouse and the shrine on top;
# the abandoned concrete apartment blocks packed along the west half like a battleship's superstructure,
# the U of Block 65 at the end, rows of dark windows and balconies on every storey, bridges between them,
# greenery on the roofs; and on the east half the coal mine's ruins: the brick office, the row of the
# conveyor's concrete pillars, foundations, the shaft's frame and the landing pier.
# Run: blender -b --factory-startup -P hashima.py -- hashima-1024.png 1024 hashima.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(2406)
M['hsConcrete'] = [material(f'hsConcrete{i}', c, 0.9, vary=v, vary_scale=30, bump=0.4, bump_scale=300) for i, (c, v) in
                   enumerate((('#8f897d', '#76705f'), ('#857f74', '#6c665a'), ('#9a9488', '#7f796b'), ('#7d776d', '#625d52')))]
M['hsWall'] = material('hsWall', '#9d988c', 0.9, vary='#878275', vary_scale=24, bump=0.45, bump_scale=300)
M['hsWet'] = material('hsWet', '#56524a', 0.55, vary='#45423b', vary_scale=40, bump=0.4, bump_scale=300)
M['hsGround'] = material('hsGround', '#979185', 0.92, vary='#8f8a7d', vary_scale=60, bump=0.3, bump_scale=400)
M['hsDirt'] = material('hsDirt', '#8e8370', 0.95, vary='#7b715f', vary_scale=60, bump=0.4, bump_scale=400)
M['hsRock'] = material('hsRock', '#6f6b5a', 0.92, vary='#5c5949', vary_scale=24, bump=0.7, bump_scale=160)
M['hsScrub'] = material('hsScrub', '#6b7b42', 0.9, vary='#5c6b37', vary_scale=40, bump=0.3, bump_scale=200)
M['hsBrick'] = material('hsBrick', '#8a5a44', 0.88, vary='#764a37', vary_scale=50, bump=0.4, bump_scale=500)
M['hsRust'] = material('hsRust', '#7b4a32', 0.8, vary='#683c28', vary_scale=40, bump=0.3, bump_scale=300)
M['hsSea'] = material('hsSea', '#3b7898', 0.12, vary='#4a88a6', vary_scale=18, bump=0.25, bump_scale=120)
M['hsFoam'] = material('hsFoam', '#e6eff0', 0.5, vary='#cfe0e4', vary_scale=40)
M['hsDark'] = material('hsDark', '#222426', 0.9)
bpy.data.objects['turf'].data.materials[0] = M['hsSea']

S = 0.0061              # metres to the tile's units
Z0 = G + 0.002
RC = (PLINTH_R - 0.006) / S
A = 234.0
LV = 11.0               # the island's level inside its wall


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def B(u):
    return 80.0 - 8.0 * u / A


def F(u, v):
    return (abs(u) / A) ** 4 + (abs(v) / B(u)) ** 4


def ridge(u, v):
    env = sst(-185.0, -125.0, u) * (1.0 - sst(-15.0, 55.0, u))
    return 38.0 * math.exp(-((v - 6.0) / 19.0) ** 2) * env


def level(u, v):
    if F(u, v) < 1.0:
        return LV + ridge(u, v)
    return 0.25


def hgt(u, v):
    return level(u, v) * (1.0 - sst(RC - 2.6, RC - 0.4, math.hypot(u, v)))


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1):
    prism(bm, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)


def window(x, y, z, w, h, n, shape='rect'):
    q = P(x, y, z)
    WIN.append((q.x, q.y, q.z, w * S, h * S, n, shape))


BEFORE = set(bpy.data.objects)
WIN = []
blocks = [bmesh.new() for _ in M['hsConcrete']]
wall, wet, brick = bmesh.new(), bmesh.new(), bmesh.new()

# ------------------------------------------------------------------ the sea wall
NO = 320
OUT = []
for k in range(NO):
    t = 2 * math.pi * k / NO
    c, s = math.cos(t), math.sin(t)
    u = A * math.copysign(abs(c) ** 0.5, c)
    OUT.append((u, B(u) * math.copysign(abs(s) ** 0.5, s)))
NRM = []
for k in range(NO):
    (ax, ay), (bx, by) = OUT[k - 1], OUT[(k + 1) % NO]
    L = math.hypot(bx - ax, by - ay)
    NRM.append(((by - ay) / L, -(bx - ax) / L))
if sum(OUT[k][0] * NRM[k][0] + OUT[k][1] * NRM[k][1] for k in range(NO)) < 0:
    NRM = [(-x, -y) for x, y in NRM]
for k in range(NO):
    j = (k + 1) % NO
    o = lambda i, e: (OUT[i][0] + NRM[i][0] * e, OUT[i][1] + NRM[i][1] * e)
    prism(wall, [o(k, 1.6), o(j, 1.6), o(j, -1.6), o(k, -1.6)], -1.0, LV + 1.4)
    prism(wall, [o(k, 2.0), o(j, 2.0), o(j, 0.9), o(k, 0.9)], LV + 0.6, LV + 1.6)
    prism(wet, [o(k, 1.9), o(j, 1.9), o(j, 1.2), o(k, 1.2)], -1.0, 3.4)
FOAM = []
for k in range(2 * NO):
    i = k // 2
    e = rng.uniform(2.6, 5.4)
    x, y = OUT[i][0] + NRM[i][0] * e, OUT[i][1] + NRM[i][1] * e
    q = P(x, y, 0.2)
    FOAM.append(((q.x, q.y, q.z), rng.uniform(2.8, 4.6) * S, 0.09))

# ------------------------------------------------------------------ the apartment blocks: (x, y, length, depth, storeys)
BLOCKS = [(-212.0, 0.0, 12.0, 92.0, 10), (-188.0, 42.0, 36.0, 12.0, 10), (-188.0, -42.0, 36.0, 12.0, 10), (-168.0, 2.0, 14.0, 34.0, 7),
          (-150.0, -55.0, 32.0, 12.0, 9), (-116.0, -56.0, 32.0, 12.0, 8), (-82.0, -56.0, 32.0, 12.0, 10), (-48.0, -56.0, 32.0, 12.0, 7),
          (-14.0, -55.0, 30.0, 12.0, 6), (-146.0, 56.0, 32.0, 12.0, 8), (-112.0, 57.0, 32.0, 12.0, 9), (-78.0, 57.0, 32.0, 12.0, 7),
          (-44.0, 56.0, 32.0, 12.0, 8), (-10.0, 55.0, 28.0, 12.0, 5), (-150.0, -32.0, 20.0, 10.0, 6), (-100.0, -34.0, 18.0, 10.0, 5),
          (-128.0, 14.0, 18.0, 12.0, 4), (-20.0, 26.0, 16.0, 10.0, 4), (-60.0, -34.0, 20.0, 10.0, 4)]
ROOFLESS = (7, 15)
CAMD = (math.cos(math.radians(-102.0)), math.sin(math.radians(-102.0)))
ROOFS = []
for i, (cx, cy, L, D, n) in enumerate(BLOCKS):
    x0, x1, y0, y1 = cx - L / 2, cx + L / 2, cy - D / 2, cy + D / 2
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    g0 = min(level(x, y) for x, y in pts)
    g1 = max(level(x, y) for x, y in pts + [(cx, cy)])
    top = g1 + n * 3.0
    roofless = i in ROOFLESS
    prism(blocks[i % len(blocks)], pts, g0 - 1.5, top - (1.2 if roofless else 0.0))
    if not roofless:
        box(blocks[(i + 1) % len(blocks)], x0 - 0.3, y0 - 0.3, x1 + 0.3, y1 + 0.3, top, top + 1.0)
        for k in range(rng.randint(1, 2)):                             # stair towers and water tanks
            px, py = rng.uniform(x0 + 3.0, x1 - 5.0), rng.uniform(y0 + 2.0, y1 - 4.0)
            box(blocks[(i + 2) % len(blocks)], px, py, px + rng.uniform(2.5, 4.0), py + rng.uniform(2.0, 3.0), top + 1.0, top + rng.uniform(3.0, 4.5))
        ROOFS.append((x0, x1, y0, y1, top + 1.0))
    for (fx0, fy0, fx1, fy1), nrm in (((x0, y0, x1, y0), (0, -1)), ((x0, y0, x0, y1), (-1, 0)), ((x1, y0, x1, y1), (1, 0))):
        if nrm[0] * CAMD[0] + nrm[1] * CAMD[1] < 0.05:
            continue
        span = math.hypot(fx1 - fx0, fy1 - fy0)
        m = max(1, int(span / 3.2))
        ox, oy = nrm[0], nrm[1]
        tx, ty = (fx1 - fx0) / span, (fy1 - fy0) / span
        for st in range(n):
            z = g1 + st * 3.0 + 0.85
            for j in range(m):
                f = (j + 0.5) / m
                x, y = fx0 + (fx1 - fx0) * f, fy0 + (fy1 - fy0) * f
                if level(x + ox * 2.0, y + oy * 2.0) > z - 0.5 or (roofless and st == n - 1 and rng.random() < 0.5):
                    continue
                window(x, y, z, 1.9, 1.6, nrm)
            zs = g1 + (st + 1) * 3.0
            if st < n - 1 and oy != 0 and level((fx0 + fx1) / 2, fy0 + oy * 2.0) < zs - 1.0:
                a0 = (fx0 - tx * 0.3, fy0 - ty * 0.3)
                a1 = (fx1 + tx * 0.3, fy1 + ty * 0.3)
                prism(blocks[(i + 3) % len(blocks)], [a0, a1, (a1[0] + ox * 1.1, a1[1] + oy * 1.1), (a0[0] + ox * 1.1, a0[1] + oy * 1.1)],
                      zs - 0.3, zs + 0.05)
for a, b, z in ((9, 10, 18.0), (10, 11, 24.0), (11, 12, 18.0), (1, 9, 22.0), (2, 4, 24.0), (4, 14, 18.0), (6, 18, 16.0)):
    (ax, ay, aL, aD, an), (bx, by, bL, bD, bn) = BLOCKS[a], BLOCKS[b]
    zz = LV + z
    if abs(ay - by) < 6.0:
        xa, xb = (ax + aL / 2, bx - bL / 2) if ax < bx else (ax - aL / 2, bx + bL / 2)
        box(blocks[2], min(xa, xb) - 0.5, (ay + by) / 2 - 1.3, max(xa, xb) + 0.5, (ay + by) / 2 + 1.3, zz, zz + 2.6)
    else:
        ya, yb = (ay + aD / 2, by - bD / 2) if ay < by else (ay - aD / 2, by + bD / 2)
        mx = (max(ax - aL / 2, bx - bL / 2) + min(ax + aL / 2, bx + bL / 2)) / 2
        box(blocks[2], mx - 1.3, min(ya, yb) - 0.5, mx + 1.3, max(ya, yb) + 0.5, zz, zz + 2.6)

# ------------------------------------------------------------------ the lighthouse and the shrine on the ridge
LX, LY = -62.0, 6.0
lz = level(LX, LY)
cylinder('lighthouse', M['white'], 1.7 * S, 8.5 * S, P(LX, LY, lz - 0.5), segs=16, r2=1.35 * S)
cylinder('lanternroom', M['glass'], 1.05 * S, 1.5 * S, P(LX, LY, lz + 8.0), segs=12)
lathe('lightcap', M['white'], [(r * S, h * S) for r, h in ((1.45, 0.0), (1.25, 0.5), (0.2, 1.4), (0.0, 1.6))], P(LX, LY, lz + 9.5), segs=12)
SX, SY = -98.0, 9.0
sz = level(SX, SY)
box(brick, SX - 3.0, SY - 2.2, SX + 3.0, SY + 2.2, sz - 1.0, sz + 3.2)
f = [brick.verts.new(P(SX - 3.8, SY + y, z)) for y, z in ((-3.0, sz + 3.2), (3.0, sz + 3.2), (0.0, sz + 5.4))]
b = [brick.verts.new(P(SX + 3.8, SY + y, z)) for y, z in ((-3.0, sz + 3.2), (3.0, sz + 3.2), (0.0, sz + 5.4))]
add_prism(brick, f, b)

# ------------------------------------------------------------------ the mine's ruins on the east half
box(brick, 62.0, -60.0, 104.0, -40.0, LV - 1.0, LV + 12.0)                     # the office, its roof gone
box(brick, 61.6, -60.4, 104.4, -39.6, LV + 12.0, LV + 12.6)
for zz in (LV + 2.0, LV + 7.0):
    for j in range(9):
        window(65.0 + j * 4.5, -60.0, zz, 1.8, 2.8, (0, -1), 'round')
    for j in range(2):
        window(62.0, -54.0 + j * 8.0, zz, 1.8, 2.8, (-1, 0), 'round')
for j in range(12):                                                    # the conveyor's pillars
    x, y = 30.0 + j * 10.5, 34.0 - j * 7.2
    box(blocks[3], x - 1.0, y - 1.0, x + 1.0, y + 1.0, LV - 1.0, LV + 14.0)
    box(blocks[2], x - 2.0, y - 1.5, x + 2.0, y + 1.5, LV + 14.0, LV + 15.2)
    if j in (2, 3, 7):
        bar(f'conveyor{j}', M['hsConcrete'][1], P(x, y, LV + 15.6), P(x + 10.5, y - 7.2, LV + 15.6), 1.6 * S)
for (x0, x1, y0, y1, h) in ((114.0, 160.0, -44.0, -18.0, 1.2), (168.0, 210.0, -32.0, 8.0, 1.6), (122.0, 152.0, 14.0, 42.0, 1.0),
                            (60.0, 92.0, 26.0, 52.0, 1.4), (24.0, 50.0, -52.0, -30.0, 0.9), (190.0, 214.0, 18.0, 42.0, 1.2)):
    box(blocks[0], x0, y0, x1, y1, LV - 1.0, LV + h)
for (x0, x1, y0, y1, h) in ((114.0, 115.4, -44.0, -18.0, 6.0), (158.6, 160.0, -44.0, -24.0, 5.0), (168.0, 210.0, -32.0, -30.6, 4.5),
                            (172.0, 173.4, -30.6, 6.0, 7.5), (60.0, 92.0, 26.0, 27.4, 5.0), (90.6, 92.0, 27.4, 46.0, 4.0),
                            (190.0, 214.0, 18.0, 19.4, 3.5), (24.0, 50.0, -52.0, -50.6, 3.0)):
    box(blocks[2], x0, y0, x1, y1, LV - 1.0, LV + h + 1.0)
box(blocks[1], 186.0, -10.0, 206.0, 4.0, LV - 1.0, LV + 8.0)            # a roofless shed
for j in range(5):
    window(187.5 + j * 4.0, -10.0, LV + 2.5, 2.0, 3.0, (0, -1))
box(blocks[3], 156.0, 22.0, 184.0, 40.0, LV - 1.0, LV + 10.0)          # a burnt-out mine building
for zz in (LV + 1.5, LV + 5.5):
    for j in range(6):
        window(158.5 + j * 4.4, 22.0, zz, 2.2, 2.6, (0, -1))
    for j in range(3):
        window(156.0, 25.5 + j * 5.0, zz, 2.2, 2.6, (-1, 0))
HX, HY = 136.0, 28.0                                                   # the shaft's frame
for sx in (-1, 1):
    for sy in (-1, 1):
        bar(f'frameleg{sx}{sy}', M['hsRust'], P(HX + sx * 5.0, HY + sy * 3.5, LV), P(HX + sx * 1.3, HY + sy * 1.3, LV + 20.0), 0.7 * S)
bar('framebeam', M['hsRust'], P(HX - 1.8, HY, LV + 20.0), P(HX + 1.8, HY, LV + 20.0), 1.0 * S)
cylinder('sheave', M['hsRust'], 2.0 * S, 0.5 * S, P(HX, HY - 0.25, LV + 19.0), segs=20)
box(blocks[0], 110.0, -86.0, 128.0, -72.0, -1.0, 3.0)                   # the landing pier
box(blocks[2], 110.0, -86.0, 128.0, -85.0, 3.0, 4.0)
RUBBLE = []
for k in range(90):
    u, v = rng.uniform(40.0, 218.0), rng.uniform(-62.0, 58.0)
    if F(u, v) > 0.8:
        continue
    q = P(u, v, LV)
    RUBBLE.append(((q.x, q.y, q.z), rng.uniform(0.9, 2.4) * S, 0.5))
blob_cloud('rubble', M['hsConcrete'][3], RUBBLE, subdivisions=1)

for i, bm in enumerate(blocks):
    finish(f'blocks{i}', bm, M['hsConcrete'][i], smooth_sides=False)
finish('seawall', wall, M['hsWall'], smooth_sides=False)
finish('wetwall', wet, M['hsWet'], smooth_sides=False)
finish('brick', brick, M['hsBrick'], smooth_sides=False)
windows('openings', M['hsDark'], WIN, depth=0.5 * S)
blob_cloud('foam', M['hsFoam'], FOAM, subdivisions=2)


# ------------------------------------------------------------------ the island's ground and the sea
def ground(x, y):
    return hgt(x / S, y / S) * S


def pick(z, nz, x, y):
    u, v = x / S, y / S
    if F(u, v) >= 1.0:
        return 0
    if nz < 0.75:
        return 2
    if ridge(u, v) > 5.0:
        return 3
    if u > 20.0 and math.sin(u * 0.09) * math.cos(v * 0.11) + 0.4 * math.sin(u * 0.31 + v * 0.23) > 0.05:
        return 4
    return 1


terrain('ground', ground, [M['hsSea'], M['hsGround'], M['hsRock'], M['hsScrub'], M['hsDirt']], pick, rings=280, segs=1000)
BUSH = []
for k in range(360):
    u, v = rng.uniform(-175.0, 50.0), rng.uniform(-30.0, 42.0)
    if ridge(u, v) < 6.0 or any(abs(u - cx) < L / 2 + 2.0 and abs(v - cy) < D / 2 + 2.0 for cx, cy, L, D, n in BLOCKS) \
            or math.hypot(u - LX, v - LY) < 5.0 or math.hypot(u - SX, v - SY) < 6.0:
        continue
    q = P(u, v, level(u, v) + 0.6)
    BUSH.append(((q.x, q.y, q.z), rng.uniform(1.8, 3.0) * S, 0.7))
for x0, x1, y0, y1, z in ROOFS:                                        # greenery gone wild on the roofs
    if rng.random() < 0.55:
        for k in range(rng.randint(2, 5)):
            q = P(rng.uniform(x0 + 2.0, x1 - 2.0), rng.uniform(y0 + 2.0, y1 - 2.0), z + 0.4)
            BUSH.append(((q.x, q.y, q.z), rng.uniform(1.2, 2.0) * S, 0.6))
for k in range(80):
    u, v = rng.uniform(30.0, 215.0), rng.uniform(-60.0, 56.0)
    if F(u, v) > 0.85:
        continue
    q = P(u, v, LV + 0.3)
    BUSH.append(((q.x, q.y, q.z), rng.uniform(1.2, 2.4) * S, 0.6))
blob_cloud('bushes', M['hsScrub'], [b for k, b in enumerate(BUSH) if k % 3], subdivisions=2)
blob_cloud('bushesDark', M['leafDark'], BUSH[::3], subdivisions=2)

R = Matrix.Rotation(math.radians(-22.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('hashima')
