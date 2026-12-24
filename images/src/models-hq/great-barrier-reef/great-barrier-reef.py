# The Great Barrier Reef in the high-quality look (hq.py, parts.py), laid out in metres: a close patch of
# the reef some thirty-five metres across, seen through clear shallows under a metre deep, its coral on
# low mounds; staghorn and finger corals branching in soft blues, violets, golds, greens and ambers, table
# corals spreading their plates, brain corals with their maze of grooves, boulder corals, and sand
# channels between them; a giant clam with its blue mantle, a green turtle come up to breathe, parrotfish,
# a humphead wrasse and a school of golden trevally; beyond the reef's edge the deep blue; at the back
# a sandy cay with its octopus bushes and grasses, as on the toon; and a snorkel boat moored off the
# edge, its snorkellers wading over the sand.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P great-barrier-reef.py -- great-barrier-reef-1024.png 1024 great-barrier-reef.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
PL = Plan(0.085, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(2016)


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
    """Mixes `colour` into the material's colour by the socket `fac`."""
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
    """The socket `src` mapped from lo..hi onto 0..amount."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(src, r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
    r.inputs['To Max'].default_value = amount
    return r.outputs['Result']


def attribute(mat, name):
    at = mat.node_tree.nodes.new('ShaderNodeAttribute')
    at.attribute_name = name
    return at.outputs['Fac']


def noise(mat, size, detail=4.0):
    """Noise over the model with features about `size` metres across."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    geo = n.new('ShaderNodeNewGeometry')
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.0 / (size * S)
    nz.inputs['Detail'].default_value = detail
    l.new(geo.outputs['Position'], nz.inputs['Vector'])
    return nz.outputs['Fac']


def tipped(name, base, vary, tip, rough=0.75, bump=0.6):
    """A coral's colour, paler toward its growing tips (the attribute 'tip')."""
    mat = cavity(material(name, base, rough, vary=vary, vary_scale=60, bump=bump, bump_scale=900), 0.02, 0.55)
    mix_in(mat, ranged(mat, attribute(mat, 'tip'), 0.3, 1.0, 0.75), tip)
    return mat


def water():
    """The sea: clear, refracting, its colour deepening the farther light goes through it; shadows pass."""
    mat = material('grWater', '#f4fcfb', 0.02, bump=0.05, bump_scale=70, transmission=1.0)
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
    vol.inputs['Color'].default_value = lin('#4fcfc8')
    vol.inputs['Density'].default_value = 7.0
    l.new(vol.outputs['Volume'], out.inputs['Volume'])
    return mat


def sea_floor():
    """The sand, mottled with rubble and turf where the reef grows (the attribute 'reef'), and past the
    reef's edge the deep blue painted on (the attribute 'deep')."""
    mat = material('grFloor', '#e9dfc3', 0.9, vary='#d9cca9', vary_scale=60, bump=0.5, bump_scale=260)
    mix_in(mat, ranged(mat, noise(mat, 2.2, 6.0), 0.48, 0.64, 0.8), '#c9bf9a')
    n, l = mat.node_tree.nodes, mat.node_tree.links
    turf = n.new('ShaderNodeMath')
    turf.operation = 'MULTIPLY'
    l.new(ranged(mat, noise(mat, 1.4, 6.0), 0.45, 0.6, 0.85), turf.inputs[0])
    l.new(attribute(mat, 'reef'), turf.inputs[1])
    mix_in(mat, turf.outputs['Value'], '#8a8560')
    caustic = n.new('ShaderNodeTexVoronoi')
    caustic.feature = 'DISTANCE_TO_EDGE'
    caustic.inputs['Scale'].default_value = 1.0 / (0.9 * S)
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], caustic.inputs['Vector'])
    mix_in(mat, ranged(mat, caustic.outputs['Distance'], 0.06, 0.0, 0.35), '#fbf8ea')
    deep = attribute(mat, 'deep')
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin('#2b8fb8')
    els[1].position, els[1].color = 1.0, lin('#123f80')
    els.new(0.45).color = lin('#1c66a3')
    l.new(deep, ramp.inputs['Fac'])
    mix_in(mat, ranged(mat, deep, 0.0, 0.2, 1.0), ramp.outputs['Color'])
    return mat


def brain(name, base, groove):
    """A brain coral: its ridges and grooves winding in a maze."""
    mat = material(name, base, 0.8, vary=base, vary_scale=40)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    geo = n.new('ShaderNodeNewGeometry')
    wave = n.new('ShaderNodeTexWave')
    wave.wave_type = 'RINGS'
    wave.inputs['Scale'].default_value = 1.0 / (0.6 * S)
    wave.inputs['Distortion'].default_value = 14.0
    wave.inputs['Detail'].default_value = 3.0
    wave.inputs['Detail Scale'].default_value = 2.5
    l.new(geo.outputs['Position'], wave.inputs['Vector'])
    mix_in(mat, ranged(mat, wave.outputs['Fac'], 0.25, 0.6, 0.8), groove)
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.8
    bump.inputs['Distance'].default_value = 0.003
    l.new(wave.outputs['Fac'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return mat


def patterned(name, base, lines, cell, amount=0.8, rough=0.6):
    """Plates in a pattern (a turtle's scutes, the scales on its skin): cells of `base` with `lines` between."""
    mat = material(name, base, rough, vary=base, vary_scale=40)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    geo = n.new('ShaderNodeNewGeometry')
    vor = n.new('ShaderNodeTexVoronoi')
    vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs['Scale'].default_value = 1.0 / (cell * S)
    l.new(geo.outputs['Position'], vor.inputs['Vector'])
    edge = n.new('ShaderNodeMapRange')
    edge.clamp = True
    l.new(vor.outputs['Distance'], edge.inputs['Value'])
    edge.inputs['From Min'].default_value, edge.inputs['From Max'].default_value = 0.02, 0.1
    edge.inputs['To Min'].default_value, edge.inputs['To Max'].default_value = amount, 0.0
    mix_in(mat, edge.outputs['Result'], lines)
    return mat


M['grWater'] = water()
M['grFloor'] = sea_floor()
M['grSand'] = material('grSand', '#f1e9d2', 0.9, vary='#e4d9bb', vary_scale=40, bump=0.4, bump_scale=300)
M['grSide'] = material('grSide', '#1d6f9f', 0.3, vary='#1a6591', vary_scale=10, coat=0.3)
STAG = [tipped(f'grStag{k}', c, v, t) for k, (c, v, t) in enumerate((('#7469b8', '#6a5fad', '#d9d6f2'), ('#d9b046', '#cba23f', '#f7ebb8'),
                                                                    ('#4fa77f', '#479a74', '#cdeedd'), ('#c4843a', '#b67834', '#f0d6a8'),
                                                                    ('#4a86c6', '#437abb', '#d0e3f5'), ('#9489c0', '#887db4', '#e5e2f2')))]
PLATES = [tipped(f'grPlate{k}', c, v, t, rough=0.8, bump=0.9) for k, (c, v, t) in enumerate((('#6f7f40', '#62713a', '#a9b878'),
                                                                                              ('#94764a', '#856a42', '#c2a777'),
                                                                                              ('#7b6a45', '#6e5f3e', '#a99670')))]
BRAINS = [brain('grBrain0', '#d3a33a', '#7a5a22'), brain('grBrain1', '#8aa344', '#4f6526')]
BOULDERS = [cavity(material(f'grBoulder{k}', c, 0.9, vary=v, vary_scale=80, bump=1.0, bump_scale=700), 0.03, 0.5)
            for k, (c, v) in enumerate((('#9c8156', '#8c734c'), ('#7f8a58', '#727c4f')))]
M['grShell'] = cavity(material('grShell', '#ece6d3', 0.6, vary='#ddd5be', vary_scale=60, bump=0.5, bump_scale=400), 0.02, 0.6)
M['grMantle'] = patterned('grMantle', '#2a8fbf', '#8fdcea', 0.06, amount=0.6)
M['grCarapace'] = patterned('grCarapace', '#6e5a3a', '#2f2618', 0.22)
M['grSkin'] = patterned('grSkin', '#8d8866', '#d8d2b2', 0.05, amount=0.5)
M['grParrot'] = material('grParrot', '#1f8fb0', 0.4, vary='#2aa58f', vary_scale=200, coat=0.4)
M['grParrotFin'] = material('grParrotFin', '#d9c45a', 0.5)
M['grWrasse'] = material('grWrasse', '#2c6f8c', 0.45, vary='#3d7f6a', vary_scale=150, coat=0.3)
M['grTrevally'] = material('grTrevally', '#e2bf3c', 0.35, vary='#d6c88a', vary_scale=150, coat=0.5)
M['grTrevallyFin'] = material('grTrevallyFin', '#f0d35c', 0.5)
M['grBush'] = material('grBush', '#7f9c72', 0.85, vary='#6e8a63', vary_scale=40, bump=0.7, bump_scale=200)
M['grBush2'] = material('grBush2', '#5f9442', 0.85, vary='#538539', vary_scale=40, bump=0.7, bump_scale=200)
M['grGrass'] = material('grGrass', '#a9b26a', 0.8, vary='#97a15c', vary_scale=40)
M['grHull'] = material('grHull', '#eef0ee', 0.35, vary='#e2e5e3', vary_scale=20, coat=0.3)
M['grTrim'] = material('grTrim', '#2a5f9e', 0.5)
M['grCanopy'] = material('grCanopy', '#2f6fae', 0.7)
M['grMotor'] = material('grMotor', '#30343a', 0.4, metallic=0.3)
M['grPole'] = material('grPole', '#a3a8ad', 0.35, metallic=0.6)
M['grSeat'] = material('grSeat', '#d9d6cc', 0.6)

# ------------------------------------------------------------------ the sea floor, the reef's edge, the cay
CAYE = (1.0, 12.4, 6.2, 3.0, math.radians(-6.0))      # its middle, half-length, half-width and turn


def caye(x, y):
    """1 at the cay's middle, 0 at its shore, below 0 out from it."""
    cx, cy, a, b, rot = CAYE
    u = (x - cx) * math.cos(rot) + (y - cy) * math.sin(rot)
    v = -(x - cx) * math.sin(rot) + (y - cy) * math.cos(rot)
    return 1.0 - math.hypot(u / a, v / b)


def on_caye(s, t):
    cx, cy, a, b, rot = CAYE
    return cx + s * a * math.cos(rot) - t * b * math.sin(rot), cy + s * a * math.sin(rot) + t * b * math.cos(rot)


def reef_edge(x, y):
    """How far (x, y) lies out past the reef's edge, in metres."""
    a = math.atan2(y, x)
    return math.hypot(x, y) - 12.6 - 1.0 * math.sin(3 * a + 1.0) - 0.6 * math.sin(7 * a + 0.3)


def seabed(x, y):
    """The sea floor or the cay, metres from the water's top."""
    c = caye(x, y)
    if c > 0.0:
        return 1.1 * smooth(c / 0.45)
    bed = -0.97 + 0.12 * vnoise(x / 3.0, y / 3.0) + 0.08 * vnoise(x / 1.1 + 7.0, y / 1.1)
    bed += 0.42 * smooth((density(x, y) - 0.42) / 0.22) * (0.7 + 0.3 * vnoise(x / 0.7, y / 0.7 + 3.0)) * (1.0 - smooth((reef_edge(x, y) + 1.5) / 1.5))
    h = bed * (1.0 - smooth((c + 0.55) / 0.55))
    return h * (1.0 - smooth((math.hypot(x, y) - PL.reach + 1.8) / 1.6))


def deep(x, y):
    return smooth(reef_edge(x, y) / 2.5) * (1.0 - smooth((caye(x, y) + 0.75) / 0.25))


def density(x, y):
    """How thick the coral grows, 0 to 1: patches with channels of sand between."""
    return 0.65 * vnoise(x / 4.5 + 3.0, y / 4.5) + 0.35 * vnoise(x / 1.8, y / 1.8 + 5.0)


def pick(z, nz, x, y):
    """The cay's dry sand, else the sea floor."""
    return 1 if z > 0.05 * S and caye(x / S + PL.ox, y / S + PL.oy) > -0.05 else 0


land = ground_tile(lambda x, y: seabed(x / S + PL.ox, y / S + PL.oy) * S, [M['grFloor'], M['grSand'], M['grSide']], pick, rings=280, segs=840, side=2)
XY = [(v.co.x / S + PL.ox, v.co.y / S + PL.oy) for v in land.data.vertices]
for attr, fn in (('deep', deep), ('reef', lambda x, y: (1.0 - deep(x, y)) * smooth((density(x, y) - 0.35) / 0.2))):
    land.data.attributes.new(attr, 'FLOAT', 'POINT').data.foreach_set('value', [fn(x, y) for x, y in XY])
K = Kit(PL)
K.clipped('water', [(1.6 * PL.reach * math.cos(2 * math.pi * k / 96), 1.6 * PL.reach * math.sin(2 * math.pi * k / 96)) for k in range(96)], -0.99, 0.02)


# ------------------------------------------------------------------ meshes built piece by piece
MESHES = {}


def pieces(role):
    """The mesh for a role, with its 'tip' value on every point (0 at a coral's base, 1 at its tips)."""
    if role not in MESHES:
        bm = bmesh.new()
        bm.verts.layers.float.new('tip')
        MESHES[role] = bm
    return MESHES[role]


def add_loft(bm, rings, tips=None, cap=True):
    """Faces through rings of points in metres (each the same length, going round), capped at both ends."""
    tip = bm.verts.layers.float['tip']
    vs = []
    for i, ring in enumerate(rings):
        row = [bm.verts.new(PL.p(*p)) for p in ring]
        for v in row:
            v[tip] = tips[i] if tips else 0.0
        vs.append(row)
    n = len(rings[0])
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))
    if cap:
        bm.faces.new(list(reversed(vs[0])))
        bm.faces.new(vs[-1])


def rod(bm, a, b, ra, rb, ta, tb, n=6):
    """A tapering rod from a to b (points in metres), ra to rb thick, its 'tip' running ta to tb, rounded at b."""
    pa, pb = Vector(a), Vector(b)
    d = (pb - pa).normalized()
    u = d.orthogonal().normalized()
    v = d.cross(u)
    ring = [[p + (u * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n)) * r for k in range(n)] for p, r in ((pa, ra), (pb, rb))]
    end = pb + d * rb * 0.8
    add_loft(bm, [ring[0], ring[1], [end] * n], [ta, tb, tb], cap=False)


def local(cx, cy, a):
    """A frame at (cx, cy) heading a: (s ahead, t to the left, z) -> metres."""
    ca, sa = math.cos(a), math.sin(a)
    return lambda s, t, z: (cx + ca * s - sa * t, cy + sa * s + ca * t, z)


# ------------------------------------------------------------------ the corals
def staghorn(x, y, size, role):
    """A staghorn or finger coral: branches forking up and out from its base, never breaking the surface."""
    bm = pieces(role)
    z0 = seabed(x, y)
    stack = []
    m = rng.randint(8, 12)
    for k in range(m):
        az = 2 * math.pi * k / m + rng.uniform(-0.3, 0.3)
        stack.append(((x, y, z0 - 0.05), az, math.radians(rng.uniform(32.0, 72.0)), size * rng.uniform(0.3, 0.42), 0.1, 0))
    while stack:
        (sx, sy, sz), az, el, ln, r, dep = stack.pop()
        e = (sx + ln * math.cos(el) * math.cos(az), sy + ln * math.cos(el) * math.sin(az), min(sz + ln * math.sin(el), -0.14))
        rod(bm, (sx, sy, sz), e, r, 0.85 * r, dep / 4.0, (dep + 1) / 4.0)
        if dep < 3:
            forks = rng.randint(1, 3)
            for k in range(forks):
                spread = (k - (forks - 1) / 2.0) * 0.7 + rng.uniform(-0.25, 0.25)
                stack.append((e, az + spread, min(1.45, el + rng.uniform(-0.1, 0.35)), ln * rng.uniform(0.6, 0.8), 0.85 * r, dep + 1))


def table(x, y, rad, role):
    """A table coral: a short stalk and a wide plate, turned up a little at its ragged rim."""
    bm = pieces(role)
    z0 = seabed(x, y)
    top = min(z0 + rng.uniform(0.25, 0.45), -0.22)
    rod(bm, (x, y, z0 - 0.05), (x, y, top), 0.16, 0.12, 0.0, 0.2)
    ph = (rng.uniform(0.0, 6.3), rng.uniform(0.0, 6.3), rng.uniform(0.0, 6.3))
    n = 36
    rim = [rad * (1.0 + 0.1 * math.sin(3 * 2 * math.pi * k / n + ph[0]) + 0.06 * math.sin(7 * 2 * math.pi * k / n + ph[1])
                  + 0.04 * math.sin(13 * 2 * math.pi * k / n + ph[2])) for k in range(n)]
    tilt = rng.uniform(-0.08, 0.08)
    rings, tips = [], []
    for f, dz, tp in ((0.0, 0.05, 0.3), (0.35, 0.03, 0.4), (0.7, 0.0, 0.6), (1.0, 0.06, 1.0), (1.0, -0.02, 1.0), (0.7, -0.08, 0.6), (0.3, -0.06, 0.3)):
        ring = []
        for k in range(n):
            ca, sa = math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)
            rr = max(0.05, f * rim[k])
            ring.append((x + rr * ca, y + rr * sa, top + dz + 0.12 * rad * f ** 2 + tilt * rr * ca))
        rings.append(ring)
        tips.append(tp)
    add_loft(bm, rings, tips)


BRAIN_BLOBS = ([], [])
BOULDER_BLOBS = ([], [])


def brain_coral(x, y, r, k):
    BRAIN_BLOBS[k].append((PL.p(x, y, min(seabed(x, y) - 0.25 * r, -0.12 - 0.72 * r)), r * S, 0.72))


def boulder(x, y, r, k):
    """A boulder coral: a few lumps grown together."""
    z0 = seabed(x, y)
    for j in range(rng.randint(3, 5)):
        a = 2.4 * j + rng.uniform(0.0, 1.0)
        rr = r * rng.uniform(0.45, 0.7)
        d = r * 0.45 * min(1, j)
        BOULDER_BLOBS[k].append((PL.p(x + d * math.cos(a), y + d * math.sin(a), min(z0 - 0.1 * rr, -0.2 - 0.6 * rr)), rr * S, 0.7))


# where things stand on the sand, kept clear of coral: (x, y, radius)
TURTLE = (-5.0, -7.6, math.radians(28.0))
CLAM = (-0.4, -9.4, math.radians(12.0))
BOAT = (9.6, -11.2, math.radians(28.0))
WADERS = [(5.6, -8.4), (3.9, -7.2), (7.0, -6.6), (2.0, -9.2)]
PARROTS = [(1.2, -4.6, 0.4), (2.6, -3.5, 0.6), (-2.6, -3.2, -2.6)]
WRASSE = (4.4, -1.4, 2.4)
SCHOOL = (-1.6, -6.0)
CLEAR = [(TURTLE[0], TURTLE[1], 2.4), (CLAM[0], CLAM[1], 1.4), (WRASSE[0], WRASSE[1], 1.6), (SCHOOL[0], SCHOOL[1], 2.2)]
CLEAR += [(x, y, 1.3) for x, y in WADERS] + [(x, y, 1.0) for x, y, a in PARROTS]
PLACED = []
STEP = 0.45
ROWS = int(2 * PL.reach / STEP)
CANDIDATES = [(-PL.reach + STEP * (i + rng.random()), -PL.reach + STEP * (j + rng.random())) for i in range(ROWS) for j in range(ROWS)]
rng.shuffle(CANDIDATES)
for x, y in CANDIDATES:
    if reef_edge(x, y) > -0.6 or caye(x, y) > -0.6 or any(math.hypot(x - cx, y - cy) < cr for cx, cy, cr in CLEAR):
        continue
    d = density(x, y)
    if d < 0.28 + 0.22 * rng.random():
        continue
    kind = rng.choices(('stag', 'finger', 'table', 'brain', 'boulder'), (0.58, 0.16, 0.1, 0.07, 0.09))[0]
    size = {'stag': rng.uniform(1.5, 2.6), 'finger': rng.uniform(0.6, 0.9), 'table': rng.uniform(0.8, 1.4),
            'brain': rng.uniform(0.5, 1.0), 'boulder': rng.uniform(0.6, 1.1)}[kind]
    if all(math.hypot(x - px, y - py) > 0.5 * (size + ps) for px, py, ps in PLACED):
        PLACED.append((x, y, size))
        if kind == 'stag':
            staghorn(x, y, size, f'stag{len(PLACED) % len(STAG)}')
        elif kind == 'finger':
            staghorn(x, y, size, f'stag{(len(PLACED) + 3) % len(STAG)}')
        elif kind == 'table':
            table(x, y, size, f'plate{len(PLACED) % len(PLATES)}')
        elif kind == 'brain':
            brain_coral(x, y, size, len(PLACED) % 2)
        else:
            boulder(x, y, size, len(PLACED) % 2)
for k, blobs in enumerate(BRAIN_BLOBS):
    blob_cloud(f'brains{k}', BRAINS[k], blobs, subdivisions=3)
for k, blobs in enumerate(BOULDER_BLOBS):
    blob_cloud(f'boulders{k}', BOULDERS[k], blobs, subdivisions=2)


# ------------------------------------------------------------------ the giant clam
def giant_clam(cx, cy, a, L):
    """A giant clam half sunk in the sand: its fluted valves, their wavy lips, the blue mantle between them."""
    at = local(cx, cy, a)
    z0 = seabed(cx, cy) - 0.12
    shell, mantle = [], []
    for i in range(17):
        s = (i / 16 - 0.5) * L
        f = math.sqrt(max(0.0, 1.0 - (2 * s / L) ** 2))
        w = 0.27 * L * f ** 0.7 * (1.0 + 0.1 * abs(math.cos(5 * math.pi * s / L)))
        lip = z0 + 0.36 * L * f ** 0.5 + 0.05 * L * math.sin(10 * math.pi * s / L) * f
        ring = []
        for k in range(16):
            th = math.pi * k / 15
            ring.append(at(s, -w * math.cos(th) * (0.9 + 0.1 * math.sin(th)), lip - (lip - z0) * math.sin(th)))
        shell.append(ring + [at(s, 0.0, lip - 0.02 * L)])
        top = [at(s, t * w * 0.8, lip + 0.01 * L + 0.035 * L * f * (1.0 - t * t)) for t in (-1.0, -0.5, 0.0, 0.5, 1.0)]
        mantle.append(top + [at(s, t * w * 0.8, lip - 0.03 * L) for t in (0.5, 0.0, -0.5)])
    add_loft(pieces('shell'), shell)
    add_loft(pieces('mantle'), mantle)


giant_clam(*CLAM, 1.05)


# ------------------------------------------------------------------ the green turtle
def turtle(cx, cy, a, z, sc):
    """A green turtle swimming, its shell `sc` metres long: its domed shell, its head, its long front
    flippers mid-stroke, its short back ones."""
    at = local(cx, cy, a)

    def tp(s, t, dz):
        return at(s * sc, t * sc, z + dz * sc)

    rings = []
    for i in range(15):
        s = -0.5 + 1.05 * i / 14
        f = math.sqrt(max(0.0, 1.0 - ((s - 0.03) / 0.53) ** 2))
        w = max(0.02, 0.43 * f)
        ring = []
        for k in range(16):
            th = 2 * math.pi * k / 16
            up = 0.17 * f ** 0.8 if math.sin(th) > 0 else 0.06 * f
            ring.append(tp(s, w * math.cos(th), up * math.sin(th)))
        rings.append(ring)
    add_loft(pieces('carapace'), rings)
    skin = pieces('skin')
    add_loft(skin, [[tp(0.42 + 0.1 * j, 0.1 * (1.0 - 0.15 * j) * math.cos(2 * math.pi * k / 10),
                        0.01 + 0.075 * (1.0 - 0.1 * j) * math.sin(2 * math.pi * k / 10))
                     for k in range(10)] for j in range(4)])
    add_loft(skin, [[tp(0.72 + 0.12 * j * j - 0.05 * j, 0.085 * (1.0 - 0.45 * j) * math.cos(2 * math.pi * k / 10),
                        0.02 + 0.065 * (1.0 - 0.45 * j) * math.sin(2 * math.pi * k / 10)) for k in range(10)] for j in range(3)])
    for side in (-1.0, 1.0):
        for path, wide in ((((0.3, 0.3, 0.0), (0.22, 0.62, -0.06), (0.05, 0.86, -0.12), (-0.15, 1.0, -0.16)), (0.13, 0.15, 0.1, 0.03)),
                           (((-0.38, 0.2, 0.0), (-0.52, 0.3, -0.02), (-0.62, 0.36, -0.03)), (0.09, 0.08, 0.03))):
            rings = []
            for j, (s, t, dz) in enumerate(path):
                rings.append([tp(s + wide[j] * math.cos(2 * math.pi * k / 8) * 0.5, side * t, dz + 0.025 * math.sin(2 * math.pi * k / 8)) for k in range(8)])
            add_loft(skin, rings)


turtle(*TURTLE, -0.08, 1.25)


# ------------------------------------------------------------------ the fish
def fish(cx, cy, z, a, L, body, fin, tall=0.32):
    """A fish L metres long heading a: its body, its tail and its fin along the back."""
    at = local(cx, cy, a)
    rings = []
    for i in range(9):
        s = (0.5 - i / 8) * L
        f = math.sin(math.pi * (0.06 + 0.88 * i / 8)) ** 0.8
        h, w = 0.5 * tall * L * f, 0.16 * tall * L * f + 0.004
        rings.append([at(s, w * math.cos(2 * math.pi * k / 8), z + h * math.sin(2 * math.pi * k / 8)) for k in range(8)])
    add_loft(pieces(body), rings)
    for outline in (((-0.42, 0.0), (-0.66, 0.2), (-0.6, 0.0), (-0.66, -0.2)), ((0.15, 0.13), (-0.05, 0.2), (-0.3, 0.12), (-0.05, 0.12))):
        add_loft(pieces(fin), [[at(s * L, t * 0.012 * L, z + hz * L * tall / 0.32) for s, hz in outline] for t in (-1.0, 1.0)])


for x, y, a in PARROTS:
    fish(x, y, -0.3, a, 0.75, 'parrot', 'parrotFin')
fish(*WRASSE[:2], -0.35, WRASSE[2], 1.6, 'wrasse', 'wrasse', tall=0.36)
for k in range(11):
    rr, th = 0.55 * math.sqrt(k + 1), 2.4 * k
    x, y = SCHOOL[0] + 1.4 * rr * math.cos(th), SCHOOL[1] + rr * math.sin(th)
    fish(x, y, -0.25 - 0.05 * (k % 3), 0.3 + 0.06 * (k % 3), 0.75, 'trevally', 'trevallyFin', tall=0.34)


# ------------------------------------------------------------------ the cay: its bushes and grasses
BUSHES = ([], [])
for k, (s, t, r) in enumerate(((-0.55, 0.05, 1.0), (-0.2, 0.25, 1.3), (0.25, -0.05, 1.1), (0.55, 0.2, 0.8), (-0.3, -0.3, 0.8), (0.05, 0.45, 0.9),
                                (0.0, -0.15, 1.2))):
    x, y = on_caye(s, t)
    z = seabed(x, y)
    for j in range(16):
        a = 2.4 * j + k
        d = r * 0.85 * math.sqrt(j / 16)
        BUSHES[k % 2].append((PL.p(x + d * math.cos(a), y + d * math.sin(a), z + r * (1.25 - 0.9 * (d / r) ** 2)), r * rng.uniform(0.35, 0.5) * S, 0.85))
blob_cloud('bushes0', M['grBush'], BUSHES[0], subdivisions=2)
blob_cloud('bushes1', M['grBush2'], BUSHES[1], subdivisions=2)
grass = K.bm('grass')
for k in range(70):
    th = 2.4 * k
    s, t = 0.85 * math.cos(th) * (0.75 + 0.2 * math.sin(5.0 * k)), 0.78 * math.sin(th) * (0.75 + 0.2 * math.sin(5.0 * k))
    x, y = on_caye(s, t)
    z = seabed(x, y)
    for j in range(5):
        a = 1.26 * j + 0.3 * k
        tip = PL.p(x + 0.3 * math.cos(a), y + 0.3 * math.sin(a), z + 0.55)
        b0, b1 = PL.p(x + 0.04 * math.sin(a), y - 0.04 * math.cos(a), z - 0.05), PL.p(x - 0.04 * math.sin(a), y + 0.04 * math.cos(a), z - 0.05)
        grass.faces.new((grass.verts.new(b0), grass.verts.new(b1), grass.verts.new(tip)))


# ------------------------------------------------------------------ the snorkel boat and the snorkellers
def along(cx, cy, a, s, t=0.0):
    return cx + math.cos(a) * s - math.sin(a) * t, cy + math.sin(a) * s + math.cos(a) * t


BX, BY, BA = BOAT
L, W, TOP, KEEL = 5.8, 2.2, 0.75, -0.4
rings, rails, deck = [], ([], []), ([], [])
for i in range(21):
    f = i / 20
    w = 0.5 * W * max(0.05, min(1.0, 1.25 * math.sin(math.pi * (0.5 + 0.5 * f)) ** 0.5))
    zt, zb = TOP + 0.3 * f ** 4, KEEL * max(0.15, (2.0 * w / W) ** 0.5)
    s = (f - 0.5) * L
    zs = 0.4 * zt + 0.6 * zb
    rings.append([PL.p(*along(BX, BY, BA, s, t), z) for t, z in ((-w, zt), (-0.9 * w, zs), (0.0, zb), (0.9 * w, zs), (w, zt))])
    for k, side in enumerate((-1.0, 1.0)):
        rails[k].append(PL.p(*along(BX, BY, BA, s, side * w), zt + 0.03))
        deck[k].append(along(BX, BY, BA, s, side * 0.9 * w))
loft('boat', M['grHull'], rings)
for k, rail in enumerate(rails):
    tube(f'boatTrim{k}', M['grTrim'], rail, 0.06 * S)
K.solid('deck', deck[0] + deck[1][::-1], TOP - 0.45, TOP - 0.15)
K.solid('console', [along(BX, BY, BA, s, t) for s, t in ((0.4, -0.45), (1.2, -0.45), (1.2, 0.45), (0.4, 0.45))], TOP - 0.15, TOP + 0.85)
K.solid('seat', [along(BX, BY, BA, s, t) for s, t in ((-0.6, -0.55), (-0.1, -0.55), (-0.1, 0.55), (-0.6, 0.55))], TOP - 0.15, TOP + 0.3)
K.solid('canopy', [along(BX, BY, BA, s, t) for s, t in ((-1.2, -1.05), (1.4, -1.05), (1.4, 1.05), (-1.2, 1.05))], TOP + 1.9, TOP + 2.0)
for s in (-1.1, 1.3):
    for t in (-0.95, 0.95):
        cylinder(f'canopyPost{s}{t}', M['grPole'], 0.03 * S, 2.1 * S, PL.p(*along(BX, BY, BA, s, t), TOP - 0.15).to_tuple(), segs=6)
K.solid('motor', [along(BX, BY, BA, s, t) for s, t in ((-3.75, -0.25), (-3.25, -0.25), (-3.25, 0.25), (-3.75, 0.25))], -0.5, TOP + 0.6)
SPOTS = [(*along(BX, BY, BA, 0.0, -0.2), TOP - 0.15), (*along(BX, BY, BA, -1.8, 0.5), TOP - 0.15)]
SPOTS += [(x, y, seabed(x, y)) for x, y in WADERS]
K.people(SPOTS, PL.people_scale(1.0), seed=1975)

MATS = {'shell': M['grShell'], 'mantle': M['grMantle'], 'carapace': M['grCarapace'], 'skin': M['grSkin'], 'parrot': M['grParrot'],
        'parrotFin': M['grParrotFin'], 'wrasse': M['grWrasse'], 'trevally': M['grTrevally'], 'trevallyFin': M['grTrevallyFin']}
MATS.update({f'stag{k}': mat for k, mat in enumerate(STAG)})
MATS.update({f'plate{k}': mat for k, mat in enumerate(PLATES)})
for role, bm in MESHES.items():
    finish(role, bm, MATS[role], smooth_all=True)
K.build({'water': M['grWater'], 'grass': M['grGrass'], 'deck': M['grSeat'], 'console': M['grHull'], 'seat': M['grSeat'], 'canopy': M['grCanopy'],
         'motor': M['grMotor']})

render('great-barrier-reef')
