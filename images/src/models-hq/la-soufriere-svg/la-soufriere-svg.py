# La Soufrière, St Vincent, in the high-quality look (hq.py, parts.py), laid out in metres and kept low: the summit
# crater as a museum model, filling the tile. Its walls of grey, brown and buff ash and lava are high at the back and
# lower in front so the crater floor shows: sheer cliffs over scree aprons in places, broken and stepped in others,
# with harder beds that dip, wedge out and break off, buttresses standing out between deep gullies, scree fans
# spread on the floor below the gullies and slumps, and moss in patches. On the rippled ash floor the dark, rubbly
# lava dome of 2021 has grown against the older, greyer and mossy dome of 1979, its blocks scattered round it, faint
# steam rising from it and from vents in the walls, and small channels run to the remnant of the crater lake, green
# beside them. The rim rounds over on every side into the outer slopes, cut by gullies: grey ash with dead snags
# near the crest, then grass with ash patches and big thickets, tree ferns grouped in the gullies, and rainforest at
# the sides and back, all falling away to the edge. A trail climbs the front slope to the rim, and a party of
# hikers with its guide walks along the crest.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P la-soufriere-svg.py -- la-soufriere-svg-1024.png 1024 la-soufriere-svg.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.03, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(2021)
CRATER = (0.0, 4.0)                          # the crater's middle
FLOOR_R, RIM_R = 20.0, 32.0                  # the crater floor's edge and the rim's crest, metres from its middle
FZ = 0.8                                     # the crater floor
DOME = (-4.0, 7.0, 9.5, 7.0)                 # the 2021 dome: its middle, radius and height
OLD = (7.0, 12.5, 7.0, 3.0)                  # the 1979 dome
POOL = (8.0, -2.5, 3.6)                      # the crater lake's remnant
PZ = FZ - 0.25                               # its surface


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


def times(mat, a, b):
    m = mat.node_tree.nodes.new('ShaderNodeMath')
    m.operation = 'MULTIPLY'
    mat.node_tree.links.new(a, m.inputs[0])
    mat.node_tree.links.new(b, m.inputs[1])
    return m.outputs['Value']


def strata(mat):
    """The crater walls' beds of ash and lava: bands of grey, buff and brown, thick and thin, tilted so they cross the
    slopes, wavering, and fading out in places."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0.26, -0.12, 0.0)
    mp.inputs['Scale'].default_value = (1.0 / (3.2 * S), 1.0 / (3.2 * S), 1.0 / (3.2 * S))
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], mp.inputs['Vector'])
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(mp.outputs['Vector'], sep.inputs[0])
    wave = n.new('ShaderNodeMath')
    wave.operation = 'MULTIPLY_ADD'
    l.new(noise(mat, 18.0, 0.5, 1.0), wave.inputs[0])
    wave.inputs[1].default_value = 0.5
    l.new(sep.outputs['Z'], wave.inputs[2])
    ragged = n.new('ShaderNodeMath')
    ragged.operation = 'MULTIPLY_ADD'
    l.new(noise(mat, 3.0, 0.4, 2.0), ragged.inputs[0])
    ragged.inputs[1].default_value = 0.15
    l.new(wave.outputs['Value'], ragged.inputs[2])
    fract = n.new('ShaderNodeMath')
    fract.operation = 'FRACT'
    l.new(ragged.outputs['Value'], fract.inputs[0])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].color, els[1].color = lin('#625c56'), lin('#7d7367')
    for pos, colour in ((0.06, '#625c56'), (0.1, '#958978'), (0.4, '#9d927f'), (0.44, '#82766a'), (0.56, '#8a7e70'), (0.6, '#6b6660'),
                        (0.64, '#6b6660'), (0.68, '#8d867b'), (0.9, '#948b7f'), (0.94, '#776d62')):
        els.new(pos).color = lin(colour)
    l.new(fract.outputs['Value'], ramp.inputs['Fac'])
    fade = n.new('ShaderNodeMix')
    fade.data_type = 'RGBA'
    l.new(ranged(mat, noise(mat, 12.0, 1.0, 1.0), 0.38, 0.58, 0.9), fade.inputs['Factor'])
    l.new(ramp.outputs['Color'], fade.inputs[6])
    fade.inputs[7].default_value = lin('#7b746c')
    return fade.outputs[2]


def ground_mat():
    """The ground, painted by its attributes and blending at their edges: grey ash; the crater's walls in their
    beds ('wall'), the harder beds' dark lava ('rock'), the scree ('scree') and the moss ('moss'); the 2021 dome's
    near-black rubble ('dome') and the 1979 dome's grey, mossy rock ('old'); the floor's damp channels ('rill') and
    the lake remnant's green water ('water'); the grass ('veg'), the forest's dark floor ('forest') and the trail."""
    mat = material('lsGround', '#8e8983', 0.95, vary='#86817b', vary_scale=8, bump=0.35, bump_scale=250)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mix_in(mat, ranged(mat, noise(mat, 12.0, 1.0, 1.0), 0.5, 0.68, 0.4), '#7f776c')
    mix_in(mat, ranged(mat, noise(mat, 3.0, 1.0, 3.0), 0.52, 0.66, 0.3), '#a39c92')
    wall = attribute(mat, 'wall')
    mix_in(mat, wall, strata(mat))
    mix_in(mat, attribute(mat, 'rock'), '#47423e')
    scree = attribute(mat, 'scree')
    mix_in(mat, scree, '#8c8478')
    mix_in(mat, times(mat, scree, ranged(mat, noise(mat, 0.8, 1.0, 3.0), 0.45, 0.62, 0.7)), '#6a645c')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Normal'], sep.inputs[0])
    streaks = times(mat, ranged(mat, sep.outputs['Z'], 0.55, 0.25, 1.0), ranged(mat, noise(mat, 1.2, 6.0, 2.0), 0.45, 0.65, 0.6))
    mix_in(mat, times(mat, wall, streaks), '#57524d')
    mix_in(mat, times(mat, wall, ranged(mat, sep.outputs['Z'], 0.75, 0.92, 0.5)), '#9b9285')
    moss = attribute(mat, 'moss')
    mix_in(mat, times(mat, moss, ranged(mat, sep.outputs['Z'], 0.2, 0.8, 0.9)), '#62783f')
    mix_in(mat, times(mat, moss, ranged(mat, noise(mat, 1.8, 1.0, 3.0), 0.5, 0.65, 0.5)), '#4f6a35')
    mix_in(mat, attribute(mat, 'rill'), '#6a655f')
    old = attribute(mat, 'old')
    mix_in(mat, old, '#7d7770')
    mix_in(mat, times(mat, old, ranged(mat, noise(mat, 2.5, 1.0, 3.0), 0.45, 0.62, 0.8)), '#66804a')
    dome = attribute(mat, 'dome')
    mix_in(mat, dome, '#35312e')
    mix_in(mat, times(mat, dome, ranged(mat, noise(mat, 1.5, 1.0, 3.0), 0.5, 0.65, 0.6)), '#4a423c')
    veg = attribute(mat, 'veg')
    mix_in(mat, veg, '#6f8248')
    mix_in(mat, times(mat, ranged(mat, noise(mat, 6.0, 1.0, 1.0), 0.5, 0.68, 0.5), veg), '#89915a')
    mix_in(mat, times(mat, ranged(mat, noise(mat, 3.5, 1.0, 3.0), 0.52, 0.66, 0.6), veg), '#56703c')
    mix_in(mat, attribute(mat, 'forest'), '#3e4d2b')
    mix_in(mat, attribute(mat, 'trail'), '#a39581')
    water = attribute(mat, 'water')
    mix_in(mat, water, '#6e9786')
    mix_in(mat, times(mat, water, ranged(mat, noise(mat, 4.0, 1.0, 1.0), 0.45, 0.6, 1.0)), '#7fa592')
    rough = n.new('ShaderNodeMapRange')
    rough.clamp = True
    l.new(water, rough.inputs['Value'])
    rough.inputs['To Min'].default_value, rough.inputs['To Max'].default_value = 0.95, 0.08
    l.new(rough.outputs['Result'], n['Principled BSDF'].inputs['Roughness'])
    for bump in [nd for nd in n if nd.type == 'BUMP']:
        l.new(ranged(mat, water, 1.0, 0.0, 0.35), bump.inputs['Strength'])
    return cavity(mat, 0.04, 0.55)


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


M['lsGround'] = ground_mat()
M['lsCutSoil'] = material('lsCutSoil', '#6b5c4b', 0.95, vary='#615345', vary_scale=6, bump=0.4, bump_scale=200)
M['lsCutRock'] = material('lsCutRock', '#5a5550', 0.9, vary='#514c48', vary_scale=6, bump=0.5, bump_scale=120)
M['lsRubble'] = cavity(material('lsRubble', '#3a3532', 0.9, vary='#332f2c', vary_scale=20, bump=0.6, bump_scale=200), 0.02, 0.5)
M['lsRubbleDark'] = cavity(material('lsRubbleDark', '#2b2826', 0.9, vary='#262321', vary_scale=20, bump=0.6, bump_scale=200), 0.02, 0.5)
M['lsStone'] = cavity(material('lsStone', '#6b655f', 0.9, vary='#625c57', vary_scale=20, bump=0.5, bump_scale=200), 0.02, 0.5)
M['lsSteam'] = steam_mat('lsSteam', 0.1, FZ + 4.0, FZ + 15.0)
M['lsVentSteam'] = steam_mat('lsVentSteam', 0.12, 2.0, 14.0)
M['lsSnag'] = material('lsSnag', '#8f8a84', 0.9, vary='#86817b', vary_scale=60)
M['lsScrub'] = material('lsScrub', '#6c8545', 0.9, vary='#627b3f', vary_scale=10, bump=0.5, bump_scale=200)
M['lsScrubDark'] = material('lsScrubDark', '#556f38', 0.9, vary='#4d6633', vary_scale=10, bump=0.5, bump_scale=200)
M['lsScrubOlive'] = material('lsScrubOlive', '#768846', 0.9, vary='#6d7f40', vary_scale=10, bump=0.5, bump_scale=200)
M['lsWood'] = material('lsWood', '#6b4e36', 0.8, vary='#614631', vary_scale=40)
M['lsSign'] = material('lsSign', '#e9e3d3', 0.7)
M['lsFernTrunk'] = cavity(material('lsFernTrunk', '#4a3b2c', 0.9, vary='#3f3226', vary_scale=200, bump=0.9, bump_scale=900), 0.02, 0.5)
M['lsFern'] = material('lsFern', '#4c8a32', 0.7, vary='#5a9a3a', vary_scale=40, sss=0.1)
M['lsFernLight'] = material('lsFernLight', '#6fa23e', 0.7, vary='#7cae46', vary_scale=40, sss=0.1)
LEAVES = []
for k, (c, v) in enumerate((('#2f6b2e', '#2a6229'), ('#3f7d32', '#38732d'), ('#2a5c33', '#25542e'), ('#4f8a3a', '#468033'), ('#356f3d', '#2f6637'))):
    LEAVES.append(material(f'lsLeaf{k}', c, 0.8, vary=v, vary_scale=20, bump=0.5, bump_scale=120, sss=0.05))


# ------------------------------------------------------------------ the crater: its floor, domes and lake, its walls, its rim
# The walls' gullies: their angles round the crater, depths in metres, half-widths in radians and the part of the
# wall they cut, from foot (0) to crest (1); some hang above a cliff, one stops short of the crest. The buttresses
# standing out between them: angle, reach in metres and half-width. The slumps, with their half-widths.
GULLIES = [(math.radians(a), d, w, u0, u1) for a, d, w, u0, u1 in ((12.0, 2.6, 0.07, 0.0, 1.0), (23.0, 1.8, 0.05, 0.35, 1.0), (58.0, 3.4, 0.09, 0.0, 1.0),
                                                                    (97.0, 2.0, 0.06, 0.3, 1.0), (108.0, 3.2, 0.08, 0.0, 1.0), (128.0, 2.2, 0.06, 0.0, 0.7),
                                                                    (168.0, 3.0, 0.09, 0.0, 1.0), (198.0, 2.0, 0.07, 0.0, 1.0), (-18.0, 2.2, 0.08, 0.0, 1.0),
                                                                    (-70.0, 1.4, 0.07, 0.0, 1.0), (-165.0, 1.4, 0.07, 0.0, 1.0))]
SPURS = [(math.radians(a), p, w) for a, p, w in ((0.0, 2.4, 0.08), (38.0, 4.2, 0.12), (84.0, 5.0, 0.11), (148.0, 3.6, 0.1), (186.0, 2.0, 0.07))]
SLUMPS = [(math.radians(64.0), 0.2), (math.radians(156.0), 0.22), (math.radians(-35.0), 0.25)]
brng = random.Random(1979)
BEDS = []                                    # the harder beds: angle, half-reach round the crater, height, dip, thickness, strength, seed
while len(BEDS) < 30:
    BEDS.append((brng.uniform(-math.pi, math.pi), brng.uniform(0.25, 0.8), brng.uniform(0.1, 0.9), brng.uniform(-0.22, 0.22),
                 brng.uniform(0.05, 0.13), brng.uniform(0.7, 1.0), len(BEDS)))


def vee(t, a, w):
    """A gully's section: 1 along its line at the angle a, rounded in its bed, falling to 0 at w either side."""
    return smooth(1.0 - ang(t, a) / w)


def notch(t):
    """How near the line of a gully that reaches the floor the angle t lies, 0 to 1."""
    return max(vee(t, g[0], g[2]) for g in GULLIES if g[3] < 0.1)


def reach_of(u, u0, u1):
    """How much a gully cutting the wall from u0 to u1 cuts it at the height u, 0 to 1."""
    return smooth((u - u0) / 0.15) * (1.0 if u1 >= 1.0 else smooth((u1 - u) / 0.12))


def spur(t):
    """How far a buttress stands out from the wall at the angle t, metres."""
    return max(p * smooth(1.0 - ang(t, a) / w) for a, p, w in SPURS)


def slump(t):
    return max(smooth(1.0 - ang(t, a) / w) for a, w in SLUMPS)


def shore(t):
    """The crater floor's edge, metres from the crater's middle at the angle t: ragged, pushed in where a buttress
    stands out or a wall has slumped, and back where a gully opens."""
    return FLOOR_R + 1.2 * (vnoise(2.5 * math.cos(t) + 7.0, 2.5 * math.sin(t) + 3.0) - 0.5) - 2.2 * slump(t) - spur(t) + 1.4 * notch(t)


def rim(t):
    """The rim's crest over the outer foot at the angle t round the crater: high behind, lower in front, notched by
    the gullies and raised over the buttresses."""
    wobble = 2.0 * (vnoise(3.0 * math.cos(t) + 5.0, 3.0 * math.sin(t) + 2.0) - 0.5)
    gap = max(g[1] * vee(t, g[0], 1.5 * g[2]) for g in GULLIES if g[4] >= 1.0)
    return 5.0 + 9.0 * smooth((math.sin(t) + 0.4) / 1.2) + wobble - 0.4 * gap + 0.2 * spur(t)


def sheerness(t):
    """How sheer the wall is at the angle t: 1 a near-vertical cliff over a scree apron, 0 broken and stepped."""
    m = 0.15 + 0.8 * smooth(1.0 - ang(t, math.radians(75.0)) / 0.55) + 0.6 * smooth(1.0 - ang(t, math.radians(10.0)) / 0.3)
    m += 0.45 * smooth(1.0 - ang(t, math.radians(-40.0)) / 0.6) + 0.5 * (vnoise(1.4 * math.cos(t) + 4.0, 1.4 * math.sin(t) + 1.0) - 0.5)
    return min(1.0, max(0.0, m))


def sheer(u, c0):
    """A cliff's profile from its foot (u = 0) to the crest (u = 1): a scree apron to c0, the cliff, the crest rounding
    over."""
    if u < c0:
        return 0.24 * (u / c0) ** 1.5
    if u < c0 + 0.24:
        return 0.24 + 0.66 * (u - c0) / 0.24
    return 1.0 - 0.1 * ((1.0 - u) / (0.76 - c0)) ** 2


def beds(u, t, m):
    """The harder beds of lava, each a short, steep step with a ledge on top that runs only some way round the
    crater, dipping as it goes, and wedges out or breaks off at its ends; they stand out most where the wall is
    stepped. Returns the change they make to the wall's profile and how much of their dark rock shows here, 0 to 1."""
    dz = rock = 0.0
    for c, e, u0, dip, d, a, k in BEDS:
        g = (t - c + math.pi) % (2 * math.pi) - math.pi
        s = (u - u0 - dip * g) / d
        if abs(g) < e and -0.35 < s < 1.0:
            w = a * smooth((e - abs(g)) / (0.35 * e)) * smooth((vnoise(3.5 * math.cos(t) + 3.0 * k, 3.5 * math.sin(t) + k) - 0.22) / 0.16)
            dz += w * (1.0 - 0.45 * m) * 0.7 * d * ((s + 0.35) / 0.35 if s < 0.0 else 1.0 - s)
            if s < 0.1:
                rock = max(rock, w)
    return dz, rock


def rills(t, r):
    """The outer slopes' gullies, 1 along their lines."""
    return (1.0 - abs(math.sin(8.0 * t + 1.5 * vnoise(2.0 * math.cos(t) + r / 8.0, 2.0 * math.sin(t))))) ** 4


FANS = []                                    # the scree fans below the gullies that reach the floor: apex, angle, height and reach
for g in [g for g in GULLIES if g[3] < 0.1]:
    ra = shore(g[0]) + 0.8
    FANS.append((CRATER[0] + ra * math.cos(g[0]), CRATER[1] + ra * math.sin(g[0]), g[0], 0.5 + 0.35 * g[1], 3.0 + 1.3 * g[1]))


def fans(x, y):
    """How high the scree fans stand above the crater floor here, metres."""
    best = 0.0
    for fx, fy, a, h, reach in FANS:
        dx, dy = x - fx, y - fy
        if abs(dx) < reach and abs(dy) < reach:
            along = -(dx * math.cos(a) + dy * math.sin(a))
            across = dx * math.sin(a) - dy * math.cos(a)
            q = math.hypot(along / (reach if along > 0.0 else 0.6 * reach), across / (0.7 * reach))
            best = max(best, h * max(0.0, 1.0 - q) ** 1.3)
    return best


def to_edge(t):
    """How far it is from the crater's middle to the base's edge, along the angle t."""
    dx, dy = math.cos(t), math.sin(t)
    b = CRATER[0] * dx + CRATER[1] * dy
    return -b + math.sqrt(b * b - CRATER[0] ** 2 - CRATER[1] ** 2 + PL.reach ** 2)


def to_line(pts, x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


# The small channels the rain has cut across the floor, running to the lake: each wanders off its course.
CHANNELS = []
for k, course in enumerate((((19.0, 6.0), (15.0, 3.0), (12.5, 0.5), (10.0, -1.2)), ((17.0, -10.0), (14.0, -6.5), (11.0, -4.0)),
                            ((3.0, -14.5), (4.0, -9.5), (6.5, -5.5)), ((-11.0, -10.0), (-5.0, -7.5), (-1.0, -5.5), (4.5, -3.5)),
                            ((-6.5, -2.0), (-4.0, -4.5), (-1.0, -5.5)), ((-16.0, -3.0), (-12.0, -7.0), (-8.0, -8.8)),
                            ((3.0, 5.0), (5.0, 2.0), (6.5, 0.5)), ((14.5, -14.0), (12.0, -9.0), (14.0, -6.5)))):
    line, run = [], 0.0
    for (ax, ay), (bx, by) in zip(course, course[1:]):
        steps = max(2, int(math.hypot(bx - ax, by - ay) / 0.7))
        nx, ny = (ay - by) / math.hypot(bx - ax, by - ay), (bx - ax) / math.hypot(bx - ax, by - ay)
        for i in range(steps):
            s = i / steps
            off = 1.4 * (vnoise(run / 2.2, 5.0 * k) - 0.5) * min(1.0, run / 1.5)
            line.append((ax + (bx - ax) * s + nx * off, ay + (by - ay) * s + ny * off))
            run += math.hypot(bx - ax, by - ay) / steps
    line.append(course[-1])
    xs, ys = [q[0] for q in line], [q[1] for q in line]
    CHANNELS.append((line, (min(xs) - 2.0, min(ys) - 2.0, max(xs) + 2.0, max(ys) + 2.0)))


def channel(x, y):
    """How far it is to the nearest channel, metres (9 at most)."""
    best = 9.0
    for line, (x0, y0, x1, y1) in CHANNELS:
        if x0 < x < x1 and y0 < y < y1:
            best = min(best, to_line(line, x, y))
    return best


def floor_z(x, y):
    """The crater floor with its domes: the 2021 dome a steep, rounded heap of rubble on an apron of it, lumpy with
    big blocks, against the lower, smoother 1979 dome; the ash between rippled by the wind and cut by small channels
    running to the lake remnant's flat water in a hollow beside them. Returns the height and how damp a channel
    is here."""
    d = math.hypot(x - DOME[0], y - DOME[1]) / DOME[2]
    rubble = 0.8 * (vnoise(x / 1.5, y / 1.5) - 0.5) + 0.45 * (vnoise(x / 0.6 + 3.0, y / 0.6) - 0.5) + 1.2 * (vnoise(x / 3.5 + 6.0, y / 3.5) - 0.5)
    z = FZ + 0.25 * (vnoise(x / 4.0, y / 4.0) - 0.5) + DOME[3] * max(0.0, 1.0 - d * d) ** 0.6 + 0.8 * smooth(1.0 - (d - 1.0) * DOME[2] / 3.0)
    z += rubble * smooth((1.2 - d) / 0.3)
    e = math.hypot(x - OLD[0], y - OLD[1]) / OLD[2]
    z += OLD[3] * smooth((1.0 - e) / 0.6) + 0.25 * (vnoise(x / 1.6 + 7.0, y / 1.6) - 0.5) * smooth((1.1 - e) / 0.3)
    p = math.hypot(x - POOL[0], y - POOL[1])
    half = POOL[2] * (0.85 + 0.3 * vnoise(x / 1.5 + 2.0, y / 1.5))
    open_ash = smooth((d - 1.3) / 0.3) * smooth((e - 1.2) / 0.3) * smooth((p - half - 0.6) / 1.0) * smooth((vnoise(x / 6.0 + 9.0, y / 6.0) - 0.4) / 0.2)
    z += 0.05 * math.sin(2 * math.pi * (0.8 * x + 0.6 * y + 2.5 * vnoise(x / 7.0 + 4.0, y / 7.0)) / 1.8) * open_ash
    c = channel(x, y)
    off_dome = smooth((d - 1.15) / 0.2)
    z -= 0.25 * smooth(1.0 - c / 0.9) * off_dome
    return min(z, PZ + (z - PZ) * smooth((p - half) / 1.6)), (1.0 - smooth((c - 0.35) / 0.5)) * off_dome


def site(x, y):
    """The ground at (x, y): its height in metres, and how much hard rock, scree and damp channel show there, 0 to 1."""
    dx, dy = x - CRATER[0], y - CRATER[1]
    r, t = math.hypot(dx, dy), math.atan2(dy, dx)
    h = rim(t)
    base = 0.5 + 0.4 * (vnoise(x / 10.0, y / 10.0) - 0.5)
    rs = shore(t)
    rock = scree = rill = 0.0
    if r < rs:
        zf, rill = floor_z(x, y)
        z = zf + (FZ - zf) * smooth((r - rs + 3.0) / 3.0)
    elif r < RIM_R:
        u = (r - rs) / (RIM_R - rs)
        m = sheerness(t)
        c0 = 0.3 + 0.14 * vnoise(2.2 * math.cos(t) + 8.0, 2.2 * math.sin(t))
        p = (1.0 - m) * u ** 1.2 + m * sheer(u, c0)
        sp = smooth(spur(t) / 3.0)
        p += (1.0 - (1.0 - u) ** 1.7 - p) * sp
        dz, rock = beds(u, t, m)
        zw = FZ + (base + h - FZ) * (p + dz)
        g = 0.3 + 0.7 * u ** 1.5
        cut = max(vee(t, a, w * (0.7 + 0.8 * u)) * min(d, (zw - FZ) * (1.0 - g)) * reach_of(u, u0, u1) for a, d, w, u0, u1 in GULLIES)
        ribs = vnoise(26.0 * math.cos(t) / 1.6 + r / 4.5, 26.0 * math.sin(t) / 1.6 + r / 4.5 + 7.0)
        rough = (0.9 + 0.6 * sp) * (ribs - 0.5) + (0.45 + 0.3 * sp) * (vnoise(x / 1.1 + 5.0, y / 1.1) - 0.5)
        lobe = slump(t) * smooth(1.0 - abs(u - 0.15) / 0.3)
        z = zw - cut + rough * math.sin(math.pi * u) + 1.3 * lobe * smooth(u / 0.1)
        rock = max(rock, 0.75 * sp * smooth((u - 0.15) / 0.1) * smooth((ribs - 0.35) / 0.2))
        scree = max(m * (1.0 - smooth((u - c0 + 0.03) / 0.06)), 0.6 * notch(t), lobe)
    else:
        reach = max(8.0, to_edge(t) - RIM_R - 1.0)
        f = min(1.0, (r - RIM_R) / reach)
        z = base + h * (1.0 - smooth(f)) - rills(t, r) * math.sin(math.pi * f)
    fan = fans(x, y)
    if fan > 0.0:
        fan += 0.12 * (vnoise(x / 0.7, y / 0.7) - 0.5) * smooth(fan / 0.4)
        scree = max(scree, smooth((FZ + fan - z + 0.25) / 0.35))
        z = max(z, FZ + fan)
    return z - 0.15 * smooth(1.0 - to_line(TRAIL, x, y) / 1.2), rock, scree, rill


def ground(x, y):
    return site(x, y)[0]


def forest(x, y):
    """How much of the rainforest stands here (0 to 1): low on the outer slopes at the sides and back, none on the
    front slope the trail climbs."""
    dx, dy = x - CRATER[0], y - CRATER[1]
    r = math.hypot(dx, dy)
    out = r - RIM_R + 3.0 * (vnoise(x / 7.0, y / 7.0) - 0.5)
    return smooth((out - 6.0) / 3.0) * (1.0 - smooth((-dy / max(r, 0.1) - 0.25) / 0.35))


# ------------------------------------------------------------------ the trail up the front slope and along the crest
TRAIL = [(12.0, -47.0), (9.0, -41.0), (4.0, -36.5), (6.0, -32.5), (1.5, -29.6)]
TRAIL += [(CRATER[0] + (RIM_R + 0.4) * math.cos(math.radians(a)), CRATER[1] + (RIM_R + 0.4) * math.sin(math.radians(a))) for a in (-95, -110, -125, -140)]


def paint(x, y):
    """The ground's attributes at (x, y), each 0 to 1, in the order of NAMES."""
    r, t = math.hypot(x - CRATER[0], y - CRATER[1]), math.atan2(y - CRATER[1], x - CRATER[0])
    rock, scree, rill = site(x, y)[1:]
    rs = shore(t)
    wall = smooth((r - rs + 0.6) / 1.0) * (1.0 - smooth((r - RIM_R - 0.2) / 1.0))
    patch = smooth((vnoise(x / 4.5 + 3.0, y / 4.5 + 8.0) - 0.5) / 0.14) * smooth((vnoise(x / 1.6, y / 1.6 + 4.0) - 0.3) / 0.3)
    moss = wall * patch * (1.0 - 0.7 * rock) * (1.0 - scree)
    d = math.hypot(x - DOME[0], y - DOME[1]) - DOME[2] - 2.0 - 1.2 * vnoise(x / 1.5, y / 1.5)
    dome = (1.0 - smooth(d / 1.0)) * (1.0 - wall)
    old = (1.0 - smooth((math.hypot(x - OLD[0], y - OLD[1]) - OLD[2] - 0.5) / 1.2)) * (1.0 - dome) * (1.0 - wall)
    p = math.hypot(x - POOL[0], y - POOL[1]) - POOL[2] * (0.85 + 0.3 * vnoise(x / 1.5 + 2.0, y / 1.5))
    out = r - RIM_R + 3.0 * (vnoise(x / 7.0, y / 7.0) - 0.5)
    ash = min(1.0, smooth((vnoise(x / 6.0 + 11.0, y / 6.0 + 5.0) - 0.6) / 0.1) + rills(t, r) * (1.0 - smooth((out - 7.0) / 4.0)))
    return (wall, rock * wall, scree * (1.0 - dome), moss, dome, old, 1.0 - smooth((p + 0.1) / 0.25), smooth((out - 2.5) / 3.0) * (1.0 - 0.9 * ash),
            smooth((forest(x, y) - 0.25) / 0.3), 1.0 - smooth((to_line(TRAIL, x, y) - 0.75) / 0.5), rill * (1.0 - dome))


NAMES = ('wall', 'rock', 'scree', 'moss', 'dome', 'old', 'water', 'veg', 'forest', 'trail', 'rill')


def pick(z, nz, x, y):
    """The whole top is one material, painted by its attributes."""
    return 0


def side(z, x, y):
    """The cut at the base's edge: soil over rock."""
    top = ground(x / S + PL.ox, y / S + PL.oy) * S
    return 1 if z > top - 1.2 * S else 2


land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M['lsGround'], M['lsCutSoil'], M['lsCutRock']], pick,
                   rings=300, segs=900, side=side, side_rows=6)
PAINT = [paint(v.co.x / S + PL.ox, v.co.y / S + PL.oy) for v in land.data.vertices]
for k, name in enumerate(NAMES):
    land.data.attributes.new(name, 'FLOAT', 'POINT').data.foreach_set('value', [row[k] for row in PAINT])
K = Kit(PL)

# ------------------------------------------------------------------ the dome's blocks, boulders fallen from the walls, the steam
BLOCKS = 0
while BLOCKS < 90:                           # the dome's blocks of lava: slabs and lumps, tumbled every way
    a, rr = rng.uniform(0.0, 2 * math.pi), DOME[2] * 1.2 * math.sqrt(rng.random())
    x, y = DOME[0] + rr * math.cos(a), DOME[1] + rr * math.sin(a)
    z = ground(x, y)
    role = 'rubbleDark' if rng.random() < 0.5 else 'rubble'
    if BLOCKS % 2:
        K.turned_box(role, x, y, rng.uniform(0.8, 2.2), rng.uniform(0.6, 1.4), z - 0.5, z + rng.uniform(0.3, 0.8), rng.uniform(0.0, math.pi))
    else:
        K.blob(role, x, y, z + 0.1, rng.uniform(0.5, 1.1), rng.uniform(0.5, 0.8))
    BLOCKS += 1
STONES = []
for a, w in SLUMPS:
    rs = shore(a)
    for k in range(10):
        t = a + rng.uniform(-0.6, 0.6) * w
        r = rs + rng.uniform(-1.5, 2.0) + 0.1 * k
        x, y = CRATER[0] + r * math.cos(t), CRATER[1] + r * math.sin(t)
        STONES.append((PL.p(x, y, ground(x, y) + 0.1), rng.uniform(0.4, 0.9) * S, 0.65))
blob_cloud('stones', M['lsStone'], STONES, subdivisions=2)
FRNG = random.Random(1902)
for k in range(64):                          # blocks thrown or rolled from the dome, scattered over the floor round it
    a = FRNG.uniform(0.0, 2 * math.pi)
    dist = DOME[2] * 1.15 + FRNG.expovariate(1.0 / 3.5)
    x, y = DOME[0] + dist * math.cos(a), DOME[1] + dist * math.sin(a)
    if math.hypot(x - POOL[0], y - POOL[1]) > POOL[2] + 1.0 and math.hypot(x - CRATER[0], y - CRATER[1]) < FLOOR_R - 3.0:
        size = 0.25 + 0.85 * math.exp(-(dist - DOME[2]) / 4.0) * FRNG.uniform(0.5, 1.0)
        z = ground(x, y)
        if k % 2:
            K.turned_box('stone' if k % 3 else 'rubble', x, y, 1.6 * size, size, z - 0.3, z + 0.7 * size, FRNG.uniform(0.0, math.pi))
        else:
            K.blob('rubble' if k % 3 else 'stone', x, y, z + 0.05, size, FRNG.uniform(0.5, 0.8))
SCREE = []
for fx, fy, a, h, reach in FANS:            # stones fallen down the gullies, lying on their fans
    for k in range(8):
        along, across = FRNG.uniform(0.0, 0.85) * reach, FRNG.uniform(-0.45, 0.45) * reach
        x, y = fx - along * math.cos(a) + across * math.sin(a), fy - along * math.sin(a) - across * math.cos(a)
        SCREE.append((PL.p(x, y, ground(x, y) + 0.05), FRNG.uniform(0.2, 0.45) * (1.0 + 0.1 * h) * S, 0.65))
blob_cloud('scree', M['lsStone'], SCREE, subdivisions=2)
STEAM = []
for k in range(26):
    h = 0.4 + 0.3 * k
    a = rng.uniform(0.0, 2 * math.pi)
    spread = rng.uniform(0.0, 0.8 + 0.08 * k)
    x, y = DOME[0] - 1.0 + 0.25 * h + spread * math.cos(a), DOME[1] + 0.3 * h + spread * math.sin(a)
    STEAM.append((PL.p(x, y, FZ + DOME[3] + h), (0.9 + 0.05 * k) * S, 0.85))
for k in range(8):                           # thinner wisps off the dome's flanks
    a = 2 * math.pi * k / 8 + rng.uniform(-0.3, 0.3)
    x, y = DOME[0] + 6.0 * math.cos(a), DOME[1] + 6.0 * math.sin(a)
    for j in range(3):
        STEAM.append((PL.p(x + 0.2 * j, y + 0.3 * j, ground(x, y) + 0.6 + 0.8 * j), (0.6 + 0.2 * j) * S, 0.85))
blob_cloud('steam', M['lsSteam'], STEAM, subdivisions=2).visible_shadow = False
VENTS = []
for a in (math.radians(62.0), math.radians(140.0)):  # vents steaming from the back walls
    r = shore(a) + 0.35 * (RIM_R - shore(a))
    x, y = CRATER[0] + r * math.cos(a), CRATER[1] + r * math.sin(a)
    for j in range(6):
        h = 0.5 + 0.8 * j
        VENTS.append((PL.p(x + 0.2 * h, y - 0.3 * h, ground(x, y) + h), (0.5 + 0.18 * j) * S, 0.85))
blob_cloud('ventSteam', M['lsVentSteam'], VENTS, subdivisions=2).visible_shadow = False

# ------------------------------------------------------------------ the outer slopes: dead snags in the ash, scrub, rainforest, tree ferns
SNAGS = 0
tries = 0
while SNAGS < 18 and tries < 3000:
    tries += 1
    a = rng.uniform(0.0, 2 * math.pi)
    r = RIM_R + rng.uniform(1.5, 5.0)
    x, y = CRATER[0] + r * math.cos(a), CRATER[1] + r * math.sin(a)
    if PL.r(x, y) < PL.reach - 3.0 and to_line(TRAIL, x, y) > 1.5:
        z = ground(x, y)
        h = rng.uniform(1.6, 3.0)
        lean = rng.uniform(0.0, 2 * math.pi)
        tube(f'snag{SNAGS}', M['lsSnag'], [PL.p(x, y, z - 0.2), PL.p(x + 0.15 * math.cos(lean), y + 0.15 * math.sin(lean), z + h)], 0.09 * S)
        tube(f'snagArm{SNAGS}', M['lsSnag'], [PL.p(x + 0.1 * math.cos(lean), y + 0.1 * math.sin(lean), z + 0.65 * h),
                                              PL.p(x + 0.7 * math.cos(lean + 1.2), y + 0.7 * math.sin(lean + 1.2), z + 0.85 * h)], 0.05 * S)
        SNAGS += 1
CROWNS = ([], [], [], [], [])
for gx in range(-17, 18):
    for gy in range(-17, 18):
        x, y = gx * 3.0 + rng.uniform(-1.0, 1.0), gy * 3.0 + rng.uniform(-1.0, 1.0)
        r = rng.uniform(2.0, 3.2)
        if PL.r(x, y) > PL.reach - 1.1 * r - 0.4 or forest(x, y) < 0.5 or to_line(TRAIL, x, y) < 1.6 + r:
            continue
        zt = ground(x, y) + rng.uniform(5.5, 8.5)
        CROWNS[rng.randrange(5)].append((PL.p(x, y, zt), 0.8 * r * S, 0.75))
        for j in range(4):
            a = 1.57 * j + rng.uniform(0.0, 0.9)
            CROWNS[rng.randrange(5)].append((PL.p(x + 0.65 * r * math.cos(a), y + 0.65 * r * math.sin(a), zt - 0.3 * r + rng.uniform(-0.4, 0.4)),
                                             rng.uniform(0.45, 0.62) * r * S, 0.78))
for k, crowns in enumerate(CROWNS):
    blob_cloud(f'forest{k}', LEAVES[k], crowns, subdivisions=2)
SRNG = random.Random(77)


def scrub_ok(x, y, r):
    """Room for a bush of radius r: on the outer slope below the ash, outside the forest, off the trail."""
    rr = math.hypot(x - CRATER[0], y - CRATER[1]) - RIM_R + 3.0 * (vnoise(x / 7.0, y / 7.0) - 0.5)
    return rr > 3.0 and forest(x, y) < 0.5 and PL.r(x, y) < PL.reach - r - 0.5 and to_line(TRAIL, x, y) > 1.1 + r


def gully_at(x, y):
    return rills(math.atan2(y - CRATER[1], x - CRATER[0]), math.hypot(x - CRATER[0], y - CRATER[1]))


# Tree ferns in groups down the outer slopes' gullies and in the hollows at the forest's edge.
FERNS = []
groups, tries = 0, 0
while groups < 8 and tries < 20000:
    tries += 1
    x, y = SRNG.uniform(-PL.reach, PL.reach), SRNG.uniform(-PL.reach, PL.reach)
    f = forest(x, y)
    if not ((gully_at(x, y) > 0.6 and scrub_ok(x, y, 2.5)) or (0.15 < f < 0.45 and gully_at(x, y) > 0.4)) \
            or PL.r(x, y) > PL.reach - 4.5 or to_line(TRAIL, x, y) < 2.5 or any(math.hypot(x - fx, y - fy) < 8.0 for fx, fy in FERNS):
        continue
    groups += 1
    t = math.atan2(y - CRATER[1], x - CRATER[0])
    for j in range(SRNG.randint(3, 5)):
        fx = x + 2.3 * j * math.cos(t) - SRNG.uniform(-0.8, 0.8) * math.sin(t)
        fy = y + 2.3 * j * math.sin(t) + SRNG.uniform(-0.8, 0.8) * math.cos(t)
        if PL.r(fx, fy) < PL.reach - 4.5 and to_line(TRAIL, fx, fy) > 1.8:
            FERNS.append((fx, fy))

# The scrub grows in a few big, irregular thickets, most of them down the gullies, with open grass between.
THICKETS = []
tries = 0
while len(THICKETS) < 16 and tries < 20000:
    tries += 1
    x, y = SRNG.uniform(-PL.reach, PL.reach), SRNG.uniform(-PL.reach, PL.reach)
    if scrub_ok(x, y, 3.0) and (gully_at(x, y) > 0.35 or SRNG.random() < 0.2) and all(math.hypot(x - q[0], y - q[1]) > 10.0 for q in THICKETS):
        THICKETS.append((x, y))
SCRUB = ([], [], [])
for k, (x, y) in enumerate(THICKETS):
    LOBES = []                               # each thicket three overlapping lobes, each turned its own way
    while len(LOBES) < 3:
        a = SRNG.uniform(0.0, 2 * math.pi)
        off = SRNG.uniform(2.0, 4.0) * min(1, len(LOBES))
        LOBES.append((x + off * math.cos(a), y + off * math.sin(a), SRNG.uniform(0.0, math.pi), SRNG.uniform(2.5, 4.5), SRNG.uniform(1.4, 2.6)))
    for i in range(-9, 10):
        for j in range(-9, 10):
            bx, by = x + 0.85 * i + SRNG.uniform(-0.4, 0.4), y + 0.85 * j + SRNG.uniform(-0.4, 0.4)
            edge = min((((bx - lx) * math.cos(la) + (by - ly) * math.sin(la)) / ll) ** 2 + (((by - ly) * math.cos(la) - (bx - lx) * math.sin(la)) / lw) ** 2
                       for lx, ly, la, ll, lw in LOBES)
            rad = SRNG.uniform(0.9, 1.9) * (1.0 - 0.3 * min(1.0, edge))
            lift = 0.5 * rad * (1.3 - 0.6 * min(1.0, edge)) + (0.6 if SRNG.random() < 0.12 else 0.0)
            if edge < 0.8 + 0.4 * vnoise(bx / 1.3 + 3.0 * k, by / 1.3) and scrub_ok(bx, by, rad) \
                    and all(math.hypot(bx - fx, by - fy) > 1.6 for fx, fy in FERNS):
                SCRUB[k % 3 if SRNG.random() < 0.7 else (k + 1) % 3].append((PL.p(bx, by, ground(bx, by) + lift), rad * S, 0.62))
blob_cloud('scrub', M['lsScrub'], SCRUB[0], subdivisions=2)
blob_cloud('scrubDark', M['lsScrubDark'], SCRUB[1], subdivisions=2)
blob_cloud('scrubOlive', M['lsScrubOlive'], SCRUB[2], subdivisions=2)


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
for k, (x, y) in enumerate(FERNS):
    h = rng.uniform(3.5, 6.0)
    z0 = ground(x, y)
    lean = rng.uniform(0.0, 2 * math.pi)
    top = (x + 0.5 * math.cos(lean), y + 0.5 * math.sin(lean), z0 + h)
    tube(f'fernTrunk{k}', M['lsFernTrunk'], [PL.p(x, y, z0 - 0.3), PL.p(x + 0.2 * math.cos(lean), y + 0.2 * math.sin(lean), z0 + 0.5 * h), PL.p(*top)],
         0.16 * S)
    for j in range(12):
        frond(FRONDS[j % 2], top[0], top[1], top[2], 2 * math.pi * j / 12 + k, rng.uniform(2.6, 3.4), rng.uniform(0.5, 0.9), rng.uniform(1.3, 2.0), 0.55)
finish('fernFronds', FRONDS[0], M['lsFern'], smooth_all=True)
finish('fernFrondsLight', FRONDS[1], M['lsFernLight'], smooth_all=True)

# ------------------------------------------------------------------ the summit sign on the rim; the hikers and their guide
SX, SY = 3.4, -29.4
zs = ground(SX, SY)
K.box('wood', SX - 0.9, SY - 0.06, SX - 0.78, SY + 0.06, zs - 0.2, zs + 1.6)
K.box('wood', SX + 0.78, SY - 0.06, SX + 0.9, SY + 0.06, zs - 0.2, zs + 1.6)
K.box('sign', SX - 1.0, SY - 0.1, SX + 1.0, SY - 0.02, zs + 0.9, zs + 1.5)
SPOTS = [TRAIL[5], TRAIL[6], (TRAIL[6][0] - 1.0, TRAIL[6][1] + 0.9), TRAIL[7], (TRAIL[7][0] + 0.9, TRAIL[7][1] + 0.6), (0.2, -30.0), (6.0, -33.0),
         (4.6, -36.6), (10.0, -42.5)]
K.people([(x, y, ground(x, y)) for x, y in SPOTS], PL.people_scale(1.3), seed=2021)

K.build({'wood': M['lsWood'], 'sign': M['lsSign'], 'rubble': M['lsRubble'], 'rubbleDark': M['lsRubbleDark'], 'stone': M['lsStone']})

R_TURN = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

bpy.context.scene.cycles.transparent_max_bounces = 64     # the steam's many translucent layers, so none goes black
render('la-soufriere-svg')
