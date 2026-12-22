# Beaufort Castle (Qalaat al-Shaqif), Lebanon, in the high-quality look (hq.py, parts.py), laid out in
# metres: the Crusader castle of Belfort on its sheer limestone cliff above the Litani, the cliff drawn far
# lower than it is. Along the cliff's edge the curtain wall of pale ashlar on its sloping talus, its top
# ragged where it has fallen, arrow slits in it, three square towers and the round tower at the south
# tip; the Gothic hall behind its tall pointed windows, open to the sky, its transverse arches still
# standing; the great square keep with its slits, string course and broken parapet; the wall between the
# upper and lower wards, the barrel vaults along the back wall, rooms' footings, the well; the two square
# towers on the back wall. At the north end the rock-cut moat with the castle's talus rising out of it, the
# gate tower and the stone bridge across on its pointed arch. Below the cliff the scree and boulders, the
# river with bushes along it, the meadow, a path, plane trees, cypresses and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P beaufort-castle.py -- beaufort-castle-1024.png 1024 beaufort-castle.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1139)
PL = Plan(0.036, origin=(-2.0, 3.0))
S = PL.S
M['bfAshlar'] = cavity(ashlar('bfAshlar', '#d6c9ac', '#efe9dd', '#d0c3a6', 2.6, 1.05, S), 0.03, 0.45)
M['bfTrim'] = cavity(material('bfTrim', '#e6dcc4', 0.8, vary='#d9ceb4', vary_scale=14, bump=0.2, bump_scale=200), 0.02, 0.4)
M['bfRock'] = cavity(layered('bfRock', ['#a29884', '#968c79', '#aba18d', '#8e8472'], scale=0.314 / (5.0 * S), distortion=1.2, rough=0.92,
                             bump=0.6, bump_scale=90, detail=1.5), 0.05, 0.45)
M['bfBoulder'] = cavity(material('bfBoulder', '#958b78', 0.92, vary='#a49a86', vary_scale=20, bump=0.8, bump_scale=160), 0.03, 0.5)
M['bfTop'] = material('bfTop', '#aaa76a', 0.95, vary='#979459', vary_scale=9, bump=0.5, bump_scale=300)
M['bfScree'] = material('bfScree', '#b4ab97', 0.95, vary='#a39a86', vary_scale=12, bump=0.7, bump_scale=420)
M['bfMeadow'] = material('bfMeadow', '#8fae55', 0.9, vary='#7b9a48', vary_scale=8, bump=0.4, bump_scale=300)
M['bfPath'] = material('bfPath', '#d2c4a4', 0.95, vary='#c4b696', vary_scale=12, bump=0.5, bump_scale=500)
M['bfWater'] = material('bfWater', '#4b8794', 0.06, vary='#56939f', vary_scale=4, bump=0.05, bump_scale=40)
Z0 = 0.05
P = 11.0                                     # the rock's top, where the castle stands
CLIFF = 1.6                                  # the cliff's width, from its top to its foot
TAL = 5.5                                    # the scree's reach beyond the cliff's top
TOP = [(-33.5, -7.7), (-30.0, -7.6), (-18.0, -8.6), (-4.0, -8.1), (10.0, -7.1), (22.0, -5.6), (31.0, -2.6), (33.0, 2.0), (28.5, 8.0),
       (16.5, 13.0), (-33.5, 13.0)]
EDGES = list(zip(TOP, TOP[1:] + TOP[:1]))    # the first seven are the cliff; the rest slope gently away at the back
MX0, MX1, MZ = -31.5, -25.5, 5.0             # the moat: its sides and its floor
PATHS = [((-31.5, 4.5), (-40.0, 10.0), 1.0), ((-42.0, -27.5), (44.0, -25.0), 1.0)]


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def inside(px, py, poly):
    c = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
            c = not c
    return c


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def cliff_h(sd):
    if sd <= 0.0:
        return P + 0.1 * min(-sd, 2.0)
    if sd < CLIFF:
        return P - 0.7 * P * (sd / CLIFF) ** 0.85
    if sd < TAL:
        return 0.3 * P * (1.0 - ease((sd - CLIFF) / (TAL - CLIFF)) ** 0.8)
    return 0.0


def gentle_h(sd):
    return P + 0.1 * min(-sd, 2.0) if sd <= 0.0 else P * (1.0 - ease(sd / 10.0))


def cliff_sd(px, py):
    """Distance outside the cliff's top (negative inside), its edge made ragged and ribbed."""
    d = min(seg_dist(px, py, *a, *b) for a, b in EDGES[:7])
    return ((-d if inside(px, py, TOP) else d) + 0.5 * math.sin(0.35 * px + 1.3) * math.sin(0.5 * py) + 0.3 * math.sin(0.9 * px + 0.4 * py)
            + 0.25 * abs(math.sin(1.6 * px + 0.9 * py)) * math.sin(0.7 * px - 1.1 * py))


def gh(px, py):
    """The ground's height in metres: the rock's top, the cliff, the scree, the river and the meadow below;
    the gentle slope away behind; the moat cut across the north end, the rock beyond it lower than the
    castle's; brought down to nothing at the rim."""
    sc = cliff_sd(px, py)
    dg = min(seg_dist(px, py, *a, *b) for a, b in EDGES[7:])
    sg = -dg if inside(px, py, TOP) else dg
    w = ease((dg - abs(sc)) / 4.0 + 0.5)
    g = w * cliff_h(sc) + (1.0 - w) * gentle_h(sg)
    if px < MX0 + 0.7:
        g *= (P - 4.0) / P
    if g < 0.3:
        dv = abs(py + 19.5 - 0.9 * math.sin(0.11 * px + 0.5))
        g += 0.12 * math.sin(px * 0.23) * math.sin(py * 0.19) - 0.45 * (1.0 - ease((dv - 2.2) / 1.2))
    if MX0 < px < MX1 and g > MZ:
        g -= (g - MZ) * ease(min(px - MX0, MX1 - px) / 0.7)
    return g * ease((PL.reach - 0.6 - PL.r(px, py)) / 5.0)


def height(x, y):
    return (Z0 + gh(x / S + PL.ox, y / S + PL.oy)) * S


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    zm = z / S - Z0
    if zm < -0.12:
        return 5
    if any(seg_dist(mx, my, *a, *b) < w for a, b, w in PATHS) and nz > 0.8:
        return 4
    if nz < 0.42 or (nz < 0.6 and my < -4.0):
        return 2
    if zm > P - 0.6 or (MX0 < mx < MX1 and zm < MZ + 0.6):
        return 1
    if zm > 0.35:
        return 3 if my < -4.0 else 1
    return 0


land = ground_tile(height, [M['bfMeadow'], M['bfTop'], M['bfRock'], M['bfScree'], M['bfPath'], M['bfWater']], pick, rings=340, segs=1000)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def floor_under(cx, cy, r):
    """The lowest ground under a footing of radius r, so nothing built on the cliff's edge hangs in the air."""
    return min([gh(cx, cy)] + [gh(cx + r * math.cos(2 * math.pi * k / 12), cy + r * math.sin(2 * math.pi * k / 12)) for k in range(12)]) - 0.6


def rect_floor(x0, y0, x1, y1):
    return min(gh(x0 + (x1 - x0) * i / 4, y0 + (y1 - y0) * j / 4) for i in range(5) for j in range(5)) - 0.6


def ragged(pts, thick, lo, hi, seed, skip=None, breach=0.12, slits=False, base=None):
    """A wall along a line of points (anticlockwise round a building, so its outer face is on the left of
    the way): its top ragged, standing between lo and hi above the ground (or above `base`) as a slow wave
    runs along it, sloping down into the breaches where the wave falls below `breach` and the wall is gone;
    with slits, arrow slits in its outer face where it stands high enough."""
    r_ = random.Random(seed)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        dx, dy = (bx - ax) / L, (by - ay) / L
        e = thick / 2
        n = max(2, int((L + 2 * e) / 0.6))
        run, cut_before = [], False
        for i in range(n + 1):
            u = -e + (L + 2 * e) * i / n
            x, y = ax + dx * u, ay + dy * u
            wave = min(1.0, max(0.0, 0.5 + 0.35 * math.sin(x * 0.31 + y * 0.23 + seed) + 0.2 * math.sin(x * 0.9 - y * 0.7 + 2 * seed)))
            gone = wave < breach or (skip is not None and skip(x, y))
            if not gone:
                if not run:
                    cut_before = i > 0
                run.append((u, x, y, lo + (hi - lo) * wave))
            if run and (gone or i == n):
                k = len(run)
                if k > 1:
                    grounds = [gh(x_, y_) if base is None else base for _, x_, y_, _ in run]
                    tops = []
                    for j, (u_, x_, y_, h_) in enumerate(run):
                        fall = min(j if cut_before else 99, k - 1 - j if gone else 99)
                        tops.append((u_, grounds[j] + h_ * min(1.0, 0.45 + 0.28 * fall) + r_.uniform(-0.2, 0.2)))
                    floor = min(floor_under(x_, y_, thick * 0.7) for _, x_, y_, _ in run) if base is None else base - 0.6
                    K.relief('wall', ax, ay, dy, -dx, -thick / 2, thick / 2, [(run[0][0], floor), (run[-1][0], floor)] + tops[::-1])
                    for j in range(2, k - 2, 6 if slits else k):
                        _, x_, y_, _ = run[j]
                        if tops[j][1] > grounds[j] + 3.0:
                            K.opening('shade', x_ + dy * e, y_ - dx * e, grounds[j] + 1.4, 0.3, 1.1, dy, -dx, 'rect', 0.25)
                run = []


def talus(pts, out, top, drop):
    """The sloping talus at a wall's foot, along a line of points like ragged's: from `out` metres out at the
    ground's lowest point beside it (but no more than `drop` below `top`) up to the wall's face at `top`."""
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        dx, dy = (bx - ax) / L, (by - ay) / L
        low = min(gh(ax + dx * L * i / 6 + dy * d, ay + dy * L * i / 6 - dx * d) for i in range(7) for d in (0.0, out * 0.5, out)) - 0.4
        low = max(low, top - drop)
        K.side_prism('wall', (ax + bx) / 2, (ay + by) / 2, dy, -dx, L + 0.3, [(0.0, low), (out, low), (0.0, top)])


def square_tower(x0, y0, x1, y1, h, seed, face=-1, talus_out=0.0):
    """A square tower from the rock up to h above the castle's top, its parapet broken; slits in rows in its
    face to the y = y0 side (face -1) or the y = y1 side (face 1); with talus_out, a talus on that face."""
    fl = rect_floor(x0 - 0.5, y0 - 0.5, x1 + 0.5, y1 + 0.5)
    K.box('wall', x0, y0, x1, y1, fl, P + h - 1.0)
    K.band('trim', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], P + h - 1.4, P + h - 1.0, 0.18)
    ragged([(x0 + 0.45, y0 + 0.45), (x1 - 0.45, y0 + 0.45), (x1 - 0.45, y1 - 0.45), (x0 + 0.45, y1 - 0.45), (x0 + 0.45, y0 + 0.45)], 0.9, 0.7, 2.2,
           seed, breach=0.18, base=P + h - 1.0)
    yf = y0 if face < 0 else y1
    for z in (P + 1.8, P + 5.0):
        for x in (x0 + (x1 - x0) * 0.3, x0 + (x1 - x0) * 0.7):
            K.opening('shade', x, yf, z, 0.3, 1.2, 0.0, float(face), 'rect', 0.25)
    if talus_out:
        K.side_prism('wall', (x0 + x1) / 2, yf, 0.0, float(face), x1 - x0, [(0.0, fl), (talus_out, fl), (0.0, P + 1.0)])


def round_tower(cx, cy, r, h, seed):
    """A round tower from the rock up, standing h above the castle's top, its top fallen: the ring highest on
    one side, broken down to a stub on the other."""
    r_ = random.Random(seed)
    foot = floor_under(cx, cy, r * 0.9)
    cylinder(f'tower{seed}', M['bfAshlar'], r * S, (P + h - 1.2 - foot) * S, PL.p(cx, cy, foot), segs=36)
    a_hi = r_.uniform(0, 2 * math.pi)
    for k in range(24):
        a0 = 2 * math.pi * k / 24
        c = math.cos(a0 + math.pi / 24 - a_hi)
        top = P + h + 1.2 * c + r_.uniform(-0.25, 0.25) if c > -0.7 else P + h - 0.8 + r_.uniform(0.0, 0.3)
        K.solid('wall', [(cx + rr * math.cos(a0 + da), cy + rr * math.sin(a0 + da)) for rr, da in
                         ((r, 0.0), (r, math.pi / 12 + 0.004), (r - 0.8, math.pi / 12 + 0.004), (r - 0.8, 0.0))], P + h - 1.3, top)
    for a in (-0.5 * math.pi - 0.6, -0.5 * math.pi + 0.4, 0.3):
        K.opening('shade', cx + r * math.cos(a), cy + r * math.sin(a), P + 2.0, 0.3, 1.2, math.cos(a), math.sin(a), 'rect', 0.25)


def pointed(c, z0, a, R, n=8):
    """A pointed arch's curve as (u, z) points, from its left foot over its point to its right foot: two
    arcs of radius R meeting over the middle of a span 2a wide."""
    cl = c - a + R
    tm = math.acos((a - R) / R)
    left = [(cl + R * math.cos(math.pi + (tm - math.pi) * i / n), z0 + R * math.sin(math.pi + (tm - math.pi) * i / n)) for i in range(n + 1)]
    return left + [(2 * c - u, z) for u, z in reversed(left[:-1])]


# ------------------------------------------------------------------ the curtain wall round the top, the Gothic hall's front, its talus
RINGW = [(-25.0, -5.6), (-18.0, -6.4), (-13.0, -6.2), (-4.0, -5.9), (10.0, -4.9), (22.0, -3.4), (29.0, -0.8), (31.0, 1.8), (27.0, 7.0),
         (15.8, 11.8), (-25.0, 11.8), (-25.0, -5.6)]
GT = (-27.0, 2.0, -22.0, 7.0)                                            # the gate tower over the moat
ragged(RINGW[:3], 2.0, 6.6, 7.8, 5, breach=0.0)
ragged(RINGW[2:], 2.0, 3.6, 6.6, 7, breach=0.08, slits=True, skip=lambda x, y: GT[0] - 0.3 < x < GT[2] and GT[1] - 0.3 < y < GT[3] + 0.3)
talus([(x, y - 1.0) for x, y in RINGW[:7]], 0.9, P + 1.0, 6.0)
talus([(-26.0, 11.8), (-26.0, GT[3])], 2.0, P + 0.8, 9.0)
talus([(-26.0, GT[1]), (-26.0, -5.6)], 2.0, P + 0.8, 9.0)


def front_y(x):
    """The curtain's line along the cliff at x."""
    for (ax, ay), (bx, by) in zip(RINGW[:6], RINGW[1:7]):
        if ax <= x <= bx:
            return ay + (by - ay) * (x - ax) / (bx - ax)
    return RINGW[0][1]


for x in (-22.2, -19.0, -15.8):                                         # the hall's tall pointed windows, framed
    yf = front_y(x) - 1.0
    K.opening('shade', x, yf, P + 2.0, 1.3, 3.2, 0.0, -1.0, 'pointed', 0.35)
    K.relief('trim', x, yf, 0.0, -1.0, -0.1, 0.12, [(u, P + 2.0 + v) for u, v in Kit.arch_band(1.9, 3.55, 1.3, 3.2, 'pointed')])
    K.box('trim', x - 1.0, yf - 0.12, x + 1.0, yf + 0.1, P + 1.75, P + 2.0)

# ------------------------------------------------------------------ the hall: its back wall, its transverse arches
ragged([(-14.0, 0.3), (-24.5, 0.3)], 1.2, 5.8, 7.0, 13, breach=0.0)
for x in (-21.5, -18.2, -14.9):
    K.prism_x('trim', x - 0.35, x + 0.35, pointed(-2.65, P + 3.2, 2.95, 3.45) + pointed(-2.65, P + 3.2, 2.35, 2.85)[::-1])

# ------------------------------------------------------------------ the towers: three square on the cliff, the round one at the tip, two on the back wall
square_tower(-9.0, -9.6, -3.0, -4.5, 10.0, 21, talus_out=1.6)
square_tower(6.0, -8.6, 12.0, -3.5, 9.0, 22, talus_out=1.6)
square_tower(17.5, -7.2, 22.5, -2.2, 8.0, 23, talus_out=1.6)
round_tower(29.6, 0.0, 3.2, 7.5, 24)
square_tower(-6.0, 11.0, -1.0, 14.6, 9.0, 25, face=1)
square_tower(8.0, 10.6, 13.0, 14.0, 7.5, 26, face=1)

# ------------------------------------------------------------------ the keep
KX0, KY0, KX1, KY1 = -21.5, 1.0, -10.5, 11.0
K.box('wall', KX0, KY0, KX1, KY1, P - 0.6, P + 14.0)
for x, y, nx, ny, w in ((-16.0, KY0, 0.0, -1.0, KX1 - KX0), (KX0, 6.0, -1.0, 0.0, KY1 - KY0)):
    K.side_prism('wall', x, y, nx, ny, w + 0.02, [(0.0, P - 0.6), (1.3, P - 0.6), (0.0, P + 2.6)])
K.band('trim', [(KX0, KY0), (KX1, KY0), (KX1, KY1), (KX0, KY1)], P + 8.6, P + 9.0, 0.2)
K.band('trim', [(KX0, KY0), (KX1, KY0), (KX1, KY1), (KX0, KY1)], P + 13.6, P + 14.0, 0.25)
ragged([(KX0 + 0.5, KY0 + 0.5), (KX1 - 0.5, KY0 + 0.5), (KX1 - 0.5, KY1 - 0.5), (KX0 + 0.5, KY1 - 0.5), (KX0 + 0.5, KY0 + 0.5)], 1.0, 0.9, 2.6, 27,
       breach=0.15, base=P + 14.0)
for z in (P + 5.0, P + 10.2):
    for x in (-19.0, -16.0, -13.0):
        K.opening('shade', x, KY0, z, 0.32, 1.4, 0.0, -1.0, 'rect', 0.3)
    for y in (3.5, 8.5):
        K.opening('shade', KX0, y, z, 0.32, 1.4, -1.0, 0.0, 'rect', 0.3)
K.opening('shade', -16.0, KY0, P + 11.4, 1.0, 1.9, 0.0, -1.0, 'pointed', 0.3)
K.relief('trim', -16.0, KY0, 0.0, -1.0, -0.1, 0.12, [(u, P + 11.4 + v) for u, v in Kit.arch_band(1.5, 2.2, 1.0, 1.9, 'pointed')])

# ------------------------------------------------------------------ the wards: the cross wall, the vaults, the footings, the well
ragged([(0.0, -5.0), (0.0, 11.0)], 1.6, 3.0, 6.0, 31, breach=0.1, skip=lambda x, y: 2.0 < y < 4.6)
for x in (6.0, 10.0, 14.0, 18.0):
    K.box('wall', x - 0.45, 6.2, x + 0.45, 11.2, P - 0.5, P + 3.0)
for (xa, xb), (y0, y1) in (((6.0, 10.0), (7.2, 11.2)), ((10.0, 14.0), (9.6, 11.2)), ((14.0, 18.0), (7.6, 11.2))):
    c, a = (xa + xb) / 2, (xb - xa) / 2 - 0.45
    K.prism_y('wall', y0, y1, [(c + (a + 0.6) * math.cos(math.pi * k / 12), P + 2.95 + (a + 0.6) * math.sin(math.pi * k / 12)) for k in range(13)] +
              [(c + a * math.cos(math.pi * k / 12), P + 2.95 + a * math.sin(math.pi * k / 12)) for k in range(12, -1, -1)])
for k, (x0, y0, x1, y1) in enumerate(((3.0, -4.0, 8.0, 1.0), (12.0, -3.0, 17.0, 1.5), (22.8, -1.6, 26.0, 3.4), (-8.5, -4.4, -2.0, -1.6))):
    ragged([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], 0.8, 0.5, 1.8, 40 + k, breach=0.2)
wx, wy = PL.xy(-6.0, 4.0)
annulus('wellHead', M['bfTrim'], 0.9 * S, 0.55 * S, PL.p(0, 0, P - 0.2).z, PL.p(0, 0, P + 0.7).z, segs=24, center=(wx, wy))
cylinder('wellWater', M['bfWater'], 0.56 * S, 0.3 * S, PL.p(-6.0, 4.0, P - 0.2), segs=24)

# ------------------------------------------------------------------ the gate tower over the moat, the bridge
square_tower(GT[0], GT[1], GT[2], GT[3], 9.0, 50)
fl = rect_floor(GT[0] - 0.5, GT[1], GT[0], GT[3])
K.side_prism('wall', GT[0], (GT[1] + GT[3]) / 2, -1.0, 0.0, GT[3] - GT[1], [(0.0, fl), (1.4, fl), (0.0, P - 1.0)])
K.opening('shade', GT[0], 4.5, P + 0.05, 1.9, 3.2, -1.0, 0.0, 'pointed', 0.35)
K.relief('trim', GT[0], 4.5, -1.0, 0.0, -0.1, 0.15, [(u, P + 0.05 + v) for u, v in Kit.arch_band(2.7, 3.7, 1.9, 3.2, 'pointed')])
for y in (3.5, 5.5):
    K.opening('shade', GT[0], y, P + 5.2, 0.3, 1.2, -1.0, 0.0, 'rect', 0.25)
BY0, BY1, BL = 3.3, 5.7, GT[0] - MX0                                   # the bridge, seen side-on from the gate's face: over the moat
gcs, gfar = gh(MX0 - 0.5, 4.5), gh(GT[0] - BL - 4.0, 4.5)              # on its arch, then down a ramp onto the lower rock beyond
DECK = [(BL + 4.0, gfar + 0.1), (BL, P - 1.5), (0.0, P)]
K.side_prism('wall', GT[0], (BY0 + BY1) / 2, -1.0, 0.0, BY1 - BY0,
             [(0.0, MZ - 0.4), (BL + 0.3, MZ - 0.4), (BL + 0.3, gcs - 0.6), (BL + 4.0, gfar - 0.6)] + DECK)
for y, ny in ((BY0, -1.0), (BY1, 1.0)):
    K.opening('shade', GT[0] - BL / 2, y, MZ, 2.2, 3.6, 0.0, ny, 'pointed', 0.3)
    K.relief('trim', GT[0] - BL / 2, y, 0.0, ny, -0.1, 0.12, [(u, MZ + v) for u, v in Kit.arch_band(3.0, 4.1, 2.2, 3.6, 'pointed')])
    K.side_prism('trim', GT[0], y - 0.2 * ny, -1.0, 0.0, 0.4, DECK + [(d, z + 1.0) for d, z in reversed(DECK)])


# ------------------------------------------------------------------ boulders in the scree, bushes by the river, plane trees, cypresses, people
def plane_tree(name, x, y, h, spread, seed):
    r = random.Random(seed)
    g = gh(x, y)
    fork = PL.p(x, y, Z0 + g + h * 0.42)
    tube(name + 'Trunk', M['trunk'], [PL.p(x, y, Z0 + g - 0.3).to_tuple(), fork.to_tuple()], 0.32 * S)
    crowns = [bmesh.new(), bmesh.new()]
    for j in range(4):
        a = 2 * math.pi * j / 4 + r.uniform(-0.4, 0.4)
        ex, ey, ez = x + math.cos(a) * spread * 0.5, y + math.sin(a) * spread * 0.5, Z0 + g + h * r.uniform(0.62, 0.72)
        tube(f'{name}Branch{j}', M['trunk'], [fork.to_tuple(), PL.p(ex, ey, ez - 0.4).to_tuple()], 0.13 * S)
        for i in range(3):
            q = PL.p(ex + r.uniform(-0.6, 0.6), ey + r.uniform(-0.6, 0.6), ez + r.uniform(-0.3, 0.8))
            bmesh.ops.create_icosphere(crowns[(i + j) % 2], subdivisions=2, radius=spread * r.uniform(0.32, 0.4) * S, matrix=Matrix.Translation(q))
    for i in range(3):
        q = PL.p(x + r.uniform(-0.7, 0.7), y + r.uniform(-0.7, 0.7), Z0 + g + h * r.uniform(0.82, 0.9))
        bmesh.ops.create_icosphere(crowns[i % 2], subdivisions=2, radius=spread * 0.42 * S, matrix=Matrix.Translation(q))
    finish(name + 'Leaf', crowns[0], M['leaf'], smooth_all=True)
    finish(name + 'LeafDark', crowns[1], M['leafDark'], smooth_all=True)


placed = 0
while placed < 30:
    x, y = rng.uniform(-36.0, 34.0), rng.uniform(-16.0, 4.0)
    sd = cliff_sd(x, y)
    if CLIFF + 0.6 < sd < TAL - 0.3 and not MX0 - 1.0 < x < MX1 + 1.0 and PL.r(x, y) < PL.reach - 2.0:
        r = rng.uniform(0.35, 0.95)
        K.blob('rock', x, y, Z0 + gh(x, y) + r * 0.25, r, 0.85)
        placed += 1
for x in (-30.0, -21.0, -12.5, -3.0, 7.5, 17.0, 26.0):
    y = -19.5 + 0.9 * math.sin(0.11 * x + 0.5) + 3.0 + rng.uniform(0.0, 0.6)
    K.blob('bush', x, y, Z0 + gh(x, y) + 0.3, rng.uniform(0.8, 1.1), 0.75)
for k, (x, y, h, sp) in enumerate(((-20.0, -25.0, 7.0, 3.0), (-9.0, -28.5, 6.5, 2.8), (15.0, -28.0, 7.0, 3.0))):
    plane_tree(f'plane{k}', x, y, h, sp, 1139 + k)
for k, (x, y, h) in enumerate(((24.0, -24.0, 9.0), (27.0, -21.0, 10.0), (-22.0, -23.0, 8.5), (-36.0, 0.5, 9.0))):
    p = PL.p(x, y, Z0 + gh(x, y) - 0.2)
    cypress(f'cypress{k}', p.x, p.y, h * S, 0.75 * S, z=p.z)
SPOTS = [(-29.0, 4.6), (-33.5, 6.0), (-6.0, 2.2), (12.0, -1.0), (22.0, 0.2), (-4.0, -3.5), (2.0, -26.5), (-15.0, -26.0), (9.0, -25.5)]
K.people([(x, y, Z0 + (P - 0.75 if MX0 - 0.5 < x < MX1 else gh(x, y))) for x, y in SPOTS], PL.people_scale() * 0.95, seed=1139)
K.build({'wall': M['bfAshlar'], 'trim': M['bfTrim'], 'shade': M['shadow'], 'rock': M['bfBoulder'], 'bush': M['leafDark']})

# turned so the cliff and its curtain face the camera, the moat and the gate seen at the left
R = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('beaufort-castle')
