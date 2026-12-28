# Xochimilco in Mexico City, in the high-quality look (hq.py, parts.py), laid out in metres: the painted
# trajineras moored side by side at the landing with their arched name boards facing the quay, each with
# its canopy on posts, the long table and benches inside, and a boatman with his pole; another trajinera
# poled out along the canal, a flower seller's canoe, the water hyacinth along the banks; across the
# canal the chinampa gardens in rows of lettuce and beds of flowers, a side canal between them, the tall
# narrow ahuejote willows on their banks and a small hut; on the quay the steps down to the water,
# bollards, two stalls under their awnings, lamps and people. The ground is one piece with the base.
# Run: blender -b --factory-startup -P xochimilco.py -- xochimilco-1024.png 1024 xochimilco.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(1508)
PL = Plan(0.075, origin=(0.0, 0.0))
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


def paint(name, hexc, rough=0.45):
    return cavity(material(name, hexc, rough, vary=hexc, vary_scale=20, bump=0.04, bump_scale=260), 0.015, 0.6)


M['xcStone'] = dressed('xcStone', '#bdb3a0', '#a99f8c', '#b6ac98', 2.2, 0.8)
M['xcWood'] = cavity(material('xcWood', '#8a6644', 0.7, vary='#7d5c3d', vary_scale=30, bump=0.2, bump_scale=200), 0.02, 0.5)
M['xcHull'] = material('xcHull', '#5a4433', 0.6, vary='#4f3b2c', vary_scale=20)
M['xcDeck'] = banded(material('xcDeck', '#a3825c', 0.7, vary='#977651', vary_scale=30), 'X', 0.314 / (0.18 * S), strength=0.2)
M['xcAhue'] = material('xcAhue', '#5f9440', 0.85, vary='#538638', vary_scale=12, bump=0.3, bump_scale=160)
M['xcMarigold'] = material('xcMarigold', '#f3a624', 0.7, vary='#f0b938', vary_scale=20)
M['xcLilac'] = material('xcLilac', '#a17ccc', 0.7)
M['xcWhiteF'] = material('xcWhiteF', '#f1efe6', 0.7)
M['xcPink'] = material('xcPink', '#e98bbd', 0.6)
M['xcHyacinth'] = material('xcHyacinth', '#4f8a3a', 0.7, vary='#5c9944', vary_scale=20)
M['xcAdobe'] = cavity(material('xcAdobe', '#c9a77f', 0.9, vary='#bd9b73', vary_scale=10, bump=0.3, bump_scale=120), 0.02, 0.5)
M['xcTin'] = banded(material('xcTin', '#9aa1a3', 0.45, metallic=0.5), 'X', 0.314 / (0.25 * S), strength=0.3)
M['xcAwnBlue'] = paint('xcAwnBlue', '#2f74bd', 0.7)
M['xcAwnGreen'] = paint('xcAwnGreen', '#2f9a58', 0.7)
M['xcGoods'] = material('xcGoods', '#e8c35a', 0.7)
M['xcIron'] = material('xcIron', '#2f3436', 0.5, metallic=0.5)
M['xcLamp'] = material('xcLamp', '#f4ecd0', 0.3)
COLOURS = {'blue': '#2d6cb8', 'green': '#2f9a55', 'yellow': '#f0bd2f', 'teal': '#22a2a6', 'violet': '#7a52b3', 'lime': '#8cc63f',
           'cream': '#f3efe0', 'navy': '#1f3f78', 'deep': '#155f63', 'white': '#f7f5ee', 'forest': '#1d6b3a'}
for key, hexc in COLOURS.items():
    M['xc_' + key] = paint('xc_' + key, hexc)

M['xcGrass'] = material('xcGrass', '#6e9c45', 0.9, vary='#62903d', vary_scale=12, bump=0.3, bump_scale=200)
M['xcRows'] = material('xcRows', '#7fb24d', 0.85, vary='#73a645', vary_scale=30, bump=0.4, bump_scale=200)
M['xcPave'] = ashlar('xcPave', '#cbbfa6', '#ada28a', '#c3b79e', 1.1, 1.1, S)
M['xcWater'] = material('xcWater', '#5f8f7e', 0.1, vary='#6a9a88', vary_scale=4, coat=0.8, bump=0.06, bump_scale=40)
M['xcBank'] = material('xcBank', '#6f5842', 0.95, vary='#7b634b', vary_scale=12, bump=0.5, bump_scale=120)
M['xcSoil'] = material('xcSoil', '#5e4633', 0.95, vary='#6a5039', vary_scale=12, bump=0.4, bump_scale=160)
M['xcSideSand'] = cavity(banded(material('xcSideSand', '#b99a70', 0.9, vary='#ad8f66', vary_scale=8, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.006, strength=0.3), 0.03, 0.5)
M['xcClay'] = banded(material('xcClay', '#7d6450', 0.92, vary='#715a47', vary_scale=10, bump=0.4, bump_scale=90), 'Z', 0.314 / 0.005, strength=0.25)

DZ = 0.4                                         # everything stands this much higher than first drawn, so the canals' water is the
                                                 # turf's top and meets the rim level with it (28 Dec 2026, the user's base rules)
WZ = -0.4 + DZ                                   # the canals
LZ = 0.3 + DZ                                    # the chinampas
QY, QZ = -11.0, 0.5 + DZ                         # the quay's edge and height
SX0, SX1 = 7.5, 11.0                             # the side canal
RIM = (PLINTH_R - 0.01) / S                      # the ground's edge, in metres
RAMP = 0.8                                       # the quay and the chinampas come down to the water's level over this band inside it


def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def back_bank(X):
    return 5.0 + 0.5 * math.sin(X / 6.0)


def into_land(X, Y):
    """How far (X, Y) lies into the chinampas from the water's edge (negative in the canals)."""
    return min(Y - back_bank(X), max(SX0 - X, X - SX1))


# ------------------------------------------------------------------ the ground: the quay, the canals, the chinampas
def ramp(t, e=0.15):
    """0 at the rim to 1 at the band's inner edge: an even slope, eased over e at each end, so the paving's
    steepest face stays under 60 degrees and keeps the paving's pattern (no switch to the walls' courses)."""
    t = min(1.0, max(0.0, t))
    v = 1.0 / (1.0 - e)
    if t < e:
        return v * t * t / (2 * e)
    if t > 1.0 - e:
        return 1.0 - v * (1.0 - t) ** 2 / (2 * e)
    return v * (t - e / 2)


def gh(X, Y):
    """The ground's height, brought down to the water's (the turf's top) inside the rim."""
    return raw_gh(X, Y) * ramp((RIM - math.hypot(X, Y)) / RAMP)


def raw_gh(X, Y):
    if Y < QY - 0.9:
        return QZ
    if Y < QY:
        return WZ
    return WZ + (LZ - WZ) * smooth(0.0, 0.7, into_land(X, Y))


NAMES = ['xcGrass', 'xcRows', 'xcPave', 'xcWater', 'xcBank', 'xcSoil', 'xcSideSand', 'xcClay']
GRASS, ROWS, PAVE, WATER, BANK, SOIL, SIDESAND, CLAY = range(len(NAMES))


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if Y < QY - 0.9:
        return PAVE
    e = into_land(X, Y)
    if e < 0.05:
        return WATER
    if math.hypot(X, Y) > RIM - RAMP - 0.4:          # the chinampas end in grass before the rim: no bank or soil at the edge
        return GRASS
    if e < 0.7:
        return BANK
    if e < 2.0 or X > SX1 or Y > 17.0:
        return GRASS
    if X < -1.0:
        return ROWS if math.sin(Y * 2 * math.pi / 1.3) > -0.1 else SOIL
    return SOIL if math.sin(X * 2 * math.pi / 1.6) > 0.3 else GRASS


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
SPOTS = []                                       # where people stand or sit
TEXTS = []


# ------------------------------------------------------------------ the trajineras
def trajinera(bx, by, hdeg, col, panel, ink, trim, name, seats, L=11.0, B=2.7):
    """A trajinera at (bx, by) with its bow to the heading: the hull, its painted gunwale and stripe, the
    benches and table, the canopy on its posts and the arched board over the bow with the boat's name."""
    h = math.radians(hdeg)
    c, s = math.cos(h), math.sin(h)

    def T(lx, ly):
        return bx + lx * c - ly * s, by + lx * s + ly * c

    def outline(d):
        a, b = L / 2 + d, B / 2 + d
        return [T(-a, -b + 0.35), T(-a + 0.6, -b), T(a - 0.6, -b), T(a, -b + 0.35), T(a, b - 0.35), T(a - 0.6, b), T(-a + 0.6, b), T(-a, b - 0.35)]

    def lprism(role, lx0, lx1, prof):
        bm = K.bm(role)
        add_prism(bm, [bm.verts.new(PL.p(*T(lx0, ly), z)) for ly, z in prof], [bm.verts.new(PL.p(*T(lx1, ly), z)) for ly, z in prof])

    FZ = WZ + 0.25
    RZ = FZ + 2.4
    K.solid('hull', outline(0.0), WZ - 0.3, FZ)
    K.solid('deck', outline(-0.1), FZ - 0.05, FZ + 0.03)
    K.band(col, outline(0.03), FZ - 0.1, WZ + 0.72, -0.15)
    K.band(trim, outline(0.0), WZ + 0.44, WZ + 0.56, 0.06)
    K.turned_box('white', *T(-0.2, 0.0), 6.8, 0.7, FZ, FZ + 0.78, h)                 # the table under its cloth
    for sy in (-1, 1):
        K.turned_box(trim, *T(-0.2, sy * 1.0), 6.8, 0.52, FZ, FZ + 0.46, h)
        for lx in (-4.0, -1.35, 1.35, 4.0):
            px, py = T(lx, sy * (B / 2 - 0.22))
            bar(f'post{name}{lx:+.0f}{sy}', M['xc_' + trim], PL.p(px, py, FZ - 0.05), PL.p(px, py, RZ + 0.05), 0.11 * S)
    roof = [(-1.42 + 2.84 * k / 12, RZ + 0.2 * (1 - ((-1.42 + 2.84 * k / 12) / 1.42) ** 2)) for k in range(13)]
    lprism(col, -4.7, 4.68, [(u, z - 0.08) for u, z in roof[::-1]] + roof)
    for sy in (-1, 1):
        lprism(trim, -4.75, 4.66, [(sy * 1.36, RZ - 0.14), (sy * 1.5, RZ - 0.14), (sy * 1.5, RZ + 0.06), (sy * 1.36, RZ + 0.06)])
    # the arched board over the bow, its panel, its flowers and the name
    ax, ay = T(4.72, 0.0)

    def arch(w, z0, zs, zt, steps=16):
        return [(-w, z0), (w, z0)] + [(w * math.cos(math.pi * k / steps), zs + (zt - zs) * math.sin(math.pi * k / steps)) for k in range(steps + 1)]
    K.relief(col, ax, ay, c, s, -0.07, 0.07, arch(1.6, RZ - 0.4, RZ + 0.85, RZ + 2.0))
    K.relief(panel, ax, ay, c, s, 0.06, 0.1, arch(1.3, RZ - 0.2, RZ + 0.8, RZ + 1.7))
    K.relief(trim, ax, ay, c, s, 0.06, 0.12, [(-1.6, RZ - 0.4), (1.6, RZ - 0.4), (1.6, RZ - 0.25), (-1.6, RZ - 0.25)])
    for k in range(1, 8):
        a = math.pi * k / 8
        fx, fy = T(4.86, -1.45 * math.cos(a))
        K.blob(('pink', 'whiteF', 'yellowF')[k % 3], fx, fy, RZ + 0.85 + 1.08 * math.sin(a), 0.15, 0.9)
    for sy in (-1, 1):
        K.blob(trim, *T(4.72, sy * 1.6), RZ + 0.92, 0.16, 1.0)
    TEXTS.append((name, ink, T(4.72 + 0.135, 0.0), RZ + 0.62, math.atan2(c, -s)))
    # the boatman's pole at the stern, and who sits inside
    p0, p1 = T(-L / 2 + 0.9, 0.5), T(-L / 2 - 1.2, 1.0)
    bar(f'pole{name}', M['xcWood'], PL.p(p0[0], p0[1], FZ + 2.6), PL.p(p1[0], p1[1], WZ - 0.6), 0.07 * S)
    SPOTS.append((*T(-L / 2 + 0.7, 0.2), FZ))
    for lx, sy in seats:
        SPOTS.append((*T(lx, sy * 0.95), FZ - 0.3))


BOATS = [(-9.0, 'blue', 'yellow', 'navy', 'green', 'LUPITA', [(-2.0, 1), (0.8, -1), (2.4, 1)]),
         (-5.4, 'green', 'cream', 'forest', 'yellow', 'XOCHITL', [(-1.0, -1), (1.6, 1)]),
         (-1.8, 'yellow', 'blue', 'white', 'green', 'PALOMA', [(-2.6, 1), (0.2, -1), (2.0, -1), (2.8, 1)]),
         (1.8, 'teal', 'yellow', 'deep', 'blue', 'ROSITA', [(-0.6, 1), (1.8, -1)]),
         (5.4, 'violet', 'yellow', 'navy', 'teal', 'MARISOL', [(-1.8, -1), (1.2, 1), (2.6, -1)])]
for x, col, panel, ink, trim, name, seats in BOATS:
    trajinera(x, QY + 0.25 + 5.5, -90.0, col, panel, ink, trim, name, seats)
trajinera(12.0, 1.0, -40.0, 'lime', 'blue', 'white', 'yellow', 'ESTRELLA', [(-2.2, 1), (-0.4, -1), (1.0, 1), (2.6, -1), (3.0, 1)])

for name, ink, (tx, ty), tz, a in TEXTS:
    cu = bpy.data.curves.new('name' + name, 'FONT')
    cu.body = name
    cu.size = (0.52 if len(name) < 8 else 0.45) * S
    cu.extrude = 0.02 * S
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    ob = bpy.data.objects.new('name' + name, cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(M['xc_' + ink])
    ob.rotation_euler = (math.pi / 2, 0.0, a)
    ob.location = PL.p(tx, ty, tz)

# ------------------------------------------------------------------ the flower seller's canoe
cx0, cy0, ch = -13.0, -4.0, math.radians(15.0)
canoe = [(cx0 + lx * math.cos(ch) - ly * math.sin(ch), cy0 + lx * math.sin(ch) + ly * math.cos(ch))
         for lx, ly in ((-2.8, 0.0), (-2.2, -0.6), (2.2, -0.6), (2.9, 0.0), (2.2, 0.6), (-2.2, 0.6))]
K.solid('hull', canoe, WZ - 0.25, WZ + 0.12)
K.band('green', canoe, WZ + 0.05, WZ + 0.35, -0.1)
for k, (lx, ly) in enumerate(((-1.2, 0.2), (-0.5, -0.2), (0.3, 0.25), (1.0, -0.15), (1.6, 0.15), (-1.6, -0.2))):
    fx, fy = cx0 + lx * math.cos(ch) - ly * math.sin(ch), cy0 + lx * math.sin(ch) + ly * math.cos(ch)
    K.blob(('pink', 'yellowF', 'whiteF', 'lilac', 'marigold', 'pink')[k], fx, fy, WZ + 0.45, 0.32, 0.9)
SPOTS.append((cx0 - 2.0 * math.cos(ch), cy0 - 2.0 * math.sin(ch), WZ + 0.12))

# ------------------------------------------------------------------ the quay: its steps, bollards, stalls, lamps
def quay_end(y):
    """Where the quay's stonework stops, square, before the band where the quay comes down to the rim."""
    return math.sqrt((RIM - RAMP) ** 2 - y * y)


for y0, y1, z1 in ((QY - 0.95, QY - 0.45, QZ - 0.3), (QY - 0.5, QY, QZ - 0.65)):
    xe = quay_end(y0)
    K.clipped('stone', [(-xe, y0), (xe, y0), (xe, y1), (-xe, y1)], WZ - 0.6, z1)
xe = quay_end(QY - 1.25)
K.clipped('stone', [(-xe, QY - 1.25), (xe, QY - 1.25), (xe, QY - 0.9), (-xe, QY - 0.9)], QZ - 0.3, QZ + 0.12)
for x in (-10.8, -7.2, -3.6, 0.0, 3.6, 7.2, -14.0):
    cylinder(f'bollard{x:+.0f}', M['xcWood'], 0.16 * S, 0.75 * S, PL.p(x, QY - 1.6, QZ), segs=10)


def stall(cx, cy, awning, goods):
    """A market stall: its counter, the posts and a sloping striped awning."""
    K.box('wood', cx - 1.5, cy - 0.6, cx + 1.5, cy + 0.2, QZ, QZ + 0.95)
    for k in range(5):
        K.blob(goods, cx - 1.2 + 0.6 * k, cy - 0.2, QZ + 1.1, 0.26, 0.8)
    for sx in (-1, 1):
        for sy, top in ((-1, 2.5), (1, 2.9)):
            bar(f'stallPost{cx:+.0f}{sx}{sy}', M['xcWood'], PL.p(cx + sx * 1.45, cy + sy * 0.9, QZ), PL.p(cx + sx * 1.45, cy + sy * 0.9, QZ + top), 0.1 * S)
    K.prism_x(awning, cx - 1.75, cx + 1.75, [(cy - 1.1, QZ + 2.45), (cy + 1.2, QZ + 2.95), (cy + 1.2, QZ + 3.05), (cy - 1.1, QZ + 2.55)])
    SPOTS.append((cx + 0.4, cy + 0.6, QZ))


stall(-12.0, -12.6, 'awnBlue', 'marigold')
stall(10.5, -13.0, 'awnGreen', 'goods')
for x in (-6.0, 6.5):
    K.lamp(x, -15.5, 4.6 + DZ, 'iron')
SPOTS += [(-9.2, -12.6, QZ), (-6.8, -13.4, QZ), (-4.2, -12.4, QZ), (-2.4, -14.6, QZ), (-0.6, -12.9, QZ), (1.9, -13.6, QZ), (3.9, -12.5, QZ),
          (6.0, -13.2, QZ), (8.2, -12.4, QZ), (-3.6, -16.4, QZ), (2.8, -16.8, QZ), (0.2, -15.4, QZ)]


# ------------------------------------------------------------------ the chinampas: ahuejotes, beds, hut, hyacinth, stakes
def ahuejote(x, y, h, z):
    """An ahuejote: a tall, narrow willow, its crown a slim column."""
    cylinder(f'ahue{x:+.0f}{y:+.0f}', M['trunk'], 0.24 * S, h * 0.5 * S, PL.p(x, y, z), segs=10, r2=0.16 * S)
    for k in range(6):
        t = k / 5.0
        K.blob('ahue', x + rng.uniform(-0.15, 0.15), y + rng.uniform(-0.15, 0.15), z + h * (0.32 + 0.58 * t), 1.25 * (1.0 - 0.5 * t) + 0.15, 1.7)


TREES = [(x, back_bank(x) + 1.1) for x in (-16.0, -10.5, -5.0, 0.5, 13.5, 17.5)]
TREES += [(SX0 - 1.1, 11.5), (SX1 + 1.1, 9.5), (SX1 + 1.1, 14.5)]
for x, y in TREES:
    if PL.r(x, y) < PL.reach - 1.8:
        ahuejote(x, y, rng.uniform(8.0, 9.5), LZ - 0.1)
for k in range(130):
    x, y = rng.uniform(-3.0, 6.0), rng.uniform(back_bank(0.0) + 2.4, 16.5)
    if PL.r(x, y) < PL.reach - 1.0 and math.sin(x * 2 * math.pi / 1.6) <= 0.3:
        K.blob(('marigold', 'lilac', 'marigold', 'whiteF', 'yellowF')[int((x + 3.0) / 2.2) % 5], x, y, LZ + 0.2, 0.32, 0.8)
HX, HY = -10.0, 11.0
K.box('adobe', HX - 2.2, HY - 1.6, HX + 2.2, HY + 1.6, LZ - 0.2, LZ + 2.4)
K.opening('wood', HX - 0.6, HY - 1.6, LZ + 0.05, 0.9, 1.85, 0.0, -1.0, 'rect', 0.06)
K.opening('wood', HX + 1.1, HY - 1.6, LZ + 1.0, 0.7, 0.6, 0.0, -1.0, 'rect', 0.06)
K.prism_x('tin', HX - 2.6, HX + 2.6, [(HY - 2.0, LZ + 2.2), (HY + 2.0, LZ + 2.8), (HY + 2.0, LZ + 2.92), (HY - 2.0, LZ + 2.32)])
SPOTS += [(HX + 3.0, HY - 2.5, LZ), (-5.0, 9.5, LZ), (14.5, 8.0, LZ)]
for k in range(14):
    x = -19.0 + 2.9 * k
    if not SX0 - 1.5 < x < SX1 + 1.5:
        y = back_bank(x) - 0.6
        if PL.r(x, y) < PL.reach - 1.5:
            K.blob('hyacinth', x, y, WZ + 0.05, 0.9, 0.35)
            K.blob('lilac', x + 0.3, y - 0.2, WZ + 0.35, 0.22, 1.0)
for k in range(50):
    x = -20.0 + 0.8 * k
    y = back_bank(x) + 0.15
    if not SX0 - 0.3 < x < SX1 + 0.3 and PL.r(x, y) < RIM - RAMP - 0.2:
        cylinder(f'stake{k}', M['xcWood'], 0.07 * S, 0.9 * S, PL.p(x, y, WZ - 0.3), segs=6)

K.people(SPOTS, PL.people_scale(1.1), seed=1508)
ROLES = {'hull': M['xcHull'], 'deck': M['xcDeck'], 'wood': M['xcWood'], 'stone': M['xcStone'], 'ahue': M['xcAhue'], 'marigold': M['xcMarigold'], 'lilac': M['xcLilac'],
         'whiteF': M['xcWhiteF'], 'yellowF': M['xc_yellow'], 'pink': M['xcPink'], 'hyacinth': M['xcHyacinth'], 'adobe': M['xcAdobe'],
         'tin': M['xcTin'], 'awnBlue': M['xcAwnBlue'], 'awnGreen': M['xcAwnGreen'], 'goods': M['xcGoods'], 'iron': M['xcIron'], 'lampGlass': M['xcLamp']}
ROLES.update({key: M['xc_' + key] for key in COLOURS})
K.build(ROLES)
bpy.context.view_layer.update()
TURN = Matrix.Rotation(math.radians(-15.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = TURN @ ob.matrix_world
render('xochimilco')
