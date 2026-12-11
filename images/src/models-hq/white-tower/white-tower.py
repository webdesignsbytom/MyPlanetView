# The White Tower of Thessaloniki in the high-quality look (hq.py), laid out in metres: the round Ottoman
# tower on the seafront, its pale stone drum with rows of small windows and arrow slits, the ring of
# corbels carrying the battlemented parapet round its top, the smaller round turret over the roof with its
# own battlements and the Greek flag; the round lawn and paved walk at its foot, the promenade along the
# sea wall with its palms and lamps, a tourist boat on the Thermaic Gulf in front, and people walking.
# Turned a little towards the camera.
# Run: blender -b --factory-startup -P white-tower.py -- white-tower-1024.png 1024 white-tower.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1450)
S = 0.034               # metres to the tile's units
CY0 = 2.0               # the plan's middle: the tower
RC = (PLINTH_R - 0.04) / S

M['wtStone'] = cavity(ashlar('wtStone', '#ddd6c6', '#d4ccbb', '#e4ddcf', 1.5, 0.6, S), 0.02, 0.5)
M['wtTrim'] = cavity(ashlar('wtTrim', '#cfc7b5', '#c5bdab', '#d7d0bf', 0.9, 0.45, S), 0.02, 0.5)
M['wtPave'] = ashlar('wtPave', '#d9d2c4', '#d0c8b9', '#d4cdbf', 1.5, 1.5, S, rough=0.8)
M['wtWall'] = cavity(ashlar('wtWall', '#b9b2a3', '#a39c8d', '#c2bbac', 1.4, 0.6, S), 0.02, 0.5)
M['wtGrass'] = material('wtGrass', '#6fa64a', 0.9, vary='#5f9840', vary_scale=10, bump=0.3, bump_scale=300)
M['wtBlue'] = material('wtBlue', '#1560b8', 0.6)
M['wtFlagWhite'] = material('wtFlagWhite', '#f4f4f2', 0.6)
M['wtPole'] = material('wtPole', '#e9e9e6', 0.4)
M['wtLamp'] = material('wtLamp', '#2d3136', 0.5, metallic=0.4)
M['wtGlobe'] = material('wtGlobe', '#fff4d6', 0.3, emission=('#ffe6a8', 0.6))
M['palmTrunk'] = banded(material('wtPalmTrunk', '#8a6a48', 0.85, vary='#76593b', vary_scale=20), 'Z', 900.0, strength=0.3)
M['frond'] = material('wtFrond', '#4f8c37', 0.8, vary='#5d9a40', vary_scale=20)
M['wtHull'] = material('wtHull', '#f2efe8', 0.5)
M['wtHullBand'] = material('wtHullBand', '#2f5f9e', 0.5)
M['wtDeck'] = material('wtDeck', '#a9794e', 0.7)
bpy.data.objects['turf'].data.materials[0] = M['water']


def P(x, y, z):
    return Vector((x * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x, y - CY0)


ZP = 1.6                      # the promenade over the sea
YS0, KS = -21.0, 0.10         # the sea wall: y = YS0 + KS * x


def ys(x):
    return YS0 + KS * x


BEFORE = set(bpy.data.objects)
# ------------------------------------------------------------------ the promenade and the sea wall
land = [(-80.0, ys(-80.0)), (80.0, ys(80.0)), (80.0, 80.0), (-80.0, 80.0)]
slab('promenade', M['wtPave'], [(x * S, (y - CY0) * S) for x, y in land], G - 0.002, G + ZP * S, margin=0.012)
# the wall's ends where its line meets the base's edge
Rw = (PLINTH_R - 0.03) / S - 0.6
a, k = YS0 - CY0, KS
A, B, C = 1 + k * k, 2 * a * k, a * a - Rw * Rw
xs = sorted(((-B - math.sqrt(B * B - 4 * A * C)) / (2 * A), (-B + math.sqrt(B * B - 4 * A * C)) / (2 * A)))
ln = (xs[1] - xs[0]) * math.sqrt(1 + k * k)
xm = (xs[0] + xs[1]) / 2
box('seaWall', M['wtWall'], P(xm, ys(xm), (ZP + 0.35 - 0.6) / 2), (ln * S, 0.9 * S, (ZP + 0.35 + 0.6) * S), rot_z=math.atan(k), bevel=0.0004)

# ------------------------------------------------------------------ the lawn and the walk round the tower
TX, TY = 0.0, 2.0
TR = 11.5                     # the drum's radius
slab('lawn', M['wtGrass'], [((TX + 21.0 * math.cos(t)) * S, (TY - CY0 + 21.0 * math.sin(t)) * S) for t in [2 * math.pi * j / 96 for j in range(96)]], G + (ZP - 0.1) * S, G + (ZP + 0.08) * S)
annulus('walk', M['wtPave'], (TR + 3.6) * S, (TR - 0.5) * S, G + (ZP - 0.1) * S, G + (ZP + 0.16) * S, segs=96, center=(TX * S, (TY - CY0) * S))
# a path from the walk down to the promenade, towards the sea
slab('lawnPath', M['wtPave'], [(x * S, (y - CY0) * S) for x, y in ((-2.2, TY - 24.0), (2.2, TY - 24.0), (2.2, TY - TR - 2.0), (-2.2, TY - TR - 2.0))], G + (ZP - 0.1) * S, G + (ZP + 0.14) * S)

# ------------------------------------------------------------------ the tower: drum, windows, corbels, parapet, turret
Z0 = ZP
ZD = Z0 + 26.0                # the drum's top, under the corbels
cylinder('footing', M['wtWall'], (TR + 0.45) * S, 1.4 * S, P(TX, TY, Z0 - 0.3), segs=96, r2=(TR + 0.15) * S)
cylinder('drum', M['wtStone'], TR * S, (ZD - Z0) * S, P(TX, TY, Z0), segs=96)
for zz in (Z0 + 9.0, Z0 + 18.0):
    annulus(f'course{zz:.0f}', M['wtTrim'], (TR + 0.18) * S, (TR - 0.2) * S, P(0, 0, zz).z, P(0, 0, zz + 0.4).z, segs=96, center=(TX * S, (TY - CY0) * S))


def around(r, a, z):
    return P(TX + r * math.cos(a), TY + r * math.sin(a), z)


WIN = []
for lev, (zz, n, w, h) in enumerate(((Z0 + 3.0, 7, 0.5, 1.4), (Z0 + 6.5, 9, 0.9, 1.5), (Z0 + 11.5, 9, 0.9, 1.5), (Z0 + 15.0, 7, 0.5, 1.4), (Z0 + 20.5, 10, 0.9, 1.5), (Z0 + 23.5, 10, 0.5, 1.2))):
    for j in range(n):
        a = 2 * math.pi * (j + 0.5 * (lev % 2) + rng.uniform(-0.15, 0.15)) / n
        c = around(TR + 0.03, a, zz)
        WIN.append((c.x, c.y, c.z, w * S, h * S, (math.cos(a), math.sin(a)), 'rect'))
windows('windows', M['shadow'], WIN, depth=0.1 * S)
c = around(TR + 0.05, math.pi / 2 + 0.2, Z0)
glazed('door', [(c.x, c.y, c.z, 1.6 * S, 2.8 * S, (math.cos(math.pi / 2 + 0.2), math.sin(math.pi / 2 + 0.2)), 'round')], M['wtTrim'], glass=M['wtDeck'], depth=0.15 * S)
# the ring of corbels and the overhanging parapet with its merlons
NC = 56
for j in range(NC):
    a = 2 * math.pi * j / NC
    box(f'corbel{j}', M['wtTrim'], around(TR + 0.35, a, ZD - 0.4), (0.8 * S, 0.45 * S, 1.2 * S), rot_z=a, bevel=0.0002)
annulus('parapetBase', M['wtTrim'], (TR + 0.85) * S, (TR - 0.6) * S, P(0, 0, ZD + 0.2).z, P(0, 0, ZD + 0.75).z, segs=96, center=(TX * S, (TY - CY0) * S))
annulus('parapet', M['wtStone'], (TR + 0.75) * S, (TR + 0.05) * S, P(0, 0, ZD + 0.75).z, P(0, 0, ZD + 2.0).z, segs=96, center=(TX * S, (TY - CY0) * S))
NM = 28
for j in range(NM):
    a = 2 * math.pi * j / NM
    box(f'merlon{j}', M['wtStone'], around(TR + 0.4, a, ZD + 2.6), (1.5 * S, 0.7 * S, 1.2 * S), rot_z=a + math.pi / 2, bevel=0.0002)
cylinder('roof', M['wtPave'], (TR + 0.06) * S, 0.3 * S, P(TX, TY, ZD + 0.5), segs=96)
# the turret, a little back from the middle
UX, UY, UR = TX + 0.8, TY + 1.6, 5.4
ZU = ZD + 0.8
ZT = ZU + 5.4
cylinder('turret', M['wtStone'], UR * S, (ZT - ZU) * S, P(UX, UY, ZU), segs=64)
TWIN = []
for j in range(6):
    a = 2 * math.pi * (j + 0.3) / 6
    c = P(UX + (UR + 0.03) * math.cos(a), UY + (UR + 0.03) * math.sin(a), ZU + 2.2)
    TWIN.append((c.x, c.y, c.z, 0.6 * S, 1.3 * S, (math.cos(a), math.sin(a)), 'rect'))
windows('turretWindows', M['shadow'], TWIN, depth=0.1 * S)
for j in range(28):
    a = 2 * math.pi * j / 28
    box(f'turretCorbel{j}', M['wtTrim'], P(UX + (UR + 0.25) * math.cos(a), UY + (UR + 0.25) * math.sin(a), ZT - 0.3), (0.6 * S, 0.35 * S, 0.9 * S), rot_z=a, bevel=0.0002)
annulus('turretParapet', M['wtStone'], (UR + 0.6) * S, (UR - 0.1) * S, P(0, 0, ZT).z, P(0, 0, ZT + 1.1).z, segs=64, center=(UX * S, (UY - CY0) * S))
for j in range(14):
    a = 2 * math.pi * j / 14
    box(f'turretMerlon{j}', M['wtStone'], P(UX + (UR + 0.25) * math.cos(a), UY + (UR + 0.25) * math.sin(a), ZT + 1.6), (1.2 * S, 0.6 * S, 1.0 * S), rot_z=a + math.pi / 2, bevel=0.0002)
cylinder('turretRoof', M['wtPave'], (UR - 0.05) * S, 0.3 * S, P(UX, UY, ZT + 0.5), segs=64)
# the flagpole and the Greek flag: nine stripes, the canton with its white cross
FX, FY = UX, UY
ZF = ZT + 0.8
cylinder('flagpole', M['wtPole'], 0.11 * S, 8.5 * S, P(FX, FY, ZF), segs=10)
lathe('flagKnob', M['gold'], [(0.0, 0.0), (0.22 * S, 0.15 * S), (0.0, 0.4 * S)], P(FX, FY, ZF + 8.5), segs=12, smooth=True)
FW, FH = 4.8, 3.2
st = FH / 9
ztop = ZF + 8.3
for j in range(9):
    mat = M['wtBlue'] if j % 2 == 0 else M['wtFlagWhite']
    x0 = FX + 0.12 + (2.0 if j < 5 else 0.0) * (FH * 5 / 9) / 2.0
    zc = ztop - (j + 0.5) * st
    box(f'stripe{j}', mat, P((x0 + FX + 0.12 + FW) / 2, FY, zc), ((FX + 0.12 + FW - x0) * S, 0.06 * S, st * S), bevel=0)
cs = FH * 5 / 9                # the canton is five stripes square
box('canton', M['wtBlue'], P(FX + 0.12 + cs / 2, FY, ztop - cs / 2), (cs * S, 0.06 * S, cs * S), bevel=0)
box('crossV', M['wtFlagWhite'], P(FX + 0.12 + cs / 2, FY - 0.01, ztop - cs / 2), (st * S, 0.07 * S, cs * S), bevel=0)
box('crossH', M['wtFlagWhite'], P(FX + 0.12 + cs / 2, FY - 0.01, ztop - cs / 2), (cs * S, 0.07 * S, st * S), bevel=0)

# ------------------------------------------------------------------ the promenade's palms and lamps
def palm(name, x, y, h=9.0):
    z = ZP
    lathe(name, M['palmTrunk'], [(0.45 * S, 0.0), (0.33 * S, h * 0.5 * S), (0.3 * S, h * S), (0.0, h * S)], P(x, y, z - 0.1), segs=10, smooth=True)
    for f in range(9):
        b = 2 * math.pi * f / 9 + x
        tube(f'{name}Frond{f}', M['frond'], [P(x, y, z + h), P(x + 2.0 * math.cos(b), y + 2.0 * math.sin(b), z + h + 0.9), P(x + 3.8 * math.cos(b), y + 3.8 * math.sin(b), z + h - 0.8)], 0.3 * S)


for kk, x in enumerate((-30.0, -22.0, 21.0, 29.0)):
    y = ys(x) + 6.5
    if rad(x, y) + 4.5 < RC:
        palm(f'palm{kk}', x, y, 9.0 + rng.uniform(-1.0, 1.2))


def lamp(name, x, y):
    cylinder(name + 'Pole', M['wtLamp'], 0.12 * S, 4.2 * S, P(x, y, ZP), segs=8)
    blob_cloud(name + 'Globe', M['wtGlobe'], [(P(x, y, ZP + 4.5), 0.38 * S, 1.0)])


for kk in range(-5, 6):
    x = kk * 7.2 + 3.6
    y = ys(x) + 1.6
    if rad(x, y) + 1.0 < RC and abs(x) > 3.6:
        lamp(f'lamp{kk}', x, y)
# a few trees in the park behind the tower
for kk, (x, y) in enumerate(((-26.0, 18.0), (-19.0, 28.0), (22.0, 20.0), (16.0, 31.0), (-6.0, 34.0), (7.0, 36.0))):
    if rad(x, y) + 4.0 < RC:
        c = P(x, y, ZP)
        tree(f'tree{kk}', c.x, c.y, h=rng.uniform(7.0, 9.0) * S, r=rng.uniform(3.2, 4.0) * S, z=c.z)

# ------------------------------------------------------------------ a tourist boat on the gulf
BX, BY, BL, BW = 10.0, -29.0, 13.0, 4.2
ba = math.atan(KS)
hull = bmesh.new()
outline = [(-BL / 2, -BW / 2), (BL / 2 - 3.0, -BW / 2), (BL / 2, 0.0), (BL / 2 - 3.0, BW / 2), (-BL / 2, BW / 2)]


def boat_pt(u, v, z):
    return P(BX + u * math.cos(ba) - v * math.sin(ba), BY + u * math.sin(ba) + v * math.cos(ba), z)


add_prism(hull, [hull.verts.new(boat_pt(u * 0.9, v * 0.9, -0.3)) for u, v in outline], [hull.verts.new(boat_pt(u, v, 1.4)) for u, v in outline])
finish('hull', hull, M['wtHull'], smooth_sides=False)
band = bmesh.new()
add_prism(band, [band.verts.new(boat_pt(u * 1.01, v * 1.03, 0.55)) for u, v in outline], [band.verts.new(boat_pt(u * 1.01, v * 1.03, 0.95)) for u, v in outline])
finish('hullBand', band, M['wtHullBand'], smooth_sides=False)
deck = bmesh.new()
add_prism(deck, [deck.verts.new(boat_pt(u * 0.96, v * 0.92, 1.35)) for u, v in outline], [deck.verts.new(boat_pt(u * 0.96, v * 0.92, 1.45)) for u, v in outline])
finish('deck', deck, M['wtDeck'], smooth_sides=False)
box('cabin', M['wtHull'], boat_pt(-1.5, 0.0, 2.6), (5.5 * S, 2.8 * S, 2.3 * S), rot_z=ba, bevel=0.0004)
box('cabinRoof', M['wtHullBand'], boat_pt(-1.5, 0.0, 3.85), (6.2 * S, 3.3 * S, 0.25 * S), rot_z=ba, bevel=0.0003)
BWIN = []
for u in (-3.3, -1.5, 0.3):
    c = boat_pt(u, -1.42, 2.4)
    BWIN.append((c.x, c.y, c.z, 1.0 * S, 0.8 * S, (math.sin(ba), -math.cos(ba)), 'rect'))
glazed('cabinWindows', BWIN, M['wtHull'], depth=0.06 * S, bars=False)

# ------------------------------------------------------------------ people on the promenade and round the tower
SC = 1.75 * S / 0.075 * 1.5
k = 0
for _ in range(600):
    if rng.random() < 0.6:
        x = rng.uniform(-36.0, 36.0)
        y = ys(x) + rng.uniform(1.5, 5.5)
    else:
        t = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(TR + 0.8, TR + 3.2)
        x, y = TX + r * math.cos(t), TY + r * math.sin(t)
    if rad(x, y) > RC - 2.0:
        continue
    q = P(x, y, ZP + (0.16 if math.hypot(x - TX, y - TY) < TR + 3.6 else 0.0))
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.001)
    k += 1
    if k >= 24:
        break

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('white-tower')
