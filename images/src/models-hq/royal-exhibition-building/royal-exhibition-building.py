# The Royal Exhibition Building in Melbourne in the high-quality look (hq.py), laid out in metres (its
# naves drawn shorter than they stand) and seen from the Carlton Gardens to the south: the Great Hall of
# 1880 in its cream render, the long naves either side with their rows of tall arched windows, pilasters
# and cornices, the clerestories above under grey slate, the end pavilions under their little domes; the
# south entrance with its great arch and fan window between the two towers with their cupolas, the
# pediment over it; the octagonal drum over the crossing with its arched windows, and the great ribbed
# dome on it, with its lantern and flagpole; before it the Hochstetter Fountain's basins (its figures left
# out), the lawns and gravel walks, flowerbeds and the gardens' big trees, and people on the walks.
# Run: blender -b --factory-startup -P royal-exhibition-building.py -- royal-exhibition-building-1024.png 1024 royal-exhibition-building.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='lawn')
rng = random.Random(1880)
S = 0.0215
TURN = math.radians(-18.0)
R_EDGE = PLINTH_R - 0.05

M['render'] = cavity(ashlar('rebRender', '#e7dabc', '#cdbd9c', '#ded0b2', 1.6, 0.7, S, rough=0.82), 0.02, 0.5)
M['trim'] = cavity(material('rebTrim', '#f3ecdb', 0.7, vary='#e6dcc6', vary_scale=20), 0.015, 0.55)
M['slate'] = banded(material('rebSlate', '#6c7178', 0.6, vary='#62676e', vary_scale=14, bump=0.1, bump_scale=200), 'Y', 1.0 / (0.3 * S), strength=0.4)
M['slateX'] = banded(material('rebSlateX', '#6c7178', 0.6, vary='#62676e', vary_scale=14, bump=0.1, bump_scale=200), 'X', 1.0 / (0.3 * S), strength=0.4)
M['dome'] = banded(material('rebDome', '#b5603d', 0.55, vary='#a65634', vary_scale=10, bump=0.08, bump_scale=200), 'Z', 1.0 / (0.6 * S), strength=0.3)
M['glass'] = material('rebGlass', '#3e4a5c', 0.2, vary='#4a5870', vary_scale=30, coat=0.5)
M['gravel'] = material('carltonGravel', '#d9cba8', 0.95, vary='#cdbd98', vary_scale=12, bump=0.2, bump_scale=500)
M['fountainStone'] = cavity(material('fountainStone', '#d6cebd', 0.75, vary='#c9c0ad', vary_scale=20), 0.015, 0.5)
M['pool'] = material('fountainPool', '#4f93b5', 0.06, vary='#5aa2c2', vary_scale=4, bump=0.03, bump_scale=60, coat=0.8)
M['spray'] = material('fountainSpray', '#e8f3f7', 0.3, vary='#d3e7ef', vary_scale=30)
M['flowerRed'] = material('flowerRed', '#c8323a', 0.7, vary='#d8484c', vary_scale=60, bump=0.3, bump_scale=900)
M['flowerYellow'] = material('flowerYellow', '#e8b62e', 0.7, vary='#f0c84a', vary_scale=60, bump=0.3, bump_scale=900)
M['flowerPink'] = material('flowerPink', '#d86a9a', 0.7, vary='#e486ad', vary_scale=60, bump=0.3, bump_scale=900)
M['hedge'] = material('rebHedge', '#3d7a34', 0.85, vary='#468a3b', vary_scale=30, bump=0.3, bump_scale=300)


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


BEFORE = set(bpy.data.objects)
WIN, TRIM, PIL = [], bmesh.new(), bmesh.new()


def arched(x, y, z0, w, h, n):
    c = P(x, y, 0)
    WIN.append((c.x, c.y, G + z0 * S, w * S, h * S, n, 'round'))


# ------------------------------------------------------------------ the naves east and west, their aisles, clerestories and end pavilions
NY0, NY1 = 0.0, 24.0           # the naves' front and back
CL0, CL1 = 6.0, 18.0           # the clerestory
NX0, NX1 = 17.0, 50.0          # from the crossing out to the end pavilions
for sx in (-1, 1):
    xa, xb = sorted((sx * NX0, sx * NX1))
    block(f'aisle{sx}', M['render'], xa, xb, NY0, NY1, -0.2, 14.0)
    block(f'aisleCornice{sx}', M['trim'], xa, xb, NY0 - 0.6, NY1 + 0.6, 13.2, 14.2)
    block(f'aisleBase{sx}', M['trim'], xa, xb, NY0 - 0.4, NY1 + 0.4, -0.2, 1.2)
    block(f'clerestory{sx}', M['render'], xa, xb, CL0, CL1, 14.0, 22.0)
    block(f'clerestoryCornice{sx}', M['trim'], xa, xb, CL0 - 0.5, CL1 + 0.5, 21.4, 22.2)
    gable_roof(f'naveRoof{sx}', M['slate'], xa * S, xb * S, CL0 * S, CL1 * S, G + 22.2 * S, 5.0 * S, over=0.5 * S, along='x')
    for (ya, yb, za, zb) in ((NY0 - 0.6, CL0, 14.2, 16.2), (CL1, NY1 + 0.6, 16.2, 14.2)):
        bm = bmesh.new()                                  # the aisles' lean-to roofs
        prof = [(ya, za), (yb, zb), (yb, zb + 0.4), (ya, za + 0.4)] if za < zb else [(ya, za), (yb, zb), (yb, zb + 0.4), (ya, za + 0.4)]
        add_prism(bm, [bm.verts.new(P(xa, y, z)) for y, z in prof], [bm.verts.new(P(xb, y, z)) for y, z in prof])
        finish(f'aisleRoof{sx}{ya:.0f}', bm, M['slate'], smooth_sides=False)
    n = int((xb - xa) / 5.5)
    for i in range(n):
        x = xa + (xb - xa) * (i + 0.5) / n
        arched(x, NY0 - 0.03, 3.0, 2.6, 8.0, (0, -1))
        arched(x, CL0 - 0.03, 15.6, 2.2, 4.6, (0, -1))
    for i in range(n + 1):                                # pilasters between the windows
        x = xa + (xb - xa) * i / n
        cube(PIL, x, NY0 - 0.35, 7.0, 0.9, 0.7, 12.4)
        cube(PIL, x, CL0 - 0.3, 18.0, 0.7, 0.6, 7.0)
# the end pavilions, with their little domes
for sx in (-1, 1):
    xa, xb = sorted((sx * NX1, sx * (NX1 + 9.0)))
    block(f'pavilion{sx}', M['render'], xa, xb, NY0 - 2.0, NY1 + 2.0, -0.2, 19.0)
    block(f'pavilionCornice{sx}', M['trim'], xa - 0.5, xb + 0.5, NY0 - 2.5, NY1 + 2.5, 18.2, 19.4)
    block(f'pavilionParapet{sx}', M['trim'], xa, xb, NY0 - 2.0, NY1 + 2.0, 19.4, 20.6)
    hip_roof(f'pavilionRoof{sx}', M['slate'], (xa + xb) / 2 * S, (NY0 + NY1) / 2 * S, G + 20.6 * S, (xb - xa) * S, (NY1 - NY0 + 4.0) * S, 3.0 * S, over=0.0)
    cx = (xa + xb) / 2
    for i in range(3):
        arched(cx - 2.6 + 2.6 * i, NY0 - 2.03, 3.0, 1.8, 7.0, (0, -1))
        arched(cx - 2.6 + 2.6 * i, NY0 - 2.03, 11.6, 1.6, 4.6, (0, -1))
    for i in range(4):
        y = NY0 + 1.0 + (NY1 - NY0 - 2.0) * (i + 0.5) / 4
        arched(xa - 0.03 if sx < 0 else xb + 0.03, y, 3.0, 2.0, 7.0, (sx, 0))
        arched(xa - 0.03 if sx < 0 else xb + 0.03, y, 11.6, 1.8, 4.6, (sx, 0))
    for xx in (xa, xb):
        cube(PIL, xx, NY0 - 2.3, 9.5, 1.2, 0.8, 17.4)
    cylinder(f'pavilionDrum{sx}', M['render'], 3.0 * S, 3.4 * S, P(cx, (NY0 + NY1) / 2, 22.0), segs=8)
    lathe(f'pavilionDome{sx}', M['dome'], [(r * S, z * S) for r, z in ((3.4, 0.0), (3.3, 1.2), (2.7, 2.6), (1.6, 3.7), (0.0, 4.3))], P(cx, (NY0 + NY1) / 2, 25.4), segs=24, smooth=True)
    lathe(f'pavilionFinial{sx}', M['trim'], [(r * S, z * S) for r, z in ((0.5, 0.0), (0.3, 0.8), (0.5, 1.2), (0.0, 1.8))], P(cx, (NY0 + NY1) / 2, 29.6), segs=10, smooth=True)

# ------------------------------------------------------------------ the transept, north, under its slate
TX = 15.0
block('transept', M['render'], -TX, TX, NY0 - 0.5, 44.0, -0.2, 22.0)
block('transeptCornice', M['trim'], -TX - 0.6, TX + 0.6, NY0 - 0.5, 44.0, 21.2, 22.2)
gable_roof('transeptRoof', M['slateX'], -TX * S, TX * S, NY0 * S, 44.0 * S, G + 22.2 * S, 7.0 * S, over=0.5 * S, along='y')
for i in range(4):
    y = 28.0 + 4.0 * i
    arched(-TX - 0.03, y, 3.0, 2.4, 8.0, (-1, 0))
    arched(-TX - 0.03, y, 13.0, 2.2, 6.0, (-1, 0))

# ------------------------------------------------------------------ the south entrance: the great arch between two towers, the pediment over it
EY = -14.0                     # its front
block('entranceBody', M['render'], -10.0, 10.0, EY, NY0, -0.2, 25.0)
block('entranceCornice', M['trim'], -10.6, 10.6, EY - 0.6, NY0, 24.2, 25.4)
bm = bmesh.new()                                         # the pediment
prof = [(-10.6, 25.4), (10.6, 25.4), (0.0, 31.0)]
add_prism(bm, [bm.verts.new(P(x, EY - 0.6, z)) for x, z in prof], [bm.verts.new(P(x, EY + 3.0, z)) for x, z in prof])
finish('pediment', bm, M['trim'], smooth_sides=False)
gable_roof('entranceRoof', M['slateX'], -10.0 * S, 10.0 * S, (EY + 3.0) * S, NY0 * S, G + 25.4 * S, 5.6 * S, over=0.0, along='y')
c = P(0.0, EY - 0.03, 0)
glazed('greatArch', [(c.x, c.y, G + 1.2 * S, 11.0 * S, 19.0 * S, (0, -1), 'round')], M['trim'], glass=M['glass'], depth=0.6 * S, bars=True)
block('archTransom', M['trim'], -5.5, 5.5, EY - 0.5, EY + 0.2, 7.6, 8.4)        # the doors under the fan window
block('archDoorWall', M['render'], -5.5, 5.5, EY - 0.3, EY + 0.2, 1.2, 7.6)
for dx in (-3.4, 0.0, 3.4):
    block(f'entranceDoorFrame{dx:.0f}', M['trim'], dx - 1.4, dx + 1.4, EY - 0.45, EY - 0.2, 1.2, 6.8)
    block(f'entranceDoor{dx:.0f}', M['door'], dx - 1.05, dx + 1.05, EY - 0.55, EY - 0.3, 1.2, 6.4)
for dx in (-7.6, -6.2, 6.2, 7.6):                        # paired columns either side of the arch
    column(f'entranceCol{dx}', M['trim'], *P(dx, EY - 1.0, 0).xy, G + 1.2 * S, 15.0 * S, 0.55 * S, segs=14)
block('entranceEntablature', M['trim'], -8.6, 8.6, EY - 1.7, EY, 16.2, 17.6)
block('entranceSteps', M['trim'], -9.0, 9.0, EY - 4.0, EY, -0.2, 1.2)
for sx in (-1, 1):                                        # the towers either side of the entrance, with their cupolas
    x0, x1 = sorted((sx * 10.0, sx * 16.5))
    block(f'tower{sx}', M['render'], x0, x1, EY - 0.8, EY + 6.5, -0.2, 31.0)
    for z in (13.6, 24.4):
        block(f'towerBand{sx}{z:.0f}', M['trim'], x0 - 0.4, x1 + 0.4, EY - 1.2, EY + 6.9, z, z + 1.0)
    block(f'towerTop{sx}', M['trim'], x0 - 0.5, x1 + 0.5, EY - 1.3, EY + 7.0, 30.4, 31.6)
    cx = (x0 + x1) / 2
    cy = EY + 2.85
    arched(cx, EY - 0.83, 3.0, 2.2, 8.0, (0, -1))
    arched(cx, EY - 0.83, 16.0, 2.0, 6.4, (0, -1))
    arched(cx, EY - 0.83, 26.0, 1.4, 3.2, (0, -1))
    if sx < 0:
        arched(x0 - 0.03, cy, 3.0, 2.2, 8.0, (-1, 0))
        arched(x0 - 0.03, cy, 16.0, 2.0, 6.4, (-1, 0))
    cylinder(f'towerDrum{sx}', M['render'], 2.6 * S, 3.2 * S, P(cx, cy, 31.6), segs=8)
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        c = P(cx + 2.62 * math.cos(a), cy + 2.62 * math.sin(a), 0)
        WIN.append((c.x, c.y, G + 32.2 * S, 0.9 * S, 2.0 * S, (math.cos(a), math.sin(a)), 'round'))
    lathe(f'towerDome{sx}', M['dome'], [(r * S, z * S) for r, z in ((3.0, 0.0), (2.9, 1.0), (2.3, 2.3), (1.3, 3.3), (0.0, 3.8))], P(cx, cy, 34.8), segs=24, smooth=True)
    lathe(f'towerFinial{sx}', M['trim'], [(r * S, z * S) for r, z in ((0.45, 0.0), (0.25, 0.8), (0.45, 1.2), (0.0, 1.9))], P(cx, cy, 38.5), segs=10, smooth=True)

# ------------------------------------------------------------------ the octagonal drum over the crossing, and the great dome
DX, DY = 0.0, 12.0
RD = 13.0
DZ0, DZ1 = 22.0, 35.0
cylinder('drum', M['render'], RD * S, (DZ1 - DZ0) * S, P(DX, DY, DZ0), segs=8)
cylinder('drumBase', M['trim'], (RD + 0.6) * S, 1.2 * S, P(DX, DY, DZ0), segs=8)
cylinder('drumCornice', M['trim'], (RD + 0.8) * S, 1.4 * S, P(DX, DY, DZ1 - 0.6), segs=8)
for i in range(8):
    a = 2 * math.pi * (i + 0.5) / 8
    ap = RD * math.cos(math.pi / 8)
    c = P(DX + (ap + 0.02) * math.cos(a), DY + (ap + 0.02) * math.sin(a), 0)
    WIN.append((c.x, c.y, G + (DZ0 + 3.2) * S, 3.6 * S, 7.6 * S, (math.cos(a), math.sin(a)), 'round'))
    a2 = 2 * math.pi * i / 8                              # pilasters at the corners
    bmesh.ops.create_cube(PIL, size=1.0, matrix=Matrix.Translation(P(DX + (RD - 0.2) * math.cos(a2), DY + (RD - 0.2) * math.sin(a2), (DZ0 + DZ1) / 2)) @ Matrix.Rotation(a2, 4, 'Z') @ Matrix.Diagonal((1.2 * S, 1.6 * S, (DZ1 - DZ0) * S, 1)))
PROF = [(RD - 0.6, 0.0), (RD - 0.8, 3.0), (RD - 1.6, 7.0), (RD - 3.4, 11.0), (RD - 6.0, 14.6), (RD - 8.8, 17.2), (2.8, 18.6), (2.6, 18.8)]
lathe('dome', M['dome'], [(r * S, z * S) for r, z in PROF], P(DX, DY, DZ1 + 0.8), segs=8, smooth=False)
RIB = bmesh.new()
for i in range(8):                                        # the ribs on its corners
    a = 2 * math.pi * i / 8
    pts = [(DX + (r + 0.15) * math.cos(a), DY + (r + 0.15) * math.sin(a), DZ1 + 0.8 + z) for r, z in PROF]
    for p0, p1 in zip(pts, pts[1:]):
        member(RIB, p0, p1, 0.9)
finish('domeRibs', RIB, M['trim'], smooth_sides=False)
for i in range(8):                                        # the little round windows in the dome
    a = 2 * math.pi * (i + 0.5) / 8
    r = (RD - 1.6) * math.cos(math.pi / 8) + 0.1
    c = P(DX + r * math.cos(a), DY + r * math.sin(a), 0)
    m = Matrix.Translation((c.x, c.y, G + (DZ1 + 0.8 + 7.2) * S)) @ Vector((math.cos(a), math.sin(a), 0.35)).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    cylinder(f'domeOculusRim{i}', M['trim'], 1.1 * S, 0.3 * S, (0, 0, 0), segs=16, matrix=m)
    cylinder(f'domeOculus{i}', M['glass'], 0.75 * S, 0.4 * S, (0, 0, 0), segs=16, matrix=m)
LZ = DZ1 + 0.8 + 18.8          # the lantern
cylinder('lantern', M['render'], 2.8 * S, 4.6 * S, P(DX, DY, LZ), segs=8)
for i in range(8):
    a = 2 * math.pi * (i + 0.5) / 8
    c = P(DX + 2.62 * math.cos(a), DY + 2.62 * math.sin(a), 0)
    WIN.append((c.x, c.y, G + (LZ + 0.8) * S, 1.0 * S, 2.8 * S, (math.cos(a), math.sin(a)), 'round'))
cylinder('lanternCornice', M['trim'], 3.2 * S, 0.7 * S, P(DX, DY, LZ + 4.6), segs=8)
lathe('lanternDome', M['dome'], [(r * S, z * S) for r, z in ((3.0, 0.0), (2.6, 1.0), (1.4, 2.2), (0.0, 2.7))], P(DX, DY, LZ + 5.3), segs=16, smooth=True)
lathe('lanternFinial', M['gold'], [(r * S, z * S) for r, z in ((0.5, 0.0), (0.7, 0.6), (0.3, 1.2), (0.5, 1.5), (0.0, 2.1))], P(DX, DY, LZ + 7.9), segs=12, smooth=True)
cylinder('flagpole', M['steel'], 0.12 * S, 6.0 * S, P(DX, DY, LZ + 9.8), segs=8)
box('flag', M['blue'], P(DX + 1.6, DY, LZ + 14.6), (3.0 * S, 0.1 * S, 1.8 * S), bevel=0)

finish('pilasters', PIL, M['trim'], smooth_sides=False)
glazed('windows', WIN, M['trim'], glass=M['glass'], depth=0.25 * S, bars=True)

# ------------------------------------------------------------------ the gardens: walks, the fountain, flowerbeds, trees
FY = -40.0                     # the Hochstetter Fountain
slab('mainWalk', M['gravel'], [(-3.5 * S, -3.0), (3.5 * S, -3.0), (3.5 * S, (EY - 3.6) * S), (-3.5 * S, (EY - 3.6) * S)], G - 0.001, G + 0.12 * S, margin=0.006)
slab('frontWalk', M['gravel'], [(-3.0, (EY - 9.0) * S), (3.0, (EY - 9.0) * S), (3.0, (EY - 3.6) * S), (-3.0, (EY - 3.6) * S)], G - 0.0012, G + 0.14 * S, margin=0.006)
pts_o = [((15.0) * math.cos(2 * math.pi * k / 48) * S, (FY + 15.0 * math.sin(2 * math.pi * k / 48)) * S) for k in range(48)]
slab('fountainWalk', M['gravel'], pts_o, G - 0.0008, G + 0.13 * S, margin=0.006)
for sd in (-1, 1):                                        # the diagonal walks
    a, b = (sd * 4.0, EY - 9.0), (sd * 60.0, -62.0)
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    nx, ny = -dy / L * 1.8, dx / L * 1.8
    slab(f'diagWalk{sd}', M['gravel'], [((a[0] + nx) * S, (a[1] + ny) * S), ((b[0] + nx) * S, (b[1] + ny) * S), ((b[0] - nx) * S, (b[1] - ny) * S), ((a[0] - nx) * S, (a[1] - ny) * S)][::-1], G - 0.0009, G + 0.12 * S, margin=0.006)
pts_i = [(11.0 * math.cos(2 * math.pi * k / 48) * S, (FY + 11.0 * math.sin(2 * math.pi * k / 48)) * S) for k in range(48)]
slab('fountainLawn', M['lawn'], pts_i, G - 0.0005, G + 0.16 * S, margin=0.006)
cylinder('fountainBase', M['fountainStone'], 7.0 * S, 0.6 * S, P(0.0, FY, 0.0), segs=48)
cylinder('fountainPool', M['pool'], 6.35 * S, 0.12 * S, P(0.0, FY, 0.58), segs=48)
annulus('fountainRim', M['fountainStone'], 7.0 * S, 6.3 * S, G + 0.55 * S, G + 1.15 * S, segs=48, center=tuple(P(0.0, FY, 0).xy))
lathe('fountainTiers', M['fountainStone'], [(r * S, z * S) for r, z in ((1.6, 0.0), (1.2, 1.0), (0.9, 2.2), (3.6, 2.6), (3.8, 3.1), (1.0, 3.3), (0.7, 4.8), (2.2, 5.1), (2.3, 5.5), (0.6, 5.7), (0.45, 6.9), (1.0, 7.1), (0.0, 7.4))],
      P(0.0, FY, 0.7), segs=32, smooth=True)
lathe('fountainWater1', M['pool'], [(r * S, z * S) for r, z in ((3.5, 3.05), (0.0, 3.1))], P(0.0, FY, 0.7), segs=32)
lathe('fountainWater2', M['pool'], [(r * S, z * S) for r, z in ((2.15, 5.45), (0.0, 5.5))], P(0.0, FY, 0.7), segs=32)
SPRAY = []
for k in range(12):                                      # water falling from the basins, and the jet on top
    a = 2 * math.pi * k / 12
    for rr, zz in ((3.8, 3.4), (4.4, 2.0), (2.3, 5.6), (2.8, 4.4)):
        c = P(rr * math.cos(a), FY + rr * math.sin(a), 0.7 + zz)
        SPRAY.append(((c.x, c.y, c.z), 0.35 * S, 1.4))
for zz in (7.9, 8.8, 9.5):
    c = P(0.0, FY, 0.7 + zz)
    SPRAY.append(((c.x, c.y, c.z), 0.45 * S, 1.6))
blob_cloud('fountainSpray', M['spray'], SPRAY, subdivisions=1)
BEDS = {'flowerRed': [], 'flowerYellow': [], 'flowerPink': []}   # the flowerbeds round the fountain's lawn and along the front
HEDGE = bmesh.new()
for k in range(8):
    a0 = 2 * math.pi * (k + 0.12) / 8
    a1 = 2 * math.pi * (k + 0.38) / 8
    for j in range(7):
        a = a0 + (a1 - a0) * j / 6
        c = P(9.0 * math.cos(a), FY + 9.0 * math.sin(a), 0.3)
        BEDS[('flowerRed', 'flowerYellow')[k % 2]].append(((c.x, c.y, c.z), 0.8 * S, 0.5))
for sx in (-1, 1):
    for k in range(3):
        x0 = sx * (8.0 + 8.5 * k)
        y0 = EY - 8.0
        for j in range(5):
            c = P(x0 + sx * (0.8 + 1.5 * j), y0, 0.3)
            BEDS[('flowerPink', 'flowerRed', 'flowerYellow')[k]].append(((c.x, c.y, c.z), 0.85 * S, 0.5))
        x = x0 + sx * 3.8
        cube(HEDGE, x, y0, 0.6, 7.6, 2.6, 1.2)
for name, blobs in BEDS.items():
    blob_cloud(name, M[name], blobs, subdivisions=1)
finish('frontHedges', HEDGE, M['hedge'], smooth_sides=False, bevel=0.3 * S)
TREES = []
def walk_gap(x, y):
    gaps = []
    for sd in (-1, 1):
        ax, ay, bx, by = sd * 4.0, EY - 9.0, sd * 60.0, -62.0
        t = max(0.0, min(1.0, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
        gaps.append(math.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)))
    return min(gaps)


for k in range(600):                                     # the gardens' big trees, kept off the building's front and the walks
    x, y = rng.uniform(-70.0, 70.0), rng.uniform(-70.0, 70.0)
    r = rng.uniform(3.8, 5.6)
    if math.hypot(x, y) * S + r * S > R_EDGE - 0.03:
        continue
    if y > EY - 14.0 and not y > NY1 + 4.0 + r:
        continue
    if abs(x) < 8.0 + r:
        continue
    if y < EY - 14.0 and (abs(x) < 26.0 + r or walk_gap(x, y) < 2.5 + r):
        continue
    if math.hypot(x, y - FY) < 17.0 + r:
        continue
    if any(math.hypot(x - t[0], y - t[1]) < r + t[2] - 1.0 for t in TREES):
        continue
    TREES.append((x, y, r))
for x, y, r in ((-38.0, -30.0, 4.6), (-50.0, -40.0, 4.2), (-30.0, -56.0, 4.4), (40.0, -52.0, 4.4)):
    if math.hypot(x, y) * S + r * S < R_EDGE - 0.03 and walk_gap(x, y) > 2.5 + r and all(math.hypot(x - t[0], y - t[1]) > r + t[2] - 1.0 for t in TREES):
        TREES.append((x, y, r))
LEAF = []
for k, (x, y, r) in enumerate(TREES):
    c = P(x, y, 0)
    h = rng.uniform(10.0, 14.0)
    cylinder(f'treeTrunk{k}', M['trunk'], 0.5 * S, (h - r) * S, (c.x, c.y, G), segs=8, r2=0.35 * S)
    LEAF.append(((c.x, c.y, G + h * S), r * S, 0.85))
    LEAF.append(((c.x + r * 0.4 * S, c.y - r * 0.3 * S, G + (h - r * 0.4) * S), r * 0.75 * S, 0.85))
blob_cloud('gardenTrees', M['leaf'], [l for i, l in enumerate(LEAF) if i % 4 != 1])
blob_cloud('gardenTreesDark', M['leafDark'], [l for i, l in enumerate(LEAF) if i % 4 == 1])
for k in range(18):
    t = rng.random()
    if k < 8:
        x, y = rng.uniform(-2.5, 2.5), -66.0 + t * (EY - 4.0 + 66.0)
        if abs(y - FY) < 16.0:
            a = rng.uniform(0, 2 * math.pi)
            x, y = 13.0 * math.cos(a), FY + 13.0 * math.sin(a)
    else:
        sd = 1 if k % 2 else -1
        x, y = sd * (4.0 + 56.0 * t), EY - 9.0 + (-62.0 - EY + 9.0) * t
    if math.hypot(x, y) * S > R_EDGE - 0.05:
        continue
    c = P(x, y, 0.12)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=c.z, scale=0.5)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('royal-exhibition-building')
