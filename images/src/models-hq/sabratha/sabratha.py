# The theatre of Sabratha, Libya, in the high-quality look (hq.py, parts.py), laid out in metres along the stage:
# x along the scaenae frons, y from the seats towards it and on to the sea. The scaenae frons the Italians raised
# again in the 1930s, three storeys of Corinthian columns of veined marble on their podiums, the entablatures
# breaking forward over each pair, round its three curved recesses, the royal door in the middle and the guests'
# doors either side, the sandstone wall behind them; the stage, and the pulpitum's front with its rectangular and
# curved niches and its reliefs; the orchestra; the cavea's seats of pale sandstone in two flights with their
# stairs and the walkway between, the end walls over the side passages; outside, the cavea's arcades in two
# storeys of arches between half-columns, their tops broken in places; behind the stage the portico's broken
# columns, the beach, palms and the Mediterranean; people on the seats and the stage. It is seen from the seats'
# side, down to the stage.
# Run: blender -b --factory-startup -P sabratha.py -- sabratha-1024.png 1024 sabratha.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(190)
PL = Plan(0.0335, origin=(0.0, -9.0))
S = PL.S
M['sbGround'] = material('sbGround', '#cdb27f', 0.92, vary='#bfa06c', vary_scale=5, bump=0.25, bump_scale=300)
bpy.data.objects['turf'].data.materials[0] = M['sbGround']   # hq.py paints the rim as the ground meeting it
M['sbWall'] = cavity(ashlar('sbWall', '#d6a167', '#bb8a57', '#cc955d', 1.2, 0.6, S, rough=0.86), 0.02, 0.45)
M['sbSeat'] = cavity(banded(material('sbSeat', '#e3c79a', 0.8, vary='#d6b788', vary_scale=14, bump=0.15, bump_scale=200), 'Z', 0.314 / (0.42 * S),
                            strength=0.4), 0.02, 0.45)
M['sbStair'] = cavity(material('sbStair', '#c9a273', 0.85, vary='#b89262', vary_scale=14, bump=0.2, bump_scale=200), 0.02, 0.45)
M['sbMarble'] = cavity(material('sbMarble', '#f1ebe0', 0.45, vary='#e4dccd', vary_scale=18, bump=0.05, bump_scale=200), 0.015, 0.5)
M['sbShaft'] = material('sbShaft', '#c8a3a0', 0.35, vary='#a98583', vary_scale=40, bump=0.04, bump_scale=300)
M['sbShaft2'] = material('sbShaft2', '#a8b0a8', 0.35, vary='#8e978f', vary_scale=40, bump=0.04, bump_scale=300)
M['sbStage'] = banded(material('sbStage', '#9a7650', 0.7, vary='#87653f', vary_scale=30, bump=0.1, bump_scale=300), 'X', 0.314 / (0.3 * S), strength=0.5)
M['sbOrch'] = ashlar('sbOrch', '#e6ddcc', '#b9b0a0', '#d7cdba', 1.6, 1.6, S, rough=0.4)
M['sbSand'] = material('sbSand', '#ecd6a6', 0.9, vary='#e0c793', vary_scale=4, bump=0.2, bump_scale=300)
M['sbSea'] = material('sbSea', '#1d72a3', 0.2, vary='#2a8cbf', vary_scale=3, bump=0.05, bump_scale=40, coat=0.6)
M['sbDark'] = material('sbDark', '#2a2119', 0.9)
M['sbTrim'] = cavity(material('sbTrim', '#e2b880', 0.8, vary='#d6aa72', vary_scale=14, bump=0.15, bump_scale=200), 0.02, 0.45)
M['sbPalm'] = material('sbPalm', '#5d8c3c', 0.8, vary='#4e7c33', vary_scale=14, bump=0.3, bump_scale=90)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the beach and the sea behind the stage
slab('beach', M['sbSand'], [PL.xy(x, y) for x, y in ((-60.0, 21.0), (60.0, 21.0), (60.0, 60.0), (-60.0, 60.0))], G - 0.002, G + 0.0006, margin=0.006)
shore = [(x, 28.5 + 1.6 * math.sin(x / 7.0) + 0.8 * math.sin(x / 3.1)) for x in [-60.0 + 2.0 * k for k in range(61)]]
slab('sea', M['sbSea'], [PL.xy(x, y) for x, y in shore + [(60.0, 70.0), (-60.0, 70.0)]], G - 0.002, G + 0.001, margin=0.006)


# ------------------------------------------------------------------ the cavea
CUT = 1.5               # the seats end this far in front of the stage, over the side passages
R_ORCH = 9.5


def from_angle(r):
    return math.pi + math.asin(min(1.0, CUT / r))


def to_angle(r):
    return 2 * math.pi - math.asin(min(1.0, CUT / r))


def gap(a, side):
    return lambda r: a + side * 0.6 / r


def fixed(a):
    return lambda r: a


def band(role, r0, r1, z0, z1, a0, a1):
    """A curved band of the cavea from radius r0 to r1, between the angles a0(r) and a1(r)."""
    n = max(3, int((a1(r1) - a0(r1)) * r1 / 1.2))
    inner = [(r0 * math.cos(a), r0 * math.sin(a)) for a in (a0(r0) + (a1(r0) - a0(r0)) * k / n for k in range(n + 1))]
    outer = [(r1 * math.cos(a), r1 * math.sin(a)) for a in (a1(r1) - (a1(r1) - a0(r1)) * k / n for k in range(n + 1))]
    K.solid(role, inner + outer, z0, z1)


ROW, RISE = 0.8, 0.42


def flight(r_start, z_start, rows, stairs):
    starts = [from_angle] + [gap(a, 1) for a in stairs]
    ends = [gap(a, -1) for a in stairs] + [to_angle]
    below = z_start
    for k in range(rows):
        r0, z = r_start + ROW * k, z_start + RISE * (k + 1)
        for a0, a1 in zip(starts, ends):
            band('seat', r0, r0 + ROW, -0.2, z, a0, a1)
        for a in stairs:
            u, t = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
            for ra, rb, top in ((r0, r0 + ROW / 2, (below + z) / 2), (r0 + ROW / 2, r0 + ROW, z)):
                K.solid('stair', [(ra * u[0] + w * t[0], ra * u[1] + w * t[1]) for w in (-0.6, 0.6)] +
                        [(rb * u[0] + w * t[0], rb * u[1] + w * t[1]) for w in (0.6, -0.6)], -0.2, top)
        below = z
    return r_start + ROW * rows, below


K.solid('orchestraStep', [((R_ORCH + 0.1) * math.cos(a), (R_ORCH + 0.1) * math.sin(a)) for a in (math.pi + math.pi * k / 40 for k in range(41))]
        + [((R_ORCH + 1.4) * math.cos(a), (R_ORCH + 1.4) * math.sin(a)) for a in (2 * math.pi - math.pi * k / 40 for k in range(41))], -0.2, 0.5)
slab('orchestra', M['sbOrch'], [PL.xy(R_ORCH * math.cos(a), R_ORCH * math.sin(a)) for a in (math.pi + math.pi * k / 40 for k in range(41))]
     + [PL.xy(R_ORCH, 1.0), PL.xy(-R_ORCH, 1.0)], G - 0.002, G + 0.05 * S, margin=0.006)
LOW = [math.pi + math.pi * k / 7 for k in range(1, 7)]
HIGH = [math.pi + math.pi * (2 * k + 1) / 14 for k in range(7)]
r_top, z_top = flight(R_ORCH + 1.4, 0.5, 17, LOW)
band('wall', r_top, r_top + 1.8, -0.2, z_top, from_angle, to_angle)                       # the walkway
band('wall', r_top + 1.8, r_top + 2.3, -0.2, z_top + 1.4, from_angle, to_angle)          # its back wall
for a in [math.pi + math.pi * (k + 0.5) / 7 for k in range(7)]:
    K.opening('dark', (r_top + 2.3) * math.cos(a), (r_top + 2.3) * math.sin(a), z_top, 1.3, 1.7, -math.cos(a), -math.sin(a), 'round', 0.5)
r_out, z_out = flight(r_top + 2.3, z_top + 1.4, 12, HIGH)
# the outer wall: two storeys of arches between half-columns, the top broken in places
R_WALL = r_out
band('wall', R_WALL, R_WALL + 1.6, -0.2, z_out + 0.6, from_angle, to_angle)
n_bays = 26
for k in range(n_bays):
    a = from_angle(R_WALL) + (to_angle(R_WALL) - from_angle(R_WALL)) * (k + 0.5) / n_bays
    c, s_ = math.cos(a), math.sin(a)
    x, y = (R_WALL + 1.6) * c, (R_WALL + 1.6) * s_
    K.opening('trim', x, y, -0.2, 2.9, 5.6, c, s_, 'round', 0.3)
    K.opening('dark', x, y, -0.2, 2.2, 5.2, c, s_, 'round', 0.45)
    K.opening('trim', x, y, 7.6, 2.4, 4.6, c, s_, 'round', 0.3)
    K.opening('dark', x, y, 7.8, 1.8, 4.2, c, s_, 'round', 0.45)
    b = a + (to_angle(R_WALL) - from_angle(R_WALL)) / n_bays / 2
    if k < n_bays - 1:
        cb, sb = math.cos(b), math.sin(b)
        K.relief('trim', (R_WALL + 1.6) * cb, (R_WALL + 1.6) * sb, cb, sb, -0.2, 0.5, [(-0.45, -0.2), (0.45, -0.2), (0.45, 6.6), (-0.45, 6.6)])
        K.relief('trim', (R_WALL + 1.6) * cb, (R_WALL + 1.6) * sb, cb, sb, -0.2, 0.45, [(-0.4, 7.2), (0.4, 7.2), (0.4, 13.0), (-0.4, 13.0)])
band('trim', R_WALL + 1.55, R_WALL + 2.0, 6.6, 7.2, from_angle, to_angle)
a = from_angle(R_WALL + 2.0)
while a < to_angle(R_WALL + 2.0) - 0.03:                                                  # the broken top
    step = rng.uniform(0.03, 0.09)
    if rng.random() < 0.6:
        band('wall', R_WALL, R_WALL + 1.6, z_out + 0.55, z_out + rng.uniform(1.0, 3.2), fixed(a), fixed(a + step))
    a += step + 0.004
# the end walls over the side passages
for s in (-1, 1):
    x0, x1 = sorted((s * (R_ORCH + 1.4), s * (R_WALL + 1.6)))
    K.box('wall', x0, -CUT, x1, 0.0, -0.2, 6.4)
    K.box('trim', x0, -CUT - 0.2, x1, 0.2, 6.4, 6.8)
    K.opening('dark', s * (R_ORCH + 1.4), -CUT / 2, 0.0, 2.4, 4.4, -float(s), 0.0, 'round', 0.5)

# ------------------------------------------------------------------ the stage and the pulpitum's front
SY, FY, FB, FL = 1.0, 8.0, 14.0, 31.0          # the pulpitum's front, the frons's face, the stage building's back, its half length
ZS = 1.5
K.box('stage', -FL, SY + 0.6, FL, FY, -0.2, ZS)
front = [(-FL, SY + 0.6), (-FL, SY)]
for k in range(-5, 6):
    xc = k * 5.2
    if k % 2 == 0:
        front += [(xc + 1.5 * math.cos(math.pi - math.pi * j / 8), SY + 1.5 * math.sin(math.pi - math.pi * j / 8) * 0.6) for j in range(9)]
    else:
        front += [(xc - 1.4, SY), (xc - 1.4, SY + 0.9), (xc + 1.4, SY + 0.9), (xc + 1.4, SY)]
front += [(FL, SY), (FL, SY + 0.6)]
K.solid('marble', front, -0.2, ZS)
for k in range(-5, 6):                                                                     # the reliefs in the niches
    if k % 2:
        K.relief('wall', k * 5.2, SY + 0.9, 0.0, -1.0, -0.1, 0.12, [(-1.1, 0.25), (1.1, 0.25), (1.1, 1.15), (-1.1, 1.15)])
K.box('marble', -FL, SY - 0.15, FL, SY + 0.6, ZS - 0.05, ZS + 0.12)

# ------------------------------------------------------------------ the scaenae frons: three curved recesses, three storeys of columns
EX = [(0.0, 5.0), (-15.0, 3.2), (15.0, 3.2)]                                               # the recesses: middle and radius


def frons_outline():
    pts = [(-FL, FB), (-FL, FY)]
    for cx, r in sorted(EX):
        pts += [(cx + r * math.cos(math.pi - math.pi * k / 14), FY + r * math.sin(math.pi - math.pi * k / 14)) for k in range(15)]
    return pts + [(FL, FY), (FL, FB)]


ZT = 22.4
K.solid('wall', frons_outline(), -0.2, ZT)
K.box('wall', -FL - 5.0, FY - 1.0, -FL, FB, -0.2, 15.0)
K.box('wall', FL, FY - 1.0, FL + 5.0, FB, -0.2, 15.0)
for cx, r in EX:                                                                            # the doors
    K.opening('door', cx, FY + r, ZS, 2.8 if r > 4 else 2.0, 5.6 if r > 4 else 4.4, 0.0, -1.0, 'round', 0.4)
    K.opening('dark', cx, FY + r, 11.2, 1.8, 3.2, 0.0, -1.0, 'round', 0.4)
    K.opening('dark', cx, FY + r, 17.6, 1.4, 2.6, 0.0, -1.0, 'round', 0.4)
# the storeys: (podium foot, podium top, column top, entablature top, shaft radius)
STOREYS = [(ZS, 3.1, 9.6, 10.8, 0.46), (10.8, 11.6, 16.4, 17.4, 0.38), (17.4, 18.0, 21.4, 22.4, 0.3)]
PAIRS = [7.0, 10.6, 19.6, 24.0, 28.4]


def order(x, y, z0, z1, r, k):
    lathe(f'base{x:.1f}{y:.1f}{z0:.0f}', M['sbMarble'], [(r * 1.35 * S, 0.0), (r * 1.35 * S, 0.25 * S), (r * 1.1 * S, 0.45 * S), (0.0, 0.45 * S)], PL.p(x, y, z0),
          segs=16, smooth=True)
    cylinder(f'shaft{x:.1f}{y:.1f}{z0:.0f}', M['sbShaft'] if k % 2 == 0 else M['sbShaft2'], r * S, (z1 - z0 - 1.3) * S, PL.p(x, y, z0 + 0.4), segs=16, r2=r * 0.88 * S)
    lathe(f'cap{x:.1f}{y:.1f}{z0:.0f}', M['sbMarble'], [(r * 0.9 * S, 0.0), (r * 1.15 * S, 0.45 * S), (r * 1.45 * S, 0.8 * S), (0.0, 0.8 * S)], PL.p(x, y, z1 - 0.9),
          segs=16, smooth=True)
    K.box('marble', x - r * 1.55, y - r * 1.55, x + r * 1.55, y + r * 1.55, z1 - 0.12, z1)


for si, (zp, zc, zt, ze, r) in enumerate(STOREYS):
    depth = 2.0 - 0.35 * si
    K.box('marble', -FL, FY - 0.6, FL, FY + 0.01, zt, ze)                                    # the entablature along the wall
    K.box('marble', -FL - 0.2, FY - 0.9, FL + 0.2, FY + 0.01, ze - 0.3, ze + 0.02)
    for s in (-1, 1):
        for c in PAIRS:
            xc = s * c
            K.box('marble', xc - 1.5, FY - depth, xc + 1.5, FY, zp - 0.2, zc)                   # the podium
            K.box('marble', xc - 1.6, FY - depth - 0.1, xc + 1.6, FY, zc - 0.25, zc + 0.02)
            K.box('marble', xc - 1.5, FY - depth, xc + 1.5, FY, zt, ze - 0.35)                  # the entablature breaking forward
            K.box('marble', xc - 1.75, FY - depth - 0.3, xc + 1.75, FY, ze - 0.35, ze + 0.06)
            for j, dx in enumerate((-0.85, 0.85)):
                order(xc + dx, FY - depth + 0.75, zc, zt, r, j + si)
    for cx, rr in EX:                                                                          # the columns flanking each recess
        for s in (-1, 1):
            x, y = cx + s * (rr + 0.9), FY - depth + 0.75
            if abs(x) in PAIRS:
                continue
            K.box('marble', x - 1.0, FY - depth, x + 1.0, FY, zp - 0.2, zc)
            K.box('marble', x - 1.0, FY - depth, x + 1.0, FY, zt, ze + 0.06)
            order(x, y, zc, zt, r, si)
K.cornice('marble', [(-FL, FY - 0.2), (FL, FY - 0.2), (FL, FB), (-FL, FB)], ZT + 0.5, out=0.4, h=0.6)

# ------------------------------------------------------------------ behind the stage: the portico's broken columns, palms
for k in range(12):
    x = -27.0 + 4.9 * k
    for y in (17.0,):
        h = rng.choice((1.2, 2.6, 4.2, 6.0))
        K.box('wall', x - 0.6, y - 0.6, x + 0.6, y + 0.6, -0.2, 0.5)
        cylinder(f'portico{k}', M['sbShaft2'], 0.36 * S, h * S, PL.p(x, y, 0.5), segs=14)
for k, (x, y, h) in enumerate(((-38.0, 18.0, 11.0), (-33.0, 22.0, 9.5), (36.0, 18.0, 10.5), (32.0, 23.0, 9.0), (-43.0, 8.0, 10.0), (44.0, 6.0, 10.5))):
    if PL.r(x, y) < PL.reach - 4.0:
        K.palm(x, y, h, name=f'palm{k}')

# ------------------------------------------------------------------ people on the seats, the orchestra and the stage
spots = []
for k in range(26):
    if k < 8:
        a, r = rng.uniform(math.pi + 0.3, 2 * math.pi - 0.3), rng.uniform(2.0, 8.0)
        spots.append((r * math.cos(a), r * math.sin(a), 0.05))
    elif k < 12:
        spots.append((rng.uniform(-20.0, 20.0), rng.uniform(SY + 1.5, FY - 2.6), ZS))
    else:
        j = rng.randrange(17)
        a = rng.uniform(from_angle(20.0) + 0.15, to_angle(20.0) - 0.15)
        rr = R_ORCH + 1.4 + ROW * j + 0.4
        spots.append((rr * math.cos(a), rr * math.sin(a), 0.5 + RISE * (j + 1)))
K.people(spots, PL.people_scale(), seed=190)

K.build({'wall': M['sbWall'], 'trim': M['sbTrim'], 'seat': M['sbSeat'], 'stair': M['sbStair'], 'marble': M['sbMarble'], 'stage': M['sbStage'],
         'orchestraStep': M['sbMarble'], 'dark': M['sbDark'], 'door': M['door'], 'palm': M['sbPalm']})

R = Matrix.Rotation(math.radians(-68.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('sabratha')
