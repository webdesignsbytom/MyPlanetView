# The Palace of Fontainebleau in the high-quality look (hq.py), laid out in metres (the Cour du Cheval
# Blanc drawn a little smaller than it is): the long range across the court's head and its two wings
# reaching forward, of salmon brick framed in cream stone (pilasters, string courses, cornices, the
# windows' surrounds), under tall blue slate roofs with dormers and stone chimneys; the pavilions
# standing up out of the ranges with their own steep hipped roofs, the clock pavilion in the middle
# with its lantern; in front of it the famous horseshoe staircase, its two curved flights with their
# parapets coming down from the landing to the court; the court in gravel with its two lawns and the
# axis to the stair; the park's trees behind, and people.
# Run: blender -b --factory-startup -P fontainebleau.py -- fontainebleau-1024.png 1024 fontainebleau.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1528)
S = 0.0186              # metres to the tile's units
SHIFT = -15.0           # the whole court moved forward, so the palace stands in the middle
RC = 1.48 / S

M['fbBrick'] = cavity(material('fbBrick', '#c4785c', 0.8, vary='#b56a50', vary_scale=60, bump=0.15, bump_scale=400), 0.02, 0.6)
M['fbStone'] = cavity(ashlar('fbStone', '#ece2cc', '#b9ac93', '#e3d7bd', 1.2, 0.55, S), 0.02, 0.55)
M['fbSlate'] = material('fbSlate', '#4e5a6a', 0.55, vary='#455061', vary_scale=18, bump=0.15, bump_scale=300)
M['fbGravel'] = material('fbGravel', '#ddd2ba', 0.9, vary='#cfc3a8', vary_scale=60, bump=0.3, bump_scale=600)
M['fbLawn'] = material('fbLawn', '#5daa3a', 0.85, vary='#53a034', vary_scale=20, bump=0.15, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['fbGravel']


def P(x, y, z):
    return Vector((x * S, (y + SHIFT) * S, G + z * S))


BEFORE = set(bpy.data.objects)
BRICK, STONE, SLATE, LEAD = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
GLASS, DARK, DOORS = [], [], []
ZE = 13.3               # the ranges' eaves
Y0, Y1 = 40.0, 54.0     # the head range's front and back
XW0, XW1 = 48.0, 60.0   # the wings' inner and outer faces
YF = -28.0              # the wings' front


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def spec(lst, x, y, z, w, h, nx, ny, shape):
    q = P(x, y, z)
    lst.append((q.x, q.y, q.z, w * S, h * S, (nx, ny), shape))


def hip(bm, x0, y0, x1, y1, z, rise, o=0.6):
    """A hipped roof over a rectangle, its ridge along the longer side (a pyramid when square)."""
    xa, xb, ya, yb = x0 - o, x1 + o, y0 - o, y1 + o
    w, d = xb - xa, yb - ya
    cx, cy = (xa + xb) / 2, (ya + yb) / 2
    if w >= d:
        r = max(0.05, (w - d) / 2)
        top = [(cx - r, cy - 0.05), (cx + r, cy - 0.05), (cx + r, cy + 0.05), (cx - r, cy + 0.05)]
    else:
        r = max(0.05, (d - w) / 2)
        top = [(cx - 0.05, cy - r), (cx + 0.05, cy - r), (cx + 0.05, cy + r), (cx - 0.05, cy + r)]
    add_prism(bm, [bm.verts.new(P(x, y, z)) for x, y in ((xa, ya), (xb, ya), (xb, yb), (xa, yb))], [bm.verts.new(P(x, y, z + rise)) for x, y in top])


def tract(x0, y0, x1, y1, ze=ZE, rise=9.0):
    """A range: brick walls, stone plinth, string course and cornice, a hipped slate roof."""
    box3(BRICK, x0, y0, x1, y1, -0.2, ze)
    box3(STONE, x0 - 0.3, y0 - 0.3, x1 + 0.3, y1 + 0.3, -0.2, 1.0)
    box3(STONE, x0 - 0.25, y0 - 0.25, x1 + 0.25, y1 + 0.25, 6.0, 6.6)
    box3(STONE, x0 - 0.55, y0 - 0.55, x1 + 0.55, y1 + 0.55, ze - 0.8, ze + 0.05)
    hip(SLATE, x0, y0, x1, y1, ze + 0.05, rise)


def face(axis, c, a0, a1, nrm, ze=ZE, bay=4.6, dormers=True, skip=()):
    """A face's bays: stone pilasters between them, two storeys of windows in stone surrounds, a
    dormer in the roof over every other bay."""
    n = max(1, int(round((a1 - a0) / bay)))
    nx, ny = (0.0, nrm) if axis == 'x' else (nrm, 0.0)

    def at(a, off):
        return (a, c + nrm * off) if axis == 'x' else (c + nrm * off, a)
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        p0, p1 = at(a - 0.38, 0.0), at(a + 0.38, 0.22)
        box3(STONE, min(p0[0], p1[0]), min(p0[1], p1[1]), max(p0[0], p1[0]), max(p0[1], p1[1]), 0.8, ze - 0.7)
    for i in range(n):
        a = a0 + (a1 - a0) * (i + 0.5) / n
        if any(s0 < a < s1 for s0, s1 in skip):
            continue
        x, y = at(a, 0.0)
        spec(GLASS, x, y, 1.6, 1.7, 3.3, nx, ny, 'rect')
        spec(GLASS, x, y, 7.3, 1.7, 4.0, nx, ny, 'rect')
        if dormers and i % 2 == 0:
            xf, yf = at(a, -0.9)
            xb, yb = at(a, -4.6)
            d0, d1 = at(a - 1.35, -0.9), at(a + 1.35, -4.6)
            box3(STONE, min(d0[0], d1[0]), min(d0[1], d1[1]), max(d0[0], d1[0]), max(d0[1], d1[1]), ze - 0.2, ze + 3.4)
            if axis == 'x':
                tri_f = [(a - 1.6, yf - nrm * 0.15, ze + 3.4), (a + 1.6, yf - nrm * 0.15, ze + 3.4), (a, yf - nrm * 0.15, ze + 5.4)]
                tri_b = [(a - 1.6, yb, ze + 3.4), (a + 1.6, yb, ze + 3.4), (a, yb, ze + 5.4)]
            else:
                tri_f = [(xf - nrm * 0.15, a - 1.6, ze + 3.4), (xf - nrm * 0.15, a + 1.6, ze + 3.4), (xf - nrm * 0.15, a, ze + 5.4)]
                tri_b = [(xb, a - 1.6, ze + 3.4), (xb, a + 1.6, ze + 3.4), (xb, a, ze + 5.4)]
            add_prism(SLATE, [SLATE.verts.new(P(*p)) for p in tri_f], [SLATE.verts.new(P(*p)) for p in tri_b])
            spec(GLASS, xf, yf, ze + 0.4, 1.2, 2.5, nx, ny, 'round')


def pavilion(x0, y0, x1, y1, ze, rise, lantern=False):
    box3(BRICK, x0, y0, x1, y1, -0.2, ze)
    box3(STONE, x0 - 0.3, y0 - 0.3, x1 + 0.3, y1 + 0.3, -0.2, 1.0)
    box3(STONE, x0 - 0.25, y0 - 0.25, x1 + 0.25, y1 + 0.25, 6.0, 6.6)
    box3(STONE, x0 - 0.25, y0 - 0.25, x1 + 0.25, y1 + 0.25, 12.6, 13.2)
    box3(STONE, x0 - 0.6, y0 - 0.6, x1 + 0.6, y1 + 0.6, ze - 0.8, ze + 0.05)
    for (qx, qy) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):       # stone quoins at the corners
        box3(STONE, qx - 0.7, qy - 0.7, qx + 0.7, qy + 0.7, 0.8, ze - 0.7)
    hip(SLATE, x0, y0, x1, y1, ze + 0.05, rise)
    w = min(x1 - x0, y1 - y0)
    box3(LEAD, (x0 + x1) / 2 - 0.25, (y0 + y1) / 2 - 0.25, (x0 + x1) / 2 + 0.25, (y0 + y1) / 2 + 0.25, ze + rise - 0.3, ze + rise + 2.5)


def chimney(x, y, z0, h=5.0, along='x'):
    w, d = (3.0, 1.2) if along == 'x' else (1.2, 3.0)
    box3(STONE, x - w / 2, y - d / 2, x + w / 2, y + d / 2, z0, z0 + h)
    box3(STONE, x - w / 2 - 0.25, y - d / 2 - 0.25, x + w / 2 + 0.25, y + d / 2 + 0.25, z0 + h, z0 + h + 0.5)


# ------------------------------------------------------------------ the head range, its pavilions and the wings
tract(-XW1, Y0, XW1, Y1)
tract(XW0, YF, XW1, Y0 + 2.0, rise=8.0)
tract(-XW1, YF, -XW0, Y0 + 2.0, rise=8.0)
CP = (-9.0, 36.5, 9.0, 57.5)
SP = [(-38.0, 38.0, -26.0, 56.0), (26.0, 38.0, 38.0, 56.0)]
KP = [(-62.5, 37.0, -45.5, 57.0), (45.5, 37.0, 62.5, 57.0)]
FP = [(-62.5, -31.0, -45.5, -16.0), (45.5, -31.0, 62.5, -16.0)]
pavilion(*CP, ze=16.0, rise=13.0)
for p in SP:
    pavilion(*p, ze=14.5, rise=10.0)
for p in KP + FP:
    pavilion(*p, ze=14.5, rise=11.0)
# the faces' bays, between the pavilions
for a0, a1 in ((-45.5, -38.0), (-26.0, -9.0), (9.0, 26.0), (38.0, 45.5)):
    face('x', Y0, a0, a1, -1.0)
    face('x', Y1, a0, a1, 1.0, dormers=False)
for sx in (-1, 1):
    xi, xo = sx * XW0, sx * XW1
    face('y', xi, -16.0, 37.0, -sx * 1.0)
    face('y', xo, -16.0, 37.0, sx * 1.0, dormers=False)
# the pavilions' own windows
for x0, y0, x1, y1 in SP + KP + FP:
    for k in range(3):
        a = x0 + (x1 - x0) * (k + 0.5) / 3
        for yy, nrm in ((y0, -1.0), (y1, 1.0)):
            spec(GLASS, a, yy, 1.6, 1.7, 3.3, 0.0, nrm, 'rect')
            spec(GLASS, a, yy, 7.3, 1.7, 4.0, 0.0, nrm, 'rect')
    for k in range(3):
        b = y0 + (y1 - y0) * (k + 0.5) / 3
        for xx, nrm in ((x0, -1.0), (x1, 1.0)):
            spec(GLASS, xx, b, 1.6, 1.7, 3.3, nrm, 0.0, 'rect')
            spec(GLASS, xx, b, 7.3, 1.7, 4.0, nrm, 0.0, 'rect')
# the clock pavilion: its door on the landing, the passage under it, the clock and the lantern
x0, y0, x1, y1 = CP
for a in (-6.0, 6.0):
    spec(GLASS, a, y0, 1.6, 1.7, 3.3, 0.0, -1.0, 'rect')
    spec(GLASS, a, y0, 7.3, 1.7, 4.0, 0.0, -1.0, 'rect')
spec(DOORS, 0.0, y0, 6.5, 2.6, 4.6, 0.0, -1.0, 'round')
spec(DARK, 0.0, y0, 0.0, 3.0, 4.2, 0.0, -1.0, 'round')
for a in (-3.0, 3.0):                                           # its front's columns, either side of the door
    cylinder(f'cpCol{a}', M['fbStone'], 0.45 * S, 5.8 * S, P(a, y0 - 0.45, 6.6), segs=14)
box3(STONE, -4.2, y0 - 1.0, 4.2, y0, 12.2, 13.2)
gable = [(-4.4, 13.2), (4.4, 13.2), (0.0, 15.9)]
add_prism(STONE, [STONE.verts.new(P(x, y0 - 1.0, z)) for x, z in gable], [STONE.verts.new(P(x, y0, z)) for x, z in gable])
cylinder('clockFace', M['white'], 1.25 * S, 0.3 * S, (0, 0, 0), segs=32, matrix=Matrix.Translation(P(0.0, y0 - 0.35, 18.4)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
cylinder('clockRim', M['gold'], 1.45 * S, 0.2 * S, (0, 0, 0), segs=32, matrix=Matrix.Translation(P(0.0, y0 - 0.25, 18.4)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
box3(STONE, -2.2, y0 - 1.0, 2.2, y0 + 1.0, 15.8, 20.6)                    # the dormer holding the clock
add_prism(SLATE, [SLATE.verts.new(P(x, y0 - 1.15, z)) for x, z in ((-2.5, 20.6), (2.5, 20.6), (0.0, 22.6))], [SLATE.verts.new(P(x, y0 + 4.0, z)) for x, z in ((-2.5, 20.6), (2.5, 20.6), (0.0, 22.6))])
ZL = 16.0 + 13.0
cylinder('lanternBase', M['fbStone'], 1.7 * S, 2.6 * S, P(0.0, 47.0, ZL - 1.0), segs=8)
lathe('lanternDome', M['lead'], [(1.95 * S, 0.0), (1.8 * S, 0.6 * S), (1.1 * S, 1.9 * S), (0.25 * S, 2.7 * S), (0.0, 3.6 * S)], P(0.0, 47.0, ZL + 1.6), segs=24, smooth=True)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    spec(DARK, 1.72 * math.cos(a), 47.0 + 1.72 * math.sin(a), ZL - 0.4, 0.7, 1.6, math.cos(a), math.sin(a), 'round')
# chimneys on the ridges
for x in (-52.0, -32.0, -18.0, 18.0, 32.0, 52.0):
    if abs(x) not in (32.0, 52.0):
        chimney(x, 47.0, ZE + 5.0, 5.5)
for sx in (-1, 1):
    for y in (-6.0, 12.0, 28.0):
        chimney(sx * 54.0, y, ZE + 4.5, 5.0, along='y')

# ------------------------------------------------------------------ the horseshoe staircase
ZL0 = 6.5
box3(STONE, -5.2, 31.5, 5.2, y0 + 0.2, -0.2, ZL0)                     # the landing
box3(STONE, -5.5, 31.2, 5.5, 31.6, ZL0, ZL0 + 1.1)                   # its parapet
path = [(5.0, 34.6), (8.8, 34.8), (12.3, 33.0), (14.4, 29.5), (14.4, 25.6), (12.6, 22.4), (9.6, 20.4), (6.4, 19.4)]
N = 30


def resample(pts, n):
    d = [0.0]
    for a, b in zip(pts, pts[1:]):
        d.append(d[-1] + math.dist(a, b))
    out = []
    for i in range(n + 1):
        t = d[-1] * i / n
        k = max(j for j in range(len(d) - 1) if d[j] <= t + 1e-9) if t < d[-1] else len(pts) - 2
        f = (t - d[k]) / (d[k + 1] - d[k])
        out.append((pts[k][0] + (pts[k + 1][0] - pts[k][0]) * f, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * f))
    return out


for sx in (-1, 1):
    pts = resample([(sx * x, y) for x, y in path], N)
    for i in range(N):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        tx, ty = bx - ax, by - ay
        L = math.hypot(tx, ty)
        nx_, ny_ = -ty / L, tx / L
        # the step: a quad between the two edges, from the ground to its tread
        def edge(p, k):
            return (p[0] + nx_ * k, p[1] + ny_ * k)
        zt = ZL0 * (1.0 - (i + 1) / (N + 0.6))
        quad = [edge(pts[i], -1.8), edge(pts[i + 1], -1.8), edge(pts[i + 1], 1.8), edge(pts[i], 1.8)]
        prism(STONE, quad, -0.2, zt)
        for k0, k1 in ((-2.0, -1.75), (1.75, 2.0)):          # the parapets either side, stepping down with it
            prism(STONE, [edge(pts[i], k0), edge(pts[i + 1], k0), edge(pts[i + 1], k1), edge(pts[i], k1)], -0.2, zt + 0.8)

# ------------------------------------------------------------------ the court: gravel, its lawns, the axis; the park behind
for sx in (-1, 1):
    a, b = sorted((sx * 12.0, sx * 40.0))
    slab(f'lawn{sx}', M['fbLawn'], [(a * S, (-26.0 + SHIFT) * S), (b * S, (-26.0 + SHIFT) * S), (b * S, (11.0 + SHIFT) * S), (a * S, (11.0 + SHIFT) * S)], G - 0.003, G + 0.004)
    a, b = sorted((sx * 11.4, sx * 40.6))
    slab(f'kerb{sx}', M['fbStone'], [(a * S, (-26.6 + SHIFT) * S), (b * S, (-26.6 + SHIFT) * S), (b * S, (11.6 + SHIFT) * S), (a * S, (11.6 + SHIFT) * S)], G - 0.003, G + 0.0025)
TREES = [(x, y) for x in range(-50, 51, 10) for y in (64.0, 73.0) if math.hypot(x, y + SHIFT) < RC - 6.0]
for k, (x, y) in enumerate(TREES):
    q = P(x + rng.uniform(-2.0, 2.0), y + rng.uniform(-2.0, 2.0), 0.0)
    tree(f'park{k}', q.x, q.y, h=11.0 * S, r=5.0 * S, mat='leafDark')
SC = 1.75 * S / 0.075 * 1.5
for k in range(36):
    x, y = rng.uniform(-44.0, 44.0), rng.uniform(-62.0, 16.0)
    if 11.4 < abs(x) < 40.6 and -26.6 < y < 11.6:
        continue
    if math.hypot(x, y + SHIFT) > RC - 4.0:
        continue
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.001)

finish('brick', BRICK, M['fbBrick'], smooth_sides=False)
finish('stone', STONE, M['fbStone'], smooth_sides=False)
finish('slate', SLATE, M['fbSlate'], smooth_sides=False)
finish('lead', LEAD, M['lead'], smooth_sides=False)
glazed('windows', GLASS, M['fbStone'], depth=0.35 * S, bars=True)
glazed('doors', DOORS, M['fbStone'], glass=M['door'], depth=0.35 * S)
windows('openings', M['shadow'], DARK, depth=0.5 * S)

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('fontainebleau')
