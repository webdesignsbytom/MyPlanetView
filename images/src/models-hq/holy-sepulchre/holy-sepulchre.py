# The Church of the Holy Sepulchre in the high-quality look (hq.py), laid out in metres (the neighbours
# drawn nearer than they are, to fit): the Crusader south front on its paved parvis, its two pointed
# portals (the right one walled up) under their archivolts, the two windows above and the Immovable
# Ladder on the ledge under the right one; the truncated bell tower at its left; the Rotunda's great grey
# dome over the tomb with its lantern and cross, the Catholicon's smaller dome on its drum, the Chapel of
# the Franks' little dome, St Helena's dome and the Ethiopian monks' cells on the roofs; the chapels round
# the parvis; the Mosque of Omar's minaret and the Khanqah's; the Church of the Redeemer's tall tower; and
# the old city's flat-roofed stone houses round it all, with their small domes and solar water tanks.
# Run: blender -b --factory-startup -P holy-sepulchre.py -- holy-sepulchre-1024.png 1024 holy-sepulchre.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1149)
M['hsAshlar'] = masonry('sepulchreAshlar', '#c9ad7f', '#9c8763', scale=120, rough=0.88, vary='#bea273')
M['hsStone'] = material('sepulchreStone', '#ccb084', 0.88, vary='#c0a477', vary_scale=16, bump=0.1, bump_scale=200)
M['hsFrame'] = material('sepulchreFrame', '#b39a70', 0.85, vary='#a88f66', vary_scale=20, bump=0.08, bump_scale=200)
M['hsWalled'] = masonry('walledPortal', '#bfa277', '#93805f', scale=160, rough=0.9, vary='#b5996e')
M['marble'] = material('portalColumns', '#9c9a92', 0.4, vary='#8d8b84', vary_scale=30)
M['lead'] = banded(material('leadDome', '#8c969c', 0.42, vary='#98a1a6', vary_scale=8, metallic=0.35), 'Z', 300.0, strength=0.15)
M['shade'] = material('openingShade', '#2c2823', 0.85)
M['house'] = material('oldCityStone', '#f2ebdc', 0.88, vary='#e9e0cd', vary_scale=14, bump=0.1, bump_scale=200)
M['houseRoof'] = material('oldCityRoof', '#ddd5c4', 0.9, vary='#d3cab8', vary_scale=20)
M['roofDome'] = material('roofDome', '#f1ece0', 0.8)
M['tank'] = material('solarTank', '#2a2b2e', 0.5)
M['panel'] = material('solarPanel', '#2c3d58', 0.25, coat=0.6)
M['street'] = masonry('oldCityStreet', '#c9bb9d', '#a5977a', scale=70, rough=0.85, vary='#bfb193')
M['parvis'] = masonry('parvisPaving', '#bba98a', '#988769', scale=90, rough=0.85, vary='#b19f80')
M['olive'] = material('oliveLeaves', '#7a8f55', 0.85, vary='#6c8049', vary_scale=14, bump=0.3, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['street']

S = 0.024               # metres to the tile's units
Z0 = G + 0.003
R_MAX = (PLINTH_R - 0.05) / S


def P(x, y, z):
    return Vector((x * S, y * S, Z0 + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0003):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def spec(x, y, z, w, h, normal, shape):
    c = P(x, y, z)
    return (c.x, c.y, c.z, w * S, h * S, normal, shape)


def cross(name, x, y, z, h=2.2):
    box(name + 'Stem', M['gold'], P(x, y, z + h / 2), (0.22 * S, 0.22 * S, h * S), bevel=0)
    box(name + 'Arm', M['gold'], P(x, y, z + h * 0.68), (h * 0.55 * S, 0.22 * S, 0.22 * S), bevel=0)


def cyl(name, mat, r, h, base, segs=48):
    """A cylinder in metres, standing on `base` (a point in the tile's units)."""
    return cylinder(name, mat, r * S, h * S, base, segs=segs)


def lat(name, mat, profile, base, segs=48, smooth=False):
    """A lathe in metres, on `base` (a point in the tile's units)."""
    return lathe(name, mat, [(r * S, z * S) for r, z in profile], base, segs=segs, smooth=smooth)


def ring_windows(name, cx, cy, r, z, w, h, n, phase=0.0, shape='round'):
    out = []
    for k in range(n):
        a = phase + 2 * math.pi * k / n
        out.append(spec(cx + r * math.cos(a), cy + r * math.sin(a), z, w, h, (math.cos(a), math.sin(a)), shape))
    windows(name, M['shade'], out, depth=0.5 * S)


BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the parvis and its chapels
slab('parvis', M['parvis'], [(-14.0 * S, -21.0 * S), (14.0 * S, -21.0 * S), (14.0 * S, 0.5 * S), (-14.0 * S, 0.5 * S)], Z0 - 0.002, Z0 + 0.0012, margin=0.03)
block('chapelsWest', M['hsStone'], -22.0, -14.0, -20.0, -3.5, -0.3, 8.0)
block('chapelsWestTop', M['hsFrame'], -22.3, -13.7, -20.3, -3.6, 7.9, 8.6, bevel=0)
block('chapelsEast', M['hsStone'], 14.0, 22.0, -20.0, -5.5, -0.3, 7.0)
block('chapelsEastTop', M['hsFrame'], 13.7, 22.3, -20.3, -5.6, 6.9, 7.6, bevel=0)
DOORS = [spec(-14.0, -17.0 + 5.0 * k, 0.0, 2.0, 3.8, (1, 0), 'pointed') for k in range(3)]
DOORS += [spec(14.0, -17.5 + 5.5 * k, 0.0, 2.0, 3.6, (-1, 0), 'pointed') for k in range(2)]
glazed('chapelDoors', DOORS, M['hsFrame'], glass=M['door'], depth=0.4 * S)

# ------------------------------------------------------------------ the south front: two portals, two windows, the ledge and the ladder
FX0, FX1, FH = -12.5, 12.0, 22.0
block('front', M['hsAshlar'], FX0, FX1, 0.0, 4.5, -0.3, FH)
block('frontPlinth', M['hsFrame'], FX0 + 0.2, FX1 - 0.2, -0.5, 0.2, -0.3, 0.6, bevel=0)
block('ledge', M['hsFrame'], FX0 + 0.1, FX1 - 0.1, -1.3, 0.3, 10.6, 11.4, bevel=0.0002)
block('topCornice', M['hsFrame'], FX0 - 0.1, FX1 + 0.1, -0.6, 4.8, 20.4, 21.2, bevel=0.0002)
for k, xc in enumerate((-5.0, 5.0)):
    # the archivolts, stepping in to the door
    windows(f'archivolt{k}', M['hsFrame'], [spec(xc, 0.0, 0.0, 7.4, 10.2, (0, -1), 'pointed')], depth=0.6 * S)
    windows(f'archivoltIn{k}', M['hsAshlar'], [spec(xc, 0.0, 0.0, 6.2, 9.5, (0, -1), 'pointed')], depth=0.9 * S)
    windows(f'archivoltCore{k}', M['hsFrame'], [spec(xc, 0.0, 0.0, 5.2, 8.9, (0, -1), 'pointed')], depth=1.2 * S)
    for sx in (-1, 1):
        for j, dx in enumerate((2.95, 3.45)):
            column(f'portalColumn{k}{sx}{j}', M['marble'], (xc + sx * dx) * S, -0.75 * S, Z0 + 0.6 * S, 5.2 * S, 0.24 * S, cap_mat=M['hsFrame'])
    # the windows above
    glazed(f'upperWindow{k}', [spec(xc, -0.05, 12.6, 3.0, 6.0, (0, -1), 'pointed')], M['hsFrame'], glass=M['shade'], depth=0.7 * S)
windows('leftDoorway', M['shade'], [spec(-5.0, -0.05, 0.6, 4.2, 8.0, (0, -1), 'pointed')], depth=1.4 * S)
windows('leftDoorLeaves', M['door'], [spec(-5.0 + sx * 1.75, -0.12, 0.6, 0.7, 6.0, (0, -1), 'rect') for sx in (-1, 1)], depth=1.5 * S)
windows('walledPortal', M['hsWalled'], [spec(5.0, -0.05, 0.6, 4.2, 8.0, (0, -1), 'pointed')], depth=1.4 * S)
# the Immovable Ladder, on the ledge under the right window
L0, L1 = P(6.4, -0.95, 11.4), P(5.9, -0.45, 14.6)
for sx in (-0.55, 0.55):
    bar(f'ladderRail{sx}', M['wood'], L0 + Vector((sx * S, 0, 0)), L1 + Vector((sx * S, 0, 0)), 0.16 * S)
for j in range(5):
    t = (j + 0.6) / 5.6
    p = L0.lerp(L1, t)
    bar(f'ladderRung{j}', M['wood'], p - Vector((0.55 * S, 0, 0)), p + Vector((0.55 * S, 0, 0)), 0.11 * S)

# ------------------------------------------------------------------ the bell tower at the left
TX0, TX1, TY0, TY1, TH = -20.0, -12.0, -4.0, 6.0, 38.0
block('bellTower', M['hsAshlar'], TX0, TX1, TY0, TY1, -0.3, TH)
for z in (10.2, 19.4, 28.8):
    block(f'towerBand{z}', M['hsFrame'], TX0 - 0.3, TX1 + 0.3, TY0 - 0.3, TY1 + 0.3, z, z + 0.6, bevel=0)
block('towerTop', M['hsFrame'], TX0 - 0.4, TX1 + 0.4, TY0 - 0.4, TY1 + 0.4, TH - 0.1, TH + 0.9, bevel=0.0002)
TW = []
for z0 in (12.6, 22.4, 31.2):
    for dx in (-1.6, 1.6):
        TW.append(spec((TX0 + TX1) / 2 + dx, TY0, z0, 2.0, 5.2, (0, -1), 'round'))
    for dy in (-2.2, 2.2):
        TW.append(spec(TX0, (TY0 + TY1) / 2 + dy, z0, 2.0, 5.2, (-1, 0), 'round'))
TW.append(spec((TX0 + TX1) / 2, TY0, 3.0, 1.8, 4.2, (0, -1), 'round'))
glazed('towerWindows', TW, M['hsFrame'], glass=M['shade'], depth=0.5 * S)

# ------------------------------------------------------------------ the church behind: the crossing, the Chapel of the Franks, St Helena and the Ethiopians
block('crossing', M['hsStone'], -14.0, 16.0, 4.0, 36.0, -0.3, 21.0)
block('crossingTop', M['hsFrame'], -14.3, 16.3, 4.2, 36.3, 20.9, 21.6, bevel=0)
block('link', M['hsStone'], -19.0, -13.0, 5.0, 30.0, -0.3, 20.0)
block('franks', M['hsStone'], 11.5, 20.0, -6.0, 6.0, -0.3, 12.0)
block('franksTop', M['hsFrame'], 11.8, 20.3, -6.3, 6.0, 11.9, 12.6, bevel=0)
cyl('franksDrum', M['hsStone'], 2.7, 1.6, P(16.0, 0.0, 12.5), segs=32)
lat('franksDome', M['lead'], [(2.8, 0.0), (2.6, 0.9), (1.9, 1.9), (1.0, 2.5), (0.0, 2.7)], P(16.0, 0.0, 14.05), segs=32, smooth=True)
cross('franksCross', 16.0, 0.0, 16.6, h=1.6)
glazed('franksWindows', [spec(16.0, -6.0, 6.0, 1.8, 3.6, (0, -1), 'pointed'), spec(11.5, -3.0, 6.0, 1.6, 3.2, (-1, 0), 'pointed')], M['hsFrame'], glass=M['shade'], depth=0.5 * S)
block('eastRange', M['hsStone'], 15.5, 34.0, 8.0, 34.0, -0.3, 11.0)
block('eastRangeTop', M['hsFrame'], 15.8, 34.3, 7.7, 34.3, 10.9, 11.5, bevel=0)
cyl('helenaDrum', M['hsStone'], 3.6, 2.4, P(25.0, 15.0, 11.3), segs=40)
lat('helenaDome', M['lead'], [(3.7, 0.0), (3.4, 1.3), (2.5, 2.6), (1.2, 3.3), (0.0, 3.5)], P(25.0, 15.0, 13.6), segs=40, smooth=True)
cyl('helenaLantern', M['hsStone'], 0.7, 1.0, P(25.0, 15.0, 16.95), segs=16)
cross('helenaCross', 25.0, 15.0, 17.9, h=1.4)
CELLS = []
for k in range(6):
    x, y = 19.0 + 4.0 * (k % 3), 24.0 + 5.0 * (k // 3)
    block(f'ethiopianCell{k}', M['house'], x - 1.5, x + 1.5, y - 1.5, y + 1.5, 11.2, 13.6, bevel=0.0002)
    lat(f'ethiopianDome{k}', M['roofDome'], [(1.3, 0.0), (1.1, 0.6), (0.6, 1.0), (0.0, 1.15)], P(x, y, 13.55), segs=20, smooth=True)
blob_cloud('ethiopianTree', M['olive'], [(P(31.0, 30.0, 14.0 + 1.4 * j).to_tuple(), (2.0 - 0.4 * j) * S, 0.85) for j in range(3)])
tube('ethiopianTrunk', M['trunk'], [P(31.0, 30.0, 11.2), P(31.0, 30.0, 13.5)], 0.3 * S)

# ------------------------------------------------------------------ the Catholicon's dome on its drum
CX, CY = 1.0, 20.0
cyl('catholiconDrum', M['hsStone'], 6.2, 9.4, P(CX, CY, 20.5), segs=48)
cyl('catholiconCornice', M['hsFrame'], 6.6, 0.6, P(CX, CY, 29.8), segs=48)
ring_windows('catholiconWindows', CX, CY, 6.2, 23.2, 1.3, 4.2, 12, phase=math.radians(-90.0 + 15.0))
lat('catholiconDome', M['lead'], [(6.35, 0.0), (6.15, 1.6), (5.4, 3.4), (4.0, 4.9), (2.1, 5.9), (0.0, 6.2)], P(CX, CY, 30.35), segs=48, smooth=True)
cyl('catholiconLantern', M['lead'], 0.7, 0.9, P(CX, CY, 36.45), segs=16)
cross('catholiconCross', CX, CY, 37.3, h=2.0)

# ------------------------------------------------------------------ the Rotunda over the tomb: its walls, drum, great grey dome, lantern and cross
RX, RY = -34.0, 18.0
cyl('rotundaWalls', M['hsStone'], 18.0, 19.3, P(RX, RY, -0.3), segs=72)
cyl('rotundaWallTop', M['hsFrame'], 18.3, 0.6, P(RX, RY, 18.9), segs=72)
cyl('rotundaDrum', M['hsStone'], 15.0, 5.0, P(RX, RY, 19.4), segs=72)
cyl('rotundaCornice', M['hsFrame'], 15.5, 0.6, P(RX, RY, 24.2), segs=72)
ring_windows('rotundaDrumWindows', RX, RY, 15.0, 20.4, 1.6, 2.8, 16, phase=math.radians(-90.0 + 11.25))
ring_windows('rotundaWallWindows', RX, RY, 18.0, 11.5, 1.8, 3.6, 18, phase=math.radians(-90.0 + 10.0), shape='pointed')
lat('rotundaDome', M['lead'], [(15.05, 0.0), (14.8, 2.6), (13.9, 5.2), (12.2, 7.8), (9.8, 10.0), (6.8, 11.7), (4.4, 12.4), (0.0, 12.5)], P(RX, RY, 24.75), segs=72, smooth=True)
cyl('rotundaLantern', M['lead'], 4.0, 2.0, P(RX, RY, 37.0), segs=48)
ring_windows('rotundaLanternWindows', RX, RY, 4.0, 37.4, 1.0, 1.2, 12)
lat('rotundaCap', M['lead'], [(4.4, 0.0), (3.9, 0.9), (2.6, 1.7), (0.0, 2.0)], P(RX, RY, 38.95), segs=48, smooth=True)
cross('rotundaCross', RX, RY, 40.8, h=2.6)

# ------------------------------------------------------------------ the two minarets: the Mosque of Omar's at the south, the Khanqah's at the north-west
def minaret(name, x, y, base_h, mw=7.0, md=(5.0, 6.0)):
    block(name + 'Mosque', M['house'], x - mw, x + mw, y - md[0], y + md[1], -0.3, base_h)
    block(name + 'Shaft', M['hsAshlar'], x - 1.9, x + 1.9, y - 1.9, y + 1.9, base_h - 0.5, 21.0)
    block(name + 'Balcony', M['hsFrame'], x - 2.6, x + 2.6, y - 2.6, y + 2.6, 20.9, 21.6, bevel=0.0002)
    block(name + 'Rail', M['hsFrame'], x - 2.5, x + 2.5, y - 2.5, y + 2.5, 21.5, 22.4, bevel=0)
    block(name + 'Upper', M['hsAshlar'], x - 1.3, x + 1.3, y - 1.3, y + 1.3, 22.3, 26.0)
    lat(name + 'Cap', M['lead'], [(1.4, 0.0), (1.3, 0.6), (0.9, 1.2), (0.0, 1.5)], P(x, y, 25.95), segs=24, smooth=True)
    cyl(name + 'Finial', M['gold'], 0.12, 1.6, P(x, y, 27.3), segs=8)
    lat(name + 'Ball', M['gold'], [(0.0, 0.0), (0.38, 0.2), (0.38, 0.55), (0.0, 0.75)], P(x, y, 27.8), segs=16, smooth=True)
    W = []
    for z in (13.0, 23.2):
        W.append(spec(x, y - (1.9 if z < 20 else 1.3), z, 0.9, 1.9, (0, -1), 'round'))
        W.append(spec(x - (1.9 if z < 20 else 1.3), y, z, 0.9, 1.9, (-1, 0), 'round'))
    windows(name + 'Windows', M['shade'], W, depth=0.3 * S)


minaret('omar', 14.0, -40.0, 5.0)
minaret('khanqah', -40.0, 39.0, 9.0, mw=3.0, md=(3.0, 3.0))

# ------------------------------------------------------------------ the Church of the Redeemer: its tall pale tower and the nave
block('redeemerNave', M['house'], 33.0, 45.0, -29.0, -16.0, -0.3, 13.0)
gable_roof('redeemerRoof', M['houseRoof'], 33.0 * S, 45.0 * S, -29.0 * S, -16.0 * S, Z0 + 13.0 * S, 4.0 * S, over=0.004, along='x')
block('redeemerTower', M['house'], 26.5, 33.5, -27.5, -20.5, -0.3, 33.0)
block('redeemerBand', M['houseRoof'], 26.2, 33.8, -27.8, -20.2, 22.0, 22.6, bevel=0)
block('redeemerEaves', M['houseRoof'], 26.1, 33.9, -27.9, -20.1, 32.9, 33.6, bevel=0)
pyramid('redeemerSpire', M['lead'], 30.0 * S, -24.0 * S, Z0 + 33.5 * S, 7.4 * S, 6.5 * S)
cross('redeemerCross', 30.0, -24.0, 39.8, h=1.8)
RW = []
for z0 in (24.0, 14.0):
    for d in (-1.3, 1.3):
        RW.append(spec(30.0 + d, -27.5, z0, 1.6, 5.0 if z0 > 20 else 3.0, (0, -1), 'round'))
        RW.append(spec(26.5, -24.0 + d, z0, 1.6, 5.0 if z0 > 20 else 3.0, (-1, 0), 'round'))
windows('redeemerWindows', M['shade'], RW, depth=0.4 * S)

# ------------------------------------------------------------------ the old city's houses: flat roofs, small domes, water tanks
KEEP_OUT = [(-23.0, 23.0, -22.0, 1.0), (-21.0, 35.5, -7.0, 37.5), (6.0, 22.0, -46.0, -33.0), (-44.0, -36.0, 35.0, 43.0), (25.0, 46.0, -30.5, -14.5), (-15.0, 7.0, -46.0, -28.0)]


def clear(x0, x1, y0, y1):
    for a0, a1, b0, b1 in KEEP_OUT:
        if x0 < a1 + 1.2 and x1 > a0 - 1.2 and y0 < b1 + 1.2 and y1 > b0 - 1.2:
            return False
    nx, ny = min(max(RX, x0), x1), min(max(RY, y0), y1)
    if math.hypot(nx - RX, ny - RY) < 19.6:
        return False
    return all(math.hypot(x, y) < R_MAX - 1.0 for x in (x0, x1) for y in (y0, y1))


HW, TANKS, PLACED = [], [], []
TREE_SPOTS = ((-16.0, -33.0), (8.0, -30.0), (-14.0, -47.0), (4.0, -50.0))
KEEP_OUT += [(x - 2.5, x + 2.5, y - 2.5, y + 2.5) for x, y in TREE_SPOTS]


def place_house(cx, cy, sizes):
    for w, d in sizes:
        x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
        if clear(x0, x1, y0, y1) and not any(x0 < a1 + 1.0 and x1 > a0 - 1.0 and y0 < b1 + 1.0 and y1 > b0 - 1.0 for a0, a1, b0, b1 in PLACED):
            break
    else:
        return
    h = rng.choice((5.5, 7.0, 8.5, 10.0, 11.5, 13.0))
    if y1 < -18.0 and abs(0.97 * cx - 0.24 * cy) < 34.0:
        # in front of the parvis: low enough to leave it in view
        depth = max(0.24 * x + 0.97 * y1 for x in (x0, x1))
        hmax = (-7.9 - 0.407 * depth) / 0.914
        if hmax < 4.0:
            return
        h = min(h, max(v for v in (4.0, 5.5, 7.0, 8.5, 10.0, 11.5, 13.0) if v <= hmax))
    PLACED.append((x0, x1, y0, y1))
    n = len(PLACED)
    block(f'house{n}', M['house'], x0, x1, y0, y1, -0.3, h, bevel=0.0002)
    block(f'houseRoof{n}', M['houseRoof'], x0 + 0.35, x1 - 0.35, y0 + 0.35, y1 - 0.35, h - 0.1, h + 0.12, bevel=0)
    for f in range(int((h - 1.5) // 3.2)):
        z = 1.2 + 3.2 * f
        for u in (0.3, 0.7):
            if rng.random() < 0.75:
                HW.append(spec(x0 + (x1 - x0) * u, y0, z, 1.1, 1.7, (0, -1), 'round' if f % 2 else 'rect'))
            if rng.random() < 0.75:
                HW.append(spec(x0, y0 + (y1 - y0) * u, z, 1.1, 1.7, (-1, 0), 'round' if f % 2 else 'rect'))
    roll = rng.random()
    if roll < 0.4 and min(w, d) > 5.6:
        r = rng.uniform(1.6, min(2.4, min(w, d) / 2 - 1.0))
        dx, dy = rng.uniform(-(w / 2 - r - 0.6), w / 2 - r - 0.6), rng.uniform(-(d / 2 - r - 0.6), d / 2 - r - 0.6)
        lat(f'houseDome{n}', M['roofDome'], [(r, 0.0), (r * 0.92, r * 0.45), (r * 0.6, r * 0.8), (0.0, r * 0.95)], P(cx + dx, cy + dy, h + 0.1), segs=24, smooth=True)
    elif roll < 0.75:
        TANKS.append((cx + rng.uniform(-w / 4, w / 4), cy + rng.uniform(-d / 4, d / 4), h))


CELL = 11.5
for i in range(-7, 8):
    for j in range(-7, 8):
        cx, cy = i * CELL + rng.uniform(-0.8, 0.8), j * CELL + rng.uniform(-0.8, 0.8)
        place_house(cx, cy, ((rng.uniform(7.0, 10.0), rng.uniform(7.0, 10.0)), (rng.uniform(5.0, 6.5), rng.uniform(5.0, 6.5))))
# a row of small houses along the front rim
for k in range(40):
    a = math.radians(185.0 + 170.0 * k / 39)
    place_house(53.5 * math.cos(a), 53.5 * math.sin(a), ((rng.uniform(4.5, 6.0), rng.uniform(4.5, 6.0)),))
for k, (tx, ty, h) in enumerate(TANKS):
    cylinder(f'tank{k}', M['tank'], 0.45 * S, 1.8 * S, (0, 0, 0), segs=12, matrix=Matrix.Translation(P(tx, ty + 0.6, h + 0.75)) @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Translation((0, 0, -0.9 * S)))
    box(f'tankPanel{k}', M['panel'], P(tx, ty - 0.6, h + 0.55), (2.0 * S, 1.2 * S, 0.08 * S), bevel=0)
glazed('houseWindows', HW, M['hsFrame'], glass=M['shade'], depth=0.35 * S, bars=False)
print('HOUSES', len(PLACED))

# ------------------------------------------------------------------ the Muristan in front: its fountain, olive trees, market people
FX, FY = -4.0, -38.0
cyl('fountainBasin', M['hsFrame'], 3.4, 0.9, P(FX, FY, -0.2), segs=8)
cyl('fountainWater', M['water'], 3.0, 0.9, P(FX, FY, -0.1), segs=8)
cyl('fountainPedestal', M['hsAshlar'], 1.3, 3.6, P(FX, FY, 0.6), segs=8)
for k in range(4):
    a = math.pi / 4 + k * math.pi / 2
    cyl(f'fountainPillar{k}', M['hsFrame'], 0.25, 3.2, P(FX + 1.9 * math.cos(a), FY + 1.9 * math.sin(a), 0.6), segs=8)
cyl('fountainCanopy', M['hsFrame'], 2.5, 0.5, P(FX, FY, 3.8), segs=8)
lat('fountainDome', M['lead'], [(2.1, 0.0), (1.9, 0.7), (1.3, 1.4), (0.5, 1.9), (0.0, 2.6)], P(FX, FY, 4.25), segs=8, smooth=False)
lat('fountainFinial', M['gold'], [(0.0, 0.0), (0.3, 0.2), (0.3, 0.5), (0.0, 0.8)], P(FX, FY, 6.8), segs=12, smooth=True)
for k, (x, y) in enumerate(TREE_SPOTS):
    tree(f'muristanOlive{k}', x * S, y * S, h=6.5 * S, r=2.8 * S, mat='leafDark', z=Z0)
for k in range(10):
    a, r = rng.uniform(0, 2 * math.pi), rng.uniform(5.0, 12.0)
    c = P(FX + r * math.cos(a), FY + r * math.sin(a), 0.0)
    if math.hypot(c.x, c.y) > PLINTH_R - 0.1:
        continue
    person(f'market{k}', c.x, c.y, rng.random() * 6, ('yellow', 'green', 'red', 'blue', 'white')[k % 5], z=c.z, scale=1.15)

# ------------------------------------------------------------------ cypresses and olives in the gaps, pilgrims on the parvis and in the streets
for k, (x, y) in enumerate(((-24.0, -26.0), (24.5, -27.0), (-60.0, -4.0), (58.0, 12.0), (-6.0, 48.0))):
    if math.hypot(x, y) < R_MAX - 3.0:
        tree(f'olive{k}', x * S, y * S, h=6.0 * S, r=2.6 * S, mat='leafDark', z=Z0)
for k in range(22):
    x, y = rng.uniform(-12.0, 12.0), rng.uniform(-19.0, -2.0)
    c = P(x, y, 0.06)
    person(f'pilgrim{k}', c.x, c.y, rng.random() * 6, ('white', 'blue', 'red', 'yellow', 'green')[k % 5], z=c.z, scale=1.15)
for k, (x, y) in enumerate(((-18.0, -28.0), (0.0, -24.0), (24.0, -24.0), (-27.0, -10.0), (27.0, 0.0), (-8.0, 40.0))):
    c = P(x, y, 0.0)
    person(f'walker{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'white')[k % 3], z=c.z, scale=1.15)

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('holy-sepulchre')
