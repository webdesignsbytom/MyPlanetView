# Umm el-Jimal, Jordan, the "black oasis", in the high-quality look (hq.py, parts.py, scenery.py). The
# ruined Byzantine and Umayyad town of black basalt on the pale desert plain: house compounds round their
# courtyards, their walls standing to broken heights, doorways under basalt lintels, here and there the
# transverse arches that carried the slab roofs, a few rooms still roofed with long basalt slabs, heaps of
# fallen stone at the walls' feet. The Barracks, its walled square with corner towers and its tall
# six-storey tower; the West Church's row of standing arches; the Cathedral with its column stumps and
# apse; the great reservoir with water in it. Visitors among the ruins, dry tussocks on the plain.
# Run: blender -b --factory-startup -P umm-el-jimal.py -- umm-el-jimal-1024.png 1024 umm-el-jimal.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(2024)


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


PL = HPlan(0.011)                                   # zoomed in on the town's middle
S = PL.S
K = Kit(PL)


def nz(x, y, f=1.0, s=0.29):
    return mnoise.noise(Vector((x * f, y * f, s)))


RES_C = (0.08, -0.22, 15.0)                          # the great reservoir: centre (tile), half side (m)


class Reservoir:
    """The great reservoir: a square basin sunk in the plain, lined with basalt."""
    order = 2

    def __init__(self, land):
        self.i_wall = land.mat(cavity(rubble('ujBasin', '#4a4541', '#3a3633', 0.5, 0.3, S, vary='#544e49'), 0.02, 0.5))
        self.i_mud = land.mat(material('ujMud', '#6f6250', 0.95, vary='#665a49', vary_scale=40.0))

    def local(self, x, y):
        return max(abs(x - RES_C[0]), abs(y - RES_C[1])) / S - RES_C[2]

    def shape(self, x, y, z):
        d = self.local(x, y)
        return z - 3.2 * S * sst(1.2, -0.2, d)

    def pick(self, z, nzv, x, y):
        d = self.local(x, y)
        if d < 1.4:
            return self.i_mud if d < -0.6 else self.i_wall
        return None

    def clear(self, x, y, r):
        return self.local(x, y) > 2.0 + r / S

    def dress(self):
        pass


COURTS = []                                         # compounds' courtyards, tile units: centre, turn, half sizes


class Courts:
    """The trodden earth inside the compounds, darker than the pale sand of the lanes."""
    order = 1

    def __init__(self, land):
        self.i_court = land.mat(material('ujCourt', '#ab9977', 0.95, vary='#a28f6e', vary_scale=40.0, bump=0.2, bump_scale=400.0))
        self.i_trod = land.mat(material('ujTrodden', '#c3b08b', 0.95, vary='#baa781', vary_scale=30.0, bump=0.2, bump_scale=400.0))

    def shape(self, x, y, z):
        return z

    def pick(self, z, nzv, x, y):
        m = (2.0 + 1.3 * (1.0 + nz(x, y, 40.0, 7.7))) * S      # a ragged margin of trodden ground round each compound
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
        return True

    def dress(self):
        pass


land = Land(base=lambda x, y: 0.003 * nz(x, y, 1.4) + 0.0015 * nz(x, y, 6.0), grass=('#d8caa8', '#cdb58a'))      # pale sand, warmer in soft patches
land.add(Reservoir(land))
land.add(Courts(land))


def gz(X, Y):
    return land.z(X * S, Y * S) / S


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


TAKEN = []


def free(poly):
    return not any(overlap(poly, q) for q in TAKEN)


# ------------------------------------------------------------------ ruined walls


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
            K.turned_box('basalt', x0 + ux * mid, y0 + uy * mid, piece + 0.05, t, -0.6, h, a)
        s += piece
    if door >= 0.0:
        for e in (-1.0, 1.0):
            m = door + e * 1.4
            K.turned_box('basalt', x0 + ux * m, y0 + uy * m, 1.0, t, -0.6, max(2.7, H * 0.8), a)
        K.turned_box('lintel', x0 + ux * door, y0 + uy * door, 3.9, t + 0.1, 2.3, 2.75, a)


def arch_x(x0, x1, yc, span, zs, role='basalt', rib=0.75):
    """A round arch in the plane x0..x1 spanning `span` across y, springing at height zs: its piers and voussoirs."""
    R = span / 2
    for yp in (yc - R - rib, yc + R):
        K.box(role, x0, yp, x1, yp + rib, -0.6, zs)
    n = 9
    for k in range(n):
        a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
        prof = [(yc + R * math.cos(a0), zs + R * math.sin(a0)), (yc + (R + rib) * math.cos(a0), zs + (R + rib) * math.sin(a0)),
                (yc + (R + rib) * math.cos(a1), zs + (R + rib) * math.sin(a1)), (yc + R * math.cos(a1), zs + R * math.sin(a1))]
        K.prism_x(role, x0, x1, prof)


def heap(x, y, n, r):
    for k in range(n):
        K.blob('rubble', x + rng.uniform(-r, r), y + rng.uniform(-r, r), 0.0, rng.uniform(1.0, 2.2), 0.5)


def compound(X, Y, a, w, d):
    """A house compound round its courtyard: outer walls, rooms along one or two sides, perhaps arches or a
    slab roof over a room, heaps of fallen stone."""
    PL.set(X, Y, a, gz(X, Y))
    H = rng.uniform(4.0, 9.0)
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
    kind = rng.random()
    if kind < 0.3:                                        # arches standing in a room, the slab roof gone
        k = rng.randrange(nroom)
        xa, xb = -w / 2 + w * k / nroom, -w / 2 + w * (k + 1) / nroom
        for x in (xa + (xb - xa) * 0.35, xa + (xb - xa) * 0.7):
            arch_x(x - 0.35, x + 0.35, d / 2 - rd / 2, rd - 1.4, min(H * 0.6, 3.0), rib=0.6)
    elif kind < 0.45:                                     # a room still roofed with basalt slabs
        k = rng.randrange(nroom)
        xa, xb = -w / 2 + w * k / nroom, -w / 2 + w * (k + 1) / nroom
        zr = H * 0.8                                      # its walls whole up to the slabs
        K.box('basalt', xa, d / 2 - rd - 0.45, xb, d / 2 - rd + 0.45, -0.6, zr)
        K.box('basalt', xa, d / 2 - 0.55, xb, d / 2 + 0.55, -0.6, zr)
        for x in (xa, xb):
            K.box('basalt', x - 0.45, d / 2 - rd, x + 0.45, d / 2, -0.6, zr)
        for j in range(int((xb - xa) / 0.9)):
            K.box('slab', xa + 0.9 * j + 0.05, d / 2 - rd - 0.2, xa + 0.9 * j + 0.85, d / 2 + 0.2, zr, zr + 0.35)
    for k in range(rng.randrange(2, 5)):
        x0, y0, x1, y1 = sides[rng.randrange(4)]
        f = rng.random()
        heap(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, 3, 1.4)
    PL.set()


# ------------------------------------------------------------------ the Barracks and its tower
BX, BY, BA = 0.6 / S, -0.72 / S, 0.04
PL.set(BX, BY, BA, gz(BX, BY))
BW, BD = 46.0, 38.0
for x0, y0, x1, y1 in ((-BW / 2, -BD / 2, BW / 2, -BD / 2), (BW / 2, -BD / 2, BW / 2, BD / 2), (BW / 2, BD / 2, -BW / 2, BD / 2), (-BW / 2, BD / 2, -BW / 2, -BD / 2)):
    ruin_wall(x0, y0, x1, y1, 1.6, 7.0, gaps=0.05, door=BW / 2 + 4.0 if y0 == y1 == -BD / 2 else -1.0)
for x, y in ((BW / 2, -BD / 2), (BW / 2, BD / 2), (-BW / 2, BD / 2)):
    K.box('basalt', x - 3.5, y - 3.5, x + 3.5, y + 3.5, -0.6, rng.uniform(7.5, 9.5))
for k in range(1, 6):                                     # the rooms round the inside
    x = -BW / 2 + BW * k / 6
    ruin_wall(x, BD / 2 - 7.0, x, BD / 2, 0.9, 5.5, gaps=0.1)
    ruin_wall(x, -BD / 2, x, -BD / 2 + 7.0, 0.9, 5.5, gaps=0.1)
ruin_wall(-BW / 2, BD / 2 - 7.0, BW / 2, BD / 2 - 7.0, 1.0, 5.5, gaps=0.15)
TX, TY = -BW / 2, -BD / 2                                 # the tall tower at the south-west corner
TW, THT = 5.0, 27.3                                      # drawn 1.4 times its size, so it reads as the landmark
K.box('basalt', TX - TW, TY - TW, TX + TW, TY + TW, -0.6, THT)
for zc in (4.8, 9.2, 13.7, 18.2, 22.7):
    K.band('lintel', [(TX - TW, TY - TW), (TX + TW, TY - TW), (TX + TW, TY + TW), (TX - TW, TY + TW)], zc, zc + 0.42, 0.17)
    for nx, ny, x, y in ((0.0, -1.0, TX, TY - TW), (-1.0, 0.0, TX - TW, TY)):
        K.opening('dark', x, y, zc + 1.1, 0.7, 2.0, nx, ny, 'round', 0.15)
K.box('basalt', TX - TW - 0.4, TY - TW - 0.4, TX + TW + 0.4, TY + TW + 0.4, THT, THT + 1.0)
K.box('lintel', TX - 0.17, TY - TW - 0.2, TX + 0.17, TY - TW - 0.05, 23.8, 26.6)  # the cross on its face
K.box('lintel', TX - 1.0, TY - TW - 0.2, TX + 1.0, TY - TW - 0.05, 25.3, 25.65)
K.opening('dark', TX, TY - TW, 0.0, 2.2, 3.4, 0.0, -1.0, 'rect', 0.2)
heap(BW / 2 - 6.0, -BD / 2 - 2.5, 4, 2.0)
heap(-BW / 2 + 9.0, BD / 2 + 2.0, 4, 2.0)
PL.set()
TAKEN.append(rect(BX, BY, BW + 16.0, BD + 16.0, BA))

# ------------------------------------------------------------------ the West Church and its row of arches
CX, CY, CA = -0.62 / S, -0.68 / S, -0.03
PL.set(CX, CY, CA, gz(CX, CY))
CW, CD = 39.0, 19.5                                       # drawn 1.3 times its size
for x0, y0, x1, y1 in ((-CW / 2, -CD / 2, CW / 2, -CD / 2), (CW / 2, -CD / 2, CW / 2, CD / 2), (CW / 2, CD / 2, -CW / 2, CD / 2), (-CW / 2, CD / 2, -CW / 2, -CD / 2)):
    ruin_wall(x0, y0, x1, y1, 1.5, 4.0, gaps=0.05, door=CD / 2 if x0 == x1 == -CW / 2 else -1.0)
for x in (-11.7, -3.9, 3.9, 11.7):
    arch_x(x - 0.6, x + 0.6, 0.0, CD - 3.1, 6.5, rib=1.1)
for k in range(9):                                        # the apse, its wall low
    a0, a1 = math.pi * (k / 9 - 0.5), math.pi * ((k + 1) / 9 - 0.5)
    r = 7.3
    xa, ya, xb, yb = CW / 2 + r * math.cos(a0), r * math.sin(a0), CW / 2 + r * math.cos(a1), r * math.sin(a1)
    K.turned_box('basalt', (xa + xb) / 2, (ya + yb) / 2, math.hypot(xb - xa, yb - ya) + 0.3, 1.1, -0.6, rng.uniform(1.5, 3.0), math.atan2(yb - ya, xb - xa))
heap(-4.0, -CD / 2 - 2.0, 4, 1.8)
PL.set()
TAKEN.append(rect(CX, CY, CW + 22.0, CD + 16.0, CA))

# ------------------------------------------------------------------ the Cathedral, its column stumps and apse
DX, DY, DA = -0.12 / S, 0.45 / S, 0.06
PL.set(DX, DY, DA, gz(DX, DY))
DW, DD = 38.0, 21.0
for x0, y0, x1, y1 in ((-DW / 2, -DD / 2, DW / 2, -DD / 2), (DW / 2, -DD / 2, DW / 2, DD / 2), (DW / 2, DD / 2, -DW / 2, DD / 2), (-DW / 2, DD / 2, -DW / 2, -DD / 2)):
    ruin_wall(x0, y0, x1, y1, 1.2, 4.8, gaps=0.12, door=10.5 if x0 == x1 == -DW / 2 else -1.0)
M['ujBasaltM'] = cavity(material('ujBasaltM', '#4d4844', 0.9, vary='#57514b', vary_scale=30.0, bump=0.5, bump_scale=300.0), 0.02, 0.5)
for y in (-4.0, 4.0):                                     # the arcades' column stumps
    for k in range(7):
        h = rng.uniform(1.0, 3.6)
        lathe(f'ujCol{k}{"n" if y > 0 else "s"}', M['ujBasaltM'], [(0.55 * S, -0.5 * S), (0.55 * S, h * S), (0.0, h * S)],
              PL.p(-DW / 2 + 5.0 + 4.3 * k, y, 0.0), segs=12)
for k in range(9):
    a0, a1 = math.pi * (k / 9 - 0.5), math.pi * ((k + 1) / 9 - 0.5)
    r = 6.5
    xa, ya, xb, yb = DW / 2 + r * math.cos(a0), r * math.sin(a0), DW / 2 + r * math.cos(a1), r * math.sin(a1)
    K.turned_box('basalt', (xa + xb) / 2, (ya + yb) / 2, math.hypot(xb - xa, yb - ya) + 0.3, 1.2, -0.6, rng.uniform(2.5, 4.5), math.atan2(yb - ya, xb - xa))
heap(6.0, DD / 2 + 2.0, 5, 2.2)
PL.set()
TAKEN.append(rect(DX, DY, DW + 26.0, DD + 16.0, DA))

# ------------------------------------------------------------------ the reservoir's water and steps
RX, RY, RH = RES_C[0] / S, RES_C[1] / S, RES_C[2]
K.box('water', RX - RH - 0.6, RY - RH - 0.6, RX + RH + 0.6, RY + RH + 0.6, -3.4, -1.9)
for k in range(6):
    K.box('lintel', RX - RH + 0.4, RY - RH + 2.0 + 1.1 * k, RX - RH + 0.4 + 3.0, RY - RH + 3.1 + 1.1 * k, -3.2, -2.8 + 0.5 * k)
for x0, y0, x1, y1 in ((-RH - 1.0, -RH - 1.0, RH + 1.0, -RH - 1.0), (RH + 1.0, -RH - 1.0, RH + 1.0, RH + 1.0), (RH + 1.0, RH + 1.0, -RH - 1.0, RH + 1.0),
                       (-RH - 1.0, RH + 1.0, -RH - 1.0, -RH - 1.0)):
    L = math.hypot(x1 - x0, y1 - y0)
    K.turned_box('lintel', RX + (x0 + x1) / 2, RY + (y0 + y1) / 2, L + 1.6, 1.6, -0.4, 0.35, math.atan2(y1 - y0, x1 - x0))
TAKEN.append(rect(RX, RY, 2 * RH + 14.0, 2 * RH + 14.0, 0.0))

# ------------------------------------------------------------------ the house compounds, the town's lanes between them
COMPOUNDS = []
tries = 0
while len(COMPOUNDS) < 150 and tries < 26000:          # the big compounds first, then smaller houses in the gaps
    tries += 1
    x, y = rng.uniform(-1.4, 1.4), rng.uniform(-1.4, 1.4)
    if tries < 14000:
        w, d = rng.uniform(14.0, 26.0), rng.uniform(12.0, 22.0)
    else:
        w, d = rng.uniform(9.0, 14.0), rng.uniform(9.0, 13.0)
    a = 0.12 * nz(x, y, 1.5) + rng.uniform(-0.05, 0.05)
    X, Y = x / S, y / S
    poly = rect(X, Y, w + rng.uniform(3.0, 6.0), d + rng.uniform(3.0, 6.0), a)
    if any(math.hypot(px * S, py * S) > 1.47 for px, py in rect(X, Y, w, d, a)):
        continue
    if not free(poly):
        continue
    TAKEN.append(poly)
    COMPOUNDS.append((X, Y, a, w, d))
rim_tries = 0
while rim_tries < 6000:                                  # small ruined houses along the rim, turned with it
    rim_tries += 1
    t, rr = rng.uniform(0.0, 2 * math.pi), rng.uniform(1.32, 1.44)
    w, d = rng.uniform(9.0, 13.0), rng.uniform(8.0, 10.5)
    X, Y, a = rr * math.cos(t) / S, rr * math.sin(t) / S, t + math.pi / 2
    poly = rect(X, Y, w + rng.uniform(3.0, 5.0), d + rng.uniform(3.0, 5.0), a)
    if any(math.hypot(px * S, py * S) > 1.47 for px, py in rect(X, Y, w, d, a)) or not free(poly):
        continue
    TAKEN.append(poly)
    COMPOUNDS.append((X, Y, a, w, d))
for X, Y, a, w, d in COMPOUNDS:
    compound(X, Y, a, w, d)
    COURTS.append((X * S, Y * S, math.cos(a), math.sin(a), w / 2 * S, d / 2 * S))
for X, Y, a, w, d in ((BX, BY, BA, BW, BD), (CX, CY, CA, CW, CD), (DX, DY, DA, DW, DD)):
    COURTS.append((X * S, Y * S, math.cos(a), math.sin(a), w / 2 * S, d / 2 * S))
print('JIMAL compounds', len(COMPOUNDS), 'tries', tries)
land.build()


def in_court(x, y, m):
    for cx, cy, c, s_, hw, hd in COURTS:
        if abs(x - cx) < hw + hd + m and abs(y - cy) < hw + hd + m:
            u, v = (x - cx) * c + (y - cy) * s_, -(x - cx) * s_ + (y - cy) * c
            if abs(u) < hw + m and abs(v) < hd + m:
                return True
    return False


STONES = 0                                                # loose basalt in the lanes, in little scatters
for k in range(110):
    x, y = rng.uniform(-1.42, 1.42), rng.uniform(-1.42, 1.42)
    if math.hypot(x, y) > 1.42 or in_court(x, y, 1.5 * S) or max(abs(x - RES_C[0]), abs(y - RES_C[1])) < (RES_C[2] + 3.0) * S:
        continue
    for j in range(rng.randrange(2, 6)):
        X, Y = x / S + rng.uniform(-3.0, 3.0), y / S + rng.uniform(-3.0, 3.0)
        if not in_court(X * S, Y * S, 1.0 * S):
            K.blob('rubble', X, Y, gz(X, Y), rng.uniform(0.3, 0.6), 0.55)
            STONES += 1
print('JIMAL stones', STONES)

SC = PL.people_scale(exaggerate=1.5)
spots = [(BX - 30.0 + rng.uniform(-4.0, 4.0), BY - 25.0 + rng.uniform(-4.0, 4.0)) for k in range(4)]
spots += [(CX + rng.uniform(-10.0, 10.0), CY - 12.0 + rng.uniform(-2.0, 2.0)) for k in range(4)]
spots += [(RX + rng.uniform(-14.0, 14.0), RY - RH - 4.0) for k in range(3)]
spots += [(DX - 24.0, DY + rng.uniform(-6.0, 6.0)) for k in range(3)]
K.people([(x, y, gz(x, y)) for x, y in spots], SC, seed=12)

K.build({'basalt': cavity(rubble('ujBasalt', '#4d4844', '#3d3936', 0.7, 0.4, S, vary='#58524c'), 0.02, 0.45),
         'lintel': cavity(material('ujLintel', '#55504a', 0.85, vary='#5e5852', vary_scale=40.0, bump=0.3, bump_scale=400.0), 0.02, 0.5),
         'slab': material('ujSlab', '#45413d', 0.9, vary='#4f4a45', vary_scale=40.0),
         'rubble': material('ujRubble', '#4a4541', 0.95, vary='#59534d', vary_scale=60.0, bump=0.8, bump_scale=200.0),
         'water': material('ujWater', '#5d7f74', 0.08, coat=0.6),
         'dark': material('ujDark', '#1f1c1a', 0.95)})
render('umm-el-jimal')
