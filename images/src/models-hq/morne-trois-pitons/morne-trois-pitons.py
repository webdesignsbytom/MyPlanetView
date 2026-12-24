# Morne Trois Pitons National Park in the high-quality look (hq.py, parts.py), laid out in metres and kept low: the
# Boiling Lake and the Valley of Desolation, Dominica, as a museum model. At the back the lake fills its crater, grey-
# blue and milky, swelling and frothing white where it boils, pale rings of foam spreading from it, and a column of
# white steam rising from it, thinning and drifting away. The crater's walls stand in rough layered ledges, cut by
# gullies, slumped in places onto the shore, wisps of steam clinging to them; they are high behind and fall to a low
# saddle in front, so the lake shows. Below it the Valley of Desolation: bare volcanic ground of low mounds and small
# gullies, ochre, cream, grey and sulphur yellow following its relief, fumaroles steaming from yellow-crusted cones, and
# hot streams of milky grey-white and pale turquoise water braiding and pooling down it over orange-brown and cream
# crusts, stepping down in little cascades. Lush rainforest closes round the edges, with tree ferns along its margins,
# and a party of hikers follows its guide along the trail across the valley and up to the crater's rim.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P morne-trois-pitons.py -- morne-trois-pitons-1024.png 1024 morne-trois-pitons.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.03, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1529)
CRATER = (-3.0, 13.0)                        # the crater's middle
LAKE_R, RIM_R = 13.5, 19.5                   # the lake's shore and the crater's rim, metres from its middle
LZ = 1.6                                     # the lake's surface
BOIL = (-1.8, 11.5)                          # where the lake boils
RING = 1.7                                   # the spacing of the rings spreading from it
Q = 0.28                                     # the height of the hot streams' steps
BANK = 1.6                                   # how wide the streams' banks are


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


def ang(a, b):
    """The angle between two directions, 0 to pi."""
    return abs((a - b + math.pi) % (2 * math.pi) - math.pi)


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


def attribute(mat, name):
    at = mat.node_tree.nodes.new('ShaderNodeAttribute')
    at.attribute_name = name
    return at.outputs['Fac']


def maths(mat, op, a, b):
    """A Math node doing `op` with the socket a and the number b."""
    m = mat.node_tree.nodes.new('ShaderNodeMath')
    m.operation = op
    mat.node_tree.links.new(a, m.inputs[0])
    m.inputs[1].default_value = b
    return m.outputs['Value']


def times(mat, a, b):
    m = mat.node_tree.nodes.new('ShaderNodeMath')
    m.operation = 'MULTIPLY'
    mat.node_tree.links.new(a, m.inputs[0])
    mat.node_tree.links.new(b, m.inputs[1])
    return m.outputs['Value']


def strata(mat):
    """The crater walls' layered rock: wavering beds of grey, buff and brown by height."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], sep.inputs[0])
    beds = n.new('ShaderNodeMath')
    beds.operation = 'MULTIPLY_ADD'
    l.new(sep.outputs['Z'], beds.inputs[0])
    beds.inputs[1].default_value, beds.inputs[2].default_value = 1.0 / (1.3 * S), -G / (1.3 * S)
    wave = n.new('ShaderNodeMath')
    wave.operation = 'ADD'
    l.new(beds.outputs['Value'], wave.inputs[0])
    l.new(noise(mat, 7.0, 0.4, 2.0), wave.inputs[1])
    fract = n.new('ShaderNodeMath')
    fract.operation = 'FRACT'
    l.new(wave.outputs['Value'], fract.inputs[0])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].color, els[1].color = lin('#7b7167'), lin('#7b7167')
    for pos, colour in ((0.2, '#9b8e79'), (0.4, '#655f58'), (0.58, '#a6957a'), (0.78, '#5c5651')):
        els.new(pos).color = lin(colour)
    l.new(fract.outputs['Value'], ramp.inputs['Fac'])
    return ramp.outputs['Color']


def ground_mat():
    """The ground, painted by its attributes and blending at their edges: the valley's ochre, cream on its mounds
    ('mound'), grey in its small gullies ('hollow'), sulphur on the vents' cones ('cone'), the streams' cream and
    orange-brown crusts, cracked ('cream', 'rust'), and their milky water ('water'); the crater's layered rock walls
    with moss on their ledges ('wall'); the mossy slopes ('moss'), the forest floor ('forest') and the trail
    ('trail')."""
    mat = material('mtGround', '#b99a68', 0.95, vary='#ae9060', vary_scale=8, bump=0.35, bump_scale=250)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    for colour, size, lo, amount in (('#9a8f80', 9.0, 0.55, 0.35), ('#8f6443', 13.0, 0.6, 0.3)):
        mix_in(mat, ranged(mat, noise(mat, size, 1.0, 2.0), lo, lo + 0.15, amount), colour)
    mix_in(mat, times(mat, ranged(mat, attribute(mat, 'mound'), 0.1, 0.8, 0.8), ranged(mat, noise(mat, 3.0, 1.0, 3.0), 0.3, 0.6, 1.0)), '#d6c296')
    mix_in(mat, ranged(mat, attribute(mat, 'hollow'), 0.1, 0.9, 0.85), '#7f7a74')
    cone = attribute(mat, 'cone')
    mix_in(mat, ranged(mat, cone, 0.1, 0.6, 0.92), '#d5be47')
    mix_in(mat, times(mat, ranged(mat, cone, 0.6, 0.95, 0.8), ranged(mat, noise(mat, 1.2, 1.0, 3.0), 0.4, 0.6, 1.0)), '#ede5bb')
    cream = attribute(mat, 'cream')
    mix_in(mat, ranged(mat, cream, 0.0, 1.0, 0.88), '#e5dabd')
    rust = attribute(mat, 'rust')
    mix_in(mat, ranged(mat, rust, 0.0, 1.0, 0.85), '#b5813f')
    mix_in(mat, times(mat, ranged(mat, rust, 0.0, 1.0, 0.7), ranged(mat, noise(mat, 2.5, 1.0, 3.0), 0.45, 0.65, 1.0)), '#8d6a45')
    vor = n.new('ShaderNodeTexVoronoi')
    vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs['Scale'].default_value = 1.0 / (1.4 * S)
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], vor.inputs['Vector'])
    mix_in(mat, times(mat, ranged(mat, vor.outputs['Distance'], 0.07, 0.0, 0.45), ranged(mat, cream, 0.6, 1.0, 1.0)), '#8a7e70')
    wall = attribute(mat, 'wall')
    mix_in(mat, wall, strata(mat))
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Normal'], sep.inputs[0])
    ledge = times(mat, ranged(mat, sep.outputs['Z'], 0.78, 0.93, 0.85), ranged(mat, noise(mat, 2.0, 1.0, 3.0), 0.35, 0.55, 1.0))
    mix_in(mat, times(mat, ledge, wall), '#5d7b3b')
    moss = attribute(mat, 'moss')
    mix_in(mat, moss, '#6e8c45')
    mix_in(mat, times(mat, moss, ranged(mat, noise(mat, 6.0, 1.0, 2.0), 0.45, 0.65, 0.45)), '#587a38')
    mix_in(mat, attribute(mat, 'forest'), '#4a5a30')
    mix_in(mat, attribute(mat, 'trail'), '#8e7658')
    water = attribute(mat, 'water')
    mix_in(mat, water, '#d4ddd9')
    mix_in(mat, times(mat, water, ranged(mat, noise(mat, 10.0, 1.0, 1.0), 0.45, 0.6, 1.0)), '#a1d1ca')
    rough = n.new('ShaderNodeMapRange')
    rough.clamp = True
    l.new(water, rough.inputs['Value'])
    rough.inputs['To Min'].default_value, rough.inputs['To Max'].default_value = 0.95, 0.06
    l.new(rough.outputs['Result'], n['Principled BSDF'].inputs['Roughness'])
    for bump in [nd for nd in n if nd.type == 'BUMP']:
        l.new(ranged(mat, water, 1.0, 0.0, 0.35), bump.inputs['Strength'])
    return cavity(mat, 0.03, 0.6)


def lake_mat():
    """The Boiling Lake: grey-blue and milky, paler towards where it boils, pale rings spreading from it."""
    mat = material('mtLake', '#6b8a97', 0.12, vary='#7896a1', vary_scale=20, bump=0.1, bump_scale=90)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    dist = n.new('ShaderNodeVectorMath')
    dist.operation = 'DISTANCE'
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], dist.inputs[0])
    dist.inputs[1].default_value = PL.p(*BOIL, LZ)
    d = dist.outputs['Value']
    mix_in(mat, ranged(mat, d, 9.0 * S, 2.0 * S, 0.45), '#a9bcc0')
    sine = n.new('ShaderNodeMath')
    sine.operation = 'SINE'
    wobble = n.new('ShaderNodeMath')
    wobble.operation = 'MULTIPLY_ADD'
    l.new(noise(mat, 4.0, 1.0, 2.0), wobble.inputs[0])
    wobble.inputs[1].default_value = 1.2 * S
    l.new(d, wobble.inputs[2])
    l.new(maths(mat, 'MULTIPLY', wobble.outputs['Value'], 2 * math.pi / (RING * S)), sine.inputs[0])
    mix_in(mat, times(mat, ranged(mat, sine.outputs['Value'], 0.72, 1.0, 1.0), ranged(mat, d, 9.5 * S, 3.0 * S, 0.35)), '#d3dcdd')
    mix_in(mat, ranged(mat, d, 3.6 * S, 1.2 * S, 0.85), '#e6ecec')
    return mat


def steam_mat(name, alpha, z0, z1):
    """White, translucent steam: thinning to nothing at its edges, where it is seen edge-on, and fading out as it
    rises from z0 to z1 (metres)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = lin('#ffffff')
    bsdf.inputs['Roughness'].default_value = 0.9
    bsdf.inputs['Emission Color'].default_value = lin('#ffffff')
    bsdf.inputs['Emission Strength'].default_value = 1.1
    edge = ranged(mat, n.new('ShaderNodeLayerWeight').outputs['Facing'], 0.75, 0.0, alpha)
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], sep.inputs[0])
    fade = ranged(mat, sep.outputs['Z'], PL.p(0.0, 0.0, z1).z, PL.p(0.0, 0.0, z0).z, 1.0)
    l.new(times(mat, edge, fade), bsdf.inputs['Alpha'])
    return mat


M['mtGround'] = ground_mat()
M['mtCutSoil'] = material('mtCutSoil', '#6d5a45', 0.95, vary='#63513e', vary_scale=6, bump=0.4, bump_scale=200)
M['mtCutRock'] = material('mtCutRock', '#5a5550', 0.9, vary='#514c48', vary_scale=6, bump=0.5, bump_scale=120)
M['mtLake'] = lake_mat()
M['mtFroth'] = material('mtFroth', '#eef2f2', 0.6, vary='#e2e9e9', vary_scale=40)
M['mtVent'] = material('mtVent', '#3b3632', 0.9)
M['mtSteam'] = steam_mat('mtSteam', 0.12, LZ + 1.0, LZ + 11.0)
M['mtWisp'] = steam_mat('mtWisp', 0.1, LZ, LZ + 10.0)
M['mtPlume'] = steam_mat('mtPlume', 0.17, 1.0, 8.0)
M['mtStone'] = cavity(material('mtStone', '#6b645d', 0.9, vary='#625b55', vary_scale=20, bump=0.5, bump_scale=200), 0.02, 0.5)
M['mtShrub'] = material('mtShrub', '#557d36', 0.9, vary='#4c7230', vary_scale=10, bump=0.5, bump_scale=200)
M['mtShrubDark'] = material('mtShrubDark', '#3f6a2e', 0.9, vary='#386129', vary_scale=10, bump=0.5, bump_scale=200)
M['mtFernTrunk'] = cavity(material('mtFernTrunk', '#4a3b2c', 0.9, vary='#3f3226', vary_scale=200, bump=0.9, bump_scale=900), 0.02, 0.5)
M['mtFern'] = material('mtFern', '#4c8a32', 0.7, vary='#5a9a3a', vary_scale=40, sss=0.1)
M['mtFernLight'] = material('mtFernLight', '#6fa23e', 0.7, vary='#7cae46', vary_scale=40, sss=0.1)
LEAVES = []
for k, (c, v) in enumerate((('#2f6b2e', '#2a6229'), ('#3f7d32', '#38732d'), ('#2a5c33', '#25542e'), ('#4f8a3a', '#468033'), ('#356f3d', '#2f6637'))):
    LEAVES.append(material(f'mtLeaf{k}', c, 0.8, vary=v, vary_scale=20, bump=0.5, bump_scale=120, sss=0.05))


# ------------------------------------------------------------------ the crater: its shore, layered walls, gullies, slumps and rim
GULLIES = [math.radians(a) for a in (12.0, 40.0, 66.0, 95.0, 121.0, 148.0, 172.0, 196.0)]
SLUMPS = [(math.radians(30.0), 0.3), (math.radians(105.0), 0.25), (math.radians(160.0), 0.3)]   # their angles and half-widths


def gully(t):
    return max(smooth(1.0 - ang(t, a) / 0.08) for a in GULLIES)


def slump(t):
    return max(smooth(1.0 - ang(t, a) / w) for a, w in SLUMPS)


def shore(t):
    """The lake's shore, metres from the crater's middle at the angle t: ragged, pushed out into the lake where a
    wall has slumped."""
    return LAKE_R + 1.2 * (vnoise(2.5 * math.cos(t) + 7.0, 2.5 * math.sin(t) + 3.0) - 0.5) - 2.2 * slump(t)


def rim(t):
    """The crater's rim over the valley at the angle t round it: high behind, low in front, notched by gullies."""
    return 1.8 + 7.6 * smooth(math.sin(t) + 0.3) + 1.4 * (vnoise(3.0 * math.cos(t) + 5.0, 3.0 * math.sin(t) + 2.0) - 0.5) - 0.8 * gully(t)


def terrace(v):
    k = math.floor(v)
    return k + smooth((v - k - 0.3) / 0.45)


def ledges(u, t):
    """The crater wall's profile from its foot (u = 0) to its crest (u = 1): ledges with steep steps between them,
    wandering up and down round the crater."""
    ph = 0.5 * vnoise(1.7 * math.cos(t) + 2.0, 1.7 * math.sin(t) + 9.0)
    a = terrace(ph)
    return 0.6 * (terrace(3.5 * u + ph) - a) / (terrace(3.5 + ph) - a) + 0.4 * u


def plain(x, y):
    """The ground before its relief and its streams: the valley falling gently to the front; the crater, its lake's
    bed, its rough layered walls and its rim."""
    dx, dy = x - CRATER[0], y - CRATER[1]
    r, t = math.hypot(dx, dy), math.atan2(dy, dx)
    zv = 1.4 + 0.03 * y + 0.6 * (vnoise(x / 11.0, y / 11.0) - 0.5)
    h = rim(t)
    if r >= RIM_R:
        return zv + h * (1.0 - smooth((r - RIM_R) / (12.0 + 7.0 * smooth(math.sin(t) + 0.3))))
    rs = shore(t)
    if r < rs:
        return LZ - 0.4 - 1.6 * smooth(1.0 - r / rs)
    u = (r - rs) / (RIM_R - rs)
    z = LZ - 0.4 + (zv + h - LZ + 0.4) * ledges(u, t) - 0.9 * gully(t) * math.sin(math.pi * u) ** 2
    rough = 0.55 * (vnoise(8.0 * math.cos(t) + 20.0, 8.0 * math.sin(t) + 20.0) - 0.5) + 0.35 * (vnoise(x / 1.2, y / 1.2) - 0.5)
    return z + rough * math.sin(math.pi * u) + 1.3 * slump(t) * smooth(u / 0.1) * smooth(1.0 - abs(u - 0.15) / 0.3)


# ------------------------------------------------------------------ the valley: its relief, its hot streams and pools, the trail
TRAIL = [(30.0, -37.0), (24.0, -30.0), (17.0, -24.0), (12.5, -17.5), (10.5, -11.0), (10.5, -5.5), (10.0, -2.0)]
VENTS = [(17.0, -8.5, 1.0), (-15.0, -10.0, 1.1), (-20.0, -19.0, 0.9), (14.0, -35.5, 1.0), (2.5, -36.0, 1.2), (3.0, -12.5, 0.8),
         (-12.0, -28.0, 0.9), (10.5, -28.5, 0.8)]                    # the fumaroles: where, and how big
POOLS = [(-15.5, -16.0, 2.2), (19.0, -31.5, 1.8), (-22.0, -29.0, 2.0)]
STREAMS = [[(-4.0, -10.5), (-6.0, -14.5), (-3.5, -18.5), (-7.0, -23.5), (-6.0, -29.0), (-11.0, -35.0), (-14.0, -42.0), (-17.0, -52.0)],
           [(21.0, -14.0), (15.5, -16.5), (10.0, -19.5), (4.0, -22.0), (-1.0, -23.0), (-6.8, -23.6)],
           [(-6.0, -29.0), (-3.8, -33.0), (-6.0, -37.5), (-10.5, -40.0), (-14.0, -42.0)],
           [(10.0, -19.5), (7.5, -23.5), (3.5, -25.0), (-1.0, -23.0)]]


def to_line(pts, x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def curve(pts, per=6):
    """A Catmull-Rom curve through the points, `per` steps between each pair."""
    ext = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for j in range(per):
            t = j / per
            out.append(tuple(0.5 * (2 * p1[c] + (p2[c] - p0[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t * t
                                    + (3 * p1[c] - p0[c] - 3 * p2[c] + p3[c]) * t ** 3) for c in (0, 1)))
    return out + [pts[-1]]


def fade(x, y):
    """1 in the valley, falling to 0 short of the base's edge, where the streams sink away."""
    return 1.0 - smooth((PL.r(x, y) - PL.reach + 9.0) / 6.0)


# Each stream steps down its valley in flat reaches, each widening into a pool above its lip, with a little cascade
# down to the next; braids split from it and rejoin it. Its pieces are filed by the cells of a grid they pass near.
CELL = 6.0
BUCKETS = {}
CASCADES = []                                # (x, y, z, half-width, across x, across y)
for k, line in enumerate(curve(pts) for pts in STREAMS):
    s, low = 0.0, plain(*line[0]) - 0.35
    prev, run = math.floor(low / Q), []
    for i, (x, y) in enumerate(line):
        if i:
            s += math.hypot(x - line[i - 1][0], y - line[i - 1][1])
        low = min(low, plain(x, y) - 0.35)
        band = math.floor(low / Q)
        half = 0.45 + 0.8 * vnoise(s / 5.0 + 17.0 * k, 0.5 + 3.0 * k) + 0.7 * smooth((0.45 - low / Q + band) / 0.35)
        if band < prev and fade(x, y) > 0.5:
            ax, ay = line[i - 1]
            length = math.hypot(x - ax, y - ay)
            CASCADES.append((x, y, Q * band, half, -(y - ay) / length, (x - ax) / length))
        prev = band
        run.append((x, y, Q * band, half))
    for (ax, ay, la, ha), (bx, by, lb, hb) in zip(run, run[1:]):
        for i in range(math.floor((min(ax, bx) - 7.0) / CELL), math.floor((max(ax, bx) + 7.0) / CELL) + 1):
            for j in range(math.floor((min(ay, by) - 7.0) / CELL), math.floor((max(ay, by) + 7.0) / CELL) + 1):
                BUCKETS.setdefault((i, j), []).append((ax, ay, la, ha, bx, by, lb, hb))
POOL_LEVELS = [plain(p[0], p[1]) - 0.45 for p in POOLS]


def streams(x, y, z):
    """The ground at (x, y), z high before the streams and pools, with their channels cut into it: flat where the
    water is, rising over its banks; and how far (x, y) is from the water's edge (negative in it, 9 if far)."""
    fd = fade(x, y)
    edge = (0.75 + 0.5 * vnoise(x / 1.4 + 5.0, y / 1.4)) * fd
    zc, m = z, 9.0
    for ax, ay, la, ha, bx, by, lb, hb in BUCKETS.get((math.floor(x / CELL), math.floor(y / CELL)), ()):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-9)))
        d = math.hypot(x - ax - t * dx, y - ay - t * dy)
        half = (ha + (hb - ha) * t) * edge
        m = min(m, d - half)
        if d < half + BANK:
            level = la + (lb - la) * t
            zc = min(zc, level + (z - level) * smooth((d - half) / BANK))
    for (px, py, pr), level in zip(POOLS, POOL_LEVELS):
        d = math.hypot(x - px, y - py)
        half = pr * edge
        m = min(m, d - half)
        if d < half + BANK:
            zc = min(zc, level + (z - level) * smooth((d - half) / BANK))
    return z - (z - zc) * fd, m


def gap(x, y):
    """How far (x, y) is from the nearest stream's or pool's water."""
    return streams(x, y, 0.0)[1]


def relief(x, y):
    """The valley floor's relief: (height, mound, hollow, cone), from its low mounds, its small gullies and the
    vents' crusted cones with their little craters."""
    mound = smooth((vnoise(x / 7.0 + 11.0, y / 7.0 + 4.0) - 0.42) / 0.35) * (0.7 + 0.6 * vnoise(x / 2.5, y / 2.5))
    hollow = smooth(1.0 - abs(vnoise(x / 6.0 + 3.0, y / 11.0 + 8.0) - 0.5) / 0.06)
    cone, z = 0.0, 0.0
    for vx, vy, vs in VENTS:
        d = math.hypot(x - vx, y - vy) / vs
        if d < 3.4:
            c = smooth(1.0 - d / 3.4)
            cone = max(cone, c)
            z += vs * (1.5 * c * c - 0.7 * smooth(1.0 - d / 0.75))
    return z + 0.9 * mound - 0.45 * hollow, mound, hollow, cone


def site(x, y):
    """The ground at (x, y) and what it is made of: (height, how far from the water's edge, mound, hollow, cone). The
    relief quietens near the water, on the crater's flank and at the base's edge."""
    z, m = streams(x, y, plain(x, y))
    keep = smooth((math.hypot(x - CRATER[0], y - CRATER[1]) - RIM_R - 3.0) / 4.0) * (1.0 - smooth((PL.r(x, y) - PL.reach + 7.0) / 4.0))
    w = keep * smooth((m - 0.6) / 3.0)
    zr, mound, hollow, cone = relief(x, y)
    return z + w * zr - 0.12 * smooth(1.0 - to_line(TRAIL, x, y) / 1.2), m, w * mound, w * hollow, w * cone


def ground(x, y):
    return site(x, y)[0]


def forest(x, y):
    """How much of the rainforest stands here (0 to 1): round the edges and all over the back, but not in the
    crater, on its front slope or in the valley's mouth at the front."""
    rd = PL.reach - math.hypot(x, y)
    f = max(smooth((11.0 + 7.0 * (vnoise(x / 9.0, y / 9.0) - 0.5) - rd) / 3.0), smooth((y - 4.0) / 6.0))
    dx, dy = x - CRATER[0], y - CRATER[1]
    r = math.hypot(dx, dy)
    inside = 1.0 - smooth((r - RIM_R - 1.0) / 2.0)
    front = smooth((-dy / max(r, 0.1) - 0.15) / 0.4) * (1.0 - smooth((r - RIM_R - 14.0) / 4.0))
    mouth = smooth((-12.0 - y) / 6.0) * smooth((22.0 - abs(x + 4.0)) / 6.0)
    return f * (1.0 - inside) * (1.0 - front) * (1.0 - mouth)


def paint(x, y):
    """The ground's attributes at (x, y), each 0 to 1, in the order of NAMES."""
    m, mound, hollow, cone = site(x, y)[1:]
    r = math.hypot(x - CRATER[0], y - CRATER[1])
    water = 1.0 - smooth((m + 0.12) / 0.25)
    wall = 1.0 - smooth((r - RIM_R - 0.2 - 0.8 * vnoise(x / 2.0, y / 2.0)) / 1.0)
    f = forest(x, y)
    patch = smooth((vnoise(x / 3.5 + 1.0, y / 3.5 + 6.0) - 0.3) / 0.25)
    return (water, (1.0 - smooth((m - 0.2 - 1.6 * vnoise(x / 2.2 + 9.0, y / 2.2)) / 0.6)) * (1.0 - water) * patch,
            1.0 - smooth((m - 1.0 - 1.8 * vnoise(x / 3.0 + 2.0, y / 3.0 + 7.0)) / 0.8), smooth((mound - 0.15) / 0.6), hollow,
            smooth((cone - 0.12 - 0.2 * vnoise(x / 1.5, y / 1.5)) / 0.3), wall,
            max(smooth((y + 2.0) / 5.0), smooth((f - 0.1) / 0.25)) * (1.0 - wall), smooth((f - 0.25) / 0.3),
            1.0 - smooth((to_line(TRAIL, x, y) - 0.75) / 0.5))


NAMES = ('water', 'rust', 'cream', 'mound', 'hollow', 'cone', 'wall', 'moss', 'forest', 'trail')


def pick(z, nz, x, y):
    """The whole top is one material, painted by its attributes."""
    return 0


def side(z, x, y):
    """The cut at the base's edge: soil over rock."""
    top = ground(x / S + PL.ox, y / S + PL.oy) * S
    return 1 if z > top - 1.2 * S else 2


land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M['mtGround'], M['mtCutSoil'], M['mtCutRock']], pick,
                   rings=300, segs=900, side=side, side_rows=6)
PAINT = [paint(v.co.x / S + PL.ox, v.co.y / S + PL.oy) for v in land.data.vertices]
for k, name in enumerate(NAMES):
    land.data.attributes.new(name, 'FLOAT', 'POINT').data.foreach_set('value', [row[k] for row in PAINT])
K = Kit(PL)


# ------------------------------------------------------------------ the lake: its swelling, rippled surface, its froth and steam
def lake_z(x, y):
    """The lake's surface: swelling and churning where it boils, rippled in rings round that."""
    d = math.hypot(x - BOIL[0], y - BOIL[1])
    return LZ + 0.45 * smooth(1.0 - d / 3.2) + 0.06 * math.sin(2 * math.pi * d / RING) * math.exp(-d / 7.0) \
        + 0.15 * (vnoise(x / 0.7, y / 0.7) - 0.5) * smooth(1.0 - d / 3.6)


def lake_edge(t):
    """How far out the lake's surface reaches at the angle t: to under its walls, where they stand above it."""
    r = shore(t)
    while plain(CRATER[0] + r * math.cos(t), CRATER[1] + r * math.sin(t)) < LZ + 0.45 and r < RIM_R:
        r += 0.15
    return r


NS, NR = 180, 60
EDGE = [lake_edge(2 * math.pi * j / NS) for j in range(NS)]
bm = bmesh.new()
centre = bm.verts.new(PL.p(CRATER[0], CRATER[1], lake_z(*CRATER)))
RINGS = []
for i in range(1, NR + 1):
    row = []
    for j in range(NS):
        x = CRATER[0] + EDGE[j] * i / NR * math.cos(2 * math.pi * j / NS)
        y = CRATER[1] + EDGE[j] * i / NR * math.sin(2 * math.pi * j / NS)
        row.append(bm.verts.new(PL.p(x, y, lake_z(x, y))))
    RINGS.append(row)
for j in range(NS):
    bm.faces.new((centre, RINGS[0][j], RINGS[0][(j + 1) % NS]))
for r0, r1 in zip(RINGS, RINGS[1:]):
    for j in range(NS):
        bm.faces.new((r0[j], r1[j], r1[(j + 1) % NS], r0[(j + 1) % NS]))
finish('lake', bm, M['mtLake'], smooth_all=True)

FROTH = []
while len(FROTH) < 60:
    a, rr = rng.uniform(0.0, 2 * math.pi), 3.0 * math.sqrt(rng.random())
    x, y = BOIL[0] + rr * math.cos(a), BOIL[1] + rr * math.sin(a)
    FROTH.append((PL.p(x, y, lake_z(x, y)), rng.uniform(0.25, 0.7) * S, 0.45))
for ring_r in (RING * 2.25, RING * 3.25):                        # broken rings of foam on the ripples' crests
    for k in range(int(2 * math.pi * ring_r / 0.6)):
        a = 0.6 * k / ring_r
        x, y = BOIL[0] + ring_r * math.cos(a), BOIL[1] + ring_r * math.sin(a)
        if vnoise(3.0 * math.cos(a) + ring_r, 3.0 * math.sin(a)) > 0.62:
            FROTH.append((PL.p(x, y, lake_z(x, y)), rng.uniform(0.18, 0.32) * S, 0.3))
blob_cloud('froth', M['mtFroth'], FROTH, subdivisions=2)

STEAM = []
for k in range(60):
    h = 0.4 + 0.15 * k
    a = rng.uniform(0.0, 2 * math.pi)
    spread = rng.uniform(0.0, 0.6 + 0.05 * k)
    STEAM.append((PL.p(BOIL[0] + 0.3 * h + spread * math.cos(a), BOIL[1] + 0.25 * h + spread * math.sin(a), LZ + h), (1.2 + 0.035 * k) * S, 0.85))
while len(STEAM) < 74:                       # ragged wisps tearing off its edges
    h = rng.uniform(2.0, 8.0)
    a = rng.uniform(0.0, 2 * math.pi)
    spread = 2.2 + 0.3 * h
    STEAM.append((PL.p(BOIL[0] + 0.3 * h + spread * math.cos(a), BOIL[1] + 0.25 * h + spread * math.sin(a), LZ + h), rng.uniform(0.9, 1.5) * S, 0.7))
blob_cloud('steam', M['mtSteam'], STEAM, subdivisions=2).visible_shadow = False
WISPS = []
while len(WISPS) < 7:                        # a low haze drifting off the boiling water
    a, rr = rng.uniform(0.0, 2 * math.pi), 4.5 * math.sqrt(rng.random())
    WISPS.append((PL.p(BOIL[0] + rr * math.cos(a), BOIL[1] + rr * math.sin(a), LZ + rng.uniform(0.6, 1.0)), rng.uniform(1.5, 2.2) * S, 0.5))
for a in GULLIES[:7]:                        # steam clinging to the walls, rising up their gullies
    rs = shore(a)
    for j in range(4):
        u = 0.15 + 0.18 * j
        r = rs + u * (RIM_R - rs) - 0.6
        x, y = CRATER[0] + r * math.cos(a), CRATER[1] + r * math.sin(a)
        WISPS.append((PL.p(x, y, plain(x, y) + 0.7), (0.9 + 0.25 * j) * S, 0.7))
blob_cloud('wisps', M['mtWisp'], WISPS, subdivisions=2).visible_shadow = False

# ------------------------------------------------------------------ the valley's vents, plumes, cascades and stones
PLUMES = []
for vx, vy, vs in VENTS:
    K.blob('vent', vx, vy, ground(vx, vy) - 0.05, 0.55 * vs, 0.4)
    for k in range(7):
        h = 0.8 + 0.85 * k
        PLUMES.append((PL.p(vx + 0.25 * h + rng.uniform(-0.3, 0.3), vy + 0.3 * h + rng.uniform(-0.3, 0.3), ground(vx, vy) + h),
                       (0.45 + 0.16 * k) * vs * S, 0.85))
for px, py, pr in POOLS:
    for k in range(4):
        h = 0.6 + 0.8 * k
        PLUMES.append((PL.p(px + 0.25 * h, py + 0.3 * h, ground(px, py) + h), (0.6 + 0.2 * k) * pr * 0.5 * S, 0.85))
FOAM = []
for x, y, z, half, cx, cy in CASCADES:
    for j in range(4):
        o = (j / 3.0 - 0.5) * 1.3 * half
        FOAM.append((PL.p(x + o * cx, y + o * cy, z + 0.05), rng.uniform(0.2, 0.33) * S, 0.5))
    if rng.random() < 0.5:
        PLUMES.append((PL.p(x + 0.3, y + 0.3, z + 0.8), rng.uniform(0.5, 0.75) * S, 0.85))
blob_cloud('foam', M['mtFroth'], FOAM, subdivisions=2)
blob_cloud('plumes', M['mtPlume'], PLUMES, subdivisions=2).visible_shadow = False
# stepping stones where the trail fords a stream
for (ax, ay), (bx, by) in zip(TRAIL, TRAIL[1:]):
    steps = int(math.hypot(bx - ax, by - ay) / 0.9)
    for j in range(steps):
        x, y = ax + (bx - ax) * j / steps, ay + (by - ay) * j / steps
        if gap(x, y) < 0.3:
            K.blob('stone', x, y, ground(x, y) + 0.15, 0.4, 0.55)

STONES = []
while len(STONES) < 40:
    x, y = rng.uniform(-PL.reach, PL.reach), rng.uniform(-PL.reach, -8.0)
    r = rng.uniform(0.35, 1.0)
    if PL.r(x, y) < PL.reach - 2.0 and forest(x, y) < 0.15 and gap(x, y) > 0.8 + r and to_line(TRAIL, x, y) > 1.2 + r:
        STONES.append((PL.p(x, y, ground(x, y) + 0.15 * r), r * S, 0.6))
for a, w in SLUMPS:                          # the slumps' boulders, tumbled to the shore
    rs = shore(a)
    for k in range(9):
        t = a + rng.uniform(-0.6, 0.6) * w
        r = rs + rng.uniform(0.3, 2.2)
        x, y = CRATER[0] + r * math.cos(t), CRATER[1] + r * math.sin(t)
        if plain(x, y) > LZ:
            STONES.append((PL.p(x, y, plain(x, y) + 0.1), rng.uniform(0.4, 0.9) * S, 0.65))
blob_cloud('stones', M['mtStone'], STONES, subdivisions=2)

# ------------------------------------------------------------------ the rainforest: crowns round the edges, tree ferns at its margins, shrubs
CROWNS = ([], [], [], [], [])
for gx in range(-17, 18):
    for gy in range(-17, 18):
        x, y = gx * 3.0 + rng.uniform(-1.0, 1.0), gy * 3.0 + rng.uniform(-1.0, 1.0)
        r = rng.uniform(2.1, 3.3)
        if PL.r(x, y) > PL.reach - 1.1 * r - 0.4 or forest(x, y) < 0.5 or to_line(TRAIL, x, y) < 1.6 + r or gap(x, y) < 1.0 + r:
            continue
        zt = ground(x, y) + rng.uniform(7.5, 12.0)
        CROWNS[rng.randrange(5)].append((PL.p(x, y, zt), 0.8 * r * S, 0.75))
        for j in range(4):
            a = 1.57 * j + rng.uniform(0.0, 0.9)
            CROWNS[rng.randrange(5)].append((PL.p(x + 0.65 * r * math.cos(a), y + 0.65 * r * math.sin(a), zt - 0.3 * r + rng.uniform(-0.4, 0.4)),
                                             rng.uniform(0.45, 0.62) * r * S, 0.78))
for k, crowns in enumerate(CROWNS):
    blob_cloud(f'forest{k}', LEAVES[k], crowns, subdivisions=2)


def frond(bm_, x, y, z, a, length, lift, droop, width, rows=9):
    """A tree fern's frond: a lacy strip arching out and down, cut into pinnae along its edges."""
    ca, sa = math.cos(a), math.sin(a)
    rows_v = []
    for i in range(rows + 1):
        t = i / rows
        r = length * t
        zc = z + lift * math.sin(math.pi * t * 0.7) - droop * t * t
        w = (width * math.sin(math.pi * min(1.0, t * 1.05)) ** 0.6 + 0.03) * (1.0 - 0.45 * (i % 2))
        rows_v.append([bm_.verts.new(PL.p(x + ca * r - sa * s * w, y + sa * r + ca * s * w, zc + (0.08 if s == 0 else -0.04))) for s in (-1, 0, 1)])
    for r0, r1 in zip(rows_v, rows_v[1:]):
        for j in range(2):
            bm_.faces.new((r0[j], r0[j + 1], r1[j + 1], r1[j]))


FRONDS = [bmesh.new(), bmesh.new()]
FERNS = []
tries = 0
while len(FERNS) < 24 and tries < 5000:
    tries += 1
    x, y = rng.uniform(-PL.reach, PL.reach), rng.uniform(-PL.reach, PL.reach)
    f = forest(x, y)
    if 0.12 < f < 0.5 and PL.r(x, y) < PL.reach - 4.5 and to_line(TRAIL, x, y) > 1.8 and gap(x, y) > 1.5 \
            and all(math.hypot(x - fx, y - fy) > 3.5 for fx, fy in FERNS):
        FERNS.append((x, y))
for k, (x, y) in enumerate(FERNS):
    h = rng.uniform(4.5, 7.0)
    z0 = ground(x, y)
    lean = rng.uniform(0.0, 2 * math.pi)
    top = (x + 0.6 * math.cos(lean), y + 0.6 * math.sin(lean), z0 + h)
    tube(f'fernTrunk{k}', M['mtFernTrunk'], [PL.p(x, y, z0 - 0.3), PL.p(x + 0.2 * math.cos(lean), y + 0.2 * math.sin(lean), z0 + 0.5 * h), PL.p(*top)],
         0.17 * S)
    for j in range(12):
        frond(FRONDS[j % 2], top[0], top[1], top[2], 2 * math.pi * j / 12 + k, rng.uniform(2.8, 3.8), rng.uniform(0.5, 0.9), rng.uniform(1.4, 2.2), 0.6)
finish('fernFronds', FRONDS[0], M['mtFern'], smooth_all=True)
finish('fernFrondsLight', FRONDS[1], M['mtFernLight'], smooth_all=True)
SHRUBS = ([], [])
tries = 0
while len(SHRUBS[0]) + len(SHRUBS[1]) < 110 and tries < 6000:
    tries += 1
    x, y = rng.uniform(-PL.reach, PL.reach), rng.uniform(-PL.reach, PL.reach)
    f = forest(x, y)
    r = rng.uniform(0.6, 1.3)
    if 0.05 < f < 0.5 and PL.r(x, y) < PL.reach - r - 0.5 and to_line(TRAIL, x, y) > 1.2 + r and gap(x, y) > 0.8 + r:
        SHRUBS[rng.randrange(2)].append((PL.p(x, y, ground(x, y) + 0.4 * r), r * S, 0.7))
blob_cloud('shrubs', M['mtShrub'], SHRUBS[0], subdivisions=2)
blob_cloud('shrubsDark', M['mtShrubDark'], SHRUBS[1], subdivisions=2)

# ------------------------------------------------------------------ the hikers and their guide on the trail, and at the rim
SPOTS = [(12.2, -16.2), (14.4, -21.0), (16.4, -23.4), (18.6, -25.3), (21.2, -27.4), (24.5, -30.6), (10.6, -8.0), (10.4, -1.6), (9.0, -2.6),
         (11.4, -3.0)]
K.people([(x, y, ground(x, y)) for x, y in SPOTS], PL.people_scale(1.3), seed=1529)

K.build({'vent': M['mtVent'], 'stone': M['mtStone']})

R_TURN = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

bpy.context.scene.cycles.transparent_max_bounces = 64     # the steam's many translucent layers, so none goes black
render('morne-trois-pitons')
