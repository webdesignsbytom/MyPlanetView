# The Ring of Brodgar in the high-quality look (hq.py, parts.py), laid out in metres: the great Neolithic
# stone circle on Orkney, on the neck of land between the lochs of Stenness and Harray. Its thin tall slabs
# of grey flagstone, laminated and lichened, stand round the circle of heather, some with pointed or
# slanting tops, some broken to stumps, gaps where stones are lost, two lying fallen, one split by
# lightning. Inside, low tufts and clumps of heather in purple-browns and dark olives, grassy patches and
# two faint worn paths crossing it; the visitors' path round the ring; the broad rock-cut ditch round it
# all with rushes and standing water in its bottom, crossed by its two causeways; the shore of the Loch of
# Harray with its reeds along the back, a couple of sheep, visitors.
# So the stones lead at map size, the ring is drawn 38 m across, not 104, with 36 places, not 60, the
# ditch to match, and the stones 2.5 times as tall and 1.6 times as wide as they are.
# Run: blender -b --factory-startup -P ring-of-brodgar.py -- ring-of-brodgar-1024.png 1024 ring-of-brodgar.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
rng = random.Random(2500)
BK = math.radians(77.9)                           # the way to the back of the tile, away from the camera
CB, SB = math.cos(BK), math.sin(BK)
PL = Plan(0.0500, origin=(2.5 * CB, 2.5 * SB))    # the ring set a little forward, the loch behind it
S = PL.S
EX, EW = 2.5, 1.6                                 # the stones drawn taller and wider than they are


def flagstone(name, colours):
    """Orkney flagstone: soft strata of greys with pale lichen, its laminations pressed in as fine ridges."""
    mat = layered(name, colours, scale=2 * math.pi / (20.0 * 0.6 * S), distortion=6.0, rough=0.85, bump=0.0)
    return banded(mat, 'Z', 2 * math.pi / (20.0 * 0.07 * S), strength=0.16)


def mottled(name, colours, patch, rough=0.95, bump=0.6):
    """Ground in soft patches of several colours, patch metres across."""
    mat = material(name, colours[0], rough, bump=bump, bump_scale=700)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    coord = n.new('ShaderNodeTexCoord')
    noise = n.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 1.0 / (patch * S)
    noise.inputs['Detail'].default_value = 6.0
    noise.inputs['Roughness'].default_value = 0.62
    l.new(coord.outputs['Object'], noise.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.36, lin(colours[0])
    els[1].position, els[1].color = 0.64, lin(colours[-1])
    for i, c in enumerate(colours[1:-1], 1):
        e = els.new(0.36 + 0.28 * i / (len(colours) - 1))
        e.color = lin(c)
    l.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return mat


M['rgHeather'] = mottled('rgHeather', ['#5b5d3f', '#695a46', '#5c4f50', '#6e6048', '#566040', '#54503b'], 2.0)
M['rgGrass'] = material('rgGrass', '#7f8f52', 0.95, vary='#73834a', vary_scale=14, bump=0.4, bump_scale=260)
M['rgMeadow'] = material('rgMeadow', '#7a8a4c', 0.95, vary='#86945a', vary_scale=40, bump=0.4, bump_scale=300)
M['rgPath'] = material('rgPath', '#a2a676', 0.95, vary='#958f6a', vary_scale=40, bump=0.3, bump_scale=300)
M['rgWorn'] = material('rgWorn', '#76694f', 0.95, vary='#6f6a4b', vary_scale=40, bump=0.4, bump_scale=300)
M['rgDitch'] = material('rgDitch', '#56653a', 0.95, vary='#4c5934', vary_scale=30, bump=0.5, bump_scale=300)
M['rgShingle'] = material('rgShingle', '#a69e8c', 0.9, vary='#968e7c', vary_scale=60, bump=0.4, bump_scale=400)
M['rgWater'] = material('rgWater', '#3d6c80', 0.06, vary='#487a8c', vary_scale=3, bump=0.05, bump_scale=40, coat=0.8)
M['rgPool'] = material('rgPool', '#4b6a68', 0.08, vary='#56756f', vary_scale=4, coat=0.7)
M['rgStoneA'] = flagstone('rgStoneA', ['#77746d', '#827e75', '#8a867b', '#9a978a', '#7a776f'])
M['rgStoneB'] = flagstone('rgStoneB', ['#7b776d', '#716e66', '#878278', '#938f82', '#76736b'])
M['rgStoneC'] = flagstone('rgStoneC', ['#86827a', '#7c7870', '#928e83', '#77736c', '#8a867c'])
M['rgRock'] = material('rgRock', '#7c786f', 0.9, vary='#8a867c', vary_scale=40, bump=0.4, bump_scale=120)
M['rgPurple'] = material('rgPurple', '#5f4851', 0.95, vary='#6b5058', vary_scale=60, bump=0.7, bump_scale=700)
M['rgOlive'] = material('rgOlive', '#4c5233', 0.95, vary='#575d3a', vary_scale=60, bump=0.7, bump_scale=700)
M['rgBrown'] = material('rgBrown', '#66553f', 0.95, vary='#715f47', vary_scale=60, bump=0.7, bump_scale=700)
M['rgRushes'] = material('rgRushes', '#56632f', 0.9, vary='#4d5a2c', vary_scale=20)
M['rgReed'] = material('rgReed', '#9c9a5c', 0.9, vary='#8a8a50', vary_scale=20)
M['rgWool'] = material('rgWool', '#e8e2d2', 0.95)
M['rgDark'] = material('rgDark', '#26241f', 0.9)


# ------------------------------------------------------------------ the ground: the heath, the henge's ditch and causeways, the loch behind
def plan_of(x, y):
    return x / S + PL.ox, y / S + PL.oy


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


RR = 19.0                                         # the stones' circle
DR, DW = 23.4, 2.2                                # the ditch's middle and half-width
PR0, PR1 = RR + 0.9, RR + 2.0                     # the visitors' path round the ring
CAUSE = (math.radians(135.0), math.radians(315.0))


def ang(X, Y):
    return math.atan2(Y, X) % (2 * math.pi)


def adiff(a, b):
    return abs((a - b + math.pi) % (2 * math.pi) - math.pi)


def causeway(X, Y):
    """1 on a causeway across the ditch, 0 away from it."""
    r, a = math.hypot(X, Y), ang(X, Y)
    d = min(adiff(a, c) for c in CAUSE) * r
    return smooth((2.6 - d) / 1.2)


def uv(X, Y):
    return X * CB + Y * SB, -X * SB + Y * CB


def loch(X, Y):
    """How far past the loch's shore a point lies (positive in the water)."""
    u, v = uv(X, Y)
    return u - 27.6 - 0.9 * math.sin(v / 4.6 + 0.7) - 0.5 * math.sin(v / 2.1)


def H(X, Y):
    r = math.hypot(X, Y)
    h = 0.6 + 0.15 * math.sin(X / 9.0 + 0.3) * math.cos(Y / 11.0) + 0.4 * smooth((RR - r) / RR)
    a = ang(X, Y)
    f = smooth((DW - abs(r - DR)) / 1.6) * (1.0 - causeway(X, Y))
    bottom = -0.6 + 0.25 * math.sin(3 * a + 0.7) + 0.12 * math.sin(7 * a)
    h = h * (1.0 - f) + bottom * f
    w = loch(X, Y)
    if w > -1.5:
        h = h - (h + 0.9) * smooth((w + 1.5) / 2.0)
    return h


def worn(X, Y):
    """The two faint paths worn across the circle, and the path round it and out by the south-east causeway."""
    r, a = math.hypot(X, Y), ang(X, Y)
    if r < PR0:
        for c in (CAUSE[0], math.radians(32.0)):
            if abs(-X * math.sin(c) + Y * math.cos(c)) < 0.32 + 0.08 * math.sin(X + Y):
                return 1
        return 0
    if r < PR1:
        return 2
    return 2 if adiff(a, CAUSE[1]) * r < 0.8 else 0


def grassy(X, Y):
    """A few small grassy patches among the heather."""
    g = math.sin(X / 1.9 + 1.1) * math.sin(Y / 1.6 - 0.4) + 0.6 * math.sin((X - Y) / 2.7 + 0.5) + 0.3 * math.sin(X / 5.3 - Y / 4.1)
    return g > 1.25 and math.hypot(X, Y) > 3.0


def pick(z, nz, x, y):
    X, Y = plan_of(x, y)
    if loch(X, Y) > -1.0:
        return 4
    r = math.hypot(X, Y)
    if abs(r - DR) < DW - 0.5 and causeway(X, Y) < 0.5:
        return 3
    k = worn(X, Y)
    if k == 1:
        return 6
    if k == 2:
        return 2
    if r < PR0:
        return 5 if grassy(X, Y) else 0
    return 1


land = ground_tile(lambda x, y: H(*plan_of(x, y)) * S,
                   [M['rgHeather'], M['rgGrass'], M['rgPath'], M['rgDitch'], M['rgShingle'], M['rgMeadow'], M['rgWorn']], pick, rings=300, segs=900)
BEFORE = set(bpy.data.objects)
K = Kit(PL)
SHORE = []
for k in range(81):                               # the Loch of Harray along the back
    v = -40.0 + 1.0 * k
    u = 27.6 + 0.9 * math.sin(v / 4.6 + 0.7) + 0.5 * math.sin(v / 2.1) - 0.2
    SHORE.append((u * CB - v * SB, u * SB + v * CB))
far = [(u * CB - v * SB, u * SB + v * CB) for u, v in ((60.0, 40.0), (60.0, -40.0))]
K.clipped('water', SHORE + far, -1.0, -0.3)
for a0, a1 in ((CAUSE[0], CAUSE[1]), (CAUSE[1], CAUSE[0] + 2 * math.pi)):    # the standing water in the ditch, the causeways dry
    inner = [((DR - 1.2) * math.cos(a0 + (a1 - a0) * k / 60), (DR - 1.2) * math.sin(a0 + (a1 - a0) * k / 60)) for k in range(61)]
    outer = [((DR + 1.2) * math.cos(a0 + (a1 - a0) * k / 60), (DR + 1.2) * math.sin(a0 + (a1 - a0) * k / 60)) for k in range(61)]
    K.clipped('pool', inner + outer[::-1], -1.0, -0.5)
for k in range(220):                              # rushes in the ditch
    a = rng.uniform(0.0, 2 * math.pi)
    r = DR + rng.uniform(-1.8, 1.8)
    x, y = r * math.cos(a), r * math.sin(a)
    if causeway(x, y) < 0.2 and PL.r(x, y) < PL.reach - 0.8:
        K.blob('rush', x, y, H(x, y) - 0.05, rng.uniform(0.25, 0.42), 1.8)
for k in range(700):                              # reeds and stones along the loch's shore
    v = rng.uniform(-40.0, 40.0)
    u = 27.6 + 0.9 * math.sin(v / 4.6 + 0.7) + 0.5 * math.sin(v / 2.1) + rng.uniform(-0.9, 1.6)
    x, y = u * CB - v * SB, u * SB + v * CB
    if PL.r(x, y) < PL.reach - 0.7:
        if rng.random() < 0.2:
            K.blob('rock', x, y, H(x, y) + 0.05, rng.uniform(0.25, 0.5), 0.55)
        else:
            K.blob('reed', x, y, max(H(x, y), -0.5), rng.uniform(0.22, 0.38), 2.6)

# the heather: clumps of tufts in purple-brown, olive and brown, scattered tufts between, off the worn paths
TUFT = ('purple', 'olive', 'brown')
for k in range(80):
    a, r = rng.uniform(0.0, 2 * math.pi), (RR - 1.2) * math.sqrt(rng.uniform(0.0, 1.0))
    cx, cy = r * math.cos(a), r * math.sin(a)
    role = rng.choice(TUFT)
    for j in range(rng.randint(5, 11)):
        x, y = cx + rng.gauss(0.0, 1.1), cy + rng.gauss(0.0, 1.1)
        if math.hypot(x, y) < RR - 0.8 and worn(x, y) == 0 and not grassy(x, y):
            K.blob(role, x, y, H(x, y) - 0.08, rng.uniform(0.35, 0.7), 0.5)
for k in range(260):
    a, r = rng.uniform(0.0, 2 * math.pi), (RR - 0.9) * math.sqrt(rng.uniform(0.0, 1.0))
    x, y = r * math.cos(a), r * math.sin(a)
    if worn(x, y) == 0 and not grassy(x, y):
        K.blob(rng.choice(TUFT), x, y, H(x, y) - 0.06, rng.uniform(0.25, 0.5), 0.5)


# ------------------------------------------------------------------ the stones
def slab(role, x, y, nx, ny, t, profile):
    """A thin standing slab facing (nx, ny), its outline (u along it, z) and thickness t."""
    K.relief(role, x, y, nx, ny, -t / 2, t / 2, profile)


def stone_outline(shape, w, h, z, zg, flip):
    """A stone's outline from its foot sunk at z to its top h above the ground at zg."""
    hw = w / 2
    if shape == 'peak':
        pts = [(-hw, z), (hw, z), (0.9 * hw, zg + 0.72 * h), (0.15 * hw, zg + h), (-0.85 * hw, zg + 0.84 * h)]
    elif shape == 'slant':
        pts = [(-hw, z), (hw, z), (hw, zg + 0.6 * h), (0.6 * hw, zg + 0.68 * h), (-hw, zg + h)]
    elif shape == 'blade':
        pts = [(-hw, z), (hw, z), (0.62 * hw, zg + 0.98 * h), (-0.35 * hw, zg + h), (-0.8 * hw, zg + 0.8 * h)]
    elif shape == 'stump':
        pts = [(-hw, z), (hw, z), (hw, zg + h), (0.2 * hw, zg + 0.7 * h), (-0.4 * hw, zg + 0.9 * h), (-hw, zg + 0.8 * h)]
    else:
        pts = [(-hw, z), (hw, z), (0.95 * hw, zg + 0.96 * h), (0.3 * hw, zg + h), (-0.94 * hw, zg + 0.93 * h)]
    if flip:
        pts = [(-u, zz) for u, zz in pts][::-1]
    return pts


NS = 36                                           # the stones' places (the ring had 60)
KINDS = ['stand'] * 25 + ['stump'] * 6 + ['gone'] * 4
rng.shuffle(KINDS)
KINDS.insert(22, 'split')                         # the stone split by lightning in 1980
ROLES = ('stoneA', 'stoneB', 'stoneC')
GONE = []
for k, kind in enumerate(KINDS):
    th = 2 * math.pi * k / NS + rng.uniform(-0.01, 0.01)
    x, y = RR * math.cos(th), RR * math.sin(th)
    tw = th + rng.uniform(-0.12, 0.12)
    nx, ny = math.cos(tw), math.sin(tw)
    zg = H(x, y)
    w = rng.uniform(0.9, 1.8) * EW
    t = rng.uniform(0.24, 0.42) * EW
    role = rng.choice(ROLES)
    if kind == 'stand':
        h = rng.uniform(2.1, 4.7) * EX
        slab(role, x, y, nx, ny, t, stone_outline(rng.choice(('peak', 'slant', 'blade', 'flat', 'peak')), w, h, zg - 0.6, zg, rng.random() < 0.5))
    elif kind == 'stump':
        h = rng.uniform(0.35, 1.1) * EX
        slab(role, x, y, nx, ny, t, stone_outline('stump', w, h, zg - 0.6, zg, rng.random() < 0.5))
    elif kind == 'split':
        h = 3.6 * EX
        for sd, hh in ((-1, h), (1, 0.8 * h)):
            cx, cy = x - ny * sd * 0.42 * EW, y + nx * sd * 0.42 * EW
            slab(role, cx, cy, nx, ny, t, stone_outline('slant', 0.68 * EW, hh, zg - 0.6, zg, sd > 0))
    else:
        GONE.append(th)
for th, ln in zip(GONE[:2], (3.4, 2.9)):          # two fallen stones lying inward from their places
    L = ln * EX
    x, y = (RR - L / 2 - 0.3) * math.cos(th + 0.05), (RR - L / 2 - 0.3) * math.sin(th + 0.05)
    zg = H(x, y)
    K.turned_box('stoneB', x, y, L, 1.3 * EW, zg - 0.25, zg + 0.38 * EW, th + 0.12)


# ------------------------------------------------------------------ sheep beyond the ditch, visitors
def sheep(x, y, a):
    z = H(x, y)
    c, s_ = math.cos(a), math.sin(a)
    for u in (-0.28, 0.22):
        K.blob('wool', x + u * c, y + u * s_, z + 0.72, 0.44, 0.8)
    K.blob('dark', x + 0.72 * c, y + 0.72 * s_, z + 0.82, 0.2, 1.1)
    for u in (-0.4, 0.35):
        for v in (-0.18, 0.18):
            px, py = x + u * c - v * s_, y + u * s_ + v * c
            K.box('dark', px - 0.05, py - 0.05, px + 0.05, py + 0.05, z - 0.1, z + 0.45)


for a, r, h in ((175.0, 27.2, 0.4), (180.0, 27.8, 2.0), (350.0, 27.4, 1.2)):
    x, y = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
    if PL.r(x, y) < PL.reach - 1.3 and loch(x, y) < -2.0:
        sheep(x, y, h)

spots = []
for a, r in ((236.0, 20.45), (242.0, 20.45), (270.0, 20.45), (291.0, 20.45), (296.0, 20.45), (330.0, 20.45), (40.0, 20.45), (315.0, 23.4), (100.0, 20.45)):
    x, y = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
    spots.append((x, y, H(x, y)))
K.people(spots, PL.people_scale(1.0), seed=2500)

K.build({'stoneA': M['rgStoneA'], 'stoneB': M['rgStoneB'], 'stoneC': M['rgStoneC'], 'rock': M['rgRock'], 'reed': M['rgReed'], 'rush': M['rgRushes'],
         'water': M['rgWater'], 'pool': M['rgPool'], 'wool': M['rgWool'], 'dark': M['rgDark'], 'purple': M['rgPurple'], 'olive': M['rgOlive'],
         'brown': M['rgBrown']})
R = Matrix.Rotation(math.radians(-20.0), 4, 'Z')   # turned a little, like the set
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('ring-of-brodgar')
