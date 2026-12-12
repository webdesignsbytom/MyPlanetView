# Lima's Plaza Mayor in the high-quality look (hq.py), laid out in metres (the square drawn smaller than
# it is, its west and south sides left open to the camera): the cathedral's ochre baroque front on its
# atrium, the carved portal of pardon between paired columns, the two tall towers with their open
# belfries in two stages and dark bell-shaped spires; the Archbishop's Palace beside it with its two
# great enclosed wooden balconies and its stone portal; the yellow arcaded houses on the east side
# with their wooden balconies over the portales; the Government Palace on the north side behind its
# black-and-gold railings; the bronze fountain of 1651 with Fame on top, the four lawns with their
# hedges and flower beds, palms, iron lamps and benches; the colonial roofs behind; people.
# Run: blender -b --factory-startup -P lima.py -- lima-1024.png 1024 lima.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import wood_material

setup(top='paving')
rng = random.Random(1535)
S = 0.02
TURN = math.radians(-15.0)

M['cat'] = material('limaCathedral', '#d9b97f', 0.7, vary='#cdab70', vary_scale=20, bump=0.08, bump_scale=220)
M['catTrim'] = material('limaTrim', '#c69e5f', 0.65, vary='#b98f52', vary_scale=20, bump=0.08, bump_scale=220)
M['portal'] = material('limaPortal', '#b98e57', 0.7, vary='#a87f4a', vary_scale=25, bump=0.12, bump_scale=200)
M['spire'] = material('limaSpire', '#4d535c', 0.5, vary='#434951', vary_scale=12, bump=0.1, bump_scale=220)
M['vault'] = material('limaVault', '#ece8de', 0.7, vary='#e0dbd0', vary_scale=20)
M['arch'] = material('arzobispal', '#ead7a3', 0.7, vary='#e0cb94', vary_scale=25, bump=0.05, bump_scale=300)
M['yellow'] = material('amarilloColonial', '#efc24e', 0.72, vary='#e8b844', vary_scale=25, bump=0.05, bump_scale=300)
M['yellow2'] = material('amarilloOcre', '#e9ad45', 0.72, vary='#df9f3b', vary_scale=25, bump=0.05, bump_scale=300)
M['gov'] = material('palacioGobierno', '#d9d2c1', 0.68, vary='#cfc7b4', vary_scale=25, bump=0.05, bump_scale=300)
M['govTrim'] = material('gobiernoTrim', '#b9b2a2', 0.65)
M['balcony'] = wood_material('limaBalcony', '#6a3e22', '#45261a')
M['lattice'] = banded(material('celosiaX', '#3d2416', 0.6, vary='#4a2c1a', vary_scale=40), 'X', 1 / (0.16 * S), 0.8)
M['latticeY'] = banded(material('celosiaY', '#3d2416', 0.6, vary='#4a2c1a', vary_scale=40), 'Y', 1 / (0.16 * S), 0.8)
M['iron'] = material('limaIron', '#1f2124', 0.45, metallic=0.4)
M['recess'] = material('limaRecess', '#3a3631', 0.8)
M['plaza'] = masonry('limaPlaza', '#d6ccb9', '#b3a893', scale=1 / (1.4 * S), rough=0.8, vary='#cfc4ae')
M['tiles'] = banded(material('limaTiles', '#bf6440', 0.7, vary='#ad5636', vary_scale=40, bump=0.2, bump_scale=300), 'Y', 1 / (0.3 * S), 0.3)
M['roofFlat'] = material('limaFlatRoof', '#b2a998', 0.85, vary='#a39a89', vary_scale=30)
M['palm'] = material('palmTrunk', '#8a7458', 0.85, vary='#7a6448', vary_scale=30, bump=0.4, bump_scale=200)
M['frond'] = material('palmFrond', '#4f8a32', 0.7, vary='#5f9a3a', vary_scale=20, sss=0.1)
M['flowerRed'] = material('flowerRed', '#d8443a', 0.7, vary='#e86a4a', vary_scale=40, sss=0.1)
M['flowerYellow'] = material('flowerYellow', '#f0c23a', 0.7, vary='#f4d65a', vary_scale=40, sss=0.1)
M['bulb'] = material('lampBulb', '#fff2c4', 0.3, emission=('#ffe08a', 2.5))


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cube(bm, x, y, z, sx, sy, sz):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


def xy(x, y):
    p = P(x, y, 0)
    return (p.x, p.y)


def vault(name, mat, x0, x1, y0, y1, z0, rise, steps=12):
    """A barrel vault along y over x0..x1, its crown `rise` above z0."""
    bm = bmesh.new()
    xm, hw = (x0 + x1) / 2, (x1 - x0) / 2
    arc = [(xm - hw * math.cos(math.pi * k / steps), z0 + rise * math.sin(math.pi * k / steps)) for k in range(steps + 1)]
    add_prism(bm, [bm.verts.new(P(x, y0, z)) for x, z in arc], [bm.verts.new(P(x, y1, z)) for x, z in arc])
    return finish(name, bm, mat, smooth_sides=False)


BEFORE = set(bpy.data.objects)
WIN, OPEN, DOOR, LAT, LATY = [], [], [], [], []
FIN = bmesh.new()
CROSS = bmesh.new()


def win(x, y, z, w, h, normal, shape='rect', kind=None):
    (WIN if kind is None else kind).append((*xy(x, y), G + z * S, w * S, h * S, normal, shape))


def finial(x, y, z, r=0.45):
    cube(FIN, x, y, z + 0.5 * r, r * 1.3, r * 1.3, r)
    bmesh.ops.create_uvsphere(FIN, u_segments=12, v_segments=8, radius=r * S, matrix=Matrix.Translation(P(x, y, z + r * 1.8)))
    bmesh.ops.create_cone(FIN, cap_ends=True, segments=8, radius1=0.12 * r * S, radius2=0.0, depth=r * 1.4 * S, matrix=Matrix.Translation(P(x, y, z + r * 3.2)))


def cross(x, y, z, h=2.4, w=1.4, t=0.22):
    cube(CROSS, x, y, z + h / 2, t, t, h)
    cube(CROSS, x, y, z + h * 0.68, w, t, t)


# ------------------------------------------------------------------ the square: its paving, the street along its front, the cathedral's atrium
slab('plaza', M['plaza'], [(-46 * S, -2.0), (40 * S, -2.0), (40 * S, 12 * S), (-46 * S, 12 * S)], G - 0.002, G + 0.12 * S, margin=0.012)
slab('street', material('limaStreet', '#5f5c58', 0.85, vary='#56534f', vary_scale=40), [(-2.0, -54 * S), (2.0, -54 * S), (2.0, -46 * S), (-2.0, -46 * S)], G - 0.002, G + 0.16 * S, margin=0.012)
for k, x in enumerate(range(-60, 61, 6)):              # the street's centre line
    slab(f'streetLine{k}', M['white'], [((x - 1.5) * S, -50.15 * S), ((x + 1.5) * S, -50.15 * S), ((x + 1.5) * S, -49.85 * S), ((x - 1.5) * S, -49.85 * S)], G, G + 0.18 * S, margin=0.02)
YB = 18.0                                             # the back row's fronts
block('atrium', M['catTrim'], -5.0, 39.0, 10.5, YB + 1.0, -0.3, 1.2)
for k in range(3):
    block(f'atriumStep{k}', M['catTrim'], 11.0 - k * 0.0, 23.0, 10.5 - 0.6 * (k + 1), 10.5 - 0.6 * k, -0.3, 1.2 - 0.4 * (k + 1))
for x in range(-4, 40, 3):                            # the atrium's low wall with its posts, the steps left open
    if 10.0 < x < 24.0:
        continue
    block(f'atriumPost{x}', M['cat'], x - 0.35, x + 0.35, 10.6, 11.3, 1.2, 2.6)
    finial(x, 10.95, 2.6, 0.32)
block('atriumRailL', M['cat'], -4.6, 10.4, 10.75, 11.15, 1.2, 2.1)
block('atriumRailR', M['cat'], 23.6, 38.6, 10.75, 11.15, 1.2, 2.1)

# ------------------------------------------------------------------ the cathedral: the front between the towers, its portal of pardon, the nave's vaults
FX0, FX1 = 5.0, 29.0
block('front', M['cat'], FX0, FX1, YB, YB + 6.0, 1.0, 26.0)
block('frontCornice', M['catTrim'], FX0 - 0.4, FX1 + 0.4, YB - 0.5, YB + 6.0, 25.2, 26.2)
block('frontBand', M['catTrim'], FX0, FX1, YB - 0.3, YB + 6.0, 13.2, 13.8)
for x in (FX0 + 0.5, 10.6, 23.4, FX1 - 0.5):
    block(f'frontPilaster{x}', M['catTrim'], x - 0.45, x + 0.45, YB - 0.4, YB + 0.5, 1.2, 25.2)
gable = [(6.5, 0.0), (6.5, 0.8), (5.6, 1.4), (4.2, 1.8)] + [(4.2 * math.cos(math.pi * k / 10), 1.8 + 3.6 * math.sin(math.pi * k / 10)) for k in range(1, 10)] + \
        [(-4.2, 1.8), (-5.6, 1.4), (-6.5, 0.8), (-6.5, 0.0)]
for nm, mat, k, d0, d1 in (('crestTrim', M['catTrim'], 1.0, YB - 0.45, YB + 1.0), ('crest', M['cat'], 0.88, YB - 0.55, YB + 0.9)):
    bm = bmesh.new()
    pts = [(u * k, v * k + (1 - k) * 0.7) for u, v in gable]
    add_prism(bm, [bm.verts.new(P(17.0 + u, d0, 26.2 + v)) for u, v in pts], [bm.verts.new(P(17.0 + u, d1, 26.2 + v)) for u, v in pts])
    finish('front' + nm, bm, mat, smooth_sides=False)
cross(17.0, YB + 0.2, 31.6, h=2.8, w=1.6)
for x in (11.2, 22.8):
    finial(x, YB - 0.1, 26.2, 0.5)
win(17.0, YB - 0.55, 28.0, 1.5, 1.5, (0, -1), 'round', OPEN)
# the portal of pardon: a carved retablo in two storeys of paired columns round the great arched door
block('retablo', M['portal'], 11.6, 22.4, YB - 0.7, YB, 1.2, 23.4)
block('retabloEntab1', M['catTrim'], 11.3, 22.7, YB - 1.4, YB, 11.0, 12.0)
block('retabloEntab2', M['catTrim'], 12.3, 21.7, YB - 1.2, YB, 19.6, 20.4)
for x in (12.4, 13.8, 20.2, 21.6):
    column(f'col1_{x}', M['catTrim'], *xy(x, YB - 1.15), G + 1.2 * S, 9.8 * S, 0.42 * S, segs=14)
for x in (13.4, 20.6):
    column(f'col2_{x}', M['catTrim'], *xy(x, YB - 0.95), G + 12.0 * S, 7.6 * S, 0.34 * S, segs=14)
for x in (12.4, 13.8, 20.2, 21.6):
    finial(x, YB - 1.15, 12.0, 0.36)
win(17.0, YB - 0.7, 1.2, 4.2, 8.2, (0, -1), 'round', DOOR)
win(17.0, YB - 0.7, 13.6, 2.2, 4.6, (0, -1), 'round', OPEN)
win(17.0, YB - 0.7, 20.8, 1.4, 2.0, (0, -1), 'round', OPEN)
for x in (8.0, 26.0):                                 # the side portals and their windows
    block(f'sidePortal{x}', M['portal'], x - 2.3, x + 2.3, YB - 0.5, YB, 1.2, 10.6)
    win(x, YB - 0.5, 1.2, 2.8, 6.2, (0, -1), 'round', DOOR)
    win(x, YB - 0.3, 15.6, 1.6, 3.6, (0, -1), 'round')
    for dx in (-1.85, 1.85):
        column(f'sideCol{x}{dx}', M['catTrim'], *xy(x + dx, YB - 0.7), G + 1.2 * S, 8.8 * S, 0.3 * S, segs=12)
# the nave behind, its windows on the side the camera sees, its vaults and little lanterns
block('nave', M['cat'], 6.0, 28.0, YB + 6.0, 52.0, -0.3, 21.0)
block('naveCornice', M['catTrim'], 5.6, 28.4, YB + 6.0, 52.4, 20.4, 21.2)
vault('naveVault', M['vault'], 6.3, 27.7, YB + 6.0, 52.0, 21.2, 3.2)
for y in (32.0, 40.0, 48.0):
    win(6.0, y, 14.0, 1.6, 3.6, (-1, 0), 'round')
    block(f'buttress{y}', M['cat'], 4.6, 6.0, y + 2.6, y + 4.0, -0.3, 18.0)
for y in (30.0, 41.0):
    cylinder(f'lantern{y}', M['vault'], 1.3 * S, 1.6 * S, P(17.0, y, 24.0), segs=12)
    lathe(f'lanternDome{y}', M['vault'], [(1.45 * S, 0), (1.1 * S, 0.8 * S), (0.0, 1.3 * S)], P(17.0, y, 25.6), segs=12, smooth=True)

# the two towers: the plain shaft, the two open stages of the belfry, the bell-shaped spire
for side, (x0, x1) in (('L', (-4.0, 5.0)), ('R', (29.0, 38.0))):
    y0, y1 = YB - 2.0, YB + 7.0
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    block(f'tower{side}', M['cat'], x0, x1, y0, y1, 1.0, 30.0)
    block(f'towerPlinth{side}', M['catTrim'], x0 - 0.3, x1 + 0.3, y0 - 0.3, y1, 1.0, 2.4)
    for z in (13.2, 22.0):
        block(f'towerBand{side}{z}', M['catTrim'], x0 - 0.2, x1 + 0.2, y0 - 0.2, y1 + 0.2, z, z + 0.6)
    block(f'towerCornice{side}', M['catTrim'], x0 - 0.7, x1 + 0.7, y0 - 0.7, y1 + 0.7, 29.6, 30.8)
    for z in (6.0, 17.0, 25.0):
        win(xm, y0, z, 1.0, 2.2, (0, -1), 'round')
        win(x0, ym, z, 1.0, 2.2, (-1, 0), 'round')
    for stage, (b, za, zb, n) in enumerate(((0.8, 30.8, 38.6, 2), (2.0, 39.6, 44.6, 1))):
        bx0, bx1, by0, by1 = x0 + b, x1 - b, y0 + b, y1 - b
        PIER = bmesh.new()
        w = 1.1
        cols = [bx0 + w / 2, bx1 - w / 2] + ([(bx0 + bx1) / 2] if n == 2 else [])
        rows_ = [by0 + w / 2, by1 - w / 2] + ([(by0 + by1) / 2] if n == 2 else [])
        for px in cols:
            for py in rows_:
                if px in (bx0 + w / 2, bx1 - w / 2) or py in (by0 + w / 2, by1 - w / 2):
                    cube(PIER, px, py, (za + zb - 2.0) / 2, w, w, zb - 2.0 - za)
        finish(f'belfryPiers{side}{stage}', PIER, M['cat'], smooth_sides=False)
        a = ((bx1 - bx0) / n - w) / 2
        for nm, pts in (('F', [(bx0, by0), ((bx0 + bx1) / 2, by0), (bx1, by0)] if n == 2 else [(bx0, by0), (bx1, by0)]),
                        ('B', [(bx1, by1), ((bx0 + bx1) / 2, by1), (bx0, by1)] if n == 2 else [(bx1, by1), (bx0, by1)]),
                        ('L', [(bx0, by1 - w), (bx0, (by0 + by1) / 2), (bx0, by0 + w)] if n == 2 else [(bx0, by1 - w), (bx0, by0 + w)]),
                        ('R', [(bx1, by0 + w), (bx1, (by0 + by1) / 2), (bx1, by1 - w)] if n == 2 else [(bx1, by0 + w), (bx1, by1 - w)])):
            arcade_path(f'belfryArch{side}{stage}{nm}', M['cat'], [xy(*p) for p in pts], w * S, G + (zb - 2.0) * S, 2.0 * S, a * S)
        block(f'belfryFloor{side}{stage}', M['cat'], bx0, bx1, by0, by1, za, za + 0.5)
        block(f'belfryCornice{side}{stage}', M['catTrim'], bx0 - 0.5, bx1 + 0.5, by0 - 0.5, by1 + 0.5, zb, zb + 1.0)
        for fx in (bx0 - 0.2, bx1 + 0.2):
            for fy in (by0 - 0.2, by1 + 0.2):
                finial(fx, fy, zb + 1.0, 0.5 if stage == 0 else 0.4)
        lathe(f'bell{side}{stage}', M['bronze'], [(r * S, z * S) for r, z in ((1.1, 0.0), (1.0, 0.2), (0.75, 0.8), (0.55, 1.6), (0.35, 1.9), (0.0, 2.0))],
              P(xm, ym, zb - 4.0), segs=16, smooth=True)
    lathe(f'spire{side}', M['spire'], [(r * S, z * S) for r, z in ((3.3, 0.0), (3.3, 0.5), (3.0, 1.6), (2.2, 3.4), (1.2, 5.2), (0.5, 6.8), (0.25, 7.8), (0.0, 8.3))],
          P(xm, ym, 45.6), segs=8, smooth=False)
    lathe(f'spireBall{side}', M['gold'], [(0.0, 0), (0.45 * S, 0.3 * S), (0.0, 0.8 * S)], P(xm, ym, 53.6), segs=12, smooth=True)
    cross(xm, ym, 54.3, h=2.6, w=1.4, t=0.2)

# ------------------------------------------------------------------ the Archbishop's Palace: three storeys, the stone portal, the two great wooden balconies
AX0, AX1 = -44.0, -6.0
AH = 17.0
block('palace', M['arch'], AX0, AX1, YB, YB + 20.0, -0.3, AH)
block('palaceBase', M['catTrim'], AX0 - 0.15, AX1 + 0.15, YB - 0.15, YB + 20.0, -0.3, 1.0)
for z in (5.6, 11.2):
    block(f'palaceBand{z}', M['catTrim'], AX0 - 0.2, AX1, YB - 0.25, YB + 20.0, z, z + 0.45)
block('palaceCornice', M['catTrim'], AX0 - 0.45, AX1, YB - 0.5, YB + 20.0, AH - 0.7, AH + 0.2)
block('palaceParapet', M['arch'], AX0 - 0.2, AX1, YB - 0.2, YB + 20.0, AH + 0.2, AH + 1.4)
block('palaceRoof', M['roofFlat'], AX0 + 0.3, AX1 - 0.3, YB + 0.3, YB + 19.7, AH + 0.2, AH + 0.4)
for x in (AX0 + 0.3, AX1 - 0.3):
    block(f'palaceQuoin{x}', M['catTrim'], x - 0.6, x + 0.6, YB - 0.3, YB + 0.6, 1.0, AH - 0.7)
PC = -25.0                                            # the portal
block('palacePortal', M['portal'], PC - 3.6, PC + 3.6, YB - 0.7, YB, -0.3, 13.0)
for dx in (-2.6, 2.6):
    column(f'portalCol{dx}', M['catTrim'], *xy(PC + dx, YB - 1.1), G + 0.6 * S, 10.0 * S, 0.4 * S, segs=14)
block('portalEntab', M['catTrim'], PC - 3.9, PC + 3.9, YB - 1.5, YB, 10.6, 11.6)
pd = [(3.9, 0.0), (3.9, 0.6), (2.6, 1.6)] + [(2.6 * math.cos(math.pi * k / 8), 1.6 + 2.2 * math.sin(math.pi * k / 8)) for k in range(1, 8)] + [(-2.6, 1.6), (-3.9, 0.6), (-3.9, 0.0)]
bm = bmesh.new()
add_prism(bm, [bm.verts.new(P(PC + u, YB - 1.0, 11.6 + v)) for u, v in pd], [bm.verts.new(P(PC + u, YB + 0.2, 11.6 + v)) for u, v in pd])
finish('portalCrest', bm, M['portal'], smooth_sides=False)
win(PC, YB - 0.7, 0.0, 3.2, 6.8, (0, -1), 'round', DOOR)
win(PC, YB - 0.7, 7.6, 1.4, 2.4, (0, -1), 'rect')
for k, bc in enumerate((-36.0, -14.0)):               # the balconies: a carved box on corbels, latticed panels, a little roof
    b0, b1 = bc - 5.2, bc + 5.2
    block(f'balconyApron{k}', M['balcony'], b0, b1, YB - 1.7, YB, 5.6, 6.3)
    block(f'balconyBox{k}', M['balcony'], b0, b1, YB - 1.6, YB, 6.3, 10.6)
    block(f'balconyTop{k}', M['balcony'], b0 - 0.25, b1 + 0.25, YB - 1.95, YB, 10.6, 11.2)
    block(f'balconyRoof{k}', M['iron'], b0 - 0.2, b1 + 0.2, YB - 1.85, YB, 11.2, 11.35)
    for j in range(7):
        u = b0 + (b1 - b0) * (j + 0.5) / 7
        LAT.append((*xy(u, YB - 1.6), G + 7.2 * S, 1.15 * S, 2.9 * S, (0, -1), 'rect'))
        bar(f'corbel{k}{j}', M['balcony'], P(u, YB, 3.8), P(u, YB - 1.5, 5.6), 0.35 * S)
    for x_ in (b0, b1):
        LATY.append((*xy(x_, YB - 0.8), G + 7.2 * S, 1.0 * S, 2.9 * S, (-1 if x_ == b0 else 1, 0), 'rect'))
for j in range(9):                                    # the palace's windows: barred below, tall above
    x = AX0 + (AX1 - AX0) * (j + 0.5) / 9
    if abs(x - PC) < 4.5:
        continue
    win(x, YB, 1.8, 1.4, 2.6, (0, -1))
    if min(abs(x + 36.0), abs(x + 14.0)) > 5.6:
        win(x, YB, 6.8, 1.3, 3.0, (0, -1))
    win(x, YB, 12.3, 1.3, 2.6, (0, -1))
for y in (22.0, 27.0, 32.0, 36.0):
    for z in (1.8, 6.8, 12.3):
        win(AX0, y, z, 1.3, 2.6, (-1, 0))

# ------------------------------------------------------------------ the east side: yellow houses over their portales, wooden balconies
BAL = bmesh.new()


def portales(name, x_face, y0, y1, h, mat, depth=14.0):
    """Arcaded houses along x = x_face, the arcade facing -x into the square."""
    xb = x_face + depth
    n = max(2, int(round((y1 - y0) / 4.4)))
    arcade_path(name + 'Arcade', mat, [xy(x_face, y0 + (y1 - y0) * i / n) for i in range(n + 1)], 1.0 * S, G, 5.4 * S, 1.6 * S, normal_side=-1)
    block(name + 'Back', mat, x_face + 3.4, xb, y0, y1, -0.3, 5.4)
    block(name + 'Upper', mat, x_face, xb, y0, y1, 5.4, h)
    block(name + 'Band', M['white'], x_face - 0.2, xb, y0 - 0.1, y1 + 0.1, 5.2, 5.8)
    block(name + 'Cornice', M['white'], x_face - 0.4, xb, y0 - 0.2, y1 + 0.2, h - 0.5, h + 0.2)
    block(name + 'Parapet', mat, x_face - 0.15, xb, y0 - 0.1, y1 + 0.1, h + 0.2, h + 1.1)
    block(name + 'Roof', M['roofFlat'], x_face + 0.3, xb - 0.3, y0 + 0.3, y1 - 0.3, h + 0.2, h + 0.4)
    block(name + 'Ceiling', M['white'], x_face + 0.5, x_face + 3.4, y0 + 0.05, y1 - 0.05, 5.1, 5.4)
    for i in range(n):
        y = y0 + (y1 - y0) * (i + 0.5) / n
        DOOR.append((*xy(x_face + 3.35, y), G, 1.7 * S, 3.2 * S, (-1, 0), 'rect'))
    m = max(2, int((y1 - y0) / 4.0))
    for i in range(m):
        y = y0 + (y1 - y0) * (i + 0.5) / m
        if i % 2 == 0 and h > 11.0:                   # an enclosed balcony over every other bay
            cube(BAL, x_face - 0.7, y, 6.3, 1.4, 3.2, 0.5)
            cube(BAL, x_face - 0.65, y, 8.0, 1.3, 3.0, 3.0)
            cube(BAL, x_face - 0.75, y, 9.7, 1.6, 3.4, 0.4)
            LATY.append((*xy(x_face - 1.32, y), G + 6.9 * S, 2.2 * S, 2.4 * S, (-1, 0), 'rect'))
        else:
            win(x_face, y, 6.6, 1.2, 2.6, (-1, 0))
        for z in range(10, int(h - 3), 4):
            win(x_face, y, z + 0.2, 1.2, 2.4, (-1, 0))
    for u in (0.3, 0.7):
        for z in range(6, int(h - 3), 4):
            win(x_face + depth * u, y0, z + 0.6, 1.2, 2.4, (0, -1))


for k, (y0, y1, h, mat) in enumerate(((-38.0, -22.0, 14.0, M['yellow']), (-22.0, -6.0, 15.5, M['yellow2']), (-6.0, 10.0, 13.5, M['yellow']))):
    portales(f'east{k}', 41.0, y0, y1, h, mat)
finish('balconies', BAL, M['balcony'], smooth_sides=False)

# ------------------------------------------------------------------ the Government Palace on the north side, behind its railings
GX0, GX1, GY0, GY1 = -62.0, -48.0, -30.0, 14.0
GH = 15.0
block('gov', M['gov'], GX0, GX1, GY0, GY1, -0.3, GH)
block('govBase', M['govTrim'], GX0 - 0.2, GX1 + 0.2, GY0 - 0.2, GY1, -0.3, 3.0)
for z in (6.0, 10.6):
    block(f'govBand{z}', M['govTrim'], GX0 - 0.2, GX1 + 0.2, GY0 - 0.2, GY1, z, z + 0.4)
block('govCornice', M['govTrim'], GX0 - 0.5, GX1 + 0.5, GY0 - 0.5, GY1, GH - 0.6, GH + 0.2)
block('govParapet', M['gov'], GX0 - 0.2, GX1 + 0.2, GY0 - 0.2, GY1, GH + 0.2, GH + 1.2)
hip_roof('govRoof', M['slate'], P((GX0 + GX1) / 2, 0, 0).x, P(0, (GY0 + GY1) / 2, 0).y, G + (GH + 0.2) * S, (GX1 - GX0 - 2.0) * S, (GY1 - GY0 - 2.0) * S, 3.2 * S, over=0.0)
block('govPavilion', M['gov'], GX0 + 2.0, GX1 - 2.0, GY0 - 1.2, GY0, -0.3, GH + 2.4)
outline = [(-5.6, 0.0), (5.6, 0.0), (0.0, 2.6)]
bm = bmesh.new()
add_prism(bm, [bm.verts.new(P((GX0 + GX1) / 2 + u, GY0 - 1.3, GH + 2.4 + v)) for u, v in outline], [bm.verts.new(P((GX0 + GX1) / 2 + u, GY0 + 0.5, GH + 2.4 + v)) for u, v in outline])
finish('govPediment', bm, M['govTrim'], smooth_sides=False)
for x in (GX0 + 3.2, (GX0 + GX1) / 2, GX1 - 3.2):
    win(x, GY0 - 1.2, 3.6 if x != (GX0 + GX1) / 2 else 0.0, 1.6 if x != (GX0 + GX1) / 2 else 2.6, 2.4 if x != (GX0 + GX1) / 2 else 4.6, (0, -1), 'round', None if x != (GX0 + GX1) / 2 else DOOR)
    win(x, GY0 - 1.2, 7.4, 1.5, 2.6, (0, -1), 'round')
    win(x, GY0 - 1.2, 11.6, 1.4, 2.4, (0, -1))
for j in range(10):
    y = GY0 + 1.5 + (GY1 - GY0 - 3.0) * (j + 0.5) / 10
    for nx, xf in ((1, GX1), (-1, GX0)):
        win(xf, y, 3.6, 1.4, 2.2, (nx, 0), 'round')
        win(xf, y, 7.4, 1.4, 2.6, (nx, 0), 'round')
        win(xf, y, 11.6, 1.3, 2.3, (nx, 0))
RAIL = bmesh.new()                                    # the railings: black bars with gilded tips, stone piers at the gates
TIPS = bmesh.new()
y = GY0 - 2.0
while y < GY1:
    cube(RAIL, -44.0, y, 1.5, 0.12, 0.12, 3.0)
    bmesh.ops.create_cone(TIPS, cap_ends=True, segments=6, radius1=0.14 * S, radius2=0.0, depth=0.5 * S, matrix=Matrix.Translation(P(-44.0, y, 3.25)))
    y += 0.45
for z in (0.4, 2.6):
    cube(RAIL, -44.0, (GY0 - 2.0 + GY1) / 2, z, 0.14, GY1 - GY0 + 2.0, 0.14)
for y in (GY0 - 2.0, -8.0, GY1):
    block(f'gatePier{y}', M['govTrim'], -44.8, -43.2, y - 0.8, y + 0.8, -0.3, 4.2)
    finial(-44.0, y, 4.2, 0.5)
finish('railings', RAIL, M['iron'], smooth_sides=False)
finish('railTips', TIPS, M['gold'], smooth_sides=False)

# ------------------------------------------------------------------ the old town's houses behind, flat-roofed, a few with balconies
BACK = [(-42.0, -26.0, 40.0, 54.0, 11.0, M['yellow2']), (-24.0, -8.0, 40.0, 58.0, 12.5, M['arch']), (29.5, 40.0, 26.0, 48.0, 11.0, M['yellow']),
        (41.0, 55.0, 12.0, 30.0, 12.0, M['yellow2']), (-62.0, -48.0, 16.0, 34.0, 11.0, M['gov'])]
for k, (x0, x1, y0, y1, h, mat) in enumerate(BACK):
    block(f'back{k}', mat, x0, x1, y0, y1, -0.3, h)
    block(f'backCornice{k}', M['white'], x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.3, h - 0.5, h + 0.2)
    block(f'backRoof{k}', M['roofFlat'], x0 + 0.3, x1 - 0.3, y0 + 0.3, y1 - 0.3, h + 0.2, h + 0.4)
    for u in (0.25, 0.5, 0.75):
        for z in range(2, int(h - 2), 4):
            win(x0, y0 + (y1 - y0) * u, z, 1.2, 2.2, (-1, 0))

# ------------------------------------------------------------------ the fountain, the lawns and their hedges and flower beds, palms, lamps, benches
FX, FY = -3.0, -12.0
fz = 0.12
lathe('fountainStep', M['catTrim'], [(8.4 * S, 0), (8.4 * S, 0.4 * S), (7.6 * S, 0.4 * S), (7.6 * S, 0.8 * S), (0.0, 0.8 * S)], P(FX, FY, fz - 0.3), segs=8)
annulus('fountainBasin', M['catTrim'], 6.6 * S, 5.9 * S, G + (fz + 0.4) * S, G + (fz + 1.6) * S, segs=8, center=xy(FX, FY))
cylinder('fountainWater', M['water'], 6.0 * S, 1.0 * S, P(FX, FY, fz + 0.4), segs=8)
prof = [(1.3, 0.0), (1.0, 0.7), (0.7, 1.6), (0.55, 2.4), (0.7, 2.6), (2.6, 2.9), (2.85, 3.3), (2.6, 3.35), (0.5, 3.4), (0.42, 4.6), (0.55, 4.7), (1.5, 4.95), (1.6, 5.25),
        (1.4, 5.3), (0.38, 5.35), (0.32, 6.0), (0.55, 6.15), (0.3, 6.5), (0.3, 6.8), (0.0, 6.9)]
lathe('fountainBronze', M['bronze'], [(r * S, z * S) for r, z in prof], P(FX, FY, fz + 1.4), segs=24, smooth=True)
for nm, rr, zz in (('lowerPool', 2.5, 3.25), ('upperPool', 1.35, 5.2)):
    cylinder(f'fountain{nm}', M['water'], rr * S, 0.06 * S, P(FX, FY, fz + 1.4 + zz - 0.05), segs=24)
FZ = fz + 1.4 + 6.9                                   # Fame on top: her robe, her wings, her trumpet
lathe('fameBody', M['bronze'], [(r * S, z * S) for r, z in ((0.45, 0.0), (0.4, 0.6), (0.25, 1.3), (0.3, 1.6), (0.0, 1.75))], P(FX, FY, FZ), segs=12, smooth=True)
for s in (-1, 1):
    bm = bmesh.new()
    wing = [P(FX + s * 0.15, FY + 0.15, FZ + 1.2), P(FX + s * 0.9, FY + 0.35, FZ + 1.6), P(FX + s * 0.75, FY + 0.45, FZ + 2.4), P(FX + s * 0.3, FY + 0.25, FZ + 1.9)]
    add_prism(bm, [bm.verts.new(q) for q in wing], [bm.verts.new(q + Vector((0, 0.06 * S, 0))) for q in wing])
    finish(f'fameWing{s}', bm, M['bronze'], smooth_sides=False)
tube('fameTrumpet', M['bronze'], [P(FX, FY - 0.2, FZ + 1.5), P(FX - 0.2, FY - 0.6, FZ + 1.9), P(FX - 0.4, FY - 1.0, FZ + 2.3)], 0.06 * S)
for k in range(8):                                    # the jets falling from the lower bowl
    a = 2 * math.pi * (k + 0.5) / 8
    tube(f'jet{k}', M['water'], [P(FX + 2.8 * math.cos(a), FY + 2.8 * math.sin(a), fz + 4.6), P(FX + 3.4 * math.cos(a), FY + 3.4 * math.sin(a), fz + 3.4),
                                   P(FX + 3.7 * math.cos(a), FY + 3.7 * math.sin(a), fz + 1.5)], 0.09 * S)

LAWN_IN, LAWN_W, RING = 3.2, 29.0, 11.0
HEDGE, BEDR, BEDY = [], [], []
for sx in (-1, 1):
    for sy in (-1, 1):
        LAWN_D = 28.0 if sy < 0 else 20.0
        a0, a1 = math.asin(LAWN_IN / RING), math.acos(LAWN_IN / RING)
        quad = [(LAWN_IN, LAWN_D), (LAWN_W, LAWN_D), (LAWN_W, LAWN_IN)] + [(RING * math.cos(a), RING * math.sin(a)) for a in [a0 + (a1 - a0) * k / 10 for k in range(11)]]
        pts = [xy(FX + sx * u, FY + sy * v) for u, v in quad]
        if sx * sy < 0:
            pts.reverse()
        slab(f'lawn{sx}{sy}', M['lawn'], pts, G, G + (fz + 0.3) * S, margin=0.02)
        edges = [((LAWN_IN, LAWN_D), (LAWN_W, LAWN_D)), ((LAWN_W, LAWN_D), (LAWN_W, LAWN_IN)), ((LAWN_W, LAWN_IN), (RING * math.cos(a0), RING * math.sin(a0))),
                 ((LAWN_IN, RING * math.sin(a1)), (LAWN_IN, LAWN_D))]
        cu, cv = (LAWN_IN + LAWN_W) / 2, (LAWN_IN + LAWN_D) / 2
        for (u0, v0), (u1, v1) in edges:
            n = int(math.hypot(u1 - u0, v1 - v0) / 0.85)
            for i in range(n + 1):
                t = i / max(n, 1)
                u, v = u0 + (u1 - u0) * t, v0 + (v1 - v0) * t
                d = math.hypot(cu - u, cv - v)
                u, v = u + (cu - u) / d * 0.55, v + (cv - v) / d * 0.55
                HEDGE.append((P(FX + sx * u, FY + sy * v, fz + 0.7), 0.6 * S, 0.8))
        bx, by = FX + sx * 16.5, FY + sy * (LAWN_D + 3.0) / 2
        for i in range(90):
            a, rr = rng.uniform(0, 2 * math.pi), 3.4 * math.sqrt(rng.random())
            (BEDR if rng.random() < 0.65 else BEDY).append((P(bx + rr * math.cos(a), by + rr * math.sin(a) * 0.75, fz + 0.45), 0.5 * S, 0.7))
blob_cloud('hedges', M['leafDark'], HEDGE)
blob_cloud('bedsRed', M['flowerRed'], BEDR)
blob_cloud('bedsYellow', M['flowerYellow'], BEDY)


def palm(name, x, y, z, h, lean):
    pts = [P(x, y, z), P(x + lean * 0.3, y, z + h * 0.35), P(x + lean * 0.75, y + lean * 0.1, z + h * 0.7), P(x + lean, y + lean * 0.15, z + h)]
    tube(name + 'Trunk', M['palm'], pts, 0.32 * S)
    top = pts[-1]
    bm = bmesh.new()
    for kk in range(10):
        a = 2 * math.pi * kk / 10 + 0.2
        ca, sa = math.cos(a), math.sin(a)
        prev = None
        for q in range(5):
            t = q / 4
            r = 4.2 * t
            dz = 0.9 * t - 2.6 * t * t
            w = 0.7 * math.sin(math.pi * min(0.95, t * 0.85 + 0.12))
            c = Vector((top.x + ca * r * S, top.y + sa * r * S, top.z + dz * S))
            side = Vector((-sa * w * S, ca * w * S, 0))
            pair = (bm.verts.new(c - side), bm.verts.new(c + side))
            if prev:
                bm.faces.new((prev[0], prev[1], pair[1], pair[0]))
            prev = pair
    finish(name + 'Fronds', bm, M['frond'], smooth_all=True)


for k, (x, y) in enumerate(((FX - 31.0, FY - 30.0), (FX + 31.0, FY - 30.0), (FX - 33.0, FY + 8.0), (FX - 13.0, FY - 32.0), (FX + 14.0, FY - 32.0))):
    palm(f'palm{k}', x, y, fz, rng.uniform(13.0, 15.5), rng.uniform(-0.8, 0.8))
LAMPS = bmesh.new()
for k, (x, y) in enumerate(((FX - 11.0, FY - 11.0), (FX + 11.0, FY - 11.0), (FX - 11.0, FY + 11.0), (FX + 11.0, FY + 11.0), (FX - 1.5, FY - 31.0), (FX + 1.5, FY + 19.0), (FX - 32.0, FY + 1.5), (FX + 32.0, FY - 1.5))):
    cylinder(f'lampPost{k}', M['iron'], 0.14 * S, 4.4 * S, P(x, y, fz), segs=8, r2=0.09 * S)
    for a in (0.0, 2.1, 4.2):
        q = P(x + 0.7 * math.cos(a), y + 0.7 * math.sin(a), fz + 4.2)
        bar(f'lampArm{k}{a:.0f}', M['iron'], P(x, y, fz + 4.3), q, 0.08 * S)
        bmesh.ops.create_icosphere(LAMPS, subdivisions=2, radius=0.32 * S, matrix=Matrix.Translation(q + Vector((0, 0, 0.3 * S))))
finish('lampGlobes', LAMPS, M['bulb'], smooth_all=True)
for k, (x, y, rot) in enumerate(((FX - 7.0, FY - 20.0, 0.0), (FX + 7.0, FY - 20.0, 0.0), (FX - 20.0, FY + 7.5, math.pi / 2), (FX + 20.0, FY - 7.5, math.pi / 2), (FX - 7.0, FY + 19.0, 0.0))):
    block(f'bench{k}', M['wood'], x - (1.0 if rot == 0 else 0.3), x + (1.0 if rot == 0 else 0.3), y - (0.3 if rot == 0 else 1.0), y + (0.3 if rot == 0 else 1.0), fz + 0.4, fz + 0.55)

finish('finials', FIN, M['cat'], smooth_sides=False)
finish('crosses', CROSS, M['iron'], smooth_sides=False)
glazed('windows', WIN, M['white'], depth=0.08 * S)
windows('openings', M['recess'], OPEN, depth=0.12 * S)
glazed('doors', DOOR, M['catTrim'], glass=M['door'], depth=0.12 * S, bars=False)
windows('lattice', M['lattice'], LAT, depth=0.1 * S)
windows('latticeY', M['latticeY'], LATY, depth=0.1 * S)

# ------------------------------------------------------------------ people on the square and the atrium
SPOTS = [(FX - 9.0, FY - 16.0), (FX + 5.0, FY - 15.0), (FX + 12.0, FY - 3.0), (FX - 14.0, FY + 2.0), (FX + 2.0, FY - 30.0), (FX - 20.0, FY - 30.0), (FX + 20.0, FY - 28.0),
         (FX + 36.0, FY - 6.0), (FX + 37.0, FY + 10.0), (FX + 33.0, FY - 18.0), (15.0, 8.0), (19.0, 7.0), (12.0, 12.5), (24.0, 13.0), (-20.0, 12.0), (-28.0, 13.5),
         (-38.0, -18.0), (-39.0, 4.0), (FX + 1.0, FY + 14.0), (FX - 4.0, FY - 43.0), (FX + 14.0, FY - 44.0), (-30.0, -57.0), (8.0, -58.0), (24.0, -56.0),
         (-12.0, -60.0), (34.0, -44.0), (-40.0, -42.0), (-22.0, -43.0)]
for k, (x, y) in enumerate(SPOTS):
    z = 1.2 if (-5.0 < x < 39.0 and 11.0 < y < YB + 1.0) else fz
    c = P(x, y, z)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=c.z, scale=0.57)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('lima')
