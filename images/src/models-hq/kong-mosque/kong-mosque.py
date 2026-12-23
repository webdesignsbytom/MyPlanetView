# The Great Mosque of Kong (the Sudanese-style mosques of northern Côte d'Ivoire) in the high-quality look
# (hq.py, parts.py), laid out in metres about the prayer hall's middle (a along it, b across, turned so
# its qibla wall faces the camera). The earthen prayer hall under its flat roof, its walls leaning in as
# they rise, ribbed with buttresses that run up past the parapet into rounded pinnacles capped with white
# pots, and bristling with rows of toron, the palm-wood beams left in the walls for replastering; the
# tapering mihrab tower standing out from the qibla wall, and the taller minaret at the far corner, each
# ribbed, bristling and crowned with pinnacles; the entrance porch at the west end with its stepped door
# frame, small doors along the walls, roof spouts. Behind it the courtyard in its low wall. Round it the
# trodden sandy square, shade trees in groups, grass in drifts at the edges, and people about.
# Run: blender -b --factory-startup -P kong-mosque.py -- kong-mosque-1024.png 1024 kong-mosque.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood, grass_drifts

setup(top='sand')
rng = random.Random(1741)
PL = Plan(1.494 / 24.5)
S = PL.S
K = Kit(PL)

TH = math.radians(-32.0)
CT, SN = math.cos(TH), math.sin(TH)


def P2(a, b):
    return (a * CT - b * SN, a * SN + b * CT)


def N2(na, nb):
    return (na * CT - nb * SN, na * SN + nb * CT)


def rect(a0, a1, b0, b1):
    return [P2(a0, b0), P2(a1, b0), P2(a1, b1), P2(a0, b1)]


# ------------------------------------------------------------------ materials
M['kgMud'] = cavity(material('kgMud', '#b7845a', 0.92, vary='#a67450', vary_scale=1.0 / (2.5 * S), bump=0.45, bump_scale=1.0 / (0.1 * S)), 0.05, 0.5)
M['kgMud2'] = cavity(material('kgMud2', '#c4946a', 0.92, vary='#b5855c', vary_scale=1.0 / (2.0 * S), bump=0.45, bump_scale=1.0 / (0.1 * S)), 0.05, 0.5)
M['kgToron'] = material('kgToron', '#5e4630', 0.85, vary='#4f3a28', vary_scale=1.0 / (0.3 * S))
M['kgEgg'] = material('kgEgg', '#f2ede2', 0.5)
M['kgDoor'] = boarded(material('kgDoor', '#4a3424', 0.8), 0.22 * S, strength=0.3, gap=0.35)
M['kgDark'] = material('kgDark', '#2b2119', 0.95)
M['kgYard'] = material('kgYard', '#d8bf92', 0.95, vary='#ccb184', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.05 * S))
M['kgMat'] = material('kgMat', '#c9a66b', 0.9)

HA, HB = 14.0, 9.0                                                    # the prayer hall's half-length and half-width
WALL = 7.4


def taper(role, a0, a1, b0, b1, z0, z1, lean):
    """A block whose walls lean in by `lean` metres from foot to top (the batter of earthen walls)."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(*p, z0)) for p in rect(a0, a1, b0, b1)],
              [bm.verts.new(PL.p(*p, z1)) for p in rect(a0 + lean, a1 - lean, b0 + lean, b1 - lean)])


def pinnacle(x, y, z0, h, w, role='mud2'):
    """An earthen pinnacle: a rounded, tapering post with a white pot on its tip."""
    lathe(f'pin{len(PINS)}', M['kgMud2'], [(w * 0.5 * S, 0.0), (w * 0.46 * S, h * 0.55 * S), (w * 0.36 * S, h * 0.82 * S), (w * 0.22 * S, h * 0.95 * S),
                                          (0.0, h * S)], PL.p(x, y, z0), segs=10, smooth=True)
    PINS.append((x, y, z0 + h + 0.12, max(0.16, w * 0.2)))


PINS = []


def toron(x, y, nx, ny, z, out=0.95):
    K.relief('toron', x, y, nx, ny, -0.3, out, [(-0.1, z), (0.1, z), (0.1, z + 0.2), (-0.1, z + 0.2)])


def wall_run(a0, b0, a1, b1, nb_sign, z_top, rows, every=2.6, pin_h=2.0, skip=lambda a, b: False):
    """Buttresses, pinnacles and toron along a wall from (a0, b0) to (a1, b1), facing out by (na, nb)."""
    L = math.hypot(a1 - a0, b1 - b0)
    ta, tb = (a1 - a0) / L, (b1 - b0) / L
    na, nb = tb * nb_sign, -ta * nb_sign
    nx, ny = N2(na, nb)
    n = max(1, int(L / every))
    for k in range(n + 1):
        a, b = a0 + ta * L * k / n, b0 + tb * L * k / n
        if skip(a, b):
            continue
        x, y = P2(a, b)
        K.side_prism('mud2', x, y, nx, ny, 0.95, [(-0.3, -0.2), (0.75, -0.2), (0.55, z_top * 0.6), (0.3, z_top), (-0.3, z_top)])
        px, py = P2(a + na * 0.15, b + nb * 0.15)
        pinnacle(px, py, z_top - 0.1, pin_h, 0.95)
    for k in range(n):
        for j in range(3):
            t = (k + (j + 0.5) / 3) / n
            a, b = a0 + ta * L * t, b0 + tb * L * t
            if skip(a, b):
                continue
            x, y = P2(a, b)
            for z in rows:
                toron(x, y, nx, ny, z)


# ------------------------------------------------------------------ the prayer hall
taper('mud', -HA, HA, -HB, HB, -0.2, WALL, 0.35)
K.band('mud2', [P2(*q) for q in ((-HA - 0.05, -HB - 0.05), (HA + 0.05, -HB - 0.05), (HA + 0.05, HB + 0.05), (-HA - 0.05, HB + 0.05))], -0.2, 0.7, 0.35)
K.band('mud2', rect(-HA + 0.35, HA - 0.35, -HB + 0.35, HB - 0.35), WALL - 0.05, WALL + 0.9, -0.6)   # the parapet round the flat roof
for k in range(12):                                                   # pots over the roof's vents
    a, b = -11.0 + 4.4 * (k % 6), -3.5 + 7.0 * (k // 6) + (0.8 if k % 2 else -0.8)
    lathe(f'vent{k}', M['kgEgg'], [(0.32 * S, 0.0), (0.38 * S, 0.3 * S), (0.2 * S, 0.55 * S), (0.0, 0.58 * S)], PL.p(*P2(a, b), WALL), segs=10, smooth=True)
ROWS = (2.0, 3.9, 5.8)
wall_run(-HA + 0.3, -HB, HA - 0.3, -HB, 1.0, WALL + 0.9, ROWS, skip=lambda a, b: abs(a) < 4.3)   # the qibla wall, facing the camera
wall_run(-HA, HB - 0.3, -HA, -HB + 0.3, 1.0, WALL + 0.9, ROWS)           # the west end
wall_run(HA, -HB + 0.3, HA, HB - 0.3, 1.0, WALL + 0.9, ROWS)
wall_run(HA - 0.3, HB, -HA + 0.3, HB, 1.0, WALL + 0.9, ROWS)
for ca, cb in ((-HA, -HB), (HA, -HB), (HA, HB), (-HA, HB)):              # the round-shouldered corner piers
    taper('mud2', ca - 1.1, ca + 1.1, cb - 1.1, cb + 1.1, -0.2, WALL + 1.6, 0.3)
    pinnacle(*P2(ca, cb), WALL + 1.5, 2.6, 1.3)
# little doors along the qibla wall's ends and the sides, in their frames, and roof spouts
for a in (-10.4, 10.4):
    x, y = P2(a, -HB)
    nx, ny = N2(0.0, -1.0)
    K.opening('mud2', x, y, 0.0, 1.6, 2.7, nx, ny, 'round', 0.5)
    K.opening('door', x, y, 0.0, 1.1, 2.3, nx, ny, 'round', 0.62)
for a in (-7.7, -5.0, 5.0, 7.7, 11.6, -11.6):
    x, y = P2(a, -HB)
    nx, ny = N2(0.0, -1.0)
    K.relief('toron', x, y, nx, ny, -0.3, 1.1, [(-0.12, WALL - 0.3), (0.12, WALL - 0.3), (0.12, WALL - 0.05), (-0.12, WALL - 0.05)])

# ------------------------------------------------------------------ the mihrab tower standing out from the qibla wall
MB0, MB1 = -HB - 4.6, -HB + 0.4
MH = 16.0
taper('mud', -3.6, 3.6, MB0, MB1, -0.2, MH, 1.6)
K.band('mud2', rect(-3.7, 3.7, MB0 - 0.1, MB1), -0.2, 0.8, 0.3)
nx, ny = N2(0.0, -1.0)
for a in (-1.5, 0.0, 1.5):                                            # its ribs running up the face
    K.side_prism('mud2', *P2(a, MB0), nx, ny, 0.7, [(-0.3, -0.2), (0.55, -0.2), (0.55 - 1.6, MH - 0.4), (-0.3 - 1.6, MH - 0.4)])
for z in (2.0, 3.8, 5.6, 7.4, 9.2, 11.0, 12.8, 14.6):                # its toron, row on row
    f = z / MH
    half = 3.6 - 1.6 * f
    for k in range(int(2 * half / 0.9)):
        a = -half + 0.45 + 0.9 * k
        toron(*P2(a, MB0 + 1.6 * f), nx, ny, z)
    for sa in (-1.0, 1.0):
        sx, sy = N2(sa, 0.0)
        for bb in (MB0 + 1.6 * f + 0.7, 0.5 * (MB0 + MB1)):
            toron(*P2(sa * half, bb), sx, sy, z)
for ca, cb in ((-2.0, MB0 + 1.6), (2.0, MB0 + 1.6), (-2.0, MB1 - 1.6), (2.0, MB1 - 1.6)):
    pinnacle(*P2(ca, cb), MH - 0.1, 2.2, 0.9)
pinnacle(*P2(0.0, 0.5 * (MB0 + MB1)), MH - 0.1, 3.4, 1.4)
K.opening('dark', *P2(0.0, MB0 + 0.3), 7.5, 0.5, 1.1, nx, ny, 'rect', 0.4)

# ------------------------------------------------------------------ the minaret at the far corner
MA, MBb = -HA + 2.8, HB - 2.6
MNH = 18.5
taper('mud', MA - 3.0, MA + 3.0, MBb - 3.0, MBb + 3.0, -0.2, MNH, 1.45)
for z in (9.2, 11.0, 12.8, 14.6, 16.4):
    f = z / MNH
    half = 3.0 - 1.45 * f
    for sa, sb in ((0.0, -1.0), (-1.0, 0.0)):
        sx, sy = N2(sa, sb)
        for k in range(int(2 * half / 0.9)):
            u = -half + 0.45 + 0.9 * k
            a, b = (MA + u, MBb - half) if sb else (MA - half, MBb + u)
            toron(*P2(a, b), sx, sy, z)
for ca, cb in ((-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0)):
    pinnacle(*P2(MA + 1.15 * ca, MBb + 1.15 * cb), MNH - 0.1, 1.8, 0.75)
pinnacle(*P2(MA, MBb), MNH - 0.1, 2.8, 1.1)
for z in (10.5, 14.0):
    K.opening('dark', *P2(MA - 3.0 + 1.45 * z / MNH, MBb), z, 0.45, 0.9, *N2(-1.0, 0.0), 'rect', 0.4)

# ------------------------------------------------------------------ the entrance porch at the west end
taper('mud2', -HA - 3.2, -HA + 0.2, -2.8, 2.8, -0.2, 8.6, 0.4)
wx, wy = N2(-1.0, 0.0)
x, y = P2(-HA - 3.2, 0.0)
for k, (w, h) in enumerate(((3.6, 5.2), (2.9, 4.6), (2.2, 4.0))):        # the stepped door frame
    K.opening('mud' if k % 2 else 'mud2', x, y, 0.0, w, h, wx, wy, 'rect', 0.5 + 0.25 * k)
K.opening('door', x, y, 0.0, 1.6, 3.4, wx, wy, 'round', 1.3)
for sb in (-2.0, 0.0, 2.0):
    pinnacle(*P2(-HA - 2.9, sb), 8.5, 1.9, 0.9)
for z in (2.2, 5.8, 7.4):
    for sb in (-2.2, -1.4, 1.4, 2.2):
        toron(*P2(-HA - 3.2 + 0.1, sb), wx, wy, z)

# ------------------------------------------------------------------ the courtyard behind, in its low wall
YB0, YB1 = HB, HB + 6.5
for (a0, b0, a1, b1) in ((-HA, YB1, HA, YB1), (-HA, YB0, -HA, YB1), (HA, YB0, HA, YB1)):
    taper('mud2', min(a0, a1) - 0.4, max(a0, a1) + 0.4, min(b0, b1) - 0.4, max(b0, b1) + 0.4, -0.2, 2.1, 0.1)
for k in range(9):
    pinnacle(*P2(-HA + 3.5 * k, YB1), 2.0, 1.1, 0.75)
slab('yard', M['kgYard'], [PL.xy(*p) for p in rect(-HA + 0.5, HA - 0.5, YB0 + 0.2, YB1 - 0.5)], G - 0.002, G + 0.02 * S, margin=0.02)
for k in range(4):                                                    # prayer mats laid out in the courtyard
    K.solid('mat', rect(-8.0 + 4.6 * k, -6.2 + 4.6 * k, YB0 + 2.0, YB0 + 3.7), 0.02, 0.08)

# ------------------------------------------------------------------ the square round it: shade trees, grass at the edges, people
BACK = (math.sin(math.radians(32.0)), math.cos(math.radians(32.0)))


def la(x, y):
    return x * CT + y * SN


def lb(x, y):
    return -x * SN + y * CT


def near_mosque(x, y, g):
    a, b = la(x, y) / S, lb(x, y) / S
    return -HA - 3.5 - g < a < HA + 1.2 + g and MB0 - g < b < YB1 + 0.5 + g


GROVES = [(-18.5, 11.0, 4.5), (8.0, 20.0, 4.0), (19.5, 6.0, 4.0), (-20.5, -6.5, 3.2), (19.0, -10.0, 3.2)]


GT = [(P2(ga, gb)[0] * S, P2(ga, gb)[1] * S, gr * S) for ga, gb, gr in GROVES]


def groves(x, y):
    r = math.hypot(x, y)
    g = max(1.0 - math.hypot(x - gx, y - gy) / gr for gx, gy, gr in GT)
    return min(g, (1.45 - r) * 8.0)


wood(None, groves, kind='broadleaf', size=0.14, density=1.0, cap=30, seed=1741, gaps=0.1, avoid=lambda x, y, r: near_mosque(x, y, 1.0 + r / S))


def edges(x, y):
    r = math.hypot(x, y)
    return min(r - 1.22, 1.47 - r) * 10.0 if not near_mosque(x, y, 2.0) else -1.0


grass_drifts(None, edges, size=0.04, density=0.9, cap=160, seed=1742, colours=('#9a9a4e', '#b0a458', '#7f8c44'))
for k in PINS:
    K.blob('egg', *k[:3], k[3], 1.3)
SPOTS = []
for _ in range(4000):
    if len(SPOTS) >= 18:
        break
    a, b = rng.uniform(-24.0, 24.0), rng.uniform(-24.0, 22.0)
    x, y = P2(a, b)
    if math.hypot(x, y) > PL.reach - 3.0 or near_mosque(x * S, y * S, 1.2) or any(math.hypot(x - p, y - q) < 2.0 for p, q in SPOTS):
        continue
    if b > -9.0 and not (YB0 + 0.8 < b < YB1 - 0.8 and abs(a) < HA - 1.0) and rng.random() < 0.6:
        continue
    SPOTS.append((x, y))
K.people(SPOTS, PL.people_scale(1.5), seed=1741)

K.build({'mud': M['kgMud'], 'mud2': M['kgMud2'], 'toron': M['kgToron'], 'egg': M['kgEgg'], 'door': M['kgDoor'], 'dark': M['kgDark'], 'mat': M['kgMat']})
render('kong-mosque')
