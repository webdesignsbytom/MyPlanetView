# Siena's Piazza del Campo in the high-quality look (hq.py), laid out in metres: the shell-shaped square
# sloping down in its nine brick sections, split by travertine lines, to the drain at the foot of the
# Palazzo Pubblico; the pista round it with its stone posts; the Fonte Gaia at the top; the palace's
# travertine ground floor, its brick storeys with their three-light Gothic windows, the crenellations
# and San Bernardino's sun on the higher middle; the slender brick Torre del Mangia at its west end with
# its white stone crown, belfry and bell, and the Cappella di Piazza at its foot; the ring of palazzi
# round the square (low on the camera's side, so the square shows), the town's houses under red roofs
# out to the edge, and people on the Campo.
# Run: blender -b --factory-startup -P siena.py -- siena-1024.png 1024 siena.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(2318)
M['sdCampo'] = material('sdCampo', '#c27b5a', 0.85, vary='#b06b4c', vary_scale=40, bump=0.35, bump_scale=500)
M['sdTrav'] = material('sdTrav', '#e9e0cd', 0.7, vary='#dcd2bd', vary_scale=40, bump=0.2, bump_scale=300)
M['sdPista'] = material('sdPista', '#cdc2ae', 0.85, vary='#c0b5a0', vary_scale=50, bump=0.2, bump_scale=300)
M['sdStreet'] = material('sdStreet', '#978b7e', 0.9, vary='#8a7f72', vary_scale=50, bump=0.2, bump_scale=300)
M['sdBrick'] = material('sdBrick', '#a9553a', 0.85, vary='#9a4b33', vary_scale=60, bump=0.35, bump_scale=600)
M['sdStone'] = material('sdStone', '#efe7d6', 0.6, vary='#e2d9c6', vary_scale=40)
M['sdHouse'] = [material(f'sdHouse{i}', c, 0.85, vary=v, vary_scale=50, bump=0.25, bump_scale=400) for i, (c, v) in
                enumerate((('#c98a5a', '#bb7d50'), ('#b5603f', '#a7573a'), ('#d6a66e', '#c99a62'), ('#c27a55', '#b46e4a'), ('#ddb98a', '#d0ac7e')))]
M['sdRoof'] = banded(material('sdRoof', '#b45a3c', 0.8, vary='#a24f35', vary_scale=40), 'Z', 70.0, 0.4)
M['sdDark'] = material('sdDark', '#2a221d', 0.9)
M['sdBronze'] = material('sdBronze', '#5b4a37', 0.45, metallic=0.8)
M['sdWater'] = material('sdWater', '#4f8fae', 0.08)
bpy.data.objects['turf'].data.materials[0] = M['sdStreet']

S = 0.0170              # metres to the tile's units
XO, YO = 0.0, 10.0      # the model's (0, -10) at the tile's middle
Z0 = G + 0.002
RC = (PLINTH_R - 0.006) / S
O = (0.0, -10.0)
CX, CY = 0.0, 20.0      # the fan's centre: the drain at the palace's foot
RF, RP = 68.0, 76.0     # the Campo's radius and the pista's outer edge
CAM = 256.0             # the camera's direction from the square, in the model's own turn
CV = (math.cos(math.radians(CAM)), math.sin(math.radians(CAM)))


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def hgt(u, v):
    t = min(1.0, max(0.0, (21.0 - v) / 70.0))
    h = 4.0 * t + 1.2 * (u / 70.0) ** 2
    return h * (1.0 - sst(RC - 2.6, RC - 0.4, math.hypot(u - O[0], v - O[1])))


def angle(u, v):
    return math.degrees(math.atan2(v - CY, u - CX)) % 360.0


def angdiff(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def mbox(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def window(x, y, z, w, h, n, shape='rect', into=None):
    q = P(x, y, z)
    (WIN if into is None else into).append((q.x, q.y, q.z, w * S, h * S, n, shape))


def gable(bm, x0, x1, y0, y1, z0, rise, along, over=0.45):
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    if along == 'x':
        ym = (y0 + y1) / 2
        f, b = [P(xa, ya, z0), P(xa, yb, z0), P(xa, ym, z0 + rise)], [P(xb, ya, z0), P(xb, yb, z0), P(xb, ym, z0 + rise)]
    else:
        xm = (x0 + x1) / 2
        f, b = [P(xa, ya, z0), P(xb, ya, z0), P(xm, ya, z0 + rise)], [P(xa, yb, z0), P(xb, yb, z0), P(xm, yb, z0 + rise)]
    add_prism(bm, [bm.verts.new(p) for p in f], [bm.verts.new(p) for p in b])


def strip(bm, pts, width, lift=0.14):
    """A flat band along a polyline, laid on the ground."""
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        nx, ny = -(by - ay) / L * width / 2, (bx - ax) / L * width / 2
        vs = [bm.verts.new(P(x, y, hgt(x, y) + lift)) for x, y in ((ax - nx, ay - ny), (bx - nx, by - ny), (bx + nx, by + ny), (ax + nx, ay + ny))]
        bm.faces.new(vs)


BEFORE = set(bpy.data.objects)
WIN, FRAMES = [], []
brick, trav, stone, dark = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
houses = [bmesh.new() for _ in M['sdHouse']]
roofs = bmesh.new()

# ------------------------------------------------------------------ the Campo's travertine lines, its rim and posts
for k in range(10):
    a = math.radians(195.0 + 150.0 * k / 9)
    pts = [(CX + r * math.cos(a), CY + r * math.sin(a)) for r in [1.2 + (RF - 1.2) * j / 30 for j in range(31)]]
    strip(trav, pts, 1.3 if k in (0, 9) else 0.9)
arc = [(CX + RF * math.cos(math.radians(195.0 + 150.0 * j / 90)), CY + RF * math.sin(math.radians(195.0 + 150.0 * j / 90))) for j in range(91)]
strip(trav, arc, 1.5, lift=0.16)
for j in range(56):
    a = math.radians(196.0 + 148.0 * j / 55)
    x, y = CX + (RF + 1.3) * math.cos(a), CY + (RF + 1.3) * math.sin(a)
    mbox(trav, x - 0.25, x + 0.25, y - 0.25, y + 0.25, hgt(x, y) - 0.3, hgt(x, y) + 1.0)

# ------------------------------------------------------------------ the Fonte Gaia
FV = CY - 52.0
zb, zt = hgt(0.0, FV + 4.0) - 1.0, hgt(0.0, FV - 4.5) + 0.25
mbox(trav, -9.5, 9.5, FV - 4.5, FV + 4.0, zb, zt)
mbox(stone, -9.0, 9.0, FV - 4.2, FV - 3.0, zt, zt + 3.6)                    # the back wall
for s in (-1, 1):                                                             # its sides, stepping down
    mbox(stone, s * 8.0 - 0.6, s * 8.0 + 0.6, FV - 3.0, FV - 0.2, zt, zt + 3.2)
    mbox(stone, s * 8.0 - 0.6, s * 8.0 + 0.6, FV - 0.2, FV + 2.4, zt, zt + 1.8)
mbox(stone, -8.6, 8.6, FV + 2.6, FV + 3.4, zt, zt + 1.0)                    # the front rim
mbox(stone, -9.3, 9.3, FV - 4.4, FV - 2.8, zt + 3.6, zt + 4.0)
slab('fontewater', M['sdWater'], [(P(x, y, 0).x, P(x, y, 0).y) for x, y in ((-7.4, FV - 3.0), (7.4, FV - 3.0), (7.4, FV + 2.6), (-7.4, FV + 2.6))],
     P(0, 0, zt).z, P(0, 0, zt + 0.7).z, margin=0.0)

# ------------------------------------------------------------------ the Palazzo Pubblico
PX0, PX1, PF, PB = -43.0, 40.0, 21.0, 41.0
mbox(trav, PX0 - 0.4, PX1 + 0.4, PF - 0.4, PB + 0.4, -1.2, 7.0)           # the travertine ground floor
mbox(brick, PX0, PX1, PF, PB, -1.0, 22.0)
mbox(brick, -14.0, 14.0, PF, PB, 22.0, 30.0)                               # the higher middle
for x0, x1, z in ((PX0, PX1, 22.0), (-14.0, 14.0, 30.0)):
    mbox(brick, x0 - 0.5, x1 + 0.5, PF - 0.5, PF + 0.6, z - 1.4, z)        # the corbelled band
    n = int((x1 - x0) / 2.3)
    for j in range(n + 1):
        x = x0 + 0.6 + (x1 - x0 - 1.2) * j / n
        if z == 22.0 and -14.6 < x < 14.6:
            continue
        mbox(brick, x - 0.6, x + 0.6, PF - 0.5, PF + 0.4, z, z + 1.9)
    for x in (x0, x1):
        for j in range(8):
            y = PF + 1.6 + (PB - PF - 2.2) * j / 7
            mbox(brick, x - 0.4, x + 0.4, y - 0.6, y + 0.6, z, z + 1.9)
q = P((PX0 + PX1) / 2, (PF + PB) / 2, 22.0)
hip_roof('palroof', M['sdRoof'], q.x, q.y, q.z, (PX1 - PX0 - 1.0) * S, (PB - PF - 1.0) * S, 3.0 * S, over=0.0)
q = P(0.0, (PF + PB) / 2, 30.0)
hip_roof('palroofmid', M['sdRoof'], q.x, q.y, q.z, 27.0 * S, (PB - PF - 1.0) * S, 3.5 * S, over=0.0)


def trifora(x, z, w=3.0, h=4.6):
    window(x, PF, z, w, h, (0, -1), 'pointed', into=FRAMES)
    for t in (-0.9, 0.0, 0.9):
        window(x + t * w / 3.4, PF, z + 0.35, 0.62, h - (0.9 if t == 0.0 else 1.7), (0, -1), 'pointed')


for x in (-38.0, -32.5, -27.0, -21.5, -10.5, -3.5, 3.5, 10.5, 18.5, 24.0, 29.5, 35.0):
    for z in (9.0, 16.0):
        trifora(x, z)
for x in (-9.0, -5.0, 5.0, 9.0):
    window(x, PF, 23.6, 1.6, 3.4, (0, -1), 'pointed')
for x in (-36.0, -28.0, -20.0, -7.0, 7.0, 20.0, 28.0, 35.0):
    window(x, PF - 0.4, 0.4, 2.6, 4.8, (0, -1), 'pointed')
window(0.0, PF - 0.4, 0.4, 3.6, 6.0, (0, -1), 'pointed')
cylinder('sun', M['gold'], 2.9 * S, 0.35 * S, (0, 0, 0), segs=40, matrix=Matrix.Translation(P(0.0, PF + 0.05, 26.0)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
cylinder('sunring', M['sdBronze'], 3.4 * S, 0.2 * S, (0, 0, 0), segs=40, matrix=Matrix.Translation(P(0.0, PF + 0.1, 26.0)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))

# ------------------------------------------------------------------ the Torre del Mangia
TX0, TX1, TY0, TY1 = -50.0, -43.0, 22.5, 29.5
TCX, TCY = (TX0 + TX1) / 2, (TY0 + TY1) / 2
mbox(brick, TX0, TX1, TY0, TY1, -2.0, 70.0)
for z in range(12, 68, 8):
    window(TCX, TY0, z, 0.7, 1.9, (0, -1), 'round')
    window(TX0, TCY, z + 4, 0.7, 1.9, (-1, 0), 'round')
for j in range(6):                                                         # corbels under the gallery
    t = -3.0 + 6.0 * j / 5
    for cx, cy in ((TCX + t, TY0 - 0.5), (TCX + t, TY1 + 0.5), (TX0 - 0.5, TCY + t), (TX1 + 0.5, TCY + t)):
        mbox(stone, cx - 0.35, cx + 0.35, cy - 0.35, cy + 0.35, 68.4, 70.2)
mbox(stone, TX0 - 1.2, TX1 + 1.2, TY0 - 1.2, TY1 + 1.2, 70.0, 73.2)        # the machicolated gallery
for j in range(6):
    t = -4.1 + 8.2 * j / 5
    for cx, cy in ((TCX + t, TY0 - 0.85), (TCX + t, TY1 + 0.85), (TX0 - 0.85, TCY + t), (TX1 + 0.85, TCY + t)):
        mbox(stone, cx - 0.4, cx + 0.4, cy - 0.4, cy + 0.4, 73.2, 74.7)
mbox(stone, TX0 + 0.7, TX1 - 0.7, TY0 + 0.7, TY1 - 0.7, 73.0, 81.0)        # the belfry
for n, (x, y) in (((0, -1), (TCX, TY0 + 0.7)), ((-1, 0), (TX0 + 0.7, TCY)), ((1, 0), (TX1 - 0.7, TCY)), ((0, 1), (TCX, TY1 - 0.7))):
    window(x, y, 74.8, 2.4, 4.8, n, 'round')
mbox(stone, TX0 + 0.1, TX1 - 0.1, TY0 + 0.1, TY1 - 0.1, 81.0, 81.8)
for j in range(4):
    t = -2.7 + 5.4 * j / 3
    for cx, cy in ((TCX + t, TY0 + 0.4), (TCX + t, TY1 - 0.4), (TX0 + 0.4, TCY + t), (TX1 - 0.4, TCY + t)):
        mbox(stone, cx - 0.35, cx + 0.35, cy - 0.35, cy + 0.35, 81.8, 82.9)
for sx in (-1, 1):                                                         # the bell's open cage
    for sy in (-1, 1):
        mbox(stone, TCX + sx * 1.5 - 0.25, TCX + sx * 1.5 + 0.25, TCY + sy * 1.5 - 0.25, TCY + sy * 1.5 + 0.25, 81.8, 88.2)
mbox(stone, TCX - 2.0, TCX + 2.0, TCY - 2.0, TCY + 2.0, 88.0, 88.7)
lathe('bell', M['sdBronze'], [(r * S, h * S) for r, h in ((1.15, 0.0), (1.0, 0.4), (0.75, 1.4), (0.6, 2.2), (0.0, 2.4))], P(TCX, TCY, 84.0), segs=16, smooth=True)
q = P(TCX, TCY, 88.7)
pyramid('towercap', M['sdStone'], q.x, q.y, q.z, 4.0 * S, 3.4 * S)
bar('towerrod', M['sdBronze'], P(TCX, TCY, 91.5), P(TCX, TCY, 96.5), 0.3 * S)

# ------------------------------------------------------------------ the Cappella di Piazza at the tower's foot
CPX0, CPX1, CPY0, CPY1 = -52.0, -41.0, 14.5, 22.4
cz = hgt(-46.5, CPY0)
mbox(stone, CPX0 - 0.3, CPX1 + 0.3, CPY0 - 0.3, CPY1, cz - 1.5, cz + 0.6)
for x in (CPX0 + 0.6, CPX0 + 4.0, CPX1 - 4.0, CPX1 - 0.6):
    mbox(stone, x - 0.6, x + 0.6, CPY0 - 0.6 + 0.6, CPY0 + 0.6 + 0.6, cz, cz + 8.0)
for x in (CPX0 + 0.6, CPX1 - 0.6):
    mbox(stone, x - 0.6, x + 0.6, CPY1 - 1.8, CPY1 - 0.6, cz, cz + 8.0)
mbox(stone, CPX0, CPX1, CPY0, CPY1, cz + 8.0, cz + 9.4)
mbox(stone, CPX0 + 0.5, CPX1 - 0.5, CPY0 + 0.6, CPY1, cz + 9.4, cz + 12.0)
for x in (CPX0 + 2.0, -46.5, CPX1 - 2.0):
    window(x, CPY0 + 0.6, cz + 9.7, 1.7, 2.0, (0, -1), 'round')
for x0, x1 in ((CPX0 + 1.2, CPX0 + 3.4), (CPX0 + 4.6, CPX1 - 4.6), (CPX1 - 3.4, CPX1 - 1.2)):
    window((x0 + x1) / 2, CPY0 + 0.6, cz + 5.6, x1 - x0, 2.4, (0, -1), 'round', into=FRAMES)
q = P(-46.5, (CPY0 + CPY1) / 2, cz + 12.0)
hip_roof('cappellaroof', M['sdRoof'], q.x, q.y, q.z, (CPX1 - CPX0 - 1.0) * S, (CPY1 - CPY0 - 0.6) * S, 1.6 * S, over=0.0)

# ------------------------------------------------------------------ the palazzi round the square
Rlim = RC - 1.5


def reach(a):
    dx, dy = math.cos(a), math.sin(a)
    wx, wy = CX - O[0], CY - O[1]
    b = wx * dx + wy * dy
    return -b + math.sqrt(b * b - (wx * wx + wy * wy) + Rlim * Rlim)


a, k = 182.0, 0
RING = []
while a < 357.0:
    span = min(rng.uniform(8.0, 14.0), 358.0 - a)
    a0, a1 = a, a + span
    a = a1 + (3.2 if rng.random() < 0.3 else 0.0)
    mid = (a0 + a1) / 2
    near = sst(30.0, 80.0, angdiff(mid, CAM))
    H = 7.0 + near * (11.0 + rng.uniform(-1.5, 3.0))
    dep = rng.uniform(13.0, 17.0)
    n = max(2, int(span / 2.0))
    angs = [math.radians(a0 + span * j / n) for j in range(n + 1)]
    r_out = [min(RP + dep, reach(t)) for t in angs]
    if min(r_out) < RP + 6.0:
        continue
    pin = [(CX + RP * math.cos(t), CY + RP * math.sin(t)) for t in angs]
    pout = [(CX + r * math.cos(t), CY + r * math.sin(t)) for t, r in zip(angs, r_out)]
    poly = pin + pout[::-1]
    z0 = min(hgt(x, y) for x, y in poly) - 3.0
    z1 = max(hgt(x, y) for x, y in poly) + H
    bm = houses[k % len(houses)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in poly], [bm.verts.new(P(x, y, z1)) for x, y in poly])
    rise = 1.6 + 1.2 * near
    ein = [(CX + (RP - 0.5) * math.cos(t), CY + (RP - 0.5) * math.sin(t)) for t in angs]
    eout = [(CX + (r + 0.5) * math.cos(t), CY + (r + 0.5) * math.sin(t)) for t, r in zip(angs, r_out)]
    rid = [(CX + (RP + r) / 2 * math.cos(t), CY + (RP + r) / 2 * math.sin(t)) for t, r in zip(angs, r_out)]
    vi = [roofs.verts.new(P(x, y, z1)) for x, y in ein]
    vo = [roofs.verts.new(P(x, y, z1)) for x, y in eout]
    vr = [roofs.verts.new(P(x, y, z1 + rise)) for x, y in rid]
    for j in range(n):
        roofs.faces.new((vi[j], vi[j + 1], vr[j + 1], vr[j]))
        roofs.faces.new((vr[j], vr[j + 1], vo[j + 1], vo[j]))
    roofs.faces.new((vi[0], vr[0], vo[0]))
    roofs.faces.new((vi[n], vo[n], vr[n]))
    roofs.faces.new(vi + vo[::-1])
    shape = 'pointed' if k % 3 == 0 else 'rect'
    m = max(2, int(span * RP * math.pi / 180.0 / 4.2))
    for j in range(m):
        t = math.radians(a0 + span * (j + 0.5) / m)
        nrm = (-math.cos(t), -math.sin(t))
        x, y = CX + RP * math.cos(t), CY + RP * math.sin(t)
        g = hgt(x, y)
        if nrm[0] * CV[0] + nrm[1] * CV[1] > 0.05:
            window(x, y, g + 0.3, 1.9, 3.2, nrm, 'round')
            z = g + 4.6
            while z + 2.2 < z1 - 0.8:
                window(x, y, z, 1.2, 2.1, nrm, shape)
                z += 3.6
        if -(nrm[0] * CV[0] + nrm[1] * CV[1]) > 0.05:                       # the backs the camera sees
            ro = min(RP + dep, reach(t))
            x, y = CX + ro * math.cos(t), CY + ro * math.sin(t)
            z = hgt(x, y) + 1.4
            while z + 2.0 < z1 - 0.6:
                window(x, y, z, 1.1, 1.8, (-nrm[0], -nrm[1]))
                z += 3.4
    RING.append((a0, a1))
    k += 1

# ------------------------------------------------------------------ the palaces either side of the Palazzo Pubblico
BLOCKS = []
for side, (t0, t1) in ((345.0, (47.0, 86.0)), (195.0, (57.0, 86.0))):
    d = (math.cos(math.radians(side)), math.sin(math.radians(side)))
    nb = (-d[1], d[0]) if side > 270.0 else (d[1], -d[0])                # away from the fan
    t = t0
    while t < t1 - 6.0:
        ta, tb = t, min(t1, t + rng.uniform(10.0, 15.0))
        t = tb + (3.0 if rng.random() < 0.35 else 0.0)
        dep = rng.uniform(14.0, 19.0)
        front = [(CX + d[0] * u + nb[0] * (RP - RF), CY + d[1] * u + nb[1] * (RP - RF)) for u in (ta, tb)]
        back = [(x + nb[0] * dep, y + nb[1] * dep) for x, y in front]
        poly = [front[0], front[1], back[1], back[0]]
        if max(math.hypot(x - O[0], y - O[1]) for x, y in poly) > Rlim:
            continue
        z0 = min(hgt(x, y) for x, y in poly) - 3.0
        z1 = max(hgt(x, y) for x, y in poly) + rng.uniform(15.0, 21.0)
        bm = houses[k % len(houses)]
        add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in poly], [bm.verts.new(P(x, y, z1)) for x, y in poly])
        mfx, mfy = (front[0][0] + front[1][0]) / 2, (front[0][1] + front[1][1]) / 2
        mbx, mby = (back[0][0] + back[1][0]) / 2, (back[0][1] + back[1][1]) / 2
        e = [(x - nb[0] * 0.5, y - nb[1] * 0.5) for x, y in front] + [(x + nb[0] * 0.5, y + nb[1] * 0.5) for x, y in back[::-1]]
        vs = [roofs.verts.new(P(x, y, z1)) for x, y in e]
        ra, rb = roofs.verts.new(P((e[0][0] + e[3][0]) / 2, (e[0][1] + e[3][1]) / 2, z1 + 2.8)), roofs.verts.new(P((e[1][0] + e[2][0]) / 2, (e[1][1] + e[2][1]) / 2, z1 + 2.8))
        roofs.faces.new((vs[0], vs[1], rb, ra))
        roofs.faces.new((ra, rb, vs[2], vs[3]))
        roofs.faces.new((vs[0], ra, vs[3]))
        roofs.faces.new((vs[1], vs[2], rb))
        roofs.faces.new(vs)
        nrm = (-nb[0], -nb[1])
        m = max(2, int((tb - ta) / 4.2))
        for j in range(m):
            f = (j + 0.5) / m
            x, y = front[0][0] + (front[1][0] - front[0][0]) * f, front[0][1] + (front[1][1] - front[0][1]) * f
            g = hgt(x, y)
            window(x, y, g + 0.3, 1.9, 3.2, nrm, 'round')
            z = g + 4.6
            while z + 2.2 < z1 - 0.8:
                window(x, y, z, 1.2, 2.1, nrm, 'pointed' if k % 2 else 'rect')
                z += 3.6
        BLOCKS.append(poly)
        k += 1


def inside(pt, poly):
    x, y = pt
    c = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            c = not c
    return c


# ------------------------------------------------------------------ a terrace of houses along the tile's edge
def corners_of(cx, cy, w, d, rot):
    c, s_ = math.cos(rot), math.sin(rot)
    return [(cx + c * x - s_ * y, cy + s_ * x + c * y) for x, y in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]


def free(pts):
    if any(math.hypot(x - CX, y - CY) < RP + 17.5 and y < CY + 2.0 for x, y in pts):
        return False
    if any(-55.0 < x < 44.0 and 11.0 < y < 44.0 for x, y in pts) or any(-34.0 < x < 32.0 and y > 44.0 for x, y in pts):
        return False
    return not any(inside(c, b) for b in BLOCKS for c in pts) and not any(inside(c, pts) for b in BLOCKS for c in b)


phi, n_rim = 0.0, 0
while phi < 2 * math.pi - 0.02:
    w, dep = rng.uniform(5.5, 8.5), rng.uniform(6.5, 8.5)
    rc = math.sqrt((RC - 0.9) ** 2 - (w / 2) ** 2) - dep / 2
    cx, cy = O[0] + rc * math.cos(phi + w / 2 / rc), O[1] + rc * math.sin(phi + w / 2 / rc)
    rot = phi + w / 2 / rc + math.pi / 2
    pts = corners_of(cx, cy, w, dep, rot)
    phi += (w + (2.6 if rng.random() < 0.15 else 0.35)) / rc
    mid = [(cx, cy), ((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2), ((pts[2][0] + pts[3][0]) / 2, (pts[2][1] + pts[3][1]) / 2)]
    if not free(pts + mid):
        continue
    gs = [hgt(x, y) for x, y in pts]
    near = sst(30.0, 80.0, angdiff(angle(cx, cy), CAM)) if cy < CY else 1.0
    h = 6.0 + near * rng.choice((3.0, 5.0, 7.0)) + rng.choice((0.0, 1.2))
    bm = houses[n_rim % len(houses)]
    add_prism(bm, [bm.verts.new(P(x, y, min(gs) - 1.5)) for x, y in pts], [bm.verts.new(P(x, y, max(gs) + h)) for x, y in pts])
    e = corners_of(cx, cy, w + 0.9, dep + 0.9, rot)
    top = max(gs) + h
    vs = [roofs.verts.new(P(x, y, top)) for x, y in e]
    ra = roofs.verts.new(P((e[0][0] + e[3][0]) / 2, (e[0][1] + e[3][1]) / 2, top + dep * 0.26))
    rb = roofs.verts.new(P((e[1][0] + e[2][0]) / 2, (e[1][1] + e[2][1]) / 2, top + dep * 0.26))
    roofs.faces.new((vs[0], vs[1], rb, ra))
    roofs.faces.new((ra, rb, vs[2], vs[3]))
    roofs.faces.new((vs[0], ra, vs[3]))
    roofs.faces.new((vs[1], vs[2], rb))
    roofs.faces.new(vs)
    nrm = (math.cos(rot - math.pi / 2), math.sin(rot - math.pi / 2))      # outwards
    fx, fy = (pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2
    if nrm[0] * CV[0] + nrm[1] * CV[1] > 0.05:
        for t in (-0.25, 0.25):
            x, y = fx + math.cos(rot) * w * t, fy + math.sin(rot) * w * t
            z = top - 3.0
            while z > min(gs) + 1.0:
                window(x, y, z, 1.0, 1.6, nrm)
                z -= 3.3
    BLOCKS.append(pts)
    n_rim += 1

# ------------------------------------------------------------------ the town's houses out to the edge
spots = []
for tries in range(150000):
    if len(spots) >= 700:
        break
    u, v = rng.uniform(-RC, RC), rng.uniform(-RC + O[1], RC + O[1])
    edge = math.hypot(u - O[0], v - O[1]) > RC - 16.0
    w, d = (rng.uniform(4.5, 7.5), rng.uniform(4.5, 7.0)) if edge else (rng.uniform(6.0, 12.0), rng.uniform(6.0, 11.0))
    corners = [(u + sx * w / 2, v + sy * d / 2) for sx in (-1, 1) for sy in (-1, 1)]
    if max(math.hypot(x - O[0], y - O[1]) for x, y in corners) > RC - 0.9:
        continue
    if any(math.hypot(x - CX, y - CY) < RP + 17.5 and y < CY + 2.0 for x, y in corners + [(u, v)]):
        continue
    if u - w / 2 < 44.0 and u + w / 2 > -55.0 and v + d / 2 > 11.0 and v - d / 2 < 44.0:
        continue
    if any(inside(c, b) for b in BLOCKS for c in corners + [(u, v)]) or any(inside(c, [(u - w / 2 - 0.7, v - d / 2 - 0.7), (u + w / 2 + 0.7, v - d / 2 - 0.7), (u + w / 2 + 0.7, v + d / 2 + 0.7), (u - w / 2 - 0.7, v + d / 2 + 0.7)]) for b in BLOCKS for c in b):
        continue
    if u - w / 2 < 32.0 and u + w / 2 > -34.0 and v + d / 2 > 44.0:
        continue
    if any(abs(u - a_) < (w + c) / 2 + 0.5 and abs(v - b) < (d + e) / 2 + 0.5 for a_, b, c, e in spots):
        continue
    spots.append((u, v, w, d))
for i, (u, v, w, d) in enumerate(spots):
    gs = [hgt(x, y) for x, y in ((u - w / 2, v - d / 2), (u + w / 2, v + d / 2), (u - w / 2, v + d / 2), (u + w / 2, v - d / 2))]
    g, g0 = max(gs), min(gs)
    near = sst(30.0, 80.0, angdiff(angle(u, v), CAM)) if v < CY else 1.0
    h = 6.5 + near * rng.choice((4.0, 6.0, 8.0, 10.0))
    mbox(houses[i % len(houses)], u - w / 2, u + w / 2, v - d / 2, v + d / 2, g0 - 1.5, g + h)
    gable(roofs, u - w / 2, u + w / 2, v - d / 2, v + d / 2, g + h, min(w, d) * 0.26, 'x' if w > d else 'y')
    for z in [g + h - 3.0 - 3.4 * m for m in range(int((h - 2.0) / 3.4))]:
        for t in (-0.25, 0.25):
            window(u + w * t, v - d / 2, z, 1.0, 1.6, (0, -1))
        window(u - w / 2, v + d * 0.2, z, 1.0, 1.6, (-1, 0))

finish('brick', brick, M['sdBrick'], smooth_sides=False)
finish('travertine', trav, M['sdTrav'], smooth_sides=False)
finish('stone', stone, M['sdStone'], smooth_sides=False)
for i, bm in enumerate(houses):
    finish(f'houses{i}', bm, M['sdHouse'][i], smooth_sides=False)
finish('roofs', roofs, M['sdRoof'], smooth_sides=False)
windows('frames', M['sdStone'], FRAMES, depth=0.5 * S)
windows('openings', M['sdDark'], WIN, depth=0.7 * S)


# ------------------------------------------------------------------ the ground: the Campo's brick, the pista, the streets
def ground(x, y):
    return hgt(x / S - XO, y / S - YO) * S


def pick(z, nz, x, y):
    u, v = x / S - XO, y / S - YO
    r = math.hypot(u - CX, v - CY)
    if r < RF and 195.0 <= angle(u, v) <= 345.0:
        return 0
    if r < RP + 0.4 and v < CY + 1.5:
        return 1
    return 2


terrain('ground', ground, [M['sdCampo'], M['sdPista'], M['sdStreet']], pick, rings=160, segs=400)

# ------------------------------------------------------------------ people on the Campo
SHIRTS = ('red', 'yellow', 'white', 'blue', 'green', 'denim')
placed = 0
for tries in range(400):
    if placed >= 34:
        break
    a = math.radians(rng.uniform(200.0, 340.0))
    r = rng.uniform(8.0, RF - 4.0)
    u, v = CX + r * math.cos(a), CY + r * math.sin(a)
    if abs(u) < 11.0 and v < FV + 6.0:
        continue
    q = P(u, v, hgt(u, v))
    person(f'visitor{placed}', q.x, q.y, rng.uniform(0, 2 * math.pi), SHIRTS[placed % len(SHIRTS)], scale=1.75 * S / 0.075 * 1.5, z=q.z)
    placed += 1

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('siena')
