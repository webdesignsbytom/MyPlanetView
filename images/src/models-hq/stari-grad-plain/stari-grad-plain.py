# Stari Grad Plain on Hvar, Croatia, in the high-quality look (hq.py, parts.py, scenery.py): the field
# grid the Greeks of Pharos laid out in the 4th century BC and still farmed, long rectangular plots
# between dry-stone walls along the old roads, vineyards in rows on the red earth, olive groves,
# lavender, cereal and garden plots, a fallow plot gone to scrub; a trim (the corbelled stone hut) and
# gomile (heaps of cleared stones) among them, a small stone chapel with its bell-cote at the crossroads;
# the macchia-covered hills rising behind.
# Run: blender -b --factory-startup -P stari-grad-plain.py -- stari-grad-plain-1024.png 1024 stari-grad-plain.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
rng = random.Random(384)


class HPlan(Plan):
    """A Plan in metres from the tile's centre; set() puts a frame (centre, turn, floor) in place."""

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


PL = HPlan(0.014)
S = PL.S
K = Kit(PL)
R_M = (PLINTH_R - 0.006) / S                              # the base's radius in metres
RL = R_M - 3.0                                            # how far out the fields' walls and rows run


def nz(x, y, f=1.0, s=0.31):
    return mnoise.noise(Vector((x * f, y * f, s)))


TA = -math.pi / 4                                         # the frame whose x runs across the picture, -y toward the camera
BA = TA + math.radians(18.0)                              # the grid turned a little, its long plots running away
CB, SB = math.cos(BA), math.sin(BA)


def T(x, y):
    """The plain's frame (metres) to tile units."""
    return (x * CB - y * SB) * S, (x * SB + y * CB) * S


def F(x, y):
    """Tile units to the plain's frame (metres)."""
    X, Y = x / S, y / S
    return X * CB + Y * SB, -X * SB + Y * CB


XE = [-102.0, -68.0, -34.0, 0.0, 34.0, 68.0, 102.0]       # the plots' long sides (frame x); the old road runs on x = 0
YE = [-104.0, -50.0, 4.0, 58.0]                            # their ends (frame y); the cross road runs on y = 4
RW, WW = 2.6, 1.35                                         # the roads' half width, a wall's width
HILL0 = 56.0                                               # where the hills begin to rise


def hill(fx, fy):
    """The hills behind the plain, in metres."""
    return 32.0 * sst(HILL0, HILL0 + 40.0, fy + 6.0 * nz(fx * 0.02, fy * 0.02, 1.0, 2.0)) + 1.5 * nz(fx * 0.05, fy * 0.05, 1.0, 4.4)


def base(x, y):
    fx, fy = F(x, y)
    return (hill(fx, fy) * S) * sst(1.47, 1.24, math.hypot(x, y)) + 0.0006 * nz(x, y, 6.0)


# the plots: (column, row) -> what grows there
KINDS = {(0, 0): 'olive', (1, 0): 'vine', (2, 0): 'lavender', (3, 0): 'vine', (4, 0): 'cereal', (5, 0): 'olive',
         (0, 1): 'vine', (1, 1): 'cereal', (2, 1): 'vine', (3, 1): 'olive', (4, 1): 'garden', (5, 1): 'vine',
         (0, 2): 'fallow', (1, 2): 'olive', (2, 2): 'cereal', (3, 2): 'vine', (4, 2): 'lavender', (5, 2): 'fallow'}


def plot_rect(i, j):
    """A plot's inside (frame metres), within its walls and off the roads."""
    x0, x1, y0, y1 = XE[i], XE[i + 1], YE[j], YE[j + 1]
    x0 = x0 + (RW + WW if x0 == 0.0 else WW / 2)
    x1 = x1 - (RW + WW if x1 == 0.0 else WW / 2)
    y0 = y0 + (RW + WW if y0 == 4.0 else WW / 2)
    y1 = y1 - (RW + WW if y1 == 4.0 else WW / 2)
    return x0, y0, x1, y1


def fit(rc, R):
    """The biggest part of a plot, cut square at its outer end or side, whose corners stay within R."""
    x0, y0, x1, y1 = rc
    if all(math.hypot(px, py) < R for px in (x0, x1) for py in (y0, y1)):
        return rc
    fx_out = 0 if abs(x0) > abs(x1) else 1                 # which side and end lie outward
    fy_out = 0 if abs(y0) > abs(y1) else 1
    best, area = None, 0.0
    for m in range(13):
        t = m / 12.0
        xs = [x0, x1]
        xs[fx_out] = xs[fx_out] + (xs[1 - fx_out] - xs[fx_out]) * 0.6 * t
        xo = xs[fx_out]
        yi = (y0, y1)[1 - fy_out]
        if R ** 2 - xo ** 2 <= 0.0 or abs(yi) >= math.sqrt(R ** 2 - xo ** 2):
            continue
        lim = math.sqrt(R ** 2 - xo ** 2)
        ys = [y0, y1]
        ys[fy_out] = math.copysign(min(abs(ys[fy_out]), lim - 0.01), ys[fy_out]) if abs(ys[fy_out]) > lim else ys[fy_out]
        if (ys[1] - ys[0]) < 18.0 or abs(xs[1] - xs[0]) < 14.0:
            continue
        a = (xs[1] - xs[0]) * (ys[1] - ys[0])
        if a > area:
            best, area = (xs[0], ys[0], xs[1], ys[1]), a
    return best


PLOTS = {}
for k in KINDS:
    rc = plot_rect(*k)
    cx, cy = (rc[0] + rc[2]) / 2, (rc[1] + rc[3]) / 2
    R = R_M - 3.5 - 4.0 * (0.5 + 0.5 * nz(math.cos(math.atan2(cy, cx)) * 2.0, math.sin(math.atan2(cy, cx)) * 2.0, 1.0, 9.1)) - WW
    got = fit(rc, R)
    if got:
        PLOTS[k] = got
print('STARI plots', len(PLOTS), 'of', len(KINDS))


def plot_at(fx, fy):
    for k, (x0, y0, x1, y1) in PLOTS.items():
        if x0 < fx < x1 and y0 < fy < y1:
            return k
    return None


class Fields:
    """The old roads' gravel, the plots' red earth and stubble; the scenery keeps off the rows."""
    order = 5

    def __init__(self, land):
        self.i_road = land.mat(material('sgRoad', '#cdbf9f', 0.95, vary='#c2b493', vary_scale=60.0, bump=0.3, bump_scale=600.0))
        self.i_red = land.mat(material('sgEarth', '#a77b62', 0.95, vary='#9c735c', vary_scale=40.0, bump=0.3, bump_scale=500.0))
        self.i_straw = land.mat(material('sgStraw', '#cdb877', 0.95, vary='#c3ad6c', vary_scale=40.0, bump=0.3, bump_scale=500.0))

    def shape(self, x, y, z):
        return z

    def road(self, x, y):
        fx, fy = F(x, y)
        if math.hypot(x, y) > 1.36 + 0.04 * nz(x, y, 9.0):
            return False
        return (abs(fx) < RW and fy < HILL0 + 8.0) or (abs(fy - 4.0) < RW and abs(fx) < 104.0)

    def pick(self, z, nzv, x, y):
        if self.road(x, y):
            return self.i_road
        fx, fy = F(x, y)
        k = plot_at(fx, fy)
        if k is None:
            return None
        if KINDS[k] in ('vine', 'lavender', 'garden'):
            return self.i_red
        if KINDS[k] == 'cereal':
            return self.i_straw
        return None

    def clear(self, x, y, r):
        if self.road(x, y):
            return False
        fx, fy = F(x, y)
        k = plot_at(fx, fy)
        return k is None or KINDS[k] in ('olive', 'fallow')

    def dress(self):
        pass


land = Land(base=base, grass=('#8ea457', '#97ab5e'), earth='#8ea457', cut='#8ea457')
FIELDS = land.add(Fields(land))
land.build()
ZC = land.z(0.0, 0.0) / S
PL.set(0.0, 0.0, BA, ZC)


def gz(fx, fy):
    """The ground in metres, from the frame's floor."""
    return land.z(*T(fx, fy)) / S - ZC


MATS = {'wall': rubble('sgWall', '#a29b8b', '#787266', 0.45, 0.28, S, vary='#938c7d'),
        'pile': rubble('sgPile', '#c4bdad', '#938d80', 0.4, 0.3, S, vary='#b0a999'),
        'vine': material('sgVine', '#5c8a35', 0.85, vary='#6a963c', vary_scale=60.0, bump=0.5, bump_scale=300.0),
        'lav': material('sgLavender', '#938eab', 0.85, vary='#8984a0', vary_scale=60.0, bump=0.5, bump_scale=300.0),
        'karst': scenery_rock('sgKarstRock', '#a49a86', dark='#8c8270', scale=0.04, bump=0.9),
        'slab': scenery_rock('sgKarstSlab', '#a0967f', dark='#887e6a', scale=0.05, bump=1.0),
        'wheat': material('sgWheat', '#d8bf6e', 0.9, vary='#ccb062', vary_scale=60.0, bump=0.5, bump_scale=300.0),
        'veg': material('sgGarden', '#6f9e3e', 0.85, vary='#7aa846', vary_scale=60.0, bump=0.4, bump_scale=300.0),
        'chapel': cavity(material('sgChapel', '#ddd5c2', 0.85, vary='#d2c9b4', vary_scale=40.0, bump=0.2, bump_scale=500.0), 0.02, 0.5),
        'trim': material('sgTrimStone', '#e8e1d0', 0.8),
        'slab': material('sgSlab', '#a39d90', 0.85, vary='#968f82', vary_scale=60.0, bump=0.4, bump_scale=600.0),
        'dark': material('sgDark', '#2f2b27', 0.95),
        'door': material('sgDoor', '#5f4936', 0.75),
        'bell': material('sgBell', '#b08a3e', 0.35, metallic=0.8)}


def wall_piece(ax, ay, bx, by):
    """A dry-stone wall from (ax, ay) to (bx, by) (frame metres, along x or y), in short lengths that follow the ground."""
    L = math.hypot(bx - ax, by - ay)
    n = max(1, int(L / 6.0))
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        px0, py0 = ax + (bx - ax) * t0, ay + (by - ay) * t0
        px1, py1 = ax + (bx - ax) * t1, ay + (by - ay) * t1
        mx, my = (px0 + px1) / 2, (py0 + py1) / 2
        z = gz(mx, my)
        hgt = 1.95 + 0.15 * nz(mx * 0.3, my * 0.3, 1.0, 7.0)
        if ax == bx:
            K.box('wall', ax - WW / 2, py0, ax + WW / 2, py1, z - 0.4, z + hgt)
        else:
            K.box('wall', px0, ay - WW / 2, px1, ay + WW / 2, z - 0.4, z + hgt)


def merged(ivs):
    out = []
    for a, b in sorted(ivs):
        if out and a <= out[-1][1] + 0.01:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


VL, HL = {}, {}                                            # every plot closed by its own walls; a wall two plots share built once
for (x0, y0, x1, y1) in PLOTS.values():
    for xl in (x0 - WW / 2, x1 + WW / 2):
        VL.setdefault(round(xl, 3), []).append((y0 - WW, y1 + WW))
    for yl in (y0 - WW / 2, y1 + WW / 2):
        HL.setdefault(round(yl, 3), []).append((x0, x1))
for xl, ivs in VL.items():
    for a, b in merged(ivs):
        wall_piece(xl, a, xl, b)
for yl, ivs in HL.items():
    for a, b in merged(ivs):
        segs = [(a, b)]
        for xl, vivs in VL.items():                        # leave out where a cross wall already runs through
            if a < xl < b and any(p <= yl <= q for p, q in vivs):
                segs = [(p, q) for s0, s1 in segs for p, q in ((s0, min(s1, xl - WW / 2)), (max(s0, xl + WW / 2), s1)) if q - p > 0.05]
        for p, q in segs:
            wall_piece(p, yl, q, yl)


def rows(k, role, gap, width, height, z0=-0.15):
    """A plot's rows running its length, each a rounded hedge, cut to stay inside the rim."""
    x0, y0, x1, y1 = PLOTS[k]
    n = int((x1 - x0 - 2.0) / gap)
    off = (x1 - x0 - (n - 1) * gap) / 2
    got = 0
    for m in range(n):
        xr = x0 + off + m * gap
        lim = math.sqrt(max(0.0, RL ** 2 - xr ** 2))
        ya, yb = max(y0 + 1.6, -lim + 1.0), min(y1 - 1.6, lim - 1.0)
        if yb - ya < 3.0:
            continue
        hw = width / 2
        zr = gz(xr, (ya + yb) / 2) + z0
        K.prism_y(role, ya, yb, [(xr - hw, zr), (xr + hw, zr), (xr + hw * 0.82, zr + height * 0.7), (xr + hw * 0.4, zr + height),
                                 (xr - hw * 0.4, zr + height), (xr - hw * 0.82, zr + height * 0.7)])
        got += 1
    return got


NROWS = 0
for k in PLOTS:
    kind = KINDS[k]
    if kind == 'vine':
        NROWS += rows(k, 'vine', 4.2, 1.7, 1.7)
    elif kind == 'lavender':
        NROWS += rows(k, 'lav', 3.0, 2.0, 1.15)
    elif kind == 'garden':
        NROWS += rows(k, 'veg', 2.2, 1.1, 0.6)
    elif kind == 'cereal':
        NROWS += rows(k, 'wheat', 1.7, 1.3, 0.75)
print('STARI rows', NROWS)


# ------------------------------------------------------------------ the chapel, the trims and the gomile, drawn 1.4 times over so they read
S2 = S * 1.4
PL2 = HPlan(S2)
K2 = Kit(PL2)


def at2(fx, fy, a=0.0):
    """K2's frame at a frame point, standing on the ground there."""
    X, Y = T(fx, fy)
    PL2.set(X / S2, Y / S2, BA + a, (ZC + gz(fx, fy)) * S / S2)


def trim_hut(cx, cy, a=0.0):
    at2(cx, cy, a)
    K2.box('trim', -3.6, -3.6, 3.6, 3.6, -0.4, 3.4)
    for k in range(4):                                     # the corbelled roof, a course stepping in at a time
        hw = 3.75 - k * 0.85
        K2.box('trim', -hw, -hw, hw, hw, 3.4 + k * 0.62, 3.4 + (k + 1) * 0.62)
    K2.box('trim', -0.55, -0.55, 0.55, 0.55, 5.88, 6.4)
    K2.opening('dark', 0.0, -3.6, 0.0, 1.3, 2.1, 0.0, -1.0, 'rect', 0.3)
    K2.box('slab', -1.05, -3.85, 1.05, -3.45, 2.1, 2.45)                      # its lintel


def gomila(cx, cy, r):
    z = gz(cx, cy)
    K.blob('pile', cx, cy, z + 0.1 * r, r, 0.5)
    for k in range(6):
        a = 2 * math.pi * k / 6 + rng.uniform(-0.4, 0.4)
        K.blob('pile', cx + 0.65 * r * math.cos(a), cy + 0.65 * r * math.sin(a), z, r * rng.uniform(0.42, 0.6), 0.55)


TRIMS = []
for kind in ('fallow', 'olive'):                            # a trim in a fallow plot and one in an olive grove, near the middle
    ks = sorted((k for k in PLOTS if KINDS[k] == kind and k != (3, 1)), key=lambda k: math.hypot((PLOTS[k][0] + PLOTS[k][2]) / 2, (PLOTS[k][1] + PLOTS[k][3]) / 2))
    if ks:
        x0, y0, x1, y1 = PLOTS[ks[0]]
        TRIMS.append(((x0 + x1) / 2, y0 + 0.35 * (y1 - y0)))
for k, (cx, cy) in enumerate(TRIMS):
    trim_hut(cx, cy, 0.12 * (1 if k else -1))
print('STARI trims', [(round(x), round(y)) for x, y in TRIMS])
for cx, cy, r in ((-34.0, -50.0, 4.5), (34.0, 58.0, 5.0), (-68.0, 4.0 + RW + 5.5, 3.9), (68.0, -50.0, 4.2)):
    if any(x0 - 6.0 < cx < x1 + 6.0 and y0 - 6.0 < cy < y1 + 6.0 for x0, y0, x1, y1 in PLOTS.values()) and math.hypot(cx, cy) < R_M - 12.0:
        gomila(cx, cy, r)

# the chapel by the crossroads, in the olive grove's corner, its bell-cote over the front gable
CXM, CYM = 14.0, -16.0
at2(CXM, CYM)
CX0, CX1, CY0, CY1, CH = -5.0, 5.0, -8.0, 8.0, 6.8
cxc = 0.0
K2.box('chapel', CX0, CY0, CX1, CY1, -0.5, CH)
col = [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)]
K2.plinth('trim', col, h=0.6, out=0.15)
K2.cornice('trim', col, CH, out=0.35, h=0.5)
RISE = 3.6
K2.prism_y('chapel', CY0, CY1, [(CX0, CH - 0.05), (CX1, CH - 0.05), (cxc, CH + RISE - 0.15)])
e = (CX1 - CX0) / 2 + 0.45
drop = RISE * 0.45 / ((CX1 - CX0) / 2)
K2.prism_y('slab', CY0 - 0.35, CY1 + 0.45, [(cxc - e, CH - drop), (cxc, CH + RISE), (cxc + e, CH - drop), (cxc + e, CH - drop + 0.3), (cxc, CH + RISE + 0.3), (cxc - e, CH - drop + 0.3)])
for ya, yb in ((CY0 - 0.42, CY0 - 0.22), (CY1 + 0.32, CY1 + 0.52)):
    K2.prism_y('trim', ya, yb, [(cxc - e - 0.05, CH - drop - 0.05), (cxc, CH + RISE - 0.05), (cxc + e + 0.05, CH - drop - 0.05),
                                (cxc + e + 0.05, CH - drop + 0.35), (cxc, CH + RISE + 0.35), (cxc - e - 0.05, CH - drop + 0.35)])
K2.window(cxc, CY0, 0.0, 1.6, 3.0, 0.0, -1.0, shape='round', frame='trim', glass='door', sill=False, bars=False, depth=0.35)   # its door in a stone surround
K2.opening('dark', cxc, CY0, 4.0, 1.0, 1.0, 0.0, -1.0, 'round', 0.3)         # the oculus over it
K2.opening('trim', cxc, CY0, 3.85, 1.3, 1.3, 0.0, -1.0, 'round', 0.24)
for yy in (-3.0, 3.0):
    K2.window(CX0, yy, 2.6, 0.7, 1.6, -1.0, 0.0, shape='round', frame='trim', glass='dark', sill=True, bars=False, depth=0.3)
    K2.window(CX1, yy, 2.6, 0.7, 1.6, 1.0, 0.0, shape='round', frame='trim', glass='dark', sill=True, bars=False, depth=0.3)
ZBC = CH + RISE + 0.25
K2.box('chapel', cxc - 1.3, CY0 - 0.2, cxc + 1.3, CY0 + 0.6, ZBC - 1.2, ZBC + 2.6)
K2.opening('dark', cxc, CY0 - 0.2, ZBC + 0.2, 1.1, 1.8, 0.0, -1.0, 'round', 0.3)
K2.prism_x('trim', cxc - 1.45, cxc + 1.45, [(CY0 - 0.35, ZBC + 2.6), (CY0 + 0.75, ZBC + 2.6), (CY0 + 0.75, ZBC + 2.9), (CY0 + 0.2, ZBC + 3.4), (CY0 - 0.35, ZBC + 2.9)])
lathe('sgBellShape', MATS['bell'], [(0.42 * S2, 0.0), (0.38 * S2, 0.1 * S2), (0.24 * S2, 0.45 * S2), (0.0, 0.62 * S2)], PL2.p(cxc, CY0 + 0.2, ZBC + 0.55), segs=20)
K2.box('trim', cxc - 0.06, CY0 + 0.14, cxc + 0.06, CY0 + 0.26, ZBC + 3.4, ZBC + 4.4)          # a cross
K2.box('trim', cxc - 0.4, CY0 + 0.14, cxc + 0.4, CY0 + 0.26, ZBC + 3.95, ZBC + 4.07)
CHAPEL = (CXM - 9.5, CYM - 13.0, CXM + 9.5, CYM + 13.0)

# ------------------------------------------------------------------ olive groves, scrub, the macchia on the hills, people
PL.set()


def in_rect(fx, fy, r, m=0.0):
    x0, y0, x1, y1 = r
    return x0 - m < fx < x1 + m and y0 - m < fy < y1 + m


def plot_mask(kind, inset):
    def mask(x, y):
        fx, fy = F(x, y)
        best = -9.0
        for k, rc in PLOTS.items():
            if KINDS[k] == kind:
                x0, y0, x1, y1 = rc
                best = max(best, min(fx - x0, x1 - fx, fy - y0, y1 - fy) - inset)
        return best / 2.0
    return mask


PATCH = []                                                 # the karst outcrops, laid later, kept clear of grass


def keep_off(x, y, r):
    fx, fy = F(x, y)
    return in_rect(fx, fy, CHAPEL, r / S) or any(math.hypot(fx - gx, fy - gy) < 9.0 + r / S for gx, gy in TRIMS) or \
        any(math.hypot(fx - a, fy - b) < rb * 1.4 + 0.6 + r / S for a, b, rb in PATCH)


wood(land, plot_mask('olive', 2.0), kind='broadleaf', size=0.036, density=2.4, cap=260, seed=29, gaps=0.05,
     colours=('#7d8b5a', '#8b9764', '#6f7e52'), avoid=keep_off)
wood(land, plot_mask('fallow', 3.0), kind='broadleaf', size=0.028, density=1.0, cap=90, seed=31, gaps=0.5,
     colours=('#5d7840', '#6a8547', '#53703a'), avoid=keep_off)


CLUMPS = ((-50.0, 72.0, 13.0), (-14.0, 66.0, 6.5), (10.0, 86.0, 9.5), (50.0, 67.0, 11.0))   # the macchia in separate groups up the hills


def hills(x, y):
    fx, fy = F(x, y)
    return max((rc - math.hypot(fx - cx, fy - cy)) / 3.0 for cx, cy, rc in CLUMPS) + 0.5 * nz(x, y, 2.4, 5.5)


wood(land, hills, kind='broadleaf', size=0.05, density=2.4, cap=200, seed=37, gaps=0.1, colours=('#46612f', '#52703a', '#5d7a40'), avoid=keep_off)
VIEW = (math.sin(math.radians(18.0)), math.cos(math.radians(18.0)))   # away from the camera, in the frame


def open_grass(fx, fy, m):
    """Clear of every tree group by m, and not in line with one, where it would show among the crowns."""
    for cx, cy, rc in CLUMPS:
        dx, dy = fx - cx, fy - cy
        if math.hypot(dx, dy) < rc + m:
            return False
        along = dx * VIEW[0] + dy * VIEW[1]
        if -25.0 < along < 70.0 and abs(dx * VIEW[1] - dy * VIEW[0]) < rc + max(m, 5.0):   # behind a group, or just before it, where it shows against the crowns
            return False
    return True


def stone_group(rnd, gx, gy, ok):
    """Two or three karst stones lying together, one bigger."""
    for k in range(rnd.choice((2, 3, 3))):
        fx, fy = gx + rnd.uniform(-3.0, 3.0), gy + rnd.uniform(-3.0, 3.0)
        X, Y = T(fx, fy)
        if math.hypot(X, Y) > 1.3 or not ok(fx, fy):
            continue
        r = rnd.uniform(1.1, 2.2) if k == 0 else rnd.uniform(0.6, 1.2)
        K.blob('karst', fx, fy, gz(fx, fy) + 0.2 * r, r, 0.6)


PL.set(0.0, 0.0, BA, ZC)                                   # the stones and outcrops below are laid in the frame
kr = random.Random(57)                                     # karst stones in small groups on the hills' open grass
GC = []
for _ in range(600):
    if len(GC) >= 8:
        break
    gx, gy = kr.uniform(-95.0, 95.0), kr.uniform(HILL0 + 8.0, 100.0)
    X, Y = T(gx, gy)
    if math.hypot(X, Y) > 1.27 or hill(gx, gy) < 6.0 or not open_grass(gx, gy, 9.0) or any(math.hypot(gx - a, gy - b) < 16.0 for a, b in GC):
        continue
    stone_group(kr, gx, gy, lambda fx, fy: open_grass(fx, fy, 8.0) and hill(fx, fy) > 5.0)
    GC.append((gx, gy))


def margin(x, y):
    fx, fy = F(x, y)
    return 1.0 if plot_at(fx, fy) is None and hill(fx, fy) < 4.0 and not any(
        x0 - 3.0 < fx < x1 + 3.0 and y0 - 3.0 < fy < y1 + 3.0 for x0, y0, x1, y1 in PLOTS.values()) else -1.0


mr = random.Random(61)                                     # stones in small groups out in the margin's grass
MC = []
for _ in range(600):
    if len(MC) >= 8:
        break
    a = mr.uniform(0.0, 2 * math.pi)
    rr = mr.uniform(R_M - 13.0, R_M - 6.0)
    gx, gy = rr * math.cos(a), rr * math.sin(a)
    X, Y = T(gx, gy)
    if margin(X, Y) < 0.0 or not land.clear(X, Y, 0.02) or any(math.hypot(gx - p, gy - q) < 20.0 for p, q in MC):
        continue
    stone_group(mr, gx, gy, lambda fx, fy: margin(*T(fx, fy)) > 0.0 and land.clear(*T(fx, fy), 0.02) and open_grass(fx, fy, 6.0))
    MC.append((gx, gy))

def drape(role, cx, cy, r, sd):
    """A karst outcrop lying on the slope: a ragged skin of rock following the ground, a little proud of it."""
    bm, n = K.bm(role), 18
    rim, mid, low = [], [], []
    for k in range(n):
        a = 2 * math.pi * k / n
        rk = r * (0.82 + 0.55 * nz(math.cos(a) * 1.4 + sd, math.sin(a) * 1.4 + sd, 1.0, 4.4) + 0.12 * nz(math.cos(a) * 5.0, math.sin(a) * 5.0 + sd, 1.0, 7.1))
        ox, oy = cx + rk * math.cos(a), cy + rk * math.sin(a)
        mx, my = cx + 0.55 * rk * math.cos(a), cy + 0.55 * rk * math.sin(a)
        rim.append(bm.verts.new(PL.p(ox, oy, gz(ox, oy) + 0.14)))
        mid.append(bm.verts.new(PL.p(mx, my, gz(mx, my) + 0.32 + 0.1 * nz(mx, my, 0.7, sd))))
        low.append(bm.verts.new(PL.p(ox, oy, gz(ox, oy) - 0.4)))
    c = bm.verts.new(PL.p(cx, cy, gz(cx, cy) + 0.42))
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((c, mid[k], mid[j]))
        bm.faces.new((mid[k], rim[k], rim[j], mid[j]))
        bm.faces.new((rim[k], low[k], low[j], rim[j]))
    bm.faces.new(low[::-1])


kp = random.Random(67)                                     # the karst showing through the hills' grass in small ragged outcrops, on open slopes only
for px, py in ((-29.0, 65.0), (-25.0, 79.0), (-31.0, 72.0), (-22.0, 71.0), (24.0, 68.0), (28.0, 63.0), (25.0, 65.0), (20.0, 80.0)):   # the open slopes between the groups
    pr = kp.uniform(1.6, 2.6)
    px, py = px + kp.uniform(-1.5, 1.5), py + kp.uniform(-1.5, 1.5)
    X, Y = T(px, py)
    if math.hypot(X, Y) > 1.3 - pr * 1.3 * S or hill(px, py) < 2.5 or not open_grass(px, py, 4.0 + pr):
        continue
    if any(math.hypot(px - a, py - b) < pr + 4.0 for a, b in GC) or any(math.hypot(px - a, py - b) < pr + rb + 2.0 for a, b, rb in PATCH):
        continue
    drape('slab', px, py, pr, kp.uniform(0.0, 50.0))
    PATCH.append((px, py, pr))
print('STARI stone groups', len(GC), 'margin', len(MC), 'karst outcrops', len(PATCH), [(round(a), round(b)) for a, b, _ in PATCH], [(round(a), round(b)) for a, b in GC])
PL.set()


def wild(x, y):
    fx, fy = F(x, y)
    k = plot_at(fx, fy)
    return 1.0 if k is None or KINDS[k] in ('fallow', 'olive') else -1.0


grass_drifts(land, wild, size=0.026, density=1.6, cap=300, seed=43, colours=('#7f9a4a', '#93a85a', '#a5a767'), avoid=keep_off)

SC = PL.people_scale(exaggerate=1.5)
spots = [(-58.0, -78.0), (-46.0, -60.0), (52.0, -28.0), (1.0, -30.0), (-1.0, -14.0), (20.0, 6.5)]
pts = []
for x, y in spots:
    X, Y = T(x, y)
    if math.hypot(X, Y) < 1.3:
        pts.append((X / S, Y / S, land.z(X, Y) / S))
K.people(pts, SC, seed=23)
K.build(MATS)
K2.build(MATS, name='big')
render('stari-grad-plain')
