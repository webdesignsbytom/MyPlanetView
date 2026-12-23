# The Appian Way in the high-quality look (hq.py, parts.py), laid out in metres, the tomb drawn smaller
# than it is. A straight stretch of the Via Appia Antica paved with its big polygonal blocks of dark
# basalt, cambered, between kerbstones and the raised footways of beaten earth; beside it the Tomb of
# Caecilia Metella: its square podium of rough Roman concrete with some of its travertine facing left,
# the great round drum of travertine blocks, the white marble frieze of ox skulls and hanging garlands
# with little rosettes above, the cornice, the inscription panel turned to the road, and on top the
# medieval battlements of the Caetani castle in darker tufa; along the road the ruins of other tombs:
# cores of concrete stepped and broken, a round tomb's stump, a brick wall set with marble fragments
# and inscriptions, column stumps and two sarcophagi; umbrella pines and cypresses, the dry grass of
# the Campagna, and a few walkers.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P appian-way.py -- appian-way-1024.png 1024 appian-way.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.06, origin=(0.0, 0.0))
S = PL.S
M['apGrass'] = material('apGrass', '#a3b062', 0.92, vary='#95a359', vary_scale=18, bump=0.5, bump_scale=400)
M['apDry'] = material('apDry', '#c2b97a', 0.95, vary='#b5ac6e', vary_scale=24, bump=0.5, bump_scale=400)
M['apBasalt'] = cavity(rubble('apBasalt', '#77746d', '#34322b', 5.0, 5.0, S, vary='#55524c', joint=0.06), 0.02, 0.6)
M['apFoot'] = material('apFoot', '#bba886', 0.95, vary='#ad9a79', vary_scale=40, bump=0.7, bump_scale=600)
M['apSoil'] = material('apSoil', '#8c6f51', 0.95, vary='#7f6449', vary_scale=30, bump=0.5, bump_scale=300)
M['apBasaltSide'] = material('apBasaltSide', '#67645d', 0.9)     # the paving's basalt, plain and matte, where the road wraps over the edge
M['apKerb'] = cavity(material('apKerb', '#5f5b55', 0.85, vary='#6e6a62', vary_scale=40, bump=0.6, bump_scale=200), 0.02, 0.6)
M['apConcrete'] = cavity(rubble('apConcrete', '#a09482', '#7d7163', 0.35, 0.25, S, vary='#8c806f'), 0.04, 0.45)
M['apBrick'] = cavity(rubble('apBrick', '#a3836b', '#d6cab0', 2.0, 0.3, S, vary='#927460', joint=0.1), 0.03, 0.5)
M['apTrav'] = cavity(ashlar('apTrav', '#e4d9c1', '#f3ede0', '#d5c8ab', 1.4, 0.6, S), 0.03, 0.5)
M['apMarble'] = cavity(material('apMarble', '#f3f0e9', 0.5, vary='#e6e2d8', vary_scale=10, bump=0.2, bump_scale=200), 0.03, 0.55)
M['apTufa'] = cavity(rubble('apTufa', '#8f7e69', '#6f6252', 2.4, 1.5, S, vary='#a18f78'), 0.03, 0.5)
M['apLetters'] = material('apLetters', '#9c968c', 0.8)
M['apPine'] = material('apPine', '#3f6b35', 0.85, vary='#4b7a3f', vary_scale=10, bump=0.4, bump_scale=120)
M['apCypress'] = material('apCypress', '#2f5733', 0.85, vary='#386339', vary_scale=14, bump=0.5, bump_scale=160)
M['apBark'] = material('apBark', '#6b4e38', 0.85)
RX = -5.0                                          # the road's middle line, along y
LANE, FOOT = 2.2, 3.5                              # the half widths of the paving and of the road with its footways
TX, TY, TR = 10.0, 3.5, 8.0                        # the tomb's drum: its middle and radius
POD = 3.0                                          # the podium's top
DRUM = POD + 6.0                                   # the drum's top, under the frieze
FRIEZE = DRUM + 1.1
A_INS = math.radians(205.0)                        # where the inscription looks, towards the road


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def ground(mx, my):
    """The Campagna, a little uneven, and the road: its paving cambered between the raised footways."""
    u = abs(mx - RX)
    field = 0.05 + 0.12 * math.sin(0.23 * mx + 0.6) * math.sin(0.19 * my + 1.3) * smooth((u - FOOT - 1.0) / 2.0)
    road = 0.18 + 0.1 * (1.0 - (u / LANE) ** 2) if u < LANE else 0.22
    h = field + (road - 0.05) * smooth((FOOT + 0.15 - u) / 0.3)
    return h * (1.0 - smooth((math.hypot(mx, my) - PL.reach + 3.5) / 2.9))     # eased to the turf's top before the rim


patch_rnd = random.Random(31)
PATCHES = []
while len(PATCHES) < 28:
    PATCHES.append((patch_rnd.uniform(-22.0, 22.0), patch_rnd.uniform(-22.0, 22.0), patch_rnd.uniform(1.2, 3.0), patch_rnd.uniform(0.0, 6.3)))


def in_patch(mx, my):
    """Whether a point of the grass lies in one of its ragged patches of dry grass."""
    for px, py, r, ph in PATCHES:
        dx, dy = mx - px, my - py
        a = math.atan2(dy, dx)
        if math.hypot(dx, dy) < r * (1.0 + 0.25 * math.sin(3.0 * a + ph) + 0.12 * math.sin(5.0 * a + 2.0 * ph)):
            return True
    return False


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    u = abs(mx - RX)
    if u < LANE:
        return 2
    if u < FOOT and z / S > 0.12:
        return 3
    if nz < 0.6:
        return 4
    return 1 if in_patch(mx, my) else 0


NAMES = ['apGrass', 'apDry', 'apBasalt', 'apFoot', 'apSoil', 'apBasaltSide']
land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M[n] for n in NAMES], pick, rings=320, segs=960,
                   side_as={2: 5})     # the top wraps over the edge, the road's paving as one plain band
BEFORE = set(bpy.data.objects)
K = Kit(PL)
rnd = random.Random(2312)

# ------------------------------------------------------------------ the road's kerbstones
for side in (-1, 1):
    y = -PL.reach
    while y < PL.reach:
        step = rnd.uniform(0.9, 1.4)
        x0 = RX + side * LANE
        if math.hypot(x0, y) > PL.reach - 1.2 or math.hypot(x0, y + step) > PL.reach - 1.2:     # the kerbs end before the rim, the road lying flat over it
            y += step
            continue
        K.clipped('kerb', [(x0, y + 0.04), (x0 + side * 0.4, y + 0.04), (x0 + side * 0.4, y + step - 0.04), (x0, y + step - 0.04)], 0.0, 0.38)
        y += step

# ------------------------------------------------------------------ the Tomb of Caecilia Metella
K.box('concrete', TX - 9.0, TY - 9.0, TX + 9.0, TY + 9.0, -0.3, POD)
for x0, x1, z1 in ((TX - 9.15, TX - 5.6, 2.6), (TX - 4.2, TX - 1.9, 1.4), (TX + 1.2, TX + 4.9, 2.2), (TX + 6.4, TX + 9.15, 2.8)):
    K.box('trav', x0, TY - 9.15, x1, TY - 8.7, -0.3, z1)
for y0, y1, z1 in ((TY - 9.15, TY - 5.0, 2.4), (TY - 2.6, TY + 1.0, 1.6), (TY + 3.5, TY + 9.15, 2.7)):
    K.box('trav', TX - 9.15, y0, TX - 8.7, y1, -0.3, z1)
cylinder('drum', M['apTrav'], TR * S, (DRUM - POD + 0.2) * S, PL.p(TX, TY, POD - 0.2).to_tuple(), segs=72)
annulus('drumFoot', M['apTrav'], (TR + 0.25) * S, (TR - 0.3) * S, PL.p(0, 0, POD - 0.1).z, PL.p(0, 0, POD + 0.5).z, segs=72, center=PL.xy(TX, TY))
annulus('friezeSill', M['apMarble'], (TR + 0.15) * S, (TR - 0.3) * S, PL.p(0, 0, DRUM - 0.2).z, PL.p(0, 0, DRUM).z, segs=72, center=PL.xy(TX, TY))
annulus('frieze', M['apMarble'], (TR + 0.05) * S, (TR - 0.3) * S, PL.p(0, 0, DRUM).z, PL.p(0, 0, FRIEZE).z, segs=72, center=PL.xy(TX, TY))
annulus('cornice', M['apMarble'], (TR + 0.4) * S, (TR - 0.3) * S, PL.p(0, 0, FRIEZE).z, PL.p(0, 0, FRIEZE + 0.4).z, segs=72, center=PL.xy(TX, TY))
for k in range(24):
    a0, a1 = 2 * math.pi * k / 24, 2 * math.pi * (k + 1) / 24
    K.blob('marble', TX + (TR + 0.12) * math.cos(a0), TY + (TR + 0.12) * math.sin(a0), DRUM + 0.55, 0.3, 1.3)
    sag = [(a0 + (a1 - a0) * t, DRUM + 0.78 - 0.38 * math.sin(math.pi * t)) for t in (0.14, 0.32, 0.5, 0.68, 0.86)]
    tube(f'garland{k}', M['apMarble'], [PL.p(TX + (TR + 0.14) * math.cos(a), TY + (TR + 0.14) * math.sin(a), z).to_tuple() for a, z in sag], 0.11 * S)
    am = (a0 + a1) / 2
    K.blob('marble', TX + (TR + 0.1) * math.cos(am), TY + (TR + 0.1) * math.sin(am), DRUM + 0.85, 0.15, 0.9)
annulus('battlementWall', M['apTufa'], (TR - 0.25) * S, (TR - 0.9) * S, PL.p(0, 0, FRIEZE + 0.3).z, PL.p(0, 0, FRIEZE + 1.4).z, segs=64, center=PL.xy(TX, TY))
K.merlons([(TX + (TR - 0.58) * math.cos(2 * math.pi * k / 22), TY + (TR - 0.58) * math.sin(2 * math.pi * k / 22)) for k in range(22)], FRIEZE + 1.4,
          w=1.1, h=1.2, step=2.0, depth=0.62, role='tufa')
cylinder('drumTop', M['apGrass'], (TR - 0.85) * S, 0.2 * S, PL.p(TX, TY, FRIEZE + 0.6).to_tuple(), segs=48)
NX, NY = math.cos(A_INS), math.sin(A_INS)
K.turned_box('marble', TX + (TR + 0.1) * NX, TY + (TR + 0.1) * NY, 4.6, 0.32, POD + 3.0, POD + 4.9, A_INS + math.pi / 2)
K.turned_box('marble', TX + (TR + 0.2) * NX, TY + (TR + 0.2) * NY, 4.2, 0.3, POD + 3.2, POD + 4.7, A_INS + math.pi / 2)
FACE = TR + 0.35
for z0, half in ((POD + 4.05, 1.75), (POD + 3.5, 1.35)):
    u = -half
    while u < half - 0.15:
        w = rnd.uniform(0.09, 0.16)
        K.relief('letters', TX + FACE * NX, TY + FACE * NY, NX, NY, 0.0, 0.02, [(u, z0), (u + w, z0), (u + w, z0 + 0.24), (u, z0 + 0.24)])
        u += w + rnd.choice((0.06, 0.06, 0.06, 0.22))

# ------------------------------------------------------------------ the ruins along the road


def core(x, y, w, d, h, seed):
    """A tomb's concrete core, broken and stepped, with a few travertine blocks left at its foot."""
    r = random.Random(seed)
    K.box('concrete', x - w / 2, y - d / 2, x + w / 2, y + d / 2, -0.3, h * r.uniform(0.55, 0.7))
    K.box('concrete', x - w / 2 + r.uniform(0.2, 0.6), y - d / 2 + r.uniform(0.2, 0.6), x + w / 2 - r.uniform(0.2, 0.9), y + d / 2 - r.uniform(0.2, 0.7),
          -0.3, h)
    K.box('concrete', x - w / 2 + 0.3, y - d / 2 - 0.1, x - w / 2 + 0.3 + w * r.uniform(0.3, 0.5), y - d / 2 + 0.6, -0.3,
          h * r.uniform(0.75, 0.9))
    for k in range(3):
        bx = x - w / 2 + (k + 0.5) * w / 3
        K.box('trav', bx - w / 8, y - d / 2 - 0.25, bx + w / 8, y - d / 2 + 0.2, -0.2, r.uniform(0.4, 0.9))


core(-13.5, 8.5, 4.2, 4.0, 5.0, 1)
core(4.5, -12.5, 3.4, 3.2, 3.6, 2)
core(-1.0, 17.5, 3.6, 3.4, 4.4, 3)
core(13.5, -12.5, 3.0, 2.8, 2.4, 4)
cylinder('roundTomb', M['apConcrete'], 2.2 * S, 2.6 * S, PL.p(-12.8, -5.0, -0.3).to_tuple(), segs=32)
annulus('roundTombRing', M['apBrick'], 2.35 * S, 1.6 * S, PL.p(0, 0, -0.3).z, PL.p(0, 0, 1.6).z, segs=32, center=PL.xy(-12.8, -5.0))
K.box('concrete', -11.8, -15.0, -9.0, -12.2, -0.3, 1.2)
cylinder('stump0', M['apMarble'], 0.32 * S, 1.6 * S, PL.p(-10.4, -13.6, 1.2).to_tuple(), segs=16)
K.box('brick', -1.2, -15.5, -0.6, -9.5, -0.3, 2.7)
K.box('brick', -1.3, -15.6, -0.5, -9.4, 2.55, 2.85)
for y0, y1, z0, z1 in ((-15.1, -13.9, 0.9, 2.2), (-13.5, -12.3, 1.5, 2.4), (-13.3, -12.5, 0.4, 1.2), (-11.9, -10.0, 1.0, 1.8), (-11.7, -10.3, 0.3, 0.7)):
    K.relief('marble', -1.2, (y0 + y1) / 2, -1.0, 0.0, 0.0, 0.12, [(-(y1 - y0) / 2, z0), ((y1 - y0) / 2, z0), ((y1 - y0) / 2, z1), (-(y1 - y0) / 2, z1)])
for y0, z0 in ((-13.4, 1.7), (-13.4, 2.0), (-11.6, 1.2), (-11.6, 1.45)):
    K.relief('letters', -1.32, y0 + 0.55, -1.0, 0.0, 0.0, 0.02, [(-0.45, z0), (0.45, z0), (0.45, z0 + 0.12), (-0.45, z0 + 0.12)])
for k, (x, y, h) in enumerate(((-0.9, -6.5, 1.9), (-0.9, -4.0, 1.3), (-0.8, 15.0, 1.7))):
    K.box('trav', x - 0.45, y - 0.45, x + 0.45, y + 0.45, -0.2, 0.45)
    cylinder(f'stump{k + 1}', M['apMarble'], 0.3 * S, (h - 0.45) * S, PL.p(x, y, 0.45).to_tuple(), segs=16)
K.box('marble', 10.6, -16.6, 12.8, -15.7, -0.2, 0.85)
K.box('marble', 10.5, -16.7, 12.9, -15.6, 0.85, 1.15)
K.box('marble', 1.6, -16.2, 3.8, -15.3, -0.2, 0.85)
K.box('marble', 1.5, -16.3, 3.9, -15.2, 0.85, 1.15)

# ------------------------------------------------------------------ umbrella pines, cypresses, walkers


def pine(k, x, y, h, cr):
    """An umbrella pine: a tall leaning trunk and a broad flat crown h metres up, cr across."""
    lx, ly = rnd.uniform(-1.2, 1.2), rnd.uniform(-1.2, 1.2)
    tube(f'pineTrunk{k}', M['apBark'], [PL.p(x, y, -0.2).to_tuple(), PL.p(x + 0.3 * lx, y + 0.3 * ly, 0.5 * h).to_tuple(),
                                         PL.p(x + lx, y + ly, h - 0.4).to_tuple()], 0.32 * S)
    CROWNS.append((PL.p(x + lx, y + ly, h + 0.4), cr * 0.3 * S, 0.45))
    for j in range(11):
        a, d = 2 * math.pi * j / 11 + rnd.uniform(-0.2, 0.2), cr * rnd.uniform(0.2, 0.34)
        CROWNS.append((PL.p(x + lx + d * math.cos(a), y + ly + d * math.sin(a), h + rnd.uniform(-0.2, 0.4)), cr * rnd.uniform(0.16, 0.21) * S, 0.42))


CROWNS = []
for k, (x, y, h, cr) in enumerate(((-15.5, 4.0, 11.5, 9.0), (-11.5, 14.0, 12.0, 8.5), (4.0, 17.5, 12.5, 9.0), (13.5, 12.5, 11.0, 8.0))):
    pine(k, x, y, h, cr)
blob_cloud('pineCrowns', M['apPine'], CROWNS, subdivisions=2)
for k, (x, y) in enumerate(((-9.4, -9.5), (-9.2, 4.5), (-9.5, 12.5), (-0.6, 11.5), (-0.7, -18.0), (19.0, -6.0))):
    hgt = rnd.uniform(7.5, 9.5)
    prof = ((0.0, 0.0), (0.5, 0.03), (0.95, 0.18), (0.9, 0.5), (0.62, 0.75), (0.25, 0.94), (0.0, 1.0))
    lathe(f'cypress{k}', M['apCypress'], [(r * S, z * hgt * S) for r, z in prof], PL.p(x, y, 0.0).to_tuple(), segs=16, smooth=True)
SPOTS = [(RX - 0.9, -9.0, 0.25), (RX + 0.8, -2.5, 0.25), (RX - 0.4, 6.5, 0.25), (RX + 1.1, 14.0, 0.25), (-0.4, -8.0, ground(-0.4, -8.0))]
K.people(SPOTS, PL.people_scale(1.0), seed=2312)
K.build({'kerb': M['apKerb'], 'concrete': M['apConcrete'], 'trav': M['apTrav'], 'marble': M['apMarble'], 'tufa': M['apTufa'], 'letters': M['apLetters'],
         'brick': M['apBrick']})

# turned so the road runs off towards the back and the tomb looks towards the camera
R = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('appian-way')
