# The Villa d'Este at Tivoli in the high-quality look (hq.py), laid out in metres (the hillside drawn
# shorter and less steep than it is): the garden climbing in stone-walled terraces from the three long
# fishponds at its foot to the villa at the top; the Neptune fountain's basin and tall jets below the
# first wall, the cascade falling down the walls from the Organ fountain, whose tall baroque front with
# its great niche and columns stands on the terrace above; the walk of the Hundred Fountains along the
# next wall, its mossy face set with three rows of spouts over a long channel; flights of steps up the
# terraces either side; the villa on the top terrace, a long cream front with its rows of windows and
# the two-storey arcaded loggia in the middle, under a low tiled roof; cypresses along the terraces'
# ends and a few holm oaks; people.
# Run: blender -b --factory-startup -P villa-deste.py -- villa-deste-1024.png 1024 villa-deste.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='lawn')
rng = random.Random(1572)
S = 0.0168              # metres to the tile's units
RC = 1.48 / S

M['deWall'] = cavity(ashlar('deWall', '#d3c6a6', '#958a70', '#c6b994', 1.6, 0.7, S, rough=0.8), 0.02, 0.6)
M['deMoss'] = material('deMoss', '#6e7a4a', 0.9, vary='#55633a', vary_scale=40, bump=0.5, bump_scale=300)
M['deStone'] = cavity(ashlar('deStone', '#ede2c8', '#bcae92', '#e2d6ba', 1.2, 0.55, S), 0.015, 0.55)
M['deStucco'] = cavity(material('deStucco', '#ead6a8', 0.85, vary='#e0c996', vary_scale=40, bump=0.1, bump_scale=300), 0.015, 0.6)
M['deTile'] = material('deTile', '#b9674a', 0.7, vary='#a85b40', vary_scale=60, bump=0.3, bump_scale=500)
M['deGravel'] = material('deGravel', '#e3d6b8', 0.9, vary='#d4c6a6', vary_scale=60, bump=0.3, bump_scale=600)
M['deWater'] = material('deWater', '#3a7f96', 0.08, vary='#4a90a6', vary_scale=3, bump=0.03, bump_scale=40, coat=0.6)
M['deFoam'] = material('deFoam', '#f4f8f8', 0.3, transmission=0.25)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


BEFORE = set(bpy.data.objects)
STONE, STUCCO, TILE, FOAM, DARK = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), []
GLASS, DOORS = [], []


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def spec(lst, x, y, z, w, h, shape='rect', n=(0.0, -1.0)):
    q = P(x, y, z)
    lst.append((q.x, q.y, q.z, w * S, h * S, n, shape))


def jet(name, x, y, z, h, r=0.35):
    cylinder(name, M['deFoam'], r * S, h * S, P(x, y, z), segs=10, r2=r * 0.25 * S)
    lathe(name + 'Top', M['deFoam'], [(r * 0.6 * S, 0.0), (r * 1.3 * S, r * 1.2 * S), (r * 1.2 * S, r * 2.8 * S), (r * 0.5 * S, r * 4.2 * S), (0.0, r * 4.8 * S)], P(x, y, z + h - 2.0 * r), segs=14, smooth=True)


# ------------------------------------------------------------------ the terraces: stone walls, each top in lawn or gravel
TERR = [(-30.0, 5.0, 'lawn'), (-14.0, 10.0, 'lawn'), (6.0, 14.0, 'lawn'), (20.0, 19.0, 'lawn'), (36.0, 24.0, 'lawn')]
WALKS = [(-25.0, -21.5), (-9.0, -5.5), (14.0, 18.2), (25.0, 28.5), (38.5, 43.5)]      # each terrace's gravel walk (y from, to)
for k, (yf, z, top) in enumerate(TERR):
    yb = TERR[k + 1][0] + 1.0 if k + 1 < len(TERR) else 150.0
    mg = 0.04 + 0.006 * k
    slab(f'terrace{k}', M['deWall'], [(x * S, y * S) for x, y in ((-150.0, yf), (150.0, yf), (150.0, 150.0), (-150.0, 150.0))], G - 0.003, G + (z - 0.25) * S, margin=mg)
    slab(f'terraceTop{k}', M[top], [(x * S, y * S) for x, y in ((-150.0, yf + 0.9), (150.0, yf + 0.9), (150.0, yb), (-150.0, yb))], G + (z - 0.4) * S, G + z * S, margin=mg + 0.012)
    slab(f'coping{k}', M['deStone'], [(x * S, y * S) for x, y in ((-150.0, yf - 0.25), (150.0, yf - 0.25), (150.0, yf + 1.1), (-150.0, yf + 1.1))], G + (z - 0.25) * S, G + (z + 0.35) * S, margin=mg - 0.003)
    w0, w1 = WALKS[k]                                   # a gravel walk along each terrace
    slab(f'walk{k}', M['deGravel'], [(x * S, y * S) for x, y in ((-150.0, w0), (150.0, w0), (150.0, w1), (-150.0, w1))], G + (z - 0.1) * S, G + (z + 0.05) * S, margin=mg + 0.02)

# flights of steps up each wall, either side of the middle
for k, (yf, z, top) in enumerate(TERR):
    z0 = TERR[k - 1][1] if k else 0.0
    n = int(round((z - z0) / 0.5))
    for sx in (-1, 1):
        xc = sx * 27.0
        for j in range(n):
            zz = z0 + (z - z0) * (j + 1) / n
            box3(STONE, xc - 2.2, yf - (n - j) * 0.75, xc + 2.2, yf + 0.3, z0, zz)
        for side in (-1, 1):
            prism(STONE, [(xc + side * 2.2, yf - n * 0.75), (xc + side * 2.8, yf - n * 0.75), (xc + side * 2.8, yf + 0.3), (xc + side * 2.2, yf + 0.3)], z0, z + 0.9)

# ------------------------------------------------------------------ the fishponds and the Neptune fountain at the foot
slab('cross', M['deGravel'], [(x * S, y * S) for x, y in ((-150.0, -50.0), (150.0, -50.0), (150.0, -45.5), (-150.0, -45.5))], G - 0.003, G + 0.003, margin=0.05)
slab('axis', M['deGravel'], [(x * S, y * S) for x, y in ((-4.0, -150.0), (4.0, -150.0), (4.0, -45.5), (-4.0, -45.5))], G - 0.003, G + 0.0042, margin=0.05)
for k, (x0, x1) in enumerate(((-58.0, -22.0), (-18.0, 18.0), (22.0, 58.0))):
    slab(f'pondRim{k}', M['deStone'], [(x * S, y * S) for x, y in ((x0, -64.0), (x1, -64.0), (x1, -53.0), (x0, -53.0))], G - 0.003, G + 0.6 * S, margin=0.05)
    slab(f'pond{k}', M['deWater'], [(x * S, y * S) for x, y in ((x0 + 0.9, -63.1), (x1 - 0.9, -63.1), (x1 - 0.9, -53.9), (x0 + 0.9, -53.9))], G - 0.002, G + 0.72 * S, margin=0.06)
    for j in range(3):
        x = x0 + (x1 - x0) * (j + 0.5) / 3
        jet(f'pondJet{k}{j}', x, -58.5, 0.6, 2.4, 0.18)
slab('neptuneRim', M['deStone'], [(x * S, y * S) for x, y in ((-26.0, -44.0), (26.0, -44.0), (26.0, -30.5), (-26.0, -30.5))], G - 0.003, G + 0.8 * S, margin=0.05)
slab('neptune', M['deWater'], [(x * S, y * S) for x, y in ((-25.0, -43.0), (25.0, -43.0), (25.0, -30.6), (-25.0, -30.6))], G - 0.002, G + 0.92 * S, margin=0.06)
for x, h in ((0.0, 13.0), (-5.0, 10.0), (5.0, 10.0), (-11.0, 8.0), (11.0, 8.0), (-18.0, 6.0), (18.0, 6.0)):
    jet(f'neptuneJet{x:.0f}', x, -38.0, 0.9, h, 0.45 if x == 0 else 0.35)
for x in (-20.0, -14.0, -8.0, 8.0, 14.0, 20.0):
    jet(f'neptuneLow{x:.0f}', x, -33.0, 0.9, 3.0, 0.25)
# the cascade down the walls from the Organ fountain to the Neptune basin
for (yf, z0, z1) in ((-30.0, 0.9, 5.3), (-14.0, 5.0, 10.3)):
    box3(FOAM, -6.0, yf - 0.55, 6.0, yf - 0.25, z0, z1)
    for j in range(5):
        box3(FOAM, -5.5 + j * 2.6, yf - 0.9 - 0.2 * (j % 2), -4.3 + j * 2.6, yf - 0.5, z0, z0 + (z1 - z0) * 0.6)
slab('organPool', M['deWater'], [(x * S, y * S) for x, y in ((-7.0, -13.2), (7.0, -13.2), (7.0, -9.4), (-7.0, -9.4))], G + 10.0 * S, G + 10.55 * S, margin=0.1)
slab('organApron', M['deGravel'], [(x * S, y * S) for x, y in ((-18.0, -13.1), (18.0, -13.1), (18.0, -9.0), (-18.0, -9.0))], G + 9.9 * S, G + 10.08 * S, margin=0.1)
box3(STONE, -7.6, -13.6, 7.6, -13.0, 10.0, 10.8)
box3(STONE, -7.6, -9.6, 7.6, -9.0, 10.0, 10.8)

# ------------------------------------------------------------------ the Organ fountain's front
OY = -9.0
box3(STONE, -11.0, OY, 11.0, OY + 6.0, 10.0, 27.0)
box3(STONE, -16.0, OY + 1.5, -11.0, OY + 6.0, 10.0, 20.0)
box3(STONE, 11.0, OY + 1.5, 16.0, OY + 6.0, 10.0, 20.0)
box3(STONE, -11.6, OY - 0.6, 11.6, OY + 6.0, 22.0, 23.2)
box3(STONE, -16.4, OY + 1.0, 16.4, OY + 6.0, 19.6, 20.6)
box3(STONE, -9.0, OY + 0.5, 9.0, OY + 6.0, 23.2, 27.8)
add_prism(STONE, [STONE.verts.new(P(x, OY + 0.2, z)) for x, z in ((-10.0, 27.8), (10.0, 27.8), (0.0, 31.5))], [STONE.verts.new(P(x, OY + 5.5, z)) for x, z in ((-10.0, 27.8), (10.0, 27.8), (0.0, 31.5))])
spec(DARK, 0.0, OY - 0.05, 11.0, 6.4, 10.4, 'round')
spec(DARK, -13.5, OY + 1.45, 12.0, 2.4, 5.0, 'round')
spec(DARK, 13.5, OY + 1.45, 12.0, 2.4, 5.0, 'round')
spec(DARK, -6.8, OY - 0.05, 13.0, 1.8, 4.0, 'round')
spec(DARK, 6.8, OY - 0.05, 13.0, 1.8, 4.0, 'round')
spec(DARK, 0.0, OY + 0.45, 23.8, 3.0, 3.0, 'round')
for x in (-9.6, -4.2, 4.2, 9.6):                        # the columns either side of the niches
    q = P(x, OY - 1.0, 10.4)
    column(f'organCol{x:.0f}', M['deStone'], q.x, q.y, q.z, 11.6 * S, 0.55 * S, segs=12)
box3(FOAM, -2.6, OY - 0.2, 2.6, OY + 0.1, 10.4, 19.0)

# ------------------------------------------------------------------ the walk of the Hundred Fountains along the wall at y 20
HY = TERR[3][0]
MOSS = bmesh.new()
SPOUT = bmesh.new()
for k in range(-46, 47):
    x = k * 1.5
    if abs(x) < 4.0 or abs(abs(x) - 27.0) < 3.4 or math.hypot(x, HY) > RC - 3.0:
        continue
    box3(MOSS, x - 0.75, HY - 0.6, x + 0.75, HY - 0.02, 14.0, 18.6)
    for zz in (15.2, 16.4, 17.6):
        if (k + int(zz)) % 2 == 0:
            box3(SPOUT, x - 0.12, HY - 1.4, x + 0.12, HY - 0.55, zz - 0.18, zz + 0.05)
            box3(SPOUT, x - 0.1, HY - 1.6, x + 0.1, HY - 1.35, 14.6, zz)
finish('moss', MOSS, M['deMoss'], smooth_sides=False)
finish('spouts', SPOUT, M['deFoam'], smooth_sides=False)
slab('channel', M['deWater'], [(x * S, y * S) for x, y in ((-150.0, HY - 2.4), (150.0, HY - 2.4), (150.0, HY - 0.6), (-150.0, HY - 0.6))], G + 13.95 * S, G + 14.3 * S, margin=0.08)

# ------------------------------------------------------------------ the villa on the top terrace
ZV = TERR[4][1]
VY0, VY1 = 44.0, 60.0
box3(STUCCO, -40.0, VY0, 40.0, VY1, ZV - 0.2, ZV + 17.0)
box3(STONE, -40.4, VY0 - 0.4, 40.4, VY1, ZV - 0.2, ZV + 1.0)
box3(STONE, -40.3, VY0 - 0.3, 40.3, VY1, ZV + 6.6, ZV + 7.1)
box3(STONE, -40.8, VY0 - 0.9, 40.8, VY1 + 0.9, ZV + 16.6, ZV + 17.4)
for (qx) in (-40.0, 40.0):
    box3(STONE, qx - 0.8, VY0 - 0.3, qx + 0.8, VY0 + 1.2, ZV + 1.0, ZV + 16.6)
for i in range(16):
    x = -40.0 + 80.0 * (i + 0.5) / 16
    if abs(x) < 9.0:
        continue
    for zz, h in ((ZV + 2.2, 3.0), (ZV + 8.2, 3.6), (ZV + 13.4, 2.2)):
        spec(GLASS, x, VY0, zz, 1.7, h)
    box3(STONE, x - 1.3, VY0 - 0.25, x + 1.3, VY0 + 0.3, ZV + 11.8, ZV + 12.2)
xa, xb, ya, yb = -41.2, 41.2, VY0 - 1.2, VY1 + 1.2
add_prism(TILE, [TILE.verts.new(P(x, y, ZV + 17.4)) for x, y in ((xa, ya), (xb, ya), (xb, yb), (xa, yb))],
          [TILE.verts.new(P(x, y, ZV + 22.4)) for x, y in ((xa + 9.2, (ya + yb) / 2 - 0.1), (xb - 9.2, (ya + yb) / 2 - 0.1), (xb - 9.2, (ya + yb) / 2 + 0.1), (xa + 9.2, (ya + yb) / 2 + 0.1))])
# the loggia: two storeys of arches standing out from the front's middle, a terrace on top
box3(STONE, -9.0, VY0 - 5.0, 9.0, VY0, ZV - 0.2, ZV + 13.0)
box3(STONE, -9.5, VY0 - 5.5, 9.5, VY0, ZV + 6.2, ZV + 6.9)
box3(STONE, -9.5, VY0 - 5.5, 9.5, VY0, ZV + 12.8, ZV + 13.5)
for x in (-6.0, 0.0, 6.0):
    spec(DARK, x, VY0 - 5.05, ZV + 0.8, 4.2, 5.0, 'round')
    spec(DARK, x, VY0 - 5.05, ZV + 7.5, 4.0, 4.6, 'round')
for x in (-9.0, -3.0, 3.0, 9.0):
    box3(STONE, x - 0.45, VY0 - 5.4, x + 0.45, VY0 - 4.9, ZV + 0.6, ZV + 12.8)
for k in range(10):
    x = -9.0 + 18.0 * (k + 0.5) / 10
    box3(STONE, x - 0.3, VY0 - 5.4, x + 0.3, VY0 - 4.8, ZV + 13.5, ZV + 14.6)
box3(STONE, -9.5, VY0 - 5.5, 9.5, VY0 - 4.7, ZV + 14.6, ZV + 15.0)
DOORS.append(tuple(P(0.0, VY0 - 0.02, ZV + 0.6).to_tuple()) + (2.6 * S, 4.4 * S, (0.0, -1.0), 'round'))

# ------------------------------------------------------------------ cypresses along the terraces' ends, holm oaks, people
for k, (yf, z, top) in enumerate(TERR):
    yb = TERR[k + 1][0] if k + 1 < len(TERR) else 60.0
    for sx in (-1, 1):
        for x in (44.0, 52.0, 60.0):
            y = (yf + yb) / 2 + (2.0 if k % 2 else -2.0)
            if math.hypot(x, y) > RC - 7.0 or (k == 4 and x < 48.0):
                continue
            q = P(sx * x, y, z)
            cypress(f'cyp{k}{sx}{x:.0f}', q.x, q.y, h=rng.uniform(13.0, 16.0) * S, r=1.7 * S, z=q.z)
for sx in (-1, 1):
    for j, (x, y) in enumerate(((44.0, -40.0), (52.0, -36.0), (64.0, -46.0), (40.0, -74.0), (66.0, -64.0))):
        if math.hypot(x, y) > RC - 6.0:
            continue
        q = P(sx * x, y, 0.0)
        tree(f'oak{sx}{j}', q.x, q.y, h=9.0 * S, r=4.2 * S, mat='leafDark')
SC = 1.75 * S / 0.075 * 1.5
PLACES = [((-60.0, 60.0), (-49.5, -46.0), 0.0), ((-3.5, 3.5), (-80.0, -51.0), 0.0), ((-70.0, 70.0), (HY - 6.0, HY - 2.8), 14.0), ((-36.0, 36.0), (38.0, 42.5), 24.0), ((-60.0, 60.0), (-27.0, -22.0), 5.0)]
for k in range(32):
    (x0, x1), (y0, y1), z = rng.choice(PLACES)
    x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
    if math.hypot(x, y) > RC - 4.0 or abs(abs(x) - 27.0) < 3.5 or (z == 24.0 and abs(x) < 10.0):
        continue
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.001)

finish('stone', STONE, M['deStone'], smooth_sides=False)
finish('stucco', STUCCO, M['deStucco'], smooth_sides=False)
finish('tiles', TILE, M['deTile'], smooth_sides=False)
finish('foam', FOAM, M['deFoam'], smooth_sides=False)
glazed('windows', GLASS, M['deStone'], depth=0.35 * S, bars=True)
glazed('doors', DOORS, M['deStone'], glass=M['door'], depth=0.35 * S)
windows('niches', M['shadow'], DARK, depth=0.5 * S)

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('villa-deste')
