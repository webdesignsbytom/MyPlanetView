# La Soufrière, St Vincent, in the high-quality look (hq.py, parts.py), laid out in metres and kept low: the summit
# crater as a museum model. The crater's steep walls show their beds of grey, brown and buff ash and lava, high at the
# back and lower in front, the rim rounding over on every side into the outer slopes. On the crater floor the dark,
# rubbly lava dome of 2021 has grown against the older, greyer dome of 1979, a little steam rising from it, and a
# remnant of the crater lake lies green beside them. Outside, the slopes go from grey ash with dead snags near the
# rim to scrub and then rainforest with tree ferns lower down, falling away to the edge. A trail climbs through the
# forest to the rim, and a party of hikers with its guide walks along the crest.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P la-soufriere-svg.py -- la-soufriere-svg-1024.png 1024 la-soufriere-svg.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.03, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(2021)
CRATER = (0.0, 6.0)                          # the crater's middle
FLOOR_R, RIM_R = 13.0, 21.0                  # the crater floor's edge and the rim's crest, metres from its middle
FZ = 1.0                                     # the crater floor
DOMES = [(-4.0, 6.5, 7.5, 5.5), (3.5, 7.5, 7.0, 3.8)]   # the 2021 and 1979 domes: middle, radius, height
LAKE = (7.0, -0.5, 3.4)                      # the crater lake's remnant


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


def attribute(mat, name):
    at = mat.node_tree.nodes.new('ShaderNodeAttribute')
    at.attribute_name = name
    return at.outputs['Fac']


BEDS = [('#6e6863', 2.0), ('#8b7d6b', 1.4), ('#a3967e', 1.0), ('#5f5954', 1.8), ('#7c7366', 1.2), ('#958a77', 1.6), ('#68625c', 1.3)]
PERIOD = sum(bed[1] for bed in BEDS)


def land():
    """The ground: grey ash; on the crater's walls (the attribute 'wall') its beds in level bands, gently
    frayed; scrub's green (the attribute 'veg') and the forest's dark floor (the attribute 'forest') on the
    outer slopes; all blending into each other."""
    mat = material('lsLand', '#8e8983', 0.95, vary='#86817b', vary_scale=8, bump=0.35, bump_scale=250)
    mix_in(mat, ranged(mat, noise(mat, 12.0, 1.0, 1.0), 0.5, 0.68, 0.4), '#7f776c')
    n, l = mat.node_tree.nodes, mat.node_tree.links
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], sep.inputs['Vector'])
    z = op(mat, 'MULTIPLY', op(mat, 'SUBTRACT', sep.outputs['Z'], G), 1.0 / S)
    z = op(mat, 'ADD', z, op(mat, 'MULTIPLY', op(mat, 'SUBTRACT', noise(mat, 9.0, 1.0, 0.5), 0.5), 1.6))
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    edge = 0.1 / PERIOD
    stops, p = [], 0.0
    for c, t in BEDS:
        stops += [(p + edge, c), (p + t / PERIOD - edge, c)]
        p += t / PERIOD
    els[0].position, els[0].color = stops[0][0], lin(stops[0][1])
    els[1].position, els[1].color = stops[-1][0], lin(stops[-1][1])
    for pos, c in stops[1:-1]:
        els.new(pos).color = lin(c)
    l.new(op(mat, 'FRACT', op(mat, 'DIVIDE', z, PERIOD), 0.0), ramp.inputs['Fac'])
    mix_in(mat, attribute(mat, 'wall'), ramp.outputs['Color'])
    veg = attribute(mat, 'veg')
    mix_in(mat, veg, '#6f8248')
    mix_in(mat, op(mat, 'MULTIPLY', ranged(mat, noise(mat, 6.0, 1.0, 1.0), 0.5, 0.68, 0.5), veg), '#89915a')
    mix_in(mat, attribute(mat, 'forest'), '#3e4d2b')
    return cavity(mat, 0.04, 0.55)


M['lsLand'] = land()
M['lsTrail'] = material('lsTrail', '#a39581', 0.95, vary='#998b77', vary_scale=12, bump=0.3, bump_scale=400)
M['lsCutSoil'] = material('lsCutSoil', '#6b5c4b', 0.95, vary='#615345', vary_scale=6, bump=0.4, bump_scale=200)
M['lsCutRock'] = material('lsCutRock', '#5a5550', 0.9, vary='#514c48', vary_scale=6, bump=0.5, bump_scale=120)
M['lsDome'] = cavity(material('lsDome', '#3c3633', 0.9, vary='#36312e', vary_scale=20, bump=0.6, bump_scale=200), 0.02, 0.5)
M['lsDomeDark'] = cavity(material('lsDomeDark', '#2e2a28', 0.9, vary='#292523', vary_scale=20, bump=0.6, bump_scale=200), 0.02, 0.5)
M['lsDomeOld'] = cavity(material('lsDomeOld', '#78716a', 0.9, vary='#6f6862', vary_scale=20, bump=0.6, bump_scale=200), 0.02, 0.5)
M['lsMoss'] = material('lsMoss', '#647f45', 0.9, vary='#5b743f', vary_scale=20, bump=0.5, bump_scale=200)
M['lsLake'] = material('lsLake', '#6f998a', 0.12, vary='#76a091', vary_scale=20, bump=0.1, bump_scale=60)
M['lsSteam'] = material('lsSteam', '#f7f9fa', 0.6, emission=('#ffffff', 0.6))
M['lsSteam'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.05
M['lsSnag'] = material('lsSnag', '#8f8a84', 0.9, vary='#86817b', vary_scale=60)
M['lsScrub'] = material('lsScrub', '#6c8545', 0.9, vary='#627b3f', vary_scale=10, bump=0.5, bump_scale=200)
M['lsWood'] = material('lsWood', '#6b4e36', 0.8, vary='#614631', vary_scale=40)
M['lsSign'] = material('lsSign', '#e9e3d3', 0.7)
M['lsFernTrunk'] = cavity(material('lsFernTrunk', '#4a3b2c', 0.9, vary='#3f3226', vary_scale=200, bump=0.9, bump_scale=900), 0.02, 0.5)
M['lsFern'] = material('lsFern', '#4c8a32', 0.7, vary='#5a9a3a', vary_scale=40, sss=0.1)
M['lsFernLight'] = material('lsFernLight', '#6fa23e', 0.7, vary='#7cae46', vary_scale=40, sss=0.1)
LEAVES = []
for k, (c, v) in enumerate((('#2f6b2e', '#2a6229'), ('#3f7d32', '#38732d'), ('#2a5c33', '#25542e'), ('#4f8a3a', '#468033'), ('#356f3d', '#2f6637'))):
    LEAVES.append(material(f'lsLeaf{k}', c, 0.8, vary=v, vary_scale=20, bump=0.5, bump_scale=120, sss=0.05))


# ------------------------------------------------------------------ the ground: the crater, its domes and lake, the outer slopes, the trail
TRAIL = [(14.0, -47.0), (12.0, -38.0), (6.0, -31.0), (8.0, -24.0), (3.0, -18.0), (0.0, -14.8)]
TRAIL += [(CRATER[0] + (RIM_R - 0.2) * math.cos(math.radians(a)), CRATER[1] + (RIM_R - 0.2) * math.sin(math.radians(a))) for a in (-100, -115, -130, -145)]


def to_line(pts, x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def rim(t):
    """The rim's crest over the outer foot at the angle t round the crater: high behind, lower in front."""
    return 4.0 + 7.5 * smooth((math.sin(t) + 0.4) / 1.2) + 1.2 * (vnoise(3.0 * math.cos(t) + 5.0, 3.0 * math.sin(t) + 2.0) - 0.5)


def to_edge(t):
    """How far it is from the crater's middle to the base's edge, along the angle t."""
    dx, dy = math.cos(t), math.sin(t)
    b = CRATER[0] * dx + CRATER[1] * dy
    return -b + math.sqrt(b * b - CRATER[0] ** 2 - CRATER[1] ** 2 + PL.reach ** 2)


def domes(x, y):
    return sum(h * smooth(1.0 - (math.hypot(x - dx, y - dy) / r) ** 2) for dx, dy, r, h in DOMES)


def ground(x, y):
    dx, dy = x - CRATER[0], y - CRATER[1]
    r, t = math.hypot(dx, dy), math.atan2(dy, dx)
    h = rim(t)
    if r < FLOOR_R:
        z = FZ + 0.3 * (vnoise(x / 4.0, y / 4.0) - 0.5) + domes(x, y) - 0.9 * smooth(1.0 - math.hypot(x - LAKE[0], y - LAKE[1]) / (LAKE[2] + 1.0))
    elif r < RIM_R:
        u = (r - FLOOR_R) / (RIM_R - FLOOR_R)
        z = FZ + domes(x, y) + (h - FZ) * (smooth(u) + 0.035 * math.sin(6 * math.pi * u) * 4.0 * u * (1.0 - u))
    else:
        reach = max(10.0, to_edge(t) - RIM_R - 1.0)
        gully = 0.8 * (1.0 - abs(math.sin(7.0 * t + 1.5 * vnoise(r / 8.0, t * 3.0)))) * smooth((r - RIM_R - 2.0) / 4.0)
        z = 0.4 + 0.5 * (vnoise(x / 10.0, y / 10.0) - 0.5) + (h - 0.4) * (1.0 - smooth((r - RIM_R) / reach)) - gully * smooth(1.0 - (r - RIM_R) / reach)
    return z - 0.15 * smooth(1.0 - to_line(TRAIL, x, y) / 1.2)


def zones(x, y):
    """The crater's walls; the scrub; the forest (each 0 to 1)."""
    dx, dy = x - CRATER[0], y - CRATER[1]
    r = math.hypot(dx, dy)
    wall = smooth((r - FLOOR_R - 0.3) / 1.5) * (1.0 - smooth((r - RIM_R + 1.2) / 1.0))
    out = r - RIM_R + 3.0 * (vnoise(x / 7.0, y / 7.0) - 0.5)
    return wall, smooth((out - 4.0) / 4.0), smooth((out - 11.0) / 4.0)


def pick(z, nz, x, y):
    """The trail, else the land (its ash, beds, scrub and forest floor painted by its attributes)."""
    return 1 if to_line(TRAIL, x / S + PL.ox, y / S + PL.oy) < 1.0 else 0


def side(z, x, y):
    """The cut at the base's edge: soil over rock."""
    top = ground(x / S + PL.ox, y / S + PL.oy) * S
    return 2 if z > top - 1.2 * S else 3


land_ob = ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S, [M['lsLand'], M['lsTrail'], M['lsCutSoil'], M['lsCutRock']], pick,
                      rings=300, segs=900, side=side, side_rows=6)
ZONES = [zones(v.co.x / S + PL.ox, v.co.y / S + PL.oy) for v in land_ob.data.vertices]
for k, attr in enumerate(('wall', 'veg', 'forest')):
    land_ob.data.attributes.new(attr, 'FLOAT', 'POINT').data.foreach_set('value', [zs[k] for zs in ZONES])
K = Kit(PL)

# ------------------------------------------------------------------ the domes' rubble, the lake, the steam
RUBBLE = ([], [], [], [])
for k, dome in enumerate(DOMES):
    dx, dy, dr = dome[:3]
    placed = 0
    while placed < (260 if k == 0 else 170):
        a, rr = rng.uniform(0.0, 2 * math.pi), dr * math.sqrt(rng.random())
        x, y = dx + rr * math.cos(a), dy + rr * math.sin(a)
        if math.hypot(x - LAKE[0], y - LAKE[1]) < LAKE[2] + 1.0 or (k == 1 and math.hypot(x - DOMES[0][0], y - DOMES[0][1]) < DOMES[0][2] * 0.8):
            continue
        b = rng.uniform(0.5, 1.4) * (1.0 - 0.4 * rr / dr)
        group = rng.randrange(2) if k == 0 else (2 if rng.random() < 0.75 else 3)
        RUBBLE[group].append((PL.p(x, y, ground(x, y) + 0.1 * b), b * S, 0.7))
        placed += 1
for name, mat, blobs in zip(('dome', 'domeDark', 'domeOld', 'domeMoss'), ('lsDome', 'lsDomeDark', 'lsDomeOld', 'lsMoss'), RUBBLE):
    blob_cloud(name, M[mat], blobs, subdivisions=2)
lathe('lake', M['lsLake'], [(0.0, 0.0), ((LAKE[2] + 0.6) * S, 0.0), ((LAKE[2] + 0.6) * S, 0.05 * S), (0.0, 0.05 * S)],
      PL.p(LAKE[0], LAKE[1], FZ - 0.35), segs=48)
STEAM = []
for k in range(16):
    h = 0.5 + 0.6 * k
    x, y = DOMES[0][0] + 0.2 * h + rng.uniform(-1.0, 1.0), DOMES[0][1] + 0.4 * h + rng.uniform(-1.0, 1.0)
    STEAM.append((PL.p(x, y, FZ + DOMES[0][3] + h), (1.0 + 0.12 * k) * S, 0.8))
for wx, wy in ((-12.0, 14.0), (10.0, 17.0)):
    for k in range(6):
        STEAM.append((PL.p(wx + 0.2 * k, wy + 0.4 * k, ground(wx, wy) + 0.5 + 0.7 * k), (0.7 + 0.15 * k) * S, 0.8))
blob_cloud('steam', M['lsSteam'], STEAM, subdivisions=2)

# ------------------------------------------------------------------ the outer slopes: dead snags in the ash, scrub, rainforest, tree ferns
SNAGS = 0
tries = 0
while SNAGS < 16 and tries < 3000:
    tries += 1
    a = rng.uniform(0.0, 2 * math.pi)
    r = RIM_R + rng.uniform(2.0, 6.0)
    x, y = CRATER[0] + r * math.cos(a), CRATER[1] + r * math.sin(a)
    if PL.r(x, y) < PL.reach - 3.0 and to_line(TRAIL, x, y) > 1.5:
        z = ground(x, y)
        h = rng.uniform(1.6, 3.0)
        lean = rng.uniform(0.0, 2 * math.pi)
        tube(f'snag{SNAGS}', M['lsSnag'], [PL.p(x, y, z - 0.2), PL.p(x + 0.15 * math.cos(lean), y + 0.15 * math.sin(lean), z + h)], 0.09 * S)
        tube(f'snagArm{SNAGS}', M['lsSnag'], [PL.p(x + 0.1 * math.cos(lean), y + 0.1 * math.sin(lean), z + 0.65 * h),
                                              PL.p(x + 0.7 * math.cos(lean + 1.2), y + 0.7 * math.sin(lean + 1.2), z + 0.85 * h)], 0.05 * S)
        SNAGS += 1
CROWNS = ([], [], [], [], [])
for gx in range(-17, 18):
    for gy in range(-17, 18):
        x, y = gx * 3.0 + rng.uniform(-1.0, 1.0), gy * 3.0 + rng.uniform(-1.0, 1.0)
        r = rng.uniform(2.0, 3.2)
        if PL.r(x, y) > PL.reach - 1.1 * r - 0.4 or zones(x, y)[2] < 0.5 or to_line(TRAIL, x, y) < 1.6 + r:
            continue
        zt = ground(x, y) + rng.uniform(6.5, 10.0)
        CROWNS[rng.randrange(5)].append((PL.p(x, y, zt), 0.8 * r * S, 0.75))
        for j in range(4):
            a = 1.57 * j + rng.uniform(0.0, 0.9)
            CROWNS[rng.randrange(5)].append((PL.p(x + 0.65 * r * math.cos(a), y + 0.65 * r * math.sin(a), zt - 0.3 * r + rng.uniform(-0.4, 0.4)),
                                             rng.uniform(0.45, 0.62) * r * S, 0.78))
for k, crowns in enumerate(CROWNS):
    blob_cloud(f'forest{k}', LEAVES[k], crowns, subdivisions=2)
SCRUB = []
tries = 0
while len(SCRUB) < 200 and tries < 8000:
    tries += 1
    x, y = rng.uniform(-PL.reach, PL.reach), rng.uniform(-PL.reach, PL.reach)
    w, veg, f = zones(x, y)
    r = rng.uniform(0.5, 1.2)
    if w < 0.1 and veg > 0.35 and f < 0.5 and PL.r(x, y) < PL.reach - r - 0.5 and to_line(TRAIL, x, y) > 1.1 + r:
        SCRUB.append((PL.p(x, y, ground(x, y) + 0.4 * r), r * S, 0.7))
blob_cloud('scrub', M['lsScrub'], SCRUB, subdivisions=2)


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


FRONDS = [bmesh.new(), bmesh.new()]
FERNS = []
tries = 0
while len(FERNS) < 16 and tries < 5000:
    tries += 1
    x, y = rng.uniform(-PL.reach, PL.reach), rng.uniform(-PL.reach, PL.reach)
    f = zones(x, y)[2]
    if 0.1 < f < 0.5 and PL.r(x, y) < PL.reach - 4.5 and to_line(TRAIL, x, y) > 1.8 and all(math.hypot(x - fx, y - fy) > 3.5 for fx, fy in FERNS):
        FERNS.append((x, y))
for k, (x, y) in enumerate(FERNS):
    h = rng.uniform(4.0, 6.0)
    z0 = ground(x, y)
    lean = rng.uniform(0.0, 2 * math.pi)
    top = (x + 0.5 * math.cos(lean), y + 0.5 * math.sin(lean), z0 + h)
    tube(f'fernTrunk{k}', M['lsFernTrunk'], [PL.p(x, y, z0 - 0.3), PL.p(x + 0.2 * math.cos(lean), y + 0.2 * math.sin(lean), z0 + 0.5 * h), PL.p(*top)],
         0.16 * S)
    for j in range(12):
        frond(FRONDS[j % 2], top[0], top[1], top[2], 2 * math.pi * j / 12 + k, rng.uniform(2.6, 3.4), rng.uniform(0.5, 0.9), rng.uniform(1.3, 2.0), 0.55)
finish('fernFronds', FRONDS[0], M['lsFern'], smooth_all=True)
finish('fernFrondsLight', FRONDS[1], M['lsFernLight'], smooth_all=True)

# ------------------------------------------------------------------ the summit sign on the rim; the hikers and their guide
SX, SY = 2.2, -14.2
zs = ground(SX, SY)
K.box('wood', SX - 0.9, SY - 0.06, SX - 0.78, SY + 0.06, zs - 0.2, zs + 1.6)
K.box('wood', SX + 0.78, SY - 0.06, SX + 0.9, SY + 0.06, zs - 0.2, zs + 1.6)
K.box('sign', SX - 1.0, SY - 0.1, SX + 1.0, SY - 0.02, zs + 0.9, zs + 1.5)
SPOTS = [TRAIL[6], TRAIL[7], (TRAIL[7][0] - 1.2, TRAIL[7][1] + 0.6), TRAIL[8], (-1.0, -14.9), (1.2, -15.6), (8.0, -24.2), (6.4, -30.0),
         (11.6, -36.5)]
K.people([(x, y, ground(x, y)) for x, y in SPOTS], PL.people_scale(1.3), seed=2021)

K.build({'wood': M['lsWood'], 'sign': M['lsSign']})

R_TURN = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('la-soufriere-svg')
