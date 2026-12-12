# The Old City of Sanaa in the high-quality look (hq.py), laid out in metres with Bab al-Yaman to the
# south: the city's tower houses of five to eight storeys, their lower floors of dark basalt and the
# upper of brown brick, every storey marked by a white band of gypsum, the windows framed in white,
# each with its qamariya of coloured glass in an arch above, the parapets with their white stepped
# merlons and horned corners, a mafraj or two on the rooftops; Bab al-Yaman, the great gate with its
# arch, white trim and crenellations, in the mud-brick walls with their round bastions; the square
# behind the gate with its market awnings; a mosque with its whitewashed domes and its minaret of
# patterned brick; a walled garden or two with their trees; people.
# Run: blender -b --factory-startup -P sanaa.py -- sanaa-1024.png 1024 sanaa.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='sand')
rng = random.Random(1986)
S = 0.02
TURN = math.radians(-15.0)
R_EDGE = PLINTH_R - 0.04

M['ground'] = material('sanaaEarth', '#b99b74', 0.9, vary='#ab8c66', vary_scale=5, bump=0.2, bump_scale=300)
M['street'] = masonry('sanaaStreet', '#a99278', '#857059', scale=1.0 / (1.2 * S), rough=0.88, vary='#9d876d')
BRICK = [cavity(ashlar(f'sanaaBrick{k}', c, m, v, 0.5, 0.25, S, rough=0.85), 0.02, 0.5) for k, (c, m, v) in enumerate((
    ('#94643f', '#7a5134', '#8a5c3a'), ('#b4865c', '#97704c', '#a97c54'), ('#7e5236', '#66422b', '#744b31'), ('#c29a6e', '#a5825c', '#b78f64'),
    ('#a2724a', '#87603e', '#986a44'), ('#8a5a3a', '#704a2f', '#805435')))]
M['basalt'] = cavity(ashlar('sanaaBasalt', '#6a5f56', '#4a423c', '#62574e', 0.9, 0.45, S, rough=0.9), 0.02, 0.45)
M['gypsum'] = material('sanaaGypsum', '#f6f2e8', 0.55, vary='#ebe5d8', vary_scale=20, bump=0.05, bump_scale=200)
M['qamariya'] = mosaic('qamariya', [(1, '#d8433a'), (1, '#3f7bc6'), (1, '#f2c03c'), (1, '#4fa05a'), (1, '#e07a2e')], scale=1.0 / (0.25 * S), mortar='#f6f2e8', rough=0.25)
M['wall'] = cavity(ashlar('sanaaWall', '#a87e57', '#8a6545', '#9d7450', 1.0, 0.45, S, rough=0.9), 0.03, 0.45)
M['awning'] = material('sanaaAwning', '#c8553d', 0.8, vary='#d6c08a', vary_scale=3)
M['garden'] = material('sanaaGarden', '#6ea640', 0.85, vary='#5f9636', vary_scale=7, bump=0.2, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['ground']


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cube(bm, x, y, z, sx, sy, sz, rot=0.0):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


BEFORE = set(bpy.data.objects)
WHITE = bmesh.new()             # every band, frame and merlon of gypsum
MUD = bmesh.new()               # the walls' merlons
WIN, QAM, DARK, DOORS = [], [], [], []
STOREY = 3.3

# ------------------------------------------------------------------ the city walls and Bab al-Yaman
WR = 60.0                       # the walls' radius
GA = -math.pi / 2               # the gate's angle: due south
GX, GY = WR * math.cos(GA), WR * math.sin(GA)
SPAN = math.radians(52.0)
NSEG = 14
WALL = []
for i in range(NSEG + 1):
    a = GA - SPAN + 2 * SPAN * i / NSEG
    WALL.append((WR * math.cos(a), WR * math.sin(a)))
for i in range(NSEG):
    (x0, y0), (x1, y1) = WALL[i], WALL[i + 1]
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    if math.hypot(xm - GX, ym - GY) < 9.0:
        continue
    L = math.hypot(x1 - x0, y1 - y0) + 0.6
    ang = math.atan2(y1 - y0, x1 - x0)
    c = P(xm, ym, 4.5)
    box_m(f'wall{i}', M['wall'], Matrix.Translation(c) @ Matrix.Rotation(ang, 4, 'Z'), (L * S, 4.0 * S, 9.0 * S))
    box_m(f'wallFoot{i}', M['basalt'], Matrix.Translation(P(xm, ym, 1.0)) @ Matrix.Rotation(ang, 4, 'Z'), ((L + 0.1) * S, 4.8 * S, 2.0 * S))
    for k in range(int(L / 2.2)):
        t = (k + 0.5) / int(L / 2.2) - 0.5
        mx, my = xm + math.cos(ang) * L * t - math.sin(ang) * 1.6, ym + math.sin(ang) * L * t + math.cos(ang) * 1.6
        cube(MUD, mx, my, 9.6, 1.2, 0.8, 1.2, rot=ang)
        cube(MUD, mx, my, 10.4, 0.55, 0.5, 0.5, rot=ang)
for i in range(0, NSEG + 1, 3):                                   # round bastions
    x, y = WALL[i]
    if math.hypot(x - GX, y - GY) < 12.0:
        continue
    cylinder(f'bastion{i}', M['wall'], 5.0 * S, 11.0 * S, P(x * 1.01, y * 1.01, -0.1), segs=28, r2=4.4 * S)
    cylinder(f'bastionFoot{i}', M['basalt'], 5.3 * S, 2.2 * S, P(x * 1.01, y * 1.01, -0.1), segs=28)
    for k in range(10):
        a = 2 * math.pi * k / 10
        cube(MUD, x * 1.01 + 3.7 * math.cos(a), y * 1.01 + 3.7 * math.sin(a), 11.5, 0.7, 1.2, 1.1, rot=a)
# the gate: its tower, the great arch, white trim and crenellations
gx0, gx1, gy0, gy1, gh = -9.0, 9.0, GY - 5.0, GY + 5.0, 15.5
block('gateBase', M['basalt'], gx0 - 0.3, gx1 + 0.3, gy0 - 0.3, gy1 + 0.3, -0.1, 3.0)
bm = bmesh.new()
arc = [(3.4 * math.cos(math.pi - math.pi * k / 16), 6.4 + 3.4 * math.sin(math.pi - math.pi * k / 16)) for k in range(1, 16)]
outline = [(-9.0, 0.0), (-3.4, 0.0)] + arc + [(3.4, 0.0), (9.0, 0.0), (9.0, gh), (-9.0, gh)]
add_prism(bm, [bm.verts.new(P(x, gy0, z)) for x, z in outline], [bm.verts.new(P(x, gy1, z)) for x, z in outline])
finish('gate', bm, M['wall'], smooth_sides=False)
block('gatePassageBack', M['shadow'], -3.4, 3.4, gy0 + 3.0, gy0 + 3.3, 0.0, 9.6)
DOORS.append((*P(0.0, gy0 + 2.9, 0).xy, G, 4.4 * S, 8.0 * S, (0, -1), 'round'))
for k in range(17):                                               # the white arch round the opening and the bands
    a = math.pi * k / 16
    cube(WHITE, 3.9 * math.cos(a), gy0 - 0.12, 6.4 + 3.9 * math.sin(a), 0.7, 0.3, 0.7, rot=0.0)
for z in (3.0, 11.2, gh - 0.4):
    cube(WHITE, 0.0, gy0 - 0.1, z, 18.4, 0.3, 0.4)
for x in (-6.4, 6.4):
    WIN.append((*P(x, gy0 - 0.05, 0).xy, G + 12.0 * S, 1.3 * S, 1.6 * S, (0, -1), 'rect'))
    QAM.append((*P(x, gy0 - 0.05, 0).xy, G + 13.9 * S, 1.3 * S, 0.65 * S, (0, -1), 'round'))
for k in range(9):                                                # the gate's merlons, white-tipped
    x = gx0 + 1.0 + k * 2.0
    for y in (gy0 + 0.4, gy1 - 0.4):
        cube(MUD, x, y, gh + 0.7, 1.2, 0.8, 1.4)
        cube(WHITE, x, y, gh + 1.6, 0.6, 0.6, 0.5)
block('gateRoofRoom', M['wall'], -4.0, 4.0, gy0 + 3.0, gy1 - 1.0, gh, gh + 3.6)
block('gateRoofRoomCap', M['gypsum'], -4.3, 4.3, gy0 + 2.7, gy1 - 0.7, gh + 3.6, gh + 4.0)
for x in (-2.0, 2.0):
    WIN.append((*P(x, gy0 + 2.96, 0).xy, G + (gh + 0.9) * S, 1.0 * S, 1.4 * S, (0, -1), 'rect'))
# the road out through the gate
slab('gateRoad', M['street'], [(x * S, y * S) for x, y in ((-6.0, GY - 5.2), (6.0, GY - 5.2), (9.0, -130.0), (-9.0, -130.0))], G - 0.001, G + 0.15 * S, margin=0.05)

# ------------------------------------------------------------------ the square behind the gate, the mosque and its minaret, the gardens
SQ = (-15.0, 15.0, GY + 6.0, GY + 22.0)
slab('square', M['street'], [(x * S, y * S) for x, y in ((SQ[0], SQ[2]), (SQ[1], SQ[2]), (SQ[1], SQ[3]), (SQ[0], SQ[3]))], G - 0.001, G + 0.15 * S, margin=0.05)
AW = bmesh.new()
POST = bmesh.new()
for k, (x, y) in enumerate(((-11.0, GY + 10.0), (-5.0, GY + 12.5), (5.5, GY + 12.0), (11.0, GY + 9.5), (-10.5, GY + 18.0), (10.5, GY + 18.5))):
    v = [AW.verts.new(P(x + dx, y + dy, 2.6 if dy < 0 else 3.2)) for dx, dy in ((-1.8, -1.4), (1.8, -1.4), (1.8, 1.4), (-1.8, 1.4))]
    AW.faces.new(v)
    for dx in (-1.6, 1.6):
        for dy in (-1.2, 1.2):
            cube(POST, x + dx, y + dy, 1.45 if dy < 0 else 1.6, 0.15, 0.15, 2.9 if dy < 0 else 3.2)
    cube(POST, x, y + 0.6, 0.5, 3.0, 1.2, 1.0)
bmesh.ops.solidify(AW, geom=AW.faces[:], thickness=0.12 * S)
finish('awnings', AW, M['awning'], smooth_sides=False)
finish('stallPosts', POST, M['wood'], smooth_sides=False)

MX0, MX1, MY0, MY1 = -40.0, -20.0, -4.0, 14.0                     # the mosque
block('mosque', BRICK[1], MX0, MX1, MY0, MY1, 0.0, 9.0)
block('mosqueBase', M['basalt'], MX0 - 0.2, MX1 + 0.2, MY0 - 0.2, MY1 + 0.2, 0.0, 2.2)
cube(WHITE, (MX0 + MX1) / 2, (MY0 + MY1) / 2, 9.0, MX1 - MX0 + 0.5, MY1 - MY0 + 0.5, 0.6)
for i in range(5):
    x = MX0 + 2.4 + i * 4.8
    WIN.append((*P(x, MY0 - 0.05, 0).xy, G + 4.0 * S, 1.4 * S, 2.2 * S, (0, -1), 'rect'))
    QAM.append((*P(x, MY0 - 0.05, 0).xy, G + 6.6 * S, 1.4 * S, 0.7 * S, (0, -1), 'round'))
for i in range(4):
    y = MY0 + 2.5 + i * 5.0
    WIN.append((*P(MX0 - 0.05, y, 0).xy, G + 4.0 * S, 1.4 * S, 2.2 * S, (-1, 0), 'rect'))
    QAM.append((*P(MX0 - 0.05, y, 0).xy, G + 6.6 * S, 1.4 * S, 0.7 * S, (-1, 0), 'round'))
DOORS.append((*P((MX0 + MX1) / 2, MY0 - 0.05, 0).xy, G, 2.2 * S, 3.6 * S, (0, -1), 'round'))
mcx, mcy = (MX0 + MX1) / 2, (MY0 + MY1) / 2 + 2.0
cylinder('mosqueDrum', M['gypsum'], 6.4 * S, 2.0 * S, P(mcx, mcy, 9.3), segs=32)
lathe('mosqueDome', M['gypsum'], [(r * S, z * S) for r, z in ((6.6, 0.0), (6.4, 1.6), (5.4, 4.0), (3.6, 5.9), (1.6, 7.0), (0.0, 7.3))], P(mcx, mcy, 11.3), segs=48, smooth=True)
lathe('mosqueFinial', M['gold'], [(0.0, 0.0), (0.35 * S, 0.3 * S), (0.4 * S, 0.8 * S), (0.0, 1.4 * S), (0.08 * S, 2.6 * S), (0.0, 2.8 * S)], P(mcx, mcy, 18.5), segs=12, smooth=True)
for k, (x, y) in enumerate(((MX0 + 3.2, MY0 + 3.2), (MX1 - 3.2, MY0 + 3.2), (MX0 + 3.2, MY1 - 3.2), (MX1 - 3.2, MY1 - 3.2))):
    lathe(f'smallDome{k}', M['gypsum'], [(r * S, z * S) for r, z in ((2.4, 0.0), (2.3, 0.7), (1.8, 1.7), (1.0, 2.4), (0.0, 2.6))], P(x, y, 9.3), segs=24, smooth=True)
# the minaret of patterned brick with its white balcony and little dome
NX, NY = -15.0, -2.0
block('minaretBase', BRICK[0], NX - 2.8, NX + 2.8, NY - 2.8, NY + 2.8, 0.0, 12.0)
for z in (4.0, 8.0, 12.0):
    cube(WHITE, NX, NY, z, 6.0, 6.0, 0.4)
lathe('minaretShaft', BRICK[3], [(2.3 * S, 0.0), (2.2 * S, 22.0 * S), (2.0 * S, 24.0 * S)], P(NX, NY, 12.0), segs=8)
for z in (16.0, 20.0, 24.0, 28.0, 32.0):
    lathe(f'minaretBand{z:.0f}', M['gypsum'], [(2.32 * S, 0.0), (2.32 * S, 0.5 * S), (0.0, 0.5 * S)], P(NX, NY, z), segs=8)
for z in (14.5, 18.5, 22.5, 26.5, 30.5):
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        p = P(NX + 2.24 * math.cos(a), NY + 2.24 * math.sin(a), 0)
        if math.cos(a - math.radians(250)) > 0.2:
            DARK.append((p.x, p.y, G + z * S, 0.45 * S, 1.2 * S, (math.cos(a), math.sin(a)), 'round'))
lathe('minaretBalcony', M['gypsum'], [(2.0 * S, 0.0), (3.0 * S, 0.9 * S), (3.0 * S, 1.6 * S), (1.6 * S, 1.6 * S)], P(NX, NY, 36.0), segs=8)
lathe('minaretUpper', M['gypsum'], [(1.6 * S, 0.0), (1.6 * S, 4.0 * S), (1.9 * S, 4.4 * S), (0.0, 4.4 * S)], P(NX, NY, 37.6), segs=8)
lathe('minaretDome', M['gypsum'], [(r * S, z * S) for r, z in ((1.7, 0.0), (1.6, 0.6), (1.1, 1.6), (0.0, 2.2))], P(NX, NY, 42.0), segs=16, smooth=True)
lathe('minaretFinial', M['gold'], [(0.0, 0.0), (0.25 * S, 0.3 * S), (0.3 * S, 0.7 * S), (0.0, 1.1 * S), (0.06 * S, 2.0 * S), (0.0, 2.2 * S)], P(NX, NY, 44.1), segs=12, smooth=True)
for i in range(8):
    a = 2 * math.pi * (i + 0.5) / 8
    p = P(NX + 1.62 * math.cos(a), NY + 1.62 * math.sin(a), 0)
    DARK.append((p.x, p.y, G + 38.2 * S, 0.6 * S, 2.0 * S, (math.cos(a), math.sin(a)), 'round'))

GARDENS = [(20.0, 38.0, -14.0, 0.0), (26.0, 40.0, 26.0, 38.0)]
TREES = []
for k, (x0, x1, y0, y1) in enumerate(GARDENS):
    slab(f'garden{k}', M['garden'], [(x * S, y * S) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], G - 0.001, G + 0.3 * S, margin=0.06)
    for (ax, ay), (bx, by) in zip(((x0, y0), (x1, y0), (x1, y1), (x0, y1)), ((x1, y0), (x1, y1), (x0, y1), (x0, y0))):
        L = math.hypot(bx - ax, by - ay)
        block(f'gardenWall{k}{ax:.0f}{ay:.0f}', M['wall'], min(ax, bx) - 0.4, max(ax, bx) + 0.4, min(ay, by) - 0.4, max(ay, by) + 0.4, 0.0, 2.6)
    for q in range(int((x1 - x0) * (y1 - y0) / 60)):
        TREES.append((rng.uniform(x0 + 2.5, x1 - 2.5), rng.uniform(y0 + 2.5, y1 - 2.5)))
for q, (x, y) in enumerate(TREES):
    c = P(x, y, 0.3)
    tree(f'gardenTree{q}', c.x, c.y, h=rng.uniform(6.0, 8.0) * S, r=rng.uniform(2.4, 3.2) * S, mat='leaf' if q % 2 else 'leafDark', z=c.z)

# ------------------------------------------------------------------ the tower houses
TAKEN = [(gx0 - 2.0, gx1 + 2.0, GY - 8.0, GY + 7.0), SQ, (MX0 - 1.5, MX1 + 1.5, MY0 - 1.5, MY1 + 1.5), (NX - 4.0, NX + 4.0, NY - 4.0, NY + 4.0)] + \
        [(x0 - 1.0, x1 + 1.0, y0 - 1.0, y1 + 1.0) for x0, x1, y0, y1 in GARDENS]


def inside_walls(x, y):
    a = math.atan2(y, x)
    if abs(((a - GA + math.pi) % (2 * math.pi)) - math.pi) < SPAN + 0.05:
        return math.hypot(x, y) < WR - 5.0
    return math.hypot(x, y) * S < R_EDGE - 0.02


def faces_windows(x0, x1, y0, y1, z0, n, k, door=True, big=False):
    """The windows of storeys from z0 on the south, west and east faces (the ones the camera can see)."""
    for face, (nx, ny) in (('s', (0, -1)), ('w', (-1, 0)), ('e', (1, 0))):
        length = (x1 - x0) if ny else (y1 - y0)
        m = max(1, int(length / rng.uniform(2.6, 3.6)))
        for f in range(n):
            z = z0 + f * STOREY + 0.7
            for i in range(m):
                u = (x0 if ny else y0) + length * (i + 0.5) / m + rng.uniform(-0.3, 0.3)
                xx = u if ny else (x0 - 0.06 if nx < 0 else x1 + 0.06)
                yy = y0 - 0.06 if ny else u
                p = P(xx, yy, 0)
                if z0 == 0.0 and f == 0:
                    if door and i == m // 2 and face == 's':
                        DOORS.append((p.x, p.y, G, 1.3 * S, 2.4 * S, (nx, ny), 'rect'))
                    elif rng.random() < 0.4:
                        DARK.append((p.x, p.y, G + 1.6 * S, 0.5 * S, 0.7 * S, (nx, ny), 'rect'))
                    continue
                if z0 == 0.0 and f == 1 and n > 5:
                    if rng.random() < 0.7:
                        DARK.append((p.x, p.y, G + (z + 0.6) * S, 0.6 * S, 0.9 * S, (nx, ny), 'rect'))
                    continue
                if rng.random() < 0.12:
                    continue
                w = 1.0 if not big else 1.5
                hh = 1.3 + (0.3 if f >= n - 2 else 0.0)
                WIN.append((p.x, p.y, G + z * S, w * S, hh * S, (nx, ny), 'rect'))
                QAM.append((p.x, p.y, G + (z + hh + 0.22) * S, w * S, w * 0.5 * S, (nx, ny), 'round'))


def parapet(x0, x1, y0, y1, h):
    for (ax, ay), (bx, by) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        L = math.hypot(bx - ax, by - ay)
        q = max(2, int(L / 1.6))
        for i in range(q + 1):
            t = i / q
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            tall = i in (0, q)
            cube(WHITE, x, y, h + (0.75 if tall else 0.35), 0.45, 0.45, 1.5 if tall else 0.7)


def tower_house(k, x0, x1, y0, y1, n):
    """A tower house of n storeys: a basalt foot, brick above, white bands, framed windows with their qamariyas, the parapet's merlons;
    some with their top storeys set back, a frieze of white panels, or a mafraj on the roof."""
    h = n * STOREY + 0.6
    brick = BRICK[rng.randrange(len(BRICK))]
    base = STOREY * (2 if n > 5 else 1)
    block(f'houseFoot{k}', M['basalt'], x0, x1, y0, y1, -0.1, base)
    setback = n >= 6 and rng.random() < 0.35
    hb = (n - 2) * STOREY + 0.3 if setback else h
    block(f'house{k}', brick, x0 + 0.05, x1 - 0.05, y0 + 0.05, y1 - 0.05, base, hb)
    for f in range(2, (n - 1 if setback else n) + 1):
        z = f * STOREY - 0.2 if (f < n and not (setback and f == n - 2)) else hb - 0.25
        cube(WHITE, (x0 + x1) / 2, (y0 + y1) / 2, z, x1 - x0 + 0.24, y1 - y0 + 0.24, 0.32)
    if rng.random() < 0.45:                                     # a frieze of white panels under the top band
        zf = hb - 1.1
        for (nx, ny) in ((0, -1), (-1, 0)):
            length = (x1 - x0) if ny else (y1 - y0)
            for i in range(int(length / 0.9)):
                u = (x0 if ny else y0) + 0.45 + i * 0.9
                cube(WHITE, u if ny else x0 - 0.05, y0 - 0.05 if ny else u, zf, 0.5 if ny else 0.1, 0.1 if ny else 0.5, 0.5)
    faces_windows(x0, x1, y0, y1, 0.0, n - 2 if setback else n, k)
    if setback:
        sx0, sx1, sy0, sy1 = x0 + 1.4, x1 - 1.2, y0 + 1.6, y1 - 1.0
        block(f'houseTop{k}', brick, sx0, sx1, sy0, sy1, hb, h)
        cube(WHITE, (sx0 + sx1) / 2, (sy0 + sy1) / 2, h - 0.25, sx1 - sx0 + 0.24, sy1 - sy0 + 0.24, 0.32)
        cube(WHITE, (sx0 + sx1) / 2, (sy0 + sy1) / 2, hb + STOREY - 0.2, sx1 - sx0 + 0.24, sy1 - sy0 + 0.24, 0.32)
        faces_windows(sx0, sx1, sy0, sy1, hb, 2, k, door=False)
        parapet(x0, x1, y0, y1, hb)
        parapet(sx0, sx1, sy0, sy1, h)
    else:
        parapet(x0, x1, y0, y1, h)
        if n >= 5 and rng.random() < 0.4:                       # a mafraj on the roof, its windows wide
            mx0, mx1 = x0 + 1.0, x0 + (x1 - x0) * 0.6
            my0, my1 = y0 + 1.0, y0 + (y1 - y0) * 0.6
            block(f'mafraj{k}', brick, mx0, mx1, my0, my1, h, h + 3.0)
            cube(WHITE, (mx0 + mx1) / 2, (my0 + my1) / 2, h + 3.05, mx1 - mx0 + 0.3, my1 - my0 + 0.3, 0.3)
            p = P((mx0 + mx1) / 2, my0 - 0.06, 0)
            WIN.append((p.x, p.y, G + (h + 0.5) * S, 1.6 * S, 1.3 * S, (0, -1), 'rect'))
            QAM.append((p.x, p.y, G + (h + 2.05) * S, 1.6 * S, 0.8 * S, (0, -1), 'round'))


HOUSES = []
k = 0
for t in range(4000):
    cx, cy = rng.uniform(-75.0, 75.0), rng.uniform(-75.0, 75.0)
    w, d = rng.uniform(7.5, 12.5), rng.uniform(7.0, 11.5)
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    if not all(inside_walls(x, y) for x in (x0, x1) for y in (y0, y1)):
        continue
    if any(not (x1 < a or x0 > b or y1 < c or y0 > e) for a, b, c, e in TAKEN):
        continue
    if any(not (x1 + 2.4 < a or x0 - 2.4 > b or y1 + 2.4 < c or y0 - 2.4 > e) for a, b, c, e in HOUSES):
        continue
    HOUSES.append((x0, x1, y0, y1))
for x0, x1, y0, y1 in sorted(HOUSES, key=lambda h: (h[2], h[0])):
    cy = (y0 + y1) / 2
    n = max(4, min(9, int(round(4.6 + (cy + 70.0) / 140.0 * 3.6 + rng.uniform(-1.3, 1.3)))))
    tower_house(k, x0, x1, y0, y1, n)
    k += 1
print('HOUSES', k)

finish('gypsum', WHITE, M['gypsum'], smooth_sides=False)
finish('mudMerlons', MUD, M['wall'], smooth_sides=False)
glazed('windows', WIN, M['gypsum'], depth=0.25 * S)
glazed('qamariyas', QAM, M['gypsum'], glass=M['qamariya'], depth=0.25 * S, bars=False)
glazed('doors', DOORS, M['gypsum'], glass=M['door'], depth=0.3 * S, bars=False)
windows('openings', M['shadow'], DARK, depth=0.2 * S)

# ------------------------------------------------------------------ people at the gate, in the square and the lanes
for k, (x, y) in enumerate(((-2.0, GY - 7.0), (2.0, GY - 10.0), (-3.0, GY - 4.0), (-8.0, GY + 15.0), (8.0, GY + 16.0), (2.0, GY + 19.0),
                            (-13.0, GY + 8.0), (-3.0, GY + 9.0), (13.0, GY + 14.0))):
    c = P(x, y, 0.15)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=c.z, scale=0.55)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('sanaa')
