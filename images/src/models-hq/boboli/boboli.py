# The Boboli Gardens in the high-quality look (hq.py, parts.py), laid out in metres: the Medici's
# amphitheatre behind the Pitti Palace in Florence. Its horseshoe of six stepped lawns edged in stone
# round a gravelled arena, the walk along its top with urns on pedestals before a clipped laurel hedge,
# holm oaks and cypresses beyond; in the arena the Egyptian obelisk of Rameses II on its pedestal and the
# great granite basin from Rome. The amphitheatre opens on the terrace of the Artichoke Fountain, its
# octagonal basin and tiered bowls, the balustrade over the courtyard; beyond rises the back of the Pitti
# Palace, Ammannati's courtyard of rusticated golden pietra forte, three storeys of arches and windows
# between banded pilasters under its cornice and low tiled roofs. Visitors on the tiers and in the arena.
# Run: blender -b --factory-startup -P boboli.py -- boboli-1024.png 1024 boboli.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1549)
PL = Plan(0.0302, origin=(0.0, 2.0))
S = PL.S

M['boGravel'] = material('boGravel', '#cdbf9f', 0.95, vary='#c2b393', vary_scale=40, bump=0.3, bump_scale=320)
M['boLawn'] = material('boLawn', '#6f9a45', 0.9, vary='#7ba650', vary_scale=18, bump=0.3, bump_scale=300)
M['boBosco'] = material('boBosco', '#5a7a3c', 0.95, vary='#4f6e35', vary_scale=14, bump=0.4, bump_scale=260)
M['boPave'] = ashlar('boPave', '#cdbfa5', '#bcae93', '#c6b89d', 1.2, 0.8, S)
M['boEdge'] = material('boEdge', '#cfc6b0', 0.75, vary='#c4baa2', vary_scale=30, bump=0.15, bump_scale=200)
M['boRustic'] = banded(ashlar('boRustic', '#b99b6c', '#a2855a', '#c1a477', 1.9, 0.85, S), 'Z', 2 * math.pi / (20.0 * 0.85 * S), strength=0.25)
M['boTrim'] = material('boTrim', '#c8ab7d', 0.7, vary='#bfa274', vary_scale=20, bump=0.1, bump_scale=160)
M['boBandCol'] = banded(material('boBandCol', '#c3a575', 0.75, vary='#b6996a', vary_scale=20), 'Z', 2 * math.pi / (20.0 * 0.6 * S), strength=0.6)
M['boRoof'] = banded(material('boRoof', '#a86c4e', 0.6, vary='#9c6347', vary_scale=14), 'Z', 2 * math.pi / (20.0 * 0.3 * S), strength=0.5)
M['boGlass'] = material('boGlass', '#2c3236', 0.1, coat=0.6)
M['boDark'] = material('boDark', '#2a2825', 0.9)
M['boGranite'] = material('boGranite', '#9c8a84', 0.55, vary='#a8968e', vary_scale=200, bump=0.15, bump_scale=600)
M['boBasin'] = material('boBasin', '#8e8c88', 0.5, vary='#9a9893', vary_scale=200, bump=0.15, bump_scale=600)
M['boMarble'] = material('boMarble', '#ddd6c8', 0.45, vary='#d2cabb', vary_scale=40)
M['boBronze'] = material('boBronze', '#4f5c4a', 0.4, metallic=0.8)
M['boWater'] = material('boWater', '#5d8e98', 0.05, vary='#6a9aa3', vary_scale=4, coat=0.8)
M['boHedge'] = material('boHedge', '#3e5d2e', 0.9, vary='#486a35', vary_scale=40, bump=0.6, bump_scale=500)
M['boOak'] = material('boOak', '#3f5a30', 0.9, vary='#4a6638', vary_scale=14)
M['boCypress'] = material('boCypress', '#304a2b', 0.9, vary='#3a5533', vary_scale=14)


# ------------------------------------------------------------------ the plan: the horseshoe, the terrace, the palace round its courtyard
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


AW, YC, YO = 17.0, -10.0, 5.0                     # the arena's half-width, the centre of its curve, its open end
NT, TD, RH = 6, 2.0, 0.7                          # the tiers: how many, their depth and rise
QT = NT * TD
ZT = NT * RH + 0.06                               # the ground round the top of the tiers
WALK, HEDGE = 2.4, 0.8
CX1, CY0, CY1 = 18.0, 16.0, 33.0                  # the courtyard
WX1, WY1 = 26.0, 40.0                             # the palace's wings and back
ZQ = -2.4                                         # the courtyard's floor below the terrace
EH = 15.0                                         # the palace's eaves


def uoff(X, Y):
    """How far outside the arena's horseshoe a point lies."""
    if Y > YC:
        return abs(X) - AW
    return math.hypot(X, Y - YC) - AW


def U(off, n=36):
    """The horseshoe's line `off` metres outside the arena, from its left arm's end round to its right arm's."""
    r = AW + off
    pts = [(-r, YO)]
    pts += [(r * math.cos(math.pi + math.pi * k / n), YC + r * math.sin(math.pi + math.pi * k / n)) for k in range(n + 1)]
    return pts + [(r, YO)]


def band_u(role, a, b, z0, z1):
    K.solid(role, U(a) + U(b)[::-1], z0, z1)


def H(X, Y):
    if abs(X) < CX1 and CY0 < Y < CY1:
        return ZQ
    q = uoff(X, Y)
    if Y <= YO:
        if q < 0.0:
            return 0.0
        if q < QT:
            return 0.2
        return ZT + 0.12 * smooth((q - QT - WALK - HEDGE) / 2.0) - (ZT - 1.2) * smooth((q - QT - WALK - HEDGE - 1.5) / 7.0)
    if q > QT:
        return ZT * (1.0 - smooth((Y - YO) / 5.0)) * smooth((q - QT) / 0.6)
    return 0.0


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    q = uoff(X, Y)
    if abs(X) < CX1 and CY0 - 0.5 < Y < CY1:
        return 2
    if Y > YO and abs(X) < WX1 and Y < CY0:
        return 2
    if Y <= YO and (q < 0.0 or QT - 0.2 < q < QT + WALK):
        return 0
    if q > QT + WALK + HEDGE or Y > YO:
        return 3
    return 1


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['boGravel'], M['boLawn'], M['boPave'], M['boBosco']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the amphitheatre: six stepped lawns edged in stone, the walk, urns, the hedge
for k in range(NT):
    a, b = k * TD, (k + 1) * TD
    band_u('edge', a, a + 0.35, -0.3, (k + 1) * RH + 0.04)
    band_u('lawn', a + 0.35, b, -0.3, (k + 1) * RH)
band_u('hedge', QT + WALK, QT + WALK + HEDGE, ZT - 0.3, ZT + 1.7)
pts = U(QT + 0.6, 90)
for j in range(4, len(pts) - 2, 7):               # urns on their pedestals along the walk
    x, y = pts[j]
    K.box('edge', x - 0.4, y - 0.4, x + 0.4, y + 0.4, ZT - 0.2, ZT + 1.1)
    K.box('edge', x - 0.5, y - 0.5, x + 0.5, y + 0.5, ZT + 1.1, ZT + 1.25)
    lathe(f'boUrn{j}', M['boMarble'], [(0.18 * S, 0.0), (0.12 * S, 0.12 * S), (0.3 * S, 0.3 * S), (0.4 * S, 0.55 * S), (0.33 * S, 0.8 * S), (0.4 * S, 0.88 * S),
                                        (0.0, 0.9 * S)], PL.p(x, y, ZT + 1.25), segs=20, smooth=True)

# the obelisk of Rameses II on its pedestal, the granite basin from the Baths of Caracalla
OX, OY = 0.0, YC
for half, z0, z1 in ((1.9, -0.2, 0.5), (1.6, 0.5, 0.8), (1.25, 0.8, 2.6), (1.45, 2.6, 2.9)):
    K.box('marble', OX - half, OY - half, OX + half, OY + half, z0, z1)
bm = K.bm('granite')
z0, z1 = 2.9, 11.9
add_prism(bm, [bm.verts.new(PL.p(OX + sx * 0.75, OY + sy * 0.75, z0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
          [bm.verts.new(PL.p(OX + sx * 0.5, OY + sy * 0.5, z1)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
K.polygon_roof('granite', [(OX - 0.5, OY - 0.5), (OX + 0.5, OY - 0.5), (OX + 0.5, OY + 0.5), (OX - 0.5, OY + 0.5)], (OX, OY, z1 + 0.9), z1)
BX, BY = 0.0, -1.5
K.box('marble', BX - 2.2, BY - 1.4, BX + 2.2, BY + 1.4, -0.2, 0.45)
lathe('boVasca', M['boBasin'], [(0.0, 0.0), (1.3 * S, 0.0), (1.0 * S, 0.45 * S), (2.4 * S, 0.8 * S), (3.1 * S, 1.45 * S), (3.25 * S, 1.75 * S), (3.0 * S, 1.8 * S),
                                 (2.7 * S, 1.2 * S), (0.0, 1.05 * S)], PL.p(BX, BY, 0.45), segs=48, smooth=True, sy=0.6)

# ------------------------------------------------------------------ the terrace: the Artichoke Fountain, the balustrade over the courtyard
FX, FY = 0.0, 10.5
OCT = [(FX + 3.6 * math.cos(math.pi / 8 + math.pi / 4 * k), FY + 3.6 * math.sin(math.pi / 8 + math.pi / 4 * k)) for k in range(8)]
K.band('marble', OCT, -0.1, 0.7, 0.35)
K.solid('water', [(FX + 3.62 * math.cos(math.pi / 8 + math.pi / 4 * k), FY + 3.62 * math.sin(math.pi / 8 + math.pi / 4 * k)) for k in range(8)], -0.1, 0.5)
lathe('boFount', M['boMarble'], [(0.9 * S, 0.0), (0.5 * S, 0.4 * S), (0.4 * S, 1.6 * S), (1.6 * S, 1.9 * S), (1.7 * S, 2.1 * S), (0.35 * S, 2.2 * S), (0.3 * S, 3.2 * S),
                                  (0.9 * S, 3.4 * S), (0.95 * S, 3.55 * S), (0.2 * S, 3.6 * S), (0.0, 3.6 * S)], PL.p(FX, FY, 0.4), segs=32, smooth=True)
lathe('boArtichoke', M['boBronze'], [(0.0, 0.0), (0.35 * S, 0.1 * S), (0.45 * S, 0.4 * S), (0.3 * S, 0.8 * S), (0.08 * S, 1.0 * S), (0.0, 1.05 * S)], PL.p(FX, FY, 4.0), segs=16, smooth=True)
K.box('rustic', -CX1, CY0 - 0.6, CX1, CY0, ZQ - 0.2, 0.0)
K.box('trim', -CX1, CY0 - 0.7, CX1, CY0 + 0.1, 0.0, 0.25)
K.box('trim', -CX1, CY0 - 0.65, CX1, CY0 + 0.05, 1.0, 1.2)
n = int(2 * CX1 / 0.45)
for j in range(n + 1):
    x = -CX1 + 2 * CX1 * j / n
    K.box('trim', x - 0.09, CY0 - 0.39, x + 0.09, CY0 - 0.21, 0.25, 1.0)

# ------------------------------------------------------------------ the Pitti Palace round Ammannati's courtyard
PAL = [(-WX1, CY0), (-CX1, CY0), (-CX1, CY1), (CX1, CY1), (CX1, CY0), (WX1, CY0), (WX1, WY1), (-WX1, WY1)]
K.solid('rustic', PAL, ZQ - 0.2, EH)
for z in (3.4, 9.2):
    K.string_course('trim', PAL, z, 0.3, 0.45)
K.cornice('trim', PAL, EH + 0.6, 0.9, 1.2)
K.band('trim', PAL, ZQ - 0.2, ZQ + 0.5, 0.15)
STOREYS = ((ZQ, 3.4), (3.4, 9.2), (9.2, EH))


def facade(ax, ay, bx, by, bays, z_from, arcade):
    """A front of the palace from (ax, ay) to (bx, by), its outside to the right: banded pilasters between
    the bays, and in each storey an arch (the courtyard's arcade) or a window under its hood."""
    L = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / L, -(bx - ax) / L
    for z0, z1 in STOREYS:
        top = z1 - (0.45 if z1 < EH else 0.0)
        lo = max(z0, z_from)
        if top - lo < 1.5:
            continue
        K.pilasters(ax, ay, bx, by, bays, lo + 0.1, top - 0.25, w=1.0, out=0.35, role='bandcol', capitals=True)
        for j in range(bays):
            t = (j + 0.5) / bays
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            if arcade and z0 == ZQ:
                K.opening('trim', x, y, z0, 3.4, 4.6, nx, ny, 'round', 0.28)
                K.opening('dark', x, y, z0, 2.8, 4.3, nx, ny, 'round', 0.34)
            elif z0 == ZQ:
                if z1 - z_from > 2.4:
                    K.window(x, y, max(z_from, z0) + 0.6, 1.3, 1.8, nx, ny, 'rect', frame='trim', glass='glass', sill=True, hood='cornice', bars=False, depth=0.28)
            elif z0 == 3.4:
                K.window(x, y, z0 + 1.2, 1.5, 3.0, nx, ny, 'round', frame='trim', glass='glass', sill=True, hood='pediment', bars=False, depth=0.28)
            else:
                K.window(x, y, z0 + 1.2, 1.4, 2.6, nx, ny, 'rect', frame='trim', glass='glass', sill=True, hood='cornice', bars=False, depth=0.28)


facade(-CX1, CY1, CX1, CY1, 7, ZQ, True)          # the courtyard's back, its arcade below the terrace's level
facade(CX1, CY0, CX1, CY1, 3, ZQ, True)           # its east side, facing in
facade(-CX1, CY1, -CX1, CY0, 3, ZQ, True)         # its west side
facade(-WX1, CY0, -CX1, CY0, 2, 0.0, False)       # the wings' ends over the terrace
facade(CX1, CY0, WX1, CY0, 2, 0.0, False)
facade(-WX1, WY1, -WX1, CY0, 5, 0.0, False)       # the west wing's garden side
facade(WX1, CY0, WX1, WY1, 5, 0.0, False)
K.hip('roof', -WX1, CY0, -CX1, WY1, EH + 0.55, 2.6, over=0.9)
K.hip('roof', CX1, CY0, WX1, WY1, EH + 0.55, 2.6, over=0.9)
K.prism_x('roof', -CX1, CX1, [(CY1 - 0.9, EH + 0.55), (WY1 + 0.9, EH + 0.55), (WY1 + 0.9, EH + 0.7), ((CY1 + WY1) / 2, EH + 0.55 + 2.6), (CY1 - 0.9, EH + 0.7)])
for x in (-22.0, 22.0, -9.0, 9.0):                # chimneys
    y = 28.0 if abs(x) > 20 else (CY1 + WY1) / 2 + 1.5
    K.chimney(x, y, EH + 1.5, 2.2, 0.8, 'rustic', 'trim')

# ------------------------------------------------------------------ holm oaks and cypresses beyond the hedge, visitors
for k in range(140):                              # the bosco of clipped holm oaks round the amphitheatre
    a = rng.uniform(math.pi * 0.95, math.pi * 2.05)
    off = QT + WALK + HEDGE + rng.uniform(1.3, 12.0)
    x, y = (AW + off) * math.cos(a), YC + (AW + off) * math.sin(a)
    if y > YO - 6.0 or PL.r(x, y) > PL.reach - 2.0:
        continue
    zg = H(x, y)
    hh = rng.uniform(1.4, 2.4)
    K.blob('oak', x, y, zg + hh, rng.uniform(1.3, 1.8), 0.85)
    K.blob('oak', x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.6, 0.6), zg + hh + 0.8, rng.uniform(0.9, 1.3), 0.85)
for x, y in ((-36.5, -6.0), (-37.0, 0.5), (36.5, -6.0), (37.0, 0.5), (-31.0, 8.0), (31.0, 8.0)):   # cypresses
    zg = H(x, y)
    for j, (r, h) in enumerate(((1.0, 1.6), (1.05, 3.6), (0.95, 5.6), (0.75, 7.4), (0.5, 8.9), (0.25, 9.9))):
        K.blob('cypress', x, y, zg + h, r, 1.9)
spots = [(-4.0, -16.0, 0.0), (3.5, -4.0, 0.0), (6.0, -14.0, 0.0), (-9.0, -6.0, 0.0), (-2.0, 8.0, 0.0), (4.5, 13.0, 0.0), (-6.0, 14.0, 0.0), (9.0, -2.0, 0.0),
         (-11.0, -18.0, 0.0)]
for a, q in ((200.0, 3.2), (232.0, 1.2), (300.0, 5.2), (320.0, 7.2), (250.0, 9.2), (215.0, 5.2), (345.0, 3.2)):
    r = AW + q
    x, y = r * math.cos(math.radians(a)), YC + r * math.sin(math.radians(a))
    spots.append((x, y, (int(q / TD) + 1) * RH))
K.people(spots, PL.people_scale(1.0), seed=1549)

K.build({'edge': M['boEdge'], 'lawn': M['boLawn'], 'hedge': M['boHedge'], 'marble': M['boMarble'], 'granite': M['boGranite'], 'water': M['boWater'],
         'rustic': M['boRustic'], 'trim': M['boTrim'], 'bandcol': M['boBandCol'], 'roof': M['boRoof'], 'glass': M['boGlass'], 'dark': M['boDark'],
         'oak': M['boOak'], 'cypress': M['boCypress']})
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the amphitheatre's axis turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('boboli')
