# Morne Trois Pitons National Park in the high-quality look (hq.py, parts.py), laid out in metres and kept low: the
# Boiling Lake and the Valley of Desolation, Dominica, as a museum model. At the back the lake fills its crater, grey-
# blue and milky, frothing white where it boils in the middle, a column of steam rising from it and drifting away; the
# crater's walls stand high behind it and fall to a low saddle in front, so the lake shows. Below it the Valley of
# Desolation: bare volcanic ground in patches of ochre, cream, grey, sulphur yellow and rusty brown, fumaroles
# steaming from their yellow-crusted vents, little grey pools and milky hot streams running down through it. Lush
# rainforest closes round the edges, with tree ferns along its margins, and a party of hikers follows its guide
# along the trail across the valley and up to the crater's rim.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P morne-trois-pitons.py -- morne-trois-pitons-1024.png 1024 morne-trois-pitons.blend [samples]
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
BEFORE = set(bpy.data.objects)
PL = Plan(0.03, origin=(0.0, 0.0))
S = PL.S
rng = random.Random(1529)
CRATER = (-3.0, 12.0)                        # the lake's middle
LAKE_R, RIM_R = 10.5, 15.0                   # the lake's edge and the crater's rim, metres from its middle
LZ = 1.6                                     # the lake's surface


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


def valley_mat():
    """The Valley of Desolation's bare ground: ochre, in soft patches of cream, grey, sulphur yellow and rusty
    brown."""
    mat = material('mtValley', '#b99a68', 0.95, vary='#ae9060', vary_scale=8, bump=0.35, bump_scale=250)
    for colour, size, lo, amount in (('#ddd0b0', 20.0, 0.5, 0.6), ('#8f8a84', 26.0, 0.52, 0.65), ('#8a5c3e', 30.0, 0.57, 0.55),
                                     ('#d0bb5c', 15.0, 0.6, 0.45)):
        mix_in(mat, ranged(mat, noise(mat, size, 1.0, 0.5), lo, lo + 0.16, amount), colour)
    return cavity(mat, 0.03, 0.6)


def lake():
    """The Boiling Lake: grey-blue and milky, frothing paler towards its boiling middle."""
    mat = material('mtLake', '#6a8b98', 0.14, vary='#7192a0', vary_scale=20, bump=0.15, bump_scale=60)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    dist = n.new('ShaderNodeVectorMath')
    dist.operation = 'DISTANCE'
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], dist.inputs[0])
    dist.inputs[1].default_value = PL.p(*CRATER, LZ)
    mix_in(mat, ranged(mat, dist.outputs['Value'], 5.0 * S, 1.0 * S, 0.7), '#c9d6d8')
    return mat


M['mtValley'] = valley_mat()
M['mtMoss'] = cavity(material('mtMoss', '#6e8c45', 0.9, vary='#64823e', vary_scale=8, bump=0.4, bump_scale=200), 0.03, 0.6)
M['mtWall'] = cavity(material('mtWall', '#7f756a', 0.9, vary='#756b61', vary_scale=6, bump=0.5, bump_scale=150), 0.03, 0.55)
mix_in(M['mtWall'], ranged(M['mtWall'], noise(M['mtWall'], 8.0, 2.0, 1.0), 0.55, 0.68, 0.45), '#9c8566')
M['mtForestFloor'] = material('mtForestFloor', '#4a5a30', 0.95, vary='#43522b', vary_scale=8, bump=0.4, bump_scale=200)
M['mtTrail'] = material('mtTrail', '#8e7658', 0.95, vary='#846d51', vary_scale=12, bump=0.3, bump_scale=400)
M['mtBed'] = material('mtBed', '#7a6a58', 0.9, vary='#716252', vary_scale=12, bump=0.3, bump_scale=300)
M['mtSulphur'] = material('mtSulphur', '#d8c357', 0.85, vary='#cfb94f', vary_scale=20, bump=0.4, bump_scale=300)
M['mtCutSoil'] = material('mtCutSoil', '#6d5a45', 0.95, vary='#63513e', vary_scale=6, bump=0.4, bump_scale=200)
M['mtCutRock'] = material('mtCutRock', '#5a5550', 0.9, vary='#514c48', vary_scale=6, bump=0.5, bump_scale=120)
M['mtLake'] = lake()
M['mtStream'] = material('mtStream', '#9db3b4', 0.1, vary='#95acad', vary_scale=30, bump=0.1, bump_scale=80)
M['mtFroth'] = material('mtFroth', '#e9eeee', 0.6, vary='#dfe6e6', vary_scale=40)
M['mtVent'] = material('mtVent', '#3b3632', 0.9)
M['mtSteam'] = material('mtSteam', '#f7f9fa', 0.6, emission=('#ffffff', 0.7))
M['mtSteam'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.035
M['mtPuff'] = material('mtPuff', '#f4f6f7', 0.6, emission=('#ffffff', 0.35))
M['mtPuff'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.08
M['mtStone'] = cavity(material('mtStone', '#6b645d', 0.9, vary='#625b55', vary_scale=20, bump=0.5, bump_scale=200), 0.02, 0.5)
M['mtShrub'] = material('mtShrub', '#557d36', 0.9, vary='#4c7230', vary_scale=10, bump=0.5, bump_scale=200)
M['mtFernTrunk'] = cavity(material('mtFernTrunk', '#4a3b2c', 0.9, vary='#3f3226', vary_scale=200, bump=0.9, bump_scale=900), 0.02, 0.5)
M['mtFern'] = material('mtFern', '#4c8a32', 0.7, vary='#5a9a3a', vary_scale=40, sss=0.1)
M['mtFernLight'] = material('mtFernLight', '#6fa23e', 0.7, vary='#7cae46', vary_scale=40, sss=0.1)
LEAVES = []
for k, (c, v) in enumerate((('#2f6b2e', '#2a6229'), ('#3f7d32', '#38732d'), ('#2a5c33', '#25542e'), ('#4f8a3a', '#468033'), ('#356f3d', '#2f6637'))):
    LEAVES.append(material(f'mtLeaf{k}', c, 0.8, vary=v, vary_scale=20, bump=0.5, bump_scale=120, sss=0.05))


# ------------------------------------------------------------------ the ground: the crater and its lake, the valley, its streams, the trail
TRAIL = [(30.0, -37.0), (24.0, -30.0), (17.0, -24.0), (11.0, -19.0), (7.0, -12.0), (6.5, -5.0), (7.0, 0.0)]
STREAMS = [[(-5.0, -6.0), (-7.0, -11.0), (-4.0, -16.0), (-9.0, -22.0), (-7.0, -29.0), (-13.0, -35.0), (-15.0, -42.0), (-17.0, -50.0)],
           [(18.0, -9.0), (14.0, -14.0), (9.0, -17.0), (3.0, -20.0), (-3.0, -21.0), (-7.5, -21.5)]]
VENTS = [(15.0, -5.0), (20.0, -15.0), (-14.0, -9.0), (-21.0, -18.0), (12.0, -31.0), (-1.0, -33.0), (3.0, -10.0)]
POOLS = [(-15.0, -15.5, 2.2), (17.0, -27.0, 1.8), (-22.0, -29.0, 2.0)]


def to_line(pts, x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def curve(pts, per=6):
    """A Catmull-Rom curve through the points, `per` steps between each pair."""
    ext = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for j in range(per):
            t = j / per
            out.append(tuple(0.5 * (2 * p1[c] + (p2[c] - p0[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t * t
                                    + (3 * p1[c] - p0[c] - 3 * p2[c] + p3[c]) * t ** 3) for c in (0, 1)))
    return out + [pts[-1]]


CURVES = [curve(line) for line in STREAMS]
CELL = 6.0                                   # the streams' pieces filed by the cells of a grid they pass near, to find them fast
BUCKETS = {}
for line in CURVES:
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        for i in range(math.floor((min(ax, bx) - 5.0) / CELL), math.floor((max(ax, bx) + 5.0) / CELL) + 1):
            for j in range(math.floor((min(ay, by) - 5.0) / CELL), math.floor((max(ay, by) + 5.0) / CELL) + 1):
                BUCKETS.setdefault((i, j), []).append((ax, ay, bx, by))


def stream_d(x, y):
    """How far (x, y) is from the nearest stream's middle, up to 5 metres (9 beyond)."""
    best = 9.0
    for ax, ay, bx, by in BUCKETS.get((math.floor(x / CELL), math.floor(y / CELL)), ()):
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-9)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def rim(t):
    """The crater's rim over the valley at the angle t round it: high behind, low in front."""
    return 1.8 + 6.8 * smooth((math.sin(t) + 0.3) / 1.0) + 1.4 * (vnoise(3.0 * math.cos(t) + 5.0, 3.0 * math.sin(t) + 2.0) - 0.5)


def valley(x, y):
    """The valley floor, falling gently to the front, hummocky where it is bare."""
    return 1.4 + 0.03 * y + 0.6 * (vnoise(x / 11.0, y / 11.0) - 0.5) + 0.6 * (vnoise(x / 4.5 + 3.0, y / 4.5) - 0.5) * smooth((-2.0 - y) / 8.0)


def ground(x, y):
    dx, dy = x - CRATER[0], y - CRATER[1]
    r, t = math.hypot(dx, dy), math.atan2(dy, dx)
    zv = valley(x, y)
    h = rim(t)
    if r < LAKE_R:
        return LZ - 0.2 - 1.8 * smooth(1.0 - r / LAKE_R)
    if r < RIM_R:
        return LZ - 0.2 + (zv + h - LZ + 0.2) * smooth((r - LAKE_R) / (RIM_R - LAKE_R))
    z = zv + h * (1.0 - smooth((r - RIM_R) / (12.0 + 7.0 * smooth(math.sin(t) + 0.3))))
    for vx, vy in VENTS:
        z += 0.8 * smooth(1.0 - math.hypot(x - vx, y - vy) / 2.6) - 0.5 * smooth(1.0 - math.hypot(x - vx, y - vy) / 0.7)
    for px, py, pr in POOLS:
        z -= 0.7 * smooth(1.0 - math.hypot(x - px, y - py) / (pr + 0.6))
    z -= 0.32 * smooth(1.0 - stream_d(x, y) / 2.4)
    return z - 0.12 * smooth(1.0 - to_line(TRAIL, x, y) / 1.2)


def forest(x, y):
    """How much of the rainforest stands here (0 to 1): round the edges and all over the back, but not in the
    crater, on its front slope or in the valley's mouth at the front."""
    rd = PL.reach - math.hypot(x, y)
    f = max(smooth((11.0 + 7.0 * (vnoise(x / 9.0, y / 9.0) - 0.5) - rd) / 3.0), smooth((y - 4.0) / 6.0))
    dx, dy = x - CRATER[0], y - CRATER[1]
    r = math.hypot(dx, dy)
    inside = 1.0 - smooth((r - RIM_R - 1.0) / 2.0)
    front = smooth((-dy / max(r, 0.1) - 0.15) / 0.4) * (1.0 - smooth((r - RIM_R - 14.0) / 4.0))
    mouth = smooth((-12.0 - y) / 6.0) * smooth((22.0 - abs(x + 4.0)) / 6.0)
    return f * (1.0 - inside) * (1.0 - front) * (1.0 - mouth)


def pick(z, nz, x, y):
    """The trail, the streams' stained beds, the vents' sulphur, the crater's walls, the forest floor, the
    mossy slopes, else the valley's bare ground."""
    mx, my = x / S + PL.ox, y / S + PL.oy
    if to_line(TRAIL, mx, my) < 1.1:
        return 4
    if stream_d(mx, my) < 1.15:
        return 5
    if any(math.hypot(mx - vx, my - vy) < 1.9 + 0.6 * vnoise(mx, my) for vx, vy in VENTS):
        return 6
    r = math.hypot(mx - CRATER[0], my - CRATER[1])
    if r < RIM_R + 0.8:
        return 2 if nz < 0.8 or vnoise(mx / 3.0, my / 3.0) < 0.6 else 1
    if forest(mx, my) > 0.45:
        return 3
    if my > -4.0 or forest(mx, my) > 0.2:
        return 1
    return 0


def side(z, x, y):
    """The cut at the base's edge: soil over rock."""
    top = ground(x / S + PL.ox, y / S + PL.oy) * S
    return 7 if z > top - 1.2 * S else 8


ground_tile(lambda x, y: ground(x / S + PL.ox, y / S + PL.oy) * S,
            [M['mtValley'], M['mtMoss'], M['mtWall'], M['mtForestFloor'], M['mtTrail'], M['mtBed'], M['mtSulphur'], M['mtCutSoil'],
             M['mtCutRock']], pick, rings=300, segs=900, side=side, side_rows=6)
K = Kit(PL)

# ------------------------------------------------------------------ the lake, its froth and steam; the pools; the hot streams
K.clipped('lake', [(CRATER[0] + (LAKE_R + 1.0) * math.cos(2 * math.pi * k / 72), CRATER[1] + (LAKE_R + 1.0) * math.sin(2 * math.pi * k / 72))
                   for k in range(72)], LZ - 2.4, LZ)
FROTH = []
while len(FROTH) < 36:
    a, rr = rng.uniform(0.0, 2 * math.pi), 3.2 * math.sqrt(rng.random())
    FROTH.append((PL.p(CRATER[0] + rr * math.cos(a), CRATER[1] + rr * math.sin(a), LZ), rng.uniform(0.4, 0.9) * S, 0.3))
blob_cloud('froth', M['mtFroth'], FROTH, subdivisions=2)
STEAM = []
for k in range(30):
    h = 0.6 + 0.42 * k
    a = rng.uniform(0.0, 2 * math.pi)
    spread = 0.8 + 0.1 * k
    STEAM.append((PL.p(CRATER[0] + 0.15 * h + spread * math.cos(a), CRATER[1] + 0.7 * h + spread * math.sin(a), LZ + h), (1.5 + 0.11 * k) * S, 0.8))
blob_cloud('steam', M['mtSteam'], STEAM, subdivisions=2)
PUFFS = []
for vx, vy in VENTS:
    K.blob('vent', vx, vy, ground(vx, vy) - 0.05, 0.6, 0.4)
    for k in range(5):
        PUFFS.append((PL.p(vx + 0.2 * k + rng.uniform(-0.4, 0.4), vy + 0.4 * k + rng.uniform(-0.4, 0.4), ground(vx, vy) + 0.6 + 0.7 * k),
                      rng.uniform(0.55, 0.8) * (1.0 + 0.25 * k) * S, 0.85))
for px, py, pr in POOLS:
    lathe(f'pool{px:.0f}', M['mtStream'], [(0.0, 0.0), ((pr + 0.4) * S, 0.0), ((pr + 0.4) * S, 0.05 * S), (0.0, 0.05 * S)],
          PL.p(px, py, ground(px, py) + 0.35), segs=32)
    for k in range(4):
        PUFFS.append((PL.p(px + 0.2 * k, py + 0.4 * k, ground(px, py) + 1.0 + 0.8 * k), (0.8 + 0.25 * k) * S, 0.85))


def ribbon(name, mat, pts, width):
    """A strip of water along a line of (x, y, z) points."""
    bm = bmesh.new()
    rows = []
    for k, (x, y, z) in enumerate(pts):
        ax, ay = pts[max(0, k - 1)][:2]
        bx, by = pts[min(len(pts) - 1, k + 1)][:2]
        length = math.hypot(bx - ax, by - ay)
        nx_, ny_ = -(by - ay) / length, (bx - ax) / length
        rows.append([bm.verts.new(PL.p(x + s_ * nx_ * width / 2, y + s_ * ny_ * width / 2, z)) for s_ in (-1.0, 1.0)])
    for r0, r1 in zip(rows, rows[1:]):
        bm.faces.new((r0[0], r0[1], r1[1], r1[0]))
    return finish(name, bm, mat, smooth_all=True)


for k, line in enumerate(CURVES):
    PTS = [(x, y, ground(x, y) + 0.2) for x, y in line if PL.r(x, y) < PL.reach - 1.6]
    ribbon(f'stream{k}', M['mtStream'], PTS, 1.7)
    for x, y, z in PTS[2::7]:
        PUFFS.append((PL.p(x + rng.uniform(-0.4, 0.4), y, z + 0.7), rng.uniform(0.5, 0.8) * S, 0.8))
blob_cloud('puffs', M['mtPuff'], PUFFS, subdivisions=2)
# stepping stones where the trail fords the streams
for (ax, ay), (bx, by) in zip(TRAIL, TRAIL[1:]):
    steps = int(math.hypot(bx - ax, by - ay) / 0.9)
    for j in range(steps):
        x, y = ax + (bx - ax) * j / steps, ay + (by - ay) * j / steps
        if stream_d(x, y) < 1.4:
            K.blob('stone', x, y, ground(x, y) + 0.2, 0.42, 0.55)

STONES = []
while len(STONES) < 40:
    x, y = rng.uniform(-PL.reach, PL.reach), rng.uniform(-PL.reach, -4.0)
    r = rng.uniform(0.35, 1.1)
    if PL.r(x, y) < PL.reach - 2.0 and forest(x, y) < 0.15 and stream_d(x, y) > 1.6 + r and to_line(TRAIL, x, y) > 1.2 + r:
        STONES.append((PL.p(x, y, ground(x, y) + 0.15 * r), r * S, 0.6))
blob_cloud('stones', M['mtStone'], STONES, subdivisions=2)

# ------------------------------------------------------------------ the rainforest: crowns round the edges, tree ferns at its margins, shrubs
CROWNS = ([], [], [], [], [])
for gx in range(-17, 18):
    for gy in range(-17, 18):
        x, y = gx * 3.0 + rng.uniform(-1.0, 1.0), gy * 3.0 + rng.uniform(-1.0, 1.0)
        r = rng.uniform(2.1, 3.3)
        if PL.r(x, y) > PL.reach - 1.1 * r - 0.4 or forest(x, y) < 0.5 or to_line(TRAIL, x, y) < 1.6 + r or stream_d(x, y) < 1.5 + r:
            continue
        zt = ground(x, y) + rng.uniform(7.5, 12.0)
        CROWNS[rng.randrange(5)].append((PL.p(x, y, zt), 0.8 * r * S, 0.75))
        for j in range(4):
            a = 1.57 * j + rng.uniform(0.0, 0.9)
            CROWNS[rng.randrange(5)].append((PL.p(x + 0.65 * r * math.cos(a), y + 0.65 * r * math.sin(a), zt - 0.3 * r + rng.uniform(-0.4, 0.4)),
                                             rng.uniform(0.45, 0.62) * r * S, 0.78))
for k, crowns in enumerate(CROWNS):
    blob_cloud(f'forest{k}', LEAVES[k], crowns, subdivisions=2)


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
while len(FERNS) < 24 and tries < 5000:
    tries += 1
    x, y = rng.uniform(-PL.reach, PL.reach), rng.uniform(-PL.reach, PL.reach)
    f = forest(x, y)
    if 0.12 < f < 0.5 and PL.r(x, y) < PL.reach - 4.5 and to_line(TRAIL, x, y) > 1.8 and stream_d(x, y) > 2.0 \
            and all(math.hypot(x - fx, y - fy) > 3.5 for fx, fy in FERNS):
        FERNS.append((x, y))
for k, (x, y) in enumerate(FERNS):
    h = rng.uniform(4.5, 7.0)
    z0 = ground(x, y)
    lean = rng.uniform(0.0, 2 * math.pi)
    top = (x + 0.6 * math.cos(lean), y + 0.6 * math.sin(lean), z0 + h)
    tube(f'fernTrunk{k}', M['mtFernTrunk'], [PL.p(x, y, z0 - 0.3), PL.p(x + 0.2 * math.cos(lean), y + 0.2 * math.sin(lean), z0 + 0.5 * h), PL.p(*top)],
         0.17 * S)
    for j in range(12):
        frond(FRONDS[j % 2], top[0], top[1], top[2], 2 * math.pi * j / 12 + k, rng.uniform(2.8, 3.8), rng.uniform(0.5, 0.9), rng.uniform(1.4, 2.2), 0.6)
finish('fernFronds', FRONDS[0], M['mtFern'], smooth_all=True)
finish('fernFrondsLight', FRONDS[1], M['mtFernLight'], smooth_all=True)
placed, tries = 0, 0
while placed < 110 and tries < 6000:
    tries += 1
    x, y = rng.uniform(-PL.reach, PL.reach), rng.uniform(-PL.reach, PL.reach)
    f = forest(x, y)
    r = rng.uniform(0.6, 1.3)
    if 0.05 < f < 0.5 and PL.r(x, y) < PL.reach - r - 0.5 and to_line(TRAIL, x, y) > 1.2 + r and stream_d(x, y) > 1.6 + r:
        K.blob('shrub', x, y, ground(x, y) + 0.4 * r, r, 0.7)
        placed += 1

# ------------------------------------------------------------------ the hikers and their guide on the trail, and at the rim
SPOTS = [(9.6, -16.0), (12.0, -19.6), (14.2, -21.5), (16.4, -23.4), (18.6, -25.3), (21.2, -27.4), (24.5, -30.6), (7.6, 0.6), (6.0, -0.9),
         (8.3, -1.4)]
K.people([(x, y, ground(x, y)) for x, y in SPOTS], PL.people_scale(1.3), seed=1529)

K.build({'lake': M['mtLake'], 'vent': M['mtVent'], 'stone': M['mtStone'], 'shrub': M['mtShrub']})

R_TURN = Matrix.Rotation(math.radians(-20.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R_TURN @ ob.matrix_world

render('morne-trois-pitons')
