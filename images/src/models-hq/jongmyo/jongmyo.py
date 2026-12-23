# Jongmyo, the royal ancestral shrine in Seoul, in the high-quality look (hq.py, parts.py), laid out in
# metres (the courtyard drawn shallower than it is): the Jeongjeon, its nineteen spirit chambers in one
# endless row of bays under a single huge gabled roof of grey tiles, the open porch of round dark
# red-brown pillars along its front, the chambers' plain board doors, the beams in green and blue-green;
# the lower side halls at each end, the west wing closed and the east wing an open colonnade, coming
# forward round the court; the hall's granite platform and steps; the woldae, the great raised court of
# rough granite paving with its kerb, and the spirit path of three raised lanes across it from the south
# gate; the court's wall of granite and white plaster under its tiled coping, the south gate and the east
# gate; the approach path, the pines and the woods round the shrine, and people. Turned a little
# towards the camera.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P jongmyo.py -- jongmyo-1024.png 1024 jongmyo.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1395)
PL = Plan(0.0257, origin=(0.0, -9.3))
S = PL.S


def dressed(name, base, mortar, vary, w, h, squash=0.72):
    """Big dressed blocks in uneven courses: ashlar with its joints near the stone's colour, the blocks
    shortened on every third course and the courses set off unevenly, so they never read as brick."""
    mat = ashlar(name, base, mortar, vary, w, h, S, rough=0.88)
    for node in mat.node_tree.nodes:
        if node.bl_idname == 'ShaderNodeTexBrick':
            node.offset, node.offset_frequency = 0.37, 2
            node.squash, node.squash_frequency = squash, 3
            node.inputs['Color2'].default_value = (0.95, 0.94, 0.93, 1)
    return cavity(mat, 0.03, 0.5)


M['jmGranite'] = dressed('jmGranite', '#b9b5ab', '#afaba1', '#b2aea4', 2.4, 0.9)
M['jmTile'] = material('jmTile', '#474b50', 0.6, vary='#3f4348', vary_scale=40, bump=0.1, bump_scale=200)
M['jmTimber'] = material('jmTimber', '#5c3328', 0.7, vary='#532e24', vary_scale=40)
M['jmPillar'] = material('jmPillar', '#6b3c2f', 0.65, vary='#60362a', vary_scale=40)
M['jmBoard'] = material('jmBoard', '#4b3f36', 0.75, vary='#433830', vary_scale=60)
M['jmDoor'] = material('jmDoor', '#432720', 0.7, vary='#3b221b', vary_scale=60)
M['jmGreen'] = material('jmGreen', '#3f806e', 0.6, vary='#4a8d7b', vary_scale=40)
M['jmBlue'] = material('jmBlue', '#2f6e78', 0.6, vary='#3a7b84', vary_scale=40)
M['jmPlaster'] = cavity(material('jmPlaster', '#e7e3d9', 0.75, vary='#ded9ce', vary_scale=14, bump=0.05, bump_scale=200), 0.02, 0.55)
M['jmSlab'] = cavity(rubble('jmSlab', '#bdb9af', '#9d998f', 1.6, 0.9, S, vary='#b3afa5', joint=0.04), 0.02, 0.6)
M['jmPine'] = material('jmPine', '#33603a', 0.85, vary='#3f6d43', vary_scale=14, bump=0.3, bump_scale=90)
M['jmPineTrunk'] = material('jmPineTrunk', '#7a4a34', 0.8, vary='#6b4030', vary_scale=30)
M['jmWoldae'] = cavity(rubble('jmWoldae', '#a6a399', '#828077', 1.3, 1.0, S, vary='#9a978d', joint=0.07), 0.02, 0.6)
M['jmPath'] = cavity(rubble('jmPath', '#b6b2a7', '#949086', 1.4, 0.8, S, vary='#aca89d', joint=0.05), 0.02, 0.6)
M['jmGravel'] = material('jmGravel', '#cbc4b2', 0.95, vary='#bdb6a4', vary_scale=30, bump=0.4, bump_scale=400)
M['jmLawn'] = material('jmLawn', '#68953f', 0.9, vary='#5b8737', vary_scale=10, bump=0.35, bump_scale=300)
M['jmMoss'] = material('jmMoss', '#567c35', 0.92, vary='#62873d', vary_scale=8, bump=0.4, bump_scale=300)
M['jmSoil'] = material('jmSoil', '#6e5640', 0.95, vary='#7a6249', vary_scale=12, bump=0.4, bump_scale=120)
M['jmSand'] = cavity(banded(material('jmSand', '#c2a67a', 0.9, vary='#b5996c', vary_scale=8, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.006, strength=0.3), 0.03, 0.5)
M['jmClay'] = banded(material('jmClay', '#a07c5a', 0.92, vary='#926f4f', vary_scale=10, bump=0.4, bump_scale=90), 'Z', 0.314 / 0.005, strength=0.25)

WOLDAE = (-48.5, -31.0, 48.5, 13.4)              # the raised court
COURT_Z = 1.4
WALL = (-50.5, -34.0, 50.5, 15.5)                # the court's wall, its middle line
EAST_GATE_Y = -12.0
BAY, BAYS = 3.9, 19                              # the chambers
HX = BAY * BAYS / 2                              # the main hall's half length
SIDE = HX + 8.6                                  # the side halls' outer ends
PORCH_Y, FRONT_Y, BACK_Y = -1.2, 1.5, 10.5       # the porch's pillars, the chambers' doors, the back wall
FLOOR = 2.7                                      # the platform's top


def inside(X, Y, box, m=0.0):
    x0, y0, x1, y1 = box
    return x0 - m < X < x1 + m and y0 - m < Y < y1 + m


# ------------------------------------------------------------------ the ground: the woods, the raised court, the approach
def gh(X, Y):
    return COURT_Z if inside(X, Y, WOLDAE, 0.4) else 0.0


NAMES = ['jmLawn', 'jmMoss', 'jmWoldae', 'jmPath', 'jmGravel', 'jmSoil', 'jmSand', 'jmClay']
LAWN, MOSS, WOLDAE_M, PATH, GRAVEL, SOIL, SAND, CLAY = range(len(NAMES))


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if inside(X, Y, WOLDAE, 0.4):
        return WOLDAE_M
    if inside(X, Y, WALL, 1.6):
        return GRAVEL
    if Y < WALL[1] and abs(X) < 2.6:
        return PATH
    if Y < WALL[1] and abs(X) < 4.6:
        return GRAVEL
    if X > WALL[2] and abs(Y - EAST_GATE_Y) < 1.8:
        return PATH
    if Y < WALL[1] - 4.0 and abs(X) < 18.0:
        return LAWN
    return MOSS


def side(z, x, y):
    """The cut down the base's edge: the ground's cover, its soil, then sands and clays."""
    top = gh(*plan_of(x, y)) * S
    if z > top - 0.008:
        return pick(z, 1.0, x, y)
    if z > top - 0.022:
        return SOIL
    u = z + 0.01 * math.sin(math.atan2(y, x) * 3.0 + 0.8)
    return CLAY if math.sin(u * 90.0) + 0.5 * math.sin(u * 215.0 + 1.3) > 0.6 else SAND


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M[n] for n in NAMES], pick, rings=360, segs=1000, side=side, side_rows=40)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def gable_roof_x(name, cx, cy, z0, w, d, h, ridge_h=0.8):
    """A plain gabled roof of grey tiles, its ridge along x, its gables faced in dark weathered boards."""
    K.east_roof(name, M['jmTile'], cx, cy, z0, w, d, w, h, 0.25, curve=1.4, ridge_h=ridge_h, roll_r=0.12, roll_step=0.6, hips=False,
                gable=0.02, gable_mat=M['jmBoard'])


def gable_roof_y(name, cx, cy, z0, w, d, h, ridge_h=0.6):
    """The same roof with its ridge along y (w across x, d along y): drawn along x, then turned about its middle."""
    before = set(bpy.data.objects)
    gable_roof_x(name, cx, cy, z0, d, w, h, ridge_h)
    c = PL.p(cx, cy, 0.0)
    turn = Matrix.Translation((c.x, c.y, 0.0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Translation((-c.x, -c.y, 0.0))
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = turn @ ob.matrix_world


def pillar(name, x, y, z0, z1, r=0.34):
    column(name, M['jmPillar'], *PL.xy(x, y), PL.p(0, 0, z0).z, (z1 - z0) * S, r * S, cap_mat=M['jmGreen'], segs=12)


# ------------------------------------------------------------------ the woldae's kerb, the spirit path, the hall's platform and steps
K.band('granite', rect(*WOLDAE), -0.2, COURT_Z + 0.05, 0.8)
for x0, x1, z1 in ((-1.0, 1.0, COURT_Z + 0.32), (-2.6, -1.02, COURT_Z + 0.2), (1.02, 2.6, COURT_Z + 0.2)):
    K.box('slab', x0, WOLDAE[1] - 0.8, x1, -4.6, COURT_Z - 0.1, z1)
PLAT = [(-SIDE - 1.5, -17.5), (-HX - 1.6, -17.5), (-HX - 1.6, -3.0), (HX + 1.6, -3.0), (HX + 1.6, -17.5), (SIDE + 1.5, -17.5), (SIDE + 1.5, 12.5), (-SIDE - 1.5, 12.5)]
K.solid('granite', PLAT, COURT_Z - 0.1, FLOOR)
K.band('granite', PLAT, FLOOR - 0.3, FLOOR + 0.02, 0.2)
for x, w in ((0.0, 5.4), (-21.0, 3.6), (21.0, 3.6)):
    K.box('granite', x - w / 2, -4.6, x + w / 2, -3.0, COURT_Z - 0.1, COURT_Z + 0.65)
    K.box('granite', x - w / 2, -3.85, x + w / 2, -3.0, COURT_Z + 0.64, FLOOR)
for sx in (-1, 1):
    K.box('granite', sx * (HX + 4.6) - 1.8, -19.1, sx * (HX + 4.6) + 1.8, -17.5, COURT_Z - 0.1, COURT_Z + 0.65)
    K.box('granite', sx * (HX + 4.6) - 1.8, -18.35, sx * (HX + 4.6) + 1.8, -17.5, COURT_Z + 0.64, FLOOR)


# ------------------------------------------------------------------ the Jeongjeon: the row of chambers, the porch, the great roof
K.box('timber', -HX, FRONT_Y, HX, BACK_Y, FLOOR - 0.1, 7.9)
for k in range(BAYS):
    x = -HX + BAY * (k + 0.5)
    K.opening('door', x, FRONT_Y, FLOOR + 0.25, 2.7, 4.2, 0.0, -1.0, 'rect', 0.2)
    K.box('pillar', x - 0.07, FRONT_Y - 0.16, x + 0.07, FRONT_Y + 0.1, FLOOR + 0.25, FLOOR + 4.45)
    K.box('green', x - 1.5, FRONT_Y - 0.14, x + 1.5, FRONT_Y + 0.1, FLOOR + 4.65, FLOOR + 4.9)
for k in range(BAYS + 1):
    x = -HX + BAY * k
    pillar(f'porch{k}', x, PORCH_Y, FLOOR, 7.55)
    K.box('pillar', x - 0.2, FRONT_Y - 0.2, x + 0.2, FRONT_Y + 0.1, FLOOR - 0.05, 7.4)
K.box('green', -HX - 0.3, PORCH_Y - 0.32, HX + 0.3, PORCH_Y + 0.32, 7.5, 8.1)
K.box('blue', -HX - 0.4, PORCH_Y - 0.5, HX + 0.4, PORCH_Y + 0.25, 8.08, 8.38)
K.band('green', rect(-HX, FRONT_Y, HX, BACK_Y), 7.35, 7.95, 0.22)
K.band('blue', rect(-HX, FRONT_Y, HX, BACK_Y), 7.93, 8.3, 0.4)
for k in range(BAYS + 1):                                                      # the brackets over the porch's pillars
    x = -HX + BAY * k
    K.box('blue', x - 0.5, PORCH_Y - 0.55, x + 0.5, PORCH_Y + 0.3, 8.0, 8.4)
gable_roof_x('mainRoof', 0.0, (PORCH_Y + BACK_Y) / 2, 8.3, 2 * HX + 5.2, BACK_Y - PORCH_Y + 5.2, 6.2)


# ------------------------------------------------------------------ the side halls at each end and the wings round the court
for sx in (-1, 1):
    side_name = 'west' if sx < 0 else 'east'
    K.box('timber', sx * (HX - 0.1), FRONT_Y + 0.1, sx * SIDE, BACK_Y - 0.1, FLOOR - 0.1, 7.3)
    for x in (sx * (HX + 2.1), sx * (HX + 6.3)):
        K.opening('door', x, FRONT_Y + 0.1, FLOOR + 0.25, 2.6, 3.5, 0.0, -1.0, 'rect', 0.2)
    K.band('green', rect(min(sx * HX, sx * SIDE), FRONT_Y + 0.1, max(sx * HX, sx * SIDE), BACK_Y - 0.1), 6.8, 7.35, 0.2)
    pillar(f'{side_name}Porch', sx * (HX + 3.1), PORCH_Y, FLOOR, 7.05, r=0.3)
    K.box('green', min(sx * HX, sx * (HX + 3.1)) - 0.2, PORCH_Y - 0.28, max(sx * HX, sx * (HX + 3.1)) + 0.2, PORCH_Y + 0.28, 7.0, 7.5)
    gable_roof_x(f'{side_name}HallRoof', sx * (HX + 4.85), (PORCH_Y + BACK_Y) / 2, 7.6, 10.7, BACK_Y - PORCH_Y + 5.2, 4.8, ridge_h=0.6)
    ys = [-16.0 + 3.7 * j for j in range(5)]
    for y in ys:
        pillar(f'{side_name}Wing{y:.0f}', sx * (HX + 3.1), y, FLOOR, 7.05, r=0.3)
    K.box('green', sx * (HX + 3.1) - 0.28, -16.2, sx * (HX + 3.1) + 0.28, PORCH_Y, 7.0, 7.5)
    if sx < 0:                                                                 # the west wing is closed
        K.box('timber', -SIDE + 0.1, -16.0, -HX - 5.1, FRONT_Y + 0.2, FLOOR - 0.1, 7.2)
        K.band('green', rect(-SIDE + 0.1, -16.0, -HX - 5.1, FRONT_Y + 0.2), 6.7, 7.25, 0.2)
        for y in ys[:-1]:
            K.opening('door', -HX - 5.1, y + 1.85, FLOOR + 0.25, 2.4, 3.3, 1.0, 0.0, 'rect', 0.2)
    else:                                                                      # the east wing is an open colonnade
        for y in ys:
            pillar(f'eastWingBack{y:.0f}', HX + 8.1, y, FLOOR, 7.05, r=0.3)
        K.box('green', HX + 7.82, -16.2, HX + 8.38, FRONT_Y, 7.0, 7.5)
    gable_roof_y(f'{side_name}WingRoof', sx * (HX + 5.7), -7.0, 7.55, 9.9, 23.2, 2.8)


# ------------------------------------------------------------------ the court's wall and its gates
def wall_x(x0, x1, y):
    K.box('granite', x0, y - 0.7, x1, y + 0.7, -0.2, 1.0)
    K.box('plaster', x0, y - 0.55, x1, y + 0.55, 0.99, 2.6)
    K.prism_x('tile', x0, x1, [(y - 0.9, 2.55), (y + 0.9, 2.55), (y + 0.9, 2.72), (y, 3.3), (y - 0.9, 2.72)])


def wall_y(y0, y1, x):
    K.box('granite', x - 0.7, y0, x + 0.7, y1, -0.2, 1.0)
    K.box('plaster', x - 0.55, y0 - 0.2, x + 0.55, y1 + 0.2, 0.99, 2.62)
    K.prism_y('tile', y0, y1, [(x - 0.9, 2.57), (x + 0.9, 2.57), (x + 0.9, 2.74), (x, 3.32), (x - 0.9, 2.74)])


wx0, wy0, wx1, wy1 = WALL
wall_x(wx0 - 0.7, -5.6, wy0)
wall_x(5.6, wx1 + 0.7, wy0)
wall_x(wx0 - 0.7, wx1 + 0.7, wy1)
wall_y(wy0 + 0.7, wy1 - 0.7, wx0)
wall_y(wy0 + 0.7, EAST_GATE_Y - 3.0, wx1)
wall_y(EAST_GATE_Y + 3.0, wy1 - 0.7, wx1)

# the south gate: three bays of doors between its pillars, on its granite base with steps
K.box('granite', -5.6, wy0 - 2.5, 5.6, wy0 + 2.2, -0.2, COURT_Z + 0.1)
K.box('granite', -3.0, wy0 - 3.6, 3.0, wy0 - 2.45, -0.2, 0.55)
K.box('granite', -3.0, wy0 - 3.05, 3.0, wy0 - 2.45, 0.54, 1.05)
for x in (-4.8, -1.6, 1.6, 4.8):
    for y in (wy0 - 1.5, wy0 + 1.5):
        pillar(f'gate{x:.0f}{y:.0f}', x, y, COURT_Z + 0.1, 4.6, r=0.28)
for x, w in ((-3.2, 3.0), (0.0, 3.0), (3.2, 3.0)):
    K.box('door', x - w / 2 + 0.05, wy0 - 0.1, x + w / 2 - 0.05, wy0 + 0.1, COURT_Z + 0.1, 4.1)
K.band('green', rect(-4.8, wy0 - 1.5, 4.8, wy0 + 1.5), 4.4, 4.95, 0.3)
K.band('blue', rect(-4.8, wy0 - 1.5, 4.8, wy0 + 1.5), 4.93, 5.2, 0.55)
gable_roof_x('southGateRoof', 0.0, wy0, 5.15, 13.4, 6.8, 2.7, ridge_h=0.45)

# the east gate: one bay through the east wall
K.box('granite', wx1 - 1.6, EAST_GATE_Y - 3.0, wx1 + 1.6, EAST_GATE_Y + 3.0, -0.2, 0.5)
for x in (wx1 - 1.2, wx1 + 1.2):
    for y in (EAST_GATE_Y - 2.2, EAST_GATE_Y + 2.2):
        pillar(f'eastGate{x:.0f}{y:.0f}', x, y, 0.5, 3.9, r=0.25)
K.box('door', wx1 - 0.1, EAST_GATE_Y - 2.1, wx1 + 0.1, EAST_GATE_Y + 2.1, 0.5, 3.5)
K.band('green', rect(wx1 - 1.2, EAST_GATE_Y - 2.2, wx1 + 1.2, EAST_GATE_Y + 2.2), 3.75, 4.25, 0.25)
gable_roof_y('eastGateRoof', wx1, EAST_GATE_Y, 4.3, 5.6, 7.4, 2.1)


# ------------------------------------------------------------------ the pines and the woods round the shrine, people
def pine(name, x, y, h):
    """A Korean red pine: a leaning reddish trunk and its crown in flat layered tufts."""
    lr = random.Random(hash(name) & 0xffff)
    lean = lr.uniform(-0.8, 0.8)
    tube(name + 'Trunk', M['jmPineTrunk'], [tuple(PL.p(x, y, -0.1)), tuple(PL.p(x + lean * 0.5, y, h * 0.5)), tuple(PL.p(x + lean, y + 0.3, h * 0.82))], 0.26 * S)
    for k in range(5):
        a = 2 * math.pi * k / 5 + lr.uniform(-0.4, 0.4)
        rr = lr.uniform(0.7, 1.7)
        K.blob('pine', x + lean + rr * math.cos(a), y + 0.3 + rr * math.sin(a), h * lr.uniform(0.66, 0.9), lr.uniform(1.5, 2.1), 0.42)
    K.blob('pine', x + lean, y + 0.3, h, 1.5, 0.45)


trees = []
for _ in range(2600):
    x, y = rng.uniform(-PL.reach, PL.reach) + PL.ox, rng.uniform(-PL.reach, PL.reach) + PL.oy
    rr = rng.uniform(2.6, 3.4)
    front = y < WALL[1]
    if (PL.r(x, y) < PL.reach - rr - 0.6 and not inside(x, y, WALL, rr + 2.5) and not (front and abs(x) < 16.0 + rr)
            and not (x > WALL[2] and abs(y - EAST_GATE_Y) < 3.0 + rr)
            and all(math.hypot(x - ox, y - oy) > rr + orr + 0.2 for ox, oy, orr in trees)):
        trees.append((x, y, rr))
for k, (x, y, rr) in enumerate(trees):
    if y < WALL[1] or k % 3 == 0:
        pine(f'pine{k}', x, y, rng.uniform(7.0, 9.5) if y < WALL[1] else rng.uniform(9.0, 12.0))
    else:
        tree(f'tree{k}', *PL.xy(x, y), h=rr * 3.6 * S, r=rr * S, mat='leafDark', z=PL.p(0, 0, 0).z)
K.people([(rng.uniform(-30.0, 30.0), rng.uniform(-27.0, -8.0), COURT_Z) for _ in range(14)]
         + [(rng.uniform(-1.5, 1.5), rng.uniform(-52.0, -38.0)) for _ in range(4)]
         + [(rng.uniform(-36.0, 36.0), -2.0, FLOOR) for _ in range(3)], PL.people_scale(), seed=1395)

K.build({'granite': M['jmGranite'], 'slab': M['jmSlab'], 'timber': M['jmTimber'], 'pillar': M['jmPillar'], 'door': M['jmDoor'], 'green': M['jmGreen'],
         'blue': M['jmBlue'], 'plaster': M['jmPlaster'], 'tile': M['jmTile'], 'pine': M['jmPine']})
TURN = Matrix.Rotation(math.radians(-8.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('jongmyo')
