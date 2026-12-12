# The Citadel of Aleppo in the high-quality look (hq.py), laid out in metres: the oval mound faced with
# its steep stone glacis, the dry moat round its foot behind a low parapet, the advanced tower at the
# street and the bridge climbing on tall pointed arches to the great Mamluk gate block, its portal under
# a machicolation and its throne hall's windows high up; the curtain wall with its square towers and
# crenels round the top, the minaret of the citadel's Great Mosque, the Mosque of Abraham's dome, the
# Ottoman barracks and the palace's ruins; round it the paved square and the old city's stone houses,
# trees, and visitors on the bridge and the square.
# Run: blender -b --factory-startup -P aleppo-citadel.py -- aleppo-citadel-1024.png 1024 aleppo-citadel.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(291)
M['aqGlacis'] = masonry('aqGlacis', '#d6c196', '#b29b74', scale=40.0, vary='#cab284')
M['aqStone'] = masonry('aqStone', '#cfb689', '#a8916b', scale=62.0, vary='#c3a97c')
M['aqLight'] = material('aqLight', '#e2d2b0', 0.8, vary='#d6c4a0', vary_scale=9, bump=0.25, bump_scale=160)
M['aqTop'] = material('aqTop', '#cdb98f', 0.92, vary='#b9ad7a', vary_scale=5, bump=0.25, bump_scale=300)
M['aqMoat'] = material('aqMoat', '#9fae62', 0.9, vary='#8c9e55', vary_scale=6, bump=0.25, bump_scale=300)
M['aqSquare'] = material('aqSquare', '#d9d4c9', 0.75, vary='#cbc5b8', vary_scale=12, bump=0.12, bump_scale=260)
M['aqHouse'] = material('aqHouse', '#e6dbc4', 0.85, vary='#d8ccb2', vary_scale=7, bump=0.15, bump_scale=200)
M['aqHouseDark'] = material('aqHouseDark', '#d5c6a8', 0.85, vary='#c8b796', vary_scale=7, bump=0.15, bump_scale=200)
M['aqDome'] = material('aqDome', '#e9e1d0', 0.7, vary='#ddd3bf', vary_scale=10, bump=0.1, bump_scale=200)
M['aqPine'] = material('aqPine', '#4d7a3c', 0.85, vary='#3f6a33', vary_scale=12, bump=0.35, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['aqSquare']

S = 0.0158              # metres to the tile's units
CX0, CY0 = 0.0, -2.0
RC = (PLINTH_R - 0.006) / S
EY = 6.0                # the mound's middle
A0, B0 = 56.0, 40.0     # the glacis's foot
A1, B1 = 38.0, 25.0     # its top
HT = 26.0               # the top's height
MO = 14.0               # the moat's width
ZW = HT + 7.0           # the curtain wall's top


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def ell(a, b, t):
    return 0.0 + a * math.cos(t), EY + b * math.sin(t)


def inside(x, y, a, b):
    return (x / a) ** 2 + ((y - EY) / b) ** 2 < 1.0


BEFORE = set(bpy.data.objects)
ST, LT, HS, HD = (bmesh.new() for _ in range(4))


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def obox(bm, cx, cy, ang, w, d, z0, z1):
    """A box w along `ang` and d across it, centred on (cx, cy)."""
    c, s = math.cos(ang), math.sin(ang)
    pts = [(cx + c * u - s * v, cy + s * u + c * v) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def merlons(bm, x0, y0, x1, y1, z, w=0.9, gap=0.7, d=0.6, h=1.0):
    for (ax, ay, bx, by) in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
        L = math.hypot(bx - ax, by - ay)
        n = int(L // (w + gap))
        tx, ty = (bx - ax) / L, (by - ay) / L
        nx, ny = ty, -tx
        for i in range(n):
            u = (L - n * (w + gap) + gap) / 2 + i * (w + gap) + w / 2
            obox(bm, ax + tx * u - nx * d / 2, ay + ty * u - ny * d / 2, math.atan2(ty, tx), w, d, z, z + h)


WIN = []


def win(x, y, z0, w, h, nx, ny, shape='rect'):
    q = P(x, y, z0)
    WIN.append((q.x, q.y, q.z, w * S, h * S, (nx, ny), shape))


# ------------------------------------------------------------------ the mound: the glacis, its top, the moat
N = 180
rings = []
for a, b, z in ((A0 + 0.6, B0 + 0.6, -0.3), (A0 + 0.6, B0 + 0.6, 1.2), (A0, B0, 1.2), (A1, B1, HT)):
    rings.append([P(*ell(a, b, 2 * math.pi * k / N), z) for k in range(N)])
loft('glacis', M['aqGlacis'], rings, smooth=True)
bm = bmesh.new()
bm.faces.new([bm.verts.new(P(*ell(A1 - 0.4, B1 - 0.4, 2 * math.pi * k / N), HT + 0.12)) for k in range(N)])
finish('top', bm, M['aqTop'], smooth_sides=False)
moat_in = [P(*ell(A0 + 0.4, B0 + 0.4, 2 * math.pi * k / N), 0.06) for k in range(N)]
moat_out = [P(*ell(A0 + MO, B0 + MO, 2 * math.pi * k / N), 0.06) for k in range(N)]
bm = bmesh.new()
vi = [bm.verts.new(p) for p in moat_in]
vo = [bm.verts.new(p) for p in moat_out]
for k in range(N):
    j = (k + 1) % N
    bm.faces.new((vi[k], vi[j], vo[j], vo[k]))
finish('moat', bm, M['aqMoat'], smooth_sides=False)
# the parapet along the moat's outer edge, open where the bridge crosses
PAR = []
for a, b, z in ((A0 + MO, B0 + MO, 0.0), (A0 + MO, B0 + MO, 1.4), (A0 + MO + 0.9, B0 + MO + 0.9, 1.4), (A0 + MO + 0.9, B0 + MO + 0.9, 0.0)):
    PAR.append([P(*ell(a, b, 2 * math.pi * k / N), z) for k in range(N)])
bm = bmesh.new()
vs = [[bm.verts.new(p) for p in ring] for ring in PAR]
for k in range(N):
    x, y = ell(A0 + MO, B0 + MO, 2 * math.pi * (k + 0.5) / N)
    if abs(x) < 8.0 and y < 0:
        continue
    j = (k + 1) % N
    for r0, r1 in ((0, 1), (1, 2), (2, 3)):
        bm.faces.new((vs[r0][k], vs[r0][j], vs[r1][j], vs[r1][k]))
finish('parapet', bm, M['aqLight'], smooth_sides=False)

# ------------------------------------------------------------------ the curtain wall and its towers
OUT = [[P(*ell(A1 + 0.2, B1 + 0.2, 2 * math.pi * k / N), z) for k in range(N)] for z in (HT - 1.5, ZW)]
INN = [[P(*ell(A1 - 2.4, B1 - 2.4, 2 * math.pi * k / N), z) for k in range(N)] for z in (ZW, HT - 1.5)]
loft('curtain', M['aqStone'], OUT + INN, cap=False, smooth=False)
NM = 150
for k in range(NM):
    t = 2 * math.pi * (k + 0.5) / NM
    x, y = ell(A1 - 0.1, B1 - 0.1, t)
    if abs(x) < 15.0 and y < EY:
        continue
    dx, dy = -A1 * math.sin(t), B1 * math.cos(t)
    obox(ST, x, y, math.atan2(dy, dx), 0.9, 0.6, ZW, ZW + 1.0)
TOWERS = []
for k in range(18):
    t = 2 * math.pi * (k + 0.25) / 18
    x, y = ell(A1 + 2.2, B1 + 2.2, t)
    if abs(x) < 20.0 and y < EY:
        continue
    TOWERS.append((x, y, t))
for x, y, t in TOWERS:
    nx, ny = B1 * math.cos(t), A1 * math.sin(t)
    ang = math.atan2(ny, nx) + math.pi / 2
    obox(ST, x, y, ang, 7.0, 6.5, HT - 7.0, ZW + 3.0)
    c, s = math.cos(ang), math.sin(ang)
    corners = [(x + c * u - s * v, y + s * u + c * v) for u, v in ((-3.5, -3.25), (3.5, -3.25), (3.5, 3.25), (-3.5, 3.25))]
    for (ax, ay), (bx, by) in zip(corners, corners[1:] + corners[:1]):
        L = math.hypot(bx - ax, by - ay)
        for i in range(3):
            u = (i + 0.5) / 3
            obox(ST, ax + (bx - ax) * u, ay + (by - ay) * u, math.atan2(by - ay, bx - ax), 1.0, 0.6, ZW + 3.0, ZW + 4.1)
    nrm = Vector((nx, ny)).normalized()
    win(x + nrm.x * 3.27, y + nrm.y * 3.27, ZW - 2.5, 0.45, 2.2, nrm.x, nrm.y)
    win(x + nrm.x * 3.27, y + nrm.y * 3.27, HT, 0.45, 2.0, nrm.x, nrm.y)

# ------------------------------------------------------------------ the great gate block
GX, GY0, GY1, GZ = 14.0, -28.0, -10.0, 44.0
box3(ST, -GX, GY0, GX, GY1, 0.0, GZ)
for sx in (-1, 1):                                                               # its corner salients
    box3(ST, sx * GX, GY0 - 1.4, sx * (GX - 4.5), GY0 + 3.0, 0.0, GZ + 0.6)
box3(LT, -GX - 0.25, GY0 - 1.65, GX + 0.25, GY1 + 0.25, 27.6, 28.3)               # the string course
merlons(ST, -GX - 0.15, GY0 - 1.55, GX + 0.15, GY1, GZ + 0.6, w=1.0, gap=0.8)
box3(LT, -3.6, GY0 - 1.6, 3.6, GY0, 14.6, 25.0)                                  # the portal's frame
box3(ST, -3.4, GY0 - 2.6, 3.4, GY0 - 1.6, 25.4, 28.0)                            # the machicolation
for i in range(5):
    box3(ST, -3.1 + i * 1.5, GY0 - 2.5, -2.7 + i * 1.5, GY0 - 1.6, 24.4, 25.4)
win(0.0, GY0 - 1.62, 15.0, 4.6, 8.6, 0.0, -1.0, 'pointed')
for x in (-9.5, -5.6, 5.6, 9.5):                                                 # the throne hall's windows
    win(x, GY0 - 0.02, 32.5, 1.5, 3.8, 0.0, -1.0, 'pointed')
    win(x, GY0 - 0.02, 20.0, 0.5, 2.6, 0.0, -1.0)
win(0.0, GY0 - 1.62, 32.0, 1.8, 4.4, 0.0, -1.0, 'pointed')
for sx in (-1, 1):
    for y in (-25.0, -21.4):
        win(sx * (GX + 0.02), y, 32.5, 1.3, 3.6, sx, 0.0, 'pointed')
    win(sx * (GX + 0.02), -25.0, 21.0, 0.5, 2.4, sx, 0.0)


# ------------------------------------------------------------------ the advanced tower and the bridge
TY0, TY1 = -61.4, -48.0
box3(ST, -6.5, TY0, 6.5, TY1, 0.0, 18.0)
box3(LT, -6.75, TY0 - 0.25, 6.75, TY1 + 0.25, 12.6, 13.2)
merlons(ST, -6.5, TY0, 6.5, TY1, 18.0)
box3(ST, -2.2, TY0 - 1.4, 2.2, TY0, 13.4, 15.6)
win(0.0, TY0 - 0.02, 0.0, 3.2, 6.0, 0.0, -1.0, 'pointed')
for sx in (-1, 1):
    win(sx * 6.52, -54.6, 7.0, 0.5, 2.4, sx, 0.0)
    win(sx * 6.52, -54.6, 14.0, 0.5, 2.2, sx, 0.0)
win(-2.8, TY0 - 0.02, 9.0, 0.5, 2.4, 0.0, -1.0)
win(2.8, TY0 - 0.02, 9.0, 0.5, 2.4, 0.0, -1.0)


def deck(y):
    return 9.0 + (y - TY1) / (GY0 - TY1) * 6.0


BAYS = 5
L = (GY0 - TY1) / BAYS
for sx in (-1, 1):
    for i in range(BAYS):
        ya, yb = TY1 + L * i, TY1 + L * (i + 1)
        mid, half = (ya + yb) / 2, L / 2
        pier, zs = 0.75, deck(ya) - 4.4
        a = half - pier
        out = [(-half, -0.2), (-a, -0.2), (-a, zs)]
        for k in range(1, 12):
            t = math.pi - math.pi * k / 12
            u = a * math.cos(t)
            out.append((u, zs + a * math.sin(t) + 0.6 * a * (1 - abs(u) / a)))
        out += [(a, zs), (a, -0.2), (half, -0.2), (half, deck(yb)), (-half, deck(ya))]
        xf, xb = sx * 3.2, sx * 2.0
        add_prism(ST, [ST.verts.new(P(xf, mid + u, z)) for u, z in out], [ST.verts.new(P(xb, mid + u, z)) for u, z in out])
for i in range(BAYS):                                                            # the vaults' soffits and the deck
    ya, yb = TY1 + L * i, TY1 + L * (i + 1)
    add_prism(LT, [LT.verts.new(P(x, ya, deck(ya) + dz)) for x, dz in ((-3.25, -0.6), (3.25, -0.6), (3.25, 0.0), (-3.25, 0.0))],
              [LT.verts.new(P(x, yb, deck(yb) + dz)) for x, dz in ((-3.25, -0.6), (3.25, -0.6), (3.25, 0.0), (-3.25, 0.0))])
    for sx in (-1, 1):
        add_prism(ST, [ST.verts.new(P(x, ya, deck(ya) + dz)) for x, dz in ((sx * 3.25, 0.0), (sx * 2.55, 0.0), (sx * 2.55, 1.3), (sx * 3.25, 1.3))],
                  [ST.verts.new(P(x, yb, deck(yb) + dz)) for x, dz in ((sx * 3.25, 0.0), (sx * 2.55, 0.0), (sx * 2.55, 1.3), (sx * 3.25, 1.3))])

# ------------------------------------------------------------------ on top: the mosque, its minaret, the Mosque of Abraham, barracks, ruins
box3(HS, 13.0, 6.0, 28.0, 19.0, HT, HT + 5.2)
box3(HD, 12.7, 5.7, 28.3, 19.3, HT + 5.2, HT + 5.6)
box3(ST, 7.6, 14.6, 12.4, 19.4, HT, HT + 18.0)                                   # the minaret
box3(LT, 7.2, 14.2, 12.8, 19.8, HT + 18.0, HT + 18.7)
box3(ST, 8.1, 15.1, 11.9, 18.9, HT + 18.7, HT + 21.5)
box3(LT, 7.9, 14.9, 12.1, 19.1, HT + 21.5, HT + 22.0)
lathe('minaretCap', M['aqDome'], [(1.4 * S, 0.0), (1.4 * S, 0.5 * S), (0.9 * S, 1.5 * S), (0.0, 2.3 * S)], P(10.0, 17.0, HT + 22.0), segs=16, smooth=True)
for z in (HT + 4.0, HT + 9.0, HT + 14.0, HT + 19.3):
    win(10.0, 14.58, z, 0.7, 2.2 if z < HT + 18 else 1.6, 0.0, -1.0, 'round')
    win(7.58, 17.0, z, 0.7, 2.2 if z < HT + 18 else 1.6, -1.0, 0.0, 'round')
box3(HS, -27.0, -4.5, -18.0, 4.5, HT, HT + 6.0)                                  # the Mosque of Abraham
lathe('abrahamDome', M['aqDome'], [(3.9 * S, 0.0)] + [(3.9 * S * math.cos(t), 3.6 * S * math.sin(t)) for t in [math.pi / 2 * k / 10 for k in range(1, 11)]],
      P(-22.5, 0.0, HT + 6.0), segs=40, smooth=True)
box3(HS, -34.0, 17.0, -6.0, 24.0, HT, HT + 6.5)                                  # the Ottoman barracks
box3(HD, -34.3, 16.7, -5.7, 24.3, HT + 6.5, HT + 7.0)
for i in range(9):
    win(-32.0 + i * 3.2, 16.98, HT + 1.5, 1.0, 1.8, 0.0, -1.0, 'round')
    win(-32.0 + i * 3.2, 16.98, HT + 4.2, 1.0, 1.6, 0.0, -1.0, 'round')
for x0, y0, x1, y1, h in ((-14, -6, -2, -5, 3.0), (-14, -6, -13, 6, 2.5), (-14, 5, -4, 6, 3.2), (-8, -6, -7, 0, 2.0),
                          (-3, -6, -2, 2, 2.8), (16, -10, 28, -9, 2.2), (27, -10, 28, 0, 2.6), (2, 18, 4, 26, 2.0)):
    box3(HD, x0, y0, x1, y1, HT, HT + h)
box3(HD, 16.0, -9.0, 27.0, 0.0, HT, HT + 0.25)
for k, (x, y) in enumerate(((0.0, 8.0), (-6.0, 12.0), (3.0, -4.0), (-28.0, 11.0), (31.0, 6.0), (-35.0, -4.0), (24.0, 22.0))):
    q = P(x, y, HT)
    tree(f'topTree{k}', q.x, q.y, h=7.5 * S, r=3.2 * S, mat='aqPine', z=q.z)

# ------------------------------------------------------------------ the old city round the square
HOUSES = []
for gx in range(-12, 13):
    for gy in range(-12, 13):
        x, y = gx * 8.6 + rng.uniform(-1.6, 1.6), gy * 8.6 + rng.uniform(-1.6, 1.6)
        if rad(x, y) > RC - 5.5 or inside(x, y, A0 + MO + 11.0, B0 + MO + 11.0):
            continue
        if abs(x) < 24.0 and y < -46.0:
            continue
        if rng.random() < 0.16:
            continue
        HOUSES.append((x, y))
for x, y in HOUSES:
    w, d = rng.uniform(5.5, 7.6), rng.uniform(5.5, 7.6)
    h = rng.uniform(5.0, 10.5) if y > EY else rng.uniform(4.5, 8.0)
    bm_ = HS if rng.random() < 0.6 else HD
    box3(bm_, x - w / 2, y - d / 2, x + w / 2, y + d / 2, 0.0, h)
    for (ax, ay, bx, by) in ((x - w / 2, y - d / 2, x + w / 2, y - d / 2 + 0.4), (x - w / 2, y + d / 2 - 0.4, x + w / 2, y + d / 2),
                             (x - w / 2, y - d / 2, x - w / 2 + 0.4, y + d / 2), (x + w / 2 - 0.4, y - d / 2, x + w / 2, y + d / 2)):
        box3(HD, ax, ay, bx, by, h, h + 0.7)
    for nx, ny, fx, fy in ((0, -1, x, y - d / 2 - 0.01), (-1, 0, x - w / 2 - 0.01, y)):
        win(fx, fy, h * 0.55, 0.9, 1.4, nx, ny, 'round')
    if rng.random() < 0.12:
        lathe(f'houseDome{x:.0f}{y:.0f}', M['aqDome'], [(2.0 * S, 0.0)] + [(2.0 * S * math.cos(t), 1.9 * S * math.sin(t)) for t in [math.pi / 2 * k / 8 for k in range(1, 9)]],
              P(x, y, h), segs=24, smooth=True)
TREES = [(-20.0, -54.0), (20.0, -54.0), (-26.0, -66.0), (26.0, -66.0), (-14.0, -78.0), (14.0, -78.0), (-72.0, -12.0), (74.0, 2.0)]
for k, (x, y) in enumerate(TREES):
    if rad(x, y) < RC - 4.0 and not any(abs(x - hx) < 5 and abs(y - hy) < 5 for hx, hy in HOUSES):
        q = P(x, y, 0.0)
        tree(f'squareTree{k}', q.x, q.y, h=8.0 * S, r=3.6 * S, z=q.z)

SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(rng.uniform(-22.0, 22.0), rng.uniform(-88.0, -63.0), 0.0) for _ in range(16)]
SPOTS += [(rng.uniform(-1.8, 1.8), y, deck(y)) for y in (-45.5, -41.0, -36.5, -32.0)]
SPOTS += [(rng.uniform(-30.0, 30.0), rng.uniform(-14.0, 14.0), HT) for _ in range(8)]
for k, (x, y, z) in enumerate(SPOTS):
    if rad(x, y) > RC - 3.0 or (z == HT and not inside(x, y, A1 - 4, B1 - 4)):
        continue
    if z == HT and (abs(x - 10) < 3 and abs(y - 17) < 3 or -27 < x < -18 and abs(y) < 5 or 13 < x < 28 and 6 < y < 19):
        continue
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.0015)

windows('openings', M['shadow'], WIN, depth=0.004)
finish('stone', ST, M['aqStone'], smooth_sides=False)
finish('trim', LT, M['aqLight'], smooth_sides=False)
finish('houses', HS, M['aqHouse'], smooth_sides=False)
finish('housesDark', HD, M['aqHouseDark'], smooth_sides=False)

R = Matrix.Rotation(math.radians(-2.0), 4, 'Z')


for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('aleppo-citadel')
