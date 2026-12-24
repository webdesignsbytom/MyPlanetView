# Flemish Beguinages (Bruges): the Begijnhof ten Wijngaarde, built to the HQ standard (hq.py, parts.py,
# scenery.py), laid out in metres in a frame turned so the court is seen corner-on (a, b its sides; the
# camera looks in from the open corner at -a, -b), so every front faces the camera. The great lawn under
# its tall trees, yellow with daffodils, a cobbled walk round it; down the far right side and across the
# back the whitewashed beguines' houses with their black-tarred plinths, dark red tile roofs, chimneys
# and here and there a stepped gable; at the back the church of Saint Elisabeth with its slate roof and
# ridge turret; the near sides closed by the low white wall with the stepped-gabled gatehouse, the
# street outside it, trees behind the houses, people on the walks.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood, grass_drifts

setup()
rng = random.Random(3011)
PL = Plan(1.494 / 38.0)
S = PL.S
K = Kit(PL)

TH = math.radians(13.0)                                               # the court corner-on to the camera
CT, SN = math.cos(TH), math.sin(TH)
OA, OB = -5.0, -5.0                                                   # the court's centre, brought towards the camera


def P2(a, b):
    a, b = a + OA, b + OB
    return (a * CT - b * SN, a * SN + b * CT)


def N2(na, nb):
    return (na * CT - nb * SN, na * SN + nb * CT)


def plan(x, y):
    return x * CT + y * SN - OA, -x * SN + y * CT - OB


def rect(a0, a1, b0, b1):
    return [P2(a0, b0), P2(a1, b0), P2(a1, b1), P2(a0, b1)]


def stepped(W, z0, rise, n=3, c=0.45):
    """A stepped gable's outline (u along the wall, z), W wide at z0, rising `rise` in n steps a side."""
    du, dz = (W / 2 - c) / n, rise / n
    right = []
    for i in range(n):
        u = W / 2 - i * du
        right += [(u, z0 + i * dz), (u, z0 + (i + 1) * dz)]
    left = [(-u, z) for u, z in reversed(right)][:-1]
    return [(-W / 2, z0)] + right + [(c, z0 + rise), (-c, z0 + rise)] + left


# ------------------------------------------------------------------ materials
M['bgWhite'] = cavity(material('bgWhite', '#f3f0e7', 0.86, vary='#ebe6da', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['bgWhite2'] = cavity(material('bgWhite2', '#ede6d6', 0.86, vary='#e4dccb', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['bgTrim'] = material('bgTrim', '#dcd6ca', 0.8)
M['bgTar'] = material('bgTar', '#2e2c2a', 0.9)
M['bgTile'] = material('bgTile', '#94452f', 0.85, vary='#833c29', vary_scale=1.0 / (1.2 * S), bump=0.4, bump_scale=1.0 / (0.12 * S))
M['bgSlate'] = material('bgSlate', '#4f565c', 0.7, vary='#475056', vary_scale=1.0 / (1.0 * S), bump=0.3, bump_scale=1.0 / (0.1 * S))
M['bgChurch'] = cavity(material('bgChurch', '#e0d4bb', 0.88, vary='#d6c9ae', vary_scale=1.0 / (2.0 * S)), 0.03, 0.6)
M['bgCobble'] = material('bgCobble', '#a39a8a', 0.92, vary='#968d7d', vary_scale=1.0 / (1.0 * S), bump=0.4, bump_scale=1.0 / (0.12 * S))
M['bgStreet'] = material('bgStreet', '#aea697', 0.9, vary='#a49c8c', vary_scale=1.0 / (2.0 * S))
M['bgBrick'] = material('bgBrick', '#7a4a36', 0.85)
M['bgWood'] = material('bgWood', '#5b3d27', 0.8)
M['bgDoor'] = boarded(material('bgDoor', '#3f5a40', 0.75), 0.3 * S, strength=0.3, gap=0.3)
M['bgDark'] = material('bgDark', '#2b2826', 0.95)
M['bgGlass'] = material('bgGlass', '#38434a', 0.35)
M['bgIron'] = material('bgIron', '#2f3133', 0.5, metallic=0.6)

# ------------------------------------------------------------------ the ground: the lawn (the turf), the cobbled walk round it, the street outside
Q = 15.0                                                              # the lawn's half-side
R0 = Q + 3.5                                                          # the walk's outer edge: the house fronts, the church, the wall
R1 = R0 + 7.5                                                         # the houses' backs
for a0, a1, b0, b1 in ((-R0, R0, -R0, -Q), (-R0, R0, Q, R0), (-R0, -Q, -Q, Q), (Q, R0, -Q, Q)):
    slab(f'walk{a0:.0f}{b0:.0f}', M['bgCobble'], [PL.xy(*p) for p in rect(a0, a1, b0, b1)], G - 0.003, G + 0.1 * S, margin=0.03, ground=False)
for a0, a1, b0, b1 in ((-R0 - 7.5, -R0 - 0.5, -R0 - 7.5, 60.0), (-R0 - 0.5, 60.0, -R0 - 7.5, -R0 - 0.5)):
    slab(f'street{a0:.0f}', M['bgStreet'], [PL.xy(*p) for p in rect(a0, a1, b0, b1)], G - 0.004, G + 0.025 * S, margin=0.03, ground=False)
K.band('trim', rect(-Q, Q, -Q, Q), 0.0, 0.22, 0.25)                    # the kerb round the lawn

# ------------------------------------------------------------------ the church of Saint Elisabeth across the back (+b), its long side to the lawn
CA0, CA1 = -12.0, 5.0
CB0, CB1 = R0, R0 + 8.0
CBM = (CB0 + CB1) / 2
K.solid('church', rect(CA0, CA1, CB0, CB1), -0.2, 9.0)
K.band('trim', rect(CA0, CA1, CB0, CB1), -0.1, 0.6, 0.08)
x, y = P2((CA0 + CA1) / 2, CBM)
K.side_prism('slate', x, y, *N2(0.0, -1.0), CA1 - CA0 - 0.3, [(-4.6, 8.9), (4.6, 8.9), (0.0, 14.4)])
for ea, na in ((CA0, -1.0), (CA1, 1.0)):                              # the gables, coped above the roof
    K.relief('church', *P2(ea, CBM), *N2(na, 0.0), -0.3, 0.0, [(-4.0, 8.5), (4.0, 8.5), (4.0, 9.8), (0.4, 15.0), (-0.4, 15.0), (-4.0, 9.8)])
    K.relief('trim', *P2(ea, CBM), *N2(na, 0.0), 0.0, 0.15, [(-4.15, 9.7), (-4.15, 10.05), (-0.45, 15.25), (0.45, 15.25), (4.15, 10.05), (4.15, 9.7),
                                                              (0.4, 14.95), (-0.4, 14.95)])
nw = N2(-1.0, 0.0)
K.portal(*P2(CA0, CBM), 0.0, 2.4, 4.2, *nw, orders=2, shape='pointed', frame='trim', inner='dark', door='door', step=0.3)
K.window(*P2(CA0, CBM), 5.0, 2.2, 3.4, *nw, shape='pointed', frame='trim', glass='glass', sill=True, bars=False)
K.window(*P2(CA0, CBM), 10.6, 1.0, 1.6, *nw, shape='round', frame='trim', glass='dark', sill=False, bars=False)
ns = N2(0.0, -1.0)
for k in range(5):                                                    # buttresses and tall windows down the lawn side
    ab = CA0 + 0.5 + (CA1 - CA0 - 1.0) * k / 4
    x, y = P2(ab, CB0 - 0.5)
    K.turned_box('church', x, y, 0.8, 1.0, -0.2, 6.6, TH)
    x, y = P2(ab, CB0 - 0.3)
    K.turned_box('church', x, y, 0.8, 0.6, 6.6, 8.2, TH)
    if k < 4:
        am = ab + (CA1 - CA0 - 1.0) / 8
        K.window(*P2(am, CB0), 2.2, 1.6, 5.2, *ns, shape='pointed', frame='trim', glass='glass', sill=True, bars=False)
TA = CA0 + 3.2                                                        # the ridge turret, slate-hung, with its spire
oct_ = [P2(TA + 1.1 * math.cos(math.radians(22.5 + 45 * k)), CBM + 1.1 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
K.solid('slate', oct_, 13.0, 16.0)
for k in range(0, 8, 2):
    t = math.radians(45 * k)
    ap = 1.1 * math.cos(math.radians(22.5))
    K.window(*P2(TA + ap * math.cos(t), CBM + ap * math.sin(t)), 14.0, 0.45, 1.3, *N2(math.cos(t), math.sin(t)), shape='round', frame='trim', glass='dark',
             sill=False, bars=False)
K.spire(*P2(TA, CBM), 16.0, 1.25, 5.2, M['bgSlate'], sides=8, finial='cross', finial_mat=M['bgIron'], name='turretSpire')


# ------------------------------------------------------------------ the beguines' houses: down the right side (+a, fronts to -a) and across the back (+b, fronts to -b)
def house(a0, a1, b0, b1, face, h, k, gable):
    """A whitewashed house; face 'a' fronts -a (its front at a0), 'b' fronts -b (its front at b0).
    gable: a stepped gable to the lawn, the roof's ridge running back from it."""
    role = 'white' if k % 4 != 2 else 'white2'
    K.solid(role, rect(a0, a1, b0, b1), -0.2, h)
    K.band('tar', rect(a0, a1, b0, b1), -0.1, 0.55, 0.04)
    ac, bc = (a0 + a1) / 2, (b0 + b1) / 2
    if face == 'a':
        n, W, D = N2(-1.0, 0.0), b1 - b0, a1 - a0
        front = lambda u: (a0, b0 + u)
        along, ends = N2(0.0, 1.0), ((ac, b0, N2(0.0, -1.0)), (ac, b1, N2(0.0, 1.0)))
    else:
        n, W, D = N2(0.0, -1.0), a1 - a0, b1 - b0
        front = lambda u: (a0 + u, b0)
        along, ends = N2(1.0, 0.0), ((a0, bc, N2(-1.0, 0.0)), (a1, bc, N2(1.0, 0.0)))
    cx, cy = P2(ac, bc)
    if not gable:
        rise = 0.9 * (D / 2 + 0.4)
        K.side_prism('tile', cx, cy, *n, W + 0.3, [(-D / 2 - 0.4, h - 0.1), (D / 2 + 0.4, h - 0.1), (0.0, h + rise)])
        for ea, eb, ne in ends:
            K.relief(role, *P2(ea, eb), *ne, -0.3, 0.0, [(-D / 2, h - 0.1), (D / 2, h - 0.1), (0.0, h + rise - 0.45)])
        ca, cb = (ac, b0 + 1.2) if face == 'a' else (a0 + 1.2, bc)
        x, y = P2(ca, cb)
        K.turned_box('brick', x, y, 0.8, 0.8, h + rise - 1.2, h + rise + 0.9, TH)
        K.turned_box('tar', x, y, 0.95, 0.95, h + rise + 0.9, h + rise + 1.05, TH)
    else:
        rise = 0.75 * W
        K.side_prism('tile', cx, cy, *along, D - 0.1, [(-W / 2 - 0.2, h - 0.1), (W / 2 + 0.2, h - 0.1), (0.0, h + rise - 0.6)])
        K.relief(role, *P2(*front(W / 2)), *n, -0.35, 0.05, stepped(W, h - 0.1, rise))
        K.window(*P2(*front(W / 2)), h + 0.7, 0.8, 1.3, *n, shape='rect', frame='trim', glass='glass', sill=True, bars=False)
    nb = max(2, int(round(W / 2.3)))
    for j in range(nb):
        pa, pb = front(W * (j + 0.5) / nb)
        if j == 1:
            K.window(*P2(pa, pb), 0.0, 1.1, 2.3, *n, shape='rect', frame='trim', glass='door', sill=False, bars=False)
        else:
            K.window(*P2(pa, pb), 0.9, 1.1, 1.5, *n, shape='rect', frame='trim', glass='glass', sill=True, bars=False)
        K.window(*P2(pa, pb), 3.2, 1.0, 1.3, *n, shape='rect', frame='trim', glass='glass', sill=True, bars=False)


k = 0
b = -R0
while b < R1 - 0.5:                                                   # the right side
    W = rng.uniform(5.4, 7.2)
    if R1 - (b + W) < 4.6:
        W = R1 - b
    house(R0, R1, b, b + W, 'a', rng.choice((5.2, 5.6, 6.0)), k, k % 3 == 1 and W < 7.3)
    k += 1
    b += W
for a0, a1 in ((CA1 + 1.0, 12.2), (12.2, R0)):                        # the back, right of the church
    house(a0, a1, R0, R1, 'b', rng.choice((5.2, 5.6, 6.0)), k, k % 3 == 1)
    k += 1
house(-R0, CA0 - 0.5, R0, R1, 'b', 5.6, k, True)                      # the back, left of the church

# ------------------------------------------------------------------ the near sides: the low white wall and the gatehouse, fronting the street
GA0, GA1 = 4.0, 10.0
GB0, GB1 = -R0 - 1.0, -Q
WALLS = [((-R0 - 0.5, -R0, -R0 - 0.5, R0), N2(1.0, 0.0), 'b'), ((-R0, GA0, -R0 - 0.5, -R0), N2(0.0, 1.0), 'a'), ((GA1, R0, -R0 - 0.5, -R0), N2(0.0, 1.0), 'a')]
for (a0, a1, b0, b1), nn, run in WALLS:
    K.solid('white', rect(a0, a1, b0, b1), -0.2, 2.4)
    K.band('tar', rect(a0, a1, b0, b1), -0.1, 0.45, 0.04)
    L = (b1 - b0) if run == 'b' else (a1 - a0)
    K.side_prism('trim', *P2((a0 + a1) / 2, (b0 + b1) / 2), *nn, L, [(-0.45, 2.35), (0.45, 2.35), (0.0, 2.8)])
K.solid('white', rect(GA0, GA1, GB0, GB1), -0.2, 5.0)
K.band('tar', rect(GA0, GA1, GB0, GB1), -0.1, 0.55, 0.04)
x, y = P2((GA0 + GA1) / 2, (GB0 + GB1) / 2 + 0.1)
K.side_prism('tile', x, y, *N2(1.0, 0.0), GB1 - GB0 - 0.2, [(-3.2, 4.9), (3.2, 4.9), (0.0, 7.9)])
ng = N2(0.0, -1.0)
gx, gy = P2((GA0 + GA1) / 2, GB0)
K.relief('white', gx, gy, *ng, -0.35, 0.05, stepped(GA1 - GA0, 4.9, 4.4))
K.relief('trim', gx, gy, *ng, 0.05, 0.25, [(-1.9, 3.95), (1.9, 3.95), (1.9, 4.25), (-1.9, 4.25)])
K.portal(*P2((GA0 + GA1) / 2, GB0 - 0.05), 0.0, 2.6, 3.6, *ng, orders=2, shape='round', frame='trim', inner='dark', door='door', step=0.2)
K.window(*P2((GA0 + GA1) / 2, GB0 - 0.05), 5.8, 0.9, 1.6, *ng, shape='round', frame='trim', glass='dark', sill=True, bars=False)

# ------------------------------------------------------------------ the lawn's tall trees and daffodils, trees behind the houses
LT = Q - 1.8


def lawn_trees(x, y):
    a, b = plan(x / S, y / S)
    return min(LT - abs(a), LT - abs(b)) / 3.0


def daffodils(x, y):
    a, b = plan(x / S, y / S)
    return min(Q - 0.8 - abs(a), Q - 0.8 - abs(b)) / 2.0


def behind(x, y):
    a, b = plan(x / S, y / S)
    return max(a - R1 - 1.5, b - R1 - 1.5) / 3.0


wood(None, lawn_trees, kind='broadleaf', size=0.12, density=0.55, cap=13, seed=3012, gaps=0.35, colours=('#4d7d36', '#5a8a3e', '#41702f'))
wood(None, behind, kind='broadleaf', size=0.09, density=0.9, cap=30, seed=3013, gaps=0.2, colours=('#3f7a35', '#4b8a3c', '#376d30'))
grass_drifts(None, daffodils, size=0.018, density=1.2, cap=340, seed=3014, colours=('#e9cf3c', '#f1dc5c', '#d4b92c'))

# ------------------------------------------------------------------ benches on the walk, people on the walks and in the street
for a, b, ang in ((-6.0, -Q - 0.9, 0.0), (6.0, Q + 0.9, 0.0), (-Q - 0.9, 4.0, math.pi / 2), (Q + 0.9, -5.0, math.pi / 2)):
    x, y = P2(a, b)
    K.turned_box('wood', x, y, 2.0, 0.5, 0.42, 0.55, TH + ang)
    K.turned_box('iron', x, y, 1.9, 0.4, 0.1, 0.42, TH + ang)
SPOTS = []
for _ in range(4000):
    if len(SPOTS) >= 11:
        break
    a, b = rng.uniform(-R0 - 6.5, R0 - 0.5), rng.uniform(-R0 - 6.5, R0 - 0.5)
    m = max(abs(a), abs(b))
    on_walk = Q + 0.6 < m < R0 - 0.6 and not (b > Q and a < CA1 + 1.5) and not (GA0 - 1.0 < a < GA1 + 1.0 and b < -Q)
    on_street = (a < -R0 - 1.0 or b < -R0 - 1.0) and a > -R0 - 7.0 and b > -R0 - 7.0
    if not (on_walk or on_street):
        continue
    x, y = P2(a, b)
    if math.hypot(x, y) > 34.0 or any(math.hypot(x - p, y - q) < 3.0 for p, q, _z in SPOTS):
        continue
    SPOTS.append((x, y, 0.1 if on_walk else 0.025))
K.people(SPOTS, PL.people_scale(1.5), seed=3016)

roles = {'white': M['bgWhite'], 'white2': M['bgWhite2'], 'trim': M['bgTrim'], 'tar': M['bgTar'], 'tile': M['bgTile'], 'slate': M['bgSlate'],
         'church': M['bgChurch'], 'brick': M['bgBrick'], 'wood': M['bgWood'], 'door': M['bgDoor'], 'dark': M['bgDark'], 'glass': M['bgGlass'],
         'iron': M['bgIron']}
K.build(roles)
render('flemish-beguinages-bruges')
