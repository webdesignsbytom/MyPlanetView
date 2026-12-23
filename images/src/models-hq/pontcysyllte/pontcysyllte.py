# The Pontcysyllte Aqueduct, in the high-quality look (hq.py, parts.py), laid out in metres (drawn shorter
# and lower than it is, with seven piers in place of eighteen): Telford's tall slender piers of dressed
# sandstone, tapering from their footings (cutwaters on the one in the river) to their capped tops; the
# cast-iron arch ribs under every span with their spandrel struts, the iron heads over the piers, and the
# cast-iron trough of flanged plates set like voussoirs, full of water; the towpath on its brackets with its
# iron railing, a painted narrowboat on the trough and walkers on the towpath; the stone abutments at each
# end. Below, the Dee in the dip of its valley, its gravel shores, the riverside path, trees on
# its banks, fields with hedges on the gentle slopes.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P pontcysyllte.py -- pontcysyllte-1024.png 1024 pontcysyllte.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1805)
PL = Plan(0.03, origin=(0.0, 0.0))
S = PL.S


def dressed(name, base, mortar, vary, w, h, squash=0.72):
    """Big dressed blocks in uneven courses, the joints near the stone's colour, so never brick."""
    mat = ashlar(name, base, mortar, vary, w, h, S, rough=0.88)
    for node in mat.node_tree.nodes:
        if node.bl_idname == 'ShaderNodeTexBrick':
            node.offset, node.offset_frequency = 0.37, 2
            node.squash, node.squash_frequency = squash, 3
            node.inputs['Color2'].default_value = (0.95, 0.94, 0.93, 1)
        if node.bl_idname == 'ShaderNodeBump':
            node.inputs['Strength'].default_value = 0.22
    return cavity(mat, 0.03, 0.5)


M['pcStone'] = dressed('pcStone', '#c4b59b', '#b2a38a', '#bdae94', 2.6, 1.0)
M['pcCap'] = cavity(material('pcCap', '#d2c5ac', 0.75, vary='#c8baa0', vary_scale=14, bump=0.08, bump_scale=200), 0.02, 0.55)
M['pcIron'] = cavity(material('pcIron', '#2e3236', 0.5, vary='#363b40', vary_scale=20, metallic=0.4), 0.02, 0.6)
M['pcTow'] = material('pcTow', '#8e8478', 0.9, vary='#857b70', vary_scale=30, bump=0.2, bump_scale=300)
M['pcCanal'] = material('pcCanal', '#5f8d8f', 0.12, vary='#6a9799', vary_scale=4, coat=0.7, bump=0.04, bump_scale=40)
M['pcHull'] = material('pcHull', '#26292b', 0.5)
M['pcGreen'] = material('pcGreen', '#2f5f48', 0.45, coat=0.3)
M['pcCream'] = material('pcCream', '#e9dcae', 0.5)
M['pcBlue'] = material('pcBlue', '#3c6ea3', 0.45, coat=0.3)
M['pcYellow'] = material('pcYellow', '#e2bd4a', 0.5)
M['pcGlass'] = material('pcGlass', '#3e4a54', 0.3)
M['pcHedge'] = material('pcHedge', '#4a7a33', 0.9, vary='#557f3a', vary_scale=20)
M['pcGrass'] = material('pcGrass', '#70a347', 0.9, vary='#64953f', vary_scale=12, bump=0.3, bump_scale=200)
M['pcMeadow'] = material('pcMeadow', '#8db456', 0.9, vary='#7fa64c', vary_scale=14, bump=0.3, bump_scale=220)
M['pcWater'] = material('pcWater', '#5b8b9a', 0.12, vary='#6797a5', vary_scale=4, coat=0.8, bump=0.06, bump_scale=40)
M['pcGravel'] = material('pcGravel', '#b3a893', 0.9, vary='#a39882', vary_scale=40, bump=0.5, bump_scale=260)
M['pcPath'] = material('pcPath', '#cbbd9f', 0.9, vary='#c0b293', vary_scale=40, bump=0.2, bump_scale=300)
M['pcSoil'] = material('pcSoil', '#6e5640', 0.95, vary='#7a6249', vary_scale=12, bump=0.4, bump_scale=120)
M['pcSideSand'] = cavity(banded(material('pcSideSand', '#c2a67a', 0.9, vary='#b5996c', vary_scale=8, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.006, strength=0.3), 0.03, 0.5)
M['pcClay'] = banded(material('pcClay', '#a07c5a', 0.92, vary='#926f4f', vary_scale=10, bump=0.4, bump_scale=90), 'Z', 0.314 / 0.005, strength=0.25)

AY = 2.0                                          # the aqueduct's line
TZ = 32.0                                         # the trough's bottom
ZS = TZ - 2.45                                    # the arches' springing on the piers' caps
PIERS = [-34.8, -23.2, -11.6, 0.0, 11.6, 23.2, 34.8]
X0, X1 = -46.4, 46.4                              # the abutments' faces
RW, WZ, VZ = 9.0, -1.0, 8.0                       # the river's half width and level; the valley's rise to its rims


def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def rx(Y):
    """The river's middle at Y: a gentle bend."""
    return 4.0 * math.sin(Y / 20.0)


# ------------------------------------------------------------------ the ground: the valley's gentle dip, the Dee, its shores, the fields
def gh(X, Y):
    d = abs(X - rx(Y))
    if d < RW:
        return WZ
    return WZ * (1.0 - smooth(RW, RW + 2.0, d)) + VZ * smooth(RW + 2.0, 44.0, d)


NAMES = ['pcGrass', 'pcMeadow', 'pcWater', 'pcGravel', 'pcPath', 'pcSoil', 'pcSideSand', 'pcClay']
GRASS, MEADOW, WATER, GRAVEL, PATH, SOIL, SIDESAND, CLAY = range(len(NAMES))


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    u = X - rx(Y)
    if abs(u) < RW + 0.2:
        return WATER
    if abs(u) < RW + 2.3:
        return GRAVEL
    if -15.6 < u < -13.8:
        return PATH
    if abs(u) > 17.0 and abs(Y) > 21.0:
        return MEADOW if (X > 0) == (Y > 0) else GRASS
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


land = ground_tile(lambda x, y: gh(*plan_of(x, y)) * S, [M[n] for n in NAMES], pick, rings=320, segs=960, side=side, side_rows=40)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


def frustum(role, x, y, z0, z1, ax0, ay0, ax1, ay1):
    """A block tapering from half sizes (ax0, ay0) at z0 to (ax1, ay1) at z1."""
    bm = K.bm(role)
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    add_prism(bm, [bm.verts.new(PL.p(x + sx * ax0, y + sy * ay0, z0)) for sx, sy in corners],
              [bm.verts.new(PL.p(x + sx * ax1, y + sy * ay1, z1)) for sx, sy in corners])


# ------------------------------------------------------------------ the piers: footings, tapering shafts, caps, the iron heads over them
for x in PIERS:
    gc = gh(x, AY)
    low = min(gh(x + sx, AY + sy) for sx in (-2.2, 2.2) for sy in (-5.0, 5.0))
    if abs(x - rx(AY)) < RW:
        K.solid('stone', [(x - 1.8, AY - 3.3), (x, AY - 5.0), (x + 1.8, AY - 3.3), (x + 1.8, AY + 3.3), (x, AY + 5.0), (x - 1.8, AY + 3.3)], WZ - 0.8, 0.9)
        K.solid('cap', [(x - 1.95, AY - 3.3), (x, AY - 5.2), (x + 1.95, AY - 3.3), (x + 1.95, AY + 3.3), (x, AY + 5.2), (x - 1.95, AY + 3.3)], 0.85, 1.15)
        base = 1.1
    else:
        K.box('stone', x - 1.85, AY - 3.4, x + 1.85, AY + 3.4, low - 0.8, gc + 0.9)
        K.band('cap', [(x - 1.85, AY - 3.4), (x + 1.85, AY - 3.4), (x + 1.85, AY + 3.4), (x - 1.85, AY + 3.4)], gc + 0.7, gc + 1.05, 0.12)
        base = gc + 1.0
    frustum('stone', x, AY, base - 0.1, ZS - 0.6, 1.45, 2.9, 0.98, 1.95)
    K.box('cap', x - 1.22, AY - 2.2, x + 1.22, AY + 2.2, ZS - 0.65, ZS - 0.2)
    K.box('cap', x - 1.36, AY - 2.35, x + 1.36, AY + 2.35, ZS - 0.25, ZS)
    K.box('iron', x - 1.12, AY - 1.95, x + 1.12, AY + 1.95, ZS - 0.02, TZ + 0.02)
    K.relief('iron', x, AY - 1.95, 0.0, -1.0, -0.05, 0.1, [(-1.12, ZS + 0.25), (1.12, ZS + 0.25), (1.12, ZS + 0.45), (-1.12, ZS + 0.45)])

# ------------------------------------------------------------------ the abutments at each end
for s in (-1, 1):
    xa, xb = s * X1, s * (X1 + 2.0)
    g = min(gh(s * (X1 + 1.0), AY + sy) for sy in (-3.4, 3.4))
    K.box('stone', xa, AY - 3.4, xb, AY + 3.4, g - 0.8, TZ + 1.3)
    out = [(min(xa, xb), AY - 3.4), (max(xa, xb), AY - 3.4), (max(xa, xb), AY + 3.4), (min(xa, xb), AY + 3.4)]
    K.band('cap', out, TZ + 1.0, TZ + 1.4, 0.22)
    K.band('cap', out, g - 0.2, g + 1.0, 0.18)
    K.box('tow', xa, AY - 3.4, xb, AY + 3.4, TZ + 1.3, TZ + 1.62)
    K.box('stone', xa, AY + 2.9, xb, AY + 3.4, TZ + 1.6, TZ + 2.5)
    K.box('cap', min(xa, xb) - 0.05, AY + 2.82, max(xa, xb) + 0.05, AY + 3.48, TZ + 2.45, TZ + 2.65)


# ------------------------------------------------------------------ the arch ribs and their spandrel struts under every span
def ribs(xa, xb):
    n = 16
    for yy in (AY - 1.6, AY - 0.55, AY + 0.55, AY + 1.6):
        top = [(xa + (xb - xa) * t / n, ZS + (TZ - 0.03 - ZS) * (1 - (2 * t / n - 1) ** 2)) for t in range(n + 1)]
        K.relief('iron', 0.0, yy, 0.0, -1.0, -0.12, 0.12, top + [(x, z - 0.5) for x, z in reversed(top)])
        if abs(yy - AY) > 1.0:
            for x, z in top[2:-2:2]:
                K.box('iron', x - 0.06, yy - 0.08, x + 0.06, yy + 0.08, z - 0.05, TZ + 0.02)


spans = [(X0, PIERS[0] - 1.12)] + [(a + 1.12, b - 1.12) for a, b in zip(PIERS, PIERS[1:])] + [(PIERS[-1] + 1.12, X1)]
for xa, xb in spans:
    ribs(xa, xb)

# ------------------------------------------------------------------ the trough: its bottom, sides, flanges and plate joints; the water
K.box('iron', X0 - 0.3, AY - 1.95, X1 + 0.3, AY + 1.95, TZ, TZ + 0.25)
for s in (-1, 1):
    K.box('iron', X0 - 0.3, AY + s * 1.75, X1 + 0.3, AY + s * 1.95, TZ, TZ + 1.65)
K.box('canal', X0 - 0.3, AY - 1.77, X1 + 0.3, AY + 1.77, TZ + 0.2, TZ + 1.35)
for zb, zt in ((TZ, TZ + 0.2), (TZ + 1.42, TZ + 1.65)):
    K.relief('iron', 0.0, AY - 1.95, 0.0, -1.0, -0.05, 0.1, [(X0, zb), (X1, zb), (X1, zt), (X0, zt)])
centres = [X0] + PIERS + [X1]
for a, b in zip(centres, centres[1:]):
    mid = (a + b) / 2
    for j in range(1, 10):
        u = a + (b - a) * j / 10
        tilt = (u - mid) * 0.06
        K.relief('iron', 0.0, AY - 1.95, 0.0, -1.0, -0.05, 0.08, [(u - 0.06 - tilt, TZ + 0.2), (u + 0.06 - tilt, TZ + 0.2), (u + 0.06, TZ + 1.42), (u - 0.06, TZ + 1.42)])

# ------------------------------------------------------------------ the towpath on its brackets, and its railing
K.box('tow', X0 - 0.3, AY - 2.65, X1 + 0.3, AY - 1.25, TZ + 1.62, TZ + 1.82)
for k in range(47):
    x = X0 + 1.0 + k * 2.0
    K.side_prism('iron', x, AY - 1.95, 0.0, -1.0, 0.1, [(-0.05, TZ + 1.0), (0.05, TZ + 1.0), (0.66, TZ + 1.6), (-0.05, TZ + 1.62)])
RX0, RX1 = X0 - 1.9, X1 + 1.9
n_posts = int((RX1 - RX0) / 0.45)
for k in range(n_posts + 1):
    x = RX0 + (RX1 - RX0) * k / n_posts
    K.box('iron', x - 0.03, AY - 2.62, x + 0.03, AY - 2.56, TZ + 1.6, TZ + 2.92)
K.box('iron', RX0, AY - 2.64, RX1, AY - 2.54, TZ + 2.88, TZ + 2.98)
K.box('iron', RX0, AY - 2.62, RX1, AY - 2.56, TZ + 2.3, TZ + 2.36)

# ------------------------------------------------------------------ the narrowboat on the trough
BX, BL, BY, WL = 9.0, 18.0, AY + 0.5, TZ + 1.35
xs, xbow = BX - BL / 2, BX + BL / 2
hull = [(xs, BY - 1.0), (xbow - 2.4, BY - 1.0), (xbow, BY), (xbow - 2.4, BY + 1.0), (xs, BY + 1.0), (xs - 0.3, BY)]
K.solid('hull', hull, WL - 0.4, WL + 0.45)
K.band('blue', hull, WL + 0.45, WL + 0.62, 0.02)
K.box('green', xs + 1.4, BY - 0.92, xbow - 4.2, BY + 0.92, WL + 0.6, WL + 1.75)
K.box('cream', xs + 1.3, BY - 1.0, xbow - 4.1, BY + 1.0, WL + 1.72, WL + 1.86)
K.box('cream', xs + 1.4, BY - 0.93, xbow - 4.2, BY - 0.9, WL + 1.45, WL + 1.58)
for k in range(5):
    x = xs + 3.0 + k * 2.1
    K.window(x, BY - 0.92, WL + 0.95, 0.55, 0.42, 0.0, -1.0, frame='cream', glass='glass', sill=False, bars=False, depth=0.08)
K.opening('yellow', xs + 2.2, BY - 0.92, WL + 0.8, 1.0, 0.55, 0.0, -1.0, 'rect', 0.06)
K.side_prism('cream', xbow - 3.2, BY, 1.0, 0.0, 1.6, [(-0.9, WL + 0.6), (0.0, WL + 0.6), (-0.9, WL + 1.6)])
K.box('iron', xbow - 5.2, BY - 0.08, xbow - 5.0, BY + 0.08, WL + 1.86, WL + 2.5)
K.box('iron', xs + 0.1, BY - 0.05, xs + 1.2, BY + 0.05, WL + 1.0, WL + 1.1)

# ------------------------------------------------------------------ the riverside: trees on the banks, hedges on the slopes
TREES = [(-16.0, -14.0, 8.5, 3.2, 'leaf'), (15.0, -22.0, 8.0, 3.0, 'leafDark'), (-17.5, -33.0, 8.0, 3.0, 'leafDark'), (13.0, -38.0, 7.5, 2.8, 'leaf'),
         (-14.0, 22.0, 9.0, 3.4, 'leafDark'), (15.0, 17.0, 8.5, 3.2, 'leaf'), (-13.0, 37.0, 8.0, 3.0, 'leaf'), (16.0, 34.0, 8.5, 3.2, 'leafDark'),
         (-33.0, -21.0, 7.5, 2.8, 'leaf'), (31.0, 25.0, 7.5, 2.8, 'leafDark'), (-30.0, 30.0, 7.0, 2.6, 'leafDark'), (33.0, -18.0, 7.0, 2.6, 'leaf')]
for x, y, h, r, mat in TREES:
    tree(f'tree{x:+.0f}{y:+.0f}', *PL.xy(x, y), h=h * S, r=r * S, mat=mat, z=PL.p(0, 0, gh(x, y) - 0.2).z)
for (ax, ay), (bx, by) in (((-46.0, -22.0), (-18.0, -22.0)), ((18.0, -22.0), (44.0, -22.0)), ((-44.0, 22.0), (-18.0, 22.0)), ((18.0, 22.0), (44.0, 22.0)),
                           ((-30.0, -40.0), (-30.0, -23.0)), ((30.0, 23.0), (30.0, 39.0))):
    n = int(math.hypot(bx - ax, by - ay) / 1.1)
    for k in range(n + 1):
        x, y = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
        if PL.r(x, y) < PL.reach - 1.5:
            K.blob('hedge', x, y, gh(x, y) + 0.5, rng.uniform(0.75, 0.95), 0.75)

spots = [(x, AY - 1.9, TZ + 1.82) for x in (-31.0, -18.5, -17.6, 3.5, 26.0)]
spots += [(rx(Y) - 14.7, Y, gh(rx(Y) - 14.7, Y)) for Y in (-27.0, -9.0, 12.0, 30.0)]
spots += [(rx(Y) + RW + 1.2, Y, gh(rx(Y) + RW + 1.2, Y)) for Y in (-12.0, 9.5)]
K.people(spots, PL.people_scale(), seed=1805)

K.build({'stone': M['pcStone'], 'cap': M['pcCap'], 'iron': M['pcIron'], 'tow': M['pcTow'], 'canal': M['pcCanal'], 'hull': M['pcHull'],
         'green': M['pcGreen'], 'cream': M['pcCream'], 'blue': M['pcBlue'], 'yellow': M['pcYellow'], 'glass': M['pcGlass'], 'hedge': M['pcHedge']})
TURN = Matrix.Rotation(math.radians(-12.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('pontcysyllte')
