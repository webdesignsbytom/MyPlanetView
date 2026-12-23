# Dakhla Bay in the high-quality look (hq.py, parts.py), laid out in metres: the calm lagoon of Dakhla
# filling the front of the tile, clear and turquoise, pale over its sand flats and deepening to a
# stronger blue-green; across it the far shore, a beach running up to golden dunes, their steep slip
# faces turned to the sea and their crests sharp. Out in the lagoon Dragon Island, a crescent dune of
# white sand ringed by pale shallows. Kitesurfers ride across the water under arched kites in blue,
# yellow, teal, lime and white, each with a little wake. On the left, oyster farm racks stand in rows in
# the shallows with two farmers wading among them; on the headland behind them a desert camp of white
# bell tents round a long Saharan tent, and a white 4x4 on the beach, its tracks behind it in the sand.
# The water is cut clean at the tile's edge; the land runs out low to the edge all round.
# Run: blender -b --factory-startup -P dakhla.py -- dakhla-1024.png 1024 dakhla.blend [samples]
import os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise

setup(base=False)
rng = random.Random(2371)
PL = Plan(0.012, origin=(0.0, 0.0))
S = PL.S
R_EDGE = 1.495                                                         # the water's section at the tile's edge (units)
BED = -2.9                                                             # the deepest the lagoon goes
ISLAND = (32.0, -8.0)                                                  # Dragon Island's middle (s, d)
CAMP = (-64.0, 18.0)
WIND = (0.2, -0.98)                                                    # the way the wind blows, off the land towards the camera


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def nz(a, b, c):
    return noise.noise(Vector((a, b, c)))


def st(x, y):
    """Across the picture (s) and back from the camera (d)."""
    return x * 0.848 - y * 0.53, x * 0.53 + y * 0.848


def xy(s, d):
    return s * 0.848 + d * 0.53, -s * 0.53 + d * 0.848


A_S = math.atan2(-0.53, 0.848)                                         # the s direction as an angle on the tile


# ------------------------------------------------------------------ materials
def water():
    """The lagoon: crystal clear, pale turquoise over the sand, deepening to a stronger blue-green."""
    mat = material('dkWater', '#c8f2ea', 0.08, bump=0.06, bump_scale=0.5 / S, transmission=1.0)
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
    vol.inputs['Color'].default_value = lin('#22b4b4')
    vol.inputs['Density'].default_value = 0.42 / S
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
    return mat


def water_cut():
    """The lagoon in section at the tile's edge: matte, blue-green darkening with depth; from within, the
    water going on beyond the edge; no shadow cast."""
    mat = material('dkWaterCut', '#1c6e78', 0.7)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Specular IOR Level'].default_value = 0.1
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G + BED * S
    span.inputs['From Max'].default_value = G
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#103f46')
    ramp.color_ramp.elements[1].color = lin('#1f6c74')
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    beyond = n.new('ShaderNodeBsdfDiffuse')
    beyond.inputs['Color'].default_value = lin('#103f46')
    face = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Backfacing'], face.inputs[0])
    l.new(bsdf.outputs[0], face.inputs[1])
    l.new(beyond.outputs[0], face.inputs[2])
    through = n.new('ShaderNodeBsdfTransparent')
    top = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], top.inputs[0])
    l.new(face.outputs[0], top.inputs[1])
    l.new(through.outputs[0], top.inputs[2])
    l.new(top.outputs[0], n['Material Output'].inputs['Surface'])
    return mat


def seabed():
    """The sand under the water: pale and rippled, greying a little as it deepens."""
    mat = material('dkBed', '#efe3c3', 0.9)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    coord = n.new('ShaderNodeTexCoord').outputs['Object']
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord, sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = G + BED * S
    span.inputs['From Max'].default_value = G
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#b4b49c')
    ramp.color_ramp.elements[1].color = lin('#f2e6c6')
    ramp.color_ramp.elements[1].position = 0.85
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    wave = n.new('ShaderNodeTexWave')                                  # sand ripples
    wave.inputs['Scale'].default_value = 1.0 / (1.2 * S)
    wave.inputs['Distortion'].default_value = 4.0
    wave.inputs['Detail Scale'].default_value = 1.5
    l.new(coord, wave.inputs['Vector'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.2
    l.new(wave.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return mat


def sand(name, base, dark, ripple):
    """Dry sand, its colour drifting a little, wind ripples on it."""
    mat = material(name, base, 0.95, vary=dark, vary_scale=1.0 / (12.0 * S))
    n, l = mat.node_tree.nodes, mat.node_tree.links
    wave = n.new('ShaderNodeTexWave')
    wave.inputs['Scale'].default_value = 1.0 / (0.8 * S)
    wave.inputs['Distortion'].default_value = 3.0
    wave.inputs['Detail Scale'].default_value = 1.2
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], wave.inputs['Vector'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = ripple
    l.new(wave.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return mat


M['dkWater'] = water()
M['dkWaterCut'] = water_cut()
M['dkBed'] = seabed()
M['dkSand'] = sand('dkSand', '#e8d2a2', '#e0c894', 0.12)
M['dkWet'] = material('dkWet', '#cdb68c', 0.5, vary='#c4ab80', vary_scale=1.0 / (4.0 * S), coat=0.2)
M['dkDune'] = sand('dkDune', '#ddb06c', '#d4a462', 0.15)
M['dkWhite'] = sand('dkWhite', '#f4f0e6', '#ece6d8', 0.1)
M['dkTrack'] = material('dkTrack', '#cfb586', 0.95)
M['dkCut'] = material('dkCut', '#cfae78', 0.95, vary='#c4a26c', vary_scale=1.0 / (3.0 * S))
M['dkCutWet'] = material('dkCutWet', '#a8936f', 0.95, vary='#9d8865', vary_scale=1.0 / (3.0 * S))
M['dkFoam'] = material('dkFoam', '#f6faf9', 0.6)
M['dkCanvas'] = material('dkCanvas', '#f5f2ea', 0.85, vary='#ece8de', vary_scale=1.0 / (2.0 * S))
M['dkDoorway'] = material('dkDoorway', '#4b4038', 0.9)
M['dkPole'] = material('dkPole', '#8a7458', 0.8)
M['dkRug'] = material('dkRug', '#3f5f8a', 0.9)
M['dkCar'] = material('dkCar', '#f1f0eb', 0.35, coat=0.5)
M['dkGlass'] = material('dkGlass', '#2c3a44', 0.1, coat=0.7)
M['dkTyre'] = material('dkTyre', '#2b2a29', 0.8)
M['dkRack'] = material('dkRack', '#3a3d3e', 0.7, metallic=0.3)
M['dkPost'] = material('dkPost', '#7a6a55', 0.85)
M['dkBag'] = material('dkBag', '#2e3634', 0.9, bump=0.5, bump_scale=1.0 / (0.15 * S))
M['dkLine'] = material('dkLine', '#3c3c42', 0.6)
M['dkStrut'] = material('dkStrut', '#2f3136', 0.5)
KITES = [material('dkKiteBlue', '#2f74c6', 0.5, coat=0.3), material('dkKiteYellow', '#f2c32e', 0.5, coat=0.3),
         material('dkKiteTeal', '#1ca9a0', 0.5, coat=0.3), material('dkKiteLime', '#9fd13a', 0.5, coat=0.3),
         material('dkKiteWhite', '#f5f5f1', 0.5, coat=0.3)]
BOARDS = [material('dkBoardW', '#f5f5f0', 0.4, coat=0.4), material('dkBoardB', '#2a5f9e', 0.4, coat=0.4)]


# ------------------------------------------------------------------ the land: the far shore and its headland, the dunes behind; the lagoon's bed and Dragon Island
def shore_d(s):
    """Where the far shore's waterline runs, d at s; the headland on the left reaching out into the lagoon."""
    return (34.0 + 0.1 * s + 6.0 * nz(s * 0.018, 0.3, 1.0) + 3.0 * nz(s * 0.05, 0.7, 1.2)
            - 22.0 * math.exp(-((s - CAMP[0]) / 24.0) ** 2))


def rim_fall(s, d):
    """1 well inside the tile, falling to 0 at its edge."""
    return 1.0 - smooth((math.hypot(*xy(s, d)) - (PL.reach - 24.0)) / 20.0)


def dunes(s, d):
    """Transverse dunes across the wind: gentle windward backs rising to sharp brinks, steep slip faces
    turned downwind to the sea; their crests wandering, their heights changing along them and dune to dune."""
    u = WIND[0] * s + WIND[1] * d
    v = -WIND[1] * s + WIND[0] * d
    u += 7.0 * nz(v * 0.025, 0.5, 4.0) + 3.0 * nz(v * 0.07, 0.5, 4.2)
    ph = u / 32.0
    k = math.floor(ph)
    f = ph - k
    h = 7.5 * max(0.3, 0.6 + 0.5 * nz(v * 0.03, k * 1.37, 4.5))
    fc = 0.68
    if f < fc:
        return h * math.sin(0.5 * math.pi * f / fc) ** 1.5
    return h * (1.0 - (f - fc) / (1.0 - fc)) ** 1.25


def camp_flat(s, d):
    """0 on the camp's ground, levelled; 1 away from it."""
    return smooth((math.hypot(s - CAMP[0], d - CAMP[1]) - 18.0) / 14.0)


def island(s, d):
    """Dragon Island: a crescent dune of white sand, its horns trailing downwind, the steep slip face in their arms."""
    a = s - ISLAND[0]
    b = -(d - ISLAND[1])                                               # downwind
    ra = 21.0
    rb = 15.0 if b < 0.0 else 8.0 + 9.0 * (a / ra) ** 2
    body = 1.0 - (a / ra) ** 2 - (b / rb) ** 2
    if body <= 0.0:
        return 0.0
    z = 6.5 * body ** 0.7 * (1.0 + 0.08 * nz(s * 0.1, d * 0.1, 5.0))
    c = math.hypot(a / 13.5, (b - 7.5) / 8.5)
    if c < 1.0:
        z = max(0.0, z - 3.0 * 6.5 * (1.0 - c))
    return z


def island_q(s, d):
    """How far out from Dragon Island, 1 at its edge."""
    return math.hypot((s - ISLAND[0]) / 21.0, (d - ISLAND[1]) / 14.0)


def H(s, d):
    e = d - shore_d(s)
    if e < 0.0:
        bed = -0.3 - 2.3 * smooth(-e / 38.0) + 0.35 * nz(s * 0.035, d * 0.035, 2.0) * smooth(-e / 10.0)
        bed = max(bed, -0.25 - 2.2 * smooth((island_q(s, d) - 1.0) / 1.6))  # the pale shallows round the island
        bed = min(bed, -0.15 - 0.05 * smooth(-e / 3.0))
        return bed + island(s, d)
    return (-0.3 + 1.6 * smooth(e / 12.0) + 0.1 * nz(s * 0.2, d * 0.2, 2.5)
            + dunes(s, d) * smooth((e - 9.0) / 16.0) * rim_fall(s, d) * camp_flat(s, d))


def g(x, y):
    return H(*st(x, y))


# ------------------------------------------------------------------ the 4x4's tracks along the beach
def track_d(s):
    return shore_d(s) + 7.0 + 2.5 * math.sin(s * 0.035)


CAR = (-24.0, track_d(-24.0))                                          # where the 4x4 stands, heading along its tracks
HX, HY = xy(1.0, (track_d(-23.0) - track_d(-25.0)) / 2.0)
CAR_A = math.atan2(HY, HX)


def on_track(s, d):
    """The 4x4's two wheel tracks, from where it came along the beach behind it."""
    if not CAR[0] - 70.0 < s < CAR[0] - 2.5:
        return False
    off = abs(d - track_d(s))
    return abs(off - 0.85) < 0.3


KINDS = ['bed', 'sand', 'wet', 'dune', 'white', 'track', 'cut', 'cutWet']
MATS = [M['dkBed'], M['dkSand'], M['dkWet'], M['dkDune'], M['dkWhite'], M['dkTrack'], M['dkCut'], M['dkCutWet']]


def pick(z, nzv, x, y):
    s, d = st(x / S, y / S)
    zm = z / S
    if island(s, d) > 0.3 and zm > -0.1:
        return KINDS.index('white')
    if zm < -0.06:
        return KINDS.index('bed')
    e = d - shore_d(s)
    if e < 2.5 + 0.8 * nz(s * 0.1, 0.5, 6.0) and zm < 0.45:
        return KINDS.index('wet')
    if on_track(s, d):
        return KINDS.index('track')
    if e > 13.0 + 4.0 * nz(s * 0.04, d * 0.04, 6.2) and camp_flat(s, d) > 0.5:
        return KINDS.index('dune')
    return KINDS.index('sand')


def rim_side(z, x, y):
    return KINDS.index('cut' if z / S > -0.3 else 'cutWet')


ground_tile(lambda x, y: g(x / S, y / S) * S, MATS, pick, rings=380, segs=1300, side=rim_side, side_rows=6)
K = Kit(PL)


# ------------------------------------------------------------------ the lagoon's surface, level right to the tile's edge and cut clean there
def sea():
    """The water: its surface level to the tile's edge where the lagoon meets it, and there its section down
    to the bottom; where the land meets the edge the surface stops just inside it, hidden under the sand."""
    ns = 720
    rm = R_EDGE / S
    inner = (PLINTH_R - 0.012) / S - 1.0
    bm = bmesh.new()
    wet = []
    for k in range(ns):
        t = 2 * math.pi * k / ns
        wet.append(H(*st((PLINTH_R - 0.012) / S * math.cos(t), (PLINTH_R - 0.012) / S * math.sin(t))) < 0.05)
    out = [rm if w else inner for w in wet]
    rings = [[bm.verts.new(PL.p(f * out[k] * math.cos(2 * math.pi * k / ns), f * out[k] * math.sin(2 * math.pi * k / ns), 0.0)) for k in range(ns)]
             for f in (0.25, 0.5, 0.75, 1.0)]
    centre = bm.verts.new(PL.p(0.0, 0.0, 0.0))
    for k in range(ns):
        bm.faces.new((centre, rings[0][k], rings[0][(k + 1) % ns]))
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(ns):
            bm.faces.new((a[k], b[k], b[(k + 1) % ns], a[(k + 1) % ns]))
    edge = rings[-1]
    foot = [bm.verts.new(PL.p(out[k] * math.cos(2 * math.pi * k / ns), out[k] * math.sin(2 * math.pi * k / ns), BED - 0.1)) for k in range(ns)]
    for k in range(ns):
        bm.faces.new((edge[k], foot[k], foot[(k + 1) % ns], edge[(k + 1) % ns])).material_index = 1
    bm.faces.new(list(reversed(foot))).material_index = 1
    multi('lagoon', bm, [M['dkWater'], M['dkWaterCut']], smooth=False)


sea()


# ------------------------------------------------------------------ kitesurfers: a rider on a board with a little wake, the kite arched over the water downwind
def wake(name, s0, d0, heading, length):
    """A thin trail of white water behind a board, narrowing and fading out behind it."""
    bm = bmesh.new()
    left, right = [], []
    n = 14
    for i in range(n + 1):
        t = i / n
        bend = 0.08 * t * t * length
        ps = s0 - math.cos(heading) * t * length - math.sin(heading) * bend
        pd = d0 - math.sin(heading) * t * length + math.cos(heading) * bend
        w = 0.55 * (1.0 - t) + 0.05
        nx, ny = -math.sin(heading), math.cos(heading)
        left.append(bm.verts.new(PL.p(*xy(ps + nx * w, pd + ny * w), 0.04)))
        right.append(bm.verts.new(PL.p(*xy(ps - nx * w, pd - ny * w), 0.04)))
    for i in range(n):
        bm.faces.new((left[i], right[i], right[i + 1], left[i + 1]))
    finish(name, bm, M['dkFoam'])


def kite(name, mat, rs, rd, side, rise, line):
    """A leading-edge kite: an arched canopy, a C across the wind with its tips bent down towards the rider,
    its fat leading edge tube and struts dark; flying downwind of the rider at (rs, rd), `side` metres off
    to one side, its lines `line` long rising at `rise` radians; the lines down to the rider's bar."""
    hands = Vector((rs, rd, 1.6))
    centre = hands + line * Vector((0.0, -math.cos(rise), math.sin(rise))) + Vector((side, 0.0, 0.0))
    up = (centre - hands).normalized()                                 # the lines pull along this
    across = Vector((1.0, 0.0, 0.0))
    across = (across - up * across.dot(up)).normalized()
    chord = up.cross(across).normalized()                              # leading edge to trailing edge
    if chord.y > 0.0:
        chord = -chord
    rk, phi0, c0 = 8.0, 1.1, 3.6
    cols = 24

    def at(phi, t):
        c = c0 * (1.0 - 0.55 * (phi / phi0) ** 2)
        q = centre + rk * math.sin(phi) * across + rk * (math.cos(phi) - 1.0) * up + (t - 0.5) * c * chord + 0.09 * c * (1.0 - (2.0 * t - 1.0) ** 2) * up
        return q

    def p(q):
        return PL.p(*xy(q.x, q.y), q.z)

    bm = bmesh.new()
    grid = [[bm.verts.new(p(at(phi0 * (2.0 * i / cols - 1.0), j / 4))) for j in range(5)] for i in range(cols + 1)]
    for i in range(cols):
        for j in range(4):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    finish(name, bm, mat)
    tube(name + 'Edge', M['dkStrut'], [p(at(phi0 * (2.0 * i / cols - 1.0), 0.02)) for i in range(cols + 1)], 0.28 * S, resolution=2)
    for i in (-0.66, -0.33, 0.0, 0.33, 0.66):
        tube(name + f'Strut{i}', M['dkStrut'], [p(at(phi0 * i, 0.02)), p(at(phi0 * i, 0.55))], 0.12 * S, resolution=1)
    for sgn in (-1.0, 1.0):
        bar_end = hands + Vector((0.3 * sgn, 0.0, 0.0))
        for t in (0.0, 0.85):
            tube(name + f'Line{sgn}{t}', M['dkLine'], [p(at(sgn * phi0, t)), p(bar_end)], 0.05 * S, resolution=1)
    tube(name + 'Bar', M['dkStrut'], [p(hands + Vector((-0.3, 0.0, 0.0))), p(hands + Vector((0.3, 0.0, 0.0)))], 0.05 * S, resolution=1)


RIDERS = []
for k, (rs, rd, heading, side, rise) in enumerate(((-38.0, -44.0, 0.15, -3.0, 0.9), (16.0, -66.0, math.pi - 0.1, 4.0, 0.8),
                                                    (78.0, -30.0, 0.05, 2.0, 0.95), (-4.0, 14.0, math.pi + 0.12, -4.0, 0.85),
                                                    (55.0, -84.0, math.pi - 0.2, 3.0, 0.88))):
    kite(f'kite{k}', KITES[k], rs, rd, side, rise, 21.0)
    wake(f'wake{k}', rs, rd, heading, 11.0)
    K.turned_box('board' + str(k % 2), *xy(rs, rd), 1.5, 0.45, 0.02, 0.1, A_S + heading)
    RIDERS.append((*xy(rs, rd), 0.1))


# ------------------------------------------------------------------ Dragon Island needs nothing more; the oyster racks in the shallows off the headland
def rack(s0, d0, length):
    """An oyster table: a dark mesh bag laid along a low steel trestle, its posts down into the sand."""
    x, y = xy(s0, d0)
    a = A_S + math.pi / 2
    K.turned_box('rack', x, y, 1.5, length, 0.05, 0.12, a)
    for t in range(int(length // 2.5) + 1):
        u = -length / 2 + t * length / (int(length // 2.5))
        for v in (-0.65, 0.65):
            ps, pd = s0 + v, d0 + u
            K.turned_box('post', *xy(ps, pd), 0.12, 0.12, H(ps, pd) - 0.2, 0.12, a)
    for t in range(int(length // 1.2)):
        u = -length / 2 + 0.6 + t * 1.2
        K.blob('bag', *xy(s0 + rng.uniform(-0.1, 0.1), d0 + u), 0.26, 0.62, 0.45)


for row in range(5):
    for col in range(3):
        rack(-104.0 + 4.0 * row + rng.uniform(-0.3, 0.3), -18.0 + 11.0 * col + rng.uniform(-0.6, 0.6), 9.0)
FARMERS = [(*xy(fs, fd), H(fs, fd)) for fs, fd in ((-96.0, -2.5), (-90.5, 10.0))]


# ------------------------------------------------------------------ the desert camp on the headland: white bell tents round a long Saharan tent
def bell_tent(s0, d0, r):
    """A white bell tent: a low round wall, a cone of canvas up to its pole, the doorway turned to the lagoon."""
    x, y = xy(s0, d0)
    z0 = H(s0, d0)
    lathe(f'tent{s0:.0f}{d0:.0f}', M['dkCanvas'], [(pr * S, pz * S) for pr, pz in ((r, -0.2), (r, 1.2), (r * 0.98, 1.3), (0.22 * r, 3.7 * r / 2.6), (0.04, 3.9 * r / 2.6))],
          PL.p(x, y, z0), segs=36)
    face = math.atan2(-0.98, 0.2)                                      # the doorway towards the lagoon
    ds, dd = math.cos(face), math.sin(face)
    K.turned_box('doorway', *xy(s0 + ds * (r - 0.05), d0 + dd * (r - 0.05)), 1.0, 0.16, z0 - 0.1, z0 + 1.35, A_S + face + math.pi / 2)
    K.turned_box('pole', *xy(s0, d0), 0.08, 0.08, z0 + 3.6 * r / 2.6, z0 + 4.4 * r / 2.6, 0.0)


def khaima(s0, d0):
    """The long Saharan tent: low walls of white canvas under a ridged roof drawn up on poles."""
    x, y = xy(s0, d0)
    z0 = H(s0, d0)
    a = A_S
    K.turned_box('canvas', x, y, 11.0, 5.5, z0 - 0.2, z0 + 1.5, a)
    bm = K.bm('canvas')
    ca, sa = math.cos(a), math.sin(a)

    def corner(u, v, z):
        return bm.verts.new(PL.p(x + u * ca - v * sa, y + u * sa + v * ca, z))

    eaves = [corner(u, v, z0 + 1.5) for u, v in ((-5.6, -2.85), (5.6, -2.85), (5.6, 2.85), (-5.6, 2.85))]
    ridge = [corner(-3.8, 0.0, z0 + 3.4), corner(3.8, 0.0, z0 + 3.4)]
    for f in ((eaves[0], eaves[1], ridge[1], ridge[0]), (eaves[2], eaves[3], ridge[0], ridge[1]), (eaves[1], eaves[2], ridge[1]), (eaves[3], eaves[0], ridge[0])):
        bm.faces.new(f)
    K.turned_box('doorway', *xy(s0, d0 - 2.78), 2.4, 0.12, z0 - 0.1, z0 + 1.3, a)
    K.turned_box('rug', *xy(s0, d0 - 4.6), 4.0, 2.6, z0 - 0.1, z0 + 0.06, a)


khaima(CAMP[0], CAMP[1] + 3.0)
for k in range(8):
    t = math.pi * (0.1 + 0.8 * k / 7)
    bell_tent(CAMP[0] + 15.0 * math.cos(t) + rng.uniform(-1.0, 1.0), CAMP[1] + 1.0 + 11.0 * math.sin(t) * 0.8 - 6.0 + rng.uniform(-1.0, 1.0),
              rng.uniform(2.3, 2.7))
CAMPERS = [(*xy(CAMP[0] - 3.0, CAMP[1] - 4.5), H(CAMP[0] - 3.0, CAMP[1] - 4.5)), (*xy(CAMP[0] + 2.5, CAMP[1] - 5.5), H(CAMP[0] + 2.5, CAMP[1] - 5.5)),
           (*xy(CAMP[0] + 8.0, CAMP[1] - 9.0), H(CAMP[0] + 8.0, CAMP[1] - 9.0)), (*xy(CAMP[0] - 10.0, CAMP[1] - 11.0), H(CAMP[0] - 10.0, CAMP[1] - 11.0))]


# ------------------------------------------------------------------ the white 4x4 on the beach
def four_by_four(s0, d0, a):
    """A white 4x4: its body and bonnet, the cabin's dark glass under a white roof, a roof rack, the spare
    wheel on the back, four fat tyres."""
    x, y = xy(s0, d0)
    z0 = H(s0, d0)
    ca, sa = math.cos(a), math.sin(a)

    def at(u, v):
        return x + u * ca - v * sa, y + u * sa + v * ca

    K.turned_box('car', x, y, 4.8, 1.9, z0 + 0.45, z0 + 1.3, a)
    K.turned_box('glass', *at(-0.35, 0.0), 2.9, 1.8, z0 + 1.3, z0 + 1.95, a)
    K.turned_box('car', *at(-0.35, 0.0), 3.0, 1.86, z0 + 1.95, z0 + 2.08, a)
    K.turned_box('rack', *at(-0.45, 0.0), 2.4, 1.6, z0 + 2.08, z0 + 2.22, a)
    K.turned_box('car', *at(1.75, 0.0), 1.3, 1.86, z0 + 1.3, z0 + 1.38, a)
    for u in (-1.5, 1.55):
        for v in (-0.88, 0.88):
            wx, wy = at(u, v)
            cylinder(f'tyre{u}{v}', M['dkTyre'], 0.42 * S, 0.32 * S, (0.0, 0.0, -0.16 * S), segs=20,
                     matrix=Matrix.Translation(PL.p(wx, wy, z0 + 0.4)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    sx, sy = at(-2.55, 0.0)
    cylinder('spare', M['dkTyre'], 0.38 * S, 0.26 * S, (0.0, 0.0, -0.13 * S), segs=20,
             matrix=Matrix.Translation(PL.p(sx, sy, z0 + 1.0)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y'))


four_by_four(CAR[0], CAR[1], CAR_A)
DRIVERS = [(*xy(CAR[0] + 1.0, CAR[1] - 2.2), H(CAR[0] + 1.0, CAR[1] - 2.2)), (*xy(CAR[0] + 2.6, CAR[1] - 2.6), H(CAR[0] + 2.6, CAR[1] - 2.6))]

K.build({'board0': BOARDS[0], 'board1': BOARDS[1], 'rack': M['dkRack'], 'post': M['dkPost'], 'bag': M['dkBag'], 'doorway': M['dkDoorway'],
         'pole': M['dkPole'], 'canvas': M['dkCanvas'], 'rug': M['dkRug'], 'car': M['dkCar'], 'glass': M['dkGlass']})
K.people(RIDERS + FARMERS + CAMPERS + DRIVERS, PL.people_scale(1.5), seed=2371)
render('dakhla')
