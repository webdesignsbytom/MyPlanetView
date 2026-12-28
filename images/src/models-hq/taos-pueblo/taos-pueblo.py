# Taos Pueblo in the high-quality look (hq.py), laid out in metres and seen from the south across the
# plaza: the North House (Hlauuma), the thousand-year-old adobe village of rooms piled on rooms, up to
# five storeys stepping back in terraces, its walls hand-plastered in earth with rounded edges, the ends
# of the roof beams (vigas) poking from the walls, small doors in turquoise and blue, chimneys, and the
# wooden ladders leaning from terrace to terrace; the beehive ovens (hornos) in the plaza; the Rio Pueblo
# running through it, with its log footbridges and cottonwoods; the South House across the creek; the
# chapel of San Geronimo with its two little towers and white trim behind its walled yard; and Taos
# Mountain rising behind, with pines on its slopes; people in the plaza.
# Run: blender -b --factory-startup -P taos-pueblo.py -- taos-pueblo-1024.png 1024 taos-pueblo.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='paving')
rng = random.Random(1350)
S = 0.031
TURN = math.radians(-16.0)
R_EDGE = PLINTH_R - 0.05
ST = 2.7                       # a storey

M['adobe'] = cavity(material('taosAdobe', '#b88a5d', 0.95, vary='#a87b50', vary_scale=5, bump=0.35, bump_scale=160), 0.03, 0.4)
M['adobeLight'] = cavity(material('taosAdobeLight', '#c49a6b', 0.95, vary='#b48a5d', vary_scale=5, bump=0.35, bump_scale=160), 0.03, 0.4)
M['ground'] = material('taosGround', '#c9b089', 0.95, vary='#bda27a', vary_scale=7, bump=0.2, bump_scale=400)
M['slope'] = material('taosSlope', '#8d9566', 0.92, vary='#7f8a5c', vary_scale=9, bump=0.3, bump_scale=200)
M['viga'] = material('viga', '#6b4e35', 0.8, vary='#5c4230', vary_scale=40, bump=0.2, bump_scale=500)
M['ladder'] = material('ladderPole', '#a08765', 0.85, vary='#8f7757', vary_scale=40)
M['turq'] = material('taosTurquoise', '#2fa6a2', 0.55)
M['blueDoor'] = material('taosBlue', '#3e70b4', 0.55)
M['chapelWhite'] = cavity(material('chapelWhite', '#f2eee4', 0.7, vary='#e2ddd2', vary_scale=20), 0.015, 0.5)
M['creek'] = material('rioPueblo', '#4f8ea6', 0.1, vary='#5a9db4', vary_scale=4, bump=0.05, bump_scale=40, coat=0.6)
M['cotton'] = material('cottonwood', '#7aa23e', 0.8, vary='#8ab04a', vary_scale=14, bump=0.4, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['ground']


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def cube(bm, x, y, z, sx, sy, sz):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z)) @ Matrix.Diagonal((sx * S, sy * S, sz * S, 1)))


def member(bm, p0, p1, t):
    p0, p1 = P(*p0), P(*p1)
    d = p1 - p0
    if d.length < 1e-6:
        return
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((p0 + p1) / 2) @ rot @ Matrix.Diagonal((t * S, t * S, d.length, 1)))


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ Taos Mountain rising behind, eased down to the base's edge
MY0 = 22.0
FLANK = (95.0, 120.0)          # the bearings (as laid out) over which the hill's west flank, seen side-on, comes down inside the rim


def H(x, y, foot_in=True):
    """The mountain's height, brought down to the turf's top inside the rim (foot_in; 28 Dec 2026, the
    user's report: its west flank showed cut off at the edge): behind, out of sight, over a short foot,
    the crest left where it was; on the west flank over a wide one, well inside the rim. Without foot_in,
    the hill as first laid out (where the pines were placed)."""
    mx, my = x / S, y / S
    end, foot = PLINTH_R * 0.985, 0.16
    if foot_in:
        w = smooth((math.degrees(math.atan2(y, x)) - FLANK[0]) / (FLANK[1] - FLANK[0]))
        end, foot = PLINTH_R - 0.05 - 0.03 * w, 0.13 + 0.27 * w
    rim = smooth((end - math.hypot(x, y)) / foot)
    rise = smooth((my - MY0) / 18.0)
    h = 15.0 * rise * (0.8 + 0.2 * math.sin(mx / 17.0 + 0.6)) + 1.6 * math.sin(mx / 5.0 + my / 7.0) * rise
    return max(0.0, h) * S * rim


def pick(z, nz, x, y):
    return 0 if z < 0.15 * S else 1


# its edge stops on the turf's flat top, short of the rounded edge, so no ring shows round the rim
terrain('mountain', H, [M['ground'], M['slope']], pick, rings=220, segs=640, r_max=PLINTH_R - 0.013)
FIRS = []
for k in range(220):
    x, y = rng.uniform(-66.0, 66.0), rng.uniform(MY0 + 4.0, 66.0)
    if math.hypot(x, y) * S > PLINTH_R - 0.12:
        continue
    if H(x * S, y * S, foot_in=False) < 3.0 * S:      # the pines keep the places they were given on the hill
        continue
    if any(math.hypot(x - a, y - b) < 4.2 for a, b, _ in FIRS):
        continue
    FIRS.append((x, y, H(x * S, y * S)))
for k, (x, y, h0) in enumerate(FIRS):
    h, r = rng.uniform(6.0, 8.5) * S, rng.uniform(1.8, 2.4) * S
    if h0 >= 1.5 * S:                                   # none left standing at the flank's foot
        fir(f'fir{k}', x * S, y * S, h=h, r=r, z=G + h0 - 0.4 * S)

# ------------------------------------------------------------------ the Rio Pueblo through the plaza, its footbridges and cottonwoods
# the creek and its banks a hair over the plaza, so where they run off the edge the rim meets the sand's with no step
def creek_y(x):
    return -23.0 + 2.0 * math.sin(x / 15.0 + 0.5) + 0.8 * math.sin(x / 6.0)


xs = [-70.0 + 2.0 * k for k in range(71)]
slab('creek', M['creek'], [(x * S, (creek_y(x) - 2.0) * S) for x in xs] + [(x * S, (creek_y(x) + 2.0) * S) for x in reversed(xs)], G - 0.002, G + 0.0006, margin=0.005)
slab('creekBankA', M['slope'], [(x * S, (creek_y(x) - 3.2) * S) for x in xs] + [(x * S, (creek_y(x) - 1.9) * S) for x in reversed(xs)], G - 0.002, G + 0.0011, margin=0.005)
slab('creekBankB', M['slope'], [(x * S, (creek_y(x) + 1.9) * S) for x in xs] + [(x * S, (creek_y(x) + 3.2) * S) for x in reversed(xs)], G - 0.002, G + 0.0011, margin=0.005)
LOG = bmesh.new()
for bx in (-6.0, 18.0):                                   # log footbridges
    y = creek_y(bx)
    for dx in (-0.45, 0.0, 0.45):
        member(LOG, (bx + dx, y - 3.6, 0.35), (bx + dx, y + 3.6, 0.35), 0.45)
finish('footbridges', LOG, M['viga'], smooth_sides=False)
CT = []
for k, (x, y) in enumerate(((-24.0, -27.0), (34.0, -18.0), (24.0, -28.0), (36.0, -6.0), (-28.0, -34.0))):
    if math.hypot(x, y) * S > R_EDGE - 0.1:
        continue
    r = rng.uniform(3.2, 4.4)
    c = P(x, y, 0)
    cylinder(f'cottonwoodTrunk{k}', M['trunk'], 0.4 * S, 6.0 * S, (c.x, c.y, G), segs=8, r2=0.28 * S)
    CT.append(((c.x, c.y, G + (6.0 + r * 0.6) * S), r * S, 0.85))
    CT.append(((c.x + r * 0.5 * S, c.y + r * 0.2 * S, G + (5.4 + r * 0.4) * S), r * 0.7 * S, 0.85))
blob_cloud('cottonwoods', M['cotton'], CT)

# ------------------------------------------------------------------ the pueblos: rooms piled on rooms, terraced, with vigas, doors, ladders and chimneys
VIGA, LAD, CHIM, DOORS = bmesh.new(), bmesh.new(), bmesh.new(), {'turq': [], 'blueDoor': [], 'shadow': []}


def pueblo(name, x0, y0, nx, ny, cell, storeys):
    """Rooms on a grid of cells (nx across, ny deep, from the front-left corner x0, y0); storeys(i, j)
    gives each cell's height in storeys. Equal neighbours in a row are built as one block."""
    hts = [[storeys(i, j) for i in range(nx)] for j in range(ny)]
    tops = {}
    for j in range(ny):
        i = 0
        while i < nx:
            n = hts[j][i]
            k = i
            while k + 1 < nx and hts[j][k + 1] == n:
                k += 1
            if n > 0:
                xa, xb = x0 + i * cell + rng.uniform(-0.15, 0.15), x0 + (k + 1) * cell + rng.uniform(-0.15, 0.15)
                ya, yb = y0 + j * cell + rng.uniform(-0.2, 0.0), y0 + (j + 1) * cell
                top = n * ST + rng.uniform(-0.25, 0.25)
                mat = M['adobe'] if (i + j + n) % 3 else M['adobeLight']
                block(f'{name}{j}_{i}', mat, xa, xb, ya, yb, -0.2, top, bevel=0.32 * S)
                for q in range(i, k + 1):
                    tops[(q, j)] = top
            i = k + 1
    for j in range(ny):
        for i in range(nx):
            n = hts[j][i]
            if n == 0:
                continue
            top = tops[(i, j)]
            front = hts[j - 1][i] if j > 0 else 0
            ftop = tops.get((i, j - 1), 0.0) if j > 0 else 0.0
            xm = x0 + (i + 0.5) * cell
            yf = y0 + j * cell - 0.2
            if n > front:                                 # its front wall shows: vigas under its roof, a door or window on each floor
                for v in range(int(cell / 0.95)):
                    xv = x0 + i * cell + 0.5 + v * 0.95
                    member(VIGA, (xv, yf + 0.4, top - 0.45), (xv, yf - 0.65, top - 0.5), 0.26)
                for f in range(front, n):
                    z = f * ST + (0.05 if f == 0 else 0.15)
                    kind = rng.random()
                    c = P(xm + rng.uniform(-0.6, 0.6), yf - 0.02, 0)
                    if kind < 0.45:
                        DOORS[('turq', 'blueDoor', 'shadow')[rng.randrange(3)]].append((c.x, c.y, G + z * S, 0.9 * S, 1.75 * S, (0, -1), 'rect'))
                    elif kind < 0.85:
                        DOORS['shadow' if rng.random() < 0.6 else 'turq'].append((c.x, c.y, G + (z + 0.9) * S, 0.7 * S, 0.7 * S, (0, -1), 'rect'))
                if rng.random() < 0.35 and n - front >= 1:      # a ladder up from the terrace or ground in front
                    lx = xm + rng.uniform(-1.0, 1.0)
                    base_y = yf - 1.4
                    for side in (-0.32, 0.32):
                        member(LAD, (lx + side, base_y, ftop if j > 0 else 0.0), (lx + side, yf - 0.15, top + 1.6), 0.13)
                    span = top + 1.6 - (ftop if j > 0 else 0.0)
                    for r_ in range(int(span / 0.45)):
                        t = (r_ + 0.5) / int(span / 0.45)
                        yy = base_y + (yf - 0.15 - base_y) * t
                        zz = (ftop if j > 0 else 0.0) + span * t
                        if zz < top - 0.1:
                            member(LAD, (lx - 0.32, yy, zz), (lx + 0.32, yy, zz), 0.08)
            left = hts[j][i - 1] if i > 0 else 0
            if n > left and i > 0 and rng.random() < 0.5:   # a small window on a stepped side
                c = P(x0 + i * cell - 0.02, y0 + (j + 0.5) * cell, 0)
                DOORS['shadow'].append((c.x, c.y, G + (left * ST + 1.0) * S, 0.6 * S, 0.6 * S, (-1, 0), 'rect'))
            back = hts[j + 1][i] if j + 1 < ny else 0
            if n > back and rng.random() < 0.45:          # a chimney on the roof
                cube(CHIM, xm + rng.uniform(-1.0, 1.0), y0 + (j + 0.6) * cell, top + 0.6, 0.8, 0.8, 1.3)
    return hts


def north(i, j):
    d = abs(i - 6.3)
    n = 5.4 - 0.45 * d - 0.95 * (4 - j) + rng.uniform(-0.35, 0.35)
    return max(1, min(5, int(round(n))))


pueblo('northHouse', -26.0, -2.0, 13, 5, 4.0, north)


def south(i, j):
    d = abs(i - 2.5)
    n = 3.3 - 0.45 * d - 0.9 * (2 - j) + rng.uniform(-0.3, 0.3)
    return max(1, min(3, int(round(n))))


pueblo('southHouse', -12.0, -44.0, 6, 3, 4.0, south)
finish('vigas', VIGA, M['viga'], smooth_sides=False)
finish('ladders', LAD, M['ladder'], smooth_sides=False)
finish('chimneys', CHIM, M['adobe'], smooth_sides=False, bevel=0.2 * S)
for k, specs in DOORS.items():
    if specs:
        glazed(f'doors_{k}', specs, M['viga'], glass=M[k], depth=0.15 * S, bars=False)

# ------------------------------------------------------------------ the hornos, beehive ovens, in the plaza
for k, (x, y) in enumerate(((-16.0, -9.0), (-12.5, -11.5), (9.0, -8.5), (21.0, -12.0), (-3.0, -15.0))):
    lathe(f'horno{k}', M['adobeLight'], [(r * S, z * S) for r, z in ((1.25, 0.0), (1.25, 0.5), (1.1, 1.1), (0.7, 1.6), (0.0, 1.85))], P(x, y, 0.0), segs=20, smooth=True)
    c = P(x, y - 1.22, 0)
    glazed(f'hornoMouth{k}', [(c.x, c.y, G + 0.35 * S, 0.6 * S, 0.6 * S, (0, -1), 'round')], M['adobe'], glass=M['shadow'], depth=0.1 * S, bars=False)

# ------------------------------------------------------------------ the chapel of San Geronimo, its two little towers and its walled yard
CX0, CX1, CY0, CY1 = -40.5, -30.5, -20.0, -2.0
block('chapelNave', M['adobe'], CX0, CX1, CY0, CY1, -0.2, 8.5, bevel=0.3 * S)
block('chapelParapet', M['adobe'], CX0 + 0.2, CX1 - 0.2, CY0, CY0 + 0.6, 8.5, 10.4, bevel=0.2 * S)
for sx, tx in ((-1, CX0 + 1.8), (1, CX1 - 1.8)):
    block(f'chapelTower{sx}', M['adobe'], tx - 1.8, tx + 1.8, CY0 - 0.6, CY0 + 3.0, -0.2, 11.0, bevel=0.3 * S)
    block(f'chapelBelfry{sx}', M['chapelWhite'], tx - 1.4, tx + 1.4, CY0 - 0.4, CY0 + 2.6, 11.0, 13.0)
    c = P(tx, CY0 - 0.42, 0)
    glazed(f'chapelBellOpening{sx}', [(c.x, c.y, G + 11.3 * S, 1.2 * S, 1.4 * S, (0, -1), 'round')], M['chapelWhite'], glass=M['shadow'], depth=0.2 * S, bars=False)
    block(f'chapelTowerCap{sx}', M['chapelWhite'], tx - 1.6, tx + 1.6, CY0 - 0.6, CY0 + 2.8, 13.0, 13.4)
    CROSS = bmesh.new()
    cube(CROSS, tx, CY0 + 1.0, 14.4, 0.18, 0.18, 2.0)
    cube(CROSS, tx, CY0 + 1.0, 14.9, 1.1, 0.18, 0.18)
    finish(f'chapelCross{sx}', CROSS, M['chapelWhite'], smooth_sides=False)
c = P((CX0 + CX1) / 2, CY0 - 0.03, 0)
glazed('chapelDoor', [(c.x, c.y, G, 2.4 * S, 3.8 * S, (0, -1), 'round')], M['chapelWhite'], glass=M['viga'], depth=0.25 * S, bars=False)
glazed('chapelWindow', [(c.x, c.y, G + 6.2 * S, 1.2 * S, 1.4 * S, (0, -1), 'rect')], M['chapelWhite'], glass=M['shadow'], depth=0.2 * S, bars=False)
block('chapelBalcony', M['chapelWhite'], (CX0 + CX1) / 2 - 2.4, (CX0 + CX1) / 2 + 2.4, CY0 - 1.4, CY0, 4.8, 5.1)
BALC = bmesh.new()
for i in range(13):
    cube(BALC, (CX0 + CX1) / 2 - 2.3 + 4.6 * i / 12, CY0 - 1.35, 5.55, 0.1, 0.1, 0.8)
cube(BALC, (CX0 + CX1) / 2, CY0 - 1.35, 6.0, 4.8, 0.14, 0.14)
finish('chapelBalconyRail', BALC, M['chapelWhite'], smooth_sides=False)
for i in range(3):
    c = P(CX0 - 0.02, CY0 + 6.0 + 5.0 * i, 0)
    glazed(f'chapelSideWindow{i}', [(c.x, c.y, G + 4.6 * S, 0.9 * S, 1.6 * S, (-1, 0), 'rect')], M['chapelWhite'], glass=M['shadow'], depth=0.2 * S, bars=False)
# ------------------------------------------------------------------ people in the plaza
for k in range(16):
    x, y = rng.uniform(-24.0, 26.0), rng.uniform(-17.0, -5.0)
    c = P(x, y, 0.0)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=c.z, scale=0.48)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('taos-pueblo')
