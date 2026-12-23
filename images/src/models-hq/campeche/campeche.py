# Campeche (Mexico), the walled colonial port, built to the HQ standard (hq.py, parts.py, scenery.py), laid
# out in metres (a across, b back from the sea towards the cathedral), seen from the corner over the sea wall:
# the cathedral of the Immaculate Conception at the head of the Parque Principal, its stone front in three
# orders between two towers with their two-stage belfries and cupolas, the dome over the crossing; the park
# with its octagonal kiosk, lawns, grouped laurels, benches and lamps; the painted colonial houses in their
# rows, white cornices and window grilles, flat roofs; the Puerta de Mar and the stretch of wall to the
# Baluarte de la Soledad, its parapet, cordon and round sentry boxes; palms and lawns outside the wall.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import Land, wood, grass_drifts
from mathutils import Vector, noise as mnoise

setup(base=False)
rng = random.Random(4111)
PL = Plan(1.494 / 46.0)
S = PL.S
K = Kit(PL)

TH = math.radians(13.0)                                               # corner-on: over the bastion and the gate into the park
CT, SN = math.cos(TH), math.sin(TH)
OA, OB = 0.0, 0.0


def P2(a, b):
    a, b = a + OA, b + OB
    return (a * CT - b * SN, a * SN + b * CT)


def N2(na, nb):
    return (na * CT - nb * SN, na * SN + nb * CT)


def plan(x, y):
    return x * CT + y * SN - OA, -x * SN + y * CT - OB


def rect(a0, a1, b0, b1):
    return [P2(a0, b0), P2(a1, b0), P2(a1, b1), P2(a0, b1)]


def merlons(pts, z, closed=True, w=0.8, gap=0.85, h=1.0, d=0.5, inset=0.3, role='wall'):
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


# ------------------------------------------------------------------ materials
M['caStone'] = masonry('caStone', '#d8d1c0', '#c7bfab', scale=1.0 / (0.5 * S), vary='#d0c8b5')
M['caWhite'] = cavity(material('caWhite', '#f1ede3', 0.85, vary='#e9e4d8', vary_scale=1.0 / (2.5 * S)), 0.03, 0.6)
M['caWall'] = masonry('caWall', '#cdbf9c', '#bcae8b', scale=1.0 / (0.55 * S), vary='#c4b593')
M['caWallL'] = material('caWallL', '#dccfae', 0.85)
M['caPave'] = material('caPave', '#d9d0bd', 0.9, vary='#cfc6b2', vary_scale=1.0 / (1.0 * S))
M['caSetts'] = masonry('caSetts', '#a9a194', '#8f877a', scale=1.0 / (0.25 * S), vary='#9e968a')
M['caLawn'] = material('caLawn', '#4f7f34', 0.92, vary='#5a8a3a', vary_scale=1.0 / (1.5 * S))
M['caDoor'] = boarded(material('caDoor', '#5a3b22', 0.75), 0.3 * S, strength=0.3, gap=0.3)
M['caShutter'] = boarded(material('caShutter', '#3f5a3e', 0.75), 0.25 * S, strength=0.3, gap=0.3)
M['caDark'] = material('caDark', '#2b2826', 0.95)
M['caGlass'] = material('caGlass', '#38434a', 0.35)
M['caIron'] = material('caIron', '#2f3133', 0.5, metallic=0.6)
M['caLamp'] = material('caLamp', '#f3ecd2', 0.4)
M['caRoof'] = material('caRoof', '#a59d91', 0.9, vary='#9c9488', vary_scale=1.0 / (2.0 * S))
M['caKiosk'] = material('caKiosk', '#4f7d78', 0.7, vary='#477370', vary_scale=1.0 / (1.0 * S))
M['caFrond'] = material('caFrond', '#4f8c37', 0.8, vary='#5d9a40', vary_scale=20)
M['caFruit'] = material('caFruit', '#c9a03a', 0.6)
HOUSE_COLS = ('#e58fa3', '#e9c34e', '#6c9fd0', '#53b3a6', '#e8935a', '#97c470', '#ad95cf', '#d8735a')
for k, c in enumerate(HOUSE_COLS):
    M[f'caH{k}'] = cavity(material(f'caH{k}', c, 0.88, vary=c, vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)

# ------------------------------------------------------------------ the ground: lawns, setts only on the streets, the park's paving and lawns
land = Land(base=lambda x, y: 0.0, grass=('#4f7f34', '#5a8a3a'), earth='#4f7f34', cut='#4b7832')
land.build()
PA0, PA1, PB0, PB1 = -18.0, 18.0, -15.0, 7.0                         # the Parque Principal
STREETS = [(-60.0, 60.0, -21.0, -15.0),                               # along the inside of the wall
           (-60.0, -18.0, -6.0, 0.0), (18.0, 60.0, -6.0, 0.0),       # the cross streets
           (-60.0, -12.0, 9.0, 15.0), (12.0, 60.0, 9.0, 15.0),
           (-60.0, -12.0, 24.0, 29.0), (12.0, 60.0, 24.0, 29.0),
           (-24.0, -18.0, -15.0, 9.0), (18.0, 24.0, -15.0, 9.0),     # the park's sides
           (-18.0, 18.0, 7.0, 10.0),                                  # before the cathedral
           (-16.0, -12.0, 10.0, 60.0), (12.0, 16.0, 10.0, 60.0)]     # beside it
for k, r_ in enumerate(STREETS):
    slab(f'setts{k}', M['caSetts'], [PL.xy(*p) for p in rect(*r_)], G - 0.004, G + (0.02 + 0.005 * k) * S, margin=0.03, ground=False)
slab('park', M['caPave'], [PL.xy(*p) for p in rect(PA0, PA1, PB0, PB1)], G - 0.003, G + 0.1 * S, margin=0.03, ground=False)
KC = (0.0, -4.0)                                                      # the kiosk
QS = [(-16.0, -3.5, -13.0, -6.5), (3.5, 16.0, -13.0, -6.5), (-16.0, -3.5, -1.5, 5.0), (3.5, 16.0, -1.5, 5.0)]
for k, q in enumerate(QS):
    slab(f'lawn{k}', M['caLawn'], [PL.xy(*p) for p in rect(*q)], G - 0.002, G + 0.14 * S, margin=0.03, ground=False)

# ------------------------------------------------------------------ the cathedral: the front in three orders between the towers, the nave and aisles, the dome
nf, nw = N2(0.0, -1.0), N2(-1.0, 0.0)
CB0 = 10.0
K.solid('stone', rect(-12.0, 12.0, 16.0, 37.0), -0.2, 11.0)           # the aisles
K.cornice('white', rect(-12.0, 12.0, 16.0, 37.0), 10.6, out=0.3, h=0.4)
K.solid('stone', rect(-6.5, 6.5, 16.0, 40.0), -0.2, 16.0)             # the nave and the sanctuary
K.cornice('white', rect(-6.5, 6.5, 16.0, 40.0), 15.6, out=0.3, h=0.4)
K.side_prism('roof', *P2(0.0, 28.0), *N2(1.0, 0.0), 24.0, [(-6.8, 15.95)] + [(6.8 * math.cos(t), 15.95 + 1.8 * math.sin(t)) for t in
                                                                           (math.pi * k / 10 for k in range(1, 10))] + [(6.8, 15.95)])
K.solid('stone', rect(-5.0, 5.0, 40.0, 44.0), -0.2, 15.0)             # the apse
K.cornice('white', rect(-5.0, 5.0, 40.0, 44.0), 14.6, out=0.3, h=0.4)
for b in (20.0, 26.0, 32.0):
    K.window(*P2(-12.0, b), 3.6, 1.6, 3.2, *nw, shape='round', frame='white', glass='glass', sill=True, bars=False)
    K.window(*P2(-6.5, b), 11.8, 1.4, 2.6, *nw, shape='round', frame='white', glass='glass', sill=True, bars=False)
K.dome(*P2(0.0, 31.0), 16.0, 4.6, 4.6, M['caWhite'], ribs=8, rib_mat=M['caStone'], drum=3.0, drum_mat=M['caStone'], cornice_mat=M['caWhite'],
       drum_windows=8, lantern_mat=M['caWhite'], finial='cross', finial_mat=M['caIron'], name='crossingDome')
# the front between the towers, rising to its scrolled gable
K.solid('stone', rect(-6.0, 6.0, CB0, 16.0), -0.2, 21.0)
fx, fy = P2(0.0, CB0)
gable = [(-6.0, 20.8), (-4.6, 22.0), (-4.0, 23.2), (-2.6, 23.6), (-1.6, 24.8), (0.0, 25.4), (1.6, 24.8), (2.6, 23.6), (4.0, 23.2), (4.6, 22.0), (6.0, 20.8)]
K.relief('stone', fx, fy, *nf, -1.2, 0.0, gable)
for (u0, z0), (u1, z1) in zip(gable, gable[1:]):                     # its white coping
    K.relief('white', fx, fy, *nf, -1.3, 0.15, [(u0, z0), (u1, z1), (u1, z1 + 0.35), (u0, z0 + 0.35)])
for u in (-6.0, 6.0):                                                 # the scrolls at its feet and the finials
    K.relief('white', fx, fy, *nf, 0.0, 0.3, [(u + 0.6 * math.cos(t), 21.5 + 0.6 * math.sin(t)) for t in (2 * math.pi * k / 16 for k in range(16))])
K.blob('white', *P2(0.0, CB0 + 0.6), 25.9, 0.45)
for z in (8.6, 15.2, 20.6):                                           # the cornices across the front and the towers
    K.relief('white', fx, fy, *nf, 0.0, 0.4, [(-12.2, z), (12.2, z), (12.2, z + 0.45), (-12.2, z + 0.45)])
for u in (-5.3, -3.6, 3.6, 5.3):                                      # the pilasters of the first and second orders
    K.relief('white', fx, fy, *nf, 0.0, 0.3, [(u - 0.35, 0.4), (u + 0.35, 0.4), (u + 0.35, 8.6), (u - 0.35, 8.6)])
    K.relief('white', fx, fy, *nf, 0.0, 0.25, [(u - 0.3, 9.05), (u + 0.3, 9.05), (u + 0.3, 15.2), (u - 0.3, 15.2)])
for u in (-2.6, 2.6):
    K.relief('white', fx, fy, *nf, 0.0, 0.22, [(u - 0.3, 15.65), (u + 0.3, 15.65), (u + 0.3, 20.6), (u - 0.3, 20.6)])
K.portal(fx, fy, 0.3, 3.4, 6.3, *nf, orders=2, shape='round', frame='white', inner='dark', door='door', step=0.3)
K.window(fx, fy, 10.0, 2.4, 3.8, *nf, shape='round', frame='white', glass='glass', sill=True, bars=False)
K.window(fx, fy, 16.4, 1.4, 2.8, *nf, shape='round', frame='white', glass='dark', sill=False, bars=False)
K.relief('white', fx, fy, *nf, 0.0, 0.25, [(0.85 * math.cos(t), 22.6 + 0.85 * math.sin(t)) for t in (2 * math.pi * k / 20 for k in range(20))])
K.relief('dark', fx, fy, *nf, 0.25, 0.3, [(0.55 * math.cos(t), 22.6 + 0.55 * math.sin(t)) for t in (2 * math.pi * k / 20 for k in range(20))])

# the two towers: the square shafts, two belfry stages with their arches, pinnacles, the tiled cupolas
for sgn in (-1.0, 1.0):
    t0, t1 = sorted((sgn * 6.0, sgn * 12.0))
    tc = (t0 + t1) / 2
    K.solid('stone', rect(t0, t1, CB0, 16.0), -0.2, 21.0)
    for z in (11.5, 17.0):
        K.window(*P2(tc, CB0), z, 1.0, 1.8, *nf, shape='round', frame='white', glass='dark', sill=True, bars=False)
    b0 = rect(t0 + 0.5, t1 - 0.5, CB0 + 0.5, 15.5)
    K.solid('stone', b0, 21.0, 26.0)
    K.cornice('white', b0, 25.6, out=0.35, h=0.45)
    K.solid('stone', rect(t0 + 1.3, t1 - 1.3, CB0 + 1.3, 14.7), 26.0, 30.0)
    K.cornice('white', rect(t0 + 1.3, t1 - 1.3, CB0 + 1.3, 14.7), 29.6, out=0.3, h=0.4)
    for (wa, wb), n in (((tc, CB0 + 0.5), nf), ((t0 + 0.5, 13.0), nw), ((t1 - 0.5, 13.0), N2(1.0, 0.0))):
        K.window(*P2(wa, wb), 21.8, 2.0, 3.4, *n, shape='round', frame='white', glass='dark', sill=False, bars=False)
    for (wa, wb), n in (((tc, CB0 + 1.3), nf), ((t0 + 1.3, 13.0), nw), ((t1 - 1.3, 13.0), N2(1.0, 0.0))):
        K.window(*P2(wa, wb), 26.6, 1.3, 2.4, *n, shape='round', frame='white', glass='dark', sill=False, bars=False)
    for pa, pb in ((t0 + 0.7, CB0 + 0.7), (t1 - 0.7, CB0 + 0.7), (t0 + 0.7, 15.3), (t1 - 0.7, 15.3)):
        K.spire(*P2(pa, pb), 26.0, 0.35, 1.6, M['caWhite'], sides=8, finial='ball', finial_mat=M['caWhite'], name='pinnacle')
    K.dome(*P2(tc, 13.0), 30.0, 1.75, 1.9, M['caWhite'], ribs=8, rib_mat=M['caStone'], lantern_mat=M['caWhite'], finial='cross',
           finial_mat=M['caIron'], name='towerCupola')

# ------------------------------------------------------------------ the park: the kiosk, grouped laurels, benches, lamps
kx, ky = P2(*KC)
ring = lambda r, n=8, rot=math.pi / 8: [P2(KC[0] + r * math.cos(rot + 2 * math.pi * k / n), KC[1] + r * math.sin(rot + 2 * math.pi * k / n)) for k in range(n)]
K.solid('white', ring(4.4), -0.2, 0.9)
K.parapet(ring(4.2), 0.9, closed=True, h=0.8, spacing=0.6, role='white')
for k in range(8):
    t = math.pi / 8 + 2 * math.pi * k / 8
    K.turned_box('white', *P2(KC[0] + 3.85 * math.cos(t), KC[1] + 3.85 * math.sin(t)), 0.32, 0.32, 0.9, 4.9, TH)
K.solid('white', ring(4.15), 4.9, 5.4)
K.polygon_roof('kiosk', ring(4.7), (kx, ky, 7.6), 5.3)
K.solid('kiosk', ring(0.9), 7.2, 8.0)
K.polygon_roof('kiosk', ring(1.15), (kx, ky, 8.9), 7.95)
K.blob('white', *P2(*KC), 9.05, 0.2)
LAURELS = [(-13.4, -10.4), (13.4, -10.4), (-13.4, 2.4), (13.4, 2.4)]   # a laurel group at each lawn's outer corner
for k, ((a0, a1, b0, b1), (ga, gb)) in enumerate(zip(QS, LAURELS)):
    cx, cy = PL.xy(*P2(ga, gb))
    wood(None, (cx, cy, 2.2 * S), kind='broadleaf', size=0.06, density=1.8, cap=3, seed=4120 + k, gaps=0.0, edge=0.1,
         colours=('#3f7a35', '#4b8a3c', '#376d30'))
    lx, ly = PL.xy(*P2((a0 + a1) / 2, (b0 + b1) / 2))
    grass_drifts(None, (lx, ly, 3.2 * S), size=0.018, density=1.8, cap=26, seed=4130 + k, colours=('#d8b23a', '#c75d7a', '#ece4d2'))
for a, b in ((-8.0, -14.2), (8.0, -14.2), (-8.0, 6.2), (8.0, 6.2), (-17.2, -4.0), (17.2, -4.0)):
    K.lamp(*P2(a, b), h=4.0, role='iron')
for a in (-10.0, 10.0):
    K.turned_box('white', *P2(a, -5.6), 1.8, 0.5, 0.1, 0.55, TH)
    K.turned_box('white', *P2(a, -2.4), 1.8, 0.5, 0.1, 0.55, TH)

# ------------------------------------------------------------------ the sea wall: the Puerta de Mar, the wall, the Baluarte de la Soledad
# the gate: its arch to the sea, pilasters, cornice and the raised gable with its niche
GT = (-6.0, 4.0, -28.0, -19.0)
K.solid('wall', rect(*GT), -0.2, 8.0)
K.band('wall', rect(*GT), -0.1, 1.2, 0.3)
K.cornice('wallL', rect(*GT), 7.6, out=0.35, h=0.45)
gx, gy = P2((GT[0] + GT[1]) / 2, GT[2])
K.portal(gx, gy, 0.0, 3.6, 5.6, *nf, orders=2, shape='round', frame='wallL', inner='dark', door='dark', step=0.3)
for u in (-3.6, 3.6):
    K.relief('wallL', gx, gy, *nf, 0.0, 0.35, [(u - 0.45, 1.2), (u + 0.45, 1.2), (u + 0.45, 7.6), (u - 0.45, 7.6)])
top = [(-3.4, 8.0), (-2.6, 9.0), (-1.2, 9.4), (0.0, 10.6), (1.2, 9.4), (2.6, 9.0), (3.4, 8.0)]
K.relief('wall', gx, gy, *nf, -1.0, 0.0, top)
for (u0, z0), (u1, z1) in zip(top, top[1:]):
    K.relief('wallL', gx, gy, *nf, -1.1, 0.12, [(u0, z0), (u1, z1), (u1, z1 + 0.3), (u0, z0 + 0.3)])
K.window(gx, gy, 8.3, 0.9, 1.4, *nf, shape='round', frame='wallL', glass='dark', sill=False, bars=False)
merlons([(GT[0], GT[2]), (-4.6, GT[2])], 8.0, closed=False, inset=0.35)
merlons([(2.6, GT[2]), (GT[1], GT[2])], 8.0, closed=False, inset=0.35)
merlons([(GT[0], GT[3]), (GT[0], GT[2])], 8.0, closed=False, inset=0.35)
# the wall to the bastion, and the bastion: its faces to the salient, cordon, parapet and sentry boxes
WL = (4.0, 14.0, -27.0, -21.0)
K.solid('wall', rect(*WL), -0.2, 6.5)
K.band('wall', rect(*WL), -0.1, 1.2, 0.3)
K.string_course('wallL', rect(*WL), 5.0, out=0.3, h=0.4)
merlons([(WL[0], WL[2]), (WL[1], WL[2])], 6.5, closed=False, inset=0.35)
BAS = [(14.0, -21.0), (14.0, -29.0), (23.0, -37.5), (32.0, -29.0), (32.0, -21.0)]
bas = [P2(*p) for p in BAS[::-1]]
K.solid('wall', bas, -0.2, 7.0)
K.band('wall', bas, -0.1, 1.4, 0.35)
K.string_course('wallL', bas, 5.4, out=0.32, h=0.42)
merlons(BAS, 7.0, closed=False, inset=0.35)
for (pa, pb), (da, db) in ((BAS[2], (0.0, 1.0)), (BAS[1], (0.7071, 0.7071)), (BAS[3], (-0.7071, 0.7071))):   # the round sentry boxes at the angles
    ga, gb = pa + da * 0.7, pb + db * 0.7
    lathe('garita', M['caWallL'], [(0.0, 5.4 * S), (0.35 * S, 5.4 * S), (0.95 * S, 6.6 * S), (0.95 * S, 8.6 * S), (1.1 * S, 8.7 * S), (1.1 * S, 8.9 * S),
                                   (0.8 * S, 9.4 * S), (0.4 * S, 9.75 * S), (0.0, 9.85 * S)], PL.p(*P2(ga, gb), 0.0), segs=20)
    K.blob('wallL', *P2(ga, gb), 10.05, 0.22)
    K.window(*P2(ga - 0.95 * da, gb - 0.95 * db), 7.2, 0.25, 0.7,
             *N2(-da, -db), shape='rect', frame='wallL', glass='dark', sill=False, bars=False)

# ------------------------------------------------------------------ the painted houses in their rows, fronts to the camera
LIM = 1.40 / S
HOUSE_ROLES = [f'h{k}' for k in range(len(HOUSE_COLS))]
SPARE, HOUSES = [], []


def house(f0, f1, d, r_):
    """A house fronting the line f0-f1 (along a), reaching d metres back: painted walls, white cornice and
    parapet, a flat roof; its door and grilled windows, a balconied upper floor on the taller ones."""
    a0, a1 = sorted((f0[0], f1[0]))
    b0, b1 = f0[1], f0[1] + d
    HOUSES.append((a0, a1, b0, b1))
    tall = r_.random() < 0.45
    h = r_.uniform(8.6, 9.6) if tall else r_.uniform(5.6, 6.6)
    role = r_.choice(HOUSE_ROLES)
    out = rect(a0, a1, b0, b1)
    K.solid(role, out, -0.2, h)
    K.band('white', out, -0.1, 0.6, 0.06)
    K.cornice('white', out, h - 0.45, out=0.22, h=0.3)
    K.solid(role, out, h, h + 0.5)                                    # the parapet in the house's own colour
    K.solid('roof', rect(a0 + 0.25, a1 - 0.25, b0 + 0.25, b1 - 0.25), h + 0.1, h + 0.55)
    w = a1 - a0
    count = max(2, int(w / 2.6))
    door = r_.randrange(count)
    for k in range(count):
        x, y = P2(a0 + w * (k + 0.5) / count, b0)
        if k == door:
            K.window(x, y, 0.0, 1.4, 2.9, *nf, shape='rect', frame='white', glass='door', sill=False, bars=False)
        else:
            K.window(x, y, 0.7, 1.1, 2.3, *nf, shape='rect', frame='white', glass='shutter', sill=True, bars=True)
        if tall:
            K.window(x, y, 4.6, 1.1, 2.4, *nf, shape='rect', frame='white', glass='shutter', sill=False, bars=False)
            K.turned_box('white', *P2(a0 + w * (k + 0.5) / count, b0 - 0.35), 1.6, 0.7, 4.45, 4.6, TH)
            K.turned_box('iron', *P2(a0 + w * (k + 0.5) / count, b0 - 0.68), 1.6, 0.06, 4.6, 5.5, TH)


def terrace(a_from, a_to, b, seed, dmax=9.0):
    """Houses side by side along a street at b, their fronts on it, from a_from to a_to; a spare spot where the tile ends."""
    r_ = random.Random(seed)
    lo, hi = sorted((a_from, a_to))
    s = lo
    while s < hi - 3.0:
        w = min(r_.uniform(5.5, 8.0), hi - s)
        f0, f1 = (s, b), (s + w, b)
        d = dmax
        while d >= 5.0 and max(math.hypot(*P2(qa, qb)) for qa, qb in (f0, f1, (s, b + d), (s + w, b + d))) > LIM:
            d -= 0.5
        if d < 5.0:
            SPARE.append((s + w / 2, b + 2.5))
        else:
            house(f0, f1, d, r_)
        s += w


for k, (a_from, a_to, b) in enumerate(((-46.0, -24.0, -15.0), (24.0, 46.0, -15.0), (-46.0, -24.0, 0.0), (24.0, 46.0, 0.0),
                                       (-46.0, -16.0, 15.0), (16.0, 46.0, 15.0), (-44.0, -16.0, 29.0), (16.0, 44.0, 29.0))):
    terrace(a_from, a_to, b, 4140 + k)

# ------------------------------------------------------------------ lawns outside: drift patches, palm groups, people
PAVED = STREETS + HOUSES + [(PA0, PA1, PB0, PB1), (-12.5, 12.5, CB0, 44.5), GT, WL, (14.0, 32.0, -37.5, -21.0)]


def garden_d(a, b):
    """How far a spot is from the paving, the walls and the buildings (metres; negative on them)."""
    return min(max(a0 - a, a - a1, b0 - b, b - b1) for a0, a1, b0, b1 in PAVED)


def drift_patches(x, y):
    a, b = plan(x / S, y / S)
    return min(mnoise.noise(Vector((a * 0.3, b * 0.3, 1.7))) + 0.02, (garden_d(a, b) - 0.6) / 2.0)


PALMS = [(-22.0, -32.0, 4), (-27.0, -25.0, 3), (-36.0, -16.0, 2), (38.0, -14.0, 2)]           # clear of the Puerta de Mar + [(a, b, 1) for a, b in SPARE]
k = 0
for ga, gb, n in PALMS:
    if garden_d(ga, gb) < 1.5 or math.hypot(*P2(ga, gb)) > 41.5:
        continue
    for j in range(n):
        t = 2 * math.pi * j / n + 0.6 * k
        pa, pb = (ga + 1.6 * math.cos(t), gb + 1.6 * math.sin(t)) if n > 1 else (ga, gb)
        K.palm(*P2(pa, pb), rng.uniform(8.0, 11.0), name=f'palm{k}')
        k += 1
grass_drifts(land, drift_patches, size=0.022, density=3.5, cap=900, seed=4150, colours=('#4a7530', '#557f36', '#41692b'))
grass_drifts(land, drift_patches, size=0.02, density=0.9, cap=110, seed=4151, colours=('#d8b23a', '#ece4d2', '#c75d7a'))
SPOTS = []
for _ in range(4000):
    if len(SPOTS) >= 22:
        break
    a, b = rng.uniform(-30.0, 30.0), rng.uniform(-21.0, 9.5)
    in_park = PA0 + 0.8 < a < PA1 - 0.8 and PB0 + 0.8 < b < PB1 - 0.8
    on_path = in_park and min(max(qa0 - a, a - qa1, qb0 - b, b - qb1) for qa0, qa1, qb0, qb1 in QS) > 0.6 and math.hypot(a - KC[0], b - KC[1]) > 5.0
    on_street = not in_park and garden_d(a, b) < 0 and any(sa0 < a < sa1 and sb0 < b < sb1 for sa0, sa1, sb0, sb1 in STREETS)
    if not (on_path or on_street) or any(ha0 - 0.5 < a < ha1 + 0.5 and hb0 - 0.5 < b < hb1 + 0.5 for ha0, ha1, hb0, hb1 in HOUSES + [GT, WL]):
        continue
    x, y = P2(a, b)
    if any(math.hypot(x - p, y - r_) < 2.8 for p, r_, _z in SPOTS):
        continue
    SPOTS.append((x, y, 0.1 if in_park else 0.04))
K.people(SPOTS, PL.people_scale(1.5), seed=4152)

roles = {'stone': M['caStone'], 'white': M['caWhite'], 'trim': M['caWhite'], 'wall': M['caWall'], 'wallL': M['caWallL'], 'roof': M['caRoof'],
         'kiosk': M['caKiosk'], 'door': M['caDoor'], 'shutter': M['caShutter'], 'dark': M['caDark'], 'glass': M['caGlass'], 'iron': M['caIron'],
         'lampGlass': M['caLamp'], 'palm': M['caFrond'], 'fruit': M['caFruit']}
roles.update({f'h{k}': M[f'caH{k}'] for k in range(len(HOUSE_COLS))})
K.build(roles)
render('campeche')
