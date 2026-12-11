# The Grand Palace in Bangkok in the high-quality look (hq.py), laid out in metres (drawn closer
# together, to fit): the Temple of the Emerald Buddha. On the upper terrace of white marble, behind its
# balustrade and stairs: the golden bell of the Phra Si Rattana Chedi on its stepped rings, its lotus
# band, the little pavilion of columns over the bell and the rings of its spire; the Phra Mondop, the
# square library on its high base, its walls of green glass mosaic, gold columns and doors, under its
# tiered green and gold roof and needle; the Royal Pantheon, a cross of white walls under tier on tier
# of orange roofs edged in green, with gilded gables, naga boards and the horned chofa finials, and its
# corn-cob prang; two little gilded chedis. Below, on the grey granite of the courtyard, the ordination
# hall of the Emerald Buddha: its white walls and gold-framed doors and windows behind a colonnade of
# gold pillars, on a base banded in gold, under its three-tiered roof, inside its low white wall with
# the boundary stones; trees in the courtyard, and people.
# Run: blender -b --factory-startup -P grand-palace-bangkok.py -- grand-palace-bangkok-1024.png 1024 grand-palace-bangkok.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1782)
S = 0.03                # metres to the tile's units
RC = (PLINTH_R - 0.04) / S
Z0 = G
TERR = 2.6              # the upper terrace's top

M['gpGold'] = material('gpGold', '#dfaa36', 0.3, vary='#f0c454', vary_scale=90, bump=0.25, bump_scale=900, metallic=0.9)
M['gpGoldDeep'] = material('gpGoldDeep', '#c88f24', 0.35, vary='#d9a238', vary_scale=60, bump=0.2, bump_scale=700, metallic=0.85)
M['gpOrange'] = cavity(banded(material('gpOrange', '#d8662a', 0.5, vary='#c95b22', vary_scale=40), 'Z', 1.0 / (0.35 * S), strength=0.25), 0.02, 0.5)
M['gpGreen'] = cavity(banded(material('gpGreen', '#2c8a4e', 0.45, vary='#27794a', vary_scale=40), 'Z', 1.0 / (0.35 * S), strength=0.25), 0.02, 0.5)
M['gpWhite'] = cavity(material('gpWhite', '#f5f1e8', 0.55, vary='#ebe5d8', vary_scale=12), 0.02, 0.55)
M['gpMarble'] = cavity(masonry('gpMarble', '#ece8df', '#c9c2b4', scale=55.0, rough=0.5, vary='#e2ddd2'), 0.02, 0.55)
M['gpBase'] = cavity(material('gpBase', '#b4aea3', 0.75, vary='#a49e93', vary_scale=20), 0.02, 0.5)
M['gpPaving'] = cavity(ashlar('gpPaving', '#85817a', '#7c7871', '#8f8b84', 2.6, 2.6, S, rough=0.75), 0.02, 0.6)
M['gpMosaic'] = mosaic('gpMosaic', [(5, '#23744f'), (3, '#2f8f62'), (1, '#e2b23e'), (1, '#2f6fa4')], scale=120, mortar='#1d5a3e', rough=0.25)
M['gpRedWall'] = cavity(material('gpRedWall', '#a3352c', 0.6, vary='#933027', vary_scale=20), 0.02, 0.5)
M['gpDoor'] = material('gpDoor', '#6e1a16', 0.5, vary='#7d231d', vary_scale=40)
M['gpPrang'] = material('gpPrang', '#e3bf5c', 0.4, vary='#cfa64a', vary_scale=120, bump=0.3, bump_scale=900, metallic=0.5)
bpy.data.objects['turf'].data.materials[0] = M['gpPaving']


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def rad(x, y):
    return math.hypot(x, y)


def blk(bm, x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    c = P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def one(name, mat, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    blk(bm, x0, x1, y0, y1, z0, z1)
    return finish(name, bm, mat, smooth_sides=False)


def gable(name, mat, x0, x1, y0, y1, z0, rise, along):
    return gable_roof(name, mat, x0 * S, x1 * S, y0 * S, y1 * S, Z0 + z0 * S, rise * S, over=0.0, along=along)


def chofa(name, x, y, z, dx, dy, s=1.0):
    """The horned finial at a gable's peak: a gilded hook curling up and out."""
    tube(name, M['gpGold'], [P(x, y, z - 0.2), P(x + dx * 0.3 * s, y + dy * 0.3 * s, z + 1.0 * s), P(x + dx * 1.0 * s, y + dy * 1.0 * s, z + 1.7 * s), P(x + dx * 1.4 * s, y + dy * 1.4 * s, z + 1.5 * s)], 0.2 * S * s)


def thai_roof(name, cx, cy, L, W, z, tiers, along='x', rise=3.6, mat='gpOrange', step_l=0.12, step_w=0.16):
    """Tier on tier of steep gabled roofs, each a little shorter and higher: tiles with a green border,
    gilded gable boards and naga bargeboards, the chofa at each peak and little hooks at the eaves."""
    for k in range(tiers):
        tl, tw = L * (1.0 - step_l * k), W * (1.0 - step_w * k)
        tz = z + k * rise * 0.62
        if along == 'x':
            x0, x1, y0, y1 = cx - tl / 2, cx + tl / 2, cy - tw / 2, cy + tw / 2
        else:
            x0, x1, y0, y1 = cx - tw / 2, cx + tw / 2, cy - tl / 2, cy + tl / 2
        gable(f'{name}{k}', M[mat], x0, x1, y0, y1, tz, rise, along)
        gable(f'{name}Border{k}', M['gpGreen'], x0 - 0.35, x1 + 0.35, y0 - 0.35, y1 + 0.35, tz - 0.3, 0.62, along)
        if along == 'x':
            tube(f'{name}Ridge{k}', M['gpGold'], [P(x0, cy, tz + rise + 0.05), P(x1, cy, tz + rise + 0.05)], 0.2 * S)
        else:
            tube(f'{name}Ridge{k}', M['gpGold'], [P(cx, y0, tz + rise + 0.05), P(cx, y1, tz + rise + 0.05)], 0.2 * S)
        for e in (-1, 1):
            if along == 'x':
                ex, ey = cx + e * tl / 2, cy
                pts = [(ex + e * 0.12, y0 + 0.5, tz + 0.1), (ex + e * 0.12, y1 - 0.5, tz + 0.1), (ex + e * 0.12, cy, tz + rise - 0.5)]
                rake = [((ex + e * 0.25, y0 - 0.2, tz - 0.1), (ex + e * 0.25, cy, tz + rise + 0.1)), ((ex + e * 0.25, y1 + 0.2, tz - 0.1), (ex + e * 0.25, cy, tz + rise + 0.1))]
                ox, oy = e, 0
            else:
                ex, ey = cx, cy + e * tl / 2
                pts = [(x0 + 0.5, ey + e * 0.12, tz + 0.1), (x1 - 0.5, ey + e * 0.12, tz + 0.1), (cx, ey + e * 0.12, tz + rise - 0.5)]
                rake = [((x0 - 0.2, ey + e * 0.25, tz - 0.1), (cx, ey + e * 0.25, tz + rise + 0.1)), ((x1 + 0.2, ey + e * 0.25, tz - 0.1), (cx, ey + e * 0.25, tz + rise + 0.1))]
                ox, oy = 0, e
            bm = bmesh.new()
            front = [bm.verts.new(P(*p)) for p in pts]
            back = [bm.verts.new(P(p[0] - ox * 0.2, p[1] - oy * 0.2, p[2])) for p in pts]
            add_prism(bm, front, back)
            finish(f'{name}Pediment{k}{e}', bm, M['gpGold'], smooth_sides=False)
            for j, (a, b) in enumerate(rake):
                tube(f'{name}Naga{k}{e}{j}', M['gpGold'], [P(*a), P(*b)], 0.16 * S)
                tube(f'{name}Hook{k}{e}{j}', M['gpGold'], [P(*a), P(a[0] + ox * 0.5, a[1] + oy * 0.5, a[2] + 0.9)], 0.14 * S)
            chofa(f'{name}Chofa{k}{e}', ex + ox * 0.3, ey + oy * 0.3, tz + rise + 0.1, ox, oy, s=0.8 + 0.1 * k)


def spire(name, x, y, z, r, h, mat='gpGold'):
    lathe(name, M[mat], [(r * S, 0.0), (r * 0.62 * S, h * 0.25 * S), (r * 0.36 * S, h * 0.55 * S), (r * 0.13 * S, h * 0.85 * S), (0.0, h * S)], P(x, y, z), segs=16, smooth=True)


BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the upper terrace: white marble on a grey base, its balustrade and stairs
TX0, TX1, TY0, TY1 = -44.0, 44.0, 6.0, 46.0
slab('terraceBase', M['gpBase'], [(x * S, y * S) for x, y in ((TX0, TY0 - 0.3), (TX1, TY0 - 0.3), (TX1, TY1), (TX0, TY1))], Z0 - 0.002, Z0 + 0.7 * S, margin=0.03)
slab('terrace', M['gpMarble'], [(x * S, y * S) for x, y in ((TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1))], Z0 + 0.69 * S, Z0 + TERR * S, margin=0.03)
slab('terraceCoping', M['gpGoldDeep'], [(x * S, y * S) for x, y in ((TX0, TY0 - 0.15), (TX1, TY0 - 0.15), (TX1, TY0 + 0.4), (TX0, TY0 + 0.4))], Z0 + (TERR - 0.35) * S, Z0 + (TERR + 0.02) * S, margin=0.03)
bm = bmesh.new()
for x0, x1 in ((-40.0, -5.0), (5.0, 40.0)):
    for xa in [x0 + 1.4 * j for j in range(int((x1 - x0) / 1.4) + 1)]:
        if rad(xa, TY0 + 0.6) < RC - 1.0:
            blk(bm, xa - 0.18, xa + 0.18, TY0 + 0.2, TY0 + 0.7, TERR, TERR + 0.9)
    blk(bm, max(x0, -math.sqrt((RC - 1.0) ** 2 - (TY0 + 0.4) ** 2)), min(x1, math.sqrt((RC - 1.0) ** 2 - (TY0 + 0.4) ** 2)), TY0 + 0.1, TY0 + 0.8, TERR + 0.9, TERR + 1.2)
finish('terraceBalustrade', bm, M['gpWhite'], smooth_sides=False)
bm = bmesh.new()
for j in range(7):
    blk(bm, -4.6, 4.6, TY0 - 0.75 * (j + 1), TY0, 0.0, TERR - (TERR / 7) * j)
finish('terraceStairs', bm, M['gpMarble'], smooth_sides=False)
for side in (-1, 1):
    tube(f'stairNaga{side}', M['gpGreen'], [P(side * 5.0, TY0 - 5.5, 0.5), P(side * 5.0, TY0 - 2.5, 1.7), P(side * 5.0, TY0 + 0.2, TERR + 1.0)], 0.38 * S)
    tube(f'stairNagaHood{side}', M['gpGold'], [P(side * 5.0, TY0 - 5.6, 0.3), P(side * 5.0, TY0 - 6.0, 1.8)], 0.5 * S)

# ------------------------------------------------------------------ the golden chedi: its rings, the lotus, the bell, the pavilion, the spire
CX, CY = -25.0, 25.0
z = TERR
for k, (r, h) in enumerate(((10.5, 1.5), (9.4, 1.3), (8.4, 1.1))):
    cylinder(f'chediStep{k}', M['gpGoldDeep'], r * S, h * S, P(CX, CY, z), segs=64)
    cylinder(f'chediStepLip{k}', M['gpGold'], (r + 0.15) * S, 0.25 * S, P(CX, CY, z + h - 0.25), segs=64)
    z += h
lathe('chediLotus', M['gpGold'], [(7.9 * S, 0.0), (8.3 * S, 0.5 * S), (7.6 * S, 1.2 * S), (7.4 * S, 1.4 * S)], P(CX, CY, z), segs=64, smooth=True)
z += 1.4
lathe('chediBell', M['gpGold'], [(7.4 * S, 0.0), (7.6 * S, 1.8 * S), (7.0 * S, 5.4 * S), (5.3 * S, 8.6 * S), (3.0 * S, 10.6 * S), (1.9 * S, 11.4 * S), (0.0, 11.5 * S)], P(CX, CY, z), segs=64, smooth=True)
z += 11.3
one('chediHarmika', M['gpGoldDeep'], CX - 2.0, CX + 2.0, CY - 2.0, CY + 2.0, z, z + 0.6)
bm = bmesh.new()
for dx in (-1.5, -0.5, 0.5, 1.5):
    for dy in (-1.5, 1.5):
        blk(bm, CX + dx - 0.18, CX + dx + 0.18, CY + dy - 0.18, CY + dy + 0.18, z + 0.6, z + 2.0)
        blk(bm, CX + dy - 0.18, CX + dy + 0.18, CY + dx - 0.18, CY + dx + 0.18, z + 0.6, z + 2.0)
finish('chediPavilion', bm, M['gpGold'], smooth_sides=False)
one('chediPavilionTop', M['gpGoldDeep'], CX - 2.1, CX + 2.1, CY - 2.1, CY + 2.1, z + 2.0, z + 2.5)
z += 2.5
for k in range(9):
    lathe(f'chediPlee{k}', M['gpGold'], [((1.5 - 0.12 * k) * S, 0.0), ((1.7 - 0.12 * k) * S, 0.3 * S), ((1.3 - 0.12 * k) * S, 0.6 * S)], P(CX, CY, z + 0.6 * k), segs=32, smooth=True)
spire('chediSpire', CX, CY, z + 5.4, 0.45, 8.0)
blob_cloud('chediTip', M['gpGold'], [(P(CX, CY, z + 13.5), 0.3 * S, 1.0)])

# ------------------------------------------------------------------ the Phra Mondop: the library on its base, its mosaic walls, its tiered roof
MX, MY = 0.0, 25.0
one('mondopBase', M['gpWhite'], MX - 10.5, MX + 10.5, MY - 10.5, MY + 10.5, TERR, TERR + 2.4)
one('mondopBaseBand', M['gpGoldDeep'], MX - 10.7, MX + 10.7, MY - 10.7, MY + 10.7, TERR + 1.9, TERR + 2.4)
bm = bmesh.new()
for j in range(5):
    blk(bm, MX - 2.2, MX + 2.2, MY - 10.5 - 0.6 * (j + 1), MY - 10.5, TERR, TERR + 2.4 - 0.48 * j)
    blk(bm, MX - 10.5 - 0.6 * (j + 1), MX - 10.5, MY - 2.2, MY + 2.2, TERR, TERR + 2.4 - 0.48 * j)
finish('mondopStairs', bm, M['gpWhite'], smooth_sides=False)
MZ = TERR + 2.4
one('mondop', M['gpMosaic'], MX - 7.5, MX + 7.5, MY - 7.5, MY + 7.5, MZ, MZ + 8.6)
bm = bmesh.new()
for cx in (-7.5, -2.6, 2.6, 7.5):
    for cy in (-7.5, 7.5):
        blk(bm, MX + cx - 0.55, MX + cx + 0.55, MY + cy - 0.55, MY + cy + 0.55, MZ, MZ + 8.6)
        blk(bm, MX + cy - 0.55, MX + cy + 0.55, MY + cx - 0.55, MY + cx + 0.55, MZ, MZ + 8.6)
blk(bm, MX - 8.0, MX + 8.0, MY - 8.0, MY + 8.0, MZ + 7.9, MZ + 8.6)
finish('mondopPillars', bm, M['gpGold'], smooth_sides=False)
DF, DO = [], []
for f in ((0, -1), (-1, 0), (1, 0), (0, 1)):
    nx, ny = f
    c = P(MX + nx * 7.5, MY + ny * 7.5, MZ + 0.4)
    DF.append((c.x, c.y, c.z - 0.3 * S, 3.4 * S, 6.4 * S, f, 'pointed'))
    DO.append((c.x, c.y, c.z, 2.2 * S, 5.4 * S, f, 'pointed'))
windows('mondopDoorFrames', M['gpGold'], DF, depth=0.4 * S)
windows('mondopDoors', M['gpDoor'], DO, depth=0.55 * S)
for k in range(5):
    w = 17.0 - 2.6 * k
    tz = MZ + 8.6 + 2.6 * k
    gable(f'mondopTierA{k}', M['gpGreen'], MX - w / 2, MX + w / 2, MY - w / 2 * 0.62, MY + w / 2 * 0.62, tz, 3.2, 'x')
    gable(f'mondopTierB{k}', M['gpGreen'], MX - w / 2 * 0.62, MX + w / 2 * 0.62, MY - w / 2, MY + w / 2, tz, 3.2, 'y')
    one(f'mondopTierBand{k}', M['gpGold'], MX - w / 2 * 0.64, MX + w / 2 * 0.64, MY - w / 2 * 0.64, MY + w / 2 * 0.64, tz - 0.35, tz + 0.15)
    for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        chofa(f'mondopChofa{k}{ox}{oy}', MX + ox * w / 2, MY + oy * w / 2, tz + 3.2, ox, oy, s=0.7)
NZ = MZ + 8.6 + 2.6 * 4 + 2.6
for k in range(6):
    lathe(f'mondopNeedleRing{k}', M['gpGold'], [((2.4 - 0.3 * k) * S, 0.0), ((2.7 - 0.3 * k) * S, 0.45 * S), ((2.0 - 0.3 * k) * S, 0.9 * S)], P(MX, MY, NZ + 0.9 * k), segs=8)
spire('mondopNeedle', MX, MY, NZ + 5.4, 0.8, 9.0)

# ------------------------------------------------------------------ the Royal Pantheon: a cross of white walls, its roofs and its prang
PX, PY = 24.0, 25.0
one('pantheonBase', M['gpWhite'], PX - 10.0, PX + 10.0, PY - 7.0, PY + 7.0, TERR, TERR + 1.6)
one('pantheonBaseB', M['gpWhite'], PX - 6.0, PX + 6.0, PY - 11.0, PY + 11.0, TERR, TERR + 1.6)
one('pantheonBand', M['gpGoldDeep'], PX - 10.2, PX + 10.2, PY - 7.2, PY + 7.2, TERR + 1.2, TERR + 1.6)
one('pantheonBandB', M['gpGoldDeep'], PX - 6.2, PX + 6.2, PY - 11.2, PY + 11.2, TERR + 1.2, TERR + 1.6)
PZ = TERR + 1.6
one('pantheon', M['gpWhite'], PX - 9.0, PX + 9.0, PY - 6.0, PY + 6.0, PZ, PZ + 7.0)
one('pantheonCross', M['gpWhite'], PX - 5.0, PX + 5.0, PY - 10.0, PY + 10.0, PZ, PZ + 7.0)
PF, PO = [], []
for (x, y, f) in ((PX, PY - 10.0, (0, -1)), (PX - 9.0, PY, (-1, 0)), (PX - 2.6, PY - 6.0, (0, -1)), (PX + 2.6, PY - 6.0, (0, -1)), (PX - 7.0, PY - 6.0, (0, -1)), (PX + 7.0, PY - 6.0, (0, -1)), (PX - 9.0, PY - 3.4, (-1, 0)), (PX - 9.0, PY + 3.4, (-1, 0))):
    big = (x, y) in ((PX, PY - 10.0), (PX - 9.0, PY))
    c = P(x, y, PZ + 0.5)
    w, h = (2.2, 4.8) if big else (1.3, 3.0)
    PF.append((c.x, c.y, c.z - 0.3 * S + (0.0 if big else 1.2 * S), (w + 1.0) * S, (h + 0.9) * S, f, 'pointed'))
    PO.append((c.x, c.y, c.z + (0.0 if big else 1.2 * S), w * S, h * S, f, 'pointed'))
windows('pantheonFrames', M['gpGold'], PF, depth=0.4 * S)
windows('pantheonDoors', M['gpDoor'], PO, depth=0.55 * S)
PR = 4.6
thai_roof('pantheonRoofA', PX, PY, 19.0, 13.0, PZ + 7.0, 3, along='x', rise=PR)
thai_roof('pantheonRoofB', PX, PY, 21.5, 11.0, PZ + 7.0, 3, along='y', rise=PR)
QZ = PZ + 7.0 + 2 * PR * 0.62 + PR - 1.0
one('prangBase', M['gpWhite'], PX - 3.0, PX + 3.0, PY - 3.0, PY + 3.0, QZ - 1.0, QZ + 1.4)
rings = [(3.0, 0.0), (3.2, 1.0), (2.8, 2.0), (3.0, 3.0), (2.6, 4.0), (2.7, 5.0), (2.2, 6.0), (2.3, 7.0), (1.8, 8.0), (1.7, 9.0), (1.2, 10.2), (0.7, 11.2), (0.0, 12.2)]
lathe('prang', M['gpPrang'], [(r * S, z * S) for r, z in rings], (0.0, 0.0, 0.0), segs=8, smooth=False, matrix=Matrix.Translation(P(PX, PY, QZ + 1.4)) @ Matrix.Rotation(math.pi / 8, 4, 'Z'))
spire('prangTip', PX, PY, QZ + 13.2, 0.35, 4.0)

# two little gilded chedis at the terrace's front corners
for k, (x, y) in enumerate(((-12.0, 11.0), (12.0, 11.0))):
    one(f'smallChediBase{k}', M['gpWhite'], x - 2.4, x + 2.4, y - 2.4, y + 2.4, TERR, TERR + 1.4)
    one(f'smallChediBand{k}', M['gpGoldDeep'], x - 2.5, x + 2.5, y - 2.5, y + 2.5, TERR + 1.1, TERR + 1.4)
    lathe(f'smallChedi{k}', M['gpGold'], [(2.0 * S, 0.0), (2.1 * S, 0.8 * S), (1.7 * S, 2.2 * S), (1.1 * S, 3.4 * S), (0.6 * S, 4.0 * S), (0.0, 4.1 * S)], P(x, y, TERR + 1.4), segs=8, smooth=False)
    for j in range(5):
        lathe(f'smallChediRing{k}{j}', M['gpGold'], [((0.6 - 0.08 * j) * S, 0.0), ((0.72 - 0.08 * j) * S, 0.25 * S), ((0.5 - 0.08 * j) * S, 0.5 * S)], P(x, y, TERR + 5.3 + 0.5 * j), segs=12, smooth=True)
    spire(f'smallChediSpire{k}', x, y, TERR + 7.8, 0.3, 4.0)

# ------------------------------------------------------------------ the ordination hall on the courtyard, inside its low wall
UX, UY = 0.0, -19.0
UL, UW = 28.0, 13.0                    # its walls' length and width
bm = bmesh.new()
for (x0, x1, y0, y1) in ((-20.0, -3.0, -34.0, -33.2), (3.0, 20.0, -34.0, -33.2), (-20.0, 20.0, -4.8, -4.0), (-20.0, -19.2, -34.0, -4.0), (19.2, 20.0, -34.0, -4.0)):
    blk(bm, x0, x1, y0, y1, 0.0, 1.0)
finish('uboWall', bm, M['gpWhite'], smooth_sides=False)
for k, (x, y) in enumerate(((-17.5, -31.5), (17.5, -31.5), (-17.5, -6.5), (17.5, -6.5), (0.0, -31.5), (0.0, -6.5), (-17.5, -19.0), (17.5, -19.0))):
    one(f'semaBase{k}', M['gpWhite'], x - 0.7, x + 0.7, y - 0.7, y + 0.7, 0.0, 0.8)
    lathe(f'sema{k}', M['gpGold'], [(0.5 * S, 0.0), (0.55 * S, 0.6 * S), (0.3 * S, 1.3 * S), (0.0, 1.9 * S)], P(x, y, 0.8), segs=8)
one('uboPlinth', M['gpBase'], UX - UL / 2 - 3.0, UX + UL / 2 + 3.0, UY - UW / 2 - 3.0, UY + UW / 2 + 3.0, -0.1, 1.0)
one('uboPlatform', M['gpWhite'], UX - UL / 2 - 2.4, UX + UL / 2 + 2.4, UY - UW / 2 - 2.4, UY + UW / 2 + 2.4, 1.0, 2.0)
one('uboPlatformBand', M['gpGoldDeep'], UX - UL / 2 - 2.5, UX + UL / 2 + 2.5, UY - UW / 2 - 2.5, UY + UW / 2 + 2.5, 1.5, 2.0)
bm = bmesh.new()
for j in range(3):
    blk(bm, UX - 3.0, UX + 3.0, UY - UW / 2 - 2.4 - 0.6 * (j + 1), UY - UW / 2 - 2.4, -0.1, 2.0 - 0.66 * j)
finish('uboSteps', bm, M['gpWhite'], smooth_sides=False)
UZ = 2.0
one('ubo', M['gpWhite'], UX - UL / 2, UX + UL / 2, UY - UW / 2, UY + UW / 2, UZ, UZ + 9.0)
one('uboDado', M['gpGoldDeep'], UX - UL / 2 - 0.1, UX + UL / 2 + 0.1, UY - UW / 2 - 0.1, UY + UW / 2 + 0.1, UZ, UZ + 1.0)
one('uboFrieze', M['gpGold'], UX - UL / 2 - 0.1, UX + UL / 2 + 0.1, UY - UW / 2 - 0.1, UY + UW / 2 + 0.1, UZ + 7.6, UZ + 9.0)
bm = bmesh.new()
for k in range(9):
    x = UX - UL / 2 - 1.2 + k * (UL + 2.4) / 8
    for y in (UY - UW / 2 - 1.6, UY + UW / 2 + 1.6):
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=0.5 * S, radius2=0.42 * S, depth=8.6 * S, matrix=Matrix.Translation(P(x, y, UZ + 4.3)))
for k in range(1, 4):
    y = UY - UW / 2 - 1.6 + k * (UW + 3.2) / 4
    for x in (UX - UL / 2 - 1.2, UX + UL / 2 + 1.2):
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=8, radius1=0.5 * S, radius2=0.42 * S, depth=8.6 * S, matrix=Matrix.Translation(P(x, y, UZ + 4.3)))
finish('uboPillars', bm, M['gpGold'])
one('uboArchitrave', M['gpGoldDeep'], UX - UL / 2 - 1.8, UX + UL / 2 + 1.8, UY - UW / 2 - 2.2, UY + UW / 2 + 2.2, UZ + 8.6, UZ + 9.3)
UF, UO = [], []
for k in range(3):
    x = UX - 6.0 + 6.0 * k
    c = P(x, UY - UW / 2, UZ + 0.6)
    UF.append((c.x, c.y, c.z - 0.3 * S, 3.2 * S, 6.2 * S, (0, -1), 'pointed'))
    UO.append((c.x, c.y, c.z, 2.0 * S, 5.2 * S, (0, -1), 'pointed'))
for k in range(6):
    x = UX - 11.5 + 4.6 * k
    c = P(x, UY - UW / 2, UZ + 3.0)
    if abs(x) < 8.0:
        continue
    UF.append((c.x, c.y, c.z - 0.3 * S, 2.4 * S, 4.2 * S, (0, -1), 'pointed'))
    UO.append((c.x, c.y, c.z, 1.4 * S, 3.4 * S, (0, -1), 'pointed'))
for k in range(4):
    y = UY - UW / 2 + 1.9 + 3.1 * k
    for nx in (-1, 1):
        c = P(UX + nx * UL / 2, y, UZ + 3.0)
        UF.append((c.x, c.y, c.z - 0.3 * S, 2.4 * S, 4.2 * S, (nx, 0), 'pointed'))
        UO.append((c.x, c.y, c.z, 1.4 * S, 3.4 * S, (nx, 0), 'pointed'))
windows('uboFrames', M['gpGold'], UF, depth=0.4 * S)
windows('uboDoors', M['gpDoor'], UO, depth=0.55 * S)
thai_roof('uboRoof', UX, UY, UL + 6.0, UW + 7.0, UZ + 9.3, 3, along='x', rise=6.8, step_l=0.1, step_w=0.22)

# ------------------------------------------------------------------ trees on the courtyard, people
for k, (x, y) in enumerate(((-32.0, -14.0), (-30.0, -26.0), (32.0, -14.0), (30.0, -26.0), (-27.0, -36.0), (27.0, -36.0))):
    if rad(x, y) + 4.0 < RC:
        one(f'treeBed{k}', M['gpWhite'], x - 2.0, x + 2.0, y - 2.0, y + 2.0, 0.0, 0.7)
        c = P(x, y, 0.7)
        tree(f'tree{k}', c.x, c.y, h=rng.uniform(7.0, 8.5) * S, r=rng.uniform(3.0, 3.6) * S, mat=rng.choice(('leaf', 'leafDark')), z=c.z)
SC = 1.75 * S / 0.075 * 1.5
k = 0
for t in range(600):
    if t % 3 == 0:
        x, y, zz = rng.uniform(-38.0, 38.0), rng.uniform(TY0 + 1.5, 16.0), TERR
        if abs(x) < 3.0 or (abs(abs(x) - 12.0) < 3.2 and y > 8.0) or rad(x, y) > RC - 3.0 or math.hypot(x - CX, y - CY) < 11.8 or (x > 13.0 and y > 12.8) or (abs(x) < 11.5 and y > 13.0):
            continue
    else:
        x, y, zz = rng.uniform(-36.0, 36.0), rng.uniform(-46.0, 1.0), 0.0
        if (abs(x) < 20.5 and -34.8 < y < -3.2) or rad(x, y) > RC - 3.0:
            continue
        if any(math.hypot(x - tx, y - ty) < 3.0 for tx, ty in ((-32.0, -14.0), (-30.0, -26.0), (32.0, -14.0), (30.0, -26.0), (-27.0, -36.0), (27.0, -36.0))):
            continue
    q = P(x, y, zz)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)
    k += 1
    if k >= 22:
        break

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('grand-palace-bangkok')
