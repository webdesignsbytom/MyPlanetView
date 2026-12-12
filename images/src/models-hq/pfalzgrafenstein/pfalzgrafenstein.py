# Pfalzgrafenstein Castle in the high-quality look (hq.py), laid out in metres: the old toll castle in
# the middle of the Rhine at Kaub like a stone ship, its white curtain wall with the pointed bow
# upstream, the roofed wall walk of dark slate along its top, the little corner turrets and the red
# trim round its windows, the pentagonal keep under its baroque slate helm and lantern; the rock it
# stands on, the wooded tail of the island with its landing stage, the river to the tile's edge with
# a barge going down it and the little ferry, and visitors.
# Run: blender -b --factory-startup -P pfalzgrafenstein.py -- pfalzgrafenstein-1024.png 1024 pfalzgrafenstein.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='grass')
rng = random.Random(730)
M['pfWhite'] = material('pfWhite', '#f1ede5', 0.85, vary='#e4ded2', vary_scale=7, bump=0.15, bump_scale=160)
M['pfRed'] = material('pfRed', '#a8443a', 0.7, vary='#953a31', vary_scale=10)
M['pfSlate'] = material('pfSlate', '#4a4f58', 0.6, vary='#3f444c', vary_scale=24, bump=0.25, bump_scale=260)
M['pfRock'] = material('pfRock', '#8a8379', 0.85, vary='#6f695f', vary_scale=5, bump=0.5, bump_scale=60)
M['pfGravel'] = material('pfGravel', '#bdb19b', 0.9, vary='#a99d86', vary_scale=9, bump=0.3, bump_scale=300)
M['pfGrass'] = material('pfGrass', '#6c9c42', 0.85, vary='#7aa94c', vary_scale=8, bump=0.2, bump_scale=300)
M['pfRiver'] = material('pfRiver', '#3b7b8e', 0.06, vary='#4a8b9c', vary_scale=3, bump=0.04, bump_scale=40, coat=0.8)
M['pfHull'] = material('pfHull', '#2c3138', 0.5)
M['pfCargo'] = material('pfCargo', '#5a6b4a', 0.7, vary='#4f5f41', vary_scale=12)
M['pfWood'] = material('pfWood', '#8a6a48', 0.8, vary='#755a3c', vary_scale=20)
bpy.data.objects['turf'].data.materials[0] = M['pfRiver']

S = 0.03                # metres to the tile's units
CX0, CY0 = 0.0, 5.0
RC = (PLINTH_R - 0.006) / S


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def inside(x, y, cx, cy, rx, ry):
    return 1.0 - ((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2


def H(x, y):
    a = inside(x, y, 0.0, -5.0, 14.0, 25.0)
    b = inside(x, y, 1.5, 24.0, 10.0, 22.0)
    h = max(smoothstep(0.0, 0.3, a) * 3.4, smoothstep(0.0, 0.4, b) * 1.9 + 0.2 * math.sin(x * 0.7) * math.sin(y * 0.5))
    return h - 0.8


def ground(z, nz, x, y):
    x, y = x / S + CX0, y / S + CY0
    if y < 6.0 or nz < 0.75:
        return 0
    return 2 if z > 1.2 * S else 1


land = terrain('island', lambda xs, ys: H(xs / S + CX0, ys / S + CY0) * S, [M['pfRock'], M['pfGravel'], M['pfGrass']], ground, rings=150, segs=480)
BEFORE = set(bpy.data.objects)
WH, RD, SL = bmesh.new(), bmesh.new(), bmesh.new()


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def offset_poly(pts, d):
    """A convex polygon (counter-clockwise) moved out by d (in by -d)."""
    n = len(pts)
    lines = []
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        L = math.hypot(x1 - x0, y1 - y0)
        nx, ny = (y1 - y0) / L, -(x1 - x0) / L
        lines.append(((x0 + nx * d, y0 + ny * d), (x1 - x0, y1 - y0)))
    out = []
    for i in range(n):
        (p, u), (q, v) = lines[i - 1], lines[i]
        det = -u[0] * v[1] + u[1] * v[0]
        s = (-(q[0] - p[0]) * v[1] + (q[1] - p[1]) * v[0]) / det
        out.append((p[0] + s * u[0], p[1] + s * u[1]))
    return out


def loops_solid(bm, loops):
    """A closed solid through loops of (polygon, z), the last joined back to the first."""
    vs = [[bm.verts.new(P(x, y, z)) for x, y in pts] for pts, z in loops]
    n = len(vs[0])
    for a in range(len(vs)):
        A, B = vs[a], vs[(a + 1) % len(vs)]
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((A[k], A[j], B[j], B[k]))


def scaled(pts, f, cx, cy):
    return [(cx + (x - cx) * f, cy + (y - cy) * f) for x, y in pts]


WIN, FRAMES = [], []


def window(x, y, z, w, h, nx, ny, shape='rect'):
    q = P(x, y, z)
    FRAMES.append((q.x, q.y, q.z - 0.25 * S, (w + 0.5) * S, (h + 0.5) * S, (nx, ny), shape))
    WIN.append((q.x, q.y, q.z, w * S, h * S, (nx, ny), shape))


# ------------------------------------------------------------------ the curtain wall, the roofed wall walk
OUT = [(0.0, -27.0), (9.5, -14.0), (10.5, 9.0), (7.5, 17.5), (-7.5, 17.5), (-10.5, 9.0), (-9.5, -14.0)]
INN = offset_poly(OUT, -1.8)
ZW = 12.3
loops_solid(WH, [(OUT, 0.0), (OUT, ZW), (INN, ZW), (INN, 0.0)])
loops_solid(RD, [(offset_poly(OUT, 0.06), 9.2), (offset_poly(OUT, 0.06), 9.6), (offset_poly(OUT, -0.3), 9.6), (offset_poly(OUT, -0.3), 9.2)])
loops_solid(SL, [(offset_poly(OUT, 0.55), ZW - 0.1), (offset_poly(OUT, -1.0), ZW + 2.6), (offset_poly(OUT, -2.6), ZW + 0.1), (offset_poly(OUT, -1.0), ZW - 0.3)])
for i in range(len(OUT)):
    (x0, y0), (x1, y1) = OUT[i], OUT[(i + 1) % len(OUT)]
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / L, -(x1 - x0) / L
    n = max(1, int(L // 3.2))
    for k in range(n):
        t = (k + 0.5) / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        q = P(x, y, 10.3)
        WIN.append((q.x, q.y, q.z, 0.45 * S, 0.9 * S, (nx, ny), 'rect'))           # loopholes under the roof
        if k % 2 == 1 and L > 8.0:
            window(x, y, 5.2, 0.9, 1.4, nx, ny)
for x, y in ((7.5, 17.5), (-7.5, 17.5), (10.5, 9.0), (-10.5, 9.0)):              # the corner turrets
    lathe(f'corbel{x:.0f}{y:.0f}', M['pfWhite'], [(0.3 * S, 0.0), (1.75 * S, 2.0 * S), (1.75 * S, 2.1 * S)], P(x, y, 8.0), segs=20)
    cylinder(f'turret{x:.0f}{y:.0f}', M['pfWhite'], 1.75 * S, 4.6 * S, P(x, y, 10.1), segs=20)
    cylinder(f'turretBand{x:.0f}{y:.0f}', M['pfRed'], 1.8 * S, 0.35 * S, P(x, y, 14.0), segs=20)
    lathe(f'turretRoof{x:.0f}{y:.0f}', M['pfSlate'], [(2.05 * S, 0.0), (1.2 * S, 2.0 * S), (0.0, 4.4 * S)], P(x, y, 14.7), segs=20)
    lathe(f'turretTip{x:.0f}{y:.0f}', M['gold'] if 'gold' in M else M['pfSlate'], [(0.0, 0.0), (0.12 * S, 0.3 * S), (0.0, 1.1 * S)], P(x, y, 19.0), segs=8)
    for a in (0.6, 2.2, 3.8, 5.4):
        q = P(x + 1.75 * math.cos(a), y + 1.75 * math.sin(a), 11.6)
        WIN.append((q.x, q.y, q.z, 0.4 * S, 0.9 * S, (math.cos(a), math.sin(a)), 'rect'))

# ------------------------------------------------------------------ the buildings inside, the keep
box3(WH, -7.2, 10.5, 7.2, 16.2, 0.0, 13.0)                                    # the north wing
gable = [(-7.2, 10.1, 12.9), (7.2, 10.1, 12.9), (7.2, 16.6, 12.9), (-7.2, 16.6, 12.9)]
rv = [SL.verts.new(P(x, y, z)) for x, y, z in gable]
r1, r2 = SL.verts.new(P(-7.2, 13.35, 16.4)), SL.verts.new(P(7.2, 13.35, 16.4))
SL.faces.new((rv[0], rv[1], r2, r1))
SL.faces.new((rv[2], rv[3], r1, r2))
SL.faces.new((rv[1], rv[0], rv[3], rv[2]))
SL.faces.new((rv[0], r1, rv[3]))
SL.faces.new((rv[1], rv[2], r2))
for x in (-4.5, 0.0, 4.5):
    window(x, 10.5, 9.0, 0.9, 1.4, 0.0, -1.0)
box3(WH, -9.3, -10.0, -6.0, 7.0, 0.0, 11.6)                                     # the west range
SL.faces.new([SL.verts.new(P(x, y, z)) for x, y, z in ((-6.0, -10.0, 11.5), (-6.0, 7.0, 11.5), (-7.6, 7.0, 13.6), (-7.6, -10.0, 13.6))])
KC = (0.5, -5.5)
KR = 6.0
PENT = [(KC[0] + KR * math.cos(math.radians(-90 + 72 * k)), KC[1] + KR * math.sin(math.radians(-90 + 72 * k))) for k in range(5)]
loops_solid(WH, [(PENT, 0.0), (PENT, 24.0), (scaled(PENT, 0.0001, *KC), 24.0)])
loops_solid(RD, [(scaled(PENT, 1.025, *KC), 23.3), (scaled(PENT, 1.025, *KC), 24.1), (scaled(PENT, 0.95, *KC), 24.1), (scaled(PENT, 0.95, *KC), 23.3)])
for k in range(5):
    (x0, y0), (x1, y1) = PENT[k], PENT[(k + 1) % 5]
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / L, -(x1 - x0) / L
    for z in (14.5, 19.0):
        window(mx, my, z, 1.0, 1.6, nx, ny)
    for z in range(13, 23, 2):                                               # the red corner stones
        box3(RD, x0 - 0.35, y0 - 0.35, x0 + 0.35, y0 + 0.35, z, z + 0.9)
HELM = [(1.10, 24.0), (1.0, 24.35), (0.80, 24.9), (0.62, 25.7), (0.66, 26.5), (0.76, 27.3), (0.74, 28.0), (0.60, 28.7), (0.38, 29.25), (0.25, 29.6), (0.0001, 29.65)]
loops_solid(SL, [(scaled(PENT, f, *KC), z) for f, z in HELM] + [(scaled(PENT, 0.0001, *KC), 24.0)])
cylinder('lantern', M['pfWhite'], 1.15 * S, 1.7 * S, P(KC[0], KC[1], 29.6), segs=8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    q = P(KC[0] + 1.12 * math.cos(a), KC[1] + 1.12 * math.sin(a), 30.0)
    WIN.append((q.x, q.y, q.z, 0.45 * S, 0.9 * S, (math.cos(a), math.sin(a)), 'round'))
lathe('lanternCap', M['pfSlate'], [(1.4 * S, 0.0), (1.5 * S, 0.5 * S), (1.0 * S, 1.3 * S), (0.4 * S, 1.8 * S), (0.15 * S, 2.3 * S), (0.0, 3.3 * S)],
      P(KC[0], KC[1], 31.3), segs=16, smooth=True)
cylinder('flagpole', M['pfSlate'], 0.06 * S, 2.0 * S, P(KC[0], KC[1], 34.4), segs=6)

# ------------------------------------------------------------------ the gate, the landing stage, the island's trees
q = P(-1.5, 17.5, 1.0)
DOOR = [(q.x, q.y, q.z, 2.0 * S, 3.4 * S, (0.0, 1.0), 'round')]
q = P(1.8, 17.5, 4.6)
WIN.append((q.x, q.y, q.z, 0.8 * S, 1.2 * S, (0.0, 1.0), 'rect'))
BW = bmesh.new()
box3(BW, -6.5, 40.0, -4.5, 47.0, 0.4, 0.75)                                    # the landing stage
for x in (-6.3, -4.7):
    for y in (41.0, 44.0, 46.8):
        bmesh.ops.create_cone(BW, cap_ends=True, segments=8, radius1=0.15 * S, radius2=0.15 * S, depth=1.6 * S, matrix=Matrix.Translation(P(x, y, 0.0)))
finish('landing', BW, M['pfWood'], smooth_sides=False)
for k, (x, y) in enumerate([(4.0, 24.0), (-3.0, 28.0), (5.0, 33.0), (0.0, 36.0), (-4.5, 22.0), (6.5, 27.0), (2.0, 40.0)]):
    if rad(x, y) > RC - 5.0:
        continue
    q = P(x, y, H(x, y))
    tree(f'willow{k}', q.x, q.y, h=rng.uniform(8.0, 10.5) * S, r=rng.uniform(2.8, 3.6) * S, z=q.z)


# ------------------------------------------------------------------ the barge, the ferry
def hull(bm, cx, cy, w, l, bow, z0, z1, ang=0.0):
    pts = [(-w, -l), (w, -l), (w, l - bow), (w * 0.5, l), (-w * 0.5, l), (-w, l - bow)]
    ca, sa = math.cos(ang), math.sin(ang)
    pts = [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


HB, CB = bmesh.new(), bmesh.new()
BX, BY = -27.0, 2.0
hull(HB, BX, BY, 4.4, 21.0, 4.0, -0.5, 2.0)
box3(CB, BX - 3.6, BY - 13.0, BX + 3.6, BY + 15.0, 2.0, 3.1)                   # the hold's covers
for y in range(-12, 15, 3):
    box3(HB, BX - 3.7, BY + y - 0.1, BX + 3.7, BY + y + 0.1, 3.05, 3.2)
box3(WH, BX - 4.0, BY - 21.0, BX + 4.0, BY - 16.0, 2.0, 4.8)                   # the accommodation and wheelhouse
box3(WH, BX - 2.6, BY - 20.2, BX + 2.6, BY - 17.2, 4.8, 7.2)
box3(HB, BX - 2.9, BY - 20.5, BX + 2.9, BY - 16.9, 7.2, 7.45)
for nx, ny, x, y in ((0, 1, BX, BY - 17.2), (-1, 0, BX - 2.6, BY - 18.7), (1, 0, BX + 2.6, BY - 18.7)):
    q = P(x, y, 5.6)
    WIN.append((q.x, q.y, q.z, (3.6 if ny else 2.2) * S, 1.1 * S, (nx, ny), 'rect'))
box3(RD, BX - 4.45, BY - 21.0, BX + 4.45, BY + 17.0, 1.2, 1.55)                 # the stripe
hull(HB, 16.0, 30.0, 2.2, 6.0, 2.0, -0.3, 1.2, ang=0.4)                        # the ferry
box3(WH, 15.0, 27.5, 17.2, 31.0, 1.2, 3.2)
finish('hulls', HB, M['pfHull'], smooth_sides=False)
finish('cargo', CB, M['pfCargo'], smooth_sides=False)

SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(rng.uniform(-5.0, 5.0), rng.uniform(19.5, 23.0), None) for _ in range(5)] + [(rng.uniform(-6.2, -4.8), rng.uniform(41.0, 46.0), 0.75) for _ in range(2)] + \
        [(rng.uniform(-6.0, 5.0), rng.uniform(1.5, 9.0), 3.0) for _ in range(3)]
for k, (x, y, z) in enumerate(SPOTS):
    if rad(x, y) > RC - 3.0:
        continue
    q = P(x, y, H(x, y) if z is None else z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'yellow', 'blue', 'green', 'denim')), scale=SC, z=q.z)

windows('frames', M['pfRed'], FRAMES, depth=0.3 * S)
windows('windows', M['shadow'], WIN, depth=0.4 * S)
windows('gate', M['shadow'], DOOR, depth=0.5 * S)
finish('white', WH, M['pfWhite'], smooth_sides=False)
finish('red', RD, M['pfRed'], smooth_sides=False)
finish('slate', SL, M['pfSlate'], smooth_sides=False)

R = Matrix.Rotation(math.radians(28.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('pfalzgrafenstein')
