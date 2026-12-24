# Bikini Atoll in the high-quality look (hq.py, parts.py), laid out in metres: the lagoon's edge on the
# atoll's ring, the ships sunk in the 1946 tests lying in its clear water as dive sites, rusting and
# grown over: an aircraft carrier upright, her flight deck just under the surface, her island and big
# funnel standing out of it; a battleship upside down, her long keel just awash, her screws and rudder
# out of the water; a destroyer down by the stern, her bow, bridge and mast breaking the surface in
# white water. A dive boat moored over the carrier, its divers in the water. Behind, a palm islet on the
# reef, its beach of coral sand, its coconut palms and the scrub round its edge; the reef flat with its
# rubble and coral heads, its crest and the surf breaking on it; and beside the islet the Bravo crater,
# the round deep-blue gap the 1954 test blew in the reef.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P bikini-atoll.py -- bikini-atoll-1024.png 1024 bikini-atoll.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.0225, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1946)
BED = -3.5                                   # the lagoon's floor and the deep, metres under the surface (the base allows 3.7)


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


def attribute(mat, name):
    at = mat.node_tree.nodes.new('ShaderNodeAttribute')
    at.attribute_name = name
    return at.outputs['Fac']


def water():
    """The sea: clear, refracting, its colour deepening the farther light goes through it; shadows pass."""
    mat = material('baWater', '#f4fcfb', 0.02, bump=0.05, bump_scale=60, transmission=1.0)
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
    vol.inputs['Color'].default_value = lin('#4fd3d3')
    vol.inputs['Density'].default_value = 5.0
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
    return mat


def sea_floor():
    """The lagoon's sand with its coral heads, the reef flat's rubble and turf (the attribute 'reef'), and
    the ocean's and the crater's deep blue (the attribute 'deep')."""
    mat = material('baFloor', '#e8dec4', 0.9, vary='#d8cca8', vary_scale=60, bump=0.5, bump_scale=200)
    mix_in(mat, ranged(mat, noise(mat, 6.0, 1.0, 2.0), 0.5, 0.68, 0.5), '#cbbf98')
    mix_in(mat, ranged(mat, attribute(mat, 'reef'), 0.0, 1.0, 0.45), '#9fd8cc')
    mix_in(mat, times(mat, ranged(mat, noise(mat, 14.0, 1.0, 0.5), 0.56, 0.68, 0.8), attribute(mat, 'reef')), '#77774a')
    mix_in(mat, times(mat, ranged(mat, noise(mat, 10.0, 1.0, 0.5), 0.6, 0.7, 0.7), attribute(mat, 'reef')), '#8c6b4c')
    mix_in(mat, ranged(mat, attribute(mat, 'lagoon'), 0.0, 1.0, 0.45), '#2fb3c6')
    n, l = mat.node_tree.nodes, mat.node_tree.links
    deep = attribute(mat, 'deep')
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin('#2b8fb8')
    els[1].position, els[1].color = 1.0, lin('#0d2f6e')
    els.new(0.45).color = lin('#1a5c9c')
    l.new(deep, ramp.inputs['Fac'])
    mix_in(mat, ranged(mat, deep, 0.0, 0.2, 1.0), ramp.outputs['Color'])
    return mat


def wreck(name, base):
    """Rusting steel grown over: soft patches of bare grey steel, orange-brown rust, and the colours of
    the coral and sponge on it."""
    mat = cavity(material(name, base, 0.8, vary=base, vary_scale=60, bump=0.8, bump_scale=900), 0.02, 0.4)
    for size, lo, amount, colour in ((18.0, 0.5, 0.7, '#5a5f61'), (14.0, 0.54, 0.6, '#93582c'), (12.0, 0.6, 0.45, '#b0904a'),
                                     (10.0, 0.62, 0.4, '#8e9c78')):
        mix_in(mat, ranged(mat, noise(mat, size, 1.0, 0.5), lo, lo + 0.14, amount), colour)
    return mat


M['baWater'] = water()
M['baFloor'] = sea_floor()
M['baSand'] = material('baSand', '#efe5cc', 0.9, vary='#e3d6b6', vary_scale=60, bump=0.4, bump_scale=300)
M['baLitter'] = material('baLitter', '#8f8458', 0.95, vary='#7c7349', vary_scale=40, bump=0.6, bump_scale=400)
M['baWaterCut'] = material('baWaterCut', '#84c0ba', 0.9, vary='#7cb8b3', vary_scale=20)     # the lagoon's colour, matte, where it wraps over the edge
M['baFoam'] = material('baFoam', '#fbfdfd', 0.6)
M['baWash'] = material('baWash', '#dff3f1', 0.5)
M['baWash'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.45
M['baTrunk'] = cavity(material('baTrunk', '#7f7464', 0.9, vary='#6d6355', vary_scale=200, bump=0.8, bump_scale=900), 0.02, 0.5)
M['baCrown'] = material('baCrown', '#6a5a3c', 0.9)
M['baFrond'] = material('baFrond', '#4f7a2c', 0.7, vary='#5d8a33', vary_scale=40, sss=0.1)
M['baFrondLight'] = material('baFrondLight', '#7a9a3a', 0.7, vary='#8aa844', vary_scale=40, sss=0.1)
M['baCoco'] = material('baCoco', '#6b6b2a', 0.6)
M['baScrub'] = material('baScrub', '#3f6230', 0.9, vary='#4d7236', vary_scale=30, bump=0.9, bump_scale=500)
M['baRust'] = wreck('baRust', '#6c4a34')
M['baSteel'] = wreck('baSteel', '#5f6262')
M['baDark'] = material('baDark', '#1d2224', 0.9)
M['baDeckWood'] = wreck('baDeckWood', '#8a7f6a')
CORALS = [material(f'baCoral{k}', c, 0.85, vary=v, vary_scale=30, bump=0.9, bump_scale=700)
          for k, (c, v) in enumerate((('#7d5f42', '#8d6d4c'), ('#a8873f', '#b8974c'), ('#6e7244', '#7c8050'), ('#66788a', '#728496')))]
M['baHull'] = material('baHull', '#f2f3f0', 0.4, coat=0.3)
M['baTrim'] = material('baTrim', '#2f5f9a', 0.5)
M['baDeck'] = material('baDeck', '#c8c3b6', 0.7)
M['baGlass'] = material('baGlass', '#25323a', 0.15, coat=0.6)
M['baCanopy'] = material('baCanopy', '#3a76b8', 0.7)
M['baPole'] = material('baPole', '#c9ccce', 0.35, metallic=0.7)
M['baBuoy'] = material('baBuoy', '#f0b62a', 0.5)


# ------------------------------------------------------------------ the ring: lagoon, islets, reef flat, crest, ocean, crater
CX, CY, RL = 0.0, -371.0, 385.0              # the ring's curve: the lagoon's edge RL from (CX, CY)
ISLETS = [(-20.0, 19.0, 32.0, 13.0)]
CRATER = (34.0, 30.0, 14.0)


def ring(x, y):
    """(along the ring, out across it): metres along the lagoon's edge, and out from it toward the ocean."""
    return RL * math.atan2(x - CX, y - CY), math.hypot(x - CX, y - CY) - RL


def point(s, u):
    """The place s metres along the ring and u out across it."""
    return CX + (RL + u) * math.sin(s / RL), CY + (RL + u) * math.cos(s / RL)


def islet(x, y):
    """How far inside an islet, 0 at its edge."""
    s, u = ring(x, y)
    best = -1.0
    for s0, u0, a, b in ISLETS:
        q = 1.0 - ((s - s0) / a) ** 4 - ((u - u0) / b) ** 2
        best = max(best, q + 0.12 * (vnoise(s / 9.0, u / 9.0) - 0.5) * smooth(1.0 - abs(q)))
    return best


def crater(x, y):
    """0 outside the crater, 1 in its depths."""
    return smooth((CRATER[2] - math.hypot(x - CRATER[0], y - CRATER[1]) + 3.0 * (vnoise(x / 6.0, y / 6.0) - 0.5)) / 6.0)


def seabed(x, y):
    u = ring(x, y)[1]
    if u < 0.0:
        h = BED + (-0.6 - BED) * smooth((u + 14.0) / 14.0) + 0.25 * vnoise(x / 7.0, y / 7.0)
    elif u < 50.0:
        h = -0.6 + 0.2 * vnoise(x / 4.0, y / 4.0) + 0.4 * smooth((u - 45.0) / 5.0)
    else:
        h = -0.2 + (BED + 0.2) * smooth((u - 51.0) / 6.0)
    q = islet(x, y)
    if q > -0.25:
        h = max(h, -0.5 + 2.4 * smooth((q + 0.12) / 0.4) + 0.5 * smooth((q - 0.3) / 0.4))
    c = crater(x, y)
    h = h * (1.0 - c) + BED * c
    f = smooth((math.hypot(x, y) - PL.reach + 1.8) / 1.4)
    return max(BED, h) * (1.0 - f) - 0.05 * f                        # at the rim a hair under the water, never on its plane


def deep(x, y):
    u = ring(x, y)[1]
    return max(smooth((u - 51.0) / 7.0), crater(x, y))


def reef(x, y):
    u = ring(x, y)[1]
    return smooth(u / 3.0) * (1.0 - smooth((u - 50.0) / 3.0)) * (1.0 - crater(x, y))


def pick(z, nz, x, y):
    mx, my = x / S + PL.ox, y / S + PL.oy
    if z < 0.1 * S:
        return 0
    return 1 if islet(mx, my) < 0.28 else 2


land = ground_tile(lambda x, y: seabed(x / S + PL.ox, y / S + PL.oy) * S, [M['baFloor'], M['baSand'], M['baLitter'], M['baWaterCut']], pick, rings=300,
                   segs=900, side_as={0: 3})                          # under the water the edge wears the water's colour
XY = [(v.co.x / S + PL.ox, v.co.y / S + PL.oy) for v in land.data.vertices]
for attr, fn in (('deep', deep), ('reef', reef), ('lagoon', lambda x, y: smooth(-ring(x, y)[1] / 16.0))):
    land.data.attributes.new(attr, 'FLOAT', 'POINT').data.foreach_set('value', [fn(x, y) for x, y in XY])
K = Kit(PL)
K.clipped('water', [(1.6 * PL.reach * math.cos(2 * math.pi * k / 96), 1.6 * PL.reach * math.sin(2 * math.pi * k / 96)) for k in range(96)], BED - 0.2, 0.0,
          margin=0.0098)                                               # to the rounded edge, which wraps on over it matte

# the surf breaking along the crest, broken where the crater has blown the reef away
def surf_width(s, row, w):
    """The surf's width at s: swelling and thinning along the crest, gone in the gaps between the waves."""
    return w * max(0.0, 1.3 * vnoise(s / 6.0 + 3.0 * row, 1.7 * row) - 0.35)


for row, (du, w, z, role) in enumerate(((53.5, 6.0, 0.06, 'wash'), (49.5, 2.4, 0.14, 'foam'), (47.0, 1.3, 0.1, 'foam'))):
    for k in range(-90, 90):
        s0, s1 = 1.0 * k, 1.0 * (k + 1)
        w0, w1 = surf_width(s0, row, w), surf_width(s1, row, w)
        c0, c1 = du + 1.5 * (vnoise(s0 / 11.0, 5.0 + row) - 0.5), du + 1.5 * (vnoise(s1 / 11.0, 5.0 + row) - 0.5)
        live = min(w0, w1) / w
        pts = [(s0, c0 - w0 / 2), (s1, c1 - w1 / 2), (s1, c1 + w1 / 2), (s0, c0 + w0 / 2)]
        xy = [point(s, u) for s, u in pts]
        mx, my = sum(p[0] for p in xy) / 4, sum(p[1] for p in xy) / 4
        if live > 0.04 and PL.r(mx, my) < PL.reach - 1.0 and crater(mx, my) < 0.05:
            K.clipped(role, xy, -0.25, z, margin=0.02)


# ------------------------------------------------------------------ the islets: coconut palms, the scrub round their edges
FRONDS = [bmesh.new(), bmesh.new()]
TRUNKS = bmesh.new()


def leaf(bm, x, y, z, a, length, lift, droop, width, serrate=0.3, rows=8):
    """A palm's frond: a strip folded down its middle, rising from the top and arching over and down;
    `serrate` cuts its edges into leaflets."""
    ca, sa = math.cos(a), math.sin(a)
    rows_v = []
    for i in range(rows + 1):
        t = i / rows
        r = length * t
        zc = z + lift * math.sin(math.pi * t * 0.8) - droop * t * t
        w = (width * math.sin(math.pi * min(1.0, t * 1.1)) ** 0.7 + 0.05) * (1.0 - serrate * (i % 2))
        rows_v.append([bm.verts.new(PL.p(x + ca * r - sa * s * w, y + sa * r + ca * s * w, zc + (0.14 if s == 0 else -0.06))) for s in (-1, 0, 1)])
    for r0, r1 in zip(rows_v, rows_v[1:]):
        for j in range(2):
            bm.faces.new((r0[j], r0[j + 1], r1[j + 1], r1[j]))


def palm(x, y, z0, h, lean, a_lean, seed):
    """A coconut palm: its trunk curving as it leans, the crown, fronds in two greens, its nuts."""
    lr = random.Random(seed)
    ca, sa = math.cos(a_lean), math.sin(a_lean)
    vs = []
    for i in range(9):
        t = i / 8
        cx, cy = x + lean * t ** 1.7 * ca, y + lean * t ** 1.7 * sa
        r = 0.28 - 0.08 * t + 0.15 * (1 - t) ** 8
        vs.append([TRUNKS.verts.new(PL.p(cx + r * math.cos(2 * math.pi * k / 8), cy + r * math.sin(2 * math.pi * k / 8), z0 - 0.3 + (h + 0.3) * t))
                   for k in range(8)])
    for a, b in zip(vs, vs[1:]):
        for k in range(8):
            TRUNKS.faces.new((a[k], a[(k + 1) % 8], b[(k + 1) % 8], b[k]))
    tx, ty = x + lean * ca, y + lean * sa
    for f in range(12):
        leaf(FRONDS[f % 2], tx, ty, z0 + h + 0.3, 2 * math.pi * f / 12 + seed, lr.uniform(4.2, 5.2), lr.uniform(0.8, 1.3), lr.uniform(2.6, 3.6), 0.8)
    for f in range(3):
        leaf(FRONDS[0], tx, ty, z0 + h + 0.5, 2 * math.pi * (f + 0.5) / 3 + seed, 2.8, 1.9, 0.6, 0.6)
    for k in range(5):
        a = 2 * math.pi * k / 5 + lr.uniform(-0.3, 0.3)
        COCO.append((PL.p(tx + 0.4 * math.cos(a), ty + 0.4 * math.sin(a), z0 + h - 0.3 + lr.uniform(-0.15, 0.15)), 0.22 * S, 1.0))
    CROWNS.append((PL.p(tx, ty, z0 + h - 0.2), 0.5 * S, 1.3))


COCO, CROWNS, SCRUB, PALMS = [], [], [], []
for gx in range(-60, 61):
    for gy in range(-10, 30):
        x, y = gx * 4.6 + rng.uniform(-1.8, 1.8), gy * 4.6 + rng.uniform(-1.8, 1.8)
        q = islet(x, y)
        if q < 0.3 or PL.r(x, y) > PL.reach - 6.0:
            continue
        outward = math.atan2(y - CY, x - CX) + (0.0 if ring(x, y)[1] > 24.0 else math.pi)
        PALMS.append((x, y))
        palm(x, y, seabed(x, y), rng.uniform(11.0, 17.0), rng.uniform(0.6, 2.2) * (1.6 - q), outward + rng.uniform(-0.7, 0.7), len(PALMS))
for gx in range(-140, 141):
    for gy in range(-20, 60):
        x, y = gx * 1.9 + rng.uniform(-0.8, 0.8), gy * 1.9 + rng.uniform(-0.8, 0.8)
        q = islet(x, y)
        if 0.22 < q < 0.5 and PL.r(x, y) < PL.reach - 3.0 and rng.random() < 0.7:
            SCRUB.append((PL.p(x, y, seabed(x, y) + 0.6), rng.uniform(1.1, 1.9) * S, 0.7))
        elif q >= 0.5 and PL.r(x, y) < PL.reach - 3.0 and rng.random() < 0.18:
            SCRUB.append((PL.p(x, y, seabed(x, y) + 0.5), rng.uniform(0.9, 1.6) * S, 0.65))
finish('palmTrunks', TRUNKS, M['baTrunk'], smooth_all=True)
finish('fronds', FRONDS[0], M['baFrond'], smooth_all=True)
finish('frondsLight', FRONDS[1], M['baFrondLight'], smooth_all=True)
blob_cloud('coconuts', M['baCoco'], COCO, subdivisions=1)
blob_cloud('palmCrowns', M['baCrown'], CROWNS, subdivisions=1)
blob_cloud('scrub', M['baScrub'], SCRUB, subdivisions=2)


# ------------------------------------------------------------------ the sunken fleet
def frame(cx, cy, hd, z0, tilt=0.0):
    """Points in a ship's frame (ahead, to port, up, in metres), its stern sunk and its bow raised by `tilt`."""
    c, s_ = math.cos(hd), math.sin(hd)
    return lambda f, t, z: PL.p(cx + c * f - s_ * t, cy + s_ * f + c * t, z0 + z + f * math.tan(tilt))


def hull(name, at, length, beam, height, mat, capsized=False):
    """A ship's hull: a full midships, a fine bow with a raked stem and sheer, a rounded stern."""
    rings = []
    for i in range(29):
        g = i / 28
        f = (g - 0.5) * length
        if g > 0.68:
            w = 0.5 * beam * max(0.03, ((1.0 - g) / 0.32) ** 0.7)
        else:
            w = 0.5 * beam * (0.72 + 0.28 * smooth(g / 0.22))
        top = height + 0.12 * height * smooth((g - 0.7) / 0.3)
        keel = 0.4 * height * smooth((g - 0.86) / 0.14) + 0.12 * height * smooth((0.08 - g) / 0.08)
        prof = [(-w, top), (-w, 0.45 * height), (-0.92 * w, keel + 0.12 * height), (-0.55 * w, keel + 0.01 * height), (0.0, keel),
                (0.55 * w, keel + 0.01 * height), (0.92 * w, keel + 0.12 * height), (w, 0.45 * height), (w, top)]
        rings.append([at(f, t, height + 0.12 * height - z if capsized else z) for t, z in prof])
    loft(name, mat, rings, smooth=True)


def block(name, mat, at, f0, f1, t0, t1, z0, z1):
    loft(name, mat, [[at(f, t, z) for t, z in ((t0, z0), (t1, z0), (t1, z1), (t0, z1))] for f in (f0, f1)], smooth=False)


# the carrier, upright on the floor: her flight deck just under the surface, her guns along its edge,
# her island and the big flat funnel standing out of the water
car = frame(-18.0, -24.0, math.radians(12.0), BED - 0.3)
hull('carrierHull', car, 54.0, 9.0, 2.2, M['baRust'])
loft('flightDeck', M['baDeckWood'], [[car(f, t, z) for t, z in ((-6.2, 2.2), (6.2, 2.2), (6.2, 2.6), (-6.2, 2.6))] for f in (-28.5, 25.5)], smooth=False)
for f in (-20.0, -8.0, 9.0, 19.0):
    block(f'lift{f}', M['baSteel'], car, f - 2.6, f + 2.6, -2.4, 2.4, 2.6, 2.66)
for f, t, w in ((-25.0, 2.0, 1.6), (-14.0, -1.0, 2.4), (3.0, 3.0, 1.8), (14.0, -2.5, 2.0), (23.0, 1.5, 1.4)):
    block(f'hole{f}', M['baDark'], car, f, f + w, t - 0.9, t + 0.9, 2.6, 2.64)
block('island', M['baSteel'], car, -4.0, 6.0, -6.2, -4.4, 2.6, 6.4)
block('islandBridge', M['baSteel'], car, -1.0, 4.0, -6.4, -4.2, 6.4, 7.3)
tube('islandMast', M['baSteel'], [car(1.5, -5.3, 7.3), car(1.5, -5.3, 10.5)], 0.14 * S)
tube('islandYard', M['baSteel'], [car(1.5, -6.6, 9.6), car(1.5, -4.0, 9.6)], 0.08 * S)
block('funnel', M['baRust'], car, -14.0, -5.0, -6.3, -4.6, 2.6, 7.8)
block('funnelCap', M['baDark'], car, -13.7, -5.3, -6.15, -4.75, 7.8, 7.9)
for f in (-24.0, -19.0, 11.0, 16.0):
    block(f'gunHouse{f}', M['baSteel'], car, f - 1.3, f + 1.3, -6.0, -4.2, 2.6, 3.3)
    for t in (-5.4, -4.8):
        tube(f'gun{f}{t}', M['baSteel'], [car(f + 1.2, t, 3.0), car(f + 4.0, t, 3.1)], 0.08 * S)
# the battleship, capsized: her long keel just awash, bilge keels, shafts, screws and rudder uppermost
bat = frame(26.0, -14.0, math.radians(-40.0), BED + 0.19)
hull('battleshipHull', bat, 36.0, 8.0, 3.0, M['baRust'], capsized=True)
for t in (-2.2, 2.2):
    tube(f'shaft{t}', M['baSteel'], [bat(-11.0, t, 3.0), bat(-16.0, t, 3.2)], 0.22 * S)
    blob_cloud(f'screw{t}', M['baSteel'], [(bat(-16.4 + 0.15 * j, t + 0.7 * math.cos(2.1 * j), 3.25 + 0.7 * math.sin(2.1 * j)), 0.42 * S, 0.4)
                                           for j in range(3)], subdivisions=1)
    block(f'bilgeKeel{t}', M['baSteel'], bat, -7.0, 8.0, 1.7 * t - 0.12, 1.7 * t + 0.12, 2.6, 3.05)
block('rudder', M['baSteel'], bat, -18.0, -16.6, -0.15, 0.15, 3.0, 4.0)
# the destroyer down by the stern, her bow, bridge and mast up out of the water
DTILT = math.radians(12.0)
des = frame(4.0, -48.0, math.radians(35.0), -3.6, DTILT)
hull('destroyerHull', des, 30.0, 4.6, 2.0, M['baRust'])
block('destroyerBridge', M['baSteel'], des, 1.0, 5.0, -1.7, 1.7, 2.0, 4.4)
block('destroyerBridgeTop', M['baSteel'], des, 2.0, 4.5, -1.3, 1.3, 4.4, 5.2)
block('destroyerFunnel', M['baRust'], des, -3.0, -0.6, -0.8, 0.8, 2.0, 4.3)
block('destroyerAft', M['baSteel'], des, -10.0, -6.0, -1.4, 1.4, 2.0, 3.2)
for f in (8.5, -11.5):
    block(f'gunHouse{f}', M['baSteel'], des, f - 1.0, f + 1.0, -1.0, 1.0, 2.2, 3.2)
    tube(f'gunBarrel{f}', M['baSteel'], [des(f + (0.8 if f > 0 else -0.8), 0.0, 2.8), des(f + (3.2 if f > 0 else -3.2), 0.0, 2.9)], 0.09 * S)
tube('foremast', M['baSteel'], [des(3.5, 0.0, 5.2), des(3.8, 0.0, 8.6)], 0.1 * S)
tube('foremastYard', M['baSteel'], [des(3.7, -1.3, 7.8), des(3.7, 1.3, 7.8)], 0.06 * S)
# the white water where she breaks the surface, and along the battleship's keel
for k in range(110):
    f = rng.uniform(6.0, 15.5)
    t = (1.0 if k % 2 else -1.0) * (2.3 * max(0.05, (0.5 - f / 30.0) / 0.32) ** 0.7 + rng.uniform(0.0, 0.9))
    p = des(f, t, 0.0)
    K.blob('foam', p.x / S + PL.ox, p.y / S + PL.oy, 0.0, rng.uniform(0.5, 1.0), 0.3)
for k in range(50):
    f, t = rng.uniform(-0.8, 5.0), (1.0 if k % 2 else -1.0) * rng.uniform(1.8, 2.6)
    p = des(f, t, 0.0)
    K.blob('foam', p.x / S + PL.ox, p.y / S + PL.oy, 0.0, rng.uniform(0.4, 0.8), 0.3)
# the wash lapping along the battleship's keel, broken here and there
for k in range(-16, 16):
    w0, w1 = (0.9 * max(0.0, 1.4 * vnoise(f / 3.0, 9.0) - 0.3) for f in (k, k + 1))
    if min(w0, w1) > 0.05:
        K.solid('foam', [tuple(bat(f, t, 0.0) / S)[:2] for f, t in ((k, -w0), (k + 1, -w1), (k + 1, w1), (k, w0))], -0.05, 0.08)

# coral heads on the reef flat and a few in the lagoon
HEADS = {k: [] for k in range(len(CORALS))}
for k in range(70):
    x, y = rng.uniform(-60.0, 60.0), rng.uniform(-60.0, 62.0)
    lagoon = ring(x, y)[1] < -16.0 and k % 7 == 0
    if PL.r(x, y) > PL.reach - 3.0 or islet(x, y) > -0.3 or crater(x, y) > 0.02 or not (reef(x, y) > 0.9 or lagoon):
        continue
    for j in range(rng.randint(3, 6)):
        a, rr = 2.4 * j, 1.1 * math.sqrt(j)
        HEADS[(k + j) % len(CORALS)].append((PL.p(x + rr * math.cos(a), y + rr * math.sin(a), seabed(x, y) + (0.2 if lagoon else 0.05)),
                                             rng.uniform(0.6, 1.3) * S, 0.65))
for k, heads in HEADS.items():
    blob_cloud(f'coralHeads{k}', CORALS[k], heads, subdivisions=2)

# ------------------------------------------------------------------ the dive boat moored over the carrier, its divers in the water


def along(cx, cy, a, s, t=0.0):
    return cx + math.cos(a) * s - math.sin(a) * t, cy + math.sin(a) * s + math.cos(a) * t


BX, BY, BH = -21.0, -10.5, math.radians(195.0)
L, W, TOP, KEEL = 14.0, 4.2, 1.3, -0.9
rings, rails, deck = [], ([], []), ([], [])
for i in range(21):
    g = i / 20
    w = 0.5 * W * max(0.05, min(1.0, 1.25 * math.sin(math.pi * (0.5 + 0.5 * g)) ** 0.5))
    zt, zb = TOP + 0.6 * g ** 4, KEEL * max(0.15, (2.0 * w / W) ** 0.5)
    s = (g - 0.5) * L
    zs = 0.4 * zt + 0.6 * zb
    rings.append([PL.p(*along(BX, BY, BH, s, t), z) for t, z in ((-w, zt), (-0.9 * w, zs), (0.0, zb), (0.9 * w, zs), (w, zt))])
    for k, side in enumerate((-1.0, 1.0)):
        rails[k].append(PL.p(*along(BX, BY, BH, s, side * w), zt + 0.03))
        deck[k].append(along(BX, BY, BH, s, side * 0.92 * w))
loft('diveBoat', M['baHull'], rings)
for k, rail in enumerate(rails):
    tube(f'boatTrim{k}', M['baTrim'], rail, 0.18 * S)
K.solid('deck', deck[0] + deck[1][::-1], TOP - 0.6, TOP - 0.2)
K.solid('cabin', [along(BX, BY, BH, s, t) for s, t in ((-1.5, -1.5), (3.0, -1.3), (3.6, 0.0), (3.0, 1.3), (-1.5, 1.5))], TOP - 0.2, TOP + 2.0)
K.solid('glass', [along(BX, BY, BH, s, t) for s, t in ((-1.3, -1.55), (3.05, -1.35), (3.65, 0.0), (3.05, 1.35), (-1.3, 1.55))], TOP + 1.1, TOP + 1.7)
K.solid('canopy', [along(BX, BY, BH, s, t) for s, t in ((-6.2, -2.0), (-1.5, -2.0), (-1.5, 2.0), (-6.2, 2.0))], TOP + 2.2, TOP + 2.4)
for s in (-5.9, -3.6):
    for t in (-1.8, 1.8):
        cylinder(f'canopyPost{s}{t}', M['baPole'], 0.07 * S, 2.4 * S, PL.p(*along(BX, BY, BH, s, t), TOP - 0.2).to_tuple(), segs=6)
bx, by = along(BX, BY, BH, L / 2 + 9.0)
blob_cloud('buoy', M['baBuoy'], [(PL.p(bx, by, 0.15), 0.7 * S, 1.0)], subdivisions=2)
tube('mooringLine', M['baPole'], [PL.p(*along(BX, BY, BH, L / 2 - 0.4), TOP + 0.5), PL.p(*along(BX, BY, BH, L / 2 + 4.5), 0.2), PL.p(bx, by, 0.2)], 0.08 * S)
SPOTS = [(*along(BX, BY, BH, s, t), TOP - 0.2) for s, t in ((-5.0, -1.0), (-4.2, 1.1), (-2.8, 0.2), (-2.0, -1.2), (1.8, 0.0))]
SPOTS += [(*along(BX, BY, BH, s, t), -2.1) for s, t in ((-10.0, -1.0), (-11.4, 1.6), (-5.0, -4.8), (-2.6, -5.6), (1.0, 5.0))]
SPOTS += [(*point(s, u), seabed(*point(s, u))) for s, u in ((-22.0, 9.0), (-20.4, 8.6), (-6.0, 8.8))]
K.people(SPOTS, PL.people_scale(), seed=1954)
K.build({'wash': M['baWash'], 'foam': M['baFoam'], 'deck': M['baDeck'], 'cabin': M['baHull'], 'glass': M['baGlass'], 'canopy': M['baCanopy'],
         'water': M['baWater']})

R_TURN = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('bikini-atoll')
