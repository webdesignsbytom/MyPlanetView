# Jemaa el-Fnaa and the Koutoubia in the high-quality look (hq.py), laid out in metres (the square and
# the gardens drawn nearer the mosque than they are, to fit): the Koutoubia's minaret of rose-ochre
# stone, each face with its own blind arches and windows, the lattice panels at the top, the band of
# turquoise tiles and the stepped merlons; the lantern with its little dome and the three golden balls on
# the spire; the prayer hall beside it under its rows of green-tiled roofs; the gardens with palms and
# orange trees; and in front the square, Jemaa el-Fnaa, its food stalls under white awnings, the green
# orange-juice carts, a calèche, the café terraces at its sides, and the crowd.
# Run: blender -b --factory-startup -P marrakesh.py -- marrakesh-1024.png 1024 marrakesh.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(base=False)
rng = random.Random(1158)
M['kStone'] = masonry('koutoubiaStone', '#c98f68', '#a9765a', scale=70, rough=0.85, vary='#bd8461')
M['kRecess'] = material('koutoubiaRecess', '#a86f50', 0.85, vary='#9c664a', vary_scale=20)
M['kShadow'] = material('koutoubiaShadow', '#3a2a22', 0.85)
M['turquoise'] = material('koutoubiaTiles', '#2f9a93', 0.3, vary='#2a8a8a', vary_scale=40, coat=0.4)
M['greenTile'] = banded(material('mosqueTiles', '#3f8a52', 0.35, vary='#367a48', vary_scale=10, coat=0.4), 'X', 260.0, strength=0.4)
M['pinkWall'] = material('marrakechPink', '#d4956f', 0.85, vary='#c98a66', vary_scale=18, bump=0.08, bump_scale=200)
M['square'] = masonry('jemaaPaving', '#b79d88', '#998270', scale=110, rough=0.85, vary='#ab927e')
M['canvas'] = material('stallCanvas', '#f4f1e8', 0.75, sss=0.05)
M['cartGreen'] = material('cartGreen', '#2f7a4a', 0.5)
M['orange'] = material('oranges', '#f08a1c', 0.5)
M['palmTrunk'] = material('palmTrunk', '#8c7556', 0.85, vary='#7d684c', vary_scale=40, bump=0.3, bump_scale=120)
M['frond'] = material('palmFrond', '#4c8a34', 0.8, vary='#5a983e', vary_scale=20)
M['garden'] = material('koutoubiaGarden', '#6a9a45', 0.85, vary='#5f8e3e', vary_scale=14, bump=0.2, bump_scale=200)
M['gardenPath'] = material('gardenPath', '#d8b48f', 0.9, vary='#cca984', vary_scale=40)
M['horse'] = material('horse', '#6b4a33', 0.7)
M['umbrella'] = material('cafeUmbrella', '#e7d6b0', 0.8)
M['hood'] = material('caleHood', '#1f1f1f', 0.6)

S = 0.0178              # metres to the tile's units
Z0 = G + 0.003


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


BEFORE = set(bpy.data.objects)


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0003):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


MERLONS = bmesh.new()


def merlons(cx, cy, half, z, w=1.0, gap=0.6, h=1.8, t=0.6):
    """Stepped merlons along the four edges of a square (middle cx, cy, half-width `half`) at height z."""
    n = int((2 * half) / (w + gap))
    for e in range(4):
        a = e * math.pi / 2
        d, nrm = Vector((math.cos(a + math.pi / 2), math.sin(a + math.pi / 2), 0)), Vector((math.cos(a), math.sin(a), 0))
        for k in range(n):
            u = -half + (2 * half) * (k + 0.5) / n
            c = P(cx, cy, z) + nrm * (half - t / 2) * S + d * u * S
            m = Matrix.Translation(c) @ Matrix.Rotation(a, 4, 'Z')
            for zz, ww, hh in ((h * 0.35, w, h * 0.7), (h * 0.8, w * 0.6, h * 0.25), (h * 0.97, w * 0.25, h * 0.12)):
                bmesh.ops.create_cube(MERLONS, size=1.0, matrix=m @ Matrix.Translation((0, 0, zz * S)) @ Matrix.Diagonal((t * S, ww * S, hh * S, 1)))


# ------------------------------------------------------------------ the minaret
MX, MY, MW = -6.0, 16.0, 12.8
SH = 60.0               # the shaft's top
block('shaft', M['kStone'], MX - MW / 2, MX + MW / 2, MY - MW / 2, MY + MW / 2, -0.5, SH)
block('shaftFoot', M['kRecess'], MX - MW / 2 - 0.25, MX + MW / 2 + 0.25, MY - MW / 2 - 0.25, MY + MW / 2 + 0.25, -0.5, 1.2, bevel=0)
block('tileBand', M['turquoise'], MX - MW / 2 - 0.12, MX + MW / 2 + 0.12, MY - MW / 2 - 0.12, MY + MW / 2 + 0.12, 55.4, 57.0, bevel=0)
for z0, z1 in ((54.6, 55.2), (57.2, 57.8)):
    block(f'bandRim{z0:.0f}', M['kRecess'], MX - MW / 2 - 0.08, MX + MW / 2 + 0.08, MY - MW / 2 - 0.08, MY + MW / 2 + 0.08, z0, z1, bevel=0)
merlons(MX, MY, MW / 2, SH, w=1.1, gap=0.55, h=2.0, t=0.6)
RECESS, DARKS = [], []
for e in range(4):
    a = e * math.pi / 2 - math.pi / 2
    nrm = Vector((math.cos(a), math.sin(a), 0))
    tan = Vector((-nrm.y, nrm.x, 0))
    face = P(MX, MY, 0.0) + nrm * (MW / 2 + 0.02) * S

    def at(u, z):
        c = face + tan * u * S
        return c.x, c.y, Z0 + z * S
    # each face its own: blind arcades and the stair's windows, set one way on two faces and the other on the rest
    swap = 1 if e % 2 == 0 else -1
    for z in (9.0, 19.5, 30.5):
        x, y, zz = at(swap * 2.4, z)
        DARKS.append((x, y, zz, 0.9 * S, 2.2 * S, (nrm.x, nrm.y), 'round'))
        x, y, zz = at(-swap * 2.4, z + 5.0)
        DARKS.append((x, y, zz, 0.9 * S, 2.2 * S, (nrm.x, nrm.y), 'round'))
    for z, n, w, h, shape in ((13.5, 2, 2.6, 4.6, 'pointed'), (24.5, 3, 2.0, 4.4, 'round'), (35.5, 2, 2.8, 5.4, 'pointed')):
        for k in range(n):
            u = (k - (n - 1) / 2) * (w + 0.7)
            x, y, zz = at(u, z)
            RECESS.append((x, y, zz, w * S, h * S, (nrm.x, nrm.y), shape))
            x, y, zz = at(u, z + h * 0.45)
            DARKS.append((x, y, zz, w * 0.34 * S, h * 0.4 * S, (nrm.x, nrm.y), 'round'))
    # the panel of interlaced arches near the top: a frame and rows of small arches
    x, y, zz = at(0.0, 42.5)
    RECESS.append((x, y, zz, 10.2 * S, 11.4 * S, (nrm.x, nrm.y), 'rect'))
    for row in range(3):
        for k in range(5):
            u = -4.0 + 2.0 * k + (1.0 if row % 2 else 0.0)
            if abs(u) > 4.2:
                continue
            x, y, zz = at(u, 43.4 + 3.5 * row)
            DARKS.append((x, y, zz, 1.3 * S, 2.6 * S, (nrm.x, nrm.y), 'pointed'))
windows('recesses', M['kRecess'], RECESS, depth=0.5 * S)
windows('openings', M['kShadow'], DARKS, depth=0.8 * S)
# the lantern, its dome and the golden balls
LW = 5.6
block('lantern', M['kStone'], MX - LW / 2, MX + LW / 2, MY - LW / 2, MY + LW / 2, SH - 0.5, SH + 10.5)
block('lanternTiles', M['turquoise'], MX - LW / 2 - 0.1, MX + LW / 2 + 0.1, MY - LW / 2 - 0.1, MY + LW / 2 + 0.1, SH + 8.0, SH + 9.0, bevel=0)
merlons(MX, MY, LW / 2, SH + 10.5, w=0.8, gap=0.45, h=1.3, t=0.4)
LANT = []
for e in range(4):
    a = e * math.pi / 2
    nrm = Vector((math.cos(a), math.sin(a), 0))
    tan = Vector((-nrm.y, nrm.x, 0))
    for u in (-0.9, 0.9):
        c = P(MX, MY, SH + 3.0) + nrm * (LW / 2 + 0.02) * S + tan * u * S
        LANT.append((c.x, c.y, c.z, 1.2 * S, 3.4 * S, (nrm.x, nrm.y), 'pointed'))
windows('lanternWindows', M['kShadow'], LANT, depth=0.6 * S)
lathe('lanternDome', M['kStone'], [(0.0, 0.0), (2.3 * S, 0.0), (2.2 * S, 1.2 * S), (1.6 * S, 2.6 * S), (0.6 * S, 3.4 * S), (0.0, 3.6 * S)], P(MX, MY, SH + 10.4), segs=16, smooth=False)
cylinder('spire', M['iron'], 0.12 * S, 9.0 * S, P(MX, MY, SH + 13.6), segs=8)
for k, (z, r) in enumerate(((SH + 15.0, 0.85), (SH + 16.9, 0.68), (SH + 18.5, 0.5))):
    lathe(f'jamur{k}', M['gold'], [(0.0, -r * S), (r * 0.7 * S, -r * 0.7 * S), (r * S, 0.0), (r * 0.7 * S, r * 0.7 * S), (0.0, r * S)], P(MX, MY, z), segs=16, smooth=True)
lathe('finial', M['gold'], [(0.0, 0.0), (0.3 * S, 0.3 * S), (0.0, 1.4 * S)], P(MX, MY, SH + 19.4), segs=10, smooth=True)

# ------------------------------------------------------------------ the prayer hall: rose walls, arched doors, rows of green-tiled roofs
HX0, HX1, HY0, HY1, HH = 0.6, 52.0, 8.0, 50.0, 9.0
block('hall', M['pinkWall'], HX0, HX1, HY0, HY1, -0.3, HH)
block('hallCoping', M['kRecess'], HX0 - 0.2, HX1 + 0.2, HY0 - 0.2, HY1 + 0.2, HH - 0.6, HH, bevel=0)
AISLES = 11
for k in range(AISLES):
    x0 = HX0 + (HX1 - HX0) * k / AISLES
    x1 = HX0 + (HX1 - HX0) * (k + 1) / AISLES
    gable_roof(f'aisle{k}', M['greenTile'], x0 * S, x1 * S, HY0 * S, (HY1 - 6.0) * S, Z0 + (HH - 0.1) * S, 2.6 * S, over=0.0, along='y')
gable_roof('qiblaAisle', M['greenTile'], HX0 * S, HX1 * S, (HY1 - 6.0) * S, HY1 * S, Z0 + (HH - 0.1) * S, 2.8 * S, over=0.0, along='x')
for k, (x0, x1, y0, y1) in enumerate(((HX0, HX1, HY0, HY0 + 0.8), (HX0, HX1, HY1 - 0.8, HY1), (HX0, HX0 + 0.8, HY0 + 0.8, HY1 - 0.8), (HX1 - 0.8, HX1, HY0 + 0.8, HY1 - 0.8))):
    block(f'hallParapet{k}', M['pinkWall'], x0, x1, y0, y1, HH - 0.3, HH + 1.9 + 0.02 * k, bevel=0)
DOORS = []
for k in range(7):
    x = HX0 + 4.5 + (HX1 - HX0 - 9.0) * k / 6
    c = P(x, HY0 - 0.02, 0.0)
    DOORS.append((c.x, c.y, c.z, 2.4 * S, 4.8 * S, (0, -1), 'round'))
for k in range(5):
    c = P(HX1 + 0.02, HY0 + 6.0 + 8.0 * k, 0.0)
    DOORS.append((c.x, c.y, c.z, 2.4 * S, 4.8 * S, (1, 0), 'round'))
windows('hallDoors', M['kShadow'], DOORS, depth=0.4 * S)
finish('merlons', MERLONS, M['kStone'], smooth_sides=False)

# ------------------------------------------------------------------ the gardens: paths, palms, orange trees
slab('gardenWalk', M['gardenPath'], rect(-30.0 * S, 30.0 * S, 7.0 * S, 70.0 * S), Z0 - 0.002, Z0 + 0.05 * S, margin=0.04)
slab('minaretWalk', M['gardenPath'], rect(MX * S, (MY - MW / 2 - 4.0) * S, (MW + 10.0) * S, 8.0 * S), Z0 - 0.002, Z0 + 0.05 * S, margin=0.04)


def palm(name, x, y, h):
    lathe(name, M['palmTrunk'], [(0.45 * S, 0.0), (0.33 * S, h * 0.5 * S), (0.3 * S, h * S), (0.0, h * S)], P(x, y, 0.0), segs=10, smooth=True)
    for f in range(9):
        b = 2 * math.pi * f / 9 + x
        tube(f'{name}Frond{f}', M['frond'], [P(x, y, h), P(x + 2.0 * math.cos(b), y + 2.0 * math.sin(b), h + 0.9), P(x + 3.8 * math.cos(b), y + 3.8 * math.sin(b), h - 0.8)], 0.3 * S)


for k, (x, y, h) in enumerate(((-24.0, 4.0, 11.0), (-36.0, 18.0, 13.0), (-26.0, 34.0, 12.0), (-40.0, 44.0, 10.0), (-14.0, 52.0, 12.0), (-48.0, 28.0, 12.0),
                               (58.0, 10.0, 12.0), (60.0, 30.0, 11.0), (56.0, 50.0, 13.0), (30.0, 60.0, 10.0), (12.0, 62.0, 11.0), (-56.0, 8.0, 11.0))):
    if math.hypot(x, y) * S + 4.0 * S > PLINTH_R - 0.05:
        continue
    palm(f'palm{k}', x, y, h)
for k, (x, y) in enumerate(((-34.0, 2.0), (-44.0, 10.0), (-18.0, 42.0), (-34.0, 54.0), (-50.0, 38.0), (64.0, 20.0), (44.0, 62.0), (-8.0, 64.0))):
    c = P(x, y, 0.0)
    if math.hypot(c.x, c.y) + 2.4 * S > PLINTH_R - 0.05:
        continue
    tree(f'orangeTree{k}', c.x, c.y, h=4.6 * S, r=2.2 * S, mat='leafDark', z=c.z)
    blob_cloud(f'orangeFruit{k}', M['orange'], [(c + Vector((rng.uniform(-1.6, 1.6) * S, rng.uniform(-1.6, 1.6) * S, rng.uniform(2.6, 4.4) * S)), 0.2 * S, 1.0) for _ in range(14)], subdivisions=1)

# ------------------------------------------------------------------ the square: paving, food stalls, juice carts, a calèche, the cafés at its sides
SQ = -4.0               # the square's back edge
ground_tile(lambda x, y: Z0 - G, [M['garden'], M['square']], lambda z, nz, x, y: 1 if y < SQ * S else 0, rings=300, segs=900)     # the gardens and Jemaa el-Fnaa, one piece with the base
STALLS = bmesh.new()
POSTS = bmesh.new()
for row, y in enumerate((-22.0, -34.0, -46.0)):
    for k in range(6):
        x = -8.0 + 9.0 * k + (4.0 if row % 2 else 0.0)
        c = P(x, y, 0.0)
        if math.hypot(c.x, c.y) + 4.0 * S > PLINTH_R - 0.06:
            continue
        for sx in (-1, 1):
            for sy in (-1, 1):
                bmesh.ops.create_cone(POSTS, cap_ends=True, segments=6, radius1=0.08 * S, radius2=0.08 * S, depth=3.2 * S, matrix=Matrix.Translation(c + Vector((sx * 2.1 * S, sy * 1.6 * S, 1.6 * S))))
        prof = [(-2.5, 3.1), (2.5, 3.1), (2.5, 3.3), (0.0, 3.9), (-2.5, 3.3)]
        add_prism(STALLS, [STALLS.verts.new(c + Vector((u * S, -1.9 * S, v * S))) for u, v in prof], [STALLS.verts.new(c + Vector((u * S, 1.9 * S, v * S))) for u, v in prof])
        box(f'counter{row}{k}', M['wood'], c + Vector((0, 0, 0.5 * S)), (3.4 * S, 1.0 * S, 1.0 * S), bevel=0.0002)
        for sy in (-1, 1):
            box(f'bench{row}{k}{sy}', M['blue'] if (row + k) % 2 else M['green'], c + Vector((0, sy * 1.3 * S, 0.25 * S)), (3.2 * S, 0.45 * S, 0.5 * S), bevel=0.0001)
finish('stallCanvas', STALLS, M['canvas'], smooth_sides=False)
finish('stallPosts', POSTS, M['steel'], smooth_sides=False)
for k in range(5):
    x, y = -44.0 + 8.0 * k, -10.0
    c = P(x, y, 0.0)
    box(f'cart{k}', M['cartGreen'], c + Vector((0, 0, 1.0 * S)), (2.6 * S, 1.5 * S, 1.2 * S), bevel=0.0002)
    for sx in (-1, 1):
        cylinder(f'cartWheel{k}{sx}', M['iron'], 0.45 * S, 0.12 * S, (0, 0, 0), segs=12,
                 matrix=Matrix.Translation(c + Vector((0.6 * S, sx * 0.8 * S, 0.45 * S))) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
        cylinder(f'cartPost{k}{sx}', M['white'], 0.06 * S, 1.8 * S, c + Vector((sx * 1.1 * S, 0.6 * S, 1.6 * S)), segs=6)
    box(f'cartRoof{k}', M['cartGreen'], c + Vector((0, 0.2 * S, 3.4 * S)), (3.0 * S, 2.0 * S, 0.15 * S), bevel=0)
    blob_cloud(f'cartOranges{k}', M['orange'], [(c + Vector((rng.uniform(-1.0, 1.0) * S, rng.uniform(-0.55, 0.55) * S, (1.7 + rng.uniform(0.0, 0.4)) * S)), 0.22 * S, 1.0) for _ in range(40)], subdivisions=1)
# a calèche: the horse and the green carriage with its black hood
CXc, CYc = -40.0, -36.0
box('horseBody', M['horse'], P(CXc + 2.6, CYc, 1.45), (2.2 * S, 0.7 * S, 0.9 * S), bevel=0.0004)
box('horseNeck', M['horse'], P(CXc + 3.8, CYc, 2.1), (0.6 * S, 0.45 * S, 1.2 * S), rot_z=0.0, bevel=0.0003)
box('horseHead', M['horse'], P(CXc + 4.25, CYc, 2.6), (0.9 * S, 0.38 * S, 0.45 * S), bevel=0.0003)
for lx in (1.8, 3.4):
    for ly in (-0.22, 0.22):
        cylinder(f'horseLeg{lx}{ly}', M['horse'], 0.1 * S, 1.05 * S, P(CXc + lx, CYc + ly, 0.0), segs=6)
box('carriage', M['cartGreen'], P(CXc, CYc, 1.5), (2.6 * S, 1.6 * S, 1.1 * S), bevel=0.0003)
box('carriageHood', M['hood'], P(CXc - 0.6, CYc, 2.6), (1.4 * S, 1.6 * S, 1.1 * S), bevel=0.0004)
for sy in (-1, 1):
    cylinder(f'carriageWheel{sy}', M['iron'], 0.75 * S, 0.12 * S, (0, 0, 0), segs=16, matrix=Matrix.Translation(P(CXc - 0.2, CYc + sy * 0.9, 0.75)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
# café buildings at the square's sides, with terraces and umbrellas on their roofs
for k, (x0, x1, y0, y1, h) in enumerate(((-66.0, -52.0, -46.0, -30.0, 10.5), (-64.0, -52.0, -28.0, -14.0, 8.0), (52.0, 66.0, -46.0, -30.0, 9.5), (52.0, 64.0, -28.0, -12.0, 11.0))):
    block(f'cafe{k}', M['pinkWall'], x0, x1, y0, y1, -0.3, h)
    block(f'cafeRail{k}', M['kRecess'], x0 - 0.15, x1 + 0.15, y0 - 0.15, y1 + 0.15, h, h + 0.9, bevel=0)
    block(f'cafeRoof{k}', M['paving'], x0 + 0.3, x1 - 0.3, y0 + 0.3, y1 - 0.3, h + 0.2, h + 0.4, bevel=0)
    side = 1 if x0 > 0 else -1
    WIN2 = []
    for j in range(4):
        for f in range(int(h // 3.4)):
            c = P(x1 + 0.02 if side < 0 else x0 - 0.02, y0 + (y1 - y0) * (j + 0.5) / 4, 0.6 + 3.4 * f)
            WIN2.append((c.x, c.y, c.z, 1.6 * S, 2.4 * S, (-side, 0), 'round'))
    windows(f'cafeArches{k}', M['kShadow'], WIN2, depth=0.4 * S)
    for j in range(2):
        u = P((x0 + x1) / 2 + (j - 0.5) * 5.0, (y0 + y1) / 2, h + 0.4)
        cylinder(f'umbrellaPole{k}{j}', M['white'], 0.06 * S, 2.4 * S, u, segs=6)
        lathe(f'umbrella{k}{j}', M['umbrella'], [(0.0, 0.0), (1.8 * S, 0.0), (0.0, 0.7 * S)], u + Vector((0, 0, 2.0 * S)), segs=12, smooth=False)

# the square's big parasols, the henna painters' and water sellers', each with a rug under it
for k, (x, y, col) in enumerate(((-30.0, -57.0, 'red'), (-16.0, -61.0, 'yellow'), (-2.0, -58.0, 'blue'), (12.0, -62.0, 'red'), (26.0, -56.0, 'green'))):
    c = P(x, y, 0.0)
    if math.hypot(c.x, c.y) + 3.0 * S > PLINTH_R - 0.06:
        continue
    cylinder(f'parasolPole{k}', M['white'], 0.08 * S, 3.2 * S, c, segs=6)
    lathe(f'parasol{k}', M[col], [(0.0, 0.0), (2.7 * S, 0.0), (0.0, 1.0 * S)], c + Vector((0, 0, 2.6 * S)), segs=10, smooth=False)
    box(f'rug{k}', M['red'] if col != 'red' else M['blue'], c + Vector((0.6 * S, 0.4 * S, 0.03 * S)), (2.6 * S, 1.8 * S, 0.06 * S), rot_z=0.3 * k, bevel=0)

# ------------------------------------------------------------------ the crowd
for k in range(44):
    x, y = rng.uniform(-50.0, 48.0), rng.uniform(-60.0, -6.0)
    if math.hypot(x, y) * S > 1.3:
        continue
    c = P(x, y, 0.0)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white')[k % 5], z=c.z, scale=1.25)
for k, (x, y) in enumerate(((-10.0, 4.0), (-2.0, 3.0), (-30.0, 20.0), (-28.0, 40.0))):
    c = P(x, y, 0.05)
    person(f'q{k}', c.x, c.y, rng.random() * 6, ('red', 'yellow', 'green', 'blue')[k % 4], z=c.z, scale=1.25)

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('marrakesh')
