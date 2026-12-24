# Angel Falls, Kerepakupai Merú, in the high-quality look (hq.py, parts.py), laid out in metres but the cliff
# drawn at a quarter of its height: the falls dropping from the notch the river has cut in the lip of
# Auyán-tepui, a long white stream thinning to spray into the mist; the tepui's wall cut like a museum
# model, a slice of it standing across the back with its ends and its back sliced flat, its beds of
# sandstone stepped in ledges, split by vertical joints, streaked black where the water runs, scrub on its
# ledges and on its top; the forested talus at its foot hidden in the mist, the plunge pool, the river
# winding towards us through the rainforest past its rocks; and the viewpoint on its bare
# slab of rock on the right bank, its railing and its visitors.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P angel-falls.py -- angel-falls-1024.png 1024 angel-falls.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.01, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1937)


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
    """Mixes `colour` (a hex colour or a colour socket) into the material's colour by the socket `fac`."""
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


def sandstone():
    """The tepui's sandstone: each bed its own shade of tan or grey (the attribute 'tone'), streaked black
    where the water runs down, darker in its hollows."""
    mat = cavity(material('afRock', '#8f8170', 0.9, vary='#857867', vary_scale=25, bump=0.6, bump_scale=120), 0.012, 0.45)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    at = n.new('ShaderNodeAttribute')
    at.attribute_name = 'tone'
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin('#7a746b')
    els[1].position, els[1].color = 1.0, lin('#a48d6c')
    els.new(0.35).color = lin('#948066')
    els.new(0.65).color = lin('#67625b')
    l.new(at.outputs['Fac'], ramp.inputs['Fac'])
    mix_in(mat, ranged(mat, noise(mat, 5.0), 0.2, 0.8, 0.75), ramp.outputs['Color'])
    mix_in(mat, ranged(mat, noise(mat, 9.0, 14.0, 2.0), 0.56, 0.7, 0.7), '#2e2c29')
    mix_in(mat, ranged(mat, noise(mat, 5.0, 1.0, 3.0), 0.6, 0.72, 0.4), '#5d6248')
    fresh = n.new('ShaderNodeAttribute')
    fresh.attribute_name = 'fresh'
    mix_in(mat, ranged(mat, fresh.outputs['Fac'], 0.1, 0.9, 0.55), '#a69272')
    up = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Normal'], up.inputs['Vector'])
    moss = n.new('ShaderNodeMath')
    moss.operation = 'MULTIPLY'
    l.new(ranged(mat, up.outputs['Z'], 0.45, 0.8, 1.0), moss.inputs[0])
    l.new(ranged(mat, noise(mat, 2.5, 1.0, 4.0), 0.35, 0.55, 0.85), moss.inputs[1])
    mix_in(mat, moss.outputs['Value'], '#3a4728')
    return mat


def falling(name, alpha, dark):
    """Falling water: white, streaked down its length, `alpha` of it opaque."""
    mat = material(name, '#f6f9fa', 0.4, vary='#eef3f5', vary_scale=40)
    streaks = noise(mat, 1.6, 10.0, 4.0)
    mix_in(mat, ranged(mat, streaks, 0.35, 0.65, 1.0), dark)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    r = n.new('ShaderNodeMapRange')
    r.clamp = True
    l.new(streaks, r.inputs['Value'])
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = 0.3, 0.7
    r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = 0.25 * alpha, alpha
    l.new(r.outputs['Result'], n['Principled BSDF'].inputs['Alpha'])
    return mat


M['afRock'] = sandstone()
M['afTop'] = cavity(material('afTop', '#6f7158', 0.95, vary='#555c3e', vary_scale=12, bump=0.8, bump_scale=150), 0.02, 0.5)
M['afGround'] = material('afGround', '#34461f', 0.95, vary='#3f4a2a', vary_scale=20, bump=0.6, bump_scale=200)
M['afMud'] = material('afMud', '#8a7656', 0.9, vary='#6f5f45', vary_scale=40, bump=0.4, bump_scale=200)
M['afWater'] = material('afWater', '#4a3c27', 0.05, vary='#55452c', vary_scale=6, bump=0.08, bump_scale=60, coat=0.7)
M['afFall'] = falling('afFall', 1.0, '#c3d0d4')
M['afVeil'] = falling('afVeil', 0.4, '#dfe7ea')
M['afMist'] = material('afMist', '#f6f8f8', 0.6, emission=('#ffffff', 0.35))
M['afMist'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.08
M['afFoam'] = material('afFoam', '#eef3f3', 0.5, vary='#dce6e7', vary_scale=40)
M['afBoulder'] = cavity(material('afBoulder', '#5b5750', 0.8, vary='#4b4842', vary_scale=40, bump=0.9, bump_scale=300), 0.02, 0.5)
M['afWood'] = material('afWood', '#6b5039', 0.8)
LEAVES = [material(f'afLeaf{k}', c, 0.9, vary=v, vary_scale=8, bump=0.8, bump_scale=150)
          for k, (c, v) in enumerate((('#2f5a2a', '#28502a'), ('#3d6a2e', '#335f29'), ('#4a7432', '#3f692d'), ('#5a7c34', '#4d6f2e')))]

# ------------------------------------------------------------------ the tepui's wall
H = 200.0                                    # the lip, over the forest floor
XE = 96.0                                    # the slice's ends, cut at x = -XE and XE
DEEP = 42.0                                  # how far back from the lip its back is cut


def foot_y(x):
    """The line the wall stands on, set back in the middle where the fall drops."""
    return 50.0 - 0.0025 * x * x


BEDS = []                                    # (bottom, top, how far the bed is set back, its shade, its own seed)
z = -12.0
while z < H + 8.0:
    t = rng.uniform(2.5, 6.0) if rng.random() < 0.4 else rng.uniform(11.0, 34.0)
    BEDS.append((z, z + t, rng.uniform(0.0, 5.0), rng.random(), rng.uniform(0.0, 50.0)))
    z += t
JOINTS = []                                  # (x, bottom, top, depth, width): each bed split its own way, a few splitting many
for bed in BEDS:
    n = rng.randint(1, 4)
    for k in range(n):
        reach_up = rng.choice((0.0, 0.0, 0.0, 14.0, 40.0))
        JOINTS.append((-XE + 2 * XE * (k + rng.uniform(0.1, 0.9)) / n, bed[0], bed[1] + reach_up, rng.uniform(1.5, 5.5), rng.uniform(0.8, 3.0)))
for k in range(5):
    JOINTS.append((rng.uniform(-XE + 10.0, XE - 10.0), rng.uniform(-10.0, 60.0), rng.uniform(120.0, H + 10.0), rng.uniform(4.0, 8.0), rng.uniform(1.8, 3.5)))
BUTTRESSES = [(rng.uniform(-XE + 8.0, XE - 8.0), rng.uniform(3.0, 14.0), rng.uniform(3.0, 11.0), rng.uniform(-10.0, 70.0), rng.uniform(110.0, H + 10.0))
              for k in range(9)]
SCARS = [(-58.0, 120.0, 14.0, 22.0, 4.0), (44.0, 70.0, 19.0, 15.0, 3.5), (70.0, 160.0, 9.0, 18.0, 3.0), (-30.0, 40.0, 11.0, 12.0, 3.0)]


def bed_of(z):
    return next(b for b in BEDS if b[0] <= z < b[1])


def top_z(x):
    """The tepui's top along the lip: lower where the river has cut its notch."""
    return H - 8.0 * math.exp(-(x / 10.0) ** 2)


def scar(x, z):
    """Where a slab has fallen away and left fresher rock: 0 to 1."""
    rag = 0.9 * (vnoise(x / 4.0, z / 4.0) - 0.5) + 0.5 * (vnoise(x / 1.6 + 9.0, z / 1.6) - 0.5)
    return max(smooth((1.0 - ((x - sc[0]) / sc[2]) ** 2 - ((z - sc[1]) / sc[3]) ** 2 + rag) / 0.08) for sc in SCARS)


def face_d(x, z):
    """How far the wall stands out towards us from its foot line at (x, z), in metres: each bed set back
    its own way along its length and broken into its own blocks, the buttresses, the joints, the scars of
    fallen slabs, the fall's alcove, the notch in the lip and the lip's overhang."""
    b = bed_of(z)
    f = (z - b[0]) / (b[1] - b[0])
    d = -b[2] - 3.0 * (vnoise(x / 20.0 + b[4], 3.3) - 0.5) + 1.2 * smooth((f - 0.8) / 0.2) - 0.8 * smooth((0.12 - f) / 0.12)
    d += 2.0 * smooth((vnoise(x / (8.0 + b[4] / 4.0) + b[4], 0.5) - 0.4) / 0.25)
    d += 7.0 * vnoise(x / 34.0, 0.3)
    for bx, hw, out, z0, z1 in BUTTRESSES:
        if abs(x - bx) < hw + 2.0:
            d += out * smooth((hw - abs(x - bx)) / (0.4 * hw + 1.0)) * smooth((z - z0) / 10.0) * smooth((z1 - z) / 10.0)
    for jx, j0, j1, jd, jw in JOINTS:
        if j0 - 1.0 < z < j1 + 1.0 and abs(x - jx) < 3.0 * jw:
            d -= jd * math.exp(-((x - jx) / jw) ** 2) * smooth((z - j0) / 1.0) * smooth((j1 - z) / 1.0)
    rag = 0.9 * (vnoise(x / 4.0, z / 4.0) - 0.5) + 0.5 * (vnoise(x / 1.6 + 9.0, z / 1.6) - 0.5)
    d -= sum(dd * (0.6 + 0.4 * f) * smooth((1.0 - ((x - sx) / wx) ** 2 - ((z - sz) / wz) ** 2 + rag) / 0.08) for sx, sz, wx, wz, dd in SCARS)
    d -= 30.0 * math.exp(-(x / 22.0) ** 2)
    d -= 12.0 * math.exp(-(x / 8.0) ** 2) * smooth((z - H + 30.0) / 22.0)
    d += 3.0 * smooth((z - H + 14.0) / 14.0)
    return d * smooth((XE - abs(x)) / 6.0)


def face_point(x, z):
    """A point of the wall, its foot line pushed out along its normal."""
    g = -0.005 * x
    k = math.hypot(g, 1.0)
    d = face_d(x, z)
    return x + g / k * d, foot_y(x) - d / k


ZROWS = []
for bed in BEDS:
    b0, b1 = bed[0], bed[1]
    n = int((b1 - b0) / 1.6)
    for zz in [b0, b0 + 0.3] + [b0 + (b1 - b0) * (j + 1) / (n + 1) for j in range(n)] + [b1 - 0.3]:
        if -10.0 <= zz <= H:
            ZROWS.append(zz)
ZROWS = sorted(set(ZROWS + [H]))
XS = [-XE + 2 * XE * i / 260 for i in range(261)]
NTOP = 10
cliff = bmesh.new()
tone_ = cliff.verts.layers.float.new('tone')
fresh_ = cliff.verts.layers.float.new('fresh')
cols = []
for x in XS:
    col = []
    for zz in ZROWS:
        ze = min(zz, top_z(x))
        v = cliff.verts.new(PL.p(*face_point(x, ze), ze))
        v[tone_] = bed_of(zz)[3]
        v[fresh_] = scar(x, ze)
        col.append(v)
    lx, ly = face_point(x, top_z(x))
    yb = min(ly + DEEP, math.sqrt(max(0.0, (PL.reach - 1.0) ** 2 - lx * lx)))
    for j in range(1, NTOP + 1):                                                           # the top, back to the cut
        f = j / NTOP
        yy = ly + (yb - ly) * f
        channel = math.exp(-(lx / 10.0) ** 2) * (1.0 - 0.7 * f)
        zt = top_z(x) * (1.0 - smooth(f / 0.3)) + (H + 2.5 * vnoise(lx / 20.0, yy / 20.0) * (1.0 - channel) - 8.0 * channel) * smooth(f / 0.3)
        v = cliff.verts.new(PL.p(lx, yy, zt))
        v[tone_] = 0.5
        col.append(v)
    for zz in reversed(ZROWS[:-1]):                                                        # down the back cut
        v = cliff.verts.new(PL.p(lx, yb, zz))
        v[tone_] = bed_of(zz)[3]
        col.append(v)
    cols.append(col)
for a, b in zip(cols, cols[1:]):
    for k in range(len(a) - 1):
        cliff.faces.new((a[k], b[k], b[k + 1], a[k + 1]))
for col in (cols[0], cols[-1]):                                                           # the cut ends
    cliff.faces.new(col)
for f in cliff.faces:
    f.normal_update()
    f.material_index = 1 if abs(f.normal.z) > 0.75 and f.calc_center_median().z > G + (H - 20.0) * S else 0
multi('tepui', cliff, [M['afRock'], M['afTop']], smooth=False)

LIP = face_point(0.0, top_z(0.0))
K = Kit(PL)
K.solid('water', [(LIP[0] - 4.0, LIP[1] + 0.5), (LIP[0] + 4.0, LIP[1] + 0.5), (4.5, LIP[1] + DEEP - 2.0), (-4.5, LIP[1] + DEEP - 2.0)],
        top_z(0.0) - 2.0, top_z(0.0) + 1.2)

# ------------------------------------------------------------------ the scrub on the ledges and along the lip
SHRUBS = ([], [], [], [])
for upper in BEDS[1:]:
    if 0.0 < upper[0] < H - 4.0:
        for k in range(40):
            x = -XE + 8.0 + (2 * XE - 16.0) * (k + rng.random()) / 40
            px, py = face_point(x, upper[0] - 0.4)
            if face_point(x, upper[0] + 0.4)[1] - py > 1.4 and abs(x) > 26.0 and rng.random() < 0.5:
                for j in range(3):
                    r = rng.uniform(1.0, 2.0)
                    SHRUBS[(k + j) % 4].append((PL.p(px + 2.2 * (j - 1), py - 0.8, upper[0] + 0.4 * r), r * S, 0.6))
for k in range(9):
    x = -XE + 6.0 + (2 * XE - 12.0) * (k + rng.random()) / 9
    lx, ly = face_point(x, top_z(x))
    if abs(x) > 14.0:
        for j in range(7):
            r = rng.uniform(1.4, 2.8)
            y = ly + rng.uniform(8.0, 30.0)
            SHRUBS[(k + j) % 4].append((PL.p(lx + rng.uniform(-3.0, 3.0), y, H + 2.5 * vnoise(lx / 20.0, y / 20.0) + 0.2 * r), r * S, 0.55))
for k, shrubs in enumerate(SHRUBS):
    blob_cloud(f'scrub{k}', LEAVES[k], shrubs, subdivisions=1)

# ------------------------------------------------------------------ the forest floor, the pool and the river winding out of the mist
POOL = (0.0, 40.0, 17.0)
CTRL = [(0.0, 44.0), (-3.0, 28.0), (-11.0, 10.0), (-7.0, -9.0), (10.0, -26.0), (15.0, -45.0), (4.0, -65.0), (-9.0, -82.0), (-15.0, -102.0),
        (-8.0, -124.0), (-5.0, -156.0)]
WATER = -0.6                                 # the river's top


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


RPTS = catmull(CTRL, 2.0)
RS = [0.0]
for (ax, ay), (bx, by) in zip(RPTS, RPTS[1:]):
    RS.append(RS[-1] + math.hypot(bx - ax, by - ay))
CELL = 12.0
GRID = {}
for k, ((ax, ay), (bx, by)) in enumerate(zip(RPTS, RPTS[1:])):
    for gx in range(math.floor((min(ax, bx) - 30.0) / CELL), math.floor((max(ax, bx) + 30.0) / CELL) + 1):
        for gy in range(math.floor((min(ay, by) - 30.0) / CELL), math.floor((max(ay, by) + 30.0) / CELL) + 1):
            GRID.setdefault((gx, gy), []).append(k)


def hw(s):
    """The river's half-width s metres downstream of the pool: widening and narrowing as it goes."""
    return max(5.0, 9.5 + 3.5 * math.sin(s / 19.0 + 0.6) + 5.0 * (vnoise(s / 14.0, 1.7) - 0.5) + 4.0 * smooth((12.0 - s) / 12.0))


def river_near(x, y):
    """How far (x, y) lies from the river's middle line, and how far downstream that nearest point is."""
    best, s = 1e9, 0.0
    for k in GRID.get((math.floor(x / CELL), math.floor(y / CELL)), ()):
        (ax, ay), (bx, by) = RPTS[k], RPTS[k + 1]
        dx, dy = bx - ax, by - ay
        t = min(1.0, max(0.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        d = math.hypot(x - ax - t * dx, y - ay - t * dy)
        if d < best:
            best, s = d, RS[k] + t * (RS[k + 1] - RS[k])
    return best, s


def along_river(s, t):
    """The point s metres downstream and t metres to the river's left of its middle line, and the direction it flows."""
    k = max(0, min(len(RS) - 2, next((i for i in range(len(RS) - 1) if RS[i + 1] >= s), len(RS) - 2)))
    (ax, ay), (bx, by) = RPTS[k], RPTS[k + 1]
    f = (s - RS[k]) / max(1e-6, RS[k + 1] - RS[k])
    dx, dy = (bx - ax) / max(1e-6, RS[k + 1] - RS[k]), (by - ay) / max(1e-6, RS[k + 1] - RS[k])
    return ax + (bx - ax) * f - dy * t, ay + (by - ay) * f + dx * t, math.atan2(dy, dx)


def edge(x, y):
    """How far (x, y) lies from the water's edge, of the river or the pool (in the water, below 0)."""
    d, s = river_near(x, y)
    return min(d - hw(s), math.hypot(x - POOL[0], y - POOL[1]) - POOL[2])


BARS = []                                    # sandbars on the insides of the bends: (x, y, half-length, half-width, heading)
for s, side in ((34.0, 1.0), (88.0, -1.0), (128.0, 1.0), (176.0, -1.0)):
    bx, by, ba = along_river(s, side * 0.5 * hw(s))
    BARS.append((bx, by, 9.0, 0.4 * hw(s), ba))


def bar(x, y):
    best = -1e9
    for bx, by, a, b, rot in BARS:
        u = (x - bx) * math.cos(rot) + (y - by) * math.sin(rot)
        v = -(x - bx) * math.sin(rot) + (y - by) * math.cos(rot)
        best = max(best, 1.0 - math.hypot(u / a, v / b))
    return best


def ground(x, y):
    """The forest floor: the talus rising to the wall, the pool and the river with its soft banks and its
    sandbars sunk in it."""
    r = math.hypot(x, y)
    h = 3.0 * vnoise(x / 25.0, y / 25.0) + 1.5 * vnoise(x / 9.0 + 4.0, y / 9.0)
    h += 34.0 * smooth((y - foot_y(x) + 75.0) / 75.0) * (1.0 - smooth((abs(x) - XE + 10.0) / 30.0)) * (1.0 - smooth((r - PL.reach + 30.0) / 22.0))
    e = edge(x, y) + 1.2 * (vnoise(x / 4.0, y / 4.0) - 0.5)
    if e < 0.0:
        z = WATER - 1.6 * smooth(-e / 3.5)
    else:
        z = WATER + (h - WATER) * smooth(e / 7.0)
    b = bar(x, y)
    if b > -0.2:
        z = max(z, WATER - 0.25 + 0.55 * smooth((b + 0.2) / 0.5))
    rim = smooth((r - PL.reach + 4.0) / 3.0)
    return z * (1.0 - rim) + max(min(z, 0.0), WATER + 0.15) * rim


def pick(z, nz, x, y):
    """The sand and mud of the banks and the bars, else the forest floor."""
    mx, my = x / S + PL.ox, y / S + PL.oy
    return 1 if z < 0.4 * S and (edge(mx, my) < 2.5 or bar(mx, my) > -0.1) else 0


ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M['afGround'], M['afMud']], pick, rings=300, segs=900, side=0)
LEFT = [along_river(s, hw(s) + 2.2)[:2] for s in RS]
RIGHT = [along_river(s, -hw(s) - 2.2)[:2] for s in RS]
K.clipped('water', LEFT + RIGHT[::-1], WATER - 2.6, WATER)
PR = POOL[2] + 3.0
K.clipped('pool', [(POOL[0] + PR * math.cos(2 * math.pi * k / 40), POOL[1] + PR * math.sin(2 * math.pi * k / 40)) for k in range(40)],
          WATER - 2.6, WATER + 0.02)

# ------------------------------------------------------------------ the fall: its stream, its veil of spray, the mist at its foot


def clear_y(z, half):
    """The farthest-forward the wall comes, for x within `half` of the middle, at the height z."""
    return min(face_point(x, z)[1] for x in (-half, -0.5 * half, 0.0, 0.5 * half, half))


def ribbon(name, mat, w0, w1, z_end, out):
    """A falling sheet from the lip down to z_end, w0 wide at the top and w1 at the bottom, kept `out` metres off the wall."""
    rows = []
    for i in range(61):
        f = i / 60
        zz = LIP_Z - (LIP_Z - z_end) * f
        w = w0 + (w1 - w0) * f ** 0.7
        y = min(LIP[1] - 1.0 - 30.0 * smooth(f / 0.3), clear_y(zz, w * smooth(f / 0.12)) - out * smooth(f / 0.12))
        rows.append([PL.p(t * w + 2.5 * math.sin(7.0 * f + 3.0 * t) * f, y - 2.0 * abs(t) * f, zz) for t in (-1.0, -0.6, -0.2, 0.2, 0.6, 1.0)])
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in row] for row in rows]
    for a, b in zip(vs, vs[1:]):
        for k in range(len(a) - 1):
            bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    finish(name, bm, mat, smooth_all=True)


LIP_Z = top_z(0.0) + 1.0
ribbon('fallStream', M['afFall'], 2.5, 7.0, 50.0, 10.0)
ribbon('fallVeil', M['afVeil'], 6.0, 22.0, 25.0, 7.0)
MIST = []
for k in range(150):
    a = rng.uniform(0.0, 2 * math.pi)
    d = 30.0 * math.sqrt(rng.random())
    zz = 6.0 + rng.uniform(0.0, 75.0) * (1.0 - 0.7 * d / 30.0)
    MIST.append((PL.p(POOL[0] + d * math.cos(a), POOL[1] + 8.0 + 0.6 * d * math.sin(a), zz), rng.uniform(9.0, 18.0) * S, 0.75))
blob_cloud('mist', M['afMist'], MIST, subdivisions=2)
K.clipped('foam', [(POOL[0] + 9.0 * math.cos(2 * math.pi * k / 24) * (1.0 + 0.2 * math.sin(5.0 * k)), POOL[1] + 4.0 + 6.0 * math.sin(2 * math.pi * k / 24))
                   for k in range(24)], WATER - 0.3, WATER + 0.25)

# ------------------------------------------------------------------ the viewpoint's outcrop, rising over the canopy
OX, OY, OR, OT = 54.0, -84.0, 17.0, 36.0     # its middle, its radius and its top


def outcrop_r(th, z):
    """The outcrop's radius at the angle th and the height z: lobed, stepped bed by bed, narrowing upwards."""
    step = 0.12 * (hash2(math.floor(z / 5.5), 3) - 0.5)
    lobes = 0.2 * math.sin(3 * th + 1.0 + 0.02 * z) + 0.12 * math.sin(5 * th + 2.0) + 0.06 * math.sin(11 * th + 0.05 * z)
    return OR * (1.0 + lobes + step) * (1.0 - 0.3 * smooth(z / OT))


rings = []
for zz in [-3.0] + [5.5 * j + dz for j in range(1, 7) for dz in (-0.01, 0.0)] + [OT]:
    rings.append([PL.p(OX + outcrop_r(2 * math.pi * k / 48, zz) * math.cos(2 * math.pi * k / 48),
                       OY + outcrop_r(2 * math.pi * k / 48, zz) * math.sin(2 * math.pi * k / 48), zz) for k in range(48)])
loft('outcrop', M['afRock'], rings, smooth=False)
EDGE = []
for k in range(9):
    th = math.radians(55.0 + 9.0 * k)
    rr = 0.88 * outcrop_r(th, OT)
    EDGE.append((OX + rr * math.cos(th), OY + rr * math.sin(th)))
for k, (x, y) in enumerate(EDGE):
    cylinder(f'post{k}', M['afWood'], 0.08 * S, 1.1 * S, PL.p(x, y, OT - 0.2).to_tuple(), segs=6)
for zz in (0.55, 1.0):
    tube(f'rail{zz}', M['afWood'], [PL.p(x, y, OT + zz) for x, y in EDGE], 0.05 * S)
SPOTS = []
for k, (x, y) in enumerate(EDGE[1:-1]):
    SPOTS.append((x + (OX - x) * 0.1, y + (OY - y) * 0.1, OT))
    if k % 2:
        SPOTS.append((x + (OX - x) * 0.4, y + (OY - y) * 0.4, OT))
K.people(SPOTS, PL.people_scale(1.0), seed=1956)

# ------------------------------------------------------------------ the rainforest crowding the banks, its undergrowth
CROWNS = ([], [], [], [])
for gx in range(-22, 23):
    for gy in range(-22, 23):
        x, y = gx * 6.8 + rng.uniform(-2.5, 2.5), gy * 6.8 + rng.uniform(-2.5, 2.5)
        r = rng.uniform(3.8, 6.5)
        if PL.r(x, y) > PL.reach - 1.3 * r - 0.6 or (abs(x) < XE + 2.0 and y > face_point(x, 30.0)[1] - r - 3.0):
            continue
        e = edge(x, y)
        if e < 2.0 + 0.5 * r or math.hypot(x - POOL[0], y - POOL[1] - 6.0) < POOL[2] + 10.0 or math.hypot(x - OX, y - OY) < OR + 0.3 * r:
            continue
        zt = ground(x, y) + rng.uniform(11.0, 20.0) * (0.5 + 0.5 * smooth((e - 4.0) / 22.0)) * (0.6 + 0.4 * smooth((math.hypot(x - OX, y - OY) - OR) / 30.0))
        CROWNS[rng.randrange(4)].append((PL.p(x, y, zt), 0.8 * r * S, 0.72))
        for j in range(5):
            a = 1.26 * j + rng.uniform(0.0, 0.8)
            CROWNS[rng.randrange(4)].append((PL.p(x + 0.7 * r * math.cos(a), y + 0.7 * r * math.sin(a), zt - 0.25 * r + rng.uniform(-1.0, 1.0)),
                                             rng.uniform(0.4, 0.6) * r * S, 0.75))
for gx in range(-33, 34):
    for gy in range(-33, 34):
        x, y = gx * 4.5 + rng.uniform(-1.8, 1.8), gy * 4.5 + rng.uniform(-1.8, 1.8)
        r = rng.uniform(1.6, 3.0)
        if PL.r(x, y) > PL.reach - r - 0.5 or (abs(x) < XE + 2.0 and y > face_point(x, 30.0)[1] - r - 1.0):
            continue
        if edge(x, y) < 0.8 + r or bar(x, y) > -0.3 or math.hypot(x - POOL[0], y - POOL[1] - 6.0) < POOL[2] + 6.0 or math.hypot(x - OX, y - OY) < OR:
            continue
        CROWNS[rng.randrange(4)].append((PL.p(x, y, ground(x, y) + 0.5 * r), r * S, 0.7))
for k in range(1300):                                                                # the undergrowth right to the base's edge
    a = 2 * math.pi * (k + rng.random()) / 1300
    r = rng.uniform(0.8, 2.3)
    rr = PL.reach - 0.3 - r - 4.5 * rng.random() ** 1.5
    x, y = rr * math.cos(a), rr * math.sin(a)
    if edge(x, y) > 0.8 + r and bar(x, y) < -0.3 and not (abs(x) < XE + 2.0 and y > face_point(x, 30.0)[1] - r - 1.0):
        CROWNS[rng.randrange(4)].append((PL.p(x, y, ground(x, y) + rng.uniform(0.2, 0.9) * r), r * S, rng.uniform(0.6, 0.9)))
for k, crowns in enumerate(CROWNS):
    blob_cloud(f'forest{k}', LEAVES[k], crowns, subdivisions=2)

# ------------------------------------------------------------------ the boulders along the river, the rapids and their foam
ROCKS, FOAM = [], []
for k in range(70):
    s = rng.uniform(14.0, RS[-1])
    t = rng.choice((-1.0, 1.0)) * (hw(s) + rng.uniform(-2.5, 1.5))
    x, y, a = along_river(s, t)
    r = rng.uniform(0.8, 2.6)
    if PL.r(x, y) < PL.reach - r - 0.6:
        ROCKS.append((PL.p(x, y, max(ground(x, y), WATER) - 0.3 * r), r * S, 0.65))
for s0 in (68.0, 150.0, 205.0):
    for j in range(4):
        s = s0 + 2.2 * j
        w = hw(s)
        for k in range(int(2 * w / 1.3)):
            t = -w + 1.3 * (k + rng.uniform(0.2, 0.8))
            x, y, a = along_river(s + rng.uniform(-0.8, 0.8), t)
            if PL.r(x, y) < PL.reach - 2.0:
                if rng.random() < 0.18:
                    ROCKS.append((PL.p(x, y, WATER - 0.4), rng.uniform(0.7, 1.4) * S, 0.7))
                else:
                    FOAM.append((PL.p(x, y, WATER + 0.05), rng.uniform(0.7, 1.5) * S, 0.35))
blob_cloud('riverRocks', M['afBoulder'], ROCKS, subdivisions=2)
blob_cloud('rapids', M['afFoam'], FOAM, subdivisions=2)
K.build({'water': M['afWater'], 'pool': M['afWater'], 'foam': M['afFoam']})

R_TURN = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('angel-falls')
