# The Selimiye Mosque in Edirne in the high-quality look (hq.py), laid out in metres: Sinan's
# masterpiece in honey-coloured stone under grey lead: the great dome on its windowed drum, the octagon
# of eight buttress turrets with their little domed caps, the square prayer hall with its two-storey
# galleries along the sides, the four slender minarets at the hall's corners, each with three balconies
# and a pencil-sharp lead cap; the courtyard in front ringed by its porticoes under thirty small domes,
# the taller portico of the latecomers against the hall, the gate, and the marble fountain in the middle;
# lawns, plane trees and cypresses round it.
# Run: blender -b --factory-startup -P selimiye.py -- selimiye-1024.png 1024 selimiye.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1575)
M['slStone'] = material('slStone', '#ead9b8', 0.7, vary='#dcc8a2', vary_scale=22, bump=0.25, bump_scale=260)
M['slShade'] = material('slShade', '#d8c39d', 0.75, vary='#c8b28a', vary_scale=22, bump=0.25, bump_scale=260)
M['slDark'] = material('slDark', '#2b2a30', 0.6)
M['slLead'] = banded(material('slLead', '#8a95a1', 0.45, vary='#7c8793', vary_scale=12, bump=0.12, bump_scale=220, metallic=0.3), 'Z', 160.0, 0.2)
M['slMarble'] = material('slMarble', '#f0ebe1', 0.5, vary='#e2dccf', vary_scale=40, bump=0.1, bump_scale=300)
M['slPath'] = material('slPath', '#d2c6ad', 0.85, vary='#c1b49a', vary_scale=40, bump=0.2, bump_scale=300)

S = 0.025               # metres to the tile's units
Z0 = G + 0.002
OFF = 0.0
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector((x * S, (y - OFF) * S, Z0 + z * S))


def rad(x, y):
    return math.hypot(x, y - OFF)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1):
    prism(bm, [(min(x0, x1), min(y0, y1)), (max(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (min(x0, x1), max(y0, y1))], z0, z1)


def ngon(cx, cy, r, n, rot=0.0):
    return [(cx + r * math.cos(rot + 2 * math.pi * k / n), cy + r * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]


BEFORE = set(bpy.data.objects)
stone, shade, marble = bmesh.new(), bmesh.new(), bmesh.new()
WIN, GOLD = [], []
DOMES = []


def window(x, y, z, w, h, n, shape='pointed'):
    q = P(x, y, z)
    WIN.append((q.x, q.y, q.z, w * S, h * S, n, shape))


def dome(x, y, z, r, lift=1.0, drum=0.0, finial=True):
    """A lead dome (a flattened half-sphere) on an optional low drum, with a gilt finial."""
    DOMES.append((x, y, z, r, lift, drum))
    if finial:
        q = P(x, y, z + drum + r * lift + 0.15 * r)
        GOLD.append(((q.x, q.y, q.z), 0.12 * r * S, 1.6))


# ------------------------------------------------------------------ the prayer hall
HX0, HX1, HY0, HY1 = -30.0, 30.0, 0.0, 44.0
CX, CY = 0.0, 22.0
box(stone, HX0, HY0, HX1, HY1, 0.0, 16.0)
box(shade, HX0 - 0.4, HY0 - 0.4, HX1 + 0.4, HY1 + 0.4, 15.6, 16.6)
box(stone, -22.0, 2.0, 22.0, 42.0, 16.0, 24.0)
box(shade, -22.4, 1.6, 22.4, 42.4, 23.6, 24.4)
for k in range(6):
    u = -16.5 + 6.6 * k
    window(-22.0, CY + u, 17.2, 2.0, 5.2, (-1, 0))
    window(u, 2.0, 17.2, 2.0, 5.2, (0, -1))
for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):                 # the corner half-domes
    dome(CX + sx * 15.5, CY + sy * 14.5, 24.4, 5.0, lift=0.55, finial=False)
prism(stone, ngon(CX, CY, 18.0, 8, math.radians(22.5)), 24.0, 30.0)  # the octagon
prism(shade, ngon(CX, CY, 18.5, 8, math.radians(22.5)), 29.6, 30.6)
for k in range(8):
    a = math.radians(45.0 * k)
    ap = 18.0 * math.cos(math.radians(22.5))
    for u in (-2.6, 0.0, 2.6):
        window(CX + ap * math.cos(a) - u * math.sin(a), CY + ap * math.sin(a) + u * math.cos(a), 25.2, 1.5, 3.6, (math.cos(a), math.sin(a)))
    a2 = math.radians(22.5 + 45.0 * k)                              # the buttress turrets
    tx, ty = CX + 18.6 * math.cos(a2), CY + 18.6 * math.sin(a2)
    cylinder(f'turret{k}', M['slStone'], 1.7 * S, 20.0 * S, P(tx, ty, 16.0), segs=12)
    cylinder(f'turretcap{k}', M['slShade'], 2.0 * S, 0.8 * S, P(tx, ty, 36.0), segs=12)
    for j in range(6):
        b = 2 * math.pi * j / 6
        window(tx + 1.7 * math.cos(b), ty + 1.7 * math.sin(b), 32.0, 0.7, 2.6, (math.cos(b), math.sin(b)), 'round')
    dome(tx, ty, 36.8, 2.0, lift=1.1)
cylinder('drum', M['slStone'], 16.6 * S, 2.8 * S, P(CX, CY, 30.6), segs=64)
for k in range(32):                                                 # the ring of windows at the dome's foot
    a = 2 * math.pi * (k + 0.5) / 32
    window(CX + 16.6 * math.cos(a), CY + 16.6 * math.sin(a), 30.9, 1.1, 2.1, (math.cos(a), math.sin(a)), 'round')
lathe('maindome', M['slLead'], [(16.9 * r * S, 12.8 * z * S) for r, z in
                                ((math.cos(math.radians(a)), math.sin(math.radians(a))) for a in range(0, 91, 6))],
      P(CX, CY, 33.4), segs=72, smooth=True)
q = P(CX, CY, 46.6)
GOLD.append(((q.x, q.y, q.z), 0.7 * S, 1.5))
bar('domecrest', M['gold'], P(CX, CY, 46.0), P(CX, CY, 49.5), 0.3 * S)
q = P(CX, CY, 49.7)
GOLD.append(((q.x, q.y, q.z), 0.45 * S, 1.0))

# the two-storey galleries along the sides
for sx in (-1, 1):
    x0, x1 = sorted((sx * 30.0, sx * 35.0))
    xo = x0 if sx < 0 else x1
    box(stone, x0, 6.0, x1, 38.0, 0.0, 12.0)
    v = [shade.verts.new(P(x, y, z)) for x, y, z in ((xo - sx * 0.4, 5.6, 12.0), (xo + 0.0 - sx * 0.4, 38.4, 12.0), (sx * 30.0, 38.4, 14.5), (sx * 30.0, 5.6, 14.5))]
    shade.faces.new(v)
    for k in range(8):
        y = 8.0 + 4.0 * k
        window(xo, y, 0.8, 2.8, 4.8, (sx, 0))
        window(xo, y, 7.0, 2.6, 4.0, (sx, 0))
    for k in range(9):
        y = 6.0 + 4.0 * k
        box(shade, xo - 0.5, y - 0.4, xo + 0.5, y + 0.4, 0.0, 12.0)
for k in range(8):                                                   # the hall's own windows above the galleries
    window(HX0, 4.0 + 5.1 * k + 0.5, 12.6 if 6.0 < 4.0 + 5.1 * k < 38.0 else 3.0, 1.8, 2.6 if 6.0 < 4.0 + 5.1 * k < 38.0 else 9.0, (-1, 0))

# ------------------------------------------------------------------ the minarets
for mx, my in ((-31.5, 1.5), (31.5, 1.5), (-31.5, 42.5), (31.5, 42.5)):
    box(stone, mx - 2.4, my - 2.4, mx + 2.4, my + 2.4, 0.0, 19.0)
    box(shade, mx - 2.7, my - 2.7, mx + 2.7, my + 2.7, 18.6, 19.4)
    lathe(f'minshaft{mx}{my}', M['slStone'], [(2.0 * S, 0.0), (1.85 * S, 43.0 * S), (1.6 * S, 45.0 * S)], P(mx, my, 19.4), segs=16)
    for k, bz in enumerate((33.0, 46.0, 58.0)):
        lathe(f'minbalc{mx}{my}{k}', M['slShade'], [(1.9 * S, 0.0), (2.4 * S, 0.6 * S), (3.0 * S, 1.6 * S), (3.0 * S, 1.9 * S)], P(mx, my, bz - 1.9), segs=16)
        annulus(f'minrail{mx}{my}{k}', M['slStone'], 3.0 * S, 2.75 * S, 0.0, 1.1 * S, segs=16, center=(mx * S, (my - OFF) * S),
                matrix=Matrix.Translation((0.0, 0.0, Z0 + bz * S)))
    cylinder(f'mintop{mx}{my}', M['slStone'], 1.55 * S, 4.0 * S, P(mx, my, 60.0), segs=16)
    lathe(f'mincap{mx}{my}', M['slLead'], [(1.9 * S, 0.0), (1.3 * S, 4.0 * S), (0.0, 13.0 * S)], P(mx, my, 64.0), segs=16)
    bar(f'minfinial{mx}{my}', M['gold'], P(mx, my, 76.5), P(mx, my, 79.5), 0.25 * S)
    q = P(mx, my, 77.6)
    GOLD.append(((q.x, q.y, q.z), 0.35 * S, 1.0))
    for zz in (22.0, 38.0, 50.0):
        window(mx - 1.95, my, zz, 0.5, 1.6, (-1, 0), 'rect')

# ------------------------------------------------------------------ the courtyard
AY0, AY1 = -42.0, 0.0
IX, IY0, IY1 = 24.0, -36.0, -6.0                                     # the inner court
box(marble, -IX, IY0, IX, IY1, 0.0, 0.15)
for x0, y0, x1, y1 in ((HX0, AY0, HX1, AY0 + 1.0), (HX0, AY0 + 1.0, HX0 + 1.0, AY1), (HX1 - 1.0, AY0 + 1.0, HX1, AY1)):    # the outer wall
    box(stone, x0, y0, x1, y1, 0.0, 8.0)
for x0, y0, x1, y1 in ((-IX, IY0 - 0.5, IX, IY0 + 0.5), (-IX - 0.5, IY0, -IX + 0.5, IY1), (IX - 0.5, IY0, IX + 0.5, IY1)):  # the inner arcade
    box(stone, x0, y0, x1, y1, 0.0, 8.0)
box(stone, -IX, IY1 - 0.5, IX, IY1 + 0.5, 0.0, 11.0)               # the latecomers' portico, taller
box(shade, HX0, AY0, HX1, IY0, 8.0, 8.6)
box(shade, HX0, IY0, -IX, AY1, 8.0, 8.6)
box(shade, IX, IY0, HX1, AY1, 8.0, 8.6)
box(shade, -IX - 0.4, IY1 - 0.4, IX + 0.4, AY1, 11.0, 11.6)
for k in range(10):
    x = -27.0 + 6.0 * k
    dome(x, -39.0, 8.6, 2.6, lift=0.9)
    dome(x, -3.0, 11.6, 2.7, lift=0.9)
    window(x, IY0 + 0.5, 0.0, 4.2, 6.2, (0, 1))
    window(x, IY1 - 0.5, 0.0, 4.4, 8.8, (0, 1))
    window(x, AY0, 2.5, 1.4, 2.6, (0, -1), 'rect')
for k in range(5):
    y = -33.0 + 6.0 * k
    for sx in (-1, 1):
        dome(sx * 27.0, y, 8.6, 2.6, lift=0.9)
        window(sx * IX, y, 0.0, 4.2, 6.2, (-sx, 0))
    window(HX0, y, 2.5, 1.4, 2.6, (-1, 0), 'rect')
box(stone, -5.0, AY0 - 1.6, 5.0, AY0 + 1.2, 0.0, 13.5)              # the gate
box(shade, -5.4, AY0 - 2.0, 5.4, AY0 + 1.6, 13.5, 14.3)
window(0.0, AY0 - 1.6, 0.0, 4.2, 10.0, (0, -1))
for k in range(9):
    x = -4.4 + 1.1 * k
    box(stone, x - 0.3, AY0 - 1.8, x + 0.3, AY0 + 1.4, 14.3, 15.3)
# the marble fountain
FX, FYC = 0.0, -21.0
prism(marble, ngon(FX, FYC, 3.4, 8, math.radians(22.5)), 0.0, 1.2)
prism(marble, ngon(FX, FYC, 1.2, 8, math.radians(22.5)), 1.2, 2.4)
cylinder('fountainwater', M['water'], 2.9 * S, 0.1 * S, P(FX, FYC, 1.15), segs=8)

finish('stone', stone, M['slStone'], smooth_sides=False)
finish('stoneShade', shade, M['slShade'], smooth_sides=False)
finish('marble', marble, M['slMarble'], smooth_sides=False)
for k, (x, y, z, r, lift, drum) in enumerate(DOMES):
    if drum:
        cylinder(f'domedrum{k}', M['slStone'], r * S, drum * S, P(x, y, z), segs=16)
    lathe(f'dome{k}', M['slLead'], [(r * math.cos(math.radians(a)) * S, r * lift * math.sin(math.radians(a)) * S) for a in range(0, 91, 10)],
          P(x, y, z + drum), segs=24, smooth=True)
windows('windows', M['slDark'], WIN, depth=0.5 * S)
blob_cloud('gilt', M['gold'], GOLD, subdivisions=2)

# ------------------------------------------------------------------ the gardens round it
paving_strip('approach', 0.0, (AY0 - 2.0) * S, 0.0, (-RC + 1.0) * S, 9.0 * S, tile=1.5 * S, gap=0.12 * S)
LEAF, DARK = [], []
for k in range(40):
    a = rng.uniform(0, 2 * math.pi)
    r = rng.uniform(44.0, RC - 5.0)
    x, y = r * math.cos(a), OFF + r * math.sin(a)
    if abs(x) < 7.0 and y < -40.0:
        continue
    if HX0 - 7.0 < x < HX1 + 7.0 and AY0 - 4.0 < y < HY1 + 5.0:
        continue
    if rng.random() < 0.4:
        cylinder(f'cyprtrunk{k}', M['trunk'], 0.3 * S, 1.5 * S, P(x, y, 0.0), segs=6)
        lathe(f'cypress{k}', M['leafDark'], [(1.3 * S, 0.0), (1.5 * S, 3.0 * S), (1.0 * S, 7.5 * S), (0.0, 11.0 * S)], P(x, y, 1.2), segs=10, smooth=True)
    else:
        cylinder(f'trunk{k}', M['trunk'], 0.4 * S, 5.0 * S, P(x, y, 0.0), segs=8)
        for j in range(5):
            q = P(x + rng.uniform(-2.0, 2.0), y + rng.uniform(-2.0, 2.0), 6.0 + rng.uniform(0.0, 2.5))
            LEAF.append(((q.x, q.y, q.z), rng.uniform(1.8, 2.7) * S, 0.85))
blob_cloud('leaves', M['leaf'], LEAF, subdivisions=2)

SC = 1.75 * S / 0.075 * 1.5
for k in range(18):
    if k < 8:
        x, y = rng.uniform(-20.0, 20.0), rng.uniform(-34.0, -8.0)
        if math.hypot(x - FX, y - FYC) < 4.5:
            continue
    else:
        x, y = rng.uniform(-4.0, 4.0), rng.uniform(-RC + 4.0, AY0 - 4.0)
    q = P(x, y, 0.15 if k < 8 else 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)

R = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('selimiye')
