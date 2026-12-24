# The Medina of Tétouan, Morocco, in the high-quality look (hq.py, parts.py, scenery.py). The white town
# packed tight on the foot of Jebel Dersa: hundreds of lime-washed houses with flat roof terraces behind
# their parapets, a few with courtyards and a tree, cut through by narrow paved alleys and two streets;
# the square minarets with their bands of green tiles and little green-roofed lanterns, the mosques'
# green-tiled roofs, the Great Mosque in the middle. At the front left the Feddan square (Place Hassan II)
# with its star of green and white tiles, its fountain and palms, and the white Royal Palace along its
# north side under green roofs with its great arched gate. Round the back and the east side the ochre
# rampart with its towers and gates; above it the wooded hill and the kasbah on its slope.
# Run: blender -b --factory-startup -P medina-of-tetouan.py -- medina-of-tetouan-1024.png 1024 medina-of-tetouan.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(1997)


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


PL = HPlan(0.006)
S = PL.S
K = Kit(PL)


def nz(x, y, f=1.0, s=0.53):
    return mnoise.noise(Vector((x * f, y * f, s)))


def in_poly(x, y, poly):
    inside, j = False, len(poly) - 1
    for i in range(len(poly)):
        (xi, yi), (xj, yj) = poly[i], poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def seg_dist(x, y, pts):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


# ------------------------------------------------------------------ the plan (tile units)
WALL = [(-1.34, -0.12), (-1.08, 0.3), (-0.62, 0.56), (0.05, 0.64), (0.62, 0.5), (1.0, 0.1), (1.12, -0.42), (1.25, -0.62)]   # straight runs, in from the rim
_a0 = math.atan2(WALL[-1][1], WALL[-1][0])
_a1 = math.atan2(WALL[0][1], WALL[0][0])
if _a1 > _a0:                                           # round the front, clockwise
    _a1 -= 2 * math.pi
MEDINA = WALL + [(1.53 * math.cos(_a0 + (_a1 - _a0) * k / 24), 1.53 * math.sin(_a0 + (_a1 - _a0) * k / 24)) for k in range(25)]   # paved out to the rim
SQ = (-0.62, -0.66, 0.25, 0.16)                       # the Feddan: centre, half sizes
PAL = (-0.88, -0.48, -0.36, -0.37)                    # the Royal Palace along its north side
KAS = (0.22, 1.1, 0.15, 0.11, 0.1)                    # the kasbah: centre, half sizes, turn
GATE_N, GATE_E = (-0.1, 0.622), (1.069, -0.2)
PATH = [(-0.1, 0.66), (-0.17, 0.76), (-0.02, 0.86), (0.1, 0.94), (0.2, 0.99)]
MAIN = [(-0.36, -0.6), (-0.1, -0.5), (0.25, -0.42), (0.6, -0.3), (0.82, -0.22), (1.05, -0.2)]
NORTH = [(-0.3, -0.5), (-0.25, -0.2), (-0.15, 0.15), (-0.12, 0.4), (-0.1, 0.6)]
STREETS = (MAIN, NORTH)
PEAKS = [(-0.1, 1.2, 0.22, 0.9, 0.42), (1.15, 0.75, 0.12, 0.35, 0.35), (-1.15, 0.85, 0.1, 0.35, 0.3)]


def base(x, y):
    r = math.hypot(x, y)
    hill = sum(A * math.exp(-((x - px) / sx) ** 2 - ((y - py) / sy) ** 2) for px, py, A, sx, sy in PEAKS)
    town = 0.05 * sst(-1.3, 0.8, y)
    return (hill + town + 0.003 * nz(x, y, 6.0)) * sst(1.47, 1.12, r)


def in_square(x, y, m=0.0):
    return abs(x - SQ[0]) < SQ[2] + m and abs(y - SQ[1]) < SQ[3] + m


class Town:
    """The medina's paving, the Feddan's tiles and the hill path."""
    order = 3

    def __init__(self, land):
        self.i_pave = land.mat(cavity(material('teAlley', '#d8ccb4', 0.9, vary='#cdbfa5', vary_scale=60.0, bump=0.25, bump_scale=500.0), 0.02, 0.6))
        self.i_sq = land.mat(material('teSquare', '#e8e0cf', 0.7, vary='#dfd6c3', vary_scale=40.0, bump=0.1, bump_scale=600.0))
        self.i_green = land.mat(material('teSqGreen', '#2f7a5a', 0.35, coat=0.4))
        self.i_white = land.mat(material('teSqWhite', '#f4f1e8', 0.4, coat=0.3))
        self.i_track = land.mat(material('teTrack', '#c2ad8a', 0.95, vary='#b5a07c', vary_scale=60.0, bump=0.3, bump_scale=400.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if in_square(x, y):
            dx, dy = (x - SQ[0]) / S, (y - SQ[1]) / S
            rr, a = math.hypot(dx, dy), math.atan2(dy, dx)
            star = 15.0 + 3.5 * math.cos(8.0 * a)
            if rr < 5.5:
                return self.i_white
            if abs(rr - star) < 1.4 or abs(rr - 25.0) < 0.9:
                return self.i_green
            return self.i_sq
        if in_poly(x, y, MEDINA) and seg_dist(x, y, WALL) > 0.008:
            return self.i_pave
        if seg_dist(x, y, PATH) < 0.012:
            return self.i_track
        return None

    def clear(self, x, y, r):
        return not in_poly(x, y, MEDINA) and seg_dist(x, y, WALL) > 0.03 + r and seg_dist(x, y, PATH) > 0.015 + r

    def dress(self):
        pass


land = Land(base=base, grass=('#7f9448', '#8a9c52'))
land.add(Town(land))
land.build()


def gz(X, Y):
    return land.z(X * S, Y * S) / S


def footing(X, Y, th, w, d):
    """The highest and lowest ground under a footprint w x d metres turned th at (X, Y)."""
    c, s_ = math.cos(th), math.sin(th)
    zs = [gz(X + u * c - v * s_, Y + u * s_ + v * c) for u in (-w / 2, 0.0, w / 2) for v in (-d / 2, d / 2)]
    return max(zs), min(zs)


def rect(cx, cy, w, d, a):
    c, s_ = math.cos(a), math.sin(a)
    return [(cx + u * c - v * s_, cy + u * s_ + v * c) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]


def overlap(p, q):
    for poly in (p, q):
        for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
            nx, ny = ay - by, bx - ax
            pa = [nx * x + ny * y for x, y in p]
            qa = [nx * x + ny * y for x, y in q]
            if max(pa) < min(qa) or max(qa) < min(pa):
                return False
    return True


GRID, POLYS = {}, []
CELL = 30.0


def keys(poly):
    xs, ys = [x for x, y in poly], [y for x, y in poly]
    return [(i, j) for i in range(int(math.floor(min(xs) / CELL)), int(math.floor(max(xs) / CELL)) + 1)
            for j in range(int(math.floor(min(ys) / CELL)), int(math.floor(max(ys) / CELL)) + 1)]


def is_free(poly):
    for k in keys(poly):
        for i in GRID.get(k, ()):
            if overlap(poly, POLYS[i]):
                return False
    return True


def take(poly):
    POLYS.append(poly)
    for k in keys(poly):
        GRID.setdefault(k, []).append(len(POLYS) - 1)


# ------------------------------------------------------------------ the Royal Palace on the Feddan
px0, py0, px1, py1 = (v / S for v in PAL)
PCX, PCY = (px0 + px1) / 2, (py0 + py1) / 2
PLN, PDP = px1 - px0, py1 - py0
z, zlo = footing(PCX, PCY, 0.0, PLN, PDP)
PL.set(PCX, PCY, 0.0, z)
K.box('palace', -PLN / 2, -PDP / 2, PLN / 2, PDP / 2, zlo - z - 0.6, 9.0)
K.band('tile', [(-PLN / 2, -PDP / 2), (PLN / 2, -PDP / 2), (PLN / 2, PDP / 2), (-PLN / 2, PDP / 2)], 8.3, 9.0, 0.3)
for a, b in ((-PLN / 2 + 9.0, -10.0), (10.0, PLN / 2 - 9.0)):
    K.hip('tile', a, -PDP / 2 + 1.0, b, PDP / 2 - 1.0, 9.0, 2.6, over=0.6)
    for k in range(int((b - a) / 4.2)):
        x = a + 2.1 + 4.2 * k
        K.opening('dark', x, -PDP / 2, 1.2, 2.0, 3.6, 0.0, -1.0, 'round', 0.2)
        K.opening('tile', x, -PDP / 2, 0.9, 2.8, 4.4, 0.0, -1.0, 'round', 0.12)
for sx in (-1.0, 1.0):                                  # the end pavilions
    xa, xb = sorted((sx * (PLN / 2 + 0.4), sx * PLN / 2 - sx * 9.0))  # standing proud of the block's end: no faces on top of each other
    K.box('palace', xa, -PDP / 2 - 1.0, xb, PDP / 2 + 0.4, 0.0, 11.5)
    K.band('tile', [(xa, -PDP / 2 - 1.0), (xb, -PDP / 2 - 1.0), (xb, PDP / 2 + 0.4), (xa, PDP / 2 + 0.4)], 10.8, 11.5, 0.3)
    K.hip('tile', xa, -PDP / 2 - 1.0, xb, PDP / 2 + 0.4, 11.5, 4.0, over=0.6)
K.box('palace', -10.0, -PDP / 2 - 3.0, 10.0, PDP / 2 + 0.4, 0.0, 13.5)       # the gate pavilion
K.band('tile', [(-10.0, -PDP / 2 - 3.0), (10.0, -PDP / 2 - 3.0), (10.0, PDP / 2 + 0.4), (-10.0, PDP / 2 + 0.4)], 12.7, 13.5, 0.35)
K.hip('tile', -10.0, -PDP / 2 - 3.0, 10.0, PDP / 2 + 0.4, 13.5, 5.0, over=0.7)
K.opening('tile', 0.0, -PDP / 2 - 3.0, 0.0, 8.0, 10.4, 0.0, -1.0, 'round', 0.14)
K.opening('bronze', 0.0, -PDP / 2 - 3.0, 0.0, 5.6, 8.6, 0.0, -1.0, 'round', 0.3)
for x in (-7.5, 7.5):
    K.opening('tile', x, -PDP / 2 - 3.0, 3.0, 1.6, 5.0, 0.0, -1.0, 'round', 0.14)
PL.set()

# the Feddan's fountain, lamps and palms
SQX, SQY = SQ[0] / S, SQ[1] / S
z = gz(SQX, SQY)
PL.set(SQX, SQY, 0.0, z)
for r_, z0, z1, role in ((4.2, -0.3, 0.8, 'marble'), (3.5, 0.6, 0.85, 'water'), (1.1, 0.8, 2.2, 'marble'), (1.8, 2.2, 2.45, 'marble')):
    pts = [(r_ * math.cos(math.pi * k / 8 + math.pi / 16), r_ * math.sin(math.pi * k / 8 + math.pi / 16)) for k in range(16)]
    K.solid(role, pts, z0, z1)
PL.set()
HW, HD = SQ[2] / S, SQ[3] / S
for k in range(6):
    x, y = SQX - HW + 2 * HW * (k + 0.5) / 6, SQY - HD + 3.0
    K.palm(x, y, 8.5 + 1.5 * (k % 2), z=gz(x, y), name=f'tePalm{k}')
for x, y in ((SQX - 14.0, SQY - 10.0), (SQX + 14.0, SQY - 10.0), (SQX - 14.0, SQY + 10.0), (SQX + 14.0, SQY + 10.0)):
    PL.set(0.0, 0.0, 0.0, gz(x, y))
    K.lamp(x, y, h=5.0, role='iron')
    PL.set()

# ------------------------------------------------------------------ mosques and their minarets


def minaret(X, Y, a, side, H, shaft):
    z, zlo = footing(X, Y, a, side, side)
    PL.set(X, Y, a, z)
    h2 = side / 2
    out = [(-h2, -h2), (h2, -h2), (h2, h2), (-h2, h2)]
    K.box(shaft, -h2, -h2, h2, h2, zlo - z - 0.6, H)
    for z0, z1 in ((0.52 * H, 0.6 * H), (0.78 * H, 0.86 * H)):
        K.band('tile', out, z0, z1, 0.08)
    for nx, ny, x, y in ((0.0, -1.0, 0.0, -h2), (-1.0, 0.0, -h2, 0.0)):
        K.opening('dark', x, y, 0.64 * H, 0.9, 2.2, nx, ny, 'round', 0.12)
        K.opening('dark', x, y, 0.3 * H, 0.7, 1.4, nx, ny, 'round', 0.12)
    K.merlons(out, H, closed=True, w=0.55, h=0.9, step=1.15, depth=0.45, role=shaft)
    l = side * 0.26
    K.box(shaft, -l, -l, l, l, H, H + 4.9)
    K.band('tile', [(-l, -l), (l, -l), (l, l), (-l, l)], H + 3.9, H + 4.9, 0.06)
    K.hip('tile', -l, -l, l, l, H + 4.9, 2.6, over=0.3)
    K.box('gold', -0.1, -0.1, 0.1, 0.1, H + 7.3, H + 9.6)
    for zb, rb in ((H + 8.2, 0.42), (H + 9.0, 0.32)):
        K.blob('gold', 0.0, 0.0, zb, rb, 1.0)
    PL.set()


def mosque(X, Y, a, w, d, naves, H, side, shaft):
    z, zlo = footing(X, Y, a, w, d)
    PL.set(X, Y, a, z)
    K.box('mosqueW', -w / 2, -d / 2, w / 2, d / 2, zlo - z - 0.6, 6.5)
    K.band('tile', [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)], 6.0, 6.5, 0.2)
    for k in range(naves):
        K.hip('tile', -w / 2 + w * k / naves, -d / 2 + 0.6, -w / 2 + w * (k + 1) / naves, d / 2 - 0.6, 6.5, 0.32 * w / naves, over=0.35)
    K.opening('door', 0.0, -d / 2, 0.0, 2.2, 3.6, 0.0, -1.0, 'round', 0.2)
    K.opening('tile', 0.0, -d / 2, 0.0, 3.2, 4.4, 0.0, -1.0, 'round', 0.12)
    PL.set()
    c, s_ = math.cos(a), math.sin(a)
    mx, my = -w / 2 + side / 2, -d / 2 + side / 2
    minaret(X + mx * c - my * s_, Y + mx * s_ + my * c, a, side, H, shaft)


MOSQUES = [(0.1, 0.05, 0.08, 40.0, 28.0, 4, 30.0, 5.8, 'minStone'), (-0.75, 0.1, -0.1, 22.0, 16.0, 2, 24.0, 4.6, 'minW'),
           (0.55, 0.35, 0.2, 22.0, 16.0, 2, 25.0, 4.6, 'minW'), (0.75, -0.62, 0.05, 20.0, 15.0, 2, 23.0, 4.4, 'minW'),
           (-0.22, -0.88, -0.05, 20.0, 15.0, 2, 22.0, 4.4, 'minStone'), (-1.05, -0.22, 0.12, 18.0, 14.0, 2, 21.0, 4.2, 'minW'),
           (0.82, 0.05, -0.15, 18.0, 14.0, 2, 22.0, 4.2, 'minW'), (-0.45, 0.45, 0.0, 18.0, 14.0, 2, 23.0, 4.4, 'minStone')]
for x, y, a, w, d, nv, H, side, shaft in MOSQUES:
    X, Y = x / S, y / S
    mosque(X, Y, a, w, d, nv, 1.3 * H, side, shaft)                  # minarets drawn tall, so they stand out of the white
    take(rect(X, Y, w + 4.0, d + 4.0, a))

# ------------------------------------------------------------------ the rampart, its towers and gates, the kasbah


def tower(x, y, ang, w, h, role):
    z, zlo = footing(x, y, ang, w, w)
    PL.set(x, y, ang, z)
    K.box(role, -w / 2, -w / 2, w / 2, w / 2, zlo - z - 1.0, h)
    K.merlons([(-w / 2, -w / 2), (w / 2, -w / 2), (w / 2, w / 2), (-w / 2, w / 2)], h, closed=True, w=0.8, h=1.0, step=1.6, depth=0.6, role=role)
    K.opening('dark', 0.0, -w / 2, h - 3.2, 0.6, 1.4, 0.0, -1.0, 'rect', 0.1)
    PL.set()


def wall_seg(ax, ay, bx, by, h, t, role):
    za, zb = gz(ax, ay), gz(bx, by)
    L, ang = math.hypot(bx - ax, by - ay), math.atan2(by - ay, bx - ax)
    top = max(za, zb) + h
    K.turned_box(role, (ax + bx) / 2, (ay + by) / 2, L + 0.6, t, min(za, zb) - 1.0, top, ang)
    PL.set((ax + bx) / 2, (ay + by) / 2, ang, 0.0)
    K.merlons([(-L / 2, -t / 2 + 0.3), (L / 2, -t / 2 + 0.3)], top, closed=False, w=0.8, h=1.0, step=1.7, depth=0.6, role=role)
    PL.set()


def run_wall(pts, h, t, role, gates):
    dense = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / 24.0))
        dense += [(ax + (bx - ax) * k / n, ay + (by - ay) * k / n) for k in range(n)]
    dense.append(pts[-1])
    for (ax, ay), (bx, by) in zip(dense, dense[1:]):
        wall_seg(ax, ay, bx, by, h, t, role)
    for i, (x, y) in enumerate(dense):
        j = min(i, len(dense) - 2)
        ang = math.atan2(dense[j + 1][1] - dense[j][1], dense[j + 1][0] - dense[j][0])
        if (i % 3 == 0 or i == len(dense) - 1) and all(math.hypot(x - gx, y - gy) > 16.0 for gx, gy in gates):
            tower(x, y, ang, 7.0, h + 2.5, role)
    for gx, gy in gates:
        i = min(range(len(dense) - 1), key=lambda k: seg_dist(gx, gy, dense[k:k + 2]))
        (ax, ay), (bx, by) = dense[i], dense[i + 1]
        ang = math.atan2(by - ay, bx - ax)
        PL.set(gx, gy, ang, gz(gx, gy))
        K.box(role, -6.0, -t / 2 - 0.4, 6.0, t / 2 + 0.4, -1.0, h + 2.0)
        K.opening('tile', 0.0, -t / 2 - 0.4, 0.0, 6.2, 8.2, 0.0, -1.0, 'round', 0.12)
        K.opening('dark', 0.0, -t / 2 - 0.4, 0.0, 4.4, 6.8, 0.0, -1.0, 'round', 0.3)
        K.merlons([(-6.0, -t / 2 - 0.4), (6.0, -t / 2 - 0.4), (6.0, t / 2 + 0.4), (-6.0, t / 2 + 0.4)], h + 2.0, closed=True,
                  w=0.8, h=1.0, step=1.7, depth=0.6, role=role)
        PL.set()
        for u in (-9.5, 9.5):
            tower(gx + u * math.cos(ang), gy + u * math.sin(ang), ang, 7.5, h + 5.0, role)


run_wall([(x / S, y / S) for x, y in WALL], 8.0, 2.6, 'rampart', gates=[(GATE_N[0] / S, GATE_N[1] / S), (GATE_E[0] / S, GATE_E[1] / S)])
KX, KY, KW, KD, KA = KAS[0] / S, KAS[1] / S, KAS[2] / S, KAS[3] / S, KAS[4]
kc, ks = math.cos(KA), math.sin(KA)
KCORN = [(KX + u * kc - v * ks, KY + u * ks + v * kc) for u, v in ((-KW, -KD), (KW, -KD), (KW, KD), (-KW, KD))]
for (ax, ay), (bx, by) in zip(KCORN, KCORN[1:] + KCORN[:1]):
    wall_seg(ax, ay, bx, by, 7.0, 2.2, 'rampart')
for x, y in KCORN:
    tower(x, y, KA, 8.0, 10.5, 'rampart')
z, zlo = footing(KX + 4.0, KY + 4.0, KA, 26.0, 14.0)
PL.set(KX + 4.0, KY + 4.0, KA, z)
K.box('houseA', -13.0, -7.0, 13.0, 7.0, zlo - z - 0.6, 6.5)
K.box('roofTop', -12.6, -6.6, 12.6, 6.6, 6.5, 6.6)
K.opening('door', 0.0, -7.0, 0.0, 2.0, 3.0, 0.0, -1.0, 'round', 0.2)
PL.set()

# ------------------------------------------------------------------ the houses, packed in with alleys between
take(rect(SQX, SQY, 2 * HW + 3.0, 2 * HD + 3.0, 0.0))
take(rect(PCX, PCY - 1.5, PLN + 4.0, PDP + 7.0, 0.0))
WALL_M = [(x / S, y / S) for x, y in WALL]
STREETS_M = [[(x / S, y / S) for x, y in line] for line in STREETS]
WHITES = ['houseA'] * 5 + ['houseB'] * 4 + ['houseC'] * 3 + ['houseBlue', 'houseOchre']
HOUSES = []


def try_house(X, Y, w, d, a, gap):
    poly = rect(X, Y, w + gap, d + gap, a)
    if not all(in_poly(px * S, py * S, MEDINA) and math.hypot(px * S, py * S) < 1.47 for px, py in poly):
        return False
    if seg_dist(X, Y, WALL_M) < 0.5 * math.hypot(w, d) + 3.5:
        return False
    if any(seg_dist(X, Y, line) < 0.5 * math.hypot(w, d) + 3.6 for line in STREETS_M):
        return False
    if not is_free(poly):
        return False
    take(poly)
    HOUSES.append((X, Y, w, d, a))
    return True


# quarters, each laid out on its own slightly turned grid of plots (a house a plot, now and then two
# plots as one big courtyard house, a plot left open for a little square), then the gaps between the
# quarters filled with smaller houses
SEEDS = []
while len(SEEDS) < 11:
    x, y = rng.uniform(-1.3, 1.25), rng.uniform(-1.3, 0.7)
    if in_poly(x, y, MEDINA) and all(math.hypot(x - u, y - v) > 0.42 for u, v, a in SEEDS):
        SEEDS.append((x, y, rng.uniform(-0.45, 0.45)))
CW, CD = 12.6, 10.6
for q, (qx, qy, qa) in enumerate(SEEDS):
    c, s_ = math.cos(qa), math.sin(qa)
    QX, QY = qx / S, qy / S
    span = int(0.75 / S / CD) + 1
    for j in range(-span, span + 1):
        row_shift = rng.uniform(0.0, CW)
        i = -span
        while i <= span:
            u, v = i * CW + row_shift + rng.uniform(-0.5, 0.5), j * CD + rng.uniform(-0.4, 0.4)
            X, Y = QX + u * c - v * s_, QY + u * s_ + v * c
            i += 1
            near = min(range(len(SEEDS)), key=lambda k: math.hypot(X * S - SEEDS[k][0], Y * S - SEEDS[k][1]))
            if near != q or rng.random() < 0.05:
                continue
            two = rng.random() < 0.2
            w = (2 * CW if two else CW) - 2.2 - rng.uniform(0.0, 1.2)
            d = CD - 2.2 - rng.uniform(0.0, 1.0)
            if two:
                X, Y = X + 0.5 * CW * c, Y + 0.5 * CW * s_
            if try_house(X, Y, w, d, qa, 1.8):
                i += 1 if two else 0
tries = 0
while tries < 6000:                                     # the front edge: houses turned along the rim, up to it
    tries += 1
    t, rr = rng.uniform(0.0, 2 * math.pi), rng.uniform(1.3, 1.46)
    x, y = rr * math.cos(t), rr * math.sin(t)
    if in_poly(x, y, MEDINA):
        try_house(x / S, y / S, rng.uniform(6.0, 10.0), rng.uniform(6.0, 8.5), t + math.pi / 2, 2.0)
while tries < 26000:
    tries += 1
    x, y = rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 0.8)
    if in_poly(x, y, MEDINA):
        try_house(x / S, y / S, rng.uniform(6.0, 10.0), rng.uniform(6.0, 9.0), 0.45 * nz(x, y, 1.1), 2.2)
print('TETOUAN houses', len(HOUSES), 'tries', tries)

for X, Y, w, d, a in HOUSES:
    z, zlo = footing(X, Y, a, w, d)
    PL.set(X, Y, a, z)
    role = rng.choice(WHITES)
    st = rng.choice((2, 2, 3, 3, 3, 4))
    h = 3.1 * st + 0.3
    K.box(role, -w / 2, -d / 2, w / 2, d / 2, zlo - z - 0.5, h)
    if rng.random() < 0.05:                               # a zawiya under green tiles
        K.hip('tile', -w / 2, -d / 2, w / 2, d / 2, h, 0.3 * min(w, d), over=0.35)
    else:
        t = 0.35
        for x0, y0, x1, y1 in ((-w / 2, -d / 2, w / 2, -d / 2 + t), (-w / 2, d / 2 - t, w / 2, d / 2), (-w / 2, -d / 2, -w / 2 + t, d / 2),
                               (w / 2 - t, -d / 2, w / 2, d / 2)):
            K.box(role, x0, y0, x1, y1, h, h + 0.75)
        K.box('roofTop', -w / 2 + t, -d / 2 + t, w / 2 - t, d / 2 - t, h, h + 0.08)
        if w * d > 110.0 and rng.random() < 0.4:            # a courtyard, now and then with its tree
            K.box('patio', -1.8, -1.8, 1.8, 1.8, h, h + 0.12)
            if rng.random() < 0.4:
                K.blob('leaf', 0.0, 0.0, h + 0.9, 1.7, 0.65)
        elif rng.random() < 0.35:                           # a room on the roof
            K.box(role, w / 2 - 3.8, d / 2 - 3.4, w / 2 - 0.35, d / 2 - 0.35, h, h + 2.4)
            K.box('roofTop', w / 2 - 3.65, d / 2 - 3.25, w / 2 - 0.5, d / 2 - 0.5, h + 2.4, h + 2.48)
    for s in range(1, st):
        zw = 0.9 + 3.1 * s
        nw = max(1, int(w / 4.5))
        for k in range(nw):
            K.opening('dark', -w / 2 + (k + 0.5) * w / nw, -d / 2, zw, 0.75, 1.1, 0.0, -1.0, 'rect' if rng.random() < 0.7 else 'round', 0.1)
        nd = max(1, int(d / 4.5))
        for k in range(nd):
            K.opening('dark', -w / 2, -d / 2 + (k + 0.5) * d / nd, zw, 0.75, 1.1, -1.0, 0.0, 'rect' if rng.random() < 0.7 else 'round', 0.1)
    if rng.random() < 0.5:
        K.opening('door', rng.uniform(-w / 4, w / 4), -d / 2, 0.0, 1.2, 2.3, 0.0, -1.0, 'round', 0.12)
PL.set()

# ------------------------------------------------------------------ the hill's woods, the people


def hill_mask(x, y):
    if in_poly(x, y, MEDINA) or seg_dist(x, y, WALL) < 0.05 or seg_dist(x, y, PATH) < 0.03:
        return -1.0
    u = (x - KAS[0]) * math.cos(KAS[4]) + (y - KAS[1]) * math.sin(KAS[4])
    v = -(x - KAS[0]) * math.sin(KAS[4]) + (y - KAS[1]) * math.cos(KAS[4])
    if abs(u) < KAS[2] + 0.05 and abs(v) < KAS[3] + 0.05:
        return -1.0
    return 0.35 + 0.6 * nz(x, y, 3.0, 4.1)


wood(land, hill_mask, kind='mixed', size=0.04, density=1.15, cap=380, seed=12)
grass_drifts(land, hill_mask, size=0.024, cap=160, seed=13, colours=('#8a8f48', '#97954f', '#7a8a40'))

SC = PL.people_scale(exaggerate=1.5)
spots = [(SQX + rng.uniform(-HW + 4.0, HW - 4.0), SQY + rng.uniform(-HD + 6.0, HD - 3.0)) for k in range(16)]
for line in STREETS_M:
    for k in range(6):
        (ax, ay), (bx, by) = line[k % (len(line) - 1)], line[k % (len(line) - 1) + 1]
        t = rng.random()
        spots.append((ax + (bx - ax) * t + rng.uniform(-1.5, 1.5), ay + (by - ay) * t + rng.uniform(-1.5, 1.5)))
K.people([(x, y, gz(x, y)) for x, y in spots if math.hypot(x - SQX, y - SQY) > 6.0], SC, seed=31)

M['trunk'] = material('teTrunk', '#8a7458', 0.9, vary='#7c684e', vary_scale=40.0, bump=0.4, bump_scale=300.0)
K.build({'houseA': cavity(material('teWhiteA', '#f1eee6', 0.85, vary='#e9e5dc', vary_scale=30.0, bump=0.15, bump_scale=400.0), 0.02, 0.55),
         'houseB': cavity(material('teWhiteB', '#ebe6da', 0.85, vary='#e2ddd0', vary_scale=30.0, bump=0.15, bump_scale=400.0), 0.02, 0.55),
         'houseC': cavity(material('teWhiteC', '#f5f3ee', 0.85, vary='#eeebe4', vary_scale=30.0, bump=0.15, bump_scale=400.0), 0.02, 0.55),
         'houseBlue': cavity(material('teBlue', '#dbe5ec', 0.85, vary='#d2dde5', vary_scale=30.0), 0.02, 0.55),
         'houseOchre': cavity(material('teOchre', '#ead9b9', 0.85, vary='#e1cfad', vary_scale=30.0), 0.02, 0.55),
         'roofTop': material('teRoof', '#d9d1c3', 0.9, vary='#cfc6b6', vary_scale=40.0),
         'patio': material('tePatio', '#8d8170', 0.9),
         'leaf': material('teLeaf', '#4f7a3a', 0.85, vary='#5b8743', vary_scale=40.0, bump=0.4, bump_scale=120.0),
         'palace': cavity(material('tePalace', '#f6f4ee', 0.75, vary='#efece4', vary_scale=40.0), 0.02, 0.5),
         'mosqueW': cavity(material('teMosque', '#f2efe7', 0.8, vary='#e9e5dc', vary_scale=40.0), 0.02, 0.5),
         'minW': cavity(material('teMinW', '#f0ece2', 0.8, vary='#e7e2d6', vary_scale=40.0), 0.02, 0.5),
         'minStone': cavity(material('teMinStone', '#d8c39c', 0.85, vary='#cdb68c', vary_scale=30.0, bump=0.2, bump_scale=400.0), 0.02, 0.5),
         'tile': material('teTile', '#2f7d5b', 0.3, vary='#2a7052', vary_scale=200.0, bump=0.2, bump_scale=900.0, coat=0.5),
         'rampart': cavity(rubble('teRampart', '#c9a878', '#b39264', 0.6, 0.35, S, vary='#bf9d6c'), 0.02, 0.5),
         'gold': material('teGold', '#c9a44c', 0.3, metallic=0.8),
         'bronze': material('teBronze', '#8a6a3a', 0.4, metallic=0.6),
         'marble': material('teMarble', '#f3f0e8', 0.4),
         'water': material('teWater', '#4f9fb0', 0.08, coat=0.6),
         'door': material('teDoor', '#2e6e58', 0.6),
         'dark': material('teDark', '#2f2a26', 0.95),
         'palm': material('tePalmLeaf', '#5b7d3a', 0.8, vary='#668a43', vary_scale=40.0),
         'iron': material('teIron', '#2d2d2b', 0.5, metallic=0.6),
         'lampGlass': material('teLampGlass', '#f1e8c8', 0.4)})
render('medina-of-tetouan')
