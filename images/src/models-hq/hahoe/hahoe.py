# Hahoe Folk Village in the bend of the Nakdong river, in the high-quality look (hq.py, parts.py), laid out
# in metres (the houses drawn closer together than they are): the head house Yangjindang behind its
# stone-and-earth wall under tile coping, its men's hall high on a granite base with its open wooden hall
# and paper doors under a hip-and-gable roof of grey tiles, the women's house behind in a U round its yard;
# Chunghyodang, the second tiled house, and its gate; ten thatched houses of earth plaster on low stone
# bases, their posts and beams of weathered timber, their paper doors and wooden verandas, under round
# thatch, each with its yard wall of stones in earth under straw; the old zelkova of the village shrine in
# its stone ring; the earth lanes, the fields, the white sand bank of the river's bend and the water, the
# ferry, the pines along the banks, and people. Turned a little towards the camera.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P hahoe.py -- hahoe-1024.png 1024 hahoe.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1984)
PL = Plan(0.046, origin=(0.0, 5.0))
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


M['hhGranite'] = dressed('hhGranite', '#b7b1a5', '#aca69a', '#b0aa9e', 1.6, 0.55)
M['hhStone'] = cavity(rubble('hhStone', '#aaa293', '#8c8477', 0.7, 0.45, S, vary='#a0988a', joint=0.1), 0.02, 0.6)
M['hhEarth'] = cavity(rubble('hhEarth', '#a39885', '#c6aa7f', 0.55, 0.38, S, vary='#988d7a', joint=0.17), 0.02, 0.55)
M['hhTile'] = material('hhTile', '#474b50', 0.6, vary='#3f4348', vary_scale=40, bump=0.1, bump_scale=200)
M['hhThatch'] = cavity(thatch('hhThatch', '#bca679', '#806c4b', scale=110.0, streak=12.0), 0.04, 0.4)
M['hhStraw'] = cavity(thatch('hhStraw', '#c4ad7e', '#8a7550', scale=110.0, streak=12.0), 0.04, 0.4)
M['hhMud'] = cavity(material('hhMud', '#c9ae86', 0.9, vary='#bea27a', vary_scale=12, bump=0.2, bump_scale=150), 0.02, 0.5)
M['hhPlaster'] = cavity(material('hhPlaster', '#e8e3d7', 0.75, vary='#ded9cd', vary_scale=14, bump=0.05, bump_scale=200), 0.02, 0.55)
M['hhTimber'] = material('hhTimber', '#6e5b4a', 0.75, vary='#635141', vary_scale=40)
M['hhBoard'] = material('hhBoard', '#5a4b3e', 0.78, vary='#514336', vary_scale=60)
M['hhGable'] = material('hhGable', '#5d5147', 0.78, vary='#544940', vary_scale=60)
M['hhPaper'] = material('hhPaper', '#ece3cd', 0.85, vary='#e3d9c1', vary_scale=20)
M['hhShade'] = material('hhShade', '#2f2924', 0.9)
M['hhPine'] = material('hhPine', '#33603a', 0.85, vary='#3f6d43', vary_scale=14, bump=0.3, bump_scale=90)
M['hhPineTrunk'] = material('hhPineTrunk', '#7a4a34', 0.8, vary='#6b4030', vary_scale=30)
M['hhGrass'] = material('hhGrass', '#74a046', 0.9, vary='#679240', vary_scale=10, bump=0.35, bump_scale=300)
M['hhYard'] = material('hhYard', '#cdb893', 0.95, vary='#c2ad88', vary_scale=14, bump=0.3, bump_scale=300)
M['hhLane'] = material('hhLane', '#b89c74', 0.95, vary='#ab8f68', vary_scale=20, bump=0.4, bump_scale=300)
M['hhSand'] = material('hhSand', '#e7dfcb', 0.9, vary='#ddd3bb', vary_scale=10, bump=0.3, bump_scale=250)
M['hhWater'] = material('hhWater', '#4a8aa3', 0.06, vary='#5697ae', vary_scale=4, coat=0.8, bump=0.05, bump_scale=40)
M['hhCrop'] = banded(material('hhCrop', '#5f8c36', 0.9, vary='#6d9a40', vary_scale=10, bump=0.4, bump_scale=200), 'X', 0.314 / (1.2 * S), strength=0.5)
M['hhSoil'] = material('hhSoil', '#6e5640', 0.95, vary='#7a6249', vary_scale=12, bump=0.4, bump_scale=120)
M['hhSideSand'] = cavity(banded(material('hhSideSand', '#c2a67a', 0.9, vary='#b5996c', vary_scale=8, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.006, strength=0.3), 0.03, 0.5)
M['hhClay'] = banded(material('hhClay', '#a07c5a', 0.92, vary='#926f4f', vary_scale=10, bump=0.4, bump_scale=90), 'Z', 0.314 / 0.005, strength=0.25)

GZ = 0.9                                         # the village's ground
RC = (0.0, 55.0)                                 # the middle of the river's bend
RV, RS, RW = 64.0, 68.0, 76.0                    # the village's edge, the sand's edge, the far bank
WZ, FZ = -0.7, 0.4                               # the water, the far bank
YJ = (-12.0, -2.0, 6.0, 21.0)                    # Yangjindang's wall
CH = (9.5, 8.0, 20.5, 21.0)                      # Chunghyodang's wall
YJ_GATE, CH_GATE = -10.0, 16.5
# the thatched houses: name, middle, width, depth, turn (degrees), yard depth (0: no yard wall), the yard gate
CHOGA = [('h1', -22.0, 4.5, 7.6, 4.4, 6.0, 3.0, 1.5), ('h2', -22.0, 15.5, 7.6, 4.4, 12.0, 2.8, -1.0),
         ('h3', -15.0, 27.0, 7.6, 4.4, 30.0, 0.0, 0.0), ('h4', -3.0, 28.5, 7.6, 4.4, -2.0, 3.0, 0.5),
         ('h5', 9.3, 28.3, 7.6, 4.4, 6.0, 3.0, -0.5), ('h6', 25.8, 9.5, 6.6, 4.0, 0.0, 0.0, 0.0),
         ('h7', 16.0, 0.0, 7.6, 4.4, -8.0, 0.0, 0.0)]
LANES = [([(-14.0, -3.5), (-9.0, -5.5), (4.0, -6.0), (10.0, -6.0)], 2.6),
         ([(-2.0, -6.0), (-2.0, -13.5)], 2.4),
         ([(YJ_GATE, -2.4), (YJ_GATE, -5.4)], 2.0),
         ([(-14.0, -3.5), (-14.0, 20.0)], 2.2),
         ([(7.75, -6.0), (7.75, 21.6)], 2.0),
         ([(7.75, 6.0), (CH_GATE, 6.0), (CH_GATE, 7.6)], 1.8)]
FIELDS = [(-32.0, 21.5, -23.0, 27.0), (-18.0, -40.0, 16.0, -22.0)]
ZELKOVA = (18.5, 25.5)
PINES = [(25.5, -2.5), (28.0, 0.5), (24.0, 17.5), (23.5, 21.5)]
FERRY = (-2.0, -16.5)


def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def frame(cx, cy, deg):
    """A house's own frame: u along its ridge, v from its front (-v) to its back, turned by deg."""
    a = math.radians(deg)
    c, s_ = math.cos(a), math.sin(a)
    return lambda u, v: (cx + c * u - s_ * v, cy + s_ * u + c * v)


def quad(f, u0, v0, u1, v1):
    return [f(u0, v0), f(u1, v0), f(u1, v1), f(u0, v1)]


def in_poly(p, poly, m=0.0):
    """Inside a convex outline (anticlockwise), or within m metres of it."""
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if ((bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax)) / math.hypot(bx - ax, by - ay) < -m:
            return False
    return True


def overlap(p, q):
    """Two convex outlines overlap (separating axes)."""
    for poly in (p, q):
        for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
            nx, ny = by - ay, ax - bx
            a = [nx * x + ny * y for x, y in p]
            b = [nx * x + ny * y for x, y in q]
            if max(a) < min(b) or max(b) < min(a):
                return False
    return True


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# the footprints (house, yard wall and eaves), checked against each other, the lanes, the river and the rim
FOOT = {name: quad(frame(cx, cy, deg), -w / 2 - (1.7 if fy else 1.1), -d / 2 - (fy + 0.6 if fy else 1.3), w / 2 + (1.7 if fy else 1.1), d / 2 + 1.4)
        for name, cx, cy, w, d, deg, fy, _ in CHOGA}
FOOT['yangjindang'] = rect(YJ[0] - 0.7, YJ[1] - 0.7, YJ[2] + 0.7, YJ[3] + 0.7)
FOOT['chunghyodang'] = rect(CH[0] - 0.7, CH[1] - 0.7, CH[2] + 0.7, CH[3] + 0.7)
YARDS = [quad(frame(cx, cy, deg), -w / 2 - 1.2, -d / 2 - fy, w / 2 + 1.2, d / 2) for name, cx, cy, w, d, deg, fy, _ in CHOGA if fy]
names = list(FOOT)
for i, a in enumerate(names):
    for b in names[i + 1:]:
        if overlap(FOOT[a], FOOT[b]):
            print(f'  CLASH {a} {b}')
    for x, y in FOOT[a]:
        if math.hypot(x - RC[0], y - RC[1]) > RV - 0.5 or PL.r(x, y) > PL.reach - 0.8:
            print(f'  CLASH {a} edge {x:.1f},{y:.1f}')


def lane_points(step=0.6):
    for pts, width in LANES:
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
            for k in range(n + 1):
                yield x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n, width


for x, y, width in lane_points(1.0):
    if min(math.hypot(x - YJ_GATE, y - YJ[1]), math.hypot(x - CH_GATE, y - CH[1])) < 2.5:
        continue                                                   # the lanes run up to the gates
    for name in names:
        if in_poly((x, y), FOOT[name], width / 2 - 0.4):
            print(f'  CLASH lane {name} {x:.1f},{y:.1f}')


def on_lane(X, Y):
    for pts, width in LANES:
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            dx, dy = x1 - x0, y1 - y0
            t = min(1.0, max(0.0, ((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy)))
            if math.hypot(X - x0 - t * dx, Y - y0 - t * dy) < width / 2:
                return True
    return False


# ------------------------------------------------------------------ the ground: the village, the sand bank, the river, the far bank
def gh(X, Y):
    d = math.hypot(X - RC[0], Y - RC[1])
    if d < RS:
        return GZ + (0.35 - GZ) * smooth(RV - 1.0, RV + 1.0, d) - 0.35 * smooth(RV + 1.0, RS, d)
    if d < RW:
        return WZ * smooth(RS, RS + 1.2, d)
    return WZ + (FZ - WZ) * smooth(RW, RW + 1.6, d)


NAMES = ['hhGrass', 'hhYard', 'hhLane', 'hhSand', 'hhWater', 'hhCrop', 'hhSoil', 'hhSideSand', 'hhClay']
GRASS, YARD, LANE, SAND, WATER, CROP, SOIL, SIDESAND, CLAY = range(len(NAMES))


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    d = math.hypot(X - RC[0], Y - RC[1])
    if RS + 0.25 < d < RW + 0.25:
        return WATER
    if d >= RW + 0.25:
        if d < RW + 2.6:
            return SAND
        return CROP if any(x0 < X < x1 and y0 < Y < y1 for x0, y0, x1, y1 in FIELDS) else GRASS
    if d > RV + 0.6:
        return SAND
    if d > RV - 1.0:
        return GRASS
    if on_lane(X, Y):
        return LANE
    if any(x0 < X < x1 and y0 < Y < y1 for x0, y0, x1, y1 in (YJ, CH)) or any(in_poly((X, Y), q) for q in YARDS):
        return YARD
    if any(x0 < X < x1 and y0 < Y < y1 for x0, y0, x1, y1 in FIELDS):
        return CROP
    return GRASS


def side(z, x, y):
    """The cut down the base's edge: the ground's cover, its soil, then sands and clays."""
    top = gh(*plan_of(x, y)) * S
    if z > top - 0.008:
        return pick(z, 1.0, x, y)
    if z > top - 0.022:
        return SOIL
    u = z + 0.01 * math.sin(math.atan2(y, x) * 3.0 + 0.8)
    return CLAY if math.sin(u * 90.0) + 0.5 * math.sin(u * 215.0 + 1.3) > 0.6 else SIDESAND


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M[n] for n in NAMES], pick, rings=360, segs=1000, side=side, side_rows=40)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def tbox(f, role, u0, v0, u1, v1, z0, z1):
    """A box in a house's frame, its heights from the village's ground."""
    K.solid(role, quad(f, u0, v0, u1, v1), GZ + z0, GZ + z1)


def turned(cx, cy, deg, draw):
    """Draws objects with draw() about (cx, cy), then turns them by deg (the roofs, drawn along x)."""
    before = set(bpy.data.objects)
    draw()
    c = PL.p(cx, cy, 0.0)
    turn = Matrix.Translation((c.x, c.y, 0.0)) @ Matrix.Rotation(math.radians(deg), 4, 'Z') @ Matrix.Translation((-c.x, -c.y, 0.0))
    for ob in set(bpy.data.objects) - before:
        ob.matrix_world = turn @ ob.matrix_world


def door(f, uc, vf, z0, w, h, role, mullions=True):
    """A door on the wall face at v = vf: its panel (paper or boards) in a frame of timber."""
    tbox(f, role, uc - w / 2, vf - 0.04, uc + w / 2, vf + 0.1, z0, z0 + h)
    for su in (-1, 1):
        tbox(f, 'timber', uc + su * w / 2 - 0.06, vf - 0.065, uc + su * w / 2 + 0.06, vf + 0.1, z0 - 0.06, z0 + h + 0.06)
    for zz in (z0, z0 + h):
        tbox(f, 'timber', uc - w / 2, vf - 0.06, uc + w / 2, vf + 0.1, zz - 0.06, zz + 0.06)
    if mullions:
        tbox(f, 'timber', uc - 0.03, vf - 0.055, uc + 0.03, vf + 0.1, z0, z0 + h)
        tbox(f, 'timber', uc - w / 2, vf - 0.05, uc + w / 2, vf + 0.1, z0 + h * 0.55 - 0.03, z0 + h * 0.55 + 0.03)


# ------------------------------------------------------------------ the thatched houses and their yard walls
def straw_wall(f, u0, v0, u1, v1, top):
    """A yard wall of stones in earth, capped with straw (u0..u1 x v0..v1 its body)."""
    tbox(f, 'earth', u0, v0, u1, v1, -0.2, top)
    tbox(f, 'straw', u0 - 0.12, v0 - 0.12, u1 + 0.12, v1 + 0.12, top - 0.03, top + 0.15)
    tbox(f, 'straw', u0 - 0.04, v0 - 0.04, u1 + 0.04, v1 + 0.04, top + 0.15, top + 0.31)


def choga(name, cx, cy, w, d, deg, fy, gate_u):
    f = frame(cx, cy, deg)
    tbox(f, 'stone', -w / 2 - 0.5, -d / 2 - 0.6, w / 2 + 0.5, d / 2 + 0.45, -0.3, 0.42)
    tbox(f, 'mud', -w / 2, -d / 2, w / 2, d / 2, 0.38, 2.45)
    n = max(3, round(w / 2.5))
    bw = w / n
    for k in range(n + 1):
        u = -w / 2 + bw * k
        tbox(f, 'timber', u - 0.12, -d / 2 - 0.07, u + 0.12, -d / 2 + 0.14, 0.38, 2.4)
    for u in (-w / 2, w / 2):
        tbox(f, 'timber', u - 0.12, d / 2 - 0.14, u + 0.12, d / 2 + 0.07, 0.38, 2.4)
    for v0, v1 in ((-d / 2 - 0.09, -d / 2 + 0.12), (d / 2 - 0.12, d / 2 + 0.09)):
        tbox(f, 'timber', -w / 2 - 0.14, v0, w / 2 + 0.14, v1, 2.02, 2.32)
    for k in range(n):
        uc = -w / 2 + bw * (k + 0.5)
        if k == 0:
            door(f, uc, -d / 2, 0.58, 1.1, 1.4, 'board', mullions=False)        # the kitchen
        else:
            door(f, uc, -d / 2, 0.86, 1.0, 1.05, 'paper')
    tbox(f, 'board', -w / 2 + bw + 0.1, -d / 2 - 0.95, w / 2 - 0.1, -d / 2 - 0.02, 0.36, 0.62)
    turned(cx, cy, deg, lambda: K.east_roof(name + 'Roof', M['hhThatch'], cx, cy, GZ + 2.68, w + 2.0, d + 2.4, max(w - d, 1.2), 2.1, 0.0,
                                            rolls=False, curve=0.6, ridge_h=0.32, hips=False))
    if fy:
        vf, uw = -d / 2 - fy, w / 2 + 1.2
        straw_wall(f, -uw - 0.3, vf - 0.3, gate_u - 1.1, vf + 0.3, 1.45)
        straw_wall(f, gate_u + 1.1, vf - 0.3, uw + 0.3, vf + 0.3, 1.45)
        for u in (-uw, uw):
            straw_wall(f, u - 0.3, vf + 0.3, u + 0.3, -d / 2 + 0.3, 1.43)


for spec in CHOGA:
    choga(*spec)


# ------------------------------------------------------------------ the tiled houses: Yangjindang and Chunghyodang
def tiled(name, cx, cy, w, d, deg, base_h, wall_h, roof_h, bays, open_bays, paljak):
    """A tiled house of the gentry: a granite base and steps, white walls between timber posts, paper
    doors and an open wooden hall, a veranda, under a hip-and-gable (paljak) or a gabled roof."""
    f = frame(cx, cy, deg)
    tbox(f, 'granite', -w / 2 - 0.7, -d / 2 - 0.8, w / 2 + 0.7, d / 2 + 0.7, -0.3, base_h)
    steps = max(2, round(base_h / 0.33))
    for k in range(1, steps):
        tbox(f, 'granite', -1.3 - 0.05 * k, -d / 2 - 0.8 - 0.42 * k, 1.3 + 0.05 * k, -d / 2 - 0.6, -0.3, base_h * (steps - k) / steps)
    tbox(f, 'plaster', -w / 2, -d / 2, w / 2, d / 2, base_h - 0.05, base_h + wall_h)
    bw = w / bays
    for k in range(bays + 1):
        u = -w / 2 + bw * k
        tbox(f, 'timber', u - 0.15, -d / 2 - 0.08, u + 0.15, -d / 2 + 0.15, base_h - 0.05, base_h + wall_h - 0.02)
        tbox(f, 'timber', u - 0.15, d / 2 - 0.15, u + 0.15, d / 2 + 0.08, base_h - 0.05, base_h + wall_h - 0.02)
    for v0, v1 in ((-d / 2 - 0.1, -d / 2 + 0.12), (d / 2 - 0.12, d / 2 + 0.1)):
        tbox(f, 'timber', -w / 2 - 0.17, v0, w / 2 + 0.17, v1, base_h + wall_h - 0.4, base_h + wall_h - 0.06)
    tbox(f, 'timber', -w / 2 - 0.12, -d / 2 - 0.09, w / 2 + 0.12, -d / 2 + 0.1, base_h + 0.32, base_h + 0.48)
    lw = min(0.8, (bw - 0.6) / 2)
    for k in range(bays):
        uc = -w / 2 + bw * (k + 0.5)
        if k in open_bays:
            tbox(f, 'shade', uc - bw / 2 + 0.16, -d / 2 - 0.03, uc + bw / 2 - 0.16, -d / 2 + 0.1, base_h + 0.5, base_h + wall_h - 0.42)
        else:
            for su in (-1, 1):
                door(f, uc + su * (lw / 2 + 0.07), -d / 2, base_h + 0.62, lw, wall_h - 1.2, 'paper')
    tbox(f, 'board', -w / 2 + 0.2, -d / 2 - 1.0, w / 2 - 0.2, -d / 2 - 0.02, base_h - 0.05, base_h + 0.28)
    z0 = GZ + base_h + wall_h + 0.45
    if paljak:
        turned(cx, cy, deg, lambda: K.east_roof(name + 'Roof', M['hhTile'], cx, cy, z0, w + 3.0, d + 3.2, w * 0.55, roof_h, 0.5, curve=1.4,
                                                ridge_h=0.7, roll_r=0.12, roll_step=0.55, gable=0.5, gable_mat=M['hhGable']))
    else:
        turned(cx, cy, deg, lambda: K.east_roof(name + 'Roof', M['hhTile'], cx, cy, z0, w + 2.0, d + 3.0, w + 2.0, roof_h, 0.3, curve=1.4,
                                                ridge_h=0.6, roll_r=0.12, roll_step=0.55, hips=False, gable=0.02, gable_mat=M['hhGable']))


def cwall_x(x0, x1, y, e0=0.3, e1=0.3):
    """A compound wall of stones in earth under a coping of grey tiles, along x (its coping run on by e0, e1)."""
    K.box('earth', x0, y - 0.35, x1, y + 0.35, GZ - 0.2, GZ + 1.75)
    K.prism_x('tile', x0 - e0, x1 + e1, [(y - 0.62, GZ + 1.7), (y + 0.62, GZ + 1.7), (y + 0.62, GZ + 1.84), (y, GZ + 2.25), (y - 0.62, GZ + 1.84)])


def cwall_y(y0, y1, x):
    K.box('earth', x - 0.35, y0, x + 0.35, y1, GZ - 0.2, GZ + 1.78)
    K.prism_y('tile', y0, y1, [(x - 0.62, GZ + 1.73), (x + 0.62, GZ + 1.73), (x + 0.62, GZ + 1.87), (x, GZ + 2.28), (x - 0.62, GZ + 1.87)])


def compound(box, gate_x, gate_w, name):
    x0, y0, x1, y1 = box
    cwall_x(x0 - 0.35, gate_x - gate_w / 2 - 0.1, y0, e1=0.2)
    cwall_x(gate_x + gate_w / 2 + 0.1, x1 + 0.35, y0, e0=0.2)
    cwall_x(x0 - 0.35, x1 + 0.35, y1)
    for x in (x0, x1):
        cwall_y(y0 + 0.35, y1 - 0.35, x)
    for sx in (-1, 1):
        K.box('timber', gate_x + sx * gate_w / 2 - 0.18, y0 - 0.18, gate_x + sx * gate_w / 2 + 0.18, y0 + 0.18, GZ - 0.1, GZ + 2.7)
    K.box('board', gate_x - gate_w / 2 + 0.18, y0 - 0.06, gate_x + gate_w / 2 - 0.18, y0 + 0.06, GZ + 0.05, GZ + 2.45)
    K.box('timber', gate_x - gate_w / 2 - 0.3, y0 - 0.22, gate_x + gate_w / 2 + 0.3, y0 + 0.22, GZ + 2.45, GZ + 2.75)
    K.east_roof(name + 'GateRoof', M['hhTile'], gate_x, y0, GZ + 2.95, gate_w + 1.6, 2.8, gate_w + 1.6, 1.3, 0.2, curve=1.4, ridge_h=0.4,
                roll_r=0.1, roll_step=0.5, hips=False, gable=0.02, gable_mat=M['hhGable'])


compound(YJ, YJ_GATE, 2.6, 'yangjindang')
tiled('yjSarang', -3.0, 4.6, 10.0, 5.6, 0.0, 1.3, 2.9, 3.1, 4, (1, 2), True)          # the men's hall, high on its base
tiled('yjAnchae', -4.0, 16.8, 12.0, 4.6, 0.0, 0.6, 2.6, 2.6, 5, (2,), False)         # the women's house
tiled('yjWest', -8.6, 12.6, 4.8, 4.4, 90.0, 0.6, 2.6, 2.3, 2, (), False)
tiled('yjEast', 2.6, 12.6, 4.8, 4.4, -90.0, 0.6, 2.6, 2.3, 2, (0,), False)
compound(CH, CH_GATE, 3.0, 'chunghyodang')
tiled('chMain', 15.0, 16.8, 8.4, 5.0, 0.0, 0.9, 2.8, 2.9, 4, (1, 2), True)
tiled('chWing', 12.2, 11.6, 4.4, 3.8, 90.0, 0.6, 2.6, 2.2, 2, (), False)


# ------------------------------------------------------------------ the zelkova of the village shrine and the pines
K.solid('stone', [(ZELKOVA[0] + 2.8 * math.cos(2 * math.pi * k / 14), ZELKOVA[1] + 2.8 * math.sin(2 * math.pi * k / 14)) for k in range(14)], GZ - 0.2, GZ + 0.5)
tree('zelkova', *PL.xy(*ZELKOVA), h=10.0 * S, r=3.5 * S, mat='leaf', z=PL.p(0, 0, GZ + 0.5).z)


def pine(name, x, y, h):
    """A Korean red pine: a leaning reddish trunk and its crown in flat layered tufts."""
    lr = random.Random(hash(name) & 0xffff)
    lean = lr.uniform(-0.8, 0.8)
    z = gh(x, y)
    tube(name + 'Trunk', M['hhPineTrunk'], [tuple(PL.p(x, y, z - 0.1)), tuple(PL.p(x + lean * 0.5, y, z + h * 0.5)), tuple(PL.p(x + lean, y + 0.3, z + h * 0.82))], 0.26 * S)
    for k in range(5):
        a = 2 * math.pi * k / 5 + lr.uniform(-0.4, 0.4)
        rr = lr.uniform(0.6, 1.3)
        K.blob('pine', x + lean + rr * math.cos(a), y + 0.3 + rr * math.sin(a), z + h * lr.uniform(0.66, 0.9), lr.uniform(1.2, 1.6), 0.42)
    K.blob('pine', x + lean, y + 0.3, z + h, 1.2, 0.45)


def clear(x, y, m):
    return not any(in_poly((x, y), FOOT[n], m) for n in names) and not on_lane(x, y) and math.hypot(x - ZELKOVA[0], y - ZELKOVA[1]) > 5.0 + m


pines = [(x, y) for x, y in PINES if clear(x, y, 1.0)]
for k, (x, y) in enumerate(pines):
    pine(f'pine{k}', x, y, rng.uniform(8.0, 10.0))


# ------------------------------------------------------------------ the ferry and people
K.turned_box('board', FERRY[0], FERRY[1], 6.5, 1.9, WZ - 0.25, WZ + 0.3, math.radians(75.0))
K.turned_box('board', FERRY[0], FERRY[1], 1.2, 2.1, WZ + 0.3, WZ + 0.45, math.radians(75.0))
spots = [(FERRY[0] + 1.2, FERRY[1] + 0.4, WZ + 0.3), (FERRY[0] - 0.4, FERRY[1] - 1.8, WZ + 0.3)]
lane_spots = [(x, y) for x, y, width in lane_points(0.6) if PL.r(x, y) < PL.reach - 3.0]
spots += [(x, y, gh(x, y)) for x, y in rng.sample(lane_spots, 16)]
for _ in range(400):
    x, y = rng.uniform(-18.0, 18.0), rng.uniform(-13.0, -7.0)
    d = math.hypot(x - RC[0], y - RC[1])
    if RV + 1.0 < d < RS - 0.5 and len(spots) < 25:
        spots.append((x, y, gh(x, y)))
spots += [(rng.uniform(-8.0, 2.0), -1.0, GZ), (rng.uniform(-8.0, 2.0), -0.9, GZ), (rng.uniform(15.5, 19.0), rng.uniform(9.5, 12.5), GZ)]
K.people(spots, PL.people_scale(), seed=1984)

K.build({'granite': M['hhGranite'], 'stone': M['hhStone'], 'earth': M['hhEarth'], 'tile': M['hhTile'], 'straw': M['hhStraw'], 'mud': M['hhMud'],
         'plaster': M['hhPlaster'], 'timber': M['hhTimber'], 'board': M['hhBoard'], 'paper': M['hhPaper'], 'shade': M['hhShade'], 'pine': M['hhPine']})
TURN = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('hahoe')
