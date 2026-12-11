# León Cathedral (the Basílica Catedral de la Asunción, León, Nicaragua) in the high-quality look
# (hq.py), laid out in metres (its long body drawn shorter): the broad white church, all whitewashed;
# its front of two storeys of paired columns round three arched doors under the pediment, the side
# bays stepping up to it, the two squat bell towers with their arched belfries, octagonal drums and
# little domes; the thick side walls with their buttresses; on the flat white roof its rows of little
# domes over the bays and the great dome over the crossing with its lantern; in front the raised
# atrium with its steps, the street, and the Parque Central with its palms, lawns and fountain; people.
# Run: blender -b --factory-startup -P leon-cathedral.py -- leon-cathedral-1024.png 1024 leon-cathedral.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1747)
S = 0.0235              # metres to the tile's units
SHIFT = -6.0            # everything moved back, so the church stands in the middle
RC = 1.48 / S

M['leWhite'] = cavity(material('leWhite', '#f3f1ea', 0.75, vary='#e8e5dc', vary_scale=30, bump=0.15, bump_scale=300), 0.02, 0.42)
M['leRoof'] = cavity(material('leRoof', '#ebe8df', 0.8, vary='#dfdbd0', vary_scale=20, bump=0.2, bump_scale=200), 0.025, 0.45)
M['lePlaza'] = material('lePlaza', '#c49a78', 0.85, vary='#b88d6c', vary_scale=60, bump=0.25, bump_scale=500)
M['leAsphalt'] = material('leAsphalt', '#6e6a65', 0.9, vary='#64605b', vary_scale=40, bump=0.2, bump_scale=600)
M['leLawn'] = material('leLawn', '#5f9a3c', 0.85, vary='#558e35', vary_scale=20, bump=0.2, bump_scale=300)
M['lePalm'] = material('lePalm', '#3f8a3a', 0.7, vary='#4c9a42', vary_scale=10)
M['leTrunk'] = material('leTrunk', '#8a7a62', 0.85, vary='#7a6b55', vary_scale=40, bump=0.4, bump_scale=200)
M['leWater'] = material('leWater', '#4a94b0', 0.08, vary='#56a0bb', vary_scale=3, coat=0.6)
bpy.data.objects['turf'].data.materials[0] = M['lePlaza']


def P(x, y, z):
    return Vector((x * S, (y + SHIFT) * S, G + z * S))


BEFORE = set(bpy.data.objects)
WHITE, ROOF, DARK, GLASS, DOORS = bmesh.new(), bmesh.new(), [], [], []


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def xz_prism(bm, pts, y0, y1):
    add_prism(bm, [bm.verts.new(P(x, y0, z)) for x, z in pts], [bm.verts.new(P(x, y1, z)) for x, z in pts])


def spec(lst, x, y, z, w, h, shape='round', n=(0.0, -1.0)):
    q = P(x, y, z)
    lst.append((q.x, q.y, q.z, w * S, h * S, n, shape))


def col(name, x, y, z0, h, r):
    q = P(x, y, z0)
    column(name, M['leWhite'], q.x, q.y, q.z, h * S, r * S, segs=14)


def little_dome(name, x, y, z, r=2.0):
    cylinder(name + 'Drum', M['leWhite'], r * S, 1.2 * S, P(x, y, z), segs=24)
    lathe(name, M['leWhite'], [(0.0, 0.0)] + [(r * 1.05 * S * math.cos(t), r * 0.95 * S * math.sin(t)) for t in [math.pi / 2 * k / 10 for k in range(11)]], P(x, y, z + 1.2), segs=24, smooth=True)
    cylinder(name + 'Lantern', M['leWhite'], 0.4 * S, 0.8 * S, P(x, y, z + 1.2 + r * 0.9), segs=10)
    lathe(name + 'Cap', M['leWhite'], [(0.55 * S, 0.0), (0.3 * S, 0.3 * S), (0.0, 0.7 * S)], P(x, y, z + 2.0 + r * 0.9), segs=10, smooth=True)


# ------------------------------------------------------------------ the body: thick white walls and buttresses, the flat roof
YF, YB, XB = 4.0, 60.0, 24.0
ZR = 14.0
box3(WHITE, -XB, YF, XB, YB, -0.3, ZR)
box3(WHITE, -XB - 0.6, YF, XB + 0.6, YB + 0.6, ZR - 0.8, ZR + 0.3)
box3(ROOF, -XB + 0.3, YF + 0.3, XB - 0.3, YB - 0.3, ZR + 0.3, ZR + 0.55)
for k in range(28):                                     # the parapet's posts round the roof
    for sx in (-1, 1):
        y = YF + 1.0 + (YB - YF - 2.0) * k / 27
        box3(WHITE, sx * (XB + 0.1) - 0.3, y - 0.3, sx * (XB + 0.1) + 0.3, y + 0.3, ZR + 0.3, ZR + 1.3)
box3(WHITE, -XB - 0.3, YB - 0.3, XB + 0.3, YB + 0.5, ZR + 0.3, ZR + 1.3)
BAYS = [10.0, 17.0, 24.0, 31.0, 40.0, 47.0, 54.0]
for sx in (-1, 1):
    for k, y in enumerate([YF + 3.0] + [b + 3.5 for b in BAYS[:-1]] + [YB - 0.8]):
        bx0, bx1 = sorted((sx * XB, sx * (XB + 1.6)))
        box3(WHITE, bx0, y - 0.9, bx1, y + 0.9, -0.3, ZR - 1.6)
        xz = sx * (XB + 1.6)
        add_prism(WHITE, [WHITE.verts.new(P(x, yy, z)) for x, yy, z in ((sx * XB, y - 0.9, ZR - 1.6), (xz, y - 0.9, ZR - 1.6), (sx * XB, y - 0.9, ZR - 0.4))],
                  [WHITE.verts.new(P(x, yy, z)) for x, yy, z in ((sx * XB, y + 0.9, ZR - 1.6), (xz, y + 0.9, ZR - 1.6), (sx * XB, y + 0.9, ZR - 0.4))])
    for y in BAYS:
        spec(GLASS, sx * XB, y, 7.0, 2.2, 4.0, 'round', (float(sx), 0.0))
        spec(DOORS, sx * XB, y, 0.0, 2.0, 3.6, 'round', (float(sx), 0.0)) if y in (24.0, 47.0) else None
# the roof's little domes, and the great dome over the crossing
for xi in (-18.0, -9.0, 0.0, 9.0, 18.0):
    for y in BAYS:
        if xi == 0.0 and y == 40.0:
            continue
        little_dome(f'dome{xi:.0f}_{y:.0f}', xi, y, ZR + 0.55)
ZD = ZR + 0.55
cylinder('drum', M['leWhite'], 6.2 * S, 5.0 * S, P(0.0, 40.0, ZD), segs=48)
box3(WHITE, -6.6, 33.4, 6.6, 46.6, ZD, ZD + 1.2)
for k in range(12):
    a = 2 * math.pi * (k + 0.5) / 12
    spec(GLASS, 6.2 * math.cos(a), 40.0 + 6.2 * math.sin(a), ZD + 1.6, 1.3, 2.6, 'round', (math.cos(a), math.sin(a)))
cylinder('drumCornice', M['leWhite'], 6.6 * S, 0.5 * S, P(0.0, 40.0, ZD + 5.0), segs=48)
lathe('greatDome', M['leWhite'], [(0.0, 0.0)] + [(6.5 * S * math.cos(t), 6.0 * S * math.sin(t)) for t in [math.pi / 2 * k / 16 for k in range(17)]], P(0.0, 40.0, ZD + 5.5), segs=48, smooth=True)
cylinder('lantern', M['leWhite'], 1.3 * S, 2.6 * S, P(0.0, 40.0, ZD + 11.2), segs=16)
for k in range(6):
    a = 2 * math.pi * k / 6
    spec(DARK, 1.3 * math.cos(a), 40.0 + 1.3 * math.sin(a), ZD + 11.7, 0.6, 1.4, 'round', (math.cos(a), math.sin(a)))
lathe('lanternCap', M['leWhite'], [(1.5 * S, 0.0), (1.1 * S, 0.6 * S), (0.0, 1.5 * S)], P(0.0, 40.0, ZD + 13.8), segs=16, smooth=True)
box('crossV', M['leWhite'], P(0.0, 40.0, ZD + 16.3), (0.22 * S, 0.22 * S, 2.0 * S), bevel=0)
box('crossH', M['leWhite'], P(0.0, 40.0, ZD + 16.6), (1.0 * S, 0.22 * S, 0.22 * S), bevel=0)

# ------------------------------------------------------------------ the front: paired columns in two storeys, the pediment
FY = 0.0
box3(WHITE, -9.0, FY, 9.0, YF + 0.5, -0.3, 15.3)
box3(WHITE, -9.6, FY - 1.5, 9.6, FY + 0.2, 8.4, 9.4)
box3(WHITE, -9.0, FY - 1.2, 9.0, FY + 0.2, 14.4, 15.3)
xz_prism(WHITE, [(-9.6, 15.3), (9.6, 15.3), (0.0, 19.8)], FY - 1.3, FY + 1.5)
for x in (-8.0, -6.6, -3.6, -2.2, 2.2, 3.6, 6.6, 8.0):
    col(f'lowCol{x:.1f}', x, FY - 0.9, 0.6, 7.8, 0.42)
for x in (-7.3, -6.1, -3.4, -2.2, 2.2, 3.4, 6.1, 7.3):
    col(f'upCol{x:.1f}', x, FY - 0.6, 9.4, 5.0, 0.34)
box3(WHITE, -9.4, FY - 1.4, 9.4, FY, -0.3, 0.6)
spec(DOORS, 0.0, FY - 0.02, 0.6, 3.2, 6.4)
spec(DOORS, -5.1, FY - 0.02, 0.6, 2.2, 5.0)
spec(DOORS, 5.1, FY - 0.02, 0.6, 2.2, 5.0)
spec(GLASS, 0.0, FY - 0.02, 10.0, 2.4, 3.6)
spec(DARK, -4.8, FY - 0.02, 10.4, 1.2, 2.6)
spec(DARK, 4.8, FY - 0.02, 10.4, 1.2, 2.6)
spec(GLASS, 0.0, FY - 1.32, 16.2, 1.6, 1.6, 'round')
for sx in (-1, 1):                                      # the side bays, stepping up to the front with curved shoulders
    x0, x1 = sorted((sx * 9.0, sx * 15.0))
    box3(WHITE, x0, FY + 0.6, x1, YF + 0.5, -0.3, 12.8)
    box3(WHITE, x0 - 0.2, FY + 0.2, x1 + 0.2, YF + 0.5, 12.4, 13.2)
    pts = [(sx * 15.0, 13.2), (sx * 12.0, 13.2), (sx * 9.6, 15.3), (sx * 9.6, 16.4), (sx * 11.4, 15.6), (sx * 13.4, 14.4)]
    if sx < 0:
        pts.reverse()
    xz_prism(WHITE, pts, FY + 0.6, FY + 1.8)
    spec(DOORS, sx * 12.0, FY + 0.58, 0.0, 2.0, 4.4)
    spec(GLASS, sx * 12.0, FY + 0.58, 7.2, 1.6, 3.0)

# ------------------------------------------------------------------ the bell towers
for sx in (-1, 1):
    x0, x1 = sorted((sx * 15.0, sx * 24.0))
    tx = sx * 19.5
    box3(WHITE, x0, FY - 0.8, x1, YF + 6.0, -0.3, 16.8)
    box3(WHITE, x0 - 0.4, FY - 1.2, x1 + 0.4, YF + 6.4, 16.0, 16.9)
    for qx in (x0, x1):
        box3(WHITE, qx - 0.6, FY - 1.1, qx + 0.6, FY - 0.6, 0.0, 16.0)
    spec(GLASS, tx, FY - 0.82, 4.0, 1.4, 2.6)
    spec(GLASS, tx, FY - 0.82, 10.0, 1.4, 2.6)
    ty = (FY - 0.8 + YF + 6.0) / 2
    box3(WHITE, tx - 3.4, ty - 3.4, tx + 3.4, ty + 3.4, 16.9, 23.0)
    box3(WHITE, tx - 3.8, ty - 3.8, tx + 3.8, ty + 3.8, 22.6, 23.4)
    for (nx, ny) in ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0)):
        spec(DARK, tx + nx * 3.41, ty + ny * 3.41, 17.6, 2.4, 4.2, 'round', (nx, ny))
        for u in (-3.4, 3.4):
            px, py = (tx + u, ty + ny * 3.45) if nx == 0.0 else (tx + nx * 3.45, ty + u)
            box3(WHITE, px - 0.45, py - 0.45, px + 0.45, py + 0.45, 16.9, 22.6)
    lathe(f'towerDrum{sx}', M['leWhite'], [(2.7 * S, 0.0), (2.7 * S, 2.6 * S), (3.0 * S, 2.7 * S), (3.0 * S, 3.1 * S), (0.0, 3.1 * S)], P(tx, ty, 23.4), segs=8)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        spec(DARK, tx + 2.55 * math.cos(a), ty + 2.55 * math.sin(a), 23.9, 0.7, 1.4, 'round', (math.cos(a), math.sin(a)))
    lathe(f'towerDome{sx}', M['leWhite'], [(0.0, 0.0)] + [(2.8 * S * math.cos(t), 3.0 * S * math.sin(t)) for t in [math.pi / 2 * k / 12 for k in range(13)]], P(tx, ty, 26.5), segs=24, smooth=True)
    cylinder(f'towerLantern{sx}', M['leWhite'], 0.55 * S, 1.2 * S, P(tx, ty, 29.4), segs=10)
    lathe(f'towerCap{sx}', M['leWhite'], [(0.7 * S, 0.0), (0.35 * S, 0.4 * S), (0.0, 0.9 * S)], P(tx, ty, 30.6), segs=10, smooth=True)
    box(f'towerCrossV{sx}', M['leWhite'], P(tx, ty, 32.1), (0.18 * S, 0.18 * S, 1.4 * S), bevel=0)
    box(f'towerCrossH{sx}', M['leWhite'], P(tx, ty, 32.3), (0.8 * S, 0.18 * S, 0.18 * S), bevel=0)

# ------------------------------------------------------------------ the atrium, the street, the Parque Central
box3(WHITE, -XB - 1.0, -5.0, XB + 1.0, FY, -0.3, 0.6)
for j in range(3):
    box3(WHITE, -12.0, -5.0 - (3 - j) * 0.5, 12.0, -4.9, -0.3, 0.2 * (j + 1))
slab('street', M['leAsphalt'], [(x * S, (y + SHIFT) * S) for x, y in ((-80.0, -14.0), (80.0, -14.0), (80.0, -6.5), (-80.0, -6.5))], G - 0.003, G + 0.003, margin=0.05)
for sx in (-1, 1):
    slab(f'sideStreet{sx}', M['leAsphalt'], [(x * S, (y + SHIFT) * S) for x, y in ((sx * 27.0, -6.5), (sx * 34.0, -6.5), (sx * 34.0, 90.0), (sx * 27.0, 90.0))], G - 0.003, G + 0.0031, margin=0.05)
LAWNS = [((-34.0, -48.0), (-6.0, -31.0)), ((6.0, -48.0), (34.0, -31.0)), ((-34.0, -27.0), (-6.0, -18.0)), ((6.0, -27.0), (34.0, -18.0))]
for k, ((x0, y0), (x1, y1)) in enumerate(LAWNS):
    slab(f'lawn{k}', M['leLawn'], [(x * S, (y + SHIFT) * S) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], G - 0.002, G + 0.004, margin=0.06)
cylinder('fountainRim', M['leWhite'], 4.2 * S, 0.7 * S, P(0.0, -29.0, 0.0), segs=40)
cylinder('fountain', M['leWater'], 3.6 * S, 0.5 * S, P(0.0, -29.0, 0.28), segs=40)
lathe('fountainBowl', M['leWhite'], [(0.5 * S, 0.0), (0.4 * S, 1.6 * S), (1.4 * S, 2.0 * S), (1.5 * S, 2.3 * S), (0.3 * S, 2.3 * S), (0.25 * S, 3.0 * S), (0.0, 3.2 * S)], P(0.0, -29.0, 0.5), segs=20, smooth=True)


def palm(name, x, y, h):
    lean = (rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8))
    pts = [P(x + lean[0] * (k / 6) ** 2, y + lean[1] * (k / 6) ** 2, h * k / 6) for k in range(7)]
    tube(name + 'Trunk', M['leTrunk'], pts, 0.28 * S)
    top = (x + lean[0], y + lean[1], h)
    bm = bmesh.new()
    for f in range(10):
        a = 2 * math.pi * f / 10 + rng.uniform(-0.15, 0.15)
        L = rng.uniform(3.6, 4.6)
        row = []
        for s in range(7):
            t = s / 6
            r = L * t
            z = h + 1.2 * math.sin(t * math.pi * 0.75) - 2.2 * t * t
            w = 0.9 * math.sin(math.pi * min(1.0, t * 1.1 + 0.05)) + 0.05
            cx, cy = top[0] + r * math.cos(a), top[1] + r * math.sin(a)
            nx, ny = -math.sin(a) * w / 2, math.cos(a) * w / 2
            row.append((bm.verts.new(P(cx + nx, cy + ny, z)), bm.verts.new(P(cx - nx, cy - ny, z - 0.12))))
        for (a0, b0), (a1, b1) in zip(row, row[1:]):
            bm.faces.new((a0, a1, b1, b0))
    finish(name + 'Fronds', bm, M['lePalm'], smooth_all=True)


k = 0
for (x, y) in ((-34.0, -16.0), (-24.0, -16.0), (24.0, -16.0), (34.0, -16.0), (-36.0, -29.0), (36.0, -29.0), (-26.0, -50.0), (-14.0, -50.0), (14.0, -50.0), (26.0, -50.0),
               (-12.0, -29.0), (12.0, -29.0), (-20.0, -40.0), (20.0, -40.0), (-30.0, -40.0), (30.0, -40.0), (-38.0, 10.0), (38.0, 12.0), (-38.0, 30.0), (38.0, 32.0)):
    if math.hypot(x, y + SHIFT) > RC - 4.0:
        continue
    palm(f'palm{k}', x, y, rng.uniform(8.0, 10.5))
    k += 1
SC = 1.75 * S / 0.075 * 1.5
for k in range(44):
    zone = rng.random()
    if zone < 0.25:
        x, y, z = rng.uniform(-20.0, 20.0), rng.uniform(-4.6, -1.8), 0.6
    else:
        x, y, z = rng.uniform(-36.0, 36.0), rng.uniform(-50.0, -16.0), 0.0
        if abs(x) > 5.0 and any(x0 < x < x1 and y0 < y < y1 for (x0, y0), (x1, y1) in LAWNS):
            continue
    if math.hypot(x, y + SHIFT) > RC - 3.0 or math.hypot(x, y + 29.0) < 4.6:
        continue
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.001)

finish('white', WHITE, M['leWhite'], smooth_sides=False)
finish('roof', ROOF, M['leRoof'], smooth_sides=False)
glazed('windows', GLASS, M['leWhite'], depth=0.35 * S, bars=False)
glazed('doors', DOORS, M['leWhite'], glass=M['door'], depth=0.35 * S)
windows('openings', M['shadow'], DARK, depth=0.6 * S)

R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('leon-cathedral')
