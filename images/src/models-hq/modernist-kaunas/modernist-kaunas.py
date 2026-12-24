# Modernist Kaunas, Lithuania's interwar capital, in the high-quality look (hq.py, parts.py, scenery.py):
# the Church of Christ's Resurrection on Žaliakalnis. The white church stands on its granite terrace: the
# tall tower at its front, all vertical fins and slit windows, stepping in near the top and crowned with
# its cross; lower wings either side of it, a canopy over the three doors; the long nave behind with
# fins between its tall windows, a flat roof with its railing and the little rooftop chapel. Broad steps
# and a paved square with lamps before it; round it the hill's leafy streets of white and cream
# modernist villas, flat roofs, strip windows, round stair towers and cantilevered balconies, trees in
# groups between them.
# Run: blender -b --factory-startup -P modernist-kaunas.py -- modernist-kaunas-1024.png 1024 modernist-kaunas.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood

setup()
rng = random.Random(1940)


class HPlan(Plan):
    """A Plan in metres from the tile's centre; set() puts a building's own frame (centre, turn, floor) in place."""

    def __init__(self, scale):
        super().__init__(scale)
        self.set()

    def set(self, cx=0.0, cy=0.0, a=0.0, z=0.0):
        self.cx, self.cy, self.c, self.s, self.zoff = cx, cy, math.cos(a), math.sin(a), z

    def xy(self, x, y):
        return ((self.cx + x * self.c - y * self.s) * self.S, (self.cy + x * self.s + y * self.c) * self.S)

    def p(self, x, y, z=0.0):
        X, Y = self.xy(x, y)
        return Vector((X, Y, G + (z + self.zoff) * self.S))

    def opening(self, lst, x, y, z, w, h, nx, ny, shape='rect'):
        q = self.p(x, y, z)
        lst.append((q.x, q.y, q.z, w * self.S, h * self.S, (nx * self.c - ny * self.s, nx * self.s + ny * self.c), shape))


PL = HPlan(0.009)
S = PL.S
K = Kit(PL)
PLC = HPlan(0.009 * 1.3)                           # the church drawn 1.3 times larger, so it holds the middle
SCH = PLC.S
KC = Kit(PLC)
POD = 1.6                                          # the church's terrace
M['kaWhite'] = material('kaWhite', '#f3f1eb', 0.7, vary='#e9e6de', vary_scale=40.0, bump=0.1, bump_scale=400.0)


def fins(kit, a, b, fixed, n_side, z0, z1, step, out=0.55, w=0.6, sz0=None, sz1=None, sw=1.2):
    """Fins standing off a straight wall from a to b (along x when n_side is (0, ±1), along y when (±1, 0)),
    slit windows between them."""
    nx, ny = n_side
    n = max(2, int(abs(b - a) / step))
    for k in range(n + 1):
        u = a + (b - a) * k / n
        if ny:
            kit.box('white', u - w / 2, fixed, u + w / 2, fixed + ny * out, z0, z1)
        else:
            kit.box('white', fixed, u - w / 2, fixed + nx * out, u + w / 2, z0, z1)
        if k < n and sz0 is not None:
            m = a + (b - a) * (k + 0.5) / n
            x, y = (m, fixed) if ny else (fixed, m)
            kit.opening('glass', x, y, sz0, sw, sz1 - sz0, nx, ny, 'rect', 0.25)


# ------------------------------------------------------------------ the church: terrace, steps, square
KC.box('podium', -26.0, -48.0, 26.0, 58.0, -0.3, POD)
for i in range(5):
    y1 = -48.0 - 1.1 * i
    KC.box('podium', -15.0, y1 - 1.1, 15.0, y1, -0.3, POD * (1.0 - (i + 1) / 6.0))
for x in (-15.6, 15.0):
    KC.box('podium', x, -53.5, x + 0.6, -48.0, -0.3, POD + 0.5)
KC.solid('pave', [(x / SCH, y / SCH) for x, y in clip_to_plinth([(-40 * SCH, -92 * SCH), (40 * SCH, -92 * SCH), (40 * SCH, -53.5 * SCH), (-40 * SCH, -53.5 * SCH)], 0.02)], -0.3, 0.06)

# the tower
KC.box('white', -8.0, -40.0, 8.0, -26.0, -0.2, 60.0)
fins(KC, -7.0, 7.0, -40.0, (0.0, -1.0), POD + 8.0, 58.5, 2.0, out=1.1, w=0.8, sz0=POD + 10.0, sz1=56.0, sw=0.8)
for xs, nx in ((-8.0, -1.0), (8.0, 1.0)):
    fins(KC, -39.0, -27.0, xs, (nx, 0.0), POD + 2.0, 58.5, 2.0, out=1.1, w=0.8, sz0=POD + 10.0, sz1=56.0, sw=0.8)
KC.box('white', -9.0, -43.5, 9.0, -40.0, POD + 7.0, POD + 7.7)
for x in (-4.5, 0.0, 4.5):
    KC.opening('door', x, -40.0, POD, 2.6, 6.2, 0.0, -1.0, 'rect', 0.4)
KC.box('white', -6.0, -38.5, 6.0, -27.5, 60.0, 66.0)
for fx, fy, nx, ny in ((0.0, -38.5, 0.0, -1.0), (0.0, -27.5, 0.0, 1.0), (-6.0, -33.0, -1.0, 0.0), (6.0, -33.0, 1.0, 0.0)):
    for o in (-2.4, 2.4):
        KC.opening('dark', fx + o * abs(ny), fy + o * abs(nx), 61.0, 1.6, 4.0, nx, ny, 'rect', 0.35)
KC.box('white', -4.0, -37.0, 4.0, -29.0, 66.0, 69.0)
KC.box('white', -0.45, -33.45, 0.45, -32.55, 69.0, 79.5)
KC.box('white', -3.2, -33.45, 3.2, -32.55, 74.6, 75.6)
# the wings either side of it
for x0, x1, nx in ((-22.0, -8.0, -1.0), (8.0, 22.0, 1.0)):
    KC.box('white', x0, -38.0, x1, -24.0, -0.2, 20.0)
    KC.band('white', [(x0, -38.0), (x1, -38.0), (x1, -24.0), (x0, -24.0)], 19.6, 20.4, 0.3)
    fins(KC, x0 + 1.0, x1 - 1.0, -38.0, (0.0, -1.0), POD, 19.6, 2.5, sz0=POD + 2.5, sz1=17.5)
    fins(KC, -37.0, -25.0, x0 if nx < 0 else x1, (nx, 0.0), POD, 19.6, 2.5, sz0=POD + 2.5, sz1=17.5)
# the nave, its roof, the rooftop chapel, the choir block
KC.box('white', -16.0, -24.0, 16.0, 44.0, -0.2, 24.0)
for xs, nx in ((-16.0, -1.0), (16.0, 1.0)):
    fins(KC, -23.0, 43.0, xs, (nx, 0.0), POD, 24.0, 4.0, out=0.8, w=0.8, sz0=POD + 3.0, sz1=22.0, sw=1.7)
KC.box('roofFlat', -15.6, -23.6, 15.6, 43.6, 24.0, 24.3)
KC.band('white', [(-16.0, -24.0), (16.0, -24.0), (16.0, 44.0), (-16.0, 44.0)], 23.6, 24.4, 0.3)
for x in (-16.2, 15.9):
    KC.box('white', x, -24.0, x + 0.3, 44.0, 24.4, 25.5)
KC.box('white', -16.0, 43.7, 16.0, 44.0, 24.4, 25.5)
KC.box('white', -9.0, 26.0, 9.0, 40.0, 24.3, 30.5)
KC.box('roofFlat', -9.3, 25.7, 9.3, 40.3, 30.5, 30.9)
KC.opening('glass', 0.0, 26.0, 26.0, 15.0, 3.2, 0.0, -1.0, 'rect', 0.25)
for xs, nx in ((-9.0, -1.0), (9.0, 1.0)):
    KC.opening('glass', xs, 33.0, 26.0, 11.0, 3.2, nx, 0.0, 'rect', 0.25)
KC.box('white', -12.0, 44.0, 12.0, 54.0, -0.2, 16.0)
KC.box('roofFlat', -11.7, 44.3, 11.7, 53.7, 16.0, 16.3)
KC.band('white', [(-12.0, 44.0), (12.0, 44.0), (12.0, 54.0), (-12.0, 54.0)], 15.7, 16.5, 0.3)
for x in (-8.0, -4.0, 0.0, 4.0, 8.0):
    KC.opening('glass', x, 54.0, POD + 3.0, 1.6, 10.0, 0.0, 1.0, 'rect', 0.25)
for x in (-12.0, 12.0):
    KC.opening('glass', x, 49.0, POD + 3.0, 6.0, 9.0, -1.0 if x < 0 else 1.0, 0.0, 'rect', 0.25)
for x in (-30.0, -18.0, 18.0, 30.0):
    for y in (-62.0, -76.0, -89.0):
        if PLC.r(x, y) < PLC.reach - 6.0:
            KC.lamp(x, y, h=4.5, role='iron')

# ------------------------------------------------------------------ the streets (two of them bending) and the modernist villas in their gardens
ROADS = [[(-64.0 + 9.0 * math.sin(y / 55.0), y) for y in range(-170, 171, 10)],
         [(64.0 + 9.0 * math.sin(y / 55.0 + 1.2), y) for y in range(-170, 171, 10)],
         [(-170.0, 96.0), (170.0, 96.0)], [(-170.0, -128.0), (170.0, -128.0)]]
for line in ROADS:
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        l = math.hypot(bx - ax, by - ay)
        nx, ny = -(by - ay) / l * 3.5, (bx - ax) / l * 3.5
        quad = [(ax - nx, ay - ny), (bx - nx, by - ny), (bx + nx, by + ny), (ax + nx, ay + ny)]
        if all(PL.r(x, y) > PL.reach for x, y in quad):
            continue
        K.solid('road', [(x / S, y / S) for x, y in clip_to_plinth([(x * S, y * S) for x, y in quad], 0.03)], -0.3, 0.05)


def road_dist(x, y):
    best = 1e9
    for line in ROADS:
        for (ax, ay), (bx, by) in zip(line, line[1:]):
            dx, dy = bx - ax, by - ay
            t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
            best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def near_road(x, y, r):
    return road_dist(x, y) < 3.5 + r


VILLAS = []
CH = (-56.0, -124.0, 56.0, 84.0)                     # the church, its square and its lawn


def try_villa(cx, cy, a, w, d):
    R = 0.5 * math.hypot(w + 10.0, d + 10.0)        # with its garden
    if PL.r(cx, cy) + R > PL.reach - 3.0 or len(VILLAS) >= 32:
        return
    if CH[0] - R < cx < CH[2] + R and CH[1] - R < cy < CH[3] + R:
        return
    if near_road(cx, cy, 0.5 * min(w, d) + 2.0):
        return
    if any(math.hypot(cx - ox, cy - oy) < 0.5 * (math.hypot(w, d) + math.hypot(ow, od)) + 4.0 for ox, oy, oa, ow, od, oR in VILLAS):
        return
    VILLAS.append((cx, cy, a, w, d, R))


CAND = []
for line in ROADS:
    for side in (-1.0, 1.0):
        s_ = rng.uniform(0.0, 10.0)
        for (ax, ay), (bx, by) in zip(line, line[1:]):
            l = math.hypot(bx - ax, by - ay)
            tx, ty = (bx - ax) / l, (by - ay) / l
            while s_ < l:
                w, d = rng.uniform(11.0, 15.0), rng.uniform(9.0, 12.0)
                nx, ny = -ty * side, tx * side
                off = 3.5 + 7.0 + d / 2
                CAND.append((ax + tx * s_ + nx * off, ay + ty * s_ + ny * off, math.atan2(ty, tx) + (0.0 if side > 0 else math.pi), w, d))
                s_ += w + rng.uniform(8.0, 12.0)
            s_ -= l
rng.shuffle(CAND)                                    # every street gets its share before the cap
for c in CAND:
    try_villa(*c)
print('KAUNAS villas', len(VILLAS))

VW = ['#f2efe7', '#efe2c2', '#e6c88e', '#c9d4dc', '#e9d6c9', '#d8dfd0']
for k, c in enumerate(VW):
    M[f'kaVv{k}'] = material(f'kaVilla{k}', c, 0.8, vary=c, vary_scale=40.0, bump=0.15, bump_scale=500.0)
GARDENS = []
for k, (cx, cy, a, w, d, R) in enumerate(VILLAS):
    PL.set(cx, cy, a, 0.0)
    wall = f'v{rng.randrange(len(VW))}'
    h = rng.choice((6.8, 6.8, 10.0))
    rc = 2.6 if rng.random() < 0.4 else 0.0           # a rounded front corner
    if rc:
        K.box(wall, -w / 2 + rc, -d / 2, w / 2, d / 2, -0.2, h)
        K.box(wall, -w / 2, -d / 2 + rc, -w / 2 + rc, d / 2, -0.2, h)
        cylinder(f'kaCorner{k}', M['kaV' + wall], rc * S, (h + 0.2) * S, PL.p(-w / 2 + rc, -d / 2 + rc, -0.2), segs=24)
    else:
        K.box(wall, -w / 2, -d / 2, w / 2, d / 2, -0.2, h)
    if rc:
        outline = [(w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)] + [(-w / 2 + rc + rc * math.cos(t), -d / 2 + rc + rc * math.sin(t))
                                                                       for t in [math.pi * (1.0 + 0.5 * j / 8) for j in range(9)]]
    else:
        outline = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    K.solid('roofFlat', outline, h, h + 0.35)
    K.band('white', outline, h - 0.1, h + 0.5, 0.3)
    for st in range(int(h / 3.2)):
        z = 0.9 + st * 3.3
        K.opening('glass', 0.8 + rc / 2, -d / 2, z, w * 0.72 - rc, 1.6, 0.0, -1.0, 'rect', 0.25)
        for xs, nx in ((-w / 2, -1.0), (w / 2, 1.0)):
            K.opening('glass', xs, 0.5, z, d * 0.62, 1.6, nx, 0.0, 'rect', 0.25)
    K.opening('door', w / 2 - 2.2, -d / 2, 0.0, 1.2, 2.4, 0.0, -1.0, 'rect', 0.3)
    if rng.random() < 0.45:
        cylinder(f'kaStair{k}', M['kaWhite'], 2.0 * S, (h + 1.3) * S, PL.p(w / 2, d / 2 - 2.6, -0.2), segs=24)
        K.opening('glass', w / 2 + 1.98, d / 2 - 2.6, 1.0, 0.8, h - 1.2, 1.0, 0.0, 'rect', 0.2)
    if rng.random() < 0.6:
        x0 = -w / 2 + rc + 0.6
        K.box('white', x0, -d / 2 - 1.7, x0 + w * 0.42, -d / 2, 3.1, 3.35)
        K.box('white', x0, -d / 2 - 1.7, x0 + w * 0.42, -d / 2 - 1.55, 3.35, 4.3)
    gx0, gy0, gx1, gy1 = -w / 2 - 5.0, -d / 2 - 4.0, w / 2 + 5.0, d / 2 + 6.0      # the garden's hedge, a gate in front
    for x0, y0, x1, y1 in ((gx0, gy0, -1.2, gy0 + 0.8), (1.2, gy0, gx1, gy0 + 0.8), (gx0, gy1 - 0.8, gx1, gy1), (gx0, gy0, gx0 + 0.8, gy1), (gx1 - 0.8, gy0, gx1, gy1)):
        K.box('hedge', x0, y0, x1, y1, -0.2, 1.3)
    c, s_ = math.cos(a), math.sin(a)
    for u, v in ((-w / 2 - 2.0, d / 2 + 3.0), (w / 2 + 2.0, d / 2 + 3.0)):
        GARDENS.append(((cx + c * u - s_ * v) * S, (cy + s_ * u + c * v) * S))
PL.set()

# ------------------------------------------------------------------ trees: in the gardens, round the church, between the villas; people


def avoid(x, y, r):
    X, Y, R = x / S, y / S, r / S
    if -54.0 - R < X < 54.0 + R and -122.0 - R < Y < 78.0 + R:
        return True
    if near_road(X, Y, R + 1.0):
        return True
    return any(math.hypot(X - ox, Y - oy) < 0.5 * math.hypot(ow, od) + R + 1.0 for ox, oy, oa, ow, od, oR in VILLAS)


wood(None, lambda x, y: max([1.0 - math.hypot(x - gx, y - gy) / 0.05 for gx, gy in GARDENS] + [-1.0]), kind='broadleaf', size=0.034, cap=110,
     seed=59, avoid=avoid, gaps=0.1)
for k, area in enumerate(((-0.43, -0.2, 0.07), (0.43, -0.2, 0.07), (-0.43, 0.35, 0.07), (0.43, 0.35, 0.07), (0.0, 0.76, 0.06),
                          (-0.95, 0.4, 0.15), (0.95, 0.4, 0.15), (-0.95, -0.45, 0.15), (0.95, -0.45, 0.15),
                          (-0.5, 1.15, 0.15), (0.5, 1.15, 0.15), (-0.6, -1.25, 0.12), (0.6, -1.25, 0.12))):
    wood(None, area, kind='broadleaf', size=0.04, cap=40, seed=60 + k, avoid=avoid)

SC = PL.people_scale(exaggerate=1.5)
cs = [(rng.uniform(-36.0, 36.0), rng.uniform(-88.0, -56.0), 0.06) for k in range(14)]
cs += [(rng.uniform(-12.0, 12.0), -50.0 - 1.1 * i, POD * (1.0 - (i + 1) / 6.0)) for i in range(4)]
cs += [(rng.uniform(-20.0, 20.0), rng.uniform(-46.0, -42.0), POD) for k in range(4)]
cs += [(rng.uniform(-12.0, 12.0), rng.uniform(-20.0, 20.0), 24.3) for k in range(3)]
spots = [(x * 1.3, y * 1.3, z * 1.3) for x, y, z in cs]
for k in range(6):
    x, y = rng.choice(ROADS[k % 2][2:-2])
    spots.append((x + rng.uniform(-2.0, 2.0), y + rng.uniform(-4.0, 4.0), 0.05))
K.people(spots, SC, seed=19)

mats = {f'v{k}': M[f'kaVv{k}'] for k in range(len(VW))}
mats.update({'white': M['kaWhite'],
             'podium': material('kaPodium', '#d8d5ce', 0.8, vary='#cdc9c1', vary_scale=40.0),
             'pave': material('kaPave', '#cdc6b8', 0.85, vary='#c1baab', vary_scale=60.0, bump=0.2, bump_scale=500.0),
             'road': material('kaRoad', '#8c8984', 0.85, vary='#827f7a', vary_scale=40.0),
             'roofFlat': material('kaRoof', '#b9b5ad', 0.85, vary='#aeaaa2', vary_scale=60.0),
             'hedge': material('kaHedge', '#4d7838', 0.9, vary='#44702f', vary_scale=60.0, bump=0.4, bump_scale=600.0),
             'glass': material('kaGlass', '#2f3a44', 0.3),
             'dark': material('kaDark', '#2c2a28', 0.9),
             'door': material('kaDoor', '#4f3e30', 0.7),
             'iron': material('kaIron', '#3c3c3a', 0.5, metallic=0.6),
             'lampGlass': material('kaLampGlass', '#f1e8c8', 0.4)})
KC.build(mats, name='ch')
K.build(mats)
render('modernist-kaunas')
