# Hatra in the high-quality look (hq.py, parts.py), laid out in metres: the great temple of the Parthian
# city's sacred precinct, 1st and 2nd centuries, of pale limestone in fine courses. Its facade of iwans: two
# great iwans whose round vaults run deep into the block, carved heads along the arches, and between and
# beside them the smaller iwans two storeys high; pilasters with their capitals on the piers, a frieze, and
# the top broken off unevenly. Before it the court with its rows of columns, a few standing whole and the rest
# broken to stumps; the small temple on its podium with its stair and columns; a stretch of the round city
# wall with its towers; date palms and visitors.
# Run: blender -b --factory-startup -P hatra.py -- hatra-1024.png 1024 hatra.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from hq import window_outline

setup(top='sand')
rng = random.Random(117)
PL = Plan(0.038, origin=(0.0, -4.0))
S = PL.S
M['htStone'] = cavity(ashlar('htStone', '#dccdab', '#e6dabe', '#cdbd99', 1.5, 0.62, S, rough=0.86), 0.03, 0.45)
M['htStone2'] = cavity(ashlar('htStone2', '#d2c29f', '#ddcfb2', '#c3b28d', 1.3, 0.55, S, rough=0.86), 0.03, 0.45)
M['htTrim'] = cavity(material('htTrim', '#e7dcc2', 0.82, vary='#dacdb0', vary_scale=18, bump=0.25, bump_scale=200), 0.03, 0.45)
M['htShade'] = material('htShade', '#9c8c70', 0.9)
M['htPave'] = cavity(ashlar('htPave', '#d6c9ab', '#e0d5bb', '#c8b998', 1.6, 1.6, S, rough=0.85), 0.03, 0.45)
M['htMud'] = cavity(material('htMud', '#bea47c', 0.95, vary='#ad936c', vary_scale=14, bump=0.5, bump_scale=200), 0.03, 0.45)
M['htPalm'] = material('htPalm', '#5f8a3b', 0.8, vary='#4f7a32', vary_scale=14, bump=0.3, bump_scale=90)
M['htShrub'] = material('htShrub', '#8d9156', 0.9, vary='#7c8049', vary_scale=30)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def arch_prism(role, x0, x1, y0, y1, spring, top):
    """The wall over a round arch from x0 to x1, from its springing up to `top`, run back from y0 to y1:
    the arch's vault underneath, the spandrels in front."""
    xc, r = (x0 + x1) / 2, (x1 - x0) / 2
    arc = [(xc - r * math.cos(math.pi * k / 16), spring + r * math.sin(math.pi * k / 16)) for k in range(17)]
    K.prism_y(role, y0, y1, arc + [(x1, top), (x0, top)])


def arch_moulding(x0, x1, spring, heads=0):
    """The arch's moulded voussoirs on the facade, carved heads along it."""
    w = x1 - x0
    xc = (x0 + x1) / 2
    K.relief('trim', xc, 0.0, 0.0, -1.0, -0.1, 0.35, [(u, spring - w / 2 + v) for u, v in Kit.arch_band(w + 1.4, w / 2 + 0.7 + w / 2, w, w, 'round')])
    for k in range(heads):
        a = math.pi * (k + 0.5) / heads
        x, z = xc - (w / 2 + 0.35) * math.cos(a), spring + (w / 2 + 0.35) * math.sin(a)
        K.blob('trim', x, -0.45, z, 0.42, 1.15)


# ------------------------------------------------------------------ the facade of iwans
BAYS = [(-28.0, -23.0, 'small'), (-20.5, -9.5, 'great'), (-7.0, -2.0, 'small'), (2.0, 7.0, 'small'), (9.5, 20.5, 'great'), (23.0, 28.0, 'small')]
PIERS = [(-30.5, -28.0), (-23.0, -20.5), (-9.5, -7.0), (-2.0, 2.0), (7.0, 9.5), (20.5, 23.0), (28.0, 30.5)]
D = 15.0
TOPS = [17.5, 20.8, 19.0, 21.4, 18.2, 20.2, 16.6]                                                  # the piers' broken tops
for k, (x0, x1) in enumerate(PIERS):
    K.box('stone', x0, 0.0, x1, D, -0.2, TOPS[k])
    for xx in (x0 + 0.55, x1 - 0.55):                                                             # its pilasters and their capitals
        if x1 - x0 < 3.0 and xx != x0 + 0.55:
            continue
        xc = (x0 + x1) / 2 if x1 - x0 < 3.0 else xx
        K.relief('trim', xc, 0.0, 0.0, -1.0, -0.1, 0.3, [(-0.5, 0.9), (0.5, 0.9), (0.5, 15.2), (-0.5, 15.2)])
        K.relief('trim', xc, 0.0, 0.0, -1.0, -0.1, 0.5, [(-0.75, 14.6), (0.75, 14.6), (0.75, 15.6), (-0.75, 15.6)])
        K.relief('trim', xc, 0.0, 0.0, -1.0, -0.1, 0.45, [(-0.7, 0.2), (0.7, 0.2), (0.7, 0.9), (-0.7, 0.9)])
for k, (x0, x1, kind) in enumerate(BAYS):
    top = min(TOPS[k], TOPS[k + 1]) - rng.uniform(0.0, 1.6)
    xc = (x0 + x1) / 2
    if kind == 'great':
        spring = 9.8
        arch_prism('stone2', x0, x1, 0.0, D, spring, top)
        K.box('stone2', x0, D - 1.2, x1, D, -0.2, spring)                                         # the iwan's back wall and its door
        K.opening('dark', xc, D - 1.2, 0.0, 3.2, 5.2, 0.0, -1.0, 'round', 0.4)
        K.relief('trim', xc, D - 1.2, 0.0, -1.0, -0.1, 0.3, [(u, v) for u, v in Kit.arch_band(4.4, 5.8, 3.2, 5.2, 'round')])
        for side in (-1, 1):                                                                      # niches in its side walls
            for z in (1.5, 6.0):
                K.opening('shade', xc + side * (x1 - x0) / 2, D * 0.55, z, 1.4, 3.2, -side, 0.0, 'round', 0.12)
        arch_moulding(x0, x1, spring, heads=11)
    else:
        BD = 9.0
        K.box('stone2', x0, BD, x1, D, -0.2, top)                                                 # the mass behind the small iwans
        arch_prism('stone2', x0, x1, 0.0, BD, 4.0, 8.6)                                           # the lower iwan's vault, and the floor over it
        arch_prism('stone2', x0, x1, 0.0, BD, 10.8, top)                                          # the upper iwan's vault
        K.box('trim', x0, -0.45, x1, 0.2, 8.4, 8.9)
        for z, h in ((0.0, 3.2), (8.9, 2.8)):
            K.opening('dark', xc, BD, z, 1.4, h, 0.0, -1.0, 'round', 0.4)
        arch_moulding(x0, x1, 4.0, heads=5)
        arch_moulding(x0, x1, 10.8, heads=5)
K.box('trim', -30.5, -0.55, 30.5, 0.2, 15.6, 16.6)                                                 # the frieze over the arches, broken where the top is lost
for x in (-26.0, -3.5, 13.0):
    K.box('stone', x, -0.56, x + 1.6, 0.21, 15.6 + rng.uniform(0.4, 0.9), 16.65)
K.plinth('trim', rect(-30.5, 0.0, 30.5, D), h=0.8, out=0.3)
for k in range(16):                                                                                # fallen blocks before it
    x, y = rng.uniform(-29.0, 29.0), rng.uniform(-3.5, -1.2)
    K.turned_box('stone2', x, y, rng.uniform(0.9, 1.6), rng.uniform(0.6, 1.0), -0.2, rng.uniform(0.4, 0.8), rng.uniform(0, math.pi))

# ------------------------------------------------------------------ the court: paving and its rows of columns
K.box('pave', -30.0, -22.0, 30.0, -0.05, -0.1, 0.06)
for row, y in enumerate((-8.0, -15.0)):
    for k in range(10):
        x = -26.0 + k * 5.8
        if row == 1 and -24.0 < x < -12.0:
            continue
        whole = (row, k) in ((0, 2), (0, 3), (1, 7))
        h = 9.0 if whole else rng.uniform(0.8, 3.2)
        K.box('trim', x - 0.75, y - 0.75, x + 0.75, y + 0.75, 0.0, 0.7)
        column(f'courtCol{row}{k}', M['htStone'], *PL.xy(x, y), PL.p(0, 0, 0.7).z, h * S, 0.45 * S, cap_mat=M['htTrim'] if whole else M['htStone'], segs=16)
        if whole:
            K.box('trim', x - 0.9, y - 0.9, x + 0.9, y + 0.9, 0.7 + h, 1.3 + h)
K.box('trim', -15.15, -8.55, -7.55, -7.45, 9.7, 10.4)                                               # an architrave left over two of them

# ------------------------------------------------------------------ the small temple on its podium
TX, TY = -19.0, -15.5
K.box('stone2', TX - 5.0, TY - 6.5, TX + 5.0, TY + 4.5, -0.2, 2.2)
K.cornice('trim', rect(TX - 5.0, TY - 6.5, TX + 5.0, TY + 4.5), 2.2, out=0.35, h=0.5)
for j in range(6):                                                                                  # its stair at the front
    K.box('trim', TX - 3.0, TY - 6.5 - (6 - j) * 0.4, TX + 3.0, TY - 6.5, -0.2, 0.37 * (j + 1))
K.box('stone', TX - 3.2, TY - 3.0, TX + 3.2, TY + 3.5, 2.1, 5.0)                                     # the cella's broken walls
K.box('pave', TX - 2.4, TY - 2.2, TX + 2.4, TY + 2.7, 2.1, 2.3)
for k, (x, y) in enumerate([(TX + dx, TY - 5.6) for dx in (-4.2, -1.4, 1.4, 4.2)] + [(TX + dx, TY + 3.6) for dx in (-4.2, 4.2)]
                           + [(TX + sx * 4.2, TY + dy) for sx in (-1, 1) for dy in (-2.8, 0.4)]):
    h = 6.2 if k in (0, 1, 3, 6) else rng.uniform(1.0, 2.6)
    column(f'templeCol{k}', M['htStone'], *PL.xy(x, y), PL.p(0, 0, 2.2).z, h * S, 0.36 * S, cap_mat=M['htTrim'], segs=14)

# ------------------------------------------------------------------ the city wall's stretch, palms, people
for k in range(9):                                                                                  # the round wall of mud brick on its stone footing
    a0, a1 = math.radians(150.0 + k * 9.0), math.radians(150.0 + (k + 1) * 9.0)
    R = 36.0
    ax, ay, bx, by = R * math.cos(a0), 6.0 + R * math.sin(a0) * 0.6, R * math.cos(a1), 6.0 + R * math.sin(a1) * 0.6
    if max(PL.r(ax, ay), PL.r(bx, by)) > PL.reach - 2.5:
        continue
    length, a = math.hypot(bx - ax, by - ay), math.atan2(by - ay, bx - ax)
    K.turned_box('stone2', (ax + bx) / 2, (ay + by) / 2, length + 0.4, 3.0, -0.2, 1.6, a)
    K.turned_box('mud', (ax + bx) / 2, (ay + by) / 2, length + 0.3, 2.4, 1.5, rng.uniform(4.5, 6.5), a)
    if k % 3 == 1 and PL.r(ax, ay) + 3.0 < PL.reach - 1.0:
        lathe(f'wallTower{k}', M['htMud'], [(3.0 * S, -0.2 * S), (2.6 * S, 7.5 * S), (0.0, 7.5 * S)], PL.p(ax, ay, 0.0), segs=24)
for k, (x, y, h) in enumerate(((27.0, -20.0, 9.0), (31.0, -12.0, 10.0), (21.0, -27.0, 8.5), (-31.0, -24.0, 8.0))):
    if PL.r(x, y) < PL.reach - 4.0:
        K.palm(x, y, h, name=f'palm{k}')
for k in range(24):
    x, y = rng.uniform(-38.0, 38.0), rng.uniform(-42.0, -24.0)
    if PL.r(x, y) < PL.reach - 2.0:
        K.blob('shrub', x, y, 0.3, rng.uniform(0.5, 0.9), 0.7)
K.people([(rng.uniform(-8.0, 8.0), rng.uniform(-20.0, -2.5)) for _ in range(5)] + [(TX + rng.uniform(-2.0, 2.0), TY - 9.0)], PL.people_scale(), seed=117)

K.build({'stone': M['htStone'], 'stone2': M['htStone2'], 'trim': M['htTrim'], 'shade': M['htShade'], 'dark': M['shadow'], 'pave': M['htPave'],
         'mud': M['htMud'], 'palm': M['htPalm'], 'shrub': M['htShrub']})

TURN = Matrix.Rotation(math.radians(0.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('hatra')
