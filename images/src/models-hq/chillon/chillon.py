# Château de Chillon in the high-quality look (hq.py, parts.py), laid out in metres: the castle on its
# rock in Lake Geneva, walls of rendered limestone rubble on battered stone feet. Its landward front to
# the shore: the curtain with its arrow slits and the timber gallery of the covered wall walk along its
# top, the three round towers with their machicolations, slits and tall flared conical roofs; the gate
# tower with its arched portal and the bretèche over it, and the covered wooden bridge on its stone piers
# from the shore. The square keep under its steep pyramid roof in the middle; the halls along the lake
# under steep coursed tile roofs, their stone-framed windows and paired Gothic windows, chimneys and
# dormers, the corbelled corner turrets, the Duke's tower at the south end. The grey rock at the
# waterline; the shore with its ashlar quay, the promenade, plane trees, lamps and benches, the road;
# sailing boats on the lake, and people.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P chillon.py -- chillon-1024.png 1024 chillon.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1150)
PL = Plan(0.021, origin=(0.0, -6.0))
S = PL.S
WL = 0.0                 # the lake
ROCK = 2.0               # the rock's top
SHORE = -46.0            # the shore's edge
LAND = 2.6               # the shore's height

M['chWall'] = cavity(rubble('chWall', '#e9e1d1', '#d2c7b1', 0.8, 0.45, S, vary='#ddd3c0'), 0.03, 0.5)
M['chStone'] = cavity(ashlar('chStone', '#bdb29d', '#978d7b', '#b0a690', 1.0, 0.5, S), 0.02, 0.5)
M['chRoof'] = cavity(banded(material('chRoof', '#8a4430', 0.75, vary='#7a3a28', vary_scale=9, bump=0.15, bump_scale=160), 'Z', 0.314 / (0.3 * S), strength=0.35), 0.02, 0.5)
M['chRock'] = cavity(banded(material('chRock', '#8f8a7f', 0.9, vary='#77736a', vary_scale=6, bump=0.7, bump_scale=60), 'Z', 0.314 / (0.5 * S), strength=0.4), 0.04, 0.4)
M['chLake'] = material('chLake', '#3f86ad', 0.06, vary='#4b94ba', vary_scale=4, coat=0.8, bump=0.05, bump_scale=40)
M['chLawn'] = material('chLawn', '#74a64e', 0.9, vary='#669645', vary_scale=12, bump=0.25, bump_scale=200)
M['chCourt'] = ashlar('chCourt', '#c7bda9', '#a69c88', '#bdb39f', 0.8, 0.5, S)
M['chRoad'] = material('chRoad', '#6b6a6c', 0.8, vary='#626163', vary_scale=40)
M['chGravel'] = material('chGravel', '#cfc5b0', 0.95, vary='#c2b8a2', vary_scale=60, bump=0.3, bump_scale=300)
M['chWood'] = cavity(material('chWood', '#6b4a2e', 0.75, vary='#5c3f27', vary_scale=30, bump=0.1, bump_scale=200), 0.02, 0.5)
M['chDoor'] = material('chDoor', '#5a3b22', 0.7)
M['chShade'] = material('chShade', '#2c2a28', 0.85)
M['chGlass'] = material('chGlass', '#3e4c58', 0.3, vary='#4a5a68', vary_scale=4)
M['chIron'] = material('chIron', '#2e3134', 0.5, metallic=0.6)
M['chLampGlass'] = material('chLampGlass', '#f4e7c4', 0.3)
M['chSail'] = material('chSail', '#f5f2ea', 0.7, sss=0.05)
M['chHull'] = material('chHull', '#f4f4f0', 0.4)


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the ground: the lake, the rock, the shore with its promenade and road
def rock_t(x, y):
    """Under 1 on the rock's top, rising past 1 out over its edge."""
    a = math.atan2(y - 1.0, x + 1.5)
    return ((abs(x + 1.5) / 52.5) ** 4 + (abs(y - 1.0) / 25.5) ** 4) ** 0.25 + 0.025 * math.sin(5 * a) + 0.015 * math.sin(11 * a + 1.0)


def gh(x, y):
    if y < SHORE:
        return LAND
    t = rock_t(x, y)
    if t < 1.0:
        return ROCK
    rough = 0.45 * math.sin(x * 1.1 + y * 0.7) + 0.3 * math.sin(x * 2.3 - y * 1.9)
    return ROCK + rough - (3.4 + rough) * ease((t - 1.0) / 0.09)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y < SHORE:
        if Y > SHORE - 1.4:
            return 6
        if Y > SHORE - 7.0 or (abs(X + 38.5) < 2.4 and Y > SHORE - 10.0):
            return 5
        if SHORE - 17.0 < Y < SHORE - 10.0:
            return 4
        return 3
    if z / S < WL + 0.03:
        return 0
    return 2 if rock_t(X, Y) < 0.98 and nz > 0.8 else 1


land = ground_tile(lambda x, y: max(gh(*plan_of(x, y)), WL) * S, [M['chLake'], M['chRock'], M['chCourt'], M['chLawn'], M['chRoad'], M['chGravel'], M['chStone']],
                   pick, rings=400, segs=1100)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
QH = math.sqrt((PL.reach - 0.3) ** 2 - (SHORE - 0.5 - PL.oy) ** 2)
K.box('stone', -QH, SHORE - 0.1, QH, SHORE + 0.4, -0.5, LAND + 0.05)                 # the quay's ashlar face over the ground's step
K.box('stone', -QH, SHORE - 0.4, QH, SHORE + 0.55, LAND + 0.05, LAND + 0.22)         # its coping


# ------------------------------------------------------------------ the castle's parts
def hall(x0, y0, x1, y1, h, rise, along='x', hip=False):
    """A hall on the rock: rubble walls on a battered stone foot, an eaves course, a steep coursed tile
    roof (gabled along x or y, its gables walled; or hipped)."""
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.box('wall', x0, y0, x1, y1, ROCK - 1.5, ROCK + h)
    K.band('stone', out, ROCK - 1.5, ROCK + 2.2, 0.2)
    K.band('stone', out, ROCK + h - 0.7, ROCK + h - 0.2, 0.25)
    z = ROCK + h - 0.1
    if hip:
        K.hip('roof', x0, y0, x1, y1, z, rise, over=0.7)
    elif along == 'x':
        ym = (y0 + y1) / 2
        K.prism_x('roof', x0 - 0.4, x1 + 0.4, coursed_profile(y0 - 0.8, y1 + 0.8, z, ym, z + rise, 10))
        K.prism_x('wall', x0, x1, [(y0, z), (y1, z), (ym, z + rise - 0.5)])
    else:
        xm = (x0 + x1) / 2
        K.prism_y('roof', y0 - 0.4, y1 + 0.4, coursed_profile(x0 - 0.8, x1 + 0.8, z, xm, z + rise, 10))
        K.prism_y('wall', y0, y1, [(x0, z), (x1, z), (xm, z + rise - 0.5)])


def windows(ax, ay, bx, by, nx, ny, floors, step=3.8, gothic_above=None):
    """Windows along a wall from a to b facing (nx, ny): stone-framed cross windows, paired Gothic ones
    on the floors from `gothic_above` up."""
    length = math.hypot(bx - ax, by - ay)
    n = max(1, int(length / step))
    for k in range(n):
        t = (k + 0.5) / n
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        for z in floors:
            if gothic_above is not None and z >= gothic_above:
                K.gothic_window(x, y, z, 1.6, 2.4, nx, ny, lights=2, frame='stone', glass='glass')
            else:
                K.window(x, y, z, 1.1, 1.7, nx, ny, shape='rect', frame='stone', glass='glass', sill=True, bars=True)


def cone(name, x, y, z, r, h):
    """A tall conical roof flaring at its eaves, an iron finial with its knob."""
    lathe(name, M['chRoof'], [(0.0, 0.0), ((r + 1.0) * S, 0.0), ((r + 0.5) * S, 0.9 * S), ((r * 0.62) * S, h * 0.38 * S), ((r * 0.28) * S, h * 0.7 * S), (0.0, h * S)],
          PL.p(x, y, z), segs=40, smooth=True)
    cylinder(name + 'Finial', M['chIron'], 0.12 * S, 2.4 * S, PL.p(x, y, z + h - 0.4), segs=6)
    lathe(name + 'Knob', M['chIron'], [(0.0, 0.0), (0.35 * S, 0.3 * S), (0.0, 0.7 * S)], PL.p(x, y, z + h + 0.8), segs=10, smooth=True)


# ------------------------------------------------------------------ the landward front: the curtain, its covered wall walk, the three round towers
CF = -19.5
K.box('wall', -34.0, CF, 30.0, -16.5, ROCK - 1.5, ROCK + 10.5)
K.band('stone', [(-34.0, CF), (30.0, CF), (30.0, -16.5), (-34.0, -16.5)], ROCK - 1.5, ROCK + 2.8, 0.3)
TOWERS = (-22.0, -3.0, 16.0)
for k in range(16):
    x = -32.0 + 60.0 * k / 15
    if all(abs(x - tx) > 6.0 for tx in TOWERS):
        K.opening('shade', x, CF, ROCK + 5.0, 0.3, 1.7, 0.0, -1.0, 'rect', 0.3)
K.box('wood', -34.0, CF - 0.7, 30.0, -16.5, ROCK + 10.5, ROCK + 12.3)                  # the timber gallery of the covered walk
for k in range(26):
    x = -33.0 + 62.0 * k / 25
    K.opening('shade', x, CF - 0.7, ROCK + 10.9, 0.55, 0.7, 0.0, -1.0, 'rect', 0.2)
    K.side_prism('wood', x, CF, 0.0, -1.0, 0.25, [(-0.1, ROCK + 9.6), (0.1, ROCK + 9.6), (0.75, ROCK + 10.5), (-0.1, ROCK + 10.5)])
K.prism_x('roof', -34.4, 30.4, coursed_profile(CF - 1.4, -15.8, ROCK + 12.2, -18.0, ROCK + 14.9, 6))
for k, x in enumerate(TOWERS):
    ty = -18.8
    lathe(f'tower{k}', M['chWall'], [(5.0 * S, 0.0), (5.0 * S, 19.0 * S)], PL.p(x, ty, ROCK - 1.5), segs=48)
    lathe(f'towerFoot{k}', M['chStone'], [(5.6 * S, 0.0), (5.05 * S, 4.3 * S), (0.0, 4.3 * S)], PL.p(x, ty, ROCK - 1.5), segs=48)
    lathe(f'towerCourse{k}', M['chStone'], [(5.25 * S, 0.0), (5.25 * S, 0.4 * S), (0.0, 0.4 * S)], PL.p(x, ty, ROCK + 9.0), segs=48)
    lathe(f'machicolation{k}', M['chStone'], [(5.0 * S, 0.0), (5.7 * S, 1.0 * S), (5.7 * S, 1.8 * S), (0.0, 1.8 * S)], PL.p(x, ty, ROCK + 16.0), segs=48)
    for j in range(20):                                                     # the gaps between its corbels
        a = 2 * math.pi * (j + 0.5) / 20
        if math.sin(a) < 0.3:
            K.opening('shade', x + 5.62 * math.cos(a), ty + 5.62 * math.sin(a), ROCK + 16.15, 0.5, 0.75, math.cos(a), math.sin(a), 'rect', 0.15)
    for j, a in enumerate((-2.4, -1.57, -0.74, 0.0, -3.14)):
        ca, sa = math.cos(a), math.sin(a)
        for z in (5.5, 11.5):
            K.opening('shade', x + 5.0 * ca, ty + 5.0 * sa, ROCK + z + (j % 2) * 1.4, 0.32, 1.8, ca, sa, 'rect', 0.3)
        K.window(x + 5.0 * ca, ty + 5.0 * sa, ROCK + 14.0, 0.9, 1.4, ca, sa, shape='rect', frame='stone', glass='glass', sill=True, bars=False)
    cone(f'towerRoof{k}', x, ty, ROCK + 17.7, 5.2, 13.0)

# ------------------------------------------------------------------ the gate tower, its portal and bretèche; the covered bridge from the shore
GT = (-43.0, -21.5, -34.0, -12.0)
hall(*GT, 19.0, 9.5, hip=True)
K.string_course('stone', [(-43.0, -21.5), (-34.0, -21.5), (-34.0, -12.0), (-43.0, -12.0)], ROCK + 8.6)
K.portal(-38.5, -21.5, ROCK + 2.6, 2.8, 4.2, 0.0, -1.0, orders=2, shape='round', frame='stone', inner='stone', door='door')
K.side_prism('wall', -38.5, -21.5, 0.0, -1.0, 2.6, [(-0.2, ROCK + 11.4), (1.1, ROCK + 11.4), (1.1, ROCK + 13.6), (-0.2, ROCK + 13.6)])
K.side_prism('stone', -38.5, -21.5, 0.0, -1.0, 2.8, [(-0.2, ROCK + 10.6), (0.2, ROCK + 10.6), (1.2, ROCK + 11.4), (-0.2, ROCK + 11.4)])
K.side_prism('roof', -38.5, -21.5, 0.0, -1.0, 3.0, [(-0.2, ROCK + 14.6), (1.5, ROCK + 13.4), (1.5, ROCK + 13.25), (-0.2, ROCK + 14.4)])
K.opening('shade', -38.5, -22.6, ROCK + 12.0, 0.9, 1.0, 0.0, -1.0, 'rect', 0.2)
windows(-42.0, -21.5, -35.0, -21.5, 0.0, -1.0, (ROCK + 14.5,), step=3.0)
windows(-43.0, -20.5, -43.0, -13.0, -1.0, 0.0, (ROCK + 10.0, ROCK + 14.5), step=3.6)
DECK0, DECK1, BX = LAND + 0.3, ROCK + 2.6, -38.5
Y0, Y1 = SHORE - 0.5, -21.6


def along(u, y, z):
    """A point on the bridge: u across it, z above its deck where it is at y."""
    return PL.p(BX + u, y, DECK0 + (DECK1 - DECK0) * (y - Y0) / (Y1 - Y0) + z)


def run(name, mat, sec):
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new(along(u, Y0, z)) for u, z in sec], [bm.verts.new(along(u, Y1, z)) for u, z in sec])
    finish(name, bm, mat, smooth_sides=False)


run('bridgeDeck', M['chWood'], [(-2.0, -0.35), (2.0, -0.35), (2.0, 0.0), (-2.0, 0.0)])
for s in (-1, 1):
    run(f'bridgeBoards{s}', M['chWood'], [(s * 1.95, 0.0), (s * 2.05, 0.0), (s * 2.05, 1.1), (s * 1.95, 1.1)])
    run(f'bridgeEave{s}', M['chWood'], [(s * 1.9, 2.6), (s * 2.1, 2.6), (s * 2.1, 2.85), (s * 1.9, 2.85)])
run('bridgeRoof', M['chRoof'], [(-2.7, 2.75), (2.7, 2.75), (0.05, 4.4), (-0.05, 4.4)])
for k in range(10):
    y = Y0 + (Y1 - Y0) * k / 9
    for u in (-2.0, 2.0):
        a, b = along(u, y, 0.0), along(u, y, 2.75)
        cylinder(f'bridgePost{k}{u:.0f}', M['chWood'], 0.14 * S, (b.z - a.z), a, segs=6)
for k, y in enumerate((-40.0, -33.0, -27.0)):                              # its stone piers in the lake
    a = along(0.0, y, -0.35)
    K.box('stone', BX - 2.3, y - 0.8, BX + 2.3, y + 0.8, -0.6, (a.z - PL.p(0, 0, 0).z) / S)

# ------------------------------------------------------------------ the keep in the middle
KE = [(-3.0, -12.0), (9.0, -12.0), (9.0, 0.0), (-3.0, 0.0)]
K.box('wall', -3.0, -12.0, 9.0, 0.0, ROCK - 0.5, ROCK + 31.0)
K.band('stone', KE, ROCK - 0.5, ROCK + 3.0, 0.2)
K.string_course('stone', KE, ROCK + 15.5)
K.band('stone', KE, ROCK + 30.3, ROCK + 30.9, 0.25)
K.hip('roof', -3.0, -12.0, 9.0, 0.0, ROCK + 30.9, 12.5, over=0.6)
cylinder('keepFinial', M['chIron'], 0.14 * S, 3.0 * S, PL.p(3.0, -6.0, ROCK + 43.0), segs=6)
lathe('keepKnob', M['chIron'], [(0.0, 0.0), (0.45 * S, 0.35 * S), (0.0, 0.8 * S)], PL.p(3.0, -6.0, ROCK + 45.8), segs=10, smooth=True)
windows(-3.0, -12.0, 9.0, -12.0, 0.0, -1.0, (ROCK + 17.5, ROCK + 22.5, ROCK + 27.0), step=4.0)
windows(9.0, -12.0, 9.0, 0.0, 1.0, 0.0, (ROCK + 17.5, ROCK + 22.5, ROCK + 27.0), step=4.0)
windows(-3.0, 0.0, -3.0, -12.0, -1.0, 0.0, (ROCK + 22.5, ROCK + 27.0), step=4.0)
K.dormer(3.0, -9.2, ROCK + 33.5, 1.4, 1.4, 0.0, -1.0, wall='wall', roof='roof', glass='glass')

# ------------------------------------------------------------------ the halls along the lake, the north hall, the south wing and the Duke's tower
hall(-49.0, -12.0, -34.0, 8.0, 15.0, 8.5, along='y')
windows(-49.0, 7.0, -49.0, -11.0, -1.0, 0.0, (ROCK + 6.0, ROCK + 10.5), gothic_above=ROCK + 10.0)
windows(-34.0, -11.0, -34.0, 7.0, 1.0, 0.0, (ROCK + 8.0, ROCK + 11.5))
HALLS = [(-47.0, -27.0, 15.5, 8.5, False), (-27.0, -6.0, 18.5, 9.5, True), (-6.0, 15.0, 16.5, 8.5, False), (15.0, 33.0, 19.0, 9.5, True)]
for k, (x0, x1, h, rise, hip) in enumerate(HALLS):
    hall(x0, 8.0, x1, 22.0, h, rise, hip=hip)
    floors = [ROCK + z for z in (5.5, 9.8, 14.0) if z + 2.8 < h]
    windows(x0 + 1.0, 8.0, x1 - 1.0, 8.0, 0.0, -1.0, floors, step=3.6, gothic_above=ROCK + 9.0)
    windows(x0 + 1.0, 22.0, x1 - 1.0, 22.0, 0.0, 1.0, floors, step=3.6, gothic_above=ROCK + 9.0)
    K.chimney(x0 + 4.0, 12.0, ROCK + h + 2.0, rise - 0.5, w=1.1, role='wall', cap='stone')
    if not hip:
        for x in (x0 + (x1 - x0) * 0.3, x0 + (x1 - x0) * 0.7):
            K.dormer(x, 9.2, ROCK + h + 1.0, 1.3, 1.3, 0.0, -1.0, wall='wall', roof='roof', glass='glass')
hall(29.0, -17.0, 44.0, 4.0, 14.0, 8.0, along='y')
windows(44.0, -16.0, 44.0, 3.0, 1.0, 0.0, (ROCK + 6.5, ROCK + 10.5), step=3.8, gothic_above=ROCK + 10.0)
windows(30.0, -17.0, 43.0, -17.0, 0.0, -1.0, (ROCK + 6.5, ROCK + 10.5), step=3.4)
hall(33.0, 4.0, 46.0, 22.0, 24.0, 10.5, hip=True)
windows(46.0, 5.0, 46.0, 21.0, 1.0, 0.0, (ROCK + 8.0, ROCK + 13.0, ROCK + 18.0), step=4.0, gothic_above=ROCK + 13.0)
windows(34.0, 4.0, 45.0, 4.0, 0.0, -1.0, (ROCK + 18.0,), step=4.0)
for k, (x, y, z) in enumerate(((-47.5, 22.5, ROCK + 11.0), (-6.0, 22.6, ROCK + 12.5), (15.0, 22.6, ROCK + 13.0), (-49.5, -12.5, ROCK + 11.0), (46.5, -17.5, ROCK + 10.5))):
    lathe(f'turret{k}', M['chWall'], [(1.8 * S, 0.0), (1.8 * S, 6.0 * S)], PL.p(x, y, z), segs=24)
    lathe(f'corbel{k}', M['chStone'], [(0.0, 0.0), (0.6 * S, 0.0), (1.3 * S, 0.8 * S), (1.85 * S, 1.6 * S), (0.0, 1.6 * S)], PL.p(x, y, z - 1.6), segs=24)
    K.opening('shade', x + 1.8 * math.cos(-1.3), y + 1.8 * math.sin(-1.3), z + 2.2, 0.3, 1.2, math.cos(-1.3), math.sin(-1.3), 'rect', 0.2)
    cone(f'turretRoof{k}', x, y, z + 5.9, 1.8, 6.5)

# ------------------------------------------------------------------ the shore: plane trees, lamps, benches; boats on the lake; people
for k in range(14):
    x = -70.0 + 11.0 * k
    y = SHORE - 8.5
    if abs(x - BX) < 5.0 or PL.r(x, y) > PL.reach - 5.5:
        continue
    c = PL.p(x, y, LAND)
    tree(f'plane{k}', c.x, c.y, h=10.5 * S, r=4.0 * S, mat='leaf', z=c.z)
for k in range(8):
    x = -55.0 + 15.0 * k + 5.5
    if abs(x - BX) > 4.0 and PL.r(x, SHORE - 2.0) < PL.reach - 2.0:
        K.lamp(x, SHORE - 2.0, 4.0, 'iron')
for x in (-24.0, 4.0, 26.0):
    y = SHORE - 5.5
    K.box('wood', x - 1.0, y - 0.25, x + 1.0, y + 0.25, LAND + 0.4, LAND + 0.5)
    K.box('wood', x - 1.0, y - 0.35, x + 1.0, y - 0.25, LAND + 0.5, LAND + 1.0)
    for u in (-0.8, 0.8):
        K.box('iron', x + u - 0.05, y - 0.2, x + u + 0.05, y + 0.2, LAND, LAND + 0.4)


def sailboat(name, x, y, heading, sail_h):
    m = Matrix.Translation(PL.p(x, y, 0.0)) @ Matrix.Rotation(heading, 4, 'Z')
    hull = [(-3.0, 0.0), (-2.6, -1.0), (2.0, -1.0), (3.4, 0.0), (2.0, 1.0), (-2.6, 1.0)]
    bm = bmesh.new()
    add_prism(bm, [bm.verts.new(m @ Vector((u * S, v * S * 0.7, -0.4 * S))) for u, v in hull], [bm.verts.new(m @ Vector((u * S, v * S, 0.8 * S))) for u, v in hull])
    finish(name + 'Hull', bm, M['chHull'], smooth_sides=False)
    cylinder(name + 'Mast', M['chIron'], 0.08 * S, sail_h * S, m @ Vector((0.4 * S, 0.0, 0.8 * S)), segs=6)
    for part, tri in (('Sail', [(0.6, 1.4), (-2.6, 1.4), (0.6, sail_h + 0.6)]), ('Jib', [(0.8, 1.4), (3.2, 1.0), (0.8, sail_h * 0.8)])):
        bm = bmesh.new()
        add_prism(bm, [bm.verts.new(m @ Vector((u * S, -0.04 * S, z * S))) for u, z in tri], [bm.verts.new(m @ Vector((u * S, 0.04 * S, z * S))) for u, z in tri])
        finish(name + part, bm, M['chSail'], smooth_sides=False)


sailboat('boatA', 58.0, -4.0, math.radians(200), 7.5)
sailboat('boatB', -58.0, 16.0, math.radians(-20), 6.5)
sailboat('boatC', 36.0, 42.0, math.radians(160), 7.0)
spots = [(rng.uniform(-55.0, 50.0), rng.uniform(SHORE - 6.5, SHORE - 1.5), LAND) for _ in range(10)] + [(BX + rng.uniform(-1.0, 1.0), y, DECK0 + (DECK1 - DECK0) * (y - Y0) / (Y1 - Y0))
                                                                                                        for y in (-40.0, -31.0)]
K.people(spots + [(x, rng.uniform(-14.0, -8.0), ROCK) for x in (-20.0, -12.0, 18.0, 24.0)], PL.people_scale(), seed=1150)
K.build({'wall': M['chWall'], 'stone': M['chStone'], 'roof': M['chRoof'], 'wood': M['chWood'], 'door': M['chDoor'], 'shade': M['chShade'], 'dark': M['chShade'],
         'glass': M['chGlass'], 'iron': M['chIron'], 'lampGlass': M['chLampGlass']})

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('chillon')
