# Speyer Cathedral in the high-quality look (hq.py), laid out in metres: the vast Romanesque imperial
# cathedral of red sandstone, its long nave with round-arched windows between the pilaster strips, the
# dwarf gallery under its eaves, the aisles' lean-to roofs, the west block with its portal and gable and
# the domed octagon over it between the two square west towers, the transept, the octagonal crossing
# tower with its own dwarf gallery and dome, the two east towers with their steep pointed roofs and the
# round apse between them, all roofed in green copper; the Domplatz's paving with the great stone bowl of
# the Domnapf at the west, the Domgarten's lawns and plane trees, and visitors. Turned a little towards
# the camera.
# Run: blender -b --factory-startup -P speyer-cathedral.py -- speyer-cathedral-1024.png 1024 speyer-cathedral.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1030)
S = 0.0150              # metres to the tile's units
XO = 15.0               # the plan's middle along the axis
RC = (PLINTH_R - 0.04) / S

M['spStone'] = cavity(ashlar('spStone', '#c98c70', '#b57c62', '#d49c80', 1.5, 0.6, S), 0.02, 0.5)
M['spTrim'] = cavity(ashlar('spTrim', '#d9a68a', '#b07a60', '#e0b096', 1.3, 0.55, S), 0.02, 0.5)
M['spCopper'] = banded(material('spCopper', '#6f9e8b', 0.55, vary='#5f8d7b', vary_scale=40, metallic=0.25), 'Z', 1.0 / (0.6 * S), strength=0.25)
M['spPave'] = ashlar('spPave', '#c9c2b4', '#a9a294', '#bdb6a8', 1.2, 0.9, S, rough=0.8)
M['spLawn'] = material('spLawn', '#71a14a', 0.9, vary='#64943f', vary_scale=10, bump=0.3, bump_scale=300)
M['spPlane'] = material('spPlane', '#5e9a3e', 0.85, vary='#4e8a33', vary_scale=14, bump=0.4, bump_scale=90)
M['spBowl'] = cavity(masonry('spBowl', '#b88268', '#946450', scale=1.0 / (0.5 * S), rough=0.85, vary='#c3907a'), 0.02, 0.5)
bpy.data.objects['turf'].data.materials[0] = M['spLawn']
Z0 = G + 0.002


def P(x, y, z):
    return Vector(((x + XO) * S, y * S, Z0 + z * S))


def rad(x, y):
    return math.hypot(x + XO, y)


def blk(name, mat, x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=0.0003)


def gable(name, mat, x0, x1, y0, y1, z0, rise, along, over=0.8):
    return gable_roof(name, mat, P(x0, 0, 0).x, P(x1, 0, 0).x, P(0, y0, 0).y, P(0, y1, 0).y, P(0, 0, z0).z, rise * S, over=over * S, along=along)


def gable_end(name, mat, a, b, z0, rise, nrm, t=0.8):
    """A stone gable: the triangle over a wall from a to b (x, y), its apex rise above z0."""
    bm = bmesh.new()
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    tri = [(a[0], a[1], z0), (b[0], b[1], z0), (mid[0], mid[1], z0 + rise)]
    add_prism(bm, [bm.verts.new(P(x - nrm[0] * t, y - nrm[1] * t, z)) for x, y, z in tri], [bm.verts.new(P(x + nrm[0] * 0.05, y + nrm[1] * 0.05, z)) for x, y, z in tri])
    return finish(name, bm, mat, smooth_sides=False)


BEFORE = set(bpy.data.objects)
WIN, GAL, RIM = [], [], []


def opening(x, y, z, w, h, nrm, kind='win', out=0.06):
    c = P(x + nrm[0] * out, y + nrm[1] * out, z)
    spec = (c.x, c.y, c.z, w * S, h * S, nrm, 'round')
    (GAL if kind == 'gal' else WIN).append(spec)
    if kind == 'win':
        RIM.append((c.x, c.y, c.z - 0.25 * S, (w + 0.9) * S, (h + 0.6) * S, nrm, 'round'))


def gallery_row(x0, y0, x1, y1, z, nrm, step=1.55):
    L = math.hypot(x1 - x0, y1 - y0)
    n = int(L / step)
    for j in range(n):
        t = (j + 0.5) / n
        opening(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z, 0.85, 1.9, nrm, 'gal')


# ------------------------------------------------------------------ the ground: the Domplatz's paving, the Domgarten's lawns
slab('domplatz', M['spPave'], [((x + XO) * S, y * S) for x, y in ((-140.0, -40.0), (50.0, -40.0), (50.0, 40.0), (-140.0, 40.0))], G - 0.002, Z0)

# ------------------------------------------------------------------ the nave and its aisles
NX0, NX1, NY, AY = -52.0, -14.0, 7.0, 16.0
blk('nave', M['spStone'], NX0, NX1, -NY, NY, -0.5, 33.0)
for s in (-1, 1):
    blk(f'aisle{s}', M['spStone'], NX0, NX1, s * NY, s * AY, -0.5, 16.0)
    # the aisle's lean-to roof
    bm = bmesh.new()
    y_out, y_in = s * (AY + 0.7), s * NY
    pts = [(NX0, y_out, 15.8), (NX1, y_out, 15.8), (NX1, y_in, 21.6), (NX0, y_in, 21.6)]
    add_prism(bm, [bm.verts.new(P(x, y, z)) for x, y, z in pts], [bm.verts.new(P(x, y, z + 0.4)) for x, y, z in pts])
    finish(f'aisleRoof{s}', bm, M['spCopper'], smooth_sides=False)
gable('naveRoof', M['spCopper'], NX0, NX1, -NY, NY, 32.8, 11.5, 'x', over=0.9)
# the bays: pilaster strips and windows down the aisle and the clerestory, the dwarf gallery under the eaves
for s in (-1, 1):
    for k in range(7):
        x = NX0 + 1.0 + k * (NX1 - NX0 - 2.0) / 6
        blk(f'lesene{s}{k}', M['spTrim'], x - 0.6, x + 0.6, s * AY - s * 0.05, s * AY + s * 0.35, -0.5, 15.6)
        blk(f'leseneHigh{s}{k}', M['spTrim'], x - 0.55, x + 0.55, s * NY - s * 0.05, s * NY + s * 0.3, 21.0, 28.2)
    for k in range(6):
        x = NX0 + 1.0 + (k + 0.5) * (NX1 - NX0 - 2.0) / 6
        opening(x, s * AY, 5.0, 2.2, 5.6, (0, s))
        opening(x, s * NY, 22.4, 2.4, 4.8, (0, s))
    gallery_row(NX0 + 0.6, s * NY, NX1 - 0.6, s * NY, 29.4, (0, s))
    blk(f'galleryLedge{s}', M['spTrim'], NX0, NX1, s * NY - s * 0.05, s * NY + s * 0.55, 28.7, 29.2)
    blk(f'eaveCourse{s}', M['spTrim'], NX0, NX1, s * NY - s * 0.05, s * NY + s * 0.7, 32.2, 32.9)

# ------------------------------------------------------------------ the west block, its domed octagon and the two west towers
WX0, WX1, WY = -71.0, NX0, 15.5
blk('westBlock', M['spStone'], WX0, WX1, -WY, WY, -0.5, 34.0)
gable('westRoof', M['spCopper'], WX0, WX1, -WY, WY, 33.8, 9.5, 'x', over=0.8)
gable_end('westGable', M['spStone'], (WX0, WY), (WX0, -WY), 34.0, 9.5, (-1, 0))
blk('westPlinth', M['spTrim'], WX0 - 0.6, WX1, -WY - 0.6, WY + 0.6, -0.5, 2.0)
c = P(WX0 - 0.08, 0.0, 0.0)
glazed('westPortal', [(c.x, c.y, c.z, 6.0 * S, 11.5 * S, (-1.0, 0.0), 'round')], M['spTrim'], glass=M['shadow'], depth=0.3 * S)
for y in (-9.5, 9.5):
    opening(WX0, y, 7.0, 2.2, 6.0, (-1, 0))
    opening(WX0, y, 21.0, 2.2, 6.0, (-1, 0))
opening(WX0, 0.0, 18.0, 4.6, 8.0, (-1, 0))
gallery_row(WX0, -11.0, WX0, 11.0, 30.2, (-1, 0), step=1.6)
for y in (-WY, WY):
    s = 1 if y > 0 else -1
    for x in (-66.0, -58.0):
        opening(x, y, 8.0, 2.2, 6.0, (0, s))
        opening(x, y, 22.0, 2.2, 6.0, (0, s))
OCT = Matrix.Rotation(math.pi / 8, 4, 'Z')
OX = (WX0 + WX1) / 2


def octagon(name, mat, cx, rf, z0, z1):
    rv = rf / math.cos(math.pi / 8)
    lathe(name, mat, [(rv * S, 0.0), (rv * S, (z1 - z0) * S), (0.0, (z1 - z0) * S)], (0, 0, 0), segs=8, matrix=Matrix.Translation(P(cx, 0.0, z0)) @ OCT)


def oct_dome(name, cx, rf, z0, h):
    rv = rf / math.cos(math.pi / 8)
    prof = [(rv * 1.04 * math.cos(t * math.pi / 2) ** 0.8 * S, h * math.sin(t * math.pi / 2) * S) for t in [k / 10 for k in range(11)]]
    prof[-1] = (0.0, h * S)
    lathe(name, M['spCopper'], prof, (0, 0, 0), segs=8, matrix=Matrix.Translation(P(cx, 0.0, z0)) @ OCT)


def oct_openings(cx, rf, z, w, h, kind='win'):
    for k in range(8):
        a = 2 * math.pi * k / 8
        opening(cx + rf * math.cos(a), rf * math.sin(a), z, w, h, (math.cos(a), math.sin(a)), kind, out=0.12)


octagon('westOctagon', M['spStone'], OX, 6.8, 34.0, 47.5)
oct_openings(OX, 6.8, 37.5, 1.9, 4.2)
for k in range(8):
    a = 2 * math.pi * k / 8
    for j in (-1, 0, 1):
        b = a + j * 0.13
        opening(OX + 6.86 * math.cos(b), 6.86 * math.sin(b) * 1.0, 44.0, 0.75, 1.8, (math.cos(a), math.sin(a)), 'gal', out=0.05)
oct_dome('westDome', OX, 6.8, 47.5, 8.0)
cylinder('westLantern', M['spStone'], 1.3 * S, 3.0 * S, P(OX, 0.0, 55.2), segs=16)
lathe('westLanternCap', M['spCopper'], [(1.6 * S, 0.0), (0.0, 2.2 * S)], P(OX, 0.0, 58.2), segs=16)
for s in (-1, 1):
    tx, ty = -53.5, s * 12.5
    blk(f'westTower{s}', M['spStone'], tx - 4.2, tx + 4.2, ty - 4.2, ty + 4.2, -0.5, 52.0)
    pyramid(f'westTowerRoof{s}', M['spCopper'], P(tx, ty, 0).x, P(tx, ty, 0).y, P(0, 0, 51.8).z, 9.4 * S, 15.0 * S)
    for z in (24.0, 32.0, 40.0, 46.0):
        for nrm in ((0, s), (-1, 0), (1, 0)):
            for o in (-0.9, 0.9):
                ox, oy = (o, 0.0) if nrm[0] == 0 else (0.0, o)
                opening(tx + nrm[0] * 4.2 + ox, ty + nrm[1] * 4.2 + oy, z, 0.8, 2.6, nrm, 'gal')
    blk(f'westTowerCourse{s}', M['spTrim'], tx - 4.5, tx + 4.5, ty - 4.5, ty + 4.5, 51.2, 52.0)

# ------------------------------------------------------------------ the transept and the crossing tower
TX0, TX1, TY = -14.0, 14.0, 27.0
blk('transept', M['spStone'], TX0, TX1, -TY, TY, -0.5, 33.0)
gable('transeptRoof', M['spCopper'], TX0, TX1, -TY, TY, 32.8, 11.5, 'y', over=0.9)
for s in (-1, 1):
    gable_end(f'transeptGable{s}', M['spStone'], (TX0, s * TY), (TX1, s * TY), 33.0, 11.5, (0, s))
    for x in (-6.5, 6.5):
        opening(x, s * TY, 6.0, 2.6, 6.4, (0, s))
        opening(x, s * TY, 19.5, 2.6, 6.4, (0, s))
    opening(0.0, s * TY, 36.0, 2.2, 3.6, (0, s))
    gallery_row(TX0 + 1.0, s * TY, TX1 - 1.0, s * TY, 29.4, (0, s))
    for x in (TX0, TX1):
        nrm = (-1, 0) if x < 0 else (1, 0)
        for y in (s * 20.5,):
            opening(x, y, 8.0, 2.4, 6.0, nrm)
            opening(x, y, 21.0, 2.4, 6.0, nrm)
    for x in (TX0 + 0.3, TX1 - 0.3):
        blk(f'transeptCorner{s}{x}', M['spTrim'], x - 0.7, x + 0.7, s * TY - s * 1.0, s * TY + s * 0.4, -0.5, 32.6)
octagon('crossing', M['spStone'], 0.0, 8.4, 33.0, 51.0)
oct_openings(0.0, 8.4, 38.0, 2.2, 4.8)
for k in range(8):
    a = 2 * math.pi * k / 8
    for j in (-2, -1, 0, 1, 2):
        b = a + j * 0.075
        opening(8.47 * math.cos(b), 8.47 * math.sin(b), 46.5, 0.8, 1.9, (math.cos(a), math.sin(a)), 'gal', out=0.05)
oct_dome('crossingDome', 0.0, 8.4, 51.0, 9.5)
cylinder('crossingLantern', M['spStone'], 1.2 * S, 2.6 * S, P(0.0, 0.0, 60.2), segs=16)
lathe('crossingLanternCap', M['spCopper'], [(1.5 * S, 0.0), (0.0, 2.4 * S)], P(0.0, 0.0, 62.8), segs=16)
bar('crossingCross', M['gold'], P(0.0, 0.0, 65.0), P(0.0, 0.0, 67.6), 0.18 * S)
bar('crossingCrossArm', M['gold'], P(0.0, -0.8, 66.8), P(0.0, 0.8, 66.8), 0.18 * S)

# ------------------------------------------------------------------ the choir, the east towers and the apse
CX0, CX1, CYw = TX1, 32.0, 8.0
blk('choir', M['spStone'], CX0, CX1, -CYw, CYw, -0.5, 33.0)
gable('choirRoof', M['spCopper'], CX0, CX1, -CYw, CYw, 32.8, 11.5, 'x', over=0.9)
gable_end('choirGable', M['spStone'], (CX1, -CYw), (CX1, CYw), 33.0, 11.5, (1, 0))
for s in (-1, 1):
    tx, ty = 23.0, s * 12.6
    blk(f'eastTower{s}', M['spStone'], tx - 4.4, tx + 4.4, ty - 4.4, ty + 4.4, -0.5, 52.5)
    pyramid(f'eastTowerRoof{s}', M['spCopper'], P(tx, ty, 0).x, P(tx, ty, 0).y, P(0, 0, 52.3).z, 9.9 * S, 18.0 * S)
    blk(f'eastTowerCourse{s}', M['spTrim'], tx - 4.7, tx + 4.7, ty - 4.7, ty + 4.7, 51.7, 52.5)
    for z in (14.0, 24.0, 33.0, 40.0, 46.5):
        for nrm in ((0, s), (1, 0), (-1, 0)):
            for o in ((-0.95, 0.95) if z > 30 else (0.0,)):
                ox, oy = (o, 0.0) if nrm[0] == 0 else (0.0, o)
                opening(tx + nrm[0] * 4.4 + ox, ty + nrm[1] * 4.4 + oy, z, 0.85, 2.6, nrm, 'gal' if z > 30 else 'win')
AR = 8.2
lathe('apse', M['spStone'], [(AR * S, 0.0), (AR * S, 30.5 * S), (0.0, 30.5 * S)], P(CX1, 0.0, -0.5), segs=48)
lathe('apseRoof', M['spCopper'], [((AR + 0.8) * S, 0.0), ((AR + 0.8) * S, 0.3 * S), (0.0, 8.5 * S)], P(CX1, 0.0, 30.0), segs=48)
lathe('apseLedge', M['spTrim'], [((AR + 0.5) * S, 0.0), ((AR + 0.5) * S, 0.5 * S), (0.0, 0.5 * S)], P(CX1, 0.0, 25.3), segs=48)
for k in range(28):
    a = -math.pi / 2 + math.pi * (k + 0.5) / 28
    opening(CX1 + (AR + 0.06) * math.cos(a), (AR + 0.06) * math.sin(a), 26.0, 0.8, 1.9, (math.cos(a), math.sin(a)), 'gal', out=0.0)
for a in (-1.0, -0.33, 0.33, 1.0):
    opening(CX1 + (AR + 0.06) * math.cos(a), (AR + 0.06) * math.sin(a), 12.0, 2.2, 6.0, (math.cos(a), math.sin(a)), out=0.0)
    opening(CX1 + (AR + 0.06) * math.cos(a), (AR + 0.06) * math.sin(a), 2.0, 1.6, 2.4, (math.cos(a), math.sin(a)), out=0.0)
for k in range(9):
    a = -math.pi / 2 + math.pi * k / 8
    box(f'apseLesene{k}', M['spTrim'], P(CX1 + (AR + 0.2) * math.cos(a), (AR + 0.2) * math.sin(a), 12.0), (0.5 * S, 1.1 * S, 25.0 * S), rot_z=a, bevel=0.0002)
for s in (-1, 1):
    opening(18.0, s * CYw, 21.0, 2.4, 6.0, (0, s))

windows('galleries', M['shadow'], GAL, depth=0.14 * S)
windows('windowRims', M['spTrim'], RIM, depth=0.1 * S)
windows('windows', M['shadow'], WIN, depth=0.16 * S)

# ------------------------------------------------------------------ the Domnapf, plane trees, visitors
DX, DY = -84.0, -6.0
cylinder('domnapfFoot', M['spBowl'], 1.3 * S, 1.1 * S, P(DX, DY, 0.0), segs=24, r2=1.0 * S)
lathe('domnapf', M['spBowl'], [(r * S, z * S) for r, z in ((0.9, 0.0), (1.9, 0.5), (2.6, 1.15), (2.75, 1.4), (2.45, 1.4), (0.0, 0.9))], P(DX, DY, 1.05), segs=40, smooth=True)
for k, (x, y, h, r) in enumerate(((-30.0, 54.0, 16.0, 7.0), (0.0, 56.0, 15.0, 7.0), (30.0, 52.0, 16.0, 7.5), (58.0, 26.0, 15.0, 7.0), (62.0, -6.0, 15.0, 7.0),
                                  (-62.0, 54.0, 15.0, 6.5), (-92.0, -52.0, 14.0, 6.5), (40.0, -62.0, 14.0, 6.5), (-40.0, -66.0, 14.0, 6.5), (66.0, -36.0, 14.0, 6.5))):
    if rad(x, y) + r < RC:
        c = P(x, y, 0.0)
        tree(f'plane{k}', c.x, c.y, h=h * S, r=r * S, mat='leaf' if k % 2 else 'leafDark', z=Z0)
SC = 1.75 * S / 0.075 * 1.5
k = 0
for _ in range(500):
    zone = rng.random()
    if zone < 0.55:
        x, y = rng.uniform(-104.0, -76.0), rng.uniform(-36.0, 30.0)
    else:
        x, y = rng.uniform(-50.0, 40.0), rng.uniform(-38.0, -31.0)
    if rad(x, y) > RC - 3.0 or Vector((x - DX, y - DY)).length < 4.0:
        continue
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.001)
    k += 1
    if k >= 30:
        break

R = Matrix.Rotation(math.radians(-4.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('speyer-cathedral')
