# The Zytglogge in Bern in the high-quality look (hq.py), laid out in metres: the medieval clock tower at
# the head of the Kramgasse, its pale walls with grey-green sandstone quoins and the gateway arch through
# it, the blue and gold astronomical clock and over it the great clock face with its golden hands, the
# cornice, the steep dark tiled roof with its dormers and, on top, the little open belfry with its bell
# and gilded finial; down both sides of the cobbled street the old town's sandstone houses, their
# arcades on the ground floor, rows of windows with red geraniums in their boxes, red-brown roofs and
# chimneys, and people in the street. Turned so the camera looks up the Kramgasse to the clocks.
# Run: blender -b --factory-startup -P zytglogge.py -- zytglogge-1024.png 1024 zytglogge.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1530)
S = 0.042               # metres to the tile's units
CY0 = 6.0               # the plan's middle: the tower
RC = (PLINTH_R - 0.04) / S

M['ztPlaster'] = cavity(material('ztPlaster', '#ecd9b2', 0.8, vary='#e2cda4', vary_scale=20, bump=0.08, bump_scale=300), 0.02, 0.6)
M['ztSand'] = cavity(ashlar('ztSand', '#a7ac93', '#979c84', '#b2b79f', 1.4, 0.6, S), 0.02, 0.5)
M['ztRoof'] = cavity(ashlar('ztRoof', '#4a3a33', '#3a2d27', '#55443b', 0.3, 0.24, S, rough=0.75), 0.02, 0.5)
M['ztTile'] = cavity(ashlar('ztTile', '#a14e33', '#84402a', '#ad5d40', 0.3, 0.24, S, rough=0.75), 0.02, 0.5)
M['ztCobble'] = ashlar('ztCobble', '#a9a39a', '#9a948b', '#9f998f', 0.3, 0.26, S, rough=0.85)
M['ztBlue'] = material('ztBlue', '#1f3d8a', 0.5)
M['ztDial'] = material('ztDial', '#1a1a1c', 0.5)
M['ztRed'] = material('ztRed', '#b8312b', 0.6)
M['ztFlower'] = material('ztFlower', '#d8322b', 0.7, vary='#3f7a2e', vary_scale=200)
M['ztFrame'] = material('ztFrame', '#efeae0', 0.6)
HOUSE = [cavity(ashlar(f'ztHouse{k}', c, m, v, 1.6, 0.7, S), 0.02, 0.5) for k, (c, m, v) in enumerate((
    ('#a9ae95', '#9ba087', '#b4b9a0'), ('#b9b49b', '#aba68e', '#c3bea6'), ('#c9b48f', '#b9a480', '#d2bd99'),
    ('#a3a891', '#959a83', '#aeb39c'), ('#d6c8a8', '#c5b797', '#ded1b2')))]
bpy.data.objects['turf'].data.materials[0] = M['ztCobble']
Z0 = G


def P(x, y, z):
    return Vector((x * S, (y - CY0) * S, Z0 + z * S))


def rad(x, y):
    return math.hypot(x, y - CY0)


def blk(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0003):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


BEFORE = set(bpy.data.objects)
WIN, DARK, RIMS, FLOWERS = [], [], [], bmesh.new()


def spec(x, y, z, w, h, nrm, shape='rect', out=0.06):
    c = P(x + nrm[0] * out, y + nrm[1] * out, z)
    return (c.x, c.y, c.z, w * S, h * S, nrm, shape)


# ------------------------------------------------------------------ the tower
TY = 6.0                     # its middle along the street
HW = 5.8
ZT = 28.0
blk('tower', M['ztPlaster'], -HW, HW, TY - HW, TY + HW, -0.5, ZT)
blk('towerFoot', M['ztSand'], -HW - 0.3, HW + 0.3, TY - HW - 0.3, TY + HW + 0.3, -0.5, 2.2)
# the quoins: sandstone blocks up each corner, long and short in turn
Q = bmesh.new()
for sx in (-1, 1):
    for sy in (-1, 1):
        for k in range(int(ZT / 1.1)):
            z = 2.2 + k * 1.1
            if z + 1.0 > ZT - 0.6:
                break
            lx, ly = (1.7, 0.9) if k % 2 == 0 else (0.9, 1.7)
            cx, cy = sx * (HW - lx / 2 + 0.08), TY + sy * (HW - ly / 2 + 0.08)
            bmesh.ops.create_cube(Q, size=1.0, matrix=Matrix.Translation(P(cx, cy, z + 0.5)) @ Matrix.Diagonal((lx * S, ly * S, 1.0 * S, 1)))
finish('quoins', Q, M['ztSand'], smooth_sides=False)
# the gateway through it, along the street
for s in (-1, 1):
    RIMS.append(spec(0.0, TY + s * HW, -0.3, 5.8, 8.0, (0, s), 'round', out=0.36))
    DARK.append(spec(0.0, TY + s * HW, -0.3, 4.6, 7.4, (0, s), 'round', out=0.44))
# the astronomical clock: a blue panel, its golden dial and the eccentric ring of the zodiac
FRONT = TY - HW


def dial(name, cx, cz, r, face_mat, ring_mat, y=FRONT, depth=0.25):
    m = Matrix.Translation(P(cx, y - depth / 2 - 0.02, cz)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    cylinder(name + 'Ring', ring_mat, r * S, depth * S, (0, 0, -depth / 2 * S), segs=48, matrix=m)
    m2 = Matrix.Translation(P(cx, y - depth - 0.04, cz)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    cylinder(name + 'Face', face_mat, r * 0.86 * S, 0.06 * S, (0, 0, -0.03 * S), segs=48, matrix=m2)


blk('astroPanel', M['ztBlue'], -2.7, 2.7, FRONT - 0.12, FRONT + 0.05, 9.2, 15.0)
blk('astroFrame', M['gold'], -2.95, 2.95, FRONT - 0.08, FRONT + 0.05, 8.95, 15.25)
dial('astro', 0.0, 12.1, 2.3, M['ztBlue'], M['gold'], y=FRONT - 0.12)
m = Matrix.Translation(P(0.45, FRONT - 0.5, 12.5)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
annulus('zodiac', M['ztRed'], 1.35 * S, 1.05 * S, -0.04 * S, 0.04 * S, segs=40, matrix=m)
for a in (0.6, 2.2):
    bar(f'astroHand{a}', M['gold'], P(0.0, FRONT - 0.62, 12.1), P(1.8 * math.cos(a), FRONT - 0.62, 12.1 + 1.8 * math.sin(a)), 0.14 * S)
# the great clock face, black with a golden ring, numerals and hands
dial('clock', 0.0, 21.0, 3.1, M['ztDial'], M['gold'])
for k in range(12):
    a = 2 * math.pi * k / 12
    box(f'numeral{k}', M['gold'], P(2.25 * math.sin(a), FRONT - 0.36, 21.0 + 2.25 * math.cos(a)), (0.22 * S, 0.05 * S, 0.55 * S), bevel=0)
bar('hourHand', M['gold'], P(0.0, FRONT - 0.42, 21.0), P(1.2, FRONT - 0.42, 22.1), 0.22 * S)
bar('minuteHand', M['gold'], P(0.0, FRONT - 0.46, 21.0), P(-0.3, FRONT - 0.46, 23.6), 0.16 * S)
# small windows up the sides and back, the cornice
for s in (-1, 1):
    for z in (10.0, 16.0, 22.0):
        WIN.append(spec(s * HW, TY, z, 1.1, 1.8, (s, 0)))
    WIN.append(spec(s * HW, TY, 5.0, 1.0, 1.6, (s, 0)))
for z in (11.0, 18.0):
    WIN.append(spec(0.0, TY + HW, z, 1.2, 1.9, (0, 1)))
blk('cornice', M['ztSand'], -HW - 0.6, HW + 0.6, TY - HW - 0.6, TY + HW + 0.6, ZT - 0.5, ZT + 0.2)
# the steep roof, its dormers, the open belfry and the finial
hip_roof('roof', M['ztRoof'], P(0, TY, 0).x, P(0, TY, 0).y, P(0, 0, ZT + 0.15).z, (2 * HW + 0.8) * S, (2 * HW + 0.8) * S, 15.5 * S, over=0.4 * S)
for (dx, dy, nrm) in ((0.0, -1.0, (0, -1)), (-1.0, 0.0, (-1, 0)), (1.0, 0.0, (1, 0))):
    off = 5.3
    cx, cy = dx * off, TY + dy * off
    blk(f'dormer{dx}{dy}', M['ztPlaster'], cx - 0.8, cx + 0.8, cy - 0.8, cy + 0.8, ZT + 1.0, ZT + 4.6)
    pyramid(f'dormerCap{dx}{dy}', M['ztRoof'], P(cx, cy, 0).x, P(cx, cy, 0).y, P(0, 0, ZT + 4.55).z, 2.3 * S, 1.4 * S)
    WIN.append(spec(cx + nrm[0] * 0.8, cy + nrm[1] * 0.8, ZT + 2.6, 0.8, 1.3, nrm))
ZB = ZT + 13.0
for sx in (-1, 1):
    for sy in (-1, 1):
        blk(f'belfryPost{sx}{sy}', M['ztRoof'], sx * 1.1 - 0.18, sx * 1.1 + 0.18, TY + sy * 1.1 - 0.18, TY + sy * 1.1 + 0.18, ZB, ZB + 4.4)
blk('belfryFloor', M['ztRoof'], -1.5, 1.5, TY - 1.5, TY + 1.5, ZB - 0.3, ZB + 0.1)
lathe('bell', M['gold'], [(r * S, z * S) for r, z in ((0.75, 0.0), (0.68, 0.25), (0.5, 0.9), (0.45, 1.3), (0.0, 1.45))], P(0.0, TY, ZB + 1.6), segs=24, smooth=True)
pyramid('belfryCap', M['ztRoof'], P(0, TY, 0).x, P(0, TY, 0).y, P(0, 0, ZB + 4.3).z, 3.0 * S, 4.2 * S)
lathe('finial', M['gold'], [(r * S, z * S) for r, z in ((0.0, 0.0), (0.35, 0.3), (0.35, 0.55), (0.0, 0.85), (0.08, 0.9), (0.05, 2.2), (0.0, 2.3))], P(0.0, TY, ZB + 8.4), segs=16, smooth=True)

# ------------------------------------------------------------------ the old town: the Kramgasse's houses, the rows behind, the parallel streets
STREET = 9.5                 # half the Kramgasse's width, facade to facade


DORMERS = bmesh.new()


def house(k, xf, xb, y0, y1, h, arcade=True, front_end=False):
    """A house with its front at x = xf facing away from xb, from y0 to y1, h to the eaves."""
    mat = HOUSE[k % len(HOUSE)]
    f = 1 if xf > xb else -1                    # which way its front faces
    depth = abs(xf - xb)
    blk(f'house{k}', mat, xf, xb, y0 + 0.05, y1 - 0.05, -0.5, h)
    w = y1 - y0
    if arcade:
        n = max(1, int(w / 4.2))
        for j in range(n):
            DARK.append(spec(xf, y0 + (j + 0.5) * w / n, 0.0, min(3.4, w / n - 0.8), 3.8, (f, 0), 'round'))
    m = max(2, int(w / 2.6))
    for floor in range(int((h - 5.0) / 3.0)):
        z = 5.6 + floor * 3.0
        for j in range(m):
            y = y0 + (j + 0.5) * w / m
            WIN.append(spec(xf, y, z, 1.1, 1.65, (f, 0)))
            if rng.random() < 0.4:
                bmesh.ops.create_cube(FLOWERS, size=1.0, matrix=Matrix.Translation(P(xf + f * 0.35, y, z - 0.15)) @ Matrix.Diagonal((0.5 * S, 1.3 * S, 0.4 * S, 1)))
    if front_end:                               # the end wall facing down the street: windows too
        me = max(2, int(abs(xf - xb) / 3.0))
        for floor in range(int((h - 2.0) / 3.0)):
            for j in range(me):
                WIN.append(spec(xf + (xb - xf) * (j + 0.5) / me, y0 + 0.05, 2.0 + floor * 3.0, 1.1, 1.65, (0, -1)))
    blk(f'eave{k}', M['ztSand'], xf + f * 0.35, xb - f * 0.35, y0, y1, h - 0.4, h + 0.05)
    rise = 5.0
    xa, xc = sorted((P(xf, 0, 0).x, P(xb, 0, 0).x))
    gable_roof(f'roof{k}', M['ztTile'], xa, xc, P(0, y0 + 0.05, 0).y, P(0, y1 - 0.05, 0).y, P(0, 0, h).z, rise * S, over=0.9 * S, along='y')
    # dormers on the street side of the roof, their fronts standing out of the slope
    slope = rise / (depth / 2)
    nd = max(1, int(w / 5.0))
    for j in range(nd):
        y = y0 + (j + 0.5) * w / nd
        xa_, xb_ = xf - f * 1.7, xf - f * 4.2
        za, zb = h + 0.4, h + 2.5
        bmesh.ops.create_cube(DORMERS, size=1.0, matrix=Matrix.Translation(P((xa_ + xb_) / 2, y, (za + zb) / 2)) @ Matrix.Diagonal((2.5 * S, 1.7 * S, (zb - za) * S, 1)))
        lo, hi = sorted((xa_ + f * 0.3, xb_))
        gable_roof(f'dormerRoof{k}_{j}', M['ztTile'], P(lo, 0, 0).x, P(hi, 0, 0).x, P(0, y - 0.85, 0).y, P(0, y + 0.85, 0).y, P(0, 0, zb).z, 0.9 * S, over=0.15 * S, along='x')
        WIN.append(spec(xa_, y, h + 0.6 + 1.7 * slope * 0.0, 0.8, 1.1, (f, 0)))
    if rng.random() < 0.6:
        cx = xb + (xf - xb) * rng.uniform(0.2, 0.4)
        cy = rng.uniform(y0 + 1.5, y1 - 1.5)
        blk(f'chimney{k}', M['ztSand'], cx - 0.45, cx + 0.45, cy - 0.45, cy + 0.45, h + 1.0, h + 5.4)


def row(xf, g, ys, ye, arcade=True):
    """Houses side by side from ys to ye with their fronts at x = xf and their backs towards g (+1 or -1),
    each as deep as the base lets it be (9 to 18 m), their eaves in small steps."""
    global K
    h0 = rng.choice((12.5, 13.0, 13.5))
    y = ys
    first = ye <= TY
    while y < ye - 3.0:
        y1 = min(ye, y + rng.uniform(7.0, 10.0))
        if ye - y1 < 4.0:
            y1 = ye
        for d in range(18, 8, -1):
            xb = xf + g * d
            if all(rad(cx, cy) < RC - 1.2 for cx in (xf, xb) for cy in (y, y1)):
                house(K, xf, xb, y, y1, h0 + rng.choice((-0.5, 0.0, 0.0, 0.5, 1.0)), arcade, front_end=first)
                first = False
                K += 1
                break
        y = y1


K = 0
WING = 16.0                  # how far back the houses joined to the tower reach
for s in (-1, 1):
    # the Kramgasse's row each side, in front of the tower, and the Marktgasse's behind it
    row(s * STREET, s, -70.0, TY - HW, True)
    row(s * STREET, s, TY + HW, 70.0, True)
# the houses joined to the tower's sides, their gables to the street
for s in (-1, 1):
    blk(f'towerWing{s}', HOUSE[2 + s], s * (HW - 0.2), s * (STREET + WING), TY - HW + 0.4, TY + HW - 0.4, -0.5, 13.5)
    blk(f'towerWingEave{s}', M['ztSand'], s * (HW - 0.2), s * (STREET + WING + 0.35), TY - HW + 0.05, TY + HW - 0.05, 13.1, 13.55)
    xa, xc = sorted((P(s * (HW - 0.2), 0, 0).x, P(s * (STREET + WING), 0, 0).x))
    gable_roof(f'towerWingRoof{s}', M['ztTile'], xa, xc, P(0, TY - HW + 0.4, 0).y, P(0, TY + HW - 0.4, 0).y, P(0, 0, 13.5).z, 5.0 * S, over=0.9 * S, along='x')
    for xx in (s * (HW + 2.2), s * (HW + 5.4), s * (HW + 8.6), s * (HW + 11.8), s * (HW + 15.0), s * (HW + 18.2)):
        for z in (5.6, 8.6):
            WIN.append(spec(xx, TY - HW + 0.4, z, 1.1, 1.75, (0, -1)))
finish('flowers', FLOWERS, M['ztFlower'], smooth_sides=False)
finish('dormers', DORMERS, M['ztPlaster'], smooth_sides=False)
glazed('windows', WIN, M['ztFrame'], depth=0.12 * S)
windows('archRims', M['ztSand'], RIMS, depth=0.1 * S)
windows('arcades', M['shadow'], DARK, depth=0.16 * S)
# the Kramgasse's gutter stones, a channel each side of its middle
for s in (-1, 1):
    slab(f'gutter{s}', M['ztSand'], [(x * S, (y - CY0) * S) for x, y in ((s * 0.6, -80.0), (s * 1.3, -80.0), (s * 1.3, TY - HW), (s * 0.6, TY - HW))], G - 0.001, G + 0.0006)

# ------------------------------------------------------------------ people in the street and under the arcades
SC = 1.75 * S / 0.075 * 1.5
k = 0
for _ in range(500):
    x, y = rng.uniform(-STREET + 1.0, STREET - 1.0), rng.uniform(-60.0, TY - HW - 3.0)
    if rad(x, y) > RC - 2.0:
        continue
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.001)
    k += 1
    if k >= 26:
        break

R = Matrix.Rotation(math.radians(-25.0), 4, 'Z')   # looking up the Kramgasse
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('zytglogge')
