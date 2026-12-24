# The Lower German Limes at Xanten (Germany) in the high-quality look (hq.py, parts.py, scenery.py), laid
# out in metres: the Harbour Temple of Colonia Ulpia Traiana as the Archaeological Park has rebuilt it.
# Its tall podium in ashlar, the moulded base and crown running round it and its two cheeks, the broad
# stair between them up to the pronaos; on the podium the six-by-nine columns of its peristyle, three of
# them stood again at the front corner to their full height, Attic bases, shafts plain in their lower
# third and fluted above, Corinthian capitals with their acanthus, volutes and abaci, carrying the corner
# of the entablature: the three fasciae of the architrave, the frieze, the dentils, the modillions under
# the corona and the sima; the other columns' bases and broken drums; the cella's foundations; the lawn
# of the park round it with the gravel walk to the stair, groups of trees behind, visitors.
# Run: blender -b --factory-startup -P lower-german-limes.py -- lower-german-limes-1024.png 1024 lower-german-limes.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood

setup(base=False)
PL = Plan(0.056, origin=(0.0, -0.9))
S = PL.S
rng = random.Random(1281)

M['lgAshlar'] = cavity(ashlar('lgAshlar', '#cbb595', '#b49d7c', '#c4ad8c', 1.9, 0.8, S), 0.02, 0.6)       # the podium in warm sandstone
M['lgPodTrim'] = cavity(material('lgPodTrim', '#d2bd9d', 0.65, vary='#c6b190', vary_scale=40, bump=0.08, bump_scale=300), 0.02, 0.55)
M['lgTrim'] = cavity(material('lgTrim', '#e2dccf', 0.6, vary='#d6cfc1', vary_scale=40, bump=0.08, bump_scale=300), 0.02, 0.55)
M['lgColumn'] = cavity(material('lgColumn', '#e7e1d5', 0.55, vary='#dbd4c7', vary_scale=50, bump=0.06, bump_scale=300), 0.015, 0.55)
M['lgPave'] = cavity(ashlar('lgPave', '#cdb898', '#c3ad8c', '#c8b292', 3.2, 2.4, S), 0.02, 0.6)          # big slabs, faint joints
M['lgRuin'] = cavity(material('lgRuin', '#a89c88', 0.85, vary='#aca391', vary_scale=20, bump=0.35, bump_scale=120), 0.02, 0.5)
M['lgLawn'] = material('lgLawn', '#6c9e45', 0.9, vary='#7aab50', vary_scale=4, bump=0.35, bump_scale=200)
M['lgGravel'] = material('lgGravel', '#c9bea6', 0.95, vary='#b9ae96', vary_scale=40, bump=0.35, bump_scale=400)

K = Kit(PL)
LEAVES = []                     # acanthus blobs on the capitals


def P(x, y, z=0.0):
    return PL.p(x, y, z)


# ------------------------------------------------------------------ the plan
X0, X1 = -12.8, 12.8            # the podium's sides
Y0, Y1 = -15.5, 20.0            # its front (the pronaos) and back
YS = Y0 - 5.6                   # the stair's foot and the cheeks' fronts
XS = 8.95                       # the stair's half width
ZP = 3.3                        # the podium's top
SE = 1.3                        # the columns and entablature drawn 1.3 times life, so they rise in the tile
CR = 0.56 * SE                  # a column's radius at its foot
HC = 11.0 * SE                  # a column's height, base to abacus
COLS_X = (-9.75, -5.85, -1.95, 1.95, 5.85, 9.75)
YF = Y0 + 1.6                   # the front row's axis
COLS_Y = [YF + (Y1 - 1.6 - YF) * k / 8 for k in range(9)]
STOOD = [(-9.75, YF), (-5.85, YF), (-9.75, COLS_Y[1])]      # the three columns stood again, at the front corner
OUTLINE = [(X0, Y1), (X0, YS), (-XS, YS), (-XS, Y0), (XS, Y0), (XS, YS), (X1, YS), (X1, Y1)]


# ------------------------------------------------------------------ the podium: its moulded base and crown round the body and the cheeks
for out, z0, z1, role in ((0.5, -0.3, 0.26, 'ptrim'), (0.34, 0.25, 0.52, 'ptrim'), (0.18, 0.51, 0.72, 'ptrim'), (0.0, 0.71, 2.71, 'ashlar'),
                          (0.14, 2.7, 2.9, 'ptrim'), (0.3, 2.89, 3.1, 'ptrim'), (0.44, 3.09, ZP, 'pave')):
    K.solid(role, offset_outline(OUTLINE, out), z0, z1)
STEPS = 11
RUN = (Y0 + 0.3 - YS) / STEPS
for k in range(STEPS):                                         # the stair: each step's block, its tread's nosing casting a line on the riser below
    y, z = YS + RUN * k, ZP * (k + 1) / STEPS - 0.01
    K.box('ptrim', -XS - 0.05, y, XS + 0.05, Y0 + 0.3, -0.3 if k == 0 else z - ZP / STEPS - 0.02, z)
    K.box('ptrim', -XS - 0.04, y - 0.07, XS + 0.04, y + 0.12, z - 0.07, z + 0.012)


# ------------------------------------------------------------------ the columns
def loop(bm, x, y, z, r, n, star=0.0):
    """A ring of n verts; star > 0 sets every other one in (the flutes)."""
    return [bm.verts.new(P(x + r * (1.0 - (star if k % 2 else 0.0)) * math.cos(2 * math.pi * k / n),
                           y + r * (1.0 - (star if k % 2 else 0.0)) * math.sin(2 * math.pi * k / n), z)) for k in range(n)]


def frustum(role, x, y, z0, z1, r0, r1, n=32):
    bm = K.bm(role)
    add_prism(bm, loop(bm, x, y, z0, r0, n), loop(bm, x, y, z1, r1, n))


def attic_base(x, y, z, r):
    """The plinth, the lower torus, the scotia and the upper torus."""
    K.box('column', x - 1.3 * r, y - 1.3 * r, x + 1.3 * r, y + 1.3 * r, z, z + 0.3 * r)
    frustum('column', x, y, z + 0.29 * r, z + 0.58 * r, 1.27 * r, 1.2 * r)
    frustum('column', x, y, z + 0.57 * r, z + 0.74 * r, 1.04 * r, 1.02 * r)
    frustum('column', x, y, z + 0.73 * r, z + 0.92 * r, 1.14 * r, 1.07 * r)


def shaft(x, y, z0, h, r):
    """The shaft tapering as it rises: its lower third plain, the rest fluted, the flutes cut deep so they read."""
    bm = K.bm('column')
    n, rows = 40, 6
    zl = z0 + h / 3.0

    def rad(z):
        return r * (1.0 - 0.14 * (z - z0) / h)

    rings = [loop(bm, x, y, z0, rad(z0), n), loop(bm, x, y, zl, rad(zl), n)]
    rings += [loop(bm, x, y, z, rad(z), n, 0.13) for z in [zl + (z0 + h - zl) * i / rows for i in range(1, rows + 1)]]
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))


def corinthian(x, y, z, r, h):
    """The capital: its astragal, the bell with two rows of acanthus, the volutes at the corners and the
    concave-sided abacus with its fleuron."""
    frustum('column', x, y, z - 0.05, z + 0.12, 1.06 * r, 1.06 * r)
    frustum('column', x, y, z + 0.1, z + 0.84 * h, 0.94 * r, 1.22 * r)
    for zz, rr, ph in ((0.27, 1.06, 0.0), (0.56, 1.2, math.pi / 8)):
        for k in range(8):
            a = ph + 2 * math.pi * k / 8
            LEAVES.append((P(x + rr * r * math.cos(a), y + rr * r * math.sin(a), z + zz * h), 0.42 * r * S, 1.7))
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        LEAVES.append((P(x + 1.4 * r * math.cos(a), y + 1.4 * r * math.sin(a), z + 0.76 * h), 0.36 * r * S, 1.0))
        LEAVES.append((P(x + 1.12 * r * math.cos(a + math.pi / 4), y + 1.12 * r * math.sin(a + math.pi / 4), z + 0.82 * h), 0.2 * r * S, 1.0))
    c, w = 1.5 * r, 1.12 * r
    abacus = []
    for k in range(4):                                         # concave sides between the four horns
        a0 = math.pi / 4 + math.pi / 2 * k
        for j in range(7):
            t = j / 6
            a = a0 + math.pi / 2 * t
            rad = c - (c - w) * math.sin(math.pi * t)
            abacus.append((x + rad * math.cos(a), y + rad * math.sin(a)))
    K.solid('column', abacus, z + 0.83 * h, z + h)


def column(x, y, z0, h, r):
    hb, hc = 0.92 * r, 2.3 * r
    attic_base(x, y, z0, r)
    shaft(x, y, z0 + hb - 0.01, h - hb - hc + 0.02, r)
    corinthian(x, y, z0 + h - hc, r * 0.86, hc)


def stump(x, y, z0, r, h):
    """A column's base and the broken drums left on it."""
    attic_base(x, y, z0, r)
    if h > 0.0:
        frustum('ruin', x, y, z0 + 0.91 * r, z0 + 0.92 * r + h, r, r * (1.0 - 0.02 * h), n=24)
        for _ in range(3):                                     # a broken top: a few chips
            a = rng.uniform(0, 2 * math.pi)
            K.blob('ruin', x + 0.45 * r * math.cos(a), y + 0.45 * r * math.sin(a), z0 + 0.92 * r + h, 0.38 * r, 0.45)


for x in COLS_X:
    for y in COLS_Y:
        if abs(x) < 9.0 and COLS_Y[0] < y < COLS_Y[-1]:
            continue                                           # the peristyle only: inside it is the cella
        if (x, y) in STOOD:
            column(x, y, ZP, HC, CR)
        else:
            stump(x, y, ZP, CR, rng.choice((0.0, 0.6, 1.1, 1.8, 2.6, 3.6)))

# the cella's foundations, laid low on the podium, and its door's threshold
CX, CY0, CY1 = 6.3, COLS_Y[1] + 1.4, COLS_Y[-1] - 2.6
for xa, ya, xb, yb in ((-CX, CY0, -CX + 1.2, CY1 - 1.2), (CX - 1.2, CY0, CX, CY1 - 1.2), (-CX, CY1 - 1.2, CX, CY1), (-CX + 1.2, CY0, -1.6, CY0 + 1.2), (1.6, CY0, CX - 1.2, CY0 + 1.2)):
    K.box('ruin', xa, ya, xb, yb, ZP - 0.05, ZP + 0.95)                # low walls, so the cella reads
K.box('ptrim', -1.62, CY0 - 0.1, 1.62, CY0 + 1.3, ZP - 0.05, ZP + 0.18)


# ------------------------------------------------------------------ the entablature over the three columns, round the corner
ZE = ZP + HC                    # the architrave's foot
EB = 0.62 * SE                  # half the architrave's width
XA, XB = COLS_X[0], COLS_X[1] + 1.9        # the front run, cut off past the second column
YA, YB = YF, COLS_Y[1] + 1.9               # the side run


def l_plan(out):
    return offset_outline([(XA - EB, YA - EB), (XB, YA - EB), (XB, YA + EB), (XA + EB, YA + EB), (XA + EB, YB), (XA - EB, YB)], out)


for out, z0, z1 in ((0.0, -0.03, 0.32), (0.06, 0.31, 0.64), (0.12, 0.63, 1.0), (0.17, 0.99, 1.1),     # three fasciae and their moulding
                    (0.06, 1.09, 1.9),                                                             # the frieze
                    (0.2, 1.89, 2.02), (0.95, 2.28, 2.55), (1.08, 2.54, 2.66), (1.0, 2.65, 2.92)):  # the bed moulding, the corona, the sima
    K.solid('trim', l_plan(out * SE), ZE + z0 * SE, ZE + z1 * SE)
K.solid('trim', l_plan(0.3 * SE), ZE + 2.01 * SE, ZE + 2.3 * SE)                  # behind the dentils and modillions
for (ax, ay), (bx, by), (nx, ny) in [((XA - EB, YA - EB), (XB, YA - EB), (0.0, -1.0)), ((XA - EB, YA - EB), (XA - EB, YB), (-1.0, 0.0))]:
    length = math.hypot(bx - ax, by - ay)
    nd, nm = int(length / (0.42 * SE)), int(length / SE)
    for k in range(nd):                                        # the dentils
        t = (k + 0.5) / nd
        x, y = ax + (bx - ax) * t + nx * 0.42 * SE, ay + (by - ay) * t + ny * 0.42 * SE
        hx, hy = (0.11 + 0.06 * abs(nx)) * SE, (0.11 + 0.06 * abs(ny)) * SE
        K.box('trim', x - hx, y - hy, x + hx, y + hy, ZE + 2.0 * SE, ZE + 2.2 * SE)
    for k in range(nm):                                        # the modillions under the corona
        t = (k + 0.5) / nm
        x, y = ax + (bx - ax) * t + nx * 0.62 * SE, ay + (by - ay) * t + ny * 0.62 * SE
        hw, hd = 0.17 * SE, 0.32 * SE
        K.box('trim', x - (hd if nx else hw), y - (hd if ny else hw), x + (hd if nx else hw), y + (hd if ny else hw), ZE + 2.2 * SE, ZE + 2.3 * SE)


# ------------------------------------------------------------------ the ground: the park's lawn, the gravel walk to the stair and round the podium
def ground_pick(z, nz, x, y):
    X, Y = x / S, y / S - 0.9
    if abs(X) < 4.2 and Y < YS + 0.2:
        return 1
    if X0 - 1.3 < X < X1 + 1.3 and YS - 1.3 < Y < Y1 + 1.3:
        return 1
    return 0


ground_tile(lambda x, y: 0.0, [M['lgLawn'], M['lgGravel']], ground_pick, rings=300, segs=900)


def built(x, y, r):
    X, Y, m = x / S, y / S - 0.9, r / S + 0.8
    return (X0 - 2.6 - m < X < X1 + 2.6 + m and YS - 2.6 - m < Y < Y1 + 2.6 + m) or (abs(X) < 4.2 + m and Y < YS)


for (X, Y, rr), seed in (((-19.5, 10.0, 5.0), 31), ((19.5, 8.0, 5.5), 32), ((18.0, -13.0, 3.5), 33)):
    wood(area=(*PL.xy(X, Y), rr * S), kind='broadleaf', size=2.6 * S, cap=14, seed=seed, colours=('#4d8634', '#5c973d', '#41772d'),
         edge=0.25, gaps=0.0, avoid=built)

def stair_z(y):
    return ZP * (int((y - YS) / RUN) + 1) / STEPS


SPOTS = [(-2.5, YS + 1.4, stair_z(YS + 1.4)), (3.0, YS + 3.3, stair_z(YS + 3.3)), (0.5, Y0 + 2.5, ZP), (-7.5, Y0 + 3.0, ZP), (6.0, 2.0, ZP), (-3.0, 9.0, ZP),
         (2.0, YS - 4.0), (-1.5, YS - 7.5), (16.0, -6.0), (-16.5, -12.0), (15.5, YS - 1.0)]
K.people(SPOTS, PL.people_scale(1.3), seed=1281)

K.build({'trim': M['lgTrim'], 'ptrim': M['lgPodTrim'], 'ashlar': M['lgAshlar'], 'pave': M['lgPave'], 'column': M['lgColumn'], 'ruin': M['lgRuin']}, name='hafentempel')
blob_cloud('hafentempelAcanthus', M['lgColumn'], LEAVES, subdivisions=1)
TURN = Matrix.Rotation(math.radians(-24.0), 4, 'Z')        # the temple's front turned to the camera
for ob in bpy.data.objects:
    if ob.type == 'MESH':
        ob.matrix_world = TURN @ ob.matrix_world
render('lower-german-limes')
