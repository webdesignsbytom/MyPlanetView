# Santa Maria delle Grazie in Milan in the high-quality look (hq.py), laid out in metres (drawn nearer
# together): the Lombard brick church of the Last Supper on its paved piazza; the west front's broken
# gable with its pilasters and pinnacles, the little Renaissance porch on two columns, the great round
# window; the long flank of chapels with their round windows and the white arched frieze, the nave's
# round clerestory windows; at the east end Bramante's tribune, a great brick cube with three round
# apses under half-domes, pilasters and a frieze of roundels, the sixteen-sided drum with its open gallery
# of arches, the low tiled roof and the lantern; the campanile beside it; to the north-west the long
# refectory whose end wall holds Leonardo's painting; and Corso Magenta in front with an orange tram.
# Run: blender -b --factory-startup -P last-supper.py -- last-supper-1024.png 1024 last-supper.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1497)
M['smgPave'] = masonry('smgPave', '#d9cfbd', '#b9ad97', scale=110.0, vary='#cfc4b0')
bpy.data.objects['turf'].data.materials[0] = M['smgPave']
M['smgBrick'] = banded(material('smgBrick', '#c4643f', 0.78, vary='#a9512f', vary_scale=35, bump=0.1, bump_scale=220), 'Z', 75.0, strength=0.12)
M['smgTrim'] = material('smgTrim', '#f0e8d7', 0.55, vary='#e3d9c5', vary_scale=20)
M['smgRoofX'] = banded(material('smgRoofX', '#bb5d3d', 0.66, vary='#a54c31', vary_scale=12), 'X', 95.0, strength=0.3)
M['smgRoofY'] = banded(material('smgRoofY', '#bb5d3d', 0.66, vary='#a54c31', vary_scale=12), 'Y', 95.0, strength=0.3)
M['smgRoad'] = material('smgRoad', '#5b5d60', 0.85, vary='#646669', vary_scale=40, bump=0.15, bump_scale=300)
M['smgTram'] = material('smgTram', '#e5862b', 0.45, vary='#de7d24', vary_scale=20, coat=0.3)
M['smgCream'] = material('smgCream', '#efe5c8', 0.5)

S = 0.027               # metres to the tile's units
CX0, CY0 = 6.0, 6.0
RC = (PLINTH_R - 0.006) / S
FX = -30.0              # the west front
TX0, TX1 = 20.0, 44.0   # the tribune
TY = 14.0               # its half width (as the aisles)


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


BEFORE = set(bpy.data.objects)
BRICK, TRIM, ROOFX, ROOFY, TERRA, LEAD, GLASSB, DARKB = (bmesh.new() for _ in range(8))
GLASS, DARK = [], []


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def prism_x(bm, x0, x1, prof):
    """A solid from an outline in (y, z), from x0 to x1."""
    add_prism(bm, [bm.verts.new(P(x0, y, z)) for y, z in prof], [bm.verts.new(P(x1, y, z)) for y, z in prof])


def prism_y(bm, y0, y1, prof):
    add_prism(bm, [bm.verts.new(P(x, y0, z)) for x, z in prof], [bm.verts.new(P(x, y1, z)) for x, z in prof])


def spec(lst, x, y, z, w, h, nx, ny, shape):
    q = P(x, y, z)
    lst.append((q.x, q.y, q.z, w * S, h * S, (nx, ny), shape))


def disc(bm, x, y, z, nx, ny, r, depth, segs=24):
    q = P(x, y, z)
    rot = Vector((nx, ny, 0)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r * S, radius2=r * S, depth=depth * S, matrix=Matrix.Translation(q) @ rot)


def roundel(x, y, z, nx, ny, r, glass=True):
    """A round window or roundel: a white stone ring round a glass (or dark) disc, on a wall facing (nx, ny)."""
    disc(TRIM, x + nx * 0.12, y + ny * 0.12, z, nx, ny, r, 0.3)
    disc(GLASSB if glass else DARKB, x + nx * 0.3, y + ny * 0.3, z, nx, ny, r * 0.7, 0.12)


def radial_box(bm, cx, cy, ang, r0, r1, w, z0, z1):
    rm = (r0 + r1) / 2
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(cx + rm * math.cos(ang), cy + rm * math.sin(ang), (z0 + z1) / 2)) @
                          Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal(((r1 - r0) * S, w * S, (z1 - z0) * S, 1)))


# ------------------------------------------------------------------ the west front
FRONT = [(-14.0, 0.0), (14.0, 0.0), (14.0, 15.5), (7.6, 19.0), (7.6, 24.5), (0.0, 31.0), (-7.6, 24.5), (-7.6, 19.0), (-14.0, 15.5)]
prism_x(BRICK, FX - 0.6, FX + 1.2, [(y, z - 0.2 if z == 0.0 else z) for y, z in FRONT])
for (ya, za), (yb, zb) in zip(FRONT[2:] + [FRONT[0]], FRONT[3:] + [FRONT[1]]):      # the white arched frieze under its edges
    if za < 1.0 or zb < 1.0 or abs(ya - yb) < 0.1:
        continue
    prism_x(TRIM, FX - 0.85, FX - 0.5, [(ya, za - 0.15), (yb, zb - 0.15), (yb, zb - 1.0), (ya, za - 1.0)])
for y, top in ((-14.0, 17.5), (-7.6, 26.6), (7.6, 26.6), (14.0, 17.5)):             # its pilasters and pinnacles
    box3(BRICK, FX - 1.3, y - 0.8, FX + 0.4, y + 0.8, -0.2, top)
    box3(TRIM, FX - 1.45, y - 0.95, FX + 0.55, y + 0.95, top, top + 0.4)
    lathe(f'pinnacle{y:.0f}', M['smgTrim'], [(0.7 * S, 0.0), (0.7 * S, 0.8 * S), (0.0, 3.0 * S)], P(FX - 0.45, y, top + 0.4), segs=8)
box3(TRIM, FX - 1.0, -14.2, FX - 0.5, 14.2, 0.0, 0.8)
roundel(FX - 0.6, 0.0, 18.0, -1.0, 0.0, 2.7)                                     # the great round window
for y in (-10.8, 10.8):
    roundel(FX - 0.6, y, 11.0, -1.0, 0.0, 1.4)
    spec(GLASS, FX - 0.6, y, 3.4, 1.3, 4.4, -1.0, 0.0, 'round')
for y in (-4.6, 4.6):
    spec(GLASS, FX - 0.6, y, 10.5, 0.9, 3.6, -1.0, 0.0, 'round')
spec(DARK, FX - 0.6, 0.0, 0.0, 3.0, 6.2, -1.0, 0.0, 'round')                      # the door
for y in (-2.6, 2.6):                                                            # the porch
    cylinder(f'porchCol{y:.0f}', M['smgTrim'], 0.34 * S, 7.6 * S, P(FX - 3.0, y, 0.0), segs=16)
    box3(TRIM, FX - 3.5, y - 0.5, FX - 2.5, y + 0.5, -0.2, 0.6)
box3(TRIM, FX - 3.7, -3.3, FX - 0.6, 3.3, 7.6, 8.5)
prism_x(TRIM, FX - 3.7, FX - 0.6, [(-3.5, 8.5), (3.5, 8.5), (0.0, 10.7)])
prism_x(TERRA, FX - 3.9, FX - 0.6, [(-3.8, 8.4), (3.8, 8.4), (0.0, 10.9), (0.0, 11.1), (-3.8, 8.6)])

# ------------------------------------------------------------------ the nave, the aisles and their chapels
box3(BRICK, FX + 1.0, -7.6, TX0 + 0.5, 7.6, -0.2, 24.0)
prism_x(ROOFX, FX + 1.0, TX0 + 0.5, [(-8.3, 23.8), (8.3, 23.8), (0.0, 29.6)])
for sgn in (-1, 1):
    box3(BRICK, FX + 1.0, min(sgn * TY, sgn * 7.6), TX0 + 0.5, max(sgn * TY, sgn * 7.6), -0.2, 14.5)
    prism_x(ROOFX, FX + 1.0, TX0 + 0.5, [(sgn * (TY + 0.6), 14.3), (sgn * 7.6, 18.2), (sgn * 7.6, 18.7), (sgn * (TY + 0.6), 14.8)])
    box3(TRIM, FX + 1.0, sgn * TY - 0.25, TX0 + 0.5, sgn * TY + 0.25, 13.4, 14.3)
xs = [FX + 1.0 + (TX0 - FX - 1.0) * k / 7 for k in range(8)]
for k, x in enumerate(xs):                                                       # the flank: pilasters, round windows
    box3(TRIM, x - 0.35, -TY - 0.3, x + 0.35, -TY + 0.1, -0.2, 13.4)
    if k < 7:
        xm = (x + xs[k + 1]) / 2
        roundel(xm, -TY, 9.4, 0.0, -1.0, 1.5)
        spec(GLASS, xm, -TY, 2.6, 1.1, 3.8, 0.0, -1.0, 'round')
        roundel(xm, -7.6, 21.0, 0.0, -1.0, 1.1)
box3(TRIM, FX + 1.0, -7.85, TX0 + 0.5, -7.35, 23.0, 23.8)

# ------------------------------------------------------------------ Bramante's tribune
box3(BRICK, TX0, -TY, TX1, TY, -0.2, 25.6)
box3(TRIM, TX0 - 0.4, -TY - 0.4, TX1 + 0.4, TY + 0.4, 25.4, 26.3)
for x in (TX0, TX1):
    for y in (-TY, TY):
        box3(TRIM, x - 0.8, y - 0.8, x + 0.8, y + 0.8, -0.2, 25.4)
APSES = [((32.0, -TY), -math.pi / 2), ((32.0, TY), math.pi / 2), ((TX1, 0.0), 0.0)]
AR = 8.5
for (cx, cy), facing in APSES:
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=64, radius1=AR * S, radius2=AR * S, depth=17.4 * S, matrix=Matrix.Translation(P(cx, cy, 8.5)))
    finish(f'apse{cx:.0f}{cy:.0f}', bm, M['smgBrick'])
    prof = [(AR + 0.35, 0.0), (AR + 0.35, 0.3), (AR - 0.1, 2.0), (AR - 1.4, 4.2), (AR - 3.4, 6.0), (AR - 5.9, 7.1), (0.0, 7.5)]
    lathe(f'halfDome{cx:.0f}{cy:.0f}', M['terracotta'], [(r * S, z * S) for r, z in prof], P(cx, cy, 17.0), segs=64, smooth=True)
    annulus(f'apseCornice{cx:.0f}{cy:.0f}', M['smgTrim'], (AR + 0.45) * S, (AR - 0.5) * S, P(0, 0, 16.4).z, P(0, 0, 17.1).z, segs=64, center=P(cx, cy, 0)[:2])
    for j in range(-3, 4):                                                       # its pilasters and windows
        a = facing + j * math.pi / 8
        radial_box(TRIM, cx, cy, a, AR - 0.2, AR + 0.3, 0.8, -0.2, 16.4)
        if j < 3:
            am = a + math.pi / 16
            nx, ny = math.cos(am), math.sin(am)
            spec(GLASS, cx + AR * nx, cy + AR * ny, 6.2, 1.4, 5.0, nx, ny, 'round')
            roundel(cx + AR * nx, cy + AR * ny, 13.6, nx, ny, 0.9)
for x in [TX0 + 1.8 + 2.35 * k for k in range(10)]:                               # the frieze of roundels
    if abs(x - 32.0) > 5.6:
        roundel(x, -TY, 22.8, 0.0, -1.0, 0.8, glass=False)
DZ0, DR = 26.3, 11.0                                                              # the drum
lathe('drum', M['smgBrick'], [(DR * S, 0.0), (DR * S, 6.0 * S)], P(32.0, 0.0, DZ0), segs=16)
lathe('drumCore', M['smgBrick'], [(10.0 * S, 0.0), (10.0 * S, 4.4 * S)], P(32.0, 0.0, DZ0 + 6.0), segs=32)
annulus('drumBand', M['smgTrim'], (DR + 0.25) * S, 9.5 * S, P(0, 0, DZ0 + 5.8).z, P(0, 0, DZ0 + 6.2).z, segs=32, center=P(32.0, 0.0, 0)[:2])
for k in range(16):
    a = 2 * math.pi * (k + 0.5) / 16
    rr = DR * math.cos(math.pi / 16)
    roundel(32.0 + rr * math.cos(a), rr * math.sin(a), DZ0 + 3.0, math.cos(a), math.sin(a), 1.0)
    a2 = 2 * math.pi * k / 16
    radial_box(TRIM, 32.0, 0.0, a2, DR - 0.3, DR + 0.25, 0.6, DZ0, DZ0 + 5.8)
GZ = DZ0 + 6.2                                                                     # the gallery
COLS = bmesh.new()
for k in range(32):
    a = 2 * math.pi * k / 32
    q = P(32.0 + 11.1 * math.cos(a), 11.1 * math.sin(a), GZ)
    bmesh.ops.create_cone(COLS, cap_ends=True, segments=10, radius1=0.24 * S, radius2=0.2 * S, depth=2.2 * S, matrix=Matrix.Translation((q.x, q.y, q.z + 1.1 * S)))
finish('galleryColumns', COLS, M['smgTrim'], smooth_all=True)
arcade_ring('gallery', M['smgBrick'], 11.4 * S, 0.6 * S, P(0, 0, GZ + 2.2).z, 1.7 * S, 32, 0.95 * S, center=P(32.0, 0.0, 0)[:2])
annulus('galleryCornice', M['smgTrim'], 11.9 * S, 9.6 * S, P(0, 0, GZ + 3.9).z, P(0, 0, GZ + 4.4).z, segs=32, center=P(32.0, 0.0, 0)[:2])
RZ = GZ + 4.4
lathe('tribuneRoof', M['terracotta'], [(12.1 * S, 0.0), (12.1 * S, 0.35 * S), (3.0 * S, 6.0 * S), (0.0, 6.0 * S)], P(32.0, 0.0, RZ), segs=16)
LZ = RZ + 6.0                                                                      # the lantern
lathe('lantern', M['smgTrim'], [(2.7 * S, 0.0), (2.7 * S, 3.0 * S), (3.1 * S, 3.0 * S), (3.1 * S, 3.4 * S), (0.0, 3.4 * S)], P(32.0, 0.0, LZ), segs=16)
for k in range(8):
    a = 2 * math.pi * (k + 0.25) / 8
    rr = 2.62
    spec(DARK, 32.0 + rr * math.cos(a), rr * math.sin(a), LZ + 0.6, 0.7, 1.9, math.cos(a), math.sin(a), 'round')
lathe('lanternCap', M['lead'], [(3.0 * S, 0.0), (3.0 * S, 0.3 * S), (1.6 * S, 1.6 * S), (0.4 * S, 2.6 * S), (0.0, 2.8 * S)], P(32.0, 0.0, LZ + 3.4), segs=16, smooth=True)
cylinder('lanternSpike', M['bronze'], 0.12 * S, 2.0 * S, P(32.0, 0.0, LZ + 6.0), segs=8)
lathe('lanternBall', M['bronze'], [(0.0, 0.0), (0.4 * S, 0.15 * S), (0.42 * S, 0.4 * S), (0.0, 0.75 * S)], P(32.0, 0.0, LZ + 6.1), segs=12, smooth=True)
bar('lanternCross', M['bronze'], P(32.0, -0.7, LZ + 7.4), P(32.0, 0.7, LZ + 7.4), 0.2 * S)

# ------------------------------------------------------------------ the campanile
KX, KY = 15.0, 18.0
box3(BRICK, KX - 3.0, KY - 3.0, KX + 3.0, KY + 3.0, -0.2, 33.0)
for sx in (-1, 1):
    for sy in (-1, 1):
        box3(TRIM, KX + sx * 3.0 - 0.45, KY + sy * 3.0 - 0.45, KX + sx * 3.0 + 0.45, KY + sy * 3.0 + 0.45, 14.0, 38.4)
box3(BRICK, KX - 2.9, KY - 2.9, KX + 2.9, KY + 2.9, 33.0, 38.0)
box3(TRIM, KX - 3.4, KY - 3.4, KX + 3.4, KY + 3.4, 38.0, 38.6)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (0.0, 1.0), (1.0, 0.0)):
    for off in (-1.1, 1.1):
        spec(DARK, KX + 2.9 * nx + off * abs(ny), KY + 2.9 * ny + off * abs(nx), 33.6, 1.3, 3.6, nx, ny, 'round')
    roundel(KX + 3.0 * nx, KY + 3.0 * ny, 30.0, nx, ny, 0.8, glass=False)
lathe('campanileDrum', M['smgBrick'], [(2.5 * S, 0.0), (2.5 * S, 2.2 * S)], P(KX, KY, 38.6), segs=8)
lathe('campanileSpire', M['terracotta'], [(2.8 * S, 0.0), (2.8 * S, 0.3 * S), (0.0, 6.0 * S)], P(KX, KY, 40.8), segs=8)
cylinder('campanileSpike', M['bronze'], 0.1 * S, 1.6 * S, P(KX, KY, 46.7), segs=6)

# ------------------------------------------------------------------ the refectory of the Last Supper
RX0, RX1, RY0, RY1 = -34.0, -25.0, 18.0, 41.0
box3(BRICK, RX0, RY0, RX1, RY1, -0.2, 12.6)
prism_y(BRICK, RY0, RY1, [(RX0, 12.4), (RX1, 12.4), ((RX0 + RX1) / 2, 16.9)])
prism_y(ROOFY, RY0 - 0.4, RY1 + 0.4, [(RX0 - 0.7, 12.3), ((RX0 + RX1) / 2, 17.2), (RX1 + 0.7, 12.3), (RX1 + 0.7, 12.8), ((RX0 + RX1) / 2, 17.7), (RX0 - 0.7, 12.8)])
box3(TRIM, RX0 - 0.3, RY0 - 0.3, RX1 + 0.3, RY1 + 0.3, 11.6, 12.4)
for k in range(6):
    y = RY0 + 2.0 + (RY1 - RY0 - 4.0) * (k + 0.5) / 6
    spec(GLASS, RX0, y, 6.6, 1.5, 4.0, -1.0, 0.0, 'round')
for k in range(7):
    y = RY0 + 2.0 + (RY1 - RY0 - 4.0) * k / 6
    box3(BRICK, RX0 - 0.8, y - 0.55, RX0 + 0.1, y + 0.55, -0.2, 10.8)
roundel((RX0 + RX1) / 2, RY0, 13.4, 0.0, -1.0, 1.4)
for x in (RX0 + 2.6, RX1 - 2.6):
    spec(GLASS, x, RY0, 6.0, 1.4, 4.2, 0.0, -1.0, 'round')
spec(DARK, (RX0 + RX1) / 2, RY0, 0.0, 2.0, 3.6, 0.0, -1.0, 'rect')
box3(BRICK, RX1, 14.6, RX1 + 4.0, RY0 + 6.0, -0.2, 7.0)                          # the cloister's wing behind

# ------------------------------------------------------------------ Corso Magenta: the road, the tram lines, a tram
ROAD = [(-60.0, -33.0), (70.0, -33.0), (70.0, -24.5), (-60.0, -24.5)]
slab('road', M['smgRoad'], [((x - CX0) * S, (y - CY0) * S) for x, y in ROAD], G - 0.004, G + 0.0012)
for yr in (-29.6, -28.2):
    slab(f'rail{yr:.0f}', M['steel'], [((x - CX0) * S, (y - CY0) * S) for x, y in ((-60.0, yr - 0.08), (70.0, yr - 0.08), (70.0, yr + 0.08), (-60.0, yr + 0.08))], G, G + 0.0022)
TRAM = bmesh.new()
TX_, TY_ = -2.0, -28.9
box3(TRAM, TX_ - 7.0, TY_ - 1.2, TX_ + 7.0, TY_ + 1.2, 0.35, 2.0)
CREAM = bmesh.new()
box3(CREAM, TX_ - 7.0, TY_ - 1.2, TX_ + 7.0, TY_ + 1.2, 2.0, 3.3)
box3(TRAM, TX_ - 6.9, TY_ - 1.1, TX_ + 6.9, TY_ + 1.1, 3.3, 3.55)
for k in range(8):
    spec(GLASS, TX_ - 6.0 + 1.65 * k + 0.5, TY_ - 1.2, 2.15, 1.1, 1.0, 0.0, -1.0, 'rect')
for e in (-1, 1):
    spec(GLASS, TX_ + e * 7.0, TY_, 2.1, 1.6, 1.1, e, 0.0, 'rect')
finish('tram', TRAM, M['smgTram'], smooth_sides=False)
finish('tramCream', CREAM, M['smgCream'], smooth_sides=False)
bar('pantograph', M['iron'], P(TX_ + 1.0, TY_, 3.55), P(TX_ + 0.2, TY_, 5.0), 0.08 * S)

# ------------------------------------------------------------------ trees and people
for x, y in ((-46.0, -16.0), (-46.0, -6.0), (-45.0, 4.0), (48.0, -20.0), (52.0, -9.0), (-20.0, 40.0), (-13.0, 33.0), (-8.0, 44.0), (-21.0, 50.0), (-2.0, 37.0)):
    if rad(x, y) < RC - 6.0:
        tree(f'tree{x:.0f}{y:.0f}', (x - CX0) * S, (y - CY0) * S, h=9.0 * S * 1.15, r=3.3 * S, mat='leaf')
SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(rng.uniform(-44.0, -36.0), rng.uniform(-20.0, 12.0)) for _ in range(10)] + [(rng.uniform(-40.0, 30.0), rng.uniform(-23.0, -21.0)) for _ in range(7)] + \
        [(rng.uniform(-40.0, -36.0), rng.uniform(16.0, 34.0)) for _ in range(4)]
for k, (x, y) in enumerate(SPOTS):
    if rad(x, y) > RC - 5.0:
        continue
    person(f'visitor{k}', (x - CX0) * S, (y - CY0) * S, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC)

for bm, name, mat in ((BRICK, 'brick', 'smgBrick'), (TRIM, 'trim', 'smgTrim'), (ROOFX, 'roofX', 'smgRoofX'), (ROOFY, 'roofY', 'smgRoofY'),
                      (TERRA, 'terra', 'terracotta'), (LEAD, 'lead', 'lead'), (GLASSB, 'glassDiscs', 'window'), (DARKB, 'darkDiscs', 'shadow')):
    finish(name, bm, M[mat], smooth_sides=False)
windows('glass', M['window'], GLASS, depth=0.4 * S)
windows('openings', M['shadow'], DARK, depth=0.5 * S)

R = Matrix.Rotation(math.radians(12.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('last-supper')
