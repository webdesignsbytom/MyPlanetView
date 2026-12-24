# Jesuit Block and Estancias of Cordoba (Argentina), shown by the Estancia de Santa Catalina, built to the
# HQ standard (hq.py, parts.py, scenery.py), laid out in metres in a frame turned so the church's front
# faces the camera (a across, b back from the front). The white Baroque church: its front between two
# bell towers with their belfries and cupolas, the curving gable over the portal, the barrel-vaulted
# nave and transepts in white lime and the dome on its drum over the crossing; before it the walled
# forecourt with its arched gate; beside it the Jesuits' residence, single-storey ranges with tile
# roofs round a cloister with arcaded galleries and a well; the track to the gate, the hill country of
# grass and algarrobo trees round it, people in the forecourt.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood

setup(base=False)
rng = random.Random(3511)
PL = Plan(1.494 / 33.2)
S = PL.S
K = Kit(PL)

TH = math.radians(-22.0)                                              # the church's front to the camera, a little turned
CT, SN = math.cos(TH), math.sin(TH)
OA, OB = -8.25, 0.75                                                  # the church and residence centred on the tile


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


# ------------------------------------------------------------------ materials
M['scWhite'] = cavity(material('scWhite', '#f6f4ee', 0.86, vary='#eeebe2', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['scLime'] = material('scLime', '#f1eee6', 0.8, vary='#e7e3d8', vary_scale=1.0 / (2.0 * S))
M['scTrim'] = material('scTrim', '#e3dac6', 0.8)
M['scTile'] = material('scTile', '#b4613f', 0.85, vary='#a25638', vary_scale=1.0 / (1.2 * S), bump=0.4, bump_scale=1.0 / (0.12 * S))
M['scGravel'] = material('scGravel', '#c9b48e', 0.92, vary='#bea984', vary_scale=1.0 / (1.0 * S), bump=0.3, bump_scale=1.0 / (0.1 * S))
M['scDoor'] = boarded(material('scDoor', '#5a3b22', 0.75), 0.3 * S, strength=0.3, gap=0.3)
M['scDark'] = material('scDark', '#2b2826', 0.95)
M['scGlass'] = material('scGlass', '#38434a', 0.35)
M['scIron'] = material('scIron', '#2f3133', 0.5, metallic=0.6)
M['scStone'] = material('scStone', '#b9b09f', 0.85)

# ------------------------------------------------------------------ the ground: the hill country's grass, the track and the yards
KEEP = [(-10.5, 10.5, -8.0, 25.5), (-15.0, 15.0, -23.5, -6.0), (9.5, 31.0, -12.0, 22.0), (-3.5, 3.5, -60.0, -22.0)]


def keep_d(a, b):
    """How far a spot lies outside the buildings, yards and track, metres (negative inside)."""
    return min(max(a0 - a, a - a1, b0 - b, b - b1) for a0, a1, b0, b1 in KEEP)


def hills(x, y):
    """Gentle hill country rising away from the estancia and easing down again inside the rim."""
    a, b = plan(x / S, y / S)
    rise = sst(3.0, 14.0, keep_d(a, b)) * (2.0 + 1.0 * math.sin(a * 0.19 + 0.7) * math.cos(b * 0.17 - 0.4))
    return rise * (1.0 - sst(1.18, 1.42, math.hypot(x, y))) * S


land = Land(base=hills, grass=('#6a9441', '#759e47'), earth='#5f8a3b', cut='#5a8338')
land.build()
slab('track', M['scGravel'], [PL.xy(*p) for p in rect(-2.6, 2.6, -60.0, -22.4)], G - 0.004, G + 0.03 * S, margin=0.03, ground=False)
slab('walk', M['scGravel'], [PL.xy(*p) for p in rect(-1.8, 1.8, -21.6, -6.6)], G - 0.004, G + 0.03 * S, margin=0.03, ground=False)
slab('yard', M['scGravel'], [PL.xy(*p) for p in rect(10.5, 30.0, -11.0, -2.0)], G - 0.004, G + 0.03 * S, margin=0.03, ground=False)

# ------------------------------------------------------------------ the church: nave and transepts, vaulted in white lime, the dome over the crossing
NA, NB0, NB1 = 5.0, -6.0, 24.0                                        # the nave's half-width, its front and back
TB0, TB1, TAH = 12.0, 20.0, 9.5                                       # the transepts
K.solid('white', rect(-NA, NA, NB0, NB1), -0.2, 10.0)
K.solid('white', rect(-TAH, TAH, TB0, TB1), -0.2, 10.0)
for outline in (rect(-NA, NA, NB0, NB1), rect(-TAH, TAH, TB0, TB1)):
    K.cornice('trim', outline, 9.6, out=0.3, h=0.45)
    K.band('trim', outline, -0.1, 0.7, 0.06)
K.side_prism('lime', *P2(0.0, (NB0 + 0.2 + NB1) / 2), *N2(1.0, 0.0), NB1 - NB0 - 0.2, arc(NA + 0.3, 9.95, 3.0))
K.side_prism('lime', *P2(0.0, (TB0 + TB1) / 2), *N2(0.0, 1.0), 2 * TAH, arc((TB1 - TB0) / 2 + 0.3, 9.95, 2.7))
CX, CY = 0.0, (TB0 + TB1) / 2
drum = [P2(CX + 4.0 * math.cos(math.radians(22.5 + 45 * k)), CY + 4.0 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
K.solid('white', drum, 10.5, 14.2)
K.cornice('trim', drum, 13.8, out=0.3, h=0.45)
for k in range(8):
    t = math.radians(45 * k)
    ap = 4.0 * math.cos(math.radians(22.5))
    K.window(*P2(CX + ap * math.cos(t), CY + ap * math.sin(t)), 11.4, 0.9, 1.8, *N2(math.cos(t), math.sin(t)), shape='round', frame='trim', glass='glass',
             sill=False, bars=False)
K.dome(*P2(CX, CY), 14.2, 4.0, 3.8, M['scLime'], ribs=8, rib_mat=M['scTrim'], lantern_mat=M['scWhite'], finial='cross', finial_mat=M['scIron'], name='crossingDome')
for sa in (-1.0, 1.0):                                                # the nave's side windows
    for b in (1.0, 6.0, 22.0):
        K.window(*P2(sa * NA, b), 6.2, 1.2, 2.2, *N2(sa, 0.0), shape='round', frame='trim', glass='glass', sill=True, bars=False)
    K.window(*P2(sa * TAH, CY), 5.8, 1.4, 2.6, *N2(sa, 0.0), shape='round', frame='trim', glass='glass', sill=True, bars=False)

# the front: the curving gable over the portal, between the two towers
nf = N2(0.0, -1.0)
fx, fy = P2(0.0, NB0)
GABLE = [(-5.0, 0.0), (5.0, 0.0), (5.0, 10.6), (4.3, 11.4), (3.6, 11.6), (3.0, 12.3), (2.6, 13.4), (1.8, 14.1), (1.1, 15.2), (0.0, 16.2), (-1.1, 15.2),
         (-1.8, 14.1), (-2.6, 13.4), (-3.0, 12.3), (-3.6, 11.6), (-4.3, 11.4), (-5.0, 10.6)]
K.relief('white', fx, fy, *nf, -0.1, 0.5, GABLE)
OUTER = [(u * 1.04, z + 0.25) for u, z in GABLE[2:]]
INNER = [(u * 0.96, z - 0.1) for u, z in GABLE[2:]]
K.relief('trim', fx, fy, *nf, 0.5, 0.65, OUTER + list(reversed(INNER)))
for u in (-4.6, -2.3, 2.3, 4.6):
    K.relief('trim', fx, fy, *nf, 0.5, 0.72, [(u - 0.3, 0.0), (u + 0.3, 0.0), (u + 0.3, 10.2), (u - 0.3, 10.2)])
K.relief('trim', fx, fy, *nf, 0.5, 0.8, [(-5.1, 6.6), (5.1, 6.6), (5.1, 7.1), (-5.1, 7.1)])
K.relief('trim', fx, fy, *nf, 0.5, 0.85, [(-5.15, 10.1), (5.15, 10.1), (5.15, 10.6), (-5.15, 10.6)])
K.portal(*P2(0.0, NB0 - 0.5), 0.0, 3.0, 5.2, *nf, orders=2, shape='round', frame='trim', inner='dark', door='door', step=0.3)
K.window(*P2(0.0, NB0 - 0.5), 7.6, 1.5, 2.4, *nf, shape='round', frame='trim', glass='glass', sill=True, bars=False)
K.window(*P2(0.0, NB0 - 0.5), 12.2, 1.0, 1.2, *nf, shape='round', frame='trim', glass='dark', sill=False, bars=False)
for u in (-3.45, 3.45):
    K.window(*P2(u, NB0 - 0.5), 2.0, 0.9, 2.4, *nf, shape='round', frame='trim', glass='dark', sill=False, bars=False)
x, y = P2(0.0, NB0 - 0.3)
K.turned_box('iron', x, y, 0.22, 0.22, 16.1, 17.5, TH)
K.turned_box('iron', x, y, 1.0, 0.22, 16.85, 17.1, TH)

for sa in (-1.0, 1.0):                                                # the bell towers
    a0, a1 = (-9.2, -NA) if sa < 0 else (NA, 9.2)
    am, bm_ = (a0 + a1) / 2, NB0 - 0.6 + 2.1
    T = rect(a0, a1, NB0 - 0.6, NB0 + 3.6)
    K.solid('white', T, -0.2, 12.5)
    K.band('trim', T, -0.1, 0.7, 0.06)
    K.cornice('trim', T, 12.1, out=0.35, h=0.5)
    K.window(*P2(am, NB0 - 0.6), 7.0, 0.8, 1.6, *nf, shape='round', frame='trim', glass='dark', sill=True, bars=False)
    U = rect(am - 1.7, am + 1.7, bm_ - 1.7, bm_ + 1.7)
    K.solid('white', U, 12.5, 17.0)
    K.cornice('trim', U, 16.6, out=0.3, h=0.45)
    for na, nb in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
        K.window(*P2(am + 1.7 * na, bm_ + 1.7 * nb), 13.2, 1.3, 2.6, *N2(na, nb), shape='round', frame='trim', glass='dark', sill=False, bars=False)
    for ca, cb in ((-1.55, -1.55), (1.55, -1.55), (-1.55, 1.55), (1.55, 1.55)):
        lathe(f'pinnacle{int(sa)}{int(ca)}{int(cb)}', M['scWhite'], [(0.32 * S, 0.0), (0.32 * S, 0.3 * S), (0.2 * S, 0.5 * S), (0.3 * S, 0.8 * S), (0.0, 1.3 * S)],
              PL.p(*P2(am + ca, bm_ + cb), 17.0), segs=12, smooth=True)
    oct_ = [P2(am + 1.25 * math.cos(math.radians(22.5 + 45 * k)), bm_ + 1.25 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    K.solid('white', oct_, 17.0, 18.0)
    K.dome(*P2(am, bm_), 18.0, 1.4, 1.9, M['scLime'], ribs=8, rib_mat=M['scTrim'], lantern_mat=M['scWhite'], finial='cross', finial_mat=M['scIron'],
           name=f'towerCupola{int(sa)}')

# ------------------------------------------------------------------ the walled forecourt and its arched gate
FB = -22.0
WALLS = [(-14.0, -2.8, FB - 0.5, FB, 'a'), (2.8, 14.0, FB - 0.5, FB, 'a'), (-14.5, -14.0, FB - 0.5, NB0 - 0.6, 'b'), (14.0, 14.5, FB - 0.5, NB0 - 0.6, 'b'),
         (-14.0, -9.2, NB0 - 1.1, NB0 - 0.6, 'a'), (9.2, 14.0, NB0 - 1.1, NB0 - 0.6, 'a')]
for a0, a1, b0, b1, run in WALLS:
    K.solid('white', rect(a0, a1, b0, b1), -0.2, 2.4)
    nn, L = (N2(0.0, 1.0), a1 - a0) if run == 'a' else (N2(1.0, 0.0), b1 - b0)
    K.side_prism('trim', *P2((a0 + a1) / 2, (b0 + b1) / 2), *nn, L, [(-0.4, 2.35), (0.4, 2.35), (0.0, 2.75)])
K.solid('white', rect(-2.8, 2.8, FB - 0.7, FB + 0.3), -0.2, 4.8)
gx, gy = P2(0.0, FB - 0.7)
ng = N2(0.0, -1.0)
K.relief('white', gx, gy, *ng, -0.3, 0.0, [(-2.8, 4.7), (2.8, 4.7), (2.8, 5.0), (1.8, 5.3), (1.2, 6.0), (0.0, 6.5), (-1.2, 6.0), (-1.8, 5.3), (-2.8, 5.0)])
K.relief('trim', gx, gy, *ng, 0.0, 0.15, [(-2.9, 4.6), (2.9, 4.6), (2.9, 4.9), (-2.9, 4.9)])
K.portal(*P2(0.0, FB - 0.75), 0.0, 2.4, 3.6, *ng, orders=1, shape='round', frame='trim', inner='dark', door='dark', step=0.2)
x, y = P2(0.0, FB - 0.7)
K.turned_box('iron', x, y, 0.16, 0.16, 6.4, 7.3, TH)
K.turned_box('iron', x, y, 0.7, 0.16, 6.85, 7.0, TH)

# ------------------------------------------------------------------ the residence: four ranges round the cloister, arcaded galleries within
RA0, RA1, RB0, RB1, DEP, RH = 10.5, 30.0, -2.0, 21.0, 6.0, 5.0
RANGES = [(RA0, RA1, RB0, RB0 + DEP, 'a'), (RA0, RA1, RB1 - DEP, RB1, 'a'), (RA1 - DEP, RA1, RB0 + DEP, RB1 - DEP, 'b'), (RA0, RA0 + DEP, RB0 + DEP, RB1 - DEP, 'b')]
for a0, a1, b0, b1, run in RANGES:
    K.solid('white', rect(a0, a1, b0, b1), -0.2, RH)
    K.band('trim', rect(a0, a1, b0, b1), -0.1, 0.6, 0.05)
    if run == 'a':
        K.side_prism('tile', *P2((a0 + a1) / 2, (b0 + b1) / 2), *N2(0.0, -1.0), a1 - a0 + 0.5, [(-DEP / 2 - 0.6, RH - 0.1), (DEP / 2 + 0.6, RH - 0.1), (0.0, RH + 2.1)])
    else:
        K.side_prism('tile', *P2((a0 + a1) / 2, (b0 + b1) / 2), *N2(1.0, 0.0), b1 - b0, [(-DEP / 2 - 0.6, RH - 0.1), (DEP / 2 + 0.6, RH - 0.1), (0.0, RH + 2.1)])
for j in range(7):                                                    # the front range's windows and door
    u = RA0 + 1.4 + (RA1 - RA0 - 2.8) * (j + 0.5) / 7
    if j == 3:
        K.window(*P2(u, RB0), 0.0, 1.5, 2.8, *nf, shape='round', frame='trim', glass='door', sill=False, bars=False)
    else:
        K.window(*P2(u, RB0), 1.0, 1.1, 1.6, *nf, shape='rect', frame='trim', glass='glass', sill=True, bars=True)
K.row('dark', *P2(RA0 + DEP + 0.3, RB1 - DEP), *P2(RA1 - DEP - 0.3, RB1 - DEP), 5, 0.2, 1.9, 3.3, shape='round', depth=0.4)
K.row('dark', *P2(RA1 - DEP, RB1 - DEP - 0.3), *P2(RA1 - DEP, RB0 + DEP + 0.3), 4, 0.2, 1.9, 3.3, shape='round', depth=0.4)
slab('cloister', M['scGravel'], [PL.xy(*p) for p in rect(RA0 + DEP, RA1 - DEP, RB0 + DEP, RB1 - DEP)], G - 0.004, G + 0.03 * S, margin=0.03, ground=False)
wx, wy = P2((RA0 + RA1) / 2, (RB0 + RB1) / 2)
lathe('well', M['scStone'], [(0.9 * S, 0.0), (0.9 * S, 0.9 * S), (0.7 * S, 0.9 * S), (0.7 * S, 0.3 * S), (0.0, 0.3 * S)], PL.p(wx, wy, 0.0), segs=24)

# ------------------------------------------------------------------ the hill country: algarrobo groups and grass round the buildings, people in the forecourt
CLUMPS = [(-17.0, -1.0, 6.5), (-14.0, 17.0, 6.0), (3.0, 29.5, 5.5), (22.0, 27.5, 6.5), (31.5, -14.0, 6.0)]   # the algarrobo groups


def clumps(x, y):
    a, b = plan(x / S, y / S)
    return min(max(r - math.hypot(a - ca, b - cb) for ca, cb, r in CLUMPS) / 2.0, (keep_d(a, b) - 2.5) / 3.0)


wood(land, clumps, kind='broadleaf', size=0.09, density=1.0, cap=60, seed=3512, gaps=0.0, colours=('#5f7a35', '#6b8a3c', '#556e30'))
SPOTS = []
for _ in range(3000):
    if len(SPOTS) >= 10:
        break
    a, b = rng.uniform(-13.0, 28.0), rng.uniform(-26.0, -7.5)
    in_court = abs(a) < 13.0 and FB + 1.0 < b < NB0 - 1.5
    in_yard = RA0 + 0.5 < a < RA1 - 0.5 and -10.5 < b < -2.6
    on_track = abs(a) < 2.0 and b < FB - 1.5
    if not (in_court or in_yard or on_track):
        continue
    x, y = P2(a, b)
    if any(math.hypot(x - p, y - q) < 2.6 for p, q, _z in SPOTS):
        continue
    SPOTS.append((x, y, 0.03))
K.people(SPOTS, PL.people_scale(1.5), seed=3514)

roles = {'white': M['scWhite'], 'lime': M['scLime'], 'trim': M['scTrim'], 'tile': M['scTile'], 'door': M['scDoor'], 'dark': M['scDark'],
         'glass': M['scGlass'], 'iron': M['scIron']}
K.build(roles)
render('jesuit-block-and-estancias-of-cordoba')
