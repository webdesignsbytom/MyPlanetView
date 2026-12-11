# Urnes Stave Church in the high-quality look (hq.py), laid out in metres: the medieval wooden church on
# its terrace high above the Lustrafjord, its tarred dark walls of upright staves, the low skirt roof
# round the nave and the steep nave roof over it, the lower chancel to the east, all shingled, the little
# ridge turret with its louvres and its spire, tiny round windows and the west door; the churchyard's
# dry-stone wall round it with its gate, headstones and iron crosses in the grass, birches, the slope
# rising behind with its pines, the path up from the shore, the fjord below, and visitors.
# Run: blender -b --factory-startup -P urnes-stave-church.py -- urnes-stave-church-1024.png 1024 urnes-stave-church.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1130)
S = 0.05                # metres to the tile's units
CY0 = -4.0              # the plan's middle
RC = (PLINTH_R - 0.04) / S

M['usWall'] = banded(material('usWall', '#4a3326', 0.75, vary='#3d2a1f', vary_scale=20), 'X', 1.0 / (0.32 * S), strength=0.45)
M['usWallY'] = banded(material('usWallY', '#4a3326', 0.75, vary='#3d2a1f', vary_scale=20), 'Y', 1.0 / (0.32 * S), strength=0.45)
M['usShingle'] = cavity(ashlar('usShingle', '#3e2c21', '#22170f', '#4a3527', 0.32, 0.28, S, rough=0.8), 0.02, 0.5)
M['usTrim'] = material('usTrim', '#2c1f17', 0.7)
M['usStone'] = cavity(masonry('usStone', '#9a968b', '#6d6a62', scale=1.0 / (0.45 * S), rough=0.9, vary='#8b887d'), 0.02, 0.5)
M['usGrass'] = material('usGrass', '#6e9d45', 0.9, vary='#5f8f3c', vary_scale=10, bump=0.3, bump_scale=300)
M['usPath'] = material('usPath', '#b7a98b', 0.9, vary='#a89a7c', vary_scale=40, bump=0.3, bump_scale=400)
M['usRock'] = material('usRock', '#7d7b74', 0.9, vary='#6b6963', vary_scale=18, bump=0.6, bump_scale=120)
M['usBirch'] = material('usBirch', '#7fae4a', 0.85, vary='#8fbb56', vary_scale=14, bump=0.4, bump_scale=90)
M['usBark'] = material('usBark', '#e8e4dc', 0.7, vary='#b9b4aa', vary_scale=60)
M['usHead'] = material('usHead', '#a7a49c', 0.85, vary='#97948c', vary_scale=40)
M['usIron'] = material('usIron', '#2a2a2c', 0.5, metallic=0.5)
bpy.data.objects['turf'].data.materials[0] = M['water']


def P(x, y, z):
    return Vector((x * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x, y - CY0)


ZC = 3.2                 # the churchyard's terrace over the fjord
SEA = 0.6


def hm(x, y):
    d = math.hypot(x / 1.15, y - 1.0)
    terrace = 1.0 - sst(14.0, 17.0, d)
    behind = sst(6.0, 24.0, y) * 4.5 * (1.0 - terrace)
    front = ZC * sst(-21.5, -15.5, y + 0.06 * x)
    base = front * (1.0 - terrace) + ZC * terrace + behind
    return base + 0.35 * math.sin(x * 0.21 + 0.4) * math.sin(y * 0.17) * (1.0 - terrace) * sst(-15.0, -10.0, y)


def H(xt, yt):
    rim = sst(0.0, 0.2, 1.48 - math.hypot(xt, yt))
    return hm(xt / S, yt / S + CY0) * S * rim


PATH = [(19.0, -22.5), (15.5, -17.0), (11.5, -12.5), (9.6, -9.6)]


def near_path(x, y):
    best = 99.0
    for (ax, ay), (bx, by) in zip(PATH, PATH[1:]):
        d = Vector((bx - ax, by - ay))
        t = max(0.0, min(1.0, Vector((x - ax, y - ay)).dot(d) / d.length_squared))
        best = min(best, (Vector((x, y)) - Vector((ax + d.x * t, ay + d.y * t))).length)
    return best


def pick(z, nz, x, y):
    mx, my = x / S, y / S + CY0
    if z < SEA * 0.6 * S:
        return 3              # under the fjord: water, so no rock shows at the rim
    if z < (SEA + 0.8) * S or nz < 0.5:
        return 2
    if near_path(mx, my) < 1.0:
        return 1
    return 0


BEFORE = set(bpy.data.objects)
land = terrain('slope', H, [M['usGrass'], M['usPath'], M['usRock'], M['water']], pick, rings=140, segs=320)
slab('fjord', M['water'], [(math.cos(a) * 2.0, math.sin(a) * 2.0) for a in [2 * math.pi * k / 64 for k in range(64)]], G - 0.002, G + SEA * S, margin=0.012)   # out to the rim
# rocks along the shore
ROCKS = []
for k in range(160):
    x = rng.uniform(-30.0, 30.0)
    y = -21.0 - 0.06 * x + rng.uniform(-1.2, 2.0)
    if rad(x, y) > RC - 1.2:
        continue
    ROCKS.append((P(x, y, max(SEA - 0.3, hm(x, y) - 0.2)), rng.uniform(0.4, 1.1) * S, rng.uniform(0.4, 0.7)))
blob_cloud('shoreRocks', M['usRock'], ROCKS, subdivisions=1)

# ------------------------------------------------------------------ the church: nave, its skirt, chancel, turret
Z0 = ZC
CHURCH = []
CH0 = set(bpy.data.objects)          # what's here before the church, which is drawn 15% over its size


def wbox(name, mat, x0, x1, y0, y1, z0, z1):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=0.0003)


box('sill', M['usStone'], P(-0.2, 0.0, Z0 + 0.1), (14.6 * S, 8.8 * S, 0.6 * S), bevel=0.0004)
# the aisle walls round the nave (the skirt), with their lean-to roof
AX0, AX1, AY = -6.4, 2.4, 3.9
wbox('aisleS', M['usWall'], AX0, AX1, -AY, -AY + 0.3, Z0, Z0 + 3.0)
wbox('aisleN', M['usWall'], AX0, AX1, AY - 0.3, AY, Z0, Z0 + 3.0)
wbox('aisleW', M['usWallY'], AX0, AX0 + 0.3, -AY, AY, Z0, Z0 + 3.0)
wbox('aisleE', M['usWallY'], AX1 - 0.3, AX1, -AY, AY, Z0, Z0 + 3.0)
# the upper nave walls rising inside the skirt
NX0, NX1, NY = -4.6, 0.8, 2.5
wbox('naveS', M['usWall'], NX0, NX1, -NY, -NY + 0.3, Z0, Z0 + 7.4)
wbox('naveN', M['usWall'], NX0, NX1, NY - 0.3, NY, Z0, Z0 + 7.4)
wbox('naveW', M['usWallY'], NX0, NX0 + 0.3, -NY, NY, Z0, Z0 + 7.4)
wbox('naveE', M['usWallY'], NX1 - 0.3, NX1, -NY, NY, Z0, Z0 + 7.4)
# the skirt's lean-to roof: a ring from the nave's walls down over the aisle walls
SK = bmesh.new()
o = 0.45
outer = [(AX0 - o, -AY - o), (AX1 + o, -AY - o), (AX1 + o, AY + o), (AX0 - o, AY + o)]
inner = [(NX0, -NY), (NX1, -NY), (NX1, NY), (NX0, NY)]
vo = [SK.verts.new(P(x, y, Z0 + 2.75)) for x, y in outer]
vi = [SK.verts.new(P(x, y, Z0 + 4.9)) for x, y in inner]
vo2 = [SK.verts.new(P(x, y, Z0 + 2.95)) for x, y in outer]
vi2 = [SK.verts.new(P(x, y, Z0 + 5.1)) for x, y in inner]
for i in range(4):
    j = (i + 1) % 4
    SK.faces.new((vo2[i], vo2[j], vi2[j], vi2[i]))
    SK.faces.new((vo[j], vo[i], vi[i], vi[j]))
    SK.faces.new((vo[i], vo[j], vo2[j], vo2[i]))
finish('skirtRoof', SK, M['usShingle'], smooth_sides=False)
# the nave's steep roof, gables at west and east
gable_roof('naveRoof', M['usShingle'], P(NX0, 0, 0).x, P(NX1, 0, 0).x, P(0, -NY, 0).y, P(0, NY, 0).y, P(0, 0, Z0 + 7.3).z, 6.4 * S, over=0.5 * S, along='x')
for x in (NX0 - 0.1, NX1 + 0.1):
    bm = bmesh.new()
    tri = [(x, -NY, Z0 + 7.3), (x, NY, Z0 + 7.3), (x, 0.0, Z0 + 13.6)]
    add_prism(bm, [bm.verts.new(P(px - 0.15, py, pz)) for px, py, pz in tri], [bm.verts.new(P(px + 0.15, py, pz)) for px, py, pz in tri])
    finish(f'naveGable{x}', bm, M['usWallY'], smooth_sides=False)
# the chancel to the east, lower, with its own roof
CX0, CX1, CY = AX1, 7.6, 2.3
wbox('chancelS', M['usWall'], CX0, CX1, -CY, -CY + 0.3, Z0, Z0 + 4.0)
wbox('chancelN', M['usWall'], CX0, CX1, CY - 0.3, CY, Z0, Z0 + 4.0)
wbox('chancelE', M['usWallY'], CX1 - 0.3, CX1, -CY, CY, Z0, Z0 + 4.0)
gable_roof('chancelRoof', M['usShingle'], P(CX0 - 0.3, 0, 0).x, P(CX1, 0, 0).x, P(0, -CY, 0).y, P(0, CY, 0).y, P(0, 0, Z0 + 3.9).z, 4.4 * S, over=0.45 * S, along='x')
bm = bmesh.new()
tri = [(CX1, -CY, Z0 + 3.9), (CX1, CY, Z0 + 3.9), (CX1, 0.0, Z0 + 8.3)]
add_prism(bm, [bm.verts.new(P(px - 0.2, py, pz)) for px, py, pz in tri], [bm.verts.new(P(px + 0.1, py, pz)) for px, py, pz in tri])
finish('chancelGable', bm, M['usWallY'], smooth_sides=False)
# a little west porch over the door
wbox('porchS', M['usWall'], NX0 - 2.9, AX0, -1.2, -0.95, Z0, Z0 + 2.4)
wbox('porchN', M['usWall'], NX0 - 2.9, AX0, 0.95, 1.2, Z0, Z0 + 2.4)
gable_roof('porchRoof', M['usShingle'], P(AX0 - 2.7, 0, 0).x, P(AX0 + 0.2, 0, 0).x, P(0, -1.2, 0).y, P(0, 1.2, 0).y, P(0, 0, Z0 + 2.3).z, 1.6 * S, over=0.3 * S, along='x')
# the ridge turret: its louvred belfry and spire
TX = -1.9
wbox('turret', M['usWallY'], TX - 0.75, TX + 0.75, -0.75, 0.75, Z0 + 11.0, Z0 + 15.2)
LOUV = []
for (nx, ny) in ((0, -1), (0, 1), (1, 0), (-1, 0)):
    c = P(TX + nx * 0.78, ny * 0.78, Z0 + 13.3)
    LOUV.append((c.x, c.y, c.z, 0.9 * S, 1.3 * S, (nx, ny), 'rect'))
windows('louvres', M['shadow'], LOUV, depth=0.1 * S)
hip_roof('turretEave', M['usShingle'], P(TX, 0, 0).x, P(TX, 0, 0).y, P(0, 0, Z0 + 15.1).z, 2.1 * S, 2.1 * S, 0.5 * S, over=0.0)
pyramid('turretSpire', M['usShingle'], P(TX, 0, 0).x, P(TX, 0, 0).y, P(0, 0, Z0 + 15.55).z, 1.6 * S, 4.6 * S)
cylinder('turretRod', M['usIron'], 0.05 * S, 1.2 * S, P(TX, 0.0, Z0 + 20.0), segs=6)
# ridge crests: dark carved boards along each roof's ridge
for name, x0, x1, z in (('naveCrest', NX0 - 0.4, NX1 + 0.4, Z0 + 13.75), ('chancelCrest', CX0, CX1 + 0.3, Z0 + 8.35)):
    wbox(name, M['usTrim'], x0, x1, -0.08, 0.08, z - 0.15, z + 0.35)
# tiny round windows high in the walls, the west door
WIN = []
for x in (-3.4, -1.0):
    c = P(x, -NY - 0.06, Z0 + 6.2)
    WIN.append((c.x, c.y, c.z, 0.45 * S, 0.45 * S, (0, -1), 'round'))
for x in (4.0, 6.2):
    c = P(x, -CY - 0.06, Z0 + 2.4)
    WIN.append((c.x, c.y, c.z, 0.5 * S, 0.6 * S, (0, -1), 'round'))
windows('windows', M['shadow'], WIN, depth=0.08 * S)
c = P(NX0 - 2.95, 0.0, Z0 + 0.0)
glazed('westDoor', [(c.x, c.y, c.z, 1.1 * S, 2.0 * S, (-1.0, 0.0), 'round')], M['usTrim'], glass=M['shadow'], depth=0.12 * S)
piv = P(0.0, 0.0, Z0)
GROW = Matrix.Translation(piv) @ Matrix.Scale(1.15, 4) @ Matrix.Translation(-piv)
for ob in set(bpy.data.objects) - CH0:
    ob.matrix_world = GROW @ ob.matrix_world

# ------------------------------------------------------------------ the churchyard: its wall and gate, graves, birches
WALL = bmesh.new()
WR = (14.2, 12.4)
GA = math.radians(-50.0)
GX, GY = WR[0] * math.cos(GA), 1.0 + WR[1] * math.sin(GA)
GT = Vector((-WR[0] * math.sin(GA), WR[1] * math.cos(GA))).normalized()
n = 90
for k in range(n):
    a = 2 * math.pi * (k + 0.5) / n
    x, y = WR[0] * math.cos(a), 1.0 + WR[1] * math.sin(a)
    if Vector((x - GX, y - GY)).length < 1.9:            # the gate, towards the path
        continue
    if rad(x, y) > RC - 1.0:
        continue
    z = hm(x, y)
    w = 2 * math.pi * math.hypot(WR[0] * math.sin(a), WR[1] * math.cos(a)) / n
    bmesh.ops.create_cube(WALL, size=1.0, matrix=Matrix.Translation(P(x, y, z + 0.35)) @ Matrix.Rotation(math.atan2(WR[1] * math.cos(a), -WR[0] * math.sin(a)), 4, 'Z') @ Matrix.Diagonal(((w + 0.1) * S, 1.0 * S, (1.1 + rng.uniform(-0.12, 0.12)) * S, 1)))
finish('churchyardWall', WALL, M['usStone'], smooth_sides=False)
for s in (-1, 1):
    gx, gy = GX + s * 2.0 * GT.x, GY + s * 2.0 * GT.y
    box(f'gatePost{s}', M['usStone'], P(gx, gy, hm(gx, gy) + 0.7), (0.8 * S, 0.8 * S, 1.6 * S), bevel=0.0003)
GRAVES = []
for k in range(80):
    x, y = rng.uniform(-12.0, 12.0), rng.uniform(-9.0, 11.0)
    if (x / 12.6) ** 2 + ((y - 1.0) / 10.8) ** 2 > 1.0 or (-9.8 < x < 9.0 and -5.0 < y < 5.0) or Vector((x - 9.0, y + 9.0)).length < 3.0:
        continue
    if any(Vector((x - gx, y - gy)).length < 1.6 for gx, gy in GRAVES):
        continue
    GRAVES.append((x, y))
    if len(GRAVES) >= 22:
        break
for k, (x, y) in enumerate(GRAVES):
    z = hm(x, y)
    if k % 3 == 0:
        box(f'crossV{k}', M['usIron'], P(x, y, z + 0.5), (0.1 * S, 0.1 * S, 1.0 * S), bevel=0)
        box(f'crossH{k}', M['usIron'], P(x, y, z + 0.72), (0.5 * S, 0.1 * S, 0.1 * S), bevel=0)
    else:
        box(f'headstone{k}', M['usHead'], P(x, y, z + 0.38), (0.6 * S, 0.16 * S, 0.9 * S), rot_z=rng.uniform(-0.1, 0.1), bevel=0.0006)


def birch(name, x, y, h):
    z = hm(x, y)
    cylinder(name + 'Trunk', M['usBark'], 0.16 * S, h * 0.7 * S, P(x, y, z - 0.1), segs=8, r2=0.08 * S)
    blob_cloud(name, M['usBirch'], [(P(x + rng.uniform(-0.8, 0.8), y + rng.uniform(-0.8, 0.8), z + h * rng.uniform(0.55, 0.85)), rng.uniform(1.0, 1.5) * S, 0.85) for _ in range(5)])


for k, (x, y, h) in enumerate(((-17.0, 6.0, 8.0), (-15.5, -6.0, 7.0), (17.0, 3.0, 7.5), (16.0, 12.0, 8.5), (-9.0, 16.0, 8.0), (6.0, 16.5, 7.5))):
    if rad(x, y) + 1.6 < RC:
        birch(f'birch{k}', x, y, h)
for k in range(34):
    x, y = rng.uniform(-24.0, 24.0), rng.uniform(15.0, 26.0)
    if rad(x, y) + 1.8 > RC or (x / 14.6) ** 2 + ((y - 1.0) / 12.8) ** 2 < 1.35:
        continue
    z = hm(x, y)
    c = P(x, y, z)
    fir(f'pine{k}', c.x, c.y, h=rng.uniform(5.0, 7.5) * S, r=rng.uniform(1.3, 1.8) * S, z=c.z - 0.1 * S)

# ------------------------------------------------------------------ visitors
SC = 1.75 * S / 0.075
k = 0
for _ in range(400):
    if rng.random() < 0.5:
        i = rng.randrange(len(PATH) - 1)
        t = rng.random()
        x = PATH[i][0] + (PATH[i + 1][0] - PATH[i][0]) * t + rng.uniform(-0.5, 0.5)
        y = PATH[i][1] + (PATH[i + 1][1] - PATH[i][1]) * t + rng.uniform(-0.5, 0.5)
    else:
        x, y = rng.uniform(-11.0, 11.0), rng.uniform(-9.0, -5.5)
    if rad(x, y) > RC - 1.5 or any(Vector((x - gx, y - gy)).length < 0.8 for gx, gy in GRAVES):
        continue
    z = hm(x, y)
    if z < SEA + 0.5:
        continue
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.001)
    k += 1
    if k >= 9:
        break

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('urnes-stave-church')
