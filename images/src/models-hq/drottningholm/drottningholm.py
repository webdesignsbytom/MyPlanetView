# Drottningholm Palace in the high-quality look (hq.py), laid out in metres: the Swedish royal palace
# on Lovön, its long ochre front with white trim, three storeys of tall windows, the dark metal roofs
# with their chimneys, the copper-green bell roofs and lanterns of the central stair pavilion and the
# end pavilions, and the lower wings beyond; in front the baroque garden: the gravel terrace, the two
# embroidered parterres of clipped box with their yew cones, the fountain on the main axis (without
# its bronze statues), the water parterre, and the avenues of clipped limes either side; behind the
# palace the quay on Lake Mälaren; visitors on the paths. Simplified: the courtyards are left out.
# Run: blender -b --factory-startup -P drottningholm.py -- drottningholm-1024.png 1024 drottningholm.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1662)
S = 0.0165              # metres to the tile's units
CY0 = 0.0               # the plan's middle
RC = (PLINTH_R - 0.04) / S
SQ = math.sqrt(2)
SHORE = 40.0            # the lake begins here

M['dhWall'] = cavity(material('dhWall', '#dbb365', 0.85, vary='#cfa659', vary_scale=10, bump=0.12, bump_scale=200), 0.02, 0.55)
M['dhTrim'] = cavity(material('dhTrim', '#f0e9da', 0.75, vary='#e3dbca', vary_scale=12), 0.02, 0.6)
M['dhBase'] = material('dhBase', '#a29d93', 0.85, vary='#918c82', vary_scale=20, bump=0.2, bump_scale=200)
M['dhRoof'] = banded(material('dhRoof', '#41454c', 0.55, vary='#383c42', vary_scale=10), 'X', 1.0 / (0.7 * S), strength=0.18)
M['dhCopper'] = cavity(banded(material('dhCopper', '#5fa088', 0.55, vary='#6fb097', vary_scale=12), 'Z', 1.0 / (0.6 * S), strength=0.2), 0.02, 0.5)
M['dhGlass'] = material('dhGlass', '#4c5d6e', 0.25, vary='#5a6b7c', vary_scale=8)
M['dhGravel'] = material('dhGravel', '#e3d6bb', 0.9, vary='#d3c4a6', vary_scale=50, bump=0.3, bump_scale=700)
M['dhBox'] = material('dhBox', '#2f6b35', 0.85, vary='#285d2e', vary_scale=30, bump=0.5, bump_scale=300)
M['dhLime'] = material('dhLime', '#4d8f3d', 0.85, vary='#427f34', vary_scale=14, bump=0.4, bump_scale=120)
M['dhJet'] = material('dhJet', '#eef6fa', 0.3, vary='#d7e9f1', vary_scale=20)
M['dhWood'] = material('dhWood', '#7a5a3e', 0.8, vary='#6a4c33', vary_scale=30)


def P(x, y, z):
    return Vector((x * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x, y - CY0)


def blk(bm, x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    c = P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal(((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S, 1)))


def one(name, mat, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    blk(bm, x0, x1, y0, y1, z0, z1)
    return finish(name, bm, mat, smooth_sides=False)


def poly(pts):
    return [(x * S, (y - CY0) * S) for x, y in pts]


def bell(name, mat, cx, cy, z0, hx, hy, profile):
    """A square (or oblong) roof of revolution: profile of (fraction of the half-sizes, height in metres)."""
    return lathe(name, mat, [(f * SQ, h) for f, h in profile], (0.0, 0.0, 0.0), segs=4,
                 matrix=Matrix.Translation(P(cx, cy, z0)) @ Matrix.Diagonal((hx * S, hy * S, S, 1)) @ Matrix.Rotation(math.pi / 4, 4, 'Z'))


BELL = [(1.0, 0.0), (0.97, 1.4), (0.86, 3.0), (0.66, 4.3), (0.4, 5.1), (0.2, 5.35), (0.0, 5.4)]

WIN = []          # (x, y, z0, w, h, normal) in metres


def glaze(name):
    frames, panes, bars = [], [], []
    for x, y, z0, w, h, (nx, ny) in WIN:
        q = P(x, y, z0)
        frames.append((q.x, q.y, q.z - 0.25 * S, (w + 0.5) * S, (h + 0.45) * S, (nx, ny), 'rect'))
        panes.append((q.x, q.y, q.z, w * S, h * S, (nx, ny), 'rect'))
        bars.append((q.x, q.y, q.z, 0.12 * S, h * S, (nx, ny), 'rect'))
        for t in (0.36, 0.68):
            bars.append((q.x, q.y, q.z + h * t * S, w * S, 0.1 * S, (nx, ny), 'rect'))
    windows(name + 'Frames', M['dhTrim'], frames, depth=0.36 * S)
    windows(name + 'Panes', M['dhGlass'], panes, depth=0.26 * S)
    windows(name + 'Bars', M['dhTrim'], bars, depth=0.3 * S)


def face_windows(x0, x1, y, normal, floors, pitch=3.9, margin=2.2, skip=()):
    span = x1 - x0 - 2 * margin
    n = max(1, int(span / pitch) + 1)
    for j in range(n):
        x = x0 + margin + (span * j / (n - 1) if n > 1 else span / 2)
        if any(a <= x <= b for a, b in skip):
            continue
        for z0, h in floors:
            WIN.append((x, y, z0, 1.5, h, normal))


def side_windows(y0, y1, x, normal, floors, pitch=3.9, margin=2.2):
    span = y1 - y0 - 2 * margin
    n = max(1, int(span / pitch) + 1)
    for j in range(n):
        y = y0 + margin + (span * j / (n - 1) if n > 1 else span / 2)
        for z0, h in floors:
            WIN.append((x, y, z0, 1.5, h, normal))


FLOORS3 = [(1.9, 2.5), (6.4, 3.0), (11.4, 2.3)]
FLOORS2 = [(1.9, 2.5), (6.2, 2.4)]


def block(name, x0, x1, y0, y1, eaves, courses, faces=('front', 'left', 'right', 'back'), floors=FLOORS3, skip=()):
    """A rendered block: its stone plinth, the walls, string courses, corner pilasters, the cornice,
    and the windows on the faces asked for."""
    one(name + 'Plinth', M['dhBase'], x0 - 0.25, x1 + 0.25, y0 - 0.25, y1 + 0.25, -0.2, 1.3)
    one(name + 'Walls', M['dhWall'], x0, x1, y0, y1, 1.2, eaves)
    bm = bmesh.new()
    for zc in courses:
        blk(bm, x0 - 0.15, x1 + 0.15, y0 - 0.15, y1 + 0.15, zc, zc + 0.35)
    for cx in (x0, x1):
        for cy in (y0, y1):
            blk(bm, cx - 0.65, cx + 0.65, cy - 0.65, cy + 0.65, 1.3, eaves)
    finish(name + 'Trim', bm, M['dhTrim'], smooth_sides=False)
    bm = bmesh.new()
    blk(bm, x0 - 0.45, x1 + 0.45, y0 - 0.45, y1 + 0.45, eaves - 0.5, eaves)
    blk(bm, x0 - 0.75, x1 + 0.75, y0 - 0.75, y1 + 0.75, eaves, eaves + 0.45)
    finish(name + 'Cornice', bm, M['dhTrim'], smooth_sides=False)
    if 'front' in faces:
        face_windows(x0, x1, y0, (0, -1), floors, skip=skip)
    if 'back' in faces:
        face_windows(x0, x1, y1, (0, 1), floors, skip=skip)
    if 'left' in faces:
        side_windows(y0, y1, x0, (-1, 0), floors)
    if 'right' in faces:
        side_windows(y0, y1, x1, (1, 0), floors)


def roof(name, x0, x1, y0, y1, z0, rise):
    return hip_roof(name, M['dhRoof'], P((x0 + x1) / 2, 0, 0).x, P(0, (y0 + y1) / 2, 0).y, G + z0 * S, (x1 - x0 + 1.4) * S, (y1 - y0 + 1.4) * S, rise * S, over=0.0)


def chimney(name, x, y, z0, h=3.2):
    one(name, M['dhWall'], x - 0.7, x + 0.7, y - 1.1, y + 1.1, z0, z0 + h)
    one(name + 'Cap', M['dhTrim'], x - 0.9, x + 0.9, y - 1.3, y + 1.3, z0 + h, z0 + h + 0.35)


def lantern(name, cx, cy, z0, r=1.7, h=3.4):
    """The little lantern on a bell roof: a square drum with openings, its own bell cap and a gilt finial."""
    one(name, M['dhTrim'], cx - r, cx + r, cy - r, cy + r, z0, z0 + h)
    specs = []
    for nx, ny in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        q = P(cx + nx * r, cy + ny * r, z0 + 0.6)
        specs.append((q.x, q.y, q.z, 1.0 * S, 1.9 * S, (nx, ny), 'round'))
    windows(name + 'Openings', M['shadow'], specs, depth=0.3 * S)
    one(name + 'Cornice', M['dhTrim'], cx - r - 0.3, cx + r + 0.3, cy - r - 0.3, cy + r + 0.3, z0 + h, z0 + h + 0.35)
    bell(name + 'Cap', M['dhCopper'], cx, cy, z0 + h + 0.35, r + 0.1, r + 0.1, [(f, hh * 0.55) for f, hh in BELL])
    zt = z0 + h + 0.35 + 5.4 * 0.55
    cylinder(name + 'Spike', M['gold'], 0.12 * S, 2.2 * S, P(cx, cy, zt - 0.2), segs=8, r2=0.03 * S)
    blob_cloud(name + 'Ball', M['gold'], [(P(cx, cy, zt + 0.6), 0.38 * S, 1.0)])


BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the ground: lawns, and Lake Mälaren behind the palace
def H(xt, yt):
    return 0.0016 if yt / S + CY0 < SHORE else 0.0010


def pick(z, nz, x, y):
    return 1 if y / S + CY0 >= SHORE else 0


terrain('ground', H, [M['grass'], M['water']], pick, rings=170, segs=420, r_max=PLINTH_R)
slab('quay', M['dhBase'], poly(((-120.0, SHORE - 4.5), (120.0, SHORE - 4.5), (120.0, SHORE + 0.8), (-120.0, SHORE + 0.8))), G, G + 0.9 * S, margin=0.004)
slab('lakeWalk', M['dhGravel'], poly(((-120.0, 31.0), (120.0, 31.0), (120.0, SHORE - 4.4), (-120.0, SHORE - 4.4))), G, G + 0.003, margin=0.012)

# ------------------------------------------------------------------ the palace
# the central block, with the stair pavilion in its middle
block('centre', -34.0, 34.0, 8.0, 26.0, 16.0, (5.6, 10.6), faces=('front', 'back'), skip=((-12.5, 12.5),))
roof('centreRoof', -34.0, 34.0, 8.0, 26.0, 16.45, 7.0)
block('stair', -11.0, 11.0, 6.0, 28.0, 17.0, (5.6, 10.6), faces=('back',))
# giant pilasters on its front
bm = bmesh.new()
for x in (-10.2, -3.6, 3.6, 10.2):
    blk(bm, x - 0.7, x + 0.7, 5.6, 6.2, 1.3, 16.6)
finish('stairPilasters', bm, M['dhTrim'], smooth_sides=False)
bell('stairRoof', M['dhCopper'], 0.0, 17.0, 17.45, 11.8, 11.8, [(f, h * 1.75) for f, h in BELL[:-2]] + [(0.24, 9.0)])
lantern('stairLantern', 0.0, 17.0, 17.45 + 9.0, r=2.3, h=3.8)
# its door and the steps up to it
one('stairDoorSteps', M['dhBase'], -4.0, 4.0, 3.2, 6.1, -0.2, 1.0)
one('stairDoorSteps2', M['dhBase'], -3.2, 3.2, 4.4, 6.1, 1.0, 1.35)
windows('stairDoor', M['door'], [(P(0, 6.0, 1.35).x, P(0, 6.0, 0).y, P(0, 0, 1.35).z, 2.4 * S, 3.6 * S, (0, -1), 'round')], depth=0.3 * S)
for x in (-6.8, 0.0, 6.8):
    for z0, h in FLOORS3[1:]:
        WIN.append((x, 6.0, z0, 1.6, h + (0.6 if z0 < 7 else 0.0), (0, -1)))
WIN.extend([(x, 6.0, 1.9, 1.5, 2.5, (0, -1)) for x in (-6.8, 6.8)])

# the end pavilions, a storey of attic higher, under their bell roofs
for side in (-1, 1):
    x0, x1 = sorted((side * 34.0, side * 52.0))
    block(f'pavilion{side}', x0, x1, 5.0, 29.0, 17.0, (5.6, 10.6), faces=('front', 'back', 'left' if side < 0 else 'right'))
    bell(f'pavilionRoof{side}', M['dhCopper'], (x0 + x1) / 2, 17.0, 17.45, 9.8, 12.8, [(f, h * 1.3) for f, h in BELL[:-2]] + [(0.2, 6.9)])
    lantern(f'pavilionLantern{side}', (x0 + x1) / 2, 17.0, 17.45 + 6.9, r=1.6, h=3.0)
    # the lower wings beyond
    w0, w1 = sorted((side * 52.0, side * 72.0))
    block(f'wing{side}', w0, w1, 10.0, 24.0, 10.2, (5.4,), faces=('front', 'back', 'left' if side < 0 else 'right'), floors=FLOORS2)
    roof(f'wingRoof{side}', w0, w1, 10.0, 24.0, 10.65, 4.6)
    chimney(f'wingChimney{side}', side * 62.0, 17.0, 14.0, h=2.6)
for k, x in enumerate((-27.0, -18.0, 18.0, 27.0)):
    chimney(f'chimney{k}', x, 13.5, 19.0, h=4.0)
    chimney(f'chimneyB{k}', x, 20.5, 19.0, h=4.0)
glaze('palaceWindows')

# ------------------------------------------------------------------ the garden: the terrace, the parterres, the fountain, the limes
slab('terrace', M['dhGravel'], poly(((-58.0, -16.0), (58.0, -16.0), (58.0, 5.2), (-58.0, 5.2))), G, G + 0.003)
slab('axis', M['dhGravel'], poly(((-5.0, -130.0), (5.0, -130.0), (5.0, -15.0), (-5.0, -15.0))), G, G + 0.0031)
slab('crossWalk', M['dhGravel'], poly(((-38.0, -70.0), (38.0, -70.0), (38.0, -58.0), (-38.0, -58.0))), G, G + 0.0032)
for side in (-1, 1):
    slab(f'sideWalk{side}', M['dhGravel'], poly(((side * 35.0, -130.0), (side * 40.0, -130.0), (side * 40.0, -15.0), (side * 35.0, -15.0))), G, G + 0.0033)

PW, PD = 13.0, 18.0                   # each parterre's half-width and half-depth
PY = -37.0
SCROLLS = []
for side in (-1, 1):
    cx = side * 19.5
    slab(f'parterreBed{side}', M['dhGravel'], poly(((cx - PW, PY - PD), (cx + PW, PY - PD), (cx + PW, PY + PD), (cx - PW, PY + PD))), G, G + 0.0035)
    # the box: a border, then mirrored scrolls in each quarter
    edge = [(cx - PW + 0.8, PY - PD + 0.8), (cx + PW - 0.8, PY - PD + 0.8), (cx + PW - 0.8, PY + PD - 0.8), (cx - PW + 0.8, PY + PD - 0.8), (cx - PW + 0.8, PY - PD + 0.8)]
    SCROLLS.append(edge)
    for mu in (-1, 1):
        for mv in (-1, 1):
            def at(u, v):
                return (cx + mu * u * (PW - 1.6), PY + mv * v * (PD - 1.6))
            SCROLLS.append([at(0.12 + 0.2 * math.sin(math.pi * t / 10) + 0.05 * t / 10, 0.08 + 0.84 * t / 10) for t in range(11)])
            for (sx, sy, r0, r1, turns, a0) in ((0.58, 0.52, 0.06, 0.32, 1.4, 0.0), (0.3, 0.86, 0.03, 0.12, 1.2, 2.0), (0.74, 0.14, 0.03, 0.14, 1.1, 4.0)):
                pts = []
                for t in range(40):
                    f = t / 39
                    a = a0 + 2 * math.pi * turns * f
                    rr = r0 + (r1 - r0) * f
                    pts.append(at(sx + rr * math.cos(a), sy + rr * math.sin(a) * PW / PD))
                SCROLLS.append(pts)
    # yew cones round the bed
    for u in (-1, 0, 1):
        for v in (-1, 1):
            x, y = cx + u * (PW - 0.2), PY + v * (PD - 0.2)
            lathe(f'yew{side}{u}{v}', M['leafDark'], [(0.0, 0.0), (1.2 * S, 0.3 * S), (1.0 * S, 1.8 * S), (0.45 * S, 3.4 * S), (0.0, 4.2 * S)], P(x, y, 0.0), segs=16, smooth=True)
for k, pts in enumerate(SCROLLS):
    tube(f'box{k}', M['dhBox'], [P(x, y, 0.35) for x, y in pts], 0.42 * S)

# the fountain on the axis (its bronze statues left out), and the water parterre beyond
FY = -64.0
annulus('fountainRim', M['dhBase'], 8.0 * S, 7.2 * S, G, G + 0.75 * S, segs=72, center=(0.0, (FY - CY0) * S))
cylinder('fountainWater', M['water'], 7.25 * S, 0.5 * S, P(0.0, FY, 0.0), segs=72)
lathe('fountainPedestal', M['dhBase'], [(1.8 * S, 0.0), (1.4 * S, 0.6 * S), (0.9 * S, 1.6 * S), (1.6 * S, 2.2 * S), (1.6 * S, 2.5 * S), (0.0, 2.5 * S)], P(0.0, FY, 0.0), segs=24)
lathe('fountainJet', M['dhJet'], [(0.5 * S, 0.0), (0.35 * S, 3.0 * S), (0.15 * S, 6.0 * S), (0.0, 6.6 * S)], P(0.0, FY, 2.5), segs=16, smooth=True)
blob_cloud('fountainSpray', M['dhJet'], [(P(0.0, FY, 0.75), 1.9 * S, 0.35)])
for side in (-1, 1):
    bx, by = side * 19.0, -88.0
    if rad(bx, by) + 6.0 < RC:
        annulus(f'basinRim{side}', M['dhBase'], 4.6 * S, 4.0 * S, G, G + 0.6 * S, segs=48, center=(bx * S, (by - CY0) * S))
        cylinder(f'basinWater{side}', M['water'], 4.05 * S, 0.4 * S, P(bx, by, 0.0), segs=48)
        lathe(f'basinJet{side}', M['dhJet'], [(0.3 * S, 0.0), (0.15 * S, 2.6 * S), (0.0, 3.0 * S)], P(bx, by, 0.3), segs=12, smooth=True)

# the avenues of clipped limes either side of the parterres
for side in (-1, 1):
    for xr in (43.5, 51.0):
        x = side * xr
        for j in range(16):
            y = -12.0 - j * 6.2
            if rad(x, y) + 4.0 > RC:
                continue
            cylinder(f'limeTrunk{side}{xr}{j}', M['trunk'], 0.35 * S, 3.4 * S, P(x, y, 0.0), segs=8)
            box(f'lime{side}{xr}{j}', M['dhLime'], P(x, y, 6.4), (5.0 * S, 5.4 * S, 6.2 * S), bevel=0.9 * S)

# park trees outside the avenues and by the lake
for k, (x, y) in enumerate(((-76.0, 30.0), (76.0, 30.0), (-62.0, -28.0), (-60.0, -46.0), (62.0, -28.0), (60.0, -46.0), (-66.0, -14.0), (67.0, -13.0))):
    if rad(x, y) + 4.5 < RC:
        c = P(x, y, 0.0)
        tree(f'park{k}', c.x, c.y, h=rng.uniform(10.0, 13.0) * S, r=rng.uniform(4.0, 4.8) * S, mat=rng.choice(('leaf', 'leafDark')))

# ------------------------------------------------------------------ a jetty on the lake, and a steamboat at it
JX = -50.0
bm = bmesh.new()
blk(bm, JX - 1.6, JX + 1.6, SHORE - 1.0, SHORE + 11.0, 0.75, 1.05)
for j in range(4):
    for s in (-1, 1):
        blk(bm, JX + s * 1.4 - 0.2, JX + s * 1.4 + 0.2, SHORE + 2.0 + j * 3.2 - 0.2, SHORE + 2.0 + j * 3.2 + 0.2, -0.3, 0.8)
finish('jetty', bm, M['dhWood'], smooth_sides=False)
BX, BY = JX - 1.0, SHORE + 14.2
lathe('boatHull', M['white'], [(0.0, 0.0), (2.0 * S, 0.0), (2.7 * S, 1.1 * S), (2.9 * S, 1.9 * S)], P(BX, BY, -0.2), segs=24, sx=3.6, sy=1.0)
box('boatDeckhouse', M['white'], P(BX - 0.8, BY, 2.7), (10.0 * S, 3.6 * S, 1.6 * S), bevel=0.3 * S)
box('boatRoof', M['dhWood'], P(BX - 0.8, BY, 3.6), (11.0 * S, 4.2 * S, 0.25 * S), bevel=0.1 * S)
cylinder('boatFunnel', M['shadow'], 0.55 * S, 2.4 * S, P(BX + 1.6, BY, 3.6), segs=16)
lathe('boatBand', M['red'], [(2.79 * S, 1.15 * S), (2.88 * S, 1.6 * S)], P(BX, BY, -0.2), segs=24, sx=3.6, sy=1.0)

# ------------------------------------------------------------------ visitors
SC = 1.75 * S / 0.075 * 1.5
k = 0
for t in range(500):
    if rng.random() < 0.5:
        x, y = rng.uniform(-50.0, 50.0), rng.uniform(-14.0, 2.0)
    else:
        x, y = rng.uniform(-4.0, 4.0), rng.uniform(-100.0, -16.0)
    if rad(x, y) > RC - 3.0 or math.hypot(x, y - FY) < 9.0 or (abs(x) < 5.0 and y > 2.5):
        continue
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.003)
    k += 1
    if k >= 22:
        break

R = Matrix.Rotation(math.radians(-16.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('drottningholm')
