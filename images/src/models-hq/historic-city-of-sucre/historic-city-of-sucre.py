# Historic City of Sucre (Bolivia), the White City: the Plaza 25 de Mayo, built to the HQ standard (hq.py,
# parts.py, scenery.py), laid out in metres in a frame turned so the square is seen corner-on (a, b its
# sides; the camera looks in from the open corner at -a, -b), so every front faces the camera. The paved
# square with its four planted beds of trees and palms, paths crossing at the monument in the middle,
# lamps and benches; across its far side the whitewashed Metropolitan Cathedral, its carved side portal
# to the square and its white bell tower with the clock and cupola; down its right-hand side the Casa de
# la Libertad with its stone portal, the Prefecture with its pediment, and the two-storey white houses
# with green wooden balconies and red tile roofs; trees behind, people in the square.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood

setup(base=False)
rng = random.Random(3111)
PL = Plan(1.494 / 34.0)
S = PL.S
K = Kit(PL)

TH = math.radians(13.0)                                               # the square corner-on to the camera
CT, SN = math.cos(TH), math.sin(TH)
OA, OB = -8.5, -8.5                                                   # the square's centre, brought towards the camera


def P2(a, b):
    a, b = a + OA, b + OB
    return (a * CT - b * SN, a * SN + b * CT)


def N2(na, nb):
    return (na * CT - nb * SN, na * SN + nb * CT)


def plan(x, y):
    return x * CT + y * SN - OA, -x * SN + y * CT - OB


def rect(a0, a1, b0, b1):
    return [P2(a0, b0), P2(a1, b0), P2(a1, b1), P2(a0, b1)]


def pbox(role, a, b, wa, wb, z0, z1):
    """A box wa along a by wb along b."""
    K.turned_box(role, *P2(a, b), wa, wb, z0, z1, TH)


def fits(a0, a1, b0, b1, lim=32.6):
    return all(math.hypot(*P2(a, b)) < lim for a in (a0 - 0.8, a1 + 0.8) for b in (b0 - 0.8, b1 + 0.8))


# ------------------------------------------------------------------ materials
M['scWhite'] = cavity(material('scWhite', '#f5f3ee', 0.86, vary='#ece9e1', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['scWhite2'] = cavity(material('scWhite2', '#efe7d5', 0.86, vary='#e7dfcc', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['scTrim'] = material('scTrim', '#e4e0d6', 0.8)
M['scStone'] = material('scStone', '#c3b394', 0.85, vary='#b8a888', vary_scale=1.0 / (0.8 * S))
M['scTile'] = material('scTile', '#b8603f', 0.85, vary='#a65638', vary_scale=1.0 / (1.2 * S), bump=0.4, bump_scale=1.0 / (0.12 * S))
M['scPave'] = material('scPave', '#cbc3b2', 0.9, vary='#c0b8a6', vary_scale=1.0 / (1.5 * S), bump=0.3, bump_scale=1.0 / (0.15 * S))
M['scStreet'] = material('scStreet', '#a9a295', 0.9, vary='#a0998b', vary_scale=1.0 / (2.0 * S))
M['scBed'] = material('scBed', '#5f8f3a', 0.9, vary='#56853a', vary_scale=1.0 / (1.0 * S))
M['scBalcony'] = material('scBalcony', '#3d6a4c', 0.75)
M['scDoor'] = boarded(material('scDoor', '#4a3424', 0.75), 0.3 * S, strength=0.3, gap=0.3)
M['scDark'] = material('scDark', '#2b2826', 0.95)
M['scGlass'] = material('scGlass', '#38434a', 0.35)
M['scIron'] = material('scIron', '#2f3133', 0.5, metallic=0.6)
M['scBronze'] = material('scBronze', '#5c4a32', 0.45, metallic=0.7)
M['scWood'] = material('scWood', '#5b3d27', 0.8)
M['scPalm'] = material('scPalm', '#4f8335', 0.8)
M['scLamp'] = material('scLamp', '#f3ecd2', 0.4)

# ------------------------------------------------------------------ the ground: the streets, the paved square, its four beds
Q = 14.0                                                              # the square's half-side
R0 = Q + 6.0                                                          # the fronts across the streets
R1 = R0 + 9.0                                                         # the houses' backs


def on_street(x, y):
    a, b = plan(x / S, y / S)
    return a < R0 + 0.5 and b < R0 + 0.5


# the ground one piece with its base: the streets the ground's own top, running on over the rim in their
# own grey, the grass behind the houses wrapping the edge in green
ground_tile(lambda x, y: 0.025 * S if on_street(x, y) else 0.0, [M['grass'], M['scStreet']],
            lambda z, nzv, x, y: 1 if on_street(x, y) else 0, rings=400, segs=1400)
slab('square', M['scPave'], [PL.xy(*p) for p in rect(-Q, Q, -Q, Q)], G - 0.003, G + 0.15 * S, margin=0.03, ground=False)
K.band('trim', rect(-Q, Q, -Q, Q), 0.0, 0.3, 0.25)
BI, BO = 1.6, Q - 2.0                                                 # a bed's inner and outer edges
for sa in (-1.0, 1.0):
    for sb in (-1.0, 1.0):
        poly = [P2(sa * a, sb * b) for a, b in ((BI, 3.8), (3.8, BI), (BO, BI), (BO, BO), (BI, BO))]
        if sa * sb < 0:
            poly.reverse()
        K.solid('bed', poly, -0.05, 0.42)
        K.band('trim', poly, 0.0, 0.55, 0.22)


def bed_trees(x, y):
    a, b = plan(x / S, y / S)
    a, b = abs(a), abs(b)
    return min(a - BI, BO - a, b - BI, BO - b, (a + b - 5.4) / 1.41) / 2.2


PALMS = [(-2.6, 7.5), (2.6, 7.5), (7.5, 2.6), (7.5, -2.6)]                # the palms behind the monument, so it shows
PXY = [P2(a, b) for a, b in PALMS]


def clear_of_palms(x, y, r):
    return any(math.hypot(x / S - px, y / S - py) < r / S + 1.8 for px, py in PXY)


wood(None, bed_trees, kind='broadleaf', size=0.085, density=0.8, cap=22, seed=3112, gaps=0.25, colours=('#3f7a35', '#4b8a3c', '#376d30'), avoid=clear_of_palms)
for j, (a, b) in enumerate(PALMS):
    K.palm(*P2(a, b), rng.uniform(9.0, 10.5), z=0.42, name=f'palm{j}')

# the monument in the middle: its stepped base, pedestal, column and bronze crown
mx, my = P2(0.0, 0.0)
K.solid('stone', [P2(3.0 * math.cos(math.radians(22.5 + 45 * k)), 3.0 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)], 0.0, 0.45)
pbox('stone', 0.0, 0.0, 2.0, 2.0, 0.45, 3.3)
pbox('trim', 0.0, 0.0, 2.4, 2.4, 3.3, 3.6)
lathe('column', M['scWhite'], [(0.55 * S, 0.0), (0.5 * S, 0.4 * S), (0.42 * S, 7.0 * S), (0.65 * S, 7.3 * S), (0.65 * S, 7.6 * S), (0.0, 7.6 * S)],
      PL.p(mx, my, 3.6), segs=24, smooth=True)
lathe('crown', M['scBronze'], [(0.35 * S, 0.0), (0.5 * S, 0.5 * S), (0.42 * S, 1.3 * S), (0.25 * S, 1.8 * S), (0.0, 2.0 * S)], PL.p(mx, my, 11.2), segs=20,
      smooth=True)

# ------------------------------------------------------------------ the Metropolitan Cathedral across the far side (+b), its side portal to the square
CA0, CA1 = -14.0, 6.0
CB0, CB1 = R0, R0 + 11.0
CBM = (CB0 + CB1) / 2
nf = N2(0.0, -1.0)
K.solid('white', rect(CA0, CA1, CB0, CB1), -0.2, 13.0)
K.band('stone', rect(CA0, CA1, CB0, CB1), -0.1, 0.9, 0.08)
K.cornice('trim', rect(CA0, CA1, CB0, CB1), 12.6, out=0.3, h=0.45)
x, y = P2((CA0 + CA1) / 2, CBM)
K.side_prism('tile', x, y, *nf, CA1 - CA0 + 0.3, [(-6.2, 12.9), (6.2, 12.9), (0.0, 16.4)])
K.relief('white', *P2(CA0, CBM), *N2(-1.0, 0.0), -0.3, 0.0, [(-5.5, 12.9), (5.5, 12.9), (0.0, 16.0)])
K.window(*P2(CA0, CBM), 8.0, 1.8, 3.0, *N2(-1.0, 0.0), shape='round', frame='stone', glass='glass', sill=True, bars=False)
for u in (CA0 + 0.35, CA0 + 4.6, -9.9, 1.9, CA1 - 0.35):              # pilasters down the side
    K.relief('stone', *P2(u, CB0), *nf, 0.0, 0.2, [(-0.3, 0.0), (0.3, 0.0), (0.3, 12.6), (-0.3, 12.6)])
for u in (CA0 + 2.5, 3.95):
    K.window(*P2(u, CB0), 8.0, 1.4, 2.6, *nf, shape='round', frame='stone', glass='glass', sill=True, bars=False)
FA = -4.0                                                             # the carved portal front
fx, fy = P2(FA, CB0)
K.relief('white', fx, fy, *nf, -0.1, 0.5, [(-5.2, 0.0), (5.2, 0.0), (5.2, 13.4), (3.2, 13.9), (2.2, 15.4), (0.0, 16.2), (-2.2, 15.4), (-3.2, 13.9), (-5.2, 13.4)])
for u in (-4.6, -2.1, 2.1, 4.6):
    K.relief('stone', fx, fy, *nf, 0.5, 0.75, [(u - 0.3, 0.0), (u + 0.3, 0.0), (u + 0.3, 13.0), (u - 0.3, 13.0)])
for z in (6.4, 12.9):
    K.relief('stone', fx, fy, *nf, 0.5, 0.85, [(-5.3, z), (5.3, z), (5.3, z + 0.5), (-5.3, z + 0.5)])
K.relief('stone', fx, fy, *nf, 0.5, 0.7, [(3.3, 13.7), (3.3, 14.0), (2.35, 15.6), (0.0, 16.45), (-2.35, 15.6), (-3.3, 14.0), (-3.3, 13.7), (-2.1, 15.2), (0.0, 15.95),
                                         (2.1, 15.2)])
K.portal(*P2(FA, CB0 - 0.5), 0.0, 2.8, 5.0, *nf, orders=2, shape='round', frame='stone', inner='dark', door='door', step=0.3)
K.window(*P2(FA, CB0 - 0.5), 8.0, 1.8, 3.0, *nf, shape='round', frame='stone', glass='glass', sill=True, bars=False)
for u in (-3.35, 3.35):
    for z, hh in ((1.6, 2.8), (7.8, 2.6)):
        K.window(*P2(FA + u, CB0 - 0.5), z, 1.0, hh, *nf, shape='round', frame='stone', glass='dark', sill=False, bars=False)
x, y = P2(FA, CB0 - 0.5)
K.turned_box('iron', x, y, 0.22, 0.22, 16.2, 17.6, TH)
K.turned_box('iron', x, y, 1.0, 0.22, 16.95, 17.2, TH)

# the bell tower at the cathedral's corner: three white stages, the clock, a balustrade and a cupola
TA0, TA1, TB0, TB1 = 6.5, 12.0, R0, R0 + 5.5
TAM, TBM = (TA0 + TA1) / 2, (TB0 + TB1) / 2
K.solid('white', rect(TA0, TA1, TB0, TB1), -0.2, 13.5)
K.band('stone', rect(TA0, TA1, TB0, TB1), -0.1, 0.9, 0.08)
K.cornice('stone', rect(TA0, TA1, TB0, TB1), 13.1, out=0.35, h=0.45)
K.window(*P2(TAM, TB0), 7.0, 1.0, 2.0, *nf, shape='round', frame='stone', glass='dark', sill=True, bars=False)
SIDES = ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0))
for inset, z0, z1, ow, oh, oz in ((0.35, 13.5, 19.0, 1.6, 3.4, 14.3), (0.9, 19.0, 23.6, 1.1, 2.1, 19.5)):
    a0, a1, b0, b1 = TA0 + inset, TA1 - inset, TB0 + inset, TB1 - inset
    K.solid('white', rect(a0, a1, b0, b1), z0, z1)
    K.cornice('stone', rect(a0, a1, b0, b1), z1 - 0.4, out=0.3, h=0.45)
    for sa, sb in SIDES:
        pa = TAM + sa * (a1 - a0) / 2
        pb = TBM + sb * (b1 - b0) / 2
        K.window(*P2(pa, pb), oz, ow, oh, *N2(sa, sb), shape='round', frame='stone', glass='dark', sill=False, bars=False)
        if z0 > 15.0 and (sa, sb) in ((0.0, -1.0), (-1.0, 0.0)):        # the clock faces
            cx, cy = P2(pa, pb)
            K.relief('trim', cx, cy, *N2(sa, sb), 0.0, 0.08, [(0.75 * math.cos(t), 22.6 + 0.75 * math.sin(t)) for t in (2 * math.pi * k / 20 for k in range(20))])
            K.relief('dark', cx, cy, *N2(sa, sb), 0.08, 0.12, [(-0.05, 22.55), (0.05, 22.55), (0.05, 23.15), (-0.05, 23.15)])
            K.relief('dark', cx, cy, *N2(sa, sb), 0.08, 0.12, [(-0.05, 22.55), (0.42, 22.55), (0.42, 22.65), (-0.05, 22.65)])
ba0, ba1, bb0, bb1 = TA0 + 0.75, TA1 - 0.75, TB0 + 0.75, TB1 - 0.75
K.parapet([P2(ba0, bb0), P2(ba1, bb0), P2(ba1, bb1), P2(ba0, bb1)], 23.6, closed=True, h=0.9, spacing=0.6, role='trim')
K.dome(*P2(TAM, TBM), 23.6, 1.6, 2.2, M['scWhite'], ribs=8, rib_mat=M['scStone'], lantern_mat=M['scWhite'], finial='cross', finial_mat=M['scIron'],
       name='towerCupola')


# ------------------------------------------------------------------ the two-storey white houses: down the right side (+a, fronts to -a) and along the back (+b, fronts to -b)
def front_of(face, a0, b0):
    if face == 'a':
        return N2(-1.0, 0.0), (lambda u: (a0, b0 + u)), (-1.0, 0.0)
    return N2(0.0, -1.0), (lambda u: (a0 + u, b0)), (0.0, -1.0)


def balcony(pa, pb, out, w, z):
    """A green wooden balcony on brackets before an upper window: its floor and three rails."""
    oa, ob = out
    la, lb = abs(ob), abs(oa)                                         # along the wall
    pbox('balcony', pa + oa * 0.38, pb + ob * 0.38, la * w + abs(oa) * 0.76, lb * w + abs(ob) * 0.76, z - 0.2, z)
    pbox('balcony', pa + oa * 0.72, pb + ob * 0.72, la * w + abs(oa) * 0.08, lb * w + abs(ob) * 0.08, z, z + 0.95)
    for s in (-1.0, 1.0):
        pbox('balcony', pa + oa * 0.38 + la * s * (w / 2 - 0.04), pb + ob * 0.38 + lb * s * (w / 2 - 0.04), la * 0.08 + abs(oa) * 0.76, lb * 0.08 + abs(ob) * 0.76,
             z, z + 0.95)


def house(a0, a1, b0, b1, face, h, k, kind='house'):
    role = 'white' if k % 3 else 'white2'
    if kind == 'prefecture':
        role = 'white2'
    K.solid(role, rect(a0, a1, b0, b1), -0.2, h)
    K.band('stone', rect(a0, a1, b0, b1), -0.1, 0.8, 0.06)
    K.cornice('trim', rect(a0, a1, b0, b1), h - 0.4, out=0.3, h=0.45)
    n, front, out = front_of(face, a0, b0)
    W, D = (b1 - b0, a1 - a0) if face == 'a' else (a1 - a0, b1 - b0)
    cx, cy = P2((a0 + a1) / 2, (b0 + b1) / 2)
    K.side_prism('tile', cx, cy, *n, W + 0.04, [(-D / 2 - 0.7, h - 0.1), (D / 2 + 0.4, h - 0.1), (0.0, h + 2.3)])
    if kind == 'prefecture':                                          # pilasters, a pediment, arched windows below
        for j in range(6):
            pa, pb = front(W * j / 5 if 0 < j < 5 else (0.4 if j == 0 else W - 0.4))
            K.relief('stone', *P2(pa, pb), *n, 0.0, 0.2, [(-0.3, 0.8), (0.3, 0.8), (0.3, h - 0.4), (-0.3, h - 0.4)])
        pa, pb = front(W / 2)
        K.relief(role, *P2(pa, pb), *n, -0.2, 0.25, [(-4.0, h - 0.1), (4.0, h - 0.1), (0.0, h + 2.6)])
        K.relief('stone', *P2(pa, pb), *n, 0.25, 0.4, [(-4.35, h - 0.2), (-3.85, h - 0.2), (0.0, h + 2.4), (3.85, h - 0.2), (4.35, h - 0.2), (0.0, h + 2.75)])
        K.relief('stone', *P2(pa, pb), *n, 0.25, 0.4, [(-4.3, h - 0.2), (4.3, h - 0.2), (4.3, h + 0.15), (-4.3, h + 0.15)])
        for j in range(5):
            pa, pb = front(W * (j + 0.5) / 5)
            if j == 2:
                K.portal(*P2(pa, pb), 0.0, 2.6, 4.2, *n, orders=1, shape='round', frame='stone', inner='dark', door='door', step=0.2)
            else:
                K.window(*P2(pa, pb), 1.0, 1.4, 2.8, *n, shape='round', frame='stone', glass='glass', sill=True, bars=True)
            K.window(*P2(pa, pb), 5.6, 1.3, 2.6, *n, shape='rect', frame='trim', glass='door', sill=False, bars=False)
            balcony(pa, pb, out, 2.0, 5.6)
        return
    if kind == 'libertad':                                            # the Casa de la Libertad: its stone portal
        pa, pb = front(W / 2)
        K.relief('stone', *P2(pa, pb), *n, 0.0, 0.3, [(-2.6, 0.0), (2.6, 0.0), (2.6, 6.2), (-2.6, 6.2)])
        K.portal(*P2(pa, pb), 0.0, 3.0, 4.8, *n, orders=2, shape='round', frame='stone', inner='dark', door='door', step=0.3)
        for u in (W * 0.14, W * 0.86):
            K.window(*P2(*front(u)), 1.1, 1.3, 2.0, *n, shape='rect', frame='stone', glass='glass', sill=True, bars=True)
        for u in (W * 0.14, W * 0.38, W * 0.62, W * 0.86):
            pa, pb = front(u)
            K.window(*P2(pa, pb), 5.0, 1.2, 2.4, *n, shape='rect', frame='stone', glass='door', sill=False, bars=False)
            balcony(pa, pb, out, 1.9, 5.0)
        return
    nb = max(2, int(W / 2.7))
    for j in range(nb):
        pa, pb = front(W * (j + 0.5) / nb)
        if j == nb // 2:
            K.window(*P2(pa, pb), 0.0, 1.4, 2.6, *n, shape='rect', frame='trim', glass='door', sill=False, bars=False)
        else:
            K.window(*P2(pa, pb), 0.9, 1.2, 1.8, *n, shape='rect', frame='trim', glass='glass', sill=True, bars=True)
        K.window(*P2(pa, pb), 4.0, 1.1, 2.1, *n, shape='rect', frame='trim', glass='door', sill=False, bars=False)
        if (j + k) % 2 == 0 or nb == 2:
            balcony(pa, pb, out, 1.7, 4.0)


k = 0
house(R0, R1, -6.0, 6.0, 'a', 9.0, k, 'libertad')
house(R0, R1, 6.0, 20.0, 'a', 10.2, k + 1, 'prefecture')
k = 2
if fits(R0, R1, 20.0, R1):
    house(R0, R1, 20.0, R1, 'a', 8.2, k)
    k += 1
b = -6.0
while True:                                                           # down the right side, towards the camera
    W = rng.uniform(7.0, 9.0)
    if not fits(R0, R1, b - W, b):
        break
    house(R0, R1, b - W, b, 'a', rng.choice((7.6, 8.0, 8.4)), k)
    k += 1
    b -= W
if fits(TA1 + 0.5, R0, R0, R0 + 9.0):
    house(TA1 + 0.5, R0, R0, R0 + 9.0, 'b', 8.0, k)
    k += 1
a = CA0 - 0.5
while True:                                                           # left of the cathedral
    W = rng.uniform(7.0, 9.0)
    if not fits(a - W, a, R0, R0 + 9.0):
        break
    house(a - W, a, R0, R0 + 9.0, 'b', rng.choice((7.6, 8.0, 8.4)), k)
    k += 1
    a -= W


# ------------------------------------------------------------------ trees behind, lamps and benches, people in the square
def behind(x, y):
    a, b = plan(x / S, y / S)
    return max(a - R1 - 1.0, b - CB1 - 1.0) / 3.0


wood(None, behind, kind='broadleaf', size=0.08, density=0.9, cap=24, seed=3113, gaps=0.2, colours=('#3f7a35', '#4b8a3c', '#376d30'))
for a, b in ((-Q + 0.8, -Q + 0.8), (Q - 0.8, -Q + 0.8), (-Q + 0.8, Q - 0.8), (Q - 0.8, Q - 0.8), (0.0, -Q + 0.8), (-Q + 0.8, 0.0), (Q - 0.8, 0.0), (0.0, Q - 0.8)):
    K.lamp(*P2(a, b), h=4.2, role='iron')
for a, b, ang in ((-7.0, -Q + 1.0, 0.0), (7.0, -Q + 1.0, 0.0), (-Q + 1.0, 7.0, math.pi / 2), (Q - 1.0, -7.0, math.pi / 2)):
    x, y = P2(a, b)
    K.turned_box('wood', x, y, 2.0, 0.5, 0.42, 0.55, TH + ang)
    K.turned_box('iron', x, y, 1.9, 0.4, 0.1, 0.42, TH + ang)
SPOTS = []
for _ in range(4000):
    if len(SPOTS) >= 15:
        break
    a, b = rng.uniform(-Q - 5.0, Q - 0.6), rng.uniform(-Q - 5.0, Q - 0.6)
    in_sq = max(abs(a), abs(b)) < Q - 0.6
    if in_sq and ((min(abs(a), abs(b)) > BI - 0.6 and max(abs(a), abs(b)) < BO + 0.6) or math.hypot(a, b) < 3.6):
        continue
    x, y = P2(a, b)
    if math.hypot(x, y) > 31.5 or any(math.hypot(x - p, y - q) < 2.6 for p, q, _z in SPOTS):
        continue
    SPOTS.append((x, y, 0.15 if in_sq else 0.025))
K.people(SPOTS, PL.people_scale(1.5), seed=3114)

roles = {'white': M['scWhite'], 'white2': M['scWhite2'], 'trim': M['scTrim'], 'stone': M['scStone'], 'tile': M['scTile'], 'bed': M['scBed'],
         'balcony': M['scBalcony'], 'door': M['scDoor'], 'dark': M['scDark'], 'glass': M['scGlass'], 'iron': M['scIron'], 'wood': M['scWood'],
         'palm': M['scPalm'], 'lampGlass': M['scLamp']}
K.build(roles)
render('historic-city-of-sucre')
