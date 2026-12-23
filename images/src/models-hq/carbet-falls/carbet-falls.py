# Carbet Falls, the second fall of the Chutes du Carbet on Basse-Terre, in the high-quality look (hq.py,
# parts.py), laid out in metres with the cliff drawn short: the fall dropping out of the rainforest down a
# cliff of dark basalt into its pool. The cliff is cut like a museum model, a slice of it standing across
# the back with its ends and its back sliced flat: its lava flows one over another, each split into
# columns, the rubbly beds between them set back, moss and ferns on its ledges, dark and wet beside the
# fall, the forest on its top. The fall: a white stream thinning to spray, the mist at its foot. The pool
# ringed and strewn with boulders, the river running out of it towards us over its stones; tree ferns
# along its banks; the trail coming through the forest to the wooden footbridge over the river and the
# viewing place by the pool, its visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P carbet-falls.py -- carbet-falls-1024.png 1024 carbet-falls.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.036, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1635)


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


def upward(mat):
    n, l = mat.node_tree.nodes, mat.node_tree.links
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Normal'], sep.inputs['Vector'])
    return sep.outputs['Z']


def basalt():
    """The basalt: each flow its own dark grey (the attribute 'tone'), the rubble between them browner,
    darker and wet by the fall (the attribute 'wet'), moss on whatever faces up, lichen in patches."""
    mat = cavity(material('cfBasalt', '#3c3b38', 0.85, vary='#363532', vary_scale=40, bump=0.3, bump_scale=300), 0.02, 0.35)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin('#2e2d2b')
    els[1].position, els[1].color = 1.0, lin('#4a433b')
    els.new(0.5).color = lin('#3b3a37')
    l.new(attribute(mat, 'tone'), ramp.inputs['Fac'])
    mix_in(mat, ranged(mat, noise(mat, 6.0, 1.0, 1.5), 0.25, 0.75, 0.8), ramp.outputs['Color'])
    mix_in(mat, ranged(mat, noise(mat, 9.0, 1.0, 0.5), 0.5, 0.75, 0.3), '#5d6352')
    mix_in(mat, ranged(mat, attribute(mat, 'wet'), 0.0, 1.0, 0.7), '#22221f')
    mix_in(mat, times(mat, ranged(mat, upward(mat), 0.35, 0.75, 1.0), ranged(mat, noise(mat, 3.0, 1.0, 1.0), 0.35, 0.55, 0.9)), '#3d5a26')
    mix_in(mat, ranged(mat, noise(mat, 4.0, 1.0, 1.5), 0.62, 0.72, 0.6), '#355024')
    return mat


def falling(name, alpha, dark):
    """Falling water: white, streaked down its length, `alpha` of it opaque."""
    mat = material(name, '#f6f9fa', 0.4, vary='#eef3f5', vary_scale=40)
    streaks = noise(mat, 0.6, 10.0, 4.0)
    mix_in(mat, ranged(mat, streaks, 0.35, 0.65, 1.0), dark)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(streaks, r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = 0.3, 0.7
    r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = 0.25 * alpha, alpha
    l.new(r.outputs['Result'], n['Principled BSDF'].inputs['Alpha'])
    return mat


M['cfBasalt'] = basalt()
M['cfTop'] = material('cfTop', '#3b4a26', 0.95, vary='#33421f', vary_scale=12, bump=0.8, bump_scale=150)
M['cfGround'] = material('cfGround', '#3a4924', 0.95, vary='#44532a', vary_scale=20, bump=0.6, bump_scale=200)
M['cfPath'] = material('cfPath', '#7a6449', 0.9, vary='#6b5740', vary_scale=40, bump=0.6, bump_scale=300)
M['cfStones'] = cavity(material('cfStones', '#6d6a62', 0.85, vary='#5d5a53', vary_scale=200, bump=0.9, bump_scale=600), 0.02, 0.5)
M['cfWater'] = material('cfWater', '#3d5d55', 0.05, vary='#46675d', vary_scale=6, bump=0.1, bump_scale=60, coat=0.7)
M['cfFall'] = falling('cfFall', 1.0, '#c3d0d4')
M['cfVeil'] = falling('cfVeil', 0.4, '#dfe7ea')
M['cfMist'] = material('cfMist', '#f6f8f8', 0.6, emission=('#ffffff', 0.35))
M['cfMist'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.06
M['cfFoam'] = material('cfFoam', '#eef3f3', 0.5, vary='#dce6e7', vary_scale=40)
M['cfBoulder'] = cavity(material('cfBoulder', '#57554f', 0.8, vary='#4a4843', vary_scale=40, bump=0.9, bump_scale=400), 0.02, 0.5)
mix_in(M['cfBoulder'], times(M['cfBoulder'], ranged(M['cfBoulder'], upward(M['cfBoulder']), 0.5, 0.85, 1.0),
                             ranged(M['cfBoulder'], noise(M['cfBoulder'], 1.5, 1.0, 2.0), 0.4, 0.6, 0.85)), '#40602a')
M['cfWood'] = cavity(material('cfWood', '#6b5039', 0.8, vary='#5d4532', vary_scale=60), 0.02, 0.5)
M['cfFernTrunk'] = cavity(material('cfFernTrunk', '#4a3b2c', 0.9, vary='#3f3226', vary_scale=200, bump=0.9, bump_scale=900), 0.02, 0.5)
M['cfFern'] = material('cfFern', '#4c8a32', 0.7, vary='#5a9a3a', vary_scale=40, sss=0.1)
M['cfFernLight'] = material('cfFernLight', '#6fa23e', 0.7, vary='#7cae46', vary_scale=40, sss=0.1)
LEAVES = [material(f'cfLeaf{k}', c, 0.9, vary=v, vary_scale=8, bump=0.6, bump_scale=150)
          for k, (c, v) in enumerate((('#2f5a2a', '#28502a'), ('#3d6a2e', '#335f29'), ('#4a7432', '#3f692d'), ('#5c8236', '#4f7530')))]

# ------------------------------------------------------------------ the cliff of basalt flows, cut like a museum model
H = 34.0                                     # the lip, over the forest floor
XE = 30.0                                    # the slice's ends, cut at x = -XE and XE
DEEP = 15.0                                  # how far back from the lip its back is cut


def foot_y(x):
    """The line the cliff stands on, set back in the middle where the fall drops."""
    return 15.0 - 0.012 * x * x


FLOWS = []                                   # (bottom, top, set back, shade, seed, rubbly): the lava flows and the rubble between them
z = -6.0
while z < H + 4.0:
    t = rng.uniform(7.0, 12.0)
    FLOWS.append((z, z + t, rng.uniform(-0.6, 0.8), rng.uniform(0.0, 0.7), rng.uniform(0.0, 50.0), False))
    z += t
    r = rng.uniform(1.0, 2.0)
    FLOWS.append((z, z + r, rng.uniform(1.2, 2.0), 0.95, rng.uniform(0.0, 50.0), True))
    z += r
BLOCKS = {}                                  # each flow's blocks: (left edge, width, set back, top)
for k, flow in enumerate(FLOWS):
    blocks, x = [], -XE - 4.0
    while x < XE + 4.0:
        w = rng.uniform(4.0, 9.0)
        blocks.append((x, w, rng.uniform(-0.9, 0.9), flow[1] - (rng.uniform(1.0, 4.0) if rng.random() < 0.2 else 0.0)))
        x += w
    BLOCKS[k] = blocks


def flow_of(z):
    return next(k for k, f in enumerate(FLOWS) if f[0] <= z < f[1])


def top_z(x):
    """The cliff's top along the lip: lower where the river has cut its notch."""
    return H - 3.0 * math.exp(-(x / 4.0) ** 2) + 1.2 * (vnoise(x / 6.0, 2.0) - 0.5)


def face_d(x, z):
    """How far the cliff stands out towards us from its foot line at (x, z), in metres: each flow broken into
    blocks, each set back its own way, their fronts lumpy and some broken short at the top; the rubbly beds
    between the flows set back unevenly; the fall's alcove and the notch in the lip."""
    k = flow_of(min(z, FLOWS[-1][1] - 0.01))
    b0, back, seed, rubbly = FLOWS[k][0], FLOWS[k][2], FLOWS[k][4], FLOWS[k][5]
    if rubbly:
        d = -back * (0.6 + 0.8 * vnoise(x / 7.0 + seed, 0.5)) - 0.5 * vnoise(x / 1.1 + seed, z / 1.1)
    else:
        d = -back + 0.9 * vnoise(x / 3.5 + seed, z / 3.5) + 0.35 * vnoise(x / 1.1 + seed, z / 1.1)
        blocks = BLOCKS[k]
        for j, (cx, w, cb, ctop) in enumerate(blocks):
            if cx <= x < cx + w:
                u = (x - cx) / w
                pb, nb = blocks[max(j - 1, 0)][2], blocks[min(j + 1, len(blocks) - 1)][2]
                sb = cb + 0.5 * (pb - cb) * smooth((0.2 - u) / 0.2) + 0.5 * (nb - cb) * smooth((u - 0.8) / 0.2)
                d += -sb + 0.25 * (1.0 - abs(2.0 * u - 1.0)) - 1.2 * smooth((z - ctop) / 0.6)
        d -= 0.4 * smooth((b0 + 0.6 - z) / 0.6)
    d += 2.5 * vnoise(x / 18.0, 0.3)
    d -= 5.0 * math.exp(-(x / 7.0) ** 2) * smooth((z + 4.0) / 10.0)
    d -= 2.5 * math.exp(-(x / 3.5) ** 2) * smooth((z - H + 8.0) / 6.0)
    return d * smooth((XE - abs(x)) / 3.0)


def face_point(x, z):
    """A point of the cliff, its foot line pushed out along its normal."""
    g = -0.024 * x
    k = math.hypot(g, 1.0)
    d = face_d(x, z)
    return x + g / k * d, foot_y(x) - d / k


ZROWS = []
for flow in FLOWS:
    b0, b1 = flow[0], flow[1]
    n = int((b1 - b0) / 0.5)
    for zz in [b0, b0 + 0.15] + [b0 + (b1 - b0) * (j + 1) / (n + 1) for j in range(n)] + [b1 - 0.15]:
        if -5.0 <= zz <= H:
            ZROWS.append(zz)
ZROWS = sorted(set(ZROWS + [H]))
XS = [-XE + 2 * XE * i / 300 for i in range(301)]
NTOP = 10
cliff = bmesh.new()
tone_ = cliff.verts.layers.float.new('tone')
wet_ = cliff.verts.layers.float.new('wet')
cols = []
for x in XS:
    col = []
    wet = math.exp(-(x / 6.0) ** 2)
    for zz in ZROWS:
        ze = min(zz, top_z(x))
        v = cliff.verts.new(PL.p(*face_point(x, ze), ze))
        v[tone_] = FLOWS[flow_of(min(zz, FLOWS[-1][1] - 0.01))][3]
        v[wet_] = wet
        col.append(v)
    lx, ly = face_point(x, top_z(x))
    yb = min(ly + DEEP, math.sqrt(max(0.0, (PL.reach - 0.8) ** 2 - lx * lx)))
    for j in range(1, NTOP + 1):                                                           # the top, back to the cut
        f = j / NTOP
        yy = ly + (yb - ly) * f
        channel = math.exp(-(lx / 4.0) ** 2) * (1.0 - 0.6 * f)
        zt = top_z(x) * (1.0 - smooth(f / 0.3)) + (H + 1.0 * vnoise(lx / 8.0, yy / 8.0) * (1.0 - channel) - 3.0 * channel) * smooth(f / 0.3)
        v = cliff.verts.new(PL.p(lx, yy, zt))
        v[tone_] = 0.5
        col.append(v)
    for zz in reversed(ZROWS[:-1]):                                                        # down the back cut
        v = cliff.verts.new(PL.p(lx, yb, zz))
        v[tone_] = FLOWS[flow_of(min(zz, FLOWS[-1][1] - 0.01))][3]
        col.append(v)
    cols.append(col)
for a, b in zip(cols, cols[1:]):
    for k in range(len(a) - 1):
        cliff.faces.new((a[k], b[k], b[k + 1], a[k + 1]))
for col in (cols[0], cols[-1]):                                                           # the cut ends
    cliff.faces.new(col)
for f in cliff.faces:
    f.normal_update()
    f.material_index = 1 if abs(f.normal.z) > 0.75 and f.calc_center_median().z > G + (H - 6.0) * S else 0
multi('cliff', cliff, [M['cfBasalt'], M['cfTop']], smooth=False)

LIP = face_point(0.0, top_z(0.0))
K = Kit(PL)
K.solid('water', [(LIP[0] - 1.6, LIP[1] + 0.3), (LIP[0] + 1.6, LIP[1] + 0.3), (2.0, LIP[1] + DEEP - 1.0), (-2.0, LIP[1] + DEEP - 1.0)],
        top_z(0.0) - 1.0, top_z(0.0) + 0.5)

# the ferns and moss in clumps on the ledges, hanging below them; the forest on the top
SHRUBS = ([], [], [], [])
for flow in FLOWS:
    b0, seed, rubbly = flow[0], flow[4], flow[5]
    if rubbly and 1.0 < b0 < H - 3.0:
        for j in range(70):
            x = -XE + 2.0 + (2 * XE - 4.0) * (j + rng.random()) / 70
            if abs(x) < 6.0 or vnoise(x / 5.0 + seed, 1.0) < 0.45:
                continue
            px, py = face_point(x, b0 + 0.3)
            r = rng.uniform(0.5, 1.3)
            SHRUBS[rng.randrange(4)].append((PL.p(px, py - 0.3, b0 + 0.3 + 0.4 * r), r * S, 0.7))
            if rng.random() < 0.4:
                qx, qy = face_point(x, b0 - 1.0)
                SHRUBS[rng.randrange(4)].append((PL.p(qx, qy - 0.2, b0 - 1.0), 0.6 * r * S, 0.8))
for gx in range(-16, 17):
    for gy in range(0, 12):
        x = gx * 1.9 + rng.uniform(-0.6, 0.6)
        lx, ly = face_point(x, top_z(x))
        y = ly + 0.5 + gy * 1.5 + rng.uniform(-0.5, 0.5)
        yb = min(ly + DEEP, math.sqrt(max(0.0, (PL.reach - 0.8) ** 2 - lx * lx)))
        if abs(x) < XE - 1.5 and y < yb - 1.2 and abs(x) > 3.2 - 1.5 * smooth((y - ly - 8.0) / 4.0):
            r = rng.uniform(1.6, 2.8)
            SHRUBS[(gx + gy) % 4].append((PL.p(lx + rng.uniform(-0.5, 0.5), y, H + 1.2 + 0.6 * r + 2.5 * vnoise(x / 6.0, y / 6.0)), r * S, 0.8))
for k, shrubs in enumerate(SHRUBS):
    blob_cloud(f'topForest{k}', LEAVES[k], shrubs, subdivisions=2)

# ------------------------------------------------------------------ the forest floor, the pool and the river running out of it
POOL = (0.0, 11.5, 11.0, 8.0)                 # the pool's middle and its half-widths across and back
CTRL = [(0.0, 4.5), (2.5, -3.0), (-1.0, -12.0), (-6.0, -21.0), (-5.0, -31.0), (-9.0, -44.0)]
WATER = -0.4                                 # the river's top


def catmull(pts, step):
    """Points every `step` metres or so along a smooth curve through pts."""
    out = []
    ext = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        n = max(2, int(math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / step))
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * p1[c] + (p2[c] - p0[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t * t
                                    + (3 * p1[c] - p0[c] - 3 * p2[c] + p3[c]) * t ** 3) for c in (0, 1)))
    out.append(pts[-1])
    return out


RPTS = catmull(CTRL, 1.0)
RS = [0.0]
for (ax, ay), (bx, by) in zip(RPTS, RPTS[1:]):
    RS.append(RS[-1] + math.hypot(bx - ax, by - ay))


def hw(s):
    """The river's half-width s metres downstream of the pool."""
    return max(1.8, 3.0 + 0.8 * math.sin(s / 6.0 + 0.6) + 1.2 * (vnoise(s / 5.0, 1.7) - 0.5))


def river_near(x, y):
    """How far (x, y) lies from the river's middle line, and how far downstream that nearest point is."""
    best, s = 1e9, 0.0
    for k, ((ax, ay), (bx, by)) in enumerate(zip(RPTS, RPTS[1:])):
        dx, dy = bx - ax, by - ay
        t = min(1.0, max(0.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        d = math.hypot(x - ax - t * dx, y - ay - t * dy)
        if d < best:
            best, s = d, RS[k] + t * (RS[k + 1] - RS[k])
    return best, s


def along_river(s, t):
    """The point s metres downstream and t metres to the river's left of its middle line, and the way it flows."""
    k = max(0, min(len(RS) - 2, next((i for i in range(len(RS) - 1) if RS[i + 1] >= s), len(RS) - 2)))
    (ax, ay), (bx, by) = RPTS[k], RPTS[k + 1]
    f = (s - RS[k]) / max(1e-6, RS[k + 1] - RS[k])
    dx, dy = (bx - ax) / max(1e-6, RS[k + 1] - RS[k]), (by - ay) / max(1e-6, RS[k + 1] - RS[k])
    return ax + (bx - ax) * f - dy * t, ay + (by - ay) * f + dx * t, math.atan2(dy, dx)


def pool_edge(x, y):
    """How far (x, y) lies outside the pool's edge, roughly, in metres."""
    return (math.hypot((x - POOL[0]) / POOL[2], (y - POOL[1]) / POOL[3]) - 1.0) * POOL[3] - 0.8 * (vnoise(x / 2.0, y / 2.0) - 0.5)


def edge(x, y):
    """How far (x, y) lies from the water's edge, of the river or the pool (in the water, below 0)."""
    d, s = river_near(x, y)
    return min(d - hw(s), pool_edge(x, y))


# the footbridge's ends, and the trail through the forest over it to the viewing place by the pool
BRIDGE_S = 15.0
bx, by, ba = along_river(BRIDGE_S, 0.0)
cx, cy = math.cos(ba + math.pi / 2), math.sin(ba + math.pi / 2)
SPAN = hw(BRIDGE_S) + 2.6
VX, VY, VA = 12.5, 5.0, math.radians(25.0)
TRAIL = [(-33.0, -22.0), (-23.0, -17.0), (-13.0, -13.0), (bx - (SPAN + 2.0) * cx, by - (SPAN + 2.0) * cy), (bx + (SPAN + 2.0) * cx, by + (SPAN + 2.0) * cy),
         (9.0, -4.0), (VX - 0.5, VY - 2.5)]


def to_trail(x, y):
    best = 1e9
    for (ax, ay), (qx, qy) in zip(TRAIL, TRAIL[1:]):
        dx, dy = qx - ax, qy - ay
        t = min(1.0, max(0.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def ground(x, y):
    """The forest floor: the scree rising to the cliff, the pool and the river with its stony banks sunk in it."""
    r = math.hypot(x, y)
    h = 0.8 * vnoise(x / 9.0, y / 9.0) + 0.4 * vnoise(x / 3.0 + 4.0, y / 3.0)
    h += 3.5 * smooth((y - foot_y(x) + 9.0) / 9.0) * (1.0 - smooth((abs(x) - XE + 3.0) / 8.0))
    e = edge(x, y) + 0.5 * (vnoise(x / 2.0, y / 2.0) - 0.5)
    if e < 0.0:
        z = WATER - 1.0 * smooth(-e / 2.0)
    else:
        z = WATER + (h - WATER) * smooth(e / 3.0)
    rim = smooth((r - PL.reach + 2.5) / 2.0)
    return z * (1.0 - rim) + max(min(z, 0.0), WATER + 0.15) * rim


def pick(z, nz, x, y):
    """The stony banks, the trail's earth, else the forest floor."""
    mx, my = x / S + PL.ox, y / S + PL.oy
    if z < 0.3 * S and edge(mx, my) < 1.6:
        return 2
    return 1 if to_trail(mx, my) < 0.9 else 0


ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M['cfGround'], M['cfPath'], M['cfStones']], pick, rings=300, segs=900, side=0)
LEFT = [along_river(s, hw(s) + 1.2)[:2] for s in RS]
RIGHT = [along_river(s, -hw(s) - 1.2)[:2] for s in RS]
K.clipped('water', LEFT + RIGHT[::-1], WATER - 1.6, WATER)
K.clipped('pool', [(POOL[0] + (POOL[2] + 1.5) * math.cos(2 * math.pi * k / 48), POOL[1] + (POOL[3] + 1.5) * math.sin(2 * math.pi * k / 48))
                   for k in range(48)], WATER - 1.6, WATER + 0.02)


# ------------------------------------------------------------------ the fall: its stream, its veil of spray, the mist at its foot
def clear_y(z, half):
    """The farthest-forward the cliff comes, for x within `half` of the middle, at the height z."""
    return min(face_point(x, z)[1] for x in (-half, -0.5 * half, 0.0, 0.5 * half, half))


def ribbon(name, mat, w0, w1, z_end, out):
    """A falling sheet from the lip down to z_end, w0 wide at the top and w1 at the bottom, kept `out` metres off the cliff."""
    ys, y = [], LIP[1] - 0.4
    for i in range(61):
        f = i / 60
        w = w0 + (w1 - w0) * f ** 0.7
        y = min(y, LIP[1] - 0.4 - 3.0 * smooth(f / 0.3), clear_y(LIP_Z - (LIP_Z - z_end) * f, w * smooth(f / 0.12)) - out * smooth(f / 0.12))
        ys.append(y)
    rows = []
    for i in range(61):
        f = i / 60
        zz = LIP_Z - (LIP_Z - z_end) * f
        w = w0 + (w1 - w0) * f ** 0.7
        near = ys[max(0, i - 4):i + 5]
        rows.append([PL.p(t * w + 0.5 * math.sin(7.0 * f + 3.0 * t) * f, sum(near) / len(near) - 0.6 * abs(t) * f, zz)
                     for t in (-1.0, -0.6, -0.2, 0.2, 0.6, 1.0)])
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in row] for row in rows]
    for a, b in zip(vs, vs[1:]):
        for k in range(len(a) - 1):
            bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    finish(name, bm, mat, smooth_all=True)


LIP_Z = top_z(0.0) + 0.4
ribbon('fallStream', M['cfFall'], 0.9, 1.9, WATER + 0.2, 2.2)
ribbon('fallVeil', M['cfVeil'], 1.5, 3.8, 2.0, 1.6)
FOOT = (0.0, clear_y(0.0, 3.0) - 2.5)        # where the fall meets the pool
MIST = []
while len(MIST) < 46:
    a = rng.uniform(0.0, 2 * math.pi)
    d = 6.0 * math.sqrt(rng.random())
    MIST.append((PL.p(FOOT[0] + d * math.cos(a), FOOT[1] + 0.5 * d * math.sin(a), 0.5 + rng.uniform(0.0, 10.0) * (1.0 - 0.8 * d / 6.0)),
                 rng.uniform(1.4, 2.6) * S, 0.8))
blob_cloud('mist', M['cfMist'], MIST, subdivisions=2)
FOAM = []
while len(FOAM) < 45:
    a, rr = rng.uniform(0.0, 2 * math.pi), math.sqrt(rng.random())
    FOAM.append((PL.p(FOOT[0] + 3.0 * math.cos(a) * rr, FOOT[1] + 2.0 * math.sin(a) * rr, WATER + 0.05), rng.uniform(0.6, 1.2) * S, 0.4))

# ------------------------------------------------------------------ the boulders in and round the pool and down the river
ROCKS = []
for k in range(30):
    a = 2 * math.pi * (k + rng.random()) / 30
    rr = 1.0 + rng.uniform(-0.12, 0.1)
    x, y = POOL[0] + POOL[2] * rr * math.cos(a), POOL[1] + POOL[3] * rr * math.sin(a)
    if y < face_point(x, 2.0)[1] - 1.5 and math.hypot(x - FOOT[0], y - FOOT[1]) > 3.5:
        r = rng.uniform(1.2, 2.8)
        ROCKS.append((PL.p(x, y, max(ground(x, y), WATER) - 0.3 * r), r * S, 0.7))
for s in [2.0 + (RS[-1] - 2.0) * (j + rng.random()) / 34 for j in range(34)]:
    t = rng.uniform(-1.3, 1.3) * hw(s)
    x, y, a = along_river(s, t)
    r = rng.uniform(0.6, 1.6)
    if PL.r(x, y) < PL.reach - r - 0.6 and abs(s - BRIDGE_S) > 2.5:
        ROCKS.append((PL.p(x, y, max(ground(x, y), WATER) - 0.35 * r), r * S, 0.65))
        if abs(t) < hw(s) and r > 1.0 and rng.random() < 0.5:
            FOAM.append((PL.p(x - 0.9 * r * math.cos(a), y - 0.9 * r * math.sin(a), WATER + 0.04), 0.9 * r * S, 0.25))
blob_cloud('boulders', M['cfBoulder'], ROCKS, subdivisions=2)
blob_cloud('foam', M['cfFoam'], FOAM, subdivisions=2)

# ------------------------------------------------------------------ the footbridge over the river and the viewing place by the pool
deck_z = WATER + 1.6
px, py = -cy, cx
K.solid('wood', [(bx + SPAN * cx * sd + 0.8 * px * sw, by + SPAN * cy * sd + 0.8 * py * sw) for sd, sw in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
        deck_z - 0.18, deck_z)
for sd in (-1.0, -0.5, 0.0, 0.5, 1.0):
    for sw in (-1.0, 1.0):
        x, y = bx + SPAN * cx * sd + 0.75 * px * sw, by + SPAN * cy * sd + 0.75 * py * sw
        cylinder(f'bridgePost{sd}{sw}', M['cfWood'], 0.07 * S, 1.1 * S, PL.p(x, y, deck_z).to_tuple(), segs=6)
        if abs(sd) == 1.0:
            cylinder(f'bridgePier{sd}{sw}', M['cfWood'], 0.14 * S, (deck_z - WATER + 0.6) * S, PL.p(x, y, WATER - 0.6).to_tuple(), segs=8)
for sw in (-1.0, 1.0):
    for zz in (0.55, 1.05):
        tube(f'bridgeRail{sw}{zz}', M['cfWood'], [PL.p(bx + SPAN * cx * sd + 0.75 * px * sw, by + SPAN * cy * sd + 0.75 * py * sw, deck_z + zz)
                                                   for sd in (-1.0, 1.0)], 0.05 * S)
# the viewing place: a deck of boards on the pool's left, its rail on the pool's side
view = [(VX + u * math.cos(VA) - v * math.sin(VA), VY + u * math.sin(VA) + v * math.cos(VA)) for u, v in ((-2.5, -2.0), (2.5, -2.0), (2.5, 2.0), (-2.5, 2.0))]
VZ = max(ground(x, y) for x, y in view) + 0.3
K.solid('wood', view, VZ - 0.8, VZ)
RAIL = [(VX + u * math.cos(VA) - v * math.sin(VA), VY + u * math.sin(VA) + v * math.cos(VA)) for u, v in ((2.4, -1.9), (-2.4, -1.9), (-2.4, 1.9), (2.4, 1.9))]
for k, (x, y) in enumerate(RAIL):
    cylinder(f'viewPost{k}', M['cfWood'], 0.07 * S, 1.1 * S, PL.p(x, y, VZ).to_tuple(), segs=6)
for zz in (0.55, 1.05):
    tube(f'viewRail{zz}', M['cfWood'], [PL.p(x, y, VZ + zz) for x, y in RAIL], 0.05 * S)
SPOTS = [(bx + SPAN * cx * sd + 0.2 * px, by + SPAN * cy * sd + 0.2 * py, deck_z) for sd in (-0.45, 0.25)]
SPOTS += [(VX + u * math.cos(VA) - v * math.sin(VA), VY + u * math.sin(VA) + v * math.cos(VA), VZ) for u, v in ((-1.6, 0.2), (-0.6, 1.3), (1.0, 0.8))]
SPOTS += [(x, y, ground(x, y)) for x, y in ((-22.5, -16.8), (-13.5, -13.2), (8.6, -3.3))]
K.people(SPOTS, PL.people_scale(1.4), seed=1635)


# ------------------------------------------------------------------ tree ferns along the banks and the trail
def frond(bm, x, y, z, a, length, lift, droop, width, rows=9):
    """A tree fern's frond: a lacy strip arching out and down, cut into pinnae along its edges."""
    ca, sa = math.cos(a), math.sin(a)
    rows_v = []
    for i in range(rows + 1):
        t = i / rows
        r = length * t
        zc = z + lift * math.sin(math.pi * t * 0.7) - droop * t * t
        w = (width * math.sin(math.pi * min(1.0, t * 1.05)) ** 0.6 + 0.03) * (1.0 - 0.45 * (i % 2))
        rows_v.append([bm.verts.new(PL.p(x + ca * r - sa * s * w, y + sa * r + ca * s * w, zc + (0.08 if s == 0 else -0.04))) for s in (-1, 0, 1)])
    for r0, r1 in zip(rows_v, rows_v[1:]):
        for j in range(2):
            bm.faces.new((r0[j], r0[j + 1], r1[j + 1], r1[j]))


def clear_of(x, y, gap):
    """Whether (x, y) is off the water, the trail, the decks and the bridge by `gap` metres."""
    return (edge(x, y) > gap and to_trail(x, y) > gap + 0.6 and math.hypot(x - VX, y - VY) > 3.0 + gap
            and math.hypot(x - bx, y - by) > SPAN + gap)


def in_front(x, y, r):
    """Whether (x, y) lies in the open ground in front of the pool, where only the undergrowth stands."""
    return abs(x - POOL[0]) < POOL[2] + 2.0 + r and -16.0 - r < y < POOL[1]


FRONDS = [bmesh.new(), bmesh.new()]
FERNS = []
tries = 0
while len(FERNS) < 18 and tries < 4000:
    tries += 1
    x, y = rng.uniform(-26.0, 26.0), rng.uniform(-36.0, 14.0)
    near = min(edge(x, y), to_trail(x, y))
    if (1.4 < near < 5.0 and clear_of(x, y, 1.2) and PL.r(x, y) < PL.reach - 5.0
            and y < face_point(x, 2.0)[1] - 3.0 and not in_front(x, y, 0.0) and all(math.hypot(x - fx, y - fy) > 5.5 for fx, fy in FERNS)):
        FERNS.append((x, y))
for k, (x, y) in enumerate(FERNS):
    h = rng.uniform(4.5, 7.5)
    z0 = ground(x, y)
    lean = rng.uniform(0.0, 2 * math.pi)
    top = (x + 0.6 * math.cos(lean), y + 0.6 * math.sin(lean), z0 + h)
    tube(f'fernTrunk{k}', M['cfFernTrunk'], [PL.p(x, y, z0 - 0.3), PL.p(x + 0.2 * math.cos(lean), y + 0.2 * math.sin(lean), z0 + 0.5 * h), PL.p(*top)],
         0.16 * S)
    for j in range(12):
        frond(FRONDS[j % 2], top[0], top[1], top[2], 2 * math.pi * j / 12 + k, rng.uniform(3.0, 4.0), rng.uniform(0.5, 0.9), rng.uniform(1.4, 2.2), 0.6)
finish('fernFronds', FRONDS[0], M['cfFern'], smooth_all=True)
finish('fernFrondsLight', FRONDS[1], M['cfFernLight'], smooth_all=True)

# ------------------------------------------------------------------ the rainforest round it all, lower in front; its undergrowth to the base's edge
CROWNS = ([], [], [], [])
for gx in range(-14, 15):
    for gy in range(-14, 15):
        x, y = gx * 3.4 + rng.uniform(-1.2, 1.2), gy * 3.4 + rng.uniform(-1.2, 1.2)
        r = rng.uniform(2.2, 3.6)
        if PL.r(x, y) > PL.reach - 1.2 * r - 0.4 or (abs(x) < XE + 1.0 and y > face_point(x, 3.0)[1] - r - 0.5):
            continue
        if not clear_of(x, y, 4.0 + r) or in_front(x, y, r) or any(math.hypot(x - fx, y - fy) < r + 1.5 for fx, fy in FERNS):
            continue
        zt = ground(x, y) + rng.uniform(5.5, 9.5) * (0.5 + 0.5 * smooth((y + 30.0) / 18.0)) * (0.6 + 0.4 * smooth((abs(x) - 10.0) / 8.0))
        CROWNS[rng.randrange(4)].append((PL.p(x, y, zt), 0.8 * r * S, 0.72))
        for j in range(5):
            a = 1.26 * j + rng.uniform(0.0, 0.8)
            CROWNS[rng.randrange(4)].append((PL.p(x + 0.7 * r * math.cos(a), y + 0.7 * r * math.sin(a), zt - 0.25 * r + rng.uniform(-0.5, 0.5)),
                                             rng.uniform(0.4, 0.6) * r * S, 0.75))
for gx in range(-20, 21):
    for gy in range(-20, 21):
        x, y = gx * 2.2 + rng.uniform(-0.8, 0.8), gy * 2.2 + rng.uniform(-0.8, 0.8)
        r = rng.uniform(0.8, 1.6)
        if PL.r(x, y) > PL.reach - r - 0.4 or (abs(x) < XE + 1.0 and y > face_point(x, 3.0)[1] - r - 0.3):
            continue
        if not clear_of(x, y, 0.4 + r) or vnoise(x / 6.0, y / 6.0) < 0.35 or (in_front(x, y, r) and r > 1.1):
            continue
        CROWNS[rng.randrange(4)].append((PL.p(x, y, ground(x, y) + 0.45 * r), r * S, 0.65))
for k, crowns in enumerate(CROWNS):
    blob_cloud(f'forest{k}', LEAVES[k], crowns, subdivisions=2)
K.build({'water': M['cfWater'], 'pool': M['cfWater'], 'wood': M['cfWood']})

R_TURN = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('carbet-falls')
