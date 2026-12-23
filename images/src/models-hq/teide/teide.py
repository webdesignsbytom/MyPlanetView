# Teide National Park in the high-quality look (hq.py, parts.py), laid out in metres and kept low: the Roques de
# García in Las Cañadas, as a museum model, with the lower flank of Teide's cone rising low along the back, its
# ochre pumice streaked with dark tongues of lava, rounding over before the edge. In front, the Roque Cinchado,
# the rock worn thin at its waist so that it leans out top-heavy over its foot, with its neighbours: a slender
# spire, a squat tower and the great fluted mass of La Catedral on the low ridge behind. Black lava fields with
# rusty and ochre patches spread over the pumice plain; blue-violet spires of flowering tajinaste and round
# bushes of retama broom grow among them. The path to the viewpoint runs from the car park to a paved terrace
# before the Roque Cinchado and on round the rocks, with visitors along it, and the low stone parador with its
# wooden balcony stands to the side.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P teide.py -- teide-1024.png 1024 teide.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.03, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(3718)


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


def height(mat):
    """The height over the base's top, in metres, as a socket."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], sep.inputs['Vector'])
    m = n.new('ShaderNodeMath')
    m.operation = 'MULTIPLY_ADD'
    l.new(sep.outputs['Z'], m.inputs[0])
    m.inputs[1].default_value = 1.0 / S
    m.inputs[2].default_value = -G / S
    return m.outputs['Value']


def rock_mat():
    """The Roques' rock: paler and yellower low down where it is worn, darker brown higher up."""
    mat = material('tdRock', '#7a6a5a', 0.9, vary='#706152', vary_scale=6, bump=0.5, bump_scale=150)
    mix_in(mat, ranged(mat, noise(mat, 9.0, 1.5, 1.0), 0.5, 0.68, 0.4), '#5f5145')
    z = height(mat)
    mix_in(mat, ranged(mat, z, 10.0, 2.0, 0.65), '#a69779')
    mix_in(mat, ranged(mat, z, 13.0, 24.0, 0.55), '#55463b')
    return cavity(mat, 0.04, 0.5)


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


def land_mat():
    """The ground: the plain's pale pumice; the flank's browner pumice (the attribute 'flank'); the ridge's
    grey-brown rock (the attribute 'ridge'); and the black lava with its brown, rusty and ochre patches (the
    attribute 'lava'), all blending into each other at their edges."""
    mat = material('tdLand', '#bf9f69', 0.95, vary='#b5965f', vary_scale=8, bump=0.35, bump_scale=250)
    mix_in(mat, ranged(mat, noise(mat, 14.0, 1.0, 1.0), 0.5, 0.66, 0.35), '#9c8a72')
    mix_in(mat, ranged(mat, noise(mat, 11.0, 1.0, 1.0), 0.5, 0.66, 0.3), '#d3bf97')
    flank_ = attribute(mat, 'flank')
    mix_in(mat, flank_, '#b28f62')
    mix_in(mat, times(mat, ranged(mat, noise(mat, 16.0, 1.0, 1.0), 0.5, 0.66, 0.5), flank_), '#8e7055')
    mix_in(mat, ranged(mat, attribute(mat, 'ridge'), 0.0, 1.0, 0.9), '#8c7c69')
    lava = ranged(mat, attribute(mat, 'lava'), 0.32, 0.46, 1.0)
    mix_in(mat, lava, '#3a3430')
    for colour, size, lo, amount in (('#574337', 14.0, 0.45, 0.6), ('#7a4c33', 22.0, 0.58, 0.6), ('#9c7f52', 18.0, 0.6, 0.4)):
        mix_in(mat, times(mat, ranged(mat, noise(mat, size, 1.0, 0.5), lo, lo + 0.22, amount), lava), colour)
    return cavity(mat, 0.03, 0.6)


M['tdLand'] = land_mat()
M['tdPath'] = material('tdPath', '#cfbf9e', 0.95, vary='#c4b493', vary_scale=12, bump=0.3, bump_scale=400)
M['tdAsphalt'] = material('tdAsphalt', '#5b5855', 0.85, vary='#54514e', vary_scale=12, bump=0.2, bump_scale=400)
M['tdCutTop'] = material('tdCutTop', '#a88660', 0.95, vary='#9d7c57', vary_scale=6, bump=0.4, bump_scale=200)
M['tdCutRock'] = material('tdCutRock', '#5e5853', 0.9, vary='#55504b', vary_scale=6, bump=0.5, bump_scale=120)
M['tdRock'] = rock_mat()
M['tdTaj'] = material('tdTaj', '#6c70cc', 0.8, vary='#8288d8', vary_scale=60, bump=0.6, bump_scale=1500, sss=0.1)
M['tdRosette'] = material('tdRosette', '#9eab9c', 0.8, vary='#93a091', vary_scale=40)
M['tdRetama'] = material('tdRetama', '#86905f', 0.9, vary='#7c8656', vary_scale=10, bump=0.5, bump_scale=200)
M['tdRetamaDark'] = material('tdRetamaDark', '#6f7b4e', 0.9, vary='#657046', vary_scale=10, bump=0.5, bump_scale=200)
M['tdStoneWall'] = cavity(material('tdStoneWall', '#72665b', 0.9, vary='#675c52', vary_scale=20, bump=0.6, bump_scale=300), 0.02, 0.5)
M['tdTrim'] = material('tdTrim', '#ede7da', 0.8, vary='#e4ddcf', vary_scale=30)
M['tdTile'] = cavity(material('tdTile', '#8b6a52', 0.85, vary='#80614b', vary_scale=30, bump=0.5, bump_scale=500), 0.02, 0.5)
M['tdWood'] = material('tdWood', '#5f4431', 0.8, vary='#563d2c', vary_scale=40)
M['tdGlass'] = material('tdGlass', '#1f2731', 0.12)
M['tdPave'] = cavity(material('tdPave', '#cbbfa8', 0.9, vary='#c0b49d', vary_scale=20, bump=0.3, bump_scale=300), 0.02, 0.5)
M['tdWall'] = cavity(material('tdWall', '#504944', 0.9, vary='#47413c', vary_scale=20, bump=0.6, bump_scale=300), 0.02, 0.5)
M['tdBoard'] = material('tdBoard', '#3b4f63', 0.5)
M['tdBoulder'] = cavity(material('tdBoulder', '#5a524c', 0.9, vary='#514a44', vary_scale=20, bump=0.5, bump_scale=200), 0.02, 0.5)
M['tdTyre'] = material('tdTyre', '#1f1f21', 0.85)
CARS = []
for name, c in (('tdCarWhite', '#eeeeea'), ('tdCarSilver', '#b9bcbf'), ('tdCarBlue', '#3a62a0'), ('tdCarGrey', '#45484c'),
                ('tdCarYellow', '#e0b83a'), ('tdCarGreen', '#4f7a5a')):
    M[name] = material(name, c, 0.35, vary=c, vary_scale=60, coat=0.4)
    CARS.append(name)
M['tdBusBand'] = material('tdBusBand', '#2f5c94', 0.4, vary='#2b568b', vary_scale=60, coat=0.4)


# ------------------------------------------------------------------ the ground: the plain, Teide's flank, its lava, the ridge, the path
CONE = (-14.0, 250.0)                        # Teide's summit, far off behind the tile


def rim_fall(x, y):
    """The flank rounds over in the last ten metres before the edge, so it falls away in slopes there
    rather than ending in a cut."""
    return 0.12 + 0.88 * smooth((PL.reach - math.hypot(x, y)) / 10.0)


def flank(x, y):
    """Teide's lower flank, rising towards the back."""
    return 12.0 * smooth((228.0 - math.hypot(x - CONE[0], y - CONE[1])) / 30.0) * rim_fall(x, y)


def tongue(x, y):
    """The lava flows run down the flank from the summit in long lobes, ragged at their edges, some spilling
    out on to the plain (0 to 1)."""
    d = math.hypot(x - CONE[0], y - CONE[1])
    across = 228.0 * math.atan2(x - CONE[0], CONE[1] - y)
    flow = smooth((vnoise(d / 16.0 + 3.1, across / 6.5) - 0.56) / 0.1)
    return flow * smooth((238.0 - d) / 6.0) * rim_fall(x, y)


PATH = [(10.0, -31.0), (6.0, -25.0), (1.0, -20.0), (-3.0, -17.0), (-12.0, -13.0), (-19.0, -9.0), (-26.0, -3.0), (-31.0, 4.0)]
PARK = (10.0, -37.0, 20.0, 10.0, 0.12)       # the car park: its middle, length, depth and turn
MIRADOR = (-4.0, -15.0, 11.0, 6.0, 1.75 - math.pi / 2)


def path_d(x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(PATH, PATH[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def outside(rect, x, y):
    """How far (x, y) lies outside a turned rectangle (cx, cy, length, depth, turn), 0 inside."""
    cx, cy, w, d, a = rect
    u = (x - cx) * math.cos(a) + (y - cy) * math.sin(a)
    v = -(x - cx) * math.sin(a) + (y - cy) * math.cos(a)
    return max(abs(u) - w / 2, abs(v) - d / 2, 0.0)


def ridge(x, y):
    """The low rocky ridge the Roques stand along, ending in slopes at both ends."""
    ux, uy = 64.0 / 65.5, 14.0 / 65.5
    along = (x + 34.0) * ux + y * uy
    across = -(x + 34.0) * uy + y * ux
    return 4.0 * smooth(1.0 - abs(across) / 9.0) * smooth(along / 8.0) * smooth((72.0 - along) / 10.0) * (0.8 + 0.4 * vnoise(x / 6.0, y / 6.0))


def malpais(x, y):
    """The black lava field over the plain at the front left, kept off the path and the car park."""
    clear = smooth((path_d(x, y) - 1.8) / 2.5) * smooth(outside(PARK, x, y) / 3.0) * smooth(outside(MIRADOR, x, y) / 3.0)
    return clear * smooth((vnoise(x / 20.0 + 3.0, y / 20.0 + 1.0) - 0.42) / 0.12) * smooth((5.0 - x) / 15.0) * smooth((2.0 - y) / 10.0)


def ground(x, y):
    """The plain with Teide's flank, its lava tongues, the ridge and the lava field's blocky lumps; the path
    and the car park laid level through them."""
    lava = malpais(x, y)
    z = 0.5 + 0.6 * (vnoise(x / 16.0, y / 16.0) - 0.5) + flank(x, y) + 1.1 * tongue(x, y) + ridge(x, y)
    z += 0.9 * lava * (0.65 + 0.7 * vnoise(x / 2.5, y / 2.5))
    park = 1.0 - smooth(outside(PARK, x, y) / 2.0)
    return z + (0.45 - z) * park


def pick(z, nz, x, y):
    """The car park, the path, else the land (its pumice, rock and lava painted by its attributes)."""
    mx, my = x / S + PL.ox, y / S + PL.oy
    if outside(PARK, mx, my) <= 0.0:
        return 2
    return 1 if path_d(mx, my) < 1.2 else 0


def side(z, x, y):
    """The cut at the base's edge: a skin of pumice over dark rock."""
    top = ground(x / S + PL.ox, y / S + PL.oy) * S
    return 3 if z > top - 1.2 * S else 4


land = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S,
                   [M['tdLand'], M['tdPath'], M['tdAsphalt'], M['tdCutTop'], M['tdCutRock']], pick, rings=300, segs=900, side=side, side_rows=6)
XY = [(v.co.x / S + PL.ox, v.co.y / S + PL.oy) for v in land.data.vertices]
ATTRS = {'lava': [max(malpais(x, y), tongue(x, y)) for x, y in XY], 'flank': [smooth((flank(x, y) - 0.6) / 1.6) for x, y in XY],
         'ridge': [smooth((ridge(x, y) - 1.0) / 1.0) for x, y in XY]}
for attr, values in ATTRS.items():
    land.data.attributes.new(attr, 'FLOAT', 'POINT').data.foreach_set('value', values)
K = Kit(PL)
KEEP = []                                    # (x, y, r): ground already taken, kept clear of bushes and stones


# ------------------------------------------------------------------ the Roques de García
def roque(name, x, y, prof, lean, flutes, seed):
    """A rock tower lofted through rings: prof is (height, half-length, half-width) up from its foot; lean
    (dx, dy) per metre of height; flutes how deeply the rain has fluted it."""
    z0 = min(ground(x + u, y + v) for u in (-prof[0][1], prof[0][1]) for v in (-prof[0][2], prof[0][2])) - 0.6
    rings = []
    for h, a, b in prof:
        ring = []
        for k in range(48):
            t = 2 * math.pi * k / 48
            m = 1.0 + 0.3 * (vnoise(2.6 * math.cos(t) + h / 2.5 + seed, 2.6 * math.sin(t) + seed) - 0.5) + flutes * math.sin(11 * t + h / 6.0)
            ring.append(PL.p(x + lean[0] * h + a * m * math.cos(t), y + lean[1] * h + b * m * math.sin(t), z0 + h))
        rings.append(ring)
    loft(name, M['tdRock'], rings)
    KEEP.append((x, y, prof[0][1] + 1.5))


roque('cinchado', -6.0, -4.0, [(0.0, 3.8, 3.2), (1.5, 3.2, 2.7), (3.5, 2.6, 2.2), (5.5, 2.4, 2.0), (8.0, 3.0, 2.4), (10.5, 3.8, 3.0),
                               (13.0, 4.4, 3.4), (15.5, 4.7, 3.4), (17.5, 4.4, 3.1), (19.2, 3.6, 2.5), (20.4, 2.5, 1.7), (21.2, 1.4, 1.0),
                               (21.6, 0.3, 0.25)], (0.075, 0.025), 0.05, 1.0)
roque('torrotito', -22.0, 6.0, [(0.0, 2.6, 2.2), (3.0, 2.3, 1.9), (6.0, 1.9, 1.6), (8.5, 1.4, 1.2), (10.5, 0.9, 0.8), (11.8, 0.4, 0.35),
                                 (12.2, 0.1, 0.1)], (-0.05, 0.0), 0.03, 4.0)
roque('tower', 6.0, 8.0, [(0.0, 4.4, 3.4), (3.0, 4.0, 3.1), (6.5, 3.7, 2.9), (10.0, 3.0, 2.4), (12.5, 2.0, 1.6), (13.8, 0.8, 0.7),
                          (14.2, 0.2, 0.2)], (0.02, 0.0), 0.04, 7.0)
roque('catedral', 22.0, 14.0, [(0.0, 7.8, 5.2), (3.0, 7.4, 5.0), (7.0, 6.8, 4.7), (12.0, 5.9, 4.2), (16.0, 4.9, 3.6), (19.5, 3.7, 2.7),
                               (22.0, 2.4, 1.8), (23.6, 1.1, 0.9), (24.2, 0.2, 0.2)], (-0.03, 0.01), 0.12, 11.0)
BOULDERS = [(-9.5, -6.5, 1.1), (-2.5, -6.0, 0.9), (-8.0, -0.5, 0.8), (-19.5, 3.5, 0.9), (-24.0, 8.0, 0.7), (9.5, 5.0, 1.2),
            (2.5, 6.0, 0.9), (15.0, 10.0, 1.3), (28.5, 10.5, 1.1), (19.0, 8.5, 0.9), (12.0, 13.0, 0.8)]
for x, y, r in BOULDERS:
    K.blob('boulder', x, y, ground(x, y) + 0.2 * r, r, 0.7)
    KEEP.append((x, y, r))

# ------------------------------------------------------------------ the viewpoint's terrace, its wall and board; the path's kerb stones
mx, my, mw, md, ma = MIRADOR
zm = max(ground(mx + u, my + v) for u in (-mw / 2, mw / 2) for v in (-md / 2, md / 2))
cm, sm = math.cos(ma), math.sin(ma)


def local(u, v):
    return mx + cm * u - sm * v, my + sm * u + cm * v


K.solid('pave', [local(u, v) for u, v in ((-mw / 2, -md / 2), (mw / 2, -md / 2), (mw / 2, md / 2), (-mw / 2, md / 2))], zm - 1.0, zm + 0.25)
K.turned_box('wall', *local(0.0, md / 2 - 0.3), mw, 0.6, zm + 0.25, zm + 1.15, ma)
K.turned_box('wall', *local(-mw / 2 + 0.3, 0.6), 0.6, md - 1.2, zm + 0.25, zm + 1.15, ma)
for u in (-2.5, 2.5):
    K.turned_box('wood', *local(u, -md / 2 + 1.6), 1.8, 0.45, zm + 0.25, zm + 0.7, ma)
for u in (mw / 2 - 1.2, mw / 2 - 2.6):
    K.turned_box('wood', *local(u, md / 2 - 1.2), 0.15, 0.15, zm + 0.25, zm + 1.6, ma)
K.turned_box('board', *local(mw / 2 - 1.9, md / 2 - 1.15), 1.7, 0.1, zm + 0.9, zm + 1.8, ma)
KEEP.append((mx, my, 7.0))
for (ax, ay), (bx, by) in zip(PATH, PATH[1:]):
    seg = math.hypot(bx - ax, by - ay)
    nx_, ny_ = -(by - ay) / seg, (bx - ax) / seg
    for k in range(int(seg / 2.2)):
        t = (k + 0.5) * 2.2 / seg
        for s_ in (-1.0, 1.0):
            x, y = ax + (bx - ax) * t + s_ * 1.5 * nx_, ay + (by - ay) * t + s_ * 1.5 * ny_
            if outside(MIRADOR, x, y) > 0.5 and outside(PARK, x, y) > 0.5:
                K.blob('kerb', x, y, ground(x, y) + 0.05, 0.32, 0.6)


# ------------------------------------------------------------------ the parador, low and of dark stone, with its wooden balcony
PX0, PX1, PY0, PY1 = 24.0, 41.0, -22.0, -13.0
zp = min(ground(x, y) for x in (PX0, PX1) for y in (PY0, PY1)) - 0.2
K.box('wall', PX0 - 0.15, PY0 - 0.15, PX1 + 0.15, PY1 + 0.15, zp - 0.5, zp + 0.6)
K.box('stoneWall', PX0, PY0, PX1, PY1, zp, zp + 6.4)
K.band('trim', [(PX0, PY0), (PX1, PY0), (PX1, PY1), (PX0, PY1)], zp + 3.1, zp + 3.3, 0.12)
K.band('trim', [(PX0, PY0), (PX1, PY0), (PX1, PY1), (PX0, PY1)], zp + 6.2, zp + 6.5, 0.2)
hip_roof('paradorRoof', M['tdTile'], *PL.xy((PX0 + PX1) / 2, (PY0 + PY1) / 2), PL.p(0, 0, zp + 6.5).z, (PX1 - PX0) * S, (PY1 - PY0) * S, 2.8 * S,
         over=0.6 * S)
for k in range(7):
    x = PX0 + 1.6 + k * (PX1 - PX0 - 3.2) / 6
    if k != 3:
        K.window(x, PY0, zp + 1.0, 1.0, 1.4, 0.0, -1.0, 'rect', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)
    K.window(x, PY0, zp + 4.1, 1.0, 1.5, 0.0, -1.0, 'rect', frame='trim', glass='glass', sill=False, bars=False, depth=0.3)
    K.window(x, PY1, zp + 4.1, 1.0, 1.5, 0.0, 1.0, 'rect', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)
for y in (PY0 + 3.0, PY1 - 3.0):
    K.window(PX0, y, zp + 4.1, 1.0, 1.5, -1.0, 0.0, 'rect', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)
    K.window(PX1, y, zp + 4.1, 1.0, 1.5, 1.0, 0.0, 'rect', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)
K.portal((PX0 + PX1) / 2, PY0, zp, 2.0, 2.6, 0.0, -1.0, orders=1, shape='round', frame='trim', inner='trim', door='wood')
# the wooden balcony across the middle of the front, on its beams, with its rail and little roof
BX0, BX1 = PX0 + 4.0, PX1 - 4.0
K.box('wood', BX0, PY0 - 1.2, BX1, PY0, zp + 3.3, zp + 3.5)
K.box('wood', BX0, PY0 - 1.2, BX1, PY0 - 1.08, zp + 3.5, zp + 4.5)
K.box('wood', BX0, PY0 - 1.2, BX1, PY0 - 1.0, zp + 4.45, zp + 4.6)
for k in range(int((BX1 - BX0) / 1.5) + 1):
    x = BX0 + k * 1.5
    K.box('wood', x - 0.08, PY0 - 1.2, x + 0.08, PY0 - 1.04, zp + 3.5, zp + 5.6)
K.prism_x('tile', BX0 - 0.2, BX1 + 0.2, [(PY0 - 1.5, zp + 5.5), (PY0, zp + 5.5), (PY0, zp + 6.1)])
for x in (PX0 + 4.0, PX1 - 4.0):
    K.box('stoneWall', x - 0.5, PY1 - 2.8, x + 0.5, PY1 - 2.0, zp + 7.0, zp + 9.4)
    K.box('trim', x - 0.6, PY1 - 2.9, x + 0.6, PY1 - 1.9, zp + 9.4, zp + 9.6)
KEEP.append(((PX0 + PX1) / 2, (PY0 + PY1) / 2, 13.0))


# ------------------------------------------------------------------ the car park: cars and a coach
def along(cx, cy, a, u, v=0.0):
    return cx + math.cos(a) * u - math.sin(a) * v, cy + math.sin(a) * u + math.cos(a) * v


def part(role, cx, cy, a, u, v, length, width, z0, z1):
    K.turned_box(role, *along(cx, cy, a, u, v), length, width, z0, z1, a)


def wheels(name, specs):
    """Wheels as one mesh: (x, y, hub height, heading, radius, width) each."""
    bm = bmesh.new()
    for x, y, zh, a, r, w in specs:
        m = Matrix.Translation(PL.p(x, y, zh)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=r * S, radius2=r * S, depth=w * S, matrix=m)
    return finish(name, bm, M['tdTyre'])


def car(x, y, a, paint):
    """A car: its body, its cabin and the band of its windows; returns its wheels."""
    z = ground(x, y)
    part(paint, x, y, a, 0.0, 0.0, 4.3, 1.8, z + 0.35, z + 1.0)
    part(paint, x, y, a, -0.3, 0.0, 2.3, 1.62, z + 1.0, z + 1.45)
    part('glass', x, y, a, -0.3, 0.0, 2.2, 1.66, z + 1.05, z + 1.38)
    return [(*along(x, y, a, u, v), z + 0.33, a, 0.33, 0.22) for u in (-1.35, 1.35) for v in (-0.8, 0.8)]


px, py, pa = PARK[0], PARK[1], PARK[4]
WHEELS = []
for k, u in enumerate((-7.5, -4.5, -1.5, 1.5, 4.5, 7.5)):
    if k != 3:
        WHEELS += car(*along(px, py, pa, u, 2.4), pa + math.pi / 2 + (0.06 if k % 2 else -0.04), CARS[k])
WHEELS += car(*along(px, py, pa, 1.5, 2.6), pa - math.pi / 2, CARS[3])
BUS = along(px, py, pa, 1.0, -2.6)
zb = ground(*BUS)
part('busWhite', *BUS, pa, 0.0, 0.0, 12.0, 2.5, zb + 0.45, zb + 3.2)
part('glass', *BUS, pa, -0.3, 0.0, 10.6, 2.54, zb + 1.7, zb + 2.75)
part('glass', *BUS, pa, 6.0, 0.0, 0.06, 2.2, zb + 1.3, zb + 2.9)
part('busBand', *BUS, pa, 0.0, 0.0, 12.04, 2.54, zb + 0.75, zb + 1.1)
WHEELS += [(*along(*BUS, pa, u, v), zb + 0.5, pa, 0.5, 0.35) for u in (-3.8, -2.6, 4.0) for v in (-1.1, 1.1)]
wheels('carWheels', WHEELS)
KEEP.append((px, py, 13.0))


# ------------------------------------------------------------------ tajinaste in flower and retama broom
def tajinaste(name, x, y, h):
    """A tajinaste in flower: its rosette of silvery leaves and the tall cone of blue-violet flowers."""
    z = ground(x, y) - 0.1
    lathe(name, M['tdTaj'], [(r * h * S, zz * h * S) for r, zz in ((0.0, 0.05), (0.13, 0.08), (0.15, 0.3), (0.13, 0.55), (0.09, 0.78),
                                                                  (0.045, 0.93), (0.0, 1.0))], PL.p(x, y, z), segs=16, smooth=True)
    blob_cloud(f'{name}Rosette', M['tdRosette'], [(PL.p(x + 0.35 * math.cos(t), y + 0.35 * math.sin(t), z + 0.15), 0.42 * S, 0.45)
                                                  for t in (0.0, 2.1, 4.2)], subdivisions=2)


CLUMPS = [(-14.0, -24.0, 5), (-25.0, -16.0, 4), (9.0, -14.0, 5), (13.0, -3.0, 4), (-15.0, 1.5, 4), (29.0, -3.0, 5), (-1.0, 3.0, 3),
          (37.0, -8.0, 4), (-33.0, -6.0, 4), (-2.0, -28.0, 4), (-8.0, -33.0, 3), (18.0, -18.0, 3), (-36.0, 14.0, 3), (34.0, 4.0, 3)]
for cx, cy, n in CLUMPS:
    for k in range(n):
        x, y = cx + rng.uniform(-2.5, 2.5), cy + rng.uniform(-2.5, 2.5)
        tajinaste(f'taj{cx:.0f}_{cy:.0f}_{k}', x, y, rng.uniform(3.0, 4.6))
        KEEP.append((x, y, 0.8))


def clear(x, y, room):
    """Open ground with room to spare: not the path, the car park, the flank's steep part, nor anything already
    placed."""
    if PL.r(x, y) > PL.reach - 2.0 or path_d(x, y) < 2.4 or outside(PARK, x, y) < 1.5 or flank(x, y) > 6.0:
        return False
    return all(math.hypot(x - kx, y - ky) > kr + room for kx, ky, kr in KEEP)


RETAMA = ([], [])
placed, tries = 0, 0
while placed < 130 and tries < 8000:
    tries += 1
    x, y = rng.uniform(-PL.reach, PL.reach), rng.uniform(-PL.reach, PL.reach)
    r = rng.uniform(1.0, 1.9)
    if clear(x, y, r + 0.3):
        RETAMA[rng.random() < 0.4].append((PL.p(x, y, ground(x, y) + 0.35 * r), r * S, 0.72))
        KEEP.append((x, y, r))
        placed += 1
blob_cloud('retama', M['tdRetama'], RETAMA[0], subdivisions=2)
blob_cloud('retamaDark', M['tdRetamaDark'], RETAMA[1], subdivisions=2)

# ------------------------------------------------------------------ visitors on the terrace, along the path, at the cars and the parador
TERRACE = [local(u, v) for u, v in ((-3.0, 0.8), (-1.0, 1.4), (1.5, 0.6), (3.5, 1.2), (0.0, -1.2))]
WALKERS = [(7.2, -27.8), (3.5, -22.8), (-10.0, -14.6), (-17.5, -10.5), (-24.0, -5.5), (-29.5, 1.0), (5.0, -33.5), (17.5, -33.0),
           (30.0, -24.5), (35.0, -24.0)]
K.people([(x, y, zm + 0.25) for x, y in TERRACE] + [(x, y, ground(x, y)) for x, y in WALKERS], PL.people_scale(1.3), seed=3718)

K.build({'boulder': M['tdBoulder'], 'pave': M['tdPave'], 'wall': M['tdWall'], 'wood': M['tdWood'], 'board': M['tdBoard'], 'kerb': M['tdBoulder'],
         'stoneWall': M['tdStoneWall'], 'trim': M['tdTrim'], 'glass': M['tdGlass'], 'tile': M['tdTile'], 'busWhite': M['tdCarWhite'],
         'busBand': M['tdBusBand'], **{name: M[name] for name in CARS}})

R_TURN = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('teide')
