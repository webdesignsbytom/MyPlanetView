# Ayutthaya in the high-quality look (hq.py), laid out in metres: Wat Phra Si Sanphet's three great
# chedis in their row, bell-shaped in the Sri Lankan way, of brick whose grey stucco has weathered away
# in patches: each on its stepped square base with a steep stair porch on every side, the bell, the
# square throne and the ringed spire above; the ruined brick walls and the stumps of the columns of the
# wihan halls, the little chedis round about, the lawns and the big trees; and behind them the Wihan
# Phra Mongkhon Bophit, white under its tiers of red and green roofs with their gilded finials.
# Run: blender -b --factory-startup -P ayutthaya.py -- ayutthaya-1024.png 1024 ayutthaya.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(1491)
M['ayStupa'] = material('ayStupa', '#8e857a', 0.9, vary='#9a5a42', vary_scale=5, bump=0.4, bump_scale=120)
M['ayBrick'] = banded(material('ayBrick', '#a45c41', 0.9, vary='#8e4c35', vary_scale=14, bump=0.35, bump_scale=200), 'Z', 300.0, 0.25)
M['ayBrickDark'] = material('ayBrickDark', '#7c6a5e', 0.9, vary='#94543d', vary_scale=8, bump=0.4, bump_scale=160)
M['ayWhite'] = material('ayWhite', '#f1ece2', 0.6, vary='#e6e0d4', vary_scale=20)
M['ayRoof'] = banded(material('ayRoof', '#c4452f', 0.55, vary='#b23d29', vary_scale=14, bump=0.1, bump_scale=200), 'Z', 300.0, 0.2)
M['ayRoofEdge'] = material('ayRoofEdge', '#2f7f52', 0.5)
M['ayDark'] = material('ayDark', '#2c2420', 0.7)
M['ayPath'] = material('ayPath', '#c9b89a', 0.85, vary='#bcaa8c', vary_scale=40, bump=0.2, bump_scale=300)

S = 0.0158              # metres to the tile's units
Z0 = G + 0.002
CX0, CY0 = 0.0, -6.0
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, Z0 + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def box(bm, x0, y0, x1, y1, z0, z1):
    prism(bm, [(min(x0, x1), min(y0, y1)), (max(x0, x1), min(y0, y1)), (max(x0, x1), max(y0, y1)), (min(x0, x1), max(y0, y1))], z0, z1)


BEFORE = set(bpy.data.objects)
stupa, brick, dark = bmesh.new(), bmesh.new(), bmesh.new()
WIN = []


def window(x, y, z, w, h, n, shape='rect'):
    q = P(x, y, z)
    WIN.append((q.x, q.y, q.z, w * S, h * S, n, shape))


def bell(name, x, y, z, scale, mat):
    """The bell, its rings, the square throne and the ringed spire (metres, times scale)."""
    s_ = scale
    prof = [(6.8, 0.0), (6.8, 0.8), (6.2, 0.8), (6.2, 1.5), (5.7, 1.5), (5.7, 2.2), (5.5, 2.3), (5.9, 3.4), (6.0, 4.6), (5.7, 6.4),
            (5.0, 8.0), (3.9, 9.4), (2.6, 10.4), (2.2, 10.8)]
    lathe(name, M[mat], [(r * s_ * S, h * s_ * S) for r, h in prof], P(x, y, z), segs=48, smooth=False)
    hz = z + 10.8 * s_
    box(stupa if mat == 'ayStupa' else brick, x - 2.4 * s_, y - 2.4 * s_, x + 2.4 * s_, y + 2.4 * s_, hz, hz + 1.7 * s_)   # the throne
    box(stupa if mat == 'ayStupa' else brick, x - 2.7 * s_, y - 2.7 * s_, x + 2.7 * s_, y + 2.7 * s_, hz + 1.7 * s_, hz + 2.2 * s_)
    rings = []
    zz = 0.0
    for k in range(9):
        r = 1.9 - 0.15 * k
        rings += [(r, zz), (r, zz + 0.5), (r - 0.2, zz + 0.55), (r - 0.2, zz + 0.95)]
        zz += 0.95
    rings += [(0.3, zz + 0.3), (0.12, zz + 3.6), (0.0, zz + 3.9)]
    lathe(name + 'Spire', M[mat], [(r * s_ * S, h * s_ * S) for r, h in rings], P(x, y, hz + 2.2 * s_), segs=24)


def chedi(name, x, y):
    # the stepped base and the four stair porches
    for k, (half, z0, z1) in enumerate(((11.5, 0.0, 1.4), (10.2, 1.4, 3.0), (8.6, 3.0, 7.6))):
        box(stupa, x - half, y - half, x + half, y + half, z0, z1)
    box(brick, x - 8.9, y - 8.9, x + 8.9, y + 8.9, 7.6, 8.2)
    for n in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        tx, ty = -n[1], n[0]
        # the porch at the top of each stair, with its little tiered roof
        cx, cy = x + n[0] * 10.4, y + n[1] * 10.4
        pts = [(cx + tx * u + n[0] * v, cy + ty * u + n[1] * v) for u, v in ((-2.8, -2.2), (2.8, -2.2), (2.8, 2.2), (-2.8, 2.2))]
        prism(stupa, pts, 0.0, 11.0)
        for j in range(3):
            pts = [(cx + tx * u + n[0] * v, cy + ty * u + n[1] * v) for u, v in ((-2.8 + j * 0.8, -2.2 + j * 0.6), (2.8 - j * 0.8, -2.2 + j * 0.6), (2.8 - j * 0.8, 2.2 - j * 0.6), (-2.8 + j * 0.8, 2.2 - j * 0.6))]
            prism(stupa, pts, 11.0 + j * 1.2, 12.2 + j * 1.2)
        lathe(f'{name}PorchTip{n[0]}{n[1]}', M['ayStupa'], [(0.9 * S, 0.0), (0.0, 3.6 * S)], P(cx, cy, 14.6), segs=12)
        window(cx + n[0] * 2.25, cy + n[1] * 2.25, 7.8, 1.6, 2.4, n, 'pointed')
        # the steep stair
        sx0, sy0 = cx + n[0] * 2.2, cy + n[1] * 2.2
        sx1, sy1 = cx + n[0] * 12.0, cy + n[1] * 12.0
        steps = 14
        for j in range(steps):
            f0, f1 = j / steps, (j + 1) / steps
            ax, ay = sx1 + (sx0 - sx1) * f0, sy1 + (sy0 - sy1) * f0
            bx, by = sx1 + (sx0 - sx1) * f1, sy1 + (sy0 - sy1) * f1
            pts = [(ax + tx * -1.5, ay + ty * -1.5), (bx + tx * -1.5, by + ty * -1.5), (bx + tx * 1.5, by + ty * 1.5), (ax + tx * 1.5, ay + ty * 1.5)]
            prism(brick, pts, 0.0, 7.8 * f1)
        for side in (-1, 1):                                      # its balustrades
            pts = [(sx1 + tx * side * 1.5, sy1 + ty * side * 1.5), (sx0 + tx * side * 1.5, sy0 + ty * side * 1.5),
                   (sx0 + tx * side * 2.0, sy0 + ty * side * 2.0), (sx1 + tx * side * 2.0, sy1 + ty * side * 2.0)]
            bm_ = bmesh.new()
            lo = [bm_.verts.new(P(px, py, 0.0)) for px, py in pts]
            hi = [bm_.verts.new(P(px, py, z)) for (px, py), z in zip(pts, (1.0, 8.6, 8.6, 1.0))]
            add_prism(bm_, lo, hi)
            finish(f'{name}Rail{n[0]}{n[1]}{side}', bm_, M['ayStupa'], smooth_sides=False)
    bell(name, x, y, 8.2, 1.0, 'ayStupa')


for k, x in enumerate((-27.0, 0.0, 27.0)):
    chedi(f'chedi{k}', x, 0.0)

# ------------------------------------------------------------------ the ruined walls, the wihans' columns, small chedis
for xa, ya, xb, yb in ((-48.0, -21.0, 48.0, -21.0), (-48.0, 21.0, -6.0, 21.0), (6.0, 21.0, 48.0, 21.0), (-48.0, -21.0, -48.0, 21.0), (48.0, -21.0, 48.0, -3.0), (48.0, 3.0, 48.0, 21.0)):
    L = math.hypot(xb - xa, yb - ya)
    n = int(L / 3.0)
    for j in range(n):
        f0, f1 = j / n, (j + 1) / n
        h = 1.6 + 0.9 * math.sin(j * 1.7) + rng.uniform(-0.4, 0.4)
        x0, y0 = xa + (xb - xa) * f0, ya + (yb - ya) * f0
        x1, y1 = xa + (xb - xa) * f1, ya + (yb - ya) * f1
        box(brick, min(x0, x1) - 0.45, min(y0, y1) - 0.45, max(x0, x1) + 0.45, max(y0, y1) + 0.45, 0.0, h)
for k, (x, y) in enumerate(((-40.0, -14.0), (-40.0, 14.0), (40.0, -14.0), (40.0, 14.0), (-13.5, -14.0), (13.5, -14.0), (-13.5, 14.0), (13.5, 14.0))):
    box(stupa, x - 2.8, y - 2.8, x + 2.8, y + 2.8, 0.0, 2.0)
    bell(f'small{k}', x, y, 2.0, 0.36, 'ayBrickDark')
# the wihan east of the chedis: its plinth, walls and rows of column stumps
box(brick, 54.0, -12.0, 92.0, 12.0, 0.0, 1.2)
for xa, ya, xb, yb in ((54.0, -12.0, 92.0, -11.0), (54.0, 11.0, 92.0, 12.0), (91.0, -12.0, 92.0, 12.0)):
    box(brick, xa, ya, xb, yb, 1.2, 1.2 + rng.uniform(2.2, 3.6))
COLS = []
for x in range(58, 90, 4):
    for y in (-7.0, -2.5, 2.5, 7.0):
        h = rng.uniform(2.0, 6.5)
        COLS.append((x, y, h))
for k, (x, y, h) in enumerate(COLS):
    cylinder(f'col{k}', M['ayBrick'], 0.75 * S, h * S, P(x, y, 1.2), segs=8)
# a wihan west of them too
box(brick, -92.0, -12.0, -54.0, 12.0, 0.0, 1.2)
for k, x in enumerate(range(-88, -56, 4)):
    for y in (-6.0, 6.0):
        cylinder(f'wcol{k}{y:.0f}', M['ayBrick'], 0.75 * S, rng.uniform(1.8, 5.0) * S, P(x, y, 1.2), segs=8)

# ------------------------------------------------------------------ the Wihan Phra Mongkhon Bophit behind
WX, WY = 0.0, -58.0
box(dark, WX - 12.5, WY - 30.0, WX + 12.5, WY + 30.0, 0.0, 1.6)
bm_ = bmesh.new()
add_prism(bm_, [bm_.verts.new(P(WX + u, WY + v, 1.6)) for u, v in ((-10.5, -27.0), (10.5, -27.0), (10.5, 27.0), (-10.5, 27.0))],
          [bm_.verts.new(P(WX + u, WY + v, 11.0)) for u, v in ((-10.5, -27.0), (10.5, -27.0), (10.5, 27.0), (-10.5, 27.0))])
finish('wihanWalls', bm_, M['ayWhite'], smooth_sides=False)
for k, z in enumerate((5.0, 8.4)):
    for side in (-1, 1):
        for j in range(6):
            window(WX + side * 10.5, WY - 22.0 + j * 8.8, z - 2.0, 1.6, 2.4, (side, 0), 'pointed')
for k, (over, z0, rise, w) in enumerate(((1.6, 11.0, 6.0, 25.0), (0.0, 15.6, 6.4, 18.0), (0.0, 20.4, 5.8, 11.5))):
    y0, y1 = WY - 27.0 - over - k * -3.0, WY + 27.0 + over - k * 3.0
    gable_roof(f'wihanRoof{k}', M['ayRoof'], P(WX - w / 2, 0, 0).x, P(WX + w / 2, 0, 0).x, P(0, y0, 0).y, P(0, y1, 0).y, G + z0 * S + 0.002, rise * S, over=0.3 * S, along='y')
    for sx in (-1, 1):
        bar(f'wihanEdge{k}{sx}', M['ayRoofEdge'], P(WX + sx * w / 2 * 1.0, y0, z0 + 0.1), P(WX + sx * w / 2 * 1.0, y1, z0 + 0.1), 0.5 * S)
    for yy in (y0, y1):
        bar(f'wihanFinial{k}{yy:.0f}', M['gold'], P(WX, yy, z0 + rise + 0.2), P(WX, yy, z0 + rise + 2.8), 0.45 * S)
gable = [(-10.5, 11.0), (10.5, 11.0), (0.0, 17.0)]
for yy, nn in ((WY + 27.2, 1), (WY - 27.2, -1)):
    bm_ = bmesh.new()
    add_prism(bm_, [bm_.verts.new(P(WX + u, yy - nn * 0.6, z)) for u, z in gable], [bm_.verts.new(P(WX + u, yy, z)) for u, z in gable])
    finish(f'wihanGable{nn}', bm_, M['gold'], smooth_sides=False)
window(WX, WY + 27.25, 1.6, 3.2, 5.0, (0, 1), 'pointed')

finish('stupa', stupa, M['ayStupa'], smooth_sides=False)
finish('brick', brick, M['ayBrick'], smooth_sides=False)
finish('dark', dark, M['ayBrickDark'], smooth_sides=False)
windows('openings', M['ayDark'], WIN, depth=0.4 * S)

# ------------------------------------------------------------------ paths, big trees, people
slab('path', M['ayPath'], [P(x, y, 0).to_2d() for x, y in ((-60.0, 24.0), (60.0, 24.0), (60.0, 30.0), (-60.0, 30.0))], Z0 - 0.0015, Z0 + 0.0008)
slab('path2', M['ayPath'], [P(x, y, 0).to_2d() for x, y in ((-3.0, 21.0), (3.0, 21.0), (3.0, 75.0), (-3.0, 75.0))], Z0 - 0.0012, Z0 + 0.0011)
LEAF = []
for k, (x, y) in enumerate(((-68.0, 40.0), (66.0, 42.0), (-78.0, -30.0), (78.0, -34.0), (-36.0, 50.0), (34.0, 52.0), (-58.0, -58.0), (60.0, -60.0), (-90.0, 20.0), (92.0, 24.0))):
    if rad(x, y) > RC - 9.0:
        continue
    cylinder(f'trunk{k}', M['trunk'], 0.8 * S, 7.0 * S, P(x, y, 0.0), segs=10, r2=0.55 * S)
    for j in range(9):
        q = P(x + rng.uniform(-4.5, 4.5), y + rng.uniform(-4.5, 4.5), 9.0 + rng.uniform(0.0, 3.5))
        LEAF.append(((q.x, q.y, q.z), rng.uniform(3.0, 4.4) * S, 0.8))
blob_cloud('trees', M['leafDark'], LEAF, subdivisions=2)
SC = 1.75 * S / 0.075 * 1.5
for k in range(18):
    x, y = rng.uniform(-60.0, 60.0), rng.uniform(22.0, 34.0)
    if k > 12:
        x, y = rng.uniform(-2.0, 2.0), rng.uniform(30.0, 70.0)
    q = P(x, y, 0.0)
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z)

R = Matrix.Rotation(math.radians(160.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('ayutthaya')
