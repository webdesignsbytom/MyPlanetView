# Namhansanseong, the mountain fortress south-east of Seoul, in the high-quality look (hq.py, parts.py),
# laid out in metres (its gate and its command post drawn closer together than they are): a stretch of
# the fortress wall of rough granite courses winding over the rolling ground on its ridge, ending at a
# square bastion (chi) on each side, the
# crenellated stone parapet (yeojang) along its outer edge with a gun hole in every merlon and its flat
# coping stones, the earth walk behind it; one of its arched gates through the wall with the gate
# pavilion on top, dark red-brown pillars, green and blue-green beams, its hipped-and-gabled roof of grey
# tiles; up on the rise inside, the Sueojangdae, the two-storey command post on its granite platform, open
# below, its upper storey of lattice walls behind the balcony rail, under its own great roof; the road
# through the gate over the open grass and granite outcrops in front, groups of Korean red pines at the
# back and sides, and people.
# Turned a little towards the camera.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P namhansanseong.py -- namhansanseong-1024.png 1024 namhansanseong.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1626)
PL = Plan(0.04, origin=(0.0, -1.0))
S = PL.S


def dressed(name, base, mortar, vary, w, h, squash=0.72):
    """Big dressed blocks in uneven courses, joints near the stone's colour, so they never read as brick."""
    mat = ashlar(name, base, mortar, vary, w, h, S, rough=0.88)
    for node in mat.node_tree.nodes:
        if node.bl_idname == 'ShaderNodeTexBrick':
            node.offset, node.offset_frequency = 0.37, 2
            node.squash, node.squash_frequency = squash, 3
            node.inputs['Color2'].default_value = (0.95, 0.94, 0.93, 1)
    return cavity(mat, 0.03, 0.5)


M['nhWall'] = cavity(rubble('nhWall', '#b8b1a4', '#77716a', 1.6, 0.75, S, rough=0.9, vary='#9d968a', joint=0.08), 0.03, 0.5)
M['nhParapet'] = dressed('nhParapet', '#bfbab0', '#b3aea4', '#b6b1a7', 1.4, 0.7)
M['nhCap'] = material('nhCap', '#8f8b84', 0.8, vary='#86827b', vary_scale=30, bump=0.2, bump_scale=200)
M['nhGranite'] = dressed('nhGranite', '#b9b5ab', '#afaba1', '#b2aea4', 2.4, 0.9)
M['nhTile'] = material('nhTile', '#474b50', 0.6, vary='#3f4348', vary_scale=40, bump=0.1, bump_scale=200)
M['nhPillar'] = material('nhPillar', '#6b3c2f', 0.65, vary='#60362a', vary_scale=40)
M['nhGreen'] = material('nhGreen', '#3f806e', 0.6, vary='#4a8d7b', vary_scale=40)
M['nhBlue'] = material('nhBlue', '#2f6e78', 0.6, vary='#3a7b84', vary_scale=40)
M['nhBoard'] = material('nhBoard', '#4b3f36', 0.75, vary='#433830', vary_scale=60)
M['nhLattice'] = material('nhLattice', '#c49d68', 0.7, vary='#8a6640', vary_scale=220)
M['nhShade'] = material('nhShade', '#2f2b27', 0.9)
M['nhDoor'] = material('nhDoor', '#4a2c22', 0.7)
M['nhPine'] = material('nhPine', '#33603a', 0.85, vary='#3f6d43', vary_scale=14, bump=0.3, bump_scale=90)
M['nhPineTrunk'] = material('nhPineTrunk', '#7a4a34', 0.8, vary='#6b4030', vary_scale=30)
M['nhRock'] = cavity(material('nhRock', '#a9a49a', 0.85, vary='#9b968c', vary_scale=8, bump=0.6, bump_scale=40), 0.03, 0.45)
M['nhGrass'] = material('nhGrass', '#6a9441', 0.9, vary='#5d8638', vary_scale=10, bump=0.35, bump_scale=300)
M['nhNeedles'] = material('nhNeedles', '#7d7444', 0.93, vary='#6f6a3d', vary_scale=12, bump=0.4, bump_scale=300)
M['nhWalk'] = material('nhWalk', '#b89f7a', 0.95, vary='#a88f6c', vary_scale=20, bump=0.4, bump_scale=300)
M['nhRoad'] = cavity(rubble('nhRoad', '#b7b0a2', '#928b7e', 0.9, 0.7, S, vary='#aaa395', joint=0.06), 0.02, 0.6)
M['nhSoil'] = material('nhSoil', '#6e5640', 0.95, vary='#7a6249', vary_scale=12, bump=0.4, bump_scale=120)
M['nhSand'] = cavity(banded(material('nhSand', '#c2a67a', 0.9, vary='#b5996c', vary_scale=8, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.006, strength=0.3), 0.03, 0.5)
M['nhClay'] = banded(material('nhClay', '#a07c5a', 0.92, vary='#926f4f', vary_scale=10, bump=0.4, bump_scale=90), 'Z', 0.314 / 0.005, strength=0.25)

H = 6.0                                           # the wall's outer face
HALF_TOP, HALF_OUT, HALF_IN = 1.7, 2.4, 1.9       # its half widths: the top, the outer foot, the inner foot
GATE_X = 9.5                                      # the gate block's half length
SX, SY = -13.0, 16.0                              # the command post


def yw(X):
    """The wall's line: it winds back up the slope on both sides of the gate."""
    return -10.0 + 14.0 * (X / 40.0) ** 2


def slope(X):
    return 28.0 * X / 40.0 ** 2


def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def terrain(X, Y):
    """The rolling ground: rising gently northwards, a low ridge under the wall, the rise of the command
    post; brought down near the base's rim so its edge stays low."""
    raw = (1.0 + 0.055 * (Y + 8.0) + 1.1 * math.sin(X / 12.0 + 0.5) * math.sin(Y / 10.0 + 1.2)
           + 2.2 * math.exp(-((Y - yw(X)) / 13.0) ** 2) + 6.5 * math.exp(-((X - SX) ** 2 + (Y - SY) ** 2) / 160.0))
    return raw * (1.0 - smooth(PL.reach - 8.0, PL.reach - 0.5, PL.r(X, Y)))


def top(X):
    """The wall's top: its outer foot's ground and the face's height."""
    return terrain(X, yw(X) - HALF_OUT) + H


def across(X, Y):
    """How far a point lies inside the wall's line (metres, negative outside)."""
    return (Y - yw(X)) / math.sqrt(1.0 + slope(X) ** 2)


def frame(X):
    """The wall's middle at X, its direction along and its normal inwards."""
    L = math.sqrt(1.0 + slope(X) ** 2)
    return (X, yw(X)), (1.0 / L, slope(X) / L), (-slope(X) / L, 1.0 / L)


def within(pts, m):
    return all(PL.r(x, y) < PL.reach - m for x, y in pts)


CHI_L, CHI_OUT = 7.0, 3.0                         # the bastions at the wall's ends: their length along it, how far they stand out


def chi_corners(X):
    (cx, cy), (tx, ty), (nx, ny) = frame(X)
    return [(cx + tx * u - nx * v, cy + ty * u - ny * v) for u in (-CHI_L / 2, CHI_L / 2) for v in (-HALF_IN, HALF_OUT + CHI_OUT)]


GROUPS = [(6.0, 28.0), (16.0, 22.0), (25.0, 13.0), (21.0, 5.0)]                 # tidy groups of pines behind the wall, clear of the command post
XE = max(X / 2.0 for X in range(30, 90) if within(chi_corners(X / 2.0), 1.6))     # where the wall ends at its bastions (both sides alike)
GATE_Z = terrain(0.0, yw(0.0) - HALF_OUT)        # the road's level at the gate


# ------------------------------------------------------------------ the ground: the rampart's earth walk behind the wall, the road through the gate
def gh(X, Y):
    g = terrain(X, Y)
    d = across(X, Y)
    if d > HALF_IN - 0.3:
        w = smooth(12.0, 20.0, abs(X)) * (1.0 - smooth(XE + 1.0, XE + 6.0, abs(X)))
        walk = top(X) - 0.5 - 0.45 * max(0.0, d - 4.5)
        g = g + w * max(0.0, walk - g)
    if abs(X) < 3.4 and d > -40.0:                                             # the road: level through the gate, then with the lie of the land
        near = 1.0 - smooth(4.0, 14.0, abs(d))
        road = GATE_Z * near + terrain(0.0, Y) * (1.0 - near)
        g = g + (road - g) * (1.0 - smooth(2.4, 3.4, abs(X)))
    return max(g, -2.6)


NAMES = ['nhGrass', 'nhNeedles', 'nhWalk', 'nhRoad', 'nhSoil', 'nhSand', 'nhClay']
GRASS, NEEDLES, WALK, ROAD, SOIL, SAND, CLAY = range(len(NAMES))


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    d = across(X, Y)
    if abs(X) < 2.6 and d > -40.0:
        return ROAD
    if abs(X - SX) < 12.5 and abs(Y - SY) < 9.5:
        return WALK
    if HALF_IN - 0.4 < d < 5.0 and 14.0 < abs(X) < XE + 2.0:
        return WALK
    if any(math.hypot(X - gx, Y - gy) < 6.5 for gx, gy in GROUPS):
        return NEEDLES
    return GRASS


def side(z, x, y):
    """The cut down the base's edge: the ground's cover, its soil, then weathered granite sands and clays."""
    t = gh(*plan_of(x, y)) * S
    if z > t - 0.008:
        return pick(z, 1.0, x, y)
    if z > t - 0.022:
        return SOIL
    u = z + 0.01 * math.sin(math.atan2(y, x) * 3.0 + 0.8)
    return CLAY if math.sin(u * 90.0) + 0.5 * math.sin(u * 215.0 + 1.3) > 0.6 else SAND


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M[n] for n in NAMES], pick, rings=360, segs=1000, side=side, side_rows=40)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ------------------------------------------------------------------ the wall: one solid along its line on each side of the gate, then its parapet
def wall_run(name, xs):
    bm = bmesh.new()
    rings = []
    for X in xs:
        (cx, cy), _, (nx, ny) = frame(X)
        pts = [(cx - nx * HALF_OUT, cy - ny * HALF_OUT), (cx - nx * HALF_TOP, cy - ny * HALF_TOP), (cx + nx * HALF_TOP, cy + ny * HALF_TOP), (cx + nx * HALF_IN, cy + ny * HALF_IN)]
        zb = min(terrain(*pts[0]), gh(*pts[3])) - 1.2
        zt = top(X)
        rings.append([bm.verts.new(PL.p(*pts[0], zb)), bm.verts.new(PL.p(*pts[1], zt)), bm.verts.new(PL.p(*pts[2], zt)), bm.verts.new(PL.p(*pts[3], zb))])
    for a, b in zip(rings, rings[1:]):
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    finish(name, bm, M['nhWall'])


n = int((XE - GATE_X) / 1.2) + 1
run = [GATE_X - 0.2 + (XE - GATE_X + 0.2) * k / n for k in range(n + 1)]
wall_run('wallWest', [-X for X in reversed(run)])
wall_run('wallEast', run)


def merlon(px, py, zt, a, nx, ny, length=3.0, thick=0.76):
    """One stretch of the parapet at (px, py), its outer face towards -(nx, ny): its stone merlon with a gun hole, and its coping stone."""
    K.turned_box('parapet', px, py, length, thick, zt - 0.25, zt + 1.4, a)
    K.turned_box('cap', px, py, length + 0.2, thick + 0.2, zt + 1.39, zt + 1.58, a)
    K.opening('shade', px - nx * thick / 2, py - ny * thick / 2, zt + 0.5, 0.26, 0.42, -nx, -ny, 'rect', 0.3)
    K.opening('shade', px + nx * thick / 2, py + ny * thick / 2, zt + 0.5, 0.26, 0.42, nx, ny, 'rect', 0.3)


for k in range(-14, 15):
    X = 3.4 * k
    (cx, cy), (tx, ty), (nx, ny) = frame(X)
    if GATE_X + 1.6 < abs(X) < XE - CHI_L / 2 - 1.4:
        merlon(cx - nx * (HALF_TOP - 0.38), cy - ny * (HALF_TOP - 0.38), top(X), math.atan2(ty, tx), nx, ny)


# ------------------------------------------------------------------ the bastions (chi) where the wall ends: a square of wall standing out, merlons round it
for sx in (-1.0, 1.0):
    X = sx * XE
    (cx, cy), (tx, ty), (nx, ny) = frame(X)
    zt = top(X) + 0.1
    pts = [(cx + tx * u - nx * v, cy + ty * u - ny * v) for u, v in ((-CHI_L / 2, -HALF_IN), (CHI_L / 2, -HALF_IN), (CHI_L / 2, HALF_OUT + CHI_OUT), (-CHI_L / 2, HALF_OUT + CHI_OUT))]
    zb = min(terrain(x, y) for x, y in pts) - 1.2
    K.solid('wall', pts, zb, zt)
    a = math.atan2(ty, tx)
    front = HALF_OUT + CHI_OUT - 0.38
    for u in (-2.35, 0.0, 2.35):                                               # along its front
        merlon(cx + tx * u - nx * front, cy + ty * u - ny * front, zt, a, nx, ny, length=1.9)
    for v in (HALF_OUT + CHI_OUT - 1.4, HALF_OUT - 0.9, -0.4):                 # down its end, away from the gate
        u = sx * (CHI_L / 2 - 0.38)
        merlon(cx + tx * u - nx * v, cy + ty * u - ny * v, zt, a + math.pi / 2, sx * tx, sx * ty, length=1.7)
    u = -sx * (CHI_L / 2 - 0.38)                                               # its flank towards the gate, beyond the wall's face
    merlon(cx + tx * u - nx * (HALF_OUT + 1.6), cy + ty * u - ny * (HALF_OUT + 1.6), zt, a + math.pi / 2, -sx * tx, -sx * ty, length=1.9)


# ------------------------------------------------------------------ the gate: its arched passage through the wall, its pavilion on top
GY = yw(0.0)
GATE_TOP = top(0.0) + 0.15
K.box('granite', -GATE_X, GY - HALF_OUT, GATE_X, GY + HALF_OUT, GATE_Z - 1.2, GATE_TOP)
for y, ny in ((GY - HALF_OUT, -1.0), (GY + HALF_OUT, 1.0)):
    K.relief('granite', 0.0, y, 0.0, ny, -0.2, 0.45, [(u, GATE_Z + v) for u, v in K.arch_band(5.4, 6.6, 4.0, 5.2, 'round')])
    K.opening('shade', 0.0, y + ny * 0.3, GATE_Z, 4.0, 5.2, 0.0, ny, 'round', 0.3)
COLS_X, COLS_Y = (-6.4, -3.2, 0.0, 3.2, 6.4), (GY - 1.4, GY + 1.4)
for x in COLS_X:
    for y in COLS_Y:
        column(f'gateCol{x:+.0f}{y:+.0f}', M['nhPillar'], *PL.xy(x, y), PL.p(0, 0, GATE_TOP).z, 3.3 * S, 0.27 * S, cap_mat=M['nhGreen'], segs=12)
K.band('green', rect(-6.4, GY - 1.4, 6.4, GY + 1.4), GATE_TOP + 3.1, GATE_TOP + 3.6, 0.28)
K.band('blue', rect(-6.4, GY - 1.4, 6.4, GY + 1.4), GATE_TOP + 3.58, GATE_TOP + 3.9, 0.55)
K.box('board', -6.4, GY + 1.25, 6.4, GY + 1.4, GATE_TOP, GATE_TOP + 3.1)
K.east_roof('gateRoof', M['nhTile'], 0.0, GY, GATE_TOP + 3.85, 12.8 + 3.8, 2.8 + 3.8, 7.0, 3.2, 0.55, gable=0.6, gable_mat=M['nhBoard'], ridge_h=0.5,
            roll_r=0.11, roll_step=0.55)
for X in (-7.75, -4.65, -1.55, 1.55, 4.65, 7.75):                              # the parapet along the gate's outer edge
    merlon(X, GY - HALF_OUT + 0.3, GATE_TOP, 0.0, 0.0, 1.0, length=2.75, thick=0.6)


# ------------------------------------------------------------------ the Sueojangdae: its platform, the open lower storey, the lattice upper storey, the roof
PZ = max(terrain(SX + dx, SY + dy) for dx in (-10.0, 10.0) for dy in (-7.0, 7.0)) + 0.6
PZ0 = min(terrain(SX + dx, SY + dy) for dx in (-10.5, 10.5) for dy in (-7.5, 7.5)) - 0.8
K.box('granite', SX - 10.0, SY - 7.0, SX + 10.0, SY + 7.0, PZ0, PZ)
K.band('granite', rect(SX - 10.0, SY - 7.0, SX + 10.0, SY + 7.0), PZ - 0.3, PZ + 0.02, 0.2)
for k, w in enumerate((5.4, 5.2, 5.0)):
    K.box('granite', SX - w / 2, SY - 7.0 - 0.6 * (3 - k), SX + w / 2, SY - 6.9, PZ0, PZ - 0.25 * (2 - k) - 0.05)
OX, OY = 8.0, 5.4
for x in (-8.0, -4.8, -1.6, 1.6, 4.8, 8.0):
    for y in (-5.4, -1.8, 1.8, 5.4):
        inner = abs(x) < 6.0 and abs(y) < 3.0
        h = 8.5 if inner else 4.6
        column(f'cmdCol{x:+.0f}{y:+.0f}', M['nhPillar'], *PL.xy(SX + x, SY + y), PL.p(0, 0, PZ).z, h * S, 0.32 * S, cap_mat=M['nhGreen'], segs=12)
K.box('board', SX - OX - 0.3, SY - OY - 0.3, SX + OX + 0.3, SY + OY + 0.3, PZ + 4.55, PZ + 4.95)
K.band('green', rect(SX - OX - 0.3, SY - OY - 0.3, SX + OX + 0.3, SY + OY + 0.3), PZ + 4.2, PZ + 4.9, 0.12)
K.parapet(rect(SX - OX, SY - OY, SX + OX, SY + OY), PZ + 4.95, closed=True, h=0.9, spacing=0.55, role='rail')
CORE = rect(SX - 5.2, SY - 2.2, SX + 5.2, SY + 2.2)
K.solid('lattice', CORE, PZ + 4.9, PZ + 8.2)
for x in (-5.2, -2.6, 0.0, 2.6, 5.2):
    for y in (-2.2, 2.2):
        K.box('pillar', SX + x - 0.16, SY + y - 0.16, SX + x + 0.16, SY + y + 0.16, PZ + 4.9, PZ + 8.2)
for x in (-5.2, 5.2):
    K.box('pillar', SX + x - 0.16, SY - 0.16, SX + x + 0.16, SY + 0.16, PZ + 4.9, PZ + 8.2)
K.band('green', CORE, PZ + 7.8, PZ + 8.45, 0.18)
K.band('blue', CORE, PZ + 8.43, PZ + 8.8, 0.6)
K.band('green', rect(SX - OX, SY - OY, SX + OX, SY + OY), PZ + 3.9, PZ + 4.25, 0.2)
K.east_roof('cmdRoof', M['nhTile'], SX, SY, PZ + 8.9, 2 * OX + 5.0, 2 * OY + 5.0, 9.0, 5.0, 0.65, gable=0.6, gable_mat=M['nhBoard'], ridge_h=0.7,
            roll_r=0.13, roll_step=0.6)


# ------------------------------------------------------------------ granite outcrops on the open grass, groups of Korean red pines, people
outcrops = []
for _ in range(600):
    x, y = rng.uniform(-PL.reach, PL.reach) + PL.ox, rng.uniform(-PL.reach, PL.reach) + PL.oy
    if (PL.r(x, y) < PL.reach - 3.0 and (across(x, y) < -6.0 or across(x, y) > 9.0) and abs(x) > 6.0
            and not (abs(x - SX) < 13.0 and abs(y - SY) < 10.0) and all(math.hypot(x - ox, y - oy) > 7.0 for ox, oy in outcrops)):
        outcrops.append((x, y))
for x, y in outcrops[:22]:
    for j in range(rng.randint(1, 3)):
        K.blob('rock', x + rng.uniform(-1.2, 1.2), y + rng.uniform(-1.2, 1.2), gh(x, y) + rng.uniform(-0.1, 0.3), rng.uniform(0.7, 1.4), 0.55)


def pine(name, x, y, h, z):
    """A Korean red pine: a leaning reddish trunk and its crown in flat layered tufts."""
    lr = random.Random(hash(name) & 0xffff)
    lean = lr.uniform(-0.9, 0.9)
    tube(name + 'Trunk', M['nhPineTrunk'], [tuple(PL.p(x, y, z)), tuple(PL.p(x + lean * 0.5, y, z + h * 0.5)), tuple(PL.p(x + lean, y + 0.3, z + h * 0.82))], 0.24 * S)
    for k in range(5):
        a = 2 * math.pi * k / 5 + lr.uniform(-0.4, 0.4)
        rr = lr.uniform(0.7, 1.6)
        K.blob('pine', x + lean + rr * math.cos(a), y + 0.3 + rr * math.sin(a), z + h * lr.uniform(0.66, 0.9), lr.uniform(1.4, 2.0), 0.42)
    K.blob('pine', x + lean, y + 0.3, z + h, 1.4, 0.45)


for g, (gx, gy) in enumerate(GROUPS):
    lr = random.Random(g * 17 + 3)
    for k in range(5):
        a = 2 * math.pi * k / 5 + lr.uniform(-0.3, 0.3)
        rr = 0.0 if k == 0 else 3.6
        x, y = gx + rr * math.cos(a), gy + rr * math.sin(a)
        if PL.r(x, y) < PL.reach - 4.8 and across(x, y) > 8.0:
            pine(f'pine{g}_{k}', x, y, lr.uniform(8.5, 11.0), gh(x, y) - 0.15)

spots = [(rng.uniform(-1.6, 1.6), rng.uniform(-34.0, -15.0)) for _ in range(5)] + [(rng.uniform(-1.6, 1.6), rng.uniform(-6.0, 2.0)) for _ in range(2)]
for X in (-22.0, -17.0, 17.0, 23.0):
    (cx, cy), _, (nx, ny) = frame(X)
    spots.append((cx + nx * 3.0, cy + ny * 3.0))
K.people([(x, y, gh(x, y)) for x, y in spots]
         + [(SX + rng.uniform(-6.0, 6.0), SY - 6.2, PZ) for _ in range(3)] + [(SX + 3.0, SY - 4.7, PZ + 4.95), (1.6, GY - 1.0, GATE_TOP)],
         PL.people_scale(), seed=1626)

K.build({'granite': M['nhGranite'], 'parapet': M['nhParapet'], 'cap': M['nhCap'], 'shade': M['nhShade'], 'door': M['nhDoor'], 'board': M['nhBoard'],
         'green': M['nhGreen'], 'blue': M['nhBlue'], 'rail': M['nhBoard'], 'pillar': M['nhPillar'], 'lattice': M['nhLattice'], 'rock': M['nhRock'],
         'pine': M['nhPine'], 'wall': M['nhWall']})
TURN = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('namhansanseong')
