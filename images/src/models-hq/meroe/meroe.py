# The Pyramids of Meroë in the high-quality look (hq.py), laid out in metres: the North Cemetery's
# steep Nubian pyramids of red-brown sandstone on their ridge, each built up in fine courses with the
# smooth bands along its corners, some whole to their points and many with their tops broken off; each
# with its little offering chapel against its east face, entered through a pylon with a corniced door;
# round them orange dunes drifting against their feet, scatters of black ironstone, flat-topped acacias,
# and visitors.
# Run: blender -b --factory-startup -P meroe.py -- meroe-1024.png 1024 meroe.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup(top='sand')
rng = random.Random(5780)
M['mrSand'] = material('mrSand', '#dd9a5a', 0.92, vary='#cf8a4b', vary_scale=4, bump=0.25, bump_scale=300)
M['mrSandLight'] = material('mrSandLight', '#e6ad70', 0.92, vary='#dc9d5f', vary_scale=4, bump=0.2, bump_scale=300)
M['mrGravel'] = material('mrGravel', '#6e4636', 0.9, vary='#57372c', vary_scale=40, bump=0.4, bump_scale=500)
M['mrStone'] = masonry('mrStone', '#94573a', '#6d3f29', scale=120.0, vary='#874e33')
M['mrStoneLight'] = masonry('mrStoneLight', '#a8673f', '#7c4a2e', scale=120.0, vary='#9a5c37')
M['mrBand'] = material('mrBand', '#a66b46', 0.75, vary='#985f3d', vary_scale=12, bump=0.2, bump_scale=200)
M['mrAcacia'] = material('mrAcacia', '#7d8f45', 0.85, vary='#6a7c3a', vary_scale=14, bump=0.35, bump_scale=90)
bpy.data.objects['turf'].data.materials[0] = M['mrSand']

S = 0.0322              # metres to the tile's units
CX0, CY0 = 0.0, 5.0
RC = (PLINTH_R - 0.006) / S


def P(x, y, z):
    return Vector(((x - CX0) * S, (y - CY0) * S, G + z * S))


def rad(x, y):
    return math.hypot(x - CX0, y - CY0)


def smooth(a, b, t):
    t = min(1.0, max(0.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def H(x, y):
    """The ground: the ridge the pyramids stand on, and dunes, falling to the base's edge."""
    ridge = 4.0 * math.exp(-((y - 12.0) / 24.0) ** 2)
    dunes = 1.7 * math.sin(x * 0.11 + y * 0.05) * math.sin(y * 0.09 + 0.8) + 0.8 * math.sin(x * 0.27 - y * 0.15)
    return max(0.0, ridge + dunes + 0.6) * (1.0 - smooth(0.82, 0.995, rad(x, y) / RC))


def gravel(x, y):
    return math.sin(x * 0.41 + 1.3) * math.sin(y * 0.37 - 0.4) + 0.5 * math.sin(x * 0.9 + y * 0.7) > 0.95


def pick(z, nz, xs, ys):
    x, y = xs / S + CX0, ys / S + CY0
    return 0



land = terrain('ground', lambda xs, ys: H(xs / S + CX0, ys / S + CY0) * S, [M['mrSand'], M['mrSandLight'], M['mrGravel']], pick, rings=110, segs=360)
BEFORE = set(bpy.data.objects)
ST, SL, BD = bmesh.new(), bmesh.new(), bmesh.new()


def box3(bm, x0, y0, x1, y1, z0, z1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


WIN = []


def win(x, y, z0, w, h, nx, ny, shape='rect'):
    q = P(x, y, z0)
    WIN.append((q.x, q.y, q.z, w * S, h * S, (nx, ny), shape))


#            x      y    base  height  kept (share of the height still standing)
PYRAMIDS = [(-35.0, 13.0, 9.0, 13.5, 0.82), (-24.0, 2.0, 11.0, 17.0, 1.0), (-24.0, 22.0, 8.0, 11.5, 0.74),
            (-12.0, 10.0, 14.0, 22.0, 1.0), (-3.0, -2.0, 8.0, 11.0, 0.66), (-1.0, 22.0, 12.0, 18.5, 0.88),
            (10.0, 6.0, 16.0, 26.0, 1.0), (24.0, 19.0, 10.0, 14.5, 0.8), (22.0, -6.0, 9.0, 12.5, 1.0),
            (34.0, 6.0, 11.0, 16.0, 0.78), (-32.0, -10.0, 6.0, 7.5, 0.55), (-14.0, 32.0, 9.0, 12.5, 0.7),
            (14.0, 30.0, 8.0, 11.0, 0.76)]
COURSE = 0.55
for n, (px, py, base, h, kept) in enumerate(PYRAMIDS):
    b = base / 2
    z0 = min(H(px + sx * b, py + sy * b) for sx in (-1, 1) for sy in (-1, 1)) - 0.6
    top = h * kept
    bm = SL if n % 3 == 1 else ST
    zc = z0
    i = 0
    while zc < z0 + top - 1e-6:
        z1 = min(zc + COURSE, z0 + top)
        w = b * (1.0 - (z1 - z0) / h) + 0.12
        box3(bm, px - w, py - w, px + w, py + w, zc, z1 + (0.0 if z1 >= z0 + top - 1e-6 else 0.001))
        zc = z1
        i += 1
    if kept >= 1.0:                                                              # the point
        w = b * (1.0 - top / h) + 0.12
        add_prism(BD, [BD.verts.new(P(px + u, py + v, z0 + top)) for u, v in ((-w, -w), (w, -w), (w, w), (-w, w))],
                  [BD.verts.new(P(px + u * 0.02, py + v * 0.02, z0 + top + 0.9)) for u, v in ((-w, -w), (w, -w), (w, w), (-w, w))])
    for sx in (-1, 1):                                                           # the smooth bands down the corners
        for sy in (-1, 1):
            wt = b * (1.0 - top / h)
            a, c = Vector((px + sx * (b + 0.12), py + sy * (b + 0.12), z0)), Vector((px + sx * (wt + 0.12), py + sy * (wt + 0.12), z0 + top))
            d = c - a
            k = Vector((sx, sy, 0.0)).normalized()
            side = Vector((-sy, sx, 0.0)).normalized()
            hw = 0.45
            pts0 = [a - k * 0.25 + side * hw, a - k * 0.25 - side * hw, a + k * 0.55 - side * hw, a + k * 0.55 + side * hw]
            pts1 = [p + d for p in pts0]
            add_prism(BD, [BD.verts.new(P(*p)) for p in pts0], [BD.verts.new(P(*p)) for p in pts1])
    # the chapel against the east face (the front here), and its pylon
    L, W = 0.45 * base + 2.2, min(0.55 * base, 6.4)
    yb = py - b + 0.6
    yf = yb - L
    zc0 = min(H(px, yf), H(px, yb)) - 0.4
    hc = 3.4
    box3(bm, px - W / 2, yf + 1.2, px + W / 2, yb, zc0, zc0 + hc)
    box3(BD, px - W / 2 - 0.2, yf + 1.2, px + W / 2 + 0.2, yb, zc0 + hc, zc0 + hc + 0.35)
    wp, hp, door = min(0.72 * base, 9.0) / 2, min(0.3 * h, 5.2), 0.75
    for sx in (-1, 1):
        x_in, x_out = px + sx * door, px + sx * wp
        bat = 0.14 * (wp - door)
        out = [(x_in, zc0), (x_out, zc0), (x_out - sx * bat, zc0 + hp), (x_in, zc0 + hp)]
        add_prism(bm, [bm.verts.new(P(x, yf, z)) for x, z in out], [bm.verts.new(P(x, yf + 1.6, z)) for x, z in out])
        cx0, cx1 = sorted((x_in, x_out - sx * bat + sx * 0.25))
        box3(BD, cx0, yf - 0.2, cx1, yf + 1.8, zc0 + hp, zc0 + hp + 0.4)
    box3(BD, px - door - 0.15, yf + 0.1, px + door + 0.15, yf + 1.5, zc0 + 2.4, zc0 + 2.9)
    win(px, yf - 0.01, zc0, 1.4, 2.4, 0.0, -1.0)

# ------------------------------------------------------------------ acacias, scattered stones, visitors
CROWNS = []
TREES = []
for _ in range(2000):
    x, y = rng.uniform(-RC, RC) + CX0, rng.uniform(-RC, RC) + CY0
    if rad(x, y) > RC - 4.0 or len(TREES) >= 9:
        continue
    if any(abs(x - px) < base / 2 + 5 and py - base / 2 - 0.45 * base - 7 < y < py + base / 2 + 4 for px, py, base, h, k in PYRAMIDS):
        continue
    if any(math.hypot(x - a, y - b) < 9.0 for a, b in TREES):
        continue
    TREES.append((x, y))
for k, (x, y) in enumerate(TREES):
    h = rng.uniform(3.6, 5.0)
    z = H(x, y) - 0.2
    bar(f'acacia{k}', M['trunk'], P(x, y, z), P(x + 0.4, y - 0.3, z + h * 0.7), 0.35 * S)
    for j in range(2):
        a = rng.uniform(0, 2 * math.pi)
        bar(f'acacia{k}b{j}', M['trunk'], P(x + 0.4, y - 0.3, z + h * 0.7), P(x + 0.4 + 1.5 * math.cos(a), y - 0.3 + 1.5 * math.sin(a), z + h), 0.22 * S)
    for j in range(8):
        a = 2 * math.pi * j / 8 + rng.uniform(-0.3, 0.3)
        d = rng.uniform(0.6, 2.4)
        CROWNS.append((P(x + 0.4 + d * math.cos(a), y - 0.3 + d * math.sin(a), z + h + rng.uniform(-0.1, 0.3)).to_tuple(), rng.uniform(1.2, 1.7) * S, 0.38))
blob_cloud('acacias', M['mrAcacia'], CROWNS, subdivisions=2)
ROCKS = []
for _ in range(2600):

    x, y = rng.uniform(-RC, RC) + CX0, rng.uniform(-RC, RC) + CY0
    if rad(x, y) > RC - 2.5 or not gravel(x, y):
        continue
    if any(abs(x - px) < base / 2 + 1 and abs(y - py) < base / 2 + 1 for px, py, base, h, k in PYRAMIDS):
        continue
    ROCKS.append((P(x, y, H(x, y)).to_tuple(), rng.uniform(0.35, 0.8) * S, 0.55))
blob_cloud('ironstone', M['mrGravel'], ROCKS, subdivisions=1)

SC = 1.75 * S / 0.075 * 1.5
SPOTS = [(rng.uniform(-30.0, 36.0), rng.uniform(-24.0, -12.0)) for _ in range(9)] + [(-18.0, -6.0), (4.0, -14.0), (16.0, -15.0)]
for k, (x, y) in enumerate(SPOTS):
    if rad(x, y) > RC - 3.0:
        continue
    if any(abs(x - px) < base / 2 + 1.5 and py - base / 2 - 0.45 * base - 3.5 < y < py + base / 2 + 1 for px, py, base, h, kk in PYRAMIDS):
        continue
    q = P(x, y, H(x, y))
    person(f'visitor{k}', q.x, q.y, rng.uniform(0, 2 * math.pi), rng.choice(('red', 'white', 'blue', 'yellow', 'green', 'denim')), scale=SC, z=q.z + 0.0015)

windows('doors', M['shadow'], WIN, depth=0.004)
finish('pyramids', ST, M['mrStone'], smooth_sides=False)
finish('pyramidsLight', SL, M['mrStoneLight'], smooth_sides=False)
finish('bands', BD, M['mrBand'], smooth_sides=False)

R = Matrix.Rotation(math.radians(-14.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE) + [land]:
    ob.matrix_world = R @ ob.matrix_world
render('meroe')
