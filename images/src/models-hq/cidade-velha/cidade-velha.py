# Cidade Velha, Cape Verde, in the high-quality look (hq.py, parts.py), laid out in metres: Ribeira Grande's
# square by the sea standing for the old town. The Pelourinho, the white marble pillory of 1520: its
# octagonal steps with their nosings, the moulded pedestal and base, the shaft twisted in six ribs, the
# necking, the Manueline capital with its rows of beads, the octagonal abacus, the crown of eight points
# round a spike with its ball, and the four iron hooks. Behind it the church of Nossa Senhora do Rosário,
# whitewashed with grey stone dressings: plinth, quoins, cornice, the round-arched portal in two orders
# between pilasters under its entablature, up its steps, a side portal, framed windows with sills, the front
# gable rising over the roof with its coping, cross and corner pinnacles, the roof of channelled tiles laid
# in courses with its ridge; its bell tower with quoins and string course, the open belfry of four arches on
# piers with their archivolts and the bells on their yokes, cornice, corner pinnacles and the tiled spire
# with its ball and iron cross. Three of Rua Banana's houses along their cobbled lane: dry basalt rubble (one
# whitewashed on a rubble plinth) with dressed corners, painted doors and open shutters under stone lintels,
# thick thatch in courses with ridge rolls (one between coped stone gables), banana plants with their bunches
# and dry-stone walls. The square of basalt setts with a dark ring round the pillory, its kerb, benches and
# lamps; the black pebble beach with rocks and painted fishing boats (gunwale stripes, thwarts, oars) drawn up
# and afloat; the surf line, a breaking wave and the shallows of the Atlantic; coconut palms with curved
# ringed trunks, feathered fronds and nuts; people. The ground is one piece with the base (ground_tile): the
# sea runs out over the edge.
# Run: blender -b --factory-startup -P cidade-velha.py -- cidade-velha-1024.png 1024 cidade-velha.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(5408)
PL = Plan(0.074, origin=(0.0, 2.0))
S = PL.S

M['cvMarble'] = cavity(material('cvMarble', '#f3f0ea', 0.32, vary='#e6e1d7', vary_scale=12, bump=0.08, bump_scale=240, sss=0.03), 0.015, 0.5)
M['cvWhite'] = cavity(material('cvWhite', '#f4f0e7', 0.85, vary='#e7e1d4', vary_scale=9, bump=0.2, bump_scale=160), 0.02, 0.5)
M['cvDress'] = cavity(material('cvDress', '#8f877b', 0.8, vary='#7e766a', vary_scale=16, bump=0.3, bump_scale=200), 0.02, 0.5)
M['cvDressDark'] = cavity(material('cvDressDark', '#6f685f', 0.82, vary='#625b53', vary_scale=16, bump=0.3, bump_scale=200), 0.02, 0.5)
M['cvTile'] = cavity(banded(material('cvTile', '#bb613e', 0.72, vary='#a65135', vary_scale=9), 'Y', 0.314 / (0.42 * S), strength=0.55, profile='SIN'), 0.02, 0.5)
M['cvRubble'] = cavity(rubble('cvRubble', '#736c62', '#36322e', 0.55, 0.32, S, vary='#8f8679', joint=0.1), 0.03, 0.45)
M['cvThatch'] = cavity(banded(thatch('cvThatch', '#c6a86e', '#8f7347', scale=240.0, streak=12.0), 'Z', 0.314 / (0.42 * S), strength=0.5), 0.03, 0.45)
M['cvDoor'] = banded(material('cvDoor', '#6a4426', 0.6, vary='#5a3820', vary_scale=40), 'X', 0.314 / (0.2 * S), strength=0.4)
M['cvBlue'] = cavity(material('cvBlue', '#3f78a8', 0.6, vary='#376b97', vary_scale=30), 0.02, 0.5)
M['cvGreen'] = cavity(material('cvGreen', '#3f8a62', 0.6, vary='#367a56', vary_scale=30), 0.02, 0.5)
M['cvGlass'] = material('cvGlass', '#3f4c57', 0.3, vary='#4b5a66', vary_scale=4)
M['cvShade'] = material('cvShade', '#2f2925', 0.9)
M['cvWood'] = material('cvWood', '#6b4a2e', 0.7, vary='#5c3f27', vary_scale=30)
M['cvIron'] = material('cvIron', '#34312e', 0.5, metallic=0.6)
M['cvLampGlass'] = material('cvLampGlass', '#f4e7c4', 0.3)
M['cvRock'] = cavity(material('cvRock', '#4d4843', 0.8, vary='#615a52', vary_scale=40, bump=0.4, bump_scale=120), 0.02, 0.5)
# the ground
M['cvSetts'] = ashlar('cvSetts', '#8d857a', '#5f5952', '#7f776c', 0.5, 0.35, S)
M['cvBasalt'] = ashlar('cvBasalt', '#4f4a45', '#36322e', '#5a544d', 0.5, 0.35, S)
M['cvLane'] = masonry('cvLane', '#9a8f80', '#655c52', scale=40.0, rough=0.9, vary='#877c6e')
M['cvEarth'] = material('cvEarth', '#b38f66', 0.95, vary='#a2805c', vary_scale=14, bump=0.4, bump_scale=300)
M['cvScrub'] = material('cvScrub', '#9b9a5a', 0.95, vary='#86894c', vary_scale=40, bump=0.6, bump_scale=300)
M['cvPebbles'] = masonry('cvPebbles', '#5a554e', '#221f1c', scale=48.0, rough=0.6, vary='#7d756a')
M['cvFoam'] = material('cvFoam', '#f4f7f6', 0.4, vary='#d6ebee', vary_scale=40, bump=0.2, bump_scale=200)
M['cvShallow'] = material('cvShallow', '#3eaeb4', 0.06, vary='#52c0c0', vary_scale=5, coat=0.8, bump=0.04, bump_scale=40)
M['cvSea'] = material('cvSea', '#1f7ea3', 0.06, vary='#2a8db0', vary_scale=4, coat=0.8, bump=0.05, bump_scale=40)
# palms, bananas, boats
M['cvTrunk'] = cavity(banded(material('cvTrunk', '#8d7a62', 0.85, vary='#7a6852', vary_scale=30), 'Z', 0.314 / (0.3 * S), strength=0.6), 0.02, 0.6)
M['cvFrond'] = material('cvFrond', '#4f8f36', 0.75, vary='#5f9f42', vary_scale=20, bump=0.2, bump_scale=200)
M['cvFrondLight'] = material('cvFrondLight', '#77a045', 0.78, vary='#86ad4f', vary_scale=20, bump=0.2, bump_scale=200)
M['cvCrown'] = material('cvCrown', '#7c7a4c', 0.7)
M['cvCoco'] = material('cvCoco', '#8a6a2c', 0.6, vary='#6e8a3a', vary_scale=30)
M['cvBanana'] = material('cvBanana', '#6aac3c', 0.7, vary='#7cbc48', vary_scale=20)
M['cvStem'] = material('cvStem', '#7d8a4a', 0.8, vary='#6e7a40', vary_scale=20)
M['cvBunch'] = material('cvBunch', '#a6b843', 0.6)
M['cvBoatBlue'] = cavity(material('cvBoatBlue', '#3b78b8', 0.55, vary='#356fab', vary_scale=30), 0.02, 0.5)
M['cvBoatYellow'] = cavity(material('cvBoatYellow', '#e8b83a', 0.55, vary='#dcab31', vary_scale=30), 0.02, 0.5)
M['cvBoatWhite'] = cavity(material('cvBoatWhite', '#f0ede6', 0.55, vary='#e4e0d6', vary_scale=30), 0.02, 0.5)
M['cvBoatGreen'] = cavity(material('cvBoatGreen', '#3f9a6a', 0.55, vary='#378c5f', vary_scale=30), 0.02, 0.5)
M['cvOar'] = material('cvOar', '#b08a5a', 0.7)

Z0 = 0.06                       # the square's level above the turf
SEA = -0.55                     # the sea's
PF = -7.5                       # the square's front, where the beach begins
PX, PY, F = 7.2, -2.6, 1.65     # the pillory, and how much larger than life it is drawn
LANE = [(-9.6, -7.5), (-9.8, 3.0), (-11.4, 9.0), (-15.5, 12.0)]


def shore(x):
    """Where the pebbles meet the water."""
    return -11.2 + 0.55 * math.sin(x / 3.9 + 0.6) + 0.3 * math.sin(x / 1.7 + 2.0)


def gh(mx, my):
    """The ground in metres: the square, the beach going down to the water."""
    s = shore(mx)
    if my < s:
        return SEA
    if my < PF:
        return SEA + (Z0 - SEA) * sst(s, PF, my)
    return Z0


def lane_d(mx, my):
    best = 1e9
    for (ax, ay), (bx, by) in zip(LANE, LANE[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((mx - ax) * dx + (my - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(mx - ax - dx * t, my - ay - dy * t))
    return best


SETTS, BASALT, LANE_, EARTH, SCRUB, PEBBLES, FOAM, SHALLOW, DEEP = range(9)


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    s = shore(mx)
    if my < s + 0.04:
        d = s - my
        if d < 0.6 + 0.15 * math.sin(mx * 2.3):
            return FOAM
        wave = s - 2.5 - 0.35 * math.sin(mx / 2.2 + 1.3)
        if abs(my - wave) < 0.2 and math.sin(mx * 1.3) + 0.6 * math.sin(mx * 3.1 + 1.0) > -0.4:
            return FOAM
        return SHALLOW if d < 3.8 + 0.6 * math.sin(mx / 3.0) else DEEP
    if my < PF:
        return PEBBLES
    if 4.25 < math.hypot(mx - PX, my - PY) < 4.75:
        return BASALT
    if -8.5 < mx < 13.0 and my < 6.5:
        return SETTS
    if lane_d(mx, my) < 1.3:
        return LANE_
    return SCRUB if math.sin(mx * 0.7 + my * 0.3) + math.sin(mx * 0.23 - my * 0.61 + 2.0) > 0.8 else EARTH


land = ground_tile(lambda x, y: gh(x / S + PL.ox, y / S + PL.oy) * S,
                   [M['cvSetts'], M['cvBasalt'], M['cvLane'], M['cvEarth'], M['cvScrub'], M['cvPebbles'], M['cvFoam'], M['cvShallow'], M['cvSea']],
                   pick, rings=320, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
FRONDS = [bmesh.new(), bmesh.new()]
LEAVES = bmesh.new()


def strip(role, x0, y0, x1, y1, z0, z1, out):
    """A moulding along a wall from (x0, y0) to (x1, y1), its face to the right of that line, standing out
    `out` metres and running `out` past each end, so two meet at a corner."""
    length = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / length, -(x1 - x0) / length
    hw = length / 2 + out
    K.relief(role, (x0 + x1) / 2, (y0 + y1) / 2, nx, ny, -0.2, out, [(-hw, z0), (hw, z0), (hw, z1), (-hw, z1)])


def quoins(role, x, y, a, b, z0, z1, long=0.85, short=0.5, h=0.42, out=0.07, both=True):
    """Quoins up the corner (x, y) of walls running off along a and b (unit vectors): blocks laid long and
    short by turns on each face, a joint between each course."""
    for k in range(int((z1 - z0) / h)):
        za, zb = z0 + k * h + 0.03, z0 + (k + 1) * h - 0.03
        la, lb = (long, short) if k % 2 == 0 else (short, long)
        for d, e, length in ((a, b, la), (b, a, lb))[:2 if both else 1]:
            K.solid(role, [(x + d[0] * u + e[0] * v, y + d[1] * u + e[1] * v) for u, v in ((-out, -out), (length, -out), (length, 0.25), (-out, 0.25))], za, zb)


def finial(role, x, y, z, w):
    """A corner pinnacle: its pedestal and cap, a pyramid and a ball."""
    K.box(role, x - w / 2, y - w / 2, x + w / 2, y + w / 2, z, z + w * 0.9)
    K.box(role, x - w * 0.62, y - w * 0.62, x + w * 0.62, y + w * 0.62, z + w * 0.9, z + w * 1.08)
    K.polygon_roof(role, [(x - w * 0.4, y - w * 0.4), (x + w * 0.4, y - w * 0.4), (x + w * 0.4, y + w * 0.4), (x - w * 0.4, y + w * 0.4)], (x, y, z + w * 2.5), z + w * 1.08)
    K.blob(role, x, y, z + w * 2.55, w * 0.2)


def cross(role, x, y, z, h, t=0.14):
    K.box(role, x - t / 2, y - t / 2, x + t / 2, y + t / 2, z, z + h)
    K.box(role, x - h * 0.3, y - t / 2, x + h * 0.3, y + t / 2, z + h * 0.62, z + h * 0.62 + t)


# ------------------------------------------------------------------ the Pelourinho
C = lambda z: PL.p(PX, PY, z)
OCT = Matrix.Rotation(math.pi / 8, 4, 'Z')
z = Z0 - 0.12
for k, r in enumerate((2.3, 1.85, 1.4, 0.95)):
    lathe(f'pillorStep{k}', M['cvMarble'], [(r * F * S, 0.0), (r * F * S, 0.25 * F * S), ((r + 0.06) * F * S, 0.25 * F * S), ((r + 0.06) * F * S, 0.32 * F * S), (0.0, 0.32 * F * S)],
          (0, 0, 0), segs=8, matrix=Matrix.Translation(C(z + 0.32 * F * k - 0.02)) @ OCT)
ZT = z + 1.28 * F
lathe('pillorPedestal', M['cvMarble'], [(f * F * S, h * F * S) for f, h in ((0.66, 0.0), (0.66, 0.08), (0.6, 0.14), (0.6, 0.6), (0.68, 0.66), (0.68, 0.74), (0.0, 0.74))],
      (0, 0, 0), segs=8, matrix=Matrix.Translation(C(ZT - 0.02)) @ OCT)
ZB = ZT + 0.74 * F
lathe('pillorBase', M['cvMarble'], [(f * F * S, h * F * S) for f, h in ((0.5, 0.0), (0.5, 0.07), (0.46, 0.1), (0.49, 0.17), (0.43, 0.25), (0.38, 0.28), (0.4, 0.33),
                                                                       (0.34, 0.38), (0.0, 0.38))], C(ZB - 0.02), segs=32, smooth=True)
ZS, HS = ZB + 0.36 * F, 4.0 * F
bm = bmesh.new()
rings = []
for i in range(73):
    t = i / 72
    ring = []
    for k in range(72):
        a = 2 * math.pi * k / 72
        rib = (0.5 + 0.5 * math.cos(6 * (a - 2 * math.pi * 1.25 * t))) ** 0.5
        rr = 0.31 * F * (1.0 - 0.07 * t) * (0.86 + 0.14 * rib)
        ring.append(bm.verts.new(C(ZS + HS * t) + Vector((rr * S * math.cos(a), rr * S * math.sin(a), 0.0))))
    rings.append(ring)
for ra, rb in zip(rings, rings[1:]):
    for k in range(72):
        bm.faces.new((ra[k], ra[(k + 1) % 72], rb[(k + 1) % 72], rb[k]))
bm.faces.new(list(reversed(rings[0])))
bm.faces.new(rings[-1])
finish('pillorShaft', bm, M['cvMarble'], smooth_all=True)
ZN = ZS + HS
lathe('pillorNeck', M['cvMarble'], [(f * F * S, h * F * S) for f, h in ((0.3, 0.0), (0.35, 0.04), (0.36, 0.08), (0.31, 0.12), (0.0, 0.12))], C(ZN - 0.03), segs=32, smooth=True)
ZC = ZN + 0.1 * F
lathe('pillorCapital', M['cvMarble'], [(f * F * S, h * F * S) for f, h in ((0.29, 0.0), (0.33, 0.12), (0.42, 0.3), (0.55, 0.45), (0.6, 0.52), (0.0, 0.52))], C(ZC), segs=32, smooth=True)
for k in range(14):
    a = 2 * math.pi * k / 14
    K.blob('marble', PX + 0.36 * F * math.cos(a), PY + 0.36 * F * math.sin(a), ZC + 0.18 * F, 0.065 * F)
    K.blob('marble', PX + 0.58 * F * math.cos(a + 0.22), PY + 0.58 * F * math.sin(a + 0.22), ZC + 0.47 * F, 0.06 * F)
ZA = ZC + 0.5 * F
lathe('pillorAbacus', M['cvMarble'], [(f * F * S, h * F * S) for f, h in ((0.66, 0.0), (0.66, 0.14), (0.6, 0.2), (0.0, 0.2))], (0, 0, 0), segs=8,
      matrix=Matrix.Translation(C(ZA)) @ OCT)
ZK = ZA + 0.2 * F
for k in range(8):                                                                    # the crown's points, leaning out
    a = 2 * math.pi * k / 8
    tall = 0.75 if k % 2 == 0 else 0.48
    tilt = Matrix.Rotation(0.22, 4, Vector((-math.sin(a), math.cos(a), 0.0)))
    lathe(f'pillorPoint{k}', M['cvMarble'], [(0.11 * F * S, 0.0), (0.12 * F * S, 0.12 * F * S), (0.0, tall * F * S)], (0, 0, 0), segs=6,
          matrix=Matrix.Translation(PL.p(PX + 0.48 * F * math.cos(a), PY + 0.48 * F * math.sin(a), ZK - 0.03)) @ tilt)
lathe('pillorSpike', M['cvMarble'], [(f * F * S, h * F * S) for f, h in ((0.3, 0.0), (0.32, 0.12), (0.26, 0.4), (0.16, 0.75), (0.1, 0.95), (0.0, 1.35))], C(ZK - 0.03), segs=8)
K.blob('marble', PX, PY, ZK + 0.95 * F, 0.15 * F)
for k in range(4):                                                                    # the iron hooks under the capital
    a = 2 * math.pi * k / 4 + math.pi / 4
    c, s_ = math.cos(a), math.sin(a)
    zh = ZN - 0.35 * F
    tube(f'pillorHook{k}', M['cvIron'], [PL.p(PX + c * rr * F, PY + s_ * rr * F, zh + dz * F) for rr, dz in ((0.2, 0.0), (0.62, 0.06), (0.78, -0.06), (0.74, -0.22), (0.64, -0.2))],
         0.035 * F * S)

# ------------------------------------------------------------------ Nossa Senhora do Rosário
CX0, CX1, CY0, CY1 = -4.5, 4.5, 6.5, 19.5
ZW = Z0 + 6.0                    # the walls' top
EH = CX1 + 0.8                   # the eaves' reach either side
ZR0, GR = ZW + 0.04, 3.3         # the eaves' height and the roof's rise
NAVE = [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)]
SD = CY0 + 6.6                   # the side portal


def roof_z(x):
    return ZR0 + GR * (1.0 - abs(x) / EH)


K.box('white', CX0, CY0, CX1, CY1, Z0 - 0.3, ZW)
for a, b in (((CX0, CY0), (-1.75, CY0)), ((1.75, CY0), (CX1, CY0)), ((CX1, CY0), (CX1, CY1)), ((CX1, CY1), (CX0, CY1)), ((CX0, CY1), (CX0, SD + 1.1)), ((CX0, SD - 1.1), (CX0, CY0))):
    strip('dress', *a, *b, Z0 - 0.3, Z0 + 0.75, 0.16)
K.cornice('dress', NAVE, ZW + 0.06, out=0.42, h=0.75)
quoins('dress', CX0, CY0, (1.0, 0.0), (0.0, 1.0), Z0 + 0.75, ZW - 0.75)
quoins('dress', CX1, CY0, (-1.0, 0.0), (0.0, 1.0), Z0 + 0.75, ZW - 0.75, both=False)
quoins('dress', CX0, CY1, (1.0, 0.0), (0.0, -1.0), Z0 + 0.75, ZW - 0.75)
quoins('dress', CX1, CY1, (-1.0, 0.0), (0.0, -1.0), Z0 + 0.75, ZW - 0.75)
# the front gable rising over the roof: its coping, the cross, the pinnacles on its corners, a window
GT = 0.32                                                     # the gable's top over the roof
K.prism_y('white', CY0, CY0 + 0.6, [(CX0, ZW - 0.02), (CX1, ZW - 0.02), (CX1, roof_z(CX1) + GT), (0.0, ZR0 + GR + GT), (CX0, roof_z(CX0) + GT)])
hw = CX1 + 0.12
gl, ga = roof_z(hw) + GT, ZR0 + GR + GT
K.relief('dress', 0.0, CY0, 0.0, -1.0, -0.75, 0.18, [(-hw, gl - 0.06), (-hw, gl + 0.26), (0.0, ga + 0.26), (hw, gl + 0.26), (hw, gl - 0.06), (0.0, ga - 0.06)])
for x in (CX0 + 0.12, CX1 - 0.12):
    finial('dress', x, CY0 + 0.25, roof_z(x) + GT + 0.2, 0.55)
K.box('dress', -0.35, CY0 + 0.05, 0.35, CY0 + 0.55, ga + 0.2, ga + 0.5)
cross('dress', 0.0, CY0 + 0.3, ga + 0.5, 1.4)
K.window(0.0, CY0, ZW + 0.55, 0.8, 1.2, 0.0, -1.0, shape='round', frame='dress', glass='glass', bars=False)
# the portal up its steps: two orders, pilasters, the entablature
K.box('dress', -2.2, CY0 - 1.25, 2.2, CY0 + 0.1, Z0 - 0.3, Z0 + 0.15)
K.box('dress', -1.8, CY0 - 0.65, 1.8, CY0 + 0.1, Z0 - 0.3, Z0 + 0.3)
K.portal(0.0, CY0, Z0 + 0.3, 1.9, 3.2, 0.0, -1.0, orders=2, shape='round', frame='dress', inner='dressDark', door='door', step=0.3)
for u in (-1.86, 1.86):
    K.relief('dress', u, CY0, 0.0, -1.0, -0.1, 0.3, [(-0.22, Z0 + 0.15), (0.22, Z0 + 0.15), (0.22, Z0 + 4.2), (-0.22, Z0 + 4.2)])
    K.relief('dress', u, CY0, 0.0, -1.0, -0.1, 0.38, [(-0.3, Z0 + 0.15), (0.3, Z0 + 0.15), (0.3, Z0 + 0.75), (-0.3, Z0 + 0.75)])
K.relief('dress', 0.0, CY0, 0.0, -1.0, -0.1, 0.45, [(-2.3, Z0 + 4.2), (2.3, Z0 + 4.2), (2.3, Z0 + 4.5), (-2.3, Z0 + 4.5)])
K.relief('dress', 0.0, CY0, 0.0, -1.0, -0.1, 0.6, [(-2.45, Z0 + 4.5), (2.45, Z0 + 4.5), (2.45, Z0 + 4.66), (-2.45, Z0 + 4.66)])
# the sides: windows, the side portal
for y in (CY0 + 3.4, CY0 + 10.0):
    for x, nx in ((CX0, -1.0), (CX1, 1.0)):
        K.window(x, y, Z0 + 2.9, 0.85, 1.5, nx, 0.0, shape='round', frame='dress', glass='glass', bars=False)
K.box('dress', CX0 - 0.7, SD - 1.0, CX0 + 0.1, SD + 1.0, Z0 - 0.3, Z0 + 0.15)
K.portal(CX0, SD, Z0 + 0.15, 1.3, 2.6, -1.0, 0.0, orders=1, shape='round', frame='dress', inner='dressDark', door='door', step=0.28)
K.relief('dress', CX0, SD, -1.0, 0.0, -0.1, 0.5, [(-1.2, Z0 + 3.2), (1.2, Z0 + 3.2), (1.2, Z0 + 3.45), (-1.2, Z0 + 3.45)])
# the back gable and the roof of channelled tiles in courses, its ridge
K.prism_y('white', CY1 - 0.6, CY1, [(CX0, ZW - 0.02), (CX1, ZW - 0.02), (0.0, ZR0 + GR - 0.1)])
K.prism_y('tile', CY0 + 0.3, CY1 + 0.7, coursed_profile(-EH, EH, ZR0, 0.0, ZR0 + GR, 9, lip=0.13))
K.prism_y('tile', CY0 + 0.3, CY1 + 0.75, [(-0.32, ZR0 + GR - 0.12), (0.32, ZR0 + GR - 0.12), (0.24, ZR0 + GR + 0.16), (0.0, ZR0 + GR + 0.26), (-0.24, ZR0 + GR + 0.16)])

# ------------------------------------------------------------------ the bell tower: shaft, open belfry with its bells, cornice, pinnacles, spire
TX0, TX1, TY0, TY1 = CX1, CX1 + 3.2, CY0 - 0.25, CY0 + 2.95
TZ1 = Z0 + 7.6                   # the shaft's top, where the belfry begins
BZ1 = TZ1 + 2.9                  # the belfry's top
TCX, TCY = (TX0 + TX1) / 2, (TY0 + TY1) / 2
TOWER = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.box('white', TX0, TY0, TX1, TY1, Z0 - 0.3, TZ1)
for a, b in (((TX0, TY0), (TX1, TY0)), ((TX1, TY0), (TX1, TY1)), ((TX1, TY1), (TX0, TY1))):
    strip('dress', *a, *b, Z0 - 0.3, Z0 + 0.75, 0.16)
quoins('dress', TX0, TY0, (1.0, 0.0), (0.0, 1.0), Z0 + 0.75, TZ1 - 0.3, both=False)
quoins('dress', TX1, TY0, (-1.0, 0.0), (0.0, 1.0), Z0 + 0.75, TZ1 - 0.3)
quoins('dress', TX1, TY1, (-1.0, 0.0), (0.0, -1.0), Z0 + 0.75, TZ1 - 0.3)
K.string_course('dress', TOWER, TZ1, out=0.22, h=0.32)
K.window(TCX, TY0, Z0 + 4.4, 0.45, 1.1, 0.0, -1.0, shape='round', frame='dress', glass='shade', bars=False)
for x, y in TOWER:                                                    # the belfry's piers
    sx, sy = (1.0 if x == TX0 else -1.0), (1.0 if y == TY0 else -1.0)
    K.box('white', x, y, x + sx * 0.7, y + sy * 0.7, TZ1, BZ1)
for (mx, my), (nx, ny) in (((TCX, TY0), (0.0, -1.0)), ((TX1, TCY), (1.0, 0.0)), ((TCX, TY1), (0.0, 1.0)), ((TX0, TCY), (-1.0, 0.0))):
    K.relief('white', mx, my, nx, ny, -0.7, 0.0, arch_outline(1.6, 0.9, TZ1 + 1.2, BZ1 - TZ1 - 1.2))
    K.relief('dress', mx, my, nx, ny, -0.05, 0.1, [(u, TZ1 + v) for u, v in K.arch_band(2.3, 2.35, 1.8, 2.1, 'round')])
    K.relief('white', mx, my, nx, ny, -0.7, 0.0, [(-0.9, TZ1), (0.9, TZ1), (0.9, TZ1 + 0.42), (-0.9, TZ1 + 0.42)])
    K.relief('dress', mx, my, nx, ny, -0.75, 0.08, [(-0.95, TZ1 + 0.42), (0.95, TZ1 + 0.42), (0.95, TZ1 + 0.54), (-0.95, TZ1 + 0.54)])
for k, ((bx, by), (nx, ny)) in enumerate((((TCX, TY0 + 0.35), (0.0, -1.0)), ((TX0 + 0.35, TCY), (-1.0, 0.0)))):
    lathe(f'bell{k}', M['bronze'], [(f * S, h * S) for f, h in ((0.44, 0.0), (0.42, 0.06), (0.32, 0.2), (0.26, 0.45), (0.24, 0.62), (0.13, 0.72), (0.0, 0.74))],
          PL.p(bx, by, TZ1 + 0.95), segs=20, smooth=True)
    K.box('wood', bx - 0.12 - abs(ny) * 0.85, by - 0.12 - abs(nx) * 0.85, bx + 0.12 + abs(ny) * 0.85, by + 0.12 + abs(nx) * 0.85, TZ1 + 1.72, TZ1 + 1.92)
SZ = BZ1 + 0.62
K.box('white', TX0, TY0, TX1, TY1, BZ1 - 0.05, SZ - 0.04)
K.cornice('dress', TOWER, SZ, out=0.4, h=0.62)
K.polygon_roof('tile', offset_outline(TOWER, 0.1), (TCX, TCY, SZ + 2.5), SZ - 0.02)
for x, y in TOWER:
    finial('dress', x - (0.22 if x == TX0 else -0.22), y - (0.22 if y == TY0 else -0.22), SZ - 0.02, 0.36)
K.blob('dress', TCX, TCY, SZ + 2.5, 0.2)
cross('iron', TCX, TCY, SZ + 2.6, 1.2, t=0.1)


# ------------------------------------------------------------------ Rua Banana: stone houses under thatch, banana plants, dry-stone walls
def house(x0, y0, x1, y1, h, wall, door, shutters, rise, door_u=0.0, win_u=1.5, gables=False):
    """A house of the lane, its front to -y: walls of dry rubble (or whitewash on a rubble plinth),
    dressed corners, a painted door under its lintel up a step, a window with open shutters, a small
    window on its left side, and thatch: hipped, or between two coped stone gables."""
    K.box(wall, x0, y0, x1, y1, Z0 - 0.3, Z0 + h)
    if wall == 'white':
        strip('rubble', x0, y0, x1, y0, Z0 - 0.3, Z0 + 0.8, 0.06)
        strip('rubble', x0, y1, x0, y0, Z0 - 0.3, Z0 + 0.8, 0.06)
    for x, a in ((x0, (1.0, 0.0)), (x1, (-1.0, 0.0))):
        quoins('dress', x, y0, a, (0.0, 1.0), Z0, Z0 + h - 0.1, long=0.6, short=0.35, h=0.36, out=0.05)
    dx, wx = (x0 + x1) / 2 + door_u, (x0 + x1) / 2 + win_u
    K.opening(door, dx, y0, Z0 + 0.12, 0.95, 1.9, 0.0, -1.0, 'rect', 0.26)
    K.relief('dress', dx, y0, 0.0, -1.0, -0.1, 0.16, [(-0.75, Z0 + 2.02), (0.75, Z0 + 2.02), (0.75, Z0 + 2.3), (-0.75, Z0 + 2.3)])
    K.box('dress', dx - 0.7, y0 - 0.45, dx + 0.7, y0 + 0.05, Z0 - 0.2, Z0 + 0.12)
    K.opening('shade', wx, y0, Z0 + 1.0, 0.62, 0.72, 0.0, -1.0, 'rect', 0.24)
    for s in (-1, 1):
        K.opening(shutters, wx + s * 0.52, y0, Z0 + 0.98, 0.36, 0.76, 0.0, -1.0, 'rect', 0.32)
    K.relief('dress', wx, y0, 0.0, -1.0, -0.1, 0.14, [(-0.55, Z0 + 1.76), (0.55, Z0 + 1.76), (0.55, Z0 + 1.98), (-0.55, Z0 + 1.98)])
    K.relief('dress', wx, y0, 0.0, -1.0, -0.1, 0.2, [(-0.48, Z0 + 0.8), (0.48, Z0 + 0.8), (0.48, Z0 + 0.96), (-0.48, Z0 + 0.96)])
    K.opening('shade', x0, (y0 + y1) / 2, Z0 + 1.1, 0.5, 0.6, -1.0, 0.0, 'rect', 0.24)
    K.relief('dress', x0, (y0 + y1) / 2, -1.0, 0.0, -0.1, 0.14, [(-0.45, Z0 + 1.72), (0.45, Z0 + 1.72), (0.45, Z0 + 1.92), (-0.45, Z0 + 1.92)])
    zt, yc = Z0 + h, (y0 + y1) / 2
    if gables:
        slope = (rise - 0.05) / (yc - y0 + 0.65)
        tz = lambda y: zt + 0.05 + slope * (min(y - y0, y1 - y) + 0.65)
        K.prism_x('thatch', x0 + 0.1, x1 - 0.1, [(y0 - 0.65, zt - 0.32), (y0 - 0.65, zt + 0.05), (yc, zt + rise), (y1 + 0.65, zt + 0.05), (y1 + 0.65, zt - 0.32)])
        K.prism_x('thatch', x0 + 0.1, x1 - 0.1, [(yc - 0.3, zt + rise - 0.15), (yc + 0.3, zt + rise - 0.15), (yc + 0.2, zt + rise + 0.12), (yc, zt + rise + 0.2), (yc - 0.2, zt + rise + 0.12)])
        for xa in (x0, x1 - 0.55):
            K.prism_x(wall, xa, xa + 0.55, [(y0, zt), (y1, zt), (y1, tz(y1) + 0.2), (yc, zt + rise + 0.25), (y0, tz(y0) + 0.2)])
            K.prism_x('dress', xa - 0.05, xa + 0.6, [(y0 - 0.06, tz(y0) + 0.14), (yc, zt + rise + 0.2), (y1 + 0.06, tz(y1) + 0.14), (y1 + 0.06, tz(y1) + 0.34),
                                                    (yc, zt + rise + 0.42), (y0 - 0.06, tz(y0) + 0.34)])
        return
    K.solid('thatch', [(x0 - 0.65, y0 - 0.65), (x1 + 0.65, y0 - 0.65), (x1 + 0.65, y1 + 0.65), (x0 - 0.65, y1 + 0.65)], zt - 0.32, zt + 0.03)
    K.hip('thatch', x0, y0, x1, y1, zt, rise, over=0.65)
    r = abs((x1 - x0) - (y1 - y0)) / 2
    K.prism_x('thatch', (x0 + x1) / 2 - r - 0.35, (x0 + x1) / 2 + r + 0.35,
              [(yc - 0.3, zt + rise - 0.15), (yc + 0.3, zt + rise - 0.15), (yc + 0.2, zt + rise + 0.12), (yc, zt + rise + 0.2), (yc - 0.2, zt + rise + 0.12)])


house(-16.0, -3.0, -11.0, 1.0, 2.7, 'rubble', 'blue', 'green', 2.5, door_u=-0.6, win_u=1.3)
house(-16.5, 3.6, -11.5, 7.6, 2.8, 'white', 'green', 'blue', 2.6, door_u=0.6, win_u=-1.3, gables=True)
house(-12.6, 11.0, -7.6, 14.6, 2.6, 'rubble', 'blue', 'blue', 2.4, door_u=-0.5, win_u=1.3)
for (ax, ay), (bx, by) in (((-16.3, 1.0), (-16.3, 3.6)), ((-11.2, 1.2), (-11.6, 3.4)), ((-11.6, 7.8), (-12.4, 10.8)), ((-7.4, 14.0), (-5.6, 16.4))):
    n = max(2, int(math.hypot(bx - ax, by - ay) / 1.0))
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        K.turned_box('rubble', ax + (bx - ax) * (t0 + t1) / 2, ay + (by - ay) * (t0 + t1) / 2, math.hypot(bx - ax, by - ay) / n + 0.1, 0.55, Z0 - 0.2,
                     Z0 + 0.85 + 0.15 * math.sin(k * 1.7 + ax), math.atan2(by - ay, bx - ax))


def leaf(bm, x, y, z, a, length, lift, droop, width, serrate=0.0, rows=10):
    """A palm's frond or a banana's leaf: a strip folded down its middle, rising from the top and arching
    over and down; `serrate` cuts its edges into leaflets."""
    ca, sa = math.cos(a), math.sin(a)
    rows_v = []
    for i in range(rows + 1):
        t = i / rows
        r = length * t
        zc = z + lift * math.sin(math.pi * t * 0.8) - droop * t * t
        w = width * math.sin(math.pi * min(1.0, t * 1.1)) ** 0.7 + 0.05
        w *= 1.0 - serrate * (i % 2)
        rows_v.append([bm.verts.new(PL.p(x + ca * r - sa * s * w, y + sa * r + ca * s * w, zc + (0.14 if s == 0 else -0.06))) for s in (-1, 0, 1)])
    for r0, r1 in zip(rows_v, rows_v[1:]):
        for j in range(2):
            bm.faces.new((r0[j], r0[j + 1], r1[j + 1], r1[j]))


def banana(x, y, h, seed):
    """A banana plant: its stem, eight broad leaves arching out, a bunch and its bud."""
    lr = random.Random(seed)
    lathe(f'banana{seed}', M['cvStem'], [(0.2 * S, 0.0), (0.16 * S, h * 0.6 * S), (0.13 * S, h * S), (0.0, h * S)], PL.p(x, y, Z0 - 0.1), segs=10, smooth=True)
    for k in range(8):
        leaf(LEAVES, x, y, Z0 + h - 0.1, 2 * math.pi * k / 8 + lr.uniform(-0.3, 0.3), lr.uniform(1.9, 2.5), lr.uniform(0.9, 1.3), lr.uniform(1.0, 1.6), 0.42, rows=8)
    a = lr.uniform(0, 2 * math.pi)
    K.blob('bunch', x + 0.45 * math.cos(a), y + 0.45 * math.sin(a), Z0 + h - 0.7, 0.32, 1.5)
    K.blob('shade', x + 0.55 * math.cos(a), y + 0.55 * math.sin(a), Z0 + h - 1.25, 0.14, 1.6)


for k, (x, y, h) in enumerate(((-17.0, 2.2, 3.0), (-14.6, 10.0, 3.2), (-6.4, 12.2, 3.6))):
    banana(x, y, h, 60 + k)


# ------------------------------------------------------------------ coconut palms
def palm(x, y, h, lean, a_lean, seed):
    """A coconut palm: its trunk curving as it leans and ringed with old leaf scars, the crown, fronds in
    two greens cut into leaflets, young fronds standing up, and its nuts."""
    lr = random.Random(seed)
    ca, sa = math.cos(a_lean), math.sin(a_lean)
    rings_ = []
    for i in range(15):
        t = i / 14
        cx, cy = x + lean * t ** 1.7 * ca, y + lean * t ** 1.7 * sa
        r = 0.3 - 0.09 * t + 0.16 * (1 - t) ** 8
        rings_.append([tuple(PL.p(cx + r * math.cos(2 * math.pi * k / 12), cy + r * math.sin(2 * math.pi * k / 12), Z0 - 0.2 + (h + 0.2) * t)) for k in range(12)])
    loft(f'palmTrunk{seed}', M['cvTrunk'], rings_)
    tx, ty = x + lean * ca, y + lean * sa
    lathe(f'palmCrown{seed}', M['cvCrown'], [(0.3 * S, 0.0), (0.42 * S, 0.5 * S), (0.3 * S, 1.0 * S), (0.0, 1.2 * S)], PL.p(tx, ty, Z0 + h - 0.6), segs=12, smooth=True)
    for f in range(14):
        leaf(FRONDS[f % 2], tx, ty, Z0 + h + 0.3, 2 * math.pi * f / 14 + seed, lr.uniform(4.0, 4.8), lr.uniform(0.8, 1.2), lr.uniform(2.6, 3.4), 0.75, serrate=0.3)
    for f in range(4):
        leaf(FRONDS[0], tx, ty, Z0 + h + 0.5, 2 * math.pi * (f + 0.5) / 4 + seed, 2.6, 1.8, 0.6, 0.6, serrate=0.3)
    for k in range(6):
        a = 2 * math.pi * k / 6 + lr.uniform(-0.3, 0.3)
        K.blob('coco', tx + 0.42 * math.cos(a), ty + 0.42 * math.sin(a), Z0 + h - 0.3 + lr.uniform(-0.15, 0.15), 0.22)


for k, (x, y, h, lean, a) in enumerate(((14.2, -4.0, 9.2, 1.0, 2.84), (13.0, 2.0, 10.4, 1.0, 2.6), (9.2, 12.4, 9.0, 0.9, 1.0), (-9.0, 15.6, 8.6, 1.4, -0.6))):
    palm(x, y, h, lean, a, 70 + k)
finish('fronds', FRONDS[0], M['cvFrond'], smooth_all=True)
finish('frondsLight', FRONDS[1], M['cvFrondLight'], smooth_all=True)
finish('bananaLeaves', LEAVES, M['cvBanana'], smooth_all=True)


# ------------------------------------------------------------------ the square: its kerb, benches and lamps; the beach: rocks, boats; people
K.box('dress', -8.5, PF - 0.32, 13.0, PF + 0.05, Z0 - 0.4, Z0 + 0.12)
for x, y, a in ((-6.6, -2.0, math.pi / 2), (1.0, -6.4, 0.0), (-3.4, 3.6, 0.0)):
    K.turned_box('dress', x, y, 2.0, 0.55, Z0 + 0.42, Z0 + 0.56, a)
    for s in (-0.7, 0.7):
        K.turned_box('dress', x + s * math.cos(a), y + s * math.sin(a), 0.25, 0.45, Z0 - 0.1, Z0 + 0.43, a)
for x, y in ((-7.4, 5.2), (12.2, -6.0), (-3.0, -6.6)):
    K.lamp(x, y, 4.0, 'iron')
for k in range(80):
    x = rng.uniform(-16.0, 15.0)
    y = shore(x) + rng.uniform(-0.9, 3.2)
    clear = all(math.hypot(x - bx, y - by) > 2.9 for bx, by in ((-4.2, -9.5), (5.2, -9.3), (3.4, -8.8), (-2.2, -9.0)))
    if clear and PL.r(x, y) < PL.reach - 1.0:
        K.blob('rock', x, y, gh(x, y) - 0.05, rng.uniform(0.18, 0.42), 0.55)


def boat(name, x, y, heading, length, width, depth, body, stripe, afloat=False):
    """A fishing boat: its hull with sheer and keel rising to the bow, painted, a stripe along each
    gunwale, two thwarts, a stem post and a pair of oars."""
    ca, sa = math.cos(heading), math.sin(heading)
    N = 14
    hull, sides = [], ([], [])
    for i in range(N + 1):
        t = i / N
        if t < 0.45:
            hw = width / 2 * (0.74 + 0.26 * math.sin(math.pi / 2 * t / 0.45))
        else:
            hw = width / 2 * max(0.04, math.sqrt(max(0.0, 1.0 - ((t - 0.45) / 0.55) ** 2)))
        u = -length / 2 + length * t
        cx, cy = x + ca * u, y + sa * u
        base = SEA - 0.22 if afloat else gh(cx, cy) - 0.06
        zk = base + 0.35 * depth * max(0.0, (t - 0.6) / 0.4) ** 2
        zg = base + depth + 0.3 * depth * t ** 3
        th = min(0.06, hw * 0.5)
        zm = (zk + zg) / 2
        sec = [(-hw, zg), (-hw * 0.96, zm), (-hw * 0.62, zk), (hw * 0.62, zk), (hw * 0.96, zm), (hw, zg),
               (hw - th, zg), (hw * 0.96 - th, zm + th * 0.3), (hw * 0.62 - th, zk + th), (-hw * 0.62 + th, zk + th), (-hw * 0.96 + th, zm + th * 0.3), (-hw + th, zg)]
        hull.append([tuple(PL.p(cx - sa * v, cy + ca * v, zz)) for v, zz in sec])
        for j, s in enumerate((-1, 1)):
            sides[j].append([tuple(PL.p(cx - sa * s * v, cy + ca * s * v, zz)) for v, zz in ((hw + 0.025, zg + 0.03), (hw * 0.985 + 0.025, zg - 0.22),
                                                                                               (hw * 0.985 - 0.01, zg - 0.22), (hw - 0.01, zg + 0.03))])
        if i in (4, 8):
            K.turned_box('wood', cx, cy, 0.24, 2 * hw - 0.08, zg - 0.26, zg - 0.17, heading)
        if i == 6:
            for s in (-0.18, 0.18):
                K.turned_box('oar', cx - sa * s, cy + ca * s, length * 0.72, 0.08, zg - 0.17, zg - 0.11, heading + s * 0.15)
        if i == N:
            K.turned_box('wood', cx - ca * 0.05, cy - sa * 0.05, 0.14, 0.12, zg - 0.3, zg + 0.28, heading)
    loft(name, M[body], hull, smooth=False)
    for j in range(2):
        loft(f'{name}Stripe{j}', M[stripe], sides[j], smooth=False)


boat('boatA', -4.2, -9.5, 0.45, 4.6, 1.5, 0.7, 'cvBoatBlue', 'cvBoatYellow')
boat('boatB', 5.2, -9.3, 2.75, 4.4, 1.45, 0.68, 'cvBoatWhite', 'cvBoatBlue')
boat('boatC', -1.2, -14.6, 0.2, 4.8, 1.55, 0.72, 'cvBoatYellow', 'cvBoatGreen', afloat=True)
boat('boatD', 6.2, -13.4, 2.9, 4.4, 1.45, 0.68, 'cvBoatGreen', 'cvBoatWhite', afloat=True)
K.people([(-2.4, -4.4, Z0), (2.2, -0.8, Z0), (-1.0, 3.0, Z0), (3.6, -6.4, Z0), (-6.0, 0.6, Z0), (-9.7, 2.0, Z0), (3.4, -8.8, gh(3.4, -8.8)),
          (-2.2, -9.0, gh(-2.2, -9.0)), (-3.6, 5.6, Z0), (10.8, 1.2, Z0)], PL.people_scale() * 0.75, seed=5408)
K.build({'white': M['cvWhite'], 'dress': M['cvDress'], 'dressDark': M['cvDressDark'], 'tile': M['cvTile'], 'door': M['cvDoor'], 'glass': M['cvGlass'],
         'shade': M['cvShade'], 'rubble': M['cvRubble'], 'thatch': M['cvThatch'], 'blue': M['cvBlue'], 'green': M['cvGreen'], 'wood': M['cvWood'],
         'iron': M['cvIron'], 'lampGlass': M['cvLampGlass'], 'marble': M['cvMarble'], 'rock': M['cvRock'], 'coco': M['cvCoco'], 'bunch': M['cvBunch'],
         'oar': M['cvOar']})

# turned so the pillory, the church's front and the houses face the camera
R = Matrix.Rotation(math.radians(-16.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('cidade-velha')
