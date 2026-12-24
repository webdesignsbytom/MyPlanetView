# Mont Choungui, Mayotte, in the high-quality look (hq.py, parts.py), laid out in metres: the steep volcanic peak as
# a museum model, filling the middle and back of the tile. Its forested flanks are pushed out in spurs and cut by
# gullies; the forest climbs them in groups of rounded crowns, with clearings, thinning to scrub below the summit's
# horn of bare rock: faceted faces, ledges with tufts of green, cracks, jutting crags and a slightly irregular point,
# a lesser point on its shoulder. A forested ridge runs away behind it to both sides. At its foot a village of small
# houses with tin roofs, a mango tree and coconut palms, and ylang-ylang trees in rows; a beach runs along the front,
# a fringing mangrove standing in the water at its west end. The lagoon in front is clear and turquoise over sand and
# soft patches of coral; a galawa, the island's outrigger canoe, is out fishing, another drawn up on the beach, and a
# green turtle swims just under the surface.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P mont-choungui.py -- mont-choungui-1024.png 1024 mont-choungui.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.03, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(594)
PEAK = (0.0, 18.0)                           # the summit's middle
TOP_H = 61.0                                 # the summit's height before its ledges cut into it, metres
BODY_H, BODY_R = 34.0, 36.0                  # the body under the horn: the height of its rounded shoulders, and their foot's radius
# The horn's faces: the way each faces (degrees), its slope, and how far below the top it passes the summit's middle.
FACES = [(-98.0, 3.3, 0.0), (-71.0, 3.0, 1.6), (-52.0, 3.2, 0.4), (-24.0, 3.5, 2.2), (-8.0, 3.4, 0.2), (38.0, 3.1, 0.9), (92.0, 2.9, 0.3),
         (139.0, 2.8, 0.0), (178.0, 3.0, 0.6), (-142.0, 3.2, 0.5), (-121.0, 3.0, 1.9)]
FACE_DIRS = [(math.cos(math.radians(a)), math.sin(math.radians(a)), slope, off) for a, slope, off in FACES]
SECOND = (-4.0, 20.5, 52.0)                  # the lesser point on the horn's shoulder: where, and its height
SECOND_DIRS = [(f[0], f[1], f[2] + 0.3) for f in FACE_DIRS]
LEDGES = [(37.0, 2.5, 0.3), (42.0, 2.2, 2.1), (47.0, 2.0, 4.0), (52.0, 1.6, 5.3)]   # the horn's ledges: height, width, the seed of where they run
CRACKS = [(-118.0, 0.1, 1.2), (-70.0, 0.09, 1.0), (-30.0, 0.1, 1.1), (60.0, 0.1, 1.0)]   # cracks down the horn: the way, half-width, depth
SPURS = [(-158.0, 0.30, 0.50, 0.3), (-81.0, 0.2, 0.42, -0.25), (-36.0, 0.26, 0.45, 0.2), (14.0, 0.24, 0.5, -0.2), (66.0, 0.3, 0.55, 0.25),
         (121.0, 0.22, 0.5, -0.15), (171.0, 0.28, 0.5, 0.2)]   # the flanks' spurs: the way, how far they push out, half-width, curl
GULLIES = [(-121.0, 3.4, 0.16, 0.25), (-58.0, 3.0, 0.13, -0.1), (-11.0, 2.6, 0.12, 0.1), (40.0, 2.4, 0.13, 0.0), (94.0, 2.8, 0.14, 0.1),
           (146.0, 2.6, 0.13, -0.1), (-178.0, 2.2, 0.12, 0.15)]   # the gullies between them: the way, depth, half-width, curl
RIDGE = [(-56.0, 34.0), (-36.0, 30.0), (-18.0, 25.0), (-5.0, 19.0), (6.0, 20.0), (21.0, 26.0), (38.0, 31.0), (56.0, 35.0)]
MANGROVE_X = -26.0                           # the mangrove stands in the water west of here
TURTLE = (-5.0, -38.0)
# The village's houses: middle, width, depth, walls and tin roof.
HOUSES = [(-29.0, -18.5, 5.5, 4.5, 'wallWhite', 'tinGrey'), (-21.5, -19.0, 6.0, 4.5, 'wallOchre', 'tinBlue'),
          (-14.5, -18.5, 5.0, 4.0, 'wallBlue', 'tinGrey'), (-5.5, -16.5, 6.0, 4.5, 'wallGreen', 'tinBrown'),
          (-26.0, -12.5, 5.0, 4.0, 'wallSand', 'tinGreen'), (-18.5, -13.0, 6.0, 4.5, 'wallWhite', 'tinBrown'),
          (-7.5, -12.0, 5.0, 4.0, 'wallOchre', 'tinBlue')]
ROWS = (-15.5, -11.5, -7.5, -3.5)            # the ylang-ylang rows, along y, from x 12 to 38
PATHS = [[(-11.0, -24.5), (-11.5, -19.5), (-11.0, -13.5), (-12.0, -8.0)], [(9.5, -20.0), (9.5, -11.5), (10.0, -1.0)]]
R_EDGE = 1.495                               # the water's section at the base's edge (units)
ZB = -2.8                                    # the section's foot, metres, below the lagoon's floor everywhere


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


def to_line(pts, x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


# ------------------------------------------------------------------ materials
def mix_in(mat, fac, colour):
    """Mixes `colour` (a hex) into the material's colour by the socket `fac`."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    base_ = n['Principled BSDF'].inputs['Base Color']
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    l.new(fac, m.inputs['Factor'])
    l.new(base_.links[0].from_socket, m.inputs[6])
    m.inputs[7].default_value = lin(colour)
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


def upness(mat):
    """How nearly the surface faces up, 0 to 1."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Normal'], sep.inputs[0])
    return sep.outputs['Z']


def one(mat):
    node = mat.node_tree.nodes.new('ShaderNodeValue')
    node.outputs[0].default_value = 1.0
    return node.outputs[0]


def weathered(mat, rock):
    """Weathers the rock where `rock` says: dark rain streaks down its steep faces, paler lichen in patches, and green
    tufts where a ledge lies flat."""
    up = upness(mat)
    mix_in(mat, times(mat, rock, ranged(mat, noise(mat, 1.6, 1.0, 3.0), 0.5, 0.66, 0.55)), '#69655e')
    mix_in(mat, times(mat, times(mat, rock, ranged(mat, up, 0.55, 0.25, 1.0)), ranged(mat, noise(mat, 0.7, 7.0, 2.0), 0.46, 0.62, 0.75)), '#4f4c47')
    mix_in(mat, times(mat, rock, ranged(mat, noise(mat, 2.6, 1.0, 3.0), 0.58, 0.7, 0.5)), '#a5a196')
    mix_in(mat, times(mat, times(mat, rock, ranged(mat, up, 0.72, 0.86, 1.0)), ranged(mat, noise(mat, 0.9, 1.0, 3.0), 0.4, 0.55, 0.85)), '#66773f')


def ground_mat():
    """The ground, painted by its attributes and blending at their edges: the grass of the lowland and the clearings;
    the scrubby ground below the horn ('upper'); the forest floor ('forest'); bare rock ('rock'); the bare earth along
    the ylang-ylang rows ('soil'); the paths ('path'); the beach ('sand'); under the lagoon its pale sand ('sea'), the
    coral ('coral'), the mangrove's mud ('mud') and the blue of the deeper water ('deep')."""
    mat = material('mcGround', '#6f9a45', 0.95, vary='#668f40', vary_scale=8, bump=0.35, bump_scale=250)
    mix_in(mat, ranged(mat, noise(mat, 7.0, 1.0, 2.0), 0.5, 0.66, 0.45), '#82a650')
    mix_in(mat, ranged(mat, noise(mat, 3.5, 1.0, 3.0), 0.52, 0.66, 0.4), '#5a8038')
    upper = attribute(mat, 'upper')
    mix_in(mat, upper, '#8a8a58')
    mix_in(mat, times(mat, upper, ranged(mat, noise(mat, 2.2, 1.0, 3.0), 0.48, 0.64, 0.7)), '#6c7a44')
    mix_in(mat, attribute(mat, 'forest'), '#3d5a2c')
    rock = attribute(mat, 'rock')
    mix_in(mat, rock, '#7f7b73')
    weathered(mat, rock)
    mix_in(mat, attribute(mat, 'soil'), '#8c7a5a')
    mix_in(mat, attribute(mat, 'path'), '#cdbb93')
    sand = attribute(mat, 'sand')
    mix_in(mat, sand, '#e3d5ae')
    mix_in(mat, times(mat, sand, ranged(mat, noise(mat, 2.0, 1.0, 3.0), 0.5, 0.66, 0.5)), '#d4c398')
    mix_in(mat, attribute(mat, 'sea'), '#e6dcbb')
    mix_in(mat, attribute(mat, 'deep'), '#3a8fae')
    coral = attribute(mat, 'coral')
    mix_in(mat, coral, '#f0e6c6')
    mix_in(mat, times(mat, coral, ranged(mat, noise(mat, 2.4, 1.0, 3.0), 0.45, 0.62, 0.8)), '#cfd6a8')
    mix_in(mat, times(mat, coral, ranged(mat, noise(mat, 1.1, 1.0, 3.0), 0.55, 0.7, 0.6)), '#e2cfa4')
    mix_in(mat, attribute(mat, 'mud'), '#6f6450')
    return cavity(mat, 0.04, 0.55)


def water():
    """The lagoon: clear, refracting, its colour deepening the farther light goes through it; shadows pass."""
    mat = material('mcSea', '#f4fcfb', 0.02, bump=0.05, bump_scale=60, transmission=1.0)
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
    vol.inputs['Color'].default_value = lin('#22b5c2')
    vol.inputs['Density'].default_value = 9.0
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
    return mat


def water_cut():
    """The lagoon in section at the base's edge, as in a museum model: a flat matte turquoise, darker with depth;
    seen from inside, the lagoon going on beyond the edge; no shadow cast."""
    mat = material('mcWaterCut', '#2a93a6', 0.8)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    n['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.1
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = PL.p(0.0, 0.0, -2.2).z
    span.inputs['From Max'].default_value = PL.p(0.0, 0.0, 0.0).z
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#1f7489')
    ramp.color_ramp.elements[1].color = lin('#2e9eaf')
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    beyond = n.new('ShaderNodeBsdfDiffuse')
    beyond.inputs['Color'].default_value = lin('#1f7489')
    face = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Backfacing'], face.inputs[0])
    l.new(n['Principled BSDF'].outputs[0], face.inputs[1])
    l.new(beyond.outputs[0], face.inputs[2])
    through = n.new('ShaderNodeBsdfTransparent')
    top = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], top.inputs[0])
    l.new(face.outputs[0], top.inputs[1])
    l.new(through.outputs[0], top.inputs[2])
    l.new(top.outputs[0], n['Material Output'].inputs['Surface'])
    return mat


def tin(name, colour):
    """Corrugated tin: its ridges running down the roof's slopes, a little weathered."""
    mat = material(name, colour, 0.45, vary=colour, vary_scale=40, metallic=0.35)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    wave = n.new('ShaderNodeTexWave')
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'X'
    wave.inputs['Scale'].default_value = 1.0 / (0.16 * S)
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], wave.inputs['Vector'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.35
    bump.inputs['Distance'].default_value = 0.02 * S
    l.new(wave.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    mix_in(mat, ranged(mat, noise(mat, 1.5, 1.0, 3.0), 0.55, 0.72, 0.5), '#8a7560')
    return mat


M['mcGround'] = ground_mat()
M['mcCutSoil'] = material('mcCutSoil', '#6b5c4b', 0.95, vary='#615345', vary_scale=6, bump=0.4, bump_scale=200)
M['mcCutRock'] = material('mcCutRock', '#5a5550', 0.9, vary='#514c48', vary_scale=6, bump=0.5, bump_scale=120)
M['mcSea'] = water()
M['mcWaterCut'] = water_cut()
M['mcFoam'] = material('mcFoam', '#f2f5f4', 0.6, vary='#e6ecea', vary_scale=40)
M['mcRock'] = material('mcRock', '#7f7b73', 0.9, vary='#77736c', vary_scale=12, bump=0.6, bump_scale=150)
weathered(M['mcRock'], one(M['mcRock']))
M['mcRock'] = cavity(M['mcRock'], 0.03, 0.45)
WALLS = {'wallWhite': '#ebe6da', 'wallOchre': '#dcc287', 'wallBlue': '#b6ccd4', 'wallGreen': '#c6d6ae', 'wallSand': '#d8bf95'}
for role, c in WALLS.items():
    M['mc' + role] = cavity(material('mc' + role, c, 0.85, vary=c, vary_scale=30, bump=0.3, bump_scale=400), 0.03, 0.45)
    mix_in(M['mc' + role], ranged(M['mc' + role], noise(M['mc' + role], 1.5, 0.5, 3.0), 0.55, 0.72, 0.3), '#a39b8c')
TINS = {'tinGrey': '#a3a8aa', 'tinBlue': '#4f7894', 'tinGreen': '#5b7d5a', 'tinBrown': '#7d6650'}
for role, c in TINS.items():
    M['mc' + role] = tin('mc' + role, c)
M['mcTrim'] = material('mcTrim', '#efebe2', 0.7)
M['mcShutter'] = material('mcShutter', '#3f6f78', 0.6, vary='#386570', vary_scale=40)
M['mcDoor'] = material('mcDoor', '#5d4632', 0.7, vary='#55402e', vary_scale=40)
M['mcHull'] = cavity(material('mcHull', '#6e5238', 0.75, vary='#634a33', vary_scale=60, bump=0.3, bump_scale=600), 0.02, 0.5)
M['mcWood'] = material('mcWood', '#8a6d4c', 0.8, vary='#7d6245', vary_scale=60)
M['mcShell'] = cavity(material('mcShell', '#6b5a3a', 0.5, vary='#857048', vary_scale=150, coat=0.3), 0.02, 0.5)
M['mcSkin'] = material('mcSkin', '#8e8f72', 0.6, vary='#7f8066', vary_scale=200)
M['mcBark'] = material('mcBark', '#6e6152', 0.9, vary='#62574a', vary_scale=60)
M['mcRoot'] = material('mcRoot', '#5e5244', 0.9, vary='#54493d', vary_scale=60)
M['mcPalmTrunk'] = cavity(material('mcPalmTrunk', '#7d6a55', 0.9, vary='#6f5d4a', vary_scale=200, bump=0.8, bump_scale=900), 0.02, 0.5)
M['mcPalm'] = material('mcPalm', '#4f8a34', 0.7, vary='#5c983b', vary_scale=40, sss=0.1)
M['mcPalmLight'] = material('mcPalmLight', '#6c9c3d', 0.7, vary='#79a845', vary_scale=40, sss=0.1)
M['mcYlang'] = material('mcYlang', '#6f8f3a', 0.8, vary='#668536', vary_scale=20, bump=0.4, bump_scale=150, sss=0.05)
M['mcYlangLight'] = material('mcYlangLight', '#86a043', 0.8, vary='#7c963e', vary_scale=20, bump=0.4, bump_scale=150, sss=0.05)
M['mcMangrove'] = material('mcMangrove', '#2f5a34', 0.8, vary='#2a5230', vary_scale=20, bump=0.5, bump_scale=120, sss=0.05)
M['mcMangroveLight'] = material('mcMangroveLight', '#3d6d3a', 0.8, vary='#376434', vary_scale=20, bump=0.5, bump_scale=120, sss=0.05)
M['mcMango'] = material('mcMango', '#2c5a2a', 0.8, vary='#275126', vary_scale=20, bump=0.5, bump_scale=120, sss=0.05)
M['mcShrub'] = material('mcShrub', '#6a8a3e', 0.9, vary='#617f39', vary_scale=10, bump=0.5, bump_scale=200)
M['mcShrubDark'] = material('mcShrubDark', '#4d6e35', 0.9, vary='#47662f', vary_scale=10, bump=0.5, bump_scale=200)
M['mcTuft'] = material('mcTuft', '#7c9343', 0.9, vary='#718a3c', vary_scale=10, bump=0.5, bump_scale=200)
LEAVES = []
for k, (c, v) in enumerate((('#2f6b2e', '#2a6229'), ('#3f7d32', '#38732d'), ('#2a5c33', '#25542e'), ('#4f8a3a', '#468033'), ('#356f3d', '#2f6637'))):
    LEAVES.append(material(f'mcLeaf{k}', c, 0.8, vary=v, vary_scale=20, bump=0.5, bump_scale=120, sss=0.05))


# ------------------------------------------------------------------ the ground: the mountain, the coastal flat, the beach, the lagoon's floor
def shore(x):
    """Where the beach meets the lagoon, y at x."""
    return -24.0 + 0.08 * x + 1.4 * math.sin(x / 9.0 + 1.0) + (vnoise(x / 5.0, 2.0) - 0.5)


def body(x, y):
    """The mountain's body under its horn: steep flanks pushed out along spurs and cut by gullies, both curling a
    little as they run down, ribbed and rough."""
    dx, dy = x - PEAK[0], y - PEAK[1]
    d, th = math.hypot(dx, dy), math.atan2(dy, dx)
    u0 = d / BODY_R
    spur = sum(s * smooth(1.0 - ang(th, math.radians(a) + c * u0) / w) ** 0.8 for a, s, w, c in SPURS)
    u = min(1.0, u0 / (1.0 + spur))
    z = BODY_H * (1.0 - u) ** 1.6 * (1.0 + 1.6 * u)
    z -= smooth((u0 - 0.2) / 0.12) * smooth((1.0 - u0) / 0.35) * sum(depth * smooth(1.0 - ang(th, math.radians(a) + c * u0) / w)
                                                                     for a, depth, w, c in GULLIES)
    ribs = 1.4 * (vnoise(6.0 * math.cos(th) + d / 12.0, 6.0 * math.sin(th) - d / 15.0) - 0.5) + 0.9 * (vnoise(x / 3.2, y / 3.2) - 0.5)
    return max(0.0, z + ribs * (1.0 - u) * smooth((u0 - 0.12) / 0.1))


def horn(x, y):
    """The summit's horn of bare rock: tilted faces meeting at its point and at a lesser point on its shoulder,
    broken by ledges that run partway round, by cracks down its faces and by jointing."""
    ax, ay = PEAK
    z = max(min(TOP_H - off - slope * ((x - ax) * c + (y - ay) * s) for c, s, slope, off in FACE_DIRS),
            min(SECOND[2] - slope * ((x - SECOND[0]) * c + (y - SECOND[1]) * s) for c, s, slope in SECOND_DIRS))
    th = math.atan2(y - ay, x - ax)
    for h, b, seed in LEDGES:
        run = smooth((vnoise(1.7 * math.cos(th) + seed, 1.7 * math.sin(th) + seed) - 0.38) / 0.2)
        hk = h + 0.09 * (x - ax) - 0.05 * (y - ay) + 1.4 * (vnoise(x / 5.0 + seed, y / 5.0) - 0.5)
        z -= 0.8 * b * run * smooth((z - hk) / b)
    for a, w, depth in CRACKS:
        z -= depth * smooth(1.0 - ang(th, math.radians(a)) / w) * smooth((z - 33.0) / 3.0)
    joints = vnoise(7.0 * math.cos(th) + z / 6.0, 7.0 * math.sin(th))
    return z + 1.6 * (vnoise(x / 4.0, y / 4.0) - 0.5) + 0.9 * (vnoise(x / 1.5, y / 1.5) - 0.5) + 1.2 * (joints - 0.5)


def ridge(x, y):
    """The forested ridge the peak stands on, running away behind it to both sides."""
    near = smooth(1.0 - to_line(RIDGE, x, y) / 17.0)
    return max(0.0, (25.0 - 0.24 * abs(x)) * (0.85 + 0.3 * vnoise(x / 9.0, y / 9.0)) * near ** 1.2 + 1.5 * (vnoise(x / 4.0, y / 4.0) - 0.5) * near)


def relief(x, y):
    """The mountain at (x, y): (its height, how far the horn's rock stands out there, 0 to 1)."""
    b, h = body(x, y), horn(x, y)
    return (max(b, h) ** 4 + ridge(x, y) ** 4) ** 0.25, smooth(h - b)


def site(x, y):
    """The ground at (x, y): (height, beach sand, lagoon floor, depth, coral, mud, horn, distance inland). The
    mountain rises from the coastal flat a few metres behind the beach; out in the lagoon the coral stands in soft
    patches a little above the sand; everything above a metre rounds down to the edge."""
    t = y - shore(x)
    mz = smooth((MANGROVE_X - x) / 5.0)
    rr = math.hypot(x, y)
    if t >= 0.0:
        m, hd = relief(x, y)
        z = 0.35 + 0.9 * smooth(t / 4.0) + 0.02 * max(0.0, t - 4.0) + m * smooth((t - 6.0) / 12.0)
        sand, sea, deep, coral = (1.0 - smooth((t - 3.5) / 1.0)) * (1.0 - mz), 0.0, 0.0, 0.0
        mud = (1.0 - smooth((t - 2.0) / 1.5)) * mz
    else:
        hd = 0.0
        floor = 0.35 - 2.3 * smooth(-t / 10.0)
        flat = 0.35 - 1.6 * smooth(-t / 10.0)
        patch = vnoise(x / 6.0 + 3.0, y / 4.5) + 0.35 * vnoise(x / 2.2, y / 2.2)
        coral = smooth((patch - 0.78) / 0.14) * smooth((-t - 3.0) / 3.0) * (1.0 - smooth((-t - 20.0) / 3.0)) * (1.0 - mz) \
            * smooth((math.hypot(x - TURTLE[0], y - TURTLE[1]) - 5.0) / 1.5)
        z = floor + (flat - floor) * mz + coral * (0.45 + 0.35 * vnoise(x / 1.3, y / 1.3)) + 0.12 * (vnoise(x / 3.0, y / 3.0) - 0.5)
        sand, sea, deep = 0.0, 1.0, max(0.85 * smooth((-z - 1.0) / 1.2), smooth((rr - PL.reach + 1.0) / 0.4))
        mud = mz * (1.0 - smooth((-t - 9.0) / 3.0))
    if z > 1.0:
        z = 1.0 + (z - 1.0) * (0.12 + 0.88 * smooth((PL.reach - rr) / 11.0))
    return z, sand, sea, deep, coral, mud, hd, t


def ground(x, y):
    return site(x, y)[0]


def plantation(x, y):
    """The ylang-ylang plantation's ground, 0 to 1."""
    return smooth((x - 10.0) / 1.5) * smooth((40.0 - x) / 1.5) * smooth((y + 18.0) / 1.5) * smooth((-1.5 - y) / 1.5)


def village(x, y):
    return smooth((-2.0 - x) / 2.0) * smooth((x + 33.0) / 2.0) * smooth((-8.0 - y) / 2.0)


def cover(x, y, z, hd, t):
    """How much forest and how much scrub stand here, each 0 to 1: forest over the lowland and up the flanks, open
    in clearings, thinning to scrub below the horn; none on the beach, in the village or the plantation."""
    tl = 28.5 + 4.0 * (vnoise(x / 8.0 + 2.0, y / 8.0) - 0.5)
    land = smooth((t - 8.0) / 2.0) * (1.0 - plantation(x, y)) * (1.0 - village(x, y))
    clear = smooth((vnoise(x / 10.0 + 7.0, y / 10.0 + 3.0) - 0.27) / 0.06)
    forest = land * clear * (1.0 - smooth((z - tl) / 2.5)) * (1.0 - hd)
    scrub = land * smooth((z - tl + 2.0) / 2.5) * (1.0 - smooth((z - tl - 7.0) / 3.0)) * (1.0 - 0.6 * hd)
    return forest, scrub


def paint(x, y, nz):
    """The ground's attributes at (x, y), each 0 to 1, in the order of NAMES; nz is how nearly the ground faces up."""
    z, sand, sea, deep, coral, mud, hd, t = site(x, y)
    forest, scrub = cover(x, y, z, hd, t)
    outcrop = smooth((0.35 - nz) / 0.1) * smooth((z - 22.0) / 3.0) * smooth((vnoise(x / 4.0, y / 4.0) - 0.55) / 0.1)
    rock = max(hd, outcrop * smooth((PL.reach - 1.0 - math.hypot(x, y)) / 0.5))
    row = min(abs(y - r) for r in ROWS)
    soil = plantation(x, y) * (1.0 - smooth((row - 0.9) / 0.4))
    path = 1.0 - smooth((min(to_line(p, x, y) for p in PATHS) - 0.6) / 0.4)
    return (scrub * (1.0 - rock), smooth((forest - 0.25) / 0.3) * (1.0 - rock), rock, soil * (1.0 - sea), path * (1.0 - sea), sand, sea, coral,
            mud, deep)


NAMES = ('upper', 'forest', 'rock', 'soil', 'path', 'sand', 'sea', 'coral', 'mud', 'deep')


def pick(z, nz, x, y):
    """The whole top is one material, painted by its attributes."""
    return 0


def side(z, x, y):
    """The cut at the base's edge: soil over rock."""
    return 1 if z > ground(x / S + PL.ox, y / S + PL.oy) * S - 1.2 * S else 2


land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M['mcGround'], M['mcCutSoil'], M['mcCutRock']], pick,
                   rings=300, segs=900, side=side, side_rows=6)
PAINT = [paint(v.co.x / S + PL.ox, v.co.y / S + PL.oy, v.normal.z) for v in land.data.vertices]
for k, name in enumerate(NAMES):
    land.data.attributes.new(name, 'FLOAT', 'POINT').data.foreach_set('value', [row[k] for row in PAINT])
K = Kit(PL)


# ------------------------------------------------------------------ the lagoon, in section at the edge, and the little surf on the beach
def lagoon():
    """The lagoon: its surface level right to the base's edge, and there its matte section down below the floor, a
    crisp square corner between the two."""
    ns = 720
    rm = R_EDGE / S
    bm = bmesh.new()
    rings = [[bm.verts.new(PL.p(rr * math.cos(2 * math.pi * k / ns), rr * math.sin(2 * math.pi * k / ns), 0.0)) for k in range(ns)]
             for rr in (rm * 0.25, rm * 0.5, rm * 0.75, rm)]
    centre = bm.verts.new(PL.p(0.0, 0.0, 0.0))
    for k in range(ns):
        bm.faces.new((centre, rings[0][k], rings[0][(k + 1) % ns]))
    for a, b in zip(rings, rings[1:]):
        for k in range(ns):
            bm.faces.new((a[k], b[k], b[(k + 1) % ns], a[(k + 1) % ns]))
    edge = rings[-1]
    foot = [bm.verts.new(PL.p(rm * math.cos(2 * math.pi * k / ns), rm * math.sin(2 * math.pi * k / ns), ZB)) for k in range(ns)]
    for k in range(ns):
        bm.faces.new((edge[k], foot[k], foot[(k + 1) % ns], edge[(k + 1) % ns])).material_index = 1
    bm.faces.new(list(reversed(foot))).material_index = 1
    multi('lagoon', bm, [M['mcSea'], M['mcWaterCut']], smooth=False)


lagoon()
FOAM = []
x = MANGROVE_X + 3.0
while x < PL.reach:
    y = shore(x) - 0.5 + rng.uniform(-0.2, 0.2)
    if PL.r(x, y) < PL.reach - 1.0:
        FOAM.append((PL.p(x, y, 0.02), rng.uniform(0.35, 0.6) * S, 0.2))
    x += 1.0
blob_cloud('foam', M['mcFoam'], FOAM, subdivisions=2)


# ------------------------------------------------------------------ the horn's crags: its point, buttresses jutting from its faces, blocks fallen below
def crag(bm_, x, y, z, w, d, h, a, lean):
    """A block of the summit's rock, its faces flat: the hull of points scattered through a box w by d by h that
    tapers and leans (lean: how far it moves along a per metre up), turned to a."""
    ca, sa = math.cos(a), math.sin(a)
    verts = []
    while len(verts) < 16:
        f = rng.random()
        u = rng.uniform(-0.5, 0.5) * w * (1.0 - 0.45 * f) + lean * f * h
        v = rng.uniform(-0.5, 0.5) * d * (1.0 - 0.45 * f)
        verts.append(bm_.verts.new(PL.p(x + u * ca - v * sa, y + u * sa + v * ca, z + f * h)))
    hull = bmesh.ops.convex_hull(bm_, input=verts)
    spare = dict.fromkeys(g for g in hull['geom_interior'] + hull['geom_unused'] if isinstance(g, bmesh.types.BMVert))
    bmesh.ops.delete(bm_, geom=list(spare), context='VERTS')


def on_mountain(a, zt):
    """The point on the mountain's face, in the way a (radians) from the summit, where it stands zt metres high."""
    d = 0.5
    while d < 30.0 and ground(PEAK[0] + d * math.cos(a), PEAK[1] + d * math.sin(a)) > zt:
        d += 0.25
    return PEAK[0] + d * math.cos(a), PEAK[1] + d * math.sin(a)


CRAGS = bmesh.new()
crag(CRAGS, PEAK[0] + 0.3, PEAK[1] - 0.2, TOP_H - 3.0, 2.6, 2.2, 5.0, 0.4, 0.12)
crag(CRAGS, PEAK[0] - 1.2, PEAK[1] + 0.8, TOP_H - 4.5, 2.0, 1.8, 4.0, 1.3, -0.15)
crag(CRAGS, SECOND[0], SECOND[1], SECOND[2] - 2.5, 2.0, 1.8, 3.6, 0.9, 0.1)
placed = 0
while placed < 24:                           # buttresses jutting from the horn's faces, most on the faces seen from the sea
    placed += 1
    a = math.radians(rng.uniform(-200.0, 20.0))
    zt = rng.uniform(33.0, 55.0)
    h = rng.uniform(4.0, 6.5) * (1.0 - 0.35 * (zt - 33.0) / 22.0)
    x, y = on_mountain(a, zt)
    crag(CRAGS, x - 0.6 * math.cos(a), y - 0.6 * math.sin(a), zt - 0.4 * h, 0.5 * h, 0.65 * h, h, a, -0.2)
fallen = 0
while fallen < 14:                           # blocks fallen to the horn's foot, among the scrub
    fallen += 1
    a = math.radians(rng.uniform(-175.0, -5.0))
    x, y = on_mountain(a, rng.uniform(28.0, 32.0))
    s_ = rng.uniform(0.8, 1.8)
    crag(CRAGS, x, y, ground(x, y) - 0.3, s_, 0.8 * s_, 0.8 * s_, rng.uniform(0.0, math.pi), 0.0)
finish('crags', CRAGS, M['mcRock'], smooth_sides=False)

# ------------------------------------------------------------------ tufts of green on the horn's ledges, scrub below it
TUFTS = []
tries = 0
while len(TUFTS) < 80 and tries < 4000:
    tries += 1
    a, d = rng.uniform(0.0, 2 * math.pi), math.sqrt(rng.random()) * 11.0
    x, y = PEAK[0] + d * math.cos(a), PEAK[1] + d * math.sin(a)
    z = ground(x, y)
    if z > 34.0 and math.hypot(ground(x + 0.3, y) - ground(x - 0.3, y), ground(x, y + 0.3) - ground(x, y - 0.3)) < 0.55:
        r = rng.uniform(0.3, 0.6)
        TUFTS.append((PL.p(x, y, z + 0.2 * r), r * S, 0.65))
blob_cloud('tufts', M['mcTuft'], TUFTS, subdivisions=2)
SCRUB = ([], [])
for gx in range(-9, 10):                     # scrub in clumps, open ground between them
    for gy in range(-9, 10):
        x, y = PEAK[0] + gx * 2.6 + rng.uniform(-1.0, 1.0), PEAK[1] + gy * 2.6 + rng.uniform(-1.0, 1.0)
        here = site(x, y)
        if cover(x, y, here[0], here[6], here[7])[1] * (1.0 - smooth((here[0] - 33.0) / 6.0)) < rng.uniform(0.3, 0.95):
            continue
        tone = rng.randrange(2)
        left = rng.randint(3, 5)
        while left > 0:
            left -= 1
            bx, by, r = x + rng.uniform(-1.3, 1.3), y + rng.uniform(-1.3, 1.3), rng.uniform(0.5, 1.1)
            SCRUB[tone].append((PL.p(bx, by, ground(bx, by) + 0.3 * r), r * S, 0.7))
blob_cloud('scrub', M['mcShrub'], SCRUB[0], subdivisions=2)
blob_cloud('scrubDark', M['mcShrubDark'], SCRUB[1], subdivisions=2)

# ------------------------------------------------------------------ the forest: smooth crowns of many sizes, toned in groups, with clearings between
CROWNS = ([], [], [], [], [])
for gx in range(-17, 18):
    for gy in range(-9, 18):
        x, y = gx * 3.0 + rng.uniform(-1.1, 1.1), gy * 3.0 + rng.uniform(-1.1, 1.1)
        r = rng.uniform(3.2, 4.0) if rng.random() < 0.12 else rng.uniform(1.6, 2.8)
        here = site(x, y)
        if PL.r(x, y) > PL.reach - 1.35 * r - 0.3 or cover(x, y, here[0], here[6], here[7])[0] < rng.uniform(0.35, 0.65):
            continue
        z = here[0]
        r *= 1.0 - 0.15 * smooth((z - 20.0) / 8.0)
        zt = z + 0.75 * r + rng.uniform(0.6, 1.4)
        tone = min(4, int(5.0 * vnoise(x / 12.0 + 11.0, y / 12.0))) if rng.random() < 0.75 else rng.randrange(5)
        CROWNS[tone].append((PL.p(x, y, zt), r * S, 0.72))
        if rng.random() < 0.45:
            a = rng.uniform(0.0, 2 * math.pi)
            CROWNS[tone].append((PL.p(x + 0.55 * r * math.cos(a), y + 0.55 * r * math.sin(a), zt - 0.25 * r), rng.uniform(0.6, 0.75) * r * S, 0.75))
        K.box('bark', x - 0.15, y - 0.15, x + 0.15, y + 0.15, z - 0.3, zt - 0.5 * r)
for k, crowns in enumerate(CROWNS):
    blob_cloud(f'forest{k}', LEAVES[k], crowns, subdivisions=2)


# ------------------------------------------------------------------ the village: small houses with tin roofs, a mango tree
def house(k, cx, cy, w, d, wall, roof):
    """A small house: its walls, a door and shuttered windows, and a tin roof, hipped or gabled."""
    z0 = min(ground(cx + u, cy + v) for u in (-w / 2, w / 2) for v in (-d / 2, d / 2))
    top = z0 + 2.9
    K.box(wall, cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2, z0 - 0.6, top)
    K.box('door', cx - 0.5, cy - d / 2 - 0.06, cx + 0.5, cy - d / 2, z0, z0 + 2.0)
    for sx in (-1.0, 1.0):
        K.window(cx + sx * w / 4 + sx * 0.4, cy - d / 2, z0 + 1.0, 0.8, 0.9, 0.0, -1.0, 'rect', frame='trim', glass='shutter', sill=False, bars=False,
                 depth=0.12)
        K.window(cx + sx * w / 2, cy, z0 + 1.0, 0.8, 0.9, sx, 0.0, 'rect', frame='trim', glass='shutter', sill=False, bars=False, depth=0.12)
    K.window(cx, cy + d / 2, z0 + 1.0, 0.8, 0.9, 0.0, 1.0, 'rect', frame='trim', glass='shutter', sill=False, bars=False, depth=0.12)
    if k % 2:
        hip_roof(f'roof{k}', M['mc' + roof], *PL.xy(cx, cy), PL.p(0.0, 0.0, top).z, w * S, d * S, 1.3 * S, over=0.4 * S)
    else:
        K.prism_x(roof, cx - w / 2 - 0.35, cx + w / 2 + 0.35, [(cy - d / 2 - 0.4, top), (cy + d / 2 + 0.4, top), (cy, top + 1.4)])


for k, spec in enumerate(HOUSES):
    house(k, *spec)
MANGO = []
x, y = -13.0, -9.5
zt = ground(x, y) + 5.5
tube('mangoTrunk', M['mcBark'], [PL.p(x, y, ground(x, y) - 0.3), PL.p(x + 0.3, y, zt - 1.0)], 0.3 * S)
MANGO.append((PL.p(x, y, zt), 3.0 * S, 0.8))
for j in range(7):
    a = 2 * math.pi * j / 7 + rng.uniform(-0.3, 0.3)
    MANGO.append((PL.p(x + 2.6 * math.cos(a), y + 2.6 * math.sin(a), zt - 0.8 + rng.uniform(-0.3, 0.4)), rng.uniform(1.6, 2.1) * S, 0.8))
blob_cloud('mango', M['mcMango'], MANGO, subdivisions=2)

# ------------------------------------------------------------------ the ylang-ylang trees in their rows: short, pruned, their branches drooping
YLANG = ([], [])
TREES = []
for row in ROWS:
    x = 12.0
    while x < 39.0:
        tx, ty = x + rng.uniform(-0.3, 0.3), row + rng.uniform(-0.3, 0.3)
        if PL.r(tx, ty) < PL.reach - 3.0:
            z = ground(tx, ty)
            tube(f'ylangTrunk{len(TREES)}', M['mcBark'], [PL.p(tx, ty, z - 0.2), PL.p(tx, ty, z + 2.0)], 0.13 * S)
            TREES.append((tx, ty))
            YLANG[0].append((PL.p(tx, ty, z + 2.4), 1.3 * S, 0.55))
            for j in range(6):
                a = 2 * math.pi * j / 6 + rng.uniform(-0.3, 0.3)
                YLANG[j % 2].append((PL.p(tx + 1.2 * math.cos(a), ty + 1.2 * math.sin(a), z + 1.75), rng.uniform(0.7, 0.95) * S, 0.7))
        x += 3.6
blob_cloud('ylang', M['mcYlang'], YLANG[0], subdivisions=2)
blob_cloud('ylangLight', M['mcYlangLight'], YLANG[1], subdivisions=2)


# ------------------------------------------------------------------ coconut palms along the beach and in the village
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


def clear_of_houses(x, y, gap):
    return all(abs(x - h[0]) > h[2] / 2 + gap or abs(y - h[1]) > h[3] / 2 + gap for h in HOUSES)


PALMS = [(-23.5, -15.0), (-9.5, -15.5), (-1.5, -16.0)]
tries = 0
while len(PALMS) < 17 and tries < 6000:
    tries += 1
    x = rng.uniform(MANGROVE_X, PL.reach)
    y = shore(x) + rng.uniform(1.8, 4.0)
    if PL.r(x, y) < PL.reach - 4.0 and clear_of_houses(x, y, 2.0) and all(math.hypot(x - px, y - py) > 4.5 for px, py in PALMS) \
            and min(to_line(p, x, y) for p in PATHS) > 1.5:
        PALMS.append((x, y))
FRONDS = [bmesh.new(), bmesh.new()]
for k, (x, y) in enumerate(PALMS):
    h = rng.uniform(6.0, 8.5)
    z0 = ground(x, y)
    lean = -math.pi / 2 + rng.uniform(-0.7, 0.7)
    top = (x + 1.2 * math.cos(lean), y + 1.2 * math.sin(lean), z0 + h)
    tube(f'palmTrunk{k}', M['mcPalmTrunk'], [PL.p(x, y, z0 - 0.3), PL.p(x + 0.5 * math.cos(lean), y + 0.5 * math.sin(lean), z0 + 0.55 * h), PL.p(*top)],
         0.16 * S)
    for j in range(10):
        frond(FRONDS[j % 2], top[0], top[1], top[2], 2 * math.pi * j / 10 + k, rng.uniform(3.0, 3.8), rng.uniform(0.4, 0.7), rng.uniform(1.8, 2.6), 0.45)
finish('palmFronds', FRONDS[0], M['mcPalm'], smooth_all=True)
finish('palmFrondsLight', FRONDS[1], M['mcPalmLight'], smooth_all=True)

# ------------------------------------------------------------------ the mangrove: trees on arching prop roots, standing in the water
MANGROVE = ([], [])
STANDS = []
tries = 0
while len(STANDS) < 20 and tries < 6000:
    tries += 1
    x = rng.uniform(-PL.reach, MANGROVE_X)
    y = shore(x) - rng.uniform(0.5, 7.0)
    if PL.r(x, y) < PL.reach - 3.0 and all(math.hypot(x - sx_, y - sy_) > 3.2 for sx_, sy_ in STANDS):
        STANDS.append((x, y))
for k, (x, y) in enumerate(STANDS):
    zb = ground(x, y)
    tube(f'mangroveTrunk{k}', M['mcRoot'], [PL.p(x, y, zb + 0.9), PL.p(x, y, zb + 2.8)], 0.12 * S)
    for j in range(6):
        a = 2 * math.pi * j / 6 + rng.uniform(-0.3, 0.3)
        tube(f'mangroveRoot{k}_{j}', M['mcRoot'], [PL.p(x + 1.3 * math.cos(a), y + 1.3 * math.sin(a), zb - 0.2),
                                                    PL.p(x + 0.85 * math.cos(a), y + 0.85 * math.sin(a), zb + 0.9),
                                                    PL.p(x + 0.15 * math.cos(a), y + 0.15 * math.sin(a), zb + 1.2)], 0.05 * S)
    zt = zb + 3.4
    MANGROVE[0].append((PL.p(x, y, zt), 1.8 * S, 0.7))
    for j in range(5):
        a = 2 * math.pi * j / 5 + rng.uniform(-0.4, 0.4)
        MANGROVE[j % 2].append((PL.p(x + 1.4 * math.cos(a), y + 1.4 * math.sin(a), zt - 0.4 + rng.uniform(-0.2, 0.3)), rng.uniform(1.1, 1.4) * S, 0.72))
blob_cloud('mangrove', M['mcMangrove'], MANGROVE[0], subdivisions=2)
blob_cloud('mangroveLight', M['mcMangroveLight'], MANGROVE[1], subdivisions=2)


# ------------------------------------------------------------------ two galawas, one out fishing, one drawn up on the beach
def galawa(name, bx, by, zw, a):
    """A galawa, drawn 1.4 times its size like the people: a narrow dugout hull, its ends rising, with a float on an
    outrigger either side."""
    ca, sa = math.cos(a), math.sin(a)

    def at(u, v, z):
        return PL.p(bx + 1.4 * (u * ca - v * sa), by + 1.4 * (u * sa + v * ca), zw + 1.4 * (z - zw))

    rings = []
    for i in range(15):
        s = i / 14
        f = math.sin(math.pi * min(max(s, 0.03), 0.97))
        w, h = 0.36 * f ** 0.55 + 0.02, 0.42 * f ** 0.4 + 0.03
        zg = zw + 0.3 + 0.25 * (2 * s - 1) ** 4
        u = (s - 0.5) * 6.0
        outer = [(-w * math.cos(math.pi * k / 6), zg - h * math.sin(math.pi * k / 6)) for k in range(7)]
        inner = [(-(w - 0.05) * math.cos(math.pi * k / 6), zg - (h - 0.06) * math.sin(math.pi * k / 6)) for k in range(6, -1, -1)]
        rings.append([at(u, v, z) for v, z in outer + inner])
    loft(name, M['mcHull'], rings, cap=True, smooth=False)
    for k, u in enumerate((-1.0, 1.0)):
        tube(f'{name}Boom{k}', M['mcWood'], [at(u, -2.3, zw + 0.45), at(u, 2.3, zw + 0.45)], 0.05 * S)
        for j, v in enumerate((-2.3, 2.3)):
            tube(f'{name}Strut{k}{j}', M['mcWood'], [at(u, v, zw + 0.45), at(u, v, zw + 0.1)], 0.035 * S)
    for j, v in enumerate((-2.3, 2.3)):
        tube(f'{name}Float{j}', M['mcWood'], [at(-1.6, v, zw + 0.08), at(-0.8, v, zw + 0.1), at(0.8, v, zw + 0.1), at(1.6, v, zw + 0.08)], 0.11 * S)


BOAT = (16.0, -33.0)
galawa('galawa', BOAT[0], BOAT[1], -0.05, 0.35)
BEACHED = (4.0, shore(4.0) + 2.2)
galawa('galawaBeached', BEACHED[0], BEACHED[1], ground(*BEACHED) + 0.1, 1.2)


# ------------------------------------------------------------------ a green turtle swimming just under the surface
def turtle(x, y, z, a, size):
    """A green turtle, `size` times its true size: its domed shell, head and four flippers, the front ones long."""
    m = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(a, 4, 'Z')
    prof = [(1.0, 0.0), (0.96, 0.12), (0.82, 0.26), (0.55, 0.36), (0.25, 0.41), (0.0, 0.42)]
    lathe('turtleShell', M['mcShell'], [(r * size * S, h * size * S) for r, h in prof], (0.0, 0.0, 0.0), segs=12, matrix=m, sy=0.8)
    ca, sa = math.cos(a), math.sin(a)
    K.blob('skin', x + 1.15 * size * ca, y + 1.15 * size * sa, z + 0.05 * size, 0.3 * size, 0.75)
    for u, v, turn, length, width in ((0.35, 0.95, 2.0, 0.75, 0.22), (0.35, -0.95, -2.0, 0.75, 0.22), (-0.8, 0.5, 2.6, 0.35, 0.16),
                                      (-0.8, -0.5, -2.6, 0.35, 0.16)):
        fx, fy = x + size * (u * ca - v * sa), y + size * (u * sa + v * ca)
        mf = Matrix.Translation(PL.p(fx, fy, z + 0.04 * size)) @ Matrix.Rotation(a + turn, 4, 'Z') @ Matrix.Translation((0.6 * length * size * S, 0.0, 0.0))
        lathe(f'turtleFlipper{u}{v}', M['mcSkin'], [(S, 0.0), (S, 0.04 * size * S), (0.0, 0.06 * size * S)], (0.0, 0.0, 0.0), segs=16, matrix=mf,
              sx=length * size, sy=width * size)


turtle(TURTLE[0], TURTLE[1], -1.2, 0.4, 2.5)

# ------------------------------------------------------------------ people: the fisher in the galawa, villagers, a picker in the rows
SPOTS = [(BOAT[0], BOAT[1], 0.05)]
SPOTS += [(x, y, ground(x, y)) for x, y in ((BEACHED[0] - 2.0, BEACHED[1] + 1.2), (BEACHED[0] + 1.5, BEACHED[1] + 1.6), (BEACHED[0] - 0.5, BEACHED[1] + 2.4),
                                             (-11.3, -16.5), (-17.0, -16.0), (-25.0, -22.0), (23.5, -9.5))]
K.people(SPOTS, PL.people_scale(1.4), seed=976)

K.build({'trim': M['mcTrim'], 'shutter': M['mcShutter'], 'door': M['mcDoor'], 'skin': M['mcSkin'], 'bark': M['mcBark'],
         **{role: M['mc' + role] for role in WALLS}, **{role: M['mc' + role] for role in TINS}})

R_TURN = Matrix.Rotation(math.radians(-15.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('mont-choungui')
