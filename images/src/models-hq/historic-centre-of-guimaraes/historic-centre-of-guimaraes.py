# The Historic Centre of Guimaraes (Portugal), shown by its castle, the cradle of Portugal, built to the
# HQ standard (hq.py, parts.py, scenery.py), laid out in metres in a frame turned so the camera looks at
# the gate from the corner (a across, b back from the gate side). The granite castle on its grassy hill:
# the shield-shaped curtain wall with its walk and merlons, square towers at its corners, the gate between
# two towers, the tall keep alone in the middle with its corner turrets; below it the little Romanesque
# church of Sao Miguel with its tile roof and bell gable; the cobbled path climbing to the gate, oak
# groups on the slopes, drifts in the grass, visitors.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts
import bmesh
from mathutils import Vector, noise as mnoise

setup(base=False)
rng = random.Random(3811)
PL = Plan(1.494 / 44.0)
S = PL.S
K = Kit(PL)

TH = math.radians(13.0)                                               # corner-on: the gate side and the west side
CT, SN = math.cos(TH), math.sin(TH)
OA, OB = 0.0, 4.0                                                     # the castle set back, the church and path before it


def P2(a, b):
    a, b = a + OA, b + OB
    return (a * CT - b * SN, a * SN + b * CT)


def N2(na, nb):
    return (na * CT - nb * SN, na * SN + nb * CT)


def plan(x, y):
    return x * CT + y * SN - OA, -x * SN + y * CT - OB


def rect(a0, a1, b0, b1):
    return [P2(a0, b0), P2(a1, b0), P2(a1, b1), P2(a0, b1)]


def merlons(pts, z, closed=True, w=0.9, gap=0.75, h=1.1, d=0.55, inset=0.3, role='stone'):
    """Merlons along a wall top, set in from its outer face (the outline runs anticlockwise; a negative
    inset sets them out to the right)."""
    segs = list(zip(pts, pts[1:])) + ([(pts[-1], pts[0])] if closed else [])
    for (a0, b0), (a1, b1) in segs:
        L = math.hypot(a1 - a0, b1 - b0)
        ua, ub = (a1 - a0) / L, (b1 - b0) / L
        n = max(1, int(L / (w + gap)))
        for k in range(n):
            s = (k + 0.5) * L / n
            ca, cb = a0 + ua * s - ub * inset, b0 + ub * s + ua * inset
            K.turned_box(role, *P2(ca, cb), w, d, z, z + h, math.atan2(ub, ua) + TH)


# ------------------------------------------------------------------ materials
M['guGranite'] = masonry('guGranite', '#9d988e', '#938e85', scale=1.0 / (0.32 * S), vary='#99948a')
M['guTile'] = material('guTile', '#b4613f', 0.85, vary='#a25638', vary_scale=1.0 / (1.2 * S), bump=0.4, bump_scale=1.0 / (0.12 * S))
M['guSetts'] = masonry('guSetts', '#a39d92', '#857f75', scale=1.0 / (0.25 * S), vary='#968f84')
M['guDoor'] = boarded(material('guDoor', '#5a3b22', 0.75), 0.3 * S, strength=0.3, gap=0.3)
M['guDark'] = material('guDark', '#2b2826', 0.95)
M['guIron'] = material('guIron', '#2f3133', 0.5, metallic=0.6)

# ------------------------------------------------------------------ the hill: a broad grassy top the castle stands on, falling to the rim; a level pad for the church
Z0 = 4.0                                                              # the hilltop
CHA, CHB = 14.0, -33.0                                                # the church's middle


def natural(a, b):
    r = math.hypot(a, b)
    return Z0 * (1.0 - sst(29.0, 46.0, r)) + 0.35 * mnoise.noise(Vector((a * 0.12, b * 0.12, 2.3))) * sst(28.0, 32.0, r)


CZ = natural(CHA, CHB)


def H(a, b, tr):
    h = natural(a, b)
    d = max(abs(a - CHA) - 5.5, abs(b - CHB) - 9.0)
    if d < 4.0:
        h = CZ + (h - CZ) * sst(0.0, 4.0, d)
    return h * (1.0 - sst(38.0, 43.5, tr))


land = Land(base=lambda x, y: H(*plan(x / S, y / S), math.hypot(x, y) / S) * S, grass=('#4f7f34', '#5a8a3a'), earth='#4f7f34', cut='#4b7832')
land.build()


def gz(a, b):
    """The ground's height (metres) at a spot."""
    return land.z(*PL.xy(*P2(a, b))) / S


# the cobbled path climbing to the gate, laid on the ground
PATH = [(-19.5, -40.5), (-16.5, -35.5), (-12.0, -29.0), (-8.6, -22.5)]


def path_d(a, b):
    best = 1e9
    for (a0, b0), (a1, b1) in zip(PATH, PATH[1:]):
        da, db = a1 - a0, b1 - b0
        t = max(0.0, min(1.0, ((a - a0) * da + (b - b0) * db) / (da * da + db * db)))
        best = min(best, math.hypot(a - a0 - t * da, b - b0 - t * db))
    return best


bm = bmesh.new()
prev = None
pts = []
for (a0, b0), (a1, b1) in zip(PATH, PATH[1:]):
    n = max(2, int(math.hypot(a1 - a0, b1 - b0) / 0.6))
    pts += [(a0 + (a1 - a0) * k / n, b0 + (b1 - b0) * k / n) for k in range(n)]
pts.append(PATH[-1])
run = 0.0
for k, (a, b) in enumerate(pts):
    (pa, pb), (qa, qb) = pts[max(0, k - 1)], pts[min(len(pts) - 1, k + 1)]
    L = math.hypot(qa - pa, qb - pb)
    na, nb = -(qb - pb) / L, (qa - pa) / L
    if k:
        run += math.hypot(a - pts[k - 1][0], b - pts[k - 1][1])
    hw = 1.3 * min(1.0, 0.1 + run / 5.0)                              # the lower end narrows away into the grass
    row = [bm.verts.new(PL.p(*P2(a + na * hw * u, b + nb * hw * u), gz(a + na * hw * u, b + nb * hw * u) + 0.06 * min(1.0, 0.3 + run / 5.0)))
           for u in (-1.0, -0.5, 0.0, 0.5, 1.0)]
    if prev:
        for j in range(4):
            bm.faces.new([prev[j], prev[j + 1], row[j + 1], row[j]])
    prev = row
finish('path', bm, M['guSetts'], smooth_all=True)

# ------------------------------------------------------------------ the curtain wall: its walk and merlons, the corner towers, the gate between two towers
WALL = [(-20.0, -18.0), (4.0, -22.0), (22.0, -14.0), (26.0, 4.0), (14.0, 20.0), (-4.0, 24.0), (-20.0, 14.0), (-26.0, -2.0)]
WT, WHt, TWR, TWH = 2.2, 9.0, 5.5, 13.0                               # the wall's thickness and height, the towers' side and height
GT = 0.5                                                              # the gate, half-way along the front wall
for i, (p, q) in enumerate(zip(WALL, WALL[1:] + WALL[:1])):
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    ang = math.atan2(q[1] - p[1], q[0] - p[0])
    K.turned_box('stone', *P2((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), L + WT, WT, Z0 - 0.8, Z0 + WHt, ang + TH)
    merlons([p, q], Z0 + WHt, closed=False, inset=-(WT / 2 - 0.3))


def tower(ca, cb, ang, side, h, name):
    ua, ub = math.cos(ang), math.sin(ang)
    hs = side / 2
    corners = [(ca + ua * su * hs - ub * sv * hs, cb + ub * su * hs + ua * sv * hs) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    K.turned_box('stone', *P2(ca, cb), side, side, Z0 - 0.8, Z0 + h, ang + TH)
    K.band('stone', [P2(*c) for c in corners], Z0 + h - 0.9, Z0 + h - 0.5, 0.2)
    merlons(corners, Z0 + h, closed=True)
    return corners


angs = [math.atan2(q[1] - p[1], q[0] - p[0]) for p, q in zip(WALL, WALL[1:] + WALL[:1])]
for i, (ca, cb) in enumerate(WALL):
    if i in (0, 1):
        continue
    a_in, a_out = angs[i - 1], angs[i]
    tower(ca, cb, (a_in + a_out) / 2 if abs(a_out - a_in) < math.pi else a_out, TWR, TWH, f'tower{i}')
(fa0, fb0), (fa1, fb1) = WALL[0], WALL[1]
for t in (0.28, 0.72):
    tower(fa0 + (fa1 - fa0) * t, fb0 + (fb1 - fb0) * t, angs[0], TWR, TWH + 1.0, f'gateTower{t}')
for t in (0.02, 0.98):
    tower(fa0 + (fa1 - fa0) * t, fb0 + (fb1 - fb0) * t, angs[0], 4.6, TWH - 1.5, f'cornerTower{t}')
ga, gb = fa0 + (fa1 - fa0) * GT, fb0 + (fb1 - fb0) * GT
L0 = math.hypot(fa1 - fa0, fb1 - fb0)
on_a, on_b = (fb1 - fb0) / L0, -(fa1 - fa0) / L0                     # the front wall's outward normal
for sgn in (1.0, -1.0):
    K.portal(*P2(ga + on_a * sgn * WT / 2, gb + on_b * sgn * WT / 2), Z0 - 0.1, 2.8, 4.4, *N2(on_a * sgn, on_b * sgn), orders=2, shape='round',
             frame='stone', inner='dark', door='door' if sgn > 0 else 'dark', step=0.2)

# ------------------------------------------------------------------ the keep alone in the middle: its door high up, slits, corner turrets and merlons
KA0, KA1, KB0, KB1, KH = -3.0, 7.0, -3.0, 7.0, 27.0
K.solid('stone', rect(KA0, KA1, KB0, KB1), Z0 - 0.8, Z0 + KH)
K.band('stone', rect(KA0, KA1, KB0, KB1), Z0 + KH - 1.0, Z0 + KH - 0.5, 0.25)
merlons([(KA0, KB0), (KA1, KB0), (KA1, KB1), (KA0, KB1)], Z0 + KH)
for ca, cb in ((KA0, KB0), (KA1, KB0), (KA1, KB1), (KA0, KB1)):
    da, db = (0.5 if ca > 0 else -0.5), (0.5 if cb > 0 else -0.5)
    K.turned_box('stone', *P2(ca + da, cb + db), 2.0, 2.0, Z0 + KH - 4.0, Z0 + KH + 0.2, TH)
    K.turned_box('stone', *P2(ca + da, cb + db), 1.3, 1.3, Z0 + KH - 5.2, Z0 + KH - 4.0, TH)
    K.turned_box('stone', *P2(ca + da, cb + db), 0.7, 0.7, Z0 + KH + 0.2, Z0 + KH + 1.2, TH)
nf, nw = N2(0.0, -1.0), N2(-1.0, 0.0)
K.portal(*P2((KA0 + KA1) / 2, KB0), Z0 + 7.0, 1.5, 2.8, *nf, orders=1, shape='round', frame='stone', inner='dark', door='door', step=0.15)
for z in (13.0, 19.0, 23.0):
    K.window(*P2((KA0 + KA1) / 2, KB0), Z0 + z, 0.4, 1.6, *nf, shape='rect', frame='stone', glass='dark', sill=False, bars=False)
    K.window(*P2(KA0, (KB0 + KB1) / 2), Z0 + z - 2.0, 0.4, 1.6, *nw, shape='rect', frame='stone', glass='dark', sill=False, bars=False)

# ------------------------------------------------------------------ the church of Sao Miguel: granite nave and chancel, tile roofs, its bell gable
CA0, CA1, CB0, CB1 = CHA - 3.0, CHA + 3.0, CHB - 5.0, CHB + 5.0
NH = CZ + 5.4
K.solid('stone', rect(CA0, CA1, CB0, CB1), CZ - 0.6, NH)
K.side_prism('tile', *P2(CHA, CHB), *N2(1.0, 0.0), CB1 - CB0 + 0.6, [(-3.6, NH - 0.1), (3.6, NH - 0.1), (0.0, NH + 2.7)])
K.solid('stone', rect(CHA - 2.1, CHA + 2.1, CB1, CB1 + 3.8), CZ - 0.6, NH - 1.0)
K.side_prism('tile', *P2(CHA, CB1 + 1.9), *N2(1.0, 0.0), 4.2, [(-2.6, NH - 1.1), (2.6, NH - 1.1), (0.0, NH + 0.9)])
fx, fy = P2(CHA, CB0)
K.relief('stone', fx, fy, *nf, -0.4, 0.0, [(-3.0, NH - 0.1), (3.0, NH - 0.1), (0.0, NH + 2.5)])
K.relief('stone', fx, fy, *nf, -0.4, 0.0, [(-0.9, NH + 1.4), (0.9, NH + 1.4), (0.9, NH + 3.6), (0.0, NH + 4.2), (-0.9, NH + 3.6)])
K.window(*P2(CHA, CB0), NH + 1.8, 0.8, 1.2, *nf, shape='round', frame='stone', glass='dark', sill=False, bars=False)
K.turned_box('iron', *P2(CHA, CB0 + 0.2), 0.12, 0.12, NH + 4.1, NH + 5.0, TH)
K.turned_box('iron', *P2(CHA, CB0 + 0.2), 0.55, 0.12, NH + 4.6, NH + 4.72, TH)
K.portal(*P2(CHA, CB0), CZ - 0.05, 1.6, 3.0, *nf, orders=2, shape='round', frame='stone', inner='dark', door='door', step=0.2)
for b in (CHB - 2.0, CHB + 2.0):
    K.window(*P2(CA0, b), CZ + 2.6, 0.35, 1.3, *nw, shape='rect', frame='stone', glass='dark', sill=False, bars=False)

# ------------------------------------------------------------------ oak groups on the slopes, drifts in patches over the grass
GROUPS = [(-37.0, -6.0, 4.2), (-33.0, 15.0, 4.0), (-13.0, 34.5, 4.0), (12.0, 33.0, 3.6), (34.0, -3.0, 4.0), (30.0, 18.0, 3.6), (29.0, -24.0, 3.6),
          (-33.0, -22.0, 3.2), (-29.0, -31.0, 3.0)]


def outside_castle(a, b, m):
    c = False
    for (a0, b0), (a1, b1) in zip(WALL, WALL[1:] + WALL[:1]):
        if (b0 > b) != (b1 > b) and a < a0 + (b - b0) * (a1 - a0) / (b1 - b0):
            c = not c
    return not c and math.hypot(a, b) > 28.0 + m


def groups(x, y):
    a, b = plan(x / S, y / S)
    if not outside_castle(a, b, 2.0) or path_d(a, b) < 3.5 or max(abs(a - CHA) - 5.0, abs(b - CHB) - 9.0) < 2.5:
        return -1.0
    return max(gr - math.hypot(a - ga, b - gb) for ga, gb, gr in GROUPS) / 2.0


def patches(x, y):
    a, b = plan(x / S, y / S)
    if path_d(a, b) < 2.2 or max(abs(a - CHA) - 4.0, abs(b - CHB) - 7.5) < 1.0:
        return -1.0
    return mnoise.noise(Vector((a * 0.32, b * 0.32, 5.1))) - 0.22   # small patches


wood(land, groups, kind='broadleaf', size=0.085, density=1.0, cap=60, seed=3812, gaps=0.0, colours=('#3f7a35', '#4b8a3c', '#376d30'))
grass_drifts(land, patches, size=0.022, density=2.6, cap=520, seed=3813, colours=('#4a7530', '#557f36', '#41692b'))
grass_drifts(land, patches, size=0.02, density=0.8, cap=90, seed=3814, colours=('#d8b23a', '#ece4d2', '#b7a3cf'))

# ------------------------------------------------------------------ visitors: on the path, in the courtyard, on the wall walk
SPOTS = []
for t in (0.15, 0.4, 0.62, 0.85):
    k = int(t * (len(pts) - 1))
    a, b = pts[k]
    SPOTS.append((*P2(a + rng.uniform(-0.5, 0.5), b), gz(a, b) + 0.06))
for a, b in ((-10.0, -12.0), (12.0, -8.0), (-14.0, 4.0), (14.0, 8.0), (-6.0, 14.0)):
    SPOTS.append((*P2(a, b), Z0))
for t in (0.12, 0.88):
    a, b = fa0 + (fa1 - fa0) * t, fb0 + (fb1 - fb0) * t
    SPOTS.append((*P2(a, b), Z0 + WHt))
K.people(SPOTS, PL.people_scale(1.5), seed=3815)

roles = {'stone': M['guGranite'], 'tile': M['guTile'], 'door': M['guDoor'], 'dark': M['guDark'], 'iron': M['guIron']}
K.build(roles)
render('historic-centre-of-guimaraes')
