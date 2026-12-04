# Château de Chillon in the high-quality look (hq.py), laid out in metres: the castle on its rock in Lake
# Geneva, its landward front to the shore with the three round towers under their tall pointed roofs on
# the curtain wall and its covered wall walk, the gate tower and the covered wooden bridge from the
# shore; the square keep under its steep pyramid roof in the middle; the tall halls along the lake side
# under their steep brown-tiled roofs with the corner turrets and the Duke's tower at the south end; the
# grey rock at the waterline; the shore with its road and plane trees, sailing boats on the lake.
# Run: blender -b --factory-startup -P chillon.py -- chillon-1024.png 1024 chillon.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='grass')
rng = random.Random(1150)
M['cWall'] = material('chillonWall', '#ece4d2', 0.8, vary='#ded5c1', vary_scale=18, bump=0.08, bump_scale=200)
M['cStone'] = masonry('chillonStone', '#bdb29d', '#978d7b', scale=110, rough=0.88, vary='#b0a690')
M['cRoof'] = banded(material('chillonRoof', '#7f3f2a', 0.75, vary='#703825', vary_scale=12, bump=0.12, bump_scale=200), 'Z', 380.0, strength=0.25)
M['cFrame'] = material('chillonFrame', '#a99f8b', 0.8)
M['cRock'] = material('chillonRock', '#8f8a7f', 0.9, vary='#77736a', vary_scale=14, bump=0.6, bump_scale=60)
M['lake'] = material('leman', '#3f86ad', 0.06, vary='#4b94ba', vary_scale=3, bump=0.04, bump_scale=40, coat=0.8)
M['cShadow'] = material('chillonShadow', '#2c2a28', 0.85)
M['road'] = material('chillonRoad', '#6b6a6c', 0.8, vary='#626163', vary_scale=40)
M['sail'] = material('chillonSail', '#f5f2ea', 0.7, sss=0.05)
bpy.data.objects['turf'].data.materials[0] = M['lake']

S = 0.021               # metres to the tile's units
YO = 6.0               # the castle stands this far behind the tile's middle
Z0 = G + 0.004
ROCK = 2.0              # the rock's top above the lake
SHORE = -46.0           # the shore's edge (castle metres)
LAND = 2.6


def P(x, y, z):
    return Vector((x * S, (y + YO) * S, Z0 + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0003):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


BEFORE = set(bpy.data.objects)
WIN, DARK = [], []


def roof(name, x0, x1, y0, y1, z0, rise, along='x', eave=0.7):
    """A steep pitched roof, its eaves overhanging the long sides and its ends flush with the gables,
    which are walled (a triangle of wall in front of the roof's end)."""
    def at(u, v, z):
        return P(u, v, z) if along == 'x' else P(v, u, z)
    u0, u1, v0, v1 = (x0, x1, y0, y1) if along == 'x' else (y0, y1, x0, x1)
    vm = (v0 + v1) / 2
    bm = bmesh.new()
    base = [bm.verts.new(at(u, v, z0)) for u, v in ((u0, v0 - eave), (u1, v0 - eave), (u1, v1 + eave), (u0, v1 + eave))]
    top = [bm.verts.new(at(u, v, z0 + rise)) for u, v in ((u0, vm - 0.05), (u1, vm - 0.05), (u1, vm + 0.05), (u0, vm + 0.05))]
    if along == 'y':
        base, top = base[::-1], top[::-1]
    add_prism(bm, base, top)
    finish(name, bm, M['cRoof'], smooth_sides=False)
    g = bmesh.new()
    for u, out in ((u0, -1), (u1, 1)):
        tri = [(v0 + 0.1, z0), (v1 - 0.1, z0), (vm, z0 + rise - 0.6)]
        front = [g.verts.new(at(u + out * 0.06, v, z)) for v, z in tri]
        back = [g.verts.new(at(u - out * 0.4, v, z)) for v, z in tri]
        add_prism(g, front, back)
    finish(name + 'Gables', g, M['cWall'], smooth_sides=False)


def house(name, x0, x1, y0, y1, h, rise, along='x', hip=False, z0=ROCK - 0.5):
    block(name, M['cWall'], x0, x1, y0, y1, z0, ROCK + h)
    block(name + 'Foot', M['cStone'], x0 - 0.2, x1 + 0.2, y0 - 0.2, y1 + 0.2, z0, ROCK + 2.2, bevel=0)
    if hip:
        c = P((x0 + x1) / 2, (y0 + y1) / 2, ROCK + h - 0.1)
        hip_roof(name + 'Roof', M['cRoof'], c.x, c.y, c.z, (x1 - x0) * S, (y1 - y0) * S, rise * S, over=0.6 * S)
    else:
        roof(name + 'Roof', x0, x1, y0, y1, ROCK + h - 0.1, rise, along)


def facade(x0, x1, y, nrm, floors, step=4.2, w=1.3, h=2.0, shape='rect'):
    """Rows of small windows along a wall facing (0, nrm), one row per height in `floors`."""
    n = max(1, int((x1 - x0) / step))
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n
        for z in floors:
            c = P(x, y + nrm * 0.03, z)
            WIN.append((c.x, c.y, c.z, w * S, h * S, (0, nrm), shape))


def facade_y(x, y0, y1, nrm, floors, step=4.2, w=1.3, h=2.0, shape='rect'):
    n = max(1, int((y1 - y0) / step))
    for k in range(n):
        y = y0 + (y1 - y0) * (k + 0.5) / n
        for z in floors:
            c = P(x + nrm * 0.03, y, z)
            WIN.append((c.x, c.y, c.z, w * S, h * S, (nrm, 0), shape))


def cone(name, x, y, z, r, h):
    lathe(name, M['cRoof'], [(0.0, 0.0), ((r + 0.8) * S, 0.0), ((r + 0.4) * S, 0.8 * S), (0.0, h * S)], P(x, y, z), segs=32, smooth=True)
    cylinder(name + 'Finial', M['iron'], 0.12 * S, 2.2 * S, P(x, y, z + h - 0.4), segs=6)
    lathe(name + 'Knob', M['iron'], [(0.0, 0.0), (0.35 * S, 0.3 * S), (0.0, 0.7 * S)], P(x, y, z + h + 0.7), segs=10, smooth=True)


# ------------------------------------------------------------------ the rock at the waterline
OUT = [(-50.0, -15.0), (-46.0, -23.5), (-34.0, -25.0), (-20.0, -26.0), (-2.0, -26.0), (16.0, -26.0), (30.0, -22.5), (44.0, -19.0), (50.0, -5.0),
       (50.5, 12.0), (49.0, 24.5), (30.0, 25.5), (10.0, 25.0), (-12.0, 25.5), (-32.0, 25.0), (-49.0, 23.0), (-52.0, 8.0)]
bm = bmesh.new()
lo = [bm.verts.new(P(x * 1.06, y * 1.1, -1.2)) for x, y in OUT]
hi = [bm.verts.new(P(x, y, ROCK)) for x, y in OUT]
add_prism(bm, lo, hi)
finish('rock', bm, M['cRock'], smooth_sides=False)
blobs = []
for k in range(len(OUT)):
    (ax, ay), (bx, by) = OUT[k], OUT[(k + 1) % len(OUT)]
    for t in (0.2, 0.55, 0.85):
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        blobs.append((P(x * 1.05, y * 1.08, 0.2), rng.uniform(1.3, 2.2) * S, 0.6))
blob_cloud('rocks', M['cRock'], blobs)
block('courtyard', M['paving'], -33.0, 29.0, -16.5, 8.0, ROCK - 0.3, ROCK + 0.25, bevel=0)

# ------------------------------------------------------------------ the landward front: the curtain with its covered wall walk and three round towers
block('curtain', M['cWall'], -34.0, 30.0, -19.5, -16.5, ROCK - 0.5, ROCK + 12.0)
block('curtainFoot', M['cStone'], -34.0, 30.0, -19.8, -16.2, ROCK - 0.5, ROCK + 3.0, bevel=0)
roof('walkRoof', -34.0, 30.0, -19.5, -16.5, ROCK + 11.9, 2.6, 'x', eave=0.8)
for k in range(14):
    x = -31.5 + 59.0 * k / 13
    c = P(x, -19.53, ROCK + 9.6)
    DARK.append((c.x, c.y, c.z, 0.35 * S, 1.6 * S, (0, -1), 'rect'))
for k, x in enumerate((-22.0, -3.0, 16.0)):
    cylinder(f'tower{k}', M['cWall'], 5.0 * S, (19.0 + 0.5) * S, P(x, -18.8, ROCK - 0.5), segs=40)
    cylinder(f'towerFoot{k}', M['cStone'], 5.3 * S, 3.5 * S, P(x, -18.8, ROCK - 0.5), segs=40)
    cone(f'towerRoof{k}', x, -18.8, ROCK + 18.9, 5.0, 12.5)
    for j, a in enumerate((-2.3, -1.57, -0.84)):
        for z in (6.0, 12.5):
            c = P(x + 5.02 * math.cos(a), -18.8 + 5.02 * math.sin(a), ROCK + z + (j % 2) * 1.5)
            DARK.append((c.x, c.y, c.z, 0.4 * S, 1.8 * S, (math.cos(a), math.sin(a)), 'rect'))
        c = P(x + 5.02 * math.cos(a), -18.8 + 5.02 * math.sin(a), ROCK + 16.2)
        WIN.append((c.x, c.y, c.z, 1.0 * S, 1.6 * S, (math.cos(a), math.sin(a)), 'rect'))

# ------------------------------------------------------------------ the gate tower at the north end, the covered bridge to the shore
house('gateTower', -43.0, -34.0, -21.5, -12.0, 19.0, 9.5, hip=True)
DOOR = P(-38.5, -21.53, ROCK + 2.6)
DARK.append((DOOR.x, DOOR.y, DOOR.z, 3.0 * S, 4.6 * S, (0, -1), 'round'))
facade(-41.5, -35.5, -21.5, -1, (ROCK + 10.0, ROCK + 14.5), step=3.0, w=1.0, h=1.7)
facade_y(-43.0, -20.0, -13.0, -1, (ROCK + 10.0, ROCK + 14.5), step=3.5, w=1.0, h=1.7)
DECK0, DECK1 = LAND + 0.3, ROCK + 2.6
bm = bmesh.new()
sec = [(-2.0, -0.3), (2.0, -0.3), (2.0, 0.0), (-2.0, 0.0)]
add_prism(bm, [bm.verts.new(P(-38.5 + u, SHORE - 0.5, DECK0 + z)) for u, z in sec], [bm.verts.new(P(-38.5 + u, -21.4, DECK1 + z)) for u, z in sec])
finish('bridgeDeck', bm, M['wood'], smooth_sides=False)
posts = []
for k in range(9):
    y = SHORE + 0.5 + (-21.6 - SHORE - 0.5) * k / 8
    z = DECK0 + (DECK1 - DECK0) * (y - SHORE + 0.5) / (-21.4 - SHORE + 0.5)
    for u in (-1.9, 1.9):
        posts.append(cylinder(f'bridgePost{k}{u:.0f}', M['wood'], 0.14 * S, 2.9 * S, P(-38.5 + u, y, z), segs=6))
        if k % 2 == 0:
            cylinder(f'pier{k}{u:.0f}', M['trunk'], 0.25 * S, (z + 1.2) * S, P(-38.5 + u, y, -1.2), segs=8)
for u in (-1.9, 1.9):
    bar(f'rail{u:.0f}', M['wood'], P(-38.5 + u, SHORE - 0.5, DECK0 + 1.0), P(-38.5 + u, -21.6, DECK1 + 1.0), 0.18 * S)
bm = bmesh.new()
base = [bm.verts.new(P(-38.5 + u, y, z)) for u, y, z in ((-2.6, SHORE - 0.5, DECK0 + 2.8), (2.6, SHORE - 0.5, DECK0 + 2.8), (2.6, -21.6, DECK1 + 2.8), (-2.6, -21.6, DECK1 + 2.8))]
ridge = [bm.verts.new(P(-38.5 + u, y, z)) for u, y, z in ((-0.05, SHORE - 0.5, DECK0 + 4.4), (0.05, SHORE - 0.5, DECK0 + 4.4), (0.05, -21.6, DECK1 + 4.4), (-0.05, -21.6, DECK1 + 4.4))]
add_prism(bm, base, ridge)
finish('bridgeRoof', bm, M['cRoof'], smooth_sides=False)

# ------------------------------------------------------------------ the keep in the middle
block('keep', M['cWall'], -3.0, 9.0, -12.0, 0.0, ROCK, ROCK + 31.0)
block('keepFoot', M['cStone'], -3.2, 9.2, -12.2, 0.2, ROCK, ROCK + 3.0, bevel=0)
c = P(3.0, -6.0, ROCK + 30.9)
hip_roof('keepRoof', M['cRoof'], c.x, c.y, c.z, 12.0 * S, 12.0 * S, 12.5 * S, over=0.6 * S)
facade(-1.0, 7.0, -12.0, -1, (ROCK + 17.0, ROCK + 22.5, ROCK + 27.0), step=4.0, w=1.0, h=1.6)
facade_y(9.0, -11.0, -1.0, 1, (ROCK + 17.0, ROCK + 22.5, ROCK + 27.0), step=5.0, w=1.0, h=1.6)
facade_y(-3.0, -11.0, -1.0, -1, (ROCK + 22.5, ROCK + 27.0), step=5.0, w=1.0, h=1.6)

# ------------------------------------------------------------------ the halls along the lake, the north building, the south end
house('northHall', -49.0, -34.0, -12.0, 8.0, 15.0, 8.5, along='y')
HALLS = [(-47.0, -27.0, 15.5, 8.5, False), (-27.0, -6.0, 18.5, 9.5, True), (-6.0, 15.0, 16.5, 8.5, False), (15.0, 33.0, 19.0, 9.5, True)]
for k, (x0, x1, h, rise, hip) in enumerate(HALLS):
    house(f'hall{k}', x0, x1, 8.0, 22.0, h, rise, along='x', hip=hip)
    facade(x0 + 1.0, x1 - 1.0, 8.0, -1, [ROCK + z for z in (6.0, 10.0, 14.0) if z + 2.0 < h], step=3.6)
    facade(x0 + 1.0, x1 - 1.0, 22.0, 1, [ROCK + z for z in (5.0, 9.5, 14.0) if z + 2.0 < h], step=3.6)
house('southWing', 29.0, 44.0, -17.0, 4.0, 14.0, 8.0, along='y')
facade_y(44.0, -16.0, 3.0, 1, (ROCK + 6.5, ROCK + 10.5), step=3.8)
facade(30.0, 43.0, -17.0, -1, (ROCK + 6.5, ROCK + 10.5), step=3.4)
house('dukesTower', 33.0, 46.0, 4.0, 22.0, 24.0, 10.5, hip=True)
facade_y(46.0, 6.0, 20.0, 1, (ROCK + 8.0, ROCK + 13.0, ROCK + 18.0), step=4.0)
facade(34.0, 45.0, 4.0, -1, (ROCK + 18.0,), step=4.0)
facade_y(-49.0, -10.0, 6.0, -1, (ROCK + 6.0, ROCK + 10.5), step=3.8)
# corner turrets on the lake front, corbelled out at the eaves
for k, (x, y, z) in enumerate(((-47.5, 22.5, ROCK + 11.0), (-6.0, 22.6, ROCK + 12.5), (15.0, 22.6, ROCK + 13.0), (-49.5, -12.5, ROCK + 11.0))):
    cylinder(f'turret{k}', M['cWall'], 1.8 * S, 6.0 * S, P(x, y, z), segs=20)
    lathe(f'corbel{k}', M['cStone'], [(0.0, 0.0), (0.6 * S, 0.0), (1.8 * S, 1.6 * S), (0.0, 1.6 * S)], P(x, y, z - 1.6), segs=20)
    cone(f'turretRoof{k}', x, y, z + 5.9, 1.8, 6.0)

glazed('windows', WIN, M['cFrame'], depth=0.3 * S)
windows('openings', M['cShadow'], DARK, depth=0.3 * S)

# ------------------------------------------------------------------ the shore: quay, road, plane trees; boats on the lake
slab('shore', M['grass'], [(-120.0 * S, (SHORE + YO - 0.6) * S), (120.0 * S, (SHORE + YO - 0.6) * S), (120.0 * S, -120.0 * S), (-120.0 * S, -120.0 * S)],
     Z0 - 0.006, Z0 + LAND * S, margin=0.03)
slab('quay', M['cStone'], [(-120.0 * S, (SHORE + YO + 0.4) * S), (120.0 * S, (SHORE + YO + 0.4) * S), (120.0 * S, (SHORE + YO - 1.2) * S), (-120.0 * S, (SHORE + YO - 1.2) * S)],
     Z0 - 0.006, Z0 + (LAND + 0.12) * S, margin=0.034)
slab('road', M['road'], [(-120.0 * S, (SHORE + YO - 9.0) * S), (120.0 * S, (SHORE + YO - 9.0) * S), (120.0 * S, (SHORE + YO - 16.0) * S), (-120.0 * S, (SHORE + YO - 16.0) * S)],
     Z0 + LAND * S - 0.001, Z0 + (LAND + 0.06) * S, margin=0.034)
slab('path', M['gravel'], rect(-38.5 * S, (SHORE + YO - 4.6) * S, 4.4 * S, 8.4 * S), Z0 + LAND * S - 0.001, Z0 + (LAND + 0.07) * S, margin=0.034)
for k in range(12):
    x = -66.0 + 13.0 * k
    for y in (SHORE - 15.0,):
        c = P(x, y, LAND)
        if abs(x + 38.5) < 6.0 or math.hypot(c.x, c.y) + 4.0 * S > PLINTH_R - 0.04:
            continue
        tree(f'plane{k}{y:.0f}', c.x, c.y, h=10.0 * S, r=4.0 * S, mat='leaf', z=c.z)


def boat(name, x, y, heading, sail_h):
    parts = []
    bm = bmesh.new()
    hull = [(-3.0, 0.0), (-2.6, -1.0), (2.0, -1.0), (3.4, 0.0), (2.0, 1.0), (-2.6, 1.0)]
    add_prism(bm, [bm.verts.new(Vector((u * S, v * S * 0.7, -0.4 * S))) for u, v in hull], [bm.verts.new(Vector((u * S, v * S, 0.8 * S))) for u, v in hull])
    parts.append(finish(name + 'Hull', bm, M['white'], smooth_sides=False))
    parts.append(cylinder(name + 'Mast', M['steel'], 0.08 * S, sail_h * S, (0.4 * S, 0, 0.8 * S), segs=6))
    bm = bmesh.new()
    tri = [(0.6, 1.4), (-2.6, 1.4), (0.6, sail_h + 0.6)]
    add_prism(bm, [bm.verts.new(Vector((u * S, -0.04 * S, z * S))) for u, z in tri], [bm.verts.new(Vector((u * S, 0.04 * S, z * S))) for u, z in tri])
    parts.append(finish(name + 'Sail', bm, M['sail'], smooth_sides=False))
    bm = bmesh.new()
    tri = [(0.8, 1.4), (3.2, 1.0), (0.8, sail_h * 0.8)]
    add_prism(bm, [bm.verts.new(Vector((u * S, -0.04 * S, z * S))) for u, z in tri], [bm.verts.new(Vector((u * S, 0.04 * S, z * S))) for u, z in tri])
    parts.append(finish(name + 'Jib', bm, M['sail'], smooth_sides=False))
    for ob in parts:
        ob.matrix_world = Matrix.Translation(P(x, y, 0.0)) @ Matrix.Rotation(heading, 4, 'Z') @ ob.matrix_world


boat('boatA', 58.0, -4.0, math.radians(200), 7.5)
boat('boatB', -58.0, 16.0, math.radians(-20), 6.5)
boat('boatC', 36.0, 42.0, math.radians(160), 7.0)

for k, (x, y, z) in enumerate(((-38.0, -28.0, 4.15), (-39.0, -38.0, 3.55), (-36.0, SHORE - 3.0, LAND + 0.07), (-20.0, SHORE - 6.0, LAND), (-8.0, SHORE - 3.0, LAND),
                               (14.0, SHORE - 5.0, LAND), (30.0, SHORE - 2.5, LAND), (-10.0, -4.0, ROCK + 0.25), (-20.0, 2.0, ROCK + 0.25), (20.0, -6.0, ROCK + 0.25))):
    c = P(x, y, z)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white')[k % 5], z=c.z, scale=1.3)

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('chillon')
