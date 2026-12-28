# Tongariro National Park (New Zealand) in the high-quality look (hq.py, parts.py), laid out in metres
# (1 m = 0.0162 tile units): the high country of the Tongariro Alpine Crossing, compressed onto the tile.
# Mt Ngauruhoe at the back on the left, the steep, symmetrical scoria cone with its summit crater, its
# flanks scored by scree gullies with pale debris fans at their mouths, dark tongues of the 1954 lava
# running from below the rim down onto the plateau, ochre, rust and grey bands round its upper cone.
# Red Crater behind on the right, its rim lower toward the viewer so its rust-red and black oxidised
# walls show, the dike (the old feeding pipe) standing out of its back wall as a dark rib, steam drifting
# from vents inside it and on its flank. Below it the three Emerald Lakes in their explosion pits, vivid
# emerald, turquoise and jade, level in their basins and ringed with pale mineral crusts; to the right
# the larger Blue Lake in its shallow crater. The Crossing comes in from the left over the Mangatepopo
# lava flows, runs straight across the flat floor of South Crater, climbs by timber steps to Red
# Crater's rim and drops past the Emerald Lakes along Blue Lake's rim: a worn gravel track with its
# marker poles and hikers. Round them the volcanic plateau rolls over lava fields, scoria mounds and
# blocks, golden tussock in clumps toward the edge, and comes down to the turf's top inside the rim.
# Sources: DOC's Tongariro Alpine Crossing pages, photographs of the crossing; compressed for the tile.
# Run: blender -b --factory-startup -P tongariro.py -- tongariro-1024.png 1024 tongariro.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mn, kdtree
from mathutils.bvhtree import BVHTree

setup(base=False)
PL = Plan(0.0162)
S = PL.S
REACH = PL.reach
_ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
QUICK = len(_ARGS) > 1 and int(_ARGS[1]) <= 400 and os.environ.get('TG_FULL') != '1'   # the small checks: a coarser ground, fewer tufts
TAU = 2.0 * math.pi
rng = random.Random(41137)


# ------------------------------------------------------------------ helpers
def clamp(t):
    return min(1.0, max(0.0, t))


def nz(x, y, f, seed=0.0):
    return mn.noise(Vector((x * f, y * f, seed)), noise_basis='PERLIN_ORIGINAL')


def fbm(x, y, f, octaves=3, seed=0.0):
    s, a, t = 0.0, 1.0, 0.0
    for o in range(octaves):
        s += a * nz(x, y, f, seed + 7.31 * o)
        t += a
        a *= 0.5
        f *= 2.07
    return s / t


def ring_noise(phi, k, seed):
    """Smooth noise round a circle, about k features to the turn."""
    return mn.noise(Vector((math.cos(phi) * k / TAU, math.sin(phi) * k / TAU, seed)), noise_basis='PERLIN_ORIGINAL')


def smin(a, b, k):
    h = max(k - abs(a - b), 0.0) / k
    return min(a, b) - h * h * k * 0.25


def angdiff(a, b):
    return (a - b + math.pi) % TAU - math.pi


def turned(u, v, a):
    c, s = math.cos(a), math.sin(a)
    return u * c - v * s, u * s + v * c


def hx(h):
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5))


def mixc(a, b, t):
    t = clamp(t)
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def catmull(ctrl, step=0.5):
    """Points every `step` metres or so along a Catmull-Rom curve through ctrl."""
    P = [Vector(ctrl[0])] + [Vector(c) for c in ctrl] + [Vector(ctrl[-1])]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        n = max(2, int((p2 - p1).length / step))
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    out.append(P[-1].copy())
    return out


# ------------------------------------------------------------------ the colours (sRGB)
C = {k: hx(v) for k, v in {
    'scoria': '#8b8073', 'scoria2': '#9c917f', 'scoriaRed': '#90604b', 'ash': '#a49b8d',
    'tussock': '#ab985b', 'tussock2': '#929058', 'tussockRed': '#a67f4e', 'edge': '#a39459',
    'lava': '#5d5450', 'lava2': '#6c625a', 'lavaCone': '#5a504c',
    'south': '#c4b89b', 'south2': '#b0a58c',
    'scree': '#887b6e', 'screeDark': '#6f6761', 'screeRed': '#8f604b',
    'bandOchre': '#a68a58', 'bandRust': '#8a5d4a', 'bandGrey': '#7b746e', 'bandDark': '#615954',
    'gully': '#5d5550', 'fan': '#9d9183',
    'craterIn': '#8a523d', 'sulphur': '#c8b05c', 'craterFloor': '#625852', 'rimCrest': '#6e605a',
    'rcRust': '#a8532f', 'rcOxide': '#53352e', 'rcOchre': '#bb7c40', 'rcBlack': '#5e3c33', 'rcFloor': '#6e4437',
    'rcOuter': '#96593f', 'rcOuter2': '#8a6553',
    'mineral': '#e6dfc4', 'mineralY': '#dccf90', 'shore': '#a39b8e',
    'path': '#9b8f77',
}.items()}


def linear(c):
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c) + (1.0,)


# ------------------------------------------------------------------ the layout
NG = (-32.0, 12.0)                         # Ngauruhoe: centre, foot radius, rim height, crater radius and depth
NG_R, NG_H, NG_RIM, NG_DEEP = 54.0, 54.0, 8.5, 7.0
NG_HIGH = math.radians(58.0)               # its rim's high side, away from the viewer
RC = (34.0, 27.0)                          # Red Crater: centre, rim radius, outer radius, floor
RC_RIM, RC_RO, RC_FLOOR = 13.0, 31.0, 6.5
BREACH = math.atan2(-0.85, -0.53)          # toward the viewer: Red Crater's rim is lowest here
SC = (-12.0, -48.0, 15.0, 10.0, 0.25)      # South Crater's flat floor: centre, half-widths, turn
LAKES = [(23.0, -14.0, 8.5, 5.5, 0.45, 1.4),    # the Emerald Lakes and Blue Lake: centre, half-widths, turn, depth
         (44.5, -5.0, 6.0, 4.5, -0.4, 1.2),
         (13.0, -30.0, 5.5, 4.0, 0.9, 1.1),
         (48.0, -35.0, 15.0, 10.0, 0.35, 2.4)]
BLUE = 3
MOUNDS = [(22.0, -60.0, 11.0, 5.0), (40.0, -58.0, 6.5, 2.4), (72.0, 8.0, 10.0, 4.5), (6.0, 56.0, 15.0, 7.0),
          (56.0, 50.0, 11.0, 6.0), (-64.0, 42.0, 9.0, 5.0), (-30.0, -72.0, 7.0, 2.0), (64.0, -52.0, 9.0, 4.2),
          (-74.0, -38.0, 6.0, 1.8), (4.0, -74.0, 6.0, 1.8), (70.0, -18.0, 6.0, 2.2)]


def switchbacks():
    """The climb up Red Crater's front: legs across the slope, each turning back on the last, to its rim."""
    ux, uy = math.cos(BREACH), math.sin(BREACH)            # down the slope, toward the viewer
    vx, vy = -uy, ux                                         # along it
    pts = []
    for k in range(6):
        rho = 30.0 - 3.4 * k
        lat = (5.5 if k % 2 else -5.5) if k < 5 else 0.0
        pts.append((RC[0] + rho * ux + lat * vx, RC[1] + rho * uy + lat * vy))
    return pts


TRACK = catmull([(-82.0, -24.0), (-66.0, -38.0), (-48.0, -48.0), (-30.0, -52.0), (-12.0, -48.0), (2.0, -38.0), (8.0, -22.0)]
                + switchbacks()
                + [(29.0, 13.5), (35.0, 13.0), (38.0, 5.0), (35.0, -6.0), (39.0, -16.0), (49.0, -19.5), (62.0, -21.0), (74.0, -28.0),
                   (84.0, -34.0)], 0.4)
PKD = kdtree.KDTree(len(TRACK))
for i, q in enumerate(TRACK):
    PKD.insert((q.x, q.y, 0.0), i)
PKD.balance()


def gully_set(n, seed):
    r = random.Random(seed)
    return [(TAU * k / n + r.uniform(-0.08, 0.08), r.uniform(1.0, 2.0), r.uniform(0.85, 1.3), r.uniform(0.0, TAU)) for k in range(n)]


NG_GULLIES = gully_set(26, 11)
RC_GULLIES = gully_set(15, 12)


# ------------------------------------------------------------------ the lava: tongues down Ngauruhoe and the older flows on the plateau
FLOWS = []


def cone_flow(a0, start, extra, bend, hw0, hw1, th, seed):
    """A tongue of lava from `start` metres below the crater's middle down the cone, irregular in width, then
    spreading on the plateau into a lobe."""
    pts = []
    a = math.radians(a0)
    rho, b = start, a
    while rho < NG_R * 0.97:
        f = (rho - start) / (NG_R - start)
        b = a + 0.05 * math.sin(rho / 5.0 + seed)
        hw = (hw0 + (hw1 - hw0) * f) * (1.0 + 0.3 * math.sin(rho / 3.1 + seed) + 0.15 * math.sin(rho / 1.7 + 2 * seed))
        pts.append((NG[0] + rho * math.cos(b), NG[1] + rho * math.sin(b), hw, th * (0.75 + 0.4 * f), 1))
        rho += 0.45
    x, y, d = pts[-1][0], pts[-1][1], b
    n = int(extra / 0.45)
    for k in range(n):
        f = (k + 1) / n
        d += math.radians(bend) * 0.45
        x += 0.45 * math.cos(d)
        y += 0.45 * math.sin(d)
        pts.append((x, y, hw1 * (1.0 + 0.9 * math.sin(f * math.pi / 2)) * (1.0 + 0.2 * math.sin(k / 4.0 + seed)), th * 1.2, 0))
    FLOWS.append(pts)


def field_flow(ctrl, hw0, hw1, th, seed):
    line = catmull(ctrl, 0.45)
    n = len(line)
    FLOWS.append([(q.x, q.y, (hw0 + (hw1 - hw0) * k / (n - 1)) * (1.0 + 0.22 * math.sin(k / 6.0 + seed) + 0.12 * math.sin(k / 2.3 + 2 * seed)), th, 0)
                  for k, q in enumerate(line)])


cone_flow(-128.0, NG_RIM + 1.6, 14.0, 1.4, 1.4, 2.8, 2.5, 1.0)
cone_flow(-101.0, 22.0, 14.0, 1.2, 1.6, 3.1, 2.5, 2.0)
cone_flow(-150.0, 30.0, 4.0, 0.0, 1.6, 2.8, 2.3, 3.0)
cone_flow(-40.0, NG_RIM + 2.0, 0.0, 0.0, 1.2, 2.3, 2.2, 4.0)
field_flow([(-76.0, -14.0), (-73.0, -30.0), (-64.0, -45.0), (-56.0, -56.0)], 5.0, 7.5, 2.4, 5.0)
field_flow([(-44.0, -42.0), (-39.0, -53.0), (-32.0, -62.0), (-25.0, -68.0)], 4.5, 6.5, 2.2, 6.0)
field_flow([(54.0, 30.0), (63.0, 19.0), (70.0, 6.0), (73.0, -7.0), (73.0, -19.0)], 4.0, 6.5, 2.2, 7.0)
FLOW_KD = []
for pts in FLOWS:
    kd = kdtree.KDTree(len(pts))
    for i, q in enumerate(pts):
        kd.insert((q[0], q[1], 0.0), i)
    kd.balance()
    pad = max(q[2] for q in pts) + 1.0
    FLOW_KD.append((kd, pts, min(q[0] for q in pts) - pad, max(q[0] for q in pts) + pad, min(q[1] for q in pts) - pad, max(q[1] for q in pts) + pad))


def lava(X, Y):
    """The lava's thickness here, how much of it is lava (0-1), and whether it is on the cone."""
    add, best, on_cone = 0.0, 0.0, 0
    for kd, pts, x0, x1, y0, y1 in FLOW_KD:
        if X < x0 or X > x1 or Y < y0 or Y > y1:
            continue
        co, i, d = kd.find((X, Y, 0.0))
        hw, th, cp = pts[i][2], pts[i][3], pts[i][4]
        if d > hw + 0.4:
            continue
        p = 1.0 - (sst(hw - 0.65, hw + 0.2, d) if cp else sst(hw - 1.0, hw + 0.4, d))
        a = th * p * (1.0 + 0.3 * math.exp(-((d - hw + 0.7) / 0.45) ** 2))
        if a > add:
            add, on_cone = a, cp
        best = max(best, p)
    if best > 0.0:                                          # the a'a's rough, blocky top
        add += (0.45 if on_cone else 0.32) * fbm(X, Y, 1 / (1.5 if on_cone else 2.0), 2, 13.0) * best
    return add, best, on_cone


# ------------------------------------------------------------------ the landforms
def plateau(X, Y):
    z = 3.8 + 3.6 * fbm(X, Y, 1 / 26.0, 3, 1.3) + 1.1 * fbm(X, Y, 1 / 8.0, 2, 5.1)
    z += 1.6 * (1.0 - abs(nz(X, Y, 1 / 13.0, 6.2))) ** 3            # low ridges of old flows and scoria
    z += 5.0 * sst(15.0, 80.0, 0.53 * X + 0.85 * Y)       # rising toward Tongariro's summit ridges behind
    for mx, my, mr, mh in MOUNDS:                           # little scoria cones, each with its dimple of a crater
        d2 = ((X - mx) ** 2 + (Y - my) ** 2) / (mr * mr)
        if d2 < 1.0:
            q = 1.0 - d2
            z += mh * q * q * (1.0 - 0.4 * math.exp(-d2 / 0.05))
    return z


SC_FLOOR = plateau(SC[0], SC[1]) - 0.3


def south(X, Y, z):
    u, v = turned(X - SC[0], Y - SC[1], -SC[4])
    d = math.hypot(u / SC[2], v / SC[3])
    if d > 1.5:
        return z, 0.0
    w = 1.0 - sst(0.85, 1.12, d)
    z = z * (1.0 - w) + (SC_FLOOR + 0.06 * fbm(X, Y, 1 / 5.0, 1, 17.0)) * w
    z += 0.8 * math.exp(-((d - 1.17) / 0.11) ** 2)
    return z, w


def ngauruhoe(X, Y):
    dx, dy = X - NG[0], Y - NG[1]
    rho = math.hypot(dx, dy)
    if rho > NG_R * 1.12:
        return None
    phi = math.atan2(dy, dx)
    rim = NG_H + 1.7 * math.cos(phi - NG_HIGH) + 0.5 * ring_noise(phi, 6, 2.7)
    t = max(rho - NG_RIM, 0.0) / (NG_R - NG_RIM)
    outer = rim * (1.0 - t) ** 1.3 if t < 1.0 else 0.0
    inner = rim - NG_DEEP + (NG_DEEP + 3.0) * (rho / NG_RIM) ** 2.4
    z = smin(outer, inner, 1.8)
    on = sst(NG_RIM + 1.0, NG_RIM + 7.0, rho) * (1.0 - sst(0.74 * NG_R, 0.96 * NG_R, rho))
    g, fan = 0.0, 0.0
    for a0, dep, wid, ph in NG_GULLIES:
        a = a0 + 0.05 * math.sin(rho / 7.0 + ph)
        s = rho * angdiff(phi, a)
        w = (0.75 + 0.03 * rho) * wid
        if abs(s) > 3.0 * w:
            continue
        q = math.exp(-(s / w) ** 2)
        g -= dep * q
        fan += q * math.exp(-((rho - 0.92 * NG_R) / 3.5) ** 2)
    g *= on
    z += g + 0.8 * fan + 0.4 * fbm(X, Y, 1 / 2.4, 2, 9.9) * sst(NG_RIM, NG_RIM + 4.0, rho) * (1.0 - sst(0.8 * NG_R, NG_R, rho))
    up = sst(0.42 * NG_H, 0.6 * NG_H, z) * sst(NG_RIM + 1.0, NG_RIM + 3.0, rho)
    if up > 0.0:                                            # the banded upper cone: rough outcrops of ochre, rust and grey rock
        z += up * (0.9 * (1.0 - abs(nz(X, Y, 1 / 2.6, 17.7))) ** 3 + 0.35 * fbm(X, Y, 1 / 1.3, 2, 18.1) - 0.3)
    crest = NG_RIM * (NG_DEEP / (NG_DEEP + 3.0)) ** (1 / 2.4)
    return z, rho, phi, g, fan, crest


def band_index(X, Y, z, phi, streak):
    """Which of the upper cone's four bands of rock (0-4, fractional) a point is in, ragged at their edges."""
    b = z * 0.36 + 2.2 * ring_noise(phi, 5, 4.4) + 1.4 * fbm(X, Y, 1 / 9.0, 2, 4.9) + 0.8 * streak + 1.3 * fbm(X, Y, 1 / 2.2, 2, 19.3)
    return (b / TAU) % 1.0 * 4.0


def rc_rim(phi):
    return RC_RIM * (1.0 + 0.13 * math.cos(2.0 * (phi - 0.5)) + 0.05 * math.sin(3.0 * phi + 1.0))


def red_crater(X, Y):
    dx, dy = X - RC[0], Y - RC[1]
    rho = math.hypot(dx, dy)
    if rho > RC_RO * 1.2:
        return None
    phi = math.atan2(dy, dx)
    front = math.cos(phi - BREACH)
    rr = rc_rim(phi)
    ro = RC_RO * (1.0 + 0.08 * math.sin(3.0 * phi + 0.4) + 0.05 * math.cos(5.0 * phi - 1.0))
    hr = 17.0 - 4.0 * front + 1.0 * ring_noise(phi, 5, 7.7)
    t = (rho - rr) / (ro - rr)
    outer = hr * (1.0 - t) ** 1.35 if t < 1.0 else 0.0
    inner = RC_FLOOR + (hr + 2.5 - RC_FLOOR) * sst(0.3 * rr, 1.12 * rr, rho) ** 1.15
    z = smin(outer, inner, 1.5)
    inside = 1.0 - sst(0.92 * rr, 1.05 * rr, rho)
    wall = sst(0.38 * rr, 0.6 * rr, rho) * inside
    z += 0.6 * wall * (abs(math.sin(phi * rr * 1.1 + 1.4 * ring_noise(phi, 9, 3.3))) - 0.5)
    on = sst(rr + 1.5, rr + 5.0, rho) * (1.0 - sst(0.72 * ro, 0.95 * ro, rho))
    g = 0.0
    if on > 0.0:
        for a0, dep, wid, ph in RC_GULLIES:
            a = a0 + 0.06 * math.sin(rho / 5.0 + ph)
            s = rho * angdiff(phi, a)
            w = (0.7 + 0.04 * rho) * wid
            if abs(s) < 3.0 * w:
                g -= 0.8 * dep * math.exp(-(s / w) ** 2)
        g *= on
    z += g + 0.3 * fbm(X, Y, 1 / 2.5, 2, 4.4) * (1.0 - sst(0.8 * ro, ro, rho))
    return z, rho, phi, g, inside, wall, rr, t


def lake_d(i, X, Y):
    cx, cy, rx, ry, turn, depth = LAKES[i]
    u, v = turned(X - cx, Y - cy, -turn)
    ang = math.atan2(v / ry, u / rx)
    return math.hypot(u / rx, v / ry) / (1.0 + 0.07 * math.sin(3.0 * ang + i) + 0.04 * math.cos(5.0 * ang + 2 * i))


def land(X, Y, bench=True):
    """The ground's height in metres before the lakes are cut, and what makes it."""
    z = plateau(X, Y)
    db = lake_d(BLUE, X, Y)
    if db < 2.6:
        z += 2.3 * math.exp(-((db - 1.45) / 0.3) ** 2)       # Blue Lake's crater rim
    for i in range(BLUE):                                    # the Emerald Lakes' explosion craters' low rims
        cx, cy, rx = LAKES[i][0], LAKES[i][1], LAKES[i][2]
        if abs(X - cx) < 2.4 * rx and abs(Y - cy) < 2.4 * rx:
            de = lake_d(i, X, Y)
            z += 1.3 * math.exp(-((de - 1.55) / 0.28) ** 2)
    z, scw = south(X, Y, z)
    cone = ngauruhoe(X, Y)
    if cone:
        z += cone[0]
    rc = red_crater(X, Y)
    if rc:
        z += rc[0]
    la, lp, lc = lava(X, Y)
    z += la
    co, pi, dp = PKD.find((X, Y, 0.0))
    if bench:                                               # the track: a level bench cut into the slope, worn a little below it
        w = 1.0 - sst(0.65, 1.35, dp)
        if w > 0.0:
            z = z * (1.0 - w) + (PZ0[pi] - 0.16) * w
    return z, cone, rc, lp, lc, scw, dp


PZ0 = [land(q.x, q.y, False)[0] for q in TRACK]


LEVEL = []
for i, (cx, cy, rx, ry, turn, depth) in enumerate(LAKES):
    bank = []
    for k in range(48):
        u, v = turned(1.3 * rx * math.cos(TAU * k / 48), 1.3 * ry * math.sin(TAU * k / 48), turn)
        bank.append(land(cx + u, cy + v)[0])
    LEVEL.append(min(bank) - (0.5 if i == BLUE else 1.6))


def lake_cut(X, Y, z):
    hit = None
    for i, (cx, cy, rx, ry, turn, depth) in enumerate(LAKES):
        if abs(X - cx) > 2.0 * rx or abs(Y - cy) > 2.0 * rx:
            continue
        d = lake_d(i, X, Y)
        if d > 1.9:
            continue
        L = LEVEL[i]
        bed = L - depth * (1.0 - d * d) ** 0.6 if d < 1.0 else L + (0.6 if i == BLUE else 1.1) * (d - 1.0) * min(rx, ry)
        z = smin(z, bed, 0.5)
        z += (0.12 if i == BLUE else 0.3) * math.exp(-((d - 1.1) / 0.09) ** 2)     # the mineral crust round the shore
        hit = (i, d, L)
    return z, hit


def tussock_mask(X, Y, r):
    m = sst(44.0, 84.0, r) * (0.5 + 1.2 * fbm(X, Y, 1 / 15.0, 2, 21.0)) + 0.6 * max(0.0, fbm(X, Y, 1 / 22.0, 2, 33.0) - 0.15)
    return clamp(m)


def presence(cone, rc):
    p = 0.0
    if cone:
        p = max(p, 1.0 - sst(0.72 * NG_R, 1.02 * NG_R, cone[1]))
    if rc:
        p = max(p, 1.0 - sst(0.7, 1.05, rc[7]))
    return p


def tint(X, Y, z, r, cone, rc, lp, lc, scw, dp, lake):
    n1 = fbm(X, Y, 1 / 9.0, 2, 40.0)
    col = mixc(C['scoria'], C['scoria2'], 0.5 + 0.8 * n1)
    col = mixc(col, C['ash'], 0.5 * clamp(fbm(X, Y, 1 / 25.0, 2, 41.0) + 0.1))
    near_rc = math.hypot(X - RC[0], Y - RC[1])
    col = mixc(col, C['scoriaRed'], (1.0 - sst(RC_RO * 0.9, RC_RO * 1.7, near_rc)) * clamp(0.45 + 0.9 * nz(X, Y, 1 / 7.0, 42.0)))
    # tussock in the hollows and toward the edge
    pres = presence(cone, rc)
    tm = tussock_mask(X, Y, r) * (1.0 - lp) * (1.0 - scw) * (1.0 - pres) * sst(1.6, 3.0, dp)
    tus = mixc(C['tussock'], C['tussock2'], 0.5 + 0.9 * nz(X, Y, 1 / 6.0, 43.0))
    tus = mixc(tus, C['tussockRed'], clamp(0.9 * nz(X, Y, 1 / 11.0, 44.0)))
    col = mixc(col, tus, sst(0.15, 0.6, tm))
    # South Crater's pale, flat floor with its faint washes
    if scw > 0.0:
        sc = mixc(C['south'], C['south2'], clamp(0.5 + 1.2 * nz(X * 0.4, Y * 1.6, 1 / 3.0, 45.0)))
        col = mixc(col, sc, scw)
    # Ngauruhoe: scree streaks below, bands of ochre, rust and grey above, dark gullies and pale fans
    if cone:
        cz, rho, phi, g, fan, crest = cone
        streak = 0.6 * ring_noise(phi, 46, 3.1) + 0.4 * ring_noise(phi, 13, 8.2)
        lower = mixc(C['scree'], C['screeDark'], 0.5 + 0.7 * streak)
        lower = mixc(lower, C['screeRed'], clamp(0.6 * ring_noise(phi, 7, 2.2) + 0.15))
        k = band_index(X, Y, z, phi, streak)
        j = int(k)
        bands = (C['bandOchre'], C['bandRust'], C['bandGrey'], C['bandDark'])
        band = mixc(bands[j], bands[(j + 1) % 4], sst(0.85, 1.0, k - j))
        cc = mixc(lower, band, 0.8 * sst(0.5 * NG_H, 0.78 * NG_H, z))
        cc = mixc(cc, C['gully'], 0.75 * clamp(-g / 1.1))
        cc = mixc(cc, C['fan'], 0.55 * clamp(fan))
        if rho < crest + 1.2:                               # the summit crater: rust walls, sulphur stains, a dark floor
            wallc = mixc(C['craterIn'], C['sulphur'], clamp(0.9 * ring_noise(phi, 6, 9.1) + 0.6 * (rho / crest) - 0.55))
            wallc = mixc(C['craterFloor'], wallc, sst(0.35 * crest, 0.7 * crest, rho))
            wallc = mixc(wallc, C['rimCrest'], sst(crest - 0.4, crest + 0.4, rho) * (1.0 - sst(crest + 0.4, crest + 1.2, rho)))
            cc = mixc(cc, wallc, 1.0 - sst(crest, crest + 1.2, rho))
        col = mixc(col, cc, 1.0 - sst(0.84 * NG_R, 1.02 * NG_R, rho))
    # Red Crater: oxidised rust, black and ochre walls inside, rust flanks fading into the scoria outside
    if rc:
        rz, rho, phi, g, inside, wall, rr, t = rc
        if inside > 0.0:
            b = z * 0.28 + 1.8 * ring_noise(phi, 6, 5.5) + 1.2 * ring_noise(phi, 17, 5.9)
            k = (b / TAU) % 1.0 * 4.0
            j = int(k)
            bands = (C['rcRust'], C['rcOxide'], C['rcOchre'], C['rcBlack'])
            ic = mixc(bands[j], bands[(j + 1) % 4], sst(0.6, 1.0, k - j))
            ic = mixc(ic, C['rcOxide'], 0.6 * clamp(0.2 + 1.2 * ring_noise(phi, 30, 7.7)))
            ic = mixc(C['rcFloor'], ic, sst(0.3 * rr, 0.45 * rr, rho))
            col = mixc(col, ic, inside)
        if inside < 1.0:
            oc = mixc(C['rcOuter'], C['rcOuter2'], sst(0.1, 0.7, t) + 0.3 * ring_noise(phi, 20, 6.6))
            oc = mixc(oc, C['gully'], 0.6 * clamp(-g / 1.0))
            col = mixc(col, oc, (1.0 - inside) * (1.0 - sst(0.6, 1.0, t)))
    # the lava, dark and rough
    if lp > 0.0:
        lv = mixc(C['lavaCone'] if lc else C['lava'], C['lava2'], 0.45 + 0.9 * nz(X, Y, 1 / 2.4, 46.0))
        col = mixc(col, lv, sst(0.2, 0.7, lp))
    # the lakes' shores: pale mineral crusts round the Emerald Lakes, grey sand round Blue Lake
    if lake:
        i, d, L = lake
        if i == BLUE:
            col = mixc(col, C['shore'], (1.0 - sst(0.6, 1.6, z - L)) * (1.0 - sst(1.3, 1.7, d)))
        else:
            m = mixc(C['mineral'], C['mineralY'], clamp(0.5 + 0.9 * ring_noise(math.atan2(Y - LAKES[i][1], X - LAKES[i][0]), 8, 47.0 + i)))
            col = mixc(col, C['scoriaRed'], 0.4 * (1.0 - sst(1.4, 1.9, d)))         # the pit's reddish scoria walls
            col = mixc(col, m, (1.0 - sst(0.25, 0.75, z - L)) * (1.0 - sst(1.18, 1.42, d)))
    col = mixc(col, C['path'], 1.0 - sst(0.62, 0.95, dp))
    col = mixc(col, C['edge'], sst(REACH - 6.0, REACH - 2.0, r))
    return col


def H(X, Y):
    z, cone, rc, lp, lc, scw, dp = land(X, Y)
    z, lake = lake_cut(X, Y, z)
    r = math.hypot(X, Y)
    z *= 1.0 - sst(REACH - 9.0, REACH - 2.0, r)            # everything comes down to the turf's top inside the rim
    return z, tint(X, Y, z, r, cone, rc, lp, lc, scw, dp, lake)


# ------------------------------------------------------------------ materials
def ground_mat():
    """The ground's one material: its colours come from the ground's 'col' attribute, running smoothly between
    its points, with a fine grain of scoria and gravel over them and its hollows darkened."""
    mat = bpy.data.materials.new('tgGround')
    mat.use_nodes = True
    n, l = mat.node_tree.nodes, mat.node_tree.links
    b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = lin('#a39459')
    b.inputs['Roughness'].default_value = 0.93
    coord = n.new('ShaderNodeTexCoord')
    attr = n.new('ShaderNodeAttribute')
    attr.attribute_name = 'col'
    grain = n.new('ShaderNodeTexNoise')
    grain.inputs['Scale'].default_value = 1.0 / (0.9 * S)
    grain.inputs['Detail'].default_value = 6.0
    l.new(coord.outputs['Object'], grain.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.3, (0.84, 0.84, 0.84, 1.0)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.7, (1.06, 1.06, 1.06, 1.0)
    l.new(grain.outputs['Fac'], ramp.inputs['Fac'])
    mul = n.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    l.new(attr.outputs['Color'], mul.inputs[6])
    l.new(ramp.outputs['Color'], mul.inputs[7])
    l.new(mul.outputs[2], b.inputs['Base Color'])
    btex = n.new('ShaderNodeTexNoise')
    btex.inputs['Scale'].default_value = 1.0 / (0.3 * S)
    btex.inputs['Detail'].default_value = 8.0
    l.new(coord.outputs['Object'], btex.inputs['Vector'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.35
    bump.inputs['Distance'].default_value = 0.002
    l.new(btex.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], b.inputs['Normal'])
    return cavity(mat, 1.2 * S, 0.6)


def water_mat(name, shallow, deep):
    """A lake's water, its colour paler toward the shore (the 'deep' attribute), softly glossy."""
    mat = material(name, deep, 0.2, bump=0.05, bump_scale=1.0 / (1.6 * S))
    n, l = mat.node_tree.nodes, mat.node_tree.links
    b = n['Principled BSDF']
    spec = b.inputs.get('Specular IOR Level')
    if spec is not None:
        spec.default_value = 0.3
    attr = n.new('ShaderNodeAttribute')
    attr.attribute_name = 'deep'
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin(shallow)
    ramp.color_ramp.elements[1].color = lin(deep)
    l.new(attr.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], b.inputs['Base Color'])
    return mat


LEAN = (0.36, -0.22)                       # the steam's drift downwind (to the viewer's right), metres per metre of rise


def steam_volume(name, rise, r0, r1, density, clear):
    """Steam as a soft white volume: wispy by noise, thinning out toward its plume's edges (its axis leaning
    downwind, its width r0 at the vent to r1 at the top, metres) and toward its top (rise, metres)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    n, l = mat.node_tree.nodes, mat.node_tree.links
    n.remove(n['Principled BSDF'])
    vol = n.new('ShaderNodeVolumePrincipled')
    vol.inputs['Color'].default_value = lin('#f2f4f4')
    vol.inputs['Anisotropy'].default_value = 0.25
    vol.inputs['Emission Color'].default_value = lin('#ffffff')
    coord = n.new('ShaderNodeTexCoord')

    def ranged(src, lo, hi, a, b):
        r = n.new('ShaderNodeMapRange')
        r.clamp = True
        r.interpolation_type = 'SMOOTHSTEP'
        l.new(src, r.inputs['Value'])
        r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
        r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = a, b
        return r.outputs['Result']

    def times(a, b):
        m = n.new('ShaderNodeMath')
        m.operation = 'MULTIPLY'
        l.new(a, m.inputs[0])
        if isinstance(b, float):
            m.inputs[1].default_value = b
        else:
            l.new(b, m.inputs[1])
        return m.outputs['Value']

    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0 / (1.6 * S)
    tex.inputs['Detail'].default_value = 4.0
    l.new(coord.outputs['Object'], tex.inputs['Vector'])
    wisp = ranged(tex.outputs['Fac'], 0.3, 0.7, 0.1, 1.0)
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs[0])
    top = times(ranged(sep.outputs['Z'], 0.45 * rise * S, 1.05 * rise * S, 1.0, 0.0), ranged(sep.outputs['Z'], 0.0, clear * S, 0.03, 1.0))
    axis = n.new('ShaderNodeCombineXYZ')
    l.new(times(sep.outputs['Z'], LEAN[0]), axis.inputs['X'])
    l.new(times(sep.outputs['Z'], LEAN[1]), axis.inputs['Y'])
    l.new(sep.outputs['Z'], axis.inputs['Z'])
    off = n.new('ShaderNodeVectorMath')
    off.operation = 'DISTANCE'
    l.new(coord.outputs['Object'], off.inputs[0])
    l.new(axis.outputs['Vector'], off.inputs[1])
    width = ranged(sep.outputs['Z'], 0.0, rise * S, r0 * S, r1 * S)
    ratio = n.new('ShaderNodeMath')
    ratio.operation = 'DIVIDE'
    l.new(off.outputs['Value'], ratio.inputs[0])
    l.new(width, ratio.inputs[1])
    edge = ranged(ratio.outputs['Value'], 0.2, 1.0, 1.0, 0.0)
    dens = times(times(times(wisp, top), edge), density)
    l.new(dens, vol.inputs['Density'])
    l.new(times(dens, 0.45), vol.inputs['Emission Strength'])
    l.new(vol.outputs['Volume'], n['Material Output'].inputs['Volume'])
    return mat


M['tgGround'] = ground_mat()
WATER = [water_mat('tgEmerald', '#8fdcbc', '#17a984'), water_mat('tgTurquoise', '#93ddd4', '#17aab0'),
         water_mat('tgJade', '#addfa6', '#38b07a'), water_mat('tgBlue', '#86b8d2', '#2e70aa')]
M['tgPath'] = material('tgPath', '#9e927a', 0.92, vary='#8f846d', vary_scale=1.0 / (2.0 * S), bump=0.5, bump_scale=1.0 / (0.12 * S))
M['tgTimber'] = material('tgTimber', '#6e5439', 0.8, vary='#5f4730', vary_scale=1.0 / (0.6 * S), bump=0.2, bump_scale=1.0 / (0.1 * S))
M['tgPole'] = material('tgPole', '#7a5e40', 0.75)
M['tgPoleTop'] = material('tgPoleTop', '#e0912c', 0.6)
M['tgDike'] = cavity(material('tgDike', '#4c3e3a', 0.9, vary='#57463f', vary_scale=1.0 / (1.2 * S), bump=0.6, bump_scale=1.0 / (0.4 * S)), 0.8 * S, 0.6)
M['tgLavaRock'] = cavity(material('tgLavaRock', '#514946', 0.92, vary='#5c524c', vary_scale=1.0 / (1.0 * S), bump=0.5, bump_scale=1.0 / (0.2 * S)), 0.6 * S, 0.65)
M['tgLavaRock2'] = cavity(material('tgLavaRock2', '#5f5650', 0.92, vary='#6a6058', vary_scale=1.0 / (1.0 * S), bump=0.5, bump_scale=1.0 / (0.2 * S)), 0.6 * S, 0.65)
M['tgBomb'] = cavity(material('tgBomb', '#7f776e', 0.9, vary='#8c8378', vary_scale=1.0 / (1.0 * S), bump=0.5, bump_scale=1.0 / (0.25 * S)), 0.6 * S, 0.65)
M['tgBombRed'] = cavity(material('tgBombRed', '#83574a', 0.9, vary='#8f6352', vary_scale=1.0 / (1.0 * S), bump=0.5, bump_scale=1.0 / (0.25 * S)), 0.6 * S, 0.65)
M['tgStone'] = material('tgStone', '#a1978a', 0.9, vary='#91887c', vary_scale=1.0 / (1.0 * S), bump=0.4, bump_scale=1.0 / (0.2 * S))
TUSSOCK = [material('tgTussock', '#b9a463', 0.9, vary='#c6b273', vary_scale=1.0 / (0.8 * S), sss=0.03),
           material('tgTussock2', '#a09c5f', 0.9, vary='#aea96b', vary_scale=1.0 / (0.8 * S), sss=0.03),
           material('tgTussock3', '#a98f5a', 0.9, vary='#b69d66', vary_scale=1.0 / (0.8 * S), sss=0.03)]


# ------------------------------------------------------------------ the ground: one piece with the base
TINT = {}


def key(x, y):
    return (round(x * 20000.0), round(y * 20000.0))


def ground_h(x, y):
    z, col = H(x / S, y / S)
    TINT[key(x, y)] = col
    return z * S


ground = ground_tile(ground_h, [M['tgGround']], lambda z, nzz, x, y: 0, rings=170 if QUICK else 320, segs=520 if QUICK else 960)
edge_col = linear(C['edge'])
cols = []
for v in ground.data.vertices:
    x, y = v.co.x, v.co.y
    if math.hypot(x, y) > PLINTH_R - 0.0105:
        cols.extend(edge_col)
    else:
        c = TINT.get(key(x, y))
        if c is None:
            c = H(x / S, y / S)[1]
        cols.extend(linear(c))
att = ground.data.color_attributes.new('col', 'FLOAT_COLOR', 'POINT')
att.data.foreach_set('color', cols)
TINT.clear()
bpy.context.view_layer.update()
BVH = BVHTree.FromObject(ground, bpy.context.evaluated_depsgraph_get())


def ground_at(X, Y):
    hit = BVH.ray_cast(Vector((X * S, Y * S, 5.0)), Vector((0.0, 0.0, -1.0)))
    return (hit[0].z - G) / S if hit[0] is not None else H(X, Y)[0]


def mesh(name, verts, faces, mat, smooth=False, attrs=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons))
    me.materials.append(mat)
    for k, vals in (attrs or {}).items():
        me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', vals)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


# ------------------------------------------------------------------ the lakes: level water in their pits
for i, (cx, cy, rx, ry, turn, depth) in enumerate(LAKES):
    L = LEVEL[i]
    verts, faces, deep = [tuple(PL.p(cx, cy, L))], [], [1.0]
    rings, segs = 9, 120
    for j in range(1, rings + 1):
        f = 1.22 * j / rings
        for k in range(segs):
            ang = TAU * k / segs
            s = f * (1.0 + 0.07 * math.sin(3.0 * ang + i) + 0.04 * math.cos(5.0 * ang + 2 * i))
            u, v = turned(rx * s * math.cos(ang), ry * s * math.sin(ang), turn)
            verts.append(tuple(PL.p(cx + u, cy + v, L)))
            deep.append(1.0 - sst(0.3, 1.0, f))
    for k in range(segs):
        faces.append((0, 1 + k, 1 + (k + 1) % segs))
    for j in range(rings - 1):
        a, b = 1 + j * segs, 1 + (j + 1) * segs
        for k in range(segs):
            m = (k + 1) % segs
            faces.append((a + k, b + k, b + m, a + m))
    mesh(('Emerald Lake', 'Emerald Lake (turquoise)', 'Emerald Lake (jade)', 'Blue Lake')[i], verts, faces, WATER[i], True, {'deep': deep})


# ------------------------------------------------------------------ the dike: the old feeding pipe standing out of Red Crater's back wall
def dike():
    phi = BREACH + math.pi + 0.35
    rr = rc_rim(phi)
    n = 34
    secs = []
    for i in range(n + 1):
        f = i / n
        rho = rr * (0.28 + 0.9 * f)
        a = phi + 0.03 * math.sin(f * 7.0)
        x, y = RC[0] + rho * math.cos(a), RC[1] + rho * math.sin(a)
        secs.append(Vector((x, y, H(x, y)[0])))
    verts, faces, ring = [], [], 12
    for i, c in enumerate(secs):
        t = (secs[min(i + 1, n)] - secs[max(i - 1, 0)]).normalized()
        e = 0.3
        gx = (H(c.x + e, c.y)[0] - H(c.x - e, c.y)[0]) / (2 * e)
        gy = (H(c.x, c.y + e)[0] - H(c.x, c.y - e)[0]) / (2 * e)
        nrm = Vector((-gx, -gy, 1.0)).normalized()
        side = t.cross(nrm).normalized()
        out = side.cross(t).normalized()
        if out.dot(nrm) < 0:
            out = -out
        f = i / n
        width = 1.15 * (1.0 + 0.18 * nz(i * 0.45, 0.0, 1.0, 51.0)) * (0.75 + 0.35 * sst(0.0, 0.25, f))
        stand = 1.05 + 0.35 * nz(i * 0.5, 1.0, 1.0, 52.0) + 0.9 * sst(0.78, 0.95, f) * (1.0 - sst(0.95, 1.0, f))
        for k in range(ring):
            th = TAU * k / ring
            sn, cs = math.sin(th), math.cos(th)
            p = c + side * (width * cs) + out * ((stand if sn > 0 else 1.0) * sn)
            p += Vector((0.0, 0.0, 0.12 * nz(i * 0.7, k * 0.9, 1.0, 53.0)))
            verts.append(tuple(PL.p(p.x, p.y, p.z)))
    for i in range(n):
        for k in range(ring):
            m = (k + 1) % ring
            faces.append((i * ring + k, i * ring + m, (i + 1) * ring + m, (i + 1) * ring + k))
    faces.append(tuple(reversed(range(ring))))
    faces.append(tuple(n * ring + k for k in range(ring)))
    ob = mesh('Red Crater dike', verts, faces, M['tgDike'])
    ob.modifiers.new('rounded', 'SUBSURF').levels = 1
    return ob


dike()


# ------------------------------------------------------------------ rocks: a'a blocks on the lava, bombs round the craters, scoria in heaps
def rock_mesh(name, mat, specs, seed):
    r = random.Random(seed)
    vs, fs = [], []
    for x, y, z, rx, ry, h in specs:
        n = r.choice((5, 6, 7))
        s = len(vs)
        a = r.uniform(0.0, TAU)
        angs = [TAU * k / n + r.uniform(-0.15, 0.15) for k in range(n)]
        f = [r.uniform(0.8, 1.15) for _ in angs]
        for rr, t in ((0.85, -0.35), (1.0, 0.22), (0.8, 0.68), (0.4, 1.0)):
            for k, th in enumerate(angs):
                u, v = turned(rx * rr * f[k] * math.cos(th), ry * rr * f[k] * math.sin(th), a)
                vs.append(tuple(PL.p(x + u, y + v, z + h * (t + r.uniform(-0.07, 0.07)))))
        for j in range(3):
            for k in range(n):
                m = (k + 1) % n
                fs.append((s + j * n + k, s + j * n + m, s + (j + 1) * n + m, s + (j + 1) * n + k))
        fs.append(tuple(s + 3 * n + k for k in range(n)))
        fs.append(tuple(s + k for k in reversed(range(n))))
    if vs:
        return mesh(name, vs, fs, mat)


def lake_near(X, Y, margin):
    return any(lake_d(i, X, Y) < margin for i in range(len(LAKES)))


def free(X, Y, path=2.6, lakes=1.5, edge=4.0):
    return PL.r(X, Y) < REACH - edge and PKD.find((X, Y, 0.0))[2] > path and not lake_near(X, Y, lakes)


aa, aa2, bombs, bombs_red, heaps = [], [], [], [], []
tries = 0
want = 450 if QUICK else 1100
while len(aa) + len(aa2) < want and tries < want * 30:
    tries += 1
    X, Y = rng.uniform(-88.0, 88.0), rng.uniform(-88.0, 50.0)
    la, lp, lc = lava(X, Y)
    if lp < 0.75 or not free(X, Y, 1.8):
        continue
    s = rng.uniform(0.3, 0.85)
    z = ground_at(X, Y)
    (aa if rng.random() < 0.55 else aa2).append((X, Y, z - 0.1, s, s * rng.uniform(0.7, 1.0), s * rng.uniform(0.6, 1.0)))
groups = 0
while groups < 26:
    if groups < 13:
        a = rng.uniform(0.0, TAU)
        rho = RC_RO * rng.uniform(0.55, 1.15)
        X, Y = RC[0] + rho * math.cos(a), RC[1] + rho * math.sin(a)
        dest = bombs_red if rng.random() < 0.6 else bombs
    else:
        a = rng.uniform(-math.pi, 0.3)
        rho = NG_R * rng.uniform(0.86, 1.12)
        X, Y = NG[0] + rho * math.cos(a), NG[1] + rho * math.sin(a)
        dest = bombs
    if not free(X, Y, 3.0, 1.8) or lava(X, Y)[1] > 0.2:
        continue
    groups += 1
    for k in range(rng.randint(3, 7)):
        x, y = X + rng.uniform(-3.5, 3.5), Y + rng.uniform(-3.5, 3.5)
        if not free(x, y, 2.4, 1.6):
            continue
        s = rng.uniform(0.6, 1.9) if k == 0 else rng.uniform(0.35, 1.0)
        dest.append((x, y, ground_at(x, y) - 0.15 * s, s, s * rng.uniform(0.7, 1.0), s * rng.uniform(0.55, 0.9)))
groups = 0
while groups < 34:
    X, Y = rng.uniform(-90.0, 90.0), rng.uniform(-90.0, 90.0)
    z0, cone, rc, lp, lc, scw, dp = land(X, Y)
    if not free(X, Y, 3.0, 1.8) or lp > 0.1 or scw > 0.1 or presence(cone, rc) > 0.3:
        continue
    groups += 1
    for k in range(rng.randint(4, 9)):
        x, y = X + rng.uniform(-2.5, 2.5), Y + rng.uniform(-2.5, 2.5)
        if not free(x, y, 2.4, 1.6):
            continue
        s = rng.uniform(0.28, 0.7)
        heaps.append((x, y, ground_at(x, y) - 0.08, s, s * rng.uniform(0.7, 1.0), s * rng.uniform(0.5, 0.85)))
for pts in FLOWS:                                          # blocks all down the tongues on the cone
    for q in pts[::2]:
        if not q[4]:
            continue
        for k in range(2):
            a = rng.uniform(0.0, TAU)
            d = q[2] * 0.75 * math.sqrt(rng.random())
            x, y = q[0] + d * math.cos(a), q[1] + d * math.sin(a)
            s = rng.uniform(0.35, 0.8)
            (aa if rng.random() < 0.55 else aa2).append((x, y, ground_at(x, y) - 0.12, s, s * rng.uniform(0.7, 1.0), s * rng.uniform(0.6, 1.0)))
OUTCROP = {0: [], 1: [], 2: [], 3: []}
placed, tries = 0, 0
while placed < (90 if QUICK else 200) and tries < 20000:
    tries += 1
    a = rng.uniform(0.0, TAU)
    rho = rng.uniform(NG_RIM + 1.5, NG_R * 0.6)
    X, Y = NG[0] + rho * math.cos(a), NG[1] + rho * math.sin(a)
    cone = ngauruhoe(X, Y)
    if cone[0] < 0.5 * NG_H or lava(X, Y)[1] > 0.1:
        continue
    placed += 1
    z = ground_at(X, Y)
    streak = 0.6 * ring_noise(cone[2], 46, 3.1) + 0.4 * ring_noise(cone[2], 13, 8.2)
    j = int(band_index(X, Y, z, cone[2], streak)) % 4
    s = rng.uniform(0.5, 1.25)
    OUTCROP[j].append((X, Y, z - 0.3 * s, s, s * rng.uniform(0.6, 0.9), s * rng.uniform(0.5, 0.8)))
for j, (name, colour) in enumerate((('ochre', '#a3854f'), ('rust', '#86563f'), ('grey', '#77706a'), ('dark', '#5f5752'))):
    mat = cavity(material(f'tgOutcrop{j}', colour, 0.9, vary=colour, vary_scale=1.0 / (1.0 * S), bump=0.5, bump_scale=1.0 / (0.2 * S)), 0.6 * S, 0.65)
    rock_mesh(f'Outcrops of {name} scoria on the upper cone', mat, OUTCROP[j], 67 + j)
rock_mesh("A'a lava blocks", M['tgLavaRock'], aa, 61)
rock_mesh("A'a lava blocks, weathered", M['tgLavaRock2'], aa2, 62)
rock_mesh('Volcanic bombs', M['tgBomb'], bombs, 63)
rock_mesh('Red scoria bombs', M['tgBombRed'], bombs_red, 64)
rock_mesh('Scoria heaps', M['tgStone'], heaps, 65)


# ------------------------------------------------------------------ the track: worn gravel, timber steps on the climb, marker poles, hikers
def track():
    pts = [q for q in TRACK if math.hypot(q.x, q.y) < REACH - 6.0]
    offs = (-0.8, -0.68, -0.34, 0.0, 0.34, 0.68, 0.8)
    verts, faces = [], []
    zs = []
    for i, q in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        t = (b - a).normalized()
        nrm = Vector((-t.y, t.x))
        wob = 0.07 * math.sin(i * 0.61) + 0.05 * math.sin(i * 1.7)
        zc = ground_at(q.x, q.y)
        zs.append(zc)
        for o in offs:
            oo = o + (wob if o > 0 else -wob) * (1.0 if abs(o) >= 0.68 else 0.5)
            x, y = q.x + nrm.x * oo, q.y + nrm.y * oo
            z = ground_at(x, y) + (0.06 if abs(o) <= 0.7 else -0.16)
            verts.append(tuple(PL.p(x, y, z)))
    w = len(offs)
    for i in range(len(pts) - 1):
        for k in range(w - 1):
            faces.append((i * w + k, i * w + k + 1, (i + 1) * w + k + 1, (i + 1) * w + k))
    mesh('Tongariro Alpine Crossing track', verts, faces, M['tgPath'])
    return pts, zs


PTS, PZ = track()
steps = bmesh.new()
poles = bmesh.new()
tops = bmesh.new()
stones = []
run, last_step, last_pole, side = 0.0, -9.0, -9.0, 1
for i in range(2, len(PTS) - 2):
    q = PTS[i]
    run += (PTS[i] - PTS[i - 1]).length
    grade = abs(PZ[i + 2] - PZ[i - 2]) / max((PTS[i + 2] - PTS[i - 2]).length, 0.01)
    t = (PTS[i + 1] - PTS[i - 1]).normalized()
    nrm = Vector((-t.y, t.x))
    if grade > 0.32 and run - last_step > 1.3:              # timber steps where the track climbs steeply
        last_step = run
        a = math.atan2(nrm.y, nrm.x)
        z = PZ[i]
        m = Matrix.Translation(PL.p(q.x, q.y, z + 0.06)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((1.6 * S, 0.22 * S, 0.18 * S, 1.0))
        bmesh.ops.create_cube(steps, size=1.0, matrix=m)
    if run - last_pole > 8.0 and math.hypot(q.x, q.y) < REACH - 8.0:   # marker poles beside the track
        last_pole = run
        side = -side
        x, y = q.x + nrm.x * 1.3 * side, q.y + nrm.y * 1.3 * side
        z = ground_at(x, y)
        bmesh.ops.create_cone(poles, cap_ends=True, segments=8, radius1=0.13 * S, radius2=0.12 * S, depth=2.3 * S,
                              matrix=Matrix.Translation(PL.p(x, y, z + 1.15 - 0.25)))
        bmesh.ops.create_cone(tops, cap_ends=True, segments=8, radius1=0.14 * S, radius2=0.14 * S, depth=0.5 * S,
                              matrix=Matrix.Translation(PL.p(x, y, z + 2.05 + 0.24)))
    if rng.random() < 0.18 and math.hypot(q.x, q.y) < REACH - 6.0:   # stones kicked to the track's edges
        o = rng.choice((-1.0, 1.0)) * rng.uniform(0.95, 1.3)
        x, y = q.x + nrm.x * o, q.y + nrm.y * o
        if not lake_near(x, y, 1.4):
            s = rng.uniform(0.2, 0.42)
            stones.append((x, y, ground_at(x, y) - 0.05, s, s * 0.8, s * 0.7))
finish('Timber steps', steps, M['tgTimber'], smooth_sides=False)
finish('Marker poles', poles, M['tgPole'], smooth_sides=False)
finish('Marker pole tops', tops, M['tgPoleTop'], smooth_sides=False)
rock_mesh('Track edge stones', M['tgStone'], stones, 66)


# ------------------------------------------------------------------ tussock in grouped clumps toward the edge
def tussock_clumps(spots):
    """Each clump a low dome with a fan of arching blades round it, in three tones."""
    parts = [([], []) for _ in TUSSOCK]
    domes = [[] for _ in TUSSOCK]
    r = random.Random(71)
    for x, y, z, size, tone in spots:
        vs, fs = parts[tone]
        domes[tone].append((PL.p(x, y, z + 0.12 * size), 0.42 * size * S, 0.62))
        nb = 15
        for k in range(nb):
            a = TAU * k / nb + r.uniform(-0.2, 0.2)
            tilt = r.uniform(0.35, 0.95)
            L = size * r.uniform(0.85, 1.25)
            ca, sa = math.cos(a), math.sin(a)
            base = Vector((x + 0.14 * size * ca, y + 0.14 * size * sa, z - 0.05))
            mid = base + Vector((ca * math.sin(tilt * 0.7), sa * math.sin(tilt * 0.7), math.cos(tilt * 0.7))) * (0.55 * L)
            tip = mid + Vector((ca * math.sin(tilt * 1.35), sa * math.sin(tilt * 1.35), math.cos(tilt * 1.35))) * (0.5 * L)
            p = Vector((-sa, ca, 0.0)) * (0.09 * size)
            s0 = len(vs)
            for q in (base - p, base + p, mid + p * 0.7, mid - p * 0.7, tip):
                vs.append(tuple(PL.p(q.x, q.y, q.z)))
            fs.append((s0, s0 + 1, s0 + 2, s0 + 3))
            fs.append((s0 + 3, s0 + 2, s0 + 4))
    for k, mat in enumerate(TUSSOCK):
        if parts[k][0]:
            mesh(f'Tussock blades {k}', parts[k][0], parts[k][1], mat, True)
            blob_cloud(f'Tussock crowns {k}', mat, domes[k], subdivisions=2)


tufts = []


def tuft_group(X, Y, count, tone):
    for k in range(count):
        x, y = X + rng.gauss(0.0, 3.0), Y + rng.gauss(0.0, 3.0)
        rr = math.hypot(x, y)
        size = min(rng.uniform(1.4, 2.0), (REACH - 0.9 - rr) / 1.2)   # blades stay inside the rim
        if size < 0.9 or not free(x, y, 2.4, 1.7, 1.9):
            continue
        z1, cone, rc, lp, lc, scw, dp = land(x, y)
        if lp > 0.05 or scw > 0.05 or presence(cone, rc) > 0.3:
            continue
        tufts.append((x, y, ground_at(x, y), size, tone if rng.random() < 0.75 else rng.randrange(3)))


groups, tries = 0, 0
ngroups = 70 if QUICK else 140
while groups < ngroups and tries < 20000:
    tries += 1
    X, Y = rng.uniform(-100.0, 100.0), rng.uniform(-100.0, 100.0)
    r = math.hypot(X, Y)
    if r > REACH - 4.5:
        continue
    z0, cone, rc, lp, lc, scw, dp = land(X, Y)
    if tussock_mask(X, Y, r) < 0.45 or lp > 0.05 or scw > 0.05 or presence(cone, rc) > 0.2 or not free(X, Y, 3.5, 1.9, 4.5):
        continue
    groups += 1
    tuft_group(X, Y, rng.randint(6, 14 if QUICK else 18), rng.randrange(3))
groups, tries = 0, 0
while groups < (34 if QUICK else 70) and tries < 20000:          # and out to the edge all round
    tries += 1
    a, r = rng.uniform(0.0, TAU), rng.uniform(REACH - 7.0, REACH - 3.5)
    X, Y = r * math.cos(a), r * math.sin(a)
    z0, cone, rc, lp, lc, scw, dp = land(X, Y)
    if lp > 0.05 or scw > 0.05 or presence(cone, rc) > 0.2 or not free(X, Y, 3.5, 1.9, 3.0):
        continue
    groups += 1
    tuft_group(X, Y, rng.randint(5, 10 if QUICK else 14), rng.randrange(3))
tussock_clumps(tufts)


# ------------------------------------------------------------------ steam from the vents
def plume(name, x, y, n, rise, r0, r1, seed, density=60.0, clear=1.5):
    """A plume of steam from a vent: one metaball, so its puffs merge into one soft shape, drifting downwind."""
    r = random.Random(seed)
    mb = bpy.data.metaballs.new(name)
    mb.resolution = 0.01
    mb.render_resolution = 0.0035
    mb.threshold = 0.6
    ob = bpy.data.objects.new(name, mb)
    ob.location = PL.p(x, y, ground_at(x, y))
    bpy.context.scene.collection.objects.link(ob)
    for k in range(n):
        f = k / (n - 1)
        h = rise * f
        rad = r0 + (r1 - r0) * f
        e = mb.elements.new()
        e.co = ((LEAN[0] * h + r.uniform(-0.25, 0.25) * rad) * S, (LEAN[1] * h + r.uniform(-0.25, 0.25) * rad) * S, (0.3 * rad + h) * S)
        e.radius = 2.4 * rad * S
    mb.materials.append(steam_volume(name, rise, r0, r1, density, clear))
    ob.visible_shadow = False
    return ob


for k, (phi_off, frac, n, rise, r0, r1, seed, clear) in enumerate(((math.pi - 0.9, 0.45, 22, 24.0, 0.6, 4.4, 81, 13.0),
                                                                  (math.pi + 1.5, 0.78, 18, 18.0, 0.5, 3.6, 82, 8.0),
                                                                  (1.1, 1.45, 11, 10.0, 0.5, 2.2, 83, 1.5))):
    a = BREACH + phi_off
    rho = rc_rim(a) * frac
    plume(f'Steam from Red Crater {k + 1}', RC[0] + rho * math.cos(a), RC[1] + rho * math.sin(a), n, rise, r0, r1, seed, clear=clear)
for k, ((x, y), seed) in enumerate((((28.0, 4.0), 84), ((52.0, 4.0), 85))):
    plume(f'Steam from a vent {k + 1}', x, y, 10, 7.0, 0.5, 2.0, seed, density=40.0)



# ------------------------------------------------------------------ hikers on the crossing
K = Kit(PL)
spots = []
r_ = random.Random(91)
total = len(PTS)
for f in (0.08, 0.095, 0.2, 0.33, 0.345, 0.36, 0.46, 0.52, 0.535, 0.6, 0.615, 0.68, 0.74, 0.755, 0.86, 0.92):
    i = int(f * (total - 1))
    q = PTS[i]
    t = (PTS[min(i + 1, total - 1)] - PTS[max(i - 1, 0)]).normalized()
    o = r_.uniform(-0.45, 0.45)
    x, y = q.x - t.y * o, q.y + t.x * o
    spots.append((x, y, ground_at(x, y) + 0.07))
K.people(spots, PL.people_scale(1.5), seed=4113)


for i in range(len(LAKES)):
    print('LAKE', i, 'level', round(LEVEL[i], 2), 'track nearest d', round(min(lake_d(i, q.x, q.y) for q in TRACK), 2))
render('tongariro')
