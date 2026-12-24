# The Place de la Bourse in Bordeaux, in the high-quality look (hq.py, parts.py), laid out in metres: the
# curved classical fronts round the square, their ground floor of channelled stone with its arcades, the
# tall first-floor windows on their iron balconies, the attic storey, the cornice and balustrade, and the
# slate mansards with their dormers and chimneys; the central pavilion under its pediment and tall roof,
# and the two end pavilions facing the river under theirs. In the square the Three Graces fountain, drawn
# as its basin and column with the statues left out; in front the quay with its tram and cars, and the
# Miroir d'eau, the thin sheet of water on granite that mirrors the fronts. The ground is one piece with the base.
# Run: blender -b --factory-startup -P bordeaux.py -- bordeaux-1024.png 1024 bordeaux.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1755)
PL = Plan(0.037, origin=(0.0, -4.0))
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


M['bxStone'] = dressed('bxStone', '#e8dcc2', '#ddd0b4', '#e2d5ba', 2.6, 0.9)
M['bxRustic'] = cavity(banded(material('bxRustic', '#e2d5b9', 0.85, vary='#dbcdb0', vary_scale=14, bump=0.05, bump_scale=220), 'Z',
                              0.314 / (0.6 * S), strength=0.55), 0.03, 0.5)                  # channelled courses, no upright joints
M['bxTrim'] = cavity(material('bxTrim', '#efe6d1', 0.6, vary='#e8dec8', vary_scale=14, bump=0.05, bump_scale=220), 0.02, 0.55)
M['bxSlate'] = cavity(banded(material('bxSlate', '#5a646f', 0.55, vary='#535c66', vary_scale=10, bump=0.1, bump_scale=200), 'Z',
                             0.314 / (0.35 * S), strength=0.3), 0.02, 0.5)
M['bxZinc'] = material('bxZinc', '#a3aab0', 0.45, metallic=0.4)
M['bxGlass'] = material('bxGlass', '#3a4654', 0.25, vary='#44515f', vary_scale=4)
M['bxShop'] = material('bxShop', '#30363b', 0.35, vary='#3a4148', vary_scale=4)
M['bxIron'] = material('bxIron', '#24282b', 0.45, metallic=0.5)
M['bxChimney'] = cavity(material('bxChimney', '#d9ccb0', 0.8), 0.02, 0.5)
M['bxGranite'] = cavity(material('bxGranite', '#a7a49d', 0.7, vary='#9b9891', vary_scale=30, bump=0.1, bump_scale=200), 0.02, 0.5)
M['bxBronze'] = material('bxBronze', '#5f7c68', 0.4, vary='#557260', vary_scale=10, metallic=0.6)
M['bxWater'] = material('bxWater', '#5390a8', 0.08, vary='#5f9db5', vary_scale=4, coat=0.9, bump=0.04, bump_scale=40)
M['bxJet'] = material('bxJet', '#e8f1f4', 0.2, coat=0.6)
M['bxMirror'] = material('bxMirror', '#b4c4cc', 0.02, metallic=1.0)      # the water sheet, a mirror
M['bxTram'] = material('bxTram', '#ddd5c4', 0.35, coat=0.5)
M['bxTramSkirt'] = material('bxTramSkirt', '#6c6f73', 0.5)
M['bxTyre'] = material('bxTyre', '#2a2a2a', 0.8)
M['bxCarBlue'] = material('bxCarBlue', '#3b6ea8', 0.3, coat=0.6)
M['bxCarGrey'] = material('bxCarGrey', '#b9bec2', 0.3, coat=0.6)
M['bxCarWhite'] = material('bxCarWhite', '#eeeeea', 0.3, coat=0.6)
M['bxLamp'] = material('bxLamp', '#f3ead0', 0.3)
M['bxLeaf'] = material('bxLeaf', '#4f8a3f', 0.8, vary='#5b9548', vary_scale=14, bump=0.3, bump_scale=160)

M['bxPave'] = ashlar('bxPave', '#d9d1c1', '#cdc4b2', '#d3cab9', 2.4, 2.4, S)      # big square flags, not brick
M['bxQuay'] = ashlar('bxQuay', '#cdc6b6', '#c0b9a9', '#c7c0b0', 3.0, 1.6, S)
M['bxTrack'] = ashlar('bxTrack', '#8f8d88', '#7c7a75', '#888681', 0.8, 0.5, S)
M['bxRoad'] = material('bxRoad', '#5b5e63', 0.85, vary='#55585d', vary_scale=30, bump=0.2, bump_scale=300)
M['bxLawn'] = material('bxLawn', '#76a64b', 0.9, vary='#6a9a44', vary_scale=12, bump=0.3, bump_scale=200)
M['bxSoil'] = material('bxSoil', '#7a5f45', 0.95, vary='#86694d', vary_scale=12, bump=0.4, bump_scale=120)
M['bxSideSand'] = cavity(banded(material('bxSideSand', '#c9ac7d', 0.9, vary='#bc9f70', vary_scale=8, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.006, strength=0.3), 0.03, 0.5)
M['bxClay'] = banded(material('bxClay', '#a8825c', 0.92, vary='#9a7552', vary_scale=10, bump=0.4, bump_scale=90), 'Z', 0.314 / 0.005, strength=0.25)

Z1, Z2 = 5.8, 10.7                               # the arcade's top, the first floor's top
CORN = 15.2                                      # the cornice's top
KERB, TRACK, ROAD = -12.8, -18.6, -24.2
MIR = (-18.0, -36.5, 18.0, -26.3)                # the Miroir d'eau
FOUNT = (0.0, -1.0)                              # the Three Graces fountain


def arc(cx, cy, r, a0, a1, n=5):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


ARC_L, ARC_R = arc(-12.0, -4.0, 12.0, 180.0, 90.0), arc(12.0, -4.0, 12.0, 90.0, 0.0)
OUTER = [(36.0, -12.0)] + arc(12.0, -4.0, 24.0, 0.0, 90.0) + arc(-12.0, -4.0, 24.0, 90.0, 180.0) + [(-36.0, -12.0)]
FRONT = [(-24.0, -12.0)] + ARC_L + [(-7.0, 8.0), (-7.0, 7.0), (7.0, 7.0), (7.0, 8.0)] + ARC_R + [(24.0, -12.0)]
FOOT = FRONT + OUTER                             # the whole range round the square, clockwise
ROOF = [(-24.0, -12.0)] + ARC_L + ARC_R + [(24.0, -12.0)] + OUTER          # the same without the central pavilion's step


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


# ------------------------------------------------------------------ the ground: the square, the quay with its tram tracks and road, lawns
def gh(X, Y):
    return 0.0


NAMES = ['bxPave', 'bxQuay', 'bxTrack', 'bxRoad', 'bxLawn', 'bxSoil', 'bxSideSand', 'bxClay']
PAVE, QUAYS, TRACKS, ROADS, LAWN, SOIL, SIDESAND, CLAY = range(len(NAMES))


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y > KERB:
        return PAVE
    if Y > TRACK:
        return TRACKS
    if Y > ROAD:
        return ROADS
    if Y < MIR[1] - 2.2 and abs(X) > 3.0:
        return LAWN
    return QUAYS


def side(z, x, y):
    """The cut down the base's edge: the ground's cover, its soil, then sands and clays."""
    top = gh(*plan_of(x, y)) * S
    if z > top - 0.008:
        return pick(z, 1.0, x, y)
    if z > top - 0.022:
        return SOIL
    u = z + 0.01 * math.sin(math.atan2(y, x) * 3.0 + 0.8)
    return CLAY if math.sin(u * 90.0) + 0.5 * math.sin(u * 215.0 + 1.3) > 0.6 else SIDESAND


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M[n] for n in NAMES], pick, rings=320, segs=960, side=side, side_rows=40)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
SPOTS = []


def frustum(role, lower, z0, upper, z1):
    """A roof's slope between two rings of the same points, one inset from the other."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(x, y, z1)) for x, y in upper], [bm.verts.new(PL.p(x, y, z0)) for x, y in lower])


# ------------------------------------------------------------------ the range: channelled ground floor, dressed stone above, mouldings
K.solid('rustic', FOOT, -0.2, Z1)
K.solid('stone', FOOT, Z1, CORN)
K.band('trim', FOOT, -0.2, 0.45, 0.12)
K.band('trim', FOOT, Z1 - 0.25, Z1 + 0.15, 0.2)
K.band('trim', FOOT, Z2 - 0.15, Z2 + 0.12, 0.12)
K.cornice('trim', FOOT, CORN, out=0.75, h=0.8)
RINGS = [(0.6, CORN - 0.05), (2.6, 19.0), (5.6, 20.4)]     # the mansard: its steep slope, then the shallow one to the ridge
for (i0, z0), (i1, z1) in zip(RINGS, RINGS[1:]):
    frustum('slate', offset_outline(ROOF, -i0), z0, offset_outline(ROOF, -i1), z1)


def bays(a, b, n):
    """n bays along the wall from a to b: their middles and the wall's outward normal."""
    (ax, ay), (bx, by) = a, b
    length = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / length, -(bx - ax) / length
    return [(ax + (bx - ax) * (k + 0.5) / n, ay + (by - ay) * (k + 0.5) / n) for k in range(n)], nx, ny


def bay(x, y, nx, ny, hood='cornice', dormer=True):
    """One bay of the fronts: the arcade with its shopfront and keystone, the first-floor window on its
    balcony, the attic window over it, and a dormer in the mansard."""
    K.opening('trim', x, y, -0.1, 2.8, 5.0, nx, ny, 'arch', 0.2)
    K.opening('shop', x, y, -0.1, 2.3, 4.7, nx, ny, 'arch', 0.28)
    K.opening('trim', x, y, 3.1, 2.3, 0.14, nx, ny, 'rect', 0.36)
    K.relief('trim', x, y, nx, ny, -0.1, 0.3, [(-0.24, 4.55), (0.24, 4.55), (0.32, 5.35), (-0.32, 5.35)])
    K.balcony(x, y, Z1 + 0.45, 2.1, nx, ny, depth=0.7, slab='trim', rail='iron')
    K.window(x, y, Z1 + 0.5, 1.4, 3.3, nx, ny, 'rect', frame='trim', glass='glass', sill=False, hood=hood, bars=True, depth=0.3)
    K.window(x, y, Z2 + 0.7, 1.3, 2.1, nx, ny, 'rect', frame='trim', glass='glass', sill=True, bars=True, depth=0.3)
    if dormer:
        K.dormer(x - nx * 2.3, y - ny * 2.3, 15.7, 1.4, 1.8, nx, ny, wall='trim', roof='slate', glass='glass', out=1.5)


RUNS = [((-24.0, -12.0), (-24.0, -4.0), 2), ((24.0, -4.0), (24.0, -12.0), 2), ((-36.0, -4.0), (-36.0, -12.0), 2),
        ((-12.0, 8.0), (-7.0, 8.0), 1), ((7.0, 8.0), (12.0, 8.0), 1)]
RUNS += [(p, q, 1) for p, q in zip(ARC_L, ARC_L[1:])] + [(p, q, 1) for p, q in zip(ARC_R, ARC_R[1:])]
for a, b, n in RUNS:
    spots, nx, ny = bays(a, b, n)
    for x, y in spots:
        bay(x, y, nx, ny, dormer=abs(y + 10.0) > 1.0)
K.parapet([(-24.0, -12.0)] + ARC_L + [(-7.0, 8.0)], CORN, h=1.0, spacing=0.45, role='trim')
K.parapet([(7.0, 8.0)] + ARC_R + [(24.0, -12.0)], CORN, h=1.0, spacing=0.45, role='trim')
K.parapet([(-36.0, -4.0), (-36.0, -12.0)], CORN, h=1.0, spacing=0.45, role='trim')
K.parapet([(36.0, -12.0), (36.0, -4.0)], CORN, h=1.0, spacing=0.45, role='trim')


def disc(cu, cz, r, n=24):
    return [(cu + r * math.cos(2 * math.pi * k / n), cz + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def pavilion(x0, y0, x1, y1, n, rise):
    """A pavilion's front: giant pilasters, n bays with pedimented windows, and a pediment over all with
    a round window in its set-back tympanum, backed by a gable wall into the roof."""
    spots, nx, ny = bays((x0, y0), (x1, y1), n)
    for x, y in spots:
        bay(x, y, nx, ny, hood='pediment', dormer=False)
    K.pilasters(x0, y0, x1, y1, n, Z1 + 0.2, CORN - 0.8, w=0.8, out=0.3, role='trim')
    cx, cy, hw = (x0 + x1) / 2, (y0 + y1) / 2, math.hypot(x1 - x0, y1 - y0) / 2 + 0.4
    outer = [(-hw, CORN), (hw, CORN), (0.0, CORN + rise + 0.6)]
    inner = offset_outline(outer, -0.5)
    for quad in ([outer[0], outer[1], inner[1], inner[0]], [outer[0], inner[0], inner[2], outer[2]], [inner[1], outer[1], outer[2], inner[2]]):
        K.relief('trim', cx, cy, nx, ny, -0.3, 0.6, quad)                  # the level and raking cornices
    K.relief('stone', cx, cy, nx, ny, -0.3, 0.25, inner)                   # the tympanum, set back
    oz = CORN + 0.5 + (rise - 0.4) * 0.42
    K.relief('trim', cx, cy, nx, ny, -0.3, 0.42, disc(0.0, oz, 0.85))       # the round window in it
    K.relief('glass', cx, cy, nx, ny, -0.3, 0.5, disc(0.0, oz, 0.62))


pavilion(-7.0, 7.0, 7.0, 7.0, 3, 3.2)
K.prism_y('stone', 7.25, 9.2, [(-7.0, CORN - 0.1), (7.0, CORN - 0.1), (0.0, CORN + 3.0)])
for sx in (-1, 1):
    xa, xb = sorted((sx * 24.0, sx * 36.0))
    pavilion(xa, -12.0, xb, -12.0, 3, 2.8)
    K.prism_y('stone', -11.75, -9.6, [(xa, CORN - 0.1), (xb, CORN - 0.1), ((xa + xb) / 2, CORN + 2.6)])

# the central pavilion's tall roof and its zinc top
PAV = [(-7.0, 7.0), (7.0, 7.0), (7.0, 20.0), (-7.0, 20.0)]
BELL = [(0.6, CORN - 0.05), (1.0, 18.0), (1.7, 20.4), (2.8, 22.4), (4.2, 23.6)]
for (i0, z0), (i1, z1) in zip(BELL, BELL[1:]):
    frustum('slate', offset_outline(PAV, -i0), z0, offset_outline(PAV, -i1), z1)
TOP = offset_outline(PAV, -4.2)
frustum('zinc', TOP, 23.55, offset_outline(PAV, -4.5), 23.95)

# chimney stacks on the ridges
for x, y, a in ((-9.5, 14.0, 0.0), (9.5, 14.0, 0.0), (-24.7, 8.7, 45.0), (24.7, 8.7, -45.0), (-30.0, -5.0, 90.0), (30.0, -5.0, 90.0)):
    K.turned_box('chimney', x, y, 1.8, 0.8, 19.6, 22.0, math.radians(a))
    K.turned_box('chimney', x, y, 2.1, 1.05, 21.9, 22.35, math.radians(a))

# ------------------------------------------------------------------ the Three Graces fountain: its basin, bowl and column, without the statues
fx, fy = FOUNT
lathe('basin', M['bxGranite'], [(0.0, -0.1 * S), (5.2 * S, -0.1 * S), (5.2 * S, 0.75 * S), (4.75 * S, 0.75 * S), (4.75 * S, 0.3 * S), (0.0, 0.3 * S)],
      PL.p(fx, fy, 0.0), segs=56)
cylinder('basinWater', M['bxWater'], 4.73 * S, 0.28 * S, PL.p(fx, fy, 0.32), segs=56)
lathe('column', M['bxGranite'], [(0.0, 0.5 * S), (1.7 * S, 0.5 * S), (1.7 * S, 1.0 * S), (1.2 * S, 1.2 * S), (0.85 * S, 1.4 * S), (0.8 * S, 2.5 * S),
                                 (1.9 * S, 2.9 * S), (2.15 * S, 3.15 * S), (1.95 * S, 3.3 * S), (1.8 * S, 3.3 * S), (1.75 * S, 3.05 * S),
                                 (0.6 * S, 3.05 * S), (0.55 * S, 7.2 * S),
                                 (0.82 * S, 7.5 * S), (0.85 * S, 7.85 * S), (0.0, 7.85 * S)], PL.p(fx, fy, 0.0), segs=40)
cylinder('bowlWater', M['bxWater'], 1.74 * S, 0.13 * S, PL.p(fx, fy, 3.07), segs=40)
lathe('finial', M['bxBronze'], [(0.0, 0.0), (0.45 * S, 0.0), (0.6 * S, 0.45 * S), (0.4 * S, 0.9 * S), (0.22 * S, 1.1 * S), (0.3 * S, 1.3 * S), (0.0, 1.5 * S)],
      PL.p(fx, fy, 7.8), segs=24, smooth=True)
for k in range(8):
    a = math.pi * k / 4 + math.pi / 8
    K.blob('jet', fx + 2.05 * math.cos(a), fy + 2.05 * math.sin(a), 1.9, 0.09, 13.0)
    K.blob('jet', fx + 2.05 * math.cos(a), fy + 2.05 * math.sin(a), 0.62, 0.3, 0.25)
for x, y in ((-7.0, -6.5), (7.0, -6.5), (-7.0, 4.5), (7.0, 4.5)):
    K.lamp(x, y, 5.2, 'iron')

# ------------------------------------------------------------------ the quay: kerbs, the tram on its tracks, cars, lamps, the Miroir d'eau
for y0, y1 in ((KERB - 0.35, KERB), (ROAD - 0.35, ROAD)):
    K.clipped('granite', [(-60.0, y0), (60.0, y0), (60.0, y1), (-60.0, y1)], -0.05, 0.12)
for yc in (-14.4, -17.0):
    for dy in (-0.72, 0.72):
        K.clipped('iron', [(-60.0, yc + dy - 0.05), (60.0, yc + dy - 0.05), (60.0, yc + dy + 0.05), (-60.0, yc + dy + 0.05)], -0.05, 0.03)


def tram(x0, y, n=3, length=7.8):
    """The tram: n sections in its pale livery with dark glass, a grey skirt and roof boxes, joined by
    grey bellows, with a raked windscreen at each end."""
    step = length + 0.6
    for k in range(n):
        cx = x0 + k * step + length / 2
        K.turned_box('tram', cx, y, length, 2.4, 0.38, 3.3, 0.0)
        K.turned_box('glass', cx, y, length - 1.2, 2.46, 1.3, 2.75, 0.0)
        K.turned_box('tramSkirt', cx, y, length - 0.2, 2.44, 0.12, 0.85, 0.0)
        K.turned_box('tramSkirt', cx, y, length * 0.45, 1.5, 3.2, 3.65, 0.0)
        if k:
            K.turned_box('tramSkirt', cx - step / 2, y, 1.0, 2.2, 0.2, 3.1, 0.0)
    for x, s in ((x0, 1), (x0 + (n - 1) * step + length, -1)):
        K.turned_box('glass', x + s * 0.35, y, 0.8, 2.3, 1.3, 3.0, 0.0)


tram(3.0, -14.4)


def car(x, y, length, body, a=0.0):
    """A car on the quay: its body, the glasshouse and the wheels."""
    K.turned_box(body, x, y, length, 1.8, 0.35, 1.05, a)
    K.turned_box('glass', x - 0.2, y, length * 0.55, 1.6, 1.0, 1.5, a)
    K.turned_box(body, x - 0.2, y, length * 0.5, 1.5, 1.48, 1.58, a)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.turned_box('tyre', x + sx * length * 0.32, y + sy * 0.82, 0.7, 0.25, 0.0, 0.65, a)


car(-16.0, -20.0, 4.4, 'carBlue')
car(-6.5, -22.8, 4.6, 'carGrey')
car(14.0, -22.8, 4.4, 'carWhite')
for x in (-24.0, -12.0, 12.0, 24.0):
    K.lamp(x, ROAD - 0.95, 5.0, 'iron')

x0, y0, x1, y1 = MIR
K.box('mirror', x0, y0, x1, y1, -0.1, 0.03)
K.band('granite', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], -0.1, 0.06, 0.35)


def plane_tree(x, y, h):
    """A plane tree on the quay: a pale trunk and a broad crown."""
    K.box('trunk', x - 0.25, y - 0.25, x + 0.25, y + 0.25, -0.1, h * 0.5)
    K.blob('leaf', x, y, h * 0.68, 2.6, 0.8)
    for k in range(5):
        a = 2 * math.pi * k / 5 + rng.uniform(-0.3, 0.3)
        K.blob('leaf', x + 1.6 * math.cos(a), y + 1.6 * math.sin(a), h * 0.62 + rng.uniform(-0.4, 0.6), 1.6, 0.85)


for x in (-24.0, 24.0):
    plane_tree(x, -28.5, 8.5)

SPOTS += [(-3.5, -7.0), (4.0, -5.5), (-9.0, -2.0), (10.5, 0.5), (-14.0, -9.0), (16.0, -8.5), (2.0, 3.5), (-18.5, -10.5),
          (-12.0, -29.0, 0.03), (-5.0, -31.0, 0.03), (3.5, -28.0, 0.03), (9.0, -33.0, 0.03), (15.0, -27.5, 0.03),
          (-14.0, -38.0), (12.0, -38.5), (0.5, -38.5), (-22.0, -25.2), (27.0, -26.0)]
K.people(SPOTS, PL.people_scale(), seed=1755)
K.build({'stone': M['bxStone'], 'rustic': M['bxRustic'], 'trim': M['bxTrim'], 'slate': M['bxSlate'], 'zinc': M['bxZinc'], 'glass': M['bxGlass'],
         'shop': M['bxShop'], 'iron': M['bxIron'], 'chimney': M['bxChimney'], 'granite': M['bxGranite'], 'jet': M['bxJet'], 'mirror': M['bxMirror'],
         'tram': M['bxTram'], 'tramSkirt': M['bxTramSkirt'], 'tyre': M['bxTyre'], 'carBlue': M['bxCarBlue'], 'carGrey': M['bxCarGrey'],
         'carWhite': M['bxCarWhite'], 'lampGlass': M['bxLamp'], 'leaf': M['bxLeaf'], 'trunk': M['trunk']})
TURN = Matrix.Rotation(math.radians(-26.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('bordeaux')
