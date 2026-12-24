# Struve Geodetic Arc: the old Tartu Observatory on Toome Hill, built to the HQ standard (hq.py,
# parts.py, scenery.py), laid out in metres in a frame turned square to the camera (a across, +b away).
# The pale yellow classical building of two storeys with white pilasters and cornices, its centre
# standing forward under a pediment, its low hipped roof, and on the roof the round tower with the
# turning hemispherical dome and its shutter slit; the stone pillar marking the Arc's first point in
# front; lawns and gravel walks, the park's old trees round it, people walking.
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood, grass_drifts

setup()
rng = random.Random(2511)
PL = Plan(1.494 / 30.0)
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
M['toWall'] = cavity(material('toWall', '#ead9a2', 0.86, vary='#e1cf96', vary_scale=1.0 / (3.0 * S)), 0.03, 0.6)
M['toTrim'] = material('toTrim', '#f7f3e8', 0.8)
M['toRoof'] = material('toRoof', '#7e5a4a', 0.75, vary='#735244', vary_scale=1.0 / (1.0 * S), bump=0.2, bump_scale=1.0 / (0.3 * S))
M['toDome'] = material('toDome', '#b9bec2', 0.35, vary='#aeb3b8', vary_scale=1.0 / (0.8 * S), metallic=0.6)
M['toGlass'] = material('toGlass', '#3c464d', 0.35)
M['toDoor'] = boarded(material('toDoor', '#5c3f2a', 0.75), 0.3 * S, strength=0.3, gap=0.3)
M['toDark'] = material('toDark', '#2c2a28', 0.95)
M['toGravel'] = material('toGravel', '#d6c9ad', 0.95, vary='#cbbd9f', vary_scale=1.0 / (2.0 * S), bump=0.25, bump_scale=1.0 / (0.05 * S))
M['toStone'] = material('toStone', '#a9a298', 0.85, vary='#9d968b', vary_scale=1.0 / (0.5 * S))

# ------------------------------------------------------------------ the walks: up to the front, round the building, the paths across the park
FRONT, BACK, HA = -4.0, 6.0, 13.0                                     # the main block: front wall, back wall, half-length
slab('forecourt', M['toGravel'], [PL.xy(*p) for p in rect(-HA - 3.0, HA + 3.0, FRONT - 7.0, BACK + 2.5)], G - 0.003, G + 0.03 * S, margin=0.02, ground=False)
slab('walk', M['toGravel'], [PL.xy(*p) for p in rect(-1.8, 1.8, -32.0, FRONT - 7.0)], G - 0.004, G + 0.026 * S, margin=0.02, ground=False)
for k, (a0, a1) in enumerate(((-30.0, -1.8), (1.8, 30.0))):
    slab(f'path{k}', M['toGravel'], [PL.xy(*p) for p in rect(a0, a1, -17.0, -14.4)], G - 0.005, G + 0.024 * S, margin=0.02, ground=False)

# ------------------------------------------------------------------ the building: the main block, its centre forward under a pediment
EAVE = 8.6
K.solid('wall', rect(-HA, HA, FRONT, BACK), -0.2, EAVE)
K.solid('wall', rect(-4.6, 4.6, FRONT - 1.4, BACK), -0.2, EAVE)               # the centre, standing forward
for outline in (rect(-HA, HA, FRONT, BACK), rect(-4.6, 4.6, FRONT - 1.4, FRONT + 0.2)):
    K.plinth('trim', outline, h=0.9, out=0.2)
K.string_course('trim', rect(-HA, HA, FRONT, BACK), 4.3, out=0.18, h=0.35)
K.cornice('trim', rect(-HA, HA, FRONT, BACK), EAVE - 0.5, out=0.6, h=0.7)
K.cornice('trim', rect(-4.6, 4.6, FRONT - 1.4, FRONT + 0.2), EAVE - 0.5, out=0.6, h=0.7)
# the pediment over the centre
x, y = P2(0.0, FRONT - 1.4)
nfx, nfy = N2(0.0, -1.0)
K.relief('trim', x, y, nfx, nfy, -0.2, 0.55, [(-5.2, EAVE + 0.15), (5.2, EAVE + 0.15), (0.0, EAVE + 2.6)])
K.relief('wall', x, y, nfx, nfy, -0.2, 0.35, [(-4.3, EAVE + 0.45), (4.3, EAVE + 0.45), (0.0, EAVE + 2.15)])
# pilasters: the centre's four, the corners'
xa, ya = P2(-4.6, FRONT - 1.4)
xb, yb = P2(4.6, FRONT - 1.4)
K.pilasters(xa, ya, xb, yb, 3, 0.9, EAVE - 0.5, w=0.8, out=0.25)
for sa in (-1.0, 1.0):
    if sa < 0:
        xa, ya, xb, yb = *P2(-HA, FRONT), *P2(-4.6, FRONT)
    else:
        xa, ya, xb, yb = *P2(4.6, FRONT), *P2(HA, FRONT)
    K.pilasters(xa, ya, xb, yb, 1, 0.9, EAVE - 0.5, w=0.7, out=0.2, capitals=False)
# windows: two storeys along the front, the door in the centre
for row_z, h in ((1.4, 2.0), (5.3, 2.0)):
    for a in (-11.2, -9.0, -6.8, 6.8, 9.0, 11.2):
        K.window(*P2(a, FRONT), row_z, 1.1, h, nfx, nfy, shape='rect', frame='trim', glass='glass', sill=True, bars=True)
    for a in (-2.6, 2.6):
        K.window(*P2(a, FRONT - 1.4), row_z, 1.1, h, nfx, nfy, shape='rect', frame='trim', glass='glass', sill=True, bars=True)
K.window(*P2(0.0, FRONT - 1.4), 5.3, 1.3, 2.2, nfx, nfy, shape='round', frame='trim', glass='glass', sill=True, bars=True)
K.window(*P2(0.0, FRONT - 1.4), 0.3, 1.6, 3.0, nfx, nfy, shape='round', frame='trim', glass='door', sill=False, bars=False)
for k in range(3):                                                    # its steps
    K.solid('stone', rect(-1.9 - 0.4 * (2 - k), 1.9 + 0.4 * (2 - k), FRONT - 1.6 - 0.5 * (3 - k), FRONT - 1.4), -0.1 + 0.01 * k, 0.18 * (k + 1))
# the ends: windows round the corners
for sa in (-1.0, 1.0):
    nx, ny = N2(sa, 0.0)
    for b in (-1.6, 1.0, 3.6):
        for row_z in (1.4, 5.3):
            K.window(*P2(sa * HA, b), row_z, 1.1, 2.0, nx, ny, shape='rect', frame='trim', glass='glass', sill=True, bars=True)

# the low hipped roof
RB0, RB1 = FRONT - 0.7, BACK + 0.7
ZE, ZR = EAVE + 0.15, EAVE + 2.6
K.polygon_roof('roof', [P2(-HA - 0.7, RB0), P2(HA + 0.7, RB0), P2(HA + 0.7, RB1), P2(-HA - 0.7, RB1)], (*P2(0.0, (FRONT + BACK) / 2), ZR + 1.6), ZE)

# the round tower with its turning dome, rising from the roof's middle
TX, TY = P2(0.0, (FRONT + BACK) / 2)
cylinder('towerDrum', M['toWall'], 3.6 * S, 5.4 * S, PL.p(TX, TY, EAVE + 1.0), segs=48)
lathe('towerCornice', M['toTrim'], [(3.6 * S, 0.0), (4.05 * S, 0.25 * S), (4.05 * S, 0.6 * S), (0.0, 0.6 * S)], PL.p(TX, TY, EAVE + 6.3), segs=48)
lathe('towerBase', M['toTrim'], [(3.85 * S, 0.0), (3.85 * S, 0.5 * S), (0.0, 0.5 * S)], PL.p(TX, TY, EAVE + 1.0), segs=48)
for k in range(8):
    t = 2 * math.pi * (k + 0.5) / 8
    c, s_ = math.cos(t), math.sin(t)
    x, y = TX + 3.6 * (c * CT - s_ * SN), TY + 3.6 * (c * SN + s_ * CT)
    nx, ny = N2(c, s_)
    K.window(x, y, EAVE + 2.4, 0.9, 2.2, nx, ny, shape='round', frame='trim', glass='glass', sill=False, bars=False)
prof = [(3.75 * math.cos(t * math.pi / 2), 3.75 * math.sin(t * math.pi / 2)) for t in [k / 16 for k in range(17)]]
lathe('dome', M['toDome'], [(max(r, 0.0) * S, z * S) for r, z in prof], PL.p(TX, TY, EAVE + 6.9), segs=64, smooth=True)
# the shutter slit across the dome, facing a little east of the camera
for k in range(12):
    t0 = (k / 12) * math.pi / 2 * 0.92
    r, z = 3.78 * math.cos(t0), 3.78 * math.sin(t0)
    x, y = P2(0.0 + r * math.sin(math.radians(25.0)), (FRONT + BACK) / 2 - r * math.cos(math.radians(25.0)))
    nx, ny = N2(math.sin(math.radians(25.0)), -math.cos(math.radians(25.0)))
    K.relief('dark', x, y, nx, ny, -0.1, 0.06, [(-0.45, EAVE + 6.9 + z - 0.17), (0.45, EAVE + 6.9 + z - 0.17), (0.45, EAVE + 6.9 + z + 0.17), (-0.45, EAVE + 6.9 + z + 0.17)])

# ------------------------------------------------------------------ the Arc's marker: a granite pillar on its little paved ring
MA, MB = 6.5, -12.0
x, y = P2(MA, MB)
annulus('markerRing', M['toStone'], 2.4 * S, 0.0, G - 0.002, G + 0.12 * S, segs=32, center=(x * S, y * S))
K.box('stone', x - 0.52, y - 0.52, x + 0.52, y + 0.52, 0.1, 1.95)
K.blob('stone', x, y, 2.02, 0.48, squat=0.6)

# ------------------------------------------------------------------ the park: old trees round about, grass, people
def clear_of_house(x, y, r):
    a, b = plan(x / S, y / S)
    g = r / S + 1.2
    if -HA - 3.0 - g < a < HA + 3.0 + g and FRONT - 7.0 - g < b < BACK + 2.5 + g:
        return True
    if abs(a) < 1.8 + g and b < FRONT - 6.0:
        return True
    if -17.0 - g < b < -14.4 + g:
        return True
    return math.hypot(a - MA, b - MB) < 2.6 + g


def park(x, y):
    a, b = plan(x / S, y / S)
    if b < -21.0 and abs(a) < 9.0:
        return -1.0
    return 1.0


wood(None, park, kind='broadleaf', size=0.13, density=1.0, cap=60, seed=2512, gaps=0.35, avoid=clear_of_house,
     colours=('#3f7a35', '#4b8a3c', '#376d30'))
grass_drifts(None, park, size=0.03, density=0.6, cap=140, seed=2513, colours=('#6f9a43', '#7ea64c', '#638c3c'), avoid=clear_of_house)

SPOTS = []
for a, b in ((0.0, -24.0), (0.6, -16.0), (-1.0, -12.5), (5.2, -11.0), (-8.0, -10.2), (9.5, -9.5), (-18.0, -15.5), (18.0, -15.8), (-0.8, -6.8)):
    SPOTS.append((*P2(a + rng.uniform(-0.4, 0.4), b + rng.uniform(-0.4, 0.4)), 0.03))
K.people(SPOTS, PL.people_scale(1.5), seed=2514)

K.build({'wall': M['toWall'], 'trim': M['toTrim'], 'roof': M['toRoof'], 'glass': M['toGlass'], 'door': M['toDoor'], 'dark': M['toDark'],
         'stone': M['toStone']})
render('struve-geodetic-arc-tartu-observatory')
