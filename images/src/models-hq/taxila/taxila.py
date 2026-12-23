# Taxila in the high-quality look (hq.py, parts.py), laid out in metres: the Dharmarajika stupa of the
# Gandharan city in the Punjab of Pakistan. The great stupa's ruined dome of rubble, tufted with grass,
# on its round drum of diaper masonry with a ring of pilasters and its mouldings, stairways climbing it
# on the four sides, the paved path round it; round that the ring of little votive stupas on their
# moulded square bases, some still with a drum; beyond them the ring of chapels, their low ruined walls
# open to the stupa; behind, the monastery's square court of cells round its sunken tank, its walls ruined
# to different heights, its gate facing the stupa. Dry grass, a few trees, visitors.
# Run: blender -b --factory-startup -P taxila.py -- taxila-1024.png 1024 taxila.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(300)
PL = Plan(0.0450, origin=(0.0, 0.0))
S = PL.S

M['txGrass'] = material('txGrass', '#a29d67', 0.95, vary='#959360', vary_scale=14, bump=0.4, bump_scale=260)
M['txEarth'] = material('txEarth', '#b59f7f', 0.95, vary='#a99376', vary_scale=40, bump=0.3, bump_scale=300)
M['txFlags'] = ashlar('txFlags', '#b9ab92', '#a39579', '#c1b39a', 1.6, 1.1, S)
M['txDiaper'] = rubble('txDiaper', '#9a8a72', '#b8a98f', 0.55, 0.3, S, vary='#8a7a63', joint=0.07)
M['txDome'] = rubble('txDome', '#8f806a', '#a99a81', 1.0, 0.45, S, vary='#7f705c', joint=0.06)
M['txTrim'] = material('txTrim', '#b3a284', 0.85, vary='#a89778', vary_scale=30, bump=0.3, bump_scale=200)
M['txTuft'] = material('txTuft', '#7c8a4a', 0.9, vary='#8a9653', vary_scale=30)
M['txLeaf'] = material('txLeaf', '#5f7a3c', 0.85, vary='#6b8644', vary_scale=14)
M['txBush'] = material('txBush', '#76803f', 0.9, vary='#6a7539', vary_scale=14)
M['txBark'] = material('txBark', '#5c4b3c', 0.9)


# ------------------------------------------------------------------ the ground
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


SX, SY = 0.0, -8.0                              # the great stupa's centre
R0, RP = 13.5, 16.8                               # its drum, the paved path round it
RV, RC0, RC1 = 17.4, 19.5, 22.5                   # the votive stupas' ring, the chapels' ring
MX0, MX1, MY0, MY1 = -8.0, 8.0, 15.5, 31.0       # the monastery


CW, VW = 3.2, 1.4                                 # the monastery's cells' depth, its verandah's
TX0, TX1, TY0, TY1 = MX0 + CW + VW, MX1 - CW - VW, MY0 + CW + VW, MY1 - CW - VW    # its tank


def H(X, Y):
    if TX0 < X < TX1 and TY0 < Y < TY1:
        return -1.1
    return 0.12 * math.sin(X / 9.0 + 0.4) * math.cos(Y / 11.0 - 0.3)


def turn(name, mat, prof, x, y, z, segs=96):
    """A solid of revolution from (radius, height) pairs in metres, standing at (x, y, z)."""
    lathe(name, mat, [(r * S, h * S) for r, h in prof], PL.p(x, y, z), segs=segs)


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    r = math.hypot(X - SX, Y - SY)
    if r < RP:
        return 2
    if MX0 + 4.2 < X < MX1 - 4.2 and MY0 + 4.2 < Y < MY1 - 4.2:
        return 1
    if (abs(X - SX) < 2.2 and SY - 40.0 < Y < SY - RC0) or (abs(X - SX) < 2.0 and SY + RC1 < Y < MY0 + 0.5) or r < RC0 + 0.4:
        return 1
    return 0


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S, [M['txGrass'], M['txEarth'], M['txFlags']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)

# ------------------------------------------------------------------ the great stupa: drum, pilasters, mouldings, stairs, the ruined dome
ZD, DH = 3.0, 12.4                                # the drum's top, the dome's ruined top
turn('txDrum', M['txDiaper'], [(0.0, 0.0), (R0 + 0.5, 0.0), (R0 + 0.5, 0.55), (R0, 0.75), (R0, ZD - 0.5), (R0 + 0.35, ZD - 0.35), (R0 + 0.35, ZD), (0.0, ZD)],
      SX, SY, -0.3)
turn('txBands', M['txTrim'], [(R0 + 0.15, 0.0), (R0 + 0.62, 0.0), (R0 + 0.62, 0.65), (R0 + 0.15, 0.65)], SX, SY, 0.15)
turn('txCornice', M['txTrim'], [(R0 + 0.1, 0.0), (R0 + 0.5, 0.0), (R0 + 0.7, 0.3), (R0 + 0.1, 0.32)], SX, SY, ZD - 0.38)
for k in range(44):                               # the pilasters round the drum
    a = 2 * math.pi * (k + 0.5) / 44
    if min(abs((a - b + math.pi) % (2 * math.pi) - math.pi) for b in (0.0, math.pi / 2, math.pi, 1.5 * math.pi)) < 0.2:
        continue
    c, s_ = math.cos(a), math.sin(a)
    K.relief('trim', SX + R0 * c, SY + R0 * s_, c, s_, -0.2, 0.28, [(-0.3, 0.8), (0.3, 0.8), (0.3, ZD - 0.75), (0.45, ZD - 0.6), (0.45, ZD - 0.45), (-0.45, ZD - 0.45),
                                                                    (-0.45, ZD - 0.6), (-0.3, ZD - 0.75)])
for k in range(4):                                # the four stairways
    a = math.pi / 2 * k
    c, s_ = math.cos(a), math.sin(a)
    for j in range(10):
        d0 = R0 + 5.2 - 0.52 * j
        z = ZD * (j + 1) / 10
        K.turned_box('trim', SX + c * (d0 - 0.4), SY + s_ * (d0 - 0.4), 0.9, 3.6, -0.3, z, a)
    for sd in (-1, 1):
        px, py = -s_ * sd * 2.25, c * sd * 2.25
        K.side_prism('diaper', SX + c * R0 + px, SY + s_ * R0 + py, c, s_, 0.7, [(-0.5, -0.3), (5.5, -0.3), (5.5, 0.9), (0.0, ZD + 0.6), (-0.5, ZD + 0.6)])
turn('txDome', M['txDome'], [(0.0, 0.0), (12.3, 0.0), (12.2, 1.4), (11.7, 3.4), (10.8, 5.2), (9.4, 6.8), (7.6, 8.0), (5.6, 8.8), (3.4, DH - ZD - 0.2), (0.0, DH - ZD)],
      SX, SY, ZD - 0.05)
turn('txTerrace', M['txTrim'], [(12.25, 0.0), (R0 + 0.1, 0.0), (R0 + 0.1, 0.12), (12.25, 0.12)], SX, SY, ZD)
for k in range(140):                              # grass and rubble on the ruined dome
    a = rng.uniform(0.0, 2 * math.pi)
    t = rng.uniform(0.35, 1.0) ** 0.7
    rr = 11.9 * (1.0 - t) + 1.0
    zz = ZD + (DH - ZD) * (1.0 - (rr / 12.3) ** 2.4)
    K.blob('tuft' if rng.random() < 0.7 else 'diaper', SX + rr * math.cos(a), SY + rr * math.sin(a), zz, rng.uniform(0.35, 0.8), 0.6)
for k in range(10):
    a = rng.uniform(0.0, 2 * math.pi)
    rr = rng.uniform(0.0, 3.0)
    K.blob('dome', SX + rr * math.cos(a), SY + rr * math.sin(a), DH - 0.2, rng.uniform(0.8, 1.4), 0.55)


# ------------------------------------------------------------------ the votive stupas and the chapels round it
def votive(x, y, a, w, h, drum, role):
    """A little votive stupa's square base with its mouldings, and the stump of its drum."""
    for half, z0, z1 in ((w / 2 + 0.25, -0.3, 0.35), (w / 2, 0.35, h - 0.3), (w / 2 + 0.18, h - 0.3, h)):
        K.turned_box(role if z0 > 0 else 'trim', x, y, 2 * half, 2 * half, z0, z1, a)
    if drum:
        turn(f'txVotive{x:.0f}{y:.0f}', M['txDiaper'], [(0.0, 0.0), (w * 0.36, 0.0), (w * 0.36, drum), (w * 0.3, drum + 0.4), (0.0, drum + 0.55)],
             x, y, h - 0.02, segs=24)


NV = 26
for k in range(NV):
    a = 2 * math.pi * (k + 0.5) / NV
    if min(abs((a - b + math.pi) % (2 * math.pi) - math.pi) for b in (0.0, math.pi / 2, math.pi, 1.5 * math.pi)) < 0.18:
        continue
    x, y = SX + RV * math.cos(a), SY + RV * math.sin(a)
    w = rng.uniform(2.2, 3.4)
    votive(x, y, a, w, rng.uniform(1.0, 2.2), rng.uniform(0.4, 1.4) if rng.random() < 0.45 else 0.0, 'diaper')

NC = 30
for k in range(NC):                               # the chapels, open to the stupa
    a0, a1 = 2 * math.pi * k / NC, 2 * math.pi * (k + 1) / NC
    am = (a0 + a1) / 2
    if min(abs((am - b + math.pi) % (2 * math.pi) - math.pi) for b in (0.0, math.pi / 2, math.pi, 1.5 * math.pi)) < 0.12 or rng.random() < 0.12:
        continue
    hh = rng.uniform(1.2, 2.6)
    c, s_ = math.cos(am), math.sin(am)
    K.turned_box('diaper', SX + (RC1 - 0.35) * c, SY + (RC1 - 0.35) * s_, 0.7, (a1 - a0) * RC1 + 0.05, -0.3, hh, am)
    K.turned_box('diaper', SX + (RC0 + RC1) / 2 * math.cos(a0), SY + (RC0 + RC1) / 2 * math.sin(a0), RC1 - RC0, 0.6, -0.3, hh - rng.uniform(0.0, 0.6), a0)
    if rng.random() < 0.4:                        # an image base in the chapel
        K.turned_box('trim', SX + (RC1 - 1.3) * c, SY + (RC1 - 1.3) * s_, 0.9, 1.3, -0.2, 0.8, am)


# ------------------------------------------------------------------ the monastery: its square court of cells round a sunken tank
def wall(x0, y0, x1, y1, t, h):
    """A ruined wall from (x0, y0) to (x1, y1), its top broken into steps."""
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(L / 2.2))
    a = math.atan2(y1 - y0, x1 - x0)
    for j in range(n):
        u0, u1 = j / n, (j + 1) / n
        hh = h * rng.uniform(0.6, 1.0)
        K.turned_box('diaper', x0 + (x1 - x0) * (u0 + u1) / 2, y0 + (y1 - y0) * (u0 + u1) / 2, L / n + 0.02, t, -0.3, hh, a)


wall(MX0, MY0, MX1, MY0, 0.9, 2.4)
wall(MX0, MY1, MX1, MY1, 0.9, 2.4)
wall(MX0, MY0, MX0, MY1, 0.9, 2.4)
wall(MX1, MY0, MX1, MY1, 0.9, 2.4)
wall(MX0 + CW, MY0 + CW, MX1 - CW, MY0 + CW, 0.6, 1.8)
wall(MX0 + CW, MY1 - CW, MX1 - CW, MY1 - CW, 0.6, 1.8)
wall(MX0 + CW, MY0 + CW, MX0 + CW, MY1 - CW, 0.6, 1.8)
wall(MX1 - CW, MY0 + CW, MX1 - CW, MY1 - CW, 0.6, 1.8)
for side in range(4):                             # the walls between the cells
    for j in range(1, 6):
        t = j / 6
        if side == 0:
            x, y, a = MX0 + (MX1 - MX0) * t, MY0 + CW / 2, math.pi / 2
        elif side == 1:
            x, y, a = MX0 + (MX1 - MX0) * t, MY1 - CW / 2, math.pi / 2
        elif side == 2:
            x, y, a = MX0 + CW / 2, MY0 + (MY1 - MY0) * t, 0.0
        else:
            x, y, a = MX1 - CW / 2, MY0 + (MY1 - MY0) * t, 0.0
        if side == 0 and j == 3:
            continue
        K.turned_box('diaper', x, y, CW - 0.8, 0.5, -0.3, rng.uniform(1.0, 1.7), a)
K.band('trim', [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)], -0.3, 0.45, 0.4)
for j in range(4):                                # steps down into the tank
    K.box('trim', (TX0 + TX1) / 2 - 1.2, TY0 + 0.5 * j, (TX0 + TX1) / 2 + 1.2, TY0 + 0.5 * (j + 1), -1.2, 0.05 - 0.28 * (j + 1))
for x in ((MX0 + MX1) / 2 - 1.8, (MX0 + MX1) / 2 + 1.8):     # the gate's piers
    K.box('diaper', x - 0.6, MY0 - 0.8, x + 0.6, MY0 + 0.4, -0.3, 2.8)

# ------------------------------------------------------------------ trees, visitors
# the ruins beside the ring: a hall of rooms on the east, a row of votive stupas on their platform on the west
wall(23.0, -11.0, 29.5, -11.0, 0.8, 2.0)
wall(29.5, -11.0, 29.5, 5.0, 0.8, 2.2)
wall(29.5, 5.0, 23.0, 5.0, 0.8, 1.8)
wall(23.0, 5.0, 23.0, -11.0, 0.8, 1.6)
for y in (-7.0, -3.0, 1.0):
    wall(23.4, y, 29.1, y, 0.6, 1.4)
K.box('trim', -30.0, -13.0, -24.0, 7.0, -0.3, 0.5)
for y in (-10.0, -5.0, 0.0, 5.0):
    votive(-27.0, y, 0.0, rng.uniform(2.4, 3.2), rng.uniform(1.4, 2.2), rng.uniform(0.5, 1.2), 'diaper')

LEAVES = []
for x, y in ((-26.0, 12.0), (-19.0, 22.0), (24.0, 14.0), (18.0, 23.0), (-22.0, -19.0), (21.0, -19.0)):
    if PL.r(x, y) > PL.reach - 4.0:
        continue
    zg = H(x, y)
    tube(f'txTrunk{x:.0f}{y:.0f}', M['txBark'], [PL.p(x, y, zg - 0.3), PL.p(x + 0.3, y, zg + 3.0), PL.p(x - 0.2, y + 0.2, zg + 4.6)], 0.3 * S)
    for k in range(7):
        a = 2 * math.pi * k / 7 + rng.uniform(-0.3, 0.3)
        LEAVES.append((PL.p(x + 2.0 * math.cos(a), y + 2.0 * math.sin(a), zg + 5.6 + rng.uniform(-0.4, 0.4)), rng.uniform(1.5, 2.0) * S, 0.7))
    LEAVES.append((PL.p(x, y, zg + 6.6), 1.8 * S, 0.7))
blob_cloud('txCrowns', M['txLeaf'], LEAVES, subdivisions=3)
for k in range(60):                               # bushes in the dry grass
    x, y = rng.uniform(-33.0, 33.0), rng.uniform(-33.0, 33.0)
    if PL.r(x, y) > PL.reach - 1.2 or math.hypot(x - SX, y - SY) < RC1 + 1.5 or (MX0 - 1.5 < x < MX1 + 1.5 and MY0 - 1.5 < y < MY1 + 1.5):
        continue
    if (22.0 < x < 30.5 and -12.0 < y < 6.0) or (-31.0 < x < -23.0 and -14.0 < y < 8.0) or abs(x - SX) < 3.0:
        continue
    K.blob('bush', x, y, H(x, y) + 0.3, rng.uniform(0.5, 0.9), 0.7)

spots = [(SX - 1.0, SY - R0 - 6.5, 0.0), (SX + 1.4, SY - R0 - 4.0, 0.9), (SX + 9.0, SY - 14.5, 0.0), (SX - 10.0, SY - 12.0, 0.0), (SX - 15.5, SY - 4.0, 0.0),
         (SX + 15.8, SY + 2.0, 0.0), (SX - 1.6, SY - RC1 - 2.5, 0.0), ((MX0 + MX1) / 2, MY0 - 2.0, 0.0), (MX0 + 9.0, MY0 + 8.0, 0.0)]
K.people(spots, PL.people_scale(1.0), seed=300)

K.build({'diaper': M['txDiaper'], 'trim': M['txTrim'], 'dome': M['txDome'], 'tuft': M['txTuft'], 'bush': M['txBush']})
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # the southern stairway turned a little to the viewer
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('taxila')
