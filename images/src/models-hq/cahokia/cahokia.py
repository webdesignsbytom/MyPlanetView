# Cahokia in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: the Mississippian city
# at its height, about 1100, as the site's museum and its painters show it, seen from the south-west.
# Monks Mound, the great earthwork, in its four terraces of rammed clay: the broad first terrace across the
# south front, the second on the west, the main body (the third) and the highest, the fourth, at the north,
# each a real earthwork with rounded shoulders and toes, grassed slopes in patches of three greens with tufts
# of rough grass, cut by rain gullies down to the bare clay and by worn footpaths, trodden clay round the
# houses and up the stair. A log stairway climbs the south face, each step a
# tread of clay faced by a log on its stakes. On the summit, fenced by a palisade of pointed logs with its
# gate, the great building: walls of wattle and daub between proud posts on a clay footing, a recessed
# doorway with its posts, lintel and hanging mat, under a tall hipped roof of thatch laid in courses of
# bundles, each course's butts standing proud, ridge and hips rolled and lashed, poles at the ridge's ends.
# Houses of the same make on the terraces and on the platform mounds. The Grand Plaza to the south with the
# chunkey yard, its banked court, two players with their poles and the rolling stone, and the crowd along
# it; round the precinct the stockade of pointed logs with its square bastions and screened gates; outside
# it Woodhenge's ring of tall cedar posts and the observer's post, the twin mounds (conical and platform)
# and the ridge-top mound; the village everywhere there is room, inside the stockade round the mound's foot
# and outside it, houses in clusters with their yards, cooking fires, granaries on their legs, drying racks
# hung with maize, maize in hills and squash in plots, trails between the doors; the bottomland woods round
# the back. Heights drawn a little taller than they are, the city drawn close.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P cahokia.py -- cahokia-1024.png 1024 cahokia.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood, grass_drifts, _tussock
from mathutils.noise import noise

setup(base=False)
S = 0.0115                       # tile units to the metre: the base's radius is 130 m
PL = Plan(S)
K = Kit(PL)
rng = random.Random(1050)


def nz(x, y, f, z=0.37):
    return noise(Vector((x * f, y * f, z)))


def ramp(t, e):
    """A slope's profile from its toe (0) to its shoulder (1): straight in the middle, rounded over e at each end."""
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    if t < e:
        return t * t / (2 * e * (1 - e))
    if t > 1 - e:
        return 1.0 - (1 - t) ** 2 / (2 * e * (1 - e))
    return (t - e / 2) / (1 - e)


def smax(a, b, k=1.6):
    """The higher of two earthworks, the crease where one meets the other's top rounded."""
    k = min(k, 2.0 * min(a, b))
    if k <= 1e-6:
        return max(a, b)
    q = max(k - abs(a - b), 0.0) / k
    return max(a, b) + 0.25 * q * q * k


def gully(s, t, seed, sp=11.0, w0=1.0, w1=2.4):
    """A rain gully's depth (0 to 1) at a point `s` metres along a slope's foot and `t` up it: gullies about
    `sp` metres apart, wandering, some missing, a notch at the shoulder opening out into a broad trough
    towards the toe, rounded in section."""
    if t <= 0.03 or t >= 0.97:
        return 0.0
    u = s / sp + 0.35 * nz(s, t * 7.0, 0.04, seed + 2.0)
    k = math.floor(u)
    st = min(1.0, max(0.0, 1.8 * (noise(Vector((k * 1.731, seed * 0.913, 5.1))) + 0.1)))
    if st <= 0.0:
        return 0.0
    q = abs(u - k - 0.5) * sp / (w0 + w1 * (1.0 - t))
    if q >= 1.0:
        return 0.0
    return st * math.cos(q * math.pi / 2) ** 2 * sst(0.97, 0.8, t) * sst(0.03, 0.25, t)


def gullies(s, t, seed):
    """The main gullies and the shallow runnels between them."""
    return gully(s, t, seed) + 0.35 * gully(s + 37.0, t, seed + 11.0, 4.6, 0.5, 0.9) * sst(0.85, 0.6, t)


NOGULLY = [(2.0, -32.0, 12.0, 50.0), (33.0, -49.0, 49.0, -39.0), (-56.0, -63.0, -46.0, -48.0), (-24.0, -102.0, -9.0, -92.0)]


class Earthwork:
    """A mound of rammed earth: a level top (a rounded rectangle half hx by hy, a disc, or a ridge line), its
    slopes falling over `run` metres to the ground with the shoulder and the toe rounded, its outline
    wandering a little, rain gullies cut down its slopes."""

    def __init__(self, cx, cy, hx, hy, top, run, rr=4.0, kind='rect', angle=0.0, wobble=1.0, gullies=1.0, seed=1.0, e=0.28):
        self.cx, self.cy, self.hx, self.hy, self.top, self.run, self.rr = cx, cy, hx, hy, top, run, rr
        self.kind, self.wobble, self.gullies, self.seed, self.e = kind, wobble, gullies, seed, e
        self.c, self.s = math.cos(angle), math.sin(angle)
        self.ext = math.hypot(hx, hy) + run + wobble + 1.0

    def at(self, x, y):
        dx, dy = x - self.cx, y - self.cy
        if abs(dx) > self.ext or abs(dy) > self.ext:
            return 0.0, 0.0
        lx, ly = self.c * dx + self.s * dy, -self.s * dx + self.c * dy
        corner = 1.0
        if self.kind == 'cone':
            d = math.hypot(lx, ly) - self.hx
            along = math.atan2(ly, lx) * (self.hx + 0.5 * self.run)
        else:
            qx, qy = abs(lx) - self.hx + self.rr, abs(ly) - self.hy + self.rr
            d = math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - self.rr
            along = ly + (400.0 if lx > 0 else 800.0) if qx > qy else lx + (1200.0 if ly > 0 else 1600.0)
            if qx > -3.0 and qy > -3.0:
                corner = sst(0.0, 3.0, abs(qx - qy))
        d += self.wobble * nz(x, y, 0.05, self.seed)
        if d >= self.run:
            return 0.0, 0.0
        if d <= 0.0:
            return self.top, 0.0
        t = 1.0 - d / self.run
        h = self.top * ramp(t, self.e)
        h += min(1.0, self.top / 10.0) * 0.3 * nz(x, y, 0.16, self.seed + 4.0) * math.sin(math.pi * t)   # slumps and lumps in the slope
        g = 0.0
        if self.gullies and corner > 0.0 and not any(x0 < x < x1 and y0 < y < y1 for x0, y0, x1, y1 in NOGULLY):
            g = min(self.gullies * corner * gullies(along, t, self.seed), 0.5 * h)
        return h - g, g


# ------------------------------------------------------------------ the plan, in metres (x east, y north)
SX = 7.0                                                                                 # the stair's line up the south face
T1 = Earthwork(4.0, 9.0, 44.0, 17.0, 10.0, 14.0, rr=9.0, seed=1.1, gullies=1.9)            # the first terrace, across the south
T2 = Earthwork(-40.0, 36.0, 10.0, 22.0, 17.0, 15.0, rr=7.0, seed=2.3, gullies=2.0)         # the second, on the west
T3 = Earthwork(6.0, 51.0, 34.0, 21.0, 26.0, 19.0, rr=11.0, seed=3.7, gullies=2.3)          # the main body, the third
T4 = Earthwork(7.0, 58.5, 27.0, 11.5, 30.0, 6.0, rr=6.0, seed=4.9, gullies=0.0, wobble=0.4)  # the highest, the fourth
PE = Earthwork(55.0, -44.0, 8.0, 6.5, 7.0, 7.0, rr=3.0, seed=5.3, gullies=0.6, wobble=0.6)    # platform mounds on the plaza
PW = Earthwork(-51.0, -45.0, 6.5, 5.5, 6.0, 6.5, rr=3.0, seed=6.1, gullies=0.6, wobble=0.6)
RT = Earthwork(-4.0, -97.0, 7.0, 5.5, 7.0, 7.0, rr=3.0, seed=7.7, gullies=0.6, wobble=0.6)   # the twin mounds: a platform
FOX = Earthwork(-37.0, -91.0, 2.0, 2.0, 10.0, 12.0, kind='cone', seed=8.3, gullies=0.8, wobble=0.6, e=0.4)  # and a cone
R72 = Earthwork(33.0, -91.0, 14.0, 0.0, 7.5, 9.5, rr=0.0, angle=-0.33, seed=9.9, gullies=0.7, wobble=0.5, e=0.42)  # the ridge-top mound
OTHERS = [PE, PW, RT, FOX, R72]

WALL = [(-74.0, -72.0), (78.0, -72.0), (78.0, 58.0), (58.0, 94.0), (-52.0, 96.0), (-74.0, 72.0)]   # the stockade
GATES = {0: 81.0, 1: 66.0, 5: 72.0}                  # wall -> its gate's middle, metres along it
COURT = (4.0, -46.0, 24.0, 4.5)                      # the chunkey court: middle, half length, half width
WH = (-97.0, -24.0, 14.5)                            # Woodhenge: middle, radius
TEMPLE = (7.0, 58.5, 30.0, 12.0)
PAL = (-15.0, 48.6, 29.0, 68.4)                      # the summit's palisade

HOUSES = [(-27.0, 5.0, 11.0, 7.0, 0.0), (-11.0, 12.5, 9.0, 6.0, 0.04), (22.0, 5.0, 11.0, 7.0, -0.03), (37.0, 12.0, 9.0, 6.0, 0.02),
          (-42.0, 25.0, 9.0, 6.0, -math.pi / 2), (-42.0, 46.0, 10.0, 6.0, -math.pi / 2),
          (-14.0, 35.5, 9.0, 5.5, 0.0), (28.0, 35.5, 9.0, 5.5, 0.0),
          (55.0, -44.0, 11.0, 7.0, -math.pi / 2), (-51.0, -45.0, 9.0, 6.0, 0.0), (-4.0, -97.0, 9.0, 6.0, -math.pi / 2)]
VILLAGE = [(-90.0, 14.0, 10.0, 6.0, 0.15), (-106.0, 3.0, 9.0, 6.0, -0.2), (-96.0, -50.0, 9.0, 6.0, 0.25), (-87.0, -66.0, 9.0, 6.0, 0.1),
           (-84.0, 58.0, 9.0, 6.0, 0.2), (93.0, 24.0, 10.0, 6.0, -0.15), (107.0, 34.0, 9.0, 6.0, 0.2), (92.0, 62.0, 9.0, 6.0, 0.1),
           (92.0, -20.0, 10.0, 6.0, 0.1), (107.0, -24.0, 9.0, 6.0, -0.2), (90.0, -56.0, 9.0, 6.0, 0.25)]
GRANARIES = [(112.0, 10.0, 0.2), (85.0, -38.0, -0.1), (-110.0, 18.0, 0.3), (-80.0, -84.0, 0.15), (78.0, -84.0, -0.2)]
GARDENS = [(98.0, 46.0, 7.0, 4.5, -0.35), (101.0, -42.0, 6.0, 4.0, 0.3), (64.0, -82.0, 7.0, 4.5, 0.15), (-66.0, -86.0, 6.5, 4.5, -0.3),
           (-96.0, 33.0, 7.0, 4.5, 0.4)]
PATHS = [([(-74.0, 0.0), (-88.0, 2.0), (-93.0, -9.0)], 2.6), ([(-88.0, 2.0), (-90.0, 10.0)], 2.0), ([(-95.0, -38.5), (-95.0, -46.0)], 2.0),
         ([(78.0, -6.0), (116.0, -6.0)], 2.6),
         ([(7.0, -72.0), (2.0, -80.0), (-14.0, -86.0), (-21.0, -95.0)], 2.4), ([(2.0, -80.0), (57.0, -79.0)], 2.0)]


def frame(cx, cy, a):
    """A building's own axes: (u along it, v across it, its front at -v) to the plan's."""
    c, s_ = math.cos(a), math.sin(a)
    return lambda u, v: (cx + c * u - s_ * v, cy + s_ * u + c * v)


def in_rect(x, y, cx, cy, hw, hd, a=0.0):
    dx, dy = x - cx, y - cy
    c, s_ = math.cos(a), math.sin(a)
    return abs(c * dx + s_ * dy) < hw and abs(-s_ * dx + c * dy) < hd


def seg_d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def inside(poly, x, y):
    c = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            c = not c
    return c


def wall_d(x, y):
    return min(seg_d(x, y, *a, *b) for a, b in zip(WALL, WALL[1:] + WALL[:1]))


def on_path(x, y, extra=0.0):
    n = None
    for pts, w in PATHS:
        m = w / 2 + extra + 0.5
        for a, b in zip(pts, pts[1:]):
            if x < min(a[0], b[0]) - m or x > max(a[0], b[0]) + m or y < min(a[1], b[1]) - m or y > max(a[1], b[1]) + m:
                continue
            if n is None:
                n = 0.45 * nz(x, y, 0.3, 4.4)
            if seg_d(x, y, *a, *b) < w / 2 + extra + n:
                return True
    return False


CLAYS = [(SX, 5.0, 3.2, 16.0, 0.0), (SX, 37.0, 3.2, 6.0, 0.0), (7.0, 58.5, 23.5, 11.6, 0.0), (55.0, -44.0, 8.5, 7.0, 0.0),
         (-51.0, -45.0, 7.0, 6.0, 0.0), (-4.0, -97.0, 7.5, 6.0, 0.0)] + \
        [(x, y, w / 2 + 2.4, d / 2 + 2.4, a) for x, y, w, d, a in HOUSES]
YARDS = [(x, y, w / 2 + 2.6, d / 2 + 2.6, a) for x, y, w, d, a in VILLAGE] + [(x, y, 3.2, 3.2, a) for x, y, a in GRANARIES]


def in_any(rects, x, y):
    """Inside any of the rectangles, their corners rounded and their edges ragged, as trodden ground wears."""
    for cx, cy, hw, hd, a in rects:
        dx, dy = x - cx, y - cy
        if abs(dx) > hw + hd + 2.0 or abs(dy) > hw + hd + 2.0:
            continue
        c, s_ = math.cos(a), math.sin(a)
        qx, qy = abs(c * dx + s_ * dy) - hw + 2.0, abs(-s_ * dx + c * dy) - hd + 2.0
        if math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - 2.0 < 0.9 * nz(x, y, 0.3, 6.6):
            return True
    return False


def monks(x, y):
    parts = [T1.at(x, y), T2.at(x, y), T3.at(x, y), T4.at(x, y)]
    h = parts[0][0]
    for hh, _ in parts[1:]:
        h = smax(h, hh)
    g = max(parts, key=lambda p: p[0])[1]
    return h, g


def info(x, y):
    """The earthworks' height at a point, the depth of any gully there, and whether it is on one."""
    h, g = monks(x, y)
    on = h > 0.0
    for E in OTHERS:
        hh, gg = E.at(x, y)
        if hh > h:
            h, g, on = hh, gg, True
    return h, g, on


def berm(x, y):
    cx, cy, hl, hw = COURT
    qx, qy = abs(x - cx) - hl, abs(y - cy) - hw
    d = math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0)
    return 0.35 * max(0.0, 1.0 - ((d - 0.6) / 0.8) ** 2)


# worn footpaths on Monks Mound: along the terraces' tops to the houses, and slanting up the slopes
MPATHS = [([(-38.0, 1.5), (-27.0, 0.0), (SX - 2.5, -2.0)], 1.5), ([(SX + 2.5, -2.0), (22.0, 0.0), (44.0, 4.0)], 1.5),
          ([(-52.0, -22.0), (-44.0, -14.0), (-39.0, -4.0)], 1.3), ([(57.0, -20.0), (51.0, -12.0), (46.0, -5.0)], 1.3),
          ([(-36.0, 4.0), (-42.0, 10.0), (-41.0, 16.0), (-44.0, 30.0), (-44.0, 52.0)], 1.3),
          ([(-24.0, 33.5), (SX - 2.5, 34.0)], 1.3), ([(SX + 2.5, 34.0), (38.0, 33.5)], 1.3)]


def trail_d(x, y):
    """How far a point lies outside the mound's footpaths (below 0 on one)."""
    best = 99.0
    for pts, w in MPATHS:
        for a, b in zip(pts, pts[1:]):
            if min(a[0], b[0]) - 4.0 < x < max(a[0], b[0]) + 4.0 and min(a[1], b[1]) - 4.0 < y < max(a[1], b[1]) + 4.0:
                best = min(best, seg_d(x, y, *a, *b) - w / 2)
    return best


def Hm(x, y):
    """The ground's height in metres, the mound's footpaths worn a little into it."""
    h = info(x, y)[0]
    if h > 0.5:
        h -= 0.25 * sst(1.0, -0.2, trail_d(x, y))
    return h + berm(x, y) + 0.06 * nz(x, y, 0.35, 9.1)


def H(x, y):
    return Hm(x / S, y / S) * S


# maize plots along the front of the base, where the city's fields ran out to the woods: each kept clear of
# the earthworks, the houses, the granaries, the paths and the other plots
for deg in range(-118, -50, 11):
    th = math.radians(deg)
    cx, cy, a = 117.0 * math.cos(th), 117.0 * math.sin(th), th + math.pi / 2
    P = frame(cx, cy, a)
    pts =[P(u, v) for u in (-7.5, 0.0, 7.5) for v in (-4.8, 0.0, 4.8)]
    if any(info(x, y)[0] > 0.1 or on_path(x, y, 1.0) for x, y in pts):
        continue
    if any(math.hypot(cx - x, cy - y) < 11.0 for x, y, *_ in VILLAGE + GRANARIES + GARDENS):
        continue
    GARDENS.append((cx, cy, 6.5, 3.8, a))

# more of the village wherever there is room, inside the stockade round the mound's foot and outside it: houses in
# small clusters, each with its yard, a cooking fire before the door, a granary, a drying rack, a maize or squash
# plot behind, and trodden trails between the doors
FIRES, RACKS, SQUASH, VSPOTS = [], [], [], []
OCC = [(x, y, math.hypot(w / 2 + 0.6, d / 2 + 0.6) + 1.0) for x, y, w, d, a in VILLAGE] + [(x, y, 2.6) for x, y, a in GRANARIES]


def free(x, y, rad, rim=119.0):
    if math.hypot(x, y) + rad > rim:
        return False
    ins = inside(WALL, x, y)
    if ins and y < -16.0:
        return False                                                       # the Grand Plaza stays open
    if wall_d(x, y) < rad + (2.5 if ins else 5.8):
        return False
    if info(x, y)[0] > 0.12 or any(info(x + (rad + 1.5) * math.cos(k * math.pi / 4), y + (rad + 1.5) * math.sin(k * math.pi / 4))[0] > 0.12
                                   for k in range(8)):
        return False
    if on_path(x, y, rad + 0.3) or math.hypot(x - WH[0], y - WH[1]) < WH[2] + rad + 2.0:
        return False
    if any(math.hypot(x - ox, y - oy) < rad + orr + 1.2 for ox, oy, orr in OCC):
        return False
    return not any(in_rect(x, y, gx, gy, ghw + rad + 1.0, ghd + rad + 1.0, ga) for gx, gy, ghw, ghd, ga in GARDENS + SQUASH)


vr = random.Random(2024)
CANDS = [(gx * 9.5 + vr.uniform(-3.5, 3.5), gy * 9.5 + vr.uniform(-3.5, 3.5)) for gx in range(-12, 13) for gy in range(-12, 13)]
vr.shuffle(CANDS)
NEWH = []
for x, y in CANDS:
    ins = inside(WALL, x, y)
    if ins:
        w, d, a = vr.uniform(7.0, 8.0), vr.uniform(4.8, 5.4), -math.pi / 2 + vr.uniform(-0.08, 0.08)
        rad = 4.7
    else:
        w, d, a = vr.uniform(8.0, 10.0), vr.uniform(5.5, 6.4), vr.uniform(-0.45, 0.45)
        rad = math.hypot(w / 2 + 0.6, d / 2 + 0.6) + 0.8
    if not free(x, y, rad):
        continue
    VILLAGE.append((x, y, w, d, a))
    NEWH.append((x, y, w, d, a))
    OCC.append((x, y, rad))
    P = frame(x, y, a)
    fx, fy = P(vr.uniform(-1.5, 1.5), -d / 2 - 3.4)
    if free(fx, fy, 1.0):
        FIRES.append((fx, fy))
        OCC.append((fx, fy, 1.0))
        VSPOTS += [(fx + 1.6, fy + 0.4), (fx - 1.2, fy - 1.3)][:vr.randint(1, 2)]
    if ins:
        continue
    side = vr.choice((-1.0, 1.0))
    if vr.random() < 0.55:
        gx_, gy_ = P(side * (w / 2 + 3.6), vr.uniform(-1.0, 1.5))
        if free(gx_, gy_, 2.3):
            GRANARIES.append((gx_, gy_, a + vr.uniform(-0.2, 0.2)))
            OCC.append((gx_, gy_, 2.3))
    if vr.random() < 0.65:
        rx, ry = P(-side * (w / 2 + 2.6), -0.5)
        if free(rx, ry, 1.9):
            RACKS.append((rx, ry, a + math.pi / 2 + vr.uniform(-0.3, 0.3)))
            OCC.append((rx, ry, 1.9))
    if vr.random() < 0.75:
        px_, py_ = P(vr.uniform(-2.0, 2.0), d / 2 + 5.2)
        hw_, hd_ = vr.uniform(3.0, 4.5), vr.uniform(2.0, 2.8)
        if free(px_, py_, hw_ - 0.5):
            (SQUASH if vr.random() < 0.5 else GARDENS).append((px_, py_, hw_, hd_, a))
# then the gaps left between them: small houses, else a plot of maize or squash, else a drying rack
CANDS = [(gx * 7.0 + vr.uniform(-2.5, 2.5), gy * 7.0 + vr.uniform(-2.5, 2.5)) for gx in range(-17, 18) for gy in range(-17, 18)]
vr.shuffle(CANDS)
for x, y in CANDS:
    if free(x, y, 4.6):
        ins = inside(WALL, x, y)
        w, d = vr.uniform(6.5, 7.5), vr.uniform(4.5, 5.0)
        a = -math.pi / 2 + vr.uniform(-0.1, 0.1) if ins else vr.uniform(-0.5, 0.5)
        VILLAGE.append((x, y, w, d, a))
        NEWH.append((x, y, w, d, a))
        OCC.append((x, y, 4.6))
        if vr.random() < 0.5:
            fx, fy = frame(x, y, a)(vr.uniform(-1.0, 1.0), -d / 2 - 3.0)
            if free(fx, fy, 1.0):
                FIRES.append((fx, fy))
                OCC.append((fx, fy, 1.0))
                VSPOTS.append((fx + 1.4, fy + 0.5))
    elif free(x, y, 2.8, 121.5):
        a = vr.uniform(-0.6, 0.6)
        (SQUASH if vr.random() < 0.55 else GARDENS).append((x, y, vr.uniform(2.4, 3.2), vr.uniform(1.7, 2.2), a))
        if vr.random() < 0.3:
            VSPOTS.append((x + 3.4, y + vr.uniform(-1.0, 1.0)))
    elif vr.random() < 0.4 and free(x, y, 1.9):
        RACKS.append((x, y, vr.uniform(0.0, math.pi)))
        OCC.append((x, y, 1.9))
for x, y, w, d, a in NEWH:                                                   # trails from each new door to its nearest neighbour's
    door = frame(x, y, a)(0.0, -d / 2 - 1.5)
    best = None
    for x2, y2, w2, d2, a2 in VILLAGE:
        if (x2, y2) == (x, y):
            continue
        door2 = frame(x2, y2, a2)(0.0, -d2 / 2 - 1.5)
        L = math.hypot(door2[0] - door[0], door2[1] - door[1])
        if L < 30.0 and (best is None or L < best[0]):
            samples = [(door[0] + (door2[0] - door[0]) * k / 12, door[1] + (door2[1] - door[1]) * k / 12) for k in range(13)]
            if all(info(*q)[0] < 0.1 and inside(WALL, *q) == inside(WALL, *door) for q in samples):
                best = (L, door2)
    if best:
        PATHS.append(([door, best[1]], 1.3))
YARDS = [(x, y, w / 2 + 2.6, d / 2 + 2.6, a) for x, y, w, d, a in VILLAGE] + [(x, y, 3.2, 3.2, a) for x, y, a in GRANARIES] + \
        [(x, y, 2.6, 2.6, 0.0) for x, y in FIRES] + [(x, y, 2.4, 1.6, a) for x, y, a in RACKS]


# ------------------------------------------------------------------ the ground
GM = {
    'grass': material('ckGrass', '#72a145', 0.9, vary='#7cab4c', vary_scale=6, bump=0.15, bump_scale=320),
    'plaza': material('ckPlaza', '#d4bd93', 0.95, vary='#c8af84', vary_scale=14, bump=0.25, bump_scale=300),
    'plgrass': material('ckPlazaGrass', '#93b257', 0.9, vary='#a0b862', vary_scale=7, bump=0.15, bump_scale=320),
    'worn': material('ckWorn', '#c9ae80', 0.95, vary='#bea173', vary_scale=18, bump=0.3, bump_scale=300),
    'slope': material('ckSlope', '#66913c', 0.92, vary='#5d8736', vary_scale=9, bump=0.35, bump_scale=300),
    'slopeLt': material('ckSlopeLight', '#86a24b', 0.92, vary='#91a854', vary_scale=9, bump=0.35, bump_scale=300),
    'slopeDk': material('ckSlopeDark', '#527d33', 0.92, vary='#4b742f', vary_scale=9, bump=0.35, bump_scale=300),
    'top': material('ckTop', '#7ea84a', 0.9, vary='#88b052', vary_scale=7, bump=0.15, bump_scale=320),
    'topLt': material('ckTopLight', '#9aae5a', 0.9, vary='#a5b463', vary_scale=7, bump=0.15, bump_scale=320),
    'grass2': material('ckGrass2', '#86a650', 0.9, vary='#8fad57', vary_scale=6, bump=0.15, bump_scale=320),
    'clay': material('ckClay', '#c89f6f', 0.92, vary='#ba9162', vary_scale=16, bump=0.3, bump_scale=280),
    'gully': material('ckGully', '#9a7a54', 0.95, vary='#8b6d48', vary_scale=14, bump=0.4, bump_scale=240),
    'court': material('ckCourt', '#ebdcb8', 0.9, vary='#e0cfa8', vary_scale=24, bump=0.12, bump_scale=360),
    'path': material('ckPath', '#cdb48a', 0.95, vary='#c0a67c', vary_scale=18, bump=0.3, bump_scale=300),
    'soil': material('ckSoil', '#7b5a3d', 0.95, vary='#6c4e34', vary_scale=30, bump=0.4, bump_scale=300),
}
NAMES = list(GM)
I = {n: k for k, n in enumerate(NAMES)}


def pick(z, nzv, x, y):
    if math.hypot(x, y) > 1.43:
        return I['grass']                                   # grass at the rim, so the base's side is grass
    xm, ym = x / S, y / S
    h, g, on = info(xm, ym)
    patch = nz(xm, ym, 0.06, 1.7) + 0.45 * nz(xm, ym, 0.2, 2.9)          # the grass's patches of greens
    if on and h > 0.3:
        if g > 1.1 and nz(xm, ym, 0.32, 2.2) + 0.5 * nz(xm, ym, 0.9, 7.7) > -0.05:
            return I['gully']                               # bare clay in patches down a gully's bed
        if trail_d(xm, ym) < 0.3 * nz(xm, ym, 0.4, 8.8):
            return I['path']                                # a worn footpath
        if nzv > 0.97 and h > 2.0:
            if in_any(CLAYS, xm, ym):
                return I['clay']
            return I['topLt'] if patch > 0.2 else I['top']
        return I['slopeLt'] if patch > 0.2 else (I['slopeDk'] if patch < -0.2 else I['slope'])
    cx, cy, hl, hw = COURT
    if abs(xm - cx) < hl and abs(ym - cy) < hw:
        return I['court']
    if abs(xm - cx) < hl + 1.5 and abs(ym - cy) < hw + 1.5:
        return I['worn']
    if any(in_rect(xm, ym, x0, y0, hw_ + 0.4, hd_ + 0.4, a) for x0, y0, hw_, hd_, a in GARDENS + SQUASH):
        return I['soil']
    if on_path(xm, ym) or in_any(YARDS, xm, ym) or abs(math.hypot(xm - WH[0], ym - WH[1]) - WH[2]) < 1.6:
        return I['path']
    if inside(WALL, xm, ym) and -69.0 < ym < -20.0 and -71.0 < xm < 75.0:
        return I['plgrass'] if nz(xm, ym, 0.06, 3.3) + 0.4 * nz(xm, ym, 0.2, 5.1) > 0.2 else I['plaza']
    return I['grass2'] if patch > 0.22 else I['grass']


land = ground_tile(H, [GM[n] for n in NAMES], pick, rings=460, segs=1380)


# ------------------------------------------------------------------ geometry gathered by material
class Acc:
    """Logs, posts and leaves gathered into one mesh (thousands of them, so built from lists in one go)."""

    def __init__(self):
        self.V, self.F, self.SM = [], [], []

    def add(self, pts, faces, smooth):
        b = len(self.V)
        self.V.extend(tuple(PL.p(*p)) for p in pts)
        for f, sm in zip(faces, smooth):
            self.F.append([b + i for i in f])
            self.SM.append(sm)

    def log(self, p0, p1, r, sides=7, tip=0.0, r1=None):
        """A log from p0 to p1 (metres), its caps flat, or pointed by `tip` metres."""
        p0, p1 = Vector(p0), Vector(p1)
        ax = (p1 - p0).normalized()
        u = ax.cross(Vector((0.0, 0.0, 1.0)))
        u = Vector((1.0, 0.0, 0.0)) if u.length < 1e-4 else u.normalized()
        v = ax.cross(u)
        r1 = r if r1 is None else r1
        cs = [(math.cos(2 * math.pi * k / sides), math.sin(2 * math.pi * k / sides)) for k in range(sides)]
        bot = [p0 + (u * c + v * s_) * r for c, s_ in cs]
        top = [p1 + (u * c + v * s_) * r1 for c, s_ in cs]
        pts = bot + top + bot + top
        n = sides
        faces = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [tuple(2 * n + k for k in reversed(range(n)))]
        sm = [True] * n + [False]
        if tip > 0.0:
            pts.append(p1 + ax * tip)
            faces += [(3 * n + k, 3 * n + (k + 1) % n, 4 * n) for k in range(n)]
            sm += [True] * n
        else:
            faces.append(tuple(3 * n + k for k in range(n)))
            sm.append(False)
        self.add(pts, faces, sm)

    def build(self, name, mat):
        if not self.F:
            return None
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.V, [], self.F)
        me.update()
        me.polygons.foreach_set('use_smooth', self.SM)
        me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


POSTS, LOGS, CEDAR, RIDGE, LASH, MAIZE, STONE = Acc(), Acc(), Acc(), Acc(), Acc(), Acc(), Acc()
BEADS, KNOBS, HILLS, TASSELS = [], [], [], []
SPOTS = []                                                       # people: (x, y, z) in metres


def ground_under(cx, cy, w, d, a):
    P = frame(cx, cy, a)
    return min(Hm(*P(u, v)) for u in (-w / 2, 0.0, w / 2) for v in (-d / 2, 0.0, d / 2))


# ------------------------------------------------------------------ the buildings: wattle and daub between posts, roofs of thatch in courses
def walls(P, w, d, z0, h, t, door=None, role='daub', sink=0.3):
    """Four walls `t` thick, the front one (local -v) cut through for its doorway (dw, dh)."""
    def lbox(u0, v0, u1, v1, za, zb):
        K.solid(role, [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)], za, zb)
    zb = z0 - sink
    lbox(-w / 2, d / 2 - t, w / 2, d / 2, zb, z0 + h)
    for sg in (-1.0, 1.0):
        u0, u1 = sorted((sg * (w / 2 - 0.01), sg * (w / 2 - t)))
        lbox(u0, -d / 2 + t - 0.04, u1, d / 2 - t + 0.04, zb, z0 + h)
    if door:
        dw, dh = door
        lbox(-w / 2, -d / 2, -dw / 2, -d / 2 + t, zb, z0 + h)
        lbox(dw / 2, -d / 2, w / 2, -d / 2 + t, zb, z0 + h)
        lbox(-dw / 2 - 0.04, -d / 2 + 0.02, dw / 2 + 0.04, -d / 2 + t - 0.02, z0 + dh, z0 + h)
        # the mat hanging in the doorway, set back in it and drawn half aside
        K.solid('mat', [P(-dw / 2 + 0.03, -d / 2 + 0.55 * t), P(0.15 * dw, -d / 2 + 0.55 * t), P(0.15 * dw, -d / 2 + 0.55 * t + 0.05),
                        P(-dw / 2 + 0.03, -d / 2 + 0.55 * t + 0.05)], z0 + 0.03, z0 + dh - 0.06)
    else:
        lbox(-w / 2, -d / 2, w / 2, -d / 2 + t, zb, z0 + h)


def wall_posts(P, w, d, z0, h, r, spacing, door=None):
    """The wall posts standing proud of the daub, thicker at the corners, and the doorway's frame."""
    sides = (((-w / 2, -d / 2), (w / 2, -d / 2), (0.0, -1.0), True), ((w / 2, -d / 2), (w / 2, d / 2), (1.0, 0.0), False),
             ((w / 2, d / 2), (-w / 2, d / 2), (0.0, 1.0), False), ((-w / 2, d / 2), (-w / 2, -d / 2), (-1.0, 0.0), False))
    for (ua, va), (ub, vb), (nu, nv), front in sides:
        n = max(2, round(math.hypot(ub - ua, vb - va) / spacing))
        for k in range(1, n):
            u, v = ua + (ub - ua) * k / n, va + (vb - va) * k / n
            if front and door and abs(u) < door[0] / 2 + 0.45:
                continue
            x, y = P(u + 0.55 * r * nu, v + 0.55 * r * nv)
            POSTS.log((x, y, z0 - 0.3), (x, y, z0 + h - 0.04), r)
        x, y = P(ua, va)
        POSTS.log((x, y, z0 - 0.3), (x, y, z0 + h - 0.04), 1.35 * r, sides=8)
    if door:
        dw, dh = door
        for sg in (-1.0, 1.0):
            x, y = P(sg * (dw / 2 + 1.1 * r), -d / 2 - 0.4 * r)
            POSTS.log((x, y, z0 - 0.3), (x, y, z0 + dh + 0.32), 1.15 * r, sides=8)
        POSTS.log((*P(-dw / 2 - 0.55, -d / 2 - 0.16), z0 + dh + 0.17), (*P(dw / 2 + 0.55, -d / 2 - 0.16), z0 + dh + 0.17), 0.95 * r, sides=8)
        POSTS.log((*P(-dw / 2 - 0.05, -d / 2 + 0.12), z0 + 0.07), (*P(dw / 2 + 0.05, -d / 2 + 0.12), z0 + 0.07), 0.09, sides=6)


def thatch_roof(P, W, D, ze, rise, N, lip, drop, rr, lip0=None):
    """A hipped roof of thatch half W by D at its eaves (ze), rising `rise` to its ridge, laid in N courses
    of bundles: each course a wedge whose butts stand `lip` proud of the course below and hang `drop` over
    it, the bundles' ends along every course's foot; the ridge and the hips rolled and lashed."""
    bm = K.bm('thatch')
    R = max(W - D, 0.0)

    def ring(tt, extra, dz):
        hu, hv = W - tt * D + extra, D - tt * D + extra
        z = ze + tt * rise + dz
        return [PL.p(*P(u, v), z) for u, v in ((-hu, -hv), (hu, -hv), (hu, hv), (-hu, hv))]
    for k in range(N):
        ta, tb = k / N, min((k + 1) / N, 0.985)
        lp = lip if (k or lip0 is None) else lip0
        A, B, C = ring(ta, lp, -drop), ring(ta, 0.0, 0.0), ring(tb, 0.0, 0.0)
        va, vb, vc = [bm.verts.new(p) for p in A], [bm.verts.new(p) for p in B], [bm.verts.new(p) for p in C]
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((va[i], va[j], vc[j], vc[i]))
            bm.faces.new((va[j], va[i], vb[i], vb[j]))
            bm.faces.new((vb[i], vb[j], vc[j], vc[i]))
            n = max(2, int((A[j] - A[i]).length / S / 0.55))
            for m in range(n):
                f = (m + 0.5) / n
                q = A[i].lerp(A[j], f).lerp(B[i].lerp(B[j], f), 0.3)
                BEADS.append((q - Vector((0.0, 0.0, 0.03 * S)), 0.24 * S, 0.7))
    zr = ze + rise + 0.05
    if R > 0.2:
        RIDGE.log((*P(-R - 0.3, 0.0), zr), (*P(R + 0.3, 0.0), zr), rr, sides=10)
        nl = max(2, int(2 * R / 1.4))
        for m in range(nl + 1):
            u = -R + 2 * R * m / nl
            LASH.log((*P(u - 0.11, 0.0), zr), (*P(u + 0.11, 0.0), zr), 1.13 * rr, sides=10)
    else:
        KNOBS.append((PL.p(*P(0.0, 0.0), zr + 0.1), 1.3 * rr * S, 1.1))
    for su in (-1.0, 1.0):                                       # the hips' rolls, from the ridge's ends down to the eaves
        for sv in (-1.0, 1.0):
            RIDGE.log((*P(su * R, 0.0), zr - 0.05), (*P(su * (W + 0.5 * lip), sv * (D + 0.5 * lip)), ze - 0.5 * drop + 0.15), 0.7 * rr, sides=8)
    return zr


def hut(cx, cy, w, d, a=0.0, wall=2.4, over=0.55, pitch=1.35, courses=5, door=(1.2, 1.9), r=0.14, spacing=1.2, lip=0.28, drop=0.1, rr=0.32):
    """A Mississippian house: wattle and daub on a clay footing between posts, its doorway on the front
    (local -v), a hipped roof of thatch in courses."""
    z0 = ground_under(cx, cy, w, d, a)
    P = frame(cx, cy, a)
    K.band('footing', [P(-w / 2, -d / 2), P(w / 2, -d / 2), P(w / 2, d / 2), P(-w / 2, d / 2)], z0 - 0.3, z0 + 0.28, 0.22)
    walls(P, w, d, z0, wall, 0.3, door)
    wall_posts(P, w, d, z0, wall, r, spacing, door)
    W, D = w / 2 + over, d / 2 + over
    rise = D * pitch
    ze = z0 + wall - 0.06 - over * pitch
    zr = thatch_roof(P, W, D, ze, rise, courses, lip, drop, rr, lip0=0.12)
    return z0, P, zr, W - D


def granary(cx, cy, a):
    """A granary up on four legs: its floor of planks, walls of daub with a little hatch, a roof of thatch."""
    z0 = ground_under(cx, cy, 3.0, 3.0, a)
    P = frame(cx, cy, a)
    for su in (-1.0, 1.0):
        for sv in (-1.0, 1.0):
            x, y = P(1.15 * su, 1.15 * sv)
            POSTS.log((x, y, z0 - 0.3), (x, y, z0 + 1.95), 0.17, sides=8)
    K.solid('plank', [P(-1.55, -1.55), P(1.55, -1.55), P(1.55, 1.55), P(-1.55, 1.55)], z0 + 1.75, z0 + 2.0)
    zf = z0 + 2.0
    walls(P, 2.6, 2.6, zf, 1.6, 0.2, door=(0.7, 0.95), sink=0.1)
    wall_posts(P, 2.6, 2.6, zf, 1.6, 0.1, 1.3, door=(0.7, 0.95))
    thatch_roof(P, 1.85, 1.85, zf + 1.6 - 0.06 - 0.55 * 1.3, 1.85 * 1.3, 3, 0.24, 0.1, 0.26, lip0=0.12)
    for sg in (-1.0, 1.0):                                                    # the ladder up to the hatch
        x0, y0 = P(0.32 * sg, -2.75)
        x1, y1 = P(0.32 * sg, -1.45)
        POSTS.log((x0, y0, z0 - 0.1), (x1, y1, zf + 0.35), 0.06, sides=5)
    for k in range(4):
        f = (k + 1) / 5
        x, y = P(0.0, -2.75 + 1.3 * f)
        za = z0 - 0.1 + (zf + 0.45 - z0) * f
        POSTS.log((*P(-0.38, -2.75 + 1.3 * f), za), (*P(0.38, -2.75 + 1.3 * f), za), 0.045, sides=5)


def palisade(pts, gate=None, h=3.0, r=0.17, step=0.4, acc=None, closed=True):
    """Pointed logs side by side along a line, leaving a gate (x, half width) on its first side."""
    acc = acc or LOGS
    for i, (a, b) in enumerate(zip(pts, (pts[1:] + pts[:1]) if closed else pts[1:])):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, int(L / step))
        for k in range(n):
            x, y = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
            if i == 0 and gate and abs(x - gate[0]) < gate[1]:
                continue
            z = Hm(x, y)
            acc.log((x, y, z - 0.4), (x, y, z + h * rng.uniform(0.93, 1.05)), r * rng.uniform(0.9, 1.1), sides=6, tip=2.1 * r)


def stair(x0, y0, x1, y1, width, rise=0.8):
    """A log stairway up a slope from (x0, y0) to (x1, y1): a tread of clay at each step, faced by a log
    held by a stake at each end; none where the ground lies level."""
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    px, py = -uy, ux
    n = int(L / 0.1)
    zs = [Hm(x0 + ux * 0.1 * i, y0 + uy * 0.1 * i) for i in range(n + 1)]
    steps, a = [], 0
    while a < n:
        b = a + 1
        while b < n and zs[b] - zs[a] < rise and (b - a) < 26:
            b += 1
        if zs[b] - zs[a] < rise:
            a += 1
            continue
        steps.append((a * 0.1, b * 0.1, zs[a], zs[b]))
        a = b
    hw = width / 2
    out = []
    for sa, sb, za, zb in steps:
        top = zb + 0.06
        K.solid('tread', [(x0 + ux * s + px * o, y0 + uy * s + py * o) for s, o in ((sa, -hw), (sb + 0.05, -hw), (sb + 0.05, hw), (sa, hw))],
                min(za, zb) - 0.6, top)
        lx, ly = x0 + ux * (sa + 0.14), y0 + uy * (sa + 0.14)
        LOGS.log((lx - px * (hw + 0.35), ly - py * (hw + 0.35), top - 0.12), (lx + px * (hw + 0.35), ly + py * (hw + 0.35), top - 0.12), 0.2, sides=8)
        for o in (-hw - 0.15, hw + 0.15):
            sx, sy = lx - ux * 0.3 + px * o, ly - uy * 0.3 + py * o
            POSTS.log((sx, sy, za - 0.3), (sx, sy, top + 0.3), 0.09, sides=6, tip=0.14)
        out.append((x0 + ux * (sa + sb) / 2, y0 + uy * (sa + sb) / 2, top))
    return out


# ------------------------------------------------------------------ Monks Mound's summit: the great building in its palisade
tx, ty, tw, td = TEMPLE
z0, P, zr, R = hut(tx, ty, tw, td, 0.0, wall=4.4, over=1.0, pitch=1.64, courses=8, door=(1.8, 2.4), r=0.2, spacing=1.35, lip=0.4,
                   drop=0.16, rr=0.55)
K.band('footing', [P(-tw / 2, -td / 2), P(tw / 2, -td / 2), P(tw / 2, td / 2), P(-tw / 2, td / 2)], z0 + 0.25, z0 + 0.6, 0.12)
for u0, v0, u1, v1 in ((-tw / 2 - 0.35, -td / 2 - 0.12, tw / 2 + 0.35, -td / 2 - 0.12), (-tw / 2 - 0.35, td / 2 + 0.12, tw / 2 + 0.35, td / 2 + 0.12),
                       (-tw / 2 - 0.12, -td / 2 - 0.35, -tw / 2 - 0.12, td / 2 + 0.35), (tw / 2 + 0.12, -td / 2 - 0.35, tw / 2 + 0.12, td / 2 + 0.35)):
    POSTS.log((*P(u0, v0), z0 + 4.15), (*P(u1, v1), z0 + 4.15), 0.2, sides=8)          # the wall plates under the eaves
for sg in (-1.0, 1.0):                                                                   # the poles at the ridge's ends
    POSTS.log((*P(sg * R, 0.0), zr - 1.0), (*P(sg * R, 0.0), zr + 2.4), 0.2, sides=8)
    KNOBS.append((PL.p(*P(sg * R, 0.0), zr + 2.55), 0.42 * S, 1.3))
x0, y0, x1, y1 = PAL
palisade([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], gate=(SX, 1.9), h=3.0)
for sg in (-1.0, 1.0):                                                                   # the gate's posts and lintel
    gx = SX + sg * 2.1
    POSTS.log((gx, y0, Hm(gx, y0) - 0.4), (gx, y0, Hm(gx, y0) + 4.0), 0.26, sides=8)
POSTS.log((SX - 2.6, y0, Hm(SX, y0) + 3.75), (SX + 2.6, y0, Hm(SX, y0) + 3.75), 0.22, sides=8)

# ------------------------------------------------------------------ the houses on the terraces and the platform mounds, the stairs
for x, y, w, d, a in HOUSES:
    hut(x, y, w, d, a)
MAIN = stair(SX, -26.0, SX, 48.4, 4.4)
stair(37.0, -44.0, 47.5, -44.0, 3.0, 0.75)
stair(-51.0, -60.0, -51.0, -50.0, 3.0, 0.75)
stair(-21.0, -97.0, -10.5, -97.0, 3.0, 0.75)

# ------------------------------------------------------------------ the stockade: pointed logs, square bastions, screened gates
GUARDS = []


def bastion(px, py, ux, uy, nx, ny):
    z = Hm(px, py)
    pts = [(px - ux * 2.4, py - uy * 2.4), (px - ux * 2.4 + nx * 4.6, py - uy * 2.4 + ny * 4.6), (px + ux * 2.4 + nx * 4.6, py + uy * 2.4 + ny * 4.6),
           (px + ux * 2.4, py + uy * 2.4)]
    palisade(pts, h=6.6, r=0.25, step=0.47, closed=False)
    K.solid('plank', [(px - ux * 2.2 + nx * 0.3, py - uy * 2.2 + ny * 0.3), (px + ux * 2.2 + nx * 0.3, py + uy * 2.2 + ny * 0.3),
                      (px + ux * 2.2 + nx * 4.3, py + uy * 2.2 + ny * 4.3), (px - ux * 2.2 + nx * 4.3, py - uy * 2.2 + ny * 4.3)], z + 4.4, z + 4.65)
    GUARDS.append((px + nx * 2.4, py + ny * 2.4, z + 4.65))


for i, (a, b) in enumerate(zip(WALL, WALL[1:] + WALL[:1])):
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = uy, -ux                                                    # outward
    gate = GATES.get(i)
    bast = []
    s = 12.0
    while s < L - 5.0:
        if gate is None or abs(s - gate) > 10.0:
            bast.append(s)
        s += 24.0
    s = 0.25
    while s < L:
        if not ((gate is not None and abs(s - gate) < 2.6) or any(abs(s - q) < 2.35 for q in bast)):
            x, y = a[0] + ux * s, a[1] + uy * s
            z = Hm(x, y)
            LOGS.log((x, y, z - 0.4), (x, y, z + 4.6 * rng.uniform(0.94, 1.05)), 0.24 * rng.uniform(0.9, 1.1), sides=6, tip=0.5)
        s += 0.47
    for q in bast:
        bastion(a[0] + ux * q, a[1] + uy * q, ux, uy, nx, ny)
    if gate is not None:                                                # the screen in front of the gate, closed at one end
        g0 = (a[0] + ux * (gate - 7.0) + nx * 4.6, a[1] + uy * (gate - 7.0) + ny * 4.6)
        g1 = (a[0] + ux * (gate + 7.0) + nx * 4.6, a[1] + uy * (gate + 7.0) + ny * 4.6)
        g2 = (a[0] + ux * (gate + 7.0) + nx * 0.5, a[1] + uy * (gate + 7.0) + ny * 0.5)
        palisade([g0, g1, g2], h=4.6, r=0.24, step=0.47, closed=False)
        for sg in (-1.0, 1.0):
            x, y = a[0] + ux * (gate + sg * 2.85), a[1] + uy * (gate + sg * 2.85)
            LOGS.log((x, y, Hm(x, y) - 0.4), (x, y, Hm(x, y) + 5.6), 0.32, sides=7, tip=0.5)

# ------------------------------------------------------------------ Woodhenge: the ring of red cedar posts and the observer's post
for k in range(32):
    an = 2 * math.pi * k / 32 + 0.05
    x, y = WH[0] + WH[2] * math.cos(an), WH[1] + WH[2] * math.sin(an)
    z = Hm(x, y)
    CEDAR.log((x, y, z - 0.4), (x, y, z + 9.0 + rng.uniform(-0.5, 0.5)), 0.42, sides=10, tip=0.22, r1=0.34)
z = Hm(WH[0] + 1.5, WH[1])
CEDAR.log((WH[0] + 1.5, WH[1], z - 0.4), (WH[0] + 1.5, WH[1], z + 10.5), 0.5, sides=10, tip=0.25, r1=0.4)

# ------------------------------------------------------------------ the village outside: houses, granaries, maize gardens
for x, y, w, d, a in VILLAGE:
    hut(x, y, w, d, a)
for x, y, a in GRANARIES:
    granary(x, y, a)


def maize(x, y, z, lr):
    """A maize plant on its hill: the stalk, leaves arching out and drooping, the tassel."""
    HILLS.append((PL.p(x, y, z - 0.06), 0.45 * S, 0.45))
    h = lr.uniform(1.9, 2.5)
    MAIZE.log((x, y, z), (x, y, z + h), 0.06, sides=4)
    phi = lr.uniform(0.0, 2 * math.pi)
    pts, faces = [], []
    for k in range(5):
        zk = z + 0.45 + 0.3 * k
        ph = phi + k * math.pi * 0.95 + lr.uniform(-0.4, 0.4)
        c, s_ = math.cos(ph), math.sin(ph)
        ln = lr.uniform(0.9, 1.2) * (1.0 - 0.1 * k)
        mid = (x + c * 0.5 * ln, y + s_ * 0.5 * ln, zk + 0.28)
        end = (x + c * ln, y + s_ * ln, zk + 0.05)
        b = len(pts)
        for (px_, py_, pz_), wd in (((x, y, zk), 0.08), (mid, 0.11), (end, 0.015)):
            pts += [(px_ - s_ * wd, py_ + c * wd, pz_), (px_ + s_ * wd, py_ - c * wd, pz_)]
        faces += [(b, b + 1, b + 3, b + 2), (b + 2, b + 3, b + 5, b + 4)]
    MAIZE.add(pts, faces, [True] * len(faces))
    TASSELS.append((PL.p(x, y, z + h + 0.15), 0.2 * S, 1.8))


for gi, (cx, cy, hw, hd, a) in enumerate(GARDENS):
    lr = random.Random(77 + gi)
    P = frame(cx, cy, a)
    nu, nv = int(2 * hw / 1.25), int(2 * hd / 1.25)
    for iu in range(nu + 1):
        for iv in range(nv + 1):
            u = -hw + 2 * hw * iu / nu + lr.uniform(-0.15, 0.15)
            v = -hd + 2 * hd * iv / nv + lr.uniform(-0.15, 0.15)
            x, y = P(u, v)
            maize(x, y, Hm(x, y), lr)

SQ_LEAF, SQ_FRUIT = [], []                                     # squash in its plots: broad leaves on low hills, the fruit among them
for gi, (cx, cy, hw, hd, a) in enumerate(SQUASH):
    lr = random.Random(301 + gi)
    P = frame(cx, cy, a)
    nu, nv = max(1, int(2 * hw / 1.3)), max(1, int(2 * hd / 1.3))
    for iu in range(nu + 1):
        for iv in range(nv + 1):
            x, y = P(-hw + 2 * hw * iu / nu + lr.uniform(-0.2, 0.2), -hd + 2 * hd * iv / nv + lr.uniform(-0.2, 0.2))
            z = Hm(x, y)
            HILLS.append((PL.p(x, y, z - 0.06), 0.5 * S, 0.45))
            for k in range(3):
                an, o = lr.uniform(0.0, 2 * math.pi), lr.uniform(0.2, 0.55)
                SQ_LEAF.append((PL.p(x + o * math.cos(an), y + o * math.sin(an), z + 0.3), lr.uniform(0.32, 0.42) * S, 0.55))
            if lr.random() < 0.7:
                an = lr.uniform(0.0, 2 * math.pi)
                SQ_FRUIT.append((PL.p(x + 0.5 * math.cos(an), y + 0.5 * math.sin(an), z + 0.16), lr.uniform(0.22, 0.3) * S, 0.8))

STONES, EMBERS, SMOKE = [], [], []                             # cooking fires: a ring of stones, logs laid in, embers, a wisp of smoke
for k0, (fx, fy) in enumerate(FIRES):
    z = Hm(fx, fy)
    for k in range(9):
        an = 2 * math.pi * k / 9
        STONES.append((PL.p(fx + 0.8 * math.cos(an), fy + 0.8 * math.sin(an), z + 0.05), 0.24 * S, 0.7))
    for k in range(3):
        an = k * math.pi / 3 + 0.3
        POSTS.log((fx - 0.65 * math.cos(an), fy - 0.65 * math.sin(an), z + 0.1), (fx + 0.65 * math.cos(an), fy + 0.65 * math.sin(an), z + 0.1 + 0.12 * k),
                  0.1, sides=6)
    EMBERS.append((PL.p(fx, fy, z + 0.12), 0.36 * S, 0.45))
    if k0 % 2 == 0:
        for k, (r_, dz) in enumerate(((0.45, 1.5), (0.65, 2.8), (0.85, 4.2))):
            SMOKE.append((PL.p(fx + 0.35 * k, fy + 0.5 * k, z + dz), r_ * S, 0.9))

EARS = []                                                      # drying racks: two uprights, two poles, maize hung from them
for rx, ry, a in RACKS:
    z = Hm(rx, ry)
    P = frame(rx, ry, a)
    for sg in (-1.0, 1.0):
        x, y = P(sg * 1.5, 0.0)
        POSTS.log((x, y, z - 0.3), (x, y, z + 2.2), 0.09, sides=6)
    for zz in (2.05, 1.3):
        POSTS.log((*P(-1.75, 0.0), z + zz), (*P(1.75, 0.0), z + zz), 0.06, sides=6)
    for k in range(6):
        u = -1.15 + 0.46 * k
        EARS.append((PL.p(*P(u, 0.0), z + 1.7), 0.19 * S, 2.0))
        if k % 2 == 0:
            EARS.append((PL.p(*P(u + 0.2, 0.0), z + 0.95), 0.18 * S, 2.0))

# ------------------------------------------------------------------ the chunkey game on the plaza: the players, their poles, the rolling stone
cx, cy, hl, hw = COURT
POSTS.log((-6.4, -45.0, 1.5), (-2.4, -45.3, 2.4), 0.07, sides=5)              # a pole raised to throw
POSTS.log((2.4, -47.6, 0.1), (6.6, -47.2, 0.12), 0.07, sides=5)               # a pole sliding after the stone
STONE.log((10.0, -46.4, 0.62), (10.0, -46.1, 0.62), 0.6, sides=16)            # the chunkey stone, rolling on its edge
SPOTS += [(-7.0, -45.2), (-5.4, -47.8)]
lr = random.Random(31)
for side in (-1.0, 1.0):
    x = cx - hl + 2.0
    while x < cx + hl - 1.0:
        SPOTS.append((x + lr.uniform(-0.4, 0.4), cy + side * (hw + 2.4 + lr.uniform(0.0, 1.6))))
        x += lr.uniform(1.8, 3.2)
SPOTS += [(cx - hl - 2.5, cy + 1.0), (cx - hl - 3.0, cy - 2.0), (cx + hl + 2.5, cy), (cx + hl + 3.2, cy + 2.4)]

# ------------------------------------------------------------------ people about the city
for x, y, z in MAIN[2::5]:
    SPOTS.append((x + rng.uniform(-1.2, 1.2), y, z))
SPOTS += [(-20.0, 0.0), (-30.0, -1.0), (16.0, 0.5), (29.0, 7.5), (41.0, 7.0), (-8.0, 7.0), (2.0, 46.0), (12.0, 45.5), (-11.0, 31.0),
          (24.0, 31.5), (-45.0, 21.0), (-46.0, 40.0), (51.0, -38.0), (-47.0, -50.0), (-9.0, -93.0),
          (-40.0, -30.0), (-25.0, -60.0), (35.0, -62.0), (50.0, -26.0), (60.0, -60.0), (-60.0, -25.0), (7.0, -66.0), (5.0, -76.0),
          (-96.0, -22.0), (-101.0, -27.0), (-93.0, -19.0), (-92.0, 8.0), (-95.0, -44.0), (-86.0, -60.0), (88.0, 20.0), (95.0, -6.0),
          (103.0, -6.5), (88.0, -26.0), (97.0, 30.0), (60.0, -78.0), (-62.0, -80.0), (100.0, 41.0), (-90.0, 29.0), (-80.0, 3.0),
          (84.0, -8.0), (20.0, -80.0), (-12.0, -84.0)]
SPOTS += GUARDS[::3] + VSPOTS
K.people([s if len(s) > 2 else (s[0], s[1], Hm(s[0], s[1])) for s in SPOTS], PL.people_scale(1.5), seed=1100)


# ------------------------------------------------------------------ the bottomland woods round the back, tall grass in the open ground
def clear_of(xm, ym, rm):
    if inside(WALL, xm, ym) or wall_d(xm, ym) < 9.0 + rm or info(xm, ym)[0] > 0.2:
        return False
    if any(math.hypot(xm - x, ym - y) < 7.5 + rm for x, y, *_ in VILLAGE) or any(math.hypot(xm - x, ym - y) < 4.5 + rm for x, y, _ in GRANARIES):
        return False
    if any(in_rect(xm, ym, x, y, hw_ + 2.0 + rm, hd_ + 2.0 + rm, a) for x, y, hw_, hd_, a in GARDENS + SQUASH):
        return False
    if any(math.hypot(xm - x, ym - y) < orr + rm + 1.0 for x, y, orr in OCC):
        return False
    if math.hypot(xm - WH[0], ym - WH[1]) < WH[2] + 5.0 + rm or on_path(xm, ym, 1.5 + rm):
        return False
    return True


def woods_mask(x, y):
    xm, ym = x / S, y / S
    if ym < 8.0:
        return (math.hypot(xm, ym) - 112.0) / 8.0 if ym > -45.0 else -1.0
    return (math.hypot(xm, ym) - 98.0) / 12.0


def front_mask(x, y):
    xm, ym = x / S, y / S
    if ym >= -45.0:
        return -1.0
    return (math.hypot(xm, ym) - (112.0 if abs(xm) > 50.0 else 117.0)) / 6.0


wood(None, woods_mask, kind='broadleaf', size=0.046, density=1.5, cap=190, seed=11, edge=0.25, gaps=0.15,
     avoid=lambda x, y, r: not clear_of(x / S, y / S, r / S))
wood(None, front_mask, kind='broadleaf', size=0.026, density=1.5, cap=45, seed=17, edge=0.3, gaps=0.6, colours=('#4f7a34', '#5d8a3c', '#46702f'),
     avoid=lambda x, y, r: not clear_of(x / S, y / S, r / S))
grass_drifts(None, None, size=0.016, density=1.8, cap=1100, seed=33, avoid=lambda x, y, r: not clear_of(x / S, y / S, r / S + 1.0))

# tufts of rough grass on the mounds' slopes, in three greens, thicker where the patches run darker, none on the paths
TV, TF = [[], [], []], [[], [], []]
tr = random.Random(5)
n_tufts = 0
for _ in range(80000):
    if n_tufts >= 1500:
        break
    x, y = tr.uniform(-68.0, 68.0), tr.uniform(-112.0, 96.0)
    h, g, on = info(x, y)
    if h < 0.8 or g > 0.9 or trail_d(x, y) < 1.2 or (abs(x - SX) < 4.0 and y < 50.0) or in_any(CLAYS, x, y):
        continue
    sl = math.hypot(Hm(x + 0.8, y) - Hm(x - 0.8, y), Hm(x, y + 0.8) - Hm(x, y - 0.8)) / 1.6
    patch = nz(x, y, 0.06, 1.7) + 0.45 * nz(x, y, 0.2, 2.9)
    if (sl < 0.3 and tr.random() > 0.2) or tr.random() > 0.55 + patch:
        continue
    hh = tr.uniform(0.9, 1.4)
    k = 0 if patch > 0.2 else (2 if patch < -0.2 else 1)
    _tussock(TV[k], TF[k], x * S, y * S, (Hm(x, y) - 0.15 * hh) * S, hh * S, tr, blades=9)
    n_tufts += 1
for k, col in enumerate(('#8aa44c', '#6b9540', '#557f34')):
    if TV[k]:
        me = bpy.data.meshes.new(f'ckTufts{k}')
        me.from_pydata(TV[k], [], TF[k])
        me.update()
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        me.materials.append(material(f'ckTuft{k}', col, 0.9, vary=col, vary_scale=200.0))
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(f'ckTufts{k}', me))

# ------------------------------------------------------------------ materials, and the scene turned out
THATCH = thatch('ckThatch', '#d6b06a', '#a17d45', scale=300.0, streak=10.0)
K.build({'daub': material('ckDaub', '#dcc7a0', 0.92, vary='#cdb489', vary_scale=90, bump=0.35, bump_scale=420),
         'footing': material('ckFooting', '#b8946c', 0.95, vary='#a9855e', vary_scale=40, bump=0.35, bump_scale=300),
         'mat': banded(material('ckMat', '#9a7849', 0.9, vary='#8a6a3e', vary_scale=60), 'Z', 900.0, strength=0.5),
         'thatch': THATCH, 'tread': GM['clay'],
         'plank': material('ckPlank', '#8a6a48', 0.85, vary='#7a5c3d', vary_scale=80, bump=0.3, bump_scale=300)}, 'ck')
POSTS.build('ckPosts', material('ckPost', '#6e4f35', 0.8, vary='#5d412b', vary_scale=120, bump=0.3, bump_scale=500))
LOGS.build('ckLogs', material('ckLog', '#8d6d4c', 0.82, vary='#7a5c3e', vary_scale=150, bump=0.35, bump_scale=600))
CEDAR.build('ckCedar', material('ckCedarPost', '#9c6c4a', 0.75, vary='#86593c', vary_scale=60, bump=0.3, bump_scale=400))
RIDGE.build('ckRidge', thatch('ckRidgeRoll', '#b08a4d', '#866638', scale=300.0, streak=2.0))
LASH.build('ckLash', material('ckLashing', '#6a5034', 0.9))
MAIZE.build('ckMaize', material('ckMaizeLeaf', '#76a03e', 0.8, vary='#8aae4a', vary_scale=200))
STONE.build('ckStone', material('ckChunkeyStone', '#ddd5c4', 0.5))
blob_cloud('ckBundles', thatch('ckBundle', '#c9a25c', '#957440', scale=300.0, streak=3.0), BEADS, subdivisions=1)
blob_cloud('ckKnobs', M['trunk'], KNOBS, subdivisions=2)
blob_cloud('ckHills', GM['soil'], HILLS, subdivisions=1)
blob_cloud('ckTassels', material('ckTassel', '#d8c27a', 0.8), TASSELS, subdivisions=1)
blob_cloud('ckSquashLeaves', material('ckSquashLeaf', '#5e8f37', 0.8, vary='#6b9a40', vary_scale=200, bump=0.3, bump_scale=400), SQ_LEAF, subdivisions=1)
blob_cloud('ckSquash', material('ckSquashFruit', '#e3a33c', 0.6, vary='#d8c25a', vary_scale=300), SQ_FRUIT, subdivisions=1)
blob_cloud('ckFireStones', material('ckFireStone', '#9d968a', 0.85, vary='#8a8378', vary_scale=200), STONES, subdivisions=1)
blob_cloud('ckEmbers', material('ckEmber', '#e8913a', 0.6, emission=('#ff9a3a', 3.0)), EMBERS, subdivisions=1)
blob_cloud('ckSmoke', material('ckSmokeWisp', '#e6e7e6', 0.95), SMOKE, subdivisions=2)
blob_cloud('ckEars', material('ckMaizeEars', '#e2b64a', 0.7, vary='#d49a3a', vary_scale=300), EARS, subdivisions=1)
render('cahokia')
