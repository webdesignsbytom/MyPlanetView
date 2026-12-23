# Pola Island, Tutuila, American Samoa, in the high-quality look (hq.py, parts.py), laid out in metres and kept low:
# the sea stack of Pola'uta as a museum model, rising sheer from Vatia Bay. Its basalt walls stand in columns, with an
# irregular plan, stepped back in ledges crowded with white terns and boobies, streaked dark by rain and white below
# the ledges; its top is forested. A smaller stack stands beside it, surf breaking white round both. Across the
# water, Tutuila's rocky shore: boulders and surf, a low rocky bank, the coastal road on its terrace ending at a
# viewpoint where visitors stand at the rail, a little cove with a fale on its sand, palms, and steep forested slopes
# rising behind. Seabirds wheel round the stack and a fishing boat is out on the bay.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P pola-island.py -- pola-island-1024.png 1024 pola-island.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.036, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1201)
POLA = (-4.0, -6.0, 9.0, 38.0, 11)           # the stack: its middle, its radius and height, metres, and the seed of its shape
LITTLE = (14.0, -14.0, 4.2, 17.0, 23)        # the smaller stack beside it
LEDGES = [(0.34, 1.2, 1.1), (0.52, 4.0, 1.4), (0.7, 2.5, 1.0), (0.83, 5.3, 1.2)]   # Pola's ledges: height (of its height), angle, half-reach
VIEW = (16.0, 3.0)                           # the viewpoint's pad: its middle along x and how far it lies inland of the shore
COVE = (26.0, 4.0)                           # the little cove with the fale: its middle along x and its half-width
R_EDGE = 1.495                               # the water's section at the base's edge (units)
ZB = -2.25                                   # the section's foot, metres: below the bay's floor, above the base's underside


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


def basalt():
    """The stacks' basalt: dark grey-brown, streaked down its columns by rain, darker in places, white with the birds'
    droppings in streaks below the ledges, mossy green in patches higher up."""
    mat = cavity(material('plBasalt', '#4f4943', 0.85, vary='#47423d', vary_scale=10, bump=0.6, bump_scale=120), 0.04, 0.45)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mix_in(mat, ranged(mat, noise(mat, 2.5, 1.6, 3.0), 0.5, 0.66, 0.6), '#3a3631')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], sep.inputs[0])
    high = ranged(mat, sep.outputs['Z'], PL.p(0.0, 0.0, 6.0).z, PL.p(0.0, 0.0, 22.0).z, 1.0)
    mix_in(mat, times(mat, high, ranged(mat, noise(mat, 1.4, 2.5, 2.0), 0.6, 0.72, 0.7)), '#d9d5ca')
    mix_in(mat, times(mat, high, ranged(mat, noise(mat, 4.0, 2.0, 2.0), 0.58, 0.7, 0.6)), '#5b7438')
    return mat


def ground_mat():
    """The ground, painted by its attributes and blending at their edges: the slopes' green; the forest floor
    ('forest'); the shore's dark basalt ('rocky'); the cove's sand ('sand'); the road ('road') and the viewpoint's
    concrete ('pad'); under the bay the reef flat's pale sand ('sea') and the blue of deeper water ('deep')."""
    mat = material('plGround', '#5f8f3c', 0.95, vary='#578637', vary_scale=8, bump=0.35, bump_scale=250)
    mix_in(mat, ranged(mat, noise(mat, 6.0, 1.0, 2.0), 0.5, 0.66, 0.45), '#74a048')
    mix_in(mat, attribute(mat, 'forest'), '#34502a')
    rocky = attribute(mat, 'rocky')
    mix_in(mat, rocky, '#4d4843')
    mix_in(mat, times(mat, rocky, ranged(mat, noise(mat, 1.0, 1.0, 3.0), 0.5, 0.66, 0.5)), '#625c55')
    mix_in(mat, attribute(mat, 'sand'), '#ddcfaa')
    mix_in(mat, attribute(mat, 'road'), '#55585b')
    mix_in(mat, attribute(mat, 'pad'), '#b3aea3')
    mix_in(mat, attribute(mat, 'sea'), '#cfc6a6')
    mix_in(mat, attribute(mat, 'deep'), '#1d5f86')
    return cavity(mat, 0.04, 0.55)


def water():
    """The bay: clear, refracting, its colour deepening the farther light goes through it; shadows pass."""
    mat = material('plSea', '#f4fcfb', 0.02, bump=0.06, bump_scale=60, transmission=1.0)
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
    vol.inputs['Color'].default_value = lin('#2aa6c4')
    vol.inputs['Density'].default_value = 8.0
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
    return mat


def water_cut():
    """The bay in section at the base's edge, as in a museum model: a flat matte blue, darker with depth; seen from
    inside, the bay going on beyond the edge; no shadow cast."""
    mat = material('plWaterCut', '#25809c', 0.8)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    n['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.1
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs['Vector'])
    span = n.new('ShaderNodeMapRange')
    span.inputs['From Min'].default_value = PL.p(0.0, 0.0, ZB).z
    span.inputs['From Max'].default_value = PL.p(0.0, 0.0, 0.0).z
    l.new(sep.outputs['Z'], span.inputs['Value'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = lin('#174f68')
    ramp.color_ramp.elements[1].color = lin('#2a87a4')
    l.new(span.outputs['Result'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    beyond = n.new('ShaderNodeBsdfDiffuse')
    beyond.inputs['Color'].default_value = lin('#174f68')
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


M['plGround'] = ground_mat()
M['plCutSoil'] = material('plCutSoil', '#6b5c4b', 0.95, vary='#615345', vary_scale=6, bump=0.4, bump_scale=200)
M['plCutRock'] = material('plCutRock', '#5a5550', 0.9, vary='#514c48', vary_scale=6, bump=0.5, bump_scale=120)
M['plSea'] = water()
M['plWaterCut'] = water_cut()
M['plFoam'] = material('plFoam', '#f4f7f6', 0.6, vary='#e6ecea', vary_scale=40)
M['plBasalt'] = basalt()
M['plBoulder'] = cavity(material('plBoulder', '#4a4540', 0.85, vary='#423e3a', vary_scale=20, bump=0.6, bump_scale=200), 0.02, 0.5)
M['plBird'] = material('plBird', '#f6f5f0', 0.6)
M['plConcrete'] = material('plConcrete', '#bdb8ad', 0.85, vary='#b3ada2', vary_scale=30, bump=0.2, bump_scale=300)
M['plRail'] = material('plRail', '#7d6a52', 0.8, vary='#715f49', vary_scale=60)
M['plThatch'] = cavity(material('plThatch', '#b8955a', 0.95, vary='#a9864f', vary_scale=200, bump=0.8, bump_scale=900), 0.02, 0.5)
M['plPost'] = material('plPost', '#6a5640', 0.85, vary='#5f4d39', vary_scale=60)
M['plSign'] = material('plSign', '#4f6a4a', 0.6)
M['plHull'] = material('plHull', '#e8e6e0', 0.4, coat=0.3)
M['plHullBand'] = material('plHullBand', '#3f6d8f', 0.4, coat=0.3)
M['plMotor'] = material('plMotor', '#2a2c2f', 0.5)
M['plCar'] = material('plCar', '#e6e6e2', 0.35, coat=0.4)
M['plGlass'] = material('plGlass', '#2d3d4c', 0.1)
M['plTyre'] = material('plTyre', '#1f1f21', 0.85)
M['plPalmTrunk'] = cavity(material('plPalmTrunk', '#7d6a55', 0.9, vary='#6f5d4a', vary_scale=200, bump=0.8, bump_scale=900), 0.02, 0.5)
M['plPalm'] = material('plPalm', '#4f8a34', 0.7, vary='#5c983b', vary_scale=40, sss=0.1)
M['plPalmLight'] = material('plPalmLight', '#6c9c3d', 0.7, vary='#79a845', vary_scale=40, sss=0.1)
LEAVES = []
for k, (c, v) in enumerate((('#2f6b2e', '#2a6229'), ('#3f7d32', '#38732d'), ('#2a5c33', '#25542e'), ('#4f8a3a', '#468033'), ('#356f3d', '#2f6637'))):
    LEAVES.append(material(f'plLeaf{k}', c, 0.8, vary=v, vary_scale=20, bump=0.5, bump_scale=120, sss=0.05))


# ------------------------------------------------------------------ the stacks: basalt columns with an irregular plan, ledges, a forested top
def stack_radius(spec, th, z, ledges=()):
    """How far the stack's wall stands from its middle at the angle th and the height z (metres above the sea): lobed
    and fluted in columns, a little wider at its foot, stepped back above each ledge."""
    r0, height, seed = spec[2], spec[3], spec[4]
    lobes = sum(s * smooth(1.0 - ang(th, a) / w) for a, s, w in ((0.6 * seed, 0.28, 1.0), (1.9 * seed, 0.2, 0.8), (3.1 * seed, -0.18, 0.7)))
    stretch = 0.3 * math.cos(2.0 * (th - 0.35 * seed))
    wobble = 0.3 * (vnoise(1.3 * math.cos(th) + seed, 1.3 * math.sin(th) + z / 7.0) - 0.5)
    flutes = 0.04 * abs(math.sin(13.0 * th + 1.5 * vnoise(2.0 * math.cos(th), 2.0 * math.sin(th) + z / 5.0)))
    r = r0 * (1.0 + stretch + lobes + wobble + flutes) * (1.0 - 0.18 * z / height) * (1.0 + 0.22 * smooth((1.5 - z) / 3.0))
    for f, a, w in ledges:
        r -= 0.45 * smooth((z - f * height) / 0.4) * smooth(1.0 - ang(th, a) / w)
    return r


def stack(name, spec, ledges=()):
    """A sea stack from below the sea floor to its rounded top."""
    cx, cy, height = spec[0], spec[1], spec[3]
    rings = []
    count = int((height + 3.5) / 0.4)
    for i in range(count + 1):
        z = -3.5 + (height + 3.5) * i / count
        dome = max(0.0, (z - 0.88 * height) / (0.12 * height))
        shrink = math.sqrt(max(0.0, 1.0 - dome * dome)) if dome < 1.0 else 0.0
        rings.append([PL.p(cx + stack_radius(spec, th, z, ledges) * max(shrink, 0.02) * math.cos(th),
                           cy + stack_radius(spec, th, z, ledges) * max(shrink, 0.02) * math.sin(th), z)
                      for th in [2 * math.pi * j / 56 for j in range(56)]])
    loft(name, M['plBasalt'], rings, cap=True, smooth=True)


stack('pola', POLA, LEDGES)
stack('little', LITTLE)


def on_wall(spec, th, z, ledges=(), out=0.0):
    r = stack_radius(spec, th, z, ledges) + out
    return spec[0] + r * math.cos(th), spec[1] + r * math.sin(th)


# ------------------------------------------------------------------ the ground: Tutuila's shore across the bay, and the bay's floor
def coast(x):
    """Where the back shore meets the water, y at x: curving back towards the rim at both ends."""
    return 10.0 + 3.0 * math.sin(x / 11.0 + 0.5) + 1.5 * (vnoise(x / 6.0, 4.0) - 0.5) + 8.0 * smooth((abs(x) - 22.0) / 14.0)


def cove(x):
    """The little cove's sand, 0 to 1 along the shore."""
    return smooth((COVE[1] - abs(x - COVE[0])) / 2.5)


def site(x, y):
    """The ground at (x, y): (height, dark rock of the shore, sand, reef flat, depth). Boulders and a low rocky bank at
    the water, the road's terrace, then the forested slope; the bank sinks into sand at the cove and fades away
    before the rim; everything above a metre rounds down to the edge."""
    t = y - coast(x)
    fade = smooth((PL.reach - 8.0 - math.hypot(x, y)) / 8.0) * (1.0 - cove(x))
    if t >= 0.0:
        bank = 2.4 * fade * smooth((t - 2.5) / 2.0) + 0.6 * smooth((t - 1.0) / 3.0) * (1.0 - fade)
        z = 1.2 * smooth(t / 2.5) * (1.0 - 0.6 * cove(x)) + bank + 0.03 * max(0.0, t - 4.5)
        z += 12.5 * smooth((t - 9.5) / 22.0) ** 0.9 * (0.85 + 0.3 * vnoise(x / 9.0, y / 9.0))
        z += 1.2 * (vnoise(x / 4.0, y / 4.0) - 0.5) * smooth((t - 10.0) / 4.0)
        z += 0.35 * (vnoise(x / 0.9, y / 0.9) - 0.5) * (1.0 - smooth((t - 4.5) / 0.5)) * (1.0 - cove(x))
        rocky = (1.0 - smooth((t - 4.4) / 0.5)) * (1.0 - cove(x))
        sand, sea, deep = cove(x) * (1.0 - smooth((t - 4.0) / 1.0)), 0.0, 0.0
    else:
        z = -0.15 - 1.85 * smooth(-t / 9.0) + 0.3 * (vnoise(x / 2.0, y / 2.0) - 0.5) * (1.0 - smooth(-t / 10.0))
        deep = max(smooth((-z - 0.7) / 1.2), smooth((math.hypot(x, y) - PL.reach + 1.0) / 0.4))
        rocky, sand, sea = (1.0 - smooth(-t / 4.0)) * (1.0 - cove(x)), 0.0, 1.0
    if z > 1.0:
        z = 1.0 + (z - 1.0) * (0.12 + 0.88 * smooth((PL.reach - math.hypot(x, y)) / 9.0))
    return z, rocky, sand, sea, deep


def ground(x, y):
    return site(x, y)[0]


def road_line():
    return [(x, coast(x) + 7.0) for x in [-PL.reach + 2.0 * k for k in range(int((PL.reach + VIEW[0] + 4.0) / 2.0))]]


ROAD = road_line()


def to_line(pts, x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-9)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def pad(x, y):
    """The viewpoint's pad, 0 to 1."""
    t = y - coast(x)
    return smooth((4.5 - abs(x - VIEW[0])) / 0.3) * smooth((t - VIEW[1] + 0.2) / 0.3) * smooth((VIEW[1] + 3.5 - t) / 0.3)


def forest(x, y):
    """How much of the forest stands here: on the slope above the road, off the cove."""
    t = y - coast(x)
    return smooth((t - 10.5 - 2.0 * vnoise(x / 6.0, y / 6.0)) / 1.5) * (1.0 - cove(x))


def paint(x, y):
    """The ground's attributes at (x, y), each 0 to 1, in the order of NAMES."""
    rocky, sand, sea, deep = site(x, y)[1:]
    road = (1.0 - smooth((to_line(ROAD, x, y) - 2.0) / 0.4)) * (1.0 - sea)
    return smooth((forest(x, y) - 0.25) / 0.3), rocky, sand, road, pad(x, y), sea, deep


NAMES = ('forest', 'rocky', 'sand', 'road', 'pad', 'sea', 'deep')


def pick(z, nz, x, y):
    """The whole top is one material, painted by its attributes."""
    return 0


def side(z, x, y):
    """The cut at the base's edge: soil over rock."""
    return 1 if z > ground(x / S + PL.ox, y / S + PL.oy) * S - 1.2 * S else 2


land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M['plGround'], M['plCutSoil'], M['plCutRock']], pick,
                   rings=300, segs=900, side=side, side_rows=6)
PAINT = [paint(v.co.x / S + PL.ox, v.co.y / S + PL.oy) for v in land.data.vertices]
for k, name in enumerate(NAMES):
    land.data.attributes.new(name, 'FLOAT', 'POINT').data.foreach_set('value', [row[k] for row in PAINT])
K = Kit(PL)

# ------------------------------------------------------------------ the bay, the surf round the stacks and along the shore, the boulders


def bay():
    """The bay: its surface level right to the base's edge, and there its matte section down below the floor, a crisp
    square corner between the two."""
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
    multi('bay', bm, [M['plSea'], M['plWaterCut']], smooth=False)


bay()
FOAM = []
for spec, ledges in ((POLA, LEDGES), (LITTLE, ())):
    for j in range(int(spec[2] * 9)):
        th = 2 * math.pi * j / int(spec[2] * 9) + rng.uniform(-0.05, 0.05)
        for out in (0.25, 0.9, 1.7):
            if rng.random() < 1.0 - 0.3 * out:
                x, y = on_wall(spec, th, 0.0, ledges, out + rng.uniform(-0.2, 0.2))
                FOAM.append((PL.p(x, y, 0.03), rng.uniform(0.35, 0.7) * S, 0.22))
x = -PL.reach
while x < PL.reach:
    for out in (0.3, 1.2):
        y = coast(x) - out + rng.uniform(-0.3, 0.3)
        if PL.r(x, y) < PL.reach - 1.0 and rng.random() < 0.85:
            FOAM.append((PL.p(x, y, 0.03), rng.uniform(0.4, 0.75) * S, 0.22))
    x += 0.9
blob_cloud('foam', M['plFoam'], FOAM, subdivisions=2)
BOULDERS = []
for k in range(160):                         # the boulders along the shore, from the water up the bench
    x = -PL.reach + 2 * PL.reach * k / 160 + rng.uniform(-0.3, 0.3)
    y = coast(x) + rng.uniform(-1.2, 2.2)
    if PL.r(x, y) < PL.reach - 1.5 and cove(x) < 0.3:
        BOULDERS.append((PL.p(x, y, ground(x, y) - 0.1), rng.uniform(0.35, 0.9) * S, 0.65))
for spec, ledges in ((POLA, LEDGES), (LITTLE, ())):
    left = int(spec[2] * 4)
    while left > 0:                           # fallen blocks round the stacks' feet, breaking the surface
        left -= 1
        th = rng.uniform(0.0, 2 * math.pi)
        x, y = on_wall(spec, th, 0.0, ledges, rng.uniform(0.2, 1.2))
        BOULDERS.append((PL.p(x, y, rng.uniform(-0.5, -0.1)), rng.uniform(0.5, 1.1) * S, 0.7))
blob_cloud('boulders', M['plBoulder'], BOULDERS, subdivisions=1)

# ------------------------------------------------------------------ the seabirds: terns and boobies crowding Pola's ledges, others wheeling round
BIRDS = []
for f, a, w in LEDGES:
    z = f * POLA[3] + 0.12
    left = int(26 * w)
    while left > 0:
        left -= 1
        th = a + rng.uniform(-0.85, 0.85) * w
        if smooth(1.0 - ang(th, a) / w) > 0.4:
            x, y = on_wall(POLA, th, z - 0.6, LEDGES, -0.2)
            BIRDS.append((PL.p(x, y, z), 0.16 * S, 1.2))
            BIRDS.append((PL.p(x + 0.12 * math.cos(th), y + 0.12 * math.sin(th), z + 0.2), 0.09 * S, 1.0))
while len(BIRDS) < 300:                      # more in flocks on the stack's walls
    th0, z0 = rng.uniform(0.0, 2 * math.pi), rng.uniform(0.3, 0.85) * POLA[3]
    n = rng.randint(6, 11)
    while n > 0:
        th, z = th0 + rng.uniform(-0.12, 0.12), z0 + rng.uniform(-0.9, 0.9)
        x, y = on_wall(POLA, th, z, LEDGES, 0.08)
        BIRDS.append((PL.p(x, y, z), 0.16 * S, 1.2))
        n -= 1
blob_cloud('birds', M['plBird'], BIRDS, subdivisions=1)
for k in range(16):                          # birds on the wing: a shallow V of two wings
    a, d = rng.uniform(0.0, 2 * math.pi), rng.uniform(POLA[2] + 3.0, POLA[2] + 13.0)
    x, y, z = POLA[0] + d * math.cos(a), POLA[1] + d * math.sin(a), rng.uniform(14.0, 36.0)
    heading = rng.uniform(0.0, 2 * math.pi)
    span = rng.uniform(0.6, 0.9)
    left = (x + span * math.cos(heading + 2.0), y + span * math.sin(heading + 2.0), z + 0.25)
    right = (x + span * math.cos(heading - 2.0), y + span * math.sin(heading - 2.0), z + 0.25)
    tube(f'bird{k}', M['plBird'], [PL.p(*left), PL.p(x, y, z), PL.p(*right)], 0.06 * S)


# ------------------------------------------------------------------ the forest: on the stacks' tops and on the slopes across the bay
def crowns(into, x, y, zt, r):
    tone = rng.randrange(5)
    into[tone].append((PL.p(x, y, zt), 0.9 * r * S, 0.8))
    if rng.random() < 0.6:
        a = rng.uniform(0.0, 2 * math.pi)
        into[tone].append((PL.p(x + 0.5 * r * math.cos(a), y + 0.5 * r * math.sin(a), zt - 0.25 * r), 0.62 * r * S, 0.8))


CROWNS = ([], [], [], [], [])
for spec, ledges in ((POLA, LEDGES), (LITTLE, ())):
    cx, cy, r0, height = spec[0], spec[1], spec[2], spec[3]
    placed = 0
    while placed < int(r0 * r0 * 0.45):
        a = rng.uniform(0.0, 2 * math.pi)
        wall = stack_radius(spec, a, 0.88 * height, ledges)
        f = 0.8 * math.sqrt(rng.random())
        d = f * wall
        rr = rng.uniform(1.4, 2.2)
        top = 0.88 * height + 0.12 * height * math.sqrt(1.0 - f * f)
        crowns(CROWNS, cx + d * math.cos(a), cy + d * math.sin(a), top + 0.45 * rr, rr)
        placed += 1
for gx in range(-18, 19):
    for gy in range(4, 19):
        x, y = gx * 2.8 + rng.uniform(-0.9, 0.9), gy * 2.8 + rng.uniform(-0.9, 0.9)
        r = rng.uniform(1.6, 2.6)
        if PL.r(x, y) > PL.reach - 1.1 * r - 0.4 or forest(x, y) < 0.5:
            continue
        crowns(CROWNS, x, y, ground(x, y) + rng.uniform(3.0, 5.0), r)
for k, group in enumerate(CROWNS):
    blob_cloud(f'forest{k}', LEAVES[k], group, subdivisions=2)


# ------------------------------------------------------------------ palms along the road and at the cove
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


PALMS = []
tries = 0
while len(PALMS) < 13 and tries < 6000:
    tries += 1
    x = rng.uniform(-PL.reach, PL.reach)
    y = coast(x) + (rng.uniform(1.5, 3.5) if cove(x) > 0.5 else rng.uniform(9.0, 11.0))
    if PL.r(x, y) < PL.reach - 4.0 and to_line(ROAD, x, y) > 2.6 and pad(x, y) < 0.1 and abs(x - COVE[0]) > 2.5 \
            and all(math.hypot(x - px, y - py) > 4.5 for px, py in PALMS):
        PALMS.append((x, y))
FRONDS = [bmesh.new(), bmesh.new()]
for k, (x, y) in enumerate(PALMS):
    h = rng.uniform(6.0, 8.5)
    z0 = ground(x, y)
    lean = -math.pi / 2 + rng.uniform(-0.6, 0.6)
    top = (x + 1.2 * math.cos(lean), y + 1.2 * math.sin(lean), z0 + h)
    tube(f'palmTrunk{k}', M['plPalmTrunk'], [PL.p(x, y, z0 - 0.3), PL.p(x + 0.5 * math.cos(lean), y + 0.5 * math.sin(lean), z0 + 0.55 * h), PL.p(*top)],
         0.16 * S)
    for j in range(10):
        frond(FRONDS[j % 2], top[0], top[1], top[2], 2 * math.pi * j / 10 + k, rng.uniform(3.0, 3.8), rng.uniform(0.4, 0.7), rng.uniform(1.8, 2.6), 0.45)
finish('palmFronds', FRONDS[0], M['plPalm'], smooth_all=True)
finish('palmFrondsLight', FRONDS[1], M['plPalmLight'], smooth_all=True)

# ------------------------------------------------------------------ the viewpoint: its pad at the end of the road, its rail, its sign, a car
VX = VIEW[0]
VY0 = coast(VX) + VIEW[1]
ZP = max(ground(VX + u, VY0 + v) for u in (-4.0, 0.0, 4.0) for v in (0.0, 3.5)) + 0.1
K.box('concrete', VX - 4.5, VY0, VX + 4.5, VY0 + 3.5, ZP - 1.2, ZP)
for k in range(10):
    x = VX - 4.3 + 8.6 * k / 9
    K.box('rail', x - 0.06, VY0 + 0.1, x + 0.06, VY0 + 0.22, ZP, ZP + 1.0)
for z in (ZP + 0.5, ZP + 0.95):
    K.box('rail', VX - 4.4, VY0 + 0.1, VX + 4.4, VY0 + 0.22, z, z + 0.08)
K.box('rail', VX + 3.3, VY0 + 2.9, VX + 3.42, VY0 + 3.0, ZP, ZP + 1.6)
K.box('sign', VX + 2.6, VY0 + 2.85, VX + 4.1, VY0 + 2.9, ZP + 0.9, ZP + 1.7)
CX, CY = VX - 6.5, coast(VX - 6.5) + 7.0
zc = ground(CX, CY)
K.turned_box('car', CX, CY, 4.4, 1.85, zc + 0.35, zc + 1.05, 0.0)
K.turned_box('car', CX - 0.3, CY, 2.4, 1.66, zc + 1.05, zc + 1.5, 0.0)
K.turned_box('glass', CX - 0.3, CY, 2.3, 1.7, zc + 1.1, zc + 1.42, 0.0)
bm = bmesh.new()
for u in (-1.4, 1.4):
    for v in (-0.85, 0.85):
        m = Matrix.Translation(PL.p(CX + u, CY + v, zc + 0.34)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=0.34 * S, radius2=0.34 * S, depth=0.22 * S, matrix=m)
finish('carWheels', bm, M['plTyre'])

# ------------------------------------------------------------------ the fale on the cove's sand: a domed thatch on its ring of posts
FX, FY = COVE[0], coast(COVE[0]) + 2.6
zf = ground(FX, FY)
K.box('concrete', FX - 2.6, FY - 2.0, FX + 2.6, FY + 2.0, zf - 0.4, zf + 0.35)
for j in range(10):
    a = 2 * math.pi * j / 10
    x, y = FX + 2.2 * math.cos(a), FY + 1.6 * math.sin(a)
    tube(f'falePost{j}', M['plPost'], [PL.p(x, y, zf + 0.3), PL.p(x, y, zf + 2.3)], 0.1 * S)
lathe('faleRoof', M['plThatch'], [(r * S, h * S) for r, h in ((3.0, 0.0), (2.9, 0.35), (2.5, 1.0), (1.8, 1.7), (1.0, 2.2), (0.3, 2.45), (0.0, 2.5))],
      PL.p(FX, FY, zf + 2.2), segs=40, smooth=True, sx=1.0, sy=0.78)


# ------------------------------------------------------------------ a fishing boat out on the bay
def skiff(x, y, a):
    """A small open fishing boat, drawn 1.3 times its size like the people: its hull in rings from the square stern
    to the pointed bow, a blue band along its side, and an outboard motor."""
    ca, sa = math.cos(a), math.sin(a)

    def at(u, v, z):
        return PL.p(x + 1.3 * (u * ca - v * sa), y + 1.3 * (u * sa + v * ca), 1.3 * z)

    rings = []
    for i in range(13):
        s_ = i / 12
        w = 0.8 * (1.0 - s_ ** 2.2) + 0.04
        zg = 0.45 + 0.2 * s_ ** 3
        outer = [(-w * math.cos(math.pi * k / 6), zg - 0.55 * math.sin(math.pi * k / 6) ** 0.7) for k in range(7)]
        inner = [(-0.9 * w * math.cos(math.pi * k / 6), zg - 0.47 * math.sin(math.pi * k / 6) ** 0.7) for k in range(6, -1, -1)]
        rings.append([at((s_ - 0.5) * 4.6, v, z) for v, z in outer + inner])
    loft('skiff', M['plHull'], rings, cap=True, smooth=False)
    tube('skiffBand', M['plHullBand'], [at(-2.25, -0.82, 0.38), at(0.3, -0.75, 0.42), at(2.1, -0.1, 0.6)], 0.05 * S)
    tube('skiffBand2', M['plHullBand'], [at(-2.25, 0.82, 0.38), at(0.3, 0.75, 0.42), at(2.1, 0.1, 0.6)], 0.05 * S)
    tube('skiffMotor', M['plMotor'], [at(-2.45, 0.0, -0.1), at(-2.45, 0.0, 0.85)], 0.16 * S)


BOAT = (17.0, -24.0)
skiff(BOAT[0], BOAT[1], 0.6)

# ------------------------------------------------------------------ people: visitors at the viewpoint's rail and by the car, two at the fale, a fisher
SPOTS = [(VX - 3.2, VY0 + 0.8, ZP), (VX - 1.6, VY0 + 0.7, ZP), (VX - 0.9, VY0 + 1.0, ZP), (VX + 0.8, VY0 + 0.75, ZP), (VX + 2.3, VY0 + 1.6, ZP),
         (CX + 2.6, CY + 1.4, zc), (FX - 1.0, FY - 0.4, zf + 0.35), (FX + 3.2, FY - 1.2, ground(FX + 3.2, FY - 1.2)), (BOAT[0], BOAT[1], 0.15)]
K.people(SPOTS, PL.people_scale(1.4), seed=1201)

K.build({'concrete': M['plConcrete'], 'rail': M['plRail'], 'sign': M['plSign'], 'car': M['plCar'], 'glass': M['plGlass']})

R_TURN = Matrix.Rotation(math.radians(-10.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('pola-island')
