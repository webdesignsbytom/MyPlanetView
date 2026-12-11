# Vaduz Castle in the high-quality look (hq.py), laid out in metres with the town to the south: the
# princes' castle on its ledge above the town, its tall keep with its steep hipped roof, the wings round
# the courtyard in white render over a stone base, their steep red-brown roofs, the windows with
# red-and-white striped shutters, the great round bastion at the front corner with its low conical
# roof and gun ports, the slim round tower at the other corner, the chapel's little turret with its
# onion; the rock below the ledge, the Prince's vineyard in rows on the slope, the forested mountainside
# rising behind with its firs; the valley road and a few of the town's houses; people. The ledge is far
# lower than the real one; St. Florin's spire and the snowy Alps are left out.
# Run: blender -b --factory-startup -P vaduz-castle.py -- vaduz-castle-1024.png 1024 vaduz-castle.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='grass')
rng = random.Random(1712)
S = 0.032
TURN = math.radians(-14.0)
R_EDGE = PLINTH_R - 0.04

M['render'] = material('vaduzRender', '#efebe2', 0.85, vary='#e3ded2', vary_scale=14, bump=0.07, bump_scale=220)
M['base'] = cavity(ashlar('vaduzBase', '#a7a194', '#7f7a70', '#b2ac9f', 1.1, 0.5, S, rough=0.85), 0.03, 0.4)
M['trim'] = cavity(material('vaduzTrim', '#cfc9bc', 0.7, vary='#c2bcae', vary_scale=24, bump=0.1, bump_scale=260), 0.015, 0.5)
M['roofTile'] = banded(material('vaduzTile', '#8c4a34', 0.7, vary='#77402d', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 0.314 / (0.5 * S), strength=0.3)
M['keepRoof'] = banded(material('vaduzKeepRoof', '#6f4434', 0.7, vary='#5e392b', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 0.314 / (0.5 * S), strength=0.3)
M['shutter'] = striped('vaduzShutter', ['#c62f2a', '#f3eee4'], 'DIAGONAL', 56.0, rough=0.5)
M['rock'] = layered('vaduzRock', ['#9c978c', '#aaa59a', '#8a857b', '#a29d91'], scale=5.0, distortion=6.0, bump=0.8, bump_scale=45.0, axis='Z')
M['slope'] = material('vaduzSlope', '#6e9a42', 0.85, vary='#5f8a38', vary_scale=5, bump=0.2, bump_scale=200)
M['forest'] = material('vaduzForest', '#4f7a34', 0.85, vary='#43692c', vary_scale=6, bump=0.25, bump_scale=200)
M['vine'] = material('vaduzVine', '#5f8f2f', 0.8, vary='#78a43a', vary_scale=30, bump=0.3, bump_scale=300)
M['court'] = masonry('vaduzCourt', '#bbb4a6', '#8d877b', scale=1.0 / (0.8 * S), rough=0.85, vary='#aea799')
M['road'] = material('vaduzRoad', '#6f6d6a', 0.8, vary='#666461', vary_scale=30, bump=0.1, bump_scale=300)
M['frame'] = material('vaduzFrame', '#f6f2ea', 0.5)
M['spire'] = material('vaduzSpire', '#5c5f63', 0.6, vary='#53565a', vary_scale=20, bump=0.1, bump_scale=200)
M['church'] = cavity(ashlar('florinStone', '#9f9584', '#7c7365', '#aa9f8e', 0.9, 0.45, S, rough=0.85), 0.03, 0.4)
HOUSE = [material(f'vaduzHouse{k}', c, 0.85, vary=v, vary_scale=16, bump=0.06, bump_scale=220) for k, (c, v) in enumerate((
    ('#f2eee5', '#e6e1d6'), ('#ecdcc0', '#dfcfb3'), ('#e3e6e0', '#d6d9d3'), ('#efd7c7', '#e2cab9')))]


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


def block(name, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
    return box(name, mat, P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) * S, (y1 - y0) * S, (z1 - z0) * S), bevel=bevel)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def interp(pts, x):
    if x <= pts[0][0]:
        return pts[0][1]
    for (xa, va), (xb, vb) in zip(pts, pts[1:]):
        if x <= xb:
            return va + (vb - va) * smooth((x - xa) / (xb - xa))
    return pts[-1][1]


WIN, SHUT = [], []


def shuttered(x, y, z, nx, ny, w=1.1, h=1.7):
    """A window with its red-and-white striped shutters folded back either side."""
    p = P(x, y, 0)
    WIN.append((p.x, p.y, G + z * S, w * S, h * S, (nx, ny), 'rect'))
    tx_, ty_ = -ny, nx
    for s in (-1, 1):
        q = P(x + tx_ * s * (w * 0.5 + 0.38) + nx * 0.05, y + ty_ * s * (w * 0.5 + 0.38) + ny * 0.05, 0)
        SHUT.append((q.x, q.y, G + (z - 0.05) * S, 0.62 * S, (h + 0.1) * S, (nx, ny), 'rect'))


BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ the ground: the valley, the rock below the ledge, the vineyard's slope, the mountainside behind
LZ = 18.0                                                             # the ledge's level
DROP_W = [(-36.0, 24.0), (-20.0, 22.0), (-10.0, 8.0), (40.0, 8.0)]   # how wide the fall from the ledge is: the vineyard's gentle slope on the left


def hill_m(x, y):
    w = interp(DROP_W, x)
    ledge = LZ * smooth((y - (-17.0 - w)) / w)
    mount = 26.0 * smooth((y - 15.0) / 28.0)
    return ledge + mount


def hill_rim(x, y):
    return smooth((PLINTH_R * 0.985 - math.hypot(x * S, y * S)) / 0.35)


def ground(x, y):
    return hill_m(x, y) * hill_rim(x, y)


def H(x, y):
    return ground(x / S, y / S) * S - 0.002


def pick(z, nz, x, y):
    mx, my = x / S, y / S
    if z < 0.4 * S:
        return 0
    if nz < 0.6 and mx > -14.0 and my < -10.0:
        return 2
    if my > 16.0:
        return 3
    return 1


terrain('ground', H, [M['grass'], M['slope'], M['rock'], M['forest']], pick, rings=210, segs=600)
ROAD = [(-14.0, -36.5), (60.0, -33.0), (60.0, -28.0), (-14.0, -31.5)]            # the valley road
slab('road', M['road'], [(x * S, y * S) for x, y in ROAD], G - 0.001, G + 0.12 * S)

# ------------------------------------------------------------------ the castle on its ledge
CX0, CX1, CY0, CY1 = -16.0, 18.0, -14.0, 16.0                       # the courtyard's frame
bm = bmesh.new()
add_prism(bm, [bm.verts.new(P(x, y, LZ - 6.0)) for x, y in ((CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1))],
          [bm.verts.new(P(x, y, LZ + 0.15)) for x, y in ((CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1))])
finish('courtyard', bm, M['court'], smooth_sides=False)


def wing(name, x0, x1, y0, y1, top, rise, along, base_drop=6.0):
    block(name + 'Base', M['base'], x0 - 0.25, x1 + 0.25, y0 - 0.25, y1 + 0.25, LZ - base_drop, LZ + 3.0)
    block(name, M['render'], x0, x1, y0, y1, LZ + 3.0, LZ + top)
    block(name + 'Eaves', M['trim'], x0 - 0.2, x1 + 0.2, y0 - 0.2, y1 + 0.2, LZ + top - 0.4, LZ + top)
    gable_roof(name + 'Roof', M['roofTile'], x0 * S, x1 * S, y0 * S, y1 * S, G + (LZ + top) * S, rise * S, over=0.5 * S, along=along)


wing('southWing', -14.0, 18.0, -14.0, -6.0, 15.0, 7.0, 'x', base_drop=9.0)
wing('eastWing', 11.0, 18.0, -6.0, 16.0, 15.0, 6.0, 'y')
wing('northWing', -14.0, 11.0, 10.0, 16.0, 13.0, 5.5, 'x')
for f, z in enumerate((LZ + 6.5, LZ + 10.5)):                       # the south wing's windows towards the town
    for i in range(9):
        x = -10.5 + i * 3.4
        shuttered(x, -14.04, z, 0, -1)
for f, z in enumerate((LZ + 6.5, LZ + 10.5)):                       # and the north wing's west end
    for v in (11.8, 14.2):
        shuttered(-14.04, v, z, -1, 0, w=0.9)
# the keep: tall, with little windows and a steep hipped roof
KX0, KX1, KY0, KY1 = -9.0, 3.0, -3.0, 9.0
block('keepBase', M['base'], KX0 - 0.3, KX1 + 0.3, KY0 - 0.3, KY1 + 0.3, LZ - 1.0, LZ + 2.0)
block('keep', M['render'], KX0, KX1, KY0, KY1, LZ + 2.0, LZ + 30.0)
block('keepEaves', M['trim'], KX0 - 0.3, KX1 + 0.3, KY0 - 0.3, KY1 + 0.3, LZ + 29.6, LZ + 30.0)
hip_roof('keepRoof', M['keepRoof'], (KX0 + KX1) / 2 * S, (KY0 + KY1) / 2 * S, G + (LZ + 30.0) * S, (KX1 - KX0) * S, (KY1 - KY0) * S, 9.0 * S, over=0.7 * S)
KW = []
for nx, ny, xs, ys in ((0, -1, ((KX0 + KX1) / 2 - 2.5, (KX0 + KX1) / 2 + 2.5), (KY0 - 0.04,)), (-1, 0, (KX0 - 0.04,), ((KY0 + KY1) / 2 - 2.5, (KY0 + KY1) / 2 + 2.5))):
    for z in (LZ + 17.0, LZ + 21.5, LZ + 26.0):
        for x in xs:
            for y in ys:
                p = P(x, y, 0)
                KW.append((p.x, p.y, G + z * S, 0.8 * S, 1.4 * S, (nx, ny), 'rect'))
glazed('keepWindows', KW, M['frame'], depth=0.25 * S, bars=False)
# the great round bastion at the front corner, and the slim round tower at the other
RX, RY, RR = -17.0, -11.0, 8.0
cylinder('rondellBase', M['base'], (RR + 0.4) * S, 13.0 * S, P(RX, RY, LZ - 11.0), segs=56)
cylinder('rondell', M['render'], RR * S, 9.5 * S, P(RX, RY, LZ + 2.0), segs=56)
annulus('rondellCordon', M['trim'], (RR + 0.25) * S, (RR - 0.3) * S, G + (LZ + 2.0) * S, G + (LZ + 2.6) * S, segs=56, center=(RX * S, RY * S))
annulus('rondellEaves', M['trim'], (RR + 0.2) * S, (RR - 0.3) * S, G + (LZ + 11.1) * S, G + (LZ + 11.5) * S, segs=56, center=(RX * S, RY * S))
lathe('rondellRoof', M['roofTile'], [((RR + 0.7) * S, 0.0), ((RR + 0.7) * S, 0.3 * S), (0.4 * S, 5.2 * S), (0.0, 5.3 * S)], P(RX, RY, LZ + 11.4), segs=56)
GP = []
for k in range(7):
    a = math.radians(160 + k * 22)
    p = P(RX + (RR + 0.02) * math.cos(a), RY + (RR + 0.02) * math.sin(a), 0)
    GP.append((p.x, p.y, G + (LZ + 4.5) * S, 0.9 * S, 0.9 * S, (math.cos(a), math.sin(a)), 'round'))
    if k % 2 == 0:
        shuttered(RX + (RR + 0.02) * math.cos(a), RY + (RR + 0.02) * math.sin(a), LZ + 7.5, math.cos(a), math.sin(a), w=1.0, h=1.5)
windows('gunPorts', M['shadow'], GP, depth=0.25 * S)
TX_, TY_, TR = 18.5, -14.5, 3.6
cylinder('cornerTowerBase', M['base'], (TR + 0.3) * S, 12.0 * S, P(TX_, TY_, LZ - 9.0), segs=36)
cylinder('cornerTower', M['render'], TR * S, 16.0 * S, P(TX_, TY_, LZ + 3.0), segs=36)
lathe('cornerTowerRoof', M['roofTile'], [((TR + 0.5) * S, 0.0), ((TR + 0.5) * S, 0.25 * S), (0.3 * S, 7.0 * S), (0.0, 7.1 * S)], P(TX_, TY_, LZ + 19.0), segs=36)
cylinder('cornerTowerFinial', M['gold'], 0.08 * S, 1.6 * S, P(TX_, TY_, LZ + 26.0), segs=8)
for z in (LZ + 9.0, LZ + 14.0):
    for a in (math.radians(215), math.radians(265)):
        shuttered(TX_ + (TR + 0.02) * math.cos(a), TY_ + (TR + 0.02) * math.sin(a), z, math.cos(a), math.sin(a), w=0.9, h=1.4)
# the chapel's turret on the east wing's ridge, with its onion
block('chapelTurret', M['render'], 13.4, 15.6, 2.0, 4.2, LZ + 17.0, LZ + 23.5)
p = P(13.36, 3.1, 0)
windows('chapelBelfry', M['shadow'], [(p.x, p.y, G + (LZ + 20.6) * S, 0.9 * S, 1.8 * S, (-1, 0), 'round')], depth=0.2 * S)
lathe('chapelOnion', M['copperGreen'], [(1.4 * S, 0.0), (1.6 * S, 0.7 * S), (1.2 * S, 1.6 * S), (0.35 * S, 2.4 * S), (0.15 * S, 3.1 * S), (0.0, 3.3 * S)], P(14.5, 3.1, LZ + 23.5), segs=24, smooth=True)
cylinder('chapelCross', M['gold'], 0.06 * S, 1.4 * S, P(14.5, 3.1, LZ + 26.7), segs=8)
# a gate through the south wing's west end
p = P(-11.0, -14.25, 0)
windows('gate', M['door'], [(p.x, p.y, G + LZ * S, 2.6 * S, 3.6 * S, (0, -1), 'round')], depth=0.3 * S)
windows('gateFrame', M['trim'], [(p.x, p.y, G + (LZ - 0.2) * S, 3.4 * S, 4.2 * S, (0, -1), 'round')], depth=0.2 * S)
glazed('castleWindows', WIN, M['frame'], depth=0.25 * S)
windows('shutters', M['shutter'], SHUT, depth=0.3 * S)

# ------------------------------------------------------------------ the Prince's vineyard in rows on the slope
VINE = []
for r in range(14):
    y = -40.0 + r * 1.9
    x = -40.0
    while x < -13.0:
        if math.hypot(x * S, y * S) < R_EDGE - 0.06:
            g = ground(x, y)
            if 1.0 < g < LZ - 1.5:
                VINE.append((tuple(P(x, y, g + 0.6)), 0.62 * S, 1.2))
        x += 0.45
blob_cloud('vineyard', M['vine'], VINE, subdivisions=1)

BUSH = []                                                            # bushes clinging to the rock below the ledge
tries = 0
while len(BUSH) < 40 and tries < 6000:
    tries += 1
    x, y = rng.uniform(-14.0, 46.0), rng.uniform(-30.0, -15.0)
    if math.hypot(x * S, y * S) > R_EDGE - 0.06:
        continue
    g = ground(x, y)
    if not 2.0 < g < LZ - 2.0:
        continue
    r = rng.uniform(1.0, 1.7)
    BUSH.append((tuple(P(x, y, g + r * 0.3)), r * S, 0.75))
blob_cloud('bushes', M['leafDark'], BUSH, subdivisions=1)

# ------------------------------------------------------------------ the forest behind: firs on the mountainside; trees at the rock's foot
placed, tries = 0, 0
while placed < 70 and tries < 8000:
    tries += 1
    x, y = rng.uniform(-46.0, 46.0), rng.uniform(17.0, 46.0)
    if math.hypot(x * S, y * S) > R_EDGE - 0.1:
        continue
    g = ground(x, y)
    if g < 3.0:
        continue
    c = P(x, y, g - 0.4)
    fir(f'fir{placed}', c.x, c.y, h=rng.uniform(10.0, 14.0) * S, r=rng.uniform(2.4, 3.2) * S, z=c.z, mat=rng.choice(('leafDark', 'leafDark', 'leaf')))
    placed += 1
for k, (x, y) in enumerate(((22.0, -28.0), (28.0, -22.0), (-6.0, -27.0), (33.0, -12.0), (36.0, -4.0), (-30.0, 10.0), (-36.0, 2.0), (26.0, 4.0), (30.0, 10.0))):
    if math.hypot(x * S, y * S) > R_EDGE - 0.1:
        continue
    g = ground(x, y)
    c = P(x, y, g - 0.3)
    tree(f'tree{k}', c.x, c.y, h=rng.uniform(7.0, 9.0) * S, r=rng.uniform(2.4, 3.0) * S, mat=rng.choice(('leaf', 'leafDark')), z=c.z)

# ------------------------------------------------------------------ the town below: a few houses along the road
HW = []
for k, (x0, x1, y0, y1, hh) in enumerate(((-4.0, 3.5, -42.5, -37.5, 8.0), (5.0, 12.0, -42.0, -37.0, 9.0), (-13.0, -6.0, -42.5, -37.5, 7.5), (14.0, 20.5, -40.5, -35.5, 8.5), (22.0, 28.0, -38.5, -33.5, 7.5))):
    if max(math.hypot(xx * S, yy * S) for xx in (x0, x1) for yy in (y0, y1)) > R_EDGE - 0.03:
        continue
    block(f'house{k}', HOUSE[k % len(HOUSE)], x0, x1, y0, y1, -0.3, hh)
    gable_roof(f'houseRoof{k}', M['roofTile'], x0 * S, x1 * S, y0 * S, y1 * S, G + hh * S, (y1 - y0) * 0.45 * S, over=0.35 * S, along='x')
    n = max(2, int((x1 - x0) / 2.3))
    for f in range(int(hh / 3.0)):
        for i in range(n):
            p = P(x0 + (x1 - x0) * (i + 0.5) / n, y0 - 0.04, 0)
            HW.append((p.x, p.y, G + (f * 3.0 + 0.9) * S, 1.0 * S, 1.6 * S, (0, -1), 'rect'))
glazed('townWindows', HW, M['frame'], depth=0.25 * S)

# ------------------------------------------------------------------ people in the courtyard and on the road
for k, (x, y, z) in enumerate(((4.0, -2.0, LZ + 0.15), (7.0, 6.0, LZ + 0.15), (-4.0, 11.5, LZ + 0.15), (-20.0, -36.0, 0.12), (-2.0, -34.0, 0.12), (12.0, -31.5, 0.12), (17.0, -32.5, 0.12))):
    c = P(x, y, z)
    person(f'p{k}', c.x, c.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green', 'white', 'denim')[k % 6], z=c.z, scale=0.7)

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('vaduz-castle')
