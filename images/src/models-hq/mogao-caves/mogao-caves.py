# The Mogao Caves in the high-quality look (hq.py), laid out in metres (the cliff drawn far shorter than
# its mile and more): the conglomerate cliff above the Daquan valley near Dunhuang, its middle faced
# and cut in four storeys, rows of cave doorways in their teal frames with small windows over them, the
# walkways along each ledge with their railings and the stairs between; the nine-storey pagoda front
# of Cave 96, red-walled and lattice-windowed, its nine tiled eaves turned up at the corners on their
# painted brackets, rising past the cliff top over the great Buddha; the desert above, the dunes of
# Mingsha beyond, the paved square in front, a road, two rows of poplars, visitors.
# Run: blender -b --factory-startup -P mogao-caves.py -- mogao-caves-1024.png 1024 mogao-caves.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(base=False)
rng = random.Random(366)
S = 0.024
TURN = math.radians(-24.0)
RC = PLINTH_R * 0.995 / S

M['cliff'] = layered('mogaoConglomerate', ['#a4845c', '#937552', '#b08f66', '#9b7b55'], scale=16.0, distortion=2.0, rough=0.9, bump=0.6, bump_scale=120)
M['faced'] = cavity(material('mogaoFacing', '#cdb793', 0.85, vary='#c0aa85', vary_scale=18, bump=0.2, bump_scale=200), 0.02, 0.6)
M['plain'] = material('mogaoPlain', '#c9b088', 0.92, vary='#bea47b', vary_scale=20, bump=0.35, bump_scale=420)
M['desert'] = material('mogaoDesert', '#d9c39b', 0.92, vary='#cdb68c', vary_scale=14, bump=0.3, bump_scale=300)
M['dune'] = banded(material('mingshaDune', '#e0a95e', 0.85, vary='#e8b871', vary_scale=8, bump=0.25, bump_scale=160), 'X', 1 / (1.4 * S), 0.12)
M['square'] = cavity(masonry('mogaoSquare', '#a9a192', '#857d70', scale=1 / (0.8 * S), rough=0.85, vary='#9d9586'), 0.01, 0.7)
M['road'] = material('mogaoRoad', '#5d5b58', 0.85, vary='#555351', vary_scale=30, bump=0.15, bump_scale=300)
M['red'] = cavity(material('pagodaRed', '#a2362a', 0.7, vary='#943126', vary_scale=40, bump=0.1, bump_scale=300), 0.02, 0.6)
M['column'] = material('pagodaColumn', '#7e231b', 0.6)
M['lattice'] = chequer('pagodaLattice', '#d8c7a0', '#6a3a26', scale=1 / (0.25 * S))
M['eaveTiles'] = banded(material('pagodaTiles', '#56605a', 0.65, vary='#4c5650', vary_scale=40, bump=0.2, bump_scale=300), 'X', 1 / (0.3 * S), 0.35)
M['brackets'] = material('pagodaBrackets', '#3f7f76', 0.6, vary='#367068', vary_scale=40)
M['frame'] = material('caveFrame', '#3d8178', 0.6)
M['caveDoor'] = material('caveDoor', '#5a4632', 0.7)
M['rail'] = material('walkRail', '#6b3426', 0.6)
M['recessM'] = material('mogaoRecess', '#2a2420', 0.9)
M['poplar'] = material('poplar', '#6f9a3a', 0.8, vary='#7fa842', vary_scale=20, sss=0.1)
M['steps'] = cavity(material('caveSteps', '#ae9874', 0.85, vary='#a28c69', vary_scale=30), 0.02, 0.6)
M['scrub'] = material('camelthorn', '#8a9566', 0.85, vary='#7c8a5a', vary_scale=40, bump=0.5, bump_scale=400)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def Z(z):
    return G + z * S


def xy(x, y):
    return (x * S, y * S)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def cube(bm, x, y, z, sx, sy, sz, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


def box3(bm, x0, y0, x1, y1, z0, z1):
    cube(bm, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0)


def vnoise(x):
    return math.sin(x * 0.37) * 0.6 + math.sin(x * 0.91 + 1.3) * 0.3 + math.sin(x * 2.3 + 0.4) * 0.1


# ------------------------------------------------------------------ the plan: the cliff along x, its face to the camera (-y)
TOP = 26.5                                            # the cliff top
TIERS = [(-6.0, 0.0, 7.0, 46.0), (-4.2, 7.0, 13.5, 42.0), (-2.4, 13.5, 20.0, 38.0), (-0.6, 20.0, TOP, 34.0)]   # face y, floor, top, half length
PAGODA_Y = -15.0                                      # the pagoda's front
SQ = (-17.0, -32.0, 17.0, -15.5)                      # the square before it


def foot(x):
    """Where the natural cliff meets the plain: straight behind the faced part, ragged beyond it."""
    return -5.0 + 0.9 * vnoise(x * 0.6) * smooth((abs(x) - 30.0) / 14.0)


def cliff_y(z, x):
    """Where the natural cliff face is at height z."""
    return foot(x) + 6.0 * z / TOP


def height(x, y):
    h = min(TOP, max(0.0, (y - foot(x)) / 6.0 * TOP))
    h += 9.0 * smooth((y - 16.0) / 22.0) * (0.55 + 0.45 * math.sin(x / 9.0 + y / 14.0)) + 1.2 * math.sin(x / 5.0 - y / 7.0) * smooth((y - 8.0) / 10.0)
    return h * (1.0 - smooth((math.hypot(x, y) - (RC - 9.0)) / 8.6))


def pick(z, nz, x, y):
    xm, ym = x / S, y / S
    zm = z / S
    if nz < 0.55 and zm > 0.6:
        return 0
    if zm > TOP - 1.0 or (ym > 0.0 and zm > 3.0):
        return 2 if ym < 14.0 else 3
    if SQ[0] < xm < SQ[2] and SQ[1] < ym < SQ[3]:
        return 4
    if abs(ym + 40.0) < 2.6 or (abs(xm) < 2.2 and ym < SQ[1]):
        return 5
    return 1


land = ground_tile(lambda x, y: height(x / S, y / S) * S, [M['cliff'], M['plain'], M['desert'], M['dune'], M['square'], M['road']], pick, rings=340, segs=960)
BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the faced middle of the cliff in four storeys, its doorways, walkways and stairs
FACE = bmesh.new()
for fy, z0, z1, L in TIERS:
    box3(FACE, -L, fy, L, cliff_y(z1, 0.0) + 2.5, z0 - 0.4, z1)
finish('cliffFacing', FACE, M['faced'], smooth_sides=False)
DOORS, WINS, POSTS = [], [], bmesh.new()
for k, (fy, z0, z1, L) in enumerate(TIERS):
    x = -L + 3.0
    q = 0
    while x < L - 2.5:
        if abs(x) > 14.5:
            DOORS.append((*xy(x, fy - 0.02), Z(z0 + 0.05), 1.3 * S, 2.5 * S, (0, -1), 'round'))
            if q % 2 == 0 and z1 - z0 > 6.0:
                WINS.append((*xy(x, fy - 0.02), Z(z0 + 3.6), 0.8 * S, 0.9 * S, (0, -1), 'rect'))
        x += 3.6 + 0.4 * math.sin(q * 2.1 + k)
        q += 1
    if k < len(TIERS) - 1:                              # the walkway on this storey's top, and its railing
        tube(f'rail{k}', M['rail'], [P(-L + 0.3, fy + 0.15, z1 + 1.0), P(L - 0.3, fy + 0.15, z1 + 1.0)], 0.05 * S)
        tube(f'railMid{k}', M['rail'], [P(-L + 0.3, fy + 0.15, z1 + 0.5), P(L - 0.3, fy + 0.15, z1 + 0.5)], 0.035 * S)
        n = int(L)
        for q in range(n + 1):
            cube(POSTS, -L + 0.3 + q * (2 * L - 0.6) / n, fy + 0.15, z1 + 0.5, 0.1, 0.1, 1.0)
finish('railPosts', POSTS, M['rail'], smooth_sides=False)
STAIRS = bmesh.new()
for k in range(len(TIERS) - 1):                       # zig-zag stairs from each walkway to the next
    fy0, z0, z1, L = TIERS[k]
    fy1, _, znext, _ = TIERS[k + 1]
    for sx in (-1, 1):
        xs = sx * (22.0 + 5.0 * (k % 2))
        for q in range(14):
            t = (q + 1) / 14
            zt = z1 + t * (znext - z1)
            cube(STAIRS, xs + sx * 7.0 * t, (fy0 + fy1) / 2 + 0.1, (z1 + zt) / 2, 0.55, 1.3, zt - z1 + 0.05)
finish('stairs', STAIRS, M['steps'], smooth_sides=False)
glazed('caveDoors', DOORS, M['frame'], glass=M['caveDoor'], depth=0.25 * S)
windows('caveWindows', M['recessM'], WINS, depth=0.3 * S)
NAT = []                                              # caves cut straight into the natural cliff beyond the faced part, in rough rows
for zr in (3.0, 9.5, 16.0):
    x = -58.0
    while x < 58.0:
        x += rng.uniform(2.6, 4.2)
        z = zr + rng.uniform(-0.6, 0.6)
        if abs(x) > 47.5 and math.hypot(x, cliff_y(z, x)) < RC - 11.0:
            NAT.append((*xy(x, cliff_y(z, x) - 0.3), Z(z), rng.uniform(0.9, 1.3) * S, rng.uniform(1.4, 2.0) * S, (0, -1), 'round'))
windows('naturalCaves', M['recessM'], NAT, depth=1.0 * S)


# ------------------------------------------------------------------ the nine-storey pagoda front
def eave(name, x0, y0, x1, y1, z, proj, drop, lift):
    """A tiled eave round a storey: from the wall at z out `proj` and down `drop`, its corners turned up."""
    bm = bmesh.new()
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    outward = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    inner, outer, under = [], [], []
    n = 14
    for c in range(4):
        (ax, ay), (bx, by) = corners[c], corners[(c + 1) % 4]
        (oax, oay), (obx, oby) = outward[c], outward[(c + 1) % 4]
        for q in range(n):
            t = q / n
            ix, iy = ax + (bx - ax) * t, ay + (by - ay) * t
            ox, oy = oax + (obx - oax) * t, oay + (oby - oay) * t
            up = lift * (2.0 * max(1.0 - t, t) - 1.0) ** 4
            inner.append(bm.verts.new(P(ix, iy, z)))
            outer.append(bm.verts.new(P(ix + ox * proj, iy + oy * proj, z - drop + up)))
            under.append(bm.verts.new(P(ix + ox * proj, iy + oy * proj, z - drop + up - 0.35)))
    m = len(inner)
    for q in range(m):
        j = (q + 1) % m
        bm.faces.new((inner[q], outer[q], outer[j], inner[j]))
        bm.faces.new((outer[q], under[q], under[j], outer[j]))
        bm.faces.new((under[q], inner[q], inner[j], under[j]))
    return finish(name, bm, M['eaveTiles'], smooth_sides=False)


PG = bmesh.new()
COLS = bmesh.new()
BR = bmesh.new()
LAT, PDOOR = [], []
z = 0.0
for i in range(9):
    w = 24.0 - 1.4 * i
    fy = PAGODA_Y + 0.45 * i
    hgt = 6.2 if i == 0 else 4.4
    back = 3.0
    box3(PG, -w / 2, fy, w / 2, back, z - 0.4, z + hgt)
    box3(BR, -w / 2 - 0.25, fy - 0.25, w / 2 + 0.25, back, z + hgt - 0.9, z + hgt)       # the painted brackets under the eave
    bays = 7 if i < 4 else 5
    for q in range(bays + 1):
        x = -w / 2 + w * q / bays
        box3(COLS, x - 0.3, fy - 0.3, x + 0.3, fy + 0.1, z, z + hgt - 0.9)
    for q in range(bays):
        x = -w / 2 + w * (q + 0.5) / bays
        if i == 0 and q == bays // 2:
            PDOOR.append((*xy(x, fy - 0.02), Z(z), 2.6 * S, 4.4 * S, (0, -1), 'rect'))
            continue
        LAT.append((*xy(x, fy - 0.02), Z(z + 0.9), (w / bays - 1.2) * S, (hgt - 2.4) * S, (0, -1), 'rect'))
    for sx in (-1, 1):
        LAT.append((*xy(sx * (w / 2 + 0.02), fy + 2.2), Z(z + 0.9), 2.2 * S, (hgt - 2.4) * S, (sx, 0), 'rect'))
    eave(f'eave{i}', -w / 2, fy, w / 2, back, z + hgt, 2.4 if i < 8 else 3.0, 1.3, 0.9 if i < 8 else 1.4)
    z += hgt
finish('pagoda', PG, M['red'], smooth_sides=False)
finish('pagodaColumns', COLS, M['column'], smooth_sides=False)
finish('pagodaBrackets', BR, M['brackets'], smooth_sides=False)
windows('pagodaLattice', M['lattice'], LAT, depth=0.15 * S)
windows('pagodaDoor', M['recessM'], PDOOR, depth=0.2 * S)
wt = 24.0 - 1.4 * 8
TOPZ = z
hip_roof('pagodaRoof', M['eaveTiles'], 0.0, (PAGODA_Y + 0.45 * 8 + 3.0) / 2 * S, Z(TOPZ), (wt - 1.0) * S, (3.0 - PAGODA_Y - 3.6 - 1.0) * S, 3.6 * S, over=0.0)
RIDGE = bmesh.new()
box3(RIDGE, -wt / 2 + 3.0, (PAGODA_Y + 3.6 + 3.0) / 2 - 0.3, wt / 2 - 3.0, (PAGODA_Y + 3.6 + 3.0) / 2 + 0.3, TOPZ + 3.2, TOPZ + 3.9)
for sx in (-1, 1):
    box3(RIDGE, sx * (wt / 2 - 3.0) - 0.5, (PAGODA_Y + 3.6 + 3.0) / 2 - 0.35, sx * (wt / 2 - 3.0) + 0.5, (PAGODA_Y + 3.6 + 3.0) / 2 + 0.35, TOPZ + 3.2, TOPZ + 5.0)
lathe('pagodaFinial', M['brackets'], [(0.6 * S, 0.0), (0.6 * S, 0.6 * S), (0.3 * S, 1.2 * S), (0.45 * S, 1.6 * S), (0.0, 2.8 * S)],
      P(0.0, (PAGODA_Y + 3.6 + 3.0) / 2, TOPZ + 3.8), segs=12, smooth=True)
finish('pagodaRidge', RIDGE, M['eaveTiles'], smooth_sides=False)

# ------------------------------------------------------------------ poplars in two rows along the road, the square left open
POP = []
for side in (-1, 1):
    for q in range(9):
        x = side * (21.0 + 4.2 * q)
        for y in (-44.5, -35.5):
            if math.hypot(x, y) > RC - 6.0:
                continue
            h = rng.uniform(11.0, 14.0)
            cylinder(f'poplarTrunk{side}{q}{y}', M['trunk'], 0.25 * S, h * 0.5 * S, P(x, y, -0.2), segs=8)
            lathe(f'poplar{side}{q}{y}', M['poplar'], [(0.0, 0.0), (1.4 * S, 0.8 * S), (1.9 * S, h * 0.3 * S), (1.6 * S, h * 0.6 * S), (0.8 * S, h * 0.85 * S), (0.0, h * S)],
                  P(x, y, 1.8), segs=12, smooth=True)

TUFTS = []                                            # camelthorn on the plain
for _ in range(1500):
    x, y = rng.uniform(-60, 60), rng.uniform(-62, -8)
    if (math.hypot(x, y) > RC - 3.0 or (SQ[0] - 2 < x < SQ[2] + 2 and y > SQ[1] - 2) or abs(y + 40.0) < 4.5 or abs(x) < 3.5
            or (abs(x) > 18.0 and -47.0 < y < -33.0) or y > foot(x) - 1.5):
        continue
    r = rng.uniform(0.4, 0.8)
    TUFTS.append((P(x, y, r * 0.2).to_tuple(), r * S, 0.6))
blob_cloud('camelthorn', M['scrub'], TUFTS[:160], subdivisions=1)

# ------------------------------------------------------------------ visitors
SPOTS = [(-6.0, -22.0), (4.0, -26.0), (9.0, -19.0), (-11.0, -28.0), (0.5, -36.0), (-26.0, -40.0), (30.0, -40.5), (-30.0, -8.5), (25.0, -8.0)]
for k, (x, y) in enumerate(SPOTS):
    person(f'p{k}', *xy(x, y), rng.random() * 6, ('red', 'yellow', 'blue', 'green', 'white', 'denim')[k % 6], scale=0.6, z=Z(height(x, y)) + 0.0004)
for k, x in enumerate((-30.0, 20.0, -26.0)):                 # and on the walkways
    fy, _, z1, _ = TIERS[k]
    person(f'w{k}', *xy(x, fy + 0.9), 0.0, ('red', 'blue', 'yellow')[k], scale=0.6, z=Z(z1) + 0.0004)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
land.matrix_world = R @ land.matrix_world
render('mogao-caves')
