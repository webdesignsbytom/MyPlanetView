# Harar Jugol (Ethiopia), the walled old town, built to the HQ standard (hq.py, parts.py, scenery.py), laid
# out in metres (a across, b back into the town), seen from the corner outside the wall: the Harar Gate, its
# pointed arch in a raised frame under stepped crenellations; the old wall bending to it, with its round
# towers; inside, the whitewashed and painted flat-roofed gey gar houses packed along narrow lanes, fronts to
# the camera, doors in green and blue frames; the Jami Mosque with its arcade and two white minarets with
# green caps; a small domed shrine in its walled yard; trees and dry grass outside from scenery.py.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts
from mathutils import Vector, noise as mnoise

setup(base=False)
rng = random.Random(4211)
PL = Plan(1.494 / 44.0)
S = PL.S
K = Kit(PL)

TH = math.radians(13.0)                                               # corner-on: the gate and the wall's left wing face the camera
CT, SN = math.cos(TH), math.sin(TH)


def P2(a, b):
    return (a * CT - b * SN, a * SN + b * CT)


def N2(na, nb):
    return (na * CT - nb * SN, na * SN + nb * CT)


def plan(x, y):
    return x * CT + y * SN, -x * SN + y * CT


def rect(a0, a1, b0, b1):
    return [P2(a0, b0), P2(a1, b0), P2(a1, b1), P2(a0, b1)]


def merlons(pts, z, closed=False, w=0.7, gap=0.8, h=0.7, d=0.5, inset=0.3, role='wall'):
    """Stepped merlons along a wall top, set in from its outer face (the line runs with the wall's inside on its left)."""
    segs = list(zip(pts, pts[1:])) + ([(pts[-1], pts[0])] if closed else [])
    for (a0, b0), (a1, b1) in segs:
        L = math.hypot(a1 - a0, b1 - b0)
        ua, ub = (a1 - a0) / L, (b1 - b0) / L
        n = max(1, int(L / (w + gap)))
        for k in range(n):
            s = (k + 0.5) * L / n
            ca, cb = a0 + ua * s - ub * inset, b0 + ub * s + ua * inset
            K.turned_box(role, *P2(ca, cb), w, d, z, z + h, math.atan2(ub, ua) + TH)
            K.turned_box(role, *P2(ca, cb), w * 0.5, d * 0.6, z + h, z + h + 0.35, math.atan2(ub, ua) + TH)


# ------------------------------------------------------------------ materials
M['haWhite'] = cavity(material('haWhite', '#f0ece2', 0.88, vary='#e6e1d4', vary_scale=1.0 / (2.5 * S)), 0.03, 0.6)
M['haWall'] = masonry('haWall', '#d4c7aa', '#c2b496', scale=1.0 / (0.6 * S), vary='#cbbd9f')
M['haGreen'] = material('haGreen', '#3f8f5a', 0.7, vary='#3a8553', vary_scale=1.0 / (1.0 * S))
M['haBlue'] = material('haBlue', '#3f6f9f', 0.7)
M['haRoof'] = material('haRoof', '#b8ab92', 0.92, vary='#ada087', vary_scale=1.0 / (1.5 * S))
M['haLane'] = material('haLane', '#cdbb98', 0.92, vary='#c4b190', vary_scale=1.0 / (0.8 * S))
M['haPath'] = material('haPath', '#b9a27c', 0.95, vary='#ae9873', vary_scale=1.0 / (0.8 * S))
M['haDoor'] = boarded(material('haDoor', '#5a3b22', 0.75), 0.25 * S, strength=0.3, gap=0.3)
M['haDark'] = material('haDark', '#2b2826', 0.95)
M['haGlass'] = material('haGlass', '#2f3438', 0.4)
HOUSE_COLS = ('#f0ece2', '#f3efe6', '#ebe6da', '#6fb38a', '#6f9fcf', '#9cc3de', '#e0b65a', '#e2a0a8', '#8fbf7a')
for k, c in enumerate(HOUSE_COLS):
    M[f'haH{k}'] = cavity(material(f'haH{k}', c, 0.9, vary=c, vary_scale=1.0 / (3.0 * S)), 0.035, 0.6)

# ------------------------------------------------------------------ the ground: dry grass outside, the town's lanes inside the wall ending raggedly short of the rim
land = Land(base=lambda x, y: 0.0, grass=('#76854a', '#7f8c4f'), earth='#76854a', cut='#6f7d45')
land.build()
WP = [(-33.0, -6.0), (-14.0, -22.0), (31.0, -22.0)]                   # the wall's line, the town on its left


def wall_b(a):
    """The wall's line across the tile: the bend's left wing rising back to the left, straight to the right."""
    if a >= WP[1][0]:
        return WP[1][1]
    return WP[1][1] + (a - WP[1][0]) * (WP[0][1] - WP[1][1]) / (WP[0][0] - WP[1][0])


def r_edge(t):
    return 39.8 + 1.2 * math.sin(5.0 * t + 0.7) + 0.6 * math.sin(11.0 * t)


t0, t1 = math.atan2(-22.9, 32.2), math.atan2(-7.0, -38.9) + 2 * math.pi
arc = [(r_edge(t) * math.cos(t), r_edge(t) * math.sin(t)) for t in (t0 + (t1 - t0) * k / 90 for k in range(91))]
TOWN = arc + [WP[0], WP[1], WP[2]]
slab('town', M['haLane'], [PL.xy(*P2(*p)) for p in TOWN], G - 0.003, G + 0.04 * S, margin=0.03, ground=False)
PATH = [(0.0, -24.5), (4.0, -24.5), (6.0, -30.0), (5.0, -35.0), (1.5, -37.0), (-1.5, -34.0), (-1.5, -29.0)]
slab('path', M['haPath'], [PL.xy(*P2(*p)) for p in PATH], G - 0.003, G + 0.03 * S, margin=0.03, ground=False)

# ------------------------------------------------------------------ the old wall: its two runs, stepped merlons, the round towers
nf = N2(0.0, -1.0)
WT, WH = 1.4, 5.0
for (a0, b0), (a1, b1) in zip(WP, WP[1:]):
    L = math.hypot(a1 - a0, b1 - b0)
    ua, ub = (a1 - a0) / L, (b1 - b0) / L
    na, nb = -ub, ua                                                  # to the town
    e0, e1 = (a0 - ua * 0.7, b0 - ub * 0.7), (a1 + ua * 0.7, b1 + ub * 0.7)
    K.solid('wall', [P2(e0[0] - na * WT / 2, e0[1] - nb * WT / 2), P2(e1[0] - na * WT / 2, e1[1] - nb * WT / 2),
                     P2(e1[0] + na * WT / 2, e1[1] + nb * WT / 2), P2(e0[0] + na * WT / 2, e0[1] + nb * WT / 2)], -0.2, WH)
    merlons([(a0 - na * WT / 2, b0 - nb * WT / 2), (a1 - na * WT / 2, b1 - nb * WT / 2)], WH, inset=0.3)
TOWERS = [(-33.0, -6.0, 3.0), (-14.0, -22.0, 3.2), (17.0, -22.0, 2.8), (31.0, -22.0, 3.0)]
for k, (ta, tb, tr) in enumerate(TOWERS):
    lathe(f'tower{k}', M['haWall'], [(0.0, 0.0), ((tr + 0.25) * S, 0.0), (tr * S, 1.2 * S), (tr * S, 6.0 * S), ((tr + 0.2) * S, 6.0 * S),
                                    ((tr + 0.2) * S, 6.3 * S), (0.0, 6.3 * S)], PL.p(*P2(ta, tb), 0.0), segs=28)
    n = int(2 * math.pi * tr / 1.5)
    for j in range(n):
        t = 2 * math.pi * j / n
        ma, mb = ta + (tr - 0.15) * math.cos(t), tb + (tr - 0.15) * math.sin(t)
        K.turned_box('wall', *P2(ma, mb), 0.5, 0.7, 6.3, 7.0, t + math.pi / 2 + TH)
        K.turned_box('wall', *P2(ma, mb), 0.25, 0.4, 7.0, 7.35, t + math.pi / 2 + TH)
    K.window(*P2(ta, tb - tr), 3.2, 0.35, 0.9, *nf, shape='rect', frame='wall', glass='dark', sill=False, bars=False)

# ------------------------------------------------------------------ the Harar Gate: the whitewashed gatehouse, its pointed arch in a raised frame, the green band, merlons
GT = (-3.5, 7.5, -24.5, -19.5)
GC = (GT[0] + GT[1]) / 2
K.solid('white', rect(*GT), -0.2, 8.0)
K.band('white', rect(*GT), -0.1, 0.8, 0.2)
gx, gy = P2(GC, GT[2])
K.portal(gx, gy, 0.0, 4.2, 6.0, *nf, orders=1, shape='pointed', frame='white', inner='dark', door='dark', step=0.25)
for bar in ([(-3.1, 0.6), (-2.75, 0.6), (-2.75, 7.0), (-3.1, 7.0)], [(2.75, 0.6), (3.1, 0.6), (3.1, 7.0), (2.75, 7.0)],
            [(-3.1, 6.65), (3.1, 6.65), (3.1, 7.0), (-3.1, 7.0)]):
    K.relief('white', gx, gy, *nf, 0.0, 0.2, bar)
K.relief('green', gx, gy, *nf, 0.0, 0.12, [(-5.5, 7.25), (5.5, 7.25), (5.5, 7.6), (-5.5, 7.6)])
for u in (-4.4, 4.4):
    K.window(*P2(GC + u, GT[2]), 4.2, 0.5, 1.1, *nf, shape='pointed', frame='white', glass='dark', sill=False, bars=False)
merlons([(GT[0], GT[2]), (GT[1], GT[2]), (GT[1], GT[3]), (GT[0], GT[3])], 8.0, closed=True, role='white', inset=0.3)

# ------------------------------------------------------------------ the Jami Mosque: the prayer hall's arcade, green band, two minarets with balconies and green caps
MA0, MA1, MB0, MB1, MH = -5.0, 11.0, 12.0, 26.0, 6.5
K.solid('white', rect(MA0, MA1, MB0, MB1), -0.2, MH)
K.relief('green', *P2((MA0 + MA1) / 2, MB0), *nf, 0.0, 0.1, [(-8.0, MH - 1.0), (8.0, MH - 1.0), (8.0, MH - 0.6), (-8.0, MH - 0.6)])
merlons([(MA0, MB0), (MA1, MB0), (MA1, MB1), (MA0, MB1)], MH, closed=True, role='white', w=0.6, gap=0.7, h=0.6, inset=0.25)
for k in range(5):
    u = MA0 + 2.0 + k * (MA1 - MA0 - 4.0) / 4
    if k == 2:
        K.portal(*P2(u, MB0), 0.0, 2.2, 3.8, *nf, orders=1, shape='pointed', frame='green', inner='dark', door='door', step=0.2)
    else:
        K.window(*P2(u, MB0), 0.4, 1.8, 3.2, *nf, shape='pointed', frame='white', glass='dark', sill=False, bars=False)
for k in range(4):
    K.window(*P2(MA0, MB0 + 2.5 + k * 3.0), 2.0, 1.0, 1.8, *N2(-1.0, 0.0), shape='pointed', frame='green', glass='dark', sill=False, bars=False)
for k, (ma, mb) in enumerate(((MA0 - 1.6, MB0 - 1.6), (MA1 + 1.6, MB0 - 1.6))):
    mx, my = P2(ma, mb)
    lathe(f'minaret{k}', M['haWhite'], [(0.0, 0.0), (1.5 * S, 0.0), (1.5 * S, 1.0 * S), (1.3 * S, 1.2 * S), (1.15 * S, 14.5 * S), (1.75 * S, 14.6 * S),
                                        (1.75 * S, 15.4 * S), (1.0 * S, 15.5 * S), (0.95 * S, 18.5 * S), (1.25 * S, 18.6 * S), (1.25 * S, 19.0 * S),
                                        (0.0, 19.0 * S)], PL.p(mx, my, 0.0), segs=24)
    lathe(f'minaretBand{k}', M['haGreen'], [(0.0, 8.0 * S), (1.27 * S, 8.0 * S), (1.27 * S, 8.6 * S), (0.0, 8.6 * S)], PL.p(mx, my, 0.0), segs=24)
    lathe(f'minaretCap{k}', M['haGreen'], [(0.0, 19.0 * S), (1.1 * S, 19.0 * S), (1.05 * S, 19.6 * S), (0.8 * S, 20.4 * S), (0.4 * S, 21.0 * S),
                                           (0.1 * S, 21.4 * S), (0.0, 21.5 * S)], PL.p(mx, my, 0.0), segs=24)
    K.blob('green', ma, mb, 21.75, 0.2) if False else K.blob('green', mx, my, 21.75, 0.2)
