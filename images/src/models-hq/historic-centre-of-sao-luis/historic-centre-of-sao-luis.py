# Historic Centre of Sao Luis (Brazil): a square in the Praia Grande, built to the HQ standard (hq.py,
# parts.py, scenery.py), laid out in metres in a frame turned so the square is seen corner-on (a, b its
# sides; the camera looks in from the open corner at -a, -b), so every front faces the camera. Round
# its two far sides the two- and three-storey sobrados faced in azulejos, blue, yellow and green, or
# painted, with white lioz stone corners, string courses and arched doors below, tall windows on iron
# balconies above, tile roofs, and here and there a mirante, the little lookout room on the roof; the
# paved square with its stone fountain, great mango trees, lamps and benches; people about.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts

setup(base=False)
rng = random.Random(3411)
PL = Plan(1.494 / 34.0)
S = PL.S
K = Kit(PL)

TH = math.radians(13.0)                                               # the square corner-on to the camera
CT, SN = math.cos(TH), math.sin(TH)
OA, OB = -7.0, -7.0                                                   # the square's centre, brought towards the camera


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


def fits(a0, a1, b0, b1, lim=31.8):
    return all(math.hypot(*P2(a, b)) < lim for a in (a0 - 0.8, a1 + 0.8) for b in (b0 - 0.8, b1 + 0.8))


# ------------------------------------------------------------------ materials: the azulejos (glazed tiles, two close tones), paint, lioz stone
TILE = 1.0 / (0.32 * S)
M['slAz0'] = chequer('slAz0', '#5d8cc6', '#86a9d6', scale=TILE)
M['slAz1'] = chequer('slAz1', '#e2c35a', '#ecd486', scale=TILE)
M['slAz2'] = chequer('slAz2', '#4f9a86', '#76b3a1', scale=TILE)
M['slAz3'] = chequer('slAz3', '#e9ecef', '#b9cde4', scale=TILE)
M['slPt0'] = cavity(material('slPt0', '#e6a96a', 0.88, vary='#dc9f60', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['slPt1'] = cavity(material('slPt1', '#e59a93', 0.88, vary='#db918a', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['slPt2'] = cavity(material('slPt2', '#f1e3b8', 0.88, vary='#e8d9ac', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
STYLES = ['az0', 'pt0', 'az1', 'az3', 'pt1', 'az2', 'pt2', 'az0', 'az1']
M['slTrim'] = material('slTrim', '#f4f2ec', 0.8)
M['slStone'] = material('slStone', '#dcd7cb', 0.8, vary='#d2ccbf', vary_scale=1.0 / (0.8 * S))
M['slTile'] = material('slTile', '#b55f3d', 0.85, vary='#a35537', vary_scale=1.0 / (1.2 * S), bump=0.4, bump_scale=1.0 / (0.12 * S))
M['slPave'] = masonry('slPave', '#d9d2c2', '#c2baa9', scale=1.0 / (0.6 * S), vary='#cdc5b3')
M['slStreet'] = masonry('slStreet', '#a69e90', '#857d70', scale=1.0 / (0.32 * S), vary='#9b9385')
M['slBorder'] = material('slBorder', '#eeeae0', 0.8, vary='#e4dfd3', vary_scale=1.0 / (0.8 * S))
M['slBed'] = material('slBed', '#4f7f34', 0.9, vary='#47752f', vary_scale=1.0 / (1.0 * S))
M['slDoor'] = boarded(material('slDoor', '#4a5f3c', 0.75), 0.3 * S, strength=0.3, gap=0.3)
M['slDark'] = material('slDark', '#2b2826', 0.95)
M['slGlass'] = material('slGlass', '#38434a', 0.35)
M['slIron'] = material('slIron', '#2a2c2e', 0.5, metallic=0.6)
M['slWood'] = material('slWood', '#5b3d27', 0.8)
M['slWater'] = material('slWater', '#4f8f9a', 0.1)
M['slLamp'] = material('slLamp', '#f3ecd2', 0.4)

# ------------------------------------------------------------------ the ground: deep meadow grass, the cobbled streets and the paved square
land = Land(base=lambda x, y: 0.0, grass=('#4f7f34', '#5a8a3a'))
land.build()
Q = 12.0                                                              # the square's half-side
R0 = Q + 5.0                                                          # the fronts across the streets
R1 = R0 + 10.0                                                        # the houses' backs
slab('streets', M['slStreet'], [PL.xy(*p) for p in rect(-60.0, R0 + 0.5, -60.0, R0 + 0.5)], G - 0.004, G + 0.025 * S, margin=0.03, ground=False)
slab('square', M['slPave'], [PL.xy(*p) for p in rect(-Q, Q, -Q, Q)], G - 0.003, G + 0.15 * S, margin=0.03, ground=False)
K.band('border', rect(-Q, Q, -Q, Q), 0.0, 0.2, 1.2)                    # the paler border round the square


# ------------------------------------------------------------------ the sobrados: down the right side (+a, fronts to -a) and across the back (+b, fronts to -b)
def front_of(face, a0, b0):
    if face == 'a':
        return N2(-1.0, 0.0), (lambda u: (a0, b0 + u)), (-1.0, 0.0)
    return N2(0.0, -1.0), (lambda u: (a0 + u, b0)), (0.0, -1.0)


def balcony(pa, pb, out, w, z):
    """An iron balcony on a lioz slab before a tall upper window."""
    oa, ob = out
    la, lb = abs(ob), abs(oa)                                         # along the wall
    pbox('stone', pa + oa * 0.32, pb + ob * 0.32, la * w + lb * 0.64, lb * w + la * 0.64, z - 0.18, z)
    pbox('iron', pa + oa * 0.6, pb + ob * 0.6, la * w + lb * 0.05, lb * w + la * 0.05, z, z + 0.95)
    for s in (-1.0, 1.0):
        pbox('iron', pa + oa * 0.32 + la * s * (w / 2 - 0.03), pb + ob * 0.32 + lb * s * (w / 2 - 0.03), la * 0.05 + lb * 0.6, lb * 0.05 + la * 0.6, z, z + 0.95)


def sobrado(a0, a1, b0, b1, face, floors, k, style, mirante=False):
    h = 1.0 + 3.6 * floors
    K.solid(style, rect(a0, a1, b0, b1), -0.2, h)
    K.band('stone', rect(a0, a1, b0, b1), -0.1, 0.9, 0.06)
    for f in range(1, floors):
        K.string_course('stone', rect(a0, a1, b0, b1), 1.0 + 3.6 * f - 0.3, out=0.14, h=0.28)
    K.cornice('trim', rect(a0, a1, b0, b1), h - 0.45, out=0.35, h=0.5)
    n, front, out = front_of(face, a0, b0)
    W, D = (b1 - b0, a1 - a0) if face == 'a' else (a1 - a0, b1 - b0)
    for u in (0.25, W - 0.25):                                        # the lioz corners
        K.relief('stone', *P2(*front(u)), *n, 0.0, 0.1, [(-0.25, 0.0), (0.25, 0.0), (0.25, h - 0.4), (-0.25, h - 0.4)])
    cx, cy = P2((a0 + a1) / 2, (b0 + b1) / 2)
    K.side_prism('tile', cx, cy, *n, W + 0.04, [(-D / 2 - 0.7, h - 0.1), (D / 2 + 0.5, h - 0.1), (0.0, h + 2.6)])
    nb = max(2, int(W / 2.3))
    for j in range(nb):
        pa, pb = front(0.5 + (W - 1.0) * (j + 0.5) / nb)
        K.window(*P2(pa, pb), 0.0, 1.3, 2.9, *n, shape='round', frame='stone', glass='door', sill=False, bars=False)
        for f in range(1, floors):
            z = 1.0 + 3.6 * f
            K.window(*P2(pa, pb), z, 1.1, 2.4, *n, shape='rect', frame='trim', glass='glass', sill=False, bars=False)
            if f == 1 or j % 2 == k % 2:
                balcony(pa, pb, out, 1.5, z)
    if mirante:                                                       # the lookout room on the roof
        ma, mb = (a0 + a1) / 2, (b0 + b1) / 2
        K.solid(style, rect(ma - 1.7, ma + 1.7, mb - 1.7, mb + 1.7), h, h + 4.4)
        K.cornice('trim', rect(ma - 1.7, ma + 1.7, mb - 1.7, mb + 1.7), h + 4.0, out=0.25, h=0.4)
        for sa, sb in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
            K.window(*P2(ma + 1.7 * sa, mb + 1.7 * sb), h + 2.4, 1.2, 1.5, *N2(sa, sb), shape='rect', frame='trim', glass='glass', sill=True, bars=False)
        K.polygon_roof('tile', rect(ma - 2.2, ma + 2.2, mb - 2.2, mb + 2.2), (*P2(ma, mb), h + 6.0), h + 4.3)


k = 0
b = R1
while True:                                                           # the right side, from the far corner towards the camera
    W = rng.uniform(6.5, 8.5)
    if not fits(R0, R1, b - W, b):
        break
    floors = 3 if k % 3 != 1 else 2
    sobrado(R0, R1, b - W, b, 'a', floors, k, STYLES[k % len(STYLES)], mirante=(k in (0, 5) and floors == 3))
    k += 1
    b -= W
a = R0
while True:                                                           # the back, from the corner leftwards
    W = rng.uniform(6.5, 8.5)
    if not fits(a - W, a, R0, R1):
        break
    floors = 3 if k % 3 != 1 else 2
    sobrado(a - W, a, R0, R1, 'b', floors, k, STYLES[k % len(STYLES)], mirante=(k == 8 and floors == 3))
    k += 1
    a -= W

# ------------------------------------------------------------------ the fountain in the middle, the mango trees, lamps and benches, people
mx, my = P2(0.0, 0.0)
octa = [P2(2.4 * math.cos(math.radians(22.5 + 45 * j)), 2.4 * math.sin(math.radians(22.5 + 45 * j))) for j in range(8)]
K.solid('water', octa, 0.0, 0.6)
K.band('stone', octa, 0.0, 0.75, 0.35)
lathe('fountainColumn', M['slStone'], [(0.4 * S, 0.0), (0.3 * S, 1.4 * S), (1.0 * S, 1.6 * S), (1.0 * S, 1.8 * S), (0.25 * S, 1.9 * S), (0.2 * S, 2.7 * S),
                                       (0.35 * S, 2.9 * S), (0.0, 3.0 * S)], PL.p(mx, my, 0.8), segs=24, smooth=True)
TREES = [(-7.0, 7.0), (7.0, -7.0), (7.0, 7.0), (-7.0, -7.0)]


def mangoes(x, y):
    a, b = plan(x / S, y / S)
    return max(2.2 - math.hypot(a - ta, b - tb) for ta, tb in TREES) / 2.0


wood(None, mangoes, kind='broadleaf', size=0.16, density=0.9, cap=6, seed=3412, gaps=0.0, colours=('#2f6b2c', '#3a7a33', '#2a6128'))
BEDS = [(-Q - 8.5, -Q - 2.2, -6.0, 6.0), (-6.0, 6.0, -Q - 8.5, -Q - 2.2)]           # planted beds off the open front sides
for a0, a1, b0, b1 in BEDS:
    K.solid('bed', rect(a0, a1, b0, b1), -0.05, 0.35)
    K.band('stone', rect(a0, a1, b0, b1), 0.0, 0.5, 0.25)


def bed_trees(x, y):
    a, b = plan(x / S, y / S)
    return max(min(a - a0, a1 - a, b - b0, b1 - b) / 3.0 for a0, a1, b0, b1 in BEDS)


def margins(x, y):
    a, b = plan(x / S, y / S)
    return max(a - R1 - 1.0, b - R1 - 1.0) / 2.5


wood(None, bed_trees, kind='broadleaf', size=0.08, density=0.9, cap=12, seed=3414, gaps=0.2, colours=('#3f7a35', '#4b8a3c', '#376d30'))
wood(land, margins, kind='broadleaf', size=0.08, density=0.8, cap=18, seed=3415, gaps=0.45, colours=('#3f7a35', '#4b8a3c', '#376d30'))
grass_drifts(land, margins, size=0.024, density=1.1, cap=260, seed=3416, colours=('#4a7530', '#557f36', '#41692b'))
for a, b in ((-Q + 0.8, -Q + 0.8), (Q - 0.8, -Q + 0.8), (-Q + 0.8, Q - 0.8), (Q - 0.8, Q - 0.8), (0.0, -Q + 0.8), (-Q + 0.8, 0.0), (Q - 0.8, 0.0), (0.0, Q - 0.8)):
    K.lamp(*P2(a, b), h=4.0, role='iron')
for a, b, ang in ((-4.0, -Q + 1.0, 0.0), (4.0, -Q + 1.0, 0.0), (-Q + 1.0, 4.0, math.pi / 2), (Q - 1.0, -4.0, math.pi / 2)):
    x, y = P2(a, b)
    K.turned_box('wood', x, y, 2.0, 0.5, 0.42, 0.55, TH + ang)
    K.turned_box('iron', x, y, 1.9, 0.4, 0.1, 0.42, TH + ang)
SPOTS = []
for _ in range(4000):
    if len(SPOTS) >= 15:
        break
    a, b = rng.uniform(-Q - 4.0, R0 - 0.8), rng.uniform(-Q - 4.0, R0 - 0.8)
    in_sq = max(abs(a), abs(b)) < Q - 0.6
    if math.hypot(a, b) < 3.2 or any(math.hypot(a - ta, b - tb) < 2.0 for ta, tb in TREES):
        continue
    if not in_sq and max(abs(a), abs(b)) < Q + 1.5 or any(a0 - 0.5 < a < a1 + 0.5 and b0 - 0.5 < b < b1 + 0.5 for a0, a1, b0, b1 in BEDS):
        continue
    x, y = P2(a, b)
    if math.hypot(x, y) > 31.0 or any(math.hypot(x - p, y - q) < 2.6 for p, q, _z in SPOTS):
        continue
    SPOTS.append((x, y, 0.15 if in_sq else 0.025))
K.people(SPOTS, PL.people_scale(1.5), seed=3413)

roles = {'border': M['slBorder'], 'bed': M['slBed'], 'trim': M['slTrim'], 'stone': M['slStone'], 'tile': M['slTile'], 'door': M['slDoor'], 'dark': M['slDark'], 'glass': M['slGlass'], 'iron': M['slIron'],
         'wood': M['slWood'], 'water': M['slWater'], 'lampGlass': M['slLamp']}
roles.update({s: M['sl' + s[0].upper() + s[1:]] for s in set(STYLES)})
K.build(roles)
render('historic-centre-of-sao-luis')
