# The Bahá'í Gardens in Haifa in the high-quality look (hq.py), laid out in metres: the Shrine of the Báb
# on its terrace half way up Mount Carmel, with its colonnade of rose granite columns under white arches,
# the octagon with its pinnacles, the drum and the golden dome; the terraces stepping down below it and up
# above it as arcs round the shrine, each held by a cream stone wall with its parapet, with vivid lawns,
# beds of red and orange flowers, paths of crushed red tile, cypresses and the stair up the middle with
# urns at its heads; the hillside either side with pines and Haifa's pale stone houses, and people.
# Run: blender -b --factory-startup -P bahai-gardens.py -- bahai-gardens-1024.png 1024 bahai-gardens.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(2320)
M['bgLawn'] = material('bgLawn', '#68ad3a', 0.8, vary='#76ba45', vary_scale=30, bump=0.2, bump_scale=300)
M['bgGravel'] = material('bgGravel', '#c4704a', 0.9, vary='#b5633f', vary_scale=60, bump=0.3, bump_scale=500)
M['bgFlowers'] = mosaic('bgFlowers', ((0.5, '#d8402c'), (0.3, '#f08a2a'), (0.2, '#f2c63a')), scale=160.0, mortar='#3f7f2e', rough=0.8)
M['bgScrub'] = material('bgScrub', '#9c9a62', 0.9, vary='#8a8a55', vary_scale=40, bump=0.3, bump_scale=200)
M['bgPaving'] = material('bgPaving', '#e7e0d1', 0.75, vary='#dbd3c3', vary_scale=50, bump=0.15, bump_scale=300)
M['bgWall'] = material('bgWall', '#e3d8c2', 0.8, vary='#d6cab2', vary_scale=50, bump=0.25, bump_scale=400)
M['bgMarble'] = material('bgMarble', '#f2efe8', 0.45, vary='#e8e4dc', vary_scale=30)
M['bgGranite'] = material('bgGranite', '#c49c8e', 0.35, vary='#b88f81', vary_scale=80)
M['bgDark'] = material('bgDark', '#2b3330', 0.6)
M['bgPine'] = material('bgPine', '#3d5a2e', 0.85, vary='#4a6a36', vary_scale=40, bump=0.4, bump_scale=300)
M['bgHouse'] = [material(f'bgHouse{i}', c, 0.8, vary=v, vary_scale=50) for i, (c, v) in
                enumerate((('#ece6d8', '#e0d9ca'), ('#e2d6bf', '#d6c9b1'), ('#f3efe6', '#e8e3d8')))]
bpy.data.objects['turf'].data.materials[0] = M['bgScrub']

S = 0.0166              # metres to the tile's units
Z0 = G + 0.002
RC = (PLINTH_R - 0.006) / S
RS, W, N, DZ, ZS = 26.0, 17.0, 3, 5.5, 26.0     # the shrine terrace's radius, the terraces' depth and rise, the shrine's level
AL = 38.0               # each garden's half angle
RG = RS + W * N         # where the gardens end
TURN = -20.0


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def angdiff(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def sector(u, v):
    """+1 in the gardens above the shrine, -1 below, 0 outside."""
    a = math.degrees(math.atan2(v, u)) % 360.0
    if angdiff(a, 90.0) <= AL:
        return 1
    if angdiff(a, 270.0) <= AL:
        return -1
    return 0


def hill(u, v):
    off = 5.66 * (1.0 - 2.0 * sst(-26.0, 26.0, v))
    return max(1.0, ZS + off + 0.41 * v - 0.001 * u * u)


def level(u, v):
    """The ground's height in metres (before the fade at the rim)."""
    r = math.hypot(u, v)
    if r <= RS:
        return ZS
    s = sector(u, v)
    if s == 0:
        return hill(u, v)
    k = min(N + 1, int(math.ceil((r - RS) / W)))
    return ZS + s * DZ * k


def hgt(u, v):
    return level(u, v) * (1.0 - sst(RC - 2.6, RC - 0.4, math.hypot(u, v)))


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def window(x, y, z, w, h, n, shape='round', into=None):
    q = P(x, y, z)
    (WIN if into is None else into).append((q.x, q.y, q.z, w * S, h * S, n, shape))


BEFORE = set(bpy.data.objects)
WIN = []
walls, marble, steps = bmesh.new(), bmesh.new(), bmesh.new()

# ------------------------------------------------------------------ the terraces' walls, with their parapets
STAIR = 3.0
for s in (-1, 1):
    ac = 90.0 if s > 0 else 270.0
    for j in range(N + 1):
        rb = RS + W * j
        lo, hi = sorted((ZS + s * DZ * j, ZS + s * DZ * (j + 1)))
        n = int(2 * AL / 0.8)
        for i in range(n):
            a0, a1 = math.radians(ac - AL + 2 * AL * i / n), math.radians(ac - AL + 2 * AL * (i + 1) / n)
            if abs(rb * math.cos((a0 + a1) / 2)) < STAIR + 0.4:
                continue
            pts = [(r * math.cos(a), r * math.sin(a)) for r, a in ((rb - 0.6, a0), (rb - 0.6, a1), (rb + 0.6, a1), (rb + 0.6, a0))]
            prism(walls, pts, lo - 0.8, hi + 1.0)
    for e in (-1, 1):                                                       # the gardens' sides
        a = math.radians(ac + e * AL)
        d, nb = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        rs = [RS - 0.6] + [RS + W * j for j in range(1, N + 1)] + [RC - 1.2]
        for ra, rb in zip(rs, rs[1:]):
            m = max(1, int((rb - ra) / 2.0))
            for i in range(m):
                r0, r1 = ra + (rb - ra) * i / m, ra + (rb - ra) * (i + 1) / m
                rm = (r0 + r1) / 2
                inner = ZS + s * DZ * min(N + 1, int(math.ceil((rm - RS) / W))) if rm > RS else ZS
                h0 = [hill(r * d[0] + nb[0] * k, r * d[1] + nb[1] * k) for r in (r0, r1) for k in (-1.5, 1.5)]
                lo, hi = min([inner] + h0), max([inner] + h0)
                if hi - lo < 0.3:
                    continue
                pts = [(r * d[0] + nb[0] * k, r * d[1] + nb[1] * k) for r, k in ((r0, -0.7), (r1, -0.7), (r1, 0.7), (r0, 0.7))]
                fade = 1.0 - sst(RC - 2.6, RC - 0.4, r1)
                prism(walls, pts, lo * fade - 0.8, hi * fade + 1.0)

# ------------------------------------------------------------------ the stair up the middle, with urns at its heads
URNS = []
for s in (-1, 1):
    for j in range(N + 1):
        rb = RS + W * j
        zin, zout = ZS + s * DZ * j, ZS + s * DZ * (j + 1)
        rise = zout - zin
        n = max(2, int(round(abs(rise) / 0.5)))
        tr = 0.72
        for i in range(n - 1):
            # below the shrine the steps run down outwards from the wall; above it, up towards the wall
            if s < 0:
                r0, r1, top = rb + i * tr, rb + (i + 1) * tr, zin - (i + 1) * abs(rise) / n
            else:
                r0, r1, top = rb - (i + 1) * tr, rb - i * tr, zout - (i + 1) * rise / n
            y0, y1 = sorted((s * r0, s * r1))
            mbox(steps, -STAIR - 0.05, STAIR + 0.05, y0, y1, min(zin, zout) - 0.6, top)
        L = (n - 1) * tr
        ya, yb = sorted((s * rb, s * (rb + L) if s < 0 else s * (rb - L)))
        hiz, loz = max(zin, zout), min(zin, zout)
        for x in (-1, 1):                                                   # its sloping cheeks
            far, near = ya, yb
            quad = [(near, loz - 0.6), (far, loz - 0.6), (far, loz + 1.0), (near, hiz + 1.0)]
            xa, xb = sorted((x * (STAIR - 0.0), x * (STAIR + 0.7)))
            vs0 = [walls.verts.new(P(xa, y, z)) for y, z in quad]
            vs1 = [walls.verts.new(P(xb, y, z)) for y, z in quad]
            add_prism(walls, vs0, vs1)
        URNS += [(x * (STAIR + 1.4), s * (rb - 1.6) if s < 0 else s * (rb + 1.6), hiz) for x in (-1, 1)]
for i, (x, y, z) in enumerate(URNS):
    mbox(marble, x - 0.55, x + 0.55, y - 0.55, y + 0.55, z - 0.4, z + 1.1)
    lathe(f'urn{i}', M['bgMarble'], [(r * S, h * S) for r, h in ((0.25, 0.0), (0.45, 0.2), (0.6, 0.7), (0.4, 1.1), (0.5, 1.3), (0.0, 1.35))], P(x, y, z + 1.1), segs=14, smooth=True)

# ------------------------------------------------------------------ the Shrine of the Báb
Z = ZS
for j, h in enumerate((16.9, 16.3, 15.7)):                                  # its platform and steps
    mbox(marble, -h, h, -h, h, Z - 1.0, Z + 0.4 * (j + 1))
ZP = Z + 1.2
A, NB = 13.2, 8
ring = []
for side in range(4):
    for i in range(NB):
        t = -A + 2 * A * i / NB
        ring.append({0: (t, -A), 1: (A, t), 2: (-t, A), 3: (-A, -t)}[side])
ring.append(ring[0])
CH = 6.6
for i, (x, y) in enumerate(ring[:-1]):
    column(f'col{i}', M['bgGranite'], x * S, y * S, P(0, 0, ZP).z, CH * S, 0.42 * S, cap_mat=M['bgMarble'], segs=14)
arcade_path('arcade', M['bgMarble'], [(x * S, y * S) for x, y in ring], 0.9 * S, P(0, 0, ZP + CH).z, 3.0 * S, 1.45 * S, inward=True, closed_center=(0.0, 0.0))
ZT = ZP + CH + 3.0
mbox(marble, -A + 0.2, A - 0.2, -A + 0.2, A - 0.2, ZT - 0.35, ZT + 0.05)          # the loggia's roof
mbox(marble, -A - 0.25, A + 0.25, -A - 0.25, -A + 0.35, ZT, ZT + 1.1)           # the parapet
mbox(marble, -A - 0.25, A + 0.25, A - 0.35, A + 0.25, ZT, ZT + 1.1)
mbox(marble, -A - 0.25, -A + 0.35, -A + 0.35, A - 0.35, ZT, ZT + 1.1)
mbox(marble, A - 0.35, A + 0.25, -A + 0.35, A - 0.35, ZT, ZT + 1.1)
FIN = [(sx * A, sy * A) for sx in (-1, 1) for sy in (-1, 1)] + [(0.0, -A), (0.0, A), (-A, 0.0), (A, 0.0)]
for i, (x, y) in enumerate(FIN):
    mbox(marble, x - 0.5, x + 0.5, y - 0.5, y + 0.5, ZT + 1.1, ZT + 1.6)
    lathe(f'finial{i}', M['bgMarble'], [(r * S, h * S) for r, h in ((0.35, 0.0), (0.55, 0.4), (0.4, 0.9), (0.15, 1.4), (0.0, 1.6))], P(x, y, ZT + 1.6), segs=12, smooth=True)
IB = 9.6
mbox(marble, -IB, IB, -IB, IB, ZP - 0.2, ZT + 0.6)                         # the old shrine inside the arcade
for n, (x, y) in (((0, -1), (0, -IB)), ((-1, 0), (-IB, 0)), ((1, 0), (IB, 0))):
    for t in (-5.0, 0.0, 5.0):
        px, py = (x + t, y) if n[1] else (x, y + t)
        window(px, py, ZP + 1.0, 1.8 if t else 2.4, 4.6 if t else 5.4, n)
ZO, RO = ZT + 0.6, 7.6
oct8 = [(RO * math.cos(math.radians(22.5 + 45 * k)), RO * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
prism(marble, oct8, ZO - 0.5, ZO + 7.5)
prism(marble, [(x * 1.06, y * 1.06) for x, y in oct8], ZO + 7.5, ZO + 8.1)
for k in range(8):
    a = math.radians(45 * k)
    cx, cy = RO * 0.924 * math.cos(a), RO * 0.924 * math.sin(a)
    window(cx, cy, ZO + 1.0, 2.0, 5.4, (math.cos(a), math.sin(a)))
    px, py = oct8[k]
    mbox(marble, px - 0.35, px + 0.35, py - 0.35, py + 0.35, ZO - 0.5, ZO + 9.6)
    cylinder(f'pinnacle{k}', M['gold'], 0.4 * S, 1.3 * S, P(px, py, ZO + 9.6), segs=8, r2=0.0)
ZD = ZO + 8.1
cylinder('drum', M['bgMarble'], 5.4 * S, 9.0 * S, P(0, 0, ZD), segs=48)
cylinder('drumcornice', M['bgMarble'], 5.85 * S, 0.7 * S, P(0, 0, ZD + 9.0), segs=48)
for k in range(18):
    a = 2 * math.pi * k / 18
    window(5.4 * math.cos(a), 5.4 * math.sin(a), ZD + 1.5, 0.9, 5.6, (math.cos(a), math.sin(a)))
ZM = ZD + 9.7
lathe('dome', M['gold'], [(r * S, h * S) for r, h in ((5.6, 0.0), (5.85, 1.2), (5.7, 2.8), (5.0, 4.6), (3.8, 6.4), (2.2, 7.9), (0.95, 8.8), (0.9, 9.0))], P(0, 0, ZM), segs=64, smooth=True)
cylinder('lantern', M['bgMarble'], 0.95 * S, 2.0 * S, P(0, 0, ZM + 9.0), segs=16)
for k in range(6):
    a = 2 * math.pi * k / 6
    window(0.95 * math.cos(a), 0.95 * math.sin(a), ZM + 9.3, 0.5, 1.3, (math.cos(a), math.sin(a)))
lathe('lanterncap', M['gold'], [(r * S, h * S) for r, h in ((1.15, 0.0), (0.9, 0.6), (0.3, 1.4), (0.08, 2.4), (0.0, 2.5))], P(0, 0, ZM + 11.0), segs=16, smooth=True)

finish('walls', walls, M['bgWall'], smooth_sides=False)
finish('marble', marble, M['bgMarble'], smooth_sides=False)
finish('steps', steps, M['bgWall'], smooth_sides=False)
windows('openings', M['bgDark'], WIN, depth=0.5 * S)


# ------------------------------------------------------------------ the ground: lawns, flowers, red paths, paving, the hillside
def ground(x, y):
    return hgt(x / S, y / S) * S


def pick(z, nz, x, y):
    u, v = x / S, y / S
    r = math.hypot(u, v)
    if r <= RS:
        if r < 19.0:
            return 4
        if abs(u) < 2.5 or abs(v) < 2.5 or r > RS - 2.0:
            return 1
        return 0
    s = sector(u, v)
    if s == 0:
        return 3
    if r > RG:
        return 4
    k = int(math.ceil((r - RS) / W))
    fi, fo = r - (RS + W * (k - 1)), RS + W * k - r
    if abs(u) < STAIR + 0.5 or min(fi, fo) < 2.3:
        return 1
    if min(fi, fo) < 3.9:
        return 2
    a = math.degrees(math.atan2(v, u)) % 360.0
    off = angdiff(a, 90.0 if s > 0 else 270.0)
    if off > AL - math.degrees(2.4 / r):
        return 1
    for p in (13.0, 26.0):
        if abs(off - p) < math.degrees(1.0 / r):
            return 1
    if abs(off - 6.5) < math.degrees(0.9 / r) or abs(off - 19.5) < math.degrees(0.9 / r) or abs(off - 32.0) < math.degrees(0.9 / r):
        return 2 if abs(fi - W / 2) > 4.0 else 0
    return 0


terrain('ground', ground, [M['bgLawn'], M['bgGravel'], M['bgFlowers'], M['bgScrub'], M['bgPaving']], pick, rings=240, segs=1080)

# ------------------------------------------------------------------ cypresses, round shrubs and palms in the gardens; pines and houses on the hillside
cyp = []
SHRUBS = []
for s in (-1, 1):
    ac = 90.0 if s > 0 else 270.0
    for k in range(1, N + 1):
        r0 = RS + W * (k - 1)
        z = ZS + s * DZ * k
        for f in (W * 0.35, W * 0.65):
            for x in (-1, 1):
                r = r0 + f
                cyp.append((x * 6.0, s * math.sqrt(max(0.0, r * r - 36.0)), z, 9.5))
        for off in (AL - 3.0,):
            for x in (-1, 1):
                a = math.radians(ac + x * off)
                for f in (W * 0.25, W * 0.75):
                    r = r0 + f
                    cyp.append((r * math.cos(a), r * math.sin(a), z, 8.5))
        for off in (13.0, 26.0):
            for x in (-1, 1):
                a = math.radians(ac + x * off)
                for f in (4.6, W - 4.6):
                    r = r0 + f
                    SHRUBS.append((r * math.cos(a), r * math.sin(a), z))
for i, (x, y, z, h) in enumerate(cyp):
    q = P(x, y, z)
    cypress(f'cypress{i}', q.x, q.y, h * S, 1.2 * S, z=q.z)
blob_cloud('shrubs', M['leafDark'], [((P(x, y, z + 0.9).x, P(x, y, z + 0.9).y, P(x, y, z + 0.9).z), 1.3 * S, 0.8) for x, y, z in SHRUBS], subdivisions=2)
for i, (x, y) in enumerate(((-22.0, -9.0), (22.0, -9.0), (-22.0, 9.0), (22.0, 9.0))):
    q = P(x, y, ZS)
    cylinder(f'palmtrunk{i}', M['trunk'], 0.35 * S, 13.0 * S, (q.x, q.y, q.z), segs=10, r2=0.25 * S)
    blob_cloud(f'palmcrown{i}', M['leaf'], [((q.x + 1.6 * S * math.cos(t), q.y + 1.6 * S * math.sin(t), q.z + 12.6 * S), 1.7 * S, 0.45) for t in [2 * math.pi * j / 6 for j in range(6)]] + [((q.x, q.y, q.z + 13.2 * S), 1.3 * S, 0.7)], subdivisions=2)
trunks = bmesh.new()
PINES, houses = [], [bmesh.new() for _ in M['bgHouse']]
NW = len(WIN)
spots = []
for tries in range(20000):
    if len(spots) >= 11:
        break
    u, v = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    w, d = rng.uniform(11.0, 16.0), rng.uniform(9.0, 13.0)
    cs = [(u + sx * w / 2, v + sy * d / 2) for sx in (-1, 1) for sy in (-1, 1)]
    if max(math.hypot(x, y) for x, y in cs) > RC - 1.5 or any(sector(x, y) != 0 or math.hypot(x, y) < RS + 4.0 for x, y in cs + [(u, v)]):
        continue
    if any(sector(x + dx, y + dy) != 0 for x, y in cs for dx, dy in ((12, 0), (-12, 0), (0, 12), (0, -12))) or abs(u) < 50.0:
        continue
    if any(abs(u - a) < (w + c) / 2 + 9.0 and abs(v - b) < (d + e) / 2 + 9.0 for a, b, c, e in spots):
        continue
    spots.append((u, v, w, d))
for i, (u, v, w, d) in enumerate(spots):
    gs = [hgt(x, y) for x, y in ((u - w / 2, v - d / 2), (u + w / 2, v + d / 2), (u - w / 2, v + d / 2), (u + w / 2, v - d / 2))]
    h = rng.choice((7.0, 9.0, 11.0))
    mbox(houses[i % len(houses)], u - w / 2, u + w / 2, v - d / 2, v + d / 2, min(gs) - 1.0, max(gs) + h)
    mbox(houses[(i + 1) % len(houses)], u - w / 2 + 1.0, u - w / 2 + 4.0, v - d / 2 + 1.0, v - d / 2 + 4.0, max(gs) + h, max(gs) + h + 2.6)
    for z in [max(gs) + h - 2.6 - 3.1 * m for m in range(int(h / 3.1))]:
        if z < min(gs) + 0.8:
            break
        for t in (-0.32, -0.11, 0.11, 0.32):
            window(u + w * t, v - d / 2, z, 1.4, 1.5, (0, -1), 'rect')
        window(u - w / 2 if u < 0 else u + w / 2, v, z, 1.4, 1.5, (-1, 0) if u < 0 else (1, 0), 'rect')
for tries in range(20000):
    if len(PINES) >= 200:
        break
    u, v = rng.uniform(-RC, RC), rng.uniform(-RC, RC)
    if math.hypot(u, v) > RC - 4.0 or sector(u, v) != 0 or math.hypot(u, v) < RS + 3.0:
        continue
    if any(sector(u + dx, v + dy) != 0 for dx, dy in ((4, 0), (-4, 0), (0, 4), (0, -4))):
        continue
    if any(abs(u - a) < (w + 4.0) / 2 and abs(v - b) < (d + 4.0) / 2 for a, b, w, d in spots):
        continue
    PINES.append((u, v, rng.uniform(7.0, 11.0)))
for u, v, h in PINES:
    g = hgt(u, v)
    bmesh.ops.create_cone(trunks, cap_ends=True, segments=6, radius1=0.35 * S, radius2=0.25 * S, depth=h * 0.75 * S,
                          matrix=Matrix.Translation(P(u, v, g + h * 0.375)))
blob_cloud('pines', M['bgPine'], [((P(u, v, hgt(u, v) + h * 0.8).x, P(u, v, 0).y, P(u, v, hgt(u, v) + h * 0.8).z), rng.uniform(2.6, 3.6) * S, 0.5) for u, v, h in PINES], subdivisions=2)
finish('pinetrunks', trunks, M['trunk'], smooth_sides=False)
for i, bm in enumerate(houses):
    finish(f'houses{i}', bm, M['bgHouse'][i], smooth_sides=False)
windows('houseopenings', M['bgDark'], WIN[NW:], depth=0.4 * S)

# ------------------------------------------------------------------ people on the paths
SHIRTS = ('red', 'yellow', 'white', 'blue', 'green', 'denim')
for i, (u, v) in enumerate(((1.5, -21.0), (-1.2, -19.5), (5.0, -36.0), (-1.0, -53.0), (1.6, -71.0), (-20.0, 4.0), (19.0, -3.0), (10.0, -17.5),
                            (-12.0, -40.0), (14.0, -57.0), (6.0, -83.0), (-4.6, 38.0), (4.8, 52.0), (-8.0, 29.0))):
    q = P(u, v, hgt(u, v))
    person(f'visitor{i}', q.x, q.y, rng.uniform(0, 2 * math.pi), SHIRTS[i % len(SHIRTS)], scale=1.75 * S / 0.075 * 1.5, z=q.z)

R = Matrix.Rotation(math.radians(TURN), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('bahai-gardens')
