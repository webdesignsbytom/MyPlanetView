# UNAM's Ciudad Universitaria in the high-quality look (hq.py, parts.py), laid out in metres: the Central
# Library, its tall windowless book tower clad on all four sides in Juan O'Gorman's stone mosaic, here in
# simplified figures of ochre, gold, blue, green, brown and cream (two great ringed discs and an emblem on
# the south wall, a sun over a stepped temple between feathered serpents on the west, an atom and a sun on
# the others) set in a field of pale tesserae, with slim concrete bands at its foot and top; the tower
# stands on the low glass reading rooms with their dark mullions, lava-stone corner piers and an entrance
# canopy, on a paved plaza raised on a lava-stone edge with steps down to the lawns of the esplanade. Behind
# to the left, the Rectory: its low block with ribbon windows and its tower slab, the left part of its
# front taken by a simplified version of Siqueiros's relief mural in raised slanting forms, the rest a grid
# of windows. Paths across the lawns, jacarandas and ash trees kept back at the sides, lamps and people.
# Turned so the south and west walls of the library face the camera. The ground is one piece with the base.
# Run: blender -b --factory-startup -P unam.py -- unam-1024.png 1024 unam.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.03, origin=(0.0, 0.0))
S = PL.S


def tesserae(name, shades, mortar):
    """O'Gorman's stone mosaic: tesserae of a few shades of one colour, the joints a darker shade of it."""
    return mosaic(name, shades, scale=1.0 / (0.7 * S), mortar=mortar, rough=0.55)


M['unField'] = tesserae('unField', ((4, '#e6d8b4'), (2, '#d9c69c'), (2, '#cbbd9f'), (1, '#bfb6a6'), (1, '#c9b98a'), (2, '#efe6cf')), '#c4b48f')
M['unBlue'] = tesserae('unBlue', ((3, '#2f62a0'), (2, '#3b70b0'), (1, '#284f86')), '#24507f')
M['unSky'] = tesserae('unSky', ((3, '#79a5cf'), (2, '#8ab3d8'), (1, '#6a96c2')), '#5d87b2')
M['unGreen'] = tesserae('unGreen', ((3, '#4f8a4a'), (2, '#5d9852'), (1, '#41763e')), '#3d6c39')
M['unGold'] = tesserae('unGold', ((3, '#e2b64e'), (2, '#ebc462'), (1, '#d4a540')), '#b98f34')
M['unOchre'] = tesserae('unOchre', ((3, '#c58a3a'), (2, '#d0974a'), (1, '#b67b30')), '#9a6a2a')
M['unBrown'] = tesserae('unBrown', ((3, '#6e4a32'), (2, '#7d573b'), (1, '#5f3f2a')), '#4d3322')
M['unCream'] = tesserae('unCream', ((3, '#f6efdd'), (2, '#efe4ca'), (1, '#fbf6ea')), '#d9cdb0')
M['unConcrete'] = material('unConcrete', '#e6e2d8', 0.8, vary='#dbd6ca', vary_scale=30, bump=0.1, bump_scale=300)
M['unGlass'] = material('unGlass', '#3d5e6c', 0.08, vary='#4a6d7b', vary_scale=4, coat=0.6)
M['unFrame'] = material('unFrame', '#2b3236', 0.45, metallic=0.3)
M['unLava'] = masonry('unLava', '#4d4641', '#2e2a27', scale=1.0 / (0.55 * S), vary='#5c544c')
M['unPlaza'] = masonry('unPlaza', '#d2c9b6', '#b5ab98', scale=1.0 / (1.3 * S), vary='#c8bea9')
M['unStep'] = material('unStep', '#d8d0bf', 0.8, vary='#cbc2b0', vary_scale=40, bump=0.15, bump_scale=200)
M['unLawn'] = material('unLawn', '#6f9c48', 0.95, vary='#7ea852', vary_scale=14, bump=0.3, bump_scale=200)
M['unPath'] = material('unPath', '#d9cfba', 0.9, vary='#cdc2ab', vary_scale=200, bump=0.3, bump_scale=600)
M['unTree'] = material('unTree', '#4f7f39', 0.85, vary='#5c8c42', vary_scale=14, bump=0.5, bump_scale=120)
M['unJacaranda'] = material('unJacaranda', '#8f7ccb', 0.85, vary='#a08fd6', vary_scale=14, bump=0.5, bump_scale=120)
M['unLamp'] = material('unLamp', '#f3e2b0', 0.3)
M['rcWall'] = material('rcWall', '#ddd6c6', 0.8, vary='#d2cab8', vary_scale=30, bump=0.1, bump_scale=300)
M['rcBack'] = material('rcBack', '#b9ab8e', 0.85, vary='#ae9f82', vary_scale=20, bump=0.2, bump_scale=200)
M['rcBlue'] = material('rcBlue', '#3566a6', 0.5, vary='#4073b2', vary_scale=10)
M['rcGold'] = material('rcGold', '#e0ad3c', 0.5, vary='#e9bd55', vary_scale=10)
M['rcCream'] = material('rcCream', '#f1e9d6', 0.6)
M['rcBrown'] = material('rcBrown', '#7a5236', 0.6, vary='#87603f', vary_scale=10)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if abs(X - 0.0) < 3.0 and Y < -27.0:                    # the walk from the steps out across the esplanade
        return 1
    if -35.0 < Y < -31.0 or (-33.0 < X < -28.0 and Y < 14.0):  # the cross walk, and the walk to the Rectory
        return 1
    if -40.0 < X < -6.0 and 13.0 < Y < 32.0:                 # the Rectory's apron
        return 1
    return 0


land = ground_tile(lambda x, y: 0.0, [M['unLawn'], M['unPath']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def ring(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ------------------------------------------------------------------ the plaza on its lava-stone edge, the steps
PX0, PY0, PX1, PY1, PZ = -27.0, -24.0, 31.0, 17.0, 0.9
K.box('plaza', PX0, PY0, PX1, PY1, -0.2, PZ)
for x0, y0, x1, y1 in ((PX0 - 0.5, PY0 - 0.5, -9.5, PY0), (9.5, PY0 - 0.5, PX1 + 0.5, PY0), (PX0 - 0.5, PY0, PX0, PY1 + 0.5),
                       (PX1, PY0, PX1 + 0.5, PY1 + 0.5), (PX0, PY1, PX1, PY1 + 0.5)):
    K.box('lava', x0, y0, x1, y1, -0.2, PZ + 0.15)
STEPS = [(-24.0, -0.2), (-24.0, 0.75)]
for k in range(5):
    y = -24.75 - 0.75 * k
    STEPS += [(y, 0.75 - 0.15 * k), (y, 0.6 - 0.15 * k)]
STEPS.append((-27.75, -0.2))
K.prism_x('step', -9.5, 9.5, STEPS)
for x in (-10.0, 9.5):                                                           # the stair's sloping cheek walls
    K.relief('lava', x, -24.0, -1.0, 0.0, -0.5, 0.0, [(0.0, -0.2), (4.6, -0.2), (4.6, 0.3), (0.0, PZ + 0.15)])

# ------------------------------------------------------------------ the glass reading rooms
BX0, BY0, BX1, BY1, BZ = -20.0, -17.0, 24.0, 13.0, 7.0
K.box('glass', BX0, BY0, BX1, BY1, PZ - 0.05, BZ)
K.box('concrete', BX0 - 0.6, BY0 - 0.6, BX1 + 0.6, BY1 + 0.6, BZ - 0.05, BZ + 0.6)
K.band('concrete', ring(BX0, BY0, BX1, BY1), PZ - 0.05, PZ + 0.35, 0.25)
for cx, sx in ((BX0, 1.0), (BX1, -1.0)):                                          # the lava-stone corner piers
    for cy, sy in ((BY0, 1.0), (BY1, -1.0)):
        K.box('lava', cx - 0.3 * sx, cy - 0.3 * sy, cx + 2.6 * sx, cy + 2.6 * sy, PZ + 0.3, BZ - 0.02)
GLASS_FACES = ((BX0 + 2.6, BY0, BX1 - 2.6, BY0, 0.0, -1.0), (BX0, BY0 + 2.6, BX0, BY1 - 2.6, -1.0, 0.0),
               (BX0 + 2.6, BY1, BX1 - 2.6, BY1, 0.0, 1.0), (BX1, BY0 + 2.6, BX1, BY1 - 2.6, 1.0, 0.0))
for x0, y0, x1, y1, nx, ny in GLASS_FACES:
    span = math.hypot(x1 - x0, y1 - y0)
    n = round(span / 1.6)
    hx, hy = 0.09 * abs(ny) + 0.18 * abs(nx), 0.09 * abs(nx) + 0.18 * abs(ny)       # half a mullion, along and across the wall
    for k in range(n + 1):
        t = k / n
        cx, cy = x0 + (x1 - x0) * t + nx * 0.1, y0 + (y1 - y0) * t + ny * 0.1
        K.box('frame', cx - hx, cy - hy, cx + hx, cy + hy, PZ + 0.2, BZ - 0.02)
    for z in (3.9, 5.5):                                                         # the transoms
        K.box('frame', x0 + nx * 0.22, y0 + ny * 0.22, x1 - nx * 0.05, y1 - ny * 0.05, z, z + 0.16)

# the entrance canopy on the south side, on four thin columns
K.box('concrete', -4.0, -22.0, 8.0, BY0 + 0.2, 4.4, 4.75)
for x in (-3.4, 7.4):
    for y in (-21.4, -19.4):
        cylinder(f'canopyColumn{x}{y}', M['unConcrete'], 0.14 * S, 3.6 * S, PL.p(x, y, PZ), segs=12)
K.box('frame', -2.0, BY0 - 0.12, 6.0, BY0 + 0.1, PZ, 3.6)                         # the doors

# ------------------------------------------------------------------ the book tower and its mosaic walls
TX0, TY0, TX1, TY1, ZP, ZT = -13.0, -13.0, 17.0, 9.0, BZ + 0.55, 46.0
K.box('field', TX0, TY0, TX1, TY1, ZP - 0.1, ZT)
K.band('concrete', ring(TX0, TY0, TX1, TY1), ZP - 0.1, ZP + 0.45, 0.3)
K.band('concrete', ring(TX0, TY0, TX1, TY1), ZT - 0.5, ZT + 0.45, 0.35)
K.box('concrete', TX0 + 0.1, TY0 + 0.1, TX1 - 0.1, TY1 - 0.1, ZT - 0.2, ZT + 0.3)
K.box('concrete', -2.0, -5.0, 5.0, 0.0, ZT, ZT + 2.4)                                  # the lift and stair head
K.band('concrete', ring(-2.0, -5.0, 5.0, 0.0), ZT + 2.2, ZT + 2.6, 0.2)
FACES = {'south': (0.0, TY0, 0.0, -1.0, TX0), 'west': (TX0, 0.0, -1.0, 0.0, -TY1),          # a point, the normal, where `along` starts
         'north': (0.0, TY1, 0.0, 1.0, -TX1), 'east': (TX1, 0.0, 1.0, 0.0, TY0)}


def shape(face, role, pts, d):
    """A figure of the mosaic on one wall: (along, up) points from the wall's lower left as seen from outside."""
    px, py, nx, ny, u0 = FACES[face]
    K.relief(role, px, py, nx, ny, -0.05, d, [(u0 + a, ZP + 0.45 + h) for a, h in pts])


def rect(face, role, a0, h0, a1, h1, d):
    shape(face, role, [(a0, h0), (a1, h0), (a1, h1), (a0, h1)], d)


def disc(face, role, ca, ch, r, d, n=40):
    shape(face, role, [(ca + r * math.cos(2 * math.pi * k / n), ch + r * math.sin(2 * math.pi * k / n)) for k in range(n)], d)


def rings(face, ca, ch, r, roles):
    """Concentric discs, each a step smaller and standing a little further out than the one behind it."""
    for k, role in enumerate(roles):
        disc(face, role, ca, ch, r * (1.0 - k / len(roles)), 0.08 + 0.05 * k)


def temple(face, role, top_role, ca, h0, w0, w1, tiers, tier_h, d):
    """A stepped pyramid: `tiers` tiers from w0 wide at the foot to w1 at the top, with its shrine on top."""
    for k in range(tiers):
        w = w0 + (w1 - w0) * k / (tiers - 1)
        rect(face, role, ca - w / 2, h0 + k * tier_h, ca + w / 2, h0 + (k + 1) * tier_h, d + 0.03 * k)
    top = h0 + tiers * tier_h
    rect(face, top_role, ca - w1 * 0.4, top, ca + w1 * 0.4, top + tier_h * 1.6, d + 0.03 * tiers)


def sun(face, ca, ch, r, rays, body, ray_role):
    for k in range(rays):
        a0, a1, am = 2 * math.pi * (k - 0.28) / rays, 2 * math.pi * (k + 0.28) / rays, 2 * math.pi * k / rays
        shape(face, ray_role, [(ca + r * 0.9 * math.cos(a0), ch + r * 0.9 * math.sin(a0)), (ca + r * 1.55 * math.cos(am), ch + r * 1.55 * math.sin(am)),
                               (ca + r * 0.9 * math.cos(a1), ch + r * 0.9 * math.sin(a1))], 0.1)
    rings(face, ca, ch, r, body)


def serpent(face, role, a, h0, h1, w, step, d):
    """A feathered serpent climbing the wall: a stepped zigzag band of short blocks."""
    k = 0
    h = h0
    while h + step <= h1:
        off = w * 0.6 * math.sin(k * math.pi / 3)
        rect(face, role, a + off - w / 2, h, a + off + w / 2, h + step * 1.15, d + 0.02 * (k % 2))
        h += step
        k += 1


def figures(face, a0, a1, h0, roles, seed):
    """A row of standing figures, each a tall block with a round head, in turn the colours given."""
    rng = random.Random(seed)
    n = round((a1 - a0) / 2.2)
    for k in range(n):
        a = a0 + (a1 - a0) * (k + 0.5) / n
        tall = rng.uniform(3.6, 5.0)
        role = roles[k % len(roles)]
        rect(face, role, a - 0.7, h0, a + 0.7, h0 + tall, 0.1)
        disc(face, role, a, h0 + tall + 0.7, 0.6, 0.1, n=16)


# the south wall: two great ringed discs of the heavens, the emblem between them, figures and temples
# below, small planets above; the wall's field is 38 m high
F = 'south'
rect(F, 'ochre', 0.8, 0.6, 29.2, 3.6, 0.06)
for k in range(6):
    temple(F, 'brown', 'brown', 2.9 + 4.84 * k, 0.6, 3.2, 1.2, 4, 0.6, 0.1)
figures(F, 1.0, 29.0, 4.6, ('blue', 'green', 'brown', 'sky', 'ochre'), 3)
rect(F, 'sky', 0.8, 11.8, 29.2, 13.0, 0.06)
rings(F, 7.6, 21.5, 6.3, ('blue', 'cream', 'ochre', 'green', 'gold'))
rings(F, 22.4, 21.5, 6.3, ('green', 'gold', 'blue', 'cream', 'brown'))
rect(F, 'green', 14.2, 14.0, 15.8, 27.4, 0.08)
temple(F, 'ochre', 'blue', 15.0, 14.0, 1.6, 0.6, 5, 1.2, 0.13)
shape(F, 'gold', [(12.4, 28.6), (17.6, 28.6), (17.6, 33.2), (15.0, 35.4), (12.4, 33.2)], 0.08)
shape(F, 'blue', [(13.2, 29.4), (16.8, 29.4), (16.8, 32.8), (15.0, 34.4), (13.2, 32.8)], 0.13)
disc(F, 'cream', 15.0, 31.6, 1.1, 0.18, n=24)
for ca, roles in ((2.9, ('sky', 'cream', 'blue')), (6.9, ('gold', 'cream', 'ochre')), (10.6, ('green', 'gold', 'green')),
                  (19.4, ('ochre', 'cream', 'brown')), (23.1, ('blue', 'sky', 'cream')), (27.1, ('gold', 'brown', 'gold'))):
    rings(F, ca, 32.4, 1.6, roles)
rect(F, 'green', 0.8, 36.2, 29.2, 37.2, 0.06)

# the west wall: a sun over a stepped temple, a feathered serpent climbing each side
F = 'west'
rect(F, 'green', 0.8, 0.6, 21.2, 2.6, 0.06)
temple(F, 'ochre', 'blue', 11.0, 2.6, 14.0, 4.4, 6, 1.8, 0.1)
rect(F, 'brown', 9.6, 2.6, 12.4, 13.4, 0.32)                                              # the temple's stair
sun(F, 11.0, 25.0, 4.5, 12, ('gold', 'ochre', 'gold', 'cream'), 'gold')
serpent(F, 'green', 2.2, 2.8, 35.0, 1.5, 1.3, 0.1)
serpent(F, 'blue', 19.8, 2.8, 35.0, 1.5, 1.3, 0.1)
disc(F, 'sky', 6.2, 34.5, 1.6, 0.1)
disc(F, 'brown', 15.8, 34.5, 1.6, 0.1)
rect(F, 'blue', 0.8, 36.2, 21.2, 37.2, 0.06)

# the north and east walls, mostly out of sight: an atom and a sun of the modern world, figures below
F = 'north'
rect(F, 'blue', 0.8, 0.6, 29.2, 3.6, 0.06)
figures(F, 1.0, 29.0, 4.4, ('ochre', 'green', 'brown', 'blue'), 11)
rings(F, 15.0, 23.0, 7.5, ('brown', 'gold', 'green', 'cream', 'blue'))
rings(F, 4.6, 32.0, 2.8, ('sky', 'cream', 'blue'))
rings(F, 25.4, 32.0, 2.8, ('ochre', 'cream', 'gold'))
F = 'east'
rect(F, 'ochre', 0.8, 0.6, 21.2, 3.6, 0.06)
sun(F, 11.0, 20.0, 5.0, 12, ('blue', 'sky', 'cream', 'gold'), 'blue')
figures(F, 1.0, 21.0, 4.4, ('green', 'brown', 'blue'), 17)
temple(F, 'green', 'gold', 11.0, 29.5, 8.0, 2.4, 4, 1.3, 0.08)

# ------------------------------------------------------------------ the Rectory: its low block, its tower slab and mural
RX0, RY0, RX1, RY1, RZ = -36.0, 19.0, -10.0, 30.0, 11.0
K.box('rcWall', RX0, RY0, RX1, RY1, -0.2, RZ)
K.box('concrete', RX0 - 0.4, RY0 - 0.4, RX1 + 0.4, RY1 + 0.4, RZ - 0.2, RZ + 0.5)
for z0, z1 in ((1.3, 3.3), (4.9, 6.9), (8.4, 10.2)):                                       # the ribbon windows
    K.box('glass', RX0 + 1.0, RY0 - 0.1, RX1 - 1.0, RY0 + 0.1, z0, z1)
    K.box('glass', RX0 - 0.1, RY0 + 1.0, RX0 + 0.1, RY1 - 1.0, z0, z1)
    for k in range(17):
        x = RX0 + 1.0 + (RX1 - RX0 - 2.0) * k / 16
        K.box('rcWall', x - 0.12, RY0 - 0.35, x + 0.12, RY0, z0, z1)
    for k in range(8):
        y = RY0 + 1.0 + (RY1 - RY0 - 2.0) * k / 7
        K.box('rcWall', RX0 - 0.35, y - 0.12, RX0, y + 0.12, z0, z1)
QX0, QY0, QX1, QY1, QZ = -32.0, 22.0, -14.0, 28.5, 39.0
K.box('rcWall', QX0, QY0, QX1, QY1, RZ, QZ)
K.box('concrete', QX0 - 0.3, QY0 - 0.3, QX1 + 0.3, QY1 + 0.3, QZ - 0.2, QZ + 0.5)
K.box('concrete', QX0 + 3.0, QY0 + 1.5, QX0 + 8.0, QY1 - 1.5, QZ, QZ + 2.2)
for k in range(8):                                                                          # the windows: the front's right part and the end
    z = RZ + 1.5 + 3.3 * k
    K.box('glass', -22.4, QY0 - 0.1, QX1 - 0.6, QY0 + 0.1, z, z + 2.2)
    K.box('glass', QX0 - 0.1, QY0 + 0.6, QX0 + 0.1, QY1 - 0.6, z, z + 2.2)
for k in range(9):
    x = -22.4 + (QX1 - 0.6 + 22.4) * k / 8
    K.box('rcWall', x - 0.14, QY0 - 0.45, x + 0.14, QY0, RZ + 1.0, QZ - 0.6)
for k in range(4):
    y = QY0 + 0.6 + (QY1 - QY0 - 1.2) * k / 3
    K.box('rcWall', QX0 - 0.45, y - 0.14, QX0, y + 0.14, RZ + 1.0, QZ - 0.6)


def mural(role, pts, d):
    """One raised form of the Rectory's relief mural, as (x, z) points on the tower's south face."""
    K.relief(role, 0.0, QY0, 0.0, -1.0, -0.05, d, pts)


mural('rcBack', [(-31.6, RZ + 0.6), (-23.2, RZ + 0.6), (-23.2, QZ - 0.8), (-31.6, QZ - 0.8)], 0.2)
mural('rcBlue', [(-31.0, 13.0), (-27.4, 13.0), (-23.8, 30.5), (-27.6, 30.5)], 0.7)
mural('rcBrown', [(-31.2, 12.0), (-28.4, 12.0), (-28.8, 21.5), (-30.8, 21.5)], 0.95)
mural('rcBrown', [(-31.0 + 1.0 * math.cos(2 * math.pi * k / 20), 23.0 + 1.0 * math.sin(2 * math.pi * k / 20)) for k in range(20)], 1.0)
mural('rcCream', [(-28.6, 24.0), (-25.4, 24.0), (-24.6, 33.2), (-27.8, 33.2)], 0.85)
mural('rcCream', [(-26.2 + 1.3 * math.cos(2 * math.pi * k / 20), 35.0 + 1.3 * math.sin(2 * math.pi * k / 20)) for k in range(20)], 0.95)
mural('rcGold', [(-31.2, 21.5), (-24.2, 33.6), (-25.4, 34.8), (-31.2, 25.0)], 1.15)
mural('rcGold', [(-30.0, 15.5), (-24.0, 19.0), (-24.4, 20.4), (-30.2, 17.4)], 1.05)

# ------------------------------------------------------------------ the esplanade: trees kept back, lamps, people
for x0, x1 in ((-50.0, -3.5), (3.5, 50.0)):                                                   # the lava-stone kerb along the cross walk
    K.clipped('lava', ring(x0, -35.7, x1, -35.1), -0.2, 0.55)
def tree(j, x, y, h, role):
    bar(f'treeTrunk{j}', M['trunk'], PL.p(x, y, -0.2), PL.p(x, y, h - 3.0), 0.4 * S)
    K.blob(role, x, y, h - 2.2, 3.0, 0.75)
    for a in range(6):
        ang = 2 * math.pi * a / 6 + j
        K.blob(role, x + 2.3 * math.cos(ang), y + 2.3 * math.sin(ang), h - 3.0 + 0.4 * (a % 2), 2.1, 0.7)


TREES = ((30.0, 24.0, 10.0, 'jacaranda'), (37.0, 12.0, 9.5, 'tree'), (22.0, 32.0, 10.0, 'tree'), (39.0, 0.0, 9.0, 'jacaranda'),
         (38.0, -12.0, 8.5, 'tree'), (36.0, -24.0, 8.0, 'jacaranda'), (5.0, 31.0, 10.0, 'jacaranda'), (-4.0, 36.0, 10.5, 'tree'),
         (-44.0, -4.0, 8.5, 'jacaranda'), (-41.0, -16.0, 8.0, 'tree'))
for j, (x, y, h, role) in enumerate(TREES):
    if PL.r(x, y) + 3.5 < PL.reach - 0.6:
        tree(j, x, y, h, role)
for x, y in ((-5.0, -31.0), (5.0, -31.0), (-20.0, -35.5), (20.0, -35.5), (-29.5, -10.0), (-29.5, 6.0)):
    K.lamp(x, y, h=3.8, role='frame')
SPOTS = [(-6.0, -20.0, PZ), (3.0, -21.5, PZ), (10.0, -19.5, PZ), (-14.0, -21.0, PZ), (20.0, -21.0, PZ), (-23.0, -5.0, PZ), (27.0, 2.0, PZ),
         (-3.0, -25.1, 0.6), (4.0, -26.6, 0.3), (1.0, -33.0), (-1.5, -40.0), (1.5, -45.0), (-14.0, -33.5), (12.0, -32.5), (26.0, -33.0),
         (-30.0, -22.0), (-30.5, -5.0), (-20.0, 15.0, PZ), (-14.0, 14.5, PZ), (-38.0, 14.0)]
K.people(SPOTS, PL.people_scale(), seed=1952)
K.build({'plaza': M['unPlaza'], 'lava': M['unLava'], 'step': M['unStep'], 'glass': M['unGlass'], 'frame': M['unFrame'], 'concrete': M['unConcrete'],
         'field': M['unField'], 'blue': M['unBlue'], 'sky': M['unSky'], 'green': M['unGreen'], 'gold': M['unGold'], 'ochre': M['unOchre'],
         'brown': M['unBrown'], 'cream': M['unCream'], 'rcWall': M['rcWall'], 'rcBack': M['rcBack'], 'rcBlue': M['rcBlue'], 'rcGold': M['rcGold'],
         'rcCream': M['rcCream'], 'rcBrown': M['rcBrown'], 'tree': M['unTree'], 'jacaranda': M['unJacaranda'], 'lampGlass': M['unLamp']})

# turned so the library's south and west walls face the camera
R = Matrix.Rotation(math.radians(10.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('unam')
