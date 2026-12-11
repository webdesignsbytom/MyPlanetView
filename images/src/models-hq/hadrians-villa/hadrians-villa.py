# Hadrian's Villa at Tivoli in the high-quality look (hq.py), laid out in metres (the pool drawn
# shorter than its 119 metres): the Canopus, the long pool with its rounded end, edged in white marble
# and set in travertine paving; round its rounded end the famous colonnade of marble columns joined in
# turn by flat lintels and by arches, mirrored in the water; down one long side a straight colonnade
# under its architrave, down the other the stumps of the columns that stood there; behind, the ruins of
# the villa's brick halls, their broken walls and arches, among cypresses and stone pines; olives at the
# front, people on the paving. The statues that stand round the pool are left out (we draw only
# scanned statues).
# Run: blender -b --factory-startup -P hadrians-villa.py -- hadrians-villa-1024.png 1024 hadrians-villa.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='lawn')
rng = random.Random(134)
S = 0.0272              # metres to the tile's units
RC = 1.48 / S

M['hvMarble'] = cavity(material('hvMarble', '#f1ede4', 0.45, vary='#e4ded2', vary_scale=30, bump=0.08, bump_scale=200), 0.012, 0.6)
M['hvTrav'] = ashlar('hvTrav', '#e6dcc4', '#bfb196', '#dccfb2', 1.6, 0.8, S, rough=0.85)
M['hvBrick'] = cavity(material('hvBrick', '#a8674e', 0.9, vary='#8f5843', vary_scale=25, bump=0.5, bump_scale=500), 0.02, 0.55)
M['hvBrickTop'] = material('hvBrickTop', '#8f8a62', 0.9, vary='#7c7a52', vary_scale=30, bump=0.5, bump_scale=300)
M['hvWater'] = material('hvWater', '#4c9798', 0.06, vary='#58a3a3', vary_scale=3, bump=0.02, bump_scale=40, coat=0.7)
M['hvOlive'] = material('hvOlive', '#8a9a62', 0.8, vary='#7c8c56', vary_scale=20, bump=0.4, bump_scale=90)
M['hvPine'] = material('hvPine', '#3f6a33', 0.8, vary='#4a7a3c', vary_scale=18, bump=0.4, bump_scale=90)


def P(x, y, z):
    return Vector((x * S, y * S, G + z * S))


BEFORE = set(bpy.data.objects)
MARBLE, BRICK, MOSS = bmesh.new(), bmesh.new(), bmesh.new()
DARK = []
Y0, YC, RP = -32.0, 18.0, 9.0       # the pool's square end, where its rounded end begins, its half width
H = 9.6                             # the columns' height


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def outline(r, n=40, y_from=Y0):
    """The pool's outline grown by r: the straight sides from y_from, the half circle at the end."""
    pts = [(-r, y_from), (r, y_from)]
    pts += [(r * math.cos(t), YC + r * math.sin(t)) for t in [math.pi * k / n for k in range(n + 1)]]
    return pts


# ------------------------------------------------------------------ the pool, its marble kerb, the travertine paving
slab('paving', M['hvTrav'], [(x * S, y * S) for x, y in outline(RP + 7.5, y_from=Y0 - 7.0)], G - 0.003, G + 0.25 * S, margin=0.05)
slab('kerb', M['hvMarble'], [(x * S, y * S) for x, y in outline(RP + 1.0, y_from=Y0 - 1.0)], G - 0.003, G + 0.65 * S, margin=0.05)
slab('pool', M['hvWater'], [(x * S, y * S) for x, y in outline(RP)], G - 0.002, G + 0.78 * S, margin=0.06)


def lintel(bm, a, b, z, depth=1.1, h=1.0):
    """A flat stone beam from column top a to column top b."""
    ux, uy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(ux, uy)
    nx, ny = -uy / L * depth / 2, ux / L * depth / 2
    ex, ey = ux / L * 0.6, uy / L * 0.6
    pts = [(a[0] - ex - nx, a[1] - ey - ny), (b[0] + ex - nx, b[1] + ey - ny), (b[0] + ex + nx, b[1] + ey + ny), (a[0] - ex + nx, a[1] - ey + ny)]
    add_prism(bm, [bm.verts.new(P(x, y, z)) for x, y in pts], [bm.verts.new(P(x, y, z + h)) for x, y in pts])


def arch(bm, a, b, z, depth=1.1, band=1.0, n=16):
    """An arch springing from column top a to column top b: a half ring of stone in their plane."""
    cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    ux, uy = (b[0] - a[0]) / 2, (b[1] - a[1]) / 2
    r = math.hypot(ux, uy)
    ux, uy = ux / r, uy / r
    nx, ny = -uy * depth / 2, ux * depth / 2
    rings = []
    for rr in (r - 0.15, r - 0.15 + band):
        rings.append([(cx - ux * rr * math.cos(math.pi * k / n), cy - uy * rr * math.cos(math.pi * k / n), z + rr * math.sin(math.pi * k / n)) for k in range(n + 1)])
    for k in range(n):
        quad = [rings[0][k], rings[0][k + 1], rings[1][k + 1], rings[1][k]]
        f = [bm.verts.new(P(x + nx, y + ny, zz)) for x, y, zz in quad]
        g = [bm.verts.new(P(x - nx, y - ny, zz)) for x, y, zz in quad]
        add_prism(bm, f, g)


# ------------------------------------------------------------------ the rounded end's colonnade: lintels and arches in turn
NCOL = 8
RCOL = RP + 0.3
tops = []
for i in range(NCOL):
    t = math.pi * (i + 0.5) / NCOL
    x, y = RCOL * math.cos(t), YC + RCOL * math.sin(t)
    q = P(x, y, 0.65)
    column(f'curveCol{i}', M['hvMarble'], q.x, q.y, q.z, H * S, 0.42 * S, segs=14)
    box3(MARBLE, x - 0.75, y - 0.75, x + 0.75, y + 0.75, 0.6, 1.0)
    tops.append((x, y))
for i in range(NCOL - 1):
    if i % 2 == 0:
        lintel(MARBLE, tops[i], tops[i + 1], H + 0.65)
    else:
        arch(MARBLE, tops[i], tops[i + 1], H + 0.65)

# ------------------------------------------------------------------ the long sides: a colonnade under its architrave, and broken stumps
SIDE_Y = [Y0 + 3.0 + k * 5.2 for k in range(12) if Y0 + 3.0 + k * 5.2 < YC - 2.0]
for k, y in enumerate(SIDE_Y):
    q = P(-RP - 2.6, y, 0.25)
    column(f'sideCol{k}', M['hvMarble'], q.x, q.y, q.z, (H - 0.5) * S, 0.4 * S, segs=14)
    box3(MARBLE, -RP - 3.3, y - 0.7, -RP - 1.9, y + 0.7, 0.2, 0.5)
box3(MARBLE, -RP - 3.2, SIDE_Y[0] - 0.8, -RP - 2.0, SIDE_Y[-1] + 0.8, H - 0.25, H + 0.7)
box3(MARBLE, -RP - 3.4, SIDE_Y[0] - 1.0, -RP - 1.8, SIDE_Y[-1] + 1.0, H + 0.7, H + 1.1)
for k, y in enumerate(SIDE_Y):
    hh = rng.choice((0.8, 1.6, 2.6, 3.4, 1.2, 4.8))
    q = P(RP + 2.6, y + 1.3, 0.25)
    cylinder(f'stump{k}', M['hvMarble'], 0.42 * S, hh * S, q, segs=14, r2=0.4 * S)
    box3(MARBLE, RP + 1.9, y + 0.6, RP + 3.3, y + 2.0, 0.2, 0.5)

# ------------------------------------------------------------------ the brick ruins behind and beside
def ruin(x0, y0, x1, y1, z1, arches=0, along='x', rough=2.2):
    """A broken brick wall: its top ragged and sloping where it has crumbled (a smoothed random walk,
    lower towards its ends), a few arched openings right through it."""
    L = (x1 - x0) if along == 'x' else (y1 - y0)
    n = max(3, int(L / 0.9))
    hs, h = [], z1 - rng.uniform(0.0, rough)
    for k in range(n + 1):
        h += rng.uniform(-1.0, 1.0) * rough * 0.5
        h = min(z1, max(z1 - rough * 2.2, h))
        if rng.random() < 0.08:
            h -= rough * 1.2
        hs.append(h)
    hs = [(hs[max(0, k - 1)] + 2 * hs[k] + hs[min(n, k + 1)]) / 4 for k in range(n + 1)]
    for k in (0, n):
        hs[k] -= rough * 0.8
    for k in range(n):
        u0, u1 = k / n, (k + 1) / n
        if along == 'x':
            xa, xb = x0 + (x1 - x0) * u0, x0 + (x1 - x0) * u1
            base = [(xa, y0), (xb, y0), (xb, y1), (xa, y1)]
            top = [hs[k], hs[k + 1], hs[k + 1], hs[k]]
        else:
            ya, yb = y0 + (y1 - y0) * u0, y0 + (y1 - y0) * u1
            base = [(x0, ya), (x1, ya), (x1, yb), (x0, yb)]
            top = [hs[k], hs[k], hs[k + 1], hs[k + 1]]
        add_prism(BRICK, [BRICK.verts.new(P(x, y, -0.2)) for x, y in base], [BRICK.verts.new(P(x, y, zz)) for (x, y), zz in zip(base, top)])
    for j in range(arches):                             # openings right through the wall
        u = (j + 0.5) / arches
        if along == 'x':
            q = P(x0 + (x1 - x0) * u, (y0 + y1) / 2, 0.0)
            DARK.append((q.x, q.y, q.z, 3.2 * S, min(6.0, z1 - 3.0) * S, (0.0, -1.0), 'round'))
        else:
            q = P((x0 + x1) / 2, y0 + (y1 - y0) * u, 0.0)
            DARK.append((q.x, q.y, q.z, 3.2 * S, min(6.0, z1 - 3.0) * S, (1.0, 0.0), 'round'))


ruin(-30.0, 36.0, 30.0, 38.0, 11.0, arches=5, rough=2.8)
ruin(-28.0, 38.0, -26.0, 44.0, 9.0, along='y', rough=2.4)
ruin(26.0, 38.0, 28.0, 44.0, 9.0, along='y', rough=2.4)
ruin(-38.0, 6.0, -36.0, 26.0, 7.5, arches=3, along='y')
ruin(-38.0, 26.0, -22.0, 28.0, 6.5, rough=2.6)
ruin(36.0, -2.0, 38.0, 18.0, 6.0, arches=2, along='y')
ruin(26.0, 18.0, 38.0, 20.0, 5.0, rough=2.0)
ruin(-44.0, -20.0, -42.0, -6.0, 4.5, along='y', rough=1.6)
ruin(40.0, -26.0, 42.0, -14.0, 3.8, along='y', rough=1.4)

# ------------------------------------------------------------------ cypresses, stone pines, olives, people
for k, (x, y) in enumerate(((-46.0, 6.0), (-45.0, 14.0), (24.0, -14.0), (24.0, -6.0), (24.0, 2.0), (-19.0, 31.0), (19.0, 31.0), (-14.0, 44.0), (14.0, 44.0))):
    if math.hypot(x, y) < RC - 4.0:
        q = P(x, y, 0.0)
        cypress(f'cyp{k}', q.x, q.y, h=rng.uniform(12.0, 15.0) * S, r=1.6 * S)
CROWNS = []
for k, (x, y) in enumerate(((-40.0, 20.0), (39.0, 27.0), (-6.0, 45.0))):
    if math.hypot(x, y) > RC - 6.0:
        continue
    q = P(x, y, 0.0)
    cylinder(f'pineTrunk{k}', M['trunk'], 0.35 * S, 12.0 * S, q, segs=8, r2=0.25 * S)
    for j in range(9):
        a = 2 * math.pi * j / 9
        CROWNS.append((P(x + 3.6 * math.cos(a), y + 3.6 * math.sin(a), 12.6).to_tuple(), 3.0 * S, 0.45))
    CROWNS.append((P(x, y, 13.2).to_tuple(), 3.2 * S, 0.45))
blob_cloud('pines', M['hvPine'], CROWNS)
OLIVES = []
for k in range(16):
    x, y = rng.choice((-1, 1)) * rng.uniform(22.0, 46.0), rng.uniform(-46.0, -20.0)
    if math.hypot(x, y) > RC - 4.0:
        continue
    q = P(x, y, 0.0)
    cylinder(f'oliveTrunk{k}', M['trunk'], 0.35 * S, 2.6 * S, q, segs=8, r2=0.25 * S)
    for j in range(4):
        OLIVES.append((P(x + rng.uniform(-1.4, 1.4), y + rng.uniform(-1.4, 1.4), 3.4 + rng.uniform(-0.3, 0.6)).to_tuple(), rng.uniform(1.5, 2.1) * S, 0.7))
blob_cloud('olives', M['hvOlive'], OLIVES)
SC = 1.75 * S / 0.075 * 1.5
for k in range(20):
    side = rng.choice((-1, 1))
    x, y = side * rng.uniform(RP + 4.0, RP + 6.8), rng.uniform(Y0 - 5.0, YC)
    if rng.random() < 0.25:
        x, y = rng.uniform(-RP - 5.0, RP + 5.0), rng.uniform(Y0 - 6.5, Y0 - 2.5)
    if math.hypot(x, y) > RC - 3.0:
        continue
    q = P(x, y, 0.25)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.001)

finish('marble', MARBLE, M['hvMarble'], smooth_sides=False)
finish('brick', BRICK, M['hvBrick'], smooth_sides=False)
windows('openings', M['shadow'], DARK, depth=2.4 * S)

R = Matrix.Rotation(math.radians(-6.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('hadrians-villa')
