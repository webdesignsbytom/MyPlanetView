# The Citadel of Cairo in the high-quality look (hq.py), laid out in metres with the mosque's courtyard
# to the west: Salah ad-Din's citadel on its spur of the Mokattam, its walls and round towers with their
# crenellations; on top the Mosque of Muhammad Ali, the prayer hall clad in alabaster with its rows of
# arched windows, the great central dome on its windowed drum, the four semi-domes and four corner
# domes round it in grey lead, the four little weight turrets, the alem with its crescent; the two
# pencil minarets with their two balconies; the courtyard's arcades under their little domes, the
# ablution fountain under its carved wooden canopy and the clock tower given by France; the Mosque of
# al-Nasir Muhammad beside it with its green-tiled minaret tops and dome; palms, the old city's houses
# below the walls, people.
# Run: blender -b --factory-startup -P historic-cairo.py -- historic-cairo-1024.png 1024 historic-cairo.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import wood_material

setup(top='sand')
rng = random.Random(1848)
S = 0.017
TURN = math.radians(15.0)
R_EDGE = PLINTH_R - 0.04

M['alabaster'] = cavity(ashlar('cairoAlabaster', '#efe8da', '#d5cab7', '#e7decb', 1.6, 0.8, S, rough=0.45), 0.02, 0.55)
M['upper'] = cavity(ashlar('cairoLimestone', '#dccaa6', '#bba886', '#d2bf9a', 1.4, 0.6, S, rough=0.75), 0.02, 0.5)
M['trim'] = cavity(material('cairoTrim', '#e4d7bd', 0.6, vary='#d6c8ac', vary_scale=24, bump=0.15, bump_scale=260), 0.015, 0.55)
M['dome'] = material('cairoLead', '#9ca4a9', 0.42, vary='#8c9499', vary_scale=10, bump=0.05, bump_scale=200, metallic=0.3)
M['citadel'] = cavity(ashlar('citadelStone', '#cbb186', '#a38c67', '#c0a57b', 1.5, 0.65, S, rough=0.88), 0.03, 0.4)
M['court'] = masonry('cairoCourt', '#ede6d7', '#cbbfa9', scale=1.0 / (2.2 * S), rough=0.45, vary='#e2d9c7')
M['canopy'] = wood_material('cairoCanopy', '#6b5138', '#4a3624')
M['clock'] = material('cairoClock', '#f3efe4', 0.4)
M['tile'] = material('nasirTile', '#2f8a5c', 0.35, vary='#3c9a6a', vary_scale=30, coat=0.4)
M['ground'] = material('cairoSand', '#dcc59b', 0.9, vary='#cfb68a', vary_scale=4, bump=0.2, bump_scale=300)
M['palmTrunk'] = banded(material('cairoPalmTrunk', '#8a6a48', 0.85, vary='#76593b', vary_scale=20), 'Z', 1.0 / (0.35 * S), strength=0.3)
M['frond'] = material('cairoFrond', '#5a9a3a', 0.8, vary='#6caa48', vary_scale=20)
M['frame'] = material('cairoFrame', '#efe6d2', 0.5)
HOUSE = [cavity(material(f'cairoHouse{k}', c, 0.88, vary=v, vary_scale=16, bump=0.1, bump_scale=220), 0.02, 0.5) for k, (c, v) in enumerate((
    ('#d6b98d', '#c9ac80'), ('#c9a37a', '#bc966d'), ('#e2cfaa', '#d5c29d'), ('#b98f6c', '#ac825f'), ('#d9c2a0', '#ccb593')))]
bpy.data.objects['turf'].data.materials[0] = M['ground']


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cube(bm, x, y, z, sx, sy, sz, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


def dome(name, mat, x, y, z0, prof, segs=32, smooth=True):
    return lathe(name, mat, [(r * S, z * S) for r, z in prof], P(x, y, z0), segs=segs, smooth=smooth)


def half_dome(name, mat, x, y, z0, r, rise, facing, segs=32):
    """A semi-dome: a dome cut through its middle, its curve towards `facing` (an angle), the cut face closed."""
    bm = bmesh.new()
    prof = [(r * math.cos(math.pi / 2 * k / 8), rise * math.sin(math.pi / 2 * k / 8)) for k in range(9)]
    rings = []
    for rr, zz in prof:
        rings.append([bm.verts.new(P(x + rr * math.cos(2 * math.pi * i / segs), y + rr * math.sin(2 * math.pi * i / segs), z0 + zz)) for i in range(segs)])
    for a, b in zip(rings, rings[1:]):
        for i in range(segs):
            bm.faces.new((a[i], a[(i + 1) % segs], b[(i + 1) % segs], b[i]))
    bm.faces.new(list(reversed(rings[0])))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    no = Vector((-math.cos(facing), -math.sin(facing), 0))
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=P(x, y, 0), plane_no=no, clear_outer=True)
    bmesh.ops.holes_fill(bm, edges=bm.edges[:], sides=0)
    ob = finish(name, bm, mat, smooth_all=False)
    for p in ob.data.polygons:
        p.use_smooth = abs(p.normal.dot(no)) < 0.99
    return ob


ALEM = bmesh.new()


def alem(x, y, z, size=1.0):
    """The gilded finial: a rod, two balls and a crescent."""
    s = size
    bmesh.ops.create_cone(ALEM, cap_ends=True, segments=8, radius1=0.12 * s * S, radius2=0.08 * s * S, depth=2.4 * s * S, matrix=Matrix.Translation(P(x, y, z + 1.2 * s)))
    for zz, rr in ((0.7, 0.42), (1.6, 0.32)):
        bmesh.ops.create_uvsphere(ALEM, u_segments=12, v_segments=8, radius=rr * s * S, matrix=Matrix.Translation(P(x, y, z + zz * s)))
    cr = 0.75 * s
    pts = []
    for k in range(13):
        a = math.radians(-135 + 270 * k / 12)
        pts.append(P(x + cr * math.sin(a) * 0.7, y - cr * math.sin(a) * 0.7, z + 2.4 * s + cr + cr * math.cos(a)))
    tube(f'crescent{len(ALEM.verts)}', M['gold'], pts, 0.16 * s * S)


BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the citadel's spur: walls, round towers, crenellations
PZ = 9.0
PCX, PCY = 0.0, 6.0


def plat_r(a):
    return 72.0 + 2.0 * math.sin(3 * a + 0.5) + 1.4 * math.sin(7 * a + 1.2)


PLAT = []
for k in range(96):
    a = 2 * math.pi * k / 96
    r = plat_r(a)
    PLAT.append((PCX + r * math.cos(a), PCY + r * math.sin(a)))
slab('spurFoot', M['citadel'], [((PCX + (x - PCX) * 1.035) * S, (PCY + (y - PCY) * 1.035) * S) for x, y in PLAT], G - 0.002, G + 1.6 * S, margin=0.05)
slab('citadel', M['citadel'], [(x * S, y * S) for x, y in PLAT], G - 0.002, G + PZ * S, margin=0.06)
MER = bmesh.new()
for k in range(96):
    (x0, y0), (x1, y1) = PLAT[k], PLAT[(k + 1) % 96]
    c = Vector(((x0 + x1) / 2, (y0 + y1) / 2))
    inward = (Vector((PCX, PCY)) - c).normalized() * 0.6
    L = math.hypot(x1 - x0, y1 - y0)
    ang = math.atan2(y1 - y0, x1 - x0)
    n = max(1, int(L / 2.2))
    for i in range(n):
        t = (i + 0.5) / n
        x, y = x0 + (x1 - x0) * t + inward.x, y0 + (y1 - y0) * t + inward.y
        cube(MER, x, y, PZ + 0.7, 1.3, 0.8, 1.4, rot=ang)
        cube(MER, x, y, PZ + 1.6, 0.7, 0.5, 0.5, rot=ang)
TOWERS = []
for k in range(14):
    a = 2 * math.pi * (k + 0.3) / 14
    r = plat_r(a) - 1.0
    tx, ty = PCX + r * math.cos(a), PCY + r * math.sin(a)
    if math.hypot(tx, ty) * S + 6.0 * S > R_EDGE:
        continue
    TOWERS.append((tx, ty))
    cylinder(f'tower{k}', M['citadel'], 5.6 * S, (PZ + 4.0) * S, P(tx, ty, -0.1), segs=32, r2=5.0 * S)
    cylinder(f'towerBand{k}', M['trim'], 5.2 * S, 0.5 * S, P(tx, ty, PZ + 2.9), segs=32)
    for i in range(12):
        aa = 2 * math.pi * i / 12
        cube(MER, tx + 4.4 * math.cos(aa), ty + 4.4 * math.sin(aa), PZ + 4.6, 0.8, 1.4, 1.3, rot=aa)
    for i in range(3):                                            # arrow slits
        aa = a + (i - 1) * 0.55
        c = P(tx + 5.35 * math.cos(aa), ty + 5.35 * math.sin(aa), 0)
        windows(f'slit{k}_{i}', M['shadow'], [(c.x, c.y, G + 4.5 * S, 0.5 * S, 2.2 * S, (math.cos(aa), math.sin(aa)), 'rect')], depth=0.3 * S)

# ------------------------------------------------------------------ the Mosque of Muhammad Ali: the prayer hall
Z0 = PZ
HX0, HX1, HY = 6.5, 47.5, 20.5
HC = ((HX0 + HX1) / 2, 0.0)
WIN, OPEN = [], []
block('hallPlinth', M['upper'], HX0 - 0.4, HX1 + 0.4, -HY - 0.4, HY + 0.4, Z0 - 0.2, Z0 + 1.4)
block('hall', M['alabaster'], HX0, HX1, -HY, HY, Z0, Z0 + 18.0)
block('hallCornice', M['trim'], HX0 - 0.5, HX1 + 0.5, -HY - 0.5, HY + 0.5, Z0 + 17.2, Z0 + 18.3)
block('hallRoof', M['upper'], HX0 + 0.3, HX1 - 0.3, -HY + 0.3, HY - 0.3, Z0 + 18.3, Z0 + 18.8)
for i in range(5):
    u = HX0 + 4.1 + 8.2 * i
    for z, h in ((2.6, 4.8), (10.2, 4.4)):
        WIN.append((*P(u, -HY - 0.03, 0).xy, G + (Z0 + z) * S, 2.4 * S, h * S, (0, -1), 'round'))
        WIN.append((*P(u, HY + 0.03, 0).xy, G + (Z0 + z) * S, 2.4 * S, h * S, (0, 1), 'round'))
    v = -HY + 4.1 + 8.2 * i
    for z, h in ((2.6, 4.8), (10.2, 4.4)):
        WIN.append((*P(HX1 + 0.03, v, 0).xy, G + (Z0 + z) * S, 2.4 * S, h * S, (1, 0), 'round'))
for i in range(4):                                                 # the west wall above the courtyard's arcade
    v = -HY + 6.2 + 9.4 * i
    WIN.append((*P(HX0 - 0.03, v, 0).xy, G + (Z0 + 12.0) * S, 2.2 * S, 3.6 * S, (-1, 0), 'round'))
# the central square: the tympana, the semi-domes against them, the corner domes and the weight turrets
Q = 10.5
cx, cy = HC
block('tympana', M['upper'], cx - Q, cx + Q, -Q, Q, Z0 + 18.3, Z0 + 30.0)
block('tympanaCornice', M['trim'], cx - Q - 0.4, cx + Q + 0.4, -Q - 0.4, Q + 0.4, Z0 + 29.4, Z0 + 30.2)
for nx, ny in ((0, -1), (0, 1), (-1, 0), (1, 0)):
    for t in (-4.0, 0.0, 4.0):
        x = cx + nx * (Q + 0.03) + (t if ny else 0)
        y = ny * (Q + 0.03) + (t if nx else 0)
        WIN.append((*P(x, y, 0).xy, G + (Z0 + 26.0) * S, 1.6 * S, 2.6 * S, (nx, ny), 'round'))
for k, (dx, dy, f) in enumerate(((0, -Q, -math.pi / 2), (0, Q, math.pi / 2), (-Q, 0, math.pi), (Q, 0, 0.0))):
    half_dome(f'semiDome{k}', M['dome'], cx + dx, dy, Z0 + 18.6, Q - 0.3, 8.6, f)
    for t in (-0.9, -0.45, 0.0, 0.45, 0.9):                       # the semi-dome's little windows at its foot
        a = f + t
        WIN.append((*P(cx + dx + (Q - 0.1) * math.cos(a), dy + (Q - 0.1) * math.sin(a), 0).xy, G + (Z0 + 18.8) * S, 1.0 * S, 1.4 * S, (math.cos(a), math.sin(a)), 'round'))
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = cx + sx * 15.4, sy * 15.4
        cylinder(f'cornerDrum{sx}{sy}', M['upper'], 4.4 * S, 2.6 * S, P(x, y, Z0 + 18.3), segs=12)
        dome(f'cornerDome{sx}{sy}', M['dome'], x, y, Z0 + 20.9, [(4.6, 0.0), (4.4, 1.0), (3.6, 2.4), (2.2, 3.5), (0.0, 4.1)], segs=24)
        alem(x, y, Z0 + 24.9, 0.6)
        tx, ty = cx + sx * Q, sy * Q                                 # a weight turret at each corner of the square
        cylinder(f'turret{sx}{sy}', M['upper'], 1.5 * S, 16.8 * S, P(tx, ty, Z0 + 18.3), segs=8)
        cylinder(f'turretBand{sx}{sy}', M['trim'], 1.75 * S, 0.6 * S, P(tx, ty, Z0 + 34.2), segs=8)
        dome(f'turretDome{sx}{sy}', M['dome'], tx, ty, Z0 + 35.1, [(1.75, 0.0), (1.6, 0.8), (1.0, 1.7), (0.0, 2.3)], segs=12)
        alem(tx, ty, Z0 + 37.3, 0.45)
# the drum and the great dome
cylinder('drum', M['upper'], 10.7 * S, 5.6 * S, P(cx, cy, Z0 + 30.0), segs=48)
annulus('drumCornice', M['trim'], 11.2 * S, 10.4 * S, G + (Z0 + 35.3) * S, G + (Z0 + 36.0) * S, segs=48, center=P(cx, cy, 0).xy)
for i in range(24):
    a = 2 * math.pi * (i + 0.5) / 24
    WIN.append((*P(cx + 10.72 * math.cos(a), cy + 10.72 * math.sin(a), 0).xy, G + (Z0 + 31.0) * S, 1.3 * S, 3.2 * S, (math.cos(a), math.sin(a)), 'round'))
dome('greatDome', M['dome'], cx, cy, Z0 + 36.0, [(11.0, 0.0), (10.9, 1.4), (10.3, 4.2), (9.0, 7.2), (7.0, 9.8), (4.6, 11.6), (2.2, 12.6), (0.0, 12.9)], segs=64)
alem(cx, cy, Z0 + 48.8, 1.3)

# ------------------------------------------------------------------ the two pencil minarets at the hall's western corners
for k, my in enumerate((-24.0, 24.0)):
    mx = HX0
    block(f'minaretBase{k}', M['alabaster'], mx - 2.6, mx + 2.6, my - 2.6, my + 2.6, Z0, Z0 + 19.0)
    block(f'minaretBaseCap{k}', M['trim'], mx - 2.9, mx + 2.9, my - 2.9, my + 2.9, Z0 + 18.6, Z0 + 19.4)
    lathe(f'minaretFoot{k}', M['alabaster'], [(2.4 * S, 0.0), (1.9 * S, 2.2 * S), (1.75 * S, 2.8 * S)], P(mx, my, Z0 + 19.4), segs=12)
    cylinder(f'minaretShaft{k}', M['alabaster'], 1.75 * S, 53.0 * S, P(mx, my, Z0 + 22.2), segs=16, r2=1.6 * S)
    for zb in (52.0, 65.0):                                         # the two balconies: corbels, floor, railing
        lathe(f'minaretCorbel{k}{int(zb)}', M['trim'], [(1.75 * S, 0.0), (2.2 * S, 0.6 * S), (2.9 * S, 1.3 * S), (2.9 * S, 1.6 * S), (1.6 * S, 1.6 * S)], P(mx, my, Z0 + zb), segs=16)
        annulus(f'minaretRail{k}{int(zb)}', M['trim'], 2.85 * S, 2.65 * S, G + (Z0 + zb + 1.6) * S, G + (Z0 + zb + 2.7) * S, segs=16, center=P(mx, my, 0).xy)
    for zz in (30.0, 44.0, 58.0):
        for i in range(2):
            a = (i * 2 + 1) * math.pi / 2 + math.radians(225)
            OPEN.append((*P(mx + 1.66 * math.cos(a), my + 1.66 * math.sin(a), 0).xy, G + (Z0 + zz) * S, 0.5 * S, 1.6 * S, (math.cos(a), math.sin(a)), 'round'))
    cylinder(f'minaretTop{k}', M['alabaster'], 1.5 * S, 3.2 * S, P(mx, my, Z0 + 75.0), segs=16)
    lathe(f'minaretCap{k}', M['dome'], [(1.85 * S, 0.0), (1.8 * S, 0.5 * S), (0.0, 9.5 * S)], P(mx, my, Z0 + 78.2), segs=16)
    alem(mx, my, Z0 + 87.4, 0.7)

# ------------------------------------------------------------------ the courtyard: arcades under little domes, the fountain, the clock tower
CX0, CX1, CY = -46.5, HX0, 27.0
IX0, IX1, IY = CX0 + 6.0, CX1 - 6.0, CY - 6.0
for k, (x0, x1, y0, y1) in enumerate(((CX0, CX1, -CY, -CY + 1.4), (CX0, CX1, CY - 1.4, CY), (CX0, CX0 + 1.4, -CY + 1.4, CY - 1.4))):
    block(f'courtWall{k}', M['alabaster'], x0, x1, y0, y1, Z0, Z0 + 11.0)
block('courtPlinth', M['upper'], CX0 - 0.3, CX1, -CY - 0.3, CY + 0.3, Z0 - 0.2, Z0 + 1.0)
for x0, x1, y0, y1 in ((CX0, CX1, -CY, -IY), (CX0, CX1, IY, CY), (CX0, IX0, -IY, IY), (IX1, CX1, -IY, IY)):
    block(f'riwaqRoof{x0:.0f}{y0:.0f}', M['upper'], x0, x1, y0, y1, Z0 + 10.3, Z0 + 11.0)
block('riwaqCornice', M['trim'], CX0 - 0.4, CX1, -CY - 0.4, CY + 0.4, Z0 + 10.6, Z0 + 11.3)
slab('courtFloor', M['court'], [(x * S, y * S) for x, y in ((IX0, -IY), (IX1, -IY), (IX1, IY), (IX0, IY))], G + Z0 * S - 0.001, G + (Z0 + 0.15) * S, margin=0.05)
BAY = (IX1 - IX0) / 8
COLS = bmesh.new()
pts = [(IX0, -IY), (IX1, -IY), (IX1, IY), (IX0, IY), (IX0, -IY)]
path = []
for (ax, ay), (bx, by) in zip(pts, pts[1:]):
    L = math.hypot(bx - ax, by - ay)
    n = round(L / BAY)
    for i in range(n):
        path.append((ax + (bx - ax) * i / n, ay + (by - ay) * i / n))
path.append(path[0])
for x, y in path[:-1]:
    bmesh.ops.create_cone(COLS, cap_ends=True, segments=12, radius1=0.5 * S, radius2=0.45 * S, depth=6.6 * S, matrix=Matrix.Translation(P(x, y, Z0 + 3.5)))
    cube(COLS, x, y, Z0 + 0.35, 1.3, 1.3, 0.7)
    cube(COLS, x, y, Z0 + 6.95, 1.3, 1.3, 0.5)
finish('courtColumns', COLS, M['trim'], smooth_sides=True)
arcade_path('courtArcade', M['alabaster'], [P(x, y, 0).xy for x, y in path], 0.9 * S, G + (Z0 + 7.2) * S, 3.1 * S, (BAY / 2 - 0.5) * S, normal_side=-1)
# the little domes over the arcades' bays
DOMES = []
for i in range(10):
    x = CX0 + 3.0 + i * (CX1 - CX0 - 6.0) / 9
    DOMES += [(x, -CY + 3.0), (x, CY - 3.0)]
for i in range(1, 8):
    y = -CY + 3.0 + i * (2 * CY - 6.0) / 8
    DOMES += [(CX0 + 3.0, y), (CX1 - 3.0, y)]
for k, (x, y) in enumerate(DOMES):
    if abs(y) < 4.0 and x < CX0 + 5.0:
        continue                                                   # the clock tower stands there
    if x > CX1 - 4.0 and abs(abs(y) - 24.0) < 3.5:
        continue                                                   # the minarets' bases
    cylinder(f'bayDrum{k}', M['upper'], 2.5 * S, 0.7 * S, P(x, y, Z0 + 11.0), segs=12)
    dome(f'bayDome{k}', M['dome'], x, y, Z0 + 11.7, [(2.6, 0.0), (2.45, 0.6), (1.9, 1.6), (1.0, 2.3), (0.0, 2.55)], segs=20)
    alem(x, y, Z0 + 14.2, 0.35)
for i in range(10):                                                 # the outer walls' windows
    x = CX0 + 3.0 + i * (CX1 - CX0 - 6.0) / 9
    WIN.append((*P(x, -CY - 0.03, 0).xy, G + (Z0 + 3.0) * S, 1.8 * S, 4.0 * S, (0, -1), 'round'))
    WIN.append((*P(x, CY + 0.03, 0).xy, G + (Z0 + 3.0) * S, 1.8 * S, 4.0 * S, (0, 1), 'round'))
for i in range(8):
    y = -CY + 3.0 + (i + 0.5) * (2 * CY - 6.0) / 8
    if abs(y) < 4.0:
        continue
    WIN.append((*P(CX0 - 0.03, y, 0).xy, G + (Z0 + 3.0) * S, 1.8 * S, 4.0 * S, (-1, 0), 'round'))
DOORS = [(*P(CX0 - 0.03, 0.0, 0).xy, G + Z0 * S, 3.2 * S, 6.4 * S, (-1, 0), 'round'),
         (*P(-20.0, -CY - 0.03, 0).xy, G + Z0 * S, 3.0 * S, 6.0 * S, (0, -1), 'round')]
# the ablution fountain under its canopy
FX, FY = (IX0 + IX1) / 2, 0.0
lathe('fountainStep', M['trim'], [(6.6 * S, 0.0), (6.6 * S, 0.5 * S), (0.0, 0.5 * S)], P(FX, FY, Z0 + 0.1), segs=8)
lathe('fountainBody', M['alabaster'], [(3.4 * S, 0.0), (3.4 * S, 4.2 * S), (3.7 * S, 4.6 * S), (0.0, 4.6 * S)], P(FX, FY, Z0 + 0.6), segs=8)
for i in range(8):
    a = 2 * math.pi * (i + 0.5) / 8
    c = P(FX + 3.42 * math.cos(a), FY + 3.42 * math.sin(a), 0)
    OPEN.append((c.x, c.y, G + (Z0 + 1.6) * S, 1.4 * S, 2.2 * S, (math.cos(a), math.sin(a)), 'round'))
for i in range(8):
    a = 2 * math.pi * i / 8
    column(f'fountainCol{i}', M['trim'], *P(FX + 5.9 * math.cos(a), FY + 5.9 * math.sin(a), 0).xy, G + (Z0 + 0.6) * S, 6.2 * S, 0.3 * S, segs=10)
lathe('fountainCanopy', M['canopy'], [(7.8 * S, 0.0), (7.8 * S, 0.6 * S), (4.2 * S, 1.9 * S), (3.4 * S, 2.1 * S), (0.0, 2.1 * S)], P(FX, FY, Z0 + 6.8), segs=8)
dome('fountainDome', M['dome'], FX, FY, Z0 + 8.9, [(3.5, 0.0), (3.3, 1.0), (2.5, 2.4), (1.3, 3.2), (0.0, 3.5)], segs=24)
alem(FX, FY, Z0 + 12.4, 0.55)
# the clock tower over the west arcade's middle
KX, KY = CX0 + 3.0, 0.0
block('clockBase', M['upper'], KX - 3.0, KX + 3.0, KY - 3.0, KY + 3.0, Z0 + 11.0, Z0 + 17.0)
block('clockStage', M['copperGreen'], KX - 2.6, KX + 2.6, KY - 2.6, KY + 2.6, Z0 + 17.0, Z0 + 22.5)
block('clockCornice', M['trim'], KX - 3.2, KX + 3.2, KY - 3.2, KY + 3.2, Z0 + 22.5, Z0 + 23.2)
for nx, ny in ((-1, 0), (0, -1), (1, 0), (0, 1)):
    c = P(KX + nx * 2.65, KY + ny * 2.65, Z0 + 19.8)
    rot = Vector((nx, ny, 0)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    cylinder(f'clockFace{nx}{ny}', M['clock'], 1.6 * S, 0.25 * S, (0, 0, 0), segs=24, matrix=Matrix.Translation(c) @ rot)
    for ang, ln in ((0.0, 1.1), (2.1, 0.8)):
        hand = Matrix.Translation(c) @ rot @ Matrix.Translation((0, 0, 0.28 * S)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Translation((0, ln * S / 2, 0))
        box_m(f'clockHand{nx}{ny}{ang:.0f}', M['shadow'], hand, (0.16 * S, ln * S, 0.08 * S))
    for zz in (12.0,):
        p = P(KX + nx * 3.03, KY + ny * 3.03, 0)
        OPEN.append((p.x, p.y, G + (Z0 + zz) * S, 1.6 * S, 3.6 * S, (nx, ny), 'round'))
lathe('clockRoof', M['copperGreen'], [(2.9 * S, 0.0), (2.6 * S, 1.0 * S), (1.4 * S, 3.2 * S), (0.5 * S, 4.6 * S), (0.0, 5.4 * S)], P(KX, KY, Z0 + 23.2), segs=8)
alem(KX, KY, Z0 + 28.4, 0.5)

# ------------------------------------------------------------------ the Mosque of al-Nasir Muhammad, with its green-tiled minaret tops and dome
NX0, NX1, NY0, NY1 = 49.0, 61.0, -27.0, -15.0
block('nasir', M['citadel'], NX0, NX1, NY0, NY1, Z0, Z0 + 10.0)
for (x0, y0), (x1, y1) in (((NX0, NY0), (NX1, NY0)), ((NX0, NY0), (NX0, NY1)), ((NX0, NY1), (NX1, NY1)), ((NX1, NY0), (NX1, NY1))):
    L = math.hypot(x1 - x0, y1 - y0)
    ang = math.atan2(y1 - y0, x1 - x0)
    for i in range(int(L / 1.8)):
        t = (i + 0.5) / int(L / 1.8)
        cube(MER, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, Z0 + 10.6, 1.0, 0.6, 1.2, rot=ang)
for i in range(4):
    WIN.append((*P(NX0 + 3.0 + i * 2.0, NY0 - 0.03, 0).xy, G + (Z0 + 5.5) * S, 1.0 * S, 2.6 * S, (0, -1), 'pointed')) if i in (0, 3) else None
    WIN.append((*P(NX0 - 0.03, NY0 + 3.0 + i * 2.0, 0).xy, G + (Z0 + 3.5) * S, 1.4 * S, 3.0 * S, (-1, 0), 'pointed'))
DOORS.append((*P((NX0 + NX1) / 2, NY0 - 0.03, 0).xy, G + Z0 * S, 2.4 * S, 5.0 * S, (0, -1), 'pointed'))
cylinder('nasirDrum', M['citadel'], 3.8 * S, 2.6 * S, P(56.0, -20.0, Z0 + 10.0), segs=16)
dome('nasirDome', M['tile'], 56.0, -20.0, Z0 + 12.6, [(4.0, 0.0), (3.85, 1.2), (3.2, 2.9), (1.8, 4.4), (0.5, 5.4), (0.0, 5.7)], segs=32)
alem(56.0, -20.0, Z0 + 18.2, 0.5)
for k, (mx, my) in enumerate(((NX0 + 1.4, NY0 + 1.4), (NX1 - 1.4, NY1 - 1.4))):
    block(f'nasirMinBase{k}', M['citadel'], mx - 1.8, mx + 1.8, my - 1.8, my + 1.8, Z0, Z0 + 14.0)
    cylinder(f'nasirMinShaft{k}', M['citadel'], 1.45 * S, 9.0 * S, P(mx, my, Z0 + 14.0), segs=8)
    lathe(f'nasirMinBalcony{k}', M['trim'], [(1.45 * S, 0.0), (2.2 * S, 0.8 * S), (2.2 * S, 1.4 * S), (1.2 * S, 1.4 * S)], P(mx, my, Z0 + 23.0), segs=8)
    cylinder(f'nasirMinUpper{k}', M['tile'], 1.1 * S, 3.4 * S, P(mx, my, Z0 + 24.4), segs=8)
    lathe(f'nasirMinBulb{k}', M['tile'], [(0.9 * S, 0.0), (1.5 * S, 0.9 * S), (1.4 * S, 2.0 * S), (0.6 * S, 3.0 * S), (0.0, 3.6 * S)], P(mx, my, Z0 + 27.8), segs=12, smooth=True)
    alem(mx, my, Z0 + 31.3, 0.45)

# ------------------------------------------------------------------ the terrace round the mosque: palms and people
def palm(name, x, y, h=10.0, lean=(0.0, 0.0), z=0.0):
    top = P(x + lean[0], y + lean[1], z + h)
    mid = P(x + lean[0] * 0.35, y + lean[1] * 0.35, z + h * 0.5)
    tube(name, M['palmTrunk'], [P(x, y, z), mid, top], 0.32 * S)
    for f in range(9):
        b = 2 * math.pi * f / 9 + x * 0.7
        tube(f'{name}Frond{f}', M['frond'], [top, P(x + lean[0] + 2.4 * math.cos(b), y + lean[1] + 2.4 * math.sin(b), z + h + 0.9),
                                             P(x + lean[0] + 4.6 * math.cos(b), y + lean[1] + 4.6 * math.sin(b), z + h - 1.1)], 0.34 * S)
    lathe(name + 'Crown', M['palmTrunk'], [(0.5 * S, 0.0), (0.55 * S, 0.5 * S), (0.0, 0.9 * S)], top - Vector((0, 0, 0.4 * S)), segs=8, smooth=True)


for k, (x, y) in enumerate(((-54.0, -36.0), (-60.0, -16.0), (-56.0, 30.0), (14.0, -36.0), (28.0, -40.0), (40.0, -38.0), (-30.0, -40.0), (-14.0, -46.0), (2.0, -52.0), (66.0, -2.0))):
    if math.hypot(x - PCX, y - PCY) > plat_r(math.atan2(y - PCY, x - PCX)) - 6.0:
        continue
    palm(f'terracePalm{k}', x, y, rng.uniform(9.0, 12.0), lean=(rng.uniform(-1.0, 1.0), rng.uniform(-1.0, 1.0)), z=Z0)
for k, (x, y) in enumerate(((-20.0, -10.0), (-14.0, 8.0), (-28.0, 12.0), (-50.0, -32.0), (-40.0, -36.0), (0.0, -34.0), (20.0, -28.0), (36.0, -30.0), (-58.0, -8.0), (46.0, -40.0), (10.0, -48.0))):
    c = P(x, y, Z0 + (0.15 if abs(x + 20.0) < 20.0 and abs(y) < 20.0 else 0.0))
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=c.z, scale=0.5)

# ------------------------------------------------------------------ the old city below the walls: flat-roofed houses, a minaret or two, palms
def outside_spur(x, y, gap):
    a = math.atan2(y - PCY, x - PCX)
    return math.hypot(x - PCX, y - PCY) > plat_r(a) * 1.035 + gap


HWIN, HDOOR = [], []
k = 0
for gy in range(-14, 15):
    for gx in range(-14, 15):
        x0, y0 = gx * 7.6 + rng.uniform(-0.8, 0.8), gy * 7.6 + rng.uniform(-0.8, 0.8)
        w, d = rng.uniform(5.4, 6.8), rng.uniform(5.4, 6.8)
        corners = [(x0, y0), (x0 + w, y0), (x0 + w, y0 + d), (x0, y0 + d)]
        if any(math.hypot(x, y) * S > R_EDGE - 0.03 for x, y in corners) or not all(outside_spur(x, y, 1.0) for x, y in corners):
            continue
        if rng.random() < 0.15:
            continue
        h = rng.choice((4.0, 5.5, 7.0, 8.5))
        mat = HOUSE[k % len(HOUSE)]
        block(f'house{k}', mat, x0, x0 + w, y0, y0 + d, -0.2, h)
        block(f'houseParapet{k}', mat, x0 - 0.15, x0 + w + 0.15, y0 - 0.15, y0 + d + 0.15, h, h + 0.6)
        block(f'houseRoof{k}', HOUSE[(k + 2) % len(HOUSE)], x0 + 0.2, x0 + w - 0.2, y0 + 0.2, y0 + d - 0.2, h, h + 0.45)
        for f in range(int(h / 3.0)):
            HWIN.append((*P(x0 + w / 2, y0 - 0.04, 0).xy, G + (f * 3.0 + 1.4) * S, 0.9 * S, 1.3 * S, (0, -1), 'rect'))
            HWIN.append((*P(x0 - 0.04, y0 + d / 2, 0).xy, G + (f * 3.0 + 1.4) * S, 0.9 * S, 1.3 * S, (-1, 0), 'rect'))
        if rng.random() < 0.5:
            HDOOR.append((*P(x0 + w * 0.25, y0 - 0.04, 0).xy, G, 1.0 * S, 2.0 * S, (0, -1), 'rect'))
        k += 1
glazed('houseWindows', HWIN, M['frame'], glass=M['shadow'], depth=0.25 * S, bars=False)
glazed('windows', WIN, M['trim'], depth=0.3 * S)
glazed('doors', DOORS + HDOOR, M['trim'], glass=M['door'], depth=0.35 * S, bars=False)
windows('openings', M['shadow'], OPEN, depth=0.25 * S)
finish('alems', ALEM, M['gold'], smooth_sides=True)
finish('merlons', MER, M['citadel'], smooth_sides=False)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('historic-cairo')
