# Dougga (Thugga), Tunisia, in the high-quality look (hq.py, parts.py), laid out in metres: the Capitol,
# raised in AD 166 to Jupiter, Juno and Minerva, the best kept Roman temple in Africa. Its podium and the
# flight of steps up its front; the portico of four fluted Corinthian columns across the front and one
# more each side, the entablature on them and the pediment, the eagle carrying the emperor up to the gods
# in its tympanum; the cella behind, its walls in opus africanum (uprights of cut stone with rubble
# between), roofless, its tall doorway and the three niches of the gods in its back wall. In front the
# paved square, round it the low walls and column stumps of the town's ruins, olive trees on the hill
# and people. The ruins round the temple are drawn fewer than there are.
# Run: blender -b --factory-startup -P dougga.py -- dougga-1024.png 1024 dougga.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
rng = random.Random(166)
PL = Plan(0.08, origin=(0.0, -1.5))
S = PL.S
G = 0.018
M['dgGrass'] = material('dgGrass', '#b7ad6a', 0.9, vary='#9fa35c', vary_scale=5, bump=0.3, bump_scale=400)
bpy.data.objects['turf'].data.materials[0] = M['dgGrass']   # hq.py paints the rim as the ground meeting it
M['dgStone'] = cavity(ashlar('dgStone', '#d4ae7c', '#c49f70', '#cba370', 1.1, 0.55, S, rough=0.85), 0.02, 0.45)
M['dgRubble'] = cavity(masonry('dgRubble', '#c39f73', '#9e7f5a', scale=30.0, rough=0.92, vary='#b59168'), 0.02, 0.45)
M['dgTrim'] = cavity(material('dgTrim', '#e2c492', 0.75, vary='#d5b47f', vary_scale=14, bump=0.15, bump_scale=200), 0.015, 0.45)
M['dgShaft'] = cavity(material('dgShaft', '#d8b886', 0.7, vary='#c9a674', vary_scale=10, bump=0.12, bump_scale=160), 0.02, 0.5)
M['dgPave'] = ashlar('dgPave', '#c8bda8', '#958a78', '#b8ac96', 1.6, 1.1, S, rough=0.8)
M['dgRuin'] = cavity(masonry('dgRuin', '#c7a87d', '#998060', scale=26.0, rough=0.9, vary='#b99a6f'), 0.02, 0.45)
M['dgShade'] = material('dgShade', '#4d3a28', 0.9)
M['dgOlive'] = material('dgOlive', '#7f9a62', 0.85, vary='#6f8a55', vary_scale=14, bump=0.4, bump_scale=90)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def fluted(x, y, z0, z1, r, flutes=20):
    pts = []
    for k in range(flutes * 2):
        a = 2 * math.pi * k / (flutes * 2)
        rr = r if k % 2 == 0 else r * 0.9
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    K.solid('shaft', pts, z0, z1)


def corinthian(x, y, z, r, name, h=1.1):
    """A Corinthian capital: the bell, two rows of acanthus leaves, the volutes and the abacus."""
    lathe(name, M['dgTrim'], [(r * S, 0.0), (r * 1.05 * S, 0.35 * h * S), (r * 1.3 * S, 0.75 * h * S), (r * 1.45 * S, 0.95 * h * S), (0.0, 0.95 * h * S)],
          PL.p(x, y, z), segs=20, smooth=True)
    for row, (rr, zz, size) in enumerate(((r * 1.08, 0.2 * h, 0.24), (r * 1.25, 0.52 * h, 0.24))):
        for k in range(8):
            a = 2 * math.pi * (k + 0.5 * row) / 8
            K.blob('trim', x + rr * math.cos(a), y + rr * math.sin(a), z + zz, size, 1.6)
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        K.blob('trim', x + r * 1.42 * math.cos(a), y + r * 1.42 * math.sin(a), z + 0.82 * h, 0.2, 1.0)
    ab = r * 1.6
    K.box('trim', x - ab, y - ab, x + ab, y + ab, z + 0.95 * h, z + 1.2 * h)


def full_column(x, y, z, r, name):
    """A column on its Attic base: the base's mouldings, the fluted shaft, the capital."""
    K.box('trim', x - r * 1.45, y - r * 1.45, x + r * 1.45, y + r * 1.45, z, z + 0.25)
    lathe(name + 'Base', M['dgTrim'], [(r * 1.38 * S, 0.0), (r * 1.38 * S, 0.12 * S), (r * 1.15 * S, 0.2 * S), (r * 1.25 * S, 0.33 * S), (r * 1.05 * S, 0.45 * S),
                                        (0.0, 0.45 * S)], PL.p(x, y, z + 0.24), segs=20, smooth=True)
    fluted(x, y, z + 0.66, ZS, r)
    corinthian(x, y, ZS - 0.02, r, name)


# ------------------------------------------------------------------ the podium and its steps
PX, PY0, PY1, ZP = 7.4, -6.2, 13.0, 3.2           # the podium's half-width, its front and back, its top
POD = [(-PX, PY0), (PX, PY0), (PX, PY1), (-PX, PY1)]
K.solid('stone', POD, -0.2, ZP)
K.plinth('trim', POD, h=0.7, out=0.3)
K.cornice('trim', POD, ZP + 0.12, out=0.45, h=0.6)
NSTEP, SY0 = 13, -13.4
for k in range(NSTEP):                                                          # the flight up its front, between its cheek walls
    y = SY0 + (PY0 - SY0) * k / NSTEP
    K.box('trim' if k % 2 else 'stone', -PX + 1.2, y, PX - 1.2, PY0 + 0.2, -0.2, ZP * (k + 1) / NSTEP)
for sx in (-1, 1):
    K.box('stone', sx * (PX - 1.25), SY0 + 0.8, sx * PX, PY0 + 0.1, -0.2, ZP - 0.4)
    K.box('trim', sx * (PX - 1.3), SY0 + 0.75, sx * (PX + 0.05), PY0 + 0.15, ZP - 0.4, ZP - 0.12)

# ------------------------------------------------------------------ the portico
ZS = ZP + 8.0                                     # the columns' tops
CY_FRONT, CY_SIDE, R = -4.6, -1.0, 0.5
COLS = [(x, CY_FRONT) for x in (-5.4, -1.8, 1.8, 5.4)] + [(-5.4, CY_SIDE), (5.4, CY_SIDE)]
for k, (x, y) in enumerate(COLS):
    full_column(x, y, ZP + 0.12, R, f'col{k}')
EX, EY0, EY1, ZE = 6.4, CY_FRONT - 0.9, 1.6, ZS + 1.25          # the entablature: architrave, frieze, cornice
EOUT = [(-EX, EY0), (EX, EY0), (EX, EY1), (-EX, EY1)]
K.box('trim', -EX, EY0, EX, EY1, ZS + 0.06, ZS + 0.8)                           # the architrave in its three fasciae
K.band('trim', EOUT, ZS + 0.06, ZS + 0.32, 0.04)
K.band('trim', EOUT, ZS + 0.32, ZS + 0.56, 0.08)
K.box('stone', -EX + 0.05, EY0 + 0.05, EX - 0.05, EY1 - 0.05, ZS + 0.8, ZE + 0.6)    # the frieze
K.cornice('trim', EOUT, ZE + 1.0, out=0.55, h=0.75)
# the pediment, its raking cornices, the eagle in its tympanum
PH = 2.9
ZB = ZE + 1.0
K.relief('stone', 0.0, EY0 + 0.3, 0.0, -1.0, -(EY1 - EY0) + 0.5, 0.0, [(-EX + 0.3, ZB), (EX - 0.3, ZB), (0.0, ZB + PH - 0.4)])
for sx in (-1, 1):
    L = math.hypot(EX + 0.4, PH)
    ux, uz = -sx * (EX + 0.4) / L, PH / L
    x0, z0 = sx * (EX + 0.45), ZB - 0.02
    prof = [(x0, z0), (x0 + ux * L, z0 + uz * L), (x0 + ux * L, z0 + uz * L + 0.55), (x0, z0 + 0.55)]
    K.prism_y('trim', EY0 - 0.25, EY0 + 1.1, [(x, z) for x, z in prof])
K.relief('trim', 0.0, EY0 + 0.3, 0.0, -1.0, -0.05, 0.12, [(-1.6, ZB + 0.25), (1.6, ZB + 0.25), (0.9, ZB + 1.0), (0.0, ZB + 1.75), (-0.9, ZB + 1.0)])
K.blob('trim', 0.0, EY0 + 0.15, ZB + 1.05, 0.38, 1.0)
for sx in (-1, 1):
    K.blob('trim', sx * 0.75, EY0 + 0.18, ZB + 0.95, 0.42, 0.45)

# ------------------------------------------------------------------ the cella: opus africanum, roofless, its doorway and the gods' niches
CX0, CX1, CYF, CYB, ZC, T = -6.4, 6.4, 1.6, 12.2, ZS + 1.8, 1.1
DOOR = 1.75                                       # the doorway's half-width
WALLS = [((CX0, CYF), (-DOOR, CYF + T)), ((DOOR, CYF), (CX1, CYF + T)),
         ((CX0, CYB - T), (CX1, CYB)), ((CX0, CYF), (CX0 + T, CYB)), ((CX1 - T, CYF), (CX1, CYB))]
for k, ((x0, y0), (x1, y1)) in enumerate(WALLS):
    top = ZC if k < 2 else ZC - (0.0 if k == 2 else 0.6)
    K.box('rubble', x0, y0, x1, y1, ZP, top)
K.box('rubble', -DOOR, CYF, DOOR, CYF + T, ZP + 7.2, ZC)                        # over the door
K.box('trim', -DOOR - 0.55, CYF - 0.12, DOOR + 0.55, CYF + 0.02, ZP + 6.95, ZP + 7.8)     # the lintel
for sx in (-1, 1):
    K.box('trim', sx * DOOR, CYF - 0.12, sx * (DOOR + 0.45), CYF + 0.02, ZP, ZP + 6.95)    # the doorposts
K.box('trim', -DOOR - 0.2, CYF + T - 0.2, DOOR + 0.2, CYF + T - 0.02, ZP, ZP + 0.18)       # the threshold
K.box('stone', CX0 + T, CYF + T, CX1 - T, CYB - T, ZP, ZP + 0.25)                        # the cella's floor
for x in [CX0 + 0.35 + 2.0 * i for i in range(7)]:                                        # the uprights of cut stone
    for y0 in (CYF - 0.04, CYB - 0.02):
        if abs(x) < DOOR + 0.6 and y0 < CYF:
            continue
        K.box('stone', x - 0.35, y0, x + 0.35, y0 + 0.06, ZP, ZC - (0.6 if y0 > CYF and abs(x) > 6 else 0.0))
for y in [CYF + 1.2 + 2.0 * i for i in range(5)]:
    for sx in (-1, 1):
        K.box('stone', sx * CX1 - 0.02 * sx, y - 0.35, sx * (CX1 + 0.04), y + 0.35, ZP, ZC - 0.6)
for x in (-3.2, 0.0, 3.2):                                                                # the niches of Jupiter, Juno and Minerva
    K.box('shade', x - 0.9, CYB - T - 0.02, x + 0.9, CYB - T + 0.35, ZP + 1.6, ZP + 5.4)
    K.box('trim', x - 1.1, CYB - T - 0.08, x + 1.1, CYB - T + 0.02, ZP + 1.35, ZP + 1.6)
K.band('trim', [(CX0, CYF), (CX1, CYF), (CX1, CYB), (CX0, CYB)], ZC - 0.95, ZC - 0.6, 0.12)

# ------------------------------------------------------------------ the square, the ruins round about, olive trees, people
slab('square', M['dgPave'], [PL.xy(x, y) for x, y in ((-12.0, -23.0), (12.0, -23.0), (12.0, SY0 + 0.2), (-12.0, SY0 + 0.2))], G - 0.002, G + 0.0012, margin=0.006)
for k in range(26):
    a = rng.uniform(0, 2 * math.pi)
    d = rng.uniform(14.0, 21.0)
    x, y = d * math.cos(a), d * math.sin(a) + 1.0
    if PL.r(x, y) > PL.reach - 1.6 or (abs(x) < 12.5 and y < -12.0) or (abs(x) < PX + 2.0 and y > -14.0):
        continue
    ang = rng.choice((0.0, math.pi / 2))
    length = rng.uniform(2.0, 5.0)
    K.turned_box('ruin', x, y, length, 0.9, -0.2, rng.uniform(0.4, 1.8), ang)
for x, y in ((-12.8, -10.0), (-12.8, -6.5), (12.8, -10.0), (12.8, -6.5), (-12.8, -3.0), (12.8, -3.0)):          # the stumps of the square's portico
    if PL.r(x, y) < PL.reach - 1.2:
        K.box('ruin', x - 0.5, y - 0.5, x + 0.5, y + 0.5, -0.2, 0.5)
        fluted(x, y, 0.5, 0.5 + rng.choice((0.8, 1.6, 2.6)), 0.32, flutes=14)
LEAVES = []
for k, (x, y) in enumerate(((-12.6, 6.5), (12.8, 7.5), (-10.5, 12.5), (10.0, 13.0))):
    if PL.r(x, y) + 2.6 < PL.reach - 0.6:
        tube(f'olive{k}', M['trunk'], [PL.p(x, y, -0.2), PL.p(x + 0.35, y, 1.6), PL.p(x - 0.3, y + 0.3, 2.8)], 0.38 * S)
        for j in range(12):
            a = rng.uniform(0.0, 6.283)
            dd = rng.uniform(0.0, 1.9)
            LEAVES.append((PL.p(x + dd * math.cos(a), y + dd * math.sin(a), 3.4 + rng.uniform(-0.5, 0.6)).to_tuple(), rng.uniform(0.9, 1.25) * S, 0.75))
blob_cloud('olives', M['dgOlive'], LEAVES, subdivisions=3)
K.people([(rng.uniform(-8.0, 8.0), rng.uniform(-21.0, -15.0)) for _ in range(7)] + [(rng.uniform(-4.0, 4.0), rng.uniform(-4.2, -2.0), ZP + 0.12) for _ in range(3)],
         PL.people_scale(), seed=166)

K.build({'stone': M['dgStone'], 'rubble': M['dgRubble'], 'trim': M['dgTrim'], 'shaft': M['dgShaft'], 'ruin': M['dgRuin'], 'shade': M['dgShade']})

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('dougga')
