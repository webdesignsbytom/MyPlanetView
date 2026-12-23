# Lake Baikal in the high-quality look (hq.py, parts.py), laid out in metres: a hundred metres of the
# lake in late winter off Cape Burkhan on Olkhon. The ice is clear and a metre or more thick, the deep
# water dark under it, cracks running through it as white sheets going down into the clear, the
# shallows' stones showing near the shore; pressure ridges of blue shards pushed up across it; snow
# blown into drifts. The Shaman Rock, the two crags of marble on the cape, their ledges snowed on,
# their lichen in patches, glassy ice frozen round their foot; behind it the shore of dry steppe and
# snow, the cape's ritual posts hung with ribbons, a few log houses of the village with their yards;
# visitors walking on the ice and the van that brought them.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P lake-baikal.py -- lake-baikal-1024.png 1024 lake-baikal.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.03, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1661)
FLOOR = -2.6                                 # the lake floor under the ice, metres below its top
ICE = 0.03                                   # the ice's top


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


def times(mat, a, b):
    m = mat.node_tree.nodes.new('ShaderNodeMath')
    m.operation = 'MULTIPLY'
    mat.node_tree.links.new(a, m.inputs[0])
    mat.node_tree.links.new(b, m.inputs[1])
    return m.outputs['Value']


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


def upward(mat):
    """How much a face looks up, 0 to 1."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Normal'], sep.inputs['Vector'])
    return sep.outputs['Z']


def attribute(mat, name):
    at = mat.node_tree.nodes.new('ShaderNodeAttribute')
    at.attribute_name = name
    return at.outputs['Fac']


def ice():
    """The ice: clear, refracting, turquoise the deeper light goes through it; shadows pass."""
    mat = material('bkIce', '#f2fbfc', 0.03, bump=0.08, bump_scale=90, transmission=1.0)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf, out = n['Principled BSDF'], n['Material Output']
    bsdf.inputs['IOR'].default_value = 1.31
    clear = n.new('ShaderNodeBsdfTransparent')
    path = n.new('ShaderNodeLightPath')
    mix = n.new('ShaderNodeMixShader')
    l.new(path.outputs['Is Shadow Ray'], mix.inputs['Fac'])
    l.new(bsdf.outputs['BSDF'], mix.inputs[1])
    l.new(clear.outputs['BSDF'], mix.inputs[2])
    l.new(mix.outputs['Shader'], out.inputs['Surface'])
    vol = n.new('ShaderNodeVolumeAbsorption')
    vol.inputs['Color'].default_value = lin('#64dde2')
    vol.inputs['Density'].default_value = 5.0
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
    return mat


def lake_floor():
    """The floor under the ice: the shallows' stones near the shore, the deep dark blue farther out."""
    mat = material('bkFloor', '#7d8b80', 0.9, vary='#6c7a70', vary_scale=200, bump=0.6, bump_scale=300)
    mix_in(mat, ranged(mat, noise(mat, 0.4, 1.0, 5.0), 0.5, 0.65, 0.6), '#a59a80')
    n, l = mat.node_tree.nodes, mat.node_tree.links
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin('#4fbcc2')
    els[1].position, els[1].color = 1.0, lin('#0f5d73')
    els.new(0.4).color = lin('#2592a3')
    deep = attribute(mat, 'deep')
    l.new(deep, ramp.inputs['Fac'])
    mix_in(mat, ranged(mat, deep, 0.0, 0.15, 1.0), ramp.outputs['Color'])
    mix_in(mat, times(mat, ranged(mat, noise(mat, 6.0, 1.0, 2.0), 0.45, 0.7, 0.4), deep), '#0a4258')
    return mat


def marble():
    mat = cavity(material('bkMarble', '#aaa49a', 0.85, vary='#99938a', vary_scale=40, bump=0.9, bump_scale=1200), 0.03, 0.3)
    mix_in(mat, ranged(mat, noise(mat, 2.4, 1.4, 2.0), 0.54, 0.7, 0.6), '#7a756c')
    mix_in(mat, ranged(mat, noise(mat, 1.3, 1.0, 3.0), 0.56, 0.68, 0.8), '#c08532')
    mix_in(mat, ranged(mat, noise(mat, 0.6, 1.0, 4.0), 0.62, 0.7, 0.6), '#8d9478')
    mix_in(mat, times(mat, ranged(mat, upward(mat), 0.86, 0.95, 1.0), ranged(mat, noise(mat, 1.5, 1.0, 3.0), 0.45, 0.55, 1.0)), '#eef3f6')
    return mat


M['bkIce'] = ice()
M['bkFloor'] = lake_floor()
M['bkBeach'] = material('bkBeach', '#a2957a', 0.9, vary='#8f8468', vary_scale=200, bump=0.7, bump_scale=400)
M['bkSnow'] = material('bkSnow', '#edf2f6', 0.55, vary='#dde6ee', vary_scale=20, bump=0.3, bump_scale=200, sss=0.1)
M['bkSteppe'] = material('bkSteppe', '#8c7a55', 0.95, vary='#7a6a4a', vary_scale=60, bump=0.6, bump_scale=500)
mix_in(M['bkSteppe'], ranged(M['bkSteppe'], noise(M['bkSteppe'], 3.0), 0.55, 0.7, 0.5), '#a69468')
M['bkMarble'] = marble()
M['bkCrack'] = material('bkCrack', '#eaf6f9', 0.4, emission=('#e6f6fa', 0.25))
M['bkCrack'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.4
M['bkShard'] = material('bkShard', '#74cde2', 0.08, coat=0.6, transmission=0.7)
M['bkShard'].node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value = 1.31
M['bkLog'] = cavity(material('bkLog', '#6a4a2f', 0.85, vary='#5b3f28', vary_scale=60, bump=0.6, bump_scale=600), 0.02, 0.5)
mix_in(M['bkLog'], ranged(M['bkLog'], noise(M['bkLog'], 3.0, 0.08, 2.0), 0.45, 0.6, 0.6), '#3f2c1c')
M['bkRoofGreen'] = material('bkRoofGreen', '#4f6a4c', 0.6, metallic=0.3)
M['bkRoofGrey'] = material('bkRoofGrey', '#7b8086', 0.55, metallic=0.4)
M['bkRoofBrown'] = material('bkRoofBrown', '#5d4a3a', 0.8)
M['bkFrame'] = material('bkFrame', '#3d70ae', 0.6)
M['bkTrim'] = material('bkTrim', '#eef0ee', 0.6)
M['bkGlass'] = material('bkGlass', '#26323a', 0.15, coat=0.6)
M['bkPost'] = cavity(material('bkPost', '#7b6248', 0.85, vary='#6a533c', vary_scale=80, bump=0.6, bump_scale=600), 0.02, 0.5)
M['bkVan'] = material('bkVan', '#76805f', 0.5, coat=0.2)
M['bkTyre'] = material('bkTyre', '#262626', 0.8)
RIBBONS = ['#2f6fd0', '#f2f2ee', '#e8c430', '#3f9a4a', '#5fb3e6']
for k, hexc in enumerate(RIBBONS):
    M[f'bkRibbon{k}'] = material(f'bkRibbon{k}', hexc, 0.7)


# ------------------------------------------------------------------ the shore, the lake floor and the ice
def shore_y(x):
    """The shore's line: the cape comes out to the rock, the bay sweeps forward on the left."""
    return 24.0 - 11.0 * math.exp(-((x + 4.0) / 13.0) ** 2) - 6.0 * smooth((-x - 15.0) / 20.0) + 2.0 * math.sin(x / 7.0)


def ground(x, y):
    t = y - shore_y(x)
    if t > 0.0:
        h = 1.3 * smooth(t / 5.0) + 2.6 * smooth((t - 5.0) / 18.0) + 0.7 * vnoise(x / 9.0, y / 9.0) * smooth(t / 4.0)
    else:                                       # the lake floor keeps its depth out to the edge, so the ice reads the same there
        return FLOOR * smooth(-t / 4.0) + 0.15 * vnoise(x / 2.0, y / 2.0) * smooth(-t / 1.5)
    return h * (1.0 - smooth((math.hypot(x, y) - PL.reach + 1.6) / 1.3))


def deep(x, y):
    return smooth((shore_y(x) - y - 2.0) / 14.0)


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    t = my - shore_y(mx)
    if t < 0.0:
        return 0
    if vnoise(mx / 6.0, my / 6.0) + 0.3 * vnoise(mx / 1.6, my / 1.6) > 0.78 - 0.25 * smooth((t - 8.0) / 10.0):
        return 2
    return 1 if t < 2.5 else 3


M['bkIceCut'] = material('bkIceCut', '#2a6c84', 0.9, vary='#286782', vary_scale=20)    # the ice's look, matte, over the edge
land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M['bkFloor'], M['bkBeach'], M['bkSnow'], M['bkSteppe'], M['bkIceCut']],
                   pick, rings=300, segs=900, side_as={0: 4})    # the lake floor's edge wears the ice's colour, so the ice runs flush over it
land.data.attributes.new('deep', 'FLOAT', 'POINT').data.foreach_set('value', [deep(v.co.x / S + PL.ox, v.co.y / S + PL.oy) for v in land.data.vertices])
K = Kit(PL)
EDGE = [(x, shore_y(x) + 0.3) for x in [-60.0 + 0.75 * k for k in range(161)]]
K.clipped('ice', [(-60.0, -60.0), (60.0, -60.0)] + EDGE[::-1], FLOOR - 0.1, ICE)


def on_ice(x, y, margin=1.0):
    return y < shore_y(x) - margin and PL.r(x, y) < PL.reach - margin


# ------------------------------------------------------------------ the Shaman Rock: two crags of marble on the cape
PEAKS = [(-9.0, 12.0, 13.0, 6.6, 5.4, 0.0), (2.5, 11.5, 10.5, 5.8, 4.8, 5.0)]
NECK = [((-9.0, 12.0), (2.5, 11.5), 3.6, 3.6), ((-4.0, 12.5), (-4.0, 20.5), 3.0, 5.0)]


def to_segment(x, y, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = min(1.0, max(0.0, ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(x - a[0] - t * dx, y - a[1] - t * dy)


def crag(x, y):
    """The rock's height over (x, y), metres from the ice's top (negative under it)."""
    best = -9.0
    for px, py, hh, ax, ay, seed in PEAKS:
        a = math.atan2((y - py) / ay, (x - px) / ax)
        buttress = 1.0 - abs(2.0 * vnoise(a * 9.0 + seed, 7.0 + seed) - 1.0)
        wob = 1.0 + 0.2 * (vnoise(a * 2.2 + seed, seed) - 0.5) + 0.22 * (buttress - 0.5)
        q = 1.0 - math.hypot((x - px) / ax, (y - py) / ay) / wob
        best = max(best, hh * (0.3 * smooth(q / 0.1) + 0.7 * max(0.0, q) ** 1.35) if q > 0.0 else 30.0 * q)
    for a, b, hh, w in NECK:
        q = 1.0 - to_segment(x, y, a, b) / (w * (0.85 + 0.3 * vnoise(x / 4.0, y / 4.0)))
        best = max(best, hh * (0.55 * smooth(q / 0.15) + 0.45 * max(0.0, q)) if q > 0.0 else 30.0 * q)
    if best > 0.0:
        step = 2.2
        f = best / step - math.floor(best / step)
        best = 0.35 * best + 0.65 * step * (math.floor(best / step) + smooth(f / 0.5))
        best += (1.3 * (1.0 - abs(2.0 * vnoise(x / 2.6, y / 2.6) - 1.0)) + 0.5 * vnoise(x / 1.1, y / 1.1)) * smooth(best / 2.0)
    return max(FLOOR - 0.1, best)


RX0, RY0, RSTEP, NX, NY = -24.0, 0.5, 0.3, 140, 90
rock = bmesh.new()
HGT = [[crag(RX0 + i * RSTEP, RY0 + j * RSTEP) for j in range(NY)] for i in range(NX)]
VS = [[rock.verts.new(PL.p(RX0 + i * RSTEP, RY0 + j * RSTEP, HGT[i][j])) for j in range(NY)] for i in range(NX)]
for i in range(NX - 1):
    for j in range(NY - 1):
        if max(HGT[i][j], HGT[i + 1][j], HGT[i][j + 1], HGT[i + 1][j + 1]) > FLOOR:
            rock.faces.new((VS[i][j], VS[i + 1][j], VS[i + 1][j + 1], VS[i][j + 1]))
bmesh.ops.delete(rock, geom=[v for v in rock.verts if not v.link_faces], context='VERTS')
finish('shamanRock', rock, M['bkMarble'], smooth_all=True)

# the glassy ice frozen round the rock's foot where the waves broke on it in early winter
SKIRT = []
for i in range(1, NX - 1, 2):
    for j in range(1, NY - 1, 2):
        x, y, h = RX0 + i * RSTEP, RY0 + j * RSTEP, HGT[i][j]
        low = min(HGT[i - 1][j], HGT[i + 1][j], HGT[i][j - 1], HGT[i][j + 1])
        if 0.1 < h < 2.4 and low < 0.0 and on_ice(x, y, -1.0) and rng.random() < 0.6:
            SKIRT.append((PL.p(x, y, 0.4 * h), rng.uniform(0.5, 1.0) * S, 0.8))
blob_cloud('iceSkirt', M['bkShard'], SKIRT, subdivisions=2)

# ------------------------------------------------------------------ the pressure ridges: shards of the ice pushed up
RIDGES = [[(-44.0, -6.0), (-30.0, -12.0), (-14.0, -17.0), (2.0, -18.5), (18.0, -14.0), (32.0, -10.0), (46.0, -4.0)],
          [(14.0, 7.0), (24.0, 4.0), (34.0, 6.5), (44.0, 4.0)], [(-40.0, 8.0), (-30.0, 2.5), (-22.0, 3.5)]]
shards = bmesh.new()


def shard(cx, cy, length, width, thick, yaw, tilt):
    """A slab of ice tipped up out of the sheet, its lower edge still in it."""
    u = Vector((math.cos(yaw), math.sin(yaw), 0.0))
    v = Vector((-math.sin(yaw) * math.cos(tilt), math.cos(yaw) * math.cos(tilt), math.sin(tilt)))
    w = u.cross(v)
    n = rng.randint(5, 7)
    rim = [(2 * math.pi * k / n + rng.uniform(-0.25, 0.25), rng.uniform(0.7, 1.0)) for k in range(n)]
    corners = [u * r * math.cos(a) * 0.5 * length + v * r * math.sin(a) * 0.5 * width for a, r in rim]
    lift = -0.25 - min(p.z for p in corners)
    corners = [p + Vector((cx, cy, lift)) for p in corners]
    add_prism(shards, [shards.verts.new(PL.p(p.x, p.y, p.z) - w * 0.5 * thick * S) for p in corners],
              [shards.verts.new(PL.p(p.x, p.y, p.z) + w * 0.5 * thick * S) for p in corners])


for ridge in RIDGES:
    for (ax, ay), (bx, by) in zip(ridge, ridge[1:]):
        ln = math.hypot(bx - ax, by - ay)
        heading = math.atan2(by - ay, bx - ax)
        steps = int(ln / 1.5)
        for k in range(steps):
            t = (k + rng.uniform(0.0, 0.8)) / steps
            x, y = ax + (bx - ax) * t + rng.uniform(-0.7, 0.7), ay + (by - ay) * t + rng.uniform(-0.7, 0.7)
            if not on_ice(x, y, 2.4) or crag(x, y) > FLOOR or rng.random() < 0.12:
                continue
            big = 1.0 + 0.6 * vnoise(x / 9.0, y / 9.0)
            for j in range(rng.randint(4, 8)):
                side = 1.0 if j % 2 else -1.0
                shard(x + rng.uniform(-0.8, 0.8), y + rng.uniform(-0.8, 0.8), big * rng.uniform(1.0, 2.6), big * rng.uniform(0.8, 2.2), rng.uniform(0.22, 0.4),
                      heading + rng.uniform(-1.0, 1.0), side * rng.uniform(0.35, 1.35))
bmesh.ops.recalc_face_normals(shards, faces=shards.faces)
finish('hummocks', shards, M['bkShard'])


# ------------------------------------------------------------------ the cracks, white sheets going down into the clear ice
def crack(x, y, a, length, depth, branches):
    lay = []
    pts = [(x, y)]
    run = 0.0
    while run < length:
        a += rng.uniform(-0.35, 0.35)
        nx, ny = pts[-1][0] + 2.2 * math.cos(a), pts[-1][1] + 2.2 * math.sin(a)
        if not on_ice(nx, ny, 1.4) or crag(nx, ny) > FLOOR:
            break
        pts.append((nx, ny))
        run += 2.2
        if branches and rng.random() < 0.07:
            lay.append((nx, ny, a + rng.choice((-1.0, 1.0)) * rng.uniform(0.6, 1.1)))
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        d0, d1 = depth * rng.uniform(0.5, 1.0), depth * rng.uniform(0.5, 1.0)
        CR.faces.new((CR.verts.new(PL.p(ax, ay, ICE - 0.01)), CR.verts.new(PL.p(bx, by, ICE - 0.01)),
                              CR.verts.new(PL.p(bx, by, ICE - 0.01 - d1)), CR.verts.new(PL.p(ax, ay, ICE - 0.01 - d0))))
    for bx, by, ba in lay:
        crack(bx, by, ba, rng.uniform(6.0, 14.0), depth * 0.7, False)


CR = bmesh.new()
for x in (-30.0, -12.0, 9.0, 27.0):
    y = -math.sqrt(46.0 ** 2 - x * x)
    crack(x, y, math.radians(rng.uniform(70.0, 110.0)), rng.uniform(40.0, 70.0), rng.uniform(0.7, 1.3), True)
for y in (-28.0, -6.0):
    crack(-math.sqrt(46.0 ** 2 - y * y), y, math.radians(rng.uniform(-12.0, 12.0)), rng.uniform(50.0, 80.0), rng.uniform(0.7, 1.2), True)
finish('cracks', CR, M['bkCrack'])

# ------------------------------------------------------------------ the snow blown into drifts in the lee of the ridges
WIND = math.radians(22.0)
for k in range(8):
    ridge = RIDGES[k % 3]
    ax, ay = ridge[k % (len(ridge) - 1) + 1]
    cx, cy = ax + 2.5 * math.cos(WIND + 0.4) + rng.uniform(-3.0, 3.0), ay + 2.5 * math.sin(WIND + 0.4) + rng.uniform(-1.0, 1.0)
    ln, wd = rng.uniform(3.0, 7.0), rng.uniform(0.7, 1.8)
    if not on_ice(cx, cy, 3.0) or crag(cx, cy) > FLOOR:
        continue
    poly = []
    for j in range(28):
        a = 2 * math.pi * j / 28
        r = 1.0 + 0.35 * (vnoise(math.cos(a) * 1.8 + k * 3.1, math.sin(a) * 1.8) - 0.5)
        u, v = ln * r * math.cos(a) * (1.0 - 0.35 * math.cos(a)), wd * r * math.sin(a)
        poly.append((cx + u * math.cos(WIND) - v * math.sin(WIND), cy + u * math.sin(WIND) + v * math.cos(WIND)))
    K.clipped('snow', poly, ICE - 0.01, ICE + rng.uniform(0.03, 0.07))


# ------------------------------------------------------------------ the village: log houses with their yards
def house(x, y, a, length, width, roof):
    ca, sa = math.cos(a), math.sin(a)
    z0 = min(ground(x + ca * u * length / 2 - sa * v * width / 2, y + sa * u * length / 2 + ca * v * width / 2) for u in (-1, 1) for v in (-1, 1)) - 0.3
    eave, ridge = z0 + 3.2, z0 + 5.4
    w = width / 2
    K.relief('log', x, y, ca, sa, -length / 2, length / 2, [(-w, z0), (w, z0), (w, eave), (0.0, ridge - 0.25), (-w, eave)])
    over = w + 0.55
    slope = (ridge - eave) / w
    roof_ = [(-over, eave - 0.55 * slope), (0.0, ridge), (over, eave - 0.55 * slope), (over, eave - 0.55 * slope + 0.2), (0.0, ridge + 0.2),
             (-over, eave - 0.55 * slope + 0.2)]
    K.relief(roof, x, y, ca, sa, -length / 2 - 0.4, length / 2 + 0.4, roof_)
    snow = [(-over + 0.3, eave - 0.25 * slope + 0.2), (0.0, ridge + 0.2), (over - 0.3, eave - 0.25 * slope + 0.2), (over - 0.3, eave - 0.25 * slope + 0.32),
            (0.0, ridge + 0.34), (-over + 0.3, eave - 0.25 * slope + 0.32)]
    K.relief('snow', x, y, ca, sa, -length / 2 - 0.3, length / 2 + 0.3, snow)
    for side in (-1.0, 1.0):
        wx, wy = x - sa * side * w, y + ca * side * w
        for u in (-0.3 * length, 0.0, 0.3 * length):
            cx, cy = wx + ca * u, wy + sa * u
            nx, ny = -sa * side, ca * side
            K.relief('trim', cx, cy, nx, ny, 0.0, 0.08, [(-0.6, z0 + 1.2), (0.6, z0 + 1.2), (0.6, z0 + 2.6), (-0.6, z0 + 2.6)])
            K.relief('frame', cx, cy, nx, ny, 0.0, 0.11, [(-0.45, z0 + 1.35), (0.45, z0 + 1.35), (0.45, z0 + 2.45), (-0.45, z0 + 2.45)])
            K.relief('glass', cx, cy, nx, ny, 0.0, 0.13, [(-0.32, z0 + 1.45), (0.32, z0 + 1.45), (0.32, z0 + 2.3), (-0.32, z0 + 2.3)])
    chim_x, chim_y = x + ca * 0.25 * length - sa * 0.6, y + sa * 0.25 * length + ca * 0.6
    K.relief('chimney', chim_x, chim_y, ca, sa, -0.35, 0.35, [(-0.35, ridge - 1.5), (0.35, ridge - 1.5), (0.35, ridge + 1.1), (-0.35, ridge + 1.1)])
    # the yard's board fence on the lake side
    fx, fy = x + sa * (w + 3.0), y - ca * (w + 3.0)
    for k in range(-3, 4):
        px, py = fx + ca * 0.9 * k, fy + sa * 0.9 * k
        if PL.r(px, py) < PL.reach - 1.5 and py > shore_y(px) + 1.0:
            K.relief('log', px, py, -sa, ca, -0.05, 0.05, [(-0.42, ground(px, py) - 0.2), (0.42, ground(px, py) - 0.2), (0.42, ground(px, py) + 1.2),
                                                           (0.0, ground(px, py) + 1.35), (-0.42, ground(px, py) + 1.2)])


HOUSES = [(-30.0, 27.5, 0.3, 6.5, 5.0, 'roofGreen'), (-22.0, 28.5, 0.15, 7.0, 5.5, 'roofGrey'), (-15.5, 33.5, -0.1, 6.0, 5.0, 'roofBrown'),
          (-26.0, 35.5, 0.3, 6.0, 5.0, 'roofGrey'), (-37.0, 22.5, 0.45, 6.0, 4.6, 'roofBrown')]
for hx, hy, ha, hl, hw, hr in HOUSES:
    house(hx, hy, ha, hl, hw, hr)

# ------------------------------------------------------------------ the cape's ritual posts, hung with ribbons
for k in range(13):
    a = math.radians(205.0 + 130.0 * k / 12)
    px, py = 20.0 + 5.0 * math.cos(a), 27.0 + 3.0 * math.sin(a)
    pz = ground(px, py)
    ht = 3.4 + 0.5 * math.sin(2.7 * k)
    cylinder(f'post{k}', M['bkPost'], 0.13 * S, ht * S, PL.p(px, py, pz - 0.3).to_tuple(), segs=8)
    cylinder(f'postTop{k}', M['bkPost'], 0.16 * S, 0.35 * S, PL.p(px, py, pz + ht - 0.3).to_tuple(), segs=8, r2=0.02 * S)
    for j in range(5):
        cylinder(f'ribbon{k}_{j}', M[f'bkRibbon{(k + 2 * j) % 5}'], 0.17 * S, 0.16 * S, PL.p(px, py, pz + 0.9 + 0.42 * j + 0.1 * math.sin(k + j)).to_tuple(),
                 segs=10)


# ------------------------------------------------------------------ the van on the ice, and its visitors
def van(x, y, a):
    ca, sa = math.cos(a), math.sin(a)
    z0 = ICE
    loaf = [(-2.2, z0 + 0.45), (2.2, z0 + 0.45), (2.25, z0 + 1.05), (2.05, z0 + 1.75), (1.6, z0 + 2.05), (-1.9, z0 + 2.1), (-2.2, z0 + 1.85)]
    K.relief('van', x, y, -sa, ca, -1.0, 1.0, [(-u, z) for u, z in loaf])
    for side in (-1.0, 1.0):
        wx, wy = x - sa * side * 1.0, y + ca * side * 1.0
        K.relief('glass', wx, wy, -sa * side, ca * side, 0.0, 0.03, [(-1.7, z0 + 1.3), (1.7, z0 + 1.3), (1.7, z0 + 1.8), (-1.7, z0 + 1.8)])
    K.relief('glass', x + ca * 2.12, y + sa * 2.12, ca, sa, 0.0, 0.05, [(-0.85, z0 + 1.2), (0.85, z0 + 1.2), (0.8, z0 + 1.7), (-0.8, z0 + 1.7)])
    for f in (-1.4, 1.4):
        for side in (-1.0, 1.0):
            m = Matrix.Translation(PL.p(x + ca * f - sa * side * 0.85, y + sa * f + ca * side * 0.85, z0 + 0.42)) @ Matrix.Rotation(a, 4, 'Z') \
                @ Matrix.Rotation(math.pi / 2, 4, 'X')
            cylinder(f'tyre{f}{side}', M['bkTyre'], 0.42 * S, 0.3 * S, (0.0, 0.0, -0.15 * S), segs=20, matrix=m)


van(19.0, -4.5, math.radians(155.0))
ON_ICE = [(-10.5, 2.0), (-9.0, 1.0), (-6.5, 2.4), (1.5, 1.6), (2.8, 2.6), (16.5, -6.0), (17.6, -7.0), (-14.0, -11.5), (-12.8, -12.6), (-1.0, -14.0)]
AT_POSTS = [(19.5, 23.5), (21.5, 23.0)]
K.people([(x, y, ICE) for x, y in ON_ICE] + [(x, y, ground(x, y)) for x, y in AT_POSTS], PL.people_scale(1.0), seed=1704)
K.build({'ice': M['bkIce'], 'snow': M['bkSnow'], 'log': M['bkLog'], 'roofGreen': M['bkRoofGreen'], 'roofGrey': M['bkRoofGrey'],
         'roofBrown': M['bkRoofBrown'], 'trim': M['bkTrim'], 'frame': M['bkFrame'], 'glass': M['bkGlass'], 'chimney': M['bkMarble'],
         'van': M['bkVan']})

ice = bpy.data.objects['ice']                   # the ice's cut at the edge: opaque and matte in the ice's colour, flush with the rim below
nt = M['bkIce'].node_tree                       # and the ice's top turning to that colour over its last hair before the edge, so no line shows there
n_, l_ = nt.nodes, nt.links
out = n_['Material Output']
clear_ice = out.inputs['Surface'].links[0].from_socket
flat = n_.new('ShaderNodeVectorMath')
flat.operation = 'MULTIPLY'
flat.inputs[1].default_value = (1.0, 1.0, 0.0)
l_.new(n_.new('ShaderNodeTexCoord').outputs['Object'], flat.inputs[0])
far = n_.new('ShaderNodeVectorMath')
far.operation = 'LENGTH'
l_.new(flat.outputs['Vector'], far.inputs[0])
fade = n_.new('ShaderNodeMapRange')
fade.interpolation_type = 'SMOOTHSTEP'
fade.inputs['From Min'].default_value = PLINTH_R - 0.035
fade.inputs['From Max'].default_value = PLINTH_R - 0.008
l_.new(far.outputs['Value'], fade.inputs['Value'])
cut = n_.new('ShaderNodeBsdfPrincipled')
cut.inputs['Base Color'].default_value = lin('#2a6c84')
cut.inputs['Roughness'].default_value = 0.9
edge_mix = n_.new('ShaderNodeMixShader')
l_.new(fade.outputs['Result'], edge_mix.inputs[0])
l_.new(clear_ice, edge_mix.inputs[1])
l_.new(cut.outputs['BSDF'], edge_mix.inputs[2])
l_.new(edge_mix.outputs['Shader'], out.inputs['Surface'])
ice.data.materials.append(M['bkIceCut'])
for poly in ice.data.polygons:
    c = ice.matrix_world @ poly.center
    if abs(poly.normal.z) < 0.3 and math.hypot(c.x, c.y) > PLINTH_R - 0.02:
        poly.material_index = len(ice.data.materials) - 1

R_TURN = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('lake-baikal')
