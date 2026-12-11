# Cusco Cathedral in the high-quality look (hq.py), laid out in metres facing the Plaza de Armas: the
# Basilica of the Assumption in grey-brown andesite on its raised atrium with steps, its carved front
# like a retablo in two storeys of paired columns round the great arched portal, the window above and
# the crest with its niche and cross; the two square bell towers with their open belfries, their
# bells, corner finials and little domed cupolas with lanterns; the hall church's three whitewashed
# vaults behind with their lanterns and buttressed walls; El Triunfo beside it with its dome, and the
# Holy Family with its two small turrets; the plaza's gardens and stone fountain (its statue left
# out), the arcaded colonial houses with wooden balconies and tiled roofs, and the green hills of
# the city round about with whitewashed houses and eucalyptus; people.
# Run: blender -b --factory-startup -P cusco.py -- cusco-1024.png 1024 cusco.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import wood_material

setup(top='paving')
rng = random.Random(1654)
S = 0.022
TURN = math.radians(-12.0)
R_EDGE = PLINTH_R - 0.04

M['andesite'] = cavity(ashlar('cuscoAndesite', '#8e7c6d', '#6a5a4e', '#9b8878', 1.2, 0.55, S, rough=0.85), 0.03, 0.4)
M['trim'] = cavity(material('cuscoTrim', '#a69482', 0.75, vary='#958370', vary_scale=30, bump=0.2, bump_scale=260), 0.02, 0.5)
M['carved'] = cavity(material('cuscoCarved', '#9c8977', 0.85, vary='#836f5f', vary_scale=70, bump=0.7, bump_scale=300), 0.02, 0.45)
M['vault'] = material('cuscoVault', '#d8cfbf', 0.7, vary='#cbc1b0', vary_scale=14, bump=0.08, bump_scale=200)
M['plaza'] = masonry('cuscoPlaza', '#c4b7a2', '#958775', scale=120, rough=0.85, vary='#b6a892')
M['roofTile'] = banded(material('cuscoTile', '#b45f3c', 0.7, vary='#9d5132', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 0.314 / (0.5 * S), strength=0.3)
M['white'] = material('cuscoWhite', '#f0ebdf', 0.85, vary='#e2dbcb', vary_scale=16, bump=0.08, bump_scale=200)
M['ochre'] = material('cuscoOchre', '#e3c48c', 0.85, vary='#d6b77e', vary_scale=16, bump=0.08, bump_scale=200)
M['arcade'] = cavity(ashlar('cuscoArcade', '#9d8b7a', '#76665a', '#a69482', 1.0, 0.5, S, rough=0.85), 0.03, 0.4)
M['balcony'] = wood_material('cuscoBalcony', '#6e4628', '#4b2e19')
M['balconyBlue'] = material('sanBlasBlue', '#2f6f9e', 0.55, vary='#2a628c', vary_scale=30)
M['frame'] = material('cuscoFrame', '#efe6d4', 0.5)
M['hill'] = material('cuscoHill', '#7f9a4c', 0.85, vary='#6d8a3f', vary_scale=5, bump=0.25, bump_scale=200)
M['bed'] = material('cuscoBed', '#5aa83c', 0.8, vary='#4f9a35', vary_scale=8, bump=0.15, bump_scale=300)
M['spray'] = material('cuscoSpray', '#e9f4f8', 0.3, sss=0.2)
M['flowers'] = material('cuscoFlowers', '#e0475a', 0.7, vary='#f2c14a', vary_scale=60)
bpy.data.objects['turf'].data.materials[0] = M['plaza']


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cube(bm, x, y, z, sx, sy, sz):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def vault(name, mat, x0, x1, y0, y1, z0, rise, steps=12):
    """A barrel vault along y over x0..x1, its crown `rise` above z0."""
    bm = bmesh.new()
    xm, hw = (x0 + x1) / 2, (x1 - x0) / 2
    arc = [(xm - hw * math.cos(math.pi * k / steps), z0 + rise * math.sin(math.pi * k / steps)) for k in range(steps + 1)]
    front = [bm.verts.new(P(x, y0, z)) for x, z in arc]
    back = [bm.verts.new(P(x, y1, z)) for x, z in arc]
    add_prism(bm, front, back)
    return finish(name, bm, mat, smooth_sides=False)


def prism_xz(bm, outline, y0, y1):
    """A solid from an outline in (x, z), from y0 to y1."""
    add_prism(bm, [bm.verts.new(P(x, y0, z)) for x, z in outline], [bm.verts.new(P(x, y1, z)) for x, z in outline])


def cross(bm, x, y, z, h=2.4, w=1.4, t=0.22):
    cube(bm, x, y, z + h / 2, t, t, h)
    cube(bm, x, y, z + h * 0.68, w, t, t)


BEFORE = set(bpy.data.objects)
CROSS = bmesh.new()
FIN = bmesh.new()             # the finials: balls on little pedestals
OPEN = []                      # dark openings
WIN = []                       # glazed windows
DOORS = []


def finial(x, y, z, r=0.5):
    cube(FIN, x, y, z + 0.5 * r, r * 1.3, r * 1.3, r)
    bmesh.ops.create_uvsphere(FIN, u_segments=12, v_segments=8, radius=r * S, matrix=Matrix.Translation(P(x, y, z + r * 1.8)))
    bmesh.ops.create_cone(FIN, cap_ends=True, segments=8, radius1=0.12 * r * S, radius2=0.0, depth=r * 1.4 * S, matrix=Matrix.Translation(P(x, y, z + r * 3.2)))


# ------------------------------------------------------------------ the hills of the city behind, eased down to the base's edge
def H(x, y):
    mx, my = x / S, y / S
    rim = smooth((PLINTH_R * 0.985 - math.hypot(x, y)) / 0.16)
    back = smooth((my - 50.0) / 22.0)
    side = smooth((abs(mx) - 46.0) / 22.0) * smooth((my + 6.0) / 26.0)
    h = 16.0 * max(back, side * 0.7) * (0.85 + 0.15 * math.sin(mx / 13.0 + 0.4)) + 1.2 * math.sin(mx / 6.0 + my / 8.0) * max(back, side)
    return max(0.0, h) * S * rim


def pick(z, nz, x, y):
    return 0 if z < 0.15 * S else 1


terrain('hills', H, [M['plaza'], M['hill']], pick, rings=200, segs=600)

# ------------------------------------------------------------------ the atrium: a raised platform with steps down to the plaza
FY = -6.0                                                   # the towers' front
AY0 = -17.0
block('atrium', M['andesite'], -45.0, 43.0, AY0, FY + 1.0, -0.3, 1.6)
block('atriumCope', M['trim'], -45.3, 43.3, AY0 - 0.3, AY0 + 0.5, 1.4, 1.75)
for k in range(3):
    block(f'atriumStep{k}', M['trim'], -30.0, 28.0, AY0 - 2.4 + k * 0.8, AY0 + 0.2, -0.3, 0.55 * (k + 1))

# ------------------------------------------------------------------ the cathedral's hall: walls, buttresses, three vaults and their lanterns
NX0, NX1, NY0, NY1, NH = -24.0, 24.0, 3.0, 48.0, 19.0
block('hall', M['andesite'], NX0, NX1, NY0, NY1, 0.0, NH)
block('hallCornice', M['trim'], NX0 - 0.5, NX1 + 0.5, NY0, NY1 + 0.5, NH - 0.8, NH + 0.1)
BUT = bmesh.new()
for y in (14.0, 24.0, 34.0, 44.0):
    for x, s in ((NX0, -1), (NX1, 1)):
        cube(BUT, x + s * 0.9, y, 8.0, 1.8, 2.2, 16.0)
        cube(BUT, x + s * 0.6, y, 16.9, 1.2, 2.0, 1.8)
for x in (-16.0, -8.0, 0.0, 8.0, 16.0):
    cube(BUT, x, NY1 + 0.9, 8.0, 2.2, 1.8, 16.0)
finish('buttresses', BUT, M['andesite'], smooth_sides=False)
for y in (19.0, 29.0, 39.0):
    WIN.append((*P(NX0 - 0.03, y, 0).xy, G + 11.0 * S, 2.6 * S, 4.4 * S, (-1, 0), 'round'))
    WIN.append((*P(NX1 + 0.03, y, 0).xy, G + 11.0 * S, 2.6 * S, 4.4 * S, (1, 0), 'round'))
for x in (-12.0, 12.0):
    WIN.append((*P(x, NY1 + 0.03, 0).xy, G + 11.0 * S, 2.6 * S, 4.4 * S, (0, 1), 'round'))
for k, (x0, x1) in enumerate(((NX0, -8.0), (-8.0, 8.0), (8.0, NX1))):
    vault(f'vault{k}', M['vault'], x0, x1, NY0 + 0.5, NY1, NH, 2.8 if k == 1 else 2.2)
    for y in (8.0, 13.0, 18.0, 23.0, 28.0, 33.0, 38.0, 43.0):
        vault(f'vaultRib{k}_{int(y)}', M['trim'], x0 - 0.15, x1 + 0.15, y - 0.4, y + 0.4, NH - 0.05, (2.8 if k == 1 else 2.2) + 0.2)
block('vaultFront', M['andesite'], NX0, NX1, NY0, NY0 + 0.6, NH, NH + 3.2)
for k, y in enumerate((17.0, 37.0)):                         # the lanterns over the central vault
    cylinder(f'lanternDrum{k}', M['vault'], 2.0 * S, 2.2 * S, P(0.0, y, NH + 2.4), segs=8)
    lathe(f'lanternDome{k}', M['vault'], [(r * S, z * S) for r, z in ((2.3, 0.0), (2.2, 0.4), (1.6, 1.5), (0.8, 2.1), (0.0, 2.4))], P(0.0, y, NH + 4.6), segs=16, smooth=True)
    for a in range(8):
        aa = 2 * math.pi * (a + 0.5) / 8
        c = P(2.0 * math.cos(aa) * 0.93, y + 2.0 * math.sin(aa) * 0.93, 0)
        WIN.append((c.x, c.y, G + (NH + 2.9) * S, 0.7 * S, 1.3 * S, (math.cos(aa), math.sin(aa)), 'round'))
    cross(CROSS, 0.0, y, NH + 6.9, h=1.8, w=1.0, t=0.18)

# ------------------------------------------------------------------ the front: a retablo of stone in two storeys between the towers
FX = 14.0
FF = FY - 0.8                                                # the front's face
block('frontBody', M['andesite'], -FX, FX, FF, NY0 + 0.6, 0.0, 14.6)
block('frontUpper', M['andesite'], -10.0, 10.0, FF + 0.4, NY0 + 0.6, 14.6, 24.0)
block('frontPlinth', M['trim'], -FX - 0.2, FX + 0.2, FF - 0.5, FF + 0.4, 0.0, 1.4)
block('frontEntablature', M['trim'], -FX - 0.3, FX + 0.3, FF - 1.3, FF + 0.4, 13.2, 14.6)
block('frontEntablatureTop', M['trim'], -FX - 0.5, FX + 0.5, FF - 1.5, FF + 0.2, 14.6, 15.0)
block('upperEntablature', M['trim'], -10.4, 10.4, FF - 0.8, FF + 0.8, 22.6, 24.0)
block('upperEntablatureTop', M['trim'], -10.6, 10.6, FF - 1.0, FF + 0.6, 24.0, 24.4)
COLS = bmesh.new()
for x in (-8.4, -6.0, 6.0, 8.4):                             # the lower storey's paired columns on pedestals
    cube(COLS, x, FF - 0.7, 1.8, 1.5, 1.2, 2.2)
    bmesh.ops.create_cone(COLS, cap_ends=True, segments=14, radius1=0.55 * S, radius2=0.48 * S, depth=10.0 * S, matrix=Matrix.Translation(P(x, FF - 0.7, 7.9)))
    cube(COLS, x, FF - 0.7, 13.1, 1.4, 1.3, 0.5)
for x in (-6.4, -4.2, 4.2, 6.4):                             # the upper storey's
    cube(COLS, x, FF - 0.2, 15.6, 1.2, 1.0, 1.4)
    bmesh.ops.create_cone(COLS, cap_ends=True, segments=14, radius1=0.45 * S, radius2=0.4 * S, depth=6.0 * S, matrix=Matrix.Translation(P(x, FF - 0.2, 19.3)))
    cube(COLS, x, FF - 0.2, 22.45, 1.1, 1.0, 0.4)
for x in (-12.8, 12.8):                                     # pilasters at the front's ends
    cube(COLS, x, FF - 0.25, 7.0, 1.3, 0.5, 12.0)
finish('frontColumns', COLS, M['trim'], smooth_sides=True)
# the great portal: a carved surround, the arch and the door
bm = bmesh.new()
prism_xz(bm, arch_outline(4.2, 2.7, 0.0, 12.0, steps=16), FF - 0.5, FF + 0.1)
finish('portalSurround', bm, M['carved'], smooth_sides=False)
DOORS.append((*P(0.0, FF - 0.55, 0).xy, G + 0.0, 5.4 * S, 9.6 * S, (0, -1), 'round'))
block('portalKeystone', M['trim'], -0.6, 0.6, FF - 0.8, FF - 0.3, 9.3, 10.9)
for x in (-7.2, 7.2):                                       # niches between the column pairs
    for z in (3.4, 8.0):
        OPEN.append((*P(x, FF - 0.03, 0).xy, G + z * S, 1.4 * S, 3.4 * S, (0, -1), 'round'))
for x in (-11.0, 11.0):
    WIN.append((*P(x, FF - 0.03, 0).xy, G + 6.0 * S, 1.6 * S, 3.6 * S, (0, -1), 'round'))
WIN.append((*P(0.0, FF + 0.37, 0).xy, G + 16.0 * S, 3.0 * S, 5.6 * S, (0, -1), 'round'))
for x in (-5.3, 5.3):
    OPEN.append((*P(x, FF + 0.37, 0).xy, G + 16.4 * S, 1.1 * S, 3.2 * S, (0, -1), 'round'))
for x in (-8.6, 8.6):
    OPEN.append((*P(x, FF + 0.37, 0).xy, G + 17.0 * S, 0.9 * S, 2.4 * S, (0, -1), 'round'))
# scrolls from the upper storey down to the lower, and the crest with its niche, finials and cross
bm = bmesh.new()
for s in (-1, 1):
    out = [(s * 10.0, 15.0), (s * 13.4, 15.0)] + [(s * (10.0 + 3.4 * math.cos(math.pi / 2 * k / 8)), 15.0 + 4.6 * math.sin(math.pi / 2 * k / 8)) for k in range(1, 9)]
    if s < 0:
        out = list(reversed(out))
    prism_xz(bm, out, FF + 0.1, FF + 1.1)
crest = [(-6.0, 24.4), (6.0, 24.4), (6.0, 26.0)] + [(6.0 * math.cos(math.pi * k / 14), 26.0 + 4.0 * math.sin(math.pi * k / 14)) for k in range(1, 14)] + [(-6.0, 26.0)]
prism_xz(bm, crest, FF + 0.2, FF + 1.6)
finish('crest', bm, M['andesite'], smooth_sides=False)
bm = bmesh.new()
prism_xz(bm, [(-6.4, 24.4), (6.4, 24.4), (6.4, 26.0)] + [(6.4 * math.cos(math.pi * k / 14), 26.0 + 4.4 * math.sin(math.pi * k / 14)) for k in range(1, 14)] + [(-6.4, 26.0)], FF + 0.9, FF + 1.3)
finish('crestRim', bm, M['trim'], smooth_sides=False)
OPEN.append((*P(0.0, FF + 0.17, 0).xy, G + 25.4 * S, 1.6 * S, 3.4 * S, (0, -1), 'round'))
for x in (-10.0, 10.0, -6.0, 6.0):
    finial(x, FF + 0.2, 24.4 if abs(x) > 8 else 26.0, 0.45)
cross(CROSS, 0.0, FF + 0.9, 30.3, h=2.6, w=1.5, t=0.24)

# ------------------------------------------------------------------ the two bell towers: shafts, open belfries with bells, finials, cupolas and lanterns
TZ, BZ, CZ = 27.0, 35.5, 36.7                               # the shaft's top, the belfry's arches' top, the cupola's foot
for side, (x0, x1) in (('W', (-24.0, -14.0)), ('E', (14.0, 24.0))):
    xm = (x0 + x1) / 2
    ym = FY + 5.0
    block(f'tower{side}', M['andesite'], x0, x1, FY, FY + 10.0, 0.0, TZ)
    block(f'towerPlinth{side}', M['trim'], x0 - 0.3, x1 + 0.3, FY - 0.3, FY + 10.3, 0.0, 1.8)
    block(f'towerBand{side}', M['trim'], x0 - 0.2, x1 + 0.2, FY - 0.2, FY + 10.2, 13.2, 14.0)
    block(f'towerCornice{side}', M['trim'], x0 - 0.6, x1 + 0.6, FY - 0.6, FY + 10.6, TZ - 0.4, TZ + 0.6)
    for nx, ny in ((0, -1), (-1, 0), (1, 0)):
        for z in (6.0, 16.5, 22.0):
            if nx == 0:
                p = P(xm, FY - 0.03, 0)
            else:
                p = P(x0 - 0.03 if nx < 0 else x1 + 0.03, ym, 0)
            WIN.append((p.x, p.y, G + z * S, 1.4 * S, 2.6 * S, (nx, ny), 'round'))
    # the belfry: a floor, corner and middle piers, the arched band over them, all open, with a bell in each opening
    b0, b1 = x0 + 0.5, x1 - 0.5
    c0, c1 = FY + 0.5, FY + 9.5
    block(f'belfryFloor{side}', M['andesite'], b0, b1, c0, c1, TZ + 0.6, TZ + 1.4)
    PIER = bmesh.new()
    ph = BZ - 3.2 - TZ - 1.4
    for px, py, wx, wy in ((b0 + 0.45, c0 + 0.45, 0.9, 0.9), (b1 - 0.45, c0 + 0.45, 0.9, 0.9), (b0 + 0.45, c1 - 0.45, 0.9, 0.9), (b1 - 0.45, c1 - 0.45, 0.9, 0.9),
                           (xm, c0 + 0.45, 1.2, 0.9), (xm, c1 - 0.45, 1.2, 0.9), (b0 + 0.45, ym, 0.9, 1.2), (b1 - 0.45, ym, 0.9, 1.2)):
        cube(PIER, px, py, TZ + 1.4 + ph / 2, wx, wy, ph)
    cube(PIER, xm, ym, TZ + 1.4 + ph / 2, 1.4, 1.4, ph)     # the bells' frame post in the middle
    finish(f'belfryPiers{side}', PIER, M['andesite'], smooth_sides=False)
    t = 0.9
    arcade_path(f'belfryArchF{side}', M['andesite'], [(P(b0, c0, 0).x, P(b0, c0, 0).y), (P(xm, c0, 0).x, P(xm, c0, 0).y), (P(b1, c0, 0).x, P(b1, c0, 0).y)],
                t * S, G + (BZ - 3.2) * S, 3.2 * S, 1.3 * S)
    arcade_path(f'belfryArchB{side}', M['andesite'], [(P(b1, c1, 0).x, P(b1, c1, 0).y), (P(xm, c1, 0).x, P(xm, c1, 0).y), (P(b0, c1, 0).x, P(b0, c1, 0).y)],
                t * S, G + (BZ - 3.2) * S, 3.2 * S, 1.3 * S)
    arcade_path(f'belfryArchL{side}', M['andesite'], [(P(b0, c1 - t, 0).x, P(b0, c1 - t, 0).y), (P(b0, ym, 0).x, P(b0, ym, 0).y), (P(b0, c0 + t, 0).x, P(b0, c0 + t, 0).y)],
                t * S, G + (BZ - 3.2) * S, 3.2 * S, 1.0 * S)
    arcade_path(f'belfryArchR{side}', M['andesite'], [(P(b1, c0 + t, 0).x, P(b1, c0 + t, 0).y), (P(b1, ym, 0).x, P(b1, ym, 0).y), (P(b1, c1 - t, 0).x, P(b1, c1 - t, 0).y)],
                t * S, G + (BZ - 3.2) * S, 3.2 * S, 1.0 * S)
    block(f'belfryCornice{side}', M['trim'], b0 - 0.5, b1 + 0.5, c0 - 0.5, c1 + 0.5, BZ, CZ)
    for bx, by in ((xm - 2.25, c0 + 0.5), (xm + 2.25, c0 + 0.5), (b0 + 0.5, ym - 1.8), (b0 + 0.5, ym + 1.8)):
        lathe(f'bell{side}{bx:.0f}{by:.0f}', M['bronze'], [(r * S, z * S) for r, z in ((1.05, 0.0), (1.0, 0.2), (0.7, 0.8), (0.55, 1.6), (0.35, 1.9), (0.0, 2.0))],
              P(bx, by, BZ - 3.2 - 1.3), segs=16, smooth=True)
    for fx in (b0 - 0.1, b1 + 0.1):
        for fy in (c0 - 0.1, c1 + 0.1):
            finial(fx, fy, CZ, 0.55)
    # the cupola: an octagonal drum, a ribbed dome, the lantern and a cross
    lathe(f'cupolaDrum{side}', M['andesite'], [(3.6 * S, 0.0), (3.6 * S, 1.6 * S), (3.9 * S, 1.8 * S), (3.9 * S, 2.2 * S)], P(xm, ym, CZ), segs=8)
    lathe(f'cupola{side}', M['trim'], [(r * S, z * S) for r, z in ((3.6, 0.0), (3.45, 0.9), (2.9, 2.2), (1.9, 3.3), (0.9, 3.9), (0.0, 4.05))], P(xm, ym, CZ + 2.2), segs=8)
    for a in range(8):
        aa = 2 * math.pi * a / 8
        tube(f'cupolaRib{side}{a}', M['andesite'], [P(xm + r * math.cos(aa), ym + r * math.sin(aa), CZ + 2.2 + z) for r, z in ((3.66, 0.0), (3.5, 0.9), (2.95, 2.2), (1.95, 3.3), (0.95, 3.9))], 0.14 * S)
    cylinder(f'lantern{side}', M['andesite'], 0.9 * S, 2.0 * S, P(xm, ym, CZ + 6.1), segs=8)
    for a in range(4):
        aa = 2 * math.pi * (a + 0.5) / 4 + math.pi / 8
        OPEN.append((*P(xm + 0.88 * math.cos(aa), ym + 0.88 * math.sin(aa), 0).xy, G + (CZ + 6.5) * S, 0.5 * S, 1.2 * S, (math.cos(aa), math.sin(aa)), 'round'))
    lathe(f'lanternCap{side}', M['trim'], [(r * S, z * S) for r, z in ((1.15, 0.0), (1.05, 0.3), (0.6, 0.9), (0.0, 1.15))], P(xm, ym, CZ + 8.1), segs=8, smooth=True)
    cross(CROSS, xm, ym, CZ + 9.2, h=2.4, w=1.4, t=0.22)

# ------------------------------------------------------------------ El Triunfo to the left with its dome, the Holy Family to the right with its turrets
TX0, TX1, TY1, TH = -44.0, -24.0, 32.0, 15.0
block('triunfo', M['andesite'], TX0, TX1, FY + 0.6, TY1, 0.0, TH)
block('triunfoCornice', M['trim'], TX0 - 0.4, TX1, FY + 0.2, TY1 + 0.4, TH - 0.7, TH + 0.1)
vault('triunfoVault', M['vault'], TX0 + 0.3, TX1 - 0.3, FY + 1.0, TY1, TH, 2.6)
bm = bmesh.new()
prism_xz(bm, [(TX0, TH), (TX1, TH), (TX1, TH + 1.2), ((TX0 + TX1) / 2, TH + 4.6), (TX0, TH + 1.2)], FY + 0.6, FY + 1.6)
finish('triunfoGable', bm, M['andesite'], smooth_sides=False)
tm = (TX0 + TX1) / 2
bm = bmesh.new()
prism_xz(bm, arch_outline(3.0, 1.8, 0.0, 9.0, steps=14), FY + 0.2, FY + 0.7)
for b in bm.verts:
    b.co.x += tm * S
finish('triunfoPortal', bm, M['carved'], smooth_sides=False)
DOORS.append((*P(tm, FY + 0.15, 0).xy, G + 0.0, 3.6 * S, 6.8 * S, (0, -1), 'round'))
WIN.append((*P(tm, FY + 0.57, 0).xy, G + 10.4 * S, 2.0 * S, 2.0 * S, (0, -1), 'round'))
for x in (TX0 + 3.0, TX1 - 3.0):
    OPEN.append((*P(x, FY + 0.57, 0).xy, G + 4.0 * S, 1.2 * S, 3.0 * S, (0, -1), 'round'))
    finial(x, FY + 1.1, TH + 0.1, 0.4)
cross(CROSS, tm, FY + 1.1, TH + 4.6, h=2.0, w=1.2, t=0.2)
for y in (12.0, 24.0):
    WIN.append((*P(TX0 - 0.03, y, 0).xy, G + 8.0 * S, 2.2 * S, 3.6 * S, (-1, 0), 'round'))
DY = 20.0
cylinder('triunfoDrum', M['andesite'], 5.0 * S, 3.4 * S, P(tm, DY, TH + 1.5), segs=16)
for a in range(8):
    aa = 2 * math.pi * (a + 0.5) / 8
    WIN.append((*P(tm + 5.02 * math.cos(aa), DY + 5.02 * math.sin(aa), 0).xy, G + (TH + 2.0) * S, 1.1 * S, 2.2 * S, (math.cos(aa), math.sin(aa)), 'round'))
lathe('triunfoDome', M['vault'], [(r * S, z * S) for r, z in ((5.4, 0.0), (5.2, 1.2), (4.3, 3.0), (2.8, 4.4), (1.2, 5.2), (0.0, 5.35))], P(tm, DY, TH + 4.9), segs=32, smooth=True)
cylinder('triunfoLantern', M['andesite'], 1.0 * S, 1.8 * S, P(tm, DY, TH + 9.9), segs=8)
lathe('triunfoLanternCap', M['vault'], [(r * S, z * S) for r, z in ((1.2, 0.0), (0.7, 0.7), (0.0, 1.0))], P(tm, DY, TH + 11.7), segs=8, smooth=True)
cross(CROSS, tm, DY, TH + 12.6, h=1.8, w=1.0, t=0.18)

SX0, SX1, SY1, SH = 24.0, 41.0, 30.0, 14.0
block('sagrada', M['andesite'], SX0, SX1, FY + 0.6, SY1, 0.0, SH)
block('sagradaCornice', M['trim'], SX0, SX1 + 0.4, FY + 0.2, SY1 + 0.4, SH - 0.7, SH + 0.1)
vault('sagradaVault', M['vault'], SX0 + 0.3, SX1 - 0.3, FY + 1.0, SY1, SH, 2.4)
sm = (SX0 + SX1) / 2
bm = bmesh.new()
prism_xz(bm, [(SX0 + 3.0, SH), (SX1 - 3.0, SH), (SX1 - 3.0, SH + 1.0), (sm, SH + 3.6), (SX0 + 3.0, SH + 1.0)], FY + 0.6, FY + 1.6)
finish('sagradaGable', bm, M['andesite'], smooth_sides=False)
bm = bmesh.new()
prism_xz(bm, arch_outline(2.8, 1.7, 0.0, 8.6, steps=14), FY + 0.2, FY + 0.7)
for b in bm.verts:
    b.co.x += sm * S
finish('sagradaPortal', bm, M['carved'], smooth_sides=False)
DOORS.append((*P(sm, FY + 0.15, 0).xy, G + 0.0, 3.4 * S, 6.4 * S, (0, -1), 'round'))
WIN.append((*P(sm, FY + 0.57, 0).xy, G + 9.8 * S, 1.8 * S, 1.8 * S, (0, -1), 'round'))
for k, tx in enumerate((SX0 + 1.5, SX1 - 1.5)):              # its two small turrets
    block(f'sagradaTurret{k}', M['andesite'], tx - 1.5, tx + 1.5, FY + 0.6, FY + 3.6, SH, SH + 4.0)
    OPEN.append((*P(tx, FY + 0.57, 0).xy, G + (SH + 0.8) * S, 1.1 * S, 2.4 * S, (0, -1), 'round'))
    block(f'sagradaTurretCap{k}', M['trim'], tx - 1.8, tx + 1.8, FY + 0.3, FY + 3.9, SH + 4.0, SH + 4.5)
    lathe(f'sagradaTurretDome{k}', M['vault'], [(r * S, z * S) for r, z in ((1.6, 0.0), (1.5, 0.5), (1.0, 1.4), (0.0, 1.8))], P(tx, FY + 2.1, SH + 4.5), segs=8, smooth=True)
    cross(CROSS, tx, FY + 2.1, SH + 6.2, h=1.4, w=0.8, t=0.16)
for y in (12.0, 22.0):
    WIN.append((*P(SX1 + 0.03, y, 0).xy, G + 7.6 * S, 2.0 * S, 3.4 * S, (1, 0), 'round'))

finish('finials', FIN, M['trim'], smooth_sides=False)
finish('crosses', CROSS, M['iron'], smooth_sides=False)

# ------------------------------------------------------------------ the Plaza de Armas: gardens, hedges, flowers, paths and the stone fountain
FOX, FOY = 0.0, -41.0
BEDS = [(5.0, 27.0, -60.0, -46.0), (-27.0, -5.0, -60.0, -46.0), (5.0, 27.0, -36.0, -24.5), (-27.0, -5.0, -36.0, -24.5)]
HED = bmesh.new()
FLOWER = []
for k, (x0, x1, y0, y1) in enumerate(BEDS):
    cut = [(x * S, y * S) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    slab(f'bed{k}', M['bed'], cut, G - 0.002, G + 0.3 * S, margin=0.06)
    for (ax, ay), (bx, by) in zip([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(x1, y0), (x1, y1), (x0, y1), (x0, y0)]):
        cube(HED, (ax + bx) / 2, (ay + by) / 2, 0.55, abs(bx - ax) + 0.7, abs(by - ay) + 0.7, 0.9)
    for q in range(60):
        fx, fy = rng.uniform(x0 + 2.0, x1 - 2.0), rng.uniform(y0 + 2.0, y1 - 2.0)
        if math.hypot(fx - (x0 + x1) / 2, fy - (y0 + y1) / 2) < 3.0:
            continue
        FLOWER.append((tuple(P(fx, fy, 0.4)), rng.uniform(0.3, 0.55) * S, 0.6))
finish('hedges', HED, M['leafDark'], bevel=0.2 * S, smooth_sides=False)
blob_cloud('flowers', M['flowers'], FLOWER, subdivisions=1)
for k, (x0, x1, y0, y1) in enumerate(BEDS):
    for q, (tx, ty) in enumerate(((x0 + 3.5, (y0 + y1) / 2), (x1 - 3.5, (y0 + y1) / 2))):
        c = P(tx, ty, 0.3)
        tree(f'plazaTree{k}_{q}', c.x, c.y, h=7.0 * S, r=2.8 * S, z=c.z)
cylinder('fountainStep', M['trim'], 6.2 * S, 0.3 * S, P(FOX, FOY, -0.1), segs=32)
annulus('fountainRim', M['andesite'], 5.4 * S, 4.8 * S, G + 0.1 * S, G + 1.0 * S, segs=32, center=P(FOX, FOY, 0).xy)
water_disc('fountainPool', 4.85 * S, depth=0.004, center=P(FOX, FOY, 0).xy)
cylinder('fountainWater', M['water'], 4.85 * S, 0.7 * S, P(FOX, FOY, 0.1), segs=32)
lathe('fountainTiers', M['andesite'], [(r * S, z * S) for r, z in ((1.2, 0.0), (1.0, 1.2), (2.8, 1.6), (2.9, 2.0), (0.6, 2.2), (0.5, 3.6), (1.6, 4.0), (1.65, 4.3), (0.4, 4.5), (0.35, 5.6), (0.6, 5.9), (0.0, 6.2))],
      P(FOX, FOY, 0.8), segs=24, smooth=False)
cylinder('fountainBowl1', M['water'], 2.6 * S, 0.12 * S, P(FOX, FOY, 2.65), segs=24)
cylinder('fountainBowl2', M['water'], 1.45 * S, 0.12 * S, P(FOX, FOY, 4.95), segs=24)
SPRAY = []
for a in range(10):
    aa = 2 * math.pi * a / 10
    for t in (0.35, 0.75):
        SPRAY.append((tuple(P(FOX + (1.6 + 1.2 * t) * math.cos(aa), FOY + (1.6 + 1.2 * t) * math.sin(aa), 5.0 - 2.2 * t * t)), 0.16 * S, 1.0))
blob_cloud('fountainSpray', M['spray'], SPRAY, subdivisions=1)
BENCH = bmesh.new()
for x0, x1, y0, y1 in BEDS:
    for bx in (x0 + 7.0, x1 - 7.0):
        by = y0 - 1.6 if y0 > FOY else y1 + 1.6
        cube(BENCH, bx, by, 0.5, 2.6, 0.7, 0.18)
        cube(BENCH, bx, by + (0.35 if y0 > FOY else -0.35), 0.95, 2.6, 0.15, 0.7)
finish('benches', BENCH, M['wood'], smooth_sides=False)

# ------------------------------------------------------------------ the arcaded colonial houses round the plaza: stone portales, white walls, wooden balconies, tiled roofs
BAL = bmesh.new()
BALB = bmesh.new()
ROWWIN, ROWDOOR = [], []


def row(name, x_face, inward, y0, y1, depth=9.0):
    """A row of arcaded houses along x = x_face, their arcades facing `inward` (+1 or -1 in x)."""
    xb = x_face - inward * depth
    xa, xb2 = min(x_face, xb), max(x_face, xb)
    n = max(2, int(round((y1 - y0) / 4.4)))
    pts = [P(x_face, y0 + (y1 - y0) * i / n, 0) for i in range(n + 1)]
    arcade_path(name + 'Arcade', M['arcade'], [(p.x, p.y) for p in pts], 1.0 * S, G, 5.4 * S, 1.55 * S, normal_side=inward)
    block(name + 'Back', M['white'], xa + (0.0 if inward > 0 else 3.2), xb2 - (3.2 if inward > 0 else 0.0), y0, y1, 0.0, 5.4)
    block(name + 'Upper', M['white'], xa, xb2, y0, y1, 5.4, 11.0)
    block(name + 'Band', M['arcade'], xa - 0.2, xb2 + 0.2, y0 - 0.2, y1 + 0.2, 5.2, 5.8)
    hip_roof(name + 'Roof', M['roofTile'], P((xa + xb2) / 2, 0, 0).x, P(0, (y0 + y1) / 2, 0).y, G + 11.0 * S, (xb2 - xa + 1.2) * S, (y1 - y0 + 1.2) * S, 3.0 * S, over=0.0)
    m = max(2, int((y1 - y0) / 4.4))
    for i in range(m):
        y = y0 + (y1 - y0) * (i + 0.5) / m
        p = P(x_face + inward * 0.05, y, 0)
        ROWWIN.append((p.x, p.y, G + 6.4 * S, 1.2 * S, 2.2 * S, (inward, 0), 'rect'))
        bmb = BALB if (i + len(name)) % 3 == 0 else BAL
        cube(bmb, x_face + inward * 0.75, y, 6.3, 1.5, 2.4, 0.3)
        cube(bmb, x_face + inward * 1.45, y, 7.1, 0.12, 2.4, 1.4)
        cube(bmb, x_face + inward * 0.75, y, 9.3, 1.5, 2.4, 0.25)
        for q in (-1, 1):
            cube(bmb, x_face + inward * 1.45, y + q * 1.15, 7.8, 0.15, 0.15, 3.0)
    back = xa if inward > 0 else xb2
    for i in range(m):
        y = y0 + (y1 - y0) * (i + 0.5) / m
        p = P(back - inward * 0.05, y, 0)
        for z in (2.0, 6.6):
            ROWWIN.append((p.x, p.y, G + z * S, 1.2 * S, 2.0 * S, (-inward, 0), 'rect'))
    for f in (0, 1):
        for u in (0.3, 0.7):
            p = P(xa + (xb2 - xa) * u, y0 - 0.05, 0)
            ROWWIN.append((p.x, p.y, G + (2.0 + 4.6 * f) * S, 1.2 * S, 2.0 * S, (0, -1), 'rect'))
    for i in range(n):                                        # doors and shop fronts in the arcade's shade
        y = y0 + (y1 - y0) * (i + 0.5) / n
        p = P(x_face - inward * (3.2 - 0.05), y, 0)
        ROWDOOR.append((p.x, p.y, G, 1.6 * S, 3.0 * S, (inward, 0), 'rect'))


for k, y0 in enumerate((-49.5, -39.5, -29.5)):               # the right side, facing the plaza and the camera
    if math.hypot(51.0 * S, y0 * S) > R_EDGE - 0.02:
        continue
    row(f'rowE{k}', 44.0, -1, y0, y0 + 9.6, depth=7.0)
for k, y0 in enumerate((-49.5, -39.5, -29.5)):               # the left side
    if math.hypot(52.0 * S, y0 * S) > R_EDGE - 0.02:
        continue
    row(f'rowW{k}', -45.0, 1, y0, y0 + 9.6, depth=7.0)
finish('balconies', BAL, M['balcony'], smooth_sides=False)
finish('balconiesBlue', BALB, M['balconyBlue'], smooth_sides=False)

# ------------------------------------------------------------------ the whitewashed houses on the hills, their tiled roofs, and eucalyptus
TAKEN = [(-47.0, 45.0, -22.0, 51.0), (-56.0, -43.0, -60.0, -16.0), (42.0, 55.0, -60.0, -16.0), (-46.0, 46.0, -80.0, -18.0)]
HW, HD = [], []
k = 0
for gy in range(-2, 9):
    for gx in range(-8, 9):
        x0 = gx * 10.0 + rng.uniform(-1.0, 1.0)
        y0 = gy * 9.0 + rng.uniform(-1.0, 1.0)
        w, d = rng.uniform(7.0, 9.0), rng.uniform(6.0, 7.5)
        x1, y1 = x0 + w, y0 + d
        if max(math.hypot(xx * S, yy * S) for xx in (x0, x1) for yy in (y0, y1)) > R_EDGE - 0.1:
            continue
        if any(not (x1 < a or x0 > b or y1 < c or y0 > e) for a, b, c, e in TAKEN):
            continue
        hs = [H(xx * S, yy * S) / S for xx in (x0, x1) for yy in (y0, y1)]
        zb, zt = min(hs) - 0.6, max(hs)
        if zt - zb > 6.0 or rng.random() < 0.12:
            continue
        h = rng.choice((4.5, 5.5, 6.5))
        mat = M['white'] if rng.random() < 0.7 else M['ochre']
        block(f'hillHouse{k}', mat, x0, x1, y0, y1, zb, zt + h)
        c = P((x0 + x1) / 2, (y0 + y1) / 2, zt + h)
        if rng.random() < 0.5:
            gable_roof(f'hillRoof{k}', M['roofTile'], x0 * S, x1 * S, y0 * S, y1 * S, c.z, 2.6 * S, over=0.5 * S, along='x')
        else:
            hip_roof(f'hillRoof{k}', M['roofTile'], c.x, c.y, c.z, (w + 1.0) * S, (d + 1.0) * S, 2.4 * S, over=0.0)
        for nx, ny, u in ((0, -1, (x0 + x1) / 2), (-1, 0, (y0 + y1) / 2)):
            p = P(u, y0 - 0.04, 0) if ny else P(x0 - 0.04, u, 0)
            zf = (H(p.x, p.y) / S)
            HW.append((p.x, p.y, G + (zt + h - 2.6) * S, 1.1 * S, 1.5 * S, (nx, ny), 'rect'))
            if ny and rng.random() < 0.6:
                HD.append((p.x + 2.2 * S, p.y, G + max(zf, zb) * S, 1.2 * S, 2.3 * S, (nx, ny), 'rect'))
        k += 1
TREES = []
for q in range(400):
    x, y = rng.uniform(-75.0, 75.0), rng.uniform(-30.0, 75.0)
    if math.hypot(x, y) * S > R_EDGE - 0.12:
        continue
    if any(a - 2.0 < x < b + 2.0 and c - 2.0 < y < e + 2.0 for a, b, c, e in TAKEN):
        continue
    h0 = H(x * S, y * S) / S
    if h0 < 2.0:
        continue
    if any(math.hypot(x - a, y - b) < 6.0 for a, b, _ in TREES):
        continue
    TREES.append((x, y, h0))
TREES = TREES[:46]
for q, (x, y, h0) in enumerate(TREES):
    c = P(x, y, h0 - 0.4)
    tree(f'eucalyptus{q}', c.x, c.y, h=rng.uniform(9.0, 12.0) * S, r=rng.uniform(2.6, 3.4) * S, mat='leafDark' if q % 3 else 'leaf', z=c.z)

glazed('windows', WIN + ROWWIN + HW, M['frame'], depth=0.3 * S)
glazed('doors', DOORS + ROWDOOR + HD, M['frame'], glass=M['door'], depth=0.35 * S, bars=False)
windows('openings', M['shadow'], OPEN, depth=0.25 * S)

# ------------------------------------------------------------------ people in the plaza and on the steps
SPOTS = [(-12.0, -22.0), (8.0, -21.0), (-3.0, -20.0), (14.0, -30.0), (-16.0, -46.0), (17.0, -46.0), (2.0, -55.0), (-2.0, -36.0), (28.0, -40.0),
         (-28.0, -52.0), (30.0, -58.0), (-8.0, -67.0), (40.0, -30.0), (-38.0, -28.0), (2.0, -12.0), (-20.0, -11.0), (22.0, -11.0)]
for k, (x, y) in enumerate(SPOTS):
    z = 1.6 if y > AY0 else 0.0
    c = P(x, y, z)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=c.z, scale=0.55)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('cusco')
