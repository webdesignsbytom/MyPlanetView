# Soufrière Hills, Montserrat, in the high-quality look (hq.py, parts.py), laid out in metres and kept low: the buried
# capital, Plymouth, as a museum model. Grey ash and dried pyroclastic mud fill the valley and the old town to its
# upper floors, heaped against the walls: roofs, upper storeys, two gutted shells and the church with its clock tower
# poke out of it, with a buried car and leaning telegraph poles, their wires sagging, along the main street. A dry,
# braided ash river runs down its valley past the town to a delta of new land at the shore. At the back the volcano's
# grey slopes rise, cut low, to the dark rubble of its dome, white steam drifting from it. Green hills with trees and
# palms stand at the sides, where the ash stopped, dead trees at its edge; on the right one the volcano observatory
# looks out from its viewing deck, visitors along the rail. The sea runs along the front.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P soufriere-hills.py -- soufriere-hills-1024.png 1024 soufriere-hills.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.028, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1995)
SUMMIT = (-10.0, 31.0)                       # the dome, at the back
DOME_R = 8.5
HILLS = [(-45.0, 2.0, 22.0, 10.0), (42.0, -8.0, 21.0, 10.0), (-36.0, 32.0, 17.0, 11.0), (30.0, 34.0, 17.0, 10.0)]   # the green hills: middle, radius, height
RIVER = [(-14.5, 20.0), (-17.0, 12.0), (-19.5, 2.0), (-21.0, -8.0), (-20.5, -18.0), (-19.5, -28.0), (-18.5, -38.0), (-18.0, -47.0)]
OBS = (38.0, -4.0)                           # the observatory
# Plymouth: its houses and shops (middle, width, depth, storeys, walls, roof, roof's kind), the gutted shells of two,
# and the church's nave and tower (x0, y0, x1, y1).
TOWN = [(-3.0, -22.0, 7.0, 6.0, 2, 'wallWhite', 'roofRust', 'hip'), (6.0, -23.0, 8.0, 5.5, 1, 'wallCream', 'roofTeal', 'gable'),
        (15.0, -22.0, 8.5, 7.0, 2, 'wallYellow', 'roofGreen', 'hip'), (24.0, -21.0, 6.0, 6.0, 1, 'wallBlue', 'roofRust', 'gable'),
        (-6.0, -10.5, 6.0, 8.0, 2, 'wallBlue', 'roofAsh', 'gable'), (21.5, -10.5, 7.0, 8.0, 2, 'wallWhite', 'roofAsh', 'hip'),
        (-3.0, 0.5, 8.0, 6.0, 2, 'wallCream', 'roofGreen', 'hip'), (7.0, 0.5, 9.0, 7.0, 3, 'wallWhite', 'roofGrey', 'flat'),
        (17.0, 1.0, 8.0, 6.0, 2, 'wallGreen', 'roofTeal', 'gable'), (25.5, -0.5, 5.0, 6.0, 2, 'wallYellow', 'roofRust', 'hip')]
RUINS = [(12.5, 10.5, 7.0, 6.0, 'wallCream'), (0.0, 11.5, 6.0, 5.0, 'wallWhite')]
NAVE = (4.0, -14.0, 15.5, -7.5)
BELFRY = (0.0, -12.75, 4.0, -8.75)
FOOT = [spec[:4] for spec in TOWN] + [spec[:4] for spec in RUINS] + [((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, b[2] - b[0], b[3] - b[1]) for b in (NAVE, BELFRY)]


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


def attribute(mat, name):
    at = mat.node_tree.nodes.new('ShaderNodeAttribute')
    at.attribute_name = name
    return at.outputs['Fac']


def times(mat, a, b):
    m = mat.node_tree.nodes.new('ShaderNodeMath')
    m.operation = 'MULTIPLY'
    mat.node_tree.links.new(a, m.inputs[0])
    mat.node_tree.links.new(b, m.inputs[1])
    return m.outputs['Value']


def ground_mat():
    """The ground, painted by its attributes and blending at their edges: the hills' grass; the dark volcanic sand of
    the beach ('sand'); the ash, grey in patches and faintly cracked where the mud dried ('ash'); the dry river's paler
    bed ('river') with darker threads braiding down it ('braid'); the volcano's darker, browner slopes ('rock') and
    its dome's near-black rubble ('dome'); the forest floor ('forest'); the road ('road'); and the sea floor, sandy by
    the shore and deep blue farther out ('deep')."""
    mat = material('shGround', '#6b9447', 0.95, vary='#628a41', vary_scale=8, bump=0.35, bump_scale=250)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mix_in(mat, ranged(mat, noise(mat, 7.0, 1.0, 2.0), 0.5, 0.66, 0.45), '#7fa252')
    mix_in(mat, ranged(mat, noise(mat, 3.5, 1.0, 3.0), 0.52, 0.66, 0.4), '#557a3a')
    mix_in(mat, attribute(mat, 'sand'), '#5e5852')
    ash = attribute(mat, 'ash')
    mix_in(mat, ash, '#a09b93')
    mix_in(mat, times(mat, ash, ranged(mat, noise(mat, 12.0, 1.0, 1.0), 0.5, 0.66, 0.5)), '#8f8a83')
    mix_in(mat, times(mat, ash, ranged(mat, noise(mat, 5.0, 1.0, 2.0), 0.52, 0.66, 0.45)), '#bab5ac')
    vor = n.new('ShaderNodeTexVoronoi')
    vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs['Scale'].default_value = 1.0 / (1.8 * S)
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], vor.inputs['Vector'])
    mix_in(mat, times(mat, ash, ranged(mat, vor.outputs['Distance'], 0.06, 0.0, 0.35)), '#7c766f')
    mix_in(mat, attribute(mat, 'river'), '#bdb8af')
    mix_in(mat, ranged(mat, attribute(mat, 'braid'), 0.0, 1.0, 0.7), '#8a857e')
    mix_in(mat, ranged(mat, attribute(mat, 'streak'), 0.0, 1.0, 0.8), '#7c766e')
    rock = attribute(mat, 'rock')
    mix_in(mat, rock, '#6c645c')
    mix_in(mat, times(mat, rock, ranged(mat, noise(mat, 4.0, 1.0, 3.0), 0.5, 0.66, 0.5)), '#857d73')
    dome = attribute(mat, 'dome')
    mix_in(mat, dome, '#37322f')
    mix_in(mat, times(mat, dome, ranged(mat, noise(mat, 1.5, 1.0, 3.0), 0.5, 0.65, 0.6)), '#4c443e')
    mix_in(mat, attribute(mat, 'forest'), '#3f5230')
    mix_in(mat, attribute(mat, 'road'), '#57595b')
    deep = attribute(mat, 'deep')
    mix_in(mat, ranged(mat, deep, 0.0, 0.3, 1.0), '#9d978a')
    mix_in(mat, ranged(mat, deep, 0.3, 1.0, 1.0), '#22597e')
    return cavity(mat, 0.04, 0.55)


def water():
    """The sea: clear, refracting, its colour deepening the farther light goes through it; shadows pass."""
    mat = material('shSea', '#f4fcfb', 0.02, bump=0.05, bump_scale=60, transmission=1.0)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf, out = n['Principled BSDF'], n['Material Output']
    bsdf.inputs['IOR'].default_value = 1.12
    clear = n.new('ShaderNodeBsdfTransparent')
    path = n.new('ShaderNodeLightPath')
    mix = n.new('ShaderNodeMixShader')
    l.new(path.outputs['Is Shadow Ray'], mix.inputs['Fac'])
    l.new(bsdf.outputs['BSDF'], mix.inputs[1])
    l.new(clear.outputs['BSDF'], mix.inputs[2])
    l.new(mix.outputs['Shader'], out.inputs['Surface'])
    vol = n.new('ShaderNodeVolumeAbsorption')
    vol.inputs['Color'].default_value = lin('#3aa6cc')
    vol.inputs['Density'].default_value = 7.0
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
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


M['shGround'] = ground_mat()
M['shCutSoil'] = material('shCutSoil', '#6b5c4b', 0.95, vary='#615345', vary_scale=6, bump=0.4, bump_scale=200)
M['shCutRock'] = material('shCutRock', '#5a5550', 0.9, vary='#514c48', vary_scale=6, bump=0.5, bump_scale=120)
M['shSea'] = water()
M['shFoam'] = material('shFoam', '#f2f5f4', 0.6, vary='#e6ecea', vary_scale=40)
M['shSteam'] = steam_mat('shSteam', 0.12, 16.0, 30.0)
M['shRubble'] = cavity(material('shRubble', '#3a3532', 0.9, vary='#332f2c', vary_scale=20, bump=0.6, bump_scale=200), 0.02, 0.5)
M['shBlock'] = cavity(material('shBlock', '#6f6963', 0.9, vary='#655f59', vary_scale=20, bump=0.6, bump_scale=200), 0.02, 0.5)
M['shRubbleDark'] = cavity(material('shRubbleDark', '#2b2826', 0.9, vary='#262321', vary_scale=20, bump=0.6, bump_scale=200), 0.02, 0.5)
WALLS = {'wallWhite': '#e7e3d8', 'wallCream': '#ddd0ae', 'wallYellow': '#d9c58c', 'wallBlue': '#a8bcc5', 'wallGreen': '#b7c39f',
         'stone': '#9a948a', 'obsWall': '#eceae4'}
for role, c in WALLS.items():
    M['sh' + role] = cavity(material('sh' + role, c, 0.85, vary=c, vary_scale=30, bump=0.3, bump_scale=400), 0.03, 0.45)
    mix_in(M['sh' + role], ranged(M['sh' + role], noise(M['sh' + role], 2.0, 0.5, 3.0), 0.55, 0.7, 0.35), '#8f8a82')
ROOFS = {'roofRust': '#8a5a3c', 'roofGreen': '#5f7366', 'roofTeal': '#4d7380', 'roofAsh': '#9a958d', 'roofGrey': '#77756f'}
for role, c in ROOFS.items():
    M['sh' + role] = cavity(material('sh' + role, c, 0.7, vary=c, vary_scale=40, bump=0.3, bump_scale=500), 0.02, 0.5)
    mix_in(M['sh' + role], ranged(M['sh' + role], noise(M['sh' + role], 3.0, 1.0, 2.0), 0.5, 0.68, 0.55), '#a39e96')
M['shTrim'] = material('shTrim', '#efebe2', 0.7, vary='#e6e1d6', vary_scale=30)
M['shGlass'] = material('shGlass', '#1c1e21', 0.3)
M['shGlassBlue'] = material('shGlassBlue', '#2d3d4c', 0.1)
M['shClock'] = material('shClock', '#f2efe6', 0.6)
M['shDeck'] = material('shDeck', '#7a6a58', 0.8, vary='#706150', vary_scale=40)
M['shMetal'] = material('shMetal', '#b8bcbf', 0.4, metallic=0.6)
M['shPole'] = material('shPole', '#5d5246', 0.9, vary='#54493e', vary_scale=60)
M['shSnag'] = material('shSnag', '#8f8a84', 0.9, vary='#86817b', vary_scale=60)
M['shTyre'] = material('shTyre', '#1f1f21', 0.85)
M['shPalmTrunk'] = cavity(material('shPalmTrunk', '#7d6a55', 0.9, vary='#6f5d4a', vary_scale=200, bump=0.8, bump_scale=900), 0.02, 0.5)
M['shPalm'] = material('shPalm', '#4f8a34', 0.7, vary='#5c983b', vary_scale=40, sss=0.1)
M['shPalmLight'] = material('shPalmLight', '#6c9c3d', 0.7, vary='#79a845', vary_scale=40, sss=0.1)
CARS = []
for name, c in (('shCarWhite', '#eeeeea'), ('shCarBlue', '#3a62a0'), ('shCarGrey', '#45484c')):
    M[name] = material(name, c, 0.35, vary=c, vary_scale=60, coat=0.4)
    CARS.append(name)
LEAVES = []
for k, (c, v) in enumerate((('#2f6b2e', '#2a6229'), ('#3f7d32', '#38732d'), ('#2a5c33', '#25542e'), ('#4f8a3a', '#468033'), ('#356f3d', '#2f6637'))):
    LEAVES.append(material(f'shLeaf{k}', c, 0.8, vary=v, vary_scale=20, bump=0.5, bump_scale=120, sss=0.05))


# ------------------------------------------------------------------ the ground: the sea, the old ground, the ash over it, the hills, the volcano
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


def to_line(pts, x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-9)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def across(pts, x, y):
    """How far (x, y) lies to the left (+) or right (-) of the nearest piece of the line."""
    best, side_ = 1e9, 0.0
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-9)))
        d = math.hypot(x - ax - t * dx, y - ay - t * dy)
        if d < best:
            best, side_ = d, math.copysign(d, dx * (y - ay) - dy * (x - ax))
    return side_


RIVER_C = curve(RIVER)
ROAD = [(45.0, -2.0), (47.5, -8.0), (49.5, -14.0), (52.0, -21.0), (55.0, -28.0)]


def shore(x):
    """Where the land meets the sea, y at x: the coast, pushed out into a delta of ash at the river's mouth."""
    return -37.0 + 2.0 * math.sin(x / 13.0 + 0.6) + 1.5 * (vnoise(x / 6.0, 3.0) - 0.5) - 6.0 * smooth(1.0 - abs(x + 18.0) / 14.0)


def base(x, y):
    """The old ground under the ash: the beach rising from the sea, the sea floor shelving away."""
    t = y - shore(x)
    if t >= 0.0:
        return 0.4 + (1.2 + 0.3 * (vnoise(x / 12.0, y / 12.0) - 0.5)) * smooth(t / 6.0) + 0.02 * max(0.0, t - 6.0)
    return 0.4 - 3.4 * smooth(-t / 10.0)


def valley(x, y):
    """The valley the ash filled, between the hills (0 to 1)."""
    return smooth((34.0 - abs(x - 4.0 - 0.1 * y)) / 8.0)


def hills(x, y):
    """The green hills at the sides."""
    z = 0.0
    for hx, hy, hr, hh in HILLS:
        z = max(z, hh * smooth(1.0 - math.hypot(x - hx, (y - hy) * 0.8) / hr) * (0.85 + 0.3 * vnoise(x / 9.0 + hx, y / 9.0)))
    return z


def flutes(x, y):
    """The channels the pyroclastic flows cut down the volcano's slopes, 1 along their lines, and how far (x, y) is
    from the dome's middle."""
    dx, dy = x - SUMMIT[0], (y - SUMMIT[1]) * 1.1
    d, t = math.hypot(dx, dy), math.atan2(dy, dx)
    return (1.0 - abs(math.sin(7.0 * t + 1.8 * vnoise(2.0 * math.cos(t) + d / 8.0, 2.0 * math.sin(t))))) ** 5, d


def volcano(x, y):
    """The volcano's lower slopes, cut by the flows' channels, rising to the dome at the back, cut low: a rubbly cap."""
    cut, d = flutes(x, y)
    cone = 6.5 * max(0.0, 1.0 - d / 38.0) ** 1.3
    rubble = 0.7 * (vnoise(x / 1.4, y / 1.4) - 0.5) + 0.4 * (vnoise(x / 0.6 + 3.0, y / 0.6) - 0.5)
    return cone + 3.0 * smooth((1.0 - d / DOME_R) / 0.5) + rubble * smooth((1.1 - d / DOME_R) / 0.3) \
        - 2.2 * cut * smooth((d - 10.0) / 4.0) * max(0.0, 1.0 - d / 38.0) ** 0.7


def deposit(x, y):
    """How deep the ash and dried mud lie: four and a half metres and more over the town, in low lobes where the flows
    stopped, thinning to a delta at the shore."""
    t = y - shore(x)
    lobes = 0.35 * smooth((vnoise(x / 9.0 + 2.0, y / 14.0) - 0.5) / 0.08) * smooth((t - 12.0) / 6.0)
    return (4.6 * smooth((t - 3.0) / 10.0) + 0.015 * max(0.0, t - 12.0) + lobes) * valley(x, y)


def drift(x, y):
    """The ash heaped against the town's buried walls, metres."""
    best = 0.0
    for cx, cy, w, d in FOOT:
        e = math.hypot(max(0.0, abs(x - cx) - w / 2), max(0.0, abs(y - cy) - d / 2))
        if e < 2.5:
            best = max(best, 0.5 * smooth(1.0 - e / 2.5))
    return best


def site(x, y):
    """The ground at (x, y) and what it is: (height, ash, river bed, braid). The ash's top fills the valley, the hills
    standing out of it; the dry river cuts down through it; everything above a metre rounds down to the edge."""
    b, v, dep = base(x, y), volcano(x, y), deposit(x, y)
    za, zh = b + dep + v + drift(x, y) * smooth(dep / 2.0), b + hills(x, y) + v
    z = max(za, zh)
    ash = smooth((za - zh + 0.3) / 0.5) * smooth((dep + v - 0.3) / 0.6)
    d = to_line(RIVER_C, x, y)
    half = 5.5 * (0.8 + 0.4 * vnoise(x / 5.0 + 4.0, y / 5.0))
    bed, wet = 0.0, 0.0
    if d < half + 3.5 and ash > 0.0:
        low = za - 2.4 + 0.25 * (vnoise(x / 2.0, y / 2.0) - 0.5)
        z = min(z, low + (z - low) * smooth((d - half) / 3.5) ** 0.7)
        bed = (1.0 - smooth((d - half + 0.3) / 0.8)) * ash
        side_ = across(RIVER_C, x, y)
        wet = bed * max(smooth(1.0 - abs(side_ - 2.2 * math.sin(y / 7.0 + 0.5 * k)) / 0.7) for k in (0.0, 4.0))
    if z > 1.0:
        z = 1.0 + (z - 1.0) * (0.12 + 0.88 * smooth((PL.reach - math.hypot(x, y)) / 10.0))
    return z, ash, bed, wet


def ground(x, y):
    return site(x, y)[0]


def forest(x, y):
    """How much of the forest stands here (0 to 1): on the hills' flanks, off their tops by the observatory."""
    return smooth((hills(x, y) - 1.6 - 2.0 * vnoise(x / 8.0, y / 8.0)) / 1.5) * smooth((math.hypot(x - OBS[0], y - OBS[1]) - 13.0) / 3.0) \
        * smooth((to_line(ROAD, x, y) - 3.0) / 2.0) * smooth((y - shore(x) - 5.0) / 3.0)


def paint(x, y):
    """The ground's attributes at (x, y), each 0 to 1, in the order of NAMES."""
    ash, bed, wet = site(x, y)[1:]
    t = y - shore(x)
    d = math.hypot(x - SUMMIT[0], (y - SUMMIT[1]) * 1.1)
    dome = 1.0 - smooth((d - DOME_R - 1.0 - 1.2 * vnoise(x / 1.5, y / 1.5)) / 1.2)
    rock = smooth((volcano(x, y) - 3.0) / 2.5) * (1.0 - dome)
    deep = smooth((-t - 1.5) / 6.0)
    cut, dd = flutes(x, y)
    a = math.atan2((y - SUMMIT[1]) * 1.1, x - SUMMIT[0])
    streak = max(smooth((vnoise(12.0 * math.cos(a) + dd / 9.0, 12.0 * math.sin(a) + dd / 9.0 + 5.0) - 0.47) / 0.15), cut)
    streak *= smooth((volcano(x, y) - 0.4) / 1.0) * (1.0 - dome) * ash
    return (ash * (1.0 - deep), bed, wet, rock, dome, smooth((4.5 - t) / 2.0) * (1.0 - ash) * (1.0 - deep),
            smooth((forest(x, y) - 0.25) / 0.3), 1.0 - smooth((to_line(ROAD, x, y) - 2.2) / 0.5), deep, streak)


NAMES = ('ash', 'river', 'braid', 'rock', 'dome', 'sand', 'forest', 'road', 'deep', 'streak')


def pick(z, nz, x, y):
    """The whole top is one material, painted by its attributes."""
    return 0


def side(z, x, y):
    """The cut at the base's edge: soil over rock."""
    top = ground(x / S + PL.ox, y / S + PL.oy) * S
    return 1 if z > top - 1.2 * S else 2


land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M['shGround'], M['shCutSoil'], M['shCutRock']], pick,
                   rings=300, segs=900, side=side, side_rows=6)
PAINT = [paint(v.co.x / S + PL.ox, v.co.y / S + PL.oy) for v in land.data.vertices]
for k, name in enumerate(NAMES):
    land.data.attributes.new(name, 'FLOAT', 'POINT').data.foreach_set('value', [row[k] for row in PAINT])
K = Kit(PL)

# ------------------------------------------------------------------ the sea and its surf
K.clipped('sea', [((PL.reach + 2.0) * math.cos(2 * math.pi * k / 120), (PL.reach + 2.0) * math.sin(2 * math.pi * k / 120)) for k in range(120)], -4.5, 0.0)
FOAM = []
for k in range(110):
    x = -PL.reach + 1.1 * k
    y = shore(x) - 2.1 + rng.uniform(-0.3, 0.3)
    if PL.r(x, y) < PL.reach - 1.0 and abs(ground(x, y)) < 0.3:
        FOAM.append((PL.p(x, y, 0.02), rng.uniform(0.5, 0.9) * S, 0.2))
blob_cloud('foam', M['shFoam'], FOAM, subdivisions=2)


# ------------------------------------------------------------------ Plymouth, buried to its upper floors
def ash_top(cx, cy, w, d):
    return max(ground(cx + u, cy + v) for u in (-w / 2, w / 2) for v in (-d / 2, d / 2))


def windows(cx, cy, w, d, z0, storeys, za):
    """Windows on every floor whose windows still show above the ash, some of them half buried."""
    for s in range(storeys):
        zw = z0 + 0.3 + 3.4 * s + 1.0
        if zw + 1.5 < za + 0.4:
            continue
        nx_, ny_ = max(1, int(w / 2.4)), max(1, int(d / 2.4))
        for k in range(nx_):
            x = cx - w / 2 + (k + 0.5) * w / nx_
            for sy in (-1.0, 1.0):
                K.window(x, cy + sy * d / 2, zw, 1.0, 1.5, 0.0, sy, 'rect', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)
        for k in range(ny_):
            y = cy - d / 2 + (k + 0.5) * d / ny_
            for sx in (-1.0, 1.0):
                K.window(cx + sx * w / 2, y, zw, 1.0, 1.5, sx, 0.0, 'rect', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)


def building(name, cx, cy, w, d, storeys, wall, roof, kind):
    """A house or shop of the old town: its walls from the street, `storeys` floors, a cornice, its windows, and its
    roof: 'hip', 'gable' (its ridge along x) or 'flat' behind a parapet."""
    z0 = base(cx, cy)
    top = z0 + 0.3 + 3.4 * storeys
    K.box(wall, cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2, z0 - 0.5, top)
    K.band('trim', [(cx - w / 2, cy - d / 2), (cx + w / 2, cy - d / 2), (cx + w / 2, cy + d / 2), (cx - w / 2, cy + d / 2)], top - 0.35, top, 0.12)
    windows(cx, cy, w, d, z0, storeys, ash_top(cx, cy, w, d))
    if kind == 'hip':
        hip_roof(name, M['sh' + roof], *PL.xy(cx, cy), PL.p(0.0, 0.0, top).z, w * S, d * S, 2.4 * S, over=0.45 * S)
    elif kind == 'gable':
        K.prism_x(roof, cx - w / 2 - 0.4, cx + w / 2 + 0.4, [(cy - d / 2 - 0.45, top), (cy + d / 2 + 0.45, top), (cy, top + 2.6)])
    else:
        K.band(wall, [(cx - w / 2, cy - d / 2), (cx + w / 2, cy - d / 2), (cx + w / 2, cy + d / 2), (cx - w / 2, cy + d / 2)], top, top + 0.8, -0.3)
        K.box(roof, cx - w / 2 + 0.2, cy - d / 2 + 0.2, cx + w / 2 - 0.2, cy + d / 2 - 0.2, top - 0.1, top + 0.15)


for k, spec in enumerate(TOWN):
    building(f'roof{k}', *spec)

# two gutted shells, their roofs burnt away and their walls broken off at different heights, ash filling them
for cx, cy, w, d, wall in RUINS:
    z0 = base(cx, cy)
    top = z0 + 0.3 + 3.4 * 3
    x0, y0, x1, y1 = cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2
    for k in range(3):
        a, b = k / 3, (k + 1) / 3
        K.box(wall, x0 + (x1 - x0) * a, y0, x0 + (x1 - x0) * b, y0 + 0.35, z0 - 0.5, top - rng.uniform(0.0, 2.2))
        K.box(wall, x0 + (x1 - x0) * a, y1 - 0.35, x0 + (x1 - x0) * b, y1, z0 - 0.5, top - rng.uniform(0.0, 2.2))
        K.box(wall, x0, y0 + (y1 - y0) * a, x0 + 0.35, y0 + (y1 - y0) * b, z0 - 0.5, top - rng.uniform(0.0, 2.2))
        K.box(wall, x1 - 0.35, y0 + (y1 - y0) * a, x1, y0 + (y1 - y0) * b, z0 - 0.5, top - rng.uniform(0.0, 2.2))
    for k in range(int(w / 2.4)):
        x = x0 + (k + 0.5) * w / int(w / 2.4)
        K.window(x, y0, z0 + 8.1, 1.0, 1.5, 0.0, -1.0, 'rect', frame='trim', glass='glass', sill=True, bars=False, depth=0.4)

# the church: its nave with its tall round-headed windows, and at its west end the tower with its clock and belfry
x0, y0, x1, y1 = NAVE
z0 = base((x0 + x1) / 2, (y0 + y1) / 2)
yc = (y0 + y1) / 2
K.box('stone', x0, y0, x1, y1, z0 - 0.5, z0 + 8.0)
K.prism_x('roofTeal', x0 - 0.2, x1 + 0.4, [(y0 - 0.4, z0 + 8.0), (y1 + 0.4, z0 + 8.0), (yc, z0 + 11.4)])
for x in (x0 + 3.0, x0 + 6.0, x0 + 9.0):
    for sy, yy in ((-1.0, y0), (1.0, y1)):
        K.window(x, yy, z0 + 4.8, 1.0, 2.4, 0.0, sy, 'round', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)
bx0, by0, bx1, by1 = BELFRY
bxc, byc = (bx0 + bx1) / 2, (by0 + by1) / 2
K.box('stone', bx0, by0, bx1, by1, z0 - 0.5, z0 + 17.0)
TOWER = [(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)]
for zb in (z0 + 9.0, z0 + 12.2, z0 + 16.6):
    K.band('trim', TOWER, zb, zb + 0.35, 0.15)
for x, y, nx_, ny_ in ((bxc, by0, 0.0, -1.0), (bx0, byc, -1.0, 0.0), (bxc, by1, 0.0, 1.0), (bx1, byc, 1.0, 0.0)):
    K.window(x, y, z0 + 13.2, 1.1, 2.3, nx_, ny_, 'round', frame='trim', glass='glass', sill=False, bars=False, depth=0.4)
K.box('clock', bxc - 0.7, by0 - 0.15, bxc + 0.7, by0, z0 + 10.0, z0 + 11.4)
K.box('glass', bxc - 0.05, by0 - 0.2, bxc + 0.05, by0 - 0.1, z0 + 10.7, z0 + 11.25)
K.box('glass', bxc, by0 - 0.2, bxc + 0.45, by0 - 0.1, z0 + 10.65, z0 + 10.75)
K.box('clock', bx0 - 0.15, byc - 0.7, bx0, byc + 0.7, z0 + 10.0, z0 + 11.4)
hip_roof('towerRoof', M['shroofGreen'], *PL.xy(bxc, byc), PL.p(0.0, 0.0, z0 + 17.0).z, 4.4 * S, 4.4 * S, 3.4 * S, over=0.2 * S)

# telegraph poles leaning out of the ash along the buried main street, their wires sagging between them
POLES = []
for k, x in enumerate((-8.0, 2.0, 12.0, 22.0)):
    y = -16.8 + 0.3 * k
    z = ground(x, y) - 0.6
    lx, ly = rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1)
    h = rng.uniform(3.6, 4.6)
    tip = (x + lx * h, y + ly * h, z + h)
    tube(f'pole{k}', M['shPole'], [PL.p(x, y, z), PL.p(*tip)], 0.13 * S)
    tube(f'poleArm{k}', M['shPole'], [PL.p(tip[0], tip[1] - 0.8, tip[2] - 0.4), PL.p(tip[0], tip[1] + 0.8, tip[2] - 0.4)], 0.07 * S)
    POLES.append(tip)
for k, ((ax, ay, az), (bx, by, bz)) in enumerate(zip(POLES, POLES[1:])):
    for j, side_ in enumerate((-0.7, 0.7)):
        tube(f'wire{k}{j}', M['shPole'], [PL.p(ax + (bx - ax) * s, ay + (by - ay) * s + side_, az - 0.4 + (bz - az) * s - 0.7 * math.sin(math.pi * s))
                                          for s in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)], 0.025 * S)

# a car buried in the street, only its roof and the tops of its windows showing
za = ground(16.5, -16.2)
K.turned_box(CARS[1], 16.5, -16.2, 2.3, 1.62, za - 0.8, za + 0.3, 0.15)
K.turned_box('glassBlue', 16.5, -16.2, 2.2, 1.66, za - 0.6, za + 0.12, 0.15)

# ------------------------------------------------------------------ the dome: its blocks of lava and its steam
BLOCKS = 0
while BLOCKS < 70:
    a, rr = rng.uniform(0.0, 2 * math.pi), DOME_R * 1.1 * math.sqrt(rng.random())
    x, y = SUMMIT[0] + rr * math.cos(a), SUMMIT[1] + rr * math.sin(a) / 1.1
    z = ground(x, y)
    role = 'rubbleDark' if rng.random() < 0.5 else 'rubble'
    if BLOCKS % 2:
        K.turned_box(role, x, y, rng.uniform(0.8, 2.2), rng.uniform(0.6, 1.4), z - 0.5, z + rng.uniform(0.3, 0.8), rng.uniform(0.0, math.pi))
    else:
        K.blob(role, x, y, z + 0.1, rng.uniform(0.5, 1.1), rng.uniform(0.5, 0.8))
    BLOCKS += 1
STEAM = []
ZD = ground(*SUMMIT)
for k in range(40):
    h = 0.5 + 0.3 * k
    a = rng.uniform(0.0, 2 * math.pi)
    spread = rng.uniform(0.0, 1.0 + 0.09 * k)
    STEAM.append((PL.p(SUMMIT[0] + 0.45 * h + spread * math.cos(a), SUMMIT[1] + 0.15 * h + spread * math.sin(a), ZD + h), (1.2 + 0.06 * k) * S, 0.85))
for k in range(10):                          # wisps from vents round the dome
    a = 2 * math.pi * k / 10 + rng.uniform(-0.2, 0.2)
    x, y = SUMMIT[0] + 6.5 * math.cos(a), SUMMIT[1] + 6.0 * math.sin(a)
    for j in range(3):
        STEAM.append((PL.p(x + 0.3 * j, y + 0.1 * j, ground(x, y) + 0.6 + 0.8 * j), (0.6 + 0.2 * j) * S, 0.85))
blob_cloud('steam', M['shSteam'], STEAM, subdivisions=2).visible_shadow = False
BOULDERS = 0                                 # blocks of the dome carried down the slopes by the flows
tries = 0
while BOULDERS < 28 and tries < 5000:
    tries += 1
    a, dd = rng.uniform(-math.pi, 0.3), rng.uniform(DOME_R + 2.0, 30.0)
    x, y = SUMMIT[0] + dd * math.cos(a), SUMMIT[1] + dd * math.sin(a) / 1.1
    if PL.r(x, y) < PL.reach - 3.0 and to_line(RIVER_C, x, y) > 8.0 and site(x, y)[1] > 0.5 \
            and all(abs(x - cx) > w / 2 + 3.0 or abs(y - cy) > d / 2 + 3.0 for cx, cy, w, d in FOOT):
        size = rng.uniform(0.4, 1.0) * (1.4 - dd / 40.0)
        z = ground(x, y)
        if BOULDERS % 2:
            K.turned_box('block', x, y, 1.7 * size, 1.2 * size, z - 0.3, z + 0.8 * size, rng.uniform(0.0, math.pi))
        else:
            K.blob('block', x, y, z, size, 0.7)
        BOULDERS += 1

# ------------------------------------------------------------------ the observatory, its viewing deck, mast and car park
OX, OY = OBS
zo = min(ground(OX + u, OY + v) for u in (-7.0, 7.0) for v in (-4.5, 4.5)) + 0.2
K.box('obsWall', OX - 7.0, OY - 4.5, OX + 7.0, OY + 4.5, zo - 1.0, zo + 6.8)
K.band('trim', [(OX - 7.0, OY - 4.5), (OX + 7.0, OY - 4.5), (OX + 7.0, OY + 4.5), (OX - 7.0, OY + 4.5)], zo + 6.6, zo + 7.4, 0.15)
K.box('roofGrey', OX - 6.8, OY - 4.3, OX + 6.8, OY + 4.3, zo + 6.7, zo + 6.95)
for z in (zo + 1.0, zo + 4.3):
    for x in (OX - 4.5, OX - 1.5, OX + 1.5, OX + 4.5):
        K.window(x, OY - 4.5, z, 1.8, 1.7, 0.0, -1.0, 'rect', frame='trim', glass='glassBlue', sill=False, bars=False, depth=0.25)
    for y in (OY - 2.0, OY + 2.0):
        K.window(OX - 7.0, y, z, 2.6, 1.8, -1.0, 0.0, 'rect', frame='trim', glass='glassBlue', sill=False, bars=False, depth=0.25)
# the deck on the side towards the volcano, on posts, with its rail
DZ = zo + 3.0
K.box('deck', OX - 13.0, OY - 4.5, OX - 7.0, OY + 6.5, DZ - 0.3, DZ)
for x in (OX - 12.7, OX - 9.8, OX - 7.3):
    for y in (OY - 4.2, OY + 1.0, OY + 6.2):
        K.box('rail', x - 0.15, y - 0.15, x + 0.15, y + 0.15, ground(x, y) - 0.5, DZ - 0.3)
for x0, y0, x1, y1 in ((OX - 13.0, OY - 4.5, OX - 12.9, OY + 6.5), (OX - 13.0, OY + 6.4, OX - 7.0, OY + 6.5), (OX - 13.0, OY - 4.5, OX - 7.0, OY - 4.4)):
    K.box('rail', x0, y0, x1, y1, DZ + 0.95, DZ + 1.05)
    K.box('rail', x0, y0, x1, y1, DZ + 0.5, DZ + 0.56)
for x, y in [(OX - 13.0 + 1.2 * k, OY - 4.45) for k in range(6)] + [(OX - 12.95, OY - 4.5 + 1.1 * k) for k in range(11)]:
    K.box('rail', x - 0.04, y - 0.04, x + 0.04, y + 0.04, DZ, DZ + 1.0)
tube('mast', M['shMetal'], [PL.p(OX + 4.5, OY + 2.0, zo + 6.9), PL.p(OX + 4.5, OY + 2.0, zo + 14.5)], 0.12 * S)
lathe('dish', M['shMetal'], [(0.0, 0.0), (0.9 * S, 0.35 * S), (0.95 * S, 0.45 * S), (0.0, 0.1 * S)], PL.p(OX + 2.0, OY + 2.5, zo + 7.0), segs=24, smooth=True)


def along(cx, cy, a, u, v=0.0):
    return cx + math.cos(a) * u - math.sin(a) * v, cy + math.sin(a) * u + math.cos(a) * v


def car(x, y, a, paint_):
    """A car: its body, its cabin and the band of its windows; returns its wheels."""
    z = ground(x, y)
    K.turned_box(paint_, *along(x, y, a, 0.0), 4.3, 1.8, z + 0.35, z + 1.0, a)
    K.turned_box(paint_, *along(x, y, a, -0.3), 2.3, 1.62, z + 1.0, z + 1.45, a)
    K.turned_box('glassBlue', *along(x, y, a, -0.3), 2.2, 1.66, z + 1.05, z + 1.38, a)
    return [(*along(x, y, a, u, v), z + 0.33, a) for u in (-1.35, 1.35) for v in (-0.8, 0.8)]


WHEELS = []
for k, (x, y) in enumerate(((OX + 7.5, OY + 2.5), (OX + 7.5, OY - 0.5), (OX + 7.5, OY - 3.5))):
    WHEELS += car(x, y, 0.08 * k, CARS[k])
bm = bmesh.new()
for x, y, zh, a in WHEELS:
    m = Matrix.Translation(PL.p(x, y, zh)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=0.33 * S, radius2=0.33 * S, depth=0.22 * S, matrix=m)
finish('carWheels', bm, M['shTyre'])

# ------------------------------------------------------------------ the hills' trees and palms; dead trees where the ash stopped
CROWNS = ([], [], [], [], [])
TRUNKS = []
for gx in range(-14, 15):
    for gy in range(-14, 15):
        x, y = gx * 4.0 + rng.uniform(-1.3, 1.3), gy * 4.0 + rng.uniform(-1.3, 1.3)
        r = rng.uniform(1.8, 3.0)
        if rng.random() < 0.25 or PL.r(x, y) > PL.reach - 1.1 * r - 0.4 or forest(x, y) < 0.5 or site(x, y)[1] > 0.1:
            continue
        zg = ground(x, y)
        zt = zg + rng.uniform(5.0, 8.0)
        tube(f'trunk{len(TRUNKS)}', M['shPalmTrunk'], [PL.p(x, y, zg - 0.3), PL.p(x, y, zt - 0.3 * r)], 0.22 * S)
        TRUNKS.append((x, y))
        CROWNS[rng.randrange(5)].append((PL.p(x, y, zt), 0.8 * r * S, 0.75))
        for j in range(4):
            a = 1.57 * j + rng.uniform(0.0, 0.9)
            CROWNS[rng.randrange(5)].append((PL.p(x + 0.65 * r * math.cos(a), y + 0.65 * r * math.sin(a), zt - 0.3 * r + rng.uniform(-0.4, 0.4)),
                                             rng.uniform(0.45, 0.62) * r * S, 0.78))
for k, crowns in enumerate(CROWNS):
    blob_cloud(f'forest{k}', LEAVES[k], crowns, subdivisions=2)


def frond(bm_, x, y, z, a, length, lift, droop, width, rows=9):
    """A palm frond: a strip arching out and down, cut into leaflets along its edges."""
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
PALMS = []
tries = 0
while len(PALMS) < 12 and tries < 6000:
    tries += 1
    x, y = rng.uniform(-PL.reach, PL.reach), rng.uniform(-PL.reach, -15.0)
    if PL.r(x, y) < PL.reach - 4.0 and 3.0 < y - shore(x) < 14.0 and site(x, y)[1] < 0.05 and all(math.hypot(x - px, y - py) > 4.0 for px, py in PALMS):
        PALMS.append((x, y))
for k, (x, y) in enumerate(PALMS):
    h = rng.uniform(6.0, 8.5)
    z0 = ground(x, y)
    lean = rng.uniform(0.0, 2 * math.pi)
    top = (x + 1.2 * math.cos(lean), y + 1.2 * math.sin(lean), z0 + h)
    tube(f'palmTrunk{k}', M['shPalmTrunk'], [PL.p(x, y, z0 - 0.3), PL.p(x + 0.5 * math.cos(lean), y + 0.5 * math.sin(lean), z0 + 0.55 * h), PL.p(*top)],
         0.16 * S)
    for j in range(10):
        frond(FRONDS[j % 2], top[0], top[1], top[2], 2 * math.pi * j / 10 + k, rng.uniform(3.0, 3.8), rng.uniform(0.4, 0.7), rng.uniform(1.8, 2.6), 0.45)
finish('palmFronds', FRONDS[0], M['shPalm'], smooth_all=True)
finish('palmFrondsLight', FRONDS[1], M['shPalmLight'], smooth_all=True)
SNAGS = 0
tries = 0
while SNAGS < 16 and tries < 6000:
    tries += 1
    x, y = rng.uniform(-PL.reach, PL.reach), rng.uniform(-30.0, 30.0)
    if PL.r(x, y) < PL.reach - 3.0 and 0.3 < site(x, y)[1] < 0.7:
        z = ground(x, y)
        h = rng.uniform(2.5, 4.5)
        lean = rng.uniform(0.0, 2 * math.pi)
        tube(f'snag{SNAGS}', M['shSnag'], [PL.p(x, y, z - 0.3), PL.p(x + 0.2 * math.cos(lean), y + 0.2 * math.sin(lean), z + h)], 0.12 * S)
        tube(f'snagArm{SNAGS}', M['shSnag'], [PL.p(x + 0.1 * math.cos(lean), y + 0.1 * math.sin(lean), z + 0.6 * h),
                                              PL.p(x + math.cos(lean + 1.2), y + math.sin(lean + 1.2), z + 0.85 * h)], 0.07 * S)
        SNAGS += 1

# ------------------------------------------------------------------ visitors on the deck and at the cars
DECK = [(OX - 12.2, OY - 3.0), (OX - 12.3, OY - 0.8), (OX - 12.1, OY + 1.6), (OX - 11.0, OY + 3.8), (OX - 12.2, OY + 5.4), (OX - 9.5, OY + 0.5),
        (OX - 8.4, OY - 2.6)]
K.people([(x, y, DZ) for x, y in DECK] + [(x, y, ground(x, y)) for x, y in ((OX + 5.2, OY + 1.0), (OX + 5.5, OY - 2.2))], PL.people_scale(1.4), seed=1995)

K.build({'sea': M['shSea'], 'trim': M['shTrim'], 'glass': M['shGlass'], 'glassBlue': M['shGlassBlue'], 'clock': M['shClock'], 'deck': M['shDeck'],
         'rail': M['shMetal'], 'rubble': M['shRubble'], 'block': M['shBlock'], 'rubbleDark': M['shRubbleDark'], **{role: M['sh' + role] for role in WALLS},
         **{role: M['sh' + role] for role in ROOFS}, **{name: M[name] for name in CARS}})

R_TURN = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

bpy.context.scene.cycles.transparent_max_bounces = 64     # the steam's many translucent layers, so none goes black
render('soufriere-hills')
