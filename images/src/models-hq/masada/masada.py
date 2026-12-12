# Masada in the high-quality look (hq.py), laid out in metres (its height and the plain round it drawn
# closer, to fit), seen from the north: Herod's fortress on its flat-topped rock above the Judaean
# desert, the sheer cliffs in bands of ochre and brown stone over their slopes of scree; on the
# northern tip the Northern Palace stepping down the rock on its three terraces, the round pavilion on
# the middle one and the colonnaded hall on the lowest; on top the casemate wall round the rim with its
# towers, the long storerooms, the bathhouse, the Western Palace, the synagogue, the church and the
# columbarium; the Roman siege ramp rising against the western cliff, the Roman camps and the siege
# wall on the plain; the snake path zigzagging up the eastern side and the cable car to its top
# station; the road, the visitor centre, acacias, and the Dead Sea's pale blue water with salt on its
# shore and the evaporation ponds beyond.
# Run: blender -b --factory-startup -P masada.py -- masada-1024.png 1024 masada.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='sand')
rng = random.Random(73)
M['sea'] = material('deadSea', '#79b9be', 0.08, vary='#8cc6c6', vary_scale=3, bump=0.03, bump_scale=40, coat=0.7)
M['cliff'] = layered('masadaCliff', ['#b88b5c', '#caa070', '#a97c51', '#c3976a', '#b2855a'], scale=40.0, distortion=1.4, rough=0.9, bump=0.45, bump_scale=60, detail=2.0)
M['scree'] = material('masadaScree', '#c6a87e', 0.9, vary='#b59670', vary_scale=4, bump=0.45, bump_scale=70)
M['desert'] = material('judaeanDesert', '#dccdaf', 0.9, vary='#cfbf9f', vary_scale=4, bump=0.25, bump_scale=200)
M['top'] = material('masadaTop', '#dfcfaa', 0.9, vary='#d2c19b', vary_scale=6, bump=0.2, bump_scale=300)
M['ruin'] = material('masadaRuin', '#a3825c', 0.85, vary='#937452', vary_scale=20, bump=0.15, bump_scale=200)
M['ruinLight'] = material('masadaRuinLight', '#cdb08a', 0.8, vary='#bfa27c', vary_scale=20, bump=0.12, bump_scale=200)
M['paving'] = material('masadaPaving', '#e6d9bd', 0.8, vary='#d9cbad', vary_scale=20)
M['salt'] = material('deadSeaSalt', '#f3f1ea', 0.6, vary='#e7e4da', vary_scale=8, bump=0.2, bump_scale=200)
M['saltFlat'] = material('saltFlat', '#ebe4d2', 0.8, vary='#e0d8c3', vary_scale=6, bump=0.1, bump_scale=200)
M['pond'] = material('evaporationPond', '#5fc2bd', 0.1, vary='#74ccc4', vary_scale=4, coat=0.6)
M['asphalt'] = material('masadaRoad', '#6e6c69', 0.85)
M['concrete'] = material('masadaConcrete', '#e9e3d6', 0.7)
M['cabin'] = material('cableCabin', '#d8452e', 0.45, coat=0.3)
M['cable'] = material('cableSteel', '#3b3d40', 0.4, metallic=0.6)
M['acacia'] = material('acacia', '#7d9a4a', 0.85, vary='#6f8c40', vary_scale=14, bump=0.35, bump_scale=90)
M['pathStone'] = material('snakePath', '#e7d8b6', 0.85)
bpy.data.objects['turf'].data.materials[0] = M['desert']

S = 0.0038             # metres to the tile's units
YO = 0.0
Z0 = G + 0.004
R_MAX = (PLINTH_R - 0.05) / S
TOP, ZF = 140.0, 55.0  # the summit and the foot of the sheer cliffs


def P(x, y, z):
    return Vector((x * S, (y + YO) * S, Z0 + z * S))


def smooth(e0, e1, v):
    t = min(1.0, max(0.0, (v - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def chaikin(pts, n):
    for _ in range(n):
        out = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            out += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        pts = out
    return pts


# the summit's edge (x to the west, y to the south; the northern tip towards the camera)
BASE_OUT = [(8, -262), (40, -215), (78, -150), (112, -80), (132, -10), (138, 60), (124, 135), (92, 200), (48, 250), (6, 268), (-36, 248),
            (-78, 196), (-112, 128), (-134, 52), (-140, -24), (-122, -96), (-90, -160), (-56, -212), (-22, -248)]
OUT = chaikin(BASE_OUT, 3)
N = len(OUT)
CX0, CY0 = sum(p[0] for p in OUT) / N, sum(p[1] for p in OUT) / N


def normals(pts):
    out = []
    n = len(pts)
    for i in range(n):
        (ax, ay), (bx, by) = pts[i - 1], pts[(i + 1) % n]
        l = math.hypot(bx - ax, by - ay)
        nx, ny = (by - ay) / l, -(bx - ax) / l
        if (pts[i][0] - CX0) * nx + (pts[i][1] - CY0) * ny < 0:
            nx, ny = -nx, -ny
        out.append((nx, ny))
    return out


NRM = normals(OUT)
TIP = min(range(N), key=lambda i: OUT[i][1])
COARSE = chaikin(BASE_OUT, 2)
SEGS = [(COARSE[i], COARSE[(i + 1) % len(COARSE)]) for i in range(len(COARSE))]


def outline_distance(x, y):
    """Signed distance from the summit's edge: negative inside."""
    best = 1e9
    inside = False
    for (ax, ay), (bx, by) in SEGS:
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, (x - ax - t * dx) ** 2 + (y - ay - t * dy) ** 2)
        if (ay > y) != (by > y) and x < ax + (y - ay) * dx / dy:
            inside = not inside
    d = math.sqrt(best)
    return -d if inside else d


def shore(y):
    """The Dead Sea's shore on the east (x below it is water), drawn back to land beyond the ponds."""
    return -262.0 + 12.0 * math.sin(y / 60.0 + 1.0) - 300.0 * smooth(40.0, 90.0, y)


RAMP_A, RAMP_B = (130.0, 30.0), (350.0, 78.0)
HILLS = ((200.0, -300.0, 16.0, 55.0), (310.0, 170.0, 22.0, 60.0), (-150.0, -330.0, 12.0, 45.0), (210.0, 270.0, 20.0, 55.0), (-40.0, 360.0, 18.0, 60.0), (330.0, -150.0, 10.0, 40.0))


def ramp(x, y):
    (ax, ay), (bx, by) = RAMP_A, RAMP_B
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    t = ((x - ax) * dx + (y - ay) * dy) / l2
    if t < -0.05 or t > 1.0:
        return -1e9
    t = max(0.0, t)
    perp = abs((x - ax) * dy - (y - ay) * dx) / math.sqrt(l2)
    crest = (TOP - 22.0) - (TOP - 26.0) * t ** 0.9
    return crest - max(0.0, perp - 5.0) * 1.1


def parts(x, y):
    """(the plain's height, the scree's, the ramp's) at (x, y) in metres."""
    d = outline_distance(x, y)
    h0 = 2.5 + 1.2 * math.sin(x / 37.0) * math.cos(y / 51.0) + 0.8 * math.sin(x / 13.0 + y / 17.0)
    for hx, hy, hh, hs in HILLS:
        h0 += hh * math.exp(-((x - hx) ** 2 + (y - hy) ** 2) / (hs * hs))
    h0 = h0 * (1.0 - smooth(-232.0, -246.0, x) * smooth(40.0, 60.0, y)) + 0.3 * smooth(-232.0, -246.0, x) * smooth(40.0, 60.0, y)
    L = 90.0 + 60.0 * smooth(-40.0, -140.0, x)
    if d < 14.0:
        talus = ZF + (14.0 - d) * 0.8
    else:
        talus = ZF * (1.0 - smooth(0.0, 1.0, (d - 14.0) / L)) ** 1.5
    tx, ty = OUT[TIP]
    talus += 52.0 * math.exp(-((x - tx) ** 2 + (y - ty + 30.0) ** 2) / (40.0 ** 2))
    return h0, talus, ramp(x, y)


def ground(x, y):
    """The plain, the scree round the cliffs, the ramp, and the sea floor, in metres."""
    if x < shore(y) - 6.0:
        return -1.0
    h0, talus, rp = parts(x, y)
    h = min(TOP - 8.0, max(h0 + talus, rp))
    if x < shore(y):
        f = smooth(shore(y) - 6.0, shore(y), x)
        return h * f - 1.0 * (1.0 - f)
    r = math.hypot(x, y + YO)
    return h * smooth(R_MAX - 1.0, R_MAX - 18.0, r)


BEFORE = set(bpy.data.objects)


def H(x, y):
    return (Z0 - G) + ground(x / S, y / S - YO) * S


def pick(z, nz, x, y):
    px, py = x / S, y / S - YO
    if px < shore(py):
        return 0
    if px < -240.0 and py > 40.0 and z < 5.0 * S + 0.004:
        return 3
    h0, talus, rp = parts(px, py)
    if talus > 6.0 or rp > h0 + talus or (h0 > 9.0 and nz < 0.93):
        return 2
    return 0


terrain('desert', H, [M['desert'], M['desert'], M['scree'], M['saltFlat']], pick, rings=170, segs=520)
sea = [(shore(y), y) for y in [-420.0 + 6.0 * k for k in range(80)] if y < 60.0] + [(-420.0, 60.0), (-420.0, -420.0)]
slab('sea', M['sea'], [tuple(P(x, y, 0).xy) for x, y in sea], G - 0.002, Z0 - 0.3 * S, margin=0.012)

# ------------------------------------------------------------------ the rock: its cliffs in bands of stone, the summit and the palace's terraces
MID, LOW = TOP - 20.0, TOP - 38.0           # the Northern Palace's middle and lower terraces
LEVELS = (-4.0, 12.0, 28.0, 42.0, ZF, 64.0, 72.0, 80.0, 88.0, LOW - 0.5, LOW, 108.0, MID - 0.5, MID, 126.0, 132.0, 136.0, 138.5, TOP)


def tip_weight(i, z=TOP):
    di = min(abs(i - TIP), N - abs(i - TIP))
    w = 4.2 + max(0.0, LOW - z) / 9.0       # the spur widens as it falls, so it reads as a ridge, not a pillar
    return math.exp(-(di / w) ** 2)


def cliff_off(i, z):
    base = 12.0 * (TOP - z) / (TOP - ZF) if z >= ZF else 12.0 + (ZF - z) * 0.25
    k = 0.0 if z >= TOP - 0.01 else (0.35 if z > TOP - 2.0 else 1.0)
    noise = 3.4 * math.sin(i * 0.61) + 2.2 * math.sin(i * 1.7 + 1.3) + 1.4 * math.sin(i * 3.9 + 0.4) + 0.8 * math.sin(i * 7.7 + z * 0.13)
    ledge = 1.2 * math.sin(z * 0.45 + i * 0.2)
    ext = tip_weight(i, z) * ((16.0 if z < MID else 0.0) + (18.0 + max(0.0, LOW - z) * 0.12 if z < LOW else 0.0))
    return base + k * (noise + 3.6 + ledge) + ext


rings = []
for z in LEVELS:
    rings.append([P(OUT[i][0] + NRM[i][0] * cliff_off(i, z), OUT[i][1] + NRM[i][1] * cliff_off(i, z), z) for i in range(N)])
loft('cliffs', M['cliff'], rings, cap=True, smooth=False)
slab('summit', M['top'], [tuple(P(x, y, 0).xy) for x, y in OUT], Z0 + (TOP - 2.0) * S, Z0 + (TOP + 0.3) * S)
ZT = TOP + 0.3                  # the summit's ground
TX, TY = OUT[TIP]
TN = NRM[TIP]

GLASS, DARK = [], []


def win(x, y, z, w, h, nrm, shape='rect', kind='dark'):
    c = P(x, y, 0)
    (DARK if kind == 'dark' else GLASS).append((c.x, c.y, Z0 + z * S, w * S, h * S, nrm, shape))


def obox(bm, x, y, z0, z1, wu, wv, ang=0.0):
    m = Matrix.Translation(P(x, y, (z0 + z1) / 2)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((wu * S, wv * S, (z1 - z0) * S, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def cone(bm, x, y, z0, z1, r0, r1, segs=12):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r0 * S, radius2=r1 * S, depth=(z1 - z0) * S, matrix=Matrix.Translation(P(x, y, (z0 + z1) / 2)))


def ring_walls(bm, x, y, z0, z1, r0, r1, n=32, a0=0.0, a1=2 * math.pi):
    pts_in = [(x + r0 * math.cos(a0 + (a1 - a0) * k / n), y + r0 * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    pts_out = [(x + r1 * math.cos(a0 + (a1 - a0) * k / n), y + r1 * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n, -1, -1)]
    pts = pts_in + pts_out
    add_prism(bm, [bm.verts.new(P(px, py, z0)) for px, py in pts], [bm.verts.new(P(px, py, z1)) for px, py in pts])


def room_block(bm, x0, x1, y0, y1, z, h, wall=1.6, inner=()):
    """A ruined block of rooms: its outer walls and the inner walls given as (x0, y0, x1, y1)."""
    for a, b, c, d in ((x0, y0, x1, y0), (x0, y1, x1, y1), (x0, y0, x0, y1), (x1, y0, x1, y1)) + tuple(inner):
        ln = math.hypot(c - a, d - b)
        ang = math.atan2(d - b, c - a)
        obox(bm, (a + c) / 2, (b + d) / 2, z - 0.5, z + h * rng.uniform(0.75, 1.0), ln + wall, wall, ang)


# ------------------------------------------------------------------ on the summit: the casemate wall and the buildings
RUIN, LIGHT = bmesh.new(), bmesh.new()
INSET = 4.5
k = 0
while k < N:
    i, j = k, (k + 1) % N
    a = (OUT[i][0] - NRM[i][0] * INSET, OUT[i][1] - NRM[i][1] * INSET)
    b = (OUT[j][0] - NRM[j][0] * INSET, OUT[j][1] - NRM[j][1] * INSET)
    if not (a[1] < -232.0) and rng.random() < 0.88:
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        obox(RUIN, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, ZT - 0.5, ZT + rng.uniform(2.2, 3.8), ln + 0.8, 4.0, math.atan2(b[1] - a[1], b[0] - a[0]))
    if k % 4 == 0 and not (a[1] < -232.0):
        obox(LIGHT, a[0], a[1], ZT - 0.5, ZT + 5.2, 7.5, 6.0, math.atan2(NRM[i][1], NRM[i][0]))
    k += 1
# the Northern Palace's upper terrace on the tip
room_block(RUIN, -2.0, 26.0, -238.0, -214.0, ZT, 4.5, inner=((12.0, -238.0, 12.0, -214.0), (-2.0, -226.0, 26.0, -226.0)))
ring_walls(LIGHT, 11.0, -238.0, ZT - 0.5, ZT + 3.0, 8.0, 9.4, n=20, a0=math.pi, a1=2 * math.pi)
# the storerooms: long narrow rooms side by side
for kk in range(9):
    y = -200.0 + 4.6 * kk
    obox(RUIN, 2.0, y, ZT - 0.5, ZT + rng.uniform(2.6, 3.6), 30.0, 1.5)
obox(RUIN, -13.0, -181.6, ZT - 0.5, ZT + 3.4, 1.5, 38.0)
obox(RUIN, 17.0, -181.6, ZT - 0.5, ZT + 3.4, 1.5, 38.0)
# the bathhouse, the Western Palace, the synagogue, the church, the small palaces, the columbarium
room_block(RUIN, -42.0, -22.0, -158.0, -140.0, ZT, 5.0, inner=((-32.0, -158.0, -32.0, -140.0),))
room_block(RUIN, 76.0, 116.0, 6.0, 38.0, ZT, 4.5, inner=((76.0, 18.0, 96.0, 18.0), (96.0, 6.0, 96.0, 38.0), (104.0, 18.0, 116.0, 18.0), (86.0, 26.0, 96.0, 26.0)))
room_block(RUIN, 88.0, 104.0, -104.0, -90.0, ZT, 3.6)
room_block(RUIN, 30.0, 50.0, -78.0, -66.0, ZT, 4.2)
cone(RUIN, 50.0, -72.0, ZT - 0.5, ZT + 4.0, 5.2, 5.2, segs=16)
room_block(RUIN, 30.0, 52.0, 130.0, 148.0, ZT, 4.0, inner=((41.0, 130.0, 41.0, 148.0),))
room_block(RUIN, -62.0, -42.0, 92.0, 108.0, ZT, 4.0)
room_block(RUIN, -10.0, 8.0, 40.0, 54.0, ZT, 3.4)
room_block(RUIN, 50.0, 66.0, -20.0, -6.0, ZT, 3.2)
room_block(RUIN, -40.0, -24.0, -40.0, -26.0, ZT, 3.0)
ring_walls(LIGHT, -22.0, 198.0, ZT - 0.5, ZT + 6.0, 5.0, 6.6, n=20)
TAKEN = [(-2.0, 26.0, -238.0, -214.0), (-15.0, 19.0, -204.0, -160.0), (-42.0, -22.0, -158.0, -140.0), (76.0, 116.0, 6.0, 38.0), (88.0, 104.0, -104.0, -90.0),
         (30.0, 56.0, -78.0, -66.0), (30.0, 52.0, 130.0, 148.0), (-62.0, -42.0, 92.0, 108.0), (-10.0, 8.0, 40.0, 54.0), (50.0, 66.0, -20.0, -6.0), (-40.0, -24.0, -40.0, -26.0),
         (-30.0, -14.0, 190.0, 206.0), (4.0, 24.0, 220.0, 232.0), (54.0, 66.0, 199.0, 211.0), (-128.0, -108.0, -74.0, -58.0)]
placed = 0
for kk in range(400):
    if placed >= 34:
        break
    w, d = rng.uniform(10.0, 24.0), rng.uniform(8.0, 16.0)
    x, y = rng.uniform(-120.0, 120.0), rng.uniform(-200.0, 150.0)
    if outline_distance(x, y) > -(max(w, d) / 2 + 12.0):
        continue
    if any(x - w / 2 - 5 < b and x + w / 2 + 5 > a and y - d / 2 - 5 < dd and y + d / 2 + 5 > c for a, b, c, dd in TAKEN):
        continue
    TAKEN.append((x - w / 2, x + w / 2, y - d / 2, y + d / 2))
    inner = []
    if rng.random() < 0.7:
        inner.append((x, y - d / 2, x, y + d / 2))
    if rng.random() < 0.4:
        inner.append((x - w / 2, y, x + w / 2, y))
    room_block(RUIN, x - w / 2, x + w / 2, y - d / 2, y + d / 2, ZT, rng.uniform(3.6, 5.6), wall=2.0, inner=inner)
    placed += 1
for i in range(0, N, 2):            # the casemate's rooms: cross walls on its inner side
    if OUT[i][1] < -232.0:
        continue
    a = (OUT[i][0] - NRM[i][0] * 6.0, OUT[i][1] - NRM[i][1] * 6.0)
    b = (OUT[i][0] - NRM[i][0] * 11.0, OUT[i][1] - NRM[i][1] * 11.0)
    obox(RUIN, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, ZT - 0.5, ZT + rng.uniform(2.4, 3.6), 5.0, 1.6, math.atan2(NRM[i][1], NRM[i][0]))
finish('ruins', RUIN, M['ruin'], smooth_sides=False)
finish('ruinTowers', LIGHT, M['ruinLight'], smooth_sides=False)
slab('pool', M['water'], rect(14.0 * S, (226.0 + YO) * S, 16.0 * S, 9.0 * S), Z0 + (ZT - 0.6) * S, Z0 + (ZT + 0.05) * S)
M['dark'] = material('masadaDark', '#4a3826', 0.9)
slab('cistern', M['dark'], rect(60.0 * S, (205.0 + YO) * S, 7.0 * S, 4.5 * S), Z0 + (ZT - 0.5) * S, Z0 + (ZT + 0.08) * S)

# the Northern Palace's middle and lower terraces, on the rock's steps below the tip
MX, MY = TX + TN[0] * 11.0, TY + TN[1] * 11.0
LX, LY = TX + TN[0] * 30.0, TY + TN[1] * 30.0
lathe('terraceMiddle', M['paving'], [(9.5 * S, 0.0), (9.5 * S, 1.0 * S)], P(MX, MY, MID - 0.4), segs=32, sx=1.25, sy=0.75)
lathe('terraceLower', M['paving'], [(9.5 * S, 0.0), (9.5 * S, 1.0 * S)], P(LX, LY, LOW - 0.4), segs=32, sx=1.25, sy=0.8)
bm = bmesh.new()
ring_walls(bm, MX, MY, MID + 0.4, MID + 4.4, 5.6, 6.8, n=28)
ring_walls(bm, MX, MY, MID + 0.4, MID + 3.6, 2.6, 3.6, n=20)
obox(bm, LX, LY - 6.2 * TN[1] * -1.0, LOW + 0.4, LOW + 3.6, 15.0, 1.2)
finish('palaceTerraces', bm, M['ruinLight'], smooth_sides=False)
bm = bmesh.new()
for kk in range(6):
    for sy in (-1, 1):
        cone(bm, LX - 6.25 + 2.5 * kk, LY + sy * 5.0, LOW + 0.6, LOW + 5.4, 0.5, 0.45, segs=8)
for kk in range(1, 4):
    for sx in (-1, 1):
        cone(bm, LX + sx * 6.25, LY - 5.0 + 2.5 * kk, LOW + 0.6, LOW + 5.4, 0.5, 0.45, segs=8)
finish('palaceColumns', bm, M['ruinLight'], smooth_sides=True)
# the snake path's top gate and the cable car's top station
bm = bmesh.new()
obox(bm, -118.0, -66.0, ZT - 0.5, ZT + 6.5, 14.0, 9.0, math.atan2(NRM[0][1], NRM[0][0]) * 0.0 + 0.35)
finish('cableTop', bm, M['concrete'], smooth_sides=False)

# ------------------------------------------------------------------ the plain: the ramp's flanks, the camps, the siege wall
STONES = bmesh.new()


def wall_line(pts, h=1.8, w=1.6):
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / 10.0))
        for k in range(n):
            u0, u1 = k / n, (k + 1) / n
            x0, y0 = ax + (bx - ax) * u0, ay + (by - ay) * u0
            x1, y1 = ax + (bx - ax) * u1, ay + (by - ay) * u1
            g = min(ground(x0, y0), ground(x1, y1))
            if g < 0.0:
                continue
            obox(STONES, (x0 + x1) / 2, (y0 + y1) / 2, g - 1.0, g + h * rng.uniform(0.6, 1.0), math.hypot(x1 - x0, y1 - y0) + w, w, math.atan2(y1 - y0, x1 - x0))


def camp(x0, x1, y0, y1, rows):
    wall_line([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], h=2.4, w=2.2)
    for k in range(1, rows):
        y = y0 + (y1 - y0) * k / rows
        wall_line([(x0 + 6.0, y), ((x0 + x1) / 2 - 5.0, y)], h=0.9, w=1.0)
        wall_line([((x0 + x1) / 2 + 5.0, y), (x1 - 6.0, y)], h=0.9, w=1.0)


camp(205.0, 290.0, -150.0, -82.0, 6)
camp(-226.0, -160.0, -214.0, -184.0, 3)
wall_line([(-226.0, -214.0), (-160.0, -268.0), (-80.0, -322.0), (10.0, -346.0), (100.0, -322.0), (170.0, -262.0), (205.0, -150.0)])
wall_line([(290.0, -82.0), (318.0, 0.0), (318.0, 110.0)])
finish('stoneWalls', STONES, M['ruin'], smooth_sides=False)

# ------------------------------------------------------------------ the eastern side: the snake path, the cable car, the road and visitor centre
ROADX = -238.0
bm = bmesh.new()
rows = []
for y in [-400.0 + 6.0 * k for k in range(78)]:
    if math.hypot(ROADX, y + YO) < R_MAX - 4.0 and y < 70.0:
        rows.append([bm.verts.new(P(ROADX + dx, y, ground(ROADX + dx, y) + dz)) for dx, dz in ((-4.0, -0.4), (-4.0, 0.3), (4.0, 0.3), (4.0, -0.4))])
for a, b in zip(rows, rows[1:]):
    for k in range(4):
        bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
bm.faces.new(rows[0][::-1])
bm.faces.new(rows[-1])
finish('road', bm, M['asphalt'], smooth_sides=False)
pts = []
x, y = -214.0, -78.0
zig = [(-214.0, -78.0), (-196.0, -54.0), (-188.0, -76.0), (-174.0, -52.0), (-168.0, -74.0), (-158.0, -50.0), (-153.0, -70.0)]
tube('snakePath', M['pathStone'], [P(px, py, ground(px, py) + 0.9) for px, py in zig], 1.4 * S)
i0 = min(range(N), key=lambda i: (OUT[i][0] + 140.0) ** 2 + (OUT[i][1] + 62.0) ** 2)
climb = []
for kk, z in enumerate((40.0, 50.0, 60.0, 70.0, 80.0, 90.0, 99.5)):
    i = i0 + (1 if kk % 2 else -1)
    o = cliff_off(i, z) + 1.6
    climb.append(P(OUT[i][0] + NRM[i][0] * o, OUT[i][1] + NRM[i][1] * o, z))
tube('snakeClimb', M['pathStone'], climb, 1.3 * S)
TS = Vector((-118.0, -66.0, ZT + 5.5))
LS = Vector((-226.0, -104.0, ground(-226.0, -104.0) + 7.0))
for side in (-1.5, 1.5):
    pts = []
    for kk in range(21):
        t = kk / 20
        p = TS.lerp(LS, t)
        pts.append(P(p.x + side * 0.4, p.y + side, p.z - 10.0 * 4 * t * (1 - t)))
    tube(f'cable{side}', M['cable'], pts, 0.25 * S)
t = 0.38
p = TS.lerp(LS, t)
box('cabin', M['cabin'], P(p.x, p.y, p.z - 10.0 * 4 * t * (1 - t) - 2.4), (5.0 * S, 3.2 * S, 3.4 * S), bevel=0.4 * S)
bm = bmesh.new()
g = ground(-226.0, -104.0)
obox(bm, -226.0, -104.0, g - 1.5, g + 8.0, 12.0, 9.0, 0.35)
for x0, y0, w, d, h in ((-212.0, -130.0, 28.0, 16.0, 6.0), (-204.0, -150.0, 14.0, 12.0, 5.0)):
    g = min(ground(x0 + dx, y0 + dy) for dx in (-w / 2, w / 2) for dy in (-d / 2, d / 2))
    obox(bm, x0, y0, g - 1.5, g + h, w, d, 0.0)
finish('visitorCentre', bm, M['concrete'], smooth_sides=False)
gp = max(ground(-212.0 + dx, -172.0 + dy) for dx in (-12.0, 0.0, 12.0) for dy in (-8.0, 0.0, 8.0))
slab('parking', M['asphalt'], rect(-212.0 * S, (-172.0 + YO) * S, 24.0 * S, 16.0 * S), G - 0.002, Z0 + (gp + 0.3) * S)

# ------------------------------------------------------------------ the Dead Sea's salt and the evaporation ponds
salt = []
for kk in range(160):
    y = rng.uniform(-360.0, 40.0)
    x = shore(y) - rng.uniform(1.0, 12.0)
    if math.hypot(x, y + YO) < R_MAX - 8.0:
        r = rng.uniform(2.5, 7.0)
        salt.append((P(x, y, -0.4), r * S, 0.25))
blob_cloud('salt', M['salt'], salt)
bm = bmesh.new()
PONDS = ((-306.0, -262.0, 92.0, 132.0), (-306.0, -262.0, 138.0, 178.0), (-354.0, -312.0, 92.0, 132.0), (-354.0, -312.0, 138.0, 178.0), (-306.0, -262.0, 184.0, 214.0))
for x0, x1, y0, y1 in PONDS:
    if math.hypot(max(abs(x0), abs(x1)), max(abs(y0), abs(y1)) + YO) < R_MAX - 6.0:
        slab(f'pond{x0:.0f}{y0:.0f}', M['pond'], [tuple(P(x, y, 0).xy) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], G - 0.002, Z0 + 0.6 * S)
        for a, b, c, d in ((x0, y0, x1, y0), (x0, y1, x1, y1), (x0, y0, x0, y1), (x1, y0, x1, y1)):
            obox(bm, (a + c) / 2, (b + d) / 2, -0.5, 1.3, math.hypot(c - a, d - b) + 3.0, 3.0, math.atan2(d - b, c - a))
finish('dykes', bm, M['salt'], smooth_sides=False)

# ------------------------------------------------------------------ acacias, and people on the summit


def acacia(name, x, y, r=4.5):
    g = ground(x, y)
    cylinder(name + 'Trunk', M['trunk'], 0.35 * S, 3.4 * S, P(x, y, g - 0.2), segs=8, r2=0.25 * S)
    blob_cloud(name, M['acacia'], [(P(x + dx, y + dy, g + 3.8), r * k * S, 0.32) for dx, dy, k in ((0, 0, 1.0), (r * 0.5, r * 0.2, 0.7), (-r * 0.45, -r * 0.3, 0.7))])


for kk, (x, y) in enumerate(((-200.0, -96.0), (-208.0, -122.0), (-190.0, -140.0), (-236.0, -60.0), (160.0, -230.0), (190.0, -200.0), (-120.0, -300.0), (80.0, -300.0),
                             (230.0, -40.0), (260.0, 120.0), (-60.0, -330.0), (300.0, -60.0))):
    if math.hypot(x, y + YO) + 6.0 < R_MAX and ground(x, y) > 0.5:
        acacia(f'acacia{kk}', x, y, rng.uniform(3.5, 5.5))
for kk, (x, y, shirt) in enumerate(((6.0, -246.0, 'red'), (14.0, -244.0, 'blue'), (8.0, -207.0, 'white'), (-4.0, -170.0, 'yellow'), (40.0, -120.0, 'green'), (-100.0, -60.0, 'red'),
                                   (92.0, 44.0, 'blue'), (12.0, -262.0, 'yellow'))):
    if (x, y) == (12.0, -262.0):
        x, y = MX + 3.0, MY
    c = P(x, y, 0)
    z = MID + 0.6 if (x, y) == (MX + 3.0, MY) else ZT
    person(f'p{kk}', c.x, c.y, rng.random() * 6, shirt, z=Z0 + z * S, scale=0.16)


R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('masada')
