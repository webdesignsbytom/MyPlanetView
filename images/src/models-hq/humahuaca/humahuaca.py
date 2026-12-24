# The Quebrada de Humahuaca in the high-quality look (hq.py, parts.py), laid out in metres and kept low: a
# section of the valley at Purmamarca cut like a museum model, the hills of many colours across its back. Their
# beds of ochre, green-grey, purple-brown, cream and rust-brown stand steeply tilted, so the bands run slantwise
# across the slopes and bend into V's down the gullies the rain has cut between sharp ribs, and fans of their
# debris spread at the gullies' mouths; the cut ends show the beds running down through the hill. In front, the
# adobe village: its flat-roofed houses with their beam ends and blue doors, the white church of Santa Rosa de
# Lima with its bell tower and walled churchyard, the square with its old algarrobo and the market stalls; cardón
# cactus on the slopes and the flat, tola shrubs, llamas by the dry braided bed of the river, a dirt track
# crossing it to the village, and visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P humahuaca.py -- humahuaca-1024.png 1024 humahuaca.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.025, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(2003)


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def hash2(i, j):
    return math.sin(i * 127.1 + j * 311.7) * 43758.5453 % 1.0


def vnoise(x, y):
    """Smooth value noise, 0 to 1, its features about a unit apart."""
    i, j = math.floor(x), math.floor(y)
    fx, fy = smooth(x - i), smooth(y - j)
    a, b, c, d = hash2(i, j), hash2(i + 1, j), hash2(i, j + 1), hash2(i + 1, j + 1)
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy


# ------------------------------------------------------------------ materials
def mix_in(mat, fac, colour):
    """Mixes `colour` (a hex or a socket) into the material's colour by the socket `fac`."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base_ = n['Principled BSDF'].inputs['Base Color']
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(fac, m.inputs['Factor'])
    l.new(base_.links[0].from_socket, m.inputs[6])
    if isinstance(colour, str):
        m.inputs[7].default_value = lin(colour)
    else:
        l.new(colour, m.inputs[7])
    l.new(m.outputs[2], base_)


def ranged(mat, src, lo, hi, amount):
    n, l = mat.node_tree.nodes, mat.node_tree.links
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(src, r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
    r.inputs['To Max'].default_value = amount
    return r.outputs['Result']


def noise(mat, size, stretch=1.0, detail=3.0):
    """Noise over the model, its features about `size` metres across and `stretch` times as tall."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (size * S), 1.0 / (size * S), 1.0 / (size * stretch * S))
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Detail'].default_value = detail
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    return nz.outputs['Fac']


def op(mat, operation, a, b):
    """A math node on two sockets or numbers."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    m = n.new('ShaderNodeMath')
    m.operation = operation
    for k, v in enumerate((a, b)):
        if isinstance(v, float):
            m.inputs[k].default_value = v
        else:
            l.new(v, m.inputs[k])
    return m.outputs['Value']


DIP = math.radians(55.0)                     # the beds' tilt, and the way they dip
DIP_TO = math.radians(-12.0)
BANDS = [('#c8984c', 5.0), ('#8b9a80', 3.2), ('#6b5452', 5.5), ('#e0cfaa', 2.4), ('#9a6446', 4.6), ('#b4a68b', 2.6), ('#d3b064', 3.6),
         ('#7c8c75', 2.8), ('#66504e', 4.0), ('#d9c59c', 2.2), ('#a36c4b', 3.4), ('#a99c86', 2.0)]
PERIOD = sum(band[1] for band in BANDS)


def strata():
    """The hills' rock: beds of many colours tilted steeply, their edges frayed and gently bent, darker in
    the hollows."""
    mat = material('hmBands', '#b08a5c', 0.92, vary='#a88256', vary_scale=40, bump=0.5, bump_scale=120)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    dot = n.new('ShaderNodeVectorMath')
    dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = (math.sin(DIP) * math.cos(DIP_TO), math.sin(DIP) * math.sin(DIP_TO), math.cos(DIP))
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], dot.inputs[0])
    s = op(mat, 'MULTIPLY', dot.outputs['Value'], 1.0 / S)
    s = op(mat, 'ADD', s, op(mat, 'MULTIPLY', op(mat, 'SUBTRACT', noise(mat, 30.0, 1.0, 0.5), 0.5), 4.0))
    s = op(mat, 'ADD', s, op(mat, 'MULTIPLY', op(mat, 'SUBTRACT', noise(mat, 2.5, 1.0, 1.0), 0.5), 0.5))
    f = op(mat, 'FRACT', op(mat, 'DIVIDE', s, PERIOD), 0.0)
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    edge = 0.15 / PERIOD
    stops, p = [], 0.0
    for c, t in BANDS:
        stops += [(p + edge, c), (p + t / PERIOD - edge, c)]
        p += t / PERIOD
    els[0].position, els[0].color = stops[0][0], lin(stops[0][1])
    els[1].position, els[1].color = stops[-1][0], lin(stops[-1][1])
    for pos, c in stops[1:-1]:
        els.new(pos).color = lin(c)
    l.new(f, ramp.inputs['Fac'])
    one = n.new('ShaderNodeValue')
    one.outputs[0].default_value = 1.0
    mix_in(mat, one.outputs[0], ramp.outputs['Color'])
    mix_in(mat, ranged(mat, noise(mat, 10.0, 1.0, 1.0), 0.45, 0.7, 0.18), '#5a4a3c')
    return cavity(mat, 0.04, 0.55)


M['hmBands'] = strata()
M['hmFloor'] = material('hmFloor', '#c9b08a', 0.95, vary='#bda27b', vary_scale=6, bump=0.4, bump_scale=300)
M['hmFan'] = material('hmFan', '#bda27f', 0.95, vary='#b09476', vary_scale=8, bump=0.5, bump_scale=300)
M['hmGravel'] = material('hmGravel', '#b4aea2', 0.95, vary='#a6a094', vary_scale=10, bump=0.4, bump_scale=500)
M['hmChannel'] = material('hmChannel', '#958c7e', 0.9, vary='#8a8174', vary_scale=10, bump=0.3, bump_scale=400)
M['hmTrack'] = material('hmTrack', '#b99d78', 0.95, vary='#ae9270', vary_scale=20, bump=0.3, bump_scale=300)
M['hmAdobe'] = cavity(material('hmAdobe', '#a97f57', 0.95, vary='#9d7450', vary_scale=20, bump=0.4, bump_scale=300), 0.02, 0.5)
M['hmAdobeLight'] = cavity(material('hmAdobeLight', '#bd9468', 0.95, vary='#b0895f', vary_scale=20, bump=0.4, bump_scale=300), 0.02, 0.5)
M['hmPlaster'] = cavity(material('hmPlaster', '#cfae7c', 0.9, vary='#c4a372', vary_scale=20, bump=0.3, bump_scale=300), 0.02, 0.5)
M['hmWhite'] = cavity(material('hmWhite', '#f1ede4', 0.85, vary='#e8e3d8', vary_scale=30, bump=0.3, bump_scale=300), 0.02, 0.5)
M['hmMudRoof'] = cavity(material('hmMudRoof', '#8c6d4f', 0.95, vary='#806347', vary_scale=20, bump=0.5, bump_scale=300), 0.02, 0.5)
M['hmChurchRoof'] = cavity(material('hmChurchRoof', '#7f6449', 0.95, vary='#735a41', vary_scale=30, bump=0.6, bump_scale=500), 0.02, 0.5)
M['hmWood'] = material('hmWood', '#5e4632', 0.8, vary='#523d2c', vary_scale=60)
M['hmBlueDoor'] = material('hmBlueDoor', '#3d6a92', 0.6, vary='#36608a', vary_scale=60)
M['hmDark'] = material('hmDark', '#2b2520', 0.9)
M['hmCardon'] = material('hmCardon', '#6d8a58', 0.75, vary='#62804f', vary_scale=30, bump=0.3, bump_scale=600)
M['hmTola'] = material('hmTola', '#9da35c', 0.9, vary='#8e9752', vary_scale=10, bump=0.5, bump_scale=200)
M['hmAlgarrobo'] = material('hmAlgarrobo', '#56713a', 0.9, vary='#4c6633', vary_scale=10, bump=0.5, bump_scale=200)
M['hmTrunk'] = material('hmTrunk', '#5f4c3d', 0.9)
M['hmCanvas'] = material('hmCanvas', '#efebe2', 0.8)
M['hmStone'] = cavity(material('hmStone', '#9c9184', 0.9, vary='#8e8477', vary_scale=40, bump=0.6, bump_scale=300), 0.02, 0.5)
M['hmGilt'] = material('hmGilt', '#cfa84b', 0.3, metallic=0.8)
CLOTHS = []
for name, c in (('hmClothBlue', '#3b67a8'), ('hmClothYellow', '#e2b93c'), ('hmClothGreen', '#3f8a5f'), ('hmClothOrange', '#d98a3a'),
                ('hmClothTeal', '#2f8f8c')):
    M[name] = material(name, c, 0.85, vary=c, vary_scale=60)
    CLOTHS.append(name)
COATS = []
for name, c, v in (('hmLlamaWhite', '#eee8dc', '#e4ddd0'), ('hmLlamaBrown', '#8b6446', '#7d5a3f'), ('hmLlamaCream', '#d8c4a1', '#ccb894'),
                   ('hmLlamaDark', '#4c3b2f', '#43342a')):
    M[name] = material(name, c, 0.95, vary=v, vary_scale=60, bump=0.4, bump_scale=900)
    COATS.append(name)


# ------------------------------------------------------------------ the ground: the hills of many colours, the floor, the river's bed
def foot(x):
    """Where the hills rise from the valley floor: forward at the sides, farthest forward on the left."""
    return 1.0 + 0.0025 * x * x + 3.0 * (vnoise(x / 10.0, 3.3) - 0.5) - 5.0 * smooth((-x - 18.0) / 20.0)


def crest(x):
    return 34.0 - 0.002 * x * x + 3.0 * (vnoise(x / 16.0, 7.1) - 0.5)


def height(x):
    """The hills' height along their crest, kept low."""
    return 20.0 + 7.0 * vnoise(x / 19.0, 1.3) - 3.0 * smooth((x - 25.0) / 20.0)


def ribs(x, y):
    """Across the slope: 1 on the sharp ribs between the gullies, 0 down a gully's middle; for the big gullies
    and the small ones between them."""
    u = x / 10.0 + 0.8 * vnoise(x / 23.0, y / 17.0) + y / 45.0
    u2 = x / 3.4 + 0.5 * vnoise(x / 9.0, y / 7.0) + 0.37
    return abs(2.0 * (u % 1.0) - 1.0), abs(2.0 * (u2 % 1.0) - 1.0)


def slope_t(x, y):
    """How far up the hills (x, y) lies: 0 at their foot, 1 on the crest."""
    return (y - foot(x)) / (crest(x) - foot(x))


def river(x):
    """The river's bed: its middle and its half-width."""
    return -44.0 + 3.0 * math.sin(x / 17.0) + 2.0 * (vnoise(x / 11.0, 5.0) - 0.5), 7.0 + 1.5 * vnoise(x / 13.0, 2.0)


def braid(x, y):
    """How far (x, y) lies from the nearest of the river's braided channels."""
    mid, half = river(x)
    return min(abs(y - (mid + (i - 1) * 3.6 * half / 7.0 + 2.2 * math.sin(x / (6.0 + 2.0 * i) + 1.7 * i))) for i in range(3))


TRACK = [(48.0, -38.0), (30.0, -42.0), (18.0, -40.0), (12.0, -33.0), (9.0, -24.0)]


def to_track(x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(TRACK, TRACK[1:]):
        dx, dy = bx - ax, by - ay
        t = min(1.0, max(0.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def ground(x, y):
    """The valley floor, the river's bed sunk in it with its channels, the hills rising behind with their ribs
    and gullies, the fans of debris at the gullies' mouths."""
    z = 0.35 * vnoise(x / 12.0, y / 12.0) + 0.25 * vnoise(x / 4.0, y / 4.0)
    mid, half = river(x)
    bed = smooth((half + 1.5 - abs(y - mid)) / 1.5)
    z = z * (1.0 - bed) + (-0.6 + 0.15 * vnoise(x / 5.0, y / 5.0)) * bed
    z -= 0.25 * smooth(1.0 - braid(x, y) / 0.9) * bed
    z -= 0.06 * smooth(1.0 - to_track(x, y) / 2.0)
    t = slope_t(x, y)
    h = height(x)
    c, c2 = ribs(x, y)
    edge = smooth((1.40 - PL.r(x, y) * S) / 0.30)                  # the hills brought down inside the rim, to the turf's top at the edge
    if t > 0.0:
        hill = h * min(t, 1.0) ** 1.5 * (1.0 - 0.12 * smooth((t - 1.0) * 2.0))
        cut = smooth(t / 0.12) * (1.0 - 0.8 * smooth((t - 0.55) / 0.45))
        hill -= (h / 24.0) * cut * (7.0 * (1.0 - c * c) + 1.6 * (1.0 - c2 * c2))
        z += (max(0.0, hill) + 1.6 * (1.0 - c) * smooth(1.0 - t / 0.15)) * edge
    else:
        z += 1.6 * (1.0 - c) * smooth((y - foot(x) + 10.0) / 10.0) * edge
    return z


def pick(z, nz, x, y):
    """The hills' rock, the fans at their foot, the river's gravel and channels, the track, else the floor."""
    mx, my = x / S + PL.ox, y / S + PL.oy
    if slope_t(mx, my) > 0.0 and (z > 0.9 * S or nz < 0.93):
        return 1
    if my > foot(mx) - 9.0 and z > 0.45 * S:
        return 2
    mid, half = river(mx)
    if abs(my - mid) < half + 0.5:
        return 4 if braid(mx, my) < 0.8 else 3
    return 5 if to_track(mx, my) < 1.6 else 0


def side(z, x, y):
    """The cut at the base's edge: the hills' beds where they reach it, else the floor."""
    return 1 if ground(x / S + PL.ox, y / S + PL.oy) > 1.2 else 0


ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S,
            [M['hmFloor'], M['hmBands'], M['hmFan'], M['hmGravel'], M['hmChannel'], M['hmTrack']], pick, rings=300, segs=900, side=side, side_rows=6)
K = Kit(PL)

# ------------------------------------------------------------------ the church of Santa Rosa de Lima and its churchyard
CX, CF, CB = -8.5, -22.0, -7.0               # the nave's middle, its front and its back
K.box('white', CX - 3.5, CF, CX + 3.5, CB, -0.3, 6.0)
K.band('white', [(CX - 3.5, CF), (CX + 3.5, CF), (CX + 3.5, CB), (CX - 3.5, CB)], -0.3, 0.6, 0.25)
K.prism_y('churchRoof', CF - 0.4, CB + 0.4, [(CX - 4.0, 5.9), (CX + 4.0, 5.9), (CX, 8.6)])
K.relief('white', CX, CF, 0.0, -1.0, -0.6, 0.15, [(-3.6, 5.8), (3.6, 5.8), (0.0, 8.9)])
K.relief('wood', CX, CF, 0.0, -1.0, 0.1, 0.3, [(-3.9, 5.7), (3.9, 5.7), (3.9, 5.95), (0.0, 9.0), (-3.9, 5.95)])
K.relief('white', CX, CF, 0.0, -1.0, 0.0, 0.32, [(-3.7, 5.9), (3.7, 5.9), (0.0, 8.85)])
K.portal(CX, CF, 0.0, 1.8, 3.2, 0.0, -1.0, orders=2, shape='round', frame='white', inner='white', door='wood')
K.opening('wood', CX, CF, 6.6, 0.9, 0.9, 0.0, -1.0, 'round', 0.4)
for ya in (CF + 4.0, CF + 9.0, CF + 13.0):
    K.window(CX - 3.5, ya, 3.0, 0.8, 1.3, -1.0, 0.0, 'round', frame='white', glass='dark', sill=True, bars=False, depth=0.3)
    K.window(CX + 3.5, ya, 3.0, 0.8, 1.3, 1.0, 0.0, 'round', frame='white', glass='dark', sill=True, bars=False, depth=0.3)
    K.box('white', CX - 4.3, ya + 1.7, CX - 3.4, ya + 2.6, -0.3, 4.6)
    K.box('white', CX + 3.4, ya + 1.7, CX + 4.3, ya + 2.6, -0.3, 4.6)
K.spire(CX, CF - 0.2, 9.0, 0.15, 0.4, M['hmWhite'], sides=6, finial='cross', finial_mat=M['hmWood'], name='naveCross')
# the bell tower at the front's left corner: its arched belfry, its cornice, its little dome and cross
BX, BY = CX - 5.2, CF + 1.4
BELL = [(BX - 1.7, BY - 1.7), (BX + 1.7, BY - 1.7), (BX + 1.7, BY + 1.7), (BX - 1.7, BY + 1.7)]
K.box('white', BX - 1.7, BY - 1.7, BX + 1.7, BY + 1.7, -0.3, 9.6)
K.band('white', BELL, -0.3, 0.8, 0.25)
K.string_course('white', BELL, 6.0, out=0.2, h=0.3)
K.cornice('white', BELL, 9.6, out=0.4, h=0.6)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
    K.opening('dark', BX + 1.7 * nx, BY + 1.7 * ny, 6.8, 1.3, 2.1, nx, ny, 'round', 0.4)
    K.opening('white', BX + 1.7 * nx, BY + 1.7 * ny, 6.6, 1.8, 2.6, nx, ny, 'round', 0.3)
    K.opening('dark', BX + 1.7 * nx, BY + 1.7 * ny, 3.2, 0.4, 0.9, nx, ny, 'round', 0.3)
K.box('wood', BX - 0.12, BY - 0.12, BX + 0.12, BY + 0.12, 7.0, 8.4)
K.blob('gilt', BX, BY, 7.3, 0.45, 1.2)
K.dome(BX, BY, 9.6, 1.3, 1.3, M['hmWhite'], name='bellDome')
K.spire(BX, BY, 10.8, 0.12, 0.4, M['hmWhite'], sides=6, finial='cross', finial_mat=M['hmWood'], name='bellCross')
# the churchyard's white wall, its arched gate with a cross
YARD = (-17.0, -29.5, -0.5)                  # its west side, its front, its east side
for x0, x1 in ((YARD[0], CX - 1.9), (CX + 1.9, YARD[2])):
    K.box('white', x0, YARD[1] - 0.25, x1, YARD[1] + 0.25, -0.3, 1.6)
for xa in (YARD[0], YARD[2]):
    K.box('white', xa - 0.25, YARD[1], xa + 0.25, CF + 0.5, -0.3, 1.6)
arc = [(1.5 * math.cos(math.pi * j / 12), 2.4 + 1.5 * math.sin(math.pi * j / 12)) for j in range(13)]
K.relief('white', CX, YARD[1], 0.0, -1.0, -0.35, 0.35,
         [(-2.3, -0.3), (-1.5, -0.3)] + arc[::-1] + [(1.5, -0.3), (2.3, -0.3), (2.3, 4.3), (0.0, 5.0), (-2.3, 4.3)])
K.spire(CX, YARD[1], 5.0, 0.12, 0.3, M['hmWhite'], sides=6, finial='cross', finial_mat=M['hmWood'], name='gateCross')

# ------------------------------------------------------------------ the square: the old algarrobo and the market stalls
tube('algarroboTrunk', M['hmTrunk'], [PL.p(12.0, -24.0, -0.2), PL.p(12.4, -24.2, 1.8), PL.p(13.4, -24.6, 3.2), PL.p(14.6, -24.4, 4.0)], 0.38 * S)
tube('algarroboBough', M['hmTrunk'], [PL.p(12.4, -24.2, 1.8), PL.p(11.0, -23.4, 3.3), PL.p(10.0, -22.8, 4.0)], 0.25 * S)
for j in range(9):
    a = 2 * math.pi * j / 9
    K.blob('algarrobo', 12.4 + 3.2 * math.cos(a), -24.0 + 2.7 * math.sin(a), 4.4 + 0.3 * math.sin(3 * a), 2.0, 0.5)
K.blob('algarrobo', 12.4, -24.0, 5.0, 2.6, 0.5)
for k, x in enumerate((4.0, 8.0, 17.0, 21.0)):
    y = -30.0
    for dx, dy in ((-1.4, -0.9), (1.4, -0.9), (-1.4, 0.9), (1.4, 0.9)):
        K.box('wood', x + dx - 0.05, y + dy - 0.05, x + dx + 0.05, y + dy + 0.05, 0.0, 2.3)
    K.box('canvas', x - 1.7, y - 1.2, x + 1.7, y + 1.2, 2.3, 2.42)
    K.box('wood', x - 1.3, y - 0.6, x + 1.3, y + 0.5, 0.7, 0.85)
    for j in range(3):
        K.box(CLOTHS[(k + j) % len(CLOTHS)], x - 1.25 + 0.86 * j, y - 0.62, x - 0.45 + 0.86 * j, y + 0.52, 0.85, 0.95)
    K.box(CLOTHS[(k + 3) % len(CLOTHS)], x - 1.3, y - 0.64, x + 1.3, y - 0.6, 0.15, 0.85)


# ------------------------------------------------------------------ the adobe houses
def village_free(x0, y0, x1, y1, placed):
    """Whether a plot stays off the churchyard, the square and the houses already placed."""
    if x1 > YARD[0] - 1.5 and x0 < YARD[2] + 1.5 and y1 > YARD[1] - 2.0 and y0 < CB + 1.5:
        return False
    if x1 > 1.0 and x0 < 25.0 and y0 < -18.0 and y1 > -33.0:
        return False
    return all(x1 + 1.5 < a0 or x0 - 1.5 > a1 or y1 + 1.5 < b0 or y0 - 1.5 > b1 for a0, b0, a1, b1 in placed)


def clear_of_village(x0, y0, x1, y1, placed):
    """Whether a house's plot stays off the village's other plots, the track, the river and the hills."""
    if not village_free(x0, y0, x1, y1, placed):
        return False
    if any(to_track(px, py) < 2.2 for px, py in ((x0, y0), (x1, y0), (x0, y1), (x1, y1), ((x0 + x1) / 2, (y0 + y1) / 2))):
        return False
    if y0 < river((x0 + x1) / 2)[0] + river((x0 + x1) / 2)[1] + 3.0 or y1 > min(foot(x0), foot(x1)) - 2.5:
        return False
    return max(PL.r(x0, y0), PL.r(x1, y0), PL.r(x0, y1), PL.r(x1, y1)) < PL.reach - 2.5


HOUSES = []
tries = 0
while len(HOUSES) < 24 and tries < 3000:
    tries += 1
    w, d = rng.uniform(6.0, 10.0), rng.uniform(4.5, 6.5)
    x0, y0 = rng.uniform(-40.0, 40.0), rng.uniform(-38.0, -6.0)
    if clear_of_village(x0, y0, x0 + w, y0 + d, HOUSES):
        HOUSES.append((x0, y0, x0 + w, y0 + d))
for k, (x0, y0, x1, y1) in enumerate(HOUSES):
    h = rng.uniform(3.0, 3.9)
    wall = rng.choice(('adobe', 'adobe', 'adobeLight', 'plaster', 'white'))
    K.box(wall, x0, y0, x1, y1, -0.3, h)
    K.band(wall, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], h - 0.1, h + 0.35, 0.08)
    K.box('mudRoof', x0 + 0.08, y0 + 0.08, x1 - 0.08, y1 - 0.08, h - 0.2, h + 0.12)
    for j in range(int((x1 - x0) / 0.9)):
        bx = x0 + 0.45 + 0.9 * j
        K.box('wood', bx - 0.08, y0 - 0.45, bx + 0.08, y0 + 0.4, h - 0.5, h - 0.34)
    door = 'blueDoor' if rng.random() < 0.4 else 'wood'
    dx = x0 + (x1 - x0) * rng.uniform(0.3, 0.7)
    K.opening(door, dx, y0, 0.0, 1.0, 2.1, 0.0, -1.0, 'rect', 0.3)
    K.relief('wood', dx, y0, 0.0, -1.0, -0.1, 0.22, [(-0.7, 2.1), (0.7, 2.1), (0.7, 2.3), (-0.7, 2.3)])
    for wx in (x0 + 1.2, x1 - 1.2):
        if abs(wx - dx) > 1.4:
            K.window(wx, y0, 1.2, 0.7, 0.9, 0.0, -1.0, frame='wood', glass='dark', sill=True, bars=False, depth=0.25)
    if rng.random() < 0.4:                                                                 # a yard walled in adobe
        K.box(wall, x1, y1 - 0.25, x1 + 4.0, y1, -0.3, 1.9)
        K.box(wall, x1 + 3.75, y0 + 1.0, x1 + 4.0, y1, -0.3, 1.9)

# ------------------------------------------------------------------ cardón cactus, tola shrubs, a stone corral
CARDONS = []
tries = 0
while len(CARDONS) < 26 and tries < 4000:
    tries += 1
    x, y = rng.uniform(-50.0, 50.0), rng.uniform(-56.0, 26.0)
    t = slope_t(x, y)
    on_slope = 0.0 < t < 0.45 and ribs(x, y)[0] > 0.55
    on_floor = t < -0.2 and clear_of_village(x - 2.0, y - 2.0, x + 2.0, y + 2.0, HOUSES) and abs(y - river(x)[0]) > river(x)[1] + 2.0
    if (on_slope or on_floor) and PL.r(x, y) < PL.reach - 3.0 and all(math.hypot(x - a, y - b) > 6.0 for a, b in CARDONS):
        CARDONS.append((x, y))
for k, (x, y) in enumerate(CARDONS):
    z = ground(x, y)
    h = rng.uniform(3.5, 6.5)
    tube(f'cardon{k}', M['hmCardon'], [PL.p(x, y, z - 0.3), PL.p(x, y, z + h)], 0.26 * S)
    K.blob('cardon', x, y, z + h, 0.26, 1.2)
    for j in range(rng.choice((1, 2, 2, 3, 4))):
        a = rng.uniform(0.0, 2 * math.pi) + j * 2.1
        h1 = h * rng.uniform(0.35, 0.6)
        reach_ = rng.uniform(0.6, 0.9)
        top = h1 + rng.uniform(1.3, h - h1 + 0.4)
        ca, sa = math.cos(a), math.sin(a)
        tube(f'cardon{k}Arm{j}', M['hmCardon'], [PL.p(x, y, z + h1), PL.p(x + 0.55 * reach_ * ca, y + 0.55 * reach_ * sa, z + h1 + 0.1),
                                                  PL.p(x + reach_ * ca, y + reach_ * sa, z + h1 + 0.5), PL.p(x + reach_ * ca, y + reach_ * sa, z + top)],
             0.2 * S)
        K.blob('cardon', x + reach_ * ca, y + reach_ * sa, z + top, 0.2, 1.2)
for i in range(46):
    for j in range(40):
        x, y = -55.0 + 2.4 * i + rng.uniform(-0.9, 0.9), -58.0 + 2.3 * j + rng.uniform(-0.9, 0.9)
        t = slope_t(x, y)
        if PL.r(x, y) > PL.reach - 1.5 or rng.random() < (0.55 if t < 0.0 else 0.85) or t > 0.5:
            continue
        mid, half = river(x)
        if abs(y - mid) < half - 1.0 or to_track(x, y) < 2.0 or not village_free(x - 0.8, y - 0.8, x + 0.8, y + 0.8, HOUSES):
            continue
        K.blob('tola', x, y, ground(x, y) + 0.15, rng.uniform(0.35, 0.7), 0.7)
CORRAL = (-30.0, -36.0, 4.5)
for j in range(36):
    a = 2 * math.pi * j / 36
    if abs(a - 4.2) > 0.25:
        x, y = CORRAL[0] + CORRAL[2] * math.cos(a), CORRAL[1] + CORRAL[2] * math.sin(a)
        K.blob('stone', x, y, ground(x, y) + 0.35, 0.55, 0.9)
        K.blob('stone', x + 0.3 * math.sin(a), y - 0.3 * math.cos(a), ground(x, y) + 0.85, 0.42, 0.9)


# ------------------------------------------------------------------ llamas
def llama(name, x, y, a, coat, grazing=False):
    """A llama: its woolly body, long neck and small head with tall ears, its thin legs and short tail;
    drawn 1.7 times life size so it reads."""
    g = 1.7
    c, s_ = math.cos(a), math.sin(a)
    z = ground(x, y)

    def at(u, v, w):
        return PL.p(x + g * (c * u - s_ * v), y + g * (s_ * u + c * v), z + g * w)
    hx, hz = (0.95, 0.55) if grazing else (0.78, 1.92)
    blob_cloud(name, M[coat], [(at(u, 0.0, 1.02), 0.4 * g * S, 0.9) for u in (-0.42, 0.0, 0.4)] + [(at(-0.72, 0.0, 1.05), 0.14 * g * S, 1.0)]
               + [(at(hx, 0.0, hz), 0.15 * g * S, 1.0), (at(hx + 0.17, 0.0, hz - 0.05), 0.1 * g * S, 0.9)], subdivisions=2)
    tube(f'{name}Neck', M[coat], [at(0.45, 0.0, 1.15), at(0.62, 0.0, 1.5 if not grazing else 0.95), at(hx - 0.05, 0.0, hz - 0.05)], 0.13 * g * S)
    for v in (-0.06, 0.06):
        tube(f'{name}Ear{v}', M[coat], [at(hx - 0.04, v, hz + 0.1), at(hx - 0.07, v * 1.4, hz + 0.3)], 0.03 * g * S)
    for u, v in ((-0.4, -0.14), (-0.4, 0.14), (0.38, -0.14), (0.38, 0.14)):
        tube(f'{name}Leg{u}{v}', M[coat], [at(u, v, 0.8), at(u, v, 0.4), at(u + 0.02, v, 0.0)], 0.06 * g * S)


LLAMAS = [(-29.0, -36.5, 0.6, 0, False), (-31.0, -34.5, 2.4, 1, True), (-21.0, -36.0, 4.0, 2, False), (-17.5, -34.0, 0.3, 1, True),
          (-13.0, -36.5, 2.8, 0, False), (-9.5, -34.5, 3.4, 3, True), (-5.0, -36.0, 0.9, 2, False), (25.0, -34.5, 1.2, 0, True)]
for k, (x, y, a, coat, grazing) in enumerate(LLAMAS):
    llama(f'llama{k}', x, y, a, COATS[coat], grazing)

# ------------------------------------------------------------------ visitors in the square, the churchyard and on the track
SPOTS = [(5.0, -27.5), (9.5, -28.0), (18.5, -27.5), (15.0, -21.0), (6.5, -21.5), (CX - 1.5, YARD[1] - 2.0), (CX + 2.0, YARD[1] + 2.5),
         (CX - 4.5, -26.0), (20.0, -40.5), (-10.0, -37.5)]
K.people([(x, y, ground(x, y)) for x, y in SPOTS], PL.people_scale(1.2), seed=2003)

K.build({'white': M['hmWhite'], 'churchRoof': M['hmChurchRoof'], 'wood': M['hmWood'], 'dark': M['hmDark'], 'gilt': M['hmGilt'],
         'algarrobo': M['hmAlgarrobo'], 'canvas': M['hmCanvas'], 'adobe': M['hmAdobe'], 'adobeLight': M['hmAdobeLight'], 'plaster': M['hmPlaster'],
         'mudRoof': M['hmMudRoof'], 'blueDoor': M['hmBlueDoor'], 'cardon': M['hmCardon'], 'tola': M['hmTola'], 'stone': M['hmStone'],
         **{name: M[name] for name in CLOTHS}})

R_TURN = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('humahuaca')
