# Urban Historic Centre of Cienfuegos (Cuba): the Parque Jose Marti and the buildings round it, built to
# the HQ standard (hq.py, parts.py, scenery.py), laid out in metres in a frame turned square to the camera
# (a across, +b away). The park in the middle: its walks, lawns, royal palms and laurels, the white
# domed bandstand (glorieta) at its heart, the Marti monument, and the Arco de Triunfo at its front; the
# streets round it; facing the camera across the park, the Cathedral of the Purisima Concepcion with its
# two towers and their red cupolas, the Teatro Tomas Terry with its arcade and golden pediment on the
# left, the Palacio Ferrer with its blue-domed corner lookout on the right; arcaded colonial houses down
# the sides. People in the park.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood

setup()
rng = random.Random(2811)
PL = Plan(1.494 / 46.0)
S = PL.S
K = Kit(PL)

TH = math.radians(-32.0)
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
M['cfCream'] = cavity(material('cfCream', '#efe1bb', 0.86, vary='#e6d6ae', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['cfWhite'] = cavity(material('cfWhite', '#f4f1e8', 0.86, vary='#ebe7dc', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['cfBlue'] = cavity(material('cfBlue', '#9cc3dc', 0.86, vary='#92b9d2', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['cfOchre'] = cavity(material('cfOchre', '#e7b866', 0.86, vary='#ddae5c', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['cfTrim'] = material('cfTrim', '#fbf8f0', 0.8)
M['cfTile'] = material('cfTile', '#b4593a', 0.85, vary='#a24f33', vary_scale=1.0 / (1.2 * S), bump=0.4, bump_scale=1.0 / (0.12 * S))
M['cfCupola'] = material('cfCupola', '#b8523d', 0.6, vary='#a94a37', vary_scale=1.0 / (0.8 * S))
M['cfBlueDome'] = material('cfBlueDome', '#4f86b8', 0.45, vary='#4a7fae', vary_scale=1.0 / (0.8 * S))
M['cfGold'] = material('cfGold', '#d4aa48', 0.35, metallic=0.6)
M['cfRoad'] = material('cfRoad', '#aaa59b', 0.85, vary='#a19c92', vary_scale=1.0 / (3.0 * S))
M['cfPave'] = material('cfPave', '#ddd3c0', 0.9, vary='#d2c7b2', vary_scale=1.0 / (2.0 * S), bump=0.2, bump_scale=1.0 / (0.1 * S))
M['cfLawn'] = material('cfLawn', '#6d9c42', 0.9, vary='#62903b', vary_scale=1.0 / (1.5 * S))
M['cfDark'] = material('cfDark', '#2e2a26', 0.95)
M['cfGlass'] = material('cfGlass', '#3b464d', 0.35)
M['cfDoor'] = boarded(material('cfDoor', '#5c3d26', 0.75), 0.3 * S, strength=0.3, gap=0.3)
M['cfBronze'] = material('cfBronze', '#5d6b5f', 0.5, metallic=0.5)
M['cfPalm'] = material('cfPalm', '#4f8335', 0.8)

# ------------------------------------------------------------------ the ground: streets round the park, the park's paving and lawns
PA, PB0, PB1 = 22.0, -20.0, 12.0                                      # the park: half-width, front, back
slab('streets', M['cfRoad'], [PL.xy(*p) for p in rect(-38.0, 38.0, -28.0, 20.0)], G - 0.004, G + 0.025 * S, margin=0.02, ground=False)
slab('park', M['cfPave'], [PL.xy(*p) for p in rect(-PA, PA, PB0, PB1)], G - 0.003, G + 0.16 * S, margin=0.02, ground=False)
K.band('trim', rect(-PA, PA, PB0, PB1), 0.0, 0.3, 0.25)
GC = (0.0, -4.0)                                                      # the bandstand


def lawn_ok(a, b):
    return (abs(a) > 2.2 and abs(b - GC[1]) > 2.2 and abs(abs(a) - abs(b - GC[1]) * PA / 16.0) > 2.0
            and math.hypot(a - GC[0], b - GC[1]) > 7.0)


LAWNS = []
for sa in (-1.0, 1.0):
    for sb in (-1.0, 1.0):
        a0, a1 = sorted((sa * 2.6, sa * (PA - 1.6)))
        b0, b1 = sorted((GC[1] + sb * 2.6, GC[1] + sb * (16.0 - 1.6 if sb < 0 else 16.0 - 1.4)))
        # two triangles of lawn each side of the diagonal walk
        c = (a0 if sa > 0 else a1, b0 if sb > 0 else b1)
        far = (a1 if sa > 0 else a0, b1 if sb > 0 else b0)
        for tri, name in (([(c[0], c[1] + sb * 7.5), (c[0], far[1]), (far[0] - sa * 2.6, far[1])], 'l1'), ([(c[0] + sa * 7.5, c[1]), (far[0], c[1]), (far[0], far[1] - sb * 2.6)], 'l2')):
            poly = [P2(*p) for p in tri]
            area = sum(poly[i][0] * poly[(i + 1) % 3][1] - poly[(i + 1) % 3][0] * poly[i][1] for i in range(3))
            if area < 0:
                poly.reverse()
            K.solid('lawn', poly, 0.05, 0.22)
            K.band('trim', poly, 0.05, 0.35, 0.18)
            LAWNS.append(tri)

# ------------------------------------------------------------------ the bandstand: its round platform and steps, slender columns, the dome
x, y = P2(*GC)
lathe('glorietaBase', M['cfTrim'], [(4.6 * S, 0.0), (4.6 * S, 1.0 * S), (0.0, 1.0 * S)], PL.p(x, y, 0.0), segs=48)
for k in range(4):
    t = math.pi / 2 * k
    K.solid('trim', [P2(GC[0] + r * math.cos(t) + w * math.sin(t), GC[1] + r * math.sin(t) - w * math.cos(t)) for r, w in ((4.4, -1.2), (5.8, -1.2), (5.8, 1.2), (4.4, 1.2))],
            0.0, 0.5)
for k in range(10):
    t = 2 * math.pi * (k + 0.5) / 10
    cylinder(f'glorietaCol{k}', M['cfWhite'], 0.18 * S, 4.2 * S, PL.p(*P2(GC[0] + 3.9 * math.cos(t), GC[1] + 3.9 * math.sin(t)), 1.0), segs=12)
lathe('glorietaEntab', M['cfWhite'], [(4.3 * S, 0.0), (4.3 * S, 0.7 * S), (4.6 * S, 0.9 * S), (0.0, 0.9 * S)], PL.p(x, y, 5.2), segs=48)
K.dome(x, y, 6.1, 4.2, 2.8, M['cfWhite'], ribs=10, rib_mat=M['cfTrim'], lantern_mat=M['cfWhite'], finial='ball', finial_mat=M['cfGold'], name='glorietaDome')

# ------------------------------------------------------------------ the Marti monument: pedestal, the statue in bronze, two lions
MA, MB = -10.0, -4.0                                                  # on the cross walk, left of the bandstand, where it shows
K.solid('trim', rect(MA - 1.8, MA + 1.8, MB - 1.8, MB + 1.8), 0.1, 1.0)
K.solid('trim', rect(MA - 1.1, MA + 1.1, MB - 1.1, MB + 1.1), 1.0, 4.2)
K.cornice('trim', rect(MA - 1.1, MA + 1.1, MB - 1.1, MB + 1.1), 3.9, out=0.25, h=0.4)
x, y = P2(MA, MB)
lathe('martiStatue', M['cfBronze'], [(0.45 * S, 0.0), (0.42 * S, 1.3 * S), (0.5 * S, 1.8 * S), (0.3 * S, 2.1 * S), (0.22 * S, 2.3 * S), (0.24 * S, 2.6 * S),
                                     (0.0, 2.75 * S)], PL.p(x, y, 4.3), segs=16, smooth=True)
for sa in (-1.0, 1.0):
    K.solid('trim', rect(MA + sa * 2.6 - 0.6, MA + sa * 2.6 + 0.6, MB - 2.6, MB - 1.0), 0.1, 0.9)
    K.blob('bronze', *P2(MA + sa * 2.6, MB - 1.9), 1.3, 0.55, squat=0.7)
    K.blob('bronze', *P2(MA + sa * 2.6, MB - 2.4), 1.7, 0.33)

# ------------------------------------------------------------------ the Arco de Triunfo at the park's front
AB = PB0 + 0.8
nfx, nfy = N2(0.0, -1.0)
for sa in (-1.0, 1.0):
    pa0, pa1 = sorted((sa * 2.6, sa * 4.3))
    K.solid('cream', rect(pa0, pa1, AB - 1.0, AB + 1.0), 0.0, 7.4)
    for u in (sa * 2.75, sa * 3.95):
        K.relief('trim', *P2(u, AB - 1.0), nfx, nfy, 0.0, 0.3, [(-0.22, 0.4), (0.22, 0.4), (0.22, 6.9), (-0.22, 6.9)])
K.relief('cream', *P2(0.0, AB - 1.0), nfx, nfy, -2.0, 0.0,
         [(2.6, 4.7), (2.6, 7.45), (-2.6, 7.45), (-2.6, 4.7)] + [(2.6 * math.cos(math.pi * k / 16), 4.7 + 2.6 * math.sin(math.pi * k / 16)) for k in range(16, -1, -1)][1:-1])
K.solid('cream', rect(-4.3, 4.3, AB - 1.15, AB + 1.15), 7.4, 9.2)
K.cornice('trim', rect(-4.3, 4.3, AB - 1.15, AB + 1.15), 8.7, out=0.35, h=0.5)
K.solid('cream', rect(-2.6, 2.6, AB - 0.9, AB + 0.9), 9.2, 10.4)
K.relief('trim', *P2(0.0, AB - 0.9), nfx, nfy, 0.0, 0.25, [(-2.6, 10.2), (2.6, 10.2), (0.0, 11.4)])
K.blob('gold', *P2(0.0, AB), 11.6, 0.45)

# ------------------------------------------------------------------ the Cathedral across the park: its front with two towers and red cupolas
CB = 21.0                                                             # its front
K.solid('cream', rect(-7.6, 7.6, CB, CB + 18.0), -0.2, 12.0)
bm = K.bm('tile')
for sa in (-1.0, 1.0):
    add_prism(bm, [bm.verts.new(PL.p(*P2(sa * 8.3, b), 11.8)) for b in (CB + 0.4, CB + 18.4)] + [bm.verts.new(PL.p(*P2(0.0, b), 16.0)) for b in (CB + 18.4, CB + 0.4)],
              [bm.verts.new(PL.p(*P2(sa * 8.3, b), 12.15)) for b in (CB + 0.4, CB + 18.4)] + [bm.verts.new(PL.p(*P2(0.0, b), 16.35)) for b in (CB + 18.4, CB + 0.4)])
K.relief('cream', *P2(0.0, CB + 18.0), *N2(0.0, 1.0), -0.3, 0.0, [(-7.6, 11.9), (7.6, 11.9), (0.0, 15.8)])
fx, fy = P2(0.0, CB)
K.relief('cream', fx, fy, nfx, nfy, -0.1, 0.5, [(-4.4, 0.0), (4.4, 0.0), (4.4, 13.0), (0.0, 16.2), (-4.4, 13.0)])
K.relief('trim', fx, fy, nfx, nfy, 0.4, 0.7, [(-4.6, 12.8), (4.6, 12.8), (0.0, 16.4)])
K.relief('trim', fx, fy, nfx, nfy, 0.4, 0.7, [(-4.5, 6.4), (4.5, 6.4), (4.5, 6.9), (-4.5, 6.9)])
K.portal(*P2(0.0, CB - 0.5), 0.0, 3.0, 5.2, nfx, nfy, orders=2, shape='round', frame='trim', inner='dark', door='door', step=0.35)
K.window(*P2(0.0, CB - 0.5), 8.0, 1.8, 3.0, nfx, nfy, shape='round', frame='trim', glass='glass', sill=True, bars=False)
for sa in (-1.0, 1.0):
    ta = sa * 6.0
    K.solid('cream', rect(ta - 1.8, ta + 1.8, CB - 0.6, CB + 3.0), -0.2, 20.0)
    for z in (6.4, 12.8, 19.4):
        K.band('trim', rect(ta - 1.8, ta + 1.8, CB - 0.6, CB + 3.0), z, z + 0.5, 0.25)
    K.window(*P2(ta, CB - 0.6), 2.0, 1.1, 3.0, nfx, nfy, shape='round', frame='trim', glass='door', sill=False, bars=False)
    K.window(*P2(ta, CB - 0.6), 8.4, 1.0, 2.6, nfx, nfy, shape='round', frame='trim', glass='glass', sill=True, bars=False)
    K.window(*P2(ta, CB - 0.6), 14.6, 1.3, 3.2, nfx, nfy, shape='round', frame='trim', glass='dark', sill=False, bars=False)
    K.window(*P2(ta + sa * 1.8, CB + 1.2), 14.6, 1.3, 3.2, *N2(sa, 0.0), shape='round', frame='trim', glass='dark', sill=False, bars=False)
    lathe(f'towerDrum{int(sa)}', M['cfCream'], [(1.7 * S, 0.0), (1.7 * S, 1.6 * S), (0.0, 1.6 * S)], PL.p(*P2(ta, CB + 1.2), 20.0), segs=8)
    K.dome(*P2(ta, CB + 1.2), 21.6, 1.7, 2.2, M['cfCupola'], ribs=8, rib_mat=M['cfTrim'], lantern_mat=M['cfCream'], finial='cross', finial_mat=M['cfGold'],
           name=f'towerCupola{int(sa)}')

# ------------------------------------------------------------------ the Teatro Tomas Terry on the left: arcade below, windows above, golden pediment
TA0, TA1, TB0 = -29.0, -12.5, 21.5
K.solid('cream', rect(TA0, TA1, TB0, TB0 + 9.5), -0.2, 11.0)
K.cornice('trim', rect(TA0, TA1, TB0, TB0 + 9.5), 10.5, out=0.5, h=0.6)
K.string_course('trim', rect(TA0, TA1, TB0, TB0 + 9.5), 5.2, out=0.2, h=0.4)
K.row('dark', *P2(TA0 + 0.8, TB0), *P2(TA1 - 0.8, TB0), 7, 0.2, 1.8, 3.8, shape='round', depth=0.4)
K.pilasters(*P2(TA0 + 0.5, TB0), *P2(TA1 - 0.5, TB0), 7, 5.6, 10.4, w=0.6, out=0.2)
for k in range(7):
    u = TA0 + 0.8 + (TA1 - TA0 - 1.6) * (k + 0.5) / 7
    K.window(*P2(u, TB0), 6.2, 1.1, 2.8, nfx, nfy, shape='round', frame='trim', glass='glass', sill=True, bars=True)
mx = (TA0 + TA1) / 2
K.relief('cream', *P2(mx, TB0), nfx, nfy, -0.1, 0.4, [(-5.4, 11.0), (5.4, 11.0), (0.0, 14.0)])
K.relief('gold', *P2(mx, TB0), nfx, nfy, 0.35, 0.5, [(-4.2, 11.4), (4.2, 11.4), (0.0, 13.4)])
K.parapet([P2(TA0 + 0.3, TB0 + 0.3), P2(mx - 5.6, TB0 + 0.3)], 11.0, h=0.9, spacing=0.6, role='trim')
K.parapet([P2(mx + 5.6, TB0 + 0.3), P2(TA1 - 0.3, TB0 + 0.3)], 11.0, h=0.9, spacing=0.6, role='trim')
K.solid('tile', rect(TA0 + 0.4, TA1 - 0.4, TB0 + 0.6, TB0 + 9.1), 10.9, 11.05)

# ------------------------------------------------------------------ the Palacio Ferrer on the right, its corner lookout under a blue dome
FA0, FA1, FB0 = 12.5, 28.0, 21.5
K.solid('white', rect(FA0, FA1, FB0, FB0 + 9.0), -0.2, 10.0)
K.cornice('trim', rect(FA0, FA1, FB0, FB0 + 9.0), 9.5, out=0.5, h=0.6)
K.string_course('trim', rect(FA0, FA1, FB0, FB0 + 9.0), 4.9, out=0.2, h=0.4)
K.row('dark', *P2(FA0 + 3.0, FB0), *P2(FA1 - 0.8, FB0), 6, 0.2, 1.8, 3.8, shape='round', depth=0.4)
for k in range(6):
    u = FA0 + 3.0 + (FA1 - FA0 - 3.8) * (k + 0.5) / 6
    K.window(*P2(u, FB0), 5.8, 1.2, 2.8, nfx, nfy, shape='rect', frame='trim', glass='glass', sill=True, bars=True)
    K.solid('trim', rect(u - 1.0, u + 1.0, FB0 - 1.0, FB0), 5.3, 5.5)
K.parapet([P2(FA0 + 0.3, FB0 + 0.3), P2(FA1 - 0.3, FB0 + 0.3)], 10.0, h=0.9, spacing=0.6, role='trim')
K.solid('tile', rect(FA0 + 0.4, FA1 - 0.4, FB0 + 0.6, FB0 + 8.6), 9.9, 10.05)
x, y = P2(FA0 + 1.6, FB0 + 1.4)
cylinder('ferrerTower', M['cfWhite'], 2.0 * S, 15.4 * S, PL.p(x, y, -0.2), segs=32)
lathe('ferrerCornice', M['cfTrim'], [(2.0 * S, 0.0), (2.45 * S, 0.3 * S), (2.45 * S, 0.6 * S), (0.0, 0.6 * S)], PL.p(x, y, 14.6), segs=32)
for k in range(8):
    t = 2 * math.pi * (k + 0.5) / 8
    K.window(*P2(FA0 + 1.6 + 2.0 * math.cos(t), FB0 + 1.4 + 2.0 * math.sin(t)), 11.4, 0.8, 2.4, *N2(math.cos(t), math.sin(t)), shape='round',
             frame='trim', glass='dark', sill=False, bars=False)
K.dome(x, y, 15.2, 2.1, 2.4, M['cfBlueDome'], ribs=8, rib_mat=M['cfTrim'], lantern_mat=M['cfWhite'], finial='ball', finial_mat=M['cfGold'], name='ferrerDome')


# ------------------------------------------------------------------ arcaded colonial houses down the sides, fronts to the park
def side_house(sa, b0, b1, h, role):
    a_in, a_out = sa * 30.0, sa * 38.0
    a0, a1 = sorted((a_in, a_out))
    K.solid(role, rect(a0, a1, b0, b1), -0.2, h)
    K.cornice('trim', rect(a0, a1, b0, b1), h - 0.4, out=0.3, h=0.45)
    x, y = P2((a0 + a1) / 2, (b0 + b1) / 2)
    K.side_prism('tile', x, y, *N2(1.0, 0.0), b1 - b0 + 0.02, [(-4.7, h - 0.1), (4.7, h - 0.1), (0.0, h + 1.6)])
    # the portal arcade on the park side, and windows on the side the camera sees
    nx, ny = N2(-sa, 0.0)
    xa, ya = P2(a_in, b0 + 0.4) if sa < 0 else P2(a_in, b1 - 0.4)
    xb, yb = P2(a_in, b1 - 0.4) if sa < 0 else P2(a_in, b0 + 0.4)
    K.row('dark', xa, ya, xb, yb, max(2, int((b1 - b0) / 2.6)), 0.2, 1.6, 2.6, shape='round', depth=0.4)
    # the end towards the camera: a portal arcade under the eaves, windows beside it
    K.row('dark', *P2(a0 + 0.5, b0), *P2(a1 - 0.5, b0), 3, 0.2, 1.6, 2.6, shape='round', depth=0.4)
    K.relief('trim', *P2((a0 + a1) / 2, b0), *N2(0.0, -1.0), 0.0, 0.25, [(-(a1 - a0) / 2, 3.0), ((a1 - a0) / 2, 3.0), ((a1 - a0) / 2, 3.35), (-(a1 - a0) / 2, 3.35)])


k = 0
for sa in (-1.0, 1.0):
    b = -26.0
    while b < 14.0:
        L = rng.uniform(6.5, 9.0)
        if math.hypot(*P2(sa * 38.0, b + L)) < 44.5 and math.hypot(*P2(sa * 38.0, b)) < 44.5:
            side_house(sa, b, b + L, rng.choice((4.0, 4.4, 4.8)), ('cream', 'white', 'blue', 'ochre')[k % 4])
            k += 1
        b += L

# ------------------------------------------------------------------ royal palms and laurels in the park, people
PALMS = [(-18.5, -17.0), (18.5, -17.0), (-18.5, 8.8), (18.5, 8.8), (-9.0, -16.8), (9.0, -16.8), (-12.0, 2.0), (12.0, 2.0)]
for j, (a, b) in enumerate(PALMS):
    K.palm(*P2(a, b), rng.uniform(12.0, 14.0), z=0.2, name=f'palm{j}')
LAUREL = [(-15.0, -9.0, 3.6), (15.0, -9.0, 3.6), (-15.5, 6.0, 3.0), (15.5, 6.0, 3.0)]
LT = [(P2(a, b)[0] * S, P2(a, b)[1] * S, r * S) for a, b, r in LAUREL]
wood(None, lambda x, y: max(1.0 - math.hypot(x - gx, y - gy) / gr for gx, gy, gr in LT), kind='broadleaf', size=0.06, density=1.0, cap=24, seed=2812,
     gaps=0.1, colours=('#3d7434', '#47823b', '#36692f'))

SPOTS = []
for _ in range(5000):
    if len(SPOTS) >= 16:
        break
    a, b = rng.uniform(-PA + 1.0, PA - 1.0), rng.uniform(PB0 + 2.5, PB1 - 1.0)
    if lawn_ok(a, b) or math.hypot(a - GC[0], b - GC[1]) < 5.0 or abs(a - MA) < 3.4 and abs(b - MB) < 3.2:
        continue
    x, y = P2(a, b)
    if any(math.hypot(x - p, y - q) < 2.4 for p, q, _z in SPOTS):
        continue
    SPOTS.append((x, y, 0.16))
K.people(SPOTS, PL.people_scale(1.5), seed=2813)

K.build({'cream': M['cfCream'], 'white': M['cfWhite'], 'blue': M['cfBlue'], 'ochre': M['cfOchre'], 'trim': M['cfTrim'], 'tile': M['cfTile'],
         'gold': M['cfGold'], 'lawn': M['cfLawn'], 'dark': M['cfDark'], 'glass': M['cfGlass'], 'door': M['cfDoor'], 'bronze': M['cfBronze'],
         'palm': M['cfPalm']})
render('historic-centre-of-cienfuegos')
