# Pienza (Italy), the ideal Renaissance town of Pius II, shown by its Piazza Pio II, built to the HQ standard
# (hq.py, parts.py, scenery.py), laid out in metres in a frame turned so the camera looks up the piazza
# nearly front-on from the Corso (a across, b back towards the cathedral). The cathedral's travertine front
# in two orders with its three portals and the pediment with the papal arms in a wreath, its tall stone hall
# church with buttresses and lancets under a tile roof, the campanile with its octagonal belfry and spire;
# Palazzo Piccolomini on the right, rusticated in three storeys with pilasters, paired windows and its
# great cornice round a courtyard, the well before it, its hanging garden behind; Palazzo Borgia on the
# left; the brick piazza with its travertine grid; the Corso and the lanes in setts, Tuscan houses behind
# Borgia, and lawns with drifts, grouped cypresses and benches out to the rim.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts
from mathutils import Vector, noise as mnoise

setup(base=False)
rng = random.Random(3911)
PL = Plan(1.494 / 50.0)
S = PL.S
K = Kit(PL)

TH = math.radians(-24.0)                                              # nearly front-on: up the piazza to the cathedral
CT, SN = math.cos(TH), math.sin(TH)
OA, OB = -3.0, -8.0                                                   # the cathedral front and the two palaces centred on the tile


def P2(a, b):
    a, b = a + OA, b + OB
    return (a * CT - b * SN, a * SN + b * CT)


def N2(na, nb):
    return (na * CT - nb * SN, na * SN + nb * CT)


def plan(x, y):
    return x * CT + y * SN - OA, -x * SN + y * CT - OB


def rect(a0, a1, b0, b1):
    return [P2(a0, b0), P2(a1, b0), P2(a1, b1), P2(a0, b1)]


def hip(role, a0, a1, b0, b1, z, rise, eave=0.5):
    """A hipped roof over a rectangle, its ridge along the longer side."""
    a0, a1, b0, b1 = a0 - eave, a1 + eave, b0 - eave, b1 + eave
    bm = K.bm(role)
    v = lambda a, b, zz: bm.verts.new(PL.p(*P2(a, b), zz))
    c = [v(a0, b0, z), v(a1, b0, z), v(a1, b1, z), v(a0, b1, z)]
    wa, wb = a1 - a0, b1 - b0
    if wa >= wb:
        R0, R1 = v(a0 + wb / 2, (b0 + b1) / 2, z + rise), v(a1 - wb / 2, (b0 + b1) / 2, z + rise)
        for f in ([c[0], c[1], R1, R0], [c[1], c[2], R1], [c[2], c[3], R0, R1], [c[3], c[0], R0]):
            bm.faces.new(f)
    else:
        R0, R1 = v((a0 + a1) / 2, b0 + wa / 2, z + rise), v((a0 + a1) / 2, b1 - wa / 2, z + rise)
        for f in ([c[0], c[1], R0], [c[1], c[2], R1, R0], [c[2], c[3], R1], [c[3], c[0], R0, R1]):
            bm.faces.new(f)
    bm.faces.new([c[3], c[2], c[1], c[0]])


# ------------------------------------------------------------------ materials
M['piTrav'] = cavity(material('piTrav', '#ebe3d1', 0.85, vary='#e2d9c4', vary_scale=1.0 / (2.5 * S)), 0.03, 0.6)
M['piStone'] = masonry('piStone', '#d3c4a6', '#c6b697', scale=1.0 / (0.45 * S), vary='#cdbd9e')
M['piSand'] = masonry('piSand', '#c9a874', '#b8965f', scale=1.0 / (0.9 * S), vary='#c19f6b')
M['piSandL'] = material('piSandL', '#d8bd8c', 0.85)
M['piTile'] = material('piTile', '#b4613f', 0.85, vary='#a25638', vary_scale=1.0 / (1.2 * S), bump=0.4, bump_scale=1.0 / (0.12 * S))
M['piBrick'] = masonry('piBrick', '#b9714f', '#a1603f', scale=1.0 / (0.22 * S), vary='#ae6a4a')
M['piSetts'] = masonry('piSetts', '#a8a093', '#8c8478', scale=1.0 / (0.25 * S), vary='#9b9387')
M['piLawn'] = material('piLawn', '#4f7f34', 0.92, vary='#5a8a3a', vary_scale=1.0 / (1.5 * S))
M['piGravel'] = material('piGravel', '#d6cbb3', 0.92, vary='#cbbfa6', vary_scale=1.0 / (0.6 * S))
M['piDoor'] = boarded(material('piDoor', '#5a3b22', 0.75), 0.3 * S, strength=0.3, gap=0.3)
M['piDark'] = material('piDark', '#2b2826', 0.95)
M['piGlass'] = material('piGlass', '#38434a', 0.35)
M['piIron'] = material('piIron', '#2f3133', 0.5, metallic=0.6)
M['piLamp'] = material('piLamp', '#f3ecd2', 0.4)
for k, c in enumerate(('#d9c3a0', '#cfa877', '#c98f62', '#e3d6bd', '#bfa98a', '#d6b58a')):           # the houses' stone and plaster
    M[f'piH{k}'] = cavity(material(f'piH{k}', c, 0.88, vary=c, vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)

# ------------------------------------------------------------------ the ground: lawns, setts only on the Corso and the lanes, the brick piazza with its travertine grid, the garden
land = Land(base=lambda x, y: 0.0, grass=('#4f7f34', '#5a8a3a'), earth='#4f7f34', cut='#4b7832')   # the lawns beyond the streets
land.build()
STREETS = [(-60.0, 60.0, -24.5, -18.0),                                # the Corso Rossellino
           (-15.5, -10.2, 6.0, 32.6), (10.2, 15.0, 6.0, 13.0)]        # beside the cathedral (the lanes behind Borgia follow the houses)
for k, r_ in enumerate(STREETS):
    slab(f'setts{k}', M['piSetts'], [PL.xy(*p) for p in rect(*r_)], G - 0.004, G + (0.025 + 0.006 * (k + 2 * (k > 0))) * S, margin=0.03, ground=False)
PZ = [(-10.0, -18.0), (10.0, -18.0), (15.0, 6.0), (-15.0, 6.0)]
slab('piazza', M['piBrick'], [PL.xy(*P2(*p)) for p in PZ], G - 0.003, G + 0.12 * S, margin=0.03, ground=False)
for k, b in enumerate((-12.0, -6.0, 0.0)):                            # the travertine grid
    w = 10.0 + 5.0 * (b + 18.0) / 24.0
    slab(f'gridB{k}', M['piTrav'], [PL.xy(*p) for p in rect(-w + 0.3, w - 0.3, b - 0.18, b + 0.18)], G, G + (0.14 + 0.003 * k) * S, margin=0.03,
         ground=False)
for k, a in enumerate((-5.0, 0.0, 5.0)):
    slab(f'gridA{k}', M['piTrav'], [PL.xy(*p) for p in rect(a - 0.18, a + 0.18, -17.7, 5.7)], G, G + (0.155 + 0.003 * k) * S, margin=0.03, ground=False)
GD = (15.0, 43.0, 12.0, 28.0)                                         # the Piccolomini garden
slab('garden', M['piGravel'], [PL.xy(*p) for p in rect(*GD)], G - 0.002, G + 0.08 * S, margin=0.03, ground=False)
QS = [(16.5, 28.0, 13.5, 19.0), (30.0, 41.5, 13.5, 19.0), (16.5, 28.0, 21.0, 26.5), (30.0, 41.5, 21.0, 26.5)]
for k, q in enumerate(QS):
    slab(f'lawn{k}', M['piLawn'], [PL.xy(*p) for p in rect(*q)], G - 0.001, G + 0.12 * S, margin=0.03, ground=False)
K.solid('stone', rect(GD[0], GD[1], GD[3], GD[3] + 0.7), -0.2, 1.3)  # the garden's parapet over the valley

# ------------------------------------------------------------------ the cathedral: travertine front, stone hall church, tile roof, the apse
CA0, CA1, CB0, CB1, WH = -10.0, 10.0, 6.0, 40.0, 17.0
K.solid('stone', rect(CA0, CA1, CB0, CB1), -0.2, WH)
K.solid('stone', [P2(*p) for p in ((CA0, CB1), (CA1, CB1), (6.5, 45.0), (-6.5, 45.0))], -0.2, WH - 1.0)
K.cornice('stone', rect(CA0, CA1, CB0, CB1), WH - 0.4, out=0.3, h=0.45)
K.side_prism('tile', *P2(0.0, (CB0 + 0.3 + CB1 + 0.6) / 2), *N2(1.0, 0.0), CB1 - CB0 + 0.3, [(-10.7, WH - 0.1), (10.7, WH - 0.1), (0.0, WH + 5.6)])
K.polygon_roof('tile', [P2(-10.7, CB1 + 0.45), P2(10.7, CB1 + 0.45), P2(6.9, 45.5), P2(-6.9, 45.5)], (*P2(0.0, CB1 + 0.45), WH + 3.6), WH - 1.1)
nw, nf = N2(-1.0, 0.0), N2(0.0, -1.0)
for b in (13.0, 21.0, 29.0, 37.0):
    K.side_prism('stone', *P2(CA0, b), *nw, 1.4, [(0.0, -0.2), (1.6, -0.2), (1.6, 12.5), (0.8, 15.0), (0.0, 16.6)])
for b in (9.5, 17.0, 25.0, 33.0):
    K.window(*P2(CA0, b), 5.0, 1.3, 7.0, *nw, shape='pointed', frame='trav', glass='glass', sill=True, bars=False)
fx, fy = P2(0.0, CB0)
K.relief('trav', fx, fy, *nf, -0.8, 0.0, [(-10.5, 0.0), (10.5, 0.0), (10.5, 21.0), (0.0, 29.0), (-10.5, 21.0)])
K.relief('trav', fx, fy, *nf, 0.0, 0.3, [(-10.9, 20.6), (10.9, 20.6), (10.9, 21.4), (-10.9, 21.4)])
K.relief('trav', fx, fy, *nf, -0.9, 0.3, [(-11.1, 21.2), (0.0, 29.3), (11.1, 21.2), (11.1, 21.9), (0.0, 30.0), (-11.1, 21.9)])
K.relief('trav', fx, fy, *nf, 0.0, 0.35, [(-10.6, 11.4), (10.6, 11.4), (10.6, 12.3), (-10.6, 12.3)])
for u in (-9.6, -3.5, 3.5, 9.6):
    K.relief('trav', fx, fy, *nf, 0.0, 0.4, [(u - 0.5, 0.3), (u + 0.5, 0.3), (u + 0.5, 11.4), (u - 0.5, 11.4)])
    K.relief('trav', fx, fy, *nf, 0.0, 0.4, [(u - 0.4, 12.3), (u + 0.4, 12.3), (u + 0.4, 20.6), (u - 0.4, 20.6)])
K.portal(*P2(0.0, CB0), 0.3, 3.2, 6.8, *nf, orders=2, shape='round', frame='trav', inner='dark', door='door', step=0.3)
for u in (-6.55, 6.55):
    K.portal(*P2(u, CB0), 0.3, 2.4, 5.6, *nf, orders=1, shape='round', frame='trav', inner='dark', door='door', step=0.2)
    K.window(*P2(u, CB0), 14.0, 2.0, 4.6, *nf, shape='round', frame='trav', glass='dark', sill=False, bars=False)
K.window(*P2(0.0, CB0), 13.6, 2.6, 5.6, *nf, shape='round', frame='trav', glass='dark', sill=False, bars=False)
K.relief('trav', fx, fy, *nf, 0.0, 0.25, [(2.7 * math.cos(t), 24.4 + 2.7 * math.sin(t)) for t in (2 * math.pi * k / 28 for k in range(28))])
K.relief('arms', fx, fy, *nf, 0.25, 0.35, [(2.0 * math.cos(t), 24.4 + 2.0 * math.sin(t)) for t in (2 * math.pi * k / 28 for k in range(28))])
K.relief('trav', fx, fy, *nf, 0.35, 0.45, [(-0.9, 23.2), (0.9, 23.2), (0.9, 25.3), (0.0, 26.0), (-0.9, 25.3)])

# the campanile beside the apse: its square shaft, the octagonal belfry, the spire
BA, BB = -13.5, 35.5
K.solid('stone', rect(BA - 2.6, BA + 2.6, BB - 2.6, BB + 2.6), -0.2, 22.0)
K.cornice('trav', rect(BA - 2.6, BA + 2.6, BB - 2.6, BB + 2.6), 21.6, out=0.3, h=0.45)
for z in (9.0, 15.0):
    K.window(*P2(BA, BB - 2.6), z, 0.7, 1.6, *nf, shape='round', frame='trav', glass='dark', sill=False, bars=False)
    K.window(*P2(BA - 2.6, BB), z, 0.7, 1.6, *nw, shape='round', frame='trav', glass='dark', sill=False, bars=False)
OR = 2.4
octo = [P2(BA + OR * math.cos(math.radians(22.5 + 45 * k)), BB + OR * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
K.solid('stone', octo, 22.0, 28.5)
K.cornice('trav', octo, 28.1, out=0.25, h=0.4)
for k in range(8):
    t = math.radians(45 * k)
    ap = OR * math.cos(math.radians(22.5))
    K.window(*P2(BA + ap * math.cos(t), BB + ap * math.sin(t)), 23.4, 0.9, 2.6, *N2(math.cos(t), math.sin(t)), shape='round', frame='trav', glass='dark',
             sill=False, bars=False)
K.spire(*P2(BA, BB), 28.5, 2.3, 6.0, M['piStone'], sides=8, finial='ball', finial_mat=M['piTrav'], name='campanileSpire')

# ------------------------------------------------------------------ Palazzo Piccolomini: three rusticated storeys round a courtyard, pilasters, paired windows, the cornice
PA0, PA1, PB0, PB1, PH, DEP = 15.0, 43.0, -18.0, 12.0, 19.0, 9.0
RANGES = [(PA0, PA0 + DEP, PB0, PB1), (PA1 - DEP, PA1, PB0, PB1), (PA0 + DEP, PA1 - DEP, PB0, PB0 + DEP), (PA0 + DEP, PA1 - DEP, PB1 - DEP, PB1)]
for a0, a1, b0, b1 in RANGES:
    K.solid('sand', rect(a0, a1, b0, b1), -0.2, PH)
OUTER = rect(PA0, PA1, PB0, PB1)
K.band('sand', OUTER, -0.1, 1.2, 0.2)
for z in (6.6, 12.9):
    K.string_course('sandL', OUTER, z, out=0.3, h=0.5)
K.cornice('sandL', OUTER, PH - 0.8, out=1.0, h=0.9)
for a0, a1, b0, b1 in RANGES[:2]:
    hip('tile', a0, a1, b0, b1, PH, 3.2)
for a0, a1, b0, b1 in RANGES[2:]:
    K.side_prism('tile', *P2((a0 + a1) / 2, (b0 + b1) / 2), *N2(0.0, 1.0), a1 - a0 + 1.0, [(-DEP / 2 - 0.5, PH), (DEP / 2 + 0.5, PH), (0.0, PH + 3.2)])


def palace_face(p0, p1, n, bays, door):
    """A face of the palace: pilasters between the bays on each storey, a small high window below, paired
    round-headed windows above, the portal in the middle."""
    (a0, b0), (a1, b1) = p0, p1
    nx, ny = N2(*n)
    for k in range(bays + 1):
        t = k / bays
        x, y = P2(a0 + (a1 - a0) * t, b0 + (b1 - b0) * t)
        for z0, z1 in ((1.2, 6.3), (7.0, 12.6), (13.3, PH - 0.9)):
            K.relief('sandL', x, y, nx, ny, 0.0, 0.22, [(-0.35, z0), (0.35, z0), (0.35, z1), (-0.35, z1)])
    for k in range(bays):
        t = (k + 0.5) / bays
        x, y = P2(a0 + (a1 - a0) * t, b0 + (b1 - b0) * t)
        if door and k == bays // 2:
            K.portal(x, y, 0.0, 2.8, 4.8, nx, ny, orders=2, shape='round', frame='sandL', inner='dark', door='door', step=0.2)
        else:
            K.window(x, y, 3.4, 0.9, 1.0, nx, ny, shape='rect', frame='sandL', glass='glass', sill=True, bars=True)
        for z in (8.0, 14.3):
            K.window(x, y, z, 1.7, 3.0, nx, ny, shape='round', frame='sandL', glass='glass', sill=True, bars=False)
            K.relief('sandL', x, y, nx, ny, 0.0, 0.3, [(-0.09, z), (0.09, z), (0.09, z + 2.4), (-0.09, z + 2.4)])


palace_face((PA0, PB1), (PA0, PB0), (-1.0, 0.0), 9, True)            # to the piazza
palace_face((PA0, PB0), (PA1, PB0), (0.0, -1.0), 9, True)            # to the Corso
# the well before the palace: its basin, two columns and their entablature
wa_, wb_ = 12.3, -6.0
wx, wy = P2(wa_, wb_)
lathe('well', M['piTrav'], [(1.1 * S, 0.0), (1.1 * S, 1.0 * S), (0.9 * S, 1.0 * S), (0.9 * S, 0.3 * S), (0.0, 0.3 * S)], PL.p(wx, wy, 0.1), segs=24)
for db in (-1.0, 1.0):
    K.turned_box('trav', *P2(wa_, wb_ + db), 0.3, 0.3, 0.1, 3.0, TH)
K.turned_box('trav', *P2(wa_, wb_), 0.5, 2.8, 3.0, 3.5, TH)

# ------------------------------------------------------------------ Palazzo Borgia on the left, set aside of the piazza: stone, two-light windows, hipped tile roof
BA0, BA1, BB0, BB1, BH = -31.0, -16.0, -18.0, 2.0, 14.0
K.solid('stone', rect(BA0, BA1, BB0, BB1), -0.2, BH)
K.band('stone', rect(BA0, BA1, BB0, BB1), -0.1, 1.0, 0.12)
K.cornice('trav', rect(BA0, BA1, BB0, BB1), BH - 0.4, out=0.35, h=0.45)
K.string_course('trav', rect(BA0, BA1, BB0, BB1), 6.0)
hip('tile', BA0, BA1, BB0, BB1, BH, 3.6)
for k in range(5):
    u = BA0 + 2.0 + k * (BA1 - BA0 - 4.0) / 4
    x, y = P2(u, BB0)
    if k == 2:
        K.portal(x, y, 0.0, 2.6, 4.2, *nf, orders=1, shape='round', frame='trav', inner='dark', door='door', step=0.2)
    else:
        K.window(x, y, 2.0, 1.0, 1.8, *nf, shape='rect', frame='trav', glass='glass', sill=True, bars=True)
    for z in (7.4, 11.0):
        K.window(x, y, z, 1.6, 2.4, *nf, shape='pointed', frame='trav', glass='glass', sill=True, bars=False)
for k in range(4):
    b = BB0 + 3.0 + k * (BB1 - BB0 - 6.0) / 3
    K.window(*P2(BA0, b), 2.0, 1.0, 1.8, *nw, shape='rect', frame='trav', glass='glass', sill=True, bars=True)
    for z in (7.4, 11.0):
        K.window(*P2(BA0, b), z, 1.3, 2.4, *nw, shape='pointed', frame='trav', glass='glass', sill=True, bars=False)

# ------------------------------------------------------------------ Tuscan houses along the lanes, their fronts to the camera
LIM = 1.40 / S
HOUSE_ROLES = ['h0', 'h1', 'h2', 'h3', 'h4', 'h5']
SPARE = []
HOUSES = []


def house(f0, f1, n, d, r_):
    na, nb = n
    corners = [f0, f1, (f1[0] + na * d, f1[1] + nb * d), (f0[0] + na * d, f0[1] + nb * d)]
    HOUSES.append((min(q[0] for q in corners), max(q[0] for q in corners), min(q[1] for q in corners), max(q[1] for q in corners)))
    h = r_.choice((7.6, 8.2, 10.4, 11.0))
    role = r_.choice(HOUSE_ROLES)
    out = [P2(*q) for q in corners]
    K.solid(role, out, -0.2, h)
    K.cornice('trav', out, h - 0.3, out=0.25, h=0.3)
    xs, ys = [q[0] for q in corners], [q[1] for q in corners]
    hip('tile', min(xs), max(xs), min(ys), max(ys), h, 2.4, eave=0.45)
    w = math.hypot(f1[0] - f0[0], f1[1] - f0[1])
    nfr = N2(-na, -nb)
    count = max(2, int(w / 2.4))
    door = r_.randrange(count)
    for k in range(count):
        t = (k + 0.5) / count
        x, y = P2(f0[0] + (f1[0] - f0[0]) * t, f0[1] + (f1[1] - f0[1]) * t)
        if k == door:
            K.window(x, y, 0.0, 1.3, 2.6, *nfr, shape='round', frame='trav', glass='door', sill=False, bars=False)
        else:
            K.window(x, y, 1.0, 1.0, 1.6, *nfr, shape='rect', frame='trav', glass='glass', sill=True, bars=True)
        for z in ((4.0, 7.2) if h > 10.0 else (4.0,)):
            K.window(x, y, z, 1.0, 1.7, *nfr, shape='rect', frame='trav', glass='glass', sill=True, bars=False)


def terrace(p0, p1, n, seed, dmax=9.0):
    """Houses along a lane from p0 to p1, reaching back to n of it, their fronts to the lane; a spare spot where the tile ends."""
    r_ = random.Random(seed)
    (a0, b0), (a1, b1) = p0, p1
    na, nb = n
    L = math.hypot(a1 - a0, b1 - b0)
    ua, ub = (a1 - a0) / L, (b1 - b0) / L
    s = 0.0
    while s < L - 3.0:
        w = min(r_.uniform(6.0, 8.5), L - s)
        f0, f1 = (a0 + ua * s, b0 + ub * s), (a0 + ua * (s + w), b0 + ub * (s + w))
        d = dmax
        while d >= 5.0 and max(math.hypot(q[0] + OA, q[1] + OB) for q in (f0, f1, (f0[0] + na * d, f0[1] + nb * d), (f1[0] + na * d, f1[1] + nb * d))) > LIM:
            d -= 0.5
        if d < 5.0:
            SPARE.append(((f0[0] + f1[0]) / 2 + na * 2.5, (f0[1] + f1[1]) / 2 + nb * 2.5))
        else:
            house(f0, f1, (na, nb), d, r_)
        s += w


terrace((-40.0, 9.0), (-15.0, 9.0), (0.0, 1.0), 3921)                # behind Palazzo Borgia, left of the cathedral, two rows
ROW1, N1 = min(h[0] for h in HOUSES), len(HOUSES)
terrace((-40.0, 23.0), (-17.0, 23.0), (0.0, 1.0), 3922)
ROW2 = min(h[0] for h in HOUSES[N1:])
for k, r_ in enumerate(((ROW1, -10.2, 2.0, 9.0), (ROW2, -10.2, 18.0, 23.0))):  # the lanes behind Borgia, ending at the last house
    STREETS.append(r_)
    slab(f'lane{k}', M['piSetts'], [PL.xy(*p) for p in rect(*r_)], G - 0.004, G + (0.031 + 0.006 * k) * S, margin=0.03, ground=False)

# ------------------------------------------------------------------ the gardens: the palace garden's trees and flowers, lawn drifts in patches, grouped cypresses, benches, lamps, people
for k, (a0, a1, b0, b1) in enumerate(QS):
    cx, cy = PL.xy(*P2((a0 + a1) / 2, (b0 + b1) / 2))
    wood(None, (cx, cy, 1.4 * S), kind='broadleaf', size=0.05, density=1.6, cap=2, seed=3912 + k, gaps=0.0, edge=0.1, colours=('#3f7a35', '#4b8a3c', '#376d30'))
    grass_drifts(None, (cx, cy, 2.6 * S), size=0.02, density=1.6, cap=20, seed=3920 + k, colours=('#d8b23a', '#c75d7a', '#ece4d2'))
PAVED = STREETS + [(-15.0, 15.0, -18.0, 6.0), (BA0, BA1, BB0, BB1), (CA0 - 0.5, CA1 + 0.5, CB0, 46.0), (BA - 3.0, BA + 3.0, BB - 3.0, BB + 3.0),
                   (PA0, PA1, PB0, PB1), (GD[0], GD[1], GD[2], GD[3] + 0.7)] + HOUSES


def garden_d(a, b):
    """How far a spot is from the paving and the buildings (metres; negative on them)."""
    return min(max(a0 - a, a - a1, b0 - b, b - b1) for a0, a1, b0, b1 in PAVED)


# cypress groups: beside Palazzo Borgia, at the two front corners of the lawn before the Corso (its middle kept open), behind
CYPRESS = [(-38.0, -11.0, 3.4), (-37.0, -2.0, 2.6), (-19.0, -31.0, 3.0), (-10.0, -35.0, 2.2), (25.0, -30.5, 3.0), (16.0, -34.5, 2.2),
           (-6.0, 50.0, 3.0), (25.0, 36.0, 3.0)] + [(a, b, 2.4) for a, b in SPARE]
for k, (ga, gb, gr) in enumerate(CYPRESS):
    cx, cy = PL.xy(*P2(ga, gb))
    wood(land, (cx, cy, (gr + 0.6) * S), kind='conifer', size=0.056, density=2.6, cap=max(4, int(gr * 3.0)), seed=3930 + k, gaps=0.0, edge=0.1,
         colours=('#2f5a2a', '#36652f', '#2a5226'))


def drift_patches(x, y):
    a, b = plan(x / S, y / S)
    return min(mnoise.noise(Vector((a * 0.3, b * 0.3, 4.1))) + 0.02, (garden_d(a, b) - 0.6) / 2.0)


grass_drifts(land, drift_patches, size=0.022, density=3.5, cap=1100, seed=3914, colours=('#4a7530', '#557f36', '#41692b'))
grass_drifts(land, drift_patches, size=0.02, density=0.9, cap=160, seed=3916, colours=('#d8b23a', '#ece4d2', '#c75d7a'))
for a in (-14.0, -6.0, 12.0, 20.0):                                   # stone benches on the lawn's Corso side
    K.turned_box('trav', *P2(a, -25.6), 1.8, 0.5, 0.0, 0.48, TH)
    K.turned_box('trav', *P2(a, -25.85), 1.8, 0.1, 0.48, 0.95, TH)
for a, b in ((-9.0, -17.0), (9.0, -17.0), (-14.0, 5.0), (14.0, 5.0), (-10.0, -25.3), (16.0, -25.3)):
    K.lamp(*P2(a, b), h=4.2, role='iron')
SPOTS = []
for _ in range(4000):
    if len(SPOTS) >= 20:
        break
    a, b = rng.uniform(-28.0, 38.0), rng.uniform(-23.5, 5.0)
    w = 10.0 + 5.0 * (b + 18.0) / 24.0
    on_corso = -24.0 < b < -19.0
    in_piazza = b > -17.5 and -w + 0.8 < a < w - 0.8
    if not (on_corso or in_piazza) or math.hypot(a - wa_, b - wb_) < 2.2:
        continue
    x, y = P2(a, b)
    if any(math.hypot(x - p, y - q) < 2.6 for p, q, _z in SPOTS):
        continue
    SPOTS.append((x, y, 0.12 if in_piazza else 0.03))
K.people(SPOTS, PL.people_scale(1.5), seed=3915)

roles = {'trav': M['piTrav'], 'stone': M['piStone'], 'sand': M['piSand'], 'sandL': M['piSandL'], 'tile': M['piTile'], 'arms': M['piSandL'],
         'door': M['piDoor'], 'dark': M['piDark'], 'glass': M['piGlass'], 'iron': M['piIron'], 'lampGlass': M['piLamp'],
         'h0': M['piH0'], 'h1': M['piH1'], 'h2': M['piH2'], 'h3': M['piH3'], 'h4': M['piH4'], 'h5': M['piH5']}
K.build(roles)
render('pienza')
