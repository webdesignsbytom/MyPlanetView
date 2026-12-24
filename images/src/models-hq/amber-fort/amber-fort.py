# Amber Fort in the high-quality look (hq.py), laid out in metres (drawn closer together, to fit): the
# Kachwaha palace of pale yellow sandstone and plaster on its hill above Maota Lake; the tall walls
# rising from the lakeside terrace in tiers of small arched windows and balconies; on top, the
# Diwan-i-Aam's open hall of red sandstone columns, the painted Ganesh Pol between its kiosks, the
# courtyard garden and the high blocks of Man Singh's palace behind, crowned with domed chhatris; the
# Jaleb Chowk's arcades and the Suraj Pol to the right, reached by the zigzag ramp from the shore; the
# fort walls climbing the rocky ridges on either side from bastion to bastion; the Kesar Kyari's
# star-patterned saffron garden on its island in the lake, and people.
# Run: blender -b --factory-startup -P amber-fort.py -- amber-fort-1024.png 1024 amber-fort.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(base=False)
rng = random.Random(1592)
M['amber'] = material('amberWall', '#e7c98b', 0.75, vary='#dbba78', vary_scale=14, bump=0.1, bump_scale=200)
M['amberLight'] = material('amberLight', '#f0ddb2', 0.7, vary='#e6cf9e', vary_scale=14, bump=0.08, bump_scale=200)
M['amberShade'] = material('amberShade', '#d6b273', 0.8, vary='#c8a365', vary_scale=14, bump=0.1, bump_scale=200)
M['fortWall'] = material('amberFortWall', '#c9a96e', 0.85, vary='#b89860', vary_scale=10, bump=0.2, bump_scale=160)
M['redS'] = material('amberRedStone', '#b5664a', 0.8, vary='#a65a40', vary_scale=20, bump=0.1, bump_scale=200)
M['marbleW'] = material('amberMarble', '#f5f1e8', 0.4, vary='#ebe5d9', vary_scale=18, sss=0.04)
M['recess'] = material('amberRecess', '#5e4530', 0.85)
M['paint'] = mosaic('ganeshPaint', ((3, '#d08a3c'), (2, '#3f7f62'), (2, '#b8473b'), (2, '#e3b85c'), (3, '#f1e4c3')), scale=420.0, mortar='#efe2c4', rough=0.6)
M['rockA'] = layered('amberRock', ['#b49b6c', '#aa9264', '#b9a173', '#a58d60'], scale=4.0, distortion=2.0, rough=0.9, bump=0.4, bump_scale=60)
M['scrub'] = material('amberScrub', '#8a9a55', 0.9, vary='#7d8d4a', vary_scale=4, bump=0.3, bump_scale=60)
M['bush'] = material('amberBush', '#5f7a3a', 0.85, vary='#6f8a45', vary_scale=14, bump=0.4, bump_scale=90)
M['lake'] = material('maotaLake', '#4a8a96', 0.06, vary='#55969f', vary_scale=4, bump=0.04, bump_scale=40, coat=0.8)
M['bed'] = material('kesarBed', '#5f9a3c', 0.85, vary='#6aa645', vary_scale=20, bump=0.3, bump_scale=200)
M['saffron'] = material('kesarFlowers', '#e8963a', 0.8, vary='#f0a84a', vary_scale=40)
M['court'] = masonry('amberCourt', '#e2d3b4', '#c4b392', scale=120, rough=0.8, vary='#d9c9a8')

S = 0.0145             # metres to the tile's units
YO = -6.0              # the plan's middle on the tile's
Z0 = G + 0.004
R_MAX = (PLINTH_R - 0.05) / S
LX, LY = -5.0, -88.0    # the lake's middle
PLAT = 29.0             # the palace's ground


def P(x, y, z):
    return Vector((x * S, (y + YO) * S, Z0 + z * S))


def blk(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0003):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def smooth(e0, e1, v):
    t = min(1.0, max(0.0, (v - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def ground(x, y):
    """The hills' height in metres at (x, y) in the plan: a bowl round the lake, levelled for the palace,
    falling away at the base's edge; below 0 under the lake."""
    d = math.hypot(max(0.0, abs(x - LX) - 40.0), y - LY)
    if d < 42.0:
        return -1.0
    h = 50.0 * (1.0 - math.exp(-(d - 42.0) / 58.0)) + 2.5 * math.sin(x / 9.0) * math.cos(y / 11.0) * smooth(42.0, 64.0, d)
    m = smooth(-72.0, -58.0, x) * (1.0 - smooth(58.0, 72.0, x)) * smooth(-40.0, -24.0, y) * (1.0 - smooth(52.0, 64.0, y))
    h = h * (1.0 - m) + min(h, PLAT) * m
    m = smooth(-74.0, -66.0, x) * (1.0 - smooth(56.0, 64.0, x)) * (1.0 - smooth(-36.0, -30.0, y))
    h = h * (1.0 - m) + min(h, 0.5) * m
    r = math.hypot(x, y + YO)
    return h * smooth(R_MAX - 1.0, R_MAX - 22.0, r)


BEFORE = set(bpy.data.objects)


def H(x, y):
    h = ground(x / S, y / S - YO)
    if h < 0:
        return -0.001
    return (Z0 - G) * (1.0 - sst(PLINTH_R - 0.12, PLINTH_R - 0.02, math.hypot(x, y))) + h * S     # at the turf's top by the rim


def pick(z, nz, x, y):
    if z < -0.0005:
        return 2                     # the lake (at -0.001; ground at G reads a hair below 0 in a face's centre)
    return 1 if nz < 0.72 else 0


# the hills, the lake and the base one piece (ground_tile): the lake's water and the hills' scrub wrap over the edge in their own colours
ground_tile(H, [M['scrub'], M['rockA'], M['lake']], pick, rings=300, segs=900)

WIN, DARK = [], []


def win(x, y, z, w, h, nrm, shape='round', kind='dark'):
    c = P(x, y, 0)
    (DARK if kind == 'dark' else WIN).append((c.x, c.y, Z0 + z * S, w * S, h * S, nrm, shape))


def chhatri(name, x, y, z, r, h, dome='marbleW', post='amberLight'):
    """A domed kiosk: eight posts, an eave, a dome and finial."""
    bm = bmesh.new()
    for j in range(8):
        a = 2 * math.pi * (j + 0.5) / 8
        c = P(x + r * 0.8 * math.cos(a), y + r * 0.8 * math.sin(a), z + h / 2)
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal((0.22 * r * S, 0.22 * r * S, h * S, 1)))
    finish(name + 'Posts', bm, M[post], smooth_sides=False)
    cylinder(name + 'Floor', M['amberShade'], r * S, 0.3 * S, P(x, y, z - 0.3), segs=16)
    cylinder(name + 'Eave', M['amberShade'], r * 1.18 * S, 0.35 * S, P(x, y, z + h), segs=16)
    lathe(name + 'Dome', M[dome], [(rr * S, zz * S) for rr, zz in ((r * 0.95, 0.0), (r, r * 0.35), (r * 0.7, r * 0.9), (r * 0.2, r * 1.25), (0.0, r * 1.35))], P(x, y, z + h + 0.35), segs=20, smooth=True)
    lathe(name + 'Finial', M['gold'], [(rr * S, zz * S) for rr, zz in ((0.12 * r, 0.0), (0.18 * r, 0.2 * r), (0.0, 0.7 * r))], P(x, y, z + h + 0.35 + r * 1.35), segs=8)


def crenels(name, xa, ya, xb, yb, z, mat='amber', step=2.2, size=1.0):
    """Merlons along a parapet's top from a to b."""
    n = max(1, int(math.hypot(xb - xa, yb - ya) / step))
    ang = math.atan2(yb - ya, xb - xa)
    bm = bmesh.new()
    for k in range(n):
        t = (k + 0.5) / n
        c = P(xa + (xb - xa) * t, ya + (yb - ya) * t, z + 0.6 * size)
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((1.1 * size * S, 0.7 * S, 1.3 * size * S, 1)))
    finish(name, bm, M[mat], smooth_sides=False)


def palace(name, x0, x1, y0, y1, z0, z1, mat='amber', rows=None, faces=((0, -1),), kiosks=True, parapet=True):
    """A palace block: plastered walls with rows of small arched windows on the faces asked for, a
    parapet with merlons, and chhatris at its front corners."""
    blk(name, M[mat], x0, x1, y0, y1, z0, z1)
    blk(name + 'Cornice', M['amberLight'], x0 - 0.35, x1 + 0.35, y0 - 0.35, y1 + 0.35, z1 - 0.5, z1 + 0.2, bevel=0)
    if parapet:
        crenels(name + 'Merlons', x0 + 0.3, y0 + 0.3, x1 - 0.3, y0 + 0.3, z1 + 0.2)
        crenels(name + 'MerlonsL', x0 + 0.3, y0 + 0.3, x0 + 0.3, y1 - 0.3, z1 + 0.2)
        crenels(name + 'MerlonsR', x1 - 0.3, y0 + 0.3, x1 - 0.3, y1 - 0.3, z1 + 0.2)
    rows = rows if rows is not None else [z for z in (z1 - 4.2, z1 - 8.4, z1 - 12.6) if z > z0 + 1.0]
    for nx, ny in faces:
        span = (x1 - x0) if ny else (y1 - y0)
        n = max(1, int(span / 3.2))
        for z in rows:
            for k in range(n):
                u = (k + 0.5) / n
                x, y = (x0 + (x1 - x0) * u, y0 if ny < 0 else y1) if ny else (x0 if nx < 0 else x1, y0 + (y1 - y0) * u)
                win(x + nx * 0.05, y + ny * 0.05, z, 1.1, 2.2, (nx, ny))
    if kiosks:
        for cx in (x0 + 2.0, x1 - 2.0):
            chhatri(name + f'Kiosk{cx:.0f}', cx, y0 + 2.0, z1 + 0.5, 1.7, 2.6)


def jharokha(name, x, y, z, nrm, w=3.2):
    """A balcony window standing out of a wall: its box on brackets, a dark jali and a small dome."""
    nx, ny = nrm
    c = (x + nx * 0.6, y + ny * 0.6)
    box(name, M['amberLight'], P(c[0], c[1], z + 1.3), ((w if ny else 1.2) * S, (1.2 if ny else w) * S, 2.6 * S), bevel=0.0002)
    box(name + 'Corbel', M['amberShade'], P(c[0], c[1], z - 0.3), ((w * 0.8 if ny else 1.0) * S, (1.0 if ny else w * 0.8) * S, 0.6 * S), bevel=0.0002)
    win(x + nx * 1.25, y + ny * 1.25, z + 0.3, w * 0.62, 1.9, nrm, shape='round')
    lathe(name + 'Dome', M['marbleW'], [(rr * S, zz * S) for rr, zz in ((w * 0.42, 0.0), (w * 0.4, 0.5), (w * 0.22, 1.1), (0.0, 1.5))], P(c[0], c[1], z + 2.6), segs=16, smooth=True)


# ------------------------------------------------------------------ the lakeside terrace, its wall and ghats
blk('lakeTerrace', M['court'], -64.0, 52.0, -46.0, -34.0, -1.2, 2.0, bevel=0)
blk('lakeWall', M['fortWall'], -64.6, 52.6, -46.6, -45.4, -1.2, 3.2, bevel=0)
crenels('lakeWallMerlons', -64.0, -46.0, 52.0, -46.0, 3.2, mat='fortWall')
for k, x in enumerate((-40.0, 8.0)):
    for j in range(4):
        blk(f'ghat{k}_{j}', M['court'], x - 6.0, x + 6.0, -50.0 + j * 1.0, -46.6, -1.2, 0.4 + j * 0.5 - 0.5, bevel=0)
for k, x in enumerate((-64.0, -22.0, 22.0, 52.0)):
    cylinder(f'lakeBastion{k}', M['fortWall'], 4.0 * S, 7.0 * S, P(x, -46.0, -1.2), segs=24, r2=3.6 * S)
    chhatri(f'lakeBastionKiosk{k}', x, -46.0, 5.8, 1.8, 2.6)

# ------------------------------------------------------------------ the palace's front: the tall walls over the terrace, tier on tier
palace('frontWallL', -60.0, -24.0, -34.0, -22.0, -1.0, 27.0, mat='amberShade', kiosks=False)
palace('frontWallC', -24.0, 12.0, -36.0, -22.0, -1.0, 31.0, kiosks=False)
palace('frontWallR', 12.0, 40.0, -34.0, -20.0, -1.0, 24.0, mat='amberShade', kiosks=False)
for k, x in enumerate((-50.0, -38.0, -16.0, -4.0, 4.0, 22.0, 32.0)):
    y = -36.0 if -24 <= x <= 12 else -34.0
    jharokha(f'frontJharokha{k}', x, y, 16.0 if -24 <= x <= 12 else 12.0, (0, -1))
for k, (x, y) in enumerate(((-60.0, -34.0), (40.0, -34.0))):
    cylinder(f'cornerTower{k}', M['amberShade'], 4.2 * S, 30.0 * S, P(x, y, -1.0), segs=24)
    crenels(f'cornerTowerMerlons{k}a', x - 3.6, y - 3.0, x + 3.6, y - 3.0, 29.0)
    chhatri(f'cornerTowerKiosk{k}', x, y, 29.5, 2.8, 3.2)

# ------------------------------------------------------------------ the palace level: the Diwan-i-Aam, the Ganesh Pol, the garden court, Man Singh's palace
blk('platform', M['fortWall'], -62.0, 44.0, -22.0, 50.0, -1.0, PLAT + 0.3, bevel=0)
blk('platformTop', M['court'], -61.5, 43.5, -21.5, 49.5, PLAT + 0.3, PLAT + 0.45, bevel=0)
# the Diwan-i-Aam: a raised plinth, a double row of red sandstone columns under a flat roof
DA = (-56.0, -28.0, -18.0, 2.0)
blk('diwanPlinth', M['amberLight'], DA[0], DA[1], DA[2], DA[3], PLAT, PLAT + 1.6)
bm = bmesh.new()
for i in range(8):
    for j in range(4):
        x = DA[0] + 1.5 + (DA[1] - DA[0] - 3.0) * i / 7
        y = DA[2] + 1.5 + (DA[3] - DA[2] - 3.0) * j / 3
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.55 * S, radius2=0.45 * S, depth=5.6 * S, matrix=Matrix.Translation(P(x, y, PLAT + 1.6 + 2.8)))
finish('diwanColumns', bm, M['redS'], smooth_sides=False)
blk('diwanRoof', M['amberLight'], DA[0] - 0.4, DA[1] + 0.4, DA[2] - 0.4, DA[3] + 0.4, PLAT + 7.2, PLAT + 8.2)
blk('diwanEave', M['redS'], DA[0] - 1.0, DA[1] + 1.0, DA[2] - 1.0, DA[3] + 1.0, PLAT + 7.0, PLAT + 7.4, bevel=0)
crenels('diwanParapet', DA[0], DA[2] - 0.2, DA[1], DA[2] - 0.2, PLAT + 8.2, mat='amberLight', size=0.7)
for x in (DA[0] + 1.5, DA[1] - 1.5):
    chhatri(f'diwanKiosk{x:.0f}', x, DA[2] + 1.5, PLAT + 8.6, 1.4, 2.2)
# the Ganesh Pol: the painted gate between its kiosks, over the court's south side
palace('ganeshWing', -20.0, 10.0, -20.0, -10.0, PLAT, PLAT + 10.0, kiosks=False)
blk('ganeshPol', M['amberLight'], -11.0, 1.0, -21.2, -12.0, PLAT, PLAT + 17.0)
blk('ganeshFace', M['paint'], -9.5, -0.5, -21.5, -21.0, PLAT + 1.0, PLAT + 14.5, bevel=0)
win(-5.0, -21.6, PLAT, 3.6, 6.0, (0, -1))
for k, x in enumerate((-8.0, -5.0, -2.0)):
    win(x, -21.6, PLAT + 9.0, 1.4, 2.4, (0, -1))
crenels('ganeshMerlons', -11.0, -21.0, 1.0, -21.0, PLAT + 17.0, mat='amberLight', size=0.8)
for k, x in enumerate((-9.0, -1.0)):
    chhatri(f'ganeshKiosk{k}', x, -18.5, PLAT + 17.3, 1.8, 2.6)
lathe('ganeshDome', M['marbleW'], [(r * S, z * S) for r, z in ((2.6, 0.0), (2.7, 1.0), (1.8, 2.6), (0.5, 3.6), (0.0, 3.9))], P(-5.0, -15.0, PLAT + 17.0), segs=24, smooth=True)
# the garden court (Jai Mandir and Sukh Niwas round it)
slab('charBagh', M['bed'], [(x * S, (y + YO) * S) for x, y in ((-18.0, -6.0), (8.0, -6.0), (8.0, 18.0), (-18.0, 18.0))], Z0 + (PLAT + 0.3) * S, Z0 + (PLAT + 0.6) * S, margin=0.02)
for k, (x0, x1, y0, y1) in enumerate(((-18.6, 8.6, 5.6, 6.4), (-5.4, -4.6, -6.6, 18.6))):
    blk(f'bagPath{k}', M['court'], x0, x1, y0, y1, PLAT + 0.3, PLAT + 0.7, bevel=0)
cylinder('bagFountain', M['marbleW'], 1.6 * S, 0.8 * S, P(-5.0, 6.0, PLAT + 0.3), segs=8)
palace('jaiMandir', -28.0, -20.0, -8.0, 24.0, PLAT, PLAT + 12.0, faces=((1, 0), (0, -1)), kiosks=False)
palace('sukhNiwas', 10.0, 18.0, -8.0, 24.0, PLAT, PLAT + 11.0, faces=((-1, 0), (0, -1)), kiosks=False)
chhatri('jaiKiosk', -24.0, -6.0, PLAT + 12.5, 2.0, 2.8)
chhatri('sukhKiosk', 14.0, -6.0, PLAT + 11.5, 2.0, 2.8)
# Man Singh's palace at the back: the highest blocks, the baradari on top, chhatris all round
palace('manSingh', -34.0, 26.0, 24.0, 46.0, PLAT, PLAT + 20.0, faces=((0, -1),))
palace('manSinghTop', -14.0, 8.0, 28.0, 42.0, PLAT + 20.0, PLAT + 26.0, mat='amberLight', faces=((0, -1),), kiosks=False)
for k, (x, y) in enumerate(((-30.0, 27.0), (22.0, 27.0), (-30.0, 43.0), (22.0, 43.0), (-10.0, 30.0), (4.0, 30.0))):
    chhatri(f'manSinghKiosk{k}', x, y, PLAT + (26.5 if k >= 4 else 20.5), 2.2 if k < 4 else 1.8, 3.0)
for k, x in enumerate((-24.0, -3.0, 16.0)):
    jharokha(f'manSinghJharokha{k}', x, 24.0, PLAT + 12.0, (0, -1))
# the zenana's blocks round the back corners
palace('zenanaL', -58.0, -34.0, 12.0, 48.0, PLAT, PLAT + 15.0, mat='amberShade', faces=((0, -1), (-1, 0)))
palace('zenanaR', 26.0, 42.0, 14.0, 46.0, PLAT, PLAT + 14.0, mat='amberShade', faces=((0, -1), (1, 0)))

# ------------------------------------------------------------------ the Jaleb Chowk's arcades and the Suraj Pol on the right, the ramp up from the shore
palace('jalebBack', 18.0, 42.0, -10.0, 12.0, PLAT, PLAT + 8.0, mat='amberShade', faces=((0, -1),), kiosks=False)
for k in range(7):
    win(20.0 + k * 3.3, -10.06, PLAT + 0.3, 2.2, 4.2, (0, -1))
blk('surajPol', M['amberLight'], 40.0, 50.0, -14.0, -4.0, PLAT - 1.0, PLAT + 12.0)
crenels('surajMerlons', 40.0, -14.0, 50.0, -14.0, PLAT + 12.0, mat='amberLight')
win(50.06, -9.0, PLAT + 0.3, 4.2, 7.0, (1, 0))
chhatri('surajKiosk', 45.0, -9.0, PLAT + 12.3, 2.2, 2.8)
RAMP = ((46.0, -44.0), (68.0, -38.0), (56.0, -27.0), (70.0, -18.0), (51.0, -9.0))
for k in range(len(RAMP) - 1):
    (xa, ya), (xb, yb) = RAMP[k], RAMP[k + 1]
    ang = math.atan2(yb - ya, xb - xa)
    ln = math.hypot(xb - xa, yb - ya)
    n = max(1, int(ln / 1.6))
    bm = bmesh.new()
    for j in range(n):
        t = (j + 0.5) / n
        x, y = xa + (xb - xa) * t, ya + (yb - ya) * t
        g = max(0.5, ground(x, y))
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, g)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((ln / n * 1.04 * S, 5.0 * S, 2.4 * S, 1)))
        for sv in (-1, 1):
            cp = P(x - math.sin(ang) * sv * 2.4, y + math.cos(ang) * sv * 2.4, g + 1.6)
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(cp) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((ln / n * 1.04 * S, 0.5 * S, 1.2 * S, 1)))
    finish(f'ramp{k}', bm, M['fortWall'], smooth_sides=False)
    g = max(0.5, ground(xb, yb))
    cylinder(f'rampTurn{k}', M['fortWall'], 3.0 * S, 4.4 * S, P(xb, yb, g - 2.0), segs=16)

# ------------------------------------------------------------------ the fort walls climbing the ridges, bastion to bastion
WALLS = (((-62.0, 46.0), (-74.0, 56.0), (-76.0, 68.0), (-60.0, 76.0), (-40.0, 78.0)),
         ((44.0, 44.0), (60.0, 52.0), (74.0, 42.0), (80.0, 24.0), (82.0, 6.0)),
         ((-30.0, 50.0), (-8.0, 60.0), (16.0, 64.0), (34.0, 74.0)))
for w, path in enumerate(WALLS):
    for k in range(len(path) - 1):
        (xa, ya), (xb, yb) = path[k], path[k + 1]
        n = max(1, int(math.hypot(xb - xa, yb - ya) / 3.0))
        ang = math.atan2(yb - ya, xb - xa)
        bm = bmesh.new()
        mer = bmesh.new()
        for j in range(n):
            t = (j + 0.5) / n
            x, y = xa + (xb - xa) * t, ya + (yb - ya) * t
            g = max(0.0, ground(x, y))
            c = P(x, y, g + 1.5)
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((math.hypot(xb - xa, yb - ya) / n * 1.04 * S, 3.0 * S, 9.0 * S, 1)))
            for sv in (-1, 1):
                if j % 1 == 0:
                    cm = P(x - math.sin(ang) * sv * 1.2, y + math.cos(ang) * sv * 1.2, g + 6.6)
                    bmesh.ops.create_cube(mer, size=1.0, matrix=Matrix.Translation(cm) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((1.2 * S, 0.6 * S, 1.2 * S, 1)))
        finish(f'wall{w}_{k}', bm, M['fortWall'], smooth_sides=False)
        finish(f'wallMerlons{w}_{k}', mer, M['fortWall'], smooth_sides=False)
    for k, (x, y) in enumerate(path[1:]):
        g = max(0.0, ground(x, y))
        cylinder(f'bastion{w}_{k}', M['fortWall'], 4.2 * S, 12.0 * S, P(x, y, g - 4.0), segs=20, r2=3.8 * S)
        if k % 2 == 0:
            chhatri(f'bastionKiosk{w}_{k}', x, y, g + 8.3, 2.0, 2.6)

# ------------------------------------------------------------------ the Kesar Kyari: the star-patterned garden on its island in the lake
KX, KY = -20.0, -66.0
blk('kesarIsland', M['amberLight'], KX - 15.0, KX + 15.0, KY - 12.0, KY + 12.0, -0.6, 1.6, bevel=0)
bm = bmesh.new()
fl = bmesh.new()
for i in range(3):
    for j in range(3):
        cx, cy = KX - 9.4 + 9.4 * i, KY - 7.4 + 7.4 * j
        for k in range(2):
            bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=3.3 * S, radius2=3.3 * S, depth=0.3 * S, matrix=Matrix.Translation(P(cx, cy, 1.75)) @ Matrix.Rotation(math.pi / 4 * k, 4, 'Z'))
        bmesh.ops.create_cone(fl, cap_ends=True, segments=8, radius1=1.2 * S, radius2=1.2 * S, depth=0.3 * S, matrix=Matrix.Translation(P(cx, cy, 1.95)))
finish('kesarBeds', bm, M['bed'], smooth_sides=False)
finish('kesarSaffron', fl, M['saffron'], smooth_sides=False)
for k, (x, y) in enumerate(((KX - 15.0, KY - 12.0), (KX + 15.0, KY - 12.0), (KX - 15.0, KY + 12.0), (KX + 15.0, KY + 12.0))):
    cylinder(f'kesarCorner{k}', M['amberShade'], 1.2 * S, 2.6 * S, P(x, y, -0.6), segs=12)

# ------------------------------------------------------------------ scrub on the hills
bm = bmesh.new()
for k in range(2600):
    x, y = rng.uniform(-R_MAX, R_MAX), rng.uniform(-R_MAX, R_MAX)
    if math.hypot(x, y + YO) > R_MAX - 5.0:
        continue
    if -66.0 < x < 56.0 and -48.0 < y < 52.0:
        continue
    g = ground(x, y)
    if g < 1.5:
        continue
    near = False
    for path in WALLS:
        for (xa, ya), (xb, yb) in zip(path, path[1:]):
            ax, ay = xb - xa, yb - ya
            t = max(0.0, min(1.0, ((x - xa) * ax + (y - ya) * ay) / (ax * ax + ay * ay)))
            if math.hypot(x - xa - ax * t, y - ya - ay * t) < 4.5:
                near = True
    if near or any(math.hypot(x - xb, y - yb) < 8.0 for (xb, yb) in RAMP) or abs(x - 58.0) < 16.0 and -46.0 < y < -6.0:
        continue
    if rng.random() < 0.55:
        continue
    r = rng.uniform(1.2, 2.4)
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=Matrix.Translation(P(x, y, g + r * 0.5)) @ Matrix.Diagonal((r * S, r * S, r * 0.8 * S, 1)))
finish('scrubBushes', bm, M['bush'], smooth_all=True)

# people on the terrace, in the Diwan-i-Aam and on the ramp
for k, (x, y, z, shirt) in enumerate(((-30.0, -40.0, 2.0, 'red'), (-12.0, -41.0, 2.0, 'blue'), (16.0, -39.5, 2.0, 'yellow'), (-44.0, -8.0, PLAT + 1.6, 'green'), (-38.0, -12.0, PLAT + 1.6, 'red'),
                                     (-2.0, 2.0, PLAT + 0.7, 'white'), (56.0, -41.0, 1.4, 'blue'))):
    c = P(x, y, z)
    person(f'p{k}', c.x, c.y, rng.random() * 6, shirt, z=c.z, scale=0.6)

windows('openings', M['recess'], DARK, depth=0.4 * S)

R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('amber-fort')
