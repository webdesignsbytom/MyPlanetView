# Caernarfon Castle in the high-quality look (hq.py), laid out in metres, from across the River Seiont:
# Edward I's castle with its polygonal towers and its walls banded in stripes of darker stone, like
# Constantinople's; the great Eagle Tower and its three turrets by the water, the Queen's, Chamberlain,
# Black and Cistern Towers along the river front, the Queen's Gate at the east end, the King's Gate and the
# Granary and Well Towers on the town side, battlements all round, the two wards' lawns; the quay, boats on
# the river, a Welsh flag, the town walls and the town's slate roofs behind, and people on the quay.
# Run: blender -b --factory-startup -P caernarfon-castle.py -- caernarfon-castle-1024.png 1024 caernarfon-castle.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='grass')
rng = random.Random(1283)
M['band'] = striped('cnBanded', ['#aca495', '#aca495', '#a69e8f', '#7a7163'], 'Z', 9.0, rough=0.8)
M['cnStone'] = material('cnStone', '#a8a091', 0.8, vary='#968e80', vary_scale=10, bump=0.15, bump_scale=160)
M['cnDark'] = material('cnDark', '#3c3833', 0.9)
M['quay'] = masonry('cnQuay', '#b9b2a4', '#958e80', scale=80, rough=0.85, vary='#aca596')
M['slateRoof'] = banded(material('cnSlate', '#56606c', 0.55, vary='#4d5662', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 380.0, strength=0.25)
M['flagWhite'] = material('cnFlagWhite', '#f2f2ee', 0.6)
M['flagGreen'] = material('cnFlagGreen', '#2f8a3e', 0.6)
M['dragon'] = material('cnDragon', '#c8282a', 0.6)
TOWN = [material(f'cnTown{k}', c, 0.8, vary=c, vary_scale=30, bump=0.06, bump_scale=200) for k, c in enumerate(('#efeadf', '#e3dccd', '#d8d0c0', '#f2ece0', '#e9dfcb'))]

S = 0.0170             # metres to the tile's units
Z0 = G + 0.004
XO, YO = 4.0, -2.0     # the castle's middle


def P(x, y, z):
    return Vector(((x + XO) * S, (y + YO) * S, Z0 + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0003):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cubes(bm, centre, size, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(centre) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((size[0], size[1], size[2], 1)))


BEFORE = set(bpy.data.objects)
DARK, HWIN, BAT = [], [], bmesh.new()
R_MAX = (PLINTH_R - 0.05) / S


def slit(x, y, z, w, h, nrm, shape='rect', house=False):
    c = P(x, y, 0)
    (HWIN if house else DARK).append((c.x, c.y, Z0 + z * S, w * S, h * S, nrm, shape))


def merlon_ring(x, y, r, z, n):
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        cubes(BAT, P(x + r * math.cos(a), y + r * math.sin(a), z + 0.6), (2 * math.pi * r / n * 0.55 * S, 1.0 * S, 1.5 * S), a + math.pi / 2)


def tower(name, x, y, r, h, segs=10, slits=True):
    """A polygonal tower in banded stone: its walls, a parapet ring and its merlons, arrow slits."""
    lathe(name, M['band'], [(r * S, 0.0), (r * S, h * S), (0.0, h * S)], P(x, y, 0.0), segs=segs)
    lathe(name + 'Parapet', M['band'], [(r * S, 0.0), (r * S, 1.4 * S), ((r - 1.0) * S, 1.4 * S), ((r - 1.0) * S, 0.0)], P(x, y, h - 0.1), segs=segs)
    merlon_ring(x, y, r - 0.5, h + 1.2, max(8, int(2 * math.pi * r / 2.6)))
    if slits:
        for row in range(int((h - 4.0) / 6.5)):
            for j in range(segs):
                a = 2 * math.pi * (j + 0.5) / segs
                if math.sin(a) > -0.2 and abs(math.cos(a)) < 0.9:
                    continue
                rr = r * math.cos(math.pi / segs)
                slit(x + (rr + 0.05) * math.cos(a), y + (rr + 0.05) * math.sin(a), 4.0 + 6.5 * row + (j % 2) * 2.0, 0.5, 2.0, (math.cos(a), math.sin(a)))


# ------------------------------------------------------------------ the quay, the bank, the town's ground
QY = -34.0                 # the quay's edge on the river
QH = 0.4                   # the quay's top over the town's ground: low enough for the rim to rise to it at the edge
# the river, the quay and the town's ground each run out to the edge, so the rim wraps each in its own colour (the river matte)
slab('river', M['water'], [((x + XO) * S, (y + YO) * S) for x, y in ((-140.0, -140.0), (140.0, -140.0), (140.0, QY - 0.2), (-140.0, QY - 0.2))],
     G - 0.0008, G + 0.0004, margin=0.005)
slab('land', M['grass'], [((x + XO) * S, (y + YO) * S) for x, y in ((-140.0, QY), (140.0, QY), (140.0, 140.0), (-140.0, 140.0))], G - 0.002, Z0 - 0.0002,
     margin=0.005)
slab('quay', M['quay'], [((x + XO) * S, (y + YO) * S) for x, y in ((-140.0, QY - 0.3), (140.0, QY - 0.3), (140.0, -24.0), (-140.0, -24.0))], G - 0.002, Z0 + QH * S,
     margin=0.005)
for k, (x, y, rot, col) in enumerate(((-40.0, -46.0, 0.1, 'white'), (-8.0, -52.0, -0.2, 'blue'), (26.0, -47.0, 0.15, 'red'), (52.0, -42.0, -0.1, 'white'))):
    c = P(x, y, 0.0)
    c.z = G - 0.4 * S
    if math.hypot(c.x, c.y) + 5.0 * S > PLINTH_R - 0.06:
        continue
    bm = bmesh.new()
    outline = [(-4.2, 0.0), (-3.4, -1.3), (2.8, -1.3), (4.4, 0.0), (2.8, 1.3), (-3.4, 1.3)]
    add_prism(bm, [bm.verts.new(Vector((u * S, v * S, 0.0))) for u, v in outline], [bm.verts.new(Vector((u * S, v * S, 1.4 * S))) for u, v in outline])
    ob = finish(f'boat{k}', bm, M[col], smooth_sides=False)
    ob.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(rot, 4, 'Z')
    cylinder(f'mast{k}', M['white'], 0.12 * S, 7.0 * S, c + Vector((0.4 * S, 0, 1.3 * S)), segs=6)

# ------------------------------------------------------------------ the towers and the curtain walls between them
TOWERS = [('eagle', -66.0, -6.0, 11.0, 30.0), ('queens', -40.0, -17.0, 8.0, 26.0), ('chamberlain', -14.0, -21.0, 8.0, 25.0),
          ('black', 14.0, -19.0, 7.0, 23.0), ('cistern', 40.0, -13.0, 6.5, 22.0), ('queensGateS', 62.0, -6.0, 6.0, 22.0),
          ('queensGateN', 62.0, 10.0, 6.0, 22.0), ('northEast', 48.0, 19.0, 7.0, 24.0), ('watch', 28.0, 23.0, 5.0, 20.0),
          ('kingsGateE', 6.0, 26.0, 6.0, 25.0), ('kingsGateW', -6.0, 26.0, 6.0, 25.0), ('granary', -30.0, 23.0, 7.5, 24.0),
          ('well', -54.0, 15.0, 7.0, 23.0)]
WH, WT = 15.0, 4.5         # the curtain walls' height and thickness
WALLS = bmesh.new()
for k, (name, x, y, r, h) in enumerate(TOWERS):
    tower(name, x, y, r, h, segs=10 if r > 6.0 else 8)
    _, x1, y1, r1, _ = TOWERS[(k + 1) % len(TOWERS)]
    L = math.hypot(x1 - x, y1 - y)
    ux, uy = (x1 - x) / L, (y1 - y) / L
    a = math.atan2(uy, ux)
    mx, my = (x + x1) / 2, (y + y1) / 2
    wl = L - 0.6 * (r + r1)
    if wl <= 0:
        continue
    cubes(WALLS, P(mx, my, WH / 2), ((L - 0.4 * (r + r1)) * S, WT * S, WH * S), a)
    # the merlons along the wall's outer edge, and the slits under them
    nx, ny = uy, -ux                       # the outer side (the path runs clockwise round the castle)
    n = int(wl / 2.4)
    for j in range(n):
        d = -wl / 2 + (j + 0.5) * wl / n
        cubes(BAT, P(mx + ux * d + nx * (WT / 2 - 0.5), my + uy * d + ny * (WT / 2 - 0.5), WH + 0.6), (1.3 * S, 1.0 * S, 1.5 * S), a)
        if j % 3 == 1:
            slit(mx + ux * d + nx * (WT / 2 + 0.05), my + uy * d + ny * (WT / 2 + 0.05), 7.0, 0.5, 2.0, (nx, ny))
finish('curtainWalls', WALLS, M['band'], smooth_sides=False)
# the Eagle Tower's three turrets, and the Welsh flag
ex, ey = -66.0, -6.0
for j in range(3):
    a = math.radians(210 + 120 * j)
    tx, ty = ex + 7.6 * math.cos(a), ey + 7.6 * math.sin(a)
    tower(f'eagleTurret{j}', tx, ty, 2.2, 39.0, segs=8, slits=False)
cylinder('flagPole', M['white'], 0.12 * S, 9.0 * S, P(ex, ey, 30.0), segs=6)
box('flagTop', M['flagWhite'], P(ex + 2.4, ey, 37.7), (4.4 * S, 0.12 * S, 1.3 * S), bevel=0)
box('flagBottom', M['flagGreen'], P(ex + 2.4, ey, 36.4), (4.4 * S, 0.12 * S, 1.3 * S), bevel=0)
box('flagDragon', M['dragon'], P(ex + 2.4, ey, 37.05), (2.0 * S, 0.2 * S, 1.2 * S), bevel=0)
# the two gates: the King's Gate's arch between its towers, the Queen's Gate high in the east
block('kingsGate', M['band'], -6.0, 6.0, 22.0, 30.0, 0.0, 22.0)
slit(0.0, 30.05, 0.0, 3.4, 6.0, (0, 1), shape='round')
block('queensGate', M['band'], 58.0, 66.0, -6.0, 10.0, 0.0, 20.0)
slit(66.05, 2.0, 8.0, 3.2, 6.0, (1, 0), shape='round')
# inside: the wards' lawns, the Great Hall's foundations
slab('wards', M['lawn'], [((x + XO) * S, (y + YO) * S) for x, y in ((-60.0, -4.0), (-38.0, -12.0), (-14.0, -16.0), (14.0, -14.0), (38.0, -9.0), (57.0, -3.0),
                                                                    (57.0, 8.0), (46.0, 14.0), (28.0, 18.0), (-30.0, 18.0), (-52.0, 10.0))], Z0 - 0.002, Z0 + 0.2 * S)
for x0, x1, y0, y1 in ((-4.0, 30.0, -10.0, -8.6), (-4.0, 30.0, 0.4, 1.8), (-4.0, -2.6, -8.6, 0.4), (28.6, 30.0, -8.6, 0.4)):
    block(f'hall{x0:.0f}{y0:.0f}', M['cnStone'], x0, x1, y0, y1, 0.0, 1.6)
finish('battlements', BAT, M['band'], smooth_sides=False)
windows('slits', M['cnDark'], DARK, depth=0.4 * S)

# ------------------------------------------------------------------ the town walls and the town behind
TW = bmesh.new()
for (x0, y0), (x1, y1) in (((-82.0, 22.0), (-64.0, 46.0)), ((-64.0, 46.0), (-40.0, 62.0)), ((48.0, 30.0), (64.0, 46.0))):
    L = math.hypot(x1 - x0, y1 - y0)
    cubes(TW, P((x0 + x1) / 2, (y0 + y1) / 2, 5.0), (L * S, 2.4 * S, 10.0 * S), math.atan2(y1 - y0, x1 - x0))
finish('townWalls', TW, M['cnStone'], smooth_sides=False)
for k, (x, y) in enumerate(((-64.0, 46.0), (64.0, 46.0))):
    if math.hypot(x + XO, y + YO) + 4.0 > R_MAX:
        continue
    lathe(f'townTower{k}', M['cnStone'], [(3.4 * S, 0.0), (3.4 * S, 13.0 * S), (0.0, 13.0 * S)], P(x, y, 0.0), segs=16)
KEEP = [(-80.0, 72.0, -30.0, 36.0)]
k = 0
for gy in range(38, 90, 12):
    for gx in range(-78, 80, 10):
        x0, y0 = gx + rng.uniform(0.0, 1.0), gy + rng.uniform(0.0, 1.0)
        x1, y1 = x0 + rng.uniform(8.0, 9.0), y0 + rng.uniform(8.5, 10.0)
        if any(a0 < x1 and x0 < a1 and b0 < y1 and y0 < b1 for a0, a1, b0, b1 in KEEP):
            continue
        if max(math.hypot(x + XO, y + YO) for x in (x0, x1) for y in (y0, y1)) > R_MAX - 1.5:
            continue
        h = rng.uniform(7.0, 11.0)
        block(f'town{k}', TOWN[k % len(TOWN)], x0, x1, y0, y1, 0.0, h)
        gable_roof(f'townRoof{k}', M['slateRoof'], (x0 - 0.3 + XO) * S, (x1 + 0.3 + XO) * S, (y0 - 0.3 + YO) * S, (y1 + 0.3 + YO) * S, Z0 + (h - 0.05) * S, 4.0 * S, over=0.0, along='x')
        for q in range(int((x1 - x0) / 2.8)):
            for zz in range(int((h - 1.0) / 3.2)):
                slit(x0 + 1.4 + 2.8 * q, y0 - 0.05, 1.0 + 3.2 * zz, 1.0, 1.6, (0, -1), house=True)
        k += 1
glazed('townWindows', HWIN, M['white'], glass=M['window'], depth=0.2 * S, bars=False)
for j, (x, y, h) in enumerate(((-80.0, 8.0, 9.0), (-74.0, 30.0, 10.0), (72.0, 26.0, 9.0), (76.0, 6.0, 9.0), (72.0, -14.0, 8.0))):
    c = P(x, y, 0.0)
    if math.hypot(c.x, c.y) + 4.0 * S > PLINTH_R - 0.05:
        continue
    tree(f'tree{j}', c.x, c.y, h=h * S, r=3.8 * S, mat='leafDark' if j % 2 else 'leaf', z=Z0)
for j in range(20):
    x, y = rng.uniform(-70.0, 70.0), rng.uniform(-33.0, -27.0)
    if math.hypot(x + XO, y + YO) > R_MAX - 2.0:
        continue
    c = P(x, y, QH)
    person(f'p{j}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white')[j % 5], z=c.z, scale=1.05)

R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('caernarfon-castle')
