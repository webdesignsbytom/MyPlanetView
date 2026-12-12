# The Great Mosque of Kairouan in the high-quality look (hq.py), laid out in metres: the ochre stone
# enclosure with its massive buttresses and corner bastions, the square minaret on the north wall
# rising in three tiers to a little ribbed dome, the white marble courtyard ringed by arcades of
# horseshoe arches on columns, the prayer hall's arcaded front with the ribbed Bahw dome over its
# middle, the raised central nave and transept and the ribbed dome over the mihrab, the Bab Lalla Rihana gate with
# its dome; the whitewashed houses of the medina round it, palms, and worshippers and visitors.
# Run: blender -b --factory-startup -P kairouan.py -- kairouan-1024.png 1024 kairouan.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='grass')
rng = random.Random(720)
M['kwStone'] = masonry('kwStone', '#c9a26a', '#bb955f', scale=95.0, vary='#c19963')
M['kwLight'] = material('kwLight', '#d4b27e', 0.8, vary='#c6a36f', vary_scale=9, bump=0.3, bump_scale=150)
M['kwRoof'] = material('kwRoof', '#d9c29a', 0.9, vary='#cdb58c', vary_scale=6, bump=0.15, bump_scale=200)
M['kwMarble'] = material('kwMarble', '#ece8df', 0.35, vary='#dcd6ca', vary_scale=14, bump=0.05, bump_scale=200)
M['kwColumn'] = material('kwColumn', '#e4ddd0', 0.4, vary='#cfc6b6', vary_scale=20)
M['kwGround'] = material('kwGround', '#cfb68a', 0.9, vary='#c2a87c', vary_scale=5, bump=0.2, bump_scale=300)
M['kwHouse'] = material('kwHouse', '#f2eee6', 0.85, vary='#e6e0d4', vary_scale=8, bump=0.1, bump_scale=200)
M['kwBlue'] = material('kwBlue', '#2f6aa8', 0.5)
M['kwPalm'] = material('kwPalm', '#5f8f3a', 0.8, vary='#4f7f31', vary_scale=14, bump=0.3, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['kwGround']

S = 0.019               # metres to the tile's units
CX0, CY0 = 0.0, -1.0
RC = (PLINTH_R - 0.006) / S
BEFORE = set(bpy.data.objects)
ST, LT, RF, CO, HS, BL = (bmesh.new() for _ in range(6))
XW, YS, YN = 38.3, -63.0, 61.0      # the outer walls' outer faces
T = 1.8                             # their thickness
YH = -22.4                          # the prayer hall's front


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def prism_x(bm, outline, x0, x1):
    """A solid from an outline in (y, z), from x0 to x1."""
    add_prism(bm, [bm.verts.new(P(x0, y, z)) for y, z in outline], [bm.verts.new(P(x1, y, z)) for y, z in outline])


def prism_y(bm, outline, y0, y1):
    """A solid from an outline in (x, z), from y0 to y1."""
    add_prism(bm, [bm.verts.new(P(x, y1, z)) for x, z in outline], [bm.verts.new(P(x, y0, z)) for x, z in outline])


def horseshoe(half, a, zs, top, delta=0.42, steps=16):
    zb = zs - a * math.sin(delta)
    pts = [(-half, zb), (-a * math.cos(delta), zb)]
    for k in range(1, steps):
        t = math.pi + delta - (math.pi + 2 * delta) * k / steps
        pts.append((a * math.cos(t), zs + a * math.sin(t)))
    return pts + [(a * math.cos(delta), zb), (half, zb), (half, top), (-half, top)]


COLS = []


def arcade(bm, ax, ay, bx, by, n, thick, zs, top, a, nside=1):
    """n horseshoe arches from A to B, the band `thick` deep on the `nside` side, on columns."""
    A, B = Vector((ax, ay)), Vector((bx, by))
    tan = B - A
    L = tan.length / n
    tan.normalize()
    nrm = Vector((-tan.y, tan.x)) * nside
    for i in range(n):
        mid = A + tan * L * (i + 0.5)
        out = horseshoe(L / 2, a, zs, top)
        front = [bm.verts.new(P(mid.x + tan.x * u, mid.y + tan.y * u, z)) for u, z in out]
        back = [bm.verts.new(P(mid.x + tan.x * u + nrm.x * thick, mid.y + tan.y * u + nrm.y * thick, z)) for u, z in out]
        add_prism(bm, front, back)
    zb = zs - a * math.sin(0.42)
    for i in range(n + 1):
        c = A + tan * L * i + nrm * thick / 2
        COLS.append((c.x, c.y, zb))


def ribbed_dome(name, mat, cx, cy, z0, r, h, n=20, depth=0.08):
    rings = []
    for k in range(13):
        t = k / 12 * (math.pi / 2)
        rr = max(r * math.cos(t), r * 0.03)
        ring = []
        for j in range(2 * n):
            a = 2 * math.pi * j / (2 * n)
            f = 1.0 if j % 2 == 0 else 1.0 - depth
            ring.append(P(cx + rr * f * math.cos(a), cy + rr * f * math.sin(a), z0 + h * math.sin(t)))
        rings.append(ring)
    loft(name, mat, rings, cap=True, smooth=False)
    lathe(name + 'Finial', M['kwLight'], [(0.0, 0.0), (0.3 * S, 0.1 * S), (0.36 * S, 0.45 * S), (0.12 * S, 0.8 * S), (0.2 * S, 1.0 * S), (0.0, 1.5 * S)],
          P(cx, cy, z0 + h - 0.15), segs=10, smooth=True)


def domed_drum(name, cx, cy, z0, r, hd, hdome):
    cylinder(name + 'Drum', M['kwStone'], r * 1.06 * S, hd * S, P(cx, cy, z0), segs=8)
    cylinder(name + 'Ring', M['kwLight'], r * 1.14 * S, 0.3 * S, P(cx, cy, z0 + hd), segs=8)
    ribbed_dome(name, M['kwLight'], cx, cy, z0 + hd + 0.3, r, hdome)


WIN = []
DOORS = []


def merlons(bm, x0, y0, x1, y1, z, w=0.8, gap=0.55, d=0.5, h=0.9):
    """Crenels along the edges of a rectangle's top, set in from its edge."""
    for (ax, ay, bx, by) in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
        L = math.hypot(bx - ax, by - ay)
        n = int(L // (w + gap))
        tx, ty = (bx - ax) / L, (by - ay) / L
        nx, ny = ty, -tx
        for i in range(n):
            u = (L - n * (w + gap) + gap) / 2 + i * (w + gap) + w / 2
            cx, cy = ax + tx * u - nx * d / 2, ay + ty * u - ny * d / 2
            hw, hd = abs(tx) * w / 2 + abs(nx) * d / 2, abs(ty) * w / 2 + abs(ny) * d / 2
            box3(bm, cx - hw, cy - hd, cx + hw, cy + hd, z, z + h)


# ------------------------------------------------------------------ the floor, the outer walls, buttresses, bastions
box3(CO, -XW + T, YS + T, XW - T, YN - T, 0.0, 0.25)                             # the marble floor
for x0, x1, y0, y1, z in ((-XW, XW, YS, YS + T, 9.65), (-XW, XW, YN - T, YN, 8.05)):
    box3(ST, x0, y0, x1, y1, 0.0, z)
for sx in (-1, 1):
    box3(ST, sx * XW, YS, sx * (XW - T), YH, 0.0, 9.6)
    box3(ST, sx * XW, YH, sx * (XW - T), YN, 0.0, 8.0)
for sx in (-1, 1):
    for sy, z in ((-1, 10.6), (1, 9.0)):
        y = YS if sy < 0 else YN
        box3(ST, sx * (XW + 2.2), y - 2.6, sx * (XW - 3.2), y + 2.6, 0.0, z)
        box3(LT, sx * (XW + 2.4), y - 2.8, sx * (XW - 3.4), y + 2.8, z, z + 0.3)
GATES = {(1, -40.0), (-1, -8.0), (1, 22.0)}
for sx in (-1, 1):
    y = YS + 9.0
    while y < YN - 7.0:
        if not any(g[0] == sx and abs(g[1] - y) < 6.0 for g in GATES):
            zt = 9.2 if y < YH else 7.6
            prism_y(ST, [(sx * XW, 0.0), (sx * (XW + 2.3), 0.0), (sx * (XW + 1.0), zt), (sx * XW, zt)][::sx], y - 1.2, y + 1.2)
        y += 9.0
for sy, yy, zt in ((-1, YS, 9.2), (1, YN, 7.6)):
    x = -XW + 9.0
    while x < XW - 7.0:
        if not (sy > 0 and abs(x) < 9.0):
            prism_x(ST, [(yy, 0.0), (yy + sy * 2.3, 0.0), (yy + sy * 1.0, zt), (yy, zt)][::-sy], x - 1.2, x + 1.2)
        x += 9.0

# ------------------------------------------------------------------ the gates
for sx, y in GATES:
    q = P(sx * XW, y, 0.0)
    if (sx, y) == (1, -40.0):                                                   # Bab Lalla Rihana
        box3(ST, XW - 0.5, y - 3.6, XW + 4.4, y + 3.6, 0.0, 11.0)
        box3(LT, XW - 0.7, y - 3.8, XW + 4.6, y + 3.8, 11.0, 11.4)
        merlons(LT, XW - 0.5, y - 3.6, XW + 4.4, y + 3.6, 11.4, w=0.7, gap=0.5, d=0.4, h=0.7)
        domed_drum('gateDome', XW + 1.95, y, 11.4, 2.2, 1.2, 2.6)
        for nx, ny, px, py in ((1, 0, XW + 4.4, y), (0, -1, XW + 1.95, y - 3.6), (0, 1, XW + 1.95, y + 3.6)):
            qq = P(px, py, 0.25)
            DOORS.append((qq.x, qq.y, qq.z, 3.0 * S, 6.2 * S, (nx, ny), 'round'))
    else:
        DOORS.append((q.x, q.y, G + 0.25 * S, 2.6 * S, 4.8 * S, (sx, 0), 'round'))
        box3(LT, sx * XW, y - 2.4, sx * (XW + 0.5), y + 2.4, 0.0, 6.4)

# ------------------------------------------------------------------ the courtyard's arcades and galleries
XA, YA0, YA1 = 29.0, -19.0, 52.0     # the arcades' fronts
for sx in (-1, 1):
    arcade(ST, sx * XA, YA0, sx * XA, YA1, 19, 0.9, 3.9, 6.6, 1.45, nside=-sx)
    box3(RF, sx * (XA - 0.15), YA0, sx * (XW - T + 0.1), YN - T + 0.1, 6.6, 7.0)
    box3(LT, sx * (XA - 0.3), YA0 - 0.3, sx * (XA + 1.1), YA1, 6.6, 6.95)
arcade(ST, -XA, YA1, XA, YA1, 16, 0.9, 3.9, 6.65, 1.45, nside=1)
box3(RF, -XA, YA1 - 0.15, XA, YN - T + 0.1, 6.65, 7.05)
box3(LT, -XA - 0.3, YA1 - 0.3, XA + 0.3, YA1 + 1.1, 6.65, 7.0)
# the prayer hall's front: its arcade, the hall's roof behind, the raised nave
arcade(ST, -XA, YA0, XA, YA0, 16, 0.9, 3.9, 6.7, 1.45, nside=-1)
box3(RF, -XW + T - 0.1, YH, XW - T + 0.1, YA0 + 0.1, 6.7, 7.1)
box3(LT, -XA - 0.3, YA0 - 1.1, XA + 0.3, YA0 + 0.3, 6.7, 7.05)
box3(ST, -XW + T, YH - 1.0, XW - T, YH, 0.0, 9.5)                                # the hall's front wall
box3(RF, -XW + T - 0.1, YS + T - 0.1, XW - T + 0.1, YH - 0.9, 9.0, 9.5)
for k in range(-6, 7):
    if k:
        q = P(k * 4.6, YH, 7.4)
        WIN.append((q.x, q.y, q.z, 1.1 * S, 1.5 * S, (0.0, 1.0), 'round'))
box3(ST, -4.4, YS + T, 4.4, YH - 0.6, 9.0, 11.4)                                # the raised nave
box3(LT, -4.6, YS + T - 0.2, 4.6, YH - 0.4, 11.4, 11.7)
box3(ST, -XW + T, YS + T, XW - T, YS + 11.0, 9.0, 11.3)                          # the raised transept along the qibla wall
box3(LT, -XW + T - 0.2, YS + T - 0.2, XW - T + 0.2, YS + 11.2, 11.3, 11.6)
for k in range(5):
    y = YS + 7.0 + k * 6.5
    for sx in (-1, 1):
        q = P(sx * 4.4, y, 9.8)
        WIN.append((q.x, q.y, q.z, 1.0 * S, 1.3 * S, (sx, 0.0), 'round'))
# the Bahw dome over the middle of the front
box3(ST, -4.6, YA0 - 7.0, 4.6, YA0 + 1.2, 0.0, 12.4)
box3(LT, -4.8, YA0 - 7.2, 4.8, YA0 + 1.4, 12.4, 12.75)
merlons(LT, -4.6, YA0 - 7.0, 4.6, YA0 + 1.2, 12.75, w=0.7, gap=0.5, d=0.4, h=0.7)
q = P(0.0, YA0 + 1.2, 0.25)
DOORS.append((q.x, q.y, q.z, 4.2 * S, 8.0 * S, (0.0, 1.0), 'round'))
for dx in (-2.6, 0.0, 2.6):
    q = P(dx, YA0 + 1.2, 10.0)
    WIN.append((q.x, q.y, q.z, 0.8 * S, 1.6 * S, (0.0, 1.0), 'round'))
domed_drum('bahw', 0.0, YA0 - 2.9, 12.75, 3.3, 1.6, 3.6)
# the mihrab dome
box3(ST, -5.2, YS + T, 5.2, YS + 12.0, 9.0, 13.0)
box3(LT, -5.4, YS + T - 0.2, 5.4, YS + 12.2, 13.0, 13.35)
domed_drum('mihrab', 0.0, YS + 6.9, 13.35, 4.0, 2.2, 4.2)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    q = P(4.24 * math.cos(a), YS + 6.9 + 4.24 * math.sin(a), 13.75)
    WIN.append((q.x, q.y, q.z, 1.1 * S, 1.4 * S, (math.cos(a), math.sin(a)), 'round'))

# ------------------------------------------------------------------ the minaret
MY = YN - 1.5                                                                    # its middle
rings = []
for z, h in ((0.0, 5.3), (19.0, 4.75)):
    rings.append([P(sx * h, MY + sy * h, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
loft('minaret1', M['kwStone'], rings, cap=True, smooth=False)
box3(LT, -5.0, MY - 5.0, 5.0, MY + 5.0, 19.0, 19.35)
merlons(LT, -4.95, MY - 4.95, 4.95, MY + 4.95, 19.35, w=0.75, gap=0.55, d=0.45, h=0.95)
for z in (4.0, 9.0, 14.0):
    hw = 5.3 - 0.55 * (z + 1.0) / 19.0
    for nx, ny in ((0, 1), (1, 0), (-1, 0), (0, -1)):
        q = P(nx * hw, MY + ny * hw, z)
        WIN.append((q.x, q.y, q.z, 0.55 * S, 1.8 * S, (nx, ny), 'round'))
box3(ST, -3.8, MY - 3.8, 3.8, MY + 3.8, 19.0, 24.2)
box3(LT, -4.0, MY - 4.0, 4.0, MY + 4.0, 24.2, 24.5)
merlons(LT, -3.75, MY - 3.75, 3.75, MY + 3.75, 24.5, w=0.65, gap=0.45, d=0.4, h=0.8)
for k in (-1.9, 0.0, 1.9):
    for nx, ny in ((0, 1), (1, 0), (-1, 0), (0, -1)):
        q = P(nx * 3.8 + abs(ny) * k, MY + ny * 3.8 + abs(nx) * k, 20.6)
        WIN.append((q.x, q.y, q.z, 1.0 * S, 2.4 * S, (nx, ny), 'round'))
box3(ST, -2.5, MY - 2.5, 2.5, MY + 2.5, 24.2, 27.4)
box3(LT, -2.7, MY - 2.7, 2.7, MY + 2.7, 27.4, 27.7)
for nx, ny in ((0, 1), (1, 0), (-1, 0), (0, -1)):
    q = P(nx * 2.5, MY + ny * 2.5, 24.9)
    WIN.append((q.x, q.y, q.z, 1.3 * S, 2.0 * S, (nx, ny), 'round'))
domed_drum('minaretDome', 0.0, MY, 27.7, 2.0, 0.6, 2.4)

# ------------------------------------------------------------------ the courtyard's cisterns, the houses, palms, people
for x, y in ((-8.0, 12.0), (8.0, 12.0), (0.0, 30.0)):
    cylinder(f'wellHead{x:.0f}{y:.0f}', M['kwMarble'], 0.8 * S, 0.9 * S, P(x, y, 0.25), segs=16)
    cylinder(f'wellHole{x:.0f}{y:.0f}', M['shadow'], 0.5 * S, 0.02 * S, P(x, y, 1.15), segs=16)
for sx in (-1, 1):
    for gx in range(6):
        for gy in range(-8, 9):
            x = sx * (46.0 + gx * 9.0 + rng.uniform(-1.2, 1.2))
            y = gy * 9.0 + rng.uniform(-1.2, 1.2)
            w, d, h = rng.uniform(5.5, 8.0), rng.uniform(5.5, 8.0), rng.uniform(4.0, 7.2)
            if rad(x, y) + max(w, d) * 0.75 > RC - 1.5 or rng.random() < 0.12:
                continue
            if (sx, gx) == (1, 0) and -48.0 < y < -32.0:
                continue
            box3(HS, x - w / 2, y - d / 2, x + w / 2, y + d / 2, 0.0, h)
            box3(HS, x - w / 2 - 0.15, y - d / 2 - 0.15, x + w / 2 + 0.15, y + d / 2 + 0.15, h, h + 0.35)
            if rng.random() < 0.5:
                box3(HS, x - w / 2 + 0.6, y - d / 2 + 0.6, x - w / 2 + 3.0, y - d / 2 + 3.0, h + 0.35, h + 2.6)
            for nx, ny in ((0, 1), (-sx, 0)):
                q = P(x + nx * w / 2 + ny * rng.uniform(-1.5, 1.5) * 0, y + ny * d / 2, 0.0)
                BL_SPEC = (q.x, q.y, q.z, 1.1 * S, 2.1 * S, (nx, ny), 'round')
                DOORS.append(('blue',) + BL_SPEC)
            for nx, ny in ((0, 1), (-sx, 0)):
                q = P(x + nx * w / 2, y + ny * d / 2, h - 2.0)
                WIN.append((q.x, q.y, q.z, 0.8 * S, 0.9 * S, (nx, ny), 'rect'))
FRONDS = bmesh.new()
for x, y in ((44.0, -40.0), (45.0, -30.0), (-44.0, -2.0), (-45.0, 8.0), (44.0, 30.0), (-44.0, -46.0), (44.0, 14.0)):
    if rad(x, y) > RC - 5.0:
        continue
    h = rng.uniform(10.0, 13.0)
    q0, q1 = P(x, y, 0.0), P(x + rng.uniform(-0.8, 0.8), y + rng.uniform(-0.8, 0.8), h)
    bar(f'palm{x:.0f}{y:.0f}', M['trunk'], q0, q1, 0.4 * S)
    for j in range(12):
        a = 2 * math.pi * j / 12 + rng.uniform(-0.2, 0.2)
        up = rng.uniform(-0.2, 0.5)
        ln = rng.uniform(3.4, 4.2)
        dvec = Vector((math.cos(a), math.sin(a), 0.0))
        side = Vector((-math.sin(a), math.cos(a), 0.0))
        mid = q1 + dvec * ln * 0.5 * S + Vector((0, 0, (0.8 + up) * S))
        tip = q1 + dvec * ln * S + Vector((0, 0, (-1.0 + up * 2.0) * S))
        FRONDS.faces.new([FRONDS.verts.new(v) for v in (q1, mid - side * 0.55 * S, tip, mid + side * 0.55 * S)])
finish('fronds', FRONDS, M['kwPalm'], smooth_sides=False)
SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(rng.uniform(-24.0, 24.0), rng.uniform(-14.0, 46.0), 0.25) for _ in range(16)] + \
        [(rng.uniform(40.5, 43.5), rng.uniform(-36.0, 20.0), 0.0) for _ in range(5)] + [(rng.uniform(-43.5, -40.5), rng.uniform(-20.0, 30.0), 0.0) for _ in range(4)]
for k, (x, y, z) in enumerate(SPOTS):
    if rad(x, y) > RC - 3.0:
        continue
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'yellow', 'blue', 'green', 'denim', 'white')), scale=SC, z=q.z)

for x, y, zb in COLS:
    box3(LT, x - 0.38, y - 0.38, x + 0.38, y + 0.38, 0.25, 0.45)
    bmesh.ops.create_cone(CO, cap_ends=True, segments=12, radius1=0.26 * S, radius2=0.23 * S, depth=(zb - 0.75) * S, matrix=Matrix.Translation(P(x, y, 0.45 + (zb - 0.75) / 2)))
    box3(LT, x - 0.45, y - 0.45, x + 0.45, y + 0.45, zb - 0.3, zb)
windows('doors', M['shadow'], [d for d in DOORS if d[0] != 'blue'], depth=0.5 * S)
windows('blueDoors', M['kwBlue'], [d[1:] for d in DOORS if d[0] == 'blue'], depth=0.25 * S)
windows('windows', M['shadow'], WIN, depth=0.4 * S)
finish('stone', ST, M['kwStone'], smooth_sides=False)
finish('stoneLight', LT, M['kwLight'], smooth_sides=False)
finish('roofs', RF, M['kwRoof'], smooth_sides=False)
finish('marble', CO, M['kwColumn'], smooth_sides=False)
finish('houses', HS, M['kwHouse'], smooth_sides=False)

R = Matrix.Rotation(math.radians(168.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('kairouan')
