# The Gedi Ruins, Kenya, in the high-quality look (hq.py, parts.py, scenery.py). The ruined Swahili town of
# coral stone in the coastal forest near Malindi: house compounds round their courtyards, walls standing
# to broken heights with their doorways under stone lintels, heaps of fallen coral rag; the Great Mosque
# with its rows of pillar stumps and the mihrab in its north wall; the Palace, its courts and rooms behind
# the tall pointed arch of its gateway; the Tomb of the Fluted Pillar and the Dated Tomb; the inner town
# wall; big trees standing among it all, paths of pale sand from one ruin to the next, a few visitors.
# Run: blender -b --factory-startup -P gedi-ruins.py -- gedi-ruins-1024.png 1024 gedi-ruins.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(1399)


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


PL = HPlan(0.0176)
S = PL.S
K = Kit(PL)


def nz(x, y, f=1.0, s=0.43):
    return mnoise.noise(Vector((x * f, y * f, s)))


def seg_dist(x, y, pts):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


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


TAKEN, COURTS = [], []


def free(poly):
    return not any(overlap(poly, q) for q in TAKEN)


def in_court(x, y, m):
    for cx, cy, c, s_, hw, hd in COURTS:
        if abs(x - cx) < hw + hd + m and abs(y - cy) < hw + hd + m:
            u, v = (x - cx) * c + (y - cy) * s_, -(x - cx) * s_ + (y - cy) * c
            if abs(u) < hw + m and abs(v) < hd + m:
                return True
    return False


# the paths of pale sand, tile units: in from the front, to the tombs, the mosque and the palace
PATHS = [[(0.1, -1.45), (0.05, -0.85), (-0.05, -0.62)], [(-0.05, -0.4), (-0.3, -0.18), (-0.42, -0.12)],
         [(-0.05, -0.4), (0.2, -0.2), (0.33, -0.05)], [(0.05, -0.85), (0.45, -0.62), (0.56, -0.5)]]
SANDS = [(-0.05, -0.5, 0.16)]                                # the Fluted Pillar's sand court
CLEAR = [(0.42, 0.3, 0.5), (-0.45, 0.05, 0.36), (-0.05, -0.5, 0.2), (0.62, -0.42, 0.13)]   # glades round the monuments


class Ground:
    """The forest floor; bare trodden earth in and round the ruins; the visitors' sand paths."""
    order = 2

    def __init__(self, land):
        self.i_court = land.mat(material('geCourt', '#9d8b6c', 0.95, vary='#948263', vary_scale=40.0, bump=0.2, bump_scale=400.0))
        self.i_trod = land.mat(material('geTrodden', '#8f8a5c', 0.95, vary='#868255', vary_scale=30.0, bump=0.2, bump_scale=400.0))
        self.i_path = land.mat(material('gePath', '#cbbd97', 0.95, vary='#c2b48d', vary_scale=60.0, bump=0.2, bump_scale=500.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        if any(seg_dist(x, y, line) < 0.026 + 0.004 * nz(x, y, 30.0) for line in PATHS):
            return self.i_path
        if any(math.hypot(x - sx, y - sy) < sr + 0.02 * nz(x, y, 12.0, 3.3) for sx, sy, sr in SANDS):
            return self.i_path
        m = (2.0 + 1.3 * (1.0 + nz(x, y, 40.0, 7.7))) * S
        trod = False
        for cx, cy, c, s_, hw, hd in COURTS:
            if abs(x - cx) < hw + hd + m and abs(y - cy) < hw + hd + m:
                u, v = (x - cx) * c + (y - cy) * s_, -(x - cx) * s_ + (y - cy) * c
                if abs(u) < hw and abs(v) < hd:
                    return self.i_court
                trod = trod or (abs(u) < hw + m and abs(v) < hd + m)
        if trod:
            return self.i_trod
        return None

    def clear(self, x, y, r):
        return not in_court(x, y, r + 1.0 * S) and all(seg_dist(x, y, line) > 0.02 + r for line in PATHS)

    def dress(self):
        pass


land = Land(base=lambda x, y: 0.003 * nz(x, y, 1.4) + 0.0015 * nz(x, y, 6.0), grass=('#6e7b41', '#7a8448'), earth='#6e7b41', cut='#6e7b41')
land.add(Ground(land))


def gz(X, Y):
    return land.z(X * S, Y * S) / S


M['geCoralM'] = cavity(material('geCoralM', '#c9c0ad', 0.9, vary='#bdb4a1', vary_scale=30.0, bump=0.4, bump_scale=300.0), 0.02, 0.5)


def ruin_wall(x0, y0, x1, y1, t, H, gaps=0.03, door=-1.0):
    """A straight wall from (x0, y0) to (x1, y1) in the current frame, t thick, broken into stones' worth
    of lengths standing to uneven heights about H, some fallen to the ground, a doorway under its lintel."""
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    a = math.atan2(uy, ux)
    s = 0.0
    while s < L - 0.2:
        piece = min(rng.uniform(2.2, 4.0), L - s)
        mid = s + piece / 2
        if door >= 0.0 and abs(mid - door) < 2.4:
            s += piece
            continue
        if rng.random() > gaps:
            h = H * rng.uniform(0.55, 1.0) if rng.random() > 0.05 else rng.uniform(0.8, 1.6)
            K.turned_box('coral', x0 + ux * mid, y0 + uy * mid, piece + 0.05, t, -0.6, h, a)
        s += piece
    if door >= 0.0:
        for e in (-1.0, 1.0):
            m = door + e * 1.4
            K.turned_box('coral', x0 + ux * m, y0 + uy * m, 1.0, t, -0.6, max(2.7, H * 0.8), a)
        K.turned_box('lintel', x0 + ux * door, y0 + uy * door, 3.9, t + 0.1, 2.3, 2.75, a)


def heap(x, y, n, r):
    for k in range(n):
        K.blob('rubble', x + rng.uniform(-r, r), y + rng.uniform(-r, r), 0.0, rng.uniform(1.0, 2.2), 0.5)


def compound(X, Y, a, w, d):
    """A house compound round its courtyard: outer walls, rooms along one or two sides, perhaps arches or a
    slab roof over a room, heaps of fallen stone."""
    PL.set(X, Y, a, gz(X, Y))
    H = rng.uniform(3.0, 6.0)
    t = 1.1
    sides = [(-w / 2, -d / 2, w / 2, -d / 2), (w / 2, -d / 2, w / 2, d / 2), (w / 2, d / 2, -w / 2, d / 2), (-w / 2, d / 2, -w / 2, -d / 2)]
    door_side = rng.randrange(4)
    for k, (x0, y0, x1, y1) in enumerate(sides):
        L = math.hypot(x1 - x0, y1 - y0)
        ruin_wall(x0, y0, x1, y1, t, H, door=rng.uniform(3.0, L - 3.0) if k == door_side else -1.0)
    rd = min(rng.uniform(5.0, 6.5), 0.45 * d)             # the rooms along the north side, maybe the west too
    ruin_wall(-w / 2, d / 2 - rd, w / 2, d / 2 - rd, 0.9, H * 0.8, gaps=0.2, door=rng.uniform(2.5, w - 2.5))
    nroom = max(1, int(w / 6.0))
    for k in range(1, nroom):
        x = -w / 2 + w * k / nroom
        ruin_wall(x, d / 2 - rd, x, d / 2, 0.8, H * 0.8, gaps=0.15)
    if rng.random() < 0.5:
        ruin_wall(-w / 2 + rd, -d / 2, -w / 2 + rd, d / 2 - rd, 0.9, H * 0.75, gaps=0.2, door=rng.uniform(2.5, d - rd - 2.5))
    if rng.random() < 0.15:                               # a room still under its flat roof
        k = rng.randrange(nroom)
        xa, xb = -w / 2 + w * k / nroom, -w / 2 + w * (k + 1) / nroom
        zr = H * 0.8                                      # its walls whole up to the slabs
        K.box('coral', xa, d / 2 - rd - 0.45, xb, d / 2 - rd + 0.45, -0.6, zr)
        K.box('coral', xa, d / 2 - 0.55, xb, d / 2 + 0.55, -0.6, zr)
        for x in (xa, xb):
            K.box('coral', x - 0.45, d / 2 - rd, x + 0.45, d / 2, -0.6, zr)
        for j in range(int((xb - xa) / 0.9)):
            K.box('slab', xa + 0.9 * j + 0.05, d / 2 - rd - 0.2, xa + 0.9 * j + 0.85, d / 2 + 0.2, zr, zr + 0.35)
    for k in range(rng.randrange(2, 5)):
        x0, y0, x1, y1 = sides[rng.randrange(4)]
        f = rng.random()
        heap(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, 3, 1.4)
    PL.set()



# ------------------------------------------------------------------ the Great Mosque: its hall, pillar stumps and mihrab
MX, MY, MA = -0.5 / S, 0.05 / S, 0.03
PL.set(MX, MY, MA, gz(MX, MY))
MW, MD = 28.0, 17.0
for x0, y0, x1, y1 in ((-MW / 2, -MD / 2, MW / 2, -MD / 2), (MW / 2, -MD / 2, MW / 2, MD / 2), (MW / 2, MD / 2, -MW / 2, MD / 2), (-MW / 2, MD / 2, -MW / 2, -MD / 2)):
    ruin_wall(x0, y0, x1, y1, 1.2, 4.6, gaps=0.04, door=MD / 2 if x0 == x1 == MW / 2 else (MW / 2 - 6.0 if y0 == y1 == -MD / 2 else -1.0))
for y in (-4.2, 0.0, 4.2):                                 # three rows of square pillars, broken off
    for k in range(6):
        x = -MW / 2 + 3.0 + 4.4 * k
        K.box('coral', x - 0.55, y - 0.55, x + 0.55, y + 0.55, -0.4, rng.uniform(1.0, 3.4))
for k in range(9):                                        # the mihrab, its apse out of the north wall
    a0, a1 = math.pi * k / 9, math.pi * (k + 1) / 9
    r = 1.9
    xa, ya, xb, yb = r * math.cos(a0), MD / 2 + r * math.sin(a0), r * math.cos(a1), MD / 2 + r * math.sin(a1)
    K.turned_box('coral', (xa + xb) / 2, (ya + yb) / 2, math.hypot(xb - xa, yb - ya) + 0.2, 0.9, -0.6, 5.0, math.atan2(yb - ya, xb - xa))
K.box('coral', MW / 2 + 1.0, -5.0, MW / 2 + 9.0, 3.0, -0.6, 0.9)    # the ablution court's cistern and well
K.box('water', MW / 2 + 1.6, -4.4, MW / 2 + 8.4, 2.4, 0.3, 0.75)
lathe('geWell', M['geCoralM'], [(1.6 * S, -0.5 * S), (1.6 * S, 1.0 * S), (1.0 * S, 1.0 * S), (1.0 * S, 0.2 * S), (0.0, 0.2 * S)], PL.p(MW / 2 + 5.0, 7.0, 0.0), segs=20)
heap(-6.0, -MD / 2 - 2.0, 4, 1.8)
PL.set()
TAKEN.append(rect(MX, MY, MW + 16.0, MD + 10.0, MA))
COURTS.append((MX * S, MY * S, math.cos(MA), math.sin(MA), MW / 2 * S, MD / 2 * S))

# ------------------------------------------------------------------ the Palace: courts and rooms behind its arched gateway
QX, QY, QA = 0.42 / S, 0.3 / S, -0.04
PL.set(QX, QY, QA, gz(QX, QY))
QW, QD = 44.0, 32.0
for x0, y0, x1, y1 in ((-QW / 2, -QD / 2, QW / 2, -QD / 2), (QW / 2, -QD / 2, QW / 2, QD / 2), (QW / 2, QD / 2, -QW / 2, QD / 2), (-QW / 2, QD / 2, -QW / 2, -QD / 2)):
    ruin_wall(x0, y0, x1, y1, 1.3, 6.0, gaps=0.03, door=-1.0)
ruin_wall(-QW / 2, 2.0, QW / 2, 2.0, 1.0, 5.5, gaps=0.08, door=QW / 2 - 6.0)
for x in (-QW / 2 + 9.0, -QW / 2 + 18.0, 6.0, 15.0):
    ruin_wall(x, 2.0, x, QD / 2, 0.9, 5.0, gaps=0.08, door=(QD / 2 - 2.0) / 2)
ruin_wall(-4.0, -QD / 2, -4.0, 2.0, 1.0, 5.0, gaps=0.08, door=9.0)
K.box('coral', -9.0, -QD / 2 - 2.4, -1.0, -QD / 2 + 1.0, -0.6, 8.6)     # the gateway, its pointed arch
K.box('lintel', -9.3, -QD / 2 - 2.7, -0.7, -QD / 2 + 1.2, 8.6, 9.0)
K.opening('dark', -5.0, -QD / 2 - 2.4, 0.0, 3.2, 5.8, 0.0, -1.0, 'pointed', 0.3)
K.opening('lintel', -5.0, -QD / 2 - 2.4, 0.0, 4.4, 6.8, 0.0, -1.0, 'pointed', 0.12)
for x, y in ((QW / 2 - 8.0, -QD / 2 - 2.0), (-QW / 2 + 4.0, QD / 2 + 2.0), (8.0, -6.0)):
    heap(x, y, 5, 2.2)
PL.set()
TAKEN.append(rect(QX, QY, QW + 8.0, QD + 8.0, QA))
COURTS.append((QX * S, QY * S, math.cos(QA), math.sin(QA), QW / 2 * S, QD / 2 * S))

# ------------------------------------------------------------------ the pillar tombs
for TX, TY, TA, pillar, fluted in ((-0.05 / S, -0.5 / S, 0.0, 10.8, True), (0.62 / S, -0.42 / S, 0.1, 5.2, False)):
    z = gz(TX, TY)
    PL.set(TX, TY, TA, z)
    for x0, y0, x1, y1 in ((-4.5, -3.5, 4.5, -3.5), (4.5, -3.5, 4.5, 3.5), (4.5, 3.5, -4.5, 3.5), (-4.5, 3.5, -4.5, -3.5)):
        L = math.hypot(x1 - x0, y1 - y0)
        K.turned_box('coral', (x0 + x1) / 2, (y0 + y1) / 2, L + 0.7, 0.7, -0.4, 1.3, math.atan2(y1 - y0, x1 - x0))
    K.box('coral', -1.6, 2.0, 1.6, 4.6, -0.4, 1.9)
    base = PL.p(0.0, 3.3, 1.9)
    if fluted:
        prof = [(0.95 * S, 0.0), (0.8 * S, 0.4 * S), (0.8 * S, pillar * S), (0.95 * S, (pillar + 0.3) * S), (0.5 * S, (pillar + 0.9) * S), (0.0, (pillar + 1.1) * S)]
        lathe(f'gePillar{int(TX)}', M['geCoralM'], prof, base, segs=16)
        for k in range(16):                               # its flutes
            a = 2 * math.pi * (k + 0.5) / 16
            K.box('coralDark', 0.78 * math.cos(a) - 0.08, 3.3 + 0.78 * math.sin(a) - 0.08, 0.78 * math.cos(a) + 0.08, 3.3 + 0.78 * math.sin(a) + 0.08,
                  2.3, 1.9 + pillar - 0.3)
    else:
        lathe(f'gePillar{int(TX)}', M['geCoralM'], [(0.9 * S, 0.0), (0.9 * S, pillar * S), (0.55 * S, (pillar + 0.5) * S), (0.0, (pillar + 0.6) * S)], base, segs=16)
    PL.set()
    TAKEN.append(rect(TX, TY, 16.0, 14.0, TA))
    COURTS.append((TX * S, TY * S, math.cos(TA), math.sin(TA), 4.5 * S, 3.5 * S))

# ------------------------------------------------------------------ the inner town wall, in straight runs across the back
WALL = [(-1.2, 0.62), (-0.55, 0.92), (0.2, 0.98), (0.85, 0.85)]
for (ax, ay), (bx, by) in zip(WALL, WALL[1:]):
    L = math.hypot(bx - ax, by - ay) / S
    ang = math.atan2(by - ay, bx - ax)
    PL.set(ax / S, ay / S, ang, gz(ax / S, ay / S))
    ruin_wall(0.0, 0.0, L, 0.0, 1.3, 3.6, gaps=0.08, door=L / 2 if ax > 0 else -1.0)
    PL.set()
    TAKEN.append(rect((ax + bx) / 2 / S, (ay + by) / 2 / S, L + 6.0, 10.0, ang))

# ------------------------------------------------------------------ the houses
COMPOUNDS = []
tries = 0
SIZES = (((14.0, 20.0), (12.0, 17.0)), ((10.0, 14.0), (9.0, 12.0)), ((7.0, 10.0), (7.0, 9.0)))
while len(COMPOUNDS) < 20 and tries < 20000:
    tries += 1
    if rng.random() < 0.7:                                   # along the paths, either side
        line = PATHS[rng.randrange(len(PATHS))]
        k = rng.randrange(len(line) - 1)
        (ax, ay), (bx, by) = line[k], line[k + 1]
        t, L = rng.random(), math.hypot(bx - ax, by - ay)
        off = rng.choice((-1.0, 1.0)) * rng.uniform(0.12, 0.38)
        x, y = ax + (bx - ax) * t - (by - ay) / L * off, ay + (by - ay) * t + (bx - ax) / L * off
    else:
        x, y = rng.uniform(-1.15, 1.15), rng.uniform(-1.15, 1.15)
    (w0, w1), (d0, d1) = SIZES[rng.choices((0, 1, 2), (3, 4, 3))[0] if tries < 10000 else 2]
    w, d = rng.uniform(w0, w1), rng.uniform(d0, d1)
    a = 0.15 * nz(x, y, 1.5) + rng.uniform(-0.05, 0.05)
    X, Y = x / S, y / S
    poly = rect(X, Y, w + rng.uniform(4.0, 9.0), d + rng.uniform(4.0, 9.0), a)
    if any(math.hypot(px * S, py * S) > 1.2 for px, py in rect(X, Y, w, d, a)) or not free(poly):
        continue
    if any(seg_dist(px * S, py * S, line) < 0.03 for px, py in poly for line in PATHS):
        continue
    TAKEN.append(poly)
    COMPOUNDS.append((X, Y, a, w, d))
for X, Y, a, w, d in COMPOUNDS:
    compound(X, Y, a, w, d)
    COURTS.append((X * S, Y * S, math.cos(a), math.sin(a), w / 2 * S, d / 2 * S))
print('GEDI houses', len(COMPOUNDS), 'tries', tries)
land.build()

# ------------------------------------------------------------------ the forest round and among the ruins, the visitors
def forest(x, y):                                          # whole canopy at the rim, tongues reaching in between the ruins, bays opening out
    rr = math.hypot(x, y) + 0.22 * math.sin(5.0 * math.atan2(y, x) + 1.3) + 0.3 * nz(x, y, 1.8, 8.3)
    return 0.8 * sst(0.6, 1.0, rr) + 0.25 * nz(x, y, 3.0, 5.1) - 0.1


def glade(x, y, r):
    return (in_court(x, y, 0.3 * r + 0.5 * S) or any(math.hypot(x - cx, y - cy) < cr + 0.3 * r for cx, cy, cr in CLEAR)
            or seg_dist(x, y, WALL) < 0.3 * r + 1.5 * S or any(seg_dist(x, y, line) < 0.03 for line in PATHS))


wood(land, forest, kind='broadleaf', size=0.09, density=2.0, cap=460, seed=21, gaps=0.05,
     colours=('#3f6a2c', '#4b7532', '#355a27'), avoid=glade)
wood(land, lambda x, y: 4.0 * (math.hypot(x, y) - 1.1), kind='broadleaf', size=0.035, density=2.2, cap=380, seed=23, gaps=0.0,
     colours=('#3a6229', '#456d2f', '#4f7834'), avoid=glade)          # the undergrowth right out to the rim
grass_drifts(land, lambda x, y: 5.0 * (math.hypot(x, y) - 1.2), size=0.024, density=1.6, cap=480, seed=33,
             colours=('#56702f', '#62783a', '#4b6a2c'), avoid=glade)
SC = PL.people_scale(exaggerate=1.5)
spots = []
for line in PATHS:
    for k in range(3):
        (ax, ay), (bx, by) = line[k % (len(line) - 1)], line[k % (len(line) - 1) + 1]
        t = rng.random()
        spots.append(((ax + (bx - ax) * t) / S + rng.uniform(-1.0, 1.0), (ay + (by - ay) * t) / S + rng.uniform(-1.0, 1.0)))
spots += [(MX + rng.uniform(-10.0, 10.0), MY + rng.uniform(-5.0, 5.0)) for k in range(3)]
spots += [(-0.05 / S + rng.uniform(-3.0, 3.0), -0.5 / S - 6.0) for k in range(2)]
K.people([(x, y, gz(x, y)) for x, y in spots], SC, seed=19)

K.build({'coral': cavity(rubble('geCoral', '#c9c0ad', '#b3aa98', 0.45, 0.25, S, vary='#bdb4a1'), 0.02, 0.45),
         'coralDark': material('geCoralDark', '#9f9786', 0.9),
         'lintel': cavity(material('geLintel', '#b8ae9b', 0.85, vary='#aea492', vary_scale=40.0, bump=0.3, bump_scale=400.0), 0.02, 0.5),
         'slab': material('geSlab', '#a9a08e', 0.9, vary='#b1a896', vary_scale=40.0),
         'rubble': material('geRubble', '#b4ab98', 0.95, vary='#a39a88', vary_scale=60.0, bump=0.8, bump_scale=200.0),
         'water': material('geWater', '#4f6f5f', 0.1, coat=0.5),
         'dark': material('geDark', '#2a2622', 0.95)})
render('gedi-ruins')
