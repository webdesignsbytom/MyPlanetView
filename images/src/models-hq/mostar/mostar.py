# The Old Bridge of Mostar in the high-quality look (hq.py, parts.py), laid out in metres: the Stari Most as a
# museum model, its single slender arch of pale limestone leaping the Neretva's gorge, the voussoirs of its ring and
# the courses of its spandrels, the steep hump of its deck with the cornice and parapets, the cobbled walkway rising
# in steps, a diver on the parapet at the crown and people crossing. The towers guard its ends: Halebija, square, on
# the west bank and Tara, horseshoe-shaped, on the east, both with openings and roofs of stone slabs. Ottoman houses
# with grey stone-slab roofs step down both banks; on the east the shops of Kujundzhiluk line the lane from the bridge,
# and upstream stand the Koski Mehmed Pasha mosque, its dome and portico, and its minaret. The gorge is rough
# limestone, its walls ribbed and stepped in ledges with plants on them; the emerald river runs between rocky banks
# and boulders.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P mostar.py -- mostar-1024.png 1024 mostar.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.038, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1566)
SPRING_Z = 5.0                               # the arch springs from the rock this high above the river
INNER = (14.35, 12.5)                        # the arch's soffit: half its span, its rise
OUTER = (15.25, 13.4)                        # the back of its ring
HALF_W = 2.3                                 # half the bridge's width
END_X = 21.0                                 # its walkway runs out to here on both banks
STEPS = [(0.3, 0.5, 0.7), (0.42, 2.3, 0.9), (0.28, 4.4, 0.7)]   # the gorge wall's risers: share of its height, where, how wide
HALEBIJA = (-24.0, 3.0, -17.5, 9.5)         # its footprint
TARA = (20.6, 7.0, 4.3, 26.0)                # its round end's middle and radius, and its flat back
MOSQUE = (24.2, 16.0, 3.6)                  # the prayer hall's middle and half its side
MINARET = (19.2, 20.8)
# The Ottoman houses: middle, width, depth, storeys, and the way their fronts face.
HOUSES = [(-23.5, -7.0, 6.0, 5.0, 2, (0.0, 1.0)), (-30.5, -6.5, 5.0, 5.0, 2, (0.0, 1.0)), (-22.5, -16.0, 6.0, 5.0, 2, (1.0, 0.0)),
          (-28.5, -14.0, 5.0, 5.0, 1, (0.0, 1.0)), (-21.0, -23.0, 5.0, 5.0, 2, (1.0, 0.0)), (-30.0, 7.5, 5.0, 5.0, 2, (0.0, -1.0)),
          (-23.5, 16.0, 6.0, 5.0, 2, (1.0, 0.0)), (-21.5, 23.5, 5.0, 5.0, 2, (1.0, 0.0)), (-29.5, 15.0, 4.5, 4.5, 1, (1.0, 0.0)),
          (23.0, -15.0, 6.0, 5.0, 2, (-1.0, 0.0)), (29.5, -12.0, 5.0, 5.0, 1, (0.0, 1.0)), (22.5, -22.5, 5.0, 5.0, 2, (-1.0, 0.0))]
# Kujundzhiluk's shops: footprint, and the way their fronts face.
SHOPS = [(18.5, -6.5, 22.0, -2.5, 1.0), (22.5, -6.5, 26.0, -2.5, 1.0), (26.5, -6.5, 30.0, -2.5, 1.0), (28.0, 1.5, 31.5, 5.0, -1.0)]
STREETS = [[(-END_X, 0.0), (-27.0, 0.5), (-34.0, 1.5), (-46.0, 2.0)], [(-26.5, 1.0), (-26.5, 12.0), (-26.0, 22.0), (-28.0, 34.0)],
           [(-26.5, -1.0), (-26.0, -11.5), (-25.5, -19.0), (-23.0, -25.0)], [(END_X, 0.0), (26.0, -0.8), (32.0, -1.0), (46.0, -3.0)],
           [(27.0, 0.0), (27.0, 11.5), (22.0, 12.0), (18.5, 12.5)], [(26.3, -1.0), (26.2, -10.0), (25.5, -18.0), (22.0, -27.0)]]
COURT = (16.0, 12.4, 20.8, 22.5)             # the mosque's courtyard, by the river
R_EDGE = 1.495                               # the water's section at the base's edge (units)
ZB = -2.15                                   # the section's foot, metres: below the river's bed, above the base's wood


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


def cells(mat, size):
    """How near a point lies to the edge of a stone some `size` metres across, 0 at the joint."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (size * S), 1.0 / (size * S), 1.0 / (size * S))
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], mp.inputs['Vector'])
    vor = n.new('ShaderNodeTexVoronoi')
    vor.feature = 'DISTANCE_TO_EDGE'
    l.new(mp.outputs['Vector'], vor.inputs['Vector'])
    return vor.outputs['Distance']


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


def ground_mat():
    """The ground, painted by its attributes and blending at their edges: the town's gardens and bare earth; the
    gorge's limestone ('rock'), pale and rough, darker in hollows and in streaks down its steep faces, with plants
    on its ledges ('ledge'); the cobbled lanes ('pave'); the river's pebbly bed ('bed') and its deeper pools
    ('deep')."""
    mat = material('moGround', '#7d8b4c', 0.95, vary='#728246', vary_scale=8, bump=0.35, bump_scale=250)
    mix_in(mat, ranged(mat, noise(mat, 3.0, 1.0, 3.0), 0.5, 0.64, 0.45), '#94895f')
    mix_in(mat, ranged(mat, noise(mat, 2.2, 1.0, 3.0), 0.55, 0.68, 0.4), '#6f8146')
    rock = attribute(mat, 'rock')
    mix_in(mat, rock, '#cbc3b1')
    mix_in(mat, times(mat, rock, ranged(mat, noise(mat, 2.5, 1.0, 3.0), 0.48, 0.64, 0.6)), '#b1a998')
    mix_in(mat, times(mat, rock, ranged(mat, noise(mat, 1.0, 1.0, 4.0), 0.56, 0.7, 0.5)), '#ddd6c6')
    steep = times(mat, rock, ranged(mat, upness(mat), 0.5, 0.15, 1.0))
    mix_in(mat, times(mat, steep, ranged(mat, noise(mat, 0.6, 6.0, 2.0), 0.47, 0.62, 0.7)), '#8a8377')
    ledge = attribute(mat, 'ledge')
    mix_in(mat, ledge, '#71854a')
    mix_in(mat, times(mat, ledge, ranged(mat, noise(mat, 1.2, 1.0, 3.0), 0.5, 0.64, 0.6)), '#5a7039')
    pave = attribute(mat, 'pave')
    mix_in(mat, pave, '#bdb4a2')
    mix_in(mat, times(mat, pave, ranged(mat, cells(mat, 0.4), 0.08, 0.0, 0.8)), '#7d7567')
    bed = attribute(mat, 'bed')
    mix_in(mat, bed, '#7fc2a9')
    mix_in(mat, times(mat, bed, ranged(mat, cells(mat, 0.5), 0.1, 0.0, 0.4)), '#6aa892')
    mix_in(mat, times(mat, bed, ranged(mat, noise(mat, 2.0, 1.0, 3.0), 0.5, 0.65, 0.6)), '#9dd0bb')
    mix_in(mat, attribute(mat, 'deep'), '#3a9e85')
    return cavity(mat, 0.05, 0.5)


def water():
    """The Neretva: clear, refracting, emerald the deeper the light goes; shadows pass."""
    mat = material('moRiver', '#f4fcf9', 0.02, bump=0.08, bump_scale=60, transmission=1.0)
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
    vol.inputs['Color'].default_value = lin('#2fd0a6')
    vol.inputs['Density'].default_value = 6.0
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
    return mat


def water_cut():
    """The river in section at the base's edge, as in a museum model: a flat matte emerald, darker with depth; seen
    from inside, the river going on beyond the edge; no shadow cast."""
    mat = material('moWaterCut', '#2a9c86', 0.8)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    n['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.1
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = PL.p(0.0, 0.0, ZB).z
    span.inputs['From Max'].default_value = PL.p(0.0, 0.0, 0.0).z
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#22796a')
    ramp.color_ramp.elements[1].color = lin('#3aa98f')
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    beyond = n.new('ShaderNodeBsdfDiffuse')
    beyond.inputs['Color'].default_value = lin('#22796a')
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


def stone(name, colour, vary):
    """A block of the bridge's pale limestone, a little weathered."""
    mat = material(name, colour, 0.8, vary=vary, vary_scale=60, bump=0.4, bump_scale=400)
    mix_in(mat, ranged(mat, noise(mat, 0.8, 1.0, 3.0), 0.55, 0.7, 0.35), '#b2a995')
    return cavity(mat, 0.02, 0.55)


M['moGround'] = ground_mat()
M['moCutSoil'] = material('moCutSoil', '#7a6a55', 0.95, vary='#6f604c', vary_scale=6, bump=0.4, bump_scale=200)
M['moCutRock'] = material('moCutRock', '#a39b8b', 0.9, vary='#968e7f', vary_scale=6, bump=0.5, bump_scale=120)
M['moRiver'] = water()
M['moWaterCut'] = water_cut()
M['moAshlar'] = cavity(ashlar('moAshlar', '#ddd4c1', '#a59b88', '#cbc0aa', 1.3, 0.5, S), 0.02, 0.55)
VOUSSOIRS = [stone(f'moVoussoir{k}', c, v) for k, (c, v) in enumerate((('#e1d8c5', '#d9cfbb'), ('#d4cab5', '#cdc2ac'), ('#c9bea8', '#c1b6a0')))]
M['moStoneLight'] = stone('moStoneLight', '#e3dbca', '#dad1be')
M['moCobble'] = masonry('moCobble', '#bdb4a1', '#7e7666', scale=100.0, vary='#aaa18d')
M['moRubble'] = cavity(rubble('moRubble', '#d2c9b6', '#8e8676', 0.75, 0.42, S, vary='#bbb19d'), 0.02, 0.5)
M['moSlab'] = cavity(rubble('moSlab', '#8f8c86', '#5c5955', 0.95, 0.6, S, vary='#a8a49c', joint=0.12), 0.02, 0.5)
M['moPlaster'] = cavity(material('moPlaster', '#efeae0', 0.85, vary='#e4ded2', vary_scale=40, bump=0.2, bump_scale=500), 0.02, 0.5)
M['moTimber'] = material('moTimber', '#5d4a37', 0.75, vary='#544231', vary_scale=60)
M['moShutter'] = material('moShutter', '#4b3a2b', 0.7, vary='#433427', vary_scale=60)
M['moDark'] = material('moDark', '#26292c', 0.4)
M['moLead'] = material('moLead', '#8d949a', 0.45, vary='#868d93', vary_scale=40, metallic=0.4)
M['moBoulder'] = material('moBoulder', '#aba597', 0.85, vary='#9d978a', vary_scale=20, bump=0.6, bump_scale=200)
M['moBoulderWet'] = material('moBoulderWet', '#868176', 0.7, vary='#7a756b', vary_scale=20, bump=0.6, bump_scale=200)
M['moCopper'] = material('moCopper', '#b67a42', 0.4, metallic=0.6)
M['moRugBlue'] = material('moRugBlue', '#3f5f8c', 0.9, vary='#4a6a96', vary_scale=200)
M['moRugOchre'] = material('moRugOchre', '#c4973f', 0.9, vary='#b98a36', vary_scale=200)
M['moShrub'] = material('moShrub', '#5b7a3a', 0.9, vary='#536f35', vary_scale=10, bump=0.5, bump_scale=200)
M['moShrubOlive'] = material('moShrubOlive', '#7a8a45', 0.9, vary='#70803f', vary_scale=10, bump=0.5, bump_scale=200)
M['moBark'] = material('moBark', '#6b5d4c', 0.9, vary='#605343', vary_scale=60)
LEAVES = []
for k, (c, v) in enumerate((('#3d6f30', '#37662c'), ('#4f8037', '#477532'), ('#335f34', '#2d562f'), ('#5c8a3c', '#538036'))):
    LEAVES.append(material(f'moLeaf{k}', c, 0.8, vary=v, vary_scale=20, bump=0.5, bump_scale=120, sss=0.05))


# ------------------------------------------------------------------ the ground: the gorge's walls, the town on its banks, the river's bed
def centre(y):
    """The river's middle, x at y."""
    return -1.5 * math.sin(y / 12.0)


def half(y):
    """Half the river's width at y, from water's edge to water's edge."""
    return 10.0 + 0.05 * abs(y) + (vnoise(y / 8.0, 3.0) - 0.5)


def bank(y, side):
    """The height of the gorge's top edge at y on a side (-1 west, 1 east); level by the bridge."""
    return 12.3 + (0.8 * math.sin(y / 9.0 + 2.0 * side) + 0.6 * (vnoise(y / 6.0, 5.0 + side) - 0.5)) * smooth(abs(y) / 8.0)


def wall(y, t, side):
    """The gorge's wall t metres from the water's edge: steep risers of rock with ledges between them, the ledges at
    heights that wander along the gorge, and ribs and hollows running down its face."""
    tt = t + 0.9 * (vnoise(y / 2.2 + 7.0 * side, t / 6.0) - 0.5) + 0.45 * (vnoise(y / 0.9 + 3.0 * side, t / 3.0) - 0.5)
    h = bank(y, side)
    z = 0.0
    for k, (share, at, w) in enumerate(STEPS):
        z += h * share * smooth((tt - at - 0.9 * (vnoise(y / 7.0 + 3.1 * k, 2.0 * side + k) - 0.5)) / w + 0.5)
    return z + 0.35 * (vnoise(y / 1.2, t / 1.2 + side) - 0.5) * smooth(t / 0.5) * (1.0 - smooth((t - 6.0) / 1.0))


def site(x, y):
    """The ground at (x, y): (height, distance from the water's edge, side, river bed, depth). Everything above a
    metre rounds down to the edge."""
    side = 1.0 if x > centre(y) else -1.0
    t = abs(x - centre(y)) - half(y)
    rr = math.hypot(x, y)
    if t < 0.0:
        z = -0.3 - 1.55 * smooth(-t / 5.0) + 0.2 * (vnoise(x / 1.5, y / 1.5) - 0.5)
        bed, deep = 1.0, max(smooth((-z - 1.0) / 0.8), smooth((rr - PL.reach + 1.0) / 0.4))
    else:
        z = wall(y, t, side) + 0.12 * max(0.0, t - 6.5) + 0.5 * (vnoise(x / 7.0, y / 7.0) - 0.5) * smooth((t - 7.0) / 2.0)
        bed, deep = 0.0, 0.0
    if z > 1.0:
        z = 1.0 + (z - 1.0) * (0.12 + 0.88 * smooth((PL.reach - rr) / 7.0))
    return z, t, side, bed, deep


def ground(x, y):
    return site(x, y)[0]


def paved(x, y):
    """The cobbled lanes, the bridgeheads and the mosque's courtyard, 0 to 1."""
    lanes = 1.0 - smooth((min(to_line(s_, x, y) for s_ in STREETS) - 1.6) / 0.4)
    court = smooth((x - COURT[0]) / 0.3) * smooth((COURT[2] - x) / 0.3) * smooth((y - COURT[1]) / 0.3) * smooth((COURT[3] - y) / 0.3)
    return max(lanes, court)


def paint(x, y, nz):
    """The ground's attributes at (x, y), each 0 to 1, in the order of NAMES; nz is how nearly the ground faces up."""
    z, t, side, bed, deep = site(x, y)
    gorge = smooth((t + 0.5) / 0.4) * (1.0 - smooth((t - 6.6) / 0.6)) * smooth((PL.reach - 1.0 - math.hypot(x, y)) / 0.5)
    ledge = gorge * smooth((nz - 0.72) / 0.1) * smooth((t - 0.6) / 0.4) * smooth((vnoise(x / 2.0 + side, y / 2.0) - 0.35) / 0.15)
    return gorge * (1.0 - ledge), ledge, paved(x, y) * (1.0 - gorge) * smooth((z - 2.0) / 1.0), bed, deep


NAMES = ('rock', 'ledge', 'pave', 'bed', 'deep')


def pick(z, nz, x, y):
    """The whole top is one material, painted by its attributes."""
    return 0


def side_cut(z, x, y):
    """The cut at the base's edge: soil over rock."""
    return 1 if z > ground(x / S + PL.ox, y / S + PL.oy) * S - 1.2 * S else 2


land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M['moGround'], M['moCutSoil'], M['moCutRock']], pick,
                   rings=300, segs=900, side=side_cut, side_rows=6)
PAINT = [paint(v.co.x / S + PL.ox, v.co.y / S + PL.oy, v.normal.z) for v in land.data.vertices]
for k, name in enumerate(NAMES):
    land.data.attributes.new(name, 'FLOAT', 'POINT').data.foreach_set('value', [row[k] for row in PAINT])
K = Kit(PL)


# ------------------------------------------------------------------ the river, in section at the edge
def river():
    """The river: its surface level right to the base's edge, and there its matte section down below the bed, a
    crisp square corner between the two."""
    ns = 720
    rm = R_EDGE / S
    bm = bmesh.new()
    rings = [[bm.verts.new(PL.p(rr * math.cos(2 * math.pi * k / ns), rr * math.sin(2 * math.pi * k / ns), 0.0)) for k in range(ns)]
             for rr in (rm * 0.25, rm * 0.5, rm * 0.75, rm)]
    middle = bm.verts.new(PL.p(0.0, 0.0, 0.0))
    for k in range(ns):
        bm.faces.new((middle, rings[0][k], rings[0][(k + 1) % ns]))
    for a, b in zip(rings, rings[1:]):
        for k in range(ns):
            bm.faces.new((a[k], b[k], b[(k + 1) % ns], a[(k + 1) % ns]))
    edge = rings[-1]
    foot = [bm.verts.new(PL.p(rm * math.cos(2 * math.pi * k / ns), rm * math.sin(2 * math.pi * k / ns), ZB)) for k in range(ns)]
    for k in range(ns):
        bm.faces.new((edge[k], foot[k], foot[(k + 1) % ns], edge[(k + 1) % ns])).material_index = 1
    bm.faces.new(list(reversed(foot))).material_index = 1
    multi('river', bm, [M['moRiver'], M['moWaterCut']], smooth=False)


river()


# ------------------------------------------------------------------ boulders along the banks and in the stream
def block(bm_, x, y, z, w, d, h, a):
    """A boulder of limestone, its faces flat: the hull of points scattered through a rounded box w by d by h."""
    ca, sa = math.cos(a), math.sin(a)
    verts = []
    while len(verts) < 14:
        u, v, f = rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.random()
        shrink = 1.0 - 0.35 * (abs(u) + abs(v)) * f
        verts.append(bm_.verts.new(PL.p(x + (u * w * ca - v * d * sa) * shrink, y + (u * w * sa + v * d * ca) * shrink, z + f * h)))
    hull = bmesh.ops.convex_hull(bm_, input=verts)
    spare = dict.fromkeys(g for g in hull['geom_interior'] + hull['geom_unused'] if isinstance(g, bmesh.types.BMVert))
    bmesh.ops.delete(bm_, geom=list(spare), context='VERTS')


ROCKS, STREAM = bmesh.new(), bmesh.new()
placed = 0
while placed < 70:
    placed += 1
    y, side_, t = rng.uniform(-40.0, 40.0), rng.choice((-1.0, 1.0)), rng.uniform(-1.4, 0.9)
    if abs(y) < 4.0:
        continue
    x = centre(y) + side_ * (half(y) + t)
    s_ = rng.uniform(0.9, 2.3)
    if PL.r(x, y) < PL.reach - 1.2 * s_ - 0.5:
        block(ROCKS, x, y, ground(x, y) - 0.35 * s_, s_, 0.8 * s_, 0.75 * s_, rng.uniform(0.0, math.pi))
for y, u, s_ in ((-30.0, 0.35, 3.0), (-18.0, -0.45, 2.6), (-9.0, 0.6, 2.4), (12.0, -0.3, 2.8), (24.0, 0.5, 2.5), (33.0, -0.55, 2.7)):
    x = centre(y) + u * half(y)
    block(STREAM, x, y, ground(x, y) - 0.2, s_, 0.8 * s_, -ground(x, y) + 0.9, rng.uniform(0.0, math.pi))
finish('boulders', ROCKS, M['moBoulder'], smooth_sides=False)
finish('streamBoulders', STREAM, M['moBoulderWet'], smooth_sides=False)


# ------------------------------------------------------------------ the bridge: its voussoirs, coursed spandrels, cornice, parapets, stepped walkway
def deck(x):
    """The walkway's height over x: the steep hump to the crown, level beyond the springings."""
    return 19.0 - 6.6 * (abs(x) / 15.5) ** 1.7 if abs(x) < 15.5 else 12.4


def ring_point(a, outer, y):
    ax, az = OUTER if outer else INNER
    return PL.p(ax * math.cos(a), y, SPRING_Z + az * math.sin(a))


RING = [bmesh.new(), bmesh.new(), bmesh.new()]
NV = 41
for i in range(NV):
    a0, a1 = math.pi * (i + 0.04) / NV, math.pi * (i + 0.96) / NV
    bm = RING[rng.randrange(3)]
    c = [bm.verts.new(ring_point(a, outer, yy)) for yy in (-HALF_W - 0.06, HALF_W + 0.06)
         for a, outer in ((a0, False), (a1, False), (a1, True), (a0, True))]
    for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([c[j] for j in f])
for k, bm in enumerate(RING):
    finish(f'arch{k}', bm, VOUSSOIRS[k], smooth_sides=False)
XS = [-END_X + 0.5 * k for k in range(int(2 * END_X / 0.5) + 1)]
SPANDREL = [(END_X, 3.0), (OUTER[0], 3.0)]
SPANDREL += [(OUTER[0] * math.cos(math.pi * k / 48), SPRING_Z + OUTER[1] * math.sin(math.pi * k / 48)) for k in range(49)]
SPANDREL += [(-OUTER[0], 3.0), (-END_X, 3.0)] + [(x, deck(x) - 0.3) for x in XS]
K.prism_y('ashlar', -HALF_W, HALF_W, SPANDREL)
loft('cornice', M['moStoneLight'], [[PL.p(x, -HALF_W - 0.18, deck(x) - 0.62), PL.p(x, HALF_W + 0.18, deck(x) - 0.62), PL.p(x, HALF_W + 0.18, deck(x) - 0.3),
                                     PL.p(x, -HALF_W - 0.18, deck(x) - 0.3)] for x in XS], cap=True, smooth=False)
for k, s_ in enumerate((-1.0, 1.0)):
    loft(f'parapet{k}', M['moAshlar'], [[PL.p(x, s_ * (HALF_W + 0.05), deck(x) - 0.3), PL.p(x, s_ * (HALF_W - 0.4), deck(x) - 0.3),
                                         PL.p(x, s_ * (HALF_W - 0.4), deck(x) + 0.95), PL.p(x, s_ * (HALF_W + 0.05), deck(x) + 0.95)] for x in XS],
         cap=True, smooth=False)
x = -END_X
while x < END_X - 0.01:                      # the walkway: treads of cobbles rising to the crown and falling away
    z = deck(x + 0.375) - 0.1
    K.box('cobble', x, -HALF_W + 0.4, x + 0.75, HALF_W - 0.4, z - 0.9, z)
    K.box('stoneLight', x, -HALF_W + 0.4, x + 0.12, HALF_W - 0.4, z, z + 0.05)
    x += 0.75


# ------------------------------------------------------------------ the towers: Halebija on the west bank, Tara on the east
def ground_under(pts):
    return min(ground(x, y) for x, y in pts)


x0, y0, x1, y1 = HALEBIJA
zt = 28.0
K.box('ashlar', x0, y0, x1, y1, 4.0, zt)
K.box('stoneLight', x0 - 0.25, y0 - 0.25, x1 + 0.25, y1 + 0.25, zt - 0.5, zt)
K.box('timber', x1, y0 + 1.0, x1 + 1.0, y1 - 1.0, 23.4, zt - 0.6)
K.window(x1 + 1.0, (y0 + y1) / 2, 24.0, 3.0, 1.6, 1.0, 0.0, 'rect', frame='timber', glass='dark', sill=False, bars=True, depth=0.12)
for (cx, cy, nx, ny) in (((x0 + x1) / 2, y0, 0.0, -1.0), ((x0 + x1) / 2, y1, 0.0, 1.0), (x0, (y0 + y1) / 2, -1.0, 0.0), (x1, (y0 + y1) / 2, 1.0, 0.0)):
    for z, w, h in ((15.5, 0.35, 1.3), (19.5, 0.9, 1.6), (24.0, 0.9, 1.6)):
        if nx < 0.5 or z < 22.0:
            K.window(cx, cy, z, w, h, nx, ny, 'round', frame='stoneLight', glass='dark', sill=False, bars=False, depth=0.2)
K.window((x0 + x1) / 2, y0, 12.4, 1.6, 2.6, 0.0, -1.0, 'round', frame='stoneLight', glass='dark', sill=False, bars=False, depth=0.3)
K.hip('slab', x0, y0, x1, y1, zt, 3.6, over=0.7)
tx, ty, tr, tb = TARA
TARA_OUT = [(tx + tr * math.cos(math.radians(a)), ty + tr * math.sin(math.radians(a))) for a in range(90, 271, 10)] + [(tb, ty - tr), (tb, ty + tr)]
TARA_ROOF = [(tx + (tr + 0.7) * math.cos(math.radians(a)), ty + (tr + 0.7) * math.sin(math.radians(a))) for a in range(90, 271, 10)] \
    + [(tb + 0.7, ty - tr - 0.7), (tb + 0.7, ty + tr + 0.7)]
zt = 24.5
K.solid('ashlar', TARA_OUT, 4.0, zt)
K.solid('stoneLight', [(tx + (tr + 0.25) * math.cos(math.radians(a)), ty + (tr + 0.25) * math.sin(math.radians(a))) for a in range(90, 271, 10)]
        + [(tb + 0.25, ty - tr - 0.25), (tb + 0.25, ty + tr + 0.25)], zt - 0.5, zt)
for a, z, w, h in ((140.0, 16.0, 0.35, 1.3), (180.0, 16.5, 0.35, 1.3), (220.0, 15.5, 0.35, 1.3), (160.0, 20.0, 0.35, 1.3), (200.0, 20.5, 0.35, 1.3),
                   (125.0, 22.5, 0.9, 1.5), (180.0, 22.5, 0.9, 1.5), (235.0, 22.5, 0.9, 1.5)):
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    K.window(tx + tr * c, ty + tr * s_, z, w, h, c, s_, 'round', frame='stoneLight', glass='dark', sill=False, bars=False, depth=0.2)
K.window((tx + tb) / 2 + 1.0, ty - tr, 12.6, 1.6, 2.6, 0.0, -1.0, 'round', frame='stoneLight', glass='dark', sill=False, bars=False, depth=0.3)
K.polygon_roof('slab', TARA_ROOF, (tx + 1.5, ty, zt + 4.2), zt)


# ------------------------------------------------------------------ the Ottoman houses: stone below, white plaster above with an oriel, stone-slab roofs
def house(cx, cy, w, d, floors, front):
    """An Ottoman house: a ground floor of rubble stone, an upper floor of white plaster with timber bands, an oriel
    on its front, shuttered windows and a door, and a hipped roof of stone slabs with deep eaves."""
    nx, ny = front
    x0, y0, x1, y1 = cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2
    z0 = ground_under([(x0, y0), (x1, y0), (x0, y1), (x1, y1)])
    K.box('rubble', x0, y0, x1, y1, z0 - 2.5, z0 + 3.0)
    fx, fy = cx + nx * (w / 2), cy + ny * (d / 2)
    along = w if ny else d
    K.window(fx, fy, z0, 1.1, 2.1, nx, ny, 'round', frame='stoneLight', glass='timber', sill=False, bars=False, depth=0.15)
    K.window(fx + ny * along * 0.3, fy - nx * along * 0.3, z0 + 1.0, 0.6, 0.8, nx, ny, 'rect', frame='stoneLight', glass='dark', sill=False,
             bars=True, depth=0.15)
    top = z0 + 3.0
    if floors == 2:
        top = z0 + 5.9
        K.box('timber', x0 - 0.1, y0 - 0.1, x1 + 0.1, y1 + 0.1, z0 + 3.0, z0 + 3.25)
        K.box('plaster', x0 - 0.05, y0 - 0.05, x1 + 0.05, y1 + 0.05, z0 + 3.25, top)
        K.box('timber', x0 - 0.1, y0 - 0.1, x1 + 0.1, y1 + 0.1, top - 0.2, top)
        ox, oy = fx + nx * 0.8, fy + ny * 0.8
        K.box('plaster', min(fx, ox) - abs(ny) * 1.3, min(fy, oy) - abs(nx) * 1.3, max(fx, ox) + abs(ny) * 1.3, max(fy, oy) + abs(nx) * 1.3,
              z0 + 3.5, top - 0.2)
        K.box('timber', min(fx, ox) - abs(ny) * 1.35, min(fy, oy) - abs(nx) * 1.35, max(fx, ox) + abs(ny) * 1.35, max(fy, oy) + abs(nx) * 1.35,
              z0 + 3.3, z0 + 3.5)
        for u in (-0.75, 0.0, 0.75):
            K.window(ox + ny * u, oy - nx * u, z0 + 4.0, 0.55, 1.2, nx, ny, 'rect', frame='timber', glass='shutter', sill=False, bars=False,
                     depth=0.1)
        for u in (-0.38, 0.38):
            K.window(fx + ny * along * u, fy - nx * along * u, z0 + 4.0, 0.7, 1.2, nx, ny, 'rect', frame='timber', glass='shutter', sill=False,
                     bars=False, depth=0.1)
        for s_ in (-1.0, 1.0):
            K.window(cx + ny * s_ * w / 2, cy + nx * s_ * d / 2, z0 + 4.0, 0.7, 1.2, ny * s_, nx * s_, 'rect', frame='timber', glass='shutter',
                     sill=False, bars=False, depth=0.1)
    K.hip('slab', x0, y0, x1, y1, top, 0.42 * min(w, d) + 0.4, over=0.85)


for spec in HOUSES:
    house(*spec)


# ------------------------------------------------------------------ Kujundzhiluk: stone shops with wooden fronts and shutters propped open over their wares
def shop(x0, y0, x1, y1, f):
    z0 = ground_under([(x0, y0), (x1, y0), (x0, y1), (x1, y1)])
    yf = y1 if f > 0 else y0
    K.box('rubble', x0, y0, x1, y1, z0 - 2.0, z0 + 3.0)
    K.box('timber', x0 + 0.25, yf - 0.1 * f, x1 - 0.25, yf + 0.05 * f, z0, z0 + 2.5)
    K.box('dark', x0 + 0.5, yf - 0.12 * f, x1 - 0.5, yf + 0.08 * f, z0 + 0.15, z0 + 2.2)
    K.box('timber', x0 + 0.2, min(yf, yf + 1.1 * f), x1 - 0.2, max(yf, yf + 1.1 * f), z0 + 2.45, z0 + 2.55)
    K.box('timber', x0 + 0.3, min(yf, yf + 0.5 * f), x1 - 0.3, max(yf, yf + 0.5 * f), z0, z0 + 0.6)
    goods = rng.sample(('rugBlue', 'rugOchre', 'copper'), 2)
    K.box(goods[0], x0 + 0.5, min(yf + 0.1 * f, yf + 0.45 * f), (x0 + x1) / 2 - 0.1, max(yf + 0.1 * f, yf + 0.45 * f), z0 + 0.6, z0 + 0.9)
    K.box(goods[1], (x0 + x1) / 2 + 0.1, min(yf + 0.1 * f, yf + 0.45 * f), x1 - 0.5, max(yf + 0.1 * f, yf + 0.45 * f), z0 + 0.6, z0 + 0.85)
    K.hip('slab', x0, y0, x1, y1, z0 + 3.0, 1.5, over=0.6)


for spec in SHOPS:
    shop(*spec)


# ------------------------------------------------------------------ the Koski Mehmed Pasha mosque: its hall and dome, its portico, its minaret
mx, my, mh = MOSQUE
zg = ground(mx, my)
K.box('ashlar', mx - mh, my - mh, mx + mh, my + mh, zg - 2.0, zg + 7.5)
K.box('lead', mx - mh - 0.2, my - mh - 0.2, mx + mh + 0.2, my + mh + 0.2, zg + 7.5, zg + 7.8)
for cx, cy, nx, ny in ((mx, my - mh, 0.0, -1.0), (mx, my + mh, 0.0, 1.0), (mx + mh, my, 1.0, 0.0)):
    for u in (-1.8, 1.8):
        K.window(cx + ny * u, cy - nx * u, zg + 1.2, 1.0, 1.6, nx, ny, 'rect', frame='stoneLight', glass='dark', sill=False, bars=True, depth=0.2)
        K.window(cx + ny * u, cy - nx * u, zg + 4.4, 0.8, 1.5, nx, ny, 'round', frame='stoneLight', glass='dark', sill=False, bars=False, depth=0.2)
K.window(mx - mh, my, zg, 1.5, 2.8, -1.0, 0.0, 'round', frame='stoneLight', glass='timber', sill=False, bars=False, depth=0.3)
K.dome(mx, my, zg + 7.8, 3.2, 3.0, M['moLead'], drum=1.0, drum_mat=M['moAshlar'], cornice_mat=M['moStoneLight'], finial_mat=M['moLead'], name='mosqueDome')
K.box('lead', mx - mh - 3.0, my - mh + 0.3, mx - mh, my + mh - 0.3, zg + 4.6, zg + 4.9)
K.box('ashlar', mx - mh - 3.0, my - mh + 0.3, mx - mh - 2.4, my + mh - 0.3, zg + 3.5, zg + 4.6)
for cy in (my - mh + 0.6, my - 1.3, my + 1.3, my + mh - 0.6):
    tube(f'porticoColumn{cy:.0f}', M['moStoneLight'], [PL.p(mx - mh - 2.7, cy, zg), PL.p(mx - mh - 2.7, cy, zg + 3.5)], 0.22 * S)
for cy in (my - 2.2, my, my + 2.2):
    K.dome(mx - mh - 1.5, cy, zg + 4.9, 1.0, 0.9, M['moLead'], finial_mat=M['moLead'], name=f'porticoDome{cy:.0f}')
zm = ground(*MINARET)
lathe('minaretShaft', M['moAshlar'], [(1.05 * S, 0.0), (1.05 * S, 20.0 * S), (0.9 * S, 20.0 * S), (0.9 * S, 24.0 * S), (0.0, 24.0 * S)],
      PL.p(MINARET[0], MINARET[1], zm - 1.0), segs=16)
lathe('minaretBase', M['moAshlar'], [(1.5 * S, 0.0), (1.5 * S, 3.0 * S), (1.05 * S, 3.6 * S)], PL.p(MINARET[0], MINARET[1], zm - 1.0), segs=16)
lathe('minaretBalcony', M['moStoneLight'], [(1.05 * S, 0.0), (1.65 * S, 0.5 * S), (1.65 * S, 1.4 * S), (1.5 * S, 1.4 * S), (1.5 * S, 0.65 * S)],
      PL.p(MINARET[0], MINARET[1], zm + 18.4), segs=16)
K.spire(MINARET[0], MINARET[1], zm + 23.0, 1.05, 4.6, M['moLead'], sides=16, finial_mat=M['moLead'], name='minaretCap')


# ------------------------------------------------------------------ plants on the gorge's ledges, trees in the gardens, in groups
def free(x, y, gap):
    """Whether (x, y) is clear of the buildings and the lanes by `gap` metres."""
    boxes = [(h[0] - h[2] / 2, h[1] - h[3] / 2, h[0] + h[2] / 2, h[1] + h[3] / 2) for h in HOUSES] + [s_[:4] for s_ in SHOPS]
    boxes += [HALEBIJA, (TARA[0] - TARA[2], TARA[1] - TARA[2], TARA[3], TARA[1] + TARA[2]), (MOSQUE[0] - MOSQUE[2] - 3.0, MOSQUE[1] - MOSQUE[2],
              MOSQUE[0] + MOSQUE[2], MOSQUE[1] + MOSQUE[2]), COURT, (-END_X, -HALF_W, END_X, HALF_W)]
    return all(x < b[0] - gap or x > b[2] + gap or y < b[1] - gap or y > b[3] + gap for b in boxes) and math.hypot(x - MINARET[0], y - MINARET[1]) > 2.0 + gap


SHRUBS = ([], [])
placed = 0
while placed < 600:
    placed += 1
    y, side_ = rng.uniform(-42.0, 42.0), rng.choice((-1.0, 1.0))
    x = centre(y) + side_ * (half(y) + rng.uniform(0.6, 6.2))
    z = ground(x, y)
    slope = math.hypot(ground(x + 0.3, y) - ground(x - 0.3, y), ground(x, y + 0.3) - ground(x, y - 0.3)) / 0.6
    if PL.r(x, y) > PL.reach - 2.0 or slope > 0.7 or z < 1.0 or not free(x, y, 0.5) or vnoise(x / 3.0, y / 3.0) < 0.4:
        continue
    tone = rng.randrange(2)
    left = rng.randint(2, 4)
    while left > 0:
        left -= 1
        bx, by, r = x + rng.uniform(-0.8, 0.8), y + rng.uniform(-0.8, 0.8), rng.uniform(0.35, 0.8)
        SHRUBS[tone].append((PL.p(bx, by, ground(bx, by) + 0.25 * r), r * S, 0.75))
placed = 0
while placed < 900:
    placed += 1
    x, y = rng.uniform(-PL.reach, PL.reach), rng.uniform(-PL.reach, PL.reach)
    if not PL.reach - 9.0 < PL.r(x, y) < PL.reach - 2.2 or site(x, y)[1] < 6.8 or paved(x, y) > 0.1 or not free(x, y, 0.8) \
            or vnoise(x / 5.0 + 9.0, y / 5.0) < 0.45:
        continue
    tone = rng.randrange(2)
    left = rng.randint(3, 5)
    while left > 0:
        left -= 1
        bx, by, r = x + rng.uniform(-1.1, 1.1), y + rng.uniform(-1.1, 1.1), rng.uniform(0.55, 1.0)
        SHRUBS[tone].append((PL.p(bx, by, ground(bx, by) + 0.3 * r), r * S, 0.75))
blob_cloud('shrubs', M['moShrub'], SHRUBS[0], subdivisions=2)
blob_cloud('shrubsOlive', M['moShrubOlive'], SHRUBS[1], subdivisions=2)
CROWNS = ([], [], [], [])
for gx in range(-18, 19):
    for gy in range(-18, 19):
        x, y = gx * 2.2 + rng.uniform(-0.8, 0.8), gy * 2.3 + rng.uniform(-0.8, 0.8)
        r = rng.uniform(1.5, 2.6)
        here = site(x, y)
        if here[1] < 6.8 or PL.r(x, y) > PL.reach - r - 0.3 or not free(x, y, 0.6 + 0.6 * r) or paved(x, y) > 0.1 \
                or vnoise(x / 9.0 + 4.0, y / 9.0) < 0.16:
            continue
        zt = here[0] + 0.8 * r + rng.uniform(1.2, 2.2)
        tone = min(3, int(4.0 * vnoise(x / 11.0, y / 11.0 + 6.0)))
        CROWNS[tone].append((PL.p(x, y, zt), r * S, 0.75))
        if rng.random() < 0.4:
            a = rng.uniform(0.0, 2 * math.pi)
            CROWNS[tone].append((PL.p(x + 0.5 * r * math.cos(a), y + 0.5 * r * math.sin(a), zt - 0.3 * r), 0.65 * r * S, 0.75))
        K.box('bark', x - 0.15, y - 0.15, x + 0.15, y + 0.15, here[0] - 0.3, zt - 0.5 * r)
for k, crowns in enumerate(CROWNS):
    blob_cloud(f'trees{k}', LEAVES[k], crowns, subdivisions=2)

# ------------------------------------------------------------------ people: the diver on the parapet, people crossing, in the lanes and the courtyard
SPOTS = [(0.0, -HALF_W + 0.18, deck(0.0) + 0.95)]
SPOTS += [(x, y, deck(x) - 0.1) for x, y in ((-13.5, 0.4), (-9.0, -0.8), (-4.5, 0.9), (4.0, -0.5), (8.5, 0.7), (13.0, -0.9), (17.5, 0.3))]
SPOTS += [(x, y, ground(x, y)) for x, y in ((-26.0, 0.8), (-31.0, 1.6), (-26.6, 9.0), (23.0, -1.2), (27.5, -0.3), (31.0, -1.4), (27.0, 7.0),
                                             (17.0, 14.5), (17.2, 21.0), (-26.0, -12.0))]
K.people(SPOTS, PL.people_scale(1.5), seed=1566)

K.build({'ashlar': M['moAshlar'], 'stoneLight': M['moStoneLight'], 'cobble': M['moCobble'], 'rubble': M['moRubble'], 'slab': M['moSlab'],
         'plaster': M['moPlaster'], 'timber': M['moTimber'], 'shutter': M['moShutter'], 'dark': M['moDark'], 'lead': M['moLead'],
         'copper': M['moCopper'], 'rugBlue': M['moRugBlue'], 'rugOchre': M['moRugOchre'], 'bark': M['moBark']})

R_TURN = Matrix.Rotation(math.radians(-28.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('mostar')
