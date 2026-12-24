# The Tour Saint-Jacques in Paris, in the high-quality look (hq.py, parts.py), laid out in metres: the
# flamboyant Gothic tower on its terrace in the square's garden, its clasping buttresses stepping in
# stage by stage with niches on their faces and crocketed pinnacles on top, the tall traceried windows of
# its three stages under their crocketed gables, the panel shafts and string courses, the pierced
# balustrade round its top with the four beasts of the evangelists at the corners and Saint James on his
# stair turret; round it the lawns and gravel walks, plane trees, benches and lamps; behind, the railing
# on the rue de Rivoli, the street with its cars, and the edge of a Haussmann block with its balconies
# and zinc mansard. Pascal's statue under the tower is left out. The ground is one piece with the base.
# Run: blender -b --factory-startup -P saint-jacques-tower.py -- saint-jacques-tower-1024.png 1024 saint-jacques-tower.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1523)
PL = Plan(0.036, origin=(0.0, 6.0))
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
        if node.bl_idname == 'ShaderNodeBump':
            node.inputs['Strength'].default_value = 0.22                # shallow joints: dressed stone, not brick
    return cavity(mat, 0.03, 0.5)


M['sjStone'] = dressed('sjStone', '#e6dece', '#dbd2c0', '#dfd6c4', 2.6, 0.9)
M['sjTrim'] = cavity(material('sjTrim', '#efe9dc', 0.6, vary='#e7e0d1', vary_scale=14, bump=0.05, bump_scale=220), 0.02, 0.55)
M['sjShade'] = material('sjShade', '#3b3f45', 0.8)
M['sjRecess'] = cavity(material('sjRecess', '#b9b09c', 0.8), 0.02, 0.5)
M['sjStatue'] = cavity(material('sjStatue', '#d9d0bd', 0.7, vary='#cfc5b1', vary_scale=20, bump=0.1, bump_scale=200), 0.02, 0.5)
M['sjHauss'] = dressed('sjHauss', '#d9cbb0', '#d0c2a7', '#d5c7ac', 2.6, 0.8)
M['sjHTrim'] = cavity(material('sjHTrim', '#e6dcc6', 0.6, vary='#ded3bc', vary_scale=14), 0.02, 0.55)
M['sjZinc'] = banded(material('sjZinc', '#7f8a92', 0.45, vary='#77828a', vary_scale=10, metallic=0.4), 'X', 0.314 / (0.45 * S), strength=0.25)
M['sjGlass'] = material('sjGlass', '#3c4652', 0.25, vary='#46525f', vary_scale=4)
M['sjShop'] = material('sjShop', '#2e3338', 0.4)
M['sjAwnBlue'] = material('sjAwnBlue', '#2f5f99', 0.7)
M['sjAwnGreen'] = material('sjAwnGreen', '#2f6b4f', 0.7)
M['sjIron'] = material('sjIron', '#25292b', 0.45, metallic=0.5)
M['sjBench'] = material('sjBench', '#3f6b4a', 0.5)
M['sjPoster'] = material('sjPoster', '#e9dcc0', 0.6, vary='#d9c7a0', vary_scale=60)
M['sjChimney'] = cavity(material('sjChimney', '#c9b9a0', 0.8), 0.02, 0.5)
M['sjPot'] = material('sjPot', '#b07d5c', 0.7)
M['sjLamp'] = material('sjLamp', '#f3ead0', 0.3)
M['sjCarBlue'] = material('sjCarBlue', '#3b6ea8', 0.3, coat=0.6)
M['sjCarGrey'] = material('sjCarGrey', '#b9bec2', 0.3, coat=0.6)
M['sjCarWhite'] = material('sjCarWhite', '#eeeeea', 0.3, coat=0.6)
M['sjTyre'] = material('sjTyre', '#2a2a2a', 0.8)
M['sjMark'] = material('sjMark', '#f1f0ea', 0.6)
M['sjPink'] = material('sjPink', '#e690b8', 0.7)
M['sjWhiteF'] = material('sjWhiteF', '#f2f0e8', 0.7)
M['sjViolet'] = material('sjViolet', '#8f6cc4', 0.7)

M['sjLawn'] = material('sjLawn', '#74a64b', 0.9, vary='#689a43', vary_scale=12, bump=0.3, bump_scale=200)
M['sjGravel'] = material('sjGravel', '#dacaa5', 0.95, vary='#cfbf99', vary_scale=40, bump=0.3, bump_scale=300)
M['sjWalk'] = ashlar('sjWalk', '#cfccc4', '#b4b1a8', '#c8c5bc', 1.2, 0.8, S)
M['sjRoad'] = material('sjRoad', '#5b5e63', 0.85, vary='#55585d', vary_scale=30, bump=0.2, bump_scale=300)
M['sjBed'] = material('sjBed', '#6b5440', 0.95, vary='#77604a', vary_scale=12, bump=0.4, bump_scale=160)
M['sjSoil'] = material('sjSoil', '#6e5640', 0.95, vary='#7a6249', vary_scale=12, bump=0.4, bump_scale=120)
M['sjSideSand'] = cavity(banded(material('sjSideSand', '#c2a67a', 0.9, vary='#b5996c', vary_scale=8, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.006, strength=0.3), 0.03, 0.5)
M['sjClay'] = banded(material('sjClay', '#a07c5a', 0.92, vary='#926f4f', vary_scale=10, bump=0.4, bump_scale=90), 'Z', 0.314 / 0.005, strength=0.25)

C = 4.5                                          # the tower's half width
Z0 = 0.9                                         # its terrace
TOPZ = 47.6                                      # the platform at its top
RIV = (14.0, 17.0, 27.0, 30.0)                   # the rue de Rivoli: pavement, roadway, pavement, the block
BLOCK = (6.0, 30.0, 37.0)                       # the Haussmann block: its west end, front and back
FACES = ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0))


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


# ------------------------------------------------------------------ the ground: the garden, the street
NAMES = ['sjLawn', 'sjGravel', 'sjWalk', 'sjRoad', 'sjBed', 'sjSoil', 'sjSideSand', 'sjClay']
LAWN, GRAVEL, WALK, ROAD, BED, SOIL, SIDESAND, CLAY = range(len(NAMES))
BEDS = [(-15.0, -15.0), (15.0, -15.0), (-15.0, 9.0), (15.0, 9.0)]


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y > RIV[0]:
        return ROAD if RIV[1] < Y < RIV[2] else WALK
    if max(abs(X), abs(Y)) < 12.5 or abs(X) < 2.6 or abs(Y + 1.0) < 2.4 or Y > 11.0:
        return GRAVEL
    if any(math.hypot(X - bx, Y - by) < 3.2 for bx, by in BEDS):
        return BED
    return LAWN


def side(z, x, y):
    """The cut down the base's edge: the ground's cover, its soil, then sands and clays."""
    if z > -0.008:
        return pick(z, 1.0, x, y)
    if z > -0.022:
        return SOIL
    u = z + 0.01 * math.sin(math.atan2(y, x) * 3.0 + 0.8)
    return CLAY if math.sin(u * 90.0) + 0.5 * math.sin(u * 215.0 + 1.3) > 0.6 else SIDESAND


land = ground_tile(lambda x, y: 0.0, [M[n] for n in NAMES], pick, rings=320, segs=960, side=side, side_rows=40)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
SPOTS = []
POSTS = bmesh.new()                              # the railing's bars, in one mesh


def square(h):
    return [(-h, -h), (h, -h), (h, h), (-h, h)]


# ------------------------------------------------------------------ the terrace and its steps
K.box('walk', -8.0, -8.0, 8.0, 8.0, -0.3, Z0)
K.band('trim', square(8.0), Z0 - 0.25, Z0 + 0.05, 0.15)
for k in range(3):
    K.box('walk', -4.0 - 0.3 * k, -8.0 - 0.45 * (k + 1), 4.0 + 0.3 * k, -7.9, -0.3, Z0 - 0.3 * (k + 1))
K.parapet([(-4.0, -8.0), (-8.0, -8.0), (-8.0, 8.0), (8.0, 8.0), (8.0, -8.0), (4.0, -8.0)], Z0, h=0.9, spacing=0.5, role='iron')

# ------------------------------------------------------------------ the tower: core, courses, buttresses, niches, pinnacles
K.box('stone', -C, -C, C, C, Z0 - 0.2, TOPZ)
K.band('trim', square(C), Z0 - 0.2, Z0 + 1.1, 0.4)
for z in (15.6, 30.8):
    K.band('trim', square(C), z, z + 0.45, 0.32)
K.band('trim', square(C), TOPZ - 1.1, TOPZ, 0.55)
STAGES = [(-0.3, Z0 - 0.2), (2.0, Z0 - 0.2), (2.0, 14.6), (1.6, 16.2), (1.6, 29.8), (1.25, 31.4), (1.25, TOPZ - 0.4), (-0.3, TOPZ - 0.4)]
for nx, ny in FACES:
    tx, ty = -ny, nx
    for e in (-1, 1):
        u = e * (C - 0.8)
        bx, by = nx * C + tx * u, ny * C + ty * u
        K.side_prism('stone', bx, by, nx, ny, 1.6, STAGES)
        for z, d in ((6.5, 2.0), (21.0, 1.6), (36.5, 1.25)):
            fx, fy = bx + nx * d, by + ny * d
            K.opening('shade', fx, fy, z, 0.8, 2.5, nx, ny, 'pointed', 0.3)
            K.relief('trim', fx, fy, nx, ny, -0.05, 0.18, [(-0.62, z + 2.45), (0.62, z + 2.45), (0.0, z + 3.6)])
            K.relief('trim', fx, fy, nx, ny, -0.05, 0.14, [(-0.62, z - 0.25), (0.62, z - 0.25), (0.62, z - 0.05), (-0.62, z - 0.05)])
            K.blob('statue', fx + nx * 0.05, fy + ny * 0.05, z + 0.85, 0.3, 2.2)
        K.pinnacle(bx + nx * 0.62, by + ny * 0.62, TOPZ - 0.4, 8.5, 1.25, shaft='stone', top='trim', crockets='trim')
        gx, gy = bx + nx * 1.25, by + ny * 1.25
        bar(f'gargoyle{nx:+.0f}{ny:+.0f}{e}', M['sjStatue'], PL.p(gx, gy, TOPZ - 1.6), PL.p(gx + nx * 1.4, gy + ny * 1.4, TOPZ - 1.3), 0.38 * S)

# ------------------------------------------------------------------ the faces: windows, gables, shafts
for nx, ny in FACES:
    tx, ty = -ny, nx
    fx, fy = nx * C, ny * C
    K.gothic_window(fx, fy, 3.6, 3.3, 10.2, nx, ny, lights=3, frame='trim', glass='shade')
    K.gothic_window(fx, fy, 18.0, 2.9, 10.0, nx, ny, lights=2, frame='trim', glass='shade')
    K.gothic_window(fx, fy, 33.0, 3.3, 11.0, nx, ny, lights=2, frame='trim', glass='shade')
    for z0, w, top in ((18.0, 2.9, 28.0), (33.0, 3.3, 44.0)):
        hw = w / 2 + 0.75
        K.pediment(fx - tx * hw, fy - ty * hw, fx + tx * hw, fy + ty * hw, top - 0.2, 2.6, out=0.55, role='trim', fill='stone')
        for k in range(1, 4):
            t = k / 4
            for sgn in (-1, 1):
                cx, cy = fx + tx * sgn * (hw + 0.4) * (1 - t) + nx * 0.5, fy + ty * sgn * (hw + 0.4) * (1 - t) + ny * 0.5
                K.blob('trim', cx, cy, top + 0.3 + 2.6 * t, 0.26, 1.0)
        K.blob('trim', fx + nx * 0.5, fy + ny * 0.5, top + 3.4, 0.32, 1.6)
    for z in (15.9, 31.1, 46.0):                 # blind arcading in the panels under the windows and the top
        K.row('recess', fx - tx * 2.15, fy - ty * 2.15, fx + tx * 2.15, fy + ty * 2.15, 6, z - 1.55 if z < 46 else z - 1.9, 0.48, 1.25, 'pointed', 0.1)
    for sgn in (-1, 1):
        u = sgn * 2.5
        K.relief('trim', fx + tx * u, fy + ty * u, nx, ny, -0.05, 0.22, [(-0.16, Z0 + 1.1), (0.16, Z0 + 1.1), (0.16, TOPZ - 1.1), (-0.16, TOPZ - 1.1)])
        for z in (6.0, 22.0, 37.5):
            K.opening('shade', fx + tx * sgn * 3.3, fy + ty * sgn * 3.3, z, 0.42, 3.2, nx, ny, 'pointed', 0.12)

# ------------------------------------------------------------------ the top: balustrade, beasts, Saint James's turret
K.parapet(square(C + 0.25), TOPZ, closed=True, h=1.35, spacing=0.5, role='trim')
for sx, sy in ((1, -1), (1, 1), (-1, 1)):
    cx, cy = sx * (C + 0.2), sy * (C + 0.2)
    K.box('stone', cx - 0.9, cy - 0.9, cx + 0.9, cy + 0.9, TOPZ - 0.5, TOPZ + 1.8)
    K.band('trim', [(cx - 0.9, cy - 0.9), (cx + 0.9, cy - 0.9), (cx + 0.9, cy + 0.9), (cx - 0.9, cy + 0.9)], TOPZ + 1.5, TOPZ + 1.85, 0.15)
    K.blob('statue', cx, cy, TOPZ + 2.7, 0.75, 1.35)
    K.blob('statue', cx + sx * 0.35, cy + sy * 0.35, TOPZ + 3.6, 0.45, 1.1)
TX0, TY0 = -C - 0.2, -C - 0.2
cylinder('turret', M['sjStone'], 1.5 * S, (TOPZ + 3.5 - 38.0) * S, PL.p(TX0, TY0, 38.0), segs=8)
lathe('turretCap', M['sjTrim'], [(1.85 * S, 0.0), (1.85 * S, 0.5 * S), (1.5 * S, 0.8 * S), (1.5 * S, 1.6 * S), (1.0 * S, 1.6 * S), (1.0 * S, 1.9 * S), (0.0, 1.9 * S)],
      PL.p(TX0, TY0, TOPZ + 3.4), segs=8)
for k in range(3):
    a = -math.pi * 3 / 4 + (k - 1) * math.pi / 3
    K.opening('shade', TX0 + 1.5 * math.cos(a), TY0 + 1.5 * math.sin(a), 40.0 + 2.2 * k, 0.35, 1.3, math.cos(a), math.sin(a), 'pointed', 0.12)
lathe('saintJames', M['sjStatue'], [(0.0, 0.0), (0.75 * S, 0.0), (0.7 * S, 0.6 * S), (0.55 * S, 1.6 * S), (0.62 * S, 2.3 * S), (0.42 * S, 2.7 * S),
                                    (0.2 * S, 2.8 * S), (0.3 * S, 3.0 * S), (0.3 * S, 3.4 * S), (0.0, 3.55 * S)], PL.p(TX0, TY0, TOPZ + 5.3), segs=14, smooth=True)
bar('staff', M['sjStatue'], PL.p(TX0 + 0.55, TY0 - 0.35, TOPZ + 5.3), PL.p(TX0 + 0.6, TY0 - 0.4, TOPZ + 9.4), 0.14 * S)
K.blob('statue', TX0, TY0, TOPZ + 8.75, 0.55, 0.35)

# ------------------------------------------------------------------ the garden: trees, beds, benches, lamps, the railing on the street
for x, y, h, r in ((-24.0, -20.0, 15.0, 5.0), (24.0, -22.0, 14.5, 4.8), (-28.0, 3.0, 15.5, 5.2), (28.0, 0.0, 15.0, 5.0), (-18.0, 10.5, 13.5, 4.3)):
    if PL.r(x, y) < PL.reach - r - 0.5:
        tree(f'plane{x:+.0f}{y:+.0f}', *PL.xy(x, y), h=h * S, r=r * S, mat='leaf', z=PL.p(0, 0, 0.0).z)
for k, (bx, by) in enumerate(BEDS):
    for j in range(26):
        a, rr = rng.uniform(0, 2 * math.pi), 2.8 * math.sqrt(rng.random())
        K.blob(('pink', 'whiteF', 'violet')[(j + k) % 3], bx + rr * math.cos(a), by + rr * math.sin(a), 0.25, 0.38, 0.8)
for x, y, a in ((-6.0, -14.0, 0.0), (6.0, -14.0, 0.0), (-14.0, -4.0, math.pi / 2), (14.0, 2.0, math.pi / 2), (-6.0, 10.0, 0.0), (6.0, 10.0, 0.0)):
    K.turned_box('bench', x, y, 2.0, 0.55, 0.42, 0.5, a)
    K.turned_box('bench', x + 0.32 * math.sin(a), y - 0.32 * math.cos(a), 2.0, 0.08, 0.5, 0.95, a)
    K.turned_box('iron', x, y, 1.9, 0.4, 0.0, 0.43, a)
for x, y in ((-3.6, -18.0), (3.6, -18.0), (-3.6, 13.0), (3.6, 13.0), (-14.0, -3.0), (14.0, -3.0), (-20.0, 15.5), (12.0, 15.5)):
    K.lamp(x, y, 4.4, 'iron')
for k in range(250):
    x = -40.0 + 0.32 * k
    if not -3.0 < x < 3.0 and PL.r(x, RIV[0] - 0.4) < PL.reach - 0.8:
        bmesh.ops.create_cone(POSTS, cap_ends=True, segments=6, radius1=0.05 * S, radius2=0.05 * S, depth=2.0 * S,
                              matrix=Matrix.Translation(PL.p(x, RIV[0] - 0.4, 1.0)))
        bmesh.ops.create_cone(POSTS, cap_ends=True, segments=6, radius1=0.08 * S, radius2=0.0, depth=0.3 * S,
                              matrix=Matrix.Translation(PL.p(x, RIV[0] - 0.4, 2.12)))
for x0, x1 in ((-37.5, -3.0), (3.0, 37.5)):
    for z in (0.25, 1.75):
        bar(f'rail{x0:+.0f}{z:.0f}', M['sjIron'], PL.p(x0, RIV[0] - 0.4, z), PL.p(x1, RIV[0] - 0.4, z), 0.1 * S)
    for x in (x0, x1):
        K.box('stone', x - 0.35, RIV[0] - 0.75, x + 0.35, RIV[0] - 0.05, 0.0, 2.6)
        K.blob('trim', x, RIV[0] - 0.4, 2.85, 0.4, 0.8)
SPOTS += [(-1.0, -12.0), (1.5, -16.0), (-9.0, -1.5), (10.0, -0.5), (-5.0, 11.8), (4.5, 12.4), (-1.0, -24.0), (17.0, -9.0), (-20.0, -6.0),
          (6.5, -9.5, Z0), (-6.0, 6.5, Z0), (7.2, 3.0, Z0), (-8.0, 15.4), (8.5, 15.6), (15.0, 28.5), (2.0, 28.8), (-10.0, 28.2)]

# ------------------------------------------------------------------ the rue de Rivoli: kerbs, markings, a crossing, cars
for y in (RIV[1], RIV[2]):
    K.clipped('trim', [(-45.0, y - 0.15), (45.0, y - 0.15), (45.0, y + 0.15), (-45.0, y + 0.15)], 0.0, 0.14)
x = -44.0
while x < 44.0:
    K.clipped('mark', [(x, 21.9), (x + 3.0, 21.9), (x + 3.0, 22.1), (x, 22.1)], 0.0, 0.03)
    x += 6.0
for k in range(6):
    y0 = RIV[1] + 0.6 + 1.6 * k
    K.box('mark', -9.0, y0, -5.0, y0 + 0.8, 0.0, 0.03)


def car(x, y, length, body, a=0.0):
    """A car on the street: its body, the glasshouse and the wheels."""
    K.turned_box(body, x, y, length, 1.8, 0.35, 1.05, a)
    K.turned_box('glass', x - 0.2, y, length * 0.55, 1.6, 1.0, 1.5, a)
    K.turned_box(body, x - 0.2, y, length * 0.5, 1.5, 1.48, 1.58, a)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.turned_box('tyre', x + sx * length * 0.32, y + sy * 0.82, 0.7, 0.25, 0.0, 0.65, a)


car(-18.0, 19.8, 4.4, 'carBlue')
car(9.0, 24.2, 4.6, 'carGrey')
K.turned_box('carWhite', 24.0, 19.9, 11.0, 2.5, 0.4, 3.1, 0.0)
K.turned_box('glass', 24.0, 19.9, 10.6, 2.56, 1.5, 2.6, 0.0)
for sx in (-1, 1):
    for sy in (-1, 1):
        K.turned_box('tyre', 24.0 + sx * 3.6, 19.9 + sy * 1.15, 0.9, 0.3, 0.0, 0.9, 0.0)

# the far pavement: a Morris column, a news kiosk, a plane tree, lamps
lathe('morris', M['sjBench'], [(0.0, 0.0), (0.8 * S, 0.0), (0.8 * S, 0.4 * S), (0.65 * S, 0.5 * S), (0.65 * S, 3.2 * S), (0.85 * S, 3.4 * S),
                               (0.85 * S, 3.6 * S), (0.5 * S, 4.1 * S), (0.12 * S, 4.4 * S), (0.1 * S, 4.8 * S), (0.0, 4.8 * S)], PL.p(-13.0, 32.5, 0.0), segs=20)
cylinder('morrisPosters', M['sjPoster'], 0.68 * S, 2.4 * S, PL.p(-13.0, 32.5, 0.65), segs=20)
K.box('bench', -28.2, 30.8, -25.8, 32.3, 0.0, 2.5)
K.box('poster', -28.25, 30.75, -25.75, 31.0, 0.9, 2.1)
lathe('kioskRoof', M['sjBench'], [(1.7 * S, 0.0), (1.7 * S, 0.25 * S), (1.0 * S, 0.8 * S), (0.2 * S, 1.1 * S), (0.0, 1.2 * S)], PL.p(-27.0, 31.55, 2.5), segs=6)
tree('planeFar', *PL.xy(-22.0, 34.0), h=13.0 * S, r=4.0 * S, mat='leaf', z=PL.p(0, 0, 0.0).z)
for x in (-18.0, -6.0, 1.5):
    K.lamp(x, 30.6, 4.4, 'iron')
SPOTS += [(-10.0, 31.0), (-15.0, 32.8), (-24.0, 30.9)]

# ------------------------------------------------------------------ the Haussmann block's edge
HX0, HY0, HY1 = BLOCK
BAYS = 6
HX1 = HX0 + 2.9 * BAYS                           # a whole block of six bays, its ends plain party walls
EAVE = 19.6
FLOORS = (4.8, 8.2, 11.3, 14.3, 17.0)
MANSARD = [(HY0 - 0.35, EAVE), (HY1, EAVE), (HY1, EAVE + 5.3), (HY0 + 2.2, EAVE + 5.3), (HY0 + 0.6, EAVE + 4.55)]
outline = [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)]
K.box('hauss', HX0, HY0, HX1, HY1, -0.2, EAVE)
K.band('htrim', outline, 4.6, 4.95, 0.25)
K.band('htrim', outline, EAVE - 0.6, EAVE, 0.45)
K.prism_x('zinc', HX0, HX1, MANSARD)
for k in range(BAYS):
    px = HX0 + 1.45 + 2.9 * k
    K.opening('shop', px, HY0, 0.0, 2.3, 3.6, 0.0, -1.0, 'rect', 0.25)
    K.side_prism('awnBlue' if k % 2 else 'awnGreen', px, HY0, 0.0, -1.0, 2.5, [(-0.1, 3.75), (1.4, 3.05), (1.4, 2.85), (-0.1, 3.6)])
    for f, fz in enumerate(FLOORS):
        K.window(px, HY0, fz + 0.45, 1.15, 2.25 if f < 4 else 1.9, 0.0, -1.0, frame='htrim', glass='glass', sill=f not in (1, 4), bars=True, depth=0.22)
        if f in (0, 2, 3):
            K.balcony(px, HY0, fz + 0.45, 1.5, 0.0, -1.0, depth=0.35, slab='htrim', rail='iron')
    K.dormer(px, HY0 + 0.5, EAVE + 0.9, 1.2, 1.9, 0.0, -1.0, wall='htrim', roof='zinc', glass='glass', out=0.8)
for fz in (FLOORS[1], FLOORS[4]):
    K.balcony((HX0 + HX1) / 2, HY0, fz + 0.45, HX1 - HX0 - 0.6, 0.0, -1.0, depth=0.9, slab='htrim', rail='iron')
for x0, x1 in ((HX0 - 0.1, HX0 + 0.5), (HX1 - 0.5, HX1 + 0.1)):   # the party walls, standing just above the roof
    K.prism_x('hauss', x0, x1, [(HY0 - 0.05, -0.2), (HY1 + 0.05, -0.2), (HY1 + 0.05, EAVE + 5.7), (HY0 + 2.1, EAVE + 5.7), (HY0 + 0.45, EAVE + 4.85),
                                (HY0 - 0.05, EAVE + 0.3)])
for x in (HX0 + 0.7, HX0 + 2.9 * 3, HX1 - 0.7):  # the stacks on the party walls and one between the bays
    K.box('chimney', x - 0.8, HY0 + 3.7, x + 0.8, HY0 + 5.3, EAVE + 5.0, EAVE + 7.45)          # the stack, its cap a little above its top
    K.box('htrim', x - 0.92, HY0 + 3.58, x + 0.92, HY0 + 5.42, EAVE + 7.3, EAVE + 7.6)
    for k in range(3):
        cylinder(f'pot{x:+.0f}{k}', M['sjPot'], 0.15 * S, 0.85 * S, PL.p(x - 0.45 + 0.45 * k, HY0 + 4.5, EAVE + 7.35), segs=8)

K.people(SPOTS, PL.people_scale(), seed=1523)
finish('railing', POSTS, M['sjIron'])
K.build({'stone': M['sjStone'], 'trim': M['sjTrim'], 'shade': M['sjShade'], 'recess': M['sjRecess'], 'poster': M['sjPoster'], 'statue': M['sjStatue'], 'walk': M['sjWalk'], 'iron': M['sjIron'],
         'pink': M['sjPink'], 'whiteF': M['sjWhiteF'], 'violet': M['sjViolet'], 'bench': M['sjBench'], 'lampGlass': M['sjLamp'],
         'mark': M['sjMark'], 'glass': M['sjGlass'], 'tyre': M['sjTyre'], 'carBlue': M['sjCarBlue'], 'carGrey': M['sjCarGrey'],
         'carWhite': M['sjCarWhite'], 'hauss': M['sjHauss'], 'htrim': M['sjHTrim'], 'zinc': M['sjZinc'], 'shop': M['sjShop'],
         'awnBlue': M['sjAwnBlue'], 'awnGreen': M['sjAwnGreen'], 'chimney': M['sjChimney']})
TURN = Matrix.Rotation(math.radians(-40.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('saint-jacques-tower')
