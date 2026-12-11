# Mycenae in the high-quality look (hq.py), laid out in metres (the citadel drawn smaller than it is):
# the Lion Gate at the head of its court, its two great jambs and lintel of conglomerate, the
# relieving triangle above filled by the relief slab (the column on its altars between the two
# lions, their heads long lost); the court's ashlar walls, the bastion on its right; the citadel's
# Cyclopean walls running away from it round the rocky hill, their tops broken; inside, the ramp
# climbing past Grave Circle A's double ring of upright slabs and its shaft graves, the foundations of
# houses on the slope and the palace's on the summit; the approach ramp up from the plain, dry grass,
# scrub, rocks, olives and a few cypresses, and people.
# Run: blender -b --factory-startup -P mycenae.py -- mycenae-1024.png 1024 mycenae.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1250)
S = 0.0375              # metres to the tile's units
RC = 1.48 / S

M['myGrass'] = material('myGrass', '#b9a46c', 0.9, vary='#a99760', vary_scale=18, bump=0.3, bump_scale=200)
M['myScrub'] = material('myScrub', '#7f8550', 0.9, vary='#6f7745', vary_scale=30, bump=0.5, bump_scale=200)
M['myRock'] = layered('myRock', ['#9c968a', '#8a857a', '#aaa498'], scale=8.0, distortion=2.5, rough=0.9, bump=0.6, bump_scale=90, axis='Z')
M['myPath'] = material('myPath', '#d2c3a2', 0.9, vary='#c4b493', vary_scale=40, bump=0.3, bump_scale=400)
M['myCyclop'] = cavity(masonry('myCyclop', '#bdb5a3', '#8a8273', scale=26.0, rough=0.9, vary='#aea694'), 0.02, 0.55)
M['myRubble'] = masonry('myRubble', '#b7ae9a', '#8d8574', scale=60.0, rough=0.9, vary='#a9a08c')
M['myAshlar'] = cavity(ashlar('myAshlar', '#b0a28c', '#998d7a', '#a4967f', 2.9, 1.3, S, rough=0.85), 0.015, 0.55)
M['myRelief'] = cavity(material('myRelief', '#c4bba6', 0.8, vary='#b8af99', vary_scale=40, bump=0.3, bump_scale=600), 0.008, 0.5)
M['myOlive'] = material('myOlive', '#8b9b64', 0.8, vary='#7d8d58', vary_scale=20, bump=0.4, bump_scale=90)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


GC = (13.0, 15.0)       # Grave Circle A's middle


def ground(x, y):
    """The hill rising from the plain at the front to the summit behind, levelled at Grave Circle A."""
    g = 0.09 * (y + 46.0) + 3.0 * math.exp(-((x - 4.0) ** 2 + (y - 30.0) ** 2) / 260.0)
    d = math.hypot(x - GC[0], y - GC[1])
    if d < 11.5:
        lv = 0.09 * (GC[1] + 46.0) + 3.0 * math.exp(-((GC[0] - 4.0) ** 2 + (GC[1] - 30.0) ** 2) / 260.0)
        g += (lv - g) * smooth((11.5 - d) / 2.5)
    return max(0.0, g)


def H(x, y):
    rim = smooth((1.48 - math.hypot(x, y)) / 0.34)
    return ground(x / S, y / S) * S * rim


def HG(x, y):
    return H(x * S, y * S) / S


PATH = [(-22.0, -28.5), (-9.0, -18.0), (0.0, -10.0), (0.0, 2.0), (4.0, 7.0), (5.0, 14.0), (3.0, 24.0)]


def near_path(x, y, w=2.6):
    for (ax, ay), (bx, by) in zip(PATH, PATH[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        if math.hypot(x - ax - t * dx, y - ay - t * dy) < w:
            return True
    return abs(x) < 4.6 and -9.5 < y < 0.5


def pick(z, nz, x, y):
    mx, my = x / S, y / S
    return 1 if nz < 0.55 else 0


bpy.data.objects['turf'].data.materials[0] = M['myGrass']
land = terrain('hill', H, [M['myGrass'], M['myRock'], M['myPath'], M['myScrub']], pick, rings=180, segs=420)
BEFORE = set(bpy.data.objects)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


CYC, ASH, REL, DARK, STONES = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def xz_prism(bm, pts, y0, y1):
    """A solid from an outline in the x-z plane, between y0 and y1."""
    add_prism(bm, [bm.verts.new(P(x, y0, z)) for x, z in pts], [bm.verts.new(P(x, y1, z)) for x, z in pts])


def wall(bm, pts, thick, h0, h1, inward='right', piece=1.7, rough=0.7):
    """A wall along pts (its outer face), `thick` deep on the inner side, standing h0 above the ground
    at its start and h1 at its end, its top broken: a smoothed random walk."""
    segs = list(zip(pts, pts[1:]))
    total = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs)
    s = 0.0
    walk = 0.0
    for a, b in segs:
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        nx, ny = (dy, -dx) if inward == 'right' else (-dy, dx)
        ext = thick / 2
        n = max(1, int((L + 2 * ext) / piece))
        tops = []
        for k in range(n + 1):
            walk = 0.7 * walk + rng.uniform(-1.0, 1.0) * rough
            tops.append(walk)
        for k in range(n):
            t0, t1 = -ext + (L + 2 * ext) * k / n, -ext + (L + 2 * ext) * (k + 1) / n
            o0 = (a[0] + dx * t0, a[1] + dy * t0)
            o1 = (a[0] + dx * t1, a[1] + dy * t1)
            i0 = (o0[0] + nx * thick, o0[1] + ny * thick)
            i1 = (o1[0] + nx * thick, o1[1] + ny * thick)
            f0 = (s + t0) / total
            f1 = (s + t1) / total
            z0 = HG(*o0) + h0 + (h1 - h0) * f0 + tops[k]
            z1 = HG(*o1) + h0 + (h1 - h0) * f1 + tops[k + 1]
            zb = min(HG(*o0), HG(*o1), HG(*i0), HG(*i1)) - 1.5
            quad = [o0, o1, i1, i0]
            add_prism(bm, [bm.verts.new(P(x, y, zb)) for x, y in quad], [bm.verts.new(P(x, y, zz)) for (x, y), zz in zip(quad, (z0, z1, z1, z0))])
        s += L


# ------------------------------------------------------------------ the Lion Gate
Z0 = HG(0.0, 0.0)
GS = 1.3                # the gate drawn a little larger than it is, to read on the tile
GY0, GY1 = -0.4, 4.0    # the gate wall's front and back
GW = 3.6 * GS           # the gate wall's half width


def gp(pts):
    return [(u * GS, Z0 + v * GS) for u, v in pts]


box3(ASH, -GW, GY0, -1.55 * GS, GY1, Z0 - 1.5, Z0 + 4.1 * GS)          # the jambs' walls
box3(ASH, 1.55 * GS, GY0, GW, GY1, Z0 - 1.5, Z0 + 4.1 * GS)
box3(ASH, -2.45 * GS, GY0 - 0.15, 2.45 * GS, GY1, Z0 + 3.1 * GS, Z0 + 4.1 * GS)   # the lintel
box3(ASH, -1.65 * GS, GY0, 1.65 * GS, GY1, Z0 - 0.4, Z0 + 0.06)        # the threshold
xz_prism(ASH, gp([(-3.6, 4.1), (-1.8, 4.1), (-0.05, 7.45), (-0.05, 8.2), (-3.6, 8.2)]), GY0, GY1)
xz_prism(ASH, gp([(0.05, 7.45), (1.8, 4.1), (3.6, 4.1), (3.6, 8.2), (0.05, 8.2)]), GY0, GY1)
xz_prism(ASH, gp([(-0.06, 7.45), (0.06, 7.45), (0.06, 8.2), (-0.06, 8.2)]), GY0, GY1)
# the relief slab, set back a little in the triangle, and the relief on it
xz_prism(REL, gp([(-1.74, 4.12), (1.74, 4.12), (0.0, 7.36)]), 0.0, 0.7)
LION = [(-1.62, 0.02), (-1.12, 0.02), (-1.02, 0.42), (-0.86, 0.66), (-0.58, 0.86), (-0.52, 0.95), (-0.40, 0.66), (-0.30, 0.66),
        (-0.34, 1.25), (-0.36, 1.95), (-0.58, 2.02), (-0.78, 1.70), (-1.02, 1.20), (-1.22, 0.86), (-1.42, 0.55)]
for sx in (-1, 1):
    pts = [(sx * u, 4.12 + v) for u, v in LION]
    if sx > 0:
        pts.reverse()
    xz_prism(REL, gp(pts), -0.16, 0.02)
xz_prism(REL, gp([(-0.36, 4.12), (0.36, 4.12), (0.36, 4.68), (0.4, 4.68), (0.4, 4.78), (-0.4, 4.78), (-0.4, 4.68), (-0.36, 4.68)]), -0.16, 0.02)
xz_prism(REL, gp([(-0.12, 4.78), (0.12, 4.78), (0.17, 6.62), (0.26, 6.78), (0.25, 6.92), (-0.25, 6.92), (-0.26, 6.78), (-0.17, 6.62)]), -0.16, 0.02)

# the court: the ashlar wall on its left, the bastion on its right
wall(ASH, [(-GW, 4.0), (-GW, -4.5)], 5.0, 7.6, 6.6, inward='right', rough=0.2)
BZ = HG(9.0, -4.0) + 7.2
pts = [(GW, -9.5), (13.0, -9.5), (13.0, 1.5), (GW, 1.5)]
add_prism(ASH, [ASH.verts.new(P(x, y, min(HG(x, y) for x, y in pts) - 1.5)) for x, y in pts], [ASH.verts.new(P(x, y, BZ)) for x, y in pts])
# the circuit's Cyclopean walls, running away round the hill
wall(CYC, [(-GW, -4.5), (-14.0, -3.0), (-23.0, 3.0), (-28.0, 14.0), (-28.5, 22.0)], 5.0, 6.4, 3.2, inward='right')
wall(CYC, [(13.0, 1.5), (20.0, 2.5), (27.0, 10.0), (29.5, 20.0)], 5.0, 6.0, 3.0, inward='left')
wall(CYC, [(-22.0, 27.0), (-14.0, 33.5), (-4.0, 36.0)], 3.5, 2.6, 1.6, inward='right')

# ------------------------------------------------------------------ Grave Circle A: a double ring of upright slabs, the shaft graves
for ring_r in (8.4, 9.5):
    n = int(2 * math.pi * ring_r / 0.9)
    for k in range(n):
        t = 2 * math.pi * k / n
        if abs(((t - math.radians(215.0)) + math.pi) % (2 * math.pi) - math.pi) < 0.22:
            continue                                    # the entrance, towards the gate
        x, y = GC[0] + ring_r * math.cos(t), GC[1] + ring_r * math.sin(t)
        tx, ty = -math.sin(t), math.cos(t)
        quad = [(x - tx * 0.42 - math.cos(t) * 0.14, y - ty * 0.42 - math.sin(t) * 0.14), (x + tx * 0.42 - math.cos(t) * 0.14, y + ty * 0.42 - math.sin(t) * 0.14),
                (x + tx * 0.42 + math.cos(t) * 0.14, y + ty * 0.42 + math.sin(t) * 0.14), (x - tx * 0.42 + math.cos(t) * 0.14, y - ty * 0.42 + math.sin(t) * 0.14)]
        zg = HG(x, y)
        add_prism(STONES, [STONES.verts.new(P(qx, qy, zg - 0.4)) for qx, qy in quad], [STONES.verts.new(P(qx, qy, zg + 1.15 + rng.uniform(-0.1, 0.1))) for qx, qy in quad])
for k, (dx, dy, w, d, a) in enumerate(((-3.0, 2.0, 2.4, 3.6, 0.3), (2.6, 3.0, 2.0, 3.2, -0.2), (-1.0, -3.4, 2.6, 3.0, 0.1), (3.6, -2.0, 1.8, 2.6, 0.5))):
    c, s_ = math.cos(a), math.sin(a)
    quad = [(GC[0] + dx + c * u - s_ * v, GC[1] + dy + s_ * u + c * v) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
    zg = HG(GC[0], GC[1])
    add_prism(STONES, [STONES.verts.new(P(x, y, zg - 0.05)) for x, y in quad], [STONES.verts.new(P(x, y, zg + 0.35)) for x, y in quad])
    inner = [(GC[0] + dx + c * u - s_ * v, GC[1] + dy + s_ * u + c * v) for u, v in ((-w / 2 + 0.35, -d / 2 + 0.35), (w / 2 - 0.35, -d / 2 + 0.35), (w / 2 - 0.35, d / 2 - 0.35), (-w / 2 + 0.35, d / 2 - 0.35))]
    DARK_BM = bmesh.new()
    add_prism(DARK_BM, [DARK_BM.verts.new(P(x, y, zg + 0.3)) for x, y in inner], [DARK_BM.verts.new(P(x, y, zg + 0.38)) for x, y in inner])
    finish(f'shaft{k}', DARK_BM, M['shadow'], smooth_sides=False)

# ------------------------------------------------------------------ the foundations of houses and the palace inside
def footings(cx, cy, w, d, a=0.0, rooms=1, h=1.1):
    c, s_ = math.cos(a), math.sin(a)

    def at(u, v):
        return (cx + c * u - s_ * v, cy + s_ * u + c * v)
    lines = [((-w / 2, -d / 2), (w / 2, -d / 2)), ((w / 2, -d / 2), (w / 2, d / 2)), ((w / 2, d / 2), (-w / 2, d / 2)), ((-w / 2, d / 2), (-w / 2, -d / 2))]
    for r in range(1, rooms):
        u = -w / 2 + w * r / rooms
        lines.append(((u, -d / 2), (u, d / 2)))
    for (u0, v0), (u1, v1) in lines:
        L = math.hypot(u1 - u0, v1 - v0)
        du, dv = (u1 - u0) / L * 0.4, (v1 - v0) / L * 0.4
        nu, nv = -dv, du
        quad = [at(u0 - du - nu, v0 - dv - nv), at(u1 + du - nu, v1 + dv - nv), at(u1 + du + nu, v1 + dv + nv), at(u0 - du + nu, v0 - dv + nv)]
        hh = h * rng.uniform(0.7, 1.1)
        add_prism(STONES, [STONES.verts.new(P(x, y, min(HG(x, y) for x, y in quad) - 0.8)) for x, y in quad], [STONES.verts.new(P(x, y, HG(x, y) + hh)) for x, y in quad])


footings(-12.0, 11.0, 9.0, 6.0, 0.2, rooms=2)
footings(-17.0, 22.0, 8.0, 6.0, 0.4, rooms=2)
footings(-6.0, 20.0, 6.0, 6.0, -0.1)
footings(22.0, 22.0, 7.0, 5.0, -0.4, rooms=2)
footings(5.0, 26.0, 15.0, 9.0, 0.05, rooms=3, h=0.9)
cylinder('hearth', M['myAshlar'], 1.6 * S, 0.5 * S, P(8.5, 26.0, HG(8.5, 26.0) - 0.1), segs=24)
footings(-3.5, 7.5, 5.0, 4.0, 0.0)

# ------------------------------------------------------------------ the paths, draped on the ground
RIB = bmesh.new()
pts = []
for (ax, ay), (bx, by) in zip(PATH, PATH[1:]):
    n = max(1, int(math.hypot(bx - ax, by - ay) / 0.8))
    pts += [(ax + (bx - ax) * k / n, ay + (by - ay) * k / n) for k in range(n)]
pts.append(PATH[-1])
prev = None
for k, (x, y) in enumerate(pts):
    a, b = pts[max(0, k - 1)], pts[min(len(pts) - 1, k + 1)]
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    w = 2.3 if y < -9.0 or y > 1.0 else 4.3
    row = [RIB.verts.new(P(x + nx * w * u, y + ny * w * u, HG(x + nx * w * u, y + ny * w * u) + 0.07)) for u in (-1.0, -0.5, 0.0, 0.5, 1.0)]
    if prev:
        for j in range(4):
            RIB.faces.new((prev[j], prev[j + 1], row[j + 1], row[j]))
    prev = row
finish('path', RIB, M['myPath'], smooth_sides=False)
BUSH = []
for k in range(70):
    x, y = rng.uniform(-36.0, 36.0), rng.uniform(-36.0, 36.0)
    if math.hypot(x, y) > RC - 3.0 or near_path(x, y, 4.0) or (abs(x) < 16.0 and -40.0 < y < 4.0) or math.hypot(x - GC[0], y - GC[1]) < 11.0:
        continue
    for j in range(3):
        r = rng.uniform(0.7, 1.2)
        BUSH.append((P(x + rng.uniform(-0.9, 0.9), y + rng.uniform(-0.9, 0.9), HG(x, y) + r * 0.3).to_tuple(), r * S, 0.75))
blob_cloud('scrub', M['myScrub'], BUSH)

# ------------------------------------------------------------------ rocks, olives, cypresses, people
ROCKS = []
for (cx, cy, n) in ((-31.0, -10.0, 7), (22.0, -22.0, 6), (31.0, -4.0, 6), (-12.0, 34.0, 5), (20.0, 30.0, 5), (-20.0, -24.0, 4)):
    for k in range(n):
        x, y = cx + rng.uniform(-4.0, 4.0), cy + rng.uniform(-4.0, 4.0)
        if math.hypot(x, y) > RC - 2.5 or near_path(x, y, 3.2):
            continue
        r = rng.uniform(0.8, 2.0)
        ROCKS.append((P(x, y, HG(x, y) + r * 0.2).to_tuple(), r * S, rng.uniform(0.55, 0.8)))
blob_cloud('rocks', M['myRock'], ROCKS)
OLIVES = []
for k, (x, y) in enumerate(((16.0, -28.0), (24.0, -27.0), (30.0, -16.0), (10.0, -33.0), (-32.0, -18.0), (-34.0, -4.0), (-24.0, -14.0))):
    if math.hypot(x, y) > RC - 3.0:
        continue
    z = HG(x, y)
    cylinder(f'oliveTrunk{k}', M['trunk'], 0.35 * S, 2.6 * S, P(x, y, z - 0.2), segs=8, r2=0.25 * S)
    for j in range(4):
        OLIVES.append((P(x + rng.uniform(-1.3, 1.3), y + rng.uniform(-1.3, 1.3), z + 3.2 + rng.uniform(-0.3, 0.5)).to_tuple(), rng.uniform(1.4, 2.0) * S, 0.7))
blob_cloud('olives', M['myOlive'], OLIVES)
for k, (x, y) in enumerate(((-24.0, 30.0), (26.0, 26.0))):
    q = P(x, y, HG(x, y) - 0.2)
    cypress(f'cyp{k}', q.x, q.y, h=11.0 * S, r=1.4 * S, z=q.z)
SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(-18.0, -25.5), (-13.0, -21.5), (-5.0, -15.0), (-1.5, -7.0), (2.0, -4.5), (-1.0, -2.5), (4.0, 9.0), (5.5, 16.0), (3.0, 22.0), (9.0, 9.5), (-10.0, 15.0), (14.0, 4.5)]
for k, (x, y) in enumerate(SPOTS):
    x, y = x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.6, 0.6)
    q = P(x, y, HG(x, y))
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.001)

finish('cyclopean', CYC, M['myCyclop'], smooth_sides=False)
finish('ashlar', ASH, M['myAshlar'], smooth_sides=False)
finish('relief', REL, M['myRelief'], smooth_sides=False)
finish('stones', STONES, M['myRubble'], smooth_sides=False)

R = Matrix.Rotation(math.radians(-28.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
land.matrix_world = R @ land.matrix_world
render('mycenae')
