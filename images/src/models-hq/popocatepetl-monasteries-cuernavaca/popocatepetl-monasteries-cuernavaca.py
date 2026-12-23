# The Popocatepetl monasteries (Mexico), shown by Cuernavaca Cathedral, the Franciscan fortress church,
# built to the HQ standard (hq.py, parts.py, scenery.py), laid out in metres in a frame turned so the
# camera looks at the church's west front and its north side from the corner (a across, south +a; b
# along the nave, east +b). The great single nave of grey stone with its stepped buttresses and its
# crown of merlons, the white vault over it and the dome over the sanctuary; the bell tower at the
# south-west corner with its belfry and cupola; the open chapel on the north side, three great arches
# between buttresses facing the atrium; the convent and its arcaded cloister to the south, flat brick
# roofs; the Third Order chapel with its carved front; the walled atrium with its merlons, its gate,
# paved walks, lawns, big trees and a jacaranda, the atrial cross; the street round it; people.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts

setup(base=False)
rng = random.Random(3611)
PL = Plan(1.494 / 48.0)
S = PL.S
K = Kit(PL)

TH = math.radians(13.0)                                               # corner-on: the west front and the north side
CT, SN = math.cos(TH), math.sin(TH)
OA, OB = 1.0, 0.0                                                     # the atrium centred on the tile


def P2(a, b):
    a, b = a + OA, b + OB
    return (a * CT - b * SN, a * SN + b * CT)


def N2(na, nb):
    return (na * CT - nb * SN, na * SN + nb * CT)


def plan(x, y):
    return x * CT + y * SN - OA, -x * SN + y * CT - OB


def rect(a0, a1, b0, b1):
    return [P2(a0, b0), P2(a1, b0), P2(a1, b1), P2(a0, b1)]


def arc(half, z0, rise, n=10):
    """A barrel vault's section: (d, z) from one side to the other."""
    return [(-half * math.cos(math.pi * k / n), z0 + rise * math.sin(math.pi * k / n)) for k in range(n + 1)]


def merlons(pts, z, closed=True, w=0.8, gap=0.85, h=1.0, d=0.5, inset=0.3, role='stone'):
    """Merlons along a wall top, set in from its outer face (the outline runs anticlockwise)."""
    segs = list(zip(pts, pts[1:])) + ([(pts[-1], pts[0])] if closed else [])
    for (a0, b0), (a1, b1) in segs:
        L = math.hypot(a1 - a0, b1 - b0)
        ua, ub = (a1 - a0) / L, (b1 - b0) / L
        n = max(1, int(L / (w + gap)))
        for k in range(n):
            s = (k + 0.5) * L / n
            ca, cb = a0 + ua * s - ub * inset, b0 + ub * s + ua * inset
            K.turned_box(role, *P2(ca, cb), w, d, z, z + h, math.atan2(ub, ua) + TH)
            K.turned_box(role, *P2(ca, cb), w * 0.55, d * 0.6, z + h, z + h + 0.3, math.atan2(ub, ua) + TH)


# ------------------------------------------------------------------ materials
M['cuStone'] = masonry('cuStone', '#a59c8b', '#9b9282', scale=1.0 / (0.4 * S), vary='#a19887')
M['cuLime'] = material('cuLime', '#ece7dc', 0.8, vary='#e2dccf', vary_scale=1.0 / (2.0 * S))
M['cuWhite'] = cavity(material('cuWhite', '#f1ede4', 0.86, vary='#e8e3d8', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['cuCream'] = cavity(material('cuCream', '#e6d3ad', 0.85, vary='#dcc8a0', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['cuTrim'] = material('cuTrim', '#d8cfbd', 0.8)
M['cuBrick'] = material('cuBrick', '#b07656', 0.9, vary='#a46c4f', vary_scale=1.0 / (0.9 * S), bump=0.3, bump_scale=1.0 / (0.15 * S))
M['cuPave'] = masonry('cuPave', '#cfc6b4', '#b9b09e', scale=1.0 / (0.6 * S), vary='#c5bca9')
M['cuStreet'] = masonry('cuStreet', '#a39b8e', '#857e72', scale=1.0 / (0.22 * S), vary='#8c8579')
M['cuDoor'] = boarded(material('cuDoor', '#5a3b22', 0.75), 0.3 * S, strength=0.3, gap=0.3)
M['cuDark'] = material('cuDark', '#2b2826', 0.95)
M['cuGlass'] = material('cuGlass', '#38434a', 0.35)
M['cuIron'] = material('cuIron', '#2f3133', 0.5, metallic=0.6)
for k, c in enumerate(('#d9a85b', '#e7c86a', '#6f9cc0', '#d99aa6', '#efe9dc', '#cf8a5c')):           # the houses' paint
    M[f'cuH{k}'] = cavity(material(f'cuH{k}', c, 0.88, vary=c, vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)

# ------------------------------------------------------------------ the ground: lawns in the atrium, the street round it, the walks
AT = [(-20.0, -31.0), (24.0, -31.0), (32.0, -23.0), (32.0, 23.0), (24.0, 31.0), (-22.0, 31.0), (-34.0, 19.0), (-34.0, -17.0)]
land = Land(base=lambda x, y: 0.0, grass=('#4f7f34', '#5a8a3a'))
land.build()


def offset(poly, d):
    """A convex outline (anticlockwise) pushed out by d metres, and its edges' outward normals."""
    n = len(poly)
    nrm = []
    for i in range(n):
        (a0, b0), (a1, b1) = poly[i], poly[(i + 1) % n]
        L = math.hypot(a1 - a0, b1 - b0)
        nrm.append(((b1 - b0) / L, -(a1 - a0) / L))
    out = []
    for i in range(n):
        (na0, nb0), (na1, nb1) = nrm[i - 1], nrm[i]
        k = d / (1.0 + na0 * na1 + nb0 * nb1)
        out.append((poly[i][0] + k * (na0 + na1), poly[i][1] + k * (nb0 + nb1)))
    return out, nrm


STREET_W = 4.0                                                        # the setts from the atrium wall to the houses and gardens
OUT, NRM = offset(AT, STREET_W)
for i in range(len(AT)):
    j = (i + 1) % len(AT)
    slab(f'street{i}', M['cuStreet'], [PL.xy(*P2(*v)) for v in (AT[i], AT[j], OUT[j], OUT[i])], G - 0.004, G + 0.025 * S, margin=0.03, ground=False)
WALKS = [(-24.0, 21.0, -21.5, -16.0), (3.5, 8.5, -31.0, -21.5), (-15.5, -10.5, -9.0, 11.0), (-15.5, -11.0, -21.5, -9.0), (-28.0, -24.0, -21.5, 0.0),
         (13.5, 21.0, -9.0, -4.0)]
for k, (a0, a1, b0, b1) in enumerate(WALKS):
    slab(f'walk{k}', M['cuPave'], [PL.xy(*p) for p in rect(a0, a1, b0, b1)], G - 0.003, G + 0.06 * S, margin=0.03, ground=False)

# ------------------------------------------------------------------ the church: the nave of grey stone, its buttresses and merlons, the vault and the dome
CA0, CA1, CB0, CB1, WH = -1.5, 13.5, -16.0, 26.0, 16.5
CHURCH = [(CA0, CB0), (CA1, CB0), (CA1, CB1), (10.5, 29.5), (1.5, 29.5), (CA0, CB1)]
K.solid('stone', [P2(*p) for p in CHURCH], -0.2, WH)
K.band('stone', [P2(*p) for p in CHURCH], -0.1, 0.9, 0.15)
K.cornice('trim', [P2(*p) for p in CHURCH], WH - 0.5, out=0.35, h=0.5)
K.solid('lime', rect(CA0 + 0.6, CA1 - 0.6, CB0 + 0.6, CB1 - 0.2), WH, WH + 0.12)
merlons(CHURCH, WH)
CX = (CA0 + CA1) / 2
K.side_prism('lime', *P2(CX, (CB0 + 0.6 + 20.5) / 2), *N2(1.0, 0.0), 20.5 - CB0 - 0.6, arc(6.6, WH + 0.05, 1.8))
for k in range(1, 6):
    K.side_prism('trim', *P2(CX, CB0 + 0.6 + 6.0 * k), *N2(1.0, 0.0), 0.45, arc(6.7, WH + 0.05, 1.95))
K.dome(*P2(CX, 24.3), WH, 4.2, 4.0, M['cuLime'], ribs=8, rib_mat=M['cuTrim'], drum=3.2, drum_mat=M['cuWhite'], cornice_mat=M['cuTrim'],
       drum_windows=8, lantern_mat=M['cuWhite'], finial='cross', finial_mat=M['cuIron'], name='sanctuaryDome')

BUT = [(0.0, -0.2), (3.4, -0.2), (3.4, 8.0), (2.3, 10.5), (2.3, 13.2), (1.1, 15.4), (0.0, 16.4)]
for b in (-12.0, 12.0, 18.0, 23.5):
    K.side_prism('stone', *P2(CA0, b), *N2(-1.0, 0.0), 2.4, BUT)
K.side_prism('stone', *P2(CA1, -6.5), *N2(1.0, 0.0), 2.4, BUT)
K.side_prism('stone', *P2(CA0 + 1.3, CB0), *N2(0.0, -1.0), 2.4, [(0.0, -0.2), (2.6, -0.2), (2.6, 7.0), (1.6, 10.0), (1.6, 12.6), (0.8, 14.8), (0.0, 16.4)])

nf, nn = N2(0.0, -1.0), N2(-1.0, 0.0)
K.portal(*P2(CX, CB0), 0.0, 4.2, 7.0, *nf, orders=2, shape='round', frame='trim', inner='dark', door='door', step=0.3)
for u in (-3.4, 3.0):                                                 # the alfiz round the portal
    K.relief('trim', *P2(CX + u, CB0), *nf, 0.0, 0.15, [(0.0, 0.3), (0.4, 0.3), (0.4, 8.6), (0.0, 8.6)])
K.relief('trim', *P2(CX, CB0), *nf, 0.0, 0.15, [(-3.4, 8.2), (3.4, 8.2), (3.4, 8.6), (-3.4, 8.6)])
K.window(*P2(CX, CB0), 10.2, 1.8, 3.0, *nf, shape='round', frame='trim', glass='dark', sill=True, bars=False)
K.window(*P2(CX, CB0), 14.2, 0.9, 0.9, *nf, shape='round', frame='trim', glass='dark', sill=False, bars=False)
for b in (-14.6, -5.0, 3.5, 15.0, 20.8):
    K.window(*P2(CA0, b), 11.8, 1.2, 2.6, *nn, shape='round', frame='trim', glass='dark', sill=True, bars=False)
K.portal(*P2(CA0, 15.0), 0.0, 2.6, 5.6, *nn, orders=2, shape='round', frame='trim', inner='dark', door='door', step=0.2)

# ------------------------------------------------------------------ the bell tower at the south-west corner: its belfry and cupola
TA0, TA1, TB0, TB1 = CA1, CA1 + 7.0, CB0, CB0 + 7.0
K.solid('stone', rect(TA0, TA1, TB0, TB1), -0.2, 19.0)
K.band('stone', rect(TA0, TA1, TB0, TB1), -0.1, 0.9, 0.15)
K.cornice('trim', rect(TA0, TA1, TB0, TB1), 18.6, out=0.35, h=0.5)
K.window(*P2((TA0 + TA1) / 2, TB0), 12.5, 1.0, 1.8, *nf, shape='round', frame='trim', glass='dark', sill=True, bars=False)


def belfry(a0, a1, b0, b1, z, h, n, w, oh):
    K.solid('stone', rect(a0, a1, b0, b1), z, z + h)
    K.cornice('trim', rect(a0, a1, b0, b1), z + h - 0.4, out=0.3, h=0.45)
    m = 0.5
    K.row('dark', *P2(a0 + m, b0), *P2(a1 - m, b0), n, z + 0.8, w, oh, shape='round', depth=0.6)
    K.row('dark', *P2(a1, b0 + m), *P2(a1, b1 - m), n, z + 0.8, w, oh, shape='round', depth=0.6)
    K.row('dark', *P2(a1 - m, b1), *P2(a0 + m, b1), n, z + 0.8, w, oh, shape='round', depth=0.6)
    K.row('dark', *P2(a0, b1 - m), *P2(a0, b0 + m), n, z + 0.8, w, oh, shape='round', depth=0.6)


belfry(TA0 + 0.5, TA1 - 0.5, TB0 + 0.5, TB1 - 0.5, 19.0, 5.6, 2, 1.7, 3.2)
for a, b in ((TA0 + 0.6, TB0 + 0.6), (TA1 - 0.6, TB0 + 0.6), (TA1 - 0.6, TB1 - 0.6), (TA0 + 0.6, TB1 - 0.6)):
    K.turned_box('stone', *P2(a, b), 0.7, 0.7, 24.6, 25.6, TH)
    K.turned_box('stone', *P2(a, b), 0.35, 0.35, 25.6, 26.2, TH)
belfry(TA0 + 1.5, TA1 - 1.5, TB0 + 1.5, TB1 - 1.5, 24.6, 2.6, 1, 1.4, 1.6)
K.dome(*P2((TA0 + TA1) / 2, (TB0 + TB1) / 2), 27.2, 1.9, 2.1, M['cuLime'], ribs=8, rib_mat=M['cuTrim'], lantern_mat=M['cuWhite'],
       finial='cross', finial_mat=M['cuIron'], name='towerDome')

# ------------------------------------------------------------------ the open chapel on the north side: three great arches between buttresses
OC = (-10.5, CA0, -8.0, 10.0)
K.solid('stone', rect(*OC), -0.2, 11.0)
K.cornice('trim', rect(*OC), 10.6, out=0.3, h=0.45)
K.solid('lime', rect(OC[0] + 0.5, OC[1], OC[2] + 0.5, OC[3] - 0.5), 11.0, 11.1)
merlons([(OC[1], OC[3]), (OC[0], OC[3]), (OC[0], OC[2]), (OC[1], OC[2])], 11.0, closed=False)
K.row('dark', *P2(OC[0], OC[3] - 0.8), *P2(OC[0], OC[2] + 0.8), 3, 0.2, 4.0, 7.6, shape='round', depth=0.8)
for b in (OC[3] - 0.8 - 16.4 / 3, OC[3] - 0.8 - 2 * 16.4 / 3):
    K.side_prism('stone', *P2(OC[0], b), *nn, 1.3, [(0.0, -0.2), (2.2, -0.2), (2.2, 7.6), (1.1, 9.6), (0.0, 10.7)])

# ------------------------------------------------------------------ the convent to the south: ranges round the arcaded cloister, flat brick roofs
RA0, RA1, RB0, RB1, DEP, RH = CA1, 31.0, -4.0, 22.0, 5.0, 9.0
RANGES = [(RA0, RA1, RB0, RB0 + DEP), (RA0, RA1, RB1 - DEP, RB1), (RA1 - DEP, RA1, RB0 + DEP, RB1 - DEP), (RA0, RA0 + DEP, RB0 + DEP, RB1 - DEP)]
for a0, a1, b0, b1 in RANGES:
    K.solid('white', rect(a0, a1, b0, b1), -0.2, RH)
    K.band('stone', rect(a0, a1, b0, b1), -0.1, 0.9, 0.08)
    K.cornice('trim', rect(a0, a1, b0, b1), RH - 0.4, out=0.25, h=0.4)
    K.solid('brick', rect(a0 + 0.35, a1 - 0.35, b0 + 0.35, b1 - 0.35), RH - 0.05, RH + 0.08)
K.row('dark', *P2(RA0 + 1.0, RB0), *P2(RA0 + 10.0, RB0), 4, 0.2, 1.8, 3.2, shape='round', depth=0.6)          # the porteria's arcade
for k in range(6):
    K.window(*P2(RA0 + 1.6 + k * 2.9, RB0), 5.4, 1.0, 1.7, *nf, shape='rect', frame='trim', glass='glass', sill=True, bars=True)
QA0, QA1, QB0, QB1 = RA0 + DEP, RA1 - DEP, RB0 + DEP, RB1 - DEP
for z, h in ((0.2, 3.2), (4.8, 2.8)):
    K.row('dark', *P2(QA0, QB0 + 0.3), *P2(QA0, QB1 - 0.3), 5, z, 2.0, h, shape='round', depth=0.4)
    K.row('dark', *P2(QA1, QB1 - 0.3), *P2(QA1, QB0 + 0.3), 5, z, 2.0, h, shape='round', depth=0.4)
    K.row('dark', *P2(QA1 - 0.3, QB0), *P2(QA0 + 0.3, QB0), 3, z, 2.0, h, shape='round', depth=0.4)
    K.row('dark', *P2(QA0 + 0.3, QB1), *P2(QA1 - 0.3, QB1), 3, z, 2.0, h, shape='round', depth=0.4)
for k, (a0, a1, b0, b1) in enumerate(((QA0 + 0.3, QA1 - 0.3, (QB0 + QB1) / 2 - 0.7, (QB0 + QB1) / 2 + 0.7), ((QA0 + QA1) / 2 - 0.7, (QA0 + QA1) / 2 + 0.7, QB0 + 0.3, QB1 - 0.3))):
    slab(f'cloisterWalk{k}', M['cuPave'], [PL.xy(*p) for p in rect(a0, a1, b0, b1)], G - 0.003, G + 0.06 * S, margin=0.03, ground=False)
fx, fy = P2((QA0 + QA1) / 2, (QB0 + QB1) / 2)
lathe('fountain', M['cuTrim'], [(1.3 * S, 0.0), (1.3 * S, 0.6 * S), (1.1 * S, 0.6 * S), (1.1 * S, 0.3 * S), (0.25 * S, 0.3 * S), (0.25 * S, 1.3 * S),
                                (0.0, 1.3 * S)], PL.p(fx, fy, 0.0), segs=24)

# ------------------------------------------------------------------ the Third Order chapel: cream walls, its carved front and belfry gable, vault and dome
TOA, TOB0, TOB1, TOH = -26.0, 0.0, 22.0, 10.0
K.solid('cream', rect(TOA - 4.0, TOA + 4.0, TOB0, TOB1), -0.2, TOH)
K.band('stone', rect(TOA - 4.0, TOA + 4.0, TOB0, TOB1), -0.1, 0.8, 0.1)
K.cornice('trim', rect(TOA - 4.0, TOA + 4.0, TOB0, TOB1), TOH - 0.4, out=0.3, h=0.45)
K.side_prism('lime', *P2(TOA, (TOB0 + 0.5 + 15.5) / 2), *N2(1.0, 0.0), 15.0, arc(3.7, TOH - 0.05, 1.5))
K.dome(*P2(TOA, 18.2), TOH, 3.0, 2.8, M['cuLime'], ribs=8, rib_mat=M['cuTrim'], drum=2.2, drum_mat=M['cuCream'], cornice_mat=M['cuTrim'],
       drum_windows=6, lantern_mat=M['cuWhite'], finial='cross', finial_mat=M['cuIron'], name='thirdOrderDome')
gx, gy = P2(TOA, TOB0)
K.relief('cream', gx, gy, *nf, -0.6, 0.0, [(-4.0, TOH - 0.2), (4.0, TOH - 0.2), (4.0, TOH + 0.7), (2.8, TOH + 1.2), (1.8, TOH + 2.2), (1.8, TOH + 4.6),
                                            (0.0, TOH + 5.4), (-1.8, TOH + 4.6), (-1.8, TOH + 2.2), (-2.8, TOH + 1.2), (-4.0, TOH + 0.7)])
K.relief('trim', gx, gy, *nf, -0.7, 0.1, [(-4.1, TOH + 0.6), (-2.8, TOH + 1.1), (-1.9, TOH + 2.1), (-1.9, TOH + 4.6), (0.0, TOH + 5.45), (1.9, TOH + 4.6),
                                          (1.9, TOH + 2.1), (2.8, TOH + 1.1), (4.1, TOH + 0.6), (4.1, TOH + 0.9), (2.9, TOH + 1.4), (2.1, TOH + 2.3),
                                          (2.1, TOH + 4.75), (0.0, TOH + 5.7), (-2.1, TOH + 4.75), (-2.1, TOH + 2.3), (-2.9, TOH + 1.4), (-4.1, TOH + 0.9)])
K.window(*P2(TOA, TOB0), TOH + 2.4, 1.3, 1.8, *nf, shape='round', frame='trim', glass='dark', sill=False, bars=False)
K.turned_box('iron', *P2(TOA, TOB0 + 0.3), 0.16, 0.16, TOH + 5.3, TOH + 6.5, TH)
K.turned_box('iron', *P2(TOA, TOB0 + 0.3), 0.8, 0.16, TOH + 6.0, TOH + 6.15, TH)
K.portal(gx, gy, 0.0, 2.6, 4.8, *nf, orders=2, shape='round', frame='trim', inner='dark', door='door', step=0.2)
for u in (-3.2, -2.3, 2.3, 3.2):                                      # the paired columns of the carved front
    K.relief('trim', *P2(TOA + u, TOB0), *nf, 0.0, 0.28, [(-0.25, 0.4), (0.25, 0.4), (0.25, 8.8), (-0.25, 8.8)])
for z0, z1 in ((5.6, 6.0), (8.8, 9.2)):
    K.relief('trim', gx, gy, *nf, 0.0, 0.32, [(-3.6, z0), (3.6, z0), (3.6, z1), (-3.6, z1)])
K.window(gx, gy, 6.6, 1.0, 1.7, *nf, shape='round', frame='trim', glass='dark', sill=True, bars=False)
for b in (5.0, 10.0):
    K.window(*P2(TOA - 4.0, b), 6.4, 1.0, 2.0, *nn, shape='round', frame='trim', glass='dark', sill=True, bars=False)

# ------------------------------------------------------------------ the atrium wall with its merlons, the gate on the church's axis, the atrial cross
GA0, GA1 = 2.0, 10.0
WALL_SEGS = [((AT[0][0], AT[0][1]), (GA0, AT[0][1])), ((GA1, AT[1][1]), AT[1])] + [(AT[i], AT[(i + 1) % len(AT)]) for i in range(1, len(AT))]
for (a0, b0), (a1, b1) in WALL_SEGS:
    L = math.hypot(a1 - a0, b1 - b0)
    ang = math.atan2(b1 - b0, a1 - a0)
    K.turned_box('stone', *P2((a0 + a1) / 2, (b0 + b1) / 2), L + 0.8, 0.8, -0.2, 3.2, ang + TH)
    K.turned_box('trim', *P2((a0 + a1) / 2, (b0 + b1) / 2), L + 0.9, 0.95, 3.1, 3.3, ang + TH)
    merlons([(a0, b0), (a1, b1)], 3.3, closed=False, w=0.7, gap=0.8, h=0.8, d=0.45, inset=0.0)
K.solid('stone', rect(GA0, GA1, -32.0, -30.0), -0.2, 6.6)
K.cornice('trim', rect(GA0, GA1, -32.0, -30.0), 6.2, out=0.25, h=0.4)
merlons([(GA0, -32.0), (GA1, -32.0), (GA1, -30.0), (GA0, -30.0)], 6.6, w=0.7, gap=0.8, h=0.8, d=0.45, inset=0.25)
for bb, nv in ((-32.0, nf), (-30.0, N2(0.0, 1.0))):
    K.portal(*P2((GA0 + GA1) / 2, bb), 0.0, 3.6, 5.0, *nv, orders=1, shape='round', frame='trim', inner='dark', door='dark', step=0.2)
XA, XB = -19.0, 1.0
K.solid('stone', rect(XA - 1.1, XA + 1.1, XB - 1.1, XB + 1.1), -0.2, 0.6)
K.solid('stone', rect(XA - 0.8, XA + 0.8, XB - 0.8, XB + 0.8), 0.6, 1.6)
K.turned_box('stone', *P2(XA, XB), 0.45, 0.45, 1.6, 5.6, TH)
K.turned_box('stone', *P2(XA, XB), 0.45, 2.2, 4.3, 4.75, TH)

# ------------------------------------------------------------------ the town beyond the street: painted houses facing it behind, gardens where the tile is narrow
LIM = 1.40 / S
HOUSE_ROLES = ['h0', 'h1', 'h2', 'h3', 'h4', 'h5']
GARDENS = []


def ccw(poly):
    area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1]))
    return poly if area > 0 else poly[::-1]


def house(f0, f1, n, d, r_):
    na, nb = n
    poly = ccw([f0, f1, (f1[0] + na * d, f1[1] + nb * d), (f0[0] + na * d, f0[1] + nb * d)])
    h = r_.choice((4.6, 5.0, 5.4, 7.2, 7.8))
    role = r_.choice(HOUSE_ROLES)
    out = [P2(*q) for q in poly]
    K.solid(role, out, -0.2, h)
    K.band('stone', out, -0.1, 0.6, 0.06)
    K.cornice('trim', out, h - 0.35, out=0.2, h=0.35)
    K.solid(r_.choice(('brick', 'lime')), [P2(*q) for q in offset(poly, -0.3)[0]], h - 0.05, h + 0.08)
    w = math.hypot(f1[0] - f0[0], f1[1] - f0[1])
    nfr = N2(-na, -nb)
    count = max(2, int(w / 2.4))
    door = r_.randrange(count)
    for k in range(count):
        t = (k + 0.5) / count
        x, y = P2(f0[0] + (f1[0] - f0[0]) * t, f0[1] + (f1[1] - f0[1]) * t)
        if k == door:
            K.window(x, y, 0.0, 1.3, 2.6, *nfr, shape='rect', frame='trim', glass='door', sill=False, bars=False)
        else:
            K.window(x, y, 1.0, 1.1, 1.7, *nfr, shape='rect', frame='trim', glass='glass', sill=True, bars=True)
        if h > 7.0:
            K.window(x, y, 4.3, 1.0, 1.6, *nfr, shape='rect', frame='trim', glass='glass', sill=True, bars=False)
    for u in range(int(w // 2) + 1):                                    # keep the trees off it
        for v in range(int(d // 2) + 1):
            t, e = min(1.0, (u + 0.5) * 2.0 / w), min(d, (v + 0.5) * 2.0)
            land.occupy(*PL.xy(*P2(f0[0] + (f1[0] - f0[0]) * t + na * e, f0[1] + (f1[1] - f0[1]) * t + nb * e)), 2.0 * S)


def terrace(i, seed):
    """Houses along the outer side of the street's edge i, their fronts to it; a garden where the tile is too narrow."""
    r_ = random.Random(seed)
    (a0, b0), (a1, b1) = OUT[i], OUT[(i + 1) % len(OUT)]
    na, nb = NRM[i]
    L = math.hypot(a1 - a0, b1 - b0)
    ua, ub = (a1 - a0) / L, (b1 - b0) / L
    s = 0.5
    while s < L - 3.0:
        w = min(r_.uniform(6.0, 8.5), L - 0.5 - s)
        f0, f1 = (a0 + ua * s, b0 + ub * s), (a0 + ua * (s + w), b0 + ub * (s + w))
        d = 9.0
        while d >= 4.5 and max(math.hypot(q[0] + na * d + OA, q[1] + nb * d + OB) for q in (f0, f1)) > LIM:
            d -= 0.5
        if d < 4.5 or w < 4.0:
            GARDENS.append(((f0[0] + f1[0]) / 2 + na * 3.0, (f0[1] + f1[1]) / 2 + nb * 3.0, 3.0))
        else:
            house(f0, f1, (na, nb), d, r_)
        s += w


for i, seed in ((2, 3621), (3, 3622), (4, 3623)):                   # the right, back-right and back: fronts to the camera
    terrace(i, seed)

# ------------------------------------------------------------------ trees: big atrium trees in groups, a jacaranda, the orchard, the cloister's orange trees
KEEP = [(CA0 - 4.0, CA1, CB0, 29.5), (TA0, TA1, TB0, TB1), (OC[0] - 2.5, OC[1], OC[2], OC[3]), (RA0, RA1, RB0, RB1), (TOA - 4.0, TOA + 4.0, TOB0, TOB1)] + WALKS


def keep_d(a, b):
    """How far a spot is from the buildings, the walks and the atrium wall (metres)."""
    d = min(max(a0 - a, a - a1, b0 - b, b - b1) for a0, a1, b0, b1 in KEEP)
    for (a0, b0), (a1, b1) in zip(AT, AT[1:] + AT[:1]):
        L2 = (a1 - a0) ** 2 + (b1 - b0) ** 2
        t = max(0.0, min(1.0, ((a - a0) * (a1 - a0) + (b - b0) * (b1 - b0)) / L2))
        d = min(d, math.hypot(a - a0 - t * (a1 - a0), b - b0 - t * (b1 - b0)))
    return min(d, math.hypot(a - XA, b - XB) - 1.5)


def inside_atrium(a, b):
    c = False
    for (a0, b0), (a1, b1) in zip(AT, AT[1:] + AT[:1]):
        if (b0 > b) != (b1 > b) and a < a0 + (b - b0) * (a1 - a0) / (b1 - b0):
            c = not c
    return c


def clumps_of(groups):
    def mask(x, y):
        a, b = plan(x / S, y / S)
        if not inside_atrium(a, b):
            return -1.0
        return min(max(r - math.hypot(a - ga, b - gb) for ga, gb, r in groups) / 2.0, (keep_d(a, b) - 1.8) / 3.0)
    return mask


BIG = [(-17.0, -27.0, 4.5), (-6.0, -27.0, 3.2), (-31.0, -9.0, 2.8), (-14.0, 22.0, 5.0), (-19.0, 18.0, 3.0), (-8.0, 28.5, 3.0), (23.0, 26.5, 4.5),
       (-30.5, 26.0, 3.0)]
JACARANDA = [(26.5, -15.0, 5.0)]
wood(land, clumps_of(BIG), kind='broadleaf', size=0.1, density=1.0, cap=34, seed=3612, gaps=0.0, colours=('#3f7a35', '#4b8a3c', '#376d30'))
wood(land, clumps_of(JACARANDA), kind='broadleaf', size=0.085, density=1.0, cap=7, seed=3613, gaps=0.0, colours=('#8e7cc3', '#7f6db5', '#9a8acb'))


def beyond(a, b):
    """How far beyond the street's outer edge a spot lies (metres; negative on the street or inside)."""
    if inside_atrium(a, b):
        return -1.0
    d = 1e9
    for (a0, b0), (a1, b1) in zip(AT, AT[1:] + AT[:1]):
        L2 = (a1 - a0) ** 2 + (b1 - b0) ** 2
        t = max(0.0, min(1.0, ((a - a0) * (a1 - a0) + (b - b0) * (b1 - b0)) / L2))
        d = min(d, math.hypot(a - a0 - t * (a1 - a0), b - b0 - t * (b1 - b0)))
    return d - STREET_W


OUTER = [(-16.0, -40.0, 4.0), (17.0, -39.0, 3.5), (-40.5, -8.0, 4.0), (-40.0, 10.0, 3.5), (-30.0, -30.0, 3.0), (-31.0, 30.0, 2.5)] + GARDENS


def gardens(x, y):
    a, b = plan(x / S, y / S)
    return min(max(r - math.hypot(a - ga, b - gb) for ga, gb, r in OUTER) / 2.0, (beyond(a, b) - 1.2) / 2.0)


def verges(x, y):
    a, b = plan(x / S, y / S)
    return beyond(a, b) - 0.8


wood(land, gardens, kind='broadleaf', size=0.09, density=1.0, cap=40, seed=3616, gaps=0.0, colours=('#3f7a35', '#4b8a3c', '#376d30'))
grass_drifts(land, verges, size=0.024, density=1.0, cap=200, seed=3617, colours=('#4a7530', '#557f36', '#41692b'))


def oranges(x, y):
    a, b = plan(x / S, y / S)
    if not (QA0 + 1.2 < a < QA1 - 1.2 and QB0 + 1.2 < b < QB1 - 1.2):
        return -1.0
    if abs(a - (QA0 + QA1) / 2) < 1.6 or abs(b - (QB0 + QB1) / 2) < 1.6:
        return -1.0
    return 1.0


wood(None, oranges, kind='broadleaf', size=0.045, density=1.0, cap=8, seed=3614, gaps=0.0, colours=('#3f7a35', '#4b8a3c', '#376d30'))

# ------------------------------------------------------------------ people: in the forecourt, on the gate walk, before the open chapel
SPOTS = []
for _ in range(4000):
    if len(SPOTS) >= 14:
        break
    a, b = rng.uniform(-24.0, 21.0), rng.uniform(-31.0, 11.0)
    ok = (-23.5 < a < 20.5 and -21.0 < b < -17.0) or (4.0 < a < 8.0 and -30.0 < b < -22.0) or (-15.0 < a < -13.2 and -8.5 < b < 10.5)
    if not ok:
        continue
    x, y = P2(a, b)
    if any(math.hypot(x - p, y - q) < 2.4 for p, q, _z in SPOTS):
        continue
    SPOTS.append((x, y, 0.06))
K.people(SPOTS, PL.people_scale(1.5), seed=3615)

roles = {'stone': M['cuStone'], 'lime': M['cuLime'], 'white': M['cuWhite'], 'cream': M['cuCream'], 'trim': M['cuTrim'], 'brick': M['cuBrick'],
         'door': M['cuDoor'], 'h0': M['cuH0'], 'h1': M['cuH1'], 'h2': M['cuH2'], 'h3': M['cuH3'], 'h4': M['cuH4'], 'h5': M['cuH5'],
         'dark': M['cuDark'], 'glass': M['cuGlass'], 'iron': M['cuIron']}
K.build(roles)
render('popocatepetl-monasteries-cuernavaca')
