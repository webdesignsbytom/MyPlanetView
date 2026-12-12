# Lahore Fort in the high-quality look (hq.py), laid out in metres (drawn nearer together): the Alamgiri
# Gate, its pointed arch in a tall red sandstone frame between two massive rounded bastions, each banded
# and niched and crowned by a white marble domed pavilion, the broad steps up to it; the brick walls
# running off with their rounded battlements and round bastions, and round the corner the Picture Wall,
# its face covered in panels of glazed tile in blue, yellow and green; the Hazuri Bagh's lawns and paths
# before the gate, the white marble Baradari in their middle; inside, on the fort's mound, the red
# colonnade of the Diwan-i-Aam, the Moti Masjid's three white domes, the Sheesh Mahal and the Naulakha
# pavilion with its curved roof; trees, and people.
# Run: blender -b --factory-startup -P lahore-fort.py -- lahore-fort-1024.png 1024 lahore-fort.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='grass')
rng = random.Random(1566)
M['lfPave'] = masonry('lfPave', '#d6c8ad', '#b8aa8e', scale=110.0, vary='#cdbfa3')
M['lfPath'] = masonry('lfPath', '#e3d7c0', '#c4b69b', scale=140.0, vary='#dbcfb6')
M['lfLawn'] = material('lfLawn', '#6aa443', 0.85, vary='#76b04e', vary_scale=12, bump=0.3, bump_scale=200)
M['lfInner'] = material('lfInner', '#77a94e', 0.85, vary='#6c9f45', vary_scale=12, bump=0.3, bump_scale=200)
M['lfRed'] = material('lfRed', '#b5553b', 0.85, vary='#a84c34', vary_scale=30, bump=0.1, bump_scale=200)
M['lfDeep'] = material('lfDeep', '#8c3d2a', 0.85, vary='#813726', vary_scale=30)
M['lfBrick'] = masonry('lfBrick', '#a06d55', '#c8b496', scale=260.0, vary='#93634c')
M['lfMarble'] = material('lfMarble', '#f4f1ea', 0.4, vary='#e9e4da', vary_scale=18, sss=0.04)
M['lfArch'] = material('lfArch', '#4e2519', 0.85)
TILES = [mosaic('lfTileBlue', [(5, '#1f5fb8'), (2, '#e3b232'), (1, '#f0e6cc'), (1, '#2f8a55')], scale=120.0, mortar='#8f5a44'),
         mosaic('lfTileGold', [(4, '#e3b232'), (3, '#1f5fb8'), (1, '#f0e6cc'), (1, '#b84a32')], scale=120.0, mortar='#8f5a44'),
         mosaic('lfTileGreen', [(4, '#2f8a55'), (3, '#1f5fb8'), (2, '#e3b232'), (1, '#f0e6cc')], scale=120.0, mortar='#8f5a44')]
bpy.data.objects['turf'].data.materials[0] = M['lfLawn']

S = 0.027               # metres to the tile's units
CX0, CY0 = -12.0, 0.0
RC = (PLINTH_R - 0.006) / S
FY = 4.0                # the front wall's outer face
WX = -50.0              # the west wall's outer face
WH = 15.0               # the walls' height
ZI = 4.0                # the ground inside, on the fort's mound
GY0, GY1, GX = -42.0, -12.0, 22.0   # the Hazuri Bagh
BY = -27.0              # the Baradari


def smoothstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def H0(x, y):
    return ZI * smoothstep(FY + 1.5, FY + 3.0, y) * smoothstep(WX + 1.5, WX + 3.0, x)


def H(x, y):
    return H0(x, y) * (1.0 - smoothstep(1.30, 1.49, rad(x, y) * S))


def ground(z, nz, x, y):
    x, y = x / S + CX0, y / S + CY0
    if y > FY + 1.0 and x > WX + 1.0:
        if 12.0 < y < 18.0 and -18.0 < x < 22.0:
            return 0
        return 2
    if GY0 < y < GY1 and abs(x) < GX:
        if abs(x) < 2.2 or abs(y - BY) < 2.2 or abs(x) > GX - 2.0 or y < GY0 + 2.0 or y > GY1 - 2.0:
            return 3
        if abs(x) < 10.5 and abs(y - BY) < 10.5:
            return 3
        return 1
    if y > -6.0:
        return 0
    if abs(x) < GX + 2.0 and y > GY0 - 2.0:
        return 3
    return 1


land = terrain('ground', lambda xs, ys: H(xs / S + CX0, ys / S + CY0) * S,
               [M['lfPave'], M['lfLawn'], M['lfInner'], M['lfPath']], ground, rings=180, segs=600)
BEFORE = set(bpy.data.objects)
RED, DEEP, BRICK, MARBLE, STONE, GOLD = (bmesh.new() for _ in range(6))
TILEBM = [[] for _ in TILES]
DARK, NICHE = [], []


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def opening(lst, x, y, z, w, h, nx, ny, shape='pointed'):
    q = P(x, y, z)
    lst.append((q.x, q.y, q.z, w * S, h * S, (nx, ny), shape))


def merlons(bm, xa, ya, xb, yb, z, step=2.4):
    """Battlements along a wall top: rounded-topped merlons."""
    n = max(1, int(math.hypot(xb - xa, yb - ya) / step))
    ang = math.atan2(yb - ya, xb - xa)
    for k in range(n):
        t = (k + 0.5) / n
        x, y = xa + (xb - xa) * t, ya + (yb - ya) * t
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(P(x, y, z + 0.6)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Diagonal((1.3 * S, 0.8 * S, 1.2 * S, 1)))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.65 * S, radius2=0.65 * S, depth=0.8 * S,
                              matrix=Matrix.Translation(P(x, y, z + 1.2)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X'))


def ring_merlons(bm, x, y, r, z, step=2.5):
    n = int(2 * math.pi * r / step)
    for j in range(n):
        a = 2 * math.pi * j / n
        c = P(x + r * math.cos(a), y + r * math.sin(a), z + 0.6)
        m = Matrix.Translation(c) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z')
        bmesh.ops.create_cube(bm, size=1.0, matrix=m @ Matrix.Diagonal((1.3 * S, 0.8 * S, 1.2 * S, 1)))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.65 * S, radius2=0.65 * S, depth=0.8 * S,
                              matrix=m @ Matrix.Translation((0, 0, 0.6 * S)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))


def chhatri(name, x, y, z, r, h, stone='lfMarble'):
    """A domed pavilion: eight posts, a deep eave, a ribbed dome and its gold finial."""
    for j in range(8):
        a = 2 * math.pi * (j + 0.5) / 8
        bar(f'{name}Post{j}', M[stone], P(x + r * 0.82 * math.cos(a), y + r * 0.82 * math.sin(a), z), P(x + r * 0.82 * math.cos(a), y + r * 0.82 * math.sin(a), z + h), 0.2 * r * S)
    lathe(f'{name}Floor', M[stone], [(r * 1.02 * S, 0.0), (r * 1.02 * S, 0.35 * S), (0.0, 0.35 * S)], P(x, y, z - 0.35), segs=8)
    lathe(f'{name}Eave', M[stone], [(r * 0.9 * S, 0.0), (r * 1.25 * S, 0.25 * S), (r * 1.25 * S, 0.4 * S), (r * 0.95 * S, 0.55 * S), (0.0, 0.55 * S)], P(x, y, z + h), segs=8)
    prof = [(r * 0.62 * S, 0.0), (r * 0.66 * S, r * 0.12 * S), (r * 0.82 * S, r * 0.42 * S), (r * 0.78 * S, r * 0.75 * S), (r * 0.5 * S, r * 1.05 * S),
            (r * 0.18 * S, r * 1.25 * S), (r * 0.08 * S, r * 1.32 * S), (0.0, r * 1.36 * S)]
    lathe(f'{name}Drum', M[stone], [(r * 0.66 * S, 0.0), (r * 0.66 * S, 0.5 * S), (0.0, 0.5 * S)], P(x, y, z + h + 0.5), segs=16)
    lathe(f'{name}Dome', M[stone], prof, P(x, y, z + h + 0.95), segs=32, smooth=True)
    lathe(f'{name}Finial', M['gold'], [(0.1 * r * S, 0.0), (0.16 * r * S, 0.15 * r * S), (0.08 * r * S, 0.3 * r * S), (0.12 * r * S, 0.42 * r * S), (0.0, 0.75 * r * S)],
          P(x, y, z + h + 0.95 + r * 1.3), segs=8)


def bastion(name, x, y, r, h, mat='lfBrick', bands=(), kiosk=0.0):
    cylinder(name, M[mat], r * S, h * S, P(x, y, -0.5), segs=48, r2=(r - 0.5) * S)
    lathe(name + 'Cornice', M[mat], [((r - 0.6) * S, 0.0), ((r - 0.1) * S, 0.5 * S), ((r - 0.1) * S, 0.9 * S), (0.0, 0.9 * S)], P(x, y, h - 1.3), segs=48)
    for zb in bands:
        rb = r - 0.5 * (zb + 0.5) / (h + 0.5) + 0.12
        lathe(name + f'Band{zb:.0f}', M['lfDeep'], [(rb * S, 0.0), (rb * S, 0.7 * S), (0.0, 0.7 * S)], P(x, y, zb), segs=48)
    ring_merlons(RED if mat == 'lfRed' else BRICK, x, y, r - 0.9, h - 0.4)
    if kiosk:
        chhatri(name + 'Kiosk', x, y, h - 0.3, kiosk, kiosk * 1.15)


def wall(xa, ya, xb, yb, h=WH, thick=4.0, inward=(0.0, 1.0)):
    nx, ny = inward
    pts = [(xa, ya), (xb, yb), (xb + nx * thick, yb + ny * thick), (xa + nx * thick, ya + ny * thick)]
    add_prism(BRICK, [BRICK.verts.new(P(x, y, -0.5)) for x, y in pts], [BRICK.verts.new(P(x, y, h)) for x, y in pts])
    merlons(BRICK, xa + nx * 0.5, ya + ny * 0.5, xb + nx * 0.5, yb + ny * 0.5, h)


# ------------------------------------------------------------------ the Alamgiri Gate
GZ = 3.0                # its floor, up the steps
for s in (-1, 1):
    bastion(f'gateBastion{s}', s * 10.0, -0.5, 7.5, 19.0, mat='lfRed', bands=(5.5, 11.5, 16.0), kiosk=3.2)
    for k in range(9):                                                   # niches round its front
        a = math.radians(-90.0 + s * (-60.0 + 20.0 * k))
        if s * math.cos(a) < -0.55:
            continue
        rr = 7.5 - 0.5 * 8.5 / 19.5
        for zc, hh in ((7.2, 3.0), (12.8, 2.4)):
            opening(NICHE, s * 10.0 + rr * math.cos(a), -0.5 + rr * math.sin(a), zc, 1.5, hh, math.cos(a), math.sin(a))
        opening(DARK, s * 10.0 + 7.35 * math.cos(a), -0.5 + 7.35 * math.sin(a), 2.0, 0.6, 1.0, math.cos(a), math.sin(a), 'rect')
box3(RED, -4.5, -3.0, 4.5, 10.0, -0.5, 16.0)
box3(DEEP, -4.0, -3.25, 4.0, -2.9, GZ - 0.2, 14.4)                          # the arch's frame
box3(RED, -4.6, -3.4, 4.6, -2.8, 14.4, 15.0)
opening(DARK, 0.0, -3.25, GZ, 5.2, 9.0, 0.0, -1.0)
for x in (-3.3, 3.3):
    opening(NICHE, x, -3.25, GZ + 9.6, 0.7, 2.6, 0.0, -1.0)
merlons(RED, -4.5, -2.6, 4.5, -2.6, 16.0, step=2.2)
for k in range(6):                                                       # the broad steps
    y0 = -3.0 - 1.15 * (k + 1)
    box3(STONE, -4.4, y0, 4.4, -3.0, -0.3, GZ - 0.5 * k)

# ------------------------------------------------------------------ the walls, the bastions, the Picture Wall
xr = CX0 + math.sqrt((RC - 3.0) ** 2 - (FY + 2.0 - CY0) ** 2)
wall(WX, FY, -16.0, FY)
wall(16.0, FY, xr, FY)
yb = CY0 + math.sqrt((RC - 3.0) ** 2 - (WX + 2.0 - CX0) ** 2)
wall(WX, yb, WX, FY, inward=(1.0, 0.0))
bastion('cornerBastion', WX + 1.0, FY + 1.0, 7.0, 17.0, bands=(6.0, 12.0), kiosk=2.6)
FB = (-34.0, 31.0)
for x in FB:
    bastion(f'frontBastion{x:.0f}', x, FY - 0.5, 5.2, 16.0, bands=(7.0,))
PWB = (20.0,)
for y in PWB:
    bastion(f'pictureBastion{y:.0f}', WX - 0.5, y, 5.0, 16.0, bands=(7.0,))
ROWS = ((3.4, 3.4, 'pointed', 2.2), (7.6, 2.6, 'rect', 2.4), (11.0, 1.6, 'rect', 2.9))
for j, x in enumerate([WX + 7.5 + 3.1 * k for k in range(12)]):           # the Picture Wall's tile panels, on the front
    if x > -18.2 or abs(x - FB[0]) < 6.4:
        continue
    q = P(x, FY, 0.0)
    for i, (zc, hh, shape, w) in enumerate(ROWS):
        TILEBM[(j + i) % 3].append((q.x, q.y, G + zc * S, w * S, hh * S, (0.0, -1.0), shape))
for j, y in enumerate([FY + 8.0 + 3.1 * k for k in range(20)]):          # and along the west side
    if y > yb - 2.0 or any(abs(y - b) < 6.4 for b in PWB):
        continue
    q = P(WX, y, 0.0)
    for i, (zc, hh, shape, w) in enumerate(ROWS):
        TILEBM[(j + i + 1) % 3].append((q.x, q.y, G + zc * S, w * S, hh * S, (-1.0, 0.0), shape))
for x in [20.0 + 3.0 * k for k in range(10)]:                             # slits in the front wall
    if abs(x - FB[1]) > 6.2 and x < xr - 2.0:
        opening(DARK, x, FY, 3.5, 0.45, 1.4, 0.0, -1.0, 'rect')

# ------------------------------------------------------------------ the Hazuri Bagh and its Baradari
box3(MARBLE, -8.5, BY - 8.5, 8.5, BY + 8.5, -0.3, 1.4)
for s in (-1, 1):
    box3(MARBLE, -2.0, BY + s * 8.5, 2.0, BY + s * 9.6, -0.3, 0.7)
    box3(MARBLE, min(s * 8.5, s * 9.6), BY - 2.0, max(s * 8.5, s * 9.6), BY + 2.0, -0.3, 0.7)
BH = 6.5
pts = []
for k in range(5):
    pts.append((-6.5 + 2.6 * k, BY - 6.5))
for k in range(5):
    pts.append((6.5, BY - 6.5 + 2.6 * k))
for k in range(5):
    pts.append((6.5 - 2.6 * k, BY + 6.5))
for k in range(5):
    pts.append((-6.5, BY + 6.5 - 2.6 * k))
pts.append(pts[0])
arcade_path('baradariArches', M['lfMarble'], [(P(x, y, 0).x, P(x, y, 0).y) for x, y in pts], 0.8 * S, G + 4.0 * S, 2.3 * S, 1.0 * S, pointed=0.5, inward=True,
            closed_center=(P(0.0, BY, 0).x, P(0.0, BY, 0).y))
for x, y in pts[:-1]:
    cx = x + (0.4 if x < -6.4 else -0.4 if x > 6.4 else 0.0)
    cy = y + (0.4 if y < BY - 6.4 else -0.4 if y > BY + 6.4 else 0.0)
    box3(MARBLE, cx - 0.45, cy - 0.45, cx + 0.45, cy + 0.45, 1.4, 4.1)
box3(MARBLE, -7.3, BY - 7.3, 7.3, BY + 7.3, BH - 0.2, BH + 0.15)
box3(MARBLE, -6.4, BY - 6.4, 6.4, BY + 6.4, BH, BH + 0.9)
for (xa, ya, xb, yb_) in ((-6.6, BY - 6.6, 6.6, BY - 6.6), (6.6, BY - 6.6, 6.6, BY + 6.6), (6.6, BY + 6.6, -6.6, BY + 6.6), (-6.6, BY + 6.6, -6.6, BY - 6.6)):
    n = 9
    for k in range(n):
        t = (k + 0.5) / n
        x, y = xa + (xb - xa) * t, ya + (yb_ - ya) * t
        box3(MARBLE, x - 0.25, y - 0.25, x + 0.25, y + 0.25, BH + 0.9, BH + 1.5)
for s1 in (-1, 1):
    for s2 in (-1, 1):
        chhatri(f'baradariKiosk{s1}{s2}', s1 * 6.2, BY + s2 * 6.2, BH + 0.95, 1.0, 1.4)
box3(STONE, -0.9, BY - 0.9, 0.9, BY + 0.9, 1.4, 1.7)

# ------------------------------------------------------------------ inside: the Diwan-i-Aam, the Moti Masjid, the Sheesh Mahal, the Naulakha
DX0, DX1, DY0, DY1 = -14.0, 18.0, 20.0, 30.0
box3(RED, DX0 - 1.0, DY0 - 1.0, DX1 + 1.0, DY1 + 1.0, ZI - 0.3, ZI + 1.5)
for k in range(4):
    box3(RED, -3.0, DY0 - 1.0 - 0.6 * (k + 1), 7.0, DY0 - 1.0, ZI - 0.3, ZI + 1.5 - 0.37 * (k + 1))
DZ = ZI + 1.5
NB = 10
for row, y in enumerate((DY0, DY0 + 4.0, DY0 + 8.0)):
    for k in range(NB + 1):
        x = DX0 + (DX1 - DX0) * k / NB
        box3(RED, x - 0.45, y - 0.45, x + 0.45, y + 0.45, DZ, DZ + 5.6)
    arcade_path(f'diwanArcade{row}', M['lfRed'], [(P(DX0 + (DX1 - DX0) * k / NB, y, 0).x, P(DX0 + (DX1 - DX0) * k / NB, y, 0).y) for k in range(NB + 1)],
                0.8 * S, G + (DZ + 5.5) * S, 2.5 * S, 1.45 * S, pointed=0.5, normal_side=-1)
box3(RED, DX0 - 0.4, DY1 - 0.6, DX1 + 0.4, DY1 + 0.4, DZ, DZ + 8.0)
for x in (DX0, DX1):
    for y in (DY0 + 2.0, DY0 + 6.0, DY0 + 10.0):
        box3(RED, x - 0.45, y - 0.45, x + 0.45, y + 0.45, DZ, DZ + 5.6)
box3(RED, DX0 - 0.6, DY0 - 0.6, DX1 + 0.6, DY1 + 0.6, DZ + 8.0, DZ + 8.5)
box3(DEEP, DX0 - 1.4, DY0 - 1.4, DX1 + 1.4, DY1 + 1.4, DZ + 7.7, DZ + 8.05)
merlons(RED, DX0 - 0.4, DY0 - 0.4, DX1 + 0.4, DY0 - 0.4, DZ + 8.5, step=2.0)
merlons(RED, DX0 - 0.4, DY0 - 0.4, DX0 - 0.4, DY1 + 0.4, DZ + 8.5, step=2.0)
merlons(RED, DX1 + 0.4, DY0 - 0.4, DX1 + 0.4, DY1 + 0.4, DZ + 8.5, step=2.0)
box3(MARBLE, -0.5, DY1 - 1.6, 4.5, DY1 - 0.6, DZ + 2.5, DZ + 5.5)                # the jharokha
opening(DARK, 2.0, DY1 - 1.6, DZ + 2.9, 2.4, 2.2, 0.0, -1.0, 'round')
MX0, MX1, MY0, MY1 = -2.0, 14.0, 37.0, 43.0                               # the Moti Masjid
box3(MARBLE, MX0 - 2.0, MY0 - 6.0, MX1 + 2.0, MY1 + 0.5, ZI - 0.3, ZI + 1.0)
box3(MARBLE, MX0, MY0, MX1, MY1, ZI + 1.0, ZI + 8.0)
box3(MARBLE, MX0 - 0.3, MY0 - 0.6, MX1 + 0.3, MY1 + 0.3, ZI + 7.6, ZI + 8.2)
for k in range(5):
    x = MX0 + 1.8 + (MX1 - MX0 - 3.6) * k / 4
    opening(DARK, x, MY0, ZI + 1.0, 2.2 if k != 2 else 3.0, 4.6 if k != 2 else 5.6, 0.0, -1.0)
for x, r in ((MX0 + 4.0, 2.4), ((MX0 + MX1) / 2, 3.2), (MX1 - 4.0, 2.4)):
    cy = (MY0 + MY1) / 2 + 0.6
    lathe(f'motiDrum{x:.0f}', M['lfMarble'], [(r * 0.8 * S, 0.0), (r * 0.8 * S, 1.0 * S), (0.0, 1.0 * S)], P(x, cy, ZI + 8.0), segs=24)
    lathe(f'motiDome{x:.0f}', M['lfMarble'], [(r * 0.8 * S, 0.0), (r * 0.95 * S, r * 0.35 * S), (r * 1.0 * S, r * 0.7 * S), (r * 0.78 * S, r * 1.15 * S),
                                               (r * 0.35 * S, r * 1.5 * S), (r * 0.08 * S, r * 1.68 * S), (0.0, r * 1.72 * S)], P(x, cy, ZI + 9.0), segs=40, smooth=True)
    lathe(f'motiFinial{x:.0f}', M['gold'], [(0.18 * r * S, 0.0), (0.22 * r * S, 0.2 * r * S), (0.0, 0.8 * r * S)], P(x, cy, ZI + 9.0 + r * 1.68), segs=8)
for x in (MX0 - 0.3, MX1 + 0.3):
    chhatri(f'motiKiosk{x:.0f}', x, MY0 - 0.3, ZI + 8.2, 0.9, 1.4)
SX0, SX1, SY0, SY1 = -40.0, -26.0, 35.0, 42.0                             # the Sheesh Mahal
box3(MARBLE, SX0, SY0 - 4.0, SX1, SY1, ZI - 0.3, ZI + 1.0)
box3(MARBLE, SX0, SY0, SX1, SY1, ZI + 1.0, ZI + 6.5)
box3(MARBLE, SX0 - 0.4, SY0 - 0.6, SX1 + 0.4, SY1 + 0.4, ZI + 6.3, ZI + 6.8)
for k in range(7):
    x = SX0 + 1.4 + (SX1 - SX0 - 2.8) * k / 6
    opening(DARK, x, SY0, ZI + 1.0, 1.5, 3.4, 0.0, -1.0, 'round')
for x in (SX0 + 0.5, SX1 - 0.5):
    chhatri(f'sheeshKiosk{x:.0f}', x, SY0 + 0.5, ZI + 6.8, 1.0, 1.5)
NX0, NX1, NY0, NY1 = -20.0, -12.0, 37.0, 42.0                               # the Naulakha
box3(MARBLE, NX0 - 1.0, NY0 - 1.0, NX1 + 1.0, NY1 + 1.0, ZI - 0.3, ZI + 1.0)
box3(MARBLE, NX0, NY0, NX1, NY1, ZI + 1.0, ZI + 4.6)
for k in range(3):
    opening(DARK, NX0 + 1.6 + 2.4 * k, NY0, ZI + 1.0, 1.4, 2.6, 0.0, -1.0, 'round')
prof = []
for k in range(17):                                                       # its curved (bangla) roof
    t = k / 16
    yy = NY0 - 0.8 + (NY1 - NY0 + 1.6) * t
    prof.append((yy, ZI + 4.4 + 2.2 * math.sin(math.pi * t) ** 0.8))
prof += [(NY1 + 0.8, ZI + 4.2), (NY0 - 0.8, ZI + 4.2)]
add_prism(MARBLE, [MARBLE.verts.new(P(NX0 - 0.9, y, z)) for y, z in prof], [MARBLE.verts.new(P(NX1 + 0.9, y, z)) for y, z in prof])
for x in (NX0 - 0.6, (NX0 + NX1) / 2, NX1 + 0.6):
    lathe(f'naulakhaFinial{x:.0f}', M['gold'], [(0.18 * S, 0.0), (0.25 * S, 0.3 * S), (0.0, 1.1 * S)], P(x, (NY0 + NY1) / 2, ZI + 6.5), segs=8)

# ------------------------------------------------------------------ trees and people
LEAF = []
TRUNKS = bmesh.new()
TREES = [(s * 15.5, y) for s in (-1, 1) for y in (-18.0, -34.0)] + \
        [(-30.0, 12.0), (-24.0, 22.0), (-38.0, 26.0), (28.0, 12.0), (30.0, 22.0), (22.0, 34.0), (-44.0, 16.0),
         (-36.0, -30.0), (-44.0, -20.0), (-28.0, -40.0), (-24.0, -22.0), (32.0, -24.0), (30.0, -12.0), (26.0, -38.0)]
for x, y in TREES:
    if rad(x, y) > RC - 6.0:
        continue
    z0 = H0(x, y)
    h = rng.uniform(4.5, 6.0)
    q0, q1 = P(x, y, z0 - 0.2), P(x, y, z0 + h * 0.6)
    bmesh.ops.create_cone(TRUNKS, cap_ends=True, segments=7, radius1=0.35 * S, radius2=0.25 * S, depth=q1.z - q0.z, matrix=Matrix.Translation((q0.x, q0.y, (q0.z + q1.z) / 2)))
    for j in range(5):
        LEAF.append((P(x + rng.uniform(-1.4, 1.4), y + rng.uniform(-1.4, 1.4), z0 + h + rng.uniform(-0.6, 1.0)).to_tuple(), rng.uniform(1.8, 2.5) * S, 0.85))
blob_cloud('trees', M['leaf'], LEAF, subdivisions=2)
finish('trunks', TRUNKS, M['trunk'], smooth_sides=False)
SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(rng.uniform(-1.8, 1.8), rng.uniform(GY0 + 1.0, BY - 9.5)) for _ in range(4)] + \
        [(rng.uniform(-1.8, 1.8), rng.uniform(BY + 9.5, -8.0)) for _ in range(5)] + \
        [(rng.uniform(-GX + 1.0, GX - 1.0), rng.uniform(GY1 - 1.8, GY1 - 0.4)) for _ in range(8)] + \
        [(rng.uniform(-GX + 1.0, GX - 1.0), rng.uniform(-10.0, -6.0)) for _ in range(8)] + \
        [(rng.uniform(-46.0, -20.0), rng.uniform(-5.0, -1.0)) for _ in range(8)] + \
        [(rng.uniform(-16.0, 20.0), rng.uniform(15.0, 21.0)) for _ in range(8)] + \
        [(rng.uniform(-8.0, 8.0), rng.uniform(BY - 8.0, BY + 8.0)) for _ in range(5)]
for k, (x, y) in enumerate(SPOTS):
    if rad(x, y) > RC - 4.0 or (abs(x) < 5.0 and -11.0 < y < -3.0):
        continue
    z = H0(x, y)
    if abs(x) < 8.5 and abs(y - BY) < 8.5:
        z = 1.4
    q = P(x, y, z)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'white')), scale=SC, z=q.z)

for bm, name, mat in ((RED, 'red', 'lfRed'), (DEEP, 'deep', 'lfDeep'), (BRICK, 'brick', 'lfBrick'), (MARBLE, 'marble', 'lfMarble'), (STONE, 'steps', 'lfPave'), (GOLD, 'gilding', 'gold')):
    finish(name, bm, M[mat], smooth_sides=False)
windows('openings', M['shadow'], DARK, depth=0.3 * S)
windows('niches', M['lfDeep'], NICHE, depth=0.3 * S)
for k, specs in enumerate(TILEBM):
    windows(f'tiles{k}', TILES[k], specs, depth=0.35 * S)

R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('lahore-fort')
