# Coro in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and drawn closer
# together than it is: the colonial town of earth and lime on the Caribbean coast. The Cathedral of Santa
# Ana: its lime-washed nave under a tiled roof, buttresses down its sides, the curved gable of its front
# and its portal, the side door, the bell tower with its belfry and rounded cap. The plaza before it with
# its trees, palms and the wooden cross of San Clemente. Rows of one-storey houses in their colours, barred
# windows, tiled roofs; the Balcon de los Arcaya with its long wooden balcony, the Casa de las Ventanas de
# Hierro with its tall portal. Behind the town the sand dunes of the Medanos rising; cardon cacti; people.
# Run: blender -b --factory-startup -P coro-and-its-port.py -- out.png 1024 out.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood
import numpy as np

setup(base=False)
PL = Plan(0.04)
S = PL.S
REACH = PL.reach
rng = random.Random(1527)                      # the year Coro was founded


def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)])


def fill(img, mask, colour):
    img[mask] = rgb(colour)


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def vnoise(X, Y, sc, seed):
    xs, ys = X / sc + seed * 17.13, Y / sc + seed * 31.71
    xi, yi = np.floor(xs), np.floor(ys)
    u, v = xs - xi, ys - yi
    u, v = u * u * (3.0 - 2.0 * u), v * v * (3.0 - 2.0 * v)
    h = lambda a, b: (np.sin(a * 127.1 + b * 311.7) * 43758.5453) % 1.0
    return (h(xi, yi) * (1 - u) + h(xi + 1, yi) * u) * (1 - v) + (h(xi, yi + 1) * (1 - u) + h(xi + 1, yi + 1) * u) * v


def fbm(X, Y, sc, seed, octaves=3):
    tot, amp, norm = 0.0, 1.0, 0.0
    for k in range(octaves):
        tot = tot + amp * vnoise(X, Y, sc / 2 ** k, seed + k)
        norm += amp
        amp *= 0.5
    return tot / norm


def poly_dist(X, Y, pts):
    best = np.full(X.shape, 1e9)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        best = np.minimum(best, np.hypot(X - x0 - t * dx, Y - y0 - t * dy))
    return best


def picture(name, img, sx, rough=0.85, vary=0.08, bump=0.35):
    """A material showing img (rows bottom up, sRGB) laid flat from above, sx metres across, centred."""
    h, w, _ = img.shape
    im = bpy.data.images.new(name, w, h, alpha=False)
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = np.clip(img, 0.0, 1.0)
    im.pixels.foreach_set(px.ravel())
    im.pack()
    mat = material(name, '#ffffff', rough, bump=bump, bump_scale=600)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    obj = n.new('ShaderNodeTexCoord').outputs['Object']
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (sx * S),) * 3
    mp.inputs['Location'].default_value = (0.5, 0.5, 0.0)
    l.new(obj, mp.inputs['Vector'])
    tx = n.new('ShaderNodeTexImage')
    tx.image, tx.projection, tx.extension = im, 'FLAT', 'EXTEND'
    l.new(mp.outputs['Vector'], tx.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.0 / (2.0 * S)
    l.new(obj, nz.inputs['Vector'])
    rg = n.new('ShaderNodeMapRange')
    l.new(nz.outputs['Fac'], rg.inputs['Value'])
    rg.inputs['From Min'].default_value, rg.inputs['From Max'].default_value = 0.3, 0.7
    rg.inputs['To Min'].default_value, rg.inputs['To Max'].default_value = 1.0 - vary, 1.0 + vary * 0.4
    cm = n.new('ShaderNodeCombineColor')
    for k in range(3):
        l.new(rg.outputs['Result'], cm.inputs[k])
    mx = n.new('ShaderNodeMix')
    mx.data_type, mx.blend_type = 'RGBA', 'MULTIPLY'
    mx.inputs['Factor'].default_value = 1.0
    l.new(tx.outputs['Color'], mx.inputs[6])
    l.new(cm.outputs['Color'], mx.inputs[7])
    l.new(mx.outputs[2], n['Principled BSDF'].inputs['Base Color'])
    return mat


# ------------------------------------------------------------------ the plan
NAVE = (-6.0, -4.0, 6.0, 24.0)                 # the cathedral's nave
TOWER = (-12.6, -5.0, -6.6, 1.0)               # its bell tower
PLAZA = (-12.0, -34.0, 12.0, -6.0)
BEDS = [(-11.0, -30.5, -5.0, -22.5), (5.0, -30.5, 11.0, -22.5), (-11.0, -18.0, -5.0, -9.5), (5.0, -18.0, 11.0, -9.5)]
DUNES = [(29.0, 6.0, 8.0, 6.5), (23.0, 26.0, 8.0, 6.0), (4.0, 31.5, 8.0, 5.0), (-14.0, 30.5, 6.0, 3.8)]
GN, GR = 901, 38.5
gx = np.linspace(-GR, GR, GN)
X, Y = np.meshgrid(gx, gx)
RR = np.hypot(X, Y)
n1, n2, n3 = fbm(X, Y, 6.0, 71), fbm(X, Y, 1.6, 72), fbm(X, Y, 14.0, 73)
DH = np.zeros(X.shape)
for cx, cy, r, h in DUNES:                                                        # the wind from the east: long backs, steep slip faces to the west
    u = X - cx
    d = np.hypot(u / (r * np.where(u < 0.0, 0.5, 1.0)), (Y - cy) / (r * 0.75))
    DH = np.maximum(DH, h * smooth(1.0 - d) ** 0.8)
DH *= np.maximum(smooth((X - 25.0) / 3.0), smooth((Y - 24.0) / 3.0)) * smooth((REACH - 1.5 - RR) / 3.5)     # off the town, down to the rim
DH += 0.35 * (fbm(X, Y, 3.0, 74) - 0.5) * smooth(DH / 0.8)
HG = DH


def sample(grid, x, y):
    fx = min(max((x + GR) / (2 * GR) * (GN - 1), 0.0), GN - 1.001)
    fy = min(max((y + GR) / (2 * GR) * (GN - 1), 0.0), GN - 1.001)
    i, j = int(fx), int(fy)
    tx, ty = fx - i, fy - j
    return (grid[j, i] * (1 - tx) + grid[j, i + 1] * tx) * (1 - ty) + (grid[j + 1, i] * (1 - tx) + grid[j + 1, i + 1] * tx) * ty


def hg(x, y):
    return sample(HG, x, y)


def inside(rect):
    a, b, c, d = rect
    return (X > a) & (X < c) & (Y > b) & (Y < d)


def ground_picture():
    img = np.empty((GN, GN, 3))
    img[:] = rgb('#d3bb8c') * (0.94 + 0.1 * n1)[..., None]                           # the sandy earth round the town
    img += (rgb('#c8ad7d') - rgb('#d3bb8c')) * (0.6 * smooth((n3 - 0.45) / 0.35))[..., None]
    earth = img.copy()
    row = np.floor((Y + 200.0) / 0.55)
    col = np.floor((X + 200.0 + (row % 2) * 0.27) / 0.55)
    tone = (np.sin(row * 12.9898 + col * 78.233) * 43758.5453) % 1.0
    town = (np.abs(X) < 34.0) & (Y > -27.0) & (Y < 25.0)
    cobble = rgb('#b6a68b') * (0.9 + 0.16 * tone)[..., None] * (0.95 + 0.08 * n2)[..., None]
    img[town] = cobble[town]                                                          # the cobbled streets
    yard = inside((-8.5, -6.0, 8.5, 26.0))
    img[yard] = (rgb('#d6c7a8') * (0.95 + 0.07 * tone)[..., None])[yard]              # the cathedral's paved yard
    brick = rgb('#cdb193') * (0.93 + 0.1 * tone)[..., None]
    plaza = inside(PLAZA)
    img[plaza] = brick[plaza]                                                         # the plaza's brick paving
    lawn = rgb('#7f9f4b') * (0.92 + 0.14 * n1)[..., None]
    for bed in BEDS:
        m = inside(bed)
        img[m] = lawn[m]
    sand = rgb('#e6cf9c') * (0.95 + 0.07 * n1)[..., None] + (rgb('#dcc08a') - rgb('#e6cf9c')) * (0.6 * smooth((n3 - 0.5) / 0.3))[..., None]
    dune = smooth((DH - 0.1) / 0.6) > 0.5
    img[dune] = sand[dune]                                                            # the Medanos' sand
    rim = RR > REACH - 2.6
    img[rim] = np.where(dune[..., None], sand, earth)[rim]                            # only earth or sand at the rim
    return img


M['coGround'] = picture('coGround', ground_picture(), 2 * GR)
land = ground_tile(lambda x, y: hg(x / S, y / S) * S, [M['coGround']], lambda z, nz, x, y: 0, rings=320, segs=960)
BEFORE = set(bpy.data.objects)

M['coLime'] = cavity(material('coLime', '#f1ebdd', 0.8, vary='#e7dfcd', vary_scale=18, bump=0.3, bump_scale=150), 0.04, 0.62)
M['coStone'] = cavity(material('coStone', '#e2cfa2', 0.75, vary='#d6c193', vary_scale=25), 0.03, 0.6)
M['coRoofX'] = banded(material('coRoofX', '#b9663e', 0.8, vary='#a65a35', vary_scale=40), 'X', 50.0, 0.3)
M['coRoofY'] = banded(material('coRoofY', '#b9663e', 0.8, vary='#a65a35', vary_scale=40), 'Y', 50.0, 0.3)
M['coDoor'] = material('coDoor', '#6e4a2e', 0.7)
M['coWood'] = material('coWood', '#7a5434', 0.7, vary='#6b4a2e', vary_scale=60)
M['coIron'] = material('coIron', '#47433f', 0.5)
M['coGlass'] = material('coGlass', '#4b4640', 0.4)
M['coDark'] = material('coDark', '#46403a', 0.85)
M['coCactus'] = material('coCactus', '#5f7f4a', 0.7, vary='#6c8c54', vary_scale=50, bump=0.3, bump_scale=300)
M['coShrub'] = material('coShrub', '#7b8a4a', 0.9, vary='#6c7b40', vary_scale=40, bump=0.6, bump_scale=300)
M['coPalm'] = material('coPalm', '#5f8a3a', 0.8, vary='#6f9842', vary_scale=40, bump=0.4, bump_scale=300)
WALLS = {'wOchre': '#d9a650', 'wYellow': '#e8cf6c', 'wBlue': '#6f9cc6', 'wTeal': '#62b0a5', 'wWhite': '#f2ede3', 'wGreen': '#93bf7e', 'wPeach': '#eab78c', 'wSand': '#dcc49a'}
for nm, c in WALLS.items():
    M[nm] = cavity(material(nm, c, 0.85, vary=c, vary_scale=20, bump=0.25, bump_scale=150), 0.03, 0.65)
K = Kit(PL)


def squircle_dome(cx, cy, z, half, rise, name, mat):
    """A rounded cap on a square: rings of rounded squares closing to the top."""
    bm = bmesh.new()
    rows = []
    n = 24
    for i in range(9):
        t = i / 8
        h = half * math.cos(t * math.pi / 2) ** 0.8
        rows.append([bm.verts.new(PL.p(cx + h * math.copysign(abs(math.cos(2 * math.pi * k / n)) ** 0.45, math.cos(2 * math.pi * k / n)),
                                       cy + h * math.copysign(abs(math.sin(2 * math.pi * k / n)) ** 0.45, math.sin(2 * math.pi * k / n)),
                                       z + rise * math.sin(t * math.pi / 2))) for k in range(n)])
    for a_, b_ in zip(rows, rows[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a_[k], a_[j], b_[j], b_[k]))
    bm.faces.new(list(reversed(rows[0])))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    finish(name, bm, mat, smooth_all=True)


# ------------------------------------------------------------------ the Cathedral of Santa Ana
nx0, ny0, nx1, ny1 = NAVE
WH = 10.5
K.box('lime', nx0, ny0, nx1, ny1, -0.3, WH)
K.prism_y('roofY', ny0 + 0.2, ny1 + 0.5, [(nx0 - 0.6, WH - 0.1), (nx1 + 0.6, WH - 0.1), (0.0, WH + 3.7)])
for side in (-1, 1):                                                              # buttresses down both sides, windows high between them
    xw = nx1 if side > 0 else nx0
    for k, y in enumerate((0.5, 5.5, 10.5, 15.5, 20.5)):
        K.side_prism('lime', xw, y, side, 0, 1.1, [(-0.1, -0.3), (1.4, -0.3), (1.4, 5.0), (0.6, 8.6), (-0.1, 8.9)])
    for y in (3.0, 8.0, 13.0, 18.0):
        K.opening('dark', xw, y, 6.6, 0.9, 1.7, side, 0, 'round', 0.3)
K.relief('stone', nx1, 8.0, 1, 0, -0.1, 0.35, [(-1.9, 0.0), (1.9, 0.0), (1.9, 4.6), (2.2, 4.6), (2.2, 5.1), (0.0, 6.2), (-2.2, 5.1), (-2.2, 4.6), (-1.9, 4.6)])
K.opening('door', nx1 + 0.35, 8.0, 0.0, 1.8, 3.8, 1, 0, 'round', 0.3)
GAB = [(6.6, 11.0), (5.4, 11.0), (4.9, 11.5), (4.4, 12.1), (3.6, 12.5), (2.9, 13.2), (2.2, 14.1), (1.3, 14.8), (0.0, 15.1)]
K.prism_y('lime', -4.8, -3.6, [(-6.6, -0.3), (6.6, -0.3)] + GAB + [(-x, z) for x, z in reversed(GAB[:-1])])      # the front's curved gable
K.box('stone', -6.9, -5.0, 6.9, -3.6, 10.7, 11.1)                                 # its cornice
for x in (-6.2, 6.2):
    K.box('lime', x - 0.35, -4.9, x + 0.35, -4.2, 11.0, 11.8)
    K.blob('lime', x, -4.55, 12.15, 0.4)
K.relief('stone', 0.0, -4.8, 0, -1, -0.1, 0.35, [(-2.6, 0.0), (2.6, 0.0), (2.6, 5.6), (2.9, 5.6), (2.9, 6.1), (1.2, 6.1), (0.0, 7.4), (-1.2, 6.1), (-2.9, 6.1), (-2.9, 5.6), (-2.6, 5.6)])
K.opening('door', 0.0, -5.15, 0.0, 2.3, 4.6, 0, -1, 'round', 0.3)
K.opening('dark', 0.0, -4.8, 8.4, 1.3, 1.3, 0, -1, 'round', 0.3)
tx0, ty0, tx1, ty1 = TOWER                                                        # the bell tower
tcx, tcy = (tx0 + tx1) / 2, (ty0 + ty1) / 2
K.box('lime', tx0, ty0, tx1, ty1, -0.3, 16.5)
K.band('stone', [(tx0, ty0), (tx1, ty0), (tx1, ty1), (tx0, ty1)], 16.2, 16.9, 0.3)
K.box('lime', tx0 + 0.4, ty0 + 0.4, tx1 - 0.4, ty1 - 0.4, 16.5, 21.2)
K.band('stone', [(tx0 + 0.4, ty0 + 0.4), (tx1 - 0.4, ty0 + 0.4), (tx1 - 0.4, ty1 - 0.4), (tx0 + 0.4, ty1 - 0.4)], 20.9, 21.6, 0.3)
for nxx, nyy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
    for s_ in (-1, 1):
        px = tcx + nxx * 2.6 - nyy * s_ * 1.15
        py = tcy + nyy * 2.6 + nxx * s_ * 1.15
        K.opening('dark', px, py, 17.5, 1.3, 2.8, nxx, nyy, 'round', 0.3)
for z in (5.5, 11.0):
    K.opening('dark', tcx, ty0, z, 0.45, 1.1, 0, -1, 'round', 0.3)
    K.opening('dark', tx0, tcy, z, 0.45, 1.1, -1, 0, 'round', 0.3)
K.box('lime', tcx - 1.6, tcy - 1.6, tcx + 1.6, tcy + 1.6, 21.5, 22.6)
squircle_dome(tcx, tcy, 22.55, 1.75, 1.9, 'towerCap', M['coLime'])
K.box('iron', tcx - 0.07, tcy - 0.07, tcx + 0.07, tcy + 0.07, 24.3, 25.9)
K.box('iron', tcx - 0.5, tcy - 0.07, tcx + 0.5, tcy + 0.07, 25.2, 25.35)

# ------------------------------------------------------------------ the houses


ROWS = [((-24.0, -16.0), (1, 0), [-16.0, -8.0, -1.0, 7.0, 14.0, 22.0]), ((-32.0, -26.0), (1, 0), [-8.0, 0.0, 6.0, 12.0]),
        ((16.0, 24.0), (-1, 0), [-16.0, -6.0, 2.0, 9.0, 16.0, 22.0])]


def chouse(x0, y0, x1, y1, h, wall, front, floors=1):
    """A colonial house of the street: its walls, plinth and cornice, tall barred windows, the door, and a
    low tiled roof whose ridge runs along the street."""
    outline = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box(wall, x0, y0, x1, y1, -0.2, h)
    K.band('plinth', outline, -0.2, 0.55, 0.08)
    K.band('trim', outline, h - 0.4, h, 0.25)
    fx, fy = front
    if fx:
        xa = x1 if fx > 0 else x0
        (ax, ay), (bx, by) = (xa, y0), (xa, y1)
        K.prism_y('roofY', y0, y1, [(x0 - 0.5, h - 0.05), (x1 + 0.5, h - 0.05), ((x0 + x1) / 2, h + 0.22 * (x1 - x0))])
    else:
        ya = y0 if fy < 0 else y1
        (ax, ay), (bx, by) = (x0, ya), (x1, ya)
        K.prism_x('roofX', x0, x1, [(y0 - 0.5, h - 0.05), (y1 + 0.5, h - 0.05), ((y0 + y1) / 2, h + 0.22 * (y1 - y0))])
    L = math.hypot(bx - ax, by - ay)
    n = max(2, int(L / 2.6))
    for f in range(floors):
        for k in range(n):
            t = (k + 0.5) / n
            px, py = ax + (bx - ax) * t, ay + (by - ay) * t
            if f == 0 and k == n // 2:
                K.opening('door', px, py, 0.0, 1.3, 2.6, fx, fy, 'rect', 0.25)
                K.relief('trim', px, py, fx, fy, -0.1, 0.22, [(-0.95, 2.6), (0.95, 2.6), (0.95, 2.9), (-0.95, 2.9)])
                continue
            K.window(px, py, 0.9 + 3.1 * f, 1.0, 1.9, fx, fy, frame='trim', glass='glass', depth=0.2)
last = None
HOUSES = []
for (xa, xb), front, cuts in ROWS:
    for y0, y1 in zip(cuts, cuts[1:]):
        wall = rng.choice([w for w in WALLS if w != last])
        last = wall
        HOUSES.append((xa, y0 + 0.05, xb, y1 - 0.05, front, wall))
HOUSES += [(-24.0, -24.0, -16.0, -17.0, (0, -1), 'wTeal'), (16.0, -24.0, 24.0, -17.0, (0, -1), 'wOchre')]
for k, (x0, y0, x1, y1, front, wall) in enumerate(HOUSES):
    if (x0, front) == (16.0, (-1, 0)) and y0 < -15.0:                              # the Balcon de los Arcaya
        chouse(x0, y0, x1, y1, 6.9, 'wWhite', front, floors=2)
        K.box('wood', x0 - 1.0, y0 + 0.4, x0 + 0.05, y1 - 0.4, 3.2, 3.45)
        for j in range(int((y1 - y0 - 0.8) / 0.4) + 1):
            yy = y0 + 0.4 + j * 0.4
            K.box('wood', x0 - 0.95, yy - 0.05, x0 - 0.85, yy + 0.05, 3.45, 4.45)
        K.box('wood', x0 - 1.0, y0 + 0.4, x0 - 0.8, y1 - 0.4, 4.45, 4.6)
        for yy in (y0 + 0.5, (y0 + y1) / 2, y1 - 0.5):
            K.box('wood', x0 - 0.98, yy - 0.08, x0 - 0.82, yy + 0.08, 4.6, 6.25)
        K.prism_y('roofY', y0 + 0.2, y1 - 0.2, [(x0 - 1.3, 6.15), (x0 + 0.05, 6.75), (x0 + 0.05, 6.95), (x0 - 1.3, 6.35)])
        continue
    h = rng.uniform(4.4, 5.3)
    chouse(x0, y0, x1, y1, h, wall, front)
    if (x0, front) == (-24.0, (1, 0)) and y0 > -1.5 and y0 < 0.0:                   # the Casa de las Ventanas de Hierro's portal
        K.relief('stone', x1, (y0 + y1) / 2, 1, 0, -0.1, 0.45, [(-1.9, 0.0), (1.9, 0.0), (1.9, 5.6), (1.2, 6.4), (0.0, 7.0), (-1.2, 6.4), (-1.9, 5.6)])
        K.opening('door', x1 + 0.45, (y0 + y1) / 2, 0.0, 1.3, 3.2, 1, 0, 'round', 0.3)

# ------------------------------------------------------------------ the plaza: the cross of San Clemente, palms, trees in its beds
K.box('lime', -1.4, -21.4, 1.4, -18.6, -0.2, 0.8)
K.box('wood', -0.18, -20.18, 0.18, -19.82, 0.7, 5.6)
K.box('wood', -1.3, -20.15, 1.3, -19.85, 3.9, 4.25)
PALMS = [(-11.0, -7.5), (11.0, -7.5), (-11.5, -20.0), (11.5, -20.0), (-8.5, -33.0), (8.5, -32.5)]
for k, (x, y) in enumerate(PALMS):
    K.palm(x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.3, 0.3), rng.uniform(8.0, 10.0), z=-0.2, name=f'palm{k}')


def keep_clear(x, y, r):
    xm, ym, rm = x / S, y / S, r / S
    return any(math.hypot(xm - a, ym - b) < 2.0 + rm for a, b in PALMS) or math.hypot(xm, ym + 20.0) < 2.5 + rm


for k, (a, b, c, d) in enumerate(BEDS):
    wood(None, [(a * S, b * S), (c * S, b * S), (c * S, d * S), (a * S, d * S)], kind='broadleaf', size=1.9 * S, density=0.9, cap=5, seed=40 + k,
         colours=('#5f8a3c', '#6c9643', '#577f37'), edge=0.15, gaps=0.1, avoid=keep_clear)

# ------------------------------------------------------------------ cardon cacti and scrub at the foot of the dunes
for k, (x, y) in enumerate(((-29.0, 19.0), (-24.5, 24.0), (-8.0, 27.0), (12.5, 25.0), (-33.0, -12.0), (26.0, -10.0), (21.0, -4.0))):
    if PL.r(x, y) > REACH - 2.5:
        continue
    z, h = hg(x, y) - 0.2, rng.uniform(3.2, 4.6)
    tube(f'cardon{k}', M['coCactus'], [PL.p(x, y, z), PL.p(x, y, z + h)], 0.28 * S)
    K.blob('cactus', x, y, z + h, 0.3)
    for j in range(rng.randint(1, 3)):
        a = rng.uniform(0, 2 * math.pi)
        zb, out, up = z + rng.uniform(1.0, 1.8), rng.uniform(0.7, 1.0), rng.uniform(1.2, 2.0)
        ex, ey = x + out * math.cos(a), y + out * math.sin(a)
        tube(f'cardon{k}a{j}', M['coCactus'], [PL.p(x, y, zb), PL.p(ex, ey, zb + 0.3), PL.p(ex, ey, zb + up)], 0.2 * S)
        K.blob('cactus', ex, ey, zb + up, 0.22)
SHRUBS = []
for cx, cy in ((-27.0, 21.0), (25.0, -12.0), (-10.0, 26.0), (11.0, 24.5), (-31.0, -10.0), (29.0, -6.0), (-20.0, 30.0), (-33.0, 4.0)):
    for _ in range(rng.randint(4, 7)):
        x, y = cx + rng.gauss(0, 1.5), cy + rng.gauss(0, 1.5)
        r = rng.uniform(0.4, 0.8)
        if PL.r(x, y) < REACH - r - 1.0:
            SHRUBS.append((PL.p(x, y, hg(x, y) + 0.2 * r), r * S, 0.7))
blob_cloud('shrubs', M['coShrub'], SHRUBS, subdivisions=2)

# ------------------------------------------------------------------ people
SPOTS = [(0.6, -7.0), (-1.4, -8.0), (3.0, -6.6), (nx1 + 1.6, 6.5), (-8.0, -12.5), (6.0, -15.0), (-5.5, -20.5), (5.0, -25.0), (-1.0, -27.5), (8.0, -33.0),
         (-14.0, -3.0), (-13.0, 10.0), (14.0, -10.0), (13.5, 5.0), (-14.5, 18.0), (12.0, 19.0), (-20.0, -25.5), (20.0, -26.0), (4.0, 28.0)]
K.people([(x, y, hg(x, y)) for x, y in SPOTS], PL.people_scale(exaggerate=1.5), seed=1527)
mats = {'lime': M['coLime'], 'stone': M['coStone'], 'roofX': M['coRoofX'], 'roofY': M['coRoofY'], 'door': M['coDoor'], 'wood': M['coWood'], 'iron': M['coIron'],
        'glass': M['coGlass'], 'trim': M['coLime'], 'plinth': M['coStone'], 'dark': M['coDark'], 'cactus': M['coCactus'], 'palm': M['coPalm']}
mats.update({nm: M[nm] for nm in WALLS})
K.build(mats, name='coro')

# turned so the cathedral's front and its side door look at the camera
R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('coro-and-its-port')
