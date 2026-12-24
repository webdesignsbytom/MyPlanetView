# Gardens and Castle at Kromeriz: the Flower Garden (Kvetna zahrada), built to the HQ standard
# (hq.py, parts.py), laid out in metres in a frame turned square to the camera (a across, +b away).
# At its heart the octagonal Rotunda under its copper dome and lantern, in a round parterre of eight
# lawn compartments edged with clipped box, split by gravel walks; behind, the long Colonnade, an arcade
# with its roof terrace, balustrade and statues; to the left a hedge labyrinth, to the right a bosquet
# of trees; in front a fountain between box-edged lawns. Trees behind the colonnade, people on the walks.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood

setup()
rng = random.Random(1861)
PL = Plan(1.494 / 40.0)
S = PL.S
K = Kit(PL)

TH = math.radians(-32.0)                                              # the colonnade's face square to the camera
CT, SN = math.cos(TH), math.sin(TH)


def P2(a, b):
    return (a * CT - b * SN, a * SN + b * CT)


def N2(na, nb):
    return (na * CT - nb * SN, na * SN + nb * CT)


def plan(x, y):
    return x * CT + y * SN, -x * SN + y * CT


def rect(a0, a1, b0, b1):
    return [P2(a0, b0), P2(a1, b0), P2(a1, b1), P2(a0, b1)]


# ------------------------------------------------------------------ materials
M['kzGravel'] = material('kzGravel', '#dccfb0', 0.95, vary='#d0c2a2', vary_scale=1.0 / (2.5 * S), bump=0.25, bump_scale=1.0 / (0.05 * S))
M['kzLawn'] = material('kzLawn', '#6f9c40', 0.9, vary='#64913a', vary_scale=1.0 / (1.5 * S))
M['kzBox'] = material('kzBox', '#2f5f2c', 0.85, vary='#386a33', vary_scale=1.0 / (0.5 * S), bump=0.35, bump_scale=1.0 / (0.12 * S))
M['kzHorn'] = material('kzHorn', '#3f6d31', 0.85, vary='#47773a', vary_scale=1.0 / (0.8 * S), bump=0.35, bump_scale=1.0 / (0.15 * S))
M['kzCream'] = cavity(material('kzCream', '#eee3c6', 0.85, vary='#e5d8b8', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['kzOchre'] = cavity(material('kzOchre', '#e2bd6a', 0.85, vary='#d9b25f', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['kzTrim'] = material('kzTrim', '#f7f2e6', 0.8)
M['kzCopper'] = material('kzCopper', '#5e8f7d', 0.55, vary='#6a9b88', vary_scale=1.0 / (1.5 * S), metallic=0.3)
M['kzTerrace'] = material('kzTerrace', '#bdb3a0', 0.9, vary='#b2a893', vary_scale=1.0 / (2.0 * S))
M['kzStone'] = material('kzStone', '#dcd6c8', 0.8, vary='#cfc8b8', vary_scale=1.0 / (0.5 * S))
M['kzDark'] = material('kzDark', '#3a342c', 0.95)
M['kzGlass'] = material('kzGlass', '#3d4a50', 0.35)
M['kzDoor'] = boarded(material('kzDoor', '#5d4128', 0.75), 0.3 * S, strength=0.3, gap=0.3)
M['kzWater'] = material('kzWater', '#5f93ab', 0.12)
M['kzBlue'] = material('kzBlue', '#8b88cf', 0.85, vary='#7d7ac4', vary_scale=1.0 / (0.3 * S))
M['kzYellow'] = material('kzYellow', '#e6c84e', 0.85, vary='#dbbb43', vary_scale=1.0 / (0.3 * S))
M['kzWhite'] = material('kzWhite', '#f1eee4', 0.85, vary='#e6e2d6', vary_scale=1.0 / (0.3 * S))
M['kzGold'] = material('kzGold', '#c9a24a', 0.35, metallic=0.8)


# ------------------------------------------------------------------ the garden floor: gravel inside the hedges' rectangle, turf round it
def floor_poly(r, a0, a1, b0, b1, n=120):
    pts = []
    for k in range(n):
        t = 2 * math.pi * k / n
        a, b = r * math.cos(t), r * math.sin(t)
        pts.append(P2(min(max(a, a0), a1), min(max(b, b0), b1)))
    return pts


slab('gravel', M['kzGravel'], [PL.xy(*p) for p in floor_poly(36.5, -34.0, 34.0, -40.0, 22.6)], G - 0.004, G + 0.03 * S, margin=0.006, ground=False)

# ------------------------------------------------------------------ the round parterre round the Rotunda
RC = (0.0, 1.0)                                                       # the Rotunda's centre
R_IN, R_OUT, WALK = 10.0, 18.0, 1.5


def polar(r, t):
    return P2(RC[0] + r * math.cos(t), RC[1] + r * math.sin(t))


def sector(r0, r1, t0, t1, n=10):
    d1, d0 = math.asin(WALK / r1), math.asin(WALK / r0)
    outer = [polar(r1, t0 + d1 + (t1 - t0 - 2 * d1) * k / n) for k in range(n + 1)]
    inner = [polar(r0, t1 - d0 - (t1 - t0 - 2 * d0) * k / n) for k in range(n + 1)]
    return outer + inner


def scale_about(poly, f):
    cx = sum(p[0] for p in poly) / len(poly)
    cy = sum(p[1] for p in poly) / len(poly)
    return [(cx + (x - cx) * f, cy + (y - cy) * f) for x, y in poly], (cx, cy)


for k in range(8):
    t0, t1 = math.radians(45.0 * k), math.radians(45.0 * (k + 1))
    poly = sector(R_IN, R_OUT, t0, t1)
    K.solid('lawn', poly, -0.05, 0.12)
    K.band('box', poly, 0.0, 0.8, -0.7)
    inner = sector(R_IN + 2.6, R_OUT - 2.6, t0 + 0.08, t1 - 0.08, n=8)
    bed, (cx, cy) = scale_about(inner, 0.62)
    K.solid('blue' if k % 2 else 'yellow', bed, 0.0, 0.32)
    K.band('box', bed, 0.0, 0.55, 0.45)
    K.blob('box', cx, cy, 0.95, 0.9, squat=0.95)
# the ring of box round the Rotunda's own walk, broken by the eight walks
for k in range(8):
    t0, t1 = math.radians(45.0 * k), math.radians(45.0 * (k + 1))
    ring = sector(8.6, 9.6, t0, t1, n=6)
    K.solid('box', ring, 0.0, 0.7)
# topiary balls where the walks meet the outer ring
for k in range(8):
    t = math.radians(45.0 * k)
    for side in (-1.0, 1.0):
        x, y = polar(R_OUT + 0.4, t + side * math.asin((WALK + 0.9) / R_OUT))
        K.blob('box', x, y, 0.9, 0.85)

# ------------------------------------------------------------------ the Rotunda: an octagon of ochre walls, white pilasters, the copper dome
RO = 6.6                                                              # its corners' radius
WH = 8.2
OCT = [polar(RO, math.radians(22.5 + 45.0 * k)) for k in range(8)]
K.solid('ochre', OCT, -0.2, WH)
K.plinth('trim', OCT, h=0.9, out=0.25)
K.cornice('trim', OCT, WH - 0.4, out=0.6, h=0.9)
K.solid('ochre', [polar(RO - 0.3, math.radians(22.5 + 45.0 * k)) for k in range(8)], WH, WH + 1.2)
K.band('trim', [polar(RO - 0.3, math.radians(22.5 + 45.0 * k)) for k in range(8)], WH + 1.0, WH + 1.35, 0.25)
for k in range(8):
    (x0, y0), (x1, y1) = OCT[k], OCT[(k + 1) % 8]
    K.pilasters(x0, y0, x1, y1, 1, 0.9, WH - 0.4, w=0.8, out=0.25)
    t = math.radians(45.0 * k)
    nx, ny = N2(math.cos(t), math.sin(t))
    mx, my = polar(RO * math.cos(math.radians(22.5)), t)
    if k % 2 == 0:
        K.window(mx, my, 0.3, 2.4, 4.6, nx, ny, shape='round', frame='trim', glass='door', sill=False, bars=False)
        K.window(mx, my, 5.6, 1.4, 1.5, nx, ny, shape='round', frame='trim', glass='glass', sill=False, bars=False)
    else:
        K.window(mx, my, 1.8, 1.8, 3.6, nx, ny, shape='round', frame='trim', glass='glass', sill=True, bars=False)
x, y = P2(*RC)
K.dome(x, y, WH + 1.2, 5.9, 5.2, M['kzCopper'], ribs=8, rib_mat=M['kzTrim'], lantern_mat=M['kzCopper'], finial='ball', finial_mat=M['kzGold'], name='rotundaDome')
# its steps out to the four walks on the axes
for k in range(0, 8, 2):
    t = math.radians(45.0 * k)
    ca, sa = math.cos(t), math.sin(t)
    for j, (r0, r1, z1) in enumerate(((RO - 0.2, RO + 1.3, 0.3), (RO - 0.2, RO + 0.8, 0.6))):
        a0, b0 = RC[0] + r0 * ca - 1.9 * sa, RC[1] + r0 * sa + 1.9 * ca
        a1, b1 = RC[0] + r1 * ca + 1.9 * sa, RC[1] + r1 * sa - 1.9 * ca
        K.solid('stone', [P2(a0, b0), P2(RC[0] + r1 * ca - 1.9 * sa, RC[1] + r1 * sa + 1.9 * ca), P2(a1, b1), P2(RC[0] + r0 * ca + 1.9 * sa, RC[1] + r0 * sa - 1.9 * ca)],
                -0.05 + 0.01 * j, z1)

# ------------------------------------------------------------------ the Colonnade: a long arcade, its roof terrace, balustrade and statues
CA, CB0, CB1 = 24.5, 22.4, 26.4
CH = 7.0
COL = rect(-CA, CA, CB0, CB1)
K.solid('cream', COL, -0.2, CH)
K.plinth('trim', COL, h=0.7, out=0.2)
K.cornice('trim', COL, CH - 0.5, out=0.55, h=0.75)
K.solid('terrace', rect(-CA + 0.05, CA - 0.05, CB0 + 0.05, CB1 - 0.05), CH - 0.1, CH + 0.05)
NARCH = 17
xa, ya = P2(-CA + 0.6, CB0)
xb, yb = P2(CA - 0.6, CB0)
K.row('dark', xa, ya, xb, yb, NARCH, 0.5, 1.75, 4.9, shape='round', depth=0.4)
K.pilasters(xa, ya, xb, yb, NARCH, 0.7, CH - 0.5, w=0.7, out=0.22)
for sa in (-1.0, 1.0):                                                # the ends: three arches each
    if sa < 0:
        xa2, ya2 = P2(-CA, CB1 - 0.6)
        xb2, yb2 = P2(-CA, CB0 + 0.6)
    else:
        xa2, ya2 = P2(CA, CB0 + 0.6)
        xb2, yb2 = P2(CA, CB1 - 0.6)
    K.row('dark', xa2, ya2, xb2, yb2, 1, 0.5, 1.75, 4.9, shape='round', depth=0.4)
EDGE = [P2(-CA + 0.25, CB0 + 0.25), P2(CA - 0.25, CB0 + 0.25), P2(CA - 0.25, CB1 - 0.25), P2(-CA + 0.25, CB1 - 0.25)]
K.parapet(EDGE, CH + 0.05, closed=True, h=1.0, spacing=0.7, role='trim')
NST = 16
for k in range(NST + 1):
    a = -CA + 0.6 + (2 * CA - 1.2) * k / NST
    x, y = P2(a, CB0 + 0.25)
    K.turned_box('trim', x, y, 0.62, 0.62, CH + 0.05, CH + 1.35, TH)
    K.turned_box('stone', x, y, 0.4, 0.32, CH + 1.35, CH + 2.45, TH)
    K.blob('stone', x, y, CH + 2.65, 0.24)

# ------------------------------------------------------------------ the labyrinth on the left: square rings of box, each broken once
LC = (-28.2, 3.0)
T2 = 0.28                                                             # half a hedge's thickness
for i, half in enumerate((5.6, 4.2, 2.8, 1.4)):
    for side in range(4):                                             # bottom, right, top, left; the bottom and top run the full width
        along_a = side in (0, 2)
        fixed = (-half, half, half, -half)[side]
        lo, hi = (-half - T2, half + T2) if along_a else (-half + T2, half - T2)
        spans = [(lo, -0.9), (0.9, hi)] if side == i else [(lo, hi)]
        for p, q in spans:
            if along_a:
                poly = rect(LC[0] + p, LC[0] + q, LC[1] + fixed - T2, LC[1] + fixed + T2)
            else:
                poly = rect(LC[0] + fixed - T2, LC[0] + fixed + T2, LC[1] + p, LC[1] + q)
            K.solid('box', poly, 0.0, 0.95)
K.solid('lawn', rect(LC[0] - 6.4, LC[0] + 6.4, LC[1] - 6.4, LC[1] + 6.4), -0.05, 0.1)
x, y = P2(*LC)
K.blob('box', x, y, 1.1, 1.0)
# lawns in the four corners round the round parterre, edged with box, a topiary ball in each corner
for sa in (-1.0, 1.0):
    for sb in (-1.0, 1.0):
        far_b = 20.8 if sb > 0 else 21.5
        r0 = 20.2
        t0, t1 = math.asin(1.6 / r0), math.acos(1.6 / r0)
        arc = [(r0 * math.cos(t0 + (t1 - t0) * k / 12), r0 * math.sin(t0 + (t1 - t0) * k / 12)) for k in range(13)]
        loc = [(21.5, 1.6), (21.5, far_b), (1.6, far_b)] + list(reversed(arc))
        poly = [P2(RC[0] + sa * u, RC[1] + sb * v) for u, v in loc]
        if sa * sb < 0:
            poly.reverse()
        K.solid('lawn', poly, -0.05, 0.12)
        K.band('box', poly, 0.0, 0.8, -0.6)
        K.blob('box', *P2(RC[0] + sa * 19.4, RC[1] + sb * (far_b - 2.1)), 1.3, 1.25)

# ------------------------------------------------------------------ the front: a fountain on the axis between box-edged lawns
FC = (0.0, -26.0)
x, y = P2(*FC)
annulus('fountainRim', M['kzStone'], 4.2 * S, 3.6 * S, G - 0.01, G + 0.65 * S, segs=64, center=(x * S, y * S))
cylinder('fountainWater', M['kzWater'], 3.65 * S, 0.5 * S, PL.p(x, y, -0.05), segs=64)
lathe('fountainVase', M['kzStone'], [(0.7 * S, 0.0), (0.45 * S, 0.9 * S), (0.4 * S, 1.6 * S), (1.3 * S, 1.9 * S), (1.2 * S, 2.2 * S), (0.2 * S, 2.25 * S),
                                     (0.25 * S, 2.9 * S), (0.0, 3.1 * S)], PL.p(x, y, 0.0), segs=32, smooth=True)
for sa in (-1.0, 1.0):
    for b0, b1 in ((-31.5, -24.0),):
        a0, a1 = sorted((sa * 6.0, sa * 20.0))
        poly = rect(a0, a1, b0, b1)
        K.solid('lawn', poly, -0.05, 0.12)
        K.band('box', poly, 0.0, 0.8, -0.7)
        bed = rect(a0 + 2.0, a1 - 2.0, b0 + 1.8, b1 - 1.8)
        K.solid('white', bed, 0.0, 0.3)
        K.band('box', bed, 0.0, 0.5, 0.4)
        for a in (a0 + 1.1, a1 - 1.1):
            for b in (b0 + 1.1, b1 - 1.1):
                K.blob('box', *P2(a, b), 0.85, 0.8)

# ------------------------------------------------------------------ trees: behind the colonnade, the bosquet on the right, the corners in front
def tree_mask(x, y):
    a, b = plan(x / S, y / S)
    r = math.hypot(x, y)
    if r > 1.47:
        return -1.0
    if b > CB1 + 1.2:
        return 1.0
    if 21.6 < a < 33.0 and -9.0 < b < 15.0:
        return 1.0
    if r > 36.8 * S and b > -14.0:
        return 1.0
    return -1.0


wood(None, tree_mask, kind='broadleaf', size=0.095, density=1.0, cap=70, seed=1862, gaps=0.12,
     avoid=lambda x, y, r: (plan(x / S, y / S)[1] < CB1 + 1.0 + r / S and abs(plan(x / S, y / S)[0]) < CA + 1.0 + r / S
                            and plan(x / S, y / S)[1] > CB0 - 1.0 - r / S))

# ------------------------------------------------------------------ people on the walks
SPOTS = []
WALKS = [(0.0, -20.0), (0.0, -12.5), (-1.0, 14.0), (9.5, 0.6), (-9.5, 1.6), (6.8, -7.4), (-7.0, 8.2), (13.0, 20.0), (-9.0, 20.4), (3.0, 19.8),
         (-17.5, -20.0), (19.0, -16.0)]
for a, b in WALKS:
    a += rng.uniform(-0.6, 0.6)
    b += rng.uniform(-0.6, 0.6)
    SPOTS.append((*P2(a, b), 0.03))
K.people(SPOTS, PL.people_scale(1.5), seed=1863)

K.build({'lawn': M['kzLawn'], 'box': M['kzBox'], 'cream': M['kzCream'], 'ochre': M['kzOchre'], 'trim': M['kzTrim'],
         'terrace': M['kzTerrace'], 'stone': M['kzStone'], 'dark': M['kzDark'], 'glass': M['kzGlass'], 'door': M['kzDoor'],
         'blue': M['kzBlue'], 'yellow': M['kzYellow'], 'white': M['kzWhite']})
render('kromeriz-gardens-and-castle')
