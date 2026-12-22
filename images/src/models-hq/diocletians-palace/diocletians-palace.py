# Diocletian's Palace in Split in the high-quality look (hq.py), laid out in metres, from the harbour: the
# palace's seaward wall with its long gallery of arches and the three loggias, the Bronze Gate, and the
# houses that grew over and behind it under their terracotta roofs; the Riva's palms and the sea before it;
# within, the vestibule's dome open to the sky, the Peristyle's arcades on their columns and the Protiron,
# the octagonal mausoleum that became the cathedral of St Domnius, ringed by its colonnade, and the white
# Romanesque bell tower rising in its arcaded stages above everything; the Temple of Jupiter, the old
# town's lanes, boats, and people on the Riva.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P diocletians-palace.py -- diocletians-palace-1024.png 1024 diocletians-palace.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(base=False)
rng = random.Random(305)
M['wall'] = material('dpWall', '#d6c9ae', 0.78, vary='#c4b597', vary_scale=14, bump=0.14, bump_scale=160)
M['brac'] = material('dpBrac', '#efeadf', 0.55, vary='#e2dccd', vary_scale=18, bump=0.06, bump_scale=160)
M['bracShade'] = material('dpBracShade', '#ddd6c6', 0.6, vary='#d0c8b6', vary_scale=18, bump=0.06, bump_scale=160)
M['granite'] = material('dpGranite', '#8c5a4a', 0.5, vary='#7a4b3e', vary_scale=30)
M['dpShadow'] = material('dpShadow', '#3f3a33', 0.9)
M['tile'] = banded(material('dpTile', '#c0603e', 0.7, vary='#a9533a', vary_scale=12, bump=0.12, bump_scale=200), 'Z', 380.0, strength=0.25)
M['palmTrunk'] = banded(material('dpPalmTrunk', '#8a6a48', 0.85, vary='#76593b', vary_scale=20), 'Z', 900.0, strength=0.3)
M['frond'] = material('dpFrond', '#4c8a34', 0.8, vary='#5a983e', vary_scale=20)
M['shutter'] = material('dpShutter', '#4f7a5a', 0.7)
HOUSES = [material(f'dpHouse{k}', c, 0.8, vary=c, vary_scale=30, bump=0.08, bump_scale=200) for k, c in enumerate(('#e1d6c0', '#d2c5aa', '#ebe2d0', '#cdbf9f', '#e6d8bb', '#d9ccb4'))]

S = 0.018              # metres to the tile's units
Z0 = G + 0.004
WL = -0.008            # the sea, above G
M['riva'] = ashlar('dpRiva', '#e4ddd0', '#c4bcae', '#d9d1c3', 1.0, 0.6, S, rough=0.7)
M['quayStone'] = ashlar('dpQuay', '#d2c6ab', '#a99c81', '#c7ba9e', 1.2, 0.5, S)
M['dpSea'] = material('dpSea', '#2f7fb8', 0.05, vary='#3b92c8', vary_scale=3, bump=0.05, bump_scale=40, coat=0.8)


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0003):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cubes(bm, centre, size, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(centre) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((size[0], size[1], size[2], 1)))


BEFORE = set(bpy.data.objects)
WIN, DARK, HWIN = [], [], []
R_MAX = (PLINTH_R - 0.05) / S


def win(x, y, z, w, h, nrm, shape='round', dark=True, house=False):
    c = P(x, y, 0)
    (HWIN if house else DARK if dark else WIN).append((c.x, c.y, Z0 + z * S, w * S, h * S, nrm, shape))


def house(name, x0, x1, y0, y1, h, mat, faces=((0, -1),)):
    """A stone house under a low terracotta hip roof, its windows on the faces asked for."""
    block(name, mat, x0, x1, y0, y1, 0.0, h)
    hip_roof(name + 'Roof', M['tile'], P((x0 + x1) / 2, (y0 + y1) / 2, 0).x, P((x0 + x1) / 2, (y0 + y1) / 2, 0).y, Z0 + (h - 0.05) * S,
             (x1 - x0 + 0.8) * S, (y1 - y0 + 0.8) * S, min(x1 - x0, y1 - y0) * 0.28 * S, over=0.3 * S)
    for nx, ny in faces:
        span = (x1 - x0) if ny else (y1 - y0)
        n = max(1, int(span / 3.4))
        for row in range(int((h - 2.0) / 3.2)):
            for k in range(n):
                u = (k + 0.5) / n
                x, y = (x0 + (x1 - x0) * u, y0 if ny < 0 else y1) if ny else (x0 if nx < 0 else x1, y0 + (y1 - y0) * u)
                if rng.random() < 0.8:
                    win(x + nx * 0.05, y + ny * 0.05, 1.8 + 3.2 * row, 1.0, 1.7, (nx, ny), shape='rect', house=True)


# ------------------------------------------------------------------ the sea, the quay and the Riva with its palms
WY = -46.0                 # the wall's seaward face
QY = -62.85               # the quay's middle: the sea beyond it
ground_tile(lambda x, y: Z0 - 0.0002 - G if y / S > QY else WL, [M['dpSea'], M['riva']], lambda z, nz, x, y: 0 if z < WL + 0.002 else 1, rings=400, segs=1200)
# the quay's stone wall down into the sea, over the ground's step, stopping just inside the rim
slab('quay', M['quayStone'], [(x * S, y * S) for x, y in ((-100.0, QY - 0.75), (100.0, QY - 0.75), (100.0, QY + 0.75), (-100.0, QY + 0.75))], G + WL - 0.004, Z0 + 0.5 * S, margin=0.012, ground=False)
for k, (x, y, rot, col) in enumerate(((-26.0, -68.0, 0.2, 'white'), (12.0, -71.0, -0.15, 'blue'), (34.0, -66.5, 0.1, 'red'))):
    c = Vector((x * S, y * S, G + WL - 0.6 * S))
    if math.hypot(c.x, c.y) + 5.0 * S > PLINTH_R - 0.06:
        continue
    bm = bmesh.new()
    outline = [(-4.5, 0.0), (-3.6, -1.3), (3.0, -1.3), (4.5, 0.0), (3.0, 1.3), (-3.6, 1.3)]
    add_prism(bm, [bm.verts.new(Vector((u * S, v * S, 0.0))) for u, v in outline], [bm.verts.new(Vector((u * S, v * S, 1.6 * S))) for u, v in outline])
    ob = finish(f'boat{k}', bm, M[col], smooth_sides=False)
    ob.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(rot, 4, 'Z')
    box(f'boatCabin{k}', M['white'] if col != 'white' else M['blue'], c + Vector((0, 0, 2.0 * S)), (2.6 * S, 1.6 * S, 1.2 * S), rot_z=rot, bevel=0)
for k in range(9):
    x = -48.0 + 12.0 * k
    if math.hypot(x, -54.0) + 4.0 > R_MAX:
        continue
    lathe(f'palm{k}', M['palmTrunk'], [(0.45 * S, 0.0), (0.33 * S, 5.0 * S), (0.3 * S, 10.0 * S), (0.0, 10.0 * S)], P(x, -54.0, 0.0), segs=10, smooth=True)
    for f in range(9):
        b = 2 * math.pi * f / 9 + x
        tube(f'palm{k}Frond{f}', M['frond'], [P(x, -54.0, 10.0), P(x + 2.0 * math.cos(b), -54.0 + 2.0 * math.sin(b), 10.9), P(x + 3.8 * math.cos(b), -54.0 + 3.8 * math.sin(b), 9.2)], 0.3 * S)

# ------------------------------------------------------------------ the seaward wall: the gallery of arches, the loggias, the Bronze Gate
WX = 60.0
block('seaWall', M['wall'], -WX, WX, WY, WY + 6.0, 0.0, 17.0)
block('seaWallCornice', M['wall'], -WX - 0.3, WX + 0.3, WY - 0.5, WY + 6.0, 16.9, 17.6, bevel=0)
win(0.0, WY - 0.05, 0.0, 3.2, 4.6, (0, -1))
for k in range(int(2 * WX / 3.6)):
    x = -WX + 1.8 + 3.6 * k
    if any(abs(x - lx) < 4.5 for lx in (-36.0, 0.0, 36.0)):
        continue
    if rng.random() < 0.22:
        win(x, WY - 0.05, 10.0, 1.2, 1.8, (0, -1), shape='rect', house=True)
    else:
        win(x, WY - 0.05, 9.0, 2.0, 5.2, (0, -1))
for lx in (-36.0, 0.0, 36.0):            # the loggias: three tall arches between columns, a pediment over the middle one
    block(f'loggia{lx:.0f}', M['wall'], lx - 5.0, lx + 5.0, WY - 0.8, WY + 0.2, 7.5, 16.9, bevel=0)
    for u in (-3.0, 0.0, 3.0):
        win(lx + u, WY - 0.85, 8.6, 2.2, 6.4, (0, -1))
    for u in (-4.5, -1.5, 1.5, 4.5):
        column(f'loggiaCol{lx:.0f}{u:.0f}', M['bracShade'], P(lx + u, WY - 1.3, 0).x, P(lx + u, WY - 1.3, 0).y, Z0 + 7.5 * S, 9.4 * S, 0.4 * S, segs=10)
# the houses grown over and behind the wall
k = 0
x = -WX
while x < WX - 4.0:
    w = rng.uniform(7.0, 11.0)
    x1 = min(WX, x + w)
    h = rng.uniform(19.0, 25.0)
    if abs((x + x1) / 2) < 7.0:
        h = 18.0
    house(f'wallHouse{k}', x, x1, WY + 1.0, WY + rng.uniform(10.0, 13.0), h, HOUSES[k % len(HOUSES)])
    for j in range(int((x1 - x) / 3.4)):
        win(x + 1.7 + 3.4 * j, WY + 0.95, 18.6, 1.0, 1.7, (0, -1), shape='rect', house=True)
    x = x1
    k += 1

# ------------------------------------------------------------------ the vestibule, its dome open to the sky
VX, VY = 0.0, -26.0
block('vestibule', M['wall'], VX - 9.0, VX + 9.0, VY - 8.0, VY + 9.0, 0.0, 16.0)
cylinder('vestibuleDrum', M['wall'], 8.0 * S, 6.0 * S, P(VX, VY, 15.9), segs=32)
lathe('vestibuleDome', M['wall'], [(8.0 * S, 0.0), (7.4 * S, 3.0 * S), (5.6 * S, 6.0 * S), (3.0 * S, 7.6 * S), (2.6 * S, 7.6 * S), (2.6 * S, 7.2 * S),
                                    (5.2 * S, 5.6 * S), (6.9 * S, 2.8 * S), (7.4 * S, 0.0)], P(VX, VY, 21.8), segs=32, smooth=True)
cylinder('vestibuleDark', M['dpShadow'], 7.3 * S, 0.3 * S, P(VX, VY, 21.7), segs=32)

# ------------------------------------------------------------------ the Peristyle: its arcades on columns, the Protiron, the red granite steps
PY0, PY1 = -18.0, 10.0
slab('peristyleFloor', M['paving'], rect(0.0, ((PY0 + PY1) / 2) * S, 12.0 * S, (PY1 - PY0) * S), Z0 - 0.002, Z0 + 0.15 * S)
ARC = bmesh.new()
for sx in (-1, 1):
    x = sx * 6.5
    for k in range(7):
        y = PY0 + 2.0 + 4.0 * k
        cylinder(f'perCol{sx}{k}', M['granite'], 0.55 * S, 6.6 * S, P(x, y, 0.8), segs=12)
        lathe(f'perCap{sx}{k}', M['brac'], [(0.6 * S, 0.0), (1.0 * S, 0.9 * S), (0.0, 0.9 * S)], P(x, y, 7.3), segs=8)
    # the arches over them, and the wall above (the houses behind)
    outline = [(PY0, 8.1), (PY1, 8.1), (PY1, 12.0), (PY0, 12.0)]
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new(P(x - 0.6, y, z)) for y, z in outline], [bm.verts.new(P(x + 0.6, y, z)) for y, z in outline])
    finish(f'perEntablature{sx}', bm, M['bracShade'], smooth_sides=False)
    for k in range(6):
        y = PY0 + 4.0 + 4.0 * k
        win(x - sx * 0.65, y, 8.2, 3.0, 2.6, (-sx, 0))
    block(f'perStep{sx}', M['granite'], *sorted((sx * 5.2, sx * 7.4)), PY0, PY1, 0.0, 0.8)
# the Protiron at the court's south end: four columns, an arch in the pediment
for u in (-4.5, -1.5, 1.5, 4.5):
    cylinder(f'protironCol{u:.0f}', M['granite'], 0.6 * S, 8.0 * S, P(u, PY0 + 0.5, 0.8), segs=12)
block('protironBeam', M['brac'], -5.6, 5.6, PY0 - 0.3, PY0 + 1.3, 8.7, 10.0, bevel=0)
bm = bmesh.new()
tri = [(-5.8, 9.9), (5.8, 9.9), (0.0, 14.0)]
add_prism(bm, [bm.verts.new(P(x, PY0 - 0.3, z)) for x, z in tri], [bm.verts.new(P(x, PY0 + 1.3, z)) for x, z in tri])
finish('protironPediment', bm, M['brac'], smooth_sides=False)
block('perStepFront', M['granite'], -5.2, 5.2, PY0 - 1.0, PY0 + 1.0, 0.0, 0.8)

# ------------------------------------------------------------------ the mausoleum, now the cathedral: an octagon in its ring of columns
MX, MY = 31.0, -3.0
lathe('mausoleum', M['wall'], [(10.0 * S, 0.0), (10.0 * S, 19.0 * S), (0.0, 19.0 * S)], P(MX, MY, 0.0), segs=8)
lathe('mausoleumPodium', M['wall'], [(14.0 * S, 0.0), (14.0 * S, 1.6 * S), (0.0, 1.6 * S)], P(MX, MY, 0.0), segs=8)
lathe('mausoleumRoof', M['tile'], [(14.6 * S, 0.0), (11.0 * S, 2.4 * S), (0.0, 9.0 * S)], P(MX, MY, 18.9), segs=8)
annulus('mausoleumEntablature', M['bracShade'], 14.4 * S, 12.6 * S, Z0 + 10.6 * S, Z0 + 12.0 * S, segs=8, center=(P(MX, MY, 0).x, P(MX, MY, 0).y))
lathe('mausoleumRoofRing', M['tile'], [(14.6 * S, 0.0), (10.0 * S, 3.0 * S), (10.0 * S, 0.0)], P(MX, MY, 11.9), segs=8)
for j in range(24):
    a = 2 * math.pi * j / 24
    cylinder(f'mCol{j}', M['granite'], 0.5 * S, 9.15 * S, P(MX + 13.5 * math.cos(a), MY + 13.5 * math.sin(a), 1.55), segs=10)
for j in range(8):
    a = 2 * math.pi * j / 8 + math.pi / 8
    win(MX + 9.3 * math.cos(a), MY + 9.3 * math.sin(a), 13.0, 1.6, 3.0, (math.cos(a), math.sin(a)))

# ------------------------------------------------------------------ the bell tower: a white Romanesque shaft in arcaded stages
BX, BY = 12.0, -4.0
stages = [(0.0, 15.0, 4.2, 0), (15.0, 24.5, 4.0, 3), (24.5, 33.5, 3.7, 3), (33.5, 41.5, 3.4, 2), (41.5, 49.0, 3.1, 2)]
for k, (z0, z1, hw, n) in enumerate(stages):
    block(f'bell{k}', M['brac'], BX - hw, BX + hw, BY - hw, BY + hw, z0, z1)
    block(f'bellBand{k}', M['bracShade'], BX - hw - 0.3, BX + hw + 0.3, BY - hw - 0.3, BY + hw + 0.3, z1 - 0.6, z1 + 0.1, bevel=0)
    for nx, ny in ((0, -1), (-1, 0), (1, 0), (0, 1)):
        for j in range(n):
            u = (j - (n - 1) / 2) * (2 * hw / n)
            x, y = (BX + nx * (hw + 0.05), BY + u) if nx else (BX + u, BY + ny * (hw + 0.05))
            win(x, y, z0 + 1.2, 2 * hw / n * 0.62, (z1 - z0) * 0.62, (nx, ny))
win(BX - 4.25, BY, 0.0, 3.0, 6.0, (-1, 0))
win(BX, BY - 4.25, 0.0, 3.0, 6.0, (0, -1))
lathe('bellLantern', M['brac'], [(2.6 * S, 0.0), (2.6 * S, 4.0 * S), (2.9 * S, 4.0 * S), (2.9 * S, 4.5 * S), (0.0, 4.5 * S)], P(BX, BY, 49.0), segs=8)
for j in range(8):
    a = 2 * math.pi * j / 8 + math.pi / 8
    win(BX + 2.45 * math.cos(a), BY + 2.45 * math.sin(a), 49.6, 1.0, 2.6, (math.cos(a), math.sin(a)))
lathe('bellSpire', M['brac'], [(2.7 * S, 0.0), (0.0, 7.5 * S)], P(BX, BY, 53.4), segs=8)
lathe('bellBall', M['gold'], [(0.0, 0.0), (0.5 * S, 0.5 * S), (0.0, 1.0 * S)], P(BX, BY, 60.8), segs=8)
cylinder('bellCross', M['iron'], 0.12 * S, 2.0 * S, P(BX, BY, 61.6), segs=6)
box('bellCrossBar', M['iron'], P(BX, BY, 62.9), (1.0 * S, 0.25 * S, 0.25 * S), bevel=0)

# ------------------------------------------------------------------ the Temple of Jupiter, and the old town's houses in their lanes
TX_, TY_ = -26.0, -4.0
block('temple', M['wall'], TX_ - 5.0, TX_ + 5.0, TY_ - 8.0, TY_ + 8.0, 0.0, 12.0)
gable_roof('templeRoof', M['wall'], (TX_ - 5.6) * S, (TX_ + 5.6) * S, (TY_ - 8.6) * S, (TY_ + 8.6) * S, Z0 + 11.9 * S, 3.4 * S, over=0.0, along='y')
for u in (-3.6, 3.6):
    cylinder(f'templeCol{u:.0f}', M['bracShade'], 0.5 * S, 10.0 * S, P(TX_ + u, TY_ - 9.5, 0.0), segs=10)
win(TX_, TY_ - 8.05, 0.0, 3.0, 6.0, (0, -1), shape='rect')
KEEP = [(-11.0, 11.0, -36.0, 12.5), (VX - 10.0, VX + 10.0, VY - 9.0, VY + 10.0), (MX - 16.0, MX + 16.0, MY - 16.0, MY + 16.0),
        (BX - 5.0, BX + 5.0, BY - 5.0, BY + 5.0), (TX_ - 7.0, TX_ + 7.0, TY_ - 12.0, TY_ + 10.0)]
k = 0
for gy in range(-31, 70, 13):
    for gx in range(-60, 61, 12):
        x0, y0 = gx + rng.uniform(0.0, 1.5), gy + rng.uniform(0.0, 1.5)
        x1, y1 = x0 + rng.uniform(9.0, 10.5), y0 + rng.uniform(10.0, 11.0)
        if any(a0 < x1 and x0 < a1 and b0 < y1 and y0 < b1 for a0, a1, b0, b1 in KEEP):
            continue
        if max(math.hypot(x, y) for x in (x0, x1) for y in (y0, y1)) > R_MAX - 1.0:
            continue
        house(f'town{k}', x0, x1, y0, y1, rng.uniform(11.0, 19.0), HOUSES[(k * 7) % len(HOUSES)], faces=((0, -1), (-1, 0)))
        k += 1
# the lanes round the Peristyle: houses against its arcades
for sx in (-1, 1):
    for k, (y0, y1) in enumerate(((PY0, PY0 + 9.0), (PY0 + 9.5, PY0 + 19.0), (PY0 + 19.5, PY1 + 2.5))):
        if sx > 0 and y0 < BY + 5.0 and y1 > BY - 5.0:
            continue
        block(f'perHouse{sx}{k}', HOUSES[k + 2], *sorted((sx * 7.1, sx * 11.0)), y0, y1, 0.0, 14.0)
        hip_roof(f'perHouseRoof{sx}{k}', M['tile'], sx * 9.05 * S, ((y0 + y1) / 2) * S, Z0 + 13.95 * S, 4.6 * S, (y1 - y0 + 0.6) * S, 1.6 * S, over=0.3 * S)

windows('openings', M['dpShadow'], DARK, depth=0.3 * S)
glazed('houseWindows', HWIN, M['shutter'], glass=M['window'], depth=0.22 * S, bars=False)
for j in range(26):
    x, y = rng.uniform(-52.0, 52.0), rng.uniform(-60.5, -48.5)
    if math.hypot(x, y) > R_MAX - 3.0 or any(abs(x - (-48.0 + 12.0 * q)) < 1.6 and abs(y + 54.0) < 1.6 for q in range(9)):
        continue
    c = P(x, y, 0.0)
    person(f'p{j}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white')[j % 5], z=c.z, scale=1.3)
for j in range(6):
    c = P(rng.uniform(-4.0, 4.0), rng.uniform(PY0 + 2.0, PY1 - 2.0), 0.15)
    person(f'per{j}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow')[j % 3], z=c.z, scale=1.2)

R = Matrix.Rotation(math.radians(-6.0), 4, "Z")
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('diocletians-palace')
