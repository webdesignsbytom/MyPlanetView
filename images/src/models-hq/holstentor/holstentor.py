# The Holstentor in Lübeck in the high-quality look (hq.py), laid out in metres: the brick Gothic city
# gate from the field side: its two round towers under tall slate cones, ringed with bands of black
# glazed brick and terracotta friezes, rows of arched windows and the gun ports low down; the middle
# block between them with the pointed gateway, the gilt inscription band, the blind arcades and its
# steep slate roof; the square in front with its lawns and lime trees, and behind it, by the Trave,
# the brick Salzspeicher, the old salt warehouses, with their stepped and pointed gables. The bronze
# lions on the lawn are sculpture and are left out.
# Run: blender -b --factory-startup -P holstentor.py -- holstentor-1024.png 1024 holstentor.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1478)
M['htBrick'] = banded(material('htBrick', '#a24c36', 0.85, vary='#8f4130', vary_scale=26, bump=0.2, bump_scale=300), 'Z', 260.0, 0.22)
M['htBrick2'] = banded(material('htBrick2', '#93452f', 0.85, vary='#813b29', vary_scale=26, bump=0.2, bump_scale=300), 'Z', 260.0, 0.22)
M['htGlaze'] = material('htGlaze', '#2b2725', 0.35, coat=0.3)
M['htTerra'] = material('htTerra', '#c07a45', 0.75, vary='#b06a3a', vary_scale=30)
M['htSlate'] = banded(material('htSlate', '#4b505a', 0.55, vary='#41464f', vary_scale=14, bump=0.1, bump_scale=200), 'Z', 160.0, 0.25)
M['htDark'] = material('htDark', '#231f1e', 0.7)
M['htFrame'] = material('htFrame', '#efe9dc', 0.6)
M['htPlaza'] = material('htPlaza', '#bcb19f', 0.85, vary='#aca18e', vary_scale=60, bump=0.25, bump_scale=500)
M['htBlue'] = material('htBlue', '#2f6a8c', 0.15, coat=0.6)

S = 0.036               # metres to the tile's units
Z0 = G + 0.002
CX0, CY0 = 4.0, 6.0
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, Z0 + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1):
    prism(bm, [(min(x0, x1), min(y0, y1)), (max(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (min(x0, x1), max(y0, y1))], z0, z1)


BEFORE = set(bpy.data.objects)
brick, brick2, glaze, terra, gold = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
WIN, FRAMED = [], []


def window(x, y, z, w, h, n, shape='round'):
    q = P(x, y, z)
    WIN.append((q.x, q.y, q.z, w * S, h * S, n, shape))


# ------------------------------------------------------------------ the two towers
TR = 6.6
for sx in (-1, 1):
    tx, ty = sx * 11.0, 0.0
    cylinder(f'tower{sx}', M['htBrick'], TR * S, 21.0 * S, P(tx, ty, 0.0), segs=56)
    cylinder(f'towerfoot{sx}', M['htBrick2'], (TR + 0.35) * S, 1.6 * S, P(tx, ty, 0.0), segs=56)
    for z in (3.6, 8.6, 13.4):                                       # black glazed bands
        cylinder(f'glaze{sx}{z:.0f}', M['htGlaze'], (TR + 0.05) * S, 0.7 * S, P(tx, ty, z), segs=56)
    for z in (17.8,):
        cylinder(f'frieze{sx}', M['htTerra'], (TR + 0.08) * S, 1.1 * S, P(tx, ty, z), segs=56)
    cylinder(f'eave{sx}', M['htBrick2'], (TR + 0.4) * S, 0.8 * S, P(tx, ty, 20.6), segs=56)
    lathe(f'cone{sx}', M['htSlate'], [((TR + 0.5) * S, 0.0), ((TR - 0.6) * S, 1.6 * S), (0.9 * S, 16.4 * S), (0.0, 17.6 * S)], P(tx, ty, 21.4), segs=40)
    bar(f'vane{sx}', M['gold'], P(tx, ty, 38.8), P(tx, ty, 41.6), 0.16 * S)
    for k in range(3):                                               # little dormers on the cones
        a = math.radians(-90.0 + sx * 20.0 + (k - 1) * 50.0)
        dx, dy = tx + (TR - 1.6) * math.cos(a), ty + (TR - 1.6) * math.sin(a)
        rot = Matrix.Translation(P(dx, dy, 24.0)) @ Matrix.Rotation(a - math.pi / 2, 4, 'Z')
        box_m(f'dormer{sx}{k}', M['htSlate'], rot @ Matrix.Translation((0, 0.6 * S, 0.6 * S)), (1.4 * S, 2.2 * S, 1.6 * S))
        window(dx + 1.72 * math.cos(a), dy + 1.72 * math.sin(a), 23.6, 0.7, 1.0, (math.cos(a), math.sin(a)), 'rect')
    for row, (z, n, w, h) in enumerate(((5.0, 7, 1.0, 2.0), (9.8, 7, 1.3, 2.8), (14.6, 7, 1.3, 2.6), (19.2, 9, 0.8, 1.2))):
        for k in range(n):
            a = math.radians(-90.0 + (k - (n - 1) / 2) * (150.0 / (n - 1)))
            window(tx + TR * math.cos(a), ty + TR * math.sin(a), z, w, h, (math.cos(a), math.sin(a)))
    for k in range(5):                                               # the gun ports
        a = math.radians(-90.0 + (k - 2) * 32.0)
        window(tx + (TR + 0.35) * math.cos(a), ty + (TR + 0.35) * math.sin(a), 1.9, 0.5, 0.9, (math.cos(a), math.sin(a)), 'round')

# ------------------------------------------------------------------ the middle block
box(brick, -7.5, -5.6, 7.5, 6.0, 0.0, 21.0)
box(brick2, -7.6, -5.9, 7.6, -5.5, 0.0, 1.6)
gable_roof('middleroof', M['htSlate'], P(-10.0, 0, 0).x, P(10.0, 0, 0).x, P(0, -6.4, 0).y, P(0, 6.6, 0).y, Z0 + 21.0 * S, 8.6 * S, over=0.2 * S, along='x')
box(brick2, -7.8, -5.9, 7.8, 6.2, 20.4, 21.2)
window(0.0, -5.6, 0.0, 5.6, 8.4, (0, -1), 'pointed')                     # the gateway
box(brick2, -3.6, -6.0, 3.6, -5.5, 0.0, 0.6)
for k in range(10):                                                      # the gateway's moulded jambs
    f = k / 9
    box(brick2, -3.6 + f * 0.0, -5.95, -3.15, -5.55, 0.6 + f * 6.0, 0.6 + f * 6.0 + 0.6)
    box(brick2, 3.15, -5.95, 3.6, -5.55, 0.6 + f * 6.0, 0.6 + f * 6.0 + 0.6)
box(glaze, -7.6, -5.8, 7.6, -5.5, 9.4, 10.4)                             # the inscription band
for k in range(27):
    x = -6.6 + 13.2 * k / 26
    if k in (4, 9, 15, 20):
        continue
    box(gold, x - 0.16, -5.86, x + 0.16, -5.78, 9.6, 10.2)
box(terra, -7.6, -5.75, 7.6, -5.5, 8.6, 9.2)
for k in range(5):                                                       # the blind arcades
    x = -5.2 + 2.6 * k
    window(x, -5.6, 11.4, 1.7, 4.6, (0, -1), 'pointed')
    window(x, -5.6, 16.6, 1.7, 3.0, (0, -1), 'pointed')
box(glaze, -7.6, -5.8, 7.6, -5.5, 15.6, 16.1)
gable = [(-7.0, 21.0), (7.0, 21.0), (0.0, 30.0)]                         # a dormer gable on the front roof
v1 = [brick.verts.new(P(u * 0.4, -4.4, z0 if z0 == 21.0 else 21.0 + (z0 - 21.0) * 0.6)) for u, z0 in gable]
v2 = [brick.verts.new(P(u * 0.4, -1.0, z0 if z0 == 21.0 else 21.0 + (z0 - 21.0) * 0.6)) for u, z0 in gable]
add_prism(brick, v1, v2)
window(0.0, -4.4, 21.6, 1.0, 2.2, (0, -1))
finish('brick', brick, M['htBrick'], smooth_sides=False)
finish('brick2', brick2, M['htBrick2'], smooth_sides=False)
finish('glaze', glaze, M['htGlaze'], smooth_sides=False)
finish('terra', terra, M['htTerra'], smooth_sides=False)
finish('inscription', gold, M['gold'], smooth_sides=False)

# ------------------------------------------------------------------ the Salzspeicher by the Trave
wh = [bmesh.new(), bmesh.new()]
NW = len(WIN)
for k in range(5):
    x0 = 10.0 + 5.6 * k
    x1 = x0 + 5.2
    y0, y1 = 16.0 - 0.8 * k, 27.0
    h = 13.0 + (k % 2) * 1.5
    b = wh[k % 2]
    box(b, x0, y0, x1, y1, 0.0, h)
    gable_roof(f'speicherroof{k}', M['htBrick2'] if k % 2 else M['htBrick'], P(x0, 0, 0).x, P(x1, 0, 0).x, P(0, y0, 0).y, P(0, y1, 0).y, Z0 + h * S, 7.5 * S, over=0.05 * S, along='y')
    cx = (x0 + x1) / 2
    steps = 5
    for j in range(steps):                                               # the stepped gable on the front
        hw = 2.6 * (1 - j / steps)
        box(b, cx - hw, y0, cx + hw, y0 + 0.6, h + j * 1.6, h + (j + 1) * 1.6)
    for st in range(4):
        for u in (-1.5, 0.0, 1.5):
            window(cx + u, y0, 1.6 + st * 3.0, 0.8, 1.6, (0, -1), 'rect')
    for u in (-0.9, 0.9):
        window(cx + u, y0, h + 1.0, 0.6, 1.4, (0, -1), 'rect')
    window(cx, y0, h + 4.4, 0.6, 1.2, (0, -1), 'rect')
for i, b in enumerate(wh):
    finish(f'speicher{i}', b, M['htBrick'] if i == 0 else M['htBrick2'], smooth_sides=False)
windows('windows', M['htDark'], WIN, depth=0.35 * S)

# the Trave behind them
bm = bmesh.new()
a0 = math.asin((28.5 - CY0) / (RC - 0.8))
pts = [(RC - 0.8) * Vector((math.cos(a0 + (math.pi - 2 * a0) * k / 40), math.sin(a0 + (math.pi - 2 * a0) * k / 40))) for k in range(41)]
bm.faces.new([bm.verts.new((p.x * S, p.y * S, Z0 + 0.1 * S)) for p in pts])
finish('trave', bm, M['water'], smooth_sides=False)

# ------------------------------------------------------------------ the square, lawns, lime trees, people
plaza = bmesh.new()
prism(plaza, [(-16.0, -14.0), (16.0, -14.0), (19.0, -8.0), (19.0, 8.0), (-19.0, 8.0), (-19.0, -8.0)], -0.1, 0.06)
prism(plaza, [(-3.5, -31.5), (3.5, -31.5), (3.5, -14.0), (-3.5, -14.0)], -0.1, 0.06)
prism(plaza, [(-3.5, 8.0), (3.5, 8.0), (3.5, 28.5), (-3.5, 28.5)], -0.1, 0.06)
finish('plaza', plaza, M['htPlaza'], smooth_sides=False)
LEAF = []
for k, (x, y) in enumerate(((-24.0, -18.0), (-28.0, -6.0), (-26.0, 8.0), (-12.0, -26.0), (14.0, -26.0), (26.0, -14.0), (28.0, 0.0), (-18.0, 20.0))):
    if rad(x, y) > RC - 4.0:
        continue
    cylinder(f'trunk{k}', M['trunk'], 0.4 * S, 4.5 * S, P(x, y, 0.0), segs=8)
    for j in range(6):
        q = P(x + rng.uniform(-2.2, 2.2), y + rng.uniform(-2.2, 2.2), 6.5 + rng.uniform(0.0, 3.0))
        LEAF.append(((q.x, q.y, q.z), rng.uniform(1.9, 2.8) * S, 0.85))
blob_cloud('leaves', M['leaf'], LEAF, subdivisions=2)
SC = 1.75 * S / 0.075 * 1.5
for k in range(14):
    x, y = rng.uniform(-14.0, 14.0), rng.uniform(-30.0, -8.0)
    if y < -14.0:
        x = rng.uniform(-3.0, 3.0)
    q = P(x, y, 0.06)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)

R = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('holstentor')
