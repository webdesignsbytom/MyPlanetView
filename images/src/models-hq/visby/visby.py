# Visby in the high-quality look (hq.py), laid out in metres with north up and the Baltic to the west:
# the Hanseatic town on Gotland climbing from its quay up the slope to the klint, the limestone cliff
# through the town, and the plateau above it; the ring wall along the plateau from one edge of the base
# to the other, crenellated, its tall towers open at the back with their timber floors, some under
# steep red roofs, the little saddle towers hung on the wall between them, and the east gate's tower
# with the street through it; St Mary's Cathedral at the klint's foot, its white walls and buttresses,
# the west tower's black baroque spire and the two black spires at the east end; the roofless ruins of
# St Nicolai with its rose windows in the west gable and of St Karin on the Stora Torget, its pillars
# standing; stone houses with stepped gables and plastered ones in pale colours under red tiles, the
# lanes between them, a few gardens' trees, boats by the quay, and people. The ground is drawn lower
# than the real one, and the cathedral, ruins and wall nearer together. The base's rim is cut through
# the limestone where the plateau meets it.
# Run: blender -b --factory-startup -P visby.py -- visby-1024.png 1024 visby.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import TURF

setup()
rng = random.Random(1361)
S = 0.0125              # metres to the tile's units
TURN = 13.0             # seen from the south-west, over the sea and up the town to the wall
RC = PLINTH_R * 0.995 / S
PS = 1.7 * S / 0.077    # a person's scale
WX = 72.0               # the ring wall's line, along the plateau

M['lime'] = cavity(material('visbyLime', '#d6d0bf', 0.85, vary='#c8c1ae', vary_scale=16, bump=0.3, bump_scale=140), 0.02, 0.45)
M['limeDark'] = cavity(material('visbyLimeDark', '#bdb5a2', 0.9, vary='#ada592', vary_scale=16, bump=0.35, bump_scale=140), 0.02, 0.45)
M['church'] = cavity(material('mariaPlaster', '#e8e4da', 0.7, vary='#dcd7cb', vary_scale=20, bump=0.1, bump_scale=160), 0.02, 0.45)
M['black'] = cavity(banded(material('tarShingle', '#2a2b2e', 0.6, vary='#35363b', vary_scale=14), 'Z', 0.314 / (0.4 * S), strength=0.3), 0.02, 0.6)
M['tiles'] = banded(material('visbyTiles', '#b4553a', 0.7, vary='#c4664a', vary_scale=24, bump=0.1, bump_scale=200), 'Z', 0.314 / (0.35 * S), strength=0.45)
M['strata'] = banded(material('gotlandStrata', '#c9c0aa', 0.9, vary='#b8ae96', vary_scale=10, bump=0.4, bump_scale=100), 'Z', 0.314 / (1.2 * S), strength=0.5)
M['cliff'] = material('klintRock', '#b3aa95', 0.9, vary='#9f967f', vary_scale=14, bump=0.5, bump_scale=90)
M['baltic'] = material('baltic', '#2b6a88', 0.06, vary='#367a98', vary_scale=3, coat=0.7, bump=0.12, bump_scale=40)
M['cobbles'] = material('visbyCobbles', '#a59c8c', 0.85, vary='#968d7e', vary_scale=40, bump=0.3, bump_scale=500)
M['quay'] = ashlar('visbyQuay', '#b9b1a0', '#a39b8a', '#c4bcab', 1.4, 0.7, S, rough=0.85)
M['beam'] = material('towerTimber', '#6b4e35', 0.8)
M['frame'] = material('visbyFrame', '#f4f0e6', 0.5)
M['glass'] = material('visbyGlass', '#2c3540', 0.22, vary='#38434f', vary_scale=30)
M['dark'] = material('visbyOpening', '#211f1c', 0.85)
M['hull'] = material('boatHull', '#f2efe8', 0.5)
HOUSE_COLOURS = ['#efe7d6', '#ead9b4', '#ecc995', '#e3cdb0', '#f3eee4', '#e6bd92', '#d8d1c0']
HOUSE_MATS = [cavity(material(f'visbyHouse{k}', c, 0.8, vary=c, vary_scale=30, bump=0.06, bump_scale=300), 0.02, 0.5) for k, c in enumerate(HOUSE_COLOURS)]
HOUSE_MATS.append(M['lime'])
STONE_HOUSE = len(HOUSE_MATS) - 1


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the ground: the sea, the quay, the slope, the klint, the plateau
def shore(y):
    return -86.0 + 5.0 * math.sin(y / 30.0)


CATHEDRAL = (-36.0, 40.0, 22.0, 60.0, 8.5)     # the precincts levelled: (x0, x1, y0, y1, height)
NICOLAI = (-66.0, -14.0, 68.0, 99.0, 3.8)
TORGET = (-54.0, -2.0, -50.0, -2.0, 5.3)
FLAT = [CATHEDRAL, NICOLAI, TORGET]


def slope(x, y):
    d = x - shore(y)
    if d < 0:
        return -3.0 * smooth(-d / 6.0)
    return (1.4 * smooth(d / 3.0) + 9.0 * smooth((x + 76.0) / 108.0) + 10.0 * smooth((x - 34.0) / 9.0)
            - 2.4 * smooth(1.0 - abs(x - 88.0) / 5.0))                       # the moat outside the wall


def ground(x, y):
    h = slope(x, y)
    for x0, x1, y0, y1, level in FLAT:
        out = max(x0 - x, x - x1, y0 - y, y - y1)
        h += (level - h) * smooth(1.0 - out / 6.0)
    return h


def in_rect(x, y, r, m=0.0):
    return r[0] - m < x < r[1] + m and r[2] - m < y < r[3] + m


STREETS = [(-200.0, 200.0, -12.5, -7.5), (-74.0, -69.0, -200.0, 200.0), (-10.0, -5.0, -200.0, 22.0), (-69.0, 30.0, -66.0, -61.0), (-14.0, 46.0, 62.0, 66.0)]


def pick(z, nz, x, y):
    X, Y = x / S, y / S
    d = X - shore(Y)
    if d < 6.0:
        return 3
    if nz < 0.62:
        return 1
    if any(in_rect(X, Y, r) for r in STREETS + [TORGET[:4]]):
        return 2
    return 0


land = terrain('ground', lambda x, y: ground(x / S, y / S) * S + 0.0006, [M['lawn'], M['cliff'], M['cobbles'], M['quay']], pick, rings=300, segs=1200)
sea = slab('sea', M['baltic'], [(x * S, y * S) for x, y in [(shore(yy) + 1.0, yy) for yy in range(-150, 151, 5)] + [(-150.0, 150.0), (-150.0, -150.0)]], G - 0.002, G + 0.25 * S, margin=0.006)
# the turf again, the sea's colour where the sea meets the rim
bpy.data.objects.remove(bpy.data.objects['turf'], do_unlink=True)
turf = lathe('turf', M['lawn'], [(PLINTH_R, 0), (PLINTH_R, TURF - 0.012), (PLINTH_R - 0.003, TURF - 0.005), (PLINTH_R - 0.01, TURF - 0.001), (0.0, TURF)], (0, 0, G - TURF), segs=720)
turf.data.materials.append(M['baltic'])
for poly in turf.data.polygons:
    c = sum((turf.data.vertices[i].co for i in poly.vertices), Vector()) / len(poly.vertices)
    poly.material_index = 1 if c.x / S < shore(c.y / S) else 0
# the cut down the base's rim where the land stands above it, through Gotland's limestone
RIM = PLINTH_R * 0.995
bm = bmesh.new()
ring = []
for k in range(721):
    a = 2 * math.pi * k / 720
    x, y = RIM * math.cos(a), RIM * math.sin(a)
    ring.append((x, y, max(0.0, ground(x / S, y / S) * S + 0.0006)))
for (x0, y0, h0), (x1, y1, h1) in zip(ring, ring[1:]):
    if h0 > 0.001 or h1 > 0.001:
        bm.faces.new((bm.verts.new((x0, y0, G)), bm.verts.new((x1, y1, G)), bm.verts.new((x1, y1, G + h1)), bm.verts.new((x0, y0, G + h0))))
rim_cut = finish('rimCut', bm, M['strata'], smooth_sides=False)

BEFORE = set(bpy.data.objects)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def spec(x, y, z, w, h, normal, shape='rect'):
    q = P(x, y, z)
    return (q.x, q.y, q.z, w * S, h * S, normal, shape)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def corners(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def solid(name, mat, pts, z0, z1):
    bm = bmesh.new()
    prism(bm, pts, z0, z1)
    return finish(name, bm, mat, smooth_sides=False)


def gable(bm, x0, x1, y0, y1, z, rise, along):
    """A pitched roof (or a gable wall) over x0..x1, y0..y1 from height z, its ridge `rise` above, along x or y."""
    if along == 'x':
        tri = [(y0, z), (y1, z), ((y0 + y1) / 2, z + rise)]
        add_prism(bm, [bm.verts.new(P(x0, v, zz)) for v, zz in tri], [bm.verts.new(P(x1, v, zz)) for v, zz in tri])
    else:
        tri = [(x0, z), (x1, z), ((x0 + x1) / 2, z + rise)]
        add_prism(bm, [bm.verts.new(P(u, y0, zz)) for u, zz in tri], [bm.verts.new(P(u, y1, zz)) for u, zz in tri])


LIME, LIMED, CHURCH, BLACK, TILES, BEAMS = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
WIN, GOTHIC, DARK = [], [], []

# ------------------------------------------------------------------ St Mary's Cathedral at the klint's foot
ZC = CATHEDRAL[4]
prism(CHURCH, corners(-18.0, 22.0, 30.0, 52.0), ZC - 1.0, ZC + 15.0)                          # the hall church
gable(BLACK, -18.5, 22.5, 29.4, 52.6, ZC + 15.0, 12.0, 'x')
for y, ny in ((30.0, -1), (52.0, 1)):
    for k in range(7):
        x = -18.0 + 40.0 * k / 6
        prism(CHURCH, corners(x - 0.8, x + 0.8, min(y, y + 1.6 * ny), max(y, y + 1.6 * ny)), ZC - 1.0, ZC + 13.0)    # buttresses
        if k < 6:
            GOTHIC.append(spec(x + 40.0 / 12, y, ZC + 3.0, 2.6, 9.0, (0, ny), 'pointed'))
DARK.append(spec(2.0, 30.0, ZC, 2.4, 4.4, (0, -1), 'pointed'))                                    # the south door
# the west tower and its black baroque spire
prism(CHURCH, corners(-29.0, -18.0, 35.0, 47.0), ZC - 1.0, ZC + 33.0)
for x, y, n in ((-29.0, 41.0, (-1, 0)), (-23.5, 35.0, (0, -1)), (-23.5, 47.0, (0, 1))):
    DARK.append(spec(x, y, ZC + 26.0, 1.6, 4.4, n, 'round'))
    GOTHIC.append(spec(x, y, ZC + 10.0, 1.8, 6.0, n, 'pointed'))
DARK.append(spec(-29.0, 41.0, ZC, 2.6, 5.0, (-1, 0), 'pointed'))                                  # the west door
lathe('westSpire', M['black'], [(r * S, z * S) for r, z in ((7.4, 0.0), (7.6, 1.2), (6.2, 3.6), (3.6, 6.4), (1.8, 8.2), (1.6, 9.0))], P(-23.5, 41.0, ZC + 33.0), segs=8)
cylinder('westLantern', M['black'], 1.5 * S, 3.0 * S, P(-23.5, 41.0, ZC + 42.0), segs=8)
lathe('westCap', M['black'], [(r * S, z * S) for r, z in ((2.0, 0.0), (1.9, 0.8), (1.0, 2.0), (0.35, 3.0), (0.12, 9.0))], P(-23.5, 41.0, ZC + 45.0), segs=8)
for k in range(8):
    a = math.pi / 8 + k * math.pi / 4
    DARK.append(spec(-23.5 + 1.45 * math.cos(a), 41.0 + 1.45 * math.sin(a), ZC + 42.5, 0.6, 1.8, (math.cos(a), math.sin(a)), 'round'))
# the chancel, its apse, and the two east towers with their black spires
prism(CHURCH, corners(22.0, 33.0, 34.0, 48.0), ZC - 1.0, ZC + 13.0)
gable(BLACK, 22.0, 33.5, 33.5, 48.5, ZC + 13.0, 8.0, 'x')
APSE = [(33.0, 34.0), (36.5, 36.5), (37.5, 41.0), (36.5, 45.5), (33.0, 48.0)]
prism(CHURCH, APSE, ZC - 1.0, ZC + 12.0)
cylinder('apseRoof', M['black'], 7.2 * S, 5.0 * S, (0, 0, 0), segs=12, r2=0.4 * S, matrix=Matrix.Translation(P(33.0, 41.0, ZC + 12.0)) @ Matrix.Diagonal((0.62, 1.0, 1.0, 1)))
for y0, y1 in ((26.5, 32.5), (49.5, 55.5)):
    prism(CHURCH, corners(22.0, 28.0, y0, y1), ZC - 1.0, ZC + 24.0)
    cx, cy = 25.0, (y0 + y1) / 2
    for x, y, n in ((28.0, cy, (1, 0)), (25.0, y0, (0, -1)), (25.0, y1, (0, 1))):
        DARK.append(spec(x, y, ZC + 19.0, 1.0, 3.0, n, 'round'))
    lathe(f'eastSpire{y0}', M['black'], [(r * S, z * S) for r, z in ((4.2, 0.0), (4.2, 0.8), (3.2, 2.6), (1.6, 4.6), (1.0, 5.6), (1.2, 6.4), (0.9, 7.4), (0.12, 15.0))], P(cx, cy, ZC + 24.0), segs=8)
for x, y, n in ((37.5, 41.0, (1, 0)), (36.5, 36.5, (0.6, -0.8)), (36.5, 45.5, (0.6, 0.8))):
    GOTHIC.append(spec(x, y, ZC + 2.5, 1.8, 7.0, n, 'pointed'))

# ------------------------------------------------------------------ the ruins of St Nicolai and St Karin, roofless
ZN = NICOLAI[4]
for x0, x1, y0, y1 in ((-58.0, -56.7, 74.0, 94.0), (-31.3, -30.0, 74.0, 94.0), (-58.0, -30.0, 74.0, 75.3), (-58.0, -30.0, 92.7, 94.0)):
    prism(LIME, corners(x0, x1, y0, y1), ZN - 1.0, ZN + 13.0)
for x0, x1, y0, y1 in ((-30.0, -20.0, 78.0, 79.2), (-30.0, -20.0, 88.8, 90.0), (-21.2, -20.0, 78.0, 90.0)):
    prism(LIME, corners(x0, x1, y0, y1), ZN - 1.0, ZN + 11.0)
gable(LIME, -58.0, -56.7, 74.0, 94.0, ZN + 13.0, 13.0, 'x')                                       # the west gable
for y, n in ((74.0, (0, -1)), (94.0, (0, 1))):
    for k in range(5):
        DARK.append(spec(-53.0 + 5.2 * k, y, ZN + 2.5, 2.0, 8.0, n, 'pointed'))
DARK.append(spec(-58.0, 84.0, ZN, 3.0, 6.0, (-1, 0), 'pointed'))
for z, r in ((ZN + 15.2, 3.1), (ZN + 21.2, 1.8)):                                                 # the rose windows
    rot = Matrix.Translation(P(-58.5, 84.0, z)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')
    cylinder(f'rose{z}', M['dark'], r * S, 0.6 * S, (0, 0, 0), segs=32, matrix=rot)
    annulus(f'roseRing{z}', M['limeDark'], (r + 0.4) * S, r * S, 0.0, 0.9 * S, segs=32, matrix=rot)
    for k in range(8):
        a = k * math.pi / 4
        box_m(f'roseBar{z}{k}', M['limeDark'], Matrix.Translation(P(-58.7, 84.0 + 0.5 * r * math.cos(a), z + 0.5 * r * math.sin(a))) @ Matrix.Rotation(a, 4, 'X'), (0.4 * S, r * S, 0.22 * S))
    cylinder(f'roseHub{z}', M['limeDark'], 0.45 * r * S, 0.8 * S, (0, 0, 0), segs=16, matrix=rot)
ZK = TORGET[4]
for x0, x1, y0, y1 in ((-44.0, -42.8, -40.0, -24.0), (-19.2, -18.0, -40.0, -24.0), (-44.0, -18.0, -40.0, -38.8), (-44.0, -18.0, -25.2, -24.0)):
    prism(LIME, corners(x0, x1, y0, y1), ZK - 1.0, ZK + 12.0)
gable(LIME, -44.0, -42.8, -40.0, -24.0, ZK + 12.0, 10.0, 'x')
gable(LIME, -19.2, -18.0, -40.0, -24.0, ZK + 12.0, 10.0, 'x')
for y, n in ((-40.0, (0, -1)), (-24.0, (0, 1))):
    for k in range(4):
        DARK.append(spec(-38.5 + 5.8 * k, y, ZK + 2.5, 2.4, 7.5, n, 'pointed'))
for x, n in ((-44.0, (-1, 0)), (-18.0, (1, 0))):
    DARK.append(spec(x, -32.0, ZK + 3.0, 3.0, 9.0, n, 'pointed'))
for x in (-37.0, -31.0, -25.0):
    for y in (-35.5, -28.5):
        cylinder(f'karinPillar{x}{y}', M['lime'], 0.7 * S, 11.0 * S, P(x, y, ZK - 0.5), segs=8)

# ------------------------------------------------------------------ the ring wall along the plateau, its towers and saddle towers
TOWERS = [-84.0, -56.0, -30.0, 22.0, 50.0, 78.0]
GATE_Y = -10.0
y = -RC
while y < RC:
    clear = all(abs(y + 1.5 - ty) > 4.0 for ty in TOWERS + [GATE_Y])       # the towers stand open to the town, the wall stopping at their flanks
    if clear and all(math.hypot(x, yy) < RC - 0.3 for x in (WX - 0.9, WX + 0.9) for yy in (y, y + 3.0)):
        g = ground(WX, y + 1.5)
        prism(LIME, corners(WX - 0.9, WX + 0.9, y, y + 3.0), g - 1.5, g + 9.0)
        for j in range(2):
            prism(LIME, corners(WX + 0.1, WX + 0.9, y + 0.25 + 1.5 * j, y + 1.15 + 1.5 * j), g + 9.0, g + 10.3)
    y += 3.0
for k, ty in enumerate(TOWERS):
    g = ground(WX + 2.0, ty)
    top = g + rng.uniform(19.0, 23.0)
    prism(LIME, corners(WX + 5.6, WX + 6.8, ty - 3.6, ty + 3.6), g - 1.5, top)                   # its outer face
    for s in (-1, 1):
        prism(LIME, corners(WX - 0.9, WX + 6.8, min(s * 2.4, s * 3.6) + ty, max(s * 2.4, s * 3.6) + ty), g - 1.5, top)   # its flanks
        for z in (g + 6.0, g + 12.0, g + 17.0):
            DARK.append(spec(WX + 3.0, ty + s * 3.6, z, 0.35, 1.6, (0, s)))
    for z in (g + 6.0, g + 12.0, g + 17.0):
        DARK.append(spec(WX + 6.8, ty, z, 0.35, 1.6, (1, 0)))
        prism(BEAMS, corners(WX - 0.9, WX + 5.6, ty - 2.4, ty + 2.4), z - 0.6, z - 0.3)              # its timber floors, open to the town
    prism(LIME, corners(WX - 0.9, WX + 6.8, ty - 3.6, ty + 3.6), top - 3.0, top)
    if k % 2:
        pyramid(f'towerRoof{k}', M['tiles'], (WX + 2.95) * S, ty * S, G + top * S, 8.6 * S, 9.5 * S)
    else:
        for j in range(4):
            for s in (-1, 1):
                prism(LIME, corners(WX - 0.4 + 1.9 * j, WX + 0.6 + 1.9 * j, ty + s * 3.6 - 0.5, ty + s * 3.6 + 0.5), top, top + 1.3)
# the little saddle towers hung on the wall between, on their corbels
for ty in (-70.0, -43.0, 6.0, 36.0, 64.0, 92.0):
    if math.hypot(WX + 3.5, ty + 2.5 * (1 if ty > 0 else -1)) < RC - 1.0:
        g = ground(WX, ty)
        prism(LIME, corners(WX + 0.9, WX + 3.2, ty - 2.2, ty + 2.2), g + 6.5, g + 12.0)
        for j in (-1.4, 0.0, 1.4):
            prism(LIMED, corners(WX + 0.9, WX + 3.0, ty + j - 0.35, ty + j + 0.35), g + 5.6, g + 6.5)
        gable(TILES, WX - 0.2, WX + 3.5, ty - 2.5, ty + 2.5, g + 12.0, 3.6, 'x')
        DARK.append(spec(WX + 3.2, ty, g + 8.4, 0.5, 1.5, (1, 0)))
# the east gate's tower, the street through it under its arch
g = ground(WX + 2.0, GATE_Y)
prism(LIME, corners(WX - 1.5, WX + 7.5, GATE_Y - 5.5, GATE_Y - 2.6), g - 1.5, g + 24.0)
prism(LIME, corners(WX - 1.5, WX + 7.5, GATE_Y + 2.6, GATE_Y + 5.5), g - 1.5, g + 24.0)
prism(LIME, corners(WX - 1.5, WX + 7.5, GATE_Y - 2.6, GATE_Y + 2.6), g + 7.2, g + 24.0)
arcade_path('gateArch', M['lime'], [((WX + 7.5) * S, (GATE_Y - 2.6) * S), ((WX + 7.5) * S, (GATE_Y + 2.6) * S)], 9.0 * S, G + (g + 4.6) * S, 2.6 * S, 2.6 * S)
for j in range(5):
    for s in (-1, 1):
        prism(LIME, corners(WX - 1.5 + 2.1 * j, WX - 0.5 + 2.1 * j, GATE_Y + s * 5.5 - 0.5, GATE_Y + s * 5.5 + 0.5), g + 24.0, g + 25.4)
for z in (g + 12.0, g + 18.0):
    DARK.append(spec(WX + 7.5, GATE_Y, z, 0.5, 2.0, (1, 0)))
    DARK.append(spec(WX - 1.5, GATE_Y, z, 0.8, 2.0, (-1, 0), 'round'))

# ------------------------------------------------------------------ the town's houses: stepped stone gables and plastered fronts under red tiles
HB = [bmesh.new() for _ in HOUSE_MATS]


def house(x, y, w, d, storeys, rot, k, stepped):
    """A house w wide and d deep about (x, y), its gables to the front and back (along v)."""
    ca, sa = math.cos(rot), math.sin(rot)

    def at(u, v):
        return x + u * ca - v * sa, y + u * sa + v * ca

    gs = [ground(*at(u, v)) for u in (-w / 2, w / 2) for v in (-d / 2, d / 2)]
    z0, zt = min(gs) - 0.6, max(gs) + 3.0 * storeys + 0.4
    prism(HB[k], [at(u, v) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))], z0, zt)
    rise = w * 0.55
    tri = [(-w / 2 - 0.3, zt), (w / 2 + 0.3, zt), (0.0, zt + rise)]
    add_prism(TILES, [TILES.verts.new(P(*at(u, -d / 2 - 0.3), z)) for u, z in tri], [TILES.verts.new(P(*at(u, d / 2 + 0.3), z)) for u, z in tri])
    for sv in (-1, 1):
        n = (-sa * sv, ca * sv)
        if stepped:
            for j in range(5):
                hw = w / 2 * (1.0 - j / 5)
                prism(HB[k], [at(u, v) for u, v in ((-hw, sv * d / 2 - 0.35), (hw, sv * d / 2 - 0.35), (hw, sv * d / 2 + 0.35), (-hw, sv * d / 2 + 0.35))], zt + rise * j / 5 - 0.2, zt + rise * (j + 1) / 5 + 0.5)
        cols = max(1, int(w / 2.6))
        for c in range(cols):
            q = at(-w / 2 + w * (c + 0.5) / cols, sv * d / 2)
            for s in range(storeys):
                WIN.append(spec(q[0], q[1], max(gs) + 0.9 + 3.0 * s, 1.0, 1.6, n))
        q = at(0.0, sv * (d / 2 + (0.35 if stepped else 0.3)))       # the attic's window, in the stepped gable or under the eaves' overhang
        WIN.append(spec(q[0], q[1], zt + rise * 0.25, 0.9, 1.4, n))
    for su in (-1, 1):
        n = (ca * su, sa * su)
        cols = max(1, int(d / 3.0))
        for c in range(cols):
            q = at(su * w / 2, -d / 2 + d * (c + 0.5) / cols)
            for s in range(storeys):
                WIN.append(spec(q[0], q[1], max(gs) + 0.9 + 3.0 * s, 1.0, 1.6, n))


KEEP_OUT = STREETS + [(-33.0, 40.0, 24.0, 58.0), NICOLAI[:4], TORGET[:4], (30.0, 47.0, -200.0, 200.0), (WX - 8.0, 200.0, -200.0, 200.0)]


def fits(x, y, w, d):
    for u in (-w / 2, 0.0, w / 2):
        for v in (-d / 2, 0.0, d / 2):
            if math.hypot(x + u, y + v) > RC - 2.0 or x + u - shore(y + v) < 8.0:
                return False
            if any(in_rect(x + u, y + v, r, 0.5) for r in KEEP_OUT):
                return False
    return True


for gx in range(-90, 80, 10):
    for gy in range(-130, 131, 9):
        for w, d in ((8.5, 9.0), (7.0, 7.5), (6.0, 6.5)):
            x, y = gx + rng.uniform(-0.8, 0.8), gy + rng.uniform(-0.6, 0.6)
            if fits(x, y, w, d):
                stepped = rng.random() < 0.3
                house(x, y, w, d, rng.choice((2, 2, 3)), math.radians(rng.choice((0.0, 90.0)) + rng.uniform(-3.0, 3.0)),
                      STONE_HOUSE if stepped else rng.randrange(len(HOUSE_MATS) - 1), stepped)
                break
for k, bm in enumerate(HB):
    finish(f'houses{k}', bm, HOUSE_MATS[k], smooth_sides=False)

# ------------------------------------------------------------------ everything gathered by material, the windows
finish('limestone', LIME, M['lime'], smooth_sides=False)
finish('limestoneDark', LIMED, M['limeDark'], smooth_sides=False)
finish('cathedral', CHURCH, M['church'], smooth_sides=False)
finish('blackRoofs', BLACK, M['black'], smooth_sides=False)
finish('tileRoofs', TILES, M['tiles'], smooth_sides=False)
finish('towerFloors', BEAMS, M['beam'], smooth_sides=False)
glazed('windows', WIN, M['frame'], glass=M['glass'], depth=0.25 * S)
glazed('gothicWindows', GOTHIC, M['limeDark'], glass=M['glass'], depth=0.3 * S, bars=False)
windows('openings', M['dark'], DARK, depth=0.6 * S)

# ------------------------------------------------------------------ trees in the gardens, boats by the quay, people
for k, (x, y) in enumerate(((-62.0, -24.0), (-48.0, 40.0), (-70.0, 60.0), (52.0, -60.0), (56.0, 90.0), (-60.0, -92.0), (14.0, -40.0), (96.0, -40.0), (100.0, 30.0), (92.0, 62.0))):
    if math.hypot(x, y) < RC - 6.0:
        tree(f'tree{k}', x * S, y * S, 9.0 * S, 3.6 * S, mat=('leaf', 'leafDark')[k % 2], z=P(x, y, ground(x, y)).z)
for k, y in enumerate((-40.0, 10.0, 46.0)):
    x = shore(y) - 9.0
    lathe(f'boat{k}', M['hull'], [(r * S, z * S) for r, z in ((0.0, 0.0), (1.2, 0.3), (1.5, 1.1), (1.5, 1.3))], P(x, y, -0.1), segs=24, sx=1.0, sy=3.4)
    cylinder(f'mast{k}', M['beam'], 0.1 * S, 9.0 * S, P(x, y, 1.0), segs=8)
SHIRTS = ('red', 'blue', 'yellow', 'white', 'green')
for k, (x, y) in enumerate(((-40.0, -14.0), (-30.0, -8.0), (-22.0, -16.0), (-14.0, -10.0), (-46.0, -18.0), (-78.0, -30.0), (-79.0, 4.0), (-76.0, 30.0),
                            (-30.0, 26.0), (-6.0, 24.0), (-62.0, 70.0), (60.0, -10.0), (40.0, -9.0), (-8.0, -50.0))):
    person(f'p{k}', x * S, y * S, rng.random() * 6.28, SHIRTS[k % 5], scale=PS, z=P(x, y, ground(x, y)).z + 0.0006)

R = Matrix.Rotation(math.radians(TURN), 4, 'Z')
for ob in [land, turf, rim_cut, sea] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('visby')
