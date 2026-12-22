# Philippi in the high-quality look (hq.py, parts.py), laid out in metres: the ruins of Basilica B, the
# great domed church of the 540s that was never finished, standing for the ancient city, with the Roman
# forum before it across the Via Egnatia. The basilica's walls of rubble stone banded with brick standing
# to ragged heights round the narthex, the aisles and the apse with its windows; the four great piers of
# the domed bay with their impost mouldings, the arch still standing across the nave to the apse and the
# springers of the fallen arch along the north side; the nave's colonnades on their bases, a few
# green marble shafts standing and capitals lying in the grass, the marble paving of the floor, the
# narthex doors. Before it the paved Via Egnatia, and the forum's marble paving with the row of
# Corinthian columns standing on its north side under their entablature, the podia of its temples at
# the ends, the steps down into it. Dry grass, olive trees and cypresses, a path, visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P philippi.py -- philippi-1024.png 1024 philippi.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(540)
PL = Plan(0.037, origin=(-3.0, -8.0))
S = PL.S
XN, XW, XD, XA, XE = -30.0, -24.0, -3.0, 13.0, 21.0   # the narthex's front, the nave's west wall, the domed bay's west and east piers, the apse's tip
NW, AW = 7.0, 14.0                                    # the nave's and the aisles' half widths
FY0, FY1 = -33.0, -21.0                               # the forum's south and north edges
RY0, RY1 = -20.0, -16.0                               # the Via Egnatia

M['phRuin'] = cavity(striped('phRuin', ['#c4b69c', '#bbac91', '#c4b69c', '#b8a98d', '#a95c40'], 'Z', 0.314 / (1.4 * S), rough=0.85), 0.04, 0.4)
M['phStone'] = cavity(ashlar('phStone', '#d2c6ae', '#ab9f88', '#c7bba2', 1.0, 0.5, S), 0.02, 0.5)
M['phMarble'] = cavity(material('phMarble', '#eee8dc', 0.45, vary='#e2dacb', vary_scale=18, bump=0.08, bump_scale=120), 0.02, 0.5)
M['phVerde'] = cavity(material('phVerde', '#55715f', 0.4, vary='#46604f', vary_scale=20, bump=0.05, bump_scale=120), 0.02, 0.5)
M['phFloor'] = ashlar('phFloor', '#e2dccf', '#bdb5a5', '#d8d1c2', 1.2, 0.9, S)
M['phRoad'] = ashlar('phRoad', '#a9a196', '#857e74', '#9e968a', 1.1, 0.8, S)
M['phGrass'] = material('phGrass', '#b8ad6a', 0.95, vary='#a69c5c', vary_scale=12, bump=0.35, bump_scale=200)
M['phGreen'] = material('phGreen', '#8f9e55', 0.95, vary='#7f8f4b', vary_scale=12, bump=0.35, bump_scale=200)
M['phPath'] = material('phPath', '#d6c9a8', 0.95, vary='#cbbd99', vary_scale=60, bump=0.3, bump_scale=300)
M['phShade'] = material('phShade', '#3a3129', 0.85)
M['phOlive'] = material('phOlive', '#6f7d4a', 0.8, vary='#7f8d58', vary_scale=30, bump=0.4, bump_scale=200)


# ------------------------------------------------------------------ the ground: dry grass, the basilica's floor, the road, the forum, the path
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if XN < X < XA and -AW < Y < AW or math.hypot(X - XA, Y) < NW and X > XA:
        return 1
    if RY0 < Y < RY1:
        return 2
    if -27.0 < X < 21.0 and FY0 < Y < FY1:
        return 1
    if abs(Y - (-14.0 + 0.0 * X)) < 1.2 and X < XN or abs(X - (XN - 3.0)) < 1.2 and Y < RY0:
        return 3
    return 4 if (X * 0.13 + Y * 0.07) % 7.0 < 2.0 else 0


land = ground_tile(lambda x, y: 0.0, [M['phGrass'], M['phFloor'], M['phRoad'], M['phPath'], M['phGreen']], pick, rings=320, segs=960)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def ruin(ax, ay, bx, by, thick, low, high, step=1.3):
    """A ruined wall from a to b: stretches about `step` long, standing to ragged heights between low and
    high, rising and falling as the masonry has broken away."""
    length = math.hypot(bx - ax, by - ay)
    n = max(1, round(length / step))
    ang = math.atan2(by - ay, bx - ax)
    phase = rng.uniform(0.0, 6.0)
    for k in range(n):
        t = (k + 0.5) / n
        wave = 0.5 + 0.35 * math.sin(phase + k * 0.7) + 0.15 * math.sin(phase * 2.0 + k * 1.9)
        h = low + (high - low) * wave + rng.uniform(-0.2, 0.2)
        K.turned_box('ruin', ax + (bx - ax) * t, ay + (by - ay) * t, length / n + 0.02, thick, -0.3, h, ang)


def arch(x, y, nx, ny, half, spring, thick, depth, a0=0.0, a1=180.0, role='ruin'):
    """A round arch (or the part of it from a0 to a1 degrees) across a wall facing (nx, ny), `half` its
    inner half span, springing at `spring`."""
    pts = [(math.cos(math.radians(a)) * (half + thick), spring + math.sin(math.radians(a)) * (half + thick)) for a in [a0 + (a1 - a0) * k / 16 for k in range(17)]]
    pts += [(math.cos(math.radians(a)) * half, spring + math.sin(math.radians(a)) * half) for a in [a1 - (a1 - a0) * k / 16 for k in range(17)]]
    K.relief(role, x, y, nx, ny, -depth / 2, depth / 2, pts)


# ------------------------------------------------------------------ the basilica's walls: the narthex, the aisles, the apse
ruin(XN, -AW, XN, AW, 1.3, 3.5, 7.5)                                     # the narthex's west front
for s in (-1, 1):
    ruin(XN, s * AW, XA, s * AW, 1.2, 1.2, 5.5)                          # the aisles' outer walls
    ruin(XN, s * (AW - 0.6), XW, s * (AW - 0.6), 1.0, 2.0, 4.0)
    ruin(XA, s * AW, XA, s * NW, 1.2, 2.5, 6.0)                           # the east walls either side of the apse
ruin(XW, -AW + 0.6, XW, -3.0, 1.1, 2.0, 5.0)                             # the narthex's inner wall, its middle door
ruin(XW, 3.0, XW, AW - 0.6, 1.1, 2.0, 5.0)
for s in (-1, 1):
    K.box('marble', XW - 0.7, s * 3.0 - 0.4, XW + 0.7, s * 3.0 + 0.4, -0.3, 3.4)       # the door's jambs
K.box('marble', XW - 0.8, -3.4, XW + 0.8, 3.4, 3.4, 3.9)
for k in range(13):                                                       # the apse, standing higher at its middle
    a0, a1 = -math.pi / 2 + math.pi * k / 13, -math.pi / 2 + math.pi * (k + 1) / 13
    ax, ay = XA + NW * math.cos(a0), NW * math.sin(a0)
    bx, by = XA + NW * math.cos(a1), NW * math.sin(a1)
    h = 3.0 + 3.5 * math.sin(math.pi * (k + 0.5) / 13) + rng.uniform(-0.4, 0.4)
    K.turned_box('ruin', (ax + bx) / 2 + 0.6 * math.cos((a0 + a1) / 2), (ay + by) / 2 + 0.6 * math.sin((a0 + a1) / 2), math.hypot(bx - ax, by - ay) + 0.15, 1.2, -0.3, h,
                 math.atan2(by - ay, bx - ax))
for a in (-35.0, 0.0, 35.0):                                              # its windows
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    K.opening('shade', XA + (NW + 0.6) * c, (NW + 0.6) * s_, 2.4, 1.2, 2.2, c, s_, 'round', 1.4)
K.box('marble', XA - 0.2, -NW + 0.3, XA + 4.5, NW - 0.3, -0.2, 0.6)        # the bema's step

# ------------------------------------------------------------------ the domed bay's four great piers, the standing arch, the fallen one's springers
PH = 12.5
for x in (XD, XA):
    for s in (-1, 1):
        y0, y1 = sorted((s * (NW - 1.5), s * (NW + 1.5)))
        K.box('ruin', x - 1.6, y0, x + 1.6, y1, -0.3, PH if x == XA else PH - 1.5 + s * 0.8)
        K.band('stone', [(x - 1.6, y0), (x + 1.6, y0), (x + 1.6, y1), (x - 1.6, y1)], 8.6, 9.2, 0.3)
        K.band('stone', [(x - 1.6, y0), (x + 1.6, y0), (x + 1.6, y1), (x - 1.6, y1)], -0.3, 0.8, 0.25)
arch(XA, 0.0, 1.0, 0.0, NW - 1.5, 9.2, 1.6, 3.0)                          # the arch across the nave to the apse
K.box('ruin', XA - 1.6, -NW - 1.5, XA + 1.6, NW + 1.5, PH, PH + 1.2)
for s in (-1, 1):
    arch((XD + XA) / 2, s * NW, 0.0, float(s), (XA - XD) / 2 - 1.6, 9.2, 1.6, 3.0, a0=0.0, a1=38.0)          # the fallen arch's springers
    arch((XD + XA) / 2, s * NW, 0.0, float(s), (XA - XD) / 2 - 1.6, 9.2, 1.6, 3.0, a0=150.0, a1=180.0)

# ------------------------------------------------------------------ the nave's colonnades: bases, a few shafts standing, capitals lying
for s in (-1, 1):
    for k in range(7):
        x = XW + 2.5 + 2.9 * k
        y = s * NW
        K.box('marble', x - 0.65, y - 0.65, x + 0.65, y + 0.65, -0.2, 0.7)
        if k in (1, 2, 4, 6) and (k + (s > 0)) % 2 == 0 or k == 3:
            h = rng.choice((2.4, 3.6, 5.2, 6.0))
            bmesh.ops.create_cone(K.bm('verde'), cap_ends=True, segments=16, radius1=0.36 * S, radius2=0.33 * S, depth=h * S, matrix=Matrix.Translation(PL.p(x, y, 0.7 + h / 2)))
            if h > 5.0:
                K.box('marble', x - 0.6, y - 0.6, x + 0.6, y + 0.6, 0.7 + h, 1.4 + h)
for x, y, a in ((-17.0, 4.0, 0.4), (-9.0, -4.5, 1.2), (-26.0, -9.0, 0.9), (4.0, -10.0, 0.2), (-5.0, 18.0, 0.7)):
    K.turned_box('marble', x, y, 1.2, 1.2, -0.1, 0.85, a)                 # capitals lying in the grass
    K.turned_box('marble', x, y, 1.5, 1.5, 0.75, 1.0, a)
for x, y, a in ((-12.0, 10.5, 0.3), (8.0, 17.5, 1.4)):                    # fallen shafts
    K.turned_box('verde', x, y, 4.5, 0.7, -0.1, 0.55, a)

# ------------------------------------------------------------------ the forum: the row of Corinthian columns, its entablature, the temples' podia, the steps
K.box('stone', -27.5, FY1 - 0.2, 21.5, FY1 + 0.6, -0.3, 0.6)               # the stylobate along its north side
K.box('stone', -27.5, FY1 - 1.2, 21.5, FY1 - 0.2, -0.3, 0.3)
CX = [-6.0 + 3.1 * k for k in range(6)]
for x in CX:
    K.box('marble', x - 0.55, FY1 - 0.35, x + 0.55, FY1 + 0.75, 0.6, 1.1)
    bmesh.ops.create_cone(K.bm('marble'), cap_ends=True, segments=16, radius1=0.42 * S, radius2=0.37 * S, depth=6.4 * S, matrix=Matrix.Translation(PL.p(x, FY1 + 0.2, 4.3)))
    lathe(f'capital{x:+.0f}', M['phMarble'], [(0.38 * S, 0.0), (0.5 * S, 0.5 * S), (0.72 * S, 1.0 * S), (0.0, 1.0 * S)], PL.p(x, FY1 + 0.2, 7.5), segs=12)
    K.box('marble', x - 0.75, FY1 - 0.55, x + 0.75, FY1 + 0.95, 8.5, 8.75)
K.box('marble', CX[0] - 0.9, FY1 - 0.5, CX[-1] + 0.9, FY1 + 0.9, 8.75, 9.6)         # the architrave and frieze still on them
K.box('marble', CX[0] - 1.1, FY1 - 0.75, CX[-1] + 1.1, FY1 + 1.15, 9.6, 10.0)
for k in range(2, 9):                                                     # bases of the columns fallen from the rest of the row
    x = -27.0 + 3.1 * k
    if x < CX[0] - 1.0:
        K.box('marble', x - 0.55, FY1 - 0.35, x + 0.55, FY1 + 0.75, 0.6, 1.1)
for x0, x1 in ((-27.0, -20.0), (14.0, 21.0)):                             # the temples' podia at its ends
    K.box('stone', x0, FY0 + 2.0, x1, FY1 - 2.0, -0.3, 2.2)
    K.band('marble', [(x0, FY0 + 2.0), (x1, FY0 + 2.0), (x1, FY1 - 2.0), (x0, FY1 - 2.0)], 1.9, 2.3, 0.3)
    K.band('marble', [(x0, FY0 + 2.0), (x1, FY0 + 2.0), (x1, FY1 - 2.0), (x0, FY1 - 2.0)], -0.3, 0.4, 0.3)
    xm = (x0 + x1) / 2
    for j in range(5):                                                    # its steps down into the forum
        d = 0.45 * (j + 1)
        K.box('stone', xm - 2.0, FY1 - 2.0 + 0.0001, xm + 2.0, FY1 - 2.0 + d, -0.3, 2.2 - 0.44 * (j + 1)) if False else None
