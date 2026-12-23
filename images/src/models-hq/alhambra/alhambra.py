# The Alhambra in the high-quality look (hq.py, parts.py), seen from the Albaicín across the Darro and laid out in metres:
# the red fortress-palace along the top of its wooded hill, its walls of warm red-ochre rammed earth, crenellated, with
# their square towers; the Alcazaba at the western point with the Torre de la Vela and its bell, the keep, the Torre
# Quebrada and the barracks' ruins on its parade ground; the Comares Tower over the Nasrid palaces, the Court of the
# Myrtles with its long pool between hedges and porticoes, the Court of the Lions in its arcade with its pavilions and
# fountain, the halls round them under tiled roofs and lanterns; the Palace of Charles V, square round its circular court
# of two storeys of columns; the Partal's tower, portico and pool; the church of Santa María, the houses of the Calle Real
# and the Parador; terraced gardens with hedges and cypresses. On its own hill to the east the Generalife: its long
# water-garden court with the channel, the jets and the flower beds, its pavilions, the gallery, the mirador and the
# cypress rows. The Alhambra woods on the slopes; the Darro as a stream in the valley below with its bridges and the road
# beside it, and white houses of the Albaicín among their gardens at the foot in front; and the snowy Sierra Nevada
# behind, from real ground heights (Mapzen's terrain tiles, SRTM; _sources/dem/).
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P alhambra.py -- alhambra-1024.png 1024 alhambra.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.0065, origin=(-5.0, -25.0))
S = PL.S
rng = random.Random(1238)
ZP = 40.0                                    # the hilltop inside the walls, above the Darro's valley
ZG = 44.0                                    # the Generalife's hilltop
# The line of the walls round the hilltop (x metres to the west, y to the south), from the Alcazaba's point.
OUTLINE = [(200.0, 0.0), (185.0, -28.0), (150.0, -44.0), (105.0, -54.0), (60.0, -58.0), (15.0, -53.0), (-30.0, -52.0), (-75.0, -47.0),
           (-112.0, -38.0), (-138.0, -16.0), (-132.0, 18.0), (-95.0, 40.0), (-40.0, 52.0), (20.0, 58.0), (75.0, 56.0), (125.0, 46.0), (168.0, 30.0)]
EDGES = list(zip(OUTLINE, OUTLINE[1:] + OUTLINE[:1]))
GEN = (-195.0, 35.0)                         # the Generalife's hill
WATER_Z = -1.2                               # the Darro's surface
R_EDGE = 1.495                               # the stream's section at the base's edge (units)
ZB = -4.0                                    # the section's foot, metres
CV = (110.0, 16.0)                           # the Palace of Charles V's middle
LAT0, LON0 = 37.0563, -3.3655                # the Veleta
MPU, EXAG, BASE = 8000.0, 2.2, 1300.0
SIERRA_AT = (0.15, 1.05)                     # where the Veleta stands on the tile (units)
elev = elevation('sierra', 12)
to = geo(LAT0, LON0, MPU, turn=180.0)        # south at the back: the range as the Alhambra sees it
# Gardens with hedges and beds: x0, y0, x1, y1.
GARDENS = [(-50.0, -20.0, -4.0, 12.0), (-62.0, -45.0, -30.0, -24.0), (-10.0, -45.0, 2.0, -22.0), (-130.0, -32.0, -78.0, -24.0), (-126.0, -14.0, -92.0, 30.0),
           (14.0, -52.0, 44.0, -47.5), (36.0, -6.0, 50.0, 6.0), (80.0, -22.0, 96.0, -13.0), (-182.0, 8.0, -168.0, 62.0),
           (-219.0, 12.0, -210.0, 40.0)]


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


def outside(px, py):
    """How far (metres) a point lies outside the walls' line; below 0 inside it."""
    inside = False
    best = 1e9
    for (ax, ay), (bx, by) in EDGES:
        if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
            inside = not inside
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(px - ax - t * dx, py - ay - t * dy))
    return -best if inside else best


def darro(x):
    """The Darro's middle, y at x."""
    return -140.0 + 8.0 * math.sin(x / 45.0) + 3.0 * math.sin(x / 17.0 + 1.0)


def gen_r(x, y):
    """How far (metres, a little stretched north to south) a point lies from the Generalife's hilltop's middle."""
    return math.hypot(x - GEN[0], (y - GEN[1]) / 1.15)


def in_garden(x, y):
    """How deep inside one of the gardens a point lies, 0 to 1."""
    return max(smooth(min(x - g[0], g[2] - x, y - g[1], g[3] - y) / 0.6) for g in GARDENS)


# ------------------------------------------------------------------ the ground: the hill, the Generalife's hill, the Darro, the Albaicín, the Sierra
def site(x, y):
    """The ground at (x, y): (height, how far outside the walls, distance from the Darro's water, the real height of the
    Sierra Nevada's ground there, how much the range rises above all else). Everything above a metre rounds down to
    the base's edge."""
    d = outside(x, y)
    rough = vnoise(x / 11.0, y / 11.0) - 0.5
    if d <= 0.0:
        z = ZP + 0.3 * rough
    else:
        fall = 78.0 - 33.0 * smooth((-100.0 - x) / 40.0)
        z = ZP * (1.0 - smooth(d / fall)) + 2.5 * rough * smooth(d / 8.0)
    g = gen_r(x, y)
    z = max(z, ZG * (1.0 - smooth((g - 30.0) / 55.0)) + 2.0 * rough * smooth((g - 32.0) / 8.0))
    yd = darro(x)
    z = max(z, 15.0 * smooth((yd - 16.0 - y) / 75.0) + 1.2 * rough, 14.0 * smooth((y - 70.0) / 90.0) + 1.5 * rough)
    tx, ty = (x - PL.ox) * S, (y - PL.oy) * S
    w = smooth((ty - 0.7) / 0.35)
    real, hs = 0.0, 0.0
    if w > 0.0:
        real = elev(*to(tx - SIERRA_AT[0], ty - SIERRA_AT[1]))
        hs = max(0.0, real - BASE) * EXAG / MPU / S * w
    mw = smooth((hs - z) / 4.0)
    z = max(z, hs)
    t = abs(y - yd) - (4.5 + 1.2 * (vnoise(x / 14.0, 2.0) - 0.5))
    if t < 0.0:
        z = WATER_Z - 0.4 - 1.6 * smooth(-t / 2.5) + 0.2 * rough
    elif t < 4.0:
        z = WATER_Z - 0.4 + (z - WATER_Z + 0.4) * smooth(t / 4.0)
    if z > 1.0:
        z = 1.0 + (z - 1.0) * (0.12 + 0.88 * smooth((PL.reach - PL.r(x, y)) / min(45.0, 10.0 + 0.35 * z)))
    return z, d, t, real, mw


def ground(x, y):
    return site(x, y)[0]


def wooded(x, y, z, d, t, mw):
    """Whether the Alhambra woods grow at (x, y): on the slopes below the walls and round the Generalife's hill, not in
    the valley, on the range or across the Darro."""
    if mw > 0.3 or z < 0.6 or d < 7.0 or t < 7.5 or y < darro(x) + 6.0 or gen_r(x, y) < 38.0:
        return False
    if abs(y - 1.0) < 6.0 and -185.0 < x < -138.0:
        return False
    return vnoise(x / 22.0 + 3.0, y / 22.0) > 0.16


def paint(x, y, nz):
    """The ground's attributes at (x, y), each 0 to 1, in the order of NAMES; nz is how nearly the ground faces up."""
    z, d, t, real, mw = site(x, y)
    bed = 1.0 if t < 0.0 else 0.0
    deep = bed * max(smooth((WATER_Z - 0.7 - z) / 0.8), smooth((PL.r(x, y) - PL.reach + 1.0) / 0.5))
    road = (1.0 - smooth((abs(y - darro(x) + 11.5) - 2.6) / 0.5)) * (1.0 - bed)
    garden = in_garden(x, y)
    avenue = (1.0 - smooth((abs(y - 1.0) - 2.0) / 0.6)) * smooth((x + 185.0) / 1.0) * smooth((-138.0 - x) / 1.0)
    top = max(1.0 - smooth((d + 0.5) / 1.0), 1.0 - smooth((gen_r(x, y) - 30.0) / 2.0), avenue)
    snow = mw * smooth((real - 3020.0 - 260.0 * (vnoise(x / 25.0, y / 25.0) - 0.5)) / 60.0)
    rock = mw * max(smooth((real - 2350.0 - 200.0 * (vnoise(x / 18.0, y / 9.0) - 0.5)) / 120.0), smooth((0.6 - nz) / 0.1)) * (1.0 - snow)
    wood = 1.0 if wooded(x, y, z, d, t, mw) else 0.0
    return top * (1.0 - garden), garden, wood * (1.0 - mw), mw, rock, snow, bed, deep, road


NAMES = ('sand', 'garden', 'wood', 'scrub', 'rock', 'snow', 'bed', 'deep', 'pave')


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


def ground_mat():
    """The ground, painted by its attributes: the valley's meadows; the gravel of the hilltops ('sand'); the gardens'
    beds; the woods' shaded floor; the range's scrub, rock and snow; the Darro's pebbly bed and its deeper water; the
    cobbled road beside it ('pave')."""
    mat = material('alGround', '#78874a', 0.95, vary='#6d7d43', vary_scale=8, bump=0.35, bump_scale=250)
    mix_in(mat, ranged(mat, noise(mat, 6.0, 1.0, 3.0), 0.5, 0.64, 0.5), '#9a9461')
    sand = attribute(mat, 'sand')
    mix_in(mat, sand, '#c9ad80')
    mix_in(mat, times(mat, sand, ranged(mat, noise(mat, 3.0, 1.0, 3.0), 0.5, 0.65, 0.5)), '#b99c70')
    mix_in(mat, attribute(mat, 'garden'), '#5d7a37')
    mix_in(mat, attribute(mat, 'wood'), '#4b5a2e')
    scrub = attribute(mat, 'scrub')
    mix_in(mat, scrub, '#8d8b64')
    mix_in(mat, times(mat, scrub, ranged(mat, noise(mat, 25.0, 1.0, 4.0), 0.48, 0.62, 0.7)), '#76794f')
    rock = attribute(mat, 'rock')
    mix_in(mat, rock, '#8f8577')
    mix_in(mat, times(mat, rock, ranged(mat, noise(mat, 12.0, 0.5, 4.0), 0.5, 0.65, 0.6)), '#a49a8a')
    mix_in(mat, attribute(mat, 'snow'), '#f3f5f8')
    bed = attribute(mat, 'bed')
    mix_in(mat, bed, '#97a383')
    mix_in(mat, times(mat, bed, ranged(mat, cells(mat, 0.6), 0.1, 0.0, 0.4)), '#7d8a6c')
    mix_in(mat, attribute(mat, 'deep'), '#5f8f78')
    pave = attribute(mat, 'pave')
    mix_in(mat, pave, '#bfb29b')
    mix_in(mat, times(mat, pave, ranged(mat, cells(mat, 0.5), 0.08, 0.0, 0.7)), '#8a7f6c')
    return cavity(mat, 0.02, 0.6)


def water():
    """The Darro: clear, refracting, green the deeper the light goes; shadows pass."""
    mat = material('alStream', '#f4fbf8', 0.03, bump=0.1, bump_scale=60, transmission=1.0)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf, out = n['Principled BSDF'], n['Material Output']
    bsdf.inputs['IOR'].default_value = 1.12
    clear = n.new('ShaderNodeBsdfTransparent')
    mix = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], mix.inputs['Fac'])
    l.new(bsdf.outputs['BSDF'], mix.inputs[1])
    l.new(clear.outputs['BSDF'], mix.inputs[2])
    l.new(mix.outputs['Shader'], out.inputs['Surface'])
    vol = n.new('ShaderNodeVolumeAbsorption')
    vol.inputs['Color'].default_value = lin('#4fb895')
    vol.inputs['Density'].default_value = 20.0
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
    return mat


def water_cut():
    """The stream in section at the base's edge, as in a museum model: a flat matte green, darker with depth; seen
    from inside, the stream going on beyond the edge; no shadow cast."""
    mat = material('alStreamCut', '#3f8a78', 0.8)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    n['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.1
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = PL.p(0.0, 0.0, -3.4).z
    span.inputs['From Max'].default_value = PL.p(0.0, 0.0, WATER_Z).z
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#2f6d60')
    ramp.color_ramp.elements[1].color = lin('#4f9a86')
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    beyond = n.new('ShaderNodeBsdfDiffuse')
    beyond.inputs['Color'].default_value = lin('#2f6d60')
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


def tapial(name, colour, vary):
    """Rammed earth: warm red-ochre, patchy with weather, its formwork's courses faint and broken."""
    mat = material(name, colour, 0.9, vary=vary, vary_scale=40, bump=0.35, bump_scale=300)
    mix_in(mat, ranged(mat, noise(mat, 4.0, 1.0, 3.0), 0.5, 0.66, 0.5), '#c98f63')
    mix_in(mat, ranged(mat, noise(mat, 2.5, 0.14, 2.0), 0.55, 0.7, 0.3), '#a5643f')
    mix_in(mat, ranged(mat, noise(mat, 1.5, 1.0, 4.0), 0.58, 0.72, 0.35), '#9a5d3d')
    return cavity(mat, 0.015, 0.55)


def tiles(name, colour, vary):
    mat = material(name, colour, 0.75, vary=vary, vary_scale=60, bump=0.3, bump_scale=700)
    mix_in(mat, ranged(mat, noise(mat, 2.0, 1.0, 3.0), 0.52, 0.68, 0.45), '#8e5a3c')
    return cavity(mat, 0.01, 0.6)


M['alGround'] = ground_mat()
M['alCutSoil'] = material('alCutSoil', '#7f6a52', 0.95, vary='#735f49', vary_scale=6, bump=0.4, bump_scale=200)
M['alCutRock'] = material('alCutRock', '#a1968a', 0.9, vary='#948a7e', vary_scale=6, bump=0.5, bump_scale=120)
M['alStream'] = water()
M['alStreamCut'] = water_cut()
M['alTapial'] = tapial('alTapial', '#b76f47', '#a8623e')
M['alRuin'] = tapial('alRuin', '#c99a71', '#bb8c64')
M['alPalace'] = cavity(material('alPalace', '#d9bf96', 0.85, vary='#ccb089', vary_scale=40, bump=0.25, bump_scale=400), 0.015, 0.55)
M['alPlaster'] = cavity(material('alPlaster', '#efe5d2', 0.8, vary='#e5d9c3', vary_scale=40, bump=0.15, bump_scale=500), 0.015, 0.5)
M['alMarble'] = material('alMarble', '#f1ede3', 0.35, vary='#e6e0d3', vary_scale=30)
M['alTiles'] = tiles('alTiles', '#b06a43', '#a15f3c')
M['alTilesOld'] = tiles('alTilesOld', '#a36b4c', '#94603f')
M['alCharles'] = cavity(ashlar('alCharles', '#d9c59d', '#a8977a', '#ccb78c', 1.6, 0.7, S), 0.015, 0.55)
M['alRustic'] = cavity(ashlar('alRustic', '#cbb68c', '#8c7c62', '#bea880', 2.2, 1.0, S, rough=0.9), 0.015, 0.5)
M['alPaving'] = material('alPaving', '#ddd2bc', 0.8, vary='#d1c5ad', vary_scale=40)
M['alWhite'] = cavity(material('alWhite', '#f3efe7', 0.85, vary='#e9e4da', vary_scale=40, bump=0.15, bump_scale=500), 0.015, 0.5)
M['alOchre'] = cavity(material('alOchre', '#e1c99c', 0.85, vary='#d6bd8f', vary_scale=40, bump=0.15, bump_scale=500), 0.015, 0.5)
M['alDark'] = material('alDark', '#2b2723', 0.5)
M['alStone'] = cavity(rubble('alStone', '#bcb19c', '#857b6a', 0.9, 0.5, S, vary='#ab9f89'), 0.015, 0.5)
M['alBoulder'] = material('alBoulder', '#9c958a', 0.85, vary='#8d877c', vary_scale=20, bump=0.6, bump_scale=200)
M['alPool'] = material('alPool', '#3a6d70', 0.05, vary='#447a7c', vary_scale=3, coat=0.7)
M['alSpray'] = material('alSpray', '#e8f5f7', 0.2)
M['alHedge'] = material('alHedge', '#3d6634', 0.85, vary='#355c2e', vary_scale=30, bump=0.6, bump_scale=300)
M['alCypress'] = material('alCypress', '#2e4a2a', 0.85, vary='#283f25', vary_scale=20, bump=0.6, bump_scale=200)
M['alBark'] = material('alBark', '#5e5040', 0.9, vary='#544737', vary_scale=60)
M['alFruit'] = material('alFruit', '#e58f2c', 0.5)
M['alFlowerY'] = material('alFlowerY', '#e9c64a', 0.7)
M['alFlowerW'] = material('alFlowerW', '#f2efe6', 0.7)
M['alFlowerV'] = material('alFlowerV', '#7c69ad', 0.7)
LEAVES = []
for k, (c, v) in enumerate((('#3d672e', '#37602a'), ('#4b7836', '#446f31'), ('#5a8540', '#517a3a'), ('#34592c', '#2e5127'))):
    LEAVES.append(material(f'alLeaf{k}', c, 0.8, vary=v, vary_scale=20, bump=0.5, bump_scale=120, sss=0.05))


def pick(z, nz, x, y):
    """The whole top is one material, painted by its attributes."""
    return 0


def side_cut(z, x, y):
    """The cut at the base's edge: soil over rock."""
    return 1 if z > ground(x / S + PL.ox, y / S + PL.oy) * S - 3.0 * S else 2


land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M['alGround'], M['alCutSoil'], M['alCutRock']], pick,
                   rings=300, segs=900, side=side_cut, side_rows=6)
PAINT = [paint(v.co.x / S + PL.ox, v.co.y / S + PL.oy, v.normal.z) for v in land.data.vertices]
for k, name in enumerate(NAMES):
    land.data.attributes.new(name, 'FLOAT', 'POINT').data.foreach_set('value', [row[k] for row in PAINT])
K = Kit(PL)


# ------------------------------------------------------------------ the Darro, in section at the edge; its boulders
def stream():
    """The stream: its surface level right to the base's edge, and there its matte section, a crisp corner between."""
    ns = 720
    rm = R_EDGE / S
    bm = bmesh.new()
    rings = [[bm.verts.new(PL.p(PL.ox + rr * math.cos(2 * math.pi * k / ns), PL.oy + rr * math.sin(2 * math.pi * k / ns), WATER_Z))
              for k in range(ns)] for rr in (rm * 0.25, rm * 0.5, rm * 0.75, rm)]
    middle = bm.verts.new(PL.p(PL.ox, PL.oy, WATER_Z))
    for k in range(ns):
        bm.faces.new((middle, rings[0][k], rings[0][(k + 1) % ns]))
    for a, b in zip(rings, rings[1:]):
        for k in range(ns):
            bm.faces.new((a[k], b[k], b[(k + 1) % ns], a[(k + 1) % ns]))
    edge = rings[-1]
    foot = [bm.verts.new(PL.p(PL.ox + rm * math.cos(2 * math.pi * k / ns), PL.oy + rm * math.sin(2 * math.pi * k / ns), ZB)) for k in range(ns)]
    for k in range(ns):
        bm.faces.new((edge[k], foot[k], foot[(k + 1) % ns], edge[(k + 1) % ns])).material_index = 1
    bm.faces.new(list(reversed(foot))).material_index = 1
    multi('darro', bm, [M['alStream'], M['alStreamCut']], smooth=False)


stream()


def boulder(bm_, x, y, z, w, d, h, a):
    """A boulder, its faces flat: the hull of points scattered through a rounded box w by d by h."""
    ca, sa = math.cos(a), math.sin(a)
    verts = []
    while len(verts) < 12:
        u, v, f = rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.random()
        shrink = 1.0 - 0.35 * (abs(u) + abs(v)) * f
        verts.append(bm_.verts.new(PL.p(x + (u * w * ca - v * d * sa) * shrink, y + (u * w * sa + v * d * ca) * shrink, z + f * h)))
    hull = bmesh.ops.convex_hull(bm_, input=verts)
    spare = dict.fromkeys(g for g in hull['geom_interior'] + hull['geom_unused'] if isinstance(g, bmesh.types.BMVert))
    bmesh.ops.delete(bm_, geom=list(spare), context='VERTS')


ROCKS = bmesh.new()
placed = 0
while placed < 60:
    placed += 1
    x = rng.uniform(-PL.reach, PL.reach) + PL.ox
    y = darro(x) + rng.choice((-1.0, 1.0)) * rng.uniform(3.0, 6.5)
    s_ = rng.uniform(1.0, 2.4)
    if PL.r(x, y) < PL.reach - s_ - 1.0:
        boulder(ROCKS, x, y, ground(x, y) - 0.4 * s_, s_, 0.8 * s_, 0.8 * s_, rng.uniform(0.0, math.pi))
finish('boulders', ROCKS, M['alBoulder'], smooth_sides=False)


# ------------------------------------------------------------------ helpers for the buildings
def corners(cx, cy, w, d, a, grow=0.0):
    c, s_ = math.cos(a), math.sin(a)
    hw, hd = w / 2 + grow, d / 2 + grow
    return [(cx + c * u - s_ * v, cy + s_ * u + c * v) for u, v in ((-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd))]


def tower(cx, cy, w, d, h, a, side, roof=False, pairs=1):
    """A tower of rammed earth w by d, rising h above the hilltop, turned by a; side (1 or -1) says which of its long
    faces looks out. Crenellated, or under a tiled pyramid; arched windows in pairs high on its outer face."""
    K.turned_box('tapial', cx, cy, w, d, ZP - 20.0, ZP + h, a)
    if roof:
        K.band('tapial', corners(cx, cy, w, d, a), ZP + h - 0.7, ZP + h, 0.4)
        K.polygon_roof('tiles', corners(cx, cy, w, d, a, 0.7), (cx, cy, ZP + h + 0.4 * min(w, d)), ZP + h - 0.05)
    else:
        K.merlons(corners(cx, cy, w, d, a, -0.45), ZP + h, closed=True, w=1.2, h=1.4, step=2.6, depth=0.8, role='tapial')
    nx, ny = -math.sin(a) * side, math.cos(a) * side
    fx, fy = cx + nx * d / 2, cy + ny * d / 2
    k = 0
    while k < pairs:
        u = (k - (pairs - 1) / 2) * 3.4
        for v in (-0.75, 0.75):
            K.window(fx + math.cos(a) * (u + v), fy + math.sin(a) * (u + v), ZP + h * 0.5, 1.1, 2.4, nx, ny, shape='round', frame='plaster',
                     glass='dark', sill=False, bars=False, depth=0.4)
        k += 1
    K.opening('dark', fx, fy, ZP - 4.0, 0.9, 1.4, nx, ny, 'rect', 0.4)


def hall(x0, y0, x1, y1, h, wall='palace', roof='tiles', lantern=False):
    """A hall of the palaces under its hipped roof of tiles; with a lantern, a raised square of roof over its middle."""
    K.box(wall, x0, y0, x1, y1, ZP - 1.0, ZP + h)
    K.hip(roof, x0, y0, x1, y1, ZP + h - 0.05, min(x1 - x0, y1 - y0) * 0.3, over=0.5)
    if lantern:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        q = min(x1 - x0, y1 - y0) * 0.3
        K.box(wall, cx - q, cy - q, cx + q, cy + q, ZP + h, ZP + h + 4.0)
        for nx, ny in ((0.0, -1.0), (1.0, 0.0), (-1.0, 0.0)):
            K.opening('dark', cx + nx * q, cy + ny * q, ZP + h + 2.3, 0.9, 1.2, nx, ny, 'round', 0.3)
        K.polygon_roof(roof, corners(cx, cy, 2 * q, 2 * q, 0.0, 0.5), (cx, cy, ZP + h + 4.0 + 0.9 * q), ZP + h + 3.95)


def facing_windows(x0, y0, x1, y1, z, n, nx, ny, w=1.0, h=1.6, shape='round'):
    """n small dark openings spread along a wall."""
    k = 0
    while k < n:
        t = (k + 0.5) / n
        K.opening('dark', x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z, w, h, nx, ny, shape, 0.3)
        k += 1


def column(x, y, z0, z1, r=0.35, role='marble'):
    K.box(role, x - r, y - r, x + r, y + r, z0, z1)


def arcade(name, pts, z_spring, height, arch, thick=0.8, inward=False, centre=(0.0, 0.0), col=0.3, z0=ZP):
    """An arcade on columns along points (metres): its arched band and a column under each point."""
    arcade_path(name, M['alPlaster'], [PL.xy(x, y) for x, y in pts], thick * S, PL.p(0, 0, z_spring).z, height * S, arch * S,
                inward=inward, closed_center=PL.xy(*centre))
    for x, y in pts:
        column(x, y, z0 - 0.3, z_spring + 0.1, col)


# ------------------------------------------------------------------ the walls along the line, crenellated, and their towers
for k, ((ax, ay), (bx, by)) in enumerate(EDGES):
    L = math.hypot(bx - ax, by - ay)
    a = math.atan2(by - ay, bx - ax)
    nx, ny = -(by - ay) / L, (bx - ax) / L                           # the side towards the hilltop
    if outside((ax + bx) / 2 + nx * 3.0, (ay + by) / 2 + ny * 3.0) > 0.0:
        nx, ny = -nx, -ny
    side = -1 if nx * -math.sin(a) + ny * math.cos(a) > 0.0 else 1   # which way the towers' faces look out
    K.turned_box('tapial', (ax + bx) / 2 + nx * 1.4, (ay + by) / 2 + ny * 1.4, L + 1.0, 2.8, ZP - 16.0, ZP + 9.5, a)
    K.merlons([(ax + nx * 0.45, ay + ny * 0.45), (bx + nx * 0.45, by + ny * 0.45)], ZP + 9.5, closed=False, w=1.2, h=1.4, step=2.6, depth=0.8,
              role='tapial')
    n_t = int(L / 38.0)
    j = 1
    while j <= n_t:
        t = j / (n_t + 1)
        tx, ty = ax + (bx - ax) * t - nx * 1.8, ay + (by - ay) * t - ny * 1.8
        if not (k == 4 and 28.0 < tx < 40.0) and not (k == 5 and -26.0 < tx < -10.0):
            tower(tx, ty, 8.5, 8.0, rng.uniform(13.5, 16.5), a, side)
        j += 1
    if 0 < k and k != 4:
        tower(ax - nx * 1.0, ay - ny * 1.0, 10.0, 10.0, rng.uniform(15.0, 19.0), a, side, pairs=2 if k in (6, 7, 8) else 1)

# ------------------------------------------------------------------ the Alcazaba: the Torre de la Vela, the keep, the Torre Quebrada, the barracks' ruins
K.box('tapial', 184.5, -7.5, 199.5, 5.5, ZP - 22.0, ZP + 27.0)
K.merlons(corners(192.0, -1.0, 15.0, 13.0, 0.0, -0.45), ZP + 27.0, closed=True, w=1.2, h=1.4, step=2.6, depth=0.8, role='tapial')
for z in (ZP - 6.0, ZP + 6.0, ZP + 13.0, ZP + 20.0):
    for x in (188.0, 192.0, 196.0):
        K.window(x, -7.5, z, 1.1, 1.8, 0.0, -1.0, frame='plaster', glass='dark', sill=False, bars=False, depth=0.4)
    for y in (-4.0, 2.0):
        K.window(199.5, y, z, 1.1, 1.8, 1.0, 0.0, frame='plaster', glass='dark', sill=False, bars=False, depth=0.4)
K.box('plaster', 192.5, -2.6, 198.5, -1.2, ZP + 27.0, ZP + 32.5)
K.opening('dark', 195.5, -2.6, ZP + 28.0, 2.6, 3.2, 0.0, -1.0, 'round', 0.4)
K.prism_x('tiles', 192.2, 198.8, [(-3.0, ZP + 32.4), (-0.8, ZP + 32.4), (-1.9, ZP + 33.6)])
BELL = [(r * S, z * S) for r, z in ((1.1, 0.0), (0.9, 0.6), (0.55, 1.6), (0.0, 1.8))]
lathe('velaBell', M['bronze'], BELL, PL.p(195.5, -3.0, ZP + 28.6), segs=16, smooth=True)
tower(164.0, 24.0, 10.0, 10.0, 26.0, 0.0, 1, pairs=1)
tower(163.0, -37.5, 9.0, 8.0, 21.0, math.atan2(-16.0, -35.0), 1, pairs=1)
# the Alcazaba's own wall across the hilltop, facing the Plaza de los Aljibes, and its towers
K.box('tapial', 149.6, -43.0, 152.4, 31.0, ZP - 4.0, ZP + 10.5)
K.merlons([(150.0, -43.0), (150.0, 31.0)], ZP + 10.5, closed=False, w=1.2, h=1.4, step=2.6, depth=0.8, role='tapial')
tower(150.0, -14.0, 8.0, 8.0, 17.0, math.pi / 2, 1)
tower(150.0, 12.0, 8.0, 8.0, 16.0, math.pi / 2, 1)
for i in range(4):
    for j in range(6):
        x, y = 158.0 + 7.0 * i, -24.0 + 7.0 * j
        if rng.random() < 0.85:
            K.box('ruin', x, y - 0.35, x + 7.0, y + 0.35, ZP - 0.5, ZP + rng.uniform(0.8, 2.6))
        if rng.random() < 0.85:
            K.box('ruin', x - 0.35, y, x + 0.35, y + 7.0, ZP - 0.5, ZP + rng.uniform(0.8, 2.6))

# ------------------------------------------------------------------ the Comares Tower and the Nasrid palaces
K.box('tapial', 54.0, -58.0, 70.0, -44.0, ZP - 24.0, ZP + 26.0)
K.merlons(corners(62.0, -51.0, 16.0, 14.0, 0.0, -0.45), ZP + 26.0, closed=True, w=1.2, h=1.4, step=2.6, depth=0.8, role='tapial')
for x in (57.0, 62.0, 67.0):
    for v in (-0.8, 0.8):
        K.window(x + v, -58.0, ZP + 13.0, 1.2, 3.2, 0.0, -1.0, shape='round', frame='plaster', glass='dark', sill=False, bars=False, depth=0.4)
    K.opening('dark', x, -58.0, ZP - 6.0, 1.0, 1.6, 0.0, -1.0, 'rect', 0.4)
for y in (-54.0, -48.0):
    for x, nx in ((54.0, -1.0), (70.0, 1.0)):
        K.window(x, y, ZP + 13.0, 1.2, 3.0, nx, 0.0, shape='round', frame='plaster', glass='dark', sill=False, bars=False, depth=0.4)
HALLS = [(50.0, -44.0, 74.0, -42.5, 11.0, False), (74.0, -52.0, 96.0, -38.0, 11.0, False), (74.0, -38.0, 96.0, -24.0, 9.0, False),
         (74.0, -24.0, 80.0, -6.0, 10.0, False), (44.0, -42.0, 50.0, -6.0, 10.0, False), (50.0, -8.0, 74.0, -2.0, 9.0, False),
         (44.0, -56.0, 54.0, -42.0, 7.0, True), (18.0, -46.0, 36.0, -34.0, 12.0, True), (18.0, -18.0, 36.0, -8.0, 11.0, True),
         (3.0, -34.0, 11.0, -18.0, 9.0, False), (3.0, -46.0, 18.0, -34.0, 8.0, False), (36.0, -46.0, 44.0, -34.0, 8.0, False),
         (3.0, -18.0, 18.0, -8.0, 8.0, False), (36.0, -18.0, 44.0, -8.0, 8.0, False), (24.0, -50.0, 30.0, -46.0, 10.0, False)]
for x0, y0, x1, y1, h, lantern in HALLS:
    hall(x0, y0, x1, y1, h, lantern=lantern)
facing_windows(74.0, -52.0, 96.0, -52.0, ZP + 5.0, 5, 0.0, -1.0)
facing_windows(24.0, -50.0, 30.0, -50.0, ZP + 4.0, 2, 0.0, -1.0)
# the Court of the Myrtles: the long pool between its hedges, the porticoes at its ends
K.box('marble', 50.0, -42.5, 74.0, -8.0, ZP - 0.5, ZP + 0.15)
K.box('marble', 58.0, -38.0, 66.0, -12.0, ZP - 0.5, ZP + 0.4)
K.box('pool', 58.6, -37.4, 65.4, -12.6, ZP - 0.5, ZP + 0.32)
for x in (55.6, 66.6):
    K.box('hedge', x, -37.0, x + 1.8, -13.0, ZP, ZP + 1.4)
arcade('myrtlesNorth', [(51.5 + 3.0 * k, -41.2) for k in range(8)], ZP + 4.4, 1.8, 1.3)
arcade('myrtlesSouth', [(51.5 + 3.0 * k, -9.3) for k in range(8)], ZP + 4.4, 1.8, 1.3)
K.prism_x('tiles', 50.0, 74.0, [(-42.6, ZP + 6.2), (-40.4, ZP + 6.2), (-42.6, ZP + 7.2)])
K.prism_x('tiles', 50.0, 74.0, [(-10.1, ZP + 6.2), (-7.9, ZP + 6.2), (-7.9, ZP + 7.2)])
facing_windows(50.0, -38.0, 50.0, -12.0, ZP + 5.5, 6, 1.0, 0.0)
facing_windows(74.0, -24.0, 74.0, -10.0, ZP + 5.5, 3, -1.0, 0.0)
# the Court of the Lions: its arcade, the pavilions at its ends, the fountain and its channels
RING = [(12.3, -32.7), (41.7, -32.7), (41.7, -19.3), (12.3, -19.3), (12.3, -32.7)]
LIONS = []
for (ax, ay), (bx, by) in zip(RING, RING[1:]):
    n = max(2, int(math.hypot(bx - ax, by - ay) / 2.45))
    LIONS += [(ax + (bx - ax) * k / n, ay + (by - ay) * k / n) for k in range(n)]
arcade('lionsArcade', LIONS + LIONS[:1], ZP + 3.4, 1.5, 0.95, inward=True, centre=(27.0, -26.0), col=0.28)
K.band('tiles', [(12.3, -32.7), (41.7, -32.7), (41.7, -19.3), (12.3, -19.3)], ZP + 4.9, ZP + 5.4, 1.6)
for x0, x1 in ((12.3, 16.3), (37.7, 41.7)):
    for x in (x0, x1):
        for y in (-28.8, -23.2):
            column(x, y, ZP - 0.3, ZP + 3.6, 0.3)
    K.box('plaster', x0 - 0.3, -29.1, x1 + 0.3, -22.9, ZP + 3.6, ZP + 5.4)
    K.polygon_roof('tiles', [(x0 - 0.6, -29.4), (x1 + 0.6, -29.4), (x1 + 0.6, -22.6), (x0 - 0.6, -22.6)], ((x0 + x1) / 2, -26.0, ZP + 8.6), ZP + 5.35)
K.box('pool', 12.3, -26.25, 41.7, -25.75, ZP - 0.3, ZP + 0.08)
K.box('pool', 26.75, -32.7, 27.25, -19.3, ZP - 0.3, ZP + 0.08)
lathe('lionsFountain', M['alMarble'], [(r * S, z * S) for r, z in ((1.6, 0.0), (1.2, 0.5), (0.4, 1.2), (1.4, 1.4), (1.3, 1.7), (0.2, 1.8), (0.15, 2.6),
                                                                    (0.0, 2.7))], PL.p(27.0, -26.0, ZP), segs=24, smooth=True)
for k in range(12):
    a = 2 * math.pi * k / 12
    K.blob('marble', 27.0 + 1.9 * math.cos(a), -26.0 + 1.9 * math.sin(a), ZP + 0.45, 0.45, 1.1)
# the Peinador de la Reina: its open loggia on a tower over the wall
K.turned_box('tapial', 34.0, -55.2, 7.0, 7.0, ZP - 18.0, ZP + 13.0, -0.11)
K.turned_box('plaster', 34.0, -55.2, 5.6, 5.6, ZP + 13.0, ZP + 16.8, -0.11)
K.opening('dark', 34.0 - 0.3, -58.0, ZP + 13.6, 3.0, 2.6, 0.0, -1.0, 'round', 0.4)
K.polygon_roof('tiles', corners(34.0, -55.2, 5.6, 5.6, -0.11, 0.7), (34.0, -55.2, ZP + 19.6), ZP + 16.75)
# the Partal: the Ladies' Tower, its portico and pool
K.box('tapial', -24.0, -56.5, -12.0, -48.5, ZP - 20.0, ZP + 13.0)
K.hip('tiles', -24.0, -56.5, -12.0, -48.5, ZP + 12.95, 3.6, over=0.6)
facing_windows(-24.0, -56.5, -12.0, -56.5, ZP + 7.0, 3, 0.0, -1.0)
arcade('partalPortico', [(-23.0 + 2.5 * k, -47.6) for k in range(5)], ZP + 3.8, 1.6, 1.0)
K.prism_x('tiles', -24.0, -12.0, [(-48.5, ZP + 6.4), (-46.8, ZP + 5.4), (-48.5, ZP + 5.4)])
K.box('marble', -24.6, -44.6, -11.4, -35.4, ZP - 0.5, ZP + 0.35)
K.box('pool', -24.0, -44.0, -12.0, -36.0, ZP - 0.5, ZP + 0.3)
for x0, x1 in ((-4.0, 4.0), (-34.0, -27.0)):
    K.box('white', x0, -51.0, x1, -46.0, ZP - 1.0, ZP + 6.0)
    K.hip('tiles', x0, -51.0, x1, -46.0, ZP + 5.95, 1.6, over=0.4)

# ------------------------------------------------------------------ the Palace of Charles V: square, round its circular court of columns
HALF, RIN, RCOL = 27.0, 15.0, 12.0
N = 64
OUTER, INNER, MID = [], [], []
for k in range(N):
    a = 2 * math.pi * (k + 0.5) / N
    c, s_ = math.cos(a), math.sin(a)
    q = HALF / max(abs(c), abs(s_))
    OUTER.append((CV[0] + q * c, CV[1] + q * s_))
    INNER.append((CV[0] + RIN * c, CV[1] + RIN * s_))
    MID.append((CV[0] + (q + RCOL) / 2 * c, CV[1] + (q + RCOL) / 2 * s_))
bm = K.bm('charles')
ob_ = [bm.verts.new(PL.p(x, y, ZP - 1.0)) for x, y in OUTER]
ot = [bm.verts.new(PL.p(x, y, ZP + 17.0)) for x, y in OUTER]
ib = [bm.verts.new(PL.p(x, y, ZP - 1.0)) for x, y in INNER]
it = [bm.verts.new(PL.p(x, y, ZP + 17.0)) for x, y in INNER]
for k in range(N):
    j = (k + 1) % N
    bm.faces.new((ob_[k], ob_[j], ot[j], ot[k]))
    bm.faces.new((ib[j], ib[k], it[k], it[j]))
    bm.faces.new((ot[k], ot[j], it[j], it[k]))
    bm.faces.new((ib[k], ib[j], ob_[j], ob_[k]))
bm = K.bm('tiles')
eave = [bm.verts.new(PL.p(CV[0] + (x - CV[0]) * (HALF + 0.6) / HALF, CV[1] + (y - CV[1]) * (HALF + 0.6) / HALF, ZP + 17.0)) for x, y in OUTER]
ridge = [bm.verts.new(PL.p(x, y, ZP + 20.0)) for x, y in MID]
inner = [bm.verts.new(PL.p(CV[0] + RCOL * math.cos(2 * math.pi * (k + 0.5) / N), CV[1] + RCOL * math.sin(2 * math.pi * (k + 0.5) / N), ZP + 16.3))
         for k in range(N)]
for k in range(N):
    j = (k + 1) % N
    bm.faces.new((eave[k], eave[j], ridge[j], ridge[k]))
    bm.faces.new((ridge[k], ridge[j], inner[j], inner[k]))
SQUARE = [(CV[0] - HALF, CV[1] - HALF), (CV[0] + HALF, CV[1] - HALF), (CV[0] + HALF, CV[1] + HALF), (CV[0] - HALF, CV[1] + HALF)]
K.band('rustic', SQUARE, ZP - 1.0, ZP + 8.0, 0.3)
K.string_course('charles', SQUARE, ZP + 8.3, out=0.6, h=0.6)
K.cornice('charles', SQUARE, ZP + 17.0, out=0.9, h=1.2)
for (x0, y0), (x1, y1) in zip(SQUARE, SQUARE[1:] + SQUARE[:1]):
    K.pilasters(x0, y0, x1, y1, 10, ZP + 8.6, ZP + 15.8, w=0.9, out=0.35, role='charles')
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / L, -(x1 - x0) / L
    for k in range(10):
        t = (k + 0.5) / 10
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        if k in (4, 5) and ny < -0.5:
            continue
        K.window(x, y, ZP + 2.0, 1.8, 2.6, nx, ny, frame='charles', glass='dark', sill=False, bars=False, depth=0.7)
        K.opening('dark', x, y, ZP + 5.6, 1.1, 1.1, nx, ny, 'round', 0.7)
        K.window(x, y, ZP + 10.4, 1.9, 3.0, nx, ny, frame='charles', glass='dark', hood='pediment', bars=False, depth=0.7)
K.opening('dark', CV[0], CV[1] - HALF, ZP - 0.5, 3.4, 5.6, 0.0, -1.0, 'round', 0.9)
for u in (-3.2, 3.2):
    K.relief('charles', CV[0] + u, CV[1] - HALF, 0.0, -1.0, -0.2, 1.0, [(-0.5, ZP - 0.5), (0.5, ZP - 0.5), (0.5, ZP + 7.6), (-0.5, ZP + 7.6)])
cylinder('cvCourt', M['alPaving'], RCOL * S, 0.25 * S, PL.p(CV[0], CV[1], ZP - 0.1), segs=64)
for z0, z1, r in ((ZP - 0.2, ZP + 6.6, 0.5), (ZP + 8.4, ZP + 14.9, 0.4)):
    for k in range(32):
        a = 2 * math.pi * k / 32
        column(CV[0] + (RCOL + 0.6) * math.cos(a), CV[1] + (RCOL + 0.6) * math.sin(a), z0, z1, r, 'charles')
c = PL.p(CV[0], CV[1], 0.0)
for z0, z1 in ((ZP + 6.6, ZP + 7.9), (ZP + 14.9, ZP + 16.3)):
    annulus(f'cvEntablature{z0}', M['alCharles'], (RCOL + 1.4) * S, RCOL * S, PL.p(0, 0, z0).z, PL.p(0, 0, z1).z, segs=64, center=(c.x, c.y))
annulus('cvGallery', M['alCharles'], RIN * S, RCOL * S, PL.p(0, 0, ZP + 7.8).z, PL.p(0, 0, ZP + 8.4).z, segs=64, center=(c.x, c.y))
annulus('cvBalustrade', M['alCharles'], (RCOL + 1.0) * S, (RCOL + 0.3) * S, PL.p(0, 0, ZP + 8.4).z, PL.p(0, 0, ZP + 9.4).z, segs=64, center=(c.x, c.y))

# ------------------------------------------------------------------ Santa María, the Calle Real's houses, the Parador
K.box('ochre', 52.0, 8.0, 76.0, 20.0, ZP - 1.0, ZP + 14.0)
K.prism_x('tiles', 51.6, 76.4, [(7.4, ZP + 13.95), (20.6, ZP + 13.95), (14.0, ZP + 18.6)])
K.box('ochre', 47.0, 10.0, 52.0, 18.0, ZP - 1.0, ZP + 11.0)
K.hip('tiles', 47.0, 10.0, 52.0, 18.0, ZP + 10.95, 2.4, over=0.4)
facing_windows(52.0, 8.0, 76.0, 8.0, ZP + 9.0, 4, 0.0, -1.0, 1.0, 2.2)
K.opening('dark', 76.0, 14.0, ZP - 0.5, 2.6, 4.6, 1.0, 0.0, 'round', 0.4)
K.box('ochre', 76.0, 18.0, 81.0, 23.0, ZP - 1.0, ZP + 24.0)
for nx, ny in ((0.0, -1.0), (1.0, 0.0), (-1.0, 0.0), (0.0, 1.0)):
    K.opening('dark', 78.5 + nx * 2.5, 20.5 + ny * 2.5, ZP + 19.5, 1.4, 2.6, nx, ny, 'round', 0.4)
K.polygon_roof('tiles', corners(78.5, 20.5, 5.0, 5.0, 0.0, 0.5), (78.5, 20.5, ZP + 27.0), ZP + 23.95)


def house(x0, y0, x1, y1, h, wall='white', front=(0.0, -1.0)):
    """A house: its walls standing from the lowest ground under it, windows on its front, its door, a tiled roof."""
    zs = [ground(x, y) for x in (x0, x1) for y in (y0, y1)]
    zb, zt = min(zs) - 0.8, max(zs) + h
    K.box(wall, x0, y0, x1, y1, zb, zt)
    K.hip('tiles', x0, y0, x1, y1, zt - 0.05, min(x1 - x0, y1 - y0) * 0.32, over=0.5)
    fx, fy = front
    if fy:
        ya = y0 if fy < 0 else y1
        a, b = (x0, ya), (x1, ya)
    else:
        xa = x0 if fx < 0 else x1
        a, b = (xa, y0), (xa, y1)
    z0 = ground((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    floors = max(1, int((zt - z0 - 0.6) / 3.0))
    n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 2.6))
    for f in range(floors):
        facing_windows(a[0], a[1], b[0], b[1], z0 + 1.1 + 3.0 * f, n, fx, fy, 0.9, 1.3, 'rect')
    K.opening('door', (a[0] + b[0]) / 2 + 0.4 * fy, (a[1] + b[1]) / 2 - 0.4 * fx, z0 - 0.1, 1.2, 2.1, fx, fy, 'rect', 0.35)
    BLOCKS.append((x0, y0, x1, y1))


BLOCKS = []
x = 70.0
while x > -88.0:
    w = rng.uniform(9.0, 13.0)
    if x - w > -52.0 or x < -86.0 + w:
        house(x - w, 35.0, x - 0.5, 43.0 + rng.uniform(-1.0, 1.5), rng.uniform(6.5, 8.5), rng.choice(('white', 'ochre')))
    x -= w + rng.uniform(1.0, 3.5)
x = 44.0
while x > -40.0:
    w = rng.uniform(9.0, 12.0)
    if not 0.0 < x < 6.0:
        house(x - w, 16.0 + rng.uniform(-1.0, 1.0), x - 0.5, 25.0, rng.uniform(6.5, 8.0), rng.choice(('white', 'ochre')), front=(0.0, 1.0))
    x -= w + rng.uniform(1.0, 3.0)
for x0, y0, x1, y1 in ((-82.0, -12.0, -52.0, -5.0), (-82.0, 9.0, -52.0, 16.0), (-82.0, -5.0, -75.0, 9.0), (-59.0, -5.0, -52.0, 9.0)):
    K.box('white', x0, y0, x1, y1, ZP - 1.0, ZP + 9.0)
    K.hip('tiles', x0, y0, x1, y1, ZP + 8.95, 2.6, over=0.5)
facing_windows(-82.0, -12.0, -52.0, -12.0, ZP + 2.0, 8, 0.0, -1.0, 1.0, 1.4, 'rect')
facing_windows(-82.0, -12.0, -52.0, -12.0, ZP + 5.5, 8, 0.0, -1.0, 1.0, 1.4, 'rect')
BLOCKS += [(-82.0, -12.0, -52.0, 16.0), (47.0, 8.0, 81.0, 23.0)]
# the Torre de los Siete Suelos and the gate of Justice, bigger towers on the south wall
tower(-42.0, 53.5, 13.0, 11.0, 17.0, math.atan2(12.0, 55.0), 1)
tower(124.0, 47.5, 12.0, 12.0, 18.0, math.atan2(-10.0, -50.0), -1)

# ------------------------------------------------------------------ the Generalife: the court of the water channel, its pavilions, gallery, gardens
hall(-207.0, 4.0, -183.0, 12.0, 9.0, wall='white')
hall(-207.0, 58.0, -183.0, 65.0, 10.0, wall='white')
K.box('white', -189.0, -1.0, -183.0, 5.0, ZG - 1.0, ZG + 14.0)
K.hip('tiles', -189.0, -1.0, -183.0, 5.0, ZG + 13.95, 2.6, over=0.5)
facing_windows(-189.0, -1.0, -183.0, -1.0, ZG + 10.0, 2, 0.0, -1.0, 1.0, 1.8)
facing_windows(-183.0, -1.0, -183.0, 5.0, ZG + 10.0, 2, 1.0, 0.0, 1.0, 1.8)
facing_windows(-207.0, 4.0, -183.0, 4.0, ZG + 5.0, 6, 0.0, -1.0, 1.0, 1.6)
K.box('white', -209.0, 12.0, -201.0, 58.0, ZG - 1.0, ZG + 8.0)
K.prism_y('tiles', 11.6, 58.4, [(-209.5, ZG + 7.95), (-200.5, ZG + 7.95), (-205.0, ZG + 10.8)])
facing_windows(-201.0, 12.0, -201.0, 58.0, ZG + 4.5, 12, 1.0, 0.0, 1.0, 1.6)
arcade('genNorth', [(-200.0 + 2.75 * k, 12.6) for k in range(5)], ZG + 3.6, 1.6, 1.0, z0=ZG)
arcade('genSouth', [(-198.5 + 3.5 * k, 57.4) for k in range(3)], ZG + 3.6, 1.6, 1.3, z0=ZG)
arcade('genGallery', [(-188.8, 12.0 + 46.0 * k / 18) for k in range(19)], ZG + 3.4, 1.5, 0.95, z0=ZG)
K.prism_y('tiles', 12.0, 58.0, [(-189.6, ZG + 4.9), (-187.8, ZG + 4.9), (-189.6, ZG + 5.9)])
K.box('marble', -196.1, 12.5, -193.9, 57.5, ZG - 0.4, ZG + 0.25)
K.box('pool', -195.5, 12.5, -194.5, 57.5, ZG - 0.4, ZG + 0.3)
y = 13.5
while y < 57.0:
    for x0 in (-197.7, -192.3):
        for f in (0.2, 0.45, 0.7, 0.92):
            K.blob('spray', x0 + (-195.0 - x0) * f, y, ZG + 0.4 + 2.4 * 4.0 * f * (1.0 - f), 0.22)
    y += 2.0
for x0, x1 in ((-200.4, -196.6), (-193.4, -189.6)):
    K.box('hedge', x0, 13.0, x1, 13.5, ZG - 0.2, ZG + 0.6)
    K.box('hedge', x0, 56.5, x1, 57.0, ZG - 0.2, ZG + 0.6)
    K.box('hedge', x0, 13.0, x0 + 0.5, 57.0, ZG - 0.2, ZG + 0.6)
    K.box('hedge', x1 - 0.5, 13.0, x1, 57.0, ZG - 0.2, ZG + 0.6)
    y = 14.2
    while y < 56.0:
        K.blob(rng.choice(('flowerY', 'flowerW', 'flowerV', 'hedge')), rng.uniform(x0 + 0.9, x1 - 0.9), y, ZG + 0.35, rng.uniform(0.45, 0.8), 0.8)
        y += rng.uniform(0.8, 1.4)
BLOCKS += [(-210.0, -2.0, -182.0, 66.0)]
# the Patio de la Sultana's pool, the new gardens' hedged parterres, the cypress avenue
K.box('marble', -218.0, 14.0, -212.0, 38.0, ZG - 0.4, ZG + 0.3)
K.box('pool', -217.4, 14.6, -212.6, 37.4, ZG - 0.4, ZG + 0.26)


def parterre(x0, y0, x1, y1, z):
    """A garden bed of hedges round flowers and a little pool, a cypress at each corner."""
    K.box('hedge', x0, y0, x1, y0 + 0.6, z - 0.2, z + 0.9)
    K.box('hedge', x0, y1 - 0.6, x1, y1, z - 0.2, z + 0.9)
    K.box('hedge', x0, y0, x0 + 0.6, y1, z - 0.2, z + 0.9)
    K.box('hedge', x1 - 0.6, y0, x1, y1, z - 0.2, z + 0.9)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    K.box('marble', cx - 1.2, cy - 1.2, cx + 1.2, cy + 1.2, z - 0.3, z + 0.3)
    K.box('pool', cx - 0.8, cy - 0.8, cx + 0.8, cy + 0.8, z - 0.3, z + 0.32)
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.3
        K.blob(rng.choice(('flowerY', 'flowerW', 'flowerV')), cx + (x1 - x0) * 0.3 * math.cos(a), cy + (y1 - y0) * 0.3 * math.sin(a), z + 0.3, 0.7, 0.7)
    for x, y in ((x0 + 0.8, y0 + 0.8), (x1 - 0.8, y0 + 0.8), (x0 + 0.8, y1 - 0.8), (x1 - 0.8, y1 - 0.8)):
        CYPRESS.append((x, y, z, rng.uniform(7.0, 9.0)))


CYPRESS = []
for y0 in (9.0, 27.0, 45.0):
    parterre(-181.5, y0, -169.0, y0 + 15.0, ZG)
x = -181.0
while x < -142.0:
    for y in (-2.0, 4.0):
        CYPRESS.append((x, y, ground(x, y), rng.uniform(10.0, 13.0)))
    x += 3.2
for x0, y0, x1, y1 in GARDENS[:8]:
    nx_ = max(1, int((x1 - x0) / 11.0))
    ny_ = max(1, int((y1 - y0) / 11.0))
    for i in range(nx_):
        for j in range(ny_):
            parterre(x0 + (x1 - x0) * i / nx_ + 0.5, y0 + (y1 - y0) * j / ny_ + 0.5, x0 + (x1 - x0) * (i + 1) / nx_ - 0.5,
                     y0 + (y1 - y0) * (j + 1) / ny_ - 0.5, ZP)
x = -132.0
while x < -66.0:
    CYPRESS.append((x, -21.0, ZP, rng.uniform(9.0, 11.0)))
    x += 4.0
for x, y in ((-214.0, 41.0), (-216.5, 41.0), (-211.5, 41.0), (-219.0, 30.0), (-219.0, 22.0)):
    CYPRESS.append((x, y, ZG, rng.uniform(11.0, 14.0)))

# ------------------------------------------------------------------ the Darro's road and bridges; the Albaicín's houses at the foot, in their gardens
k = 0
x = -PL.reach + PL.ox
while x < PL.reach + PL.ox:
    yb = darro(x) - 8.6
    a = math.atan2(darro(x + 1.0) - darro(x - 1.0), 2.0)
    if PL.r(x, yb) < PL.reach - 3.0:
        K.turned_box('stone', x, yb, 3.2, 0.6, ground(x, yb) - 0.6, ground(x, yb) + 1.0, a)
    x += 3.0
for xb in (35.0, -70.0):
    yd = darro(xb)
    prof = [(yd - 9.0, ground(xb, yd - 9.0) - 0.2), (yd - 5.5, 1.6), (yd, 2.4), (yd + 5.5, 1.6), (yd + 7.0, ground(xb, yd + 7.0) - 0.2),
            (yd + 5.0, -1.6), (yd + 3.0, 0.2)]
    prof += [(yd + 3.0 * math.cos(math.pi * f / 8), 0.2 + 1.2 * math.sin(math.pi * f / 8)) for f in range(1, 8)]
    prof += [(yd - 3.0, 0.2), (yd - 5.0, -1.6)]
    K.prism_x('stone', xb - 2.2, xb + 2.2, list(reversed(prof)))
    for u in (-2.2, 1.8):
        K.prism_x('stone', xb + u, xb + u + 0.4, [(yd - 6.0, 1.8), (yd, 2.6), (yd + 6.0, 1.8), (yd + 6.0, 2.6), (yd, 3.4), (yd - 6.0, 2.6)])
    BLOCKS.append((xb - 3.0, yd - 9.0, xb + 3.0, yd + 7.0))
for row, (d0, d1, skip) in enumerate(((-15.0, -23.0, 0.15), (-34.0, -42.0, 0.3), (-55.0, -63.0, 0.45))):
    x = -PL.reach + PL.ox + 20.0
    while x < PL.reach + PL.ox - 20.0:
        w = rng.uniform(8.0, 12.0)
        y0, y1 = darro(x) + d1 + rng.uniform(-2.0, 2.0), darro(x) + d0
        if rng.random() > skip and max(PL.r(x, y0), PL.r(x + w, y0), PL.r(x, y1), PL.r(x + w, y1)) < PL.reach - 6.0:
            house(x, y0, x + w, y1, rng.uniform(5.5, 8.0), rng.choice(('white', 'white', 'white', 'ochre')))
        x += w + rng.uniform(3.0, 9.0) + 6.0 * row


def taken(x, y, gap):
    return any(b[0] - gap < x < b[2] + gap and b[1] - gap < y < b[3] + gap for b in BLOCKS)


# ------------------------------------------------------------------ trees: the Alhambra woods, the riverside poplars, the Albaicín's gardens
CROWNS = ([], [], [], [])
for gx in range(-38, 39):
    for gy in range(-38, 39):
        x, y = gx * 6.5 + rng.uniform(-2.4, 2.4) + PL.ox, gy * 6.5 + rng.uniform(-2.4, 2.4) + PL.oy
        r = rng.uniform(3.2, 5.6)
        if PL.r(x, y) > PL.reach - r - 0.5:
            continue
        z, d, t, real, mw = site(x, y)
        if not wooded(x, y, z, d - r, t, mw):
            continue
        zt = z + 0.55 * r + rng.uniform(1.0, 2.5)
        tone = min(3, int(4.0 * vnoise(x / 45.0, y / 45.0 + 6.0)))
        CROWNS[tone].append((PL.p(x, y, zt), r * S, 0.8))
        if rng.random() < 0.45:
            a = rng.uniform(0.0, 2 * math.pi)
            CROWNS[tone].append((PL.p(x + 0.55 * r * math.cos(a), y + 0.55 * r * math.sin(a), zt - 0.3 * r), 0.65 * r * S, 0.8))
x = -PL.reach + PL.ox
while x < PL.reach + PL.ox:
    y = darro(x) + rng.uniform(6.5, 12.0)
    r = rng.uniform(2.0, 3.0)
    if PL.r(x, y) < PL.reach - r - 1.0 and not taken(x, y, r):
        z = ground(x, y)
        CROWNS[rng.randrange(4)].append((PL.p(x, y, z + 1.6 * r + 2.0), r * S, 1.6))
        K.box('bark', x - 0.25, y - 0.25, x + 0.25, y + 0.25, z - 0.3, z + 2.5)
    x += rng.uniform(4.5, 8.0)
for gx in range(-60, 61):
    for gy in range(-60, -10):
        x, y = gx * 4.0 + rng.uniform(-1.6, 1.6) + PL.ox, gy * 4.0 + rng.uniform(-1.6, 1.6) + PL.oy
        if y > darro(x) - 14.0 or PL.r(x, y) > PL.reach - 4.0 or taken(x, y, 2.2) or vnoise(x / 16.0, y / 16.0 + 3.0) < 0.27:
            continue
        z = ground(x, y)
        if rng.random() < 0.3:
            CYPRESS.append((x, y, z, rng.uniform(7.0, 11.0)))
            continue
        r = rng.uniform(1.8, 3.2)
        CROWNS[rng.randrange(4)].append((PL.p(x, y, z + 0.8 * r + 1.5), r * S, 0.8))
        K.box('bark', x - 0.2, y - 0.2, x + 0.2, y + 0.2, z - 0.3, z + 1.6)
for x, y, z, h in CYPRESS:
    if PL.r(x, y) < PL.reach - 2.0:
        K.blob('cypress', x, y, z + h * 0.5, h * 0.13, 3.8)
for k, crowns in enumerate(CROWNS):
    blob_cloud(f'trees{k}', LEAVES[k], crowns, subdivisions=2)
# orange trees in the Calle Real's gardens and by the Plaza de los Aljibes
for x, y in ((140.0, 30.0), (144.0, 36.0), (140.0, -30.0), (36.0, 30.0), (10.0, 29.5), (-20.0, 30.5), (-46.0, 29.0), (-100.0, 34.0), (-110.0, 36.0)):
    K.blob('hedge', x, y, ZP + 2.4, 1.8, 0.85)
    K.box('bark', x - 0.2, y - 0.2, x + 0.2, y + 0.2, ZP - 0.2, ZP + 1.2)
    for k in range(5):
        a = 2 * math.pi * k / 5
        K.blob('fruit', x + 1.6 * math.cos(a), y + 1.6 * math.sin(a), ZP + 2.6, 0.3)

# ------------------------------------------------------------------ people: in the courts, on the Vela, along the Calle Real, the Generalife, by the Darro
SPOTS = [(60.0, -24.0, ZP + 0.15), (63.5, -32.0, ZP + 0.15), (20.0, -24.0, ZP), (33.0, -29.0, ZP), (25.0, -21.0, ZP), (106.0, 10.0, ZP + 0.15),
         (115.0, 21.0, ZP + 0.15), (110.0, 6.0, ZP + 0.15), (143.0, -10.0, ZP), (144.0, 8.0, ZP), (141.0, 22.0, ZP), (190.0, -4.0, ZP + 27.0),
         (195.0, 2.0, ZP + 27.0), (172.0, -4.0, ZP), (178.0, 6.0, ZP), (30.0, 30.0, ZP), (0.0, 29.0, ZP), (-30.0, 31.0, ZP), (-60.0, 30.0, ZP),
         (-18.0, -33.0, ZP), (-26.0, -32.0, ZP), (-198.0, 20.0, ZG), (-192.0, 34.0, ZG), (-197.5, 48.0, ZG), (-176.0, 25.0, ZG), (-176.0, 42.0, ZG)]
SPOTS += [(x, darro(x) - 11.5, ground(x, darro(x) - 11.5)) for x in (-150.0, -95.0, -40.0, 10.0, 60.0, 95.0, 140.0)]
SPOTS += [(35.0, darro(35.0), 2.5), (-70.0, darro(-70.0) - 1.0, 2.5)]
K.people(SPOTS, PL.people_scale(1.5), seed=1238)

K.build({'tapial': M['alTapial'], 'ruin': M['alRuin'], 'palace': M['alPalace'], 'plaster': M['alPlaster'], 'marble': M['alMarble'],
         'tiles': M['alTiles'], 'charles': M['alCharles'], 'rustic': M['alRustic'], 'white': M['alWhite'], 'ochre': M['alOchre'],
         'dark': M['alDark'], 'door': M['door'], 'stone': M['alStone'], 'pool': M['alPool'], 'spray': M['alSpray'], 'hedge': M['alHedge'],
         'cypress': M['alCypress'], 'bark': M['alBark'], 'fruit': M['alFruit'], 'flowerY': M['alFlowerY'], 'flowerW': M['alFlowerW'],
         'flowerV': M['alFlowerV']})

render('alhambra')
