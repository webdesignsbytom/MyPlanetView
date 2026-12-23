# Kerkuane, the Punic town on Cap Bon, in the high-quality look (hq.py, parts.py, scenery.py), laid out in
# metres: the town's grid of streets on its low terrace over the sea, each house round its court, its
# entrance passage, its rooms and its bathroom with the sabot bath in red plaster; the floors of pink
# cocciopesto, the sign of Tanit in white chips at one threshold; the Temple of the Columns with its two
# stuccoed columns and its altar; the great inner wall round the town with its towers and its gate, the outer
# wall beyond; the beach and the turquoise sea in front; garrigue and dry grass round it (scenery.py), visitors.
# Run: blender -b --factory-startup -P kerkuane.py -- out.png 1024 out.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood, grass_drifts, Land
import numpy as np

setup(base=False)
PL = Plan(0.035)
S = PL.S
REACH = PL.reach
rng = random.Random(332)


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
WZ = -0.4                                       # the sea
TOPH = 2.2                                      # the town's terrace over the beach
EA, EB, EC = 34.0, 52.0, -26.0                  # the inner wall: a rounded curve round the town, its middle out on the shore
OA, OB = 39.0, 56.5                             # the outer wall
TG = 2.3                                        # the gate's place round the curves
NS = [(-21.0, 3.0), (-8.0, 4.0), (6.0, 3.0), (19.0, 3.0)]      # streets running inland: x, width (the main street the wide one)
EW = [(-6.0, 3.0), (8.0, 3.0)]                                 # cross streets: y, width
BX = [(-34.0, -22.5), (-19.5, -10.0), (-6.0, 4.5), (7.5, 17.5), (20.5, 34.0)]
BY = [(-19.0, -7.5), (-4.5, 6.5), (9.5, 23.0)]
GN, GR = 1001, 44.0
gx = np.linspace(-GR, GR, GN)
X, Y = np.meshgrid(gx, gx)
RR = np.hypot(X, Y)
n1, n2, n3 = fbm(X, Y, 7.0, 51), fbm(X, Y, 1.8, 52), fbm(X, Y, 16.0, 53)
SHORE = -25.0 + 2.0 * np.sin(X / 10.0 + 0.6) + 1.2 * np.sin(X / 4.3) + 2.4 * (fbm(X, 0.3 * X, 10.0, 54) - 0.5)
UP = Y - SHORE                                                                         # metres in from the waterline
LANDH = (0.25 * smooth(UP / 2.5) + (TOPH - 0.25) * smooth((UP - 2.5) / 3.5) + 0.06 * (n3 - 0.5)) * smooth((REACH - 2.5 - RR) / 6.0)
HG = np.where(UP < 0.0, WZ, WZ + (LANDH - WZ) * smooth(UP / 0.8))
STREET = np.full(X.shape, 1e9)                                                         # how far inside a street (negative) or out of it
for x, w in NS:
    STREET = np.minimum(STREET, np.abs(X - x) - w / 2)
for y, w in EW:
    STREET = np.minimum(STREET, np.abs(Y - y) - w / 2)
TOWN = np.abs(X / (EA - 1.2)) ** 3 + np.abs((Y - EC) / (EB - 1.2)) ** 3 < 1.0
GATE_IN = (EA * math.copysign(abs(math.cos(TG)) ** (2 / 3), math.cos(TG)), EC + EB * abs(math.sin(TG)) ** (2 / 3))
GATE_OUT = (OA * math.copysign(abs(math.cos(TG)) ** (2 / 3), math.cos(TG)), EC + OB * abs(math.sin(TG)) ** (2 / 3))
ROAD = poly_dist(X, Y, [(-21.0, 9.0), GATE_IN, GATE_OUT, (-30.5, 28.5), (-34.0, 33.0)])


def sample(grid, x, y):
    fx = min(max((x + GR) / (2 * GR) * (GN - 1), 0.0), GN - 1.001)
    fy = min(max((y + GR) / (2 * GR) * (GN - 1), 0.0), GN - 1.001)
    i, j = int(fx), int(fy)
    tx, ty = fx - i, fy - j
    return (grid[j, i] * (1 - tx) + grid[j, i + 1] * tx) * (1 - ty) + (grid[j + 1, i] * (1 - tx) + grid[j + 1, i + 1] * tx) * ty


def hg(x, y):
    return sample(HG, x, y)


def ground_picture():
    img = np.empty((GN, GN, 3))
    img[:] = rgb('#a9a868') * (0.93 + 0.13 * n1)[..., None]                           # dry grass, its tones shading into each other
    img += (rgb('#c1b57a') - rgb('#a9a868')) * (0.6 * smooth((n3 - 0.45) / 0.35))[..., None]
    img += (rgb('#8f9a58') - rgb('#a9a868')) * (0.5 * smooth((0.4 - n3) / 0.3))[..., None]
    grass = img.copy()
    earth = rgb('#c4ad84') * (0.93 + 0.1 * n1)[..., None]                              # the dig's earth inside the walls, weeds in it
    town = TOWN & (UP > 6.0)
    img[town] = earth[town]
    img += (rgb('#a3a368') - img) * (0.55 * smooth((n2 - 0.55) / 0.15) * town)[..., None]
    st = (STREET < 0.0) & town
    img[st] = (rgb('#d8c9a2') * (0.95 + 0.07 * n2)[..., None])[st]                    # the streets, packed and pale
    fill(img, (ROAD < 1.4) & ~st & (RR < REACH - 2.8), '#d2c39c')                      # the road out through the gates
    bank = (UP >= 2.4) & (UP < 6.0)
    img[bank] = (rgb('#9da05e') * (0.94 + 0.1 * n2)[..., None])[bank]                  # the grassy bank down to the beach
    beach = (UP >= 0.0) & (UP < 2.4)
    img[beach] = (rgb('#e2d3a9') * (0.96 + 0.06 * n2)[..., None])[beach]
    img += (rgb('#cbb98f') - img) * (smooth((0.7 - UP) / 0.5) * (UP >= 0.0))[..., None]   # wet sand at the water's edge
    deep = smooth((-UP - 2.0) / 12.0)
    sea = rgb('#5db1b6') + (rgb('#2d7b98') - rgb('#5db1b6')) * deep[..., None]
    sea = sea * (0.95 + 0.08 * n3)[..., None]
    img[UP < 0.0] = sea[UP < 0.0]
    rim = (RR > REACH - 2.6) & (UP >= 0.0)
    img[rim] = grass[rim]                                                             # only grass or sea at the rim
    return img


IMG = ground_picture()
M['kkGround'] = picture('kkGround', IMG, 2 * GR)
M['kkSea'] = picture('kkSea', IMG, 2 * GR, rough=0.3, vary=0.04, bump=0.0)              # the same picture, glossier, for the water
land = ground_tile(lambda x, y: hg(x / S, y / S) * S, [M['kkGround'], M['kkSea']],
                   lambda z, nz, x, y: 1 if z / S < WZ + 0.02 else 0, rings=320, segs=960)
BEFORE = set(bpy.data.objects)

M['kkStone'] = rubble('kkStone', '#dac7a0', '#b49f78', 0.5, 0.3, S, vary='#cbb58b')       # the yellow sandstone of the walls
M['kkFloor'] = material('kkFloor', '#c9876f', 0.85, vary='#dcae9c', vary_scale=900, bump=0.2, bump_scale=900)   # pink cocciopesto, white chips in it
M['kkTub'] = cavity(material('kkTub', '#b5604a', 0.7, vary='#c2735d', vary_scale=60), 0.03, 0.6)
M['kkWhite'] = material('kkWhite', '#f1ece2', 0.6, vary='#e4ddd0', vary_scale=200)
M['kkStucco'] = cavity(material('kkStucco', '#ece4d4', 0.75, vary='#ddd3c0', vary_scale=30, bump=0.2, bump_scale=200), 0.03, 0.6)
K = Kit(PL)


def wall(ax, ay, bx, by, h, t=0.55, rag=0.0, seed=0, gaps=(), ext=0.0, role='stone'):
    """A ruined wall from (ax, ay) to (bx, by), `ext` metres past each end, h above the ground, its top
    broken down by up to `rag` metres; gaps are (metres along, width) doorways."""
    L = math.hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / L, (by - ay) / L
    g = min(hg(ax, ay), hg(bx, by), hg((ax + bx) / 2, (ay + by) / 2))
    zb = g - 0.35
    h = h + 0.35
    wr = random.Random(seed)
    n = max(2, int((L + 2 * ext) / 0.7))
    tops, lvl = [], wr.uniform(-1.0, 1.0)
    for k in range(n + 1):
        lvl = 0.55 * lvl + 0.45 * wr.uniform(-1.0, 1.0)
        tops.append(h - rag * (0.5 + 0.5 * lvl))

    def top(u):
        f = min(max((u + ext) / (L + 2 * ext) * n, 0.0), n - 1e-6)
        i = int(f)
        return tops[i] + (tops[i + 1] - tops[i]) * (f - i)

    cuts = [-ext] + [v for gp, w in sorted(gaps) for v in (gp - w / 2, gp + w / 2)] + [L + ext]
    for s0, s1 in zip(cuts[::2], cuts[1::2]):
        us = [s1] + [(L + 2 * ext) * k / n - ext for k in range(n, -1, -1) if s0 < (L + 2 * ext) * k / n - ext < s1] + [s0]
        K.relief(role, ax, ay, dy, -dx, -t / 2, t / 2, [(s0, zb), (s1, zb)] + [(u, zb + top(u)) for u in us])


def curved_wall(pts, t, h, rag, seed, role='stone'):
    """A thick wall along a curve of (x, y) points, one solid, its top broken down by up to `rag` metres."""
    wr = random.Random(seed)
    bm = K.bm(role)
    rows, lvl = [], wr.uniform(-1.0, 1.0)
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        nx, ny = (b[1] - a[1]) / L, -(b[0] - a[0]) / L
        lvl = 0.6 * lvl + 0.4 * wr.uniform(-1.0, 1.0)
        g = hg(x, y)
        zb, zt = g - 0.5, g + h - rag * (0.5 + 0.5 * lvl)
        rows.append([bm.verts.new(PL.p(x + nx * t / 2, y + ny * t / 2, zb)), bm.verts.new(PL.p(x - nx * t / 2, y - ny * t / 2, zb)),
                     bm.verts.new(PL.p(x - nx * t / 2, y - ny * t / 2, zt)), bm.verts.new(PL.p(x + nx * t / 2, y + ny * t / 2, zt))])
    for a, b in zip(rows, rows[1:]):
        for k in range(4):
            bm.faces.new((a[k], b[k], b[(k + 1) % 4], a[(k + 1) % 4]))
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])


def sup(a, b, t):
    """The point at parameter t on the walls' rounded curve (a superellipse, power 3) of half-sizes a, b."""
    c, s_ = math.cos(t), math.sin(t)
    return (a * math.copysign(abs(c) ** (2.0 / 3.0), c), EC + b * math.copysign(abs(s_) ** (2.0 / 3.0), s_))


def sup_q(x, y, a, b):
    return (abs(x / a) ** 3 + abs((y - EC) / b) ** 3) ** (1.0 / 3.0)


def on_land(p, margin):
    return sample(UP, p[0], p[1]) > 6.5 and math.hypot(p[0], p[1]) < REACH - margin


def wall_runs(a, b, margin, step=0.8):
    """The curve's points on the land and clear of the rim and the gate, in unbroken runs."""
    n = int(math.pi * max(a, b) / step)
    runs, run = [], []
    for k in range(n + 1):
        t = 0.03 + (math.pi - 0.06) * k / n
        p = sup(a, b, t)
        if on_land(p, margin) and abs(t - TG) > GW / 2:
            run.append(p)
        elif run:
            runs.append(run)
            run = []
    if run:
        runs.append(run)
    return [r for r in runs if len(r) > 3]


# ------------------------------------------------------------------ the walls round the town: the inner with its towers and gate, the outer beyond
GW = 4.2 / ((EA + EB) / 2)                                                        # the gate's gap, as an angle
for k, run in enumerate(wall_runs(EA, EB, 4.0)):
    curved_wall(run, 2.0, 3.0, 0.9, 11 + k)
for k, run in enumerate(wall_runs(OA, OB, 6.0)):
    curved_wall(run, 1.4, 1.9, 0.7, 21 + k)


def tower(th, w, d, h, seed):
    """A square tower standing out from the inner wall at parameter th, its top broken."""
    x, y = sup(EA, EB, th)
    nx, ny = x * abs(x) / EA ** 3, (y - EC) * abs(y - EC) / EB ** 3
    L = math.hypot(nx, ny)
    nx, ny = nx / L, ny / L
    g = hg(x + nx * d / 2, y + ny * d / 2) - 0.5
    tr = random.Random(seed)
    tops = [g + 0.5 + h - tr.uniform(0.0, 0.8) for _ in range(5)]
    K.relief('stone', x, y, nx, ny, -0.8, 1.0 + d, [(-w / 2, g), (w / 2, g)] + [(w / 2 - w * k / 4, tops[k]) for k in range(5)])


for k, th in enumerate((0.5, 0.86, 1.22, 1.62, 1.98, 2.68, 2.98, TG - GW / 2 - 0.06, TG + GW / 2 + 0.06)):
    if on_land(sup(EA, EB, th), 7.5):
        tower(th, 4.2, 3.0, 3.6 if k >= 7 else 3.3, 40 + k)


# ------------------------------------------------------------------ the houses: each round its court, its passage, its rooms and its bathroom
def inside(x, y):
    return sup_q(x, y, EA - 2.6, EB - 2.6) < 1.0 and sample(UP, x, y) > 7.0 and math.hypot(x, y) < REACH - 6.0


TEMPLE_BLOCK = (3, 1)
HOUSES = []                                                                        # (block i, j, x0, y0, x1, y1, door side +1 north / -1 south)
for i, (bx0, bx1) in enumerate(BX):
    for j, (by0, by1) in enumerate(BY):
        if (i, j) == TEMPLE_BLOCK:
            continue
        hr = random.Random(100 * i + j)
        side = 1 if j == 0 else -1

        def fit(x0, x1):
            for depth in [by1 - by0 - 1.5 * k for k in range(7)]:
                y0, y1 = (by1 - depth, by1) if j == 0 else (by0, by0 + depth)
                if depth > 5.5 and all(inside(px, py) for px in (x0, x1) for py in (y0, y1)):
                    return (i, j, x0, y0, x1, y1, side)
            return None

        if i in (0, len(BX) - 1):                                                  # the end blocks: houses out from the street until the wall
            sgn, edge = (-1, bx1) if i == 0 else (1, bx0)
            while True:
                got = None
                for w in (hr.uniform(7.0, 9.5), 6.0):
                    got = fit(min(edge, edge + sgn * w), max(edge, edge + sgn * w))
                    if got:
                        break
                if not got:
                    break
                HOUSES.append(got)
                edge += sgn * (got[4] - got[2])
        else:
            n = max(1, round((bx1 - bx0) / 6.5))
            xs = [bx0] + [bx0 + (bx1 - bx0) * (k + hr.uniform(-0.1, 0.1)) / n for k in range(1, n)] + [bx1]
            for x0, x1 in zip(xs, xs[1:]):
                got = fit(x0, x1)
                if got:
                    HOUSES.append(got)

T_OUT, T_IN = 0.55, 0.45
FLOORS, TUBS = [], []
done_x = set()
MAIN = min([h for h in HOUSES if h[5] - h[3] > 10.0], key=lambda h: abs((h[2] + h[4]) / 2 + 8.0) + abs((h[3] + h[5]) / 2 + 1.0))   # the house with the sign of Tanit
for hi_, (i, j, x0, y0, x1, y1, side) in enumerate(HOUSES):
    hr = random.Random(500 + hi_)
    # the party walls across the row, each built once, long enough for both its houses
    for xb in (x0, x1):
        key = (i, j, round(xb, 2))
        if key in done_x:
            continue
        done_x.add(key)
        touch = [h for h in HOUSES if h[0] == i and h[1] == j and (abs(h[2] - xb) < 0.01 or abs(h[4] - xb) < 0.01)]
        ya, yb = min(h[3] for h in touch), max(h[5] for h in touch)
        wall(xb, ya, xb, yb, hr.uniform(1.5, 2.3), T_OUT, 0.9, 700 + hi_ * 3 + (xb == x1), ext=T_OUT / 2)
    ys_, yb_ = (y1, y0) if side == 1 else (y0, y1)                                     # the street wall and the back wall
    door = x0 + (x1 - x0) * hr.uniform(0.3, 0.7)
    wall(x0, ys_, x1, ys_, hr.uniform(1.4, 2.2), T_OUT, 1.0, 800 + hi_, gaps=((door - x0, 1.2),))
    wall(x0, yb_, x1, yb_, hr.uniform(1.6, 2.4), T_OUT, 0.9, 900 + hi_)
    depth = y1 - y0
    yr = yb_ + side * depth * hr.uniform(0.36, 0.42)                                  # the wall between the court and the rooms
    wall(x0, yr, x1, yr, hr.uniform(1.0, 1.6), T_IN, 0.7, 1000 + hi_, gaps=(((x1 - x0) * hr.choice((0.25, 0.75)), 1.0),))
    nr = 2 if x1 - x0 < 8.2 else 3
    cuts = [x0 + (x1 - x0) * (k + hr.uniform(-0.08, 0.08)) / nr for k in range(1, nr)]
    for k, xc in enumerate(cuts):
        wall(xc, yr, xc, yb_, hr.uniform(0.9, 1.5), T_IN, 0.6, 1100 + hi_ * 4 + k)
    for s_ in (-1, 1):                                                                 # the entrance passage, beside the door's gap
        xc = door + s_ * (0.6 + T_IN / 2 + 0.05)
        wall(xc, ys_, xc, ys_ - side * 2.6, hr.uniform(1.0, 1.5), T_IN, 0.5, 1200 + hi_ * 2 + (s_ > 0))
    g = hg((x0 + x1) / 2, (y0 + y1) / 2)
    e = 0.12
    cy0, cy1 = (yr + T_IN / 2, ys_ - T_OUT / 2) if side == 1 else (ys_ + T_OUT / 2, yr - T_IN / 2)
    if hr.random() < 0.65 or HOUSES[hi_] == MAIN:                                      # the court's floor, pink cocciopesto
        FLOORS.append((x0 + T_OUT / 2 - e, cy0 - e, x1 - T_OUT / 2 + e, cy1 + e, g))
    rx = [x0] + cuts + [x1]
    ry0, ry1 = (min(yr, yb_), max(yr, yb_))
    bath = hr.randrange(nr)
    for k in range(nr):
        ax, bx = rx[k] + (T_OUT if k == 0 else T_IN) / 2, rx[k + 1] - (T_OUT if k == nr - 1 else T_IN) / 2
        ay, by = ry0 + (T_IN / 2 if side == -1 else T_OUT / 2), ry1 - (T_OUT / 2 if side == -1 else T_IN / 2)
        if k == bath or hr.random() < 0.35:
            FLOORS.append((ax - e, ay - e, bx + e, by + e, g))
        if k == bath:
            TUBS.append(((ax + bx) / 2, (ay + by) / 2, g, (bx - ax) > (by - ay), hr.random() < 0.5))
    if HOUSES[hi_] == MAIN:
        SIGN = (door, ys_ - side * 4.3, side, g)

# ------------------------------------------------------------------ the Temple of the Columns: its court, its two columns, its altar, its cult rooms
tx0, tx1 = BX[TEMPLE_BLOCK[0]]
ty0, ty1 = BY[TEMPLE_BLOCK[1]]
TD = (tx0 + tx1) / 2
wall(tx0, ty0, tx0, ty1, 2.2, T_OUT, 0.8, 1501, ext=T_OUT / 2)
wall(tx1, ty0, tx1, ty1, 2.2, T_OUT, 0.8, 1502, ext=T_OUT / 2)
wall(tx0, ty0, tx1, ty0, 2.0, T_OUT, 0.8, 1503, gaps=((TD - tx0, 3.4),))
wall(tx0, ty1, tx1, ty1, 2.6, T_OUT, 0.7, 1504)
TR = ty1 - 3.6
wall(tx0, TR, tx1, TR, 1.8, T_IN, 0.6, 1505, gaps=((TD - tx0, 1.4),))
for k, xc in enumerate((tx0 + (tx1 - tx0) / 3, tx0 + 2 * (tx1 - tx0) / 3)):
    wall(xc, TR, xc, ty1, 1.6, T_IN, 0.5, 1506 + k)
gt = hg(TD, (ty0 + ty1) / 2)
FLOORS.append((tx0 + T_OUT / 2 - 0.12, ty0 + T_OUT / 2 - 0.12, tx1 - T_OUT / 2 + 0.12, TR - T_IN / 2 + 0.12, gt))
FLOORS.append((tx0 + (tx1 - tx0) / 3 + T_IN / 2 - 0.12, TR + T_IN / 2 - 0.12, tx0 + 2 * (tx1 - tx0) / 3 - T_IN / 2 + 0.12, ty1 - T_OUT / 2 + 0.12, gt))
for s_ in (-1, 1):                                                                     # the two stuccoed columns at the court's entrance
    cx_ = TD + s_ * 2.4
    lathe(f'kkCol{s_ + 1}', M['kkStucco'], [(0.42 * S, 0.0), (0.37 * S, 4.6 * S), (0.0, 4.6 * S)], PL.p(cx_, ty0 + 2.0, gt - 0.2), segs=24, smooth=True)
    K.box('stucco', cx_ - 0.6, ty0 + 1.4, cx_ + 0.6, ty0 + 2.6, gt - 0.2, gt + 0.35)
    K.box('stucco', cx_ - 0.58, ty0 + 1.42, cx_ + 0.58, ty0 + 2.58, gt + 4.35, gt + 4.75)
K.box('stone', TD - 1.3, TR - 3.4, TD + 1.3, TR - 1.6, gt - 0.2, gt + 1.15)           # the altar, its stuccoed top
K.box('stucco', TD - 1.42, TR - 3.52, TD + 1.42, TR - 1.48, gt + 1.1, gt + 1.32)

# ------------------------------------------------------------------ the floors, the baths, the sign of Tanit
for x0, y0, x1, y1, g in FLOORS:
    K.box('floor', x0, y0, x1, y1, g - 0.25, g + 0.07)
for k, (x, y, g, along_x, flip) in enumerate(TUBS):
    sx, sy = (1.75, 1.0) if along_x else (1.0, 1.75)
    prof = [(0.5, 0.0), (0.5, 0.62), (0.43, 0.7), (0.36, 0.3), (0.0, 0.22)]
    lathe(f'kkBath{k}', M['kkTub'], [(r * S, z * S) for r, z in prof], PL.p(x, y, g - 0.05), segs=36, smooth=True, sx=sx, sy=sy)
    o = 0.45 * (-1 if flip else 1)                                                     # its seat at one end
    if along_x:
        K.box('tub', x + o - 0.16, y - 0.24, x + o + 0.16, y + 0.24, g + 0.1, g + 0.42)
    else:
        K.box('tub', x - 0.24, y + o - 0.16, x + 0.24, y + o + 0.16, g + 0.1, g + 0.42)
# the sign of Tanit, white chips in the pink court just past the entrance passage, its head toward the door
sx_, sy_, d, gs = SIGN
K.solid('white', [(sx_ - 0.75, sy_ - d * 0.9), (sx_ + 0.75, sy_ - d * 0.9), (sx_, sy_ + d * 0.38)], gs + 0.03, gs + 0.095)
K.solid('white', [(sx_ - 0.95, sy_ + d * 0.42), (sx_ + 0.95, sy_ + d * 0.42), (sx_ + 0.95, sy_ + d * 0.66), (sx_ - 0.95, sy_ + d * 0.66)], gs + 0.03, gs + 0.1)
K.solid('white', [(sx_ + 0.42 * math.cos(2 * math.pi * k / 20), sy_ + d * 1.12 + 0.42 * math.sin(2 * math.pi * k / 20)) for k in range(20)], gs + 0.03, gs + 0.105)

# ------------------------------------------------------------------ garrigue and dry grass round the town (scenery.py)
LANDS = Land(base=lambda x, y: hg(x / S, y / S) * S)


def clear_of_town(x, y, r):
    xm, ym, rm = x / S, y / S, r / S
    return (sup_q(xm, ym, EA + 4.8 + rm, EB + 4.8 + rm) < 1.0 or abs(sup_q(xm, ym, OA, OB) - 1.0) * 45.0 < 1.1 + rm
            or sample(ROAD, xm, ym) < 1.7 + rm or sample(UP, xm, ym) < 2.8 + rm)


SCRUB = ('#5d7a3b', '#6a8743', '#4f6d35')
for k, (cx, cy, r) in enumerate(((-27.0, 33.0, 6.0), (21.0, 34.0, 7.0), (37.0, 13.0, 5.0), (-38.0, 9.0, 4.5), (6.0, 39.0, 4.0), (-13.0, 38.0, 4.0))):
    wood(LANDS, (cx * S, cy * S, r * S), kind='broadleaf', size=1.9 * S, density=1.0, cap=70, seed=60 + k, colours=SCRUB, gaps=0.25, avoid=clear_of_town)
grass_drifts(LANDS, None, size=0.55 * S, density=0.6, cap=360, seed=41, colours=('#a7a25f', '#b4ab6a', '#98984f'), avoid=clear_of_town)

# ------------------------------------------------------------------ visitors in the streets, at the temple, on the beach
SPOTS = [(-8.0, -12.0), (-7.4, -2.0), (-8.6, 4.0), (-7.6, 15.0), (-20.6, 2.0), (6.0, -1.0), (6.4, 13.0), (19.0, -2.0), (18.6, 5.0), (0.0, -6.0),
         (-15.0, -6.2), (13.0, -6.1), (27.0, -6.0), (-3.0, 8.0), (13.0, 8.2), (TD - 1.0, BY[1][0] + 4.0), (TD + 3.0, BY[1][0] + 3.5), (-4.0, -23.5), (11.0, -20.8)]
K.people([(x, y, hg(x, y)) for x, y in SPOTS], PL.people_scale(exaggerate=1.5), seed=332)
K.build({'stone': M['kkStone'], 'floor': M['kkFloor'], 'tub': M['kkTub'], 'white': M['kkWhite'], 'stucco': M['kkStucco']}, name='kerkuane')

# turned so the sea and the town's streets look at the camera
R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('kerkuane')
