# Lake Karakul in the high-quality look (hq.py, parts.py), laid out in metres and kept low: a stretch of the
# lake's shore high in the Pamirs, cut like a museum model. The water, turquoise over the pale shallows and deep
# blue farther out, fills the back of the tile out to the cut on the left, round a low island; at its edge the
# bare brown and ochre ground of the shore is crusted white with salt, tufts of teresken scattered over it. On the
# shore a Kyrgyz herders' camp: yurts in white and grey felt over their reed screens, with their woven bands,
# their ropes and crown rings, painted doors and a stove pipe, a mud-brick hut, a stone corral, a stack of dung for the
# fire, a solar panel, and yaks grazing and resting down to the water. A jeep track runs up to the camp from the Pamir
# Highway, a gravel road across the front with its line of telegraph poles and a truck raising dust; behind the
# lake a low snowy ridge, its far side falling away in slopes to the edge.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P karakul.py -- karakul-1024.png 1024 karakul.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.04, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(3914)
DEPTH = 1.9                                  # the lake's floor at its deepest, metres under the surface (the base allows 2.1)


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


def water():
    """The lake: clear, refracting, its colour deepening the farther light goes through it; shadows pass."""
    mat = material('kkWater', '#f4fbfc', 0.02, bump=0.05, bump_scale=60, transmission=1.0)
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
    vol.inputs['Color'].default_value = lin('#48bcd6')
    vol.inputs['Density'].default_value = 6.0
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
    return mat


def lake_floor():
    """The lake's floor: pale sand at the edge, turquoise in the shallows, deep blue farther out (the
    attribute 'deep')."""
    mat = material('kkFloor', '#d3d4bf', 0.9, vary='#c8c9b3', vary_scale=8, bump=0.3, bump_scale=200)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    deep = attribute(mat, 'deep')
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin('#7fd0cc')
    els[1].position, els[1].color = 1.0, lin('#123d84')
    els.new(0.25).color = lin('#2f9fc6')
    els.new(0.65).color = lin('#1b5fa6')
    l.new(deep, ramp.inputs['Fac'])
    mix_in(mat, ranged(mat, deep, 0.0, 0.03, 1.0), ramp.outputs['Color'])
    return mat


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


def up_and_height(mat):
    """How upward the surface faces (its normal's z) and its height over the base's top in metres, as sockets."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    geo = n.new('ShaderNodeNewGeometry')
    normal, position = n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Normal'], normal.inputs['Vector'])
    l.new(geo.outputs['Position'], position.inputs['Vector'])
    return normal.outputs['Z'], op(mat, 'MULTIPLY', op(mat, 'SUBTRACT', position.outputs['Z'], G), 1.0 / S)


def shore_ground():
    """The bare ground: brown with ochre drifts, darker where the water has wet it (the attribute 'wet'),
    crusted white with salt (the attribute 'salt'); on the ridge (the attribute 'ridge') grey-brown scree,
    darker rock where it is steep and snow on its upper slopes, all blending softly into each other."""
    mat = material('kkGround', '#a3845c', 0.95, vary='#997a55', vary_scale=8, bump=0.35, bump_scale=250)
    mix_in(mat, ranged(mat, noise(mat, 18.0, 1.0, 1.0), 0.48, 0.66, 0.55), '#c39a57')
    mix_in(mat, ranged(mat, noise(mat, 7.0, 1.0, 1.0), 0.56, 0.7, 0.3), '#7c6850')
    ridge_ = attribute(mat, 'ridge')
    up, z = up_and_height(mat)
    mix_in(mat, ridge_, '#8d8174')
    mix_in(mat, op(mat, 'MULTIPLY', ranged(mat, noise(mat, 12.0, 1.0, 1.0), 0.5, 0.68, 0.5), ridge_), '#a08a6c')
    mix_in(mat, op(mat, 'MULTIPLY', ranged(mat, up, 0.72, 0.5, 0.6), ridge_), '#756c63')
    mix_in(mat, ranged(mat, attribute(mat, 'wet'), 0.0, 1.0, 0.55), '#6e5f4c')
    mix_in(mat, ranged(mat, attribute(mat, 'salt'), 0.45, 0.6, 0.95), '#efede6')
    line = op(mat, 'ADD', z, op(mat, 'MULTIPLY', op(mat, 'SUBTRACT', noise(mat, 6.0, 1.0, 1.0), 0.5), 3.2))
    snow = op(mat, 'MULTIPLY', ranged(mat, line, 4.0, 4.5, 1.0), ranged(mat, up, 0.42, 0.56, 1.0))
    mix_in(mat, op(mat, 'MULTIPLY', snow, ridge_), '#f3f5f8')
    return cavity(mat, 0.03, 0.6)


M['kkWater'] = water()
M['kkFloor'] = lake_floor()
M['kkGround'] = shore_ground()
M['kkRoad'] = material('kkRoad', '#aaa08f', 0.95, vary='#a09685', vary_scale=12, bump=0.3, bump_scale=400)
M['kkLane'] = material('kkLane', '#978c7a', 0.95, vary='#8f8472', vary_scale=12, bump=0.3, bump_scale=400)
M['kkRut'] = material('kkRut', '#806f5a', 0.95, vary='#776753', vary_scale=12, bump=0.3, bump_scale=400)
M['kkCutRock'] = material('kkCutRock', '#746c64', 0.9, vary='#69625a', vary_scale=6, bump=0.5, bump_scale=120)
M['kkCutSoil'] = material('kkCutSoil', '#8b7357', 0.95, vary='#80694f', vary_scale=6, bump=0.4, bump_scale=200)
M['kkCutSilt'] = material('kkCutSilt', '#6d685d', 0.95, vary='#635e54', vary_scale=6, bump=0.4, bump_scale=200)
M['kkFelt'] = material('kkFelt', '#efe9dc', 0.95, vary='#e5dece', vary_scale=15, bump=0.4, bump_scale=300)
M['kkFeltGrey'] = material('kkFeltGrey', '#bcae97', 0.95, vary='#b0a28b', vary_scale=15, bump=0.4, bump_scale=300)
M['kkReed'] = material('kkReed', '#c7ab72', 0.9, vary='#bb9f66', vary_scale=40, bump=0.4, bump_scale=500)
M['kkBand'] = material('kkBand', '#2f5c94', 0.85, vary='#2a5489', vary_scale=40)
M['kkOchre'] = material('kkOchre', '#cf9c3a', 0.8, vary='#c49234', vary_scale=40)
M['kkRope'] = material('kkRope', '#5b4a39', 0.9)
M['kkWood'] = material('kkWood', '#86592f', 0.8, vary='#7b512b', vary_scale=40)
M['kkDoor'] = material('kkDoor', '#3d6f9e', 0.6, vary='#376794', vary_scale=40)
M['kkMetal'] = material('kkMetal', '#6e7074', 0.45, metallic=0.6)
M['kkPanel'] = material('kkPanel', '#1e2d4c', 0.25, metallic=0.3)
M['kkDung'] = cavity(material('kkDung', '#6b5644', 0.95, vary='#604c3c', vary_scale=20, bump=0.6, bump_scale=300), 0.02, 0.5)
M['kkAdobe'] = cavity(material('kkAdobe', '#a98a69', 0.95, vary='#9e7f60', vary_scale=20, bump=0.4, bump_scale=300), 0.02, 0.5)
M['kkMudRoof'] = cavity(material('kkMudRoof', '#8a7159', 0.95, vary='#7f6751', vary_scale=20, bump=0.5, bump_scale=300), 0.02, 0.5)
M['kkStone'] = cavity(material('kkStone', '#8f877c', 0.9, vary='#847c71', vary_scale=20, bump=0.5, bump_scale=200), 0.02, 0.5)
M['kkTuft'] = material('kkTuft', '#9c9a6a', 0.9, vary='#8f8e60', vary_scale=10, bump=0.5, bump_scale=200)
M['kkTuftPale'] = material('kkTuftPale', '#bda86e', 0.9, vary='#b09c64', vary_scale=10, bump=0.5, bump_scale=200)
M['kkCab'] = material('kkCab', '#2d63a8', 0.4, vary='#2a5d9f', vary_scale=40, coat=0.3)
M['kkBed'] = material('kkBed', '#5f6c7a', 0.6, vary='#5a6674', vary_scale=40)
M['kkTarp'] = material('kkTarp', '#6f7651', 0.9, vary='#666d4a', vary_scale=20, bump=0.3, bump_scale=300)
M['kkChassis'] = material('kkChassis', '#2c2c2e', 0.6)
M['kkTyre'] = material('kkTyre', '#1f1f21', 0.85)
M['kkGlass'] = material('kkGlass', '#1d2734', 0.12)
M['kkLamp'] = material('kkLamp', '#f3ecd2', 0.3, emission=('#fff4d8', 0.6))
M['kkJeep'] = material('kkJeep', '#ecebe6', 0.4, vary='#e3e2dc', vary_scale=40, coat=0.3)
M['kkPole'] = material('kkPole', '#6a5441', 0.85, vary='#5f4b3a', vary_scale=30)
M['kkWire'] = material('kkWire', '#34312e', 0.6)
M['kkHorn'] = material('kkHorn', '#d8d0bd', 0.6)
M['kkDust'] = material('kkDust', '#dccbaa', 0.9, emission=('#e8dcc4', 0.2))
M['kkDust'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.22
for name, c, v in (('kkYakBlack', '#302823', '#2a231f'), ('kkYakBrown', '#56412f', '#4d3a2a'), ('kkYakWhite', '#e6e1d6', '#dcd6ca')):
    M[name] = material(name, c, 0.95, vary=v, vary_scale=60, bump=0.5, bump_scale=900)
YAK_COATS = [('kkYakBlack', 'kkYakBlack'), ('kkYakBrown', 'kkYakBrown'), ('kkYakBlack', 'kkYakWhite'), ('kkYakBrown', 'kkYakWhite')]


# ------------------------------------------------------------------ the ground: the shore, the lake's floor, the island, the ridge, the road
def shore(x):
    """The water's edge on the near side: the lake lies beyond it (larger y)."""
    return 5.5 + 0.3 * x + 2.4 * math.sin(x / 7.0 + 1.0) + 1.0 * math.sin(x / 2.6) + 1.6 * (vnoise(x / 7.5, 3.3) - 0.5)


def road_y(x):
    return -27.0 + 0.14 * x + 1.8 * math.sin(x / 15.0 + 0.4)


def road_a(x):
    """The road's heading at x."""
    return math.atan(0.14 + 1.8 / 15.0 * math.cos(x / 15.0 + 0.4))


def road_d(x, y):
    """How far (x, y) is from the road's middle, in metres, plus to the back."""
    return (y - road_y(x)) * math.cos(road_a(x))


TRACK = [(-6.0, road_y(-6.0)), (-4.8, -22.0), (-2.2, -17.0), (0.8, -13.2)]


def track_d(x, y):
    """How far (x, y) is from the jeep track's middle line."""
    best = 1e9
    for (ax, ay), (bx, by) in zip(TRACK, TRACK[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


ISLAND = (-19.0, 11.0, 8.0, 4.6, 0.35)       # its middle, half-length, half-width and turn


def island(x, y):
    cx, cy, a, b, t = ISLAND
    u = ((x - cx) * math.cos(t) + (y - cy) * math.sin(t)) / a
    v = (-(x - cx) * math.sin(t) + (y - cy) * math.cos(t)) / b
    return 3.1 * smooth(1.0 - u * u - v * v + 0.15 * (vnoise(x / 4.0, y / 4.0) - 0.5))


def back(x, y):
    """Where the ridge runs, along the back and round to the right; it fades out to the left, where the water
    runs on to the edge, and into the shore on the right."""
    return smooth((y - 8.0) / 14.0) * smooth((x + 28.0) / 18.0)


def ridge(x, y):
    """The low ridge behind the lake, gullied, its crest a little in from the back edge and its far side
    falling away in slopes to the edge, so that no wall of it is cut there."""
    b = back(x, y)
    if b <= 0.0:
        return 0.0
    t = math.exp(-((PL.reach - math.hypot(x, y) - 8.0) / 4.8) ** 2)
    h = 8.0 + 2.4 * (vnoise(x / 8.0, 7.1) - 0.5)
    gully = 1.0 - 0.22 * smooth(t * 2.0) * (1.0 - abs(math.sin(x / 2.6 + 2.5 * vnoise(x / 6.0, y / 6.0))))
    return b * t * (h * gully + 1.0 * (vnoise(x / 3.5, y / 3.5) - 0.5))


def ground(x, y):
    u = (y - shore(x)) * 0.95
    if u > 0.0:
        z = -DEPTH * smooth(u / 8.0)
        z += (0.4 - z) * back(x, y) * (1.0 - smooth((PL.reach - math.hypot(x, y) - 9.0) / 4.0))
    else:
        z = 0.12 * smooth(-u / 1.5) + 0.7 * smooth(-u / 22.0) + 0.5 * (vnoise(x / 13.0, y / 13.0) - 0.5) * smooth(-u / 8.0)
    return z + island(x, y) + ridge(x, y) + 0.3 * smooth((4.6 - abs(road_d(x, y))) / 1.2)


def salt(x, y, zm):
    """How white the ground is with salt (the shader whitens it from 0.45 to 0.6): crusts in patches near the
    water's edge, thinning out higher up, a darker wet rim left bare at the edge."""
    near = smooth((y - shore(x) + 10.0) / 3.0)
    patch = 0.7 * vnoise(x / 3.2, y / 3.2) + 0.3 * vnoise(x / 1.1 + 5.0, y / 1.1)
    return near * smooth(zm / 0.1) * (patch + 0.45 * (1.0 - smooth(zm / 0.8)) - 0.3)


def pick(z, nz, x, y):
    """The lake's floor; the road and its worn lanes; the jeep track's ruts; else the ground of the shore and
    the ridge."""
    mx, my = x / S + PL.ox, y / S + PL.oy
    if z / S < -0.03:
        return 1
    d = abs(road_d(mx, my))
    if d < 3.6:
        return 3 if abs(d - 1.7) < 0.5 else 2
    return 4 if abs(track_d(mx, my) - 0.9) < 0.28 else 0


def side(z, x, y):
    """The cut at the base's edge: rock under the ridge, silt under the lake, else soil over gravel."""
    mx, my = x / S + PL.ox, y / S + PL.oy
    top = ground(mx, my) * S
    if ridge(mx, my) > 1.0:
        return 5
    return 6 if top > -0.03 * S and z > top - 0.9 * S else 7


land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S,
                   [M['kkGround'], M['kkFloor'], M['kkRoad'], M['kkLane'], M['kkRut'], M['kkCutRock'], M['kkCutSoil'], M['kkCutSilt']], pick,
                   rings=300, segs=900, side=side, side_rows=6)
XY = [(v.co.x / S + PL.ox, v.co.y / S + PL.oy) for v in land.data.vertices]
ZM = [(v.co.z - G) / S for v in land.data.vertices]
ATTRS = {'salt': [salt(x, y, z) for (x, y), z in zip(XY, ZM)], 'wet': [1.0 - smooth(z / 0.12) for z in ZM], 'deep': [smooth(-z / 2.0) for z in ZM],
         'ridge': [smooth((ridge(x, y) - 0.6) / 1.2) for x, y in XY]}
for attr, values in ATTRS.items():
    land.data.attributes.new(attr, 'FLOAT', 'POINT').data.foreach_set('value', values)
K = Kit(PL)

# the water, its edge tucked under the shore just inland of the waterline
LAKE = [(x, shore(x) - 2.0) for x in range(-42, 43, 2)] + [(42.0, 50.0), (-42.0, 50.0)]
K.clipped('water', LAKE, -DEPTH - 0.15, 0.0)
KEEP = []                                    # (x, y, r): ground already taken, kept clear of tufts and stones


# ------------------------------------------------------------------ the yurts
def roof(r):
    """A yurt's roof from the eave to the crown, as (radius, height) in metres, for a wall of radius r."""
    return [(1.045 * r, 1.68), (0.9 * r, 2.12), (0.68 * r, 2.62), (0.44 * r, 3.0), (0.9, 3.22)]


def roof_r(r, z):
    """The radius of a yurt's roof at height z."""
    prof = roof(r)
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return 0.0


def yurt(name, x, y, r, felt, door_a, pipe=None):
    """A yurt: its lattice wall wrapped in a reed screen below and felt above, under a woven band in blue and
    ochre; its domed felt roof on the curved poles, bound with ropes running up to the wooden crown with its
    arched cross bars; a painted door in its frame under the rolled felt flap, and a stove pipe."""
    z = min(ground(x + r * math.cos(t), y + r * math.sin(t)) for t in (0.0, 1.6, 3.1, 4.7)) - 0.05
    at = PL.p(x, y, z)
    lathe(f'{name}Wall', M[felt], [(0.0, 0.0), (r * S, 0.0), (r * S, 1.75 * S), (0.0, 1.75 * S)], at, segs=72)
    lathe(f'{name}Reed', M['kkReed'], [(0.0, 0.0), ((r + 0.05) * S, 0.0), ((r + 0.05) * S, 0.95 * S), (0.0, 0.95 * S)], at, segs=72)
    lathe(f'{name}Band', M['kkBand'], [(0.0, 1.3 * S), ((r + 0.06) * S, 1.3 * S), ((r + 0.06) * S, 1.62 * S), (0.0, 1.62 * S)], at, segs=72)
    lathe(f'{name}Stripe', M['kkOchre'], [(0.0, 1.43 * S), ((r + 0.08) * S, 1.43 * S), ((r + 0.08) * S, 1.49 * S), (0.0, 1.49 * S)], at, segs=72)
    lathe(f'{name}Roof', M[felt], [(rr * S, h * S) for rr, h in roof(r) + [(0.0, 3.28)]], at, segs=72, smooth=True)
    for zr in (1.98, 2.7):
        rr = roof_r(r, zr) + 0.05
        tube(f'{name}Rope{zr}', M['kkRope'], [PL.p(x + rr * math.cos(2 * math.pi * k / 48), y + rr * math.sin(2 * math.pi * k / 48), z + zr)
                                              for k in range(49)], 0.05 * S)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        tube(f'{name}Tie{k}', M['kkRope'], [PL.p(x + (roof_r(r, h) + 0.04) * math.cos(a), y + (roof_r(r, h) + 0.04) * math.sin(a), z + h)
                                            for h in (1.75, 2.12, 2.62, 3.0, 3.2)], 0.04 * S)
    lathe(f'{name}Crown', M['kkWood'], [(0.0, 3.18 * S), (1.0 * S, 3.18 * S), (1.0 * S, 3.38 * S), (0.0, 3.38 * S)], at, segs=36)
    for a in (0.3, 0.3 + math.pi / 2):
        c, s_ = math.cos(a), math.sin(a)
        for off in (-0.4, 0.0, 0.4):
            tube(f'{name}Bar{a:.1f}{off}', M['kkWood'], [PL.p(x + c * u - s_ * off, y + s_ * u + c * off, z + h)
                                                         for u, h in ((-0.95, 3.36), (-0.5, 3.6), (0.5, 3.6), (0.95, 3.36))], 0.06 * S)
    c, s_ = math.cos(door_a), math.sin(door_a)
    K.turned_box('wood', x + c * (r + 0.02), y + s_ * (r + 0.02), 0.26, 1.35, z, z + 1.72, door_a)
    K.turned_box('door', x + c * (r + 0.1), y + s_ * (r + 0.1), 0.26, 1.0, z, z + 1.52, door_a)
    K.turned_box('ochre', x + c * (r + 0.14), y + s_ * (r + 0.14), 0.24, 0.7, z + 0.95, z + 1.3, door_a)
    tube(f'{name}Flap', M[felt], [PL.p(x + c * (r + 0.22) - s_ * v, y + s_ * (r + 0.22) + c * v, z + 1.74) for v in (-0.75, 0.75)], 0.14 * S)
    if pipe is not None:
        px, py = x + 0.62 * r * math.cos(pipe), y + 0.62 * r * math.sin(pipe)
        tube(f'{name}Pipe', M['kkMetal'], [PL.p(px, py, z + 2.4), PL.p(px, py, z + 3.9)], 0.1 * S)
        cylinder(f'{name}PipeCap', M['kkMetal'], 0.2 * S, 0.12 * S, PL.p(px, py, z + 3.9), segs=12)
    KEEP.append((x, y, r + 1.2))


YURTS = [('yurtA', -14.0, -9.0, 3.2, 'kkFelt', -1.9, None), ('yurtB', -3.5, -4.0, 3.5, 'kkFelt', -1.75, 0.8),
         ('yurtC', 7.0, -10.0, 3.0, 'kkFeltGrey', -1.3, 2.2), ('yurtD', 15.0, -1.0, 3.1, 'kkFelt', -1.5, None)]
for spec in YURTS:
    yurt(*spec)

# the stack of dung cakes for the fire, the solar panel, the stone corral
DUNG = (-9.0, -4.2, 0.3)
K.turned_box('dung', DUNG[0], DUNG[1], 2.4, 1.2, ground(DUNG[0], DUNG[1]) - 0.1, ground(DUNG[0], DUNG[1]) + 1.0, DUNG[2])
for k in range(5):
    u = -0.95 + 0.475 * k
    K.blob('dung', DUNG[0] + u * math.cos(DUNG[2]), DUNG[1] + u * math.sin(DUNG[2]), ground(DUNG[0], DUNG[1]) + 1.0, 0.42, 0.55)
KEEP.append((DUNG[0], DUNG[1], 2.2))
PANEL = (-10.0, -13.8)
zp = ground(*PANEL)
K.box('metal', PANEL[0] - 0.9, PANEL[1] - 0.05, PANEL[0] - 0.8, PANEL[1] + 0.05, zp - 0.1, zp + 0.7)
K.box('metal', PANEL[0] + 0.8, PANEL[1] - 0.05, PANEL[0] + 0.9, PANEL[1] + 0.05, zp - 0.1, zp + 0.7)
K.prism_x('panel', PANEL[0] - 1.0, PANEL[0] + 1.0, [(PANEL[1] - 0.75, zp + 0.25), (PANEL[1] - 0.68, zp + 0.18), (PANEL[1] + 0.68, zp + 1.0),
                                                    (PANEL[1] + 0.61, zp + 1.07)])
KEEP.append((PANEL[0], PANEL[1], 1.8))
CORRAL = (22.0, -10.0, 4.5)
for j in range(40):
    a = 2 * math.pi * j / 40
    if abs(a - 3.6) > 0.3:
        x, y = CORRAL[0] + CORRAL[2] * math.cos(a), CORRAL[1] + CORRAL[2] * math.sin(a)
        K.blob('stone', x, y, ground(x, y) + 0.3, 0.55, 0.85)
        K.blob('stone', x + 0.2 * math.sin(a), y - 0.2 * math.cos(a), ground(x, y) + 0.8, 0.42, 0.85)
KEEP.append((CORRAL[0], CORRAL[1], CORRAL[2] + 1.0))

# the herders' hut of mud brick, its flat roof of poles and earth, its door and window
HX, HY = 6.0, 1.0
zh = min(ground(HX + u, HY + v) for u in (-2.5, 2.5) for v in (-2.0, 2.0)) - 0.1
K.box('adobe', HX - 2.5, HY - 2.0, HX + 2.5, HY + 2.0, zh, zh + 2.4)
K.box('mudRoof', HX - 2.8, HY - 2.3, HX + 2.8, HY + 2.3, zh + 2.4, zh + 2.7)
K.box('adobe', HX - 2.6, HY - 2.1, HX + 2.6, HY + 2.1, zh + 2.7, zh + 2.85)
K.box('door', HX - 1.6, HY - 2.08, HX - 0.6, HY - 1.95, zh, zh + 1.9)
K.box('wood', HX - 1.75, HY - 2.06, HX - 0.45, HY - 1.97, zh + 1.9, zh + 2.05)
K.box('glass', HX + 0.5, HY - 2.06, HX + 1.6, HY - 1.95, zh + 1.0, zh + 1.8)
K.box('wood', HX + 0.4, HY - 2.1, HX + 1.7, HY - 1.95, zh + 0.9, zh + 1.0)
for k in range(6):
    K.box('wood', HX - 2.3 + 0.9 * k, HY - 2.45, HX - 2.15 + 0.9 * k, HY - 2.25, zh + 2.45, zh + 2.6)
KEEP.append((HX, HY, 3.8))


# ------------------------------------------------------------------ the road's traffic: the truck raising dust, the jeep at the camp
def along(cx, cy, a, u, v=0.0):
    return cx + math.cos(a) * u - math.sin(a) * v, cy + math.sin(a) * u + math.cos(a) * v


def wheels(name, specs):
    """Wheels as one mesh: (x, y, hub height, heading, radius, width) each."""
    bm = bmesh.new()
    for x, y, zh, a, r, w in specs:
        m = Matrix.Translation(PL.p(x, y, zh)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20, radius1=r * S, radius2=r * S, depth=w * S, matrix=m)
    return finish(name, bm, M['kkTyre'])


def part(role, cx, cy, a, u, v, length, width, z0, z1):
    K.turned_box(role, *along(cx, cy, a, u, v), length, width, z0, z1, a)


TX = 12.0
TA = road_a(TX)
TRUCK = along(TX, road_y(TX), TA, 0.0, -1.7)
zt = ground(*TRUCK)
part('chassis', *TRUCK, TA, -0.3, 0.0, 7.8, 1.0, zt + 0.75, zt + 1.05)
part('chassis', *TRUCK, TA, 4.55, 0.0, 0.22, 2.5, zt + 0.7, zt + 1.1)
part('cab', *TRUCK, TA, 3.4, 0.0, 2.2, 2.45, zt + 1.05, zt + 3.3)
part('cab', *TRUCK, TA, 3.35, 0.0, 2.1, 2.35, zt + 3.3, zt + 3.48)
part('glass', *TRUCK, TA, 4.5, 0.0, 0.08, 2.15, zt + 2.2, zt + 3.05)
for v in (-1.0, 1.0):
    part('glass', *TRUCK, TA, 3.95, v * 1.23, 0.7, 0.04, zt + 2.2, zt + 3.0)
    part('lamp', *TRUCK, TA, 4.56, v * 0.85, 0.06, 0.38, zt + 1.2, zt + 1.45)
part('metal', *TRUCK, TA, 1.4, -1.05, 1.0, 0.5, zt + 0.8, zt + 1.3)
part('bed', *TRUCK, TA, -1.15, 0.0, 6.5, 2.5, zt + 1.05, zt + 2.0)
part('tarp', *TRUCK, TA, -1.15, 0.0, 6.4, 2.44, zt + 2.0, zt + 3.0)
part('tarp', *TRUCK, TA, -1.15, 0.0, 6.4, 2.0, zt + 3.0, zt + 3.22)
wheels('truckWheels', [(*along(*TRUCK, TA, u, v), zt + 0.55, TA, 0.55, 0.42) for u in (3.3, -2.0, -3.3) for v in (-1.02, 1.02)])
DUST = []
for k in range(9):
    u = -5.0 - 1.3 * k
    x, y = along(*TRUCK, TA, u, rng.uniform(-0.6, 0.6))
    DUST.append((PL.p(x, y, ground(x, y) + 0.5 + 0.09 * k), (0.8 + 0.1 * k) * S, 0.75))
blob_cloud('dust', M['kkDust'], DUST, subdivisions=2)
KEEP.append((*along(*TRUCK, TA, -6.0), 8.0))
KEEP.append((TRUCK[0], TRUCK[1], 6.0))

JEEP = (1.5, -11.5)
JA = 1.9
zj = ground(*JEEP)
part('jeep', *JEEP, JA, 0.0, 0.0, 4.6, 1.9, zj + 0.45, zj + 1.3)
part('jeep', *JEEP, JA, -0.65, 0.0, 3.1, 1.8, zj + 1.3, zj + 1.95)
part('glass', *JEEP, JA, -0.6, 0.0, 2.9, 1.84, zj + 1.4, zj + 1.84)
part('glass', *JEEP, JA, 0.89, 0.0, 0.06, 1.6, zj + 1.36, zj + 1.86)
part('jeep', *JEEP, JA, -0.65, 0.0, 3.2, 1.84, zj + 1.92, zj + 2.0)
part('chassis', *JEEP, JA, -0.8, 0.0, 2.4, 1.5, zj + 2.0, zj + 2.12)
part('chassis', *JEEP, JA, 2.35, 0.0, 0.14, 1.9, zj + 0.4, zj + 0.75)
for v in (-1.0, 1.0):
    part('lamp', *JEEP, JA, 2.31, v * 0.66, 0.04, 0.3, zj + 0.95, zj + 1.15)
wheels('jeepWheels', [(*along(*JEEP, JA, u, v), zj + 0.4, JA, 0.4, 0.3) for u in (1.45, -1.45) for v in (-0.86, 0.86)]
       + [(*along(*JEEP, JA, -2.42, 0.0), zj + 1.0, JA + math.pi / 2, 0.38, 0.25)])
KEEP.append((JEEP[0], JEEP[1], 3.5))

# the telegraph poles along the road, their wires sagging between them
TOPS = []
for x0 in (-17.0, 0.0, 14.0, 28.0):
    a = road_a(x0)
    x, y = along(x0, road_y(x0), a, 0.0, 6.0)
    zg = ground(x, y)
    tube(f'pole{x0:.0f}', M['kkPole'], [PL.p(x, y, zg - 0.2), PL.p(x, y, zg + 6.5)], 0.13 * S)
    part('pole', x, y, a, 0.0, 0.0, 0.14, 1.5, zg + 6.0, zg + 6.15)
    TOPS.append([(*along(x, y, a, 0.0, v), zg + 6.2) for v in (-0.62, 0.62)])
    KEEP.append((x, y, 1.0))
for p, q in zip(TOPS, TOPS[1:]):
    for (ax, ay, az), (bx, by, bz) in zip(p, q):
        tube(f'wire{ax:.0f}{ay:.0f}', M['kkWire'], [PL.p(ax + (bx - ax) * t, ay + (by - ay) * t, az + (bz - az) * t - 1.6 * t * (1 - t))
                                                    for t in (0.0, 0.2, 0.4, 0.5, 0.6, 0.8, 1.0)], 0.035 * S)


# ------------------------------------------------------------------ the yaks
def yak(name, x, y, a, coats, pose):
    """A yak: its deep body with the hump over the shoulders, the long hair hanging in a skirt nearly to the
    ground, the low broad head with its upcurved horns, the bushy tail; grazing, standing or lying down.
    Drawn 1.5 times life size so it reads."""
    g = 1.5
    c, s_ = math.cos(a), math.sin(a)
    z = ground(x, y)
    drop = 0.45 if pose == 'rest' else 0.0

    def at(u, v, w):
        return PL.p(x + g * (c * u - s_ * v), y + g * (s_ * u + c * v), z + g * w)
    hx, hz = {'graze': (0.98, 0.42), 'stand': (0.98, 0.98), 'rest': (0.86, 0.72)}[pose]
    blob_cloud(name, M[coats[0]], [(at(-0.5, 0.0, 1.0 - drop), 0.5 * g * S, 0.85), (at(0.0, 0.0, 1.08 - drop), 0.55 * g * S, 0.85),
                                   (at(0.42, 0.0, 1.18 - drop), 0.52 * g * S, 0.85), (at(0.32, 0.0, 1.45 - drop), 0.34 * g * S, 0.9),
                                   (at(-0.42, 0.0, 0.6 - 0.6 * drop), 0.5 * g * S, 0.8), (at(0.28, 0.0, 0.62 - 0.6 * drop), 0.52 * g * S, 0.8),
                                   (at(-1.06, 0.0, 0.42 - drop * 0.8), 0.16 * g * S, 1.2)], subdivisions=2)
    blob_cloud(f'{name}Head', M[coats[1]], [(at(hx, 0.0, hz), 0.27 * g * S, 0.95), (at(hx + 0.2, 0.0, hz - 0.12), 0.16 * g * S, 0.9)], subdivisions=2)
    tube(f'{name}Tail', M[coats[0]], [at(-0.96, 0.0, 1.0 - drop), at(-1.04, 0.0, 0.7 - drop), at(-1.06, 0.0, 0.5 - drop * 0.8)], 0.07 * g * S)
    for v in (-1.0, 1.0):
        tube(f'{name}Horn{v:.0f}', M['kkHorn'], [at(hx - 0.04, v * 0.16, hz + 0.1), at(hx - 0.02, v * 0.36, hz + 0.18),
                                                 at(hx + 0.02, v * 0.41, hz + 0.36), at(hx - 0.03, v * 0.34, hz + 0.5)], 0.045 * g * S)
    if pose != 'rest':
        for u in (-0.5, 0.42):
            for v in (-0.2, 0.2):
                tube(f'{name}Leg{u}{v}', M[coats[0]], [at(u, v, 0.45), at(u + 0.02, v, 0.0)], 0.085 * g * S)
    KEEP.append((x, y, 2.6))


YAKS = [(x, shore(x) - inland, a, coat, pose) for x, inland, a, coat, pose in (
    (-28.0, 3.0, 0.3, 0, 'graze'), (-22.5, 1.8, 2.4, 2, 'stand'), (-16.5, 4.0, 4.2, 1, 'rest'), (-9.0, 2.2, 0.8, 0, 'graze'),
    (3.0, 2.6, 2.9, 3, 'graze'), (9.5, 1.9, 5.5, 2, 'stand'), (20.0, 2.8, 1.5, 0, 'graze'), (27.0, 3.4, 3.3, 1, 'graze'))]
YAKS += [(-19.0, -17.0, 1.0, 1, 'rest'), (-6.5, -16.0, 3.4, 0, 'rest'), (10.5, -16.5, 0.3, 2, 'stand'), (22.5, -8.8, 2.2, 1, 'rest'),
         (20.8, -11.5, 5.0, 3, 'rest'), (-5.0, -33.5, 0.5, 2, 'graze'), (8.0, -31.5, 2.6, 0, 'graze'), (18.5, -28.5, 5.9, 1, 'stand')]
for k, (x, y, a, coat, pose) in enumerate(YAKS):
    yak(f'yak{k}', x, y, a, YAK_COATS[coat], pose)


# ------------------------------------------------------------------ teresken tufts and stones on the bare ground
def clear(x, y, room):
    """Bare shore ground with room to spare: not the water, the salt, the ridge, the road or the track, nor
    anything already placed."""
    zg = ground(x, y)
    if PL.r(x, y) > PL.reach - 1.5 or zg < 0.15 or ridge(x, y) > 0.6 or salt(x, y, zg) > 0.42:
        return False
    if abs(road_d(x, y)) < 4.8 or track_d(x, y) < 1.8:
        return False
    return all(math.hypot(x - kx, y - ky) > kr + room for kx, ky, kr in KEEP)


placed, tries = 0, 0
while placed < 230 and tries < 8000:
    tries += 1
    x, y = rng.uniform(-PL.reach, PL.reach), rng.uniform(-PL.reach, PL.reach)
    if clear(x, y, 0.4):
        K.blob('tuft' if rng.random() < 0.6 else 'tuftPale', x, y, ground(x, y) + 0.1, rng.uniform(0.28, 0.55), 0.6)
        placed += 1
placed, tries = 0, 0
while placed < 16 and tries < 4000:
    tries += 1
    x, y = rng.uniform(-PL.reach, PL.reach), rng.uniform(-PL.reach, PL.reach)
    if clear(x, y, 1.0):
        r = rng.uniform(0.4, 1.0)
        K.blob('stone', x, y, ground(x, y) + 0.2 * r, r, 0.6)
        KEEP.append((x, y, r))
        placed += 1

# ------------------------------------------------------------------ herders at the camp, visitors by the jeep and at the water
SPOTS = [(-2.9, -8.6), (-5.4, -8.9), (-8.0, -6.0), (3.2, -12.8), (2.9, -10.2), (-5.0, shore(-5.0) - 1.3), (-3.6, shore(-3.6) - 1.8),
         (17.0, -8.5), (-3.2, -32.5), (13.5, -5.2), (-12.5, -13.4), (6.0, -1.8)]
K.people([(x, y, ground(x, y)) for x, y in SPOTS], PL.people_scale(1.3), seed=3914)

K.build({'water': M['kkWater'], 'wood': M['kkWood'], 'door': M['kkDoor'], 'ochre': M['kkOchre'], 'metal': M['kkMetal'], 'panel': M['kkPanel'],
         'dung': M['kkDung'], 'stone': M['kkStone'], 'tuft': M['kkTuft'], 'tuftPale': M['kkTuftPale'], 'chassis': M['kkChassis'],
         'cab': M['kkCab'], 'glass': M['kkGlass'], 'lamp': M['kkLamp'], 'bed': M['kkBed'], 'tarp': M['kkTarp'], 'jeep': M['kkJeep'],
         'pole': M['kkPole'], 'adobe': M['kkAdobe'], 'mudRoof': M['kkMudRoof']})

R_TURN = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('karakul')
