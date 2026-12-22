# Chhatrapati Shivaji Maharaj Terminus in the high-quality look (hq.py), laid out in metres: Mumbai's
# Victorian Gothic railway headquarters round its forecourt, in buff sandstone banded with red and
# basalt grey; the central block with its rose-windowed gable between two towers, and over it the great
# octagonal drum with its pointed windows and pinnacles under the ribbed stone dome and its lantern; the
# two wings coming forward along the forecourt over their ground-floor arcades, under red tiled roofs, to
# the gabled pavilions on the street with their corner turrets; the gate piers and railings, the long
# platform sheds behind, rain trees, the road in front with a red double-decker bus and the black and
# yellow taxis, and people. (The figure of Progress on the dome is left out: a plain finial stands in
# for it, as no scan of it is to be had.) The forecourt's flagstones, the footpaths, the road, the lawns
# and the paved yard behind. The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P cst-mumbai.py -- cst-mumbai-1024.png 1024 cst-mumbai.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(base=False)
rng = random.Random(1887)
M['buff'] = material('cstBuff', '#dbbb7e', 0.75, vary='#cdab6c', vary_scale=16, bump=0.1, bump_scale=200)
M['buffLight'] = material('cstBuffLight', '#e8d6b0', 0.7, vary='#dccaa2', vary_scale=16, bump=0.08, bump_scale=200)
M['band'] = material('cstRedBand', '#a8553a', 0.75, vary='#954a32', vary_scale=20, bump=0.08, bump_scale=200)
M['basaltG'] = material('cstBasalt', '#6c7078', 0.8, vary='#5f636b', vary_scale=20, bump=0.12, bump_scale=200)
M['dome'] = material('cstDome', '#d8ccb3', 0.6, vary='#cbbfa5', vary_scale=14, bump=0.06, bump_scale=200)
M['rib'] = material('cstRib', '#9a8a6e', 0.7)
M['roofTile'] = banded(material('cstRoofTile', '#b55a3c', 0.7, vary='#a14e34', vary_scale=12, bump=0.12, bump_scale=200), 'Z', 420.0, strength=0.25)
M['shedRoof'] = material('cstShed', '#8f979c', 0.5, vary='#848c91', vary_scale=10, metallic=0.3)
M['shedColumn'] = material('cstShedColumn', '#3f5f6e', 0.6)
M['arcade'] = material('cstArcade', '#4c3d2e', 0.9)
M['frameC'] = material('cstFrame', '#f1e9d6', 0.6)
M['asphalt'] = material('cstAsphalt', '#6f6e6c', 0.85, vary='#666563', vary_scale=40, bump=0.1, bump_scale=300)
M['kerb'] = material('cstKerb', '#e6e1d6', 0.7, vary='#d9d3c6', vary_scale=30, bump=0.05, bump_scale=200)
M['lawnC'] = material('cstLawn', '#6aa548', 0.9, vary='#5d963e', vary_scale=12, bump=0.3, bump_scale=200)
M['busRed'] = material('bestRed', '#c1352b', 0.45, coat=0.3)
M['taxiBlack'] = material('taxiBlack', '#1f1f22', 0.35, coat=0.4)
M['taxiYellow'] = material('taxiYellow', '#f0c419', 0.4, coat=0.3)
M['tyre'] = material('tyre', '#1b1b1b', 0.8)
M['rainTree'] = material('rainTree', '#4f8f3a', 0.8, vary='#437f31', vary_scale=14, bump=0.4, bump_scale=90)
M['railing'] = material('cstRailing', '#2f3a36', 0.5, metallic=0.4)
M['zebra'] = material('zebra', '#f2f0ea', 0.6)

S = 0.0155             # metres to the tile's units
YO = 0.0               # the plan's middle on the tile's
Z0 = G
M['forecourt'] = ashlar('cstForecourt', '#d6cebf', '#ada492', '#cbc3b3', 1.2, 0.8, S)
M['footpath'] = ashlar('cstFootpath', '#c9c0ae', '#a29985', '#beb5a3', 0.6, 0.6, S)
M['yard'] = ashlar('cstYard', '#a9a59c', '#86827a', '#9f9b92', 3.0, 2.0, S)
R_MAX = (PLINTH_R - 0.05) / S


def P(x, y, z):
    return Vector((x * S, (y + YO) * S, Z0 + z * S))


def blk(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0003):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def groof(name, mat, x0, x1, y0, y1, z0, rise, along='x', over=0.6):
    a, b = P(x0, y0, z0), P(x1, y1, z0)
    return gable_roof(name, mat, a.x, b.x, a.y, b.y, a.z, rise * S, over=over * S, along=along)


def gable(name, mat, x0, x1, y0, y1, z0, rise, along='x'):
    """A triangular gable wall over x0..x1 (along x, its faces to ±y) or y0..y1 (along y)."""
    bm = bmesh.new()
    if along == 'x':
        xm = (x0 + x1) / 2
        f = [bm.verts.new(P(x, y0, z)) for x, z in ((x0, z0), (x1, z0), (xm, z0 + rise))]
        b = [bm.verts.new(P(x, y1, z)) for x, z in ((x0, z0), (x1, z0), (xm, z0 + rise))]
    else:
        ym = (y0 + y1) / 2
        f = [bm.verts.new(P(x0, y, z)) for y, z in ((y0, z0), (y1, z0), (ym, z0 + rise))]
        b = [bm.verts.new(P(x1, y, z)) for y, z in ((y0, z0), (y1, z0), (ym, z0 + rise))]
    add_prism(bm, f, b)
    return finish(name, bm, mat, smooth_sides=False)


BEFORE = set(bpy.data.objects)
GLASS, DARK = [], []


def win(x, y, z, w, h, nrm, shape='pointed', kind='glass'):
    c = P(x, y, 0)
    (GLASS if kind == 'glass' else DARK).append((c.x, c.y, Z0 + z * S, w * S, h * S, nrm, shape))


def bands(name, x0, x1, y0, y1, levels):
    """String courses of red stone round a block, and its basalt plinth."""
    blk(name + 'Plinth', M['basaltG'], x0 - 0.2, x1 + 0.2, y0 - 0.2, y1 + 0.2, -0.1, 1.0, bevel=0)
    for z in levels:
        blk(f'{name}Band{z:.0f}', M['band'], x0 - 0.25, x1 + 0.25, y0 - 0.25, y1 + 0.25, z - 0.35, z + 0.35, bevel=0)


def face_row(x0, x1, y, nrm, floors, step=3.6, w=1.4, h=3.2, arcade=False):
    """Windows along a face from x0 to x1 (nrm (0, ±1)), or, given nrm (±1, 0), from y=x0 to x1 at x=y."""
    n = max(1, int((x1 - x0) / step))
    for k in range(n):
        u = x0 + (x1 - x0) * (k + 0.5) / n
        for f in floors:
            z0 = 5.5 * f + 1.4
            x, yy = (u, y) if nrm[1] else (y, u)
            off = 0.06
            x, yy = x + nrm[0] * off, yy + nrm[1] * off
            if f == 0 and arcade:
                win(x, yy, 0.0, step * 0.62, 4.6, nrm, kind='dark')
            else:
                win(x, yy, z0, w, h, nrm)


def turret(name, x, y, z0, h, r, cap=2.6):
    """An octagonal corner turret: its shaft, a ring of red stone, a ribbed stone cap and a finial."""
    c = P(x, y, z0)
    cylinder(name, M['buffLight'], r * S, h * S, c, segs=8)
    cylinder(name + 'Ring', M['band'], r * 1.12 * S, 0.6 * S, P(x, y, z0 + h - 0.6), segs=8)
    lathe(name + 'Cap', M['dome'], [(rr * S, zz * S) for rr, zz in ((r * 1.08, 0.0), (r * 1.08, 0.4), (r * 1.0, r * 0.9), (r * 0.6, r * 1.9), (0.0, r * cap))], P(x, y, z0 + h), segs=8)
    cylinder(name + 'Finial', M['rib'], 0.12 * S, 1.6 * S, P(x, y, z0 + h + r * cap - 0.1), segs=6, r2=0.0)
    for k in (4, 5, 6):          # small lancets on the faces turned towards the street
        a = 2 * math.pi * (k + 0.5) / 8
        ap = r * math.cos(math.pi / 8)
        win(x + (ap + 0.05) * math.cos(a), y + (ap + 0.05) * math.sin(a), z0 + h - 3.6, r * 0.45, 2.2, (math.cos(a), math.sin(a)))


# ------------------------------------------------------------------ the ground: the forecourt, the road in front, footpaths, lawns, the yard behind
def pick(z, nz, x, y):
    X, Y = x / S, y / S - YO
    if -65.0 < Y < -49.0:
        return 1                                    # the road
    if -65.8 < Y < -48.2 or -72.6 < Y < -72.0:
        return 2                                    # the kerbs
    if Y < -72.6 or (abs(X) > 56.0 and Y > -44.0):
        return 3                                    # the lawns
    if abs(X) < 36.0 and -44.0 < Y < 12.0:
        return 0                                    # the forecourt
    return 5 if Y > 37.0 and abs(X) < 52.0 else 4  # the yard under the platform sheds, the footpaths


ground_tile(lambda x, y: 0.0, [M['forecourt'], M['asphalt'], M['kerb'], M['lawnC'], M['footpath'], M['yard']], pick, rings=320, segs=960)
for k in range(8):                          # the zebra crossing to the gate
    x = -7.0 + 2.0 * k
    blk(f'zebra{k}', M['zebra'], x, x + 1.0, -64.5, -49.5, -0.1, 0.03, bevel=0)
for k in range(-9, 10):                     # the lane lines
    if abs(11.0 * k) + 2.0 < math.sqrt(R_MAX ** 2 - (-57.0 + YO) ** 2) - 2.0:
        blk(f'lane{k}', M['zebra'], 11.0 * k - 2.0, 11.0 * k + 2.0, -57.2, -56.8, -0.1, 0.02, bevel=0)

# ------------------------------------------------------------------ the central block, its towers and gable
blk('central', M['buff'], -22.0, 22.0, 10.0, 36.0, -0.1, 22.0)
bands('central', -22.0, 22.0, 10.0, 36.0, (5.5, 11.0, 16.5, 22.0))
blk('frontis', M['buff'], -11.0, 11.0, 6.5, 10.5, -0.1, 24.0)
bands('frontis', -11.0, 11.0, 6.5, 10.5, (5.5, 11.0, 16.5, 24.0))
gable('frontGable', M['buffLight'], -11.5, 11.5, 6.2, 8.2, 24.0, 12.0)
q = P(0.0, 7.2, 0)
spire('frontPinnacle', M['buffLight'], q.x, q.y, Z0 + 35.6 * S, 0.8 * S, 5.0 * S, segs=8, finial=False)
gable('frontGableBack', M['buff'], -11.0, 11.0, 8.2, 12.0, 24.0, 11.5)
win(0.0, 6.1, 25.6, 5.2, 5.2, (0, -1), shape='round')                 # the rose window
win(0.0, 6.44, 0.0, 4.0, 6.4, (0, -1), kind='dark')                       # the great entrance
for u in (-6.5, 6.5):
    win(u, 6.44, 0.0, 3.0, 4.6, (0, -1), kind='dark')
for f in (1, 2, 3):
    for u in (-7.5, -2.6, 2.6, 7.5):
        win(u, 6.4, 5.5 * f + 1.4, 1.6, 3.4, (0, -1))
for sx in (-1, 1):
    x0, x1 = sorted((sx * 11.0, sx * 18.0))
    blk(f'tower{sx}', M['buff'], x0, x1, 5.0, 13.0, -0.1, 30.0)
    bands(f'tower{sx}', x0, x1, 5.0, 13.0, (5.5, 11.0, 16.5, 22.0, 27.5))
    blk(f'towerCornice{sx}', M['buffLight'], x0 - 0.5, x1 + 0.5, 4.5, 13.5, 29.6, 30.6)
    for f in range(5):
        win((x0 + x1) / 2, 4.94, 5.5 * f + 1.4, 1.8, 3.4, (0, -1), kind='dark' if f == 0 else 'glass')
    for cx in (x0, x1):
        for cy in (5.0, 13.0):
            turret(f'towerTurret{sx}{cx:.0f}{cy:.0f}', cx, cy, 30.0, 3.4, 1.1)
    pyramid(f'towerRoof{sx}', M['roofTile'], P((x0 + x1) / 2, 9.0, 0).x, P((x0 + x1) / 2, 9.0, 0).y, Z0 + 30.6 * S, 7.2 * S, 7.5 * S)
face_row(-22.0, -18.5, 9.94, (0, -1), (1, 2, 3))
face_row(18.5, 22.0, 9.94, (0, -1), (1, 2, 3))
groof('centralRoofL', M['roofTile'], -22.0, -12.0, 10.0, 36.0, 22.0, 8.0, along='y')
groof('centralRoofR', M['roofTile'], 12.0, 22.0, 10.0, 36.0, 22.0, 8.0, along='y')

# ------------------------------------------------------------------ the dome: the octagonal drum, its pinnacles, the ribbed dome and lantern
DX, DY = 0.0, 23.0
DR, DZ, DH = 10.8, 25.0, 16.0          # the drum's radius, foot and height
TOP = DZ + DH                          # the dome's foot
blk('domeBase', M['buff'], -12.0, 12.0, 11.0, 35.0, 21.9, 25.0)
cylinder('drum', M['buffLight'], DR * S, DH * S, P(DX, DY, DZ), segs=8)
cylinder('drumBandLow', M['band'], (DR + 0.4) * S, 0.8 * S, P(DX, DY, DZ), segs=8)
cylinder('drumBandMid', M['band'], (DR + 0.3) * S, 0.6 * S, P(DX, DY, DZ + 7.4), segs=8)
cylinder('drumBandHigh', M['band'], (DR + 0.5) * S, 1.0 * S, P(DX, DY, TOP - 1.4), segs=8)
annulus('drumGallery', M['buffLight'], (DR + 1.0) * S, (DR - 0.8) * S, Z0 + (TOP - 0.4) * S, Z0 + (TOP + 0.6) * S, segs=8, center=P(DX, DY, 0).xy)
ap = DR * math.cos(math.pi / 8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    nx, ny = math.cos(a), math.sin(a)
    for u in (-2.2, 2.2):
        win(DX + (ap + 0.05) * nx - u * ny, DY + (ap + 0.05) * ny + u * nx, DZ + 1.4, 2.0, 5.4, (nx, ny))
        win(DX + (ap + 0.05) * nx - u * ny, DY + (ap + 0.05) * ny + u * nx, DZ + 8.6, 2.0, 5.0, (nx, ny))
    c = 2 * math.pi * k / 8
    q = P(DX + (DR + 0.6) * math.cos(c), DY + (DR + 0.6) * math.sin(c), 0)
    cylinder(f'drumButtress{k}', M['buff'], 0.9 * S, DH * S, P(DX + (DR + 0.3) * math.cos(c), DY + (DR + 0.3) * math.sin(c), DZ), segs=8)
    spire(f'drumPinnacle{k}', M['buffLight'], q.x, q.y, Z0 + (TOP + 0.6) * S, 0.9 * S, 6.5 * S, segs=8, finial=False)
PROFILE = ((10.4, 0.0), (10.3, 3.0), (9.4, 7.4), (7.4, 11.6), (4.5, 15.4), (2.2, 17.4), (2.2, 17.5))
lathe('dome', M['dome'], [(r * S, z * S) for r, z in PROFILE], P(DX, DY, TOP + 0.5), segs=8)
for k in range(8):
    a = 2 * math.pi * k / 8
    tube(f'domeRib{k}', M['rib'], [P(DX + (r + 0.25) * math.cos(a), DY + (r + 0.25) * math.sin(a), TOP + 0.5 + z) for r, z in PROFILE[:-1]], 0.42 * S)
for k in range(8):                          # small dormer lights on the dome
    a = 2 * math.pi * (k + 0.5) / 8
    win(DX + 8.45 * math.cos(a), DY + 8.45 * math.sin(a), TOP + 0.5 + 6.6, 1.2, 2.0, (math.cos(a), math.sin(a)))
LT = TOP + 0.5 + 17.4
cylinder('lantern', M['buffLight'], 2.4 * S, 4.0 * S, P(DX, DY, LT), segs=8)
lathe('lanternCap', M['dome'], [(r * S, z * S) for r, z in ((2.7, 0.0), (2.6, 0.8), (1.5, 2.4), (0.0, 3.4))], P(DX, DY, LT + 4.0), segs=8)
lathe('finial', M['rib'], [(r * S, z * S) for r, z in ((0.55, 0.0), (0.6, 0.6), (0.28, 1.3), (0.45, 2.0), (0.0, 4.6))], P(DX, DY, LT + 7.3), segs=12, smooth=True)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    win(DX + 2.26 * math.cos(a), DY + 2.26 * math.sin(a), LT + 0.6, 0.9, 2.6, (math.cos(a), math.sin(a)), kind='dark')

# ------------------------------------------------------------------ the back ranges and the two wings along the forecourt
for sx in (-1, 1):
    x0, x1 = sorted((sx * 22.0, sx * 36.0))
    blk(f'range{sx}', M['buff'], x0, x1, 12.0, 32.0, -0.1, 17.0)
    bands(f'range{sx}', x0, x1, 12.0, 32.0, (5.5, 11.0, 16.5))
    groof(f'rangeRoof{sx}', M['roofTile'], x0, x1, 12.0, 32.0, 17.0, 9.0, along='x')
    face_row(x0 + 1.0, x1 - 1.0, 11.94, (0, -1), (0, 1, 2), arcade=True)
    # the wing: its inner face on the forecourt
    w0, w1 = sorted((sx * 36.0, sx * 50.0))
    blk(f'wing{sx}', M['buff'], w0, w1, -24.0, 32.0, -0.1, 17.0)
    bands(f'wing{sx}', w0, w1, -24.0, 32.0, (5.5, 11.0, 16.5))
    groof(f'wingRoof{sx}', M['roofTile'], w0, w1, -24.0, 32.0, 17.0, 9.5, along='y')
    inner = sx * 36.0 - sx * 0.06
    face_row(-23.0, 11.0, inner, (-sx, 0), (0, 1, 2), arcade=True)
    outer = sx * 50.0 + sx * 0.06
    face_row(-23.0, 31.0, outer, (sx, 0), (1, 2))
    for y in (-18.0, -9.0, 0.0, 9.0):     # gabled dormers on the roofs, pinnacles between them
        for face, dx in ((36.0, -1), (50.0, 1)):
            fx = sx * face
            gable(f'dormer{sx}{face:.0f}{y:.0f}', M['buffLight'], fx + sx * dx * 0.4, fx - sx * dx * 2.8, y - 2.6, y + 2.6, 16.9, 5.2, along='y')
            win(fx + sx * dx * 0.45, y, 17.6, 1.3, 3.0, (sx * dx, 0))
            q = P(fx + sx * dx * 0.2, y + 4.5, 0)
            spire(f'eavePinnacle{sx}{face:.0f}{y:.0f}', M['buffLight'], q.x, q.y, Z0 + 16.9 * S, 0.45 * S, 3.6 * S, segs=8, finial=False)
    for x in (24.5, 29.0, 33.5):
        gable(f'rangeDormer{sx}{x:.0f}', M['buffLight'], sx * x - 2.2, sx * x + 2.2, 11.6, 14.6, 16.9, 4.8)
        win(sx * x, 11.55, 17.6, 1.2, 2.8, (0, -1))
    # the pavilion on the street: four storeys under its gable, turrets at its corners
    p0, p1 = sorted((sx * 33.0, sx * 53.0))
    blk(f'pavilion{sx}', M['buff'], p0, p1, -40.0, -24.0, -0.1, 22.0)
    bands(f'pavilion{sx}', p0, p1, -40.0, -24.0, (5.5, 11.0, 16.5, 22.0))
    gable(f'pavilionGable{sx}', M['buffLight'], p0 + 1.0, p1 - 1.0, -40.3, -38.3, 22.0, 11.0)
    q = P((p0 + p1) / 2, -39.3, 0)
    spire(f'gablePinnacle{sx}', M['buffLight'], q.x, q.y, Z0 + 32.6 * S, 0.7 * S, 4.8 * S, segs=8, finial=False)
    groof(f'pavilionRoof{sx}', M['roofTile'], p0 + 1.0, p1 - 1.0, -38.3, -24.0, 22.0, 10.6, along='y')
    win((p0 + p1) / 2, -40.4, 23.6, 3.6, 3.6, (0, -1), shape='round')
    face_row(p0 + 1.5, p1 - 1.5, -40.06, (0, -1), (0, 1, 2, 3), arcade=True)
    face_row(-39.0, -25.0, (p0 if sx < 0 else p1) + sx * 0.06, (sx, 0), (1, 2, 3))
    face_row(-39.0, -25.0, (p1 if sx < 0 else p0) - sx * 0.06, (-sx, 0), (0, 1, 2, 3), arcade=True)
    for cx in (p0, p1):
        turret(f'pavTurret{sx}{cx:.0f}', cx, -40.0, 22.0, 5.0, 1.6, cap=3.0)
        turret(f'pavTurretBack{sx}{cx:.0f}', cx, -24.0, 22.0, 3.0, 1.2)
    for cx in (w0, w1):
        turret(f'wingTurret{sx}{cx:.0f}', cx, 32.0, 17.0, 3.0, 1.2)
    turret(f'centralTurret{sx}', sx * 22.0, 36.0, 22.0, 3.4, 1.3)
    turret(f'centralFront{sx}', sx * 22.0, 10.0, 22.0, 3.4, 1.3)

# ------------------------------------------------------------------ the gate piers and the railings on the street
for sx in (-1, 1):
    for gx in (sx * 8.0, sx * 20.0):
        blk(f'pier{gx:.0f}', M['buffLight'], gx - 1.3, gx + 1.3, -45.3, -42.7, -0.1, 6.0)
        blk(f'pierBand{gx:.0f}', M['band'], gx - 1.45, gx + 1.45, -45.45, -42.55, 3.6, 4.2, bevel=0)
        pyramid(f'pierCap{gx:.0f}', M['dome'], P(gx, -44.0, 0).x, P(gx, -44.0, 0).y, Z0 + 6.0 * S, 3.0 * S, 2.6 * S)
    for a0, a1 in ((sx * 9.3, sx * 18.7), (sx * 21.3, sx * 33.0)):
        x0, x1 = sorted((a0, a1))
        blk(f'railWall{x0:.0f}', M['basaltG'], x0, x1, -44.6, -43.4, -0.1, 0.9, bevel=0)
        n = int((x1 - x0) / 0.8)
        bm = bmesh.new()
        for k in range(n + 1):
            c = P(x0 + (x1 - x0) * k / n, -44.0, 1.85)
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal((0.08 * S, 0.08 * S, 1.9 * S, 1)))
        c = P((x0 + x1) / 2, -44.0, 2.75)
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal(((x1 - x0) * S, 0.1 * S, 0.1 * S, 1)))
        finish(f'railing{x0:.0f}', bm, M['railing'], smooth_sides=False)
    blk(f'sideWall{sx}', M['basaltG'], sx * 33.0 - 0.6, sx * 33.0 + 0.6, -43.4, -40.0, -0.1, 0.9, bevel=0)

# ------------------------------------------------------------------ the platform sheds behind
for k, cx in enumerate((-39.0, -13.0, 13.0, 39.0)):
    y0, y1 = 38.0, (72.0 if abs(cx) > 20 else 82.0)
    groof(f'shed{k}', M['shedRoof'], cx - 12.5, cx + 12.5, y0, y1, 9.0, 3.6, along='y', over=0.3)
    bm = bmesh.new()
    for sx in (-1, 1):
        for y in range(int(y0) + 2, int(y1), 8):
            c = P(cx + sx * 11.5, y, 4.4)
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal((0.5 * S, 0.5 * S, 9.0 * S, 1)))
    finish(f'shedColumns{k}', bm, M['shedColumn'], smooth_sides=False)

# ------------------------------------------------------------------ rain trees, the road's traffic and people
for k, (x, y, r) in enumerate(((-64.0, -34.0, 7.0), (-74.0, -14.0, 7.5), (-66.0, 8.0, 7.0), (-78.0, 28.0, 6.5), (64.0, -34.0, 7.0), (75.0, -12.0, 7.5), (66.0, 10.0, 7.0), (77.0, 30.0, 6.5),
                                (-62.0, 40.0, 6.0), (62.0, 42.0, 6.0), (-44.0, -74.0, 6.0), (44.0, -74.0, 6.0))):
    if math.hypot(x, y + YO) + r < R_MAX:
        c = P(x, y, 0)
        tree(f'rainTree{k}', c.x, c.y, h=12.0 * S, r=r * S, mat='rainTree', z=Z0 - 0.1 * S)


def bus(name, x, y, rot):
    m = Matrix.Translation(P(x, y, 0.0)) @ Matrix.Rotation(rot, 4, 'Z')
    box_m(name, M['busRed'], m @ Matrix.Translation((0, 0, 2.35 * S)), (11.0 * S, 2.6 * S, 4.0 * S), bevel=0.5 * S)
    for sv in (-1, 1):
        for z0 in (1.4, 3.3):
            box_m(f'{name}Win{sv}{z0}', M['window'], m @ Matrix.Translation((0.3 * S, sv * 1.31 * S, (z0 + 0.5) * S)), (9.6 * S, 0.06 * S, 1.0 * S))
        for wx in (-3.6, 3.6):
            cylinder(f'{name}Wheel{sv}{wx}', M['tyre'], 0.55 * S, 0.35 * S, (0, 0, -0.175 * S), segs=14, matrix=m @ Matrix.Translation((wx * S, sv * 1.2 * S, 0.55 * S)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    box_m(name + 'Front', M['window'], m @ Matrix.Translation((5.51 * S, 0, 2.6 * S)), (0.06 * S, 2.2 * S, 2.6 * S))


def taxi(name, x, y, rot):
    m = Matrix.Translation(P(x, y, 0.0)) @ Matrix.Rotation(rot, 4, 'Z')
    box_m(name, M['taxiBlack'], m @ Matrix.Translation((0, 0, 0.75 * S)), (4.0 * S, 1.6 * S, 0.8 * S), bevel=0.2 * S)
    box_m(name + 'Cabin', M['window'], m @ Matrix.Translation((-0.2 * S, 0, 1.4 * S)), (2.2 * S, 1.45 * S, 0.65 * S), bevel=0.1 * S)
    box_m(name + 'Roof', M['taxiYellow'], m @ Matrix.Translation((-0.2 * S, 0, 1.78 * S)), (2.0 * S, 1.4 * S, 0.12 * S), bevel=0.05 * S)
    for u in (-1.3, 1.3):
        for v in (-0.8, 0.8):
            cylinder(f'{name}Wheel{u}{v}', M['tyre'], 0.33 * S, 0.22 * S, (0, 0, -0.11 * S), segs=12, matrix=m @ Matrix.Translation((u * S, v * S, 0.33 * S)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))


bus('bus', -26.0, -53.2, 0.0)
for k, (x, y, rot) in enumerate(((-48.0, -53.5, 0.0), (-6.0, -53.0, 0.0), (14.0, -53.4, 0.0), (32.0, -60.6, math.pi), (-14.0, -60.8, math.pi), (52.0, -60.4, math.pi), (4.0, -33.0, 0.3), (-20.0, -28.0, 1.6))):
    if math.hypot(x, y + YO) + 3.0 < R_MAX:
        taxi(f'taxi{k}', x, y, rot)
for k, (x, y, shirt) in enumerate(((-3.0, -38.0, 'red'), (2.5, -35.0, 'blue'), (-10.0, -20.0, 'yellow'), (12.0, -14.0, 'green'), (6.0, -4.0, 'white'), (-15.0, -6.0, 'red'),
                                  (-30.0, -46.5, 'blue'), (26.0, -46.6, 'yellow'), (0.0, -70.0, 'green'), (-12.0, -70.5, 'red'), (10.0, -71.0, 'white'))):
    if math.hypot(x, y + YO) < R_MAX:
        c = P(x, y, 0)
        person(f'p{k}', c.x, c.y, rng.random() * 6, shirt, z=Z0, scale=0.75)

glazed('windows', GLASS, M['band'], depth=0.35 * S)
windows('arcades', M['arcade'], DARK, depth=0.5 * S)

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('cst-mumbai')
