# The Roman Theatre of Mérida (Augusta Emerita) in the high-quality look (hq.py), laid out in metres
# along the stage: x along the scaenae frons, y from the seats towards it, the stage facing south-south-
# east as OpenStreetMap's outline of the ruins has it. The scaenae frons in its two storeys of Corinthian
# columns, their shafts in blue-grey marble, their bases, capitals and the entablatures breaking forward
# over each pair in white marble, marble statues standing between the pairs; the curved recess round the
# royal door in the middle and the square recesses round the two guests' doors; the wooden stage and the
# pulpitum's front with its rectangular and curved niches; the orchestra's marble floor, the three low
# steps for the dignitaries' seats and the balteus; the ima cavea's 22 rows of granite seats in six
# wedges with their stairs, the walkway and its doors, the media cavea's rows, the summa cavea's broken
# remains and the outer wall, set into San Albín's slope; the vaulted side passages under the seats'
# ends; behind the stage the porticus post scaenam, its garden inside a ring of columns, some broken,
# with the shrine in the middle; umbrella pines and cypresses, and people. The statues are the scanned
# Madonnina in _sources/madonnina/ (UBICA.srl, CC BY 4.0) and St John of Nepomuk in _sources/nepomuk/
# (CC0), in white marble, standing in for the theatre's Ceres, Pluto and Proserpina.
# Run: blender -b --factory-startup -P merida-theatre.py -- merida-theatre-1024.png 1024 merida-theatre.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *

setup()
rng = random.Random(15)
S = 0.028               # metres to the tile's units
OY = 0.5                # the tile's middle, this far behind the orchestra's
TURN = -75.0            # seen from high on the seats' east side, down to the stage
RC = PLINTH_R * 0.995 / S
PS = 1.7 * S / 0.077    # a person's scale

M['frons'] = cavity(ashlar('frontsWall', '#d8c8aa', '#c2b08f', '#e0d2b7', 0.9, 0.45, S, rough=0.85), 0.02, 0.45)
M['marble'] = cavity(material('emeritaMarble', '#f3efe6', 0.45, vary='#e7e2d6', vary_scale=20, bump=0.05, bump_scale=200), 0.015, 0.5)
M['blue'] = material('emeritaBlueMarble', '#7c8a9a', 0.35, vary='#8d9bac', vary_scale=40, bump=0.04, bump_scale=300)
M['granite'] = cavity(banded(material('caveaGranite', '#c4baa6', 0.85, vary='#b4aa95', vary_scale=24, bump=0.2, bump_scale=200), 'Z', 0.314 / (0.42 * S), strength=0.35), 0.02, 0.45)
M['outer'] = cavity(ashlar('caveaOuterWall', '#b0a591', '#978c78', '#bbb19e', 1.4, 0.7, S, rough=0.88), 0.02, 0.45)
M['wood'] = banded(material('stageWood', '#8c6a46', 0.7, vary='#7b5b3b', vary_scale=30, bump=0.1, bump_scale=300), 'X', 0.314 / (0.3 * S), strength=0.5)
M['orchestra'] = ashlar('orchestraMarble', '#e4dfd4', '#b9b3a7', '#cdd2d6', 1.6, 1.6, S, rough=0.4)
M['gravel'] = material('siteGravel', '#d8c8a4', 0.9, vary='#cab994', vary_scale=30, bump=0.2, bump_scale=400)
M['earth'] = material('albinEarth', '#a98a62', 0.9, vary='#987a54', vary_scale=14, bump=0.4, bump_scale=120)
M['strata'] = banded(material('albinStrata', '#a88a63', 0.9, vary='#957853', vary_scale=10, bump=0.4, bump_scale=100), 'Z', 0.314 / (1.0 * S), strength=0.5)
M['statueMarble'] = material('statueMarble', '#efebe2', 0.55, vary='#e2ddd2', vary_scale=20, bump=0.08, bump_scale=200)
M['dark'] = material('emeritaOpening', '#2a2420', 0.85)
M['door'] = material('emeritaDoor', '#5a4128', 0.7)
M['trunk'] = material('pineTrunk', '#6b4f37', 0.85)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def P(x, y, z):
    return Vector((x * S, (y - OY) * S, G + z * S))


def plan(pts):
    return [(x * S, (y - OY) * S) for x, y in pts]


def middle(x, y):
    """How far (x, y) is from the tile's middle, in metres."""
    return math.hypot(x, y - OY)


# ------------------------------------------------------------------ the ground: San Albín's slope behind the seats
def ground(x, y):
    r = math.hypot(x, y)
    return 4.0 * smooth((-y - 6.0) / 30.0) * smooth((r - 45.8) / 1.2) * smooth((53.5 - r) / 6.0)


def pick(z, nz, x, y):
    X, Y = x / S, y / S + OY
    r = math.hypot(X, Y)
    if nz < 0.55:
        return 1
    if 47.2 < r < 49.8 and Y < 4.0:
        return 2
    return 0


land = terrain('ground', lambda x, y: ground(x / S, y / S + OY) * S + 0.0006, [M['lawn'], M['earth'], M['gravel']], pick, rings=260, segs=1000)
RIM = PLINTH_R * 0.995
bm = bmesh.new()
ring = []
for k in range(721):
    a = 2 * math.pi * k / 720
    x, y = RIM * math.cos(a), RIM * math.sin(a)
    ring.append((x, y, max(0.0, ground(x / S, y / S + OY) * S + 0.0006)))
for (x0, y0, h0), (x1, y1, h1) in zip(ring, ring[1:]):
    if h0 > 0.001 or h1 > 0.001:
        bm.faces.new((bm.verts.new((x0, y0, G)), bm.verts.new((x1, y1, G)), bm.verts.new((x1, y1, G + h1)), bm.verts.new((x0, y0, G + h0))))
rim_cut = finish('rimCut', bm, M['strata'], smooth_sides=False)

BEFORE = set(bpy.data.objects)


def spec(x, y, z, w, h, normal, shape='rect'):
    q = P(x, y, z)
    return (q.x, q.y, q.z, w * S, h * S, normal, shape)


def prism(bm, pts, z0, z1):
    add_prism(bm, [bm.verts.new(P(x, y, z0)) for x, y in pts], [bm.verts.new(P(x, y, z1)) for x, y in pts])


def corners(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def col(bm, x, y, z0, h, r0, r1=None, segs=16):
    """A round shaft (tapering from r0 to r1) standing at (x, y) from z0, into bm."""
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r0 * S, radius2=(r0 if r1 is None else r1) * S,
                          depth=h * S, matrix=Matrix.Translation(P(x, y, z0 + h / 2)))


MARB, BLUE, FRONS, GRAN, OUTER, WOOD, GREY = (bmesh.new() for _ in range(7))
DARK, DOORS = [], []

# ------------------------------------------------------------------ the statues: two scans, their meshes shared
def scan_mesh(folder, cut):
    src = import_model(folder, folder + 'Figure')
    stand_sourced(src, cut=cut, turn=0.0, height=S, z=0.0, mat=M['statueMarble'], report=False)
    me = src.data
    bpy.data.objects.remove(src, do_unlink=True)
    return me


FIGURES = {'nepomuk': scan_mesh('nepomuk', 0.2), 'madonnina': scan_mesh('madonnina', 0.34)}
STATUES = []


def statue(figure, x, y, z, height, facing):
    """A statue `height` metres tall standing at (x, y, z), facing `facing` radians (0 along +x)."""
    ob = bpy.data.objects.new(f'statue{len(STATUES)}', FIGURES[figure])
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(facing + math.pi / 2, 4, 'Z') @ Matrix.Scale(height, 4)
    STATUES.append(ob)


# ------------------------------------------------------------------ the scaenae frons and the stage
FY, FB, FL = 8.0, 15.5, 31.5        # the frons' face, the stage building's back, its half-length
ZS = 1.4                            # the stage floor
EX = 5.5                            # the royal door's curved recess, its radius
HOSP = (14.5, 19.5, 2.6)            # the guests' doors' recesses: from, to (either side), depth


def frons_outline(with_guests):
    pts = [(-FL, FB), (-FL, FY)]
    if with_guests:
        pts += [(-HOSP[1], FY), (-HOSP[1], FY + HOSP[2]), (-HOSP[0], FY + HOSP[2]), (-HOSP[0], FY)]
    pts += [(EX * math.cos(math.pi - math.pi * k / 16), FY + EX * math.sin(math.pi - math.pi * k / 16)) for k in range(17)]
    if with_guests:
        pts += [(HOSP[0], FY), (HOSP[0], FY + HOSP[2]), (HOSP[1], FY + HOSP[2]), (HOSP[1], FY)]
    return pts + [(FL, FY), (FL, FB)]


FT = FY + 2.5                       # the frons wall's back, over the rooms behind it
TOP = [(-FL, FT), (-FL, FY)] + [(EX * math.cos(math.pi - math.pi * k / 16), FY + EX * math.sin(math.pi - math.pi * k / 16)) for k in range(17)] + \
      [(FL, FY), (FL, FT), (6.0, FT)] + [(6.5 * math.cos(a), FY + 6.5 * math.sin(a)) for a in (0.4 + (math.pi - 0.8) * k / 12 for k in range(13))] + [(-6.0, FT)]
prism(FRONS, frons_outline(True), 0.0, 10.8)
prism(FRONS, frons_outline(False), 10.8, 12.0)
prism(FRONS, TOP, 12.0, 15.85)


def cap(front, back, half, r):
    """The entablature's outline: from `front` to `back` along the frons, round the royal door's recess behind."""
    a0 = math.asin((back - FY) / r)
    arc = [(r * math.cos(a), FY + r * math.sin(a)) for a in (a0 + (math.pi - 2 * a0) * k / 12 for k in range(13))]
    return [(-half, back), (-half, front), (half, front), (half, back)] + arc


prism(MARB, cap(FY - 1.2, FT, FL, 6.5), 15.85, 17.0)                                       # the upper entablature
prism(MARB, cap(FY - 1.6, FT + 0.3, FL + 0.6, 6.9), 17.0, 17.5)                           # and its cornice
prism(MARB, corners(-FL, FL, FY - 1.2, FY + 0.01), 9.5, 10.8)                              # the lower entablature, along the wall
prism(WOOD, corners(-HOSP[1], HOSP[1], FY - 0.01, FY + EX + 0.1), 0.0, ZS)                 # the stage floor in the recesses
DOORS.append(spec(0.0, FY + EX, ZS, 3.0, 6.2, (0.0, -1.0), 'round'))                         # the valva regia
for s in (-1, 1):
    DOORS.append(spec(s * (HOSP[0] + HOSP[1]) / 2, FY + HOSP[2], ZS, 2.2, 4.8, (0.0, -1.0), 'round'))
    DARK.append(spec(s * (HOSP[0] + HOSP[1]) / 2, FY + HOSP[2], 11.6, 1.6, 3.0, (0.0, -1.0), 'round'))
DARK.append(spec(0.0, FY + EX, 11.4, 2.4, 3.6, (0.0, -1.0), 'round'))
for x in (-20.0, 0.0, 20.0):                                                                  # the doors behind, to the garden
    DARK.append(spec(x, FB, 0.0, 2.6, 4.4, (0.0, 1.0), 'round'))
for x in (-26.0, -10.0, 10.0, 26.0):
    DARK.append(spec(x, FB, 7.0, 1.4, 2.6, (0.0, 1.0), 'round'))

# the two orders: (podium top, base top, shaft top, capital top, abacus top, base radius, shaft radii, capital radius, abacus)
ORDERS = {1: (3.2, 3.55, 8.5, 9.25, 9.5, 0.6, 0.45, 0.4, 0.62, 1.3), 2: (11.6, 11.85, 15.1, 15.65, 15.85, 0.5, 0.38, 0.34, 0.52, 1.1)}


def order_column(x, y, storey):
    z0, z1, z2, z3, z4, rb, rs0, rs1, rc, ab = ORDERS[storey]
    col(MARB, x, y, z0, z1 - z0, rb, rb * 0.85)
    col(BLUE, x, y, z1, z2 - z1, rs0, rs1)
    col(MARB, x, y, z2, z3 - z2, rs1 * 1.05, rc, segs=12)
    prism(MARB, corners(x - ab / 2, x + ab / 2, y - ab / 2, y + ab / 2), z3, z4)


PAIRS = [7.0, 12.6, 21.4, 29.4]                 # the column pairs' middles either side
for s in (-1, 1):
    for c in PAIRS:
        xc = s * c
        prism(MARB, corners(xc - 1.5, xc + 1.5, FY - 2.2, FY), ZS, 3.0)                     # the lower podium
        prism(MARB, corners(xc - 1.65, xc + 1.65, FY - 2.35, FY), 3.0, 3.2)
        prism(MARB, corners(xc - 1.5, xc + 1.5, FY - 2.2, FY), 9.5, 10.6)                   # the entablature breaking forward
        prism(MARB, corners(xc - 1.7, xc + 1.7, FY - 2.45, FY), 10.6, 10.8)
        prism(MARB, corners(xc - 1.3, xc + 1.3, FY - 1.8, FY), 10.8, 11.6)                  # the upper podium
        prism(MARB, corners(xc - 1.3, xc + 1.3, FY - 1.8, FY), 15.85, 17.0)
        for dx in (-0.8, 0.8):
            order_column(xc + dx, FY - 1.2, 1)
            order_column(xc + dx, FY - 0.95, 2)
    x, y = s * 3.2, FY + 3.2                                                                  # the columns in the royal door's recess
    col(MARB, x, y, ZS, ORDERS[1][0] - ZS, 0.75)
    order_column(x, y, 1)
    prism(MARB, corners(x - 0.8, x + 0.8, y - 0.8, y + 0.8), 9.5, 10.8)
    col(MARB, x, y, 10.8, ORDERS[2][0] - 10.8, 0.65)
    order_column(x, y, 2)
    for x, lower, upper in ((9.8, 'madonnina', 'nepomuk'), (25.4, 'nepomuk', 'madonnina')):  # the statues between the pairs
        prism(MARB, corners(s * x - 0.8, s * x + 0.8, FY - 1.6, FY), ZS, 3.0)
        statue(lower, s * x, FY - 0.8, 3.0, 2.9, -math.pi / 2)
        statue(upper, s * x, FY - 0.6, 10.8, 2.5, -math.pi / 2)

# the stage and the pulpitum's front, its rectangular and curved niches
prism(WOOD, corners(-FL, FL, 1.8, FY), 0.0, ZS)
front = [(-FL, 1.8), (-FL, 0.0)]
for k in range(-5, 6):
    xc = k * 5.4
    if k % 2 == 0:
        front += [(xc + 1.6 * math.cos(math.pi - math.pi * j / 8), 1.6 * math.sin(math.pi - math.pi * j / 8)) for j in range(9)]
    else:
        front += [(xc - 1.3, 0.0), (xc - 1.3, 1.1), (xc + 1.3, 1.1), (xc + 1.3, 0.0)]
front += [(FL, 0.0), (FL, 1.8)]
prism(FRONS, front, 0.0, ZS)
prism(MARB, corners(-FL, FL, -0.15, 1.8), ZS - 0.05, ZS + 0.12)
# the stage building's ends
for s in (-1, 1):
    prism(FRONS, corners(min(s * FL, s * (FL + 5.5)), max(s * FL, s * (FL + 5.5)), 0.0, FB), 0.0, 13.0)
    DARK.append(spec(s * (FL + 5.5), 7.0, 0.0, 2.4, 4.0, (s, 0.0), 'round'))

# ------------------------------------------------------------------ the orchestra, the dignitaries' steps and the cavea
CUT = 3.5               # the seats end this far in front of the stage, over the side passages
R_ORCH = 15.6


def from_angle(r):
    return math.pi + math.asin(min(1.0, CUT / r))


def to_angle(r):
    return 2 * math.pi - math.asin(min(1.0, CUT / r))


def fixed(a):
    return lambda r: a


def gap(a, side):
    """The edge of a stair's 1.2-metre gap at angle a, on its `side` (-1 before it, 1 after)."""
    return lambda r: a + side * 0.6 / r


def band(bm, r0, r1, z0, z1, a0, a1):
    """A curved band of the cavea from radius r0 to r1, between the angles a0(r) and a1(r)."""
    n = max(3, int((a1(r1) - a0(r1)) * r1 / 1.2))
    inner = [(r0 * math.cos(a), r0 * math.sin(a)) for a in (a0(r0) + (a1(r0) - a0(r0)) * k / n for k in range(n + 1))]
    outer = [(r1 * math.cos(a), r1 * math.sin(a)) for a in (a1(r1) - (a1(r1) - a0(r1)) * k / n for k in range(n + 1))]
    prism(bm, inner + outer, z0, z1)


slab('orchestraFloor', M['orchestra'], plan([(R_ORCH * math.cos(math.pi + math.pi * k / 48), R_ORCH * math.sin(math.pi + math.pi * k / 48)) for k in range(49)] + [(R_ORCH, 1.8), (-R_ORCH, 1.8)]),
     G - 0.001, G + 0.06 * S, margin=0.006)
for k in range(3):
    band(MARB, R_ORCH + 1.1 * k, 18.9, 0.0, 0.35 * (k + 1), from_angle, to_angle)
band(MARB, 18.9, 19.3, 0.0, 1.5, from_angle, to_angle)                                     # the balteus

ROW, RISE = 0.78, 0.42
ima = [(19.3 + ROW * k, 1.5 + RISE * (k + 1)) for k in range(22)]
IMA_STAIRS = [math.pi + math.pi * k / 6 for k in range(1, 6)]
MEDIA_STAIRS = [math.pi + math.pi * (2 * k + 1) / 12 for k in range(6)]


def wedges(stairs, r0, r1, z):
    """A row's wedges between the stairs, a gap left for each stair."""
    starts = [from_angle] + [gap(a, 1) for a in stairs]
    ends = [gap(a, -1) for a in stairs] + [to_angle]
    for a0, a1 in zip(starts, ends):
        band(GRAN, r0, r1, 0.0, z, a0, a1)


def stairs(angles, r0, z_below, z):
    for a in angles:
        u, t = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        for ra, rb, top in ((r0, r0 + ROW / 2, (z_below + z) / 2), (r0 + ROW / 2, r0 + ROW, z)):
            prism(OUTER, [(ra * u[0] + w * t[0], ra * u[1] + w * t[1]) for w in (-0.6, 0.6)] + [(rb * u[0] + w * t[0], rb * u[1] + w * t[1]) for w in (0.6, -0.6)], 0.0, top)


below = 1.5
for r0, z in ima:
    wedges(IMA_STAIRS, r0, r0 + ROW, z)
    stairs(IMA_STAIRS, r0, below, z)
    below = z
TOP_IMA = ima[-1][1]
WALK = (ima[-1][0] + ROW, 38.4)
band(GRAN, WALK[0], WALK[1], 0.0, TOP_IMA, from_angle, to_angle)                          # the walkway round the top
band(OUTER, WALK[1], WALK[1] + 0.5, 0.0, 13.0, from_angle, to_angle)                       # the media cavea's wall
for a in [math.pi + math.pi * (k + 0.5) / 6 for k in range(6)]:
    DARK.append(spec(WALK[1] * math.cos(a), WALK[1] * math.sin(a), TOP_IMA, 1.4, 1.9, (-math.cos(a), -math.sin(a)), 'round'))
below = 13.0
for m in range(5):
    r0 = WALK[1] + 0.5 + 0.8 * m
    z = 13.0 + 0.45 * (m + 1)
    wedges(MEDIA_STAIRS, r0, r0 + 0.8, z)
    stairs(MEDIA_STAIRS, r0, below, z)
    below = z
R_SUMMA = WALK[1] + 0.5 + 4.0
band(GRAN, R_SUMMA, 45.0, 0.0, below, from_angle, to_angle)                                # the summa cavea's broken remains
a = from_angle(45.0)
while a < to_angle(45.0) - 0.05:
    step = rng.uniform(0.04, 0.12)
    if rng.random() < 0.55:
        h = rng.uniform(0.3, 1.4)
        band(GRAN, R_SUMMA, R_SUMMA + 1.2, below, below + h * 0.5, fixed(a), fixed(a + step))
        band(GRAN, R_SUMMA + 1.2, 45.0, below, below + h, fixed(a), fixed(a + step))
    a += step + 0.01
band(OUTER, 45.0, 46.6, 0.0, 16.6, from_angle, to_angle)                                   # the outer wall
for k in range(9):
    a = math.pi + math.pi * (k + 0.5) / 9
    x, y = 46.6 * math.cos(a), 46.6 * math.sin(a)
    z = ground(x * 1.02, y * 1.02)
    if z < 9.0:
        DARK.append(spec(x, y, z - 0.2, 2.0, 3.4, (math.cos(a), math.sin(a)), 'round'))
# the vaulted side passages under the seats' ends, the boxes over their mouths
for s in (-1, 1):
    x0, x1 = sorted((s * (R_ORCH - 0.2), s * 46.6))
    prism(OUTER, corners(x0, x1, -CUT, 0.0), 0.0, 7.2)
    prism(MARB, corners(x0, x1, -CUT - 0.2, 0.2), 7.2, 7.5)
    DARK.append(spec(s * (R_ORCH - 0.2), -CUT / 2, 0.0, 2.6, 4.6, (-s, 0.0), 'round'))
    DARK.append(spec(s * 46.6, -CUT / 2, 0.0, 2.6, 4.6, (s, 0.0), 'round'))
    xi = s * (R_ORCH + 2.0)
    prism(MARB, corners(min(xi, xi + s * 4.4), max(xi, xi + s * 4.4), -CUT, -CUT + 0.3), 7.5, 8.6)   # the box's parapet

# ------------------------------------------------------------------ the porticus post scaenam: the garden, the columns round it, the shrine
GX, GY0, GY1 = 28.0, FB, 44.5
slab('portico', M['gravel'], plan(corners(-GX, GX, GY0, GY1)), G - 0.001, G + 0.0014, margin=0.006)
slab('garden', M['lawn'], plan(corners(-GX + 6.0, GX - 6.0, GY0 + 9.0, GY1 - 6.0)), G - 0.001, G + 0.0022, margin=0.006)
for k, pts in enumerate((corners(-1.2, 1.2, GY0 + 9.0, GY1 - 6.0), corners(-GX + 6.0, GX - 6.0, 29.5, 31.9))):
    slab(f'gardenPath{k}', M['gravel'], plan(pts), G - 0.001, G + 0.0026, margin=0.006)
for x0, x1, y0, y1 in ((-GX, -GX + 0.9, GY0, GY1), (GX - 0.9, GX, GY0, GY1), (-GX, GX, GY1 - 0.9, GY1)):
    length = max(x1 - x0, y1 - y0)
    n = int(length / 3.0)
    for k in range(n):
        h = rng.uniform(1.2, 3.2)
        if x1 - x0 > y1 - y0:
            prism(OUTER, corners(x0 + length * k / n, x0 + length * (k + 1) / n, y0, y1), 0.0, h)
        else:
            prism(OUTER, corners(x0, x1, y0 + length * k / n, y0 + length * (k + 1) / n), 0.0, h)
ring_pts = [(x, GY1 - 4.5) for x in range(-24, 25, 4)] + [(x, GY0 + 5.5) for x in range(-24, 25, 4) if abs(x) > 5] + \
           [(sx * 24.0, y) for sx in (-1, 1) for y in range(int(GY0 + 9.5), int(GY1 - 6.0), 4)]
for x, y in ring_pts:
    whole = rng.random() < 0.7
    h = 5.6 if whole else rng.uniform(1.4, 3.6)
    col(MARB, x, y, 0.0, 0.4, 0.55)
    col(GREY, x, y, 0.4, h - 0.4, 0.36, 0.32)
    if whole:
        col(MARB, x, y, h, 0.45, 0.34, 0.5, segs=12)
        prism(MARB, corners(x - 0.55, x + 0.55, y - 0.55, y + 0.55), h + 0.45, h + 0.65)
prism(FRONS, corners(-4.0, 4.0, GY0, GY0 + 4.0), 0.0, 8.0)                               # the shrine for the emperors
prism(MARB, corners(-4.3, 4.3, GY0, GY0 + 4.3), 8.0, 8.5)
DARK.append(spec(0.0, GY0 + 4.0, 0.2, 3.0, 5.0, (0.0, 1.0), 'round'))
statue('nepomuk', 0.0, GY0 + 4.6, 0.5, 2.4, math.pi / 2)
prism(MARB, corners(-0.6, 0.6, GY0 + 4.0, GY0 + 5.2), 0.0, 0.5)

# ------------------------------------------------------------------ everything gathered by material, the openings
finish('marble', MARB, M['marble'], smooth_sides=False)
finish('blueShafts', BLUE, M['blue'], smooth_sides=True)
finish('fronsWall', FRONS, M['frons'], smooth_sides=False)
finish('seats', GRAN, M['granite'], smooth_sides=False)
finish('stairsAndWalls', OUTER, M['outer'], smooth_sides=False)
finish('stage', WOOD, M['wood'], smooth_sides=False)
finish('porticoShafts', GREY, M['outer'], smooth_sides=True)
windows('openings', M['dark'], DARK, depth=0.6 * S)
windows('doors', M['door'], DOORS, depth=0.5 * S)


# ------------------------------------------------------------------ umbrella pines and cypresses round about, people
def pine(name, x, y, h, r):
    z = ground(x, y)
    cylinder(name + 'Trunk', M['trunk'], 0.35 * S, (h - 1.5) * S, P(x, y, z - 0.3), segs=8, r2=0.25 * S)
    lathe(name, M['leafDark'], [(r * S * f, h * S * g) for f, g in ((0.2, 0.62), (0.85, 0.7), (1.0, 0.82), (0.8, 0.95), (0.0, 1.0))], P(x, y, z), segs=20, smooth=True)


for k, (x, y, h, r) in enumerate(((-36.0, 30.0, 11.0, 4.2), (36.0, 30.0, 10.0, 4.0), (-43.0, 18.0, 10.0, 3.8), (44.0, 16.0, 11.0, 4.0))):
    if middle(x, y) < RC - r - 1.0:
        pine(f'pine{k}', x, y, h, r)
for k, (x, y) in enumerate(((-49.5, -10.0), (49.5, -10.0), (-47.0, -20.0), (47.0, -20.0), (-31.0, 41.0), (31.0, 41.0), (41.0, -30.0), (-41.0, -30.0))):
    if middle(x, y) < RC - 2.0:
        cypress(f'cypress{k}', x * S, (y - OY) * S, 10.0 * S, 1.4 * S, z=P(x, y, ground(x, y)).z)
SHIRTS = ('red', 'blue', 'yellow', 'white', 'green')
for k in range(42):
    if k < 10:
        a, r = rng.uniform(math.pi + 0.2, 2 * math.pi - 0.2), rng.uniform(2.0, 13.0)
        x, y, z = r * math.cos(a), r * math.sin(a), 0.06
    elif k < 18:
        x, y, z = rng.uniform(-28.0, 28.0), rng.uniform(2.5, 6.0), ZS
    elif k < 34:
        j = rng.randrange(len(ima))
        a = rng.uniform(from_angle(40.0) + 0.1, to_angle(40.0) - 0.1)
        x, y, z = (ima[j][0] + 0.4) * math.cos(a), (ima[j][0] + 0.4) * math.sin(a), ima[j][1]
    else:
        x, y, z = rng.uniform(-20.0, 20.0), rng.uniform(GY0 + 7.0, GY1 - 3.0), 0.06
    person(f'p{k}', x * S, (y - OY) * S, rng.random() * 6.28, SHIRTS[k % 5], scale=PS, z=G + z * S)

R = Matrix.Rotation(math.radians(TURN), 4, 'Z')
for ob in [land, rim_cut] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('merida-theatre')
