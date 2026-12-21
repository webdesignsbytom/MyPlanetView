# The Everglades in the high-quality look (hq.py): the river of grass, golden sawgrass prairie
# stretching flat to the edge, cut by sloughs of slow tea-dark water; a hardwood hammock rising on its
# tree island with sabal palms over the oaks; a cypress dome standing in its pond, the tallest bald
# cypress in the middle, hung with Spanish moss; mangroves along the slough; and Shark Valley's
# concrete observation tower, its ramp curling up round the column to the round deck, at the end of
# the tram road, with alligators basking by its pond, an egret and a heron fishing, an airboat on the
# slough. A stylised landscape, drawn from shapes, not elevation data.
# Run: blender -b --factory-startup -P everglades.py -- everglades-1024.png 1024 everglades.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from mathutils.noise import noise

setup(base=False)
rng = random.Random(1947)


def smoothstep(a, b, t):
    t = min(1.0, max(0.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def nz2(x, y, s, z=0.61):
    return noise(Vector((x * s, y * s, z)))


M['marsh'] = material('marshMud', '#8e8a52', 0.9, vary='#7f7c48', vary_scale=14, bump=0.3, bump_scale=200)
M['slough'] = material('slough', '#4c7368', 0.06, vary='#5b8276', vary_scale=4, bump=0.03, bump_scale=40, coat=0.8)
M['humus'] = material('hammockFloor', '#55663a', 0.9, vary='#4a5a33', vary_scale=14, bump=0.3, bump_scale=200)
M['saw1'] = material('sawgrass', '#b4aa5e', 0.85, vary='#c2b76a', vary_scale=20, bump=0.4, bump_scale=200)
M['saw2'] = material('sawgrassGreen', '#8f9547', 0.85, vary='#9ca150', vary_scale=20, bump=0.4, bump_scale=200)
M['oak'] = material('liveOak', '#3f6634', 0.85, vary='#4b743c', vary_scale=14, bump=0.35, bump_scale=90)
M['oakLight'] = material('gumboLimbo', '#5c8a43', 0.85, vary='#6a974b', vary_scale=14, bump=0.35, bump_scale=90)
M['frond'] = material('sabalFrond', '#5b8b45', 0.8, vary='#6a9a4f', vary_scale=10, bump=0.2, bump_scale=90)
M['palmTrunk'] = material('sabalTrunk', '#7d6a55', 0.85, vary='#6c5a48', vary_scale=40, bump=0.5, bump_scale=300)
M['cypress'] = material('cypressNeedles', '#86ab5e', 0.85, vary='#95b86a', vary_scale=14, bump=0.35, bump_scale=90)
M['cypressBark'] = material('cypressBark', '#8b8278', 0.85, vary='#7a7168', vary_scale=40, bump=0.4, bump_scale=300)
M['moss'] = material('spanishMoss', '#a9ad97', 0.95, vary='#9a9e88', vary_scale=20, bump=0.4, bump_scale=200)
M['mangrove'] = material('mangrove', '#365f31', 0.85, vary='#41703a', vary_scale=14, bump=0.35, bump_scale=90)
M['root'] = material('mangroveRoot', '#6e5a46', 0.85)
M['concrete'] = material('towerConcrete', '#dedad2', 0.6, vary='#cfcac0', vary_scale=20, bump=0.08, bump_scale=200)
M['asphalt'] = material('tramRoad', '#8c8a85', 0.8, vary='#7f7d78', vary_scale=40, bump=0.15, bump_scale=300)
M['pad'] = material('lilyPad', '#5d9a48', 0.6)
M['gator'] = material('alligator', '#3f4733', 0.7, vary='#4a523b', vary_scale=60, bump=0.6, bump_scale=400)
M['hull'] = material('airboatHull', '#d8d6cf', 0.45)
M['cage'] = material('propCage', '#9a9c9e', 0.35, metallic=0.8)
M['heron'] = material('heron', '#8796a6', 0.7)

SLOUGH_W = 0.115
TOWER = (0.12, -0.36)
TOWER_POND = (0.5, -0.56, 0.15, 0.11)
LILY_POND = (-0.62, -0.42, 0.16, 0.12)
CYPRESS = (0.3, 0.84, 0.3)
HAMMOCK = (-0.58, 0.55, 0.46, 0.3, math.radians(28))
ROAD = [(TOWER[0], TOWER[1]), (-0.08, -0.9), (-0.25, -1.5)]


def slough_y(x):
    return 0.45 * x - 0.08 + 0.13 * math.sin(2.2 * x + 0.3)


def branch_y(x):
    return -0.75 * (x - 0.35) + slough_y(0.35) + 0.08 * math.sin(4.0 * x)


def in_slough(x, y):
    if abs(y - slough_y(x)) < SLOUGH_W * (1.0 + 0.3 * nz2(x, y, 3)):
        return True
    return 0.35 < x < 1.5 and abs(y - branch_y(x)) < 0.06 * (1.0 + 0.3 * nz2(x, y, 4)) and y > -0.3   # a smaller slough branching off


def in_ellipse(x, y, e, grow=1.0):
    cx, cy, rx, ry = e[:4]
    return math.hypot((x - cx) / (rx * grow), (y - cy) / (ry * grow)) < 1.0


def in_cypress_pond(x, y, grow=1.0):
    return math.hypot(x - CYPRESS[0], y - CYPRESS[1]) < CYPRESS[2] * grow * (1.0 + 0.08 * nz2(x, y, 4))


def hammock_e(x, y):
    cx, cy, rx, ry, a = HAMMOCK
    u = (x - cx) * math.cos(a) + (y - cy) * math.sin(a)
    v = -(x - cx) * math.sin(a) + (y - cy) * math.cos(a)
    if u > 0:
        rx *= 0.75                                        # a teardrop, its point downstream
    return math.hypot(u / rx, v / ry) * (1.0 + 0.06 * nz2(x, y, 5))


def wet(x, y):
    return in_slough(x, y) or in_ellipse(x, y, TOWER_POND) or in_ellipse(x, y, LILY_POND) or in_cypress_pond(x, y)


def H(x, y):
    if wet(x, y):
        return -0.014
    h = 0.002 * nz2(x, y, 12)
    e = hammock_e(x, y)
    if e < 1.15:
        h = max(h, 0.022 * smoothstep(1.15, 0.85, e))
    return h


NAMES = ['marsh', 'slough', 'humus']


def pick(z, nz, x, y):
    if wet(x, y) and z < 0.0:
        return NAMES.index('slough')
    if hammock_e(x, y) < 1.0:
        return NAMES.index('humus')
    return NAMES.index('marsh')


land = ground_tile(H, [M[n] for n in NAMES], pick, rings=260, segs=780)

# ------------------------------------------------------------------ the tram road to the tower, and its pad
for (x0, y0), (x1, y1) in zip(ROAD, ROAD[1:]):
    L = math.hypot(x1 - x0, y1 - y0)
    px, py = -(y1 - y0) / L * 0.028, (x1 - x0) / L * 0.028
    slab(f'tramRoad{x0:.2f}', M['asphalt'], [(x0 - px, y0 - py), (x1 - px, y1 - py), (x1 + px, y1 + py), (x0 + px, y0 + py)], G - 0.004, G + 0.006, margin=0.01, ground=False)
cylinder('towerPad', M['asphalt'], 0.16, 0.0115, (TOWER[0], TOWER[1], G - 0.004), segs=64)   # a hair above the road, never in its plane


def near_road(x, y, pad=0.05):
    for (x0, y0), (x1, y1) in zip(ROAD, ROAD[1:]):
        dx, dy = x1 - x0, y1 - y0
        t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)))
        if math.hypot(x - x0 - t * dx, y - y0 - t * dy) < pad:
            return True
    return math.hypot(x - TOWER[0], y - TOWER[1]) < 0.19


# ------------------------------------------------------------------ Shark Valley's tower: a column, the ramp curling up round it, the round deck
tx, ty = TOWER
TOP = 0.36
tz = G + 0.0075
cylinder('towerColumn', M['concrete'], 0.03, TOP, (tx, ty, tz), segs=32)
lathe('towerDeck', M['concrete'], [(0.0, -0.006), (0.03, -0.006), (0.12, 0.014), (0.14, 0.022), (0.14, 0.042), (0.133, 0.042), (0.133, 0.028), (0.0, 0.028)],
      (tx, ty, tz + TOP), segs=72)
bm = bmesh.new()
STEPS, TURNS, RR, W = 180, 1.6, 0.1, 0.034
a0 = math.radians(235)
prev = None
for k in range(STEPS + 1):
    t = k / STEPS
    a = a0 + t * TURNS * 2 * math.pi
    z = tz + 0.002 + t * (TOP - 0.004)
    ci, si = math.cos(a), math.sin(a)
    ri, ro = RR - W / 2, RR + W / 2
    ring = [bm.verts.new((tx + ri * ci, ty + ri * si, z - 0.006)), bm.verts.new((tx + ro * ci, ty + ro * si, z - 0.006)),
            bm.verts.new((tx + ro * ci, ty + ro * si, z + 0.012)), bm.verts.new((tx + (ro - 0.003) * ci, ty + (ro - 0.003) * si, z + 0.012)),
            bm.verts.new((tx + (ro - 0.003) * ci, ty + (ro - 0.003) * si, z)), bm.verts.new((tx + ri * ci, ty + ri * si, z))]
    if prev:
        for i in range(6):
            j = (i + 1) % 6
            bm.faces.new((prev[i], prev[j], ring[j], ring[i]))
    else:
        bm.faces.new(list(reversed(ring)))
    prev = ring
bm.faces.new(prev)
finish('towerRamp', bm, M['concrete'], smooth_sides=False)
for k in range(10):
    t = (k + 0.5) / 10
    a = a0 + t * TURNS * 2 * math.pi
    z = tz + t * TOP
    cylinder(f'rampPier{k}', M['concrete'], 0.007, z - tz, (tx + RR * math.cos(a), ty + RR * math.sin(a), tz), segs=10)
for k in range(7):
    a = k * 0.9 + 0.3
    person(f'deck{k}', tx + 0.105 * math.cos(a), ty + 0.105 * math.sin(a), a, ['red', 'blue', 'yellow', 'white', 'green', 'red', 'blue'][k], scale=0.7, z=tz + TOP + 0.028)
for k in range(4):
    t = 0.15 + k * 0.2
    a = a0 + t * TURNS * 2 * math.pi
    person(f'ramp{k}', tx + RR * math.cos(a), ty + RR * math.sin(a), a + 1.57, ['white', 'green', 'red', 'blue'][k], scale=0.62, z=tz + t * TOP)
for k, (x, y) in enumerate(((0.0, -0.66), (0.04, -0.6), (-0.14, -1.05))):
    person(f'walker{k}', x, y, 0.3, ['yellow', 'red', 'blue'][k], scale=0.62, z=G + 0.006)

# ------------------------------------------------------------------ the cypress dome: bald cypress in its pond, tallest in the middle, hung with moss
needles, moss, bark = [], [], bmesh.new()
for k in range(46):
    a = rng.uniform(0, 6.3)
    d = CYPRESS[2] * math.sqrt(rng.random()) * 0.92
    x, y = CYPRESS[0] + d * math.cos(a), CYPRESS[1] + d * math.sin(a)
    if math.hypot(x, y) > 1.38:
        continue
    h = 0.42 * (1.0 - 0.5 * (d / CYPRESS[2]) ** 2) * rng.uniform(0.85, 1.05)
    z = G - 0.014
    prof = [(0.016, 0.0), (0.011, 0.03), (0.006, 0.07), (0.005, h * 0.85), (0.0, h)]
    sub = bmesh.new()
    rings = []
    for r, zz in prof:
        rings.append([sub.verts.new((x + r * math.cos(2 * math.pi * j / 8), y + r * math.sin(2 * math.pi * j / 8), z + zz)) for j in range(8)])
    for ra, rb in zip(rings, rings[1:]):
        for j in range(8):
            sub.faces.new((ra[j], ra[(j + 1) % 8], rb[(j + 1) % 8], rb[j]))
    me = bpy.data.meshes.new('tmp')
    sub.to_mesh(me)
    sub.free()
    bark.from_mesh(me)
    bpy.data.meshes.remove(me)
    for j in range(7):                                       # a flat-topped, feathery crown in layers
        b = rng.uniform(0, 6.3)
        rr = rng.uniform(0.0, 0.035)
        needles.append(((x + rr * math.cos(b), y + rr * math.sin(b), z + h * rng.uniform(0.68, 0.98)), rng.uniform(0.026, 0.04), 0.45))
    for j in range(5):
        b = rng.uniform(0, 6.3)
        moss.append(((x + 0.03 * math.cos(b), y + 0.03 * math.sin(b), z + h * rng.uniform(0.55, 0.75)), rng.uniform(0.007, 0.011), 2.4))
finish('cypressTrunks', bark, M['cypressBark'], smooth_all=True)
blob_cloud('cypressCrowns', M['cypress'], needles, subdivisions=2)
blob_cloud('spanishMoss', M['moss'], moss, subdivisions=1)

# ------------------------------------------------------------------ the hammock: oaks and gumbo limbo, sabal palms over them
oak, oakl = [], []
trunks = bmesh.new()
palms = []
for p in scatter_on(land, 12000, (-1.2, 0.1, 0.1, 1.1), lambda p, m: hammock_e(p.x, p.y) < 0.95, seed=3):
    if rng.random() < 0.08 and len(palms) < 9 and hammock_e(p.x, p.y) < 0.8:
        palms.append((p.x, p.y, p.z))
        continue
    if rng.random() < 0.18:
        h = rng.uniform(0.15, 0.22)
        bmesh.ops.create_cone(trunks, cap_ends=True, cap_tris=False, segments=6, radius1=0.006, radius2=0.004, depth=h * 0.6, matrix=Matrix.Translation((p.x, p.y, p.z + h * 0.3)))
        for j in range(3):
            b = rng.uniform(0, 6.3)
            (oak if j % 2 else oakl).append(((p.x + 0.022 * math.cos(b), p.y + 0.022 * math.sin(b), p.z + h * rng.uniform(0.7, 0.9)), rng.uniform(0.038, 0.055), 0.75))
finish('hammockTrunks', trunks, M['trunk'], smooth_sides=False)
blob_cloud('hammockOaks', M['oak'], oak, subdivisions=2)
blob_cloud('hammockLimbo', M['oakLight'], oakl, subdivisions=2)
fronds = []
for k, (x, y, z) in enumerate(palms):
    h = rng.uniform(0.3, 0.38)
    lean = (rng.uniform(-0.02, 0.02), rng.uniform(-0.02, 0.02))
    tube(f'sabalTrunk{k}', M['palmTrunk'], [(x, y, z - 0.01), (x + lean[0] * 0.5, y + lean[1] * 0.5, z + h * 0.5), (x + lean[0], y + lean[1], z + h)], 0.006, 2)
    top = (x + lean[0], y + lean[1], z + h)
    fronds.append((top, 0.016, 1.0))
    for j in range(14):
        a = 2 * math.pi * j / 14 + rng.uniform(-0.1, 0.1)
        up = 0.012 if j % 2 else -0.004
        fronds.append(((top[0] + 0.042 * math.cos(a), top[1] + 0.042 * math.sin(a), top[2] + up), 0.032, 0.22))
blob_cloud('sabalFronds', M['frond'], fronds, subdivisions=2)

# ------------------------------------------------------------------ red mangroves along the slough, on their arching prop roots
mang = []
for k in range(26):
    x = rng.uniform(-1.25, -0.15)
    side = 1 if k % 2 else -1
    y = slough_y(x) + side * SLOUGH_W * 1.05
    if math.hypot(x, y) > 1.35 or hammock_e(x, y) < 1.1 or near_road(x, y):
        continue
    for j in range(4):
        b = j * 1.57 + rng.uniform(0, 0.5)
        tube(f'propRoot{k}_{j}', M['root'], [(x, y, G + 0.03), (x + 0.012 * math.cos(b), y + 0.012 * math.sin(b), G + 0.034), (x + 0.024 * math.cos(b), y + 0.024 * math.sin(b), G - 0.008)], 0.0018, 1)
    for j in range(4):
        b = rng.uniform(0, 6.3)
        mang.append(((x + 0.016 * math.cos(b), y + 0.016 * math.sin(b), G + rng.uniform(0.05, 0.07)), rng.uniform(0.025, 0.034), 0.7))
blob_cloud('mangroves', M['mangrove'], mang, subdivisions=2)

# ------------------------------------------------------------------ the river of grass: sawgrass tufts over the prairie
saw1, saw2 = [], []
for p in scatter_on(land, 60000, (-1.5, 1.5, -1.5, 1.5), lambda p, m: True, seed=8):
    if math.hypot(p.x, p.y) > 1.46 or wet(p.x, p.y) or hammock_e(p.x, p.y) < 1.05 or near_road(p.x, p.y):
        continue
    if rng.random() < 0.55:
        continue
    (saw1 if nz2(p.x, p.y, 3) + rng.uniform(-0.3, 0.3) > 0 else saw2).append(((p.x, p.y, p.z + 0.006), rng.uniform(0.007, 0.011), rng.uniform(2.0, 2.8)))
blob_cloud('sawgrass', M['saw1'], saw1, subdivisions=1)
blob_cloud('sawgrassGreen', M['saw2'], saw2, subdivisions=1)
print('TREES', len(saw1) + len(saw2), 'sawgrass')

# lily pads on the pond at the front
pads = []
for k in range(40):
    a = rng.uniform(0, 6.3)
    d = math.sqrt(rng.random()) * 0.85
    x = LILY_POND[0] + d * LILY_POND[2] * math.cos(a)
    y = LILY_POND[1] + d * LILY_POND[3] * math.sin(a)
    pads.append(((x, y, G - 0.0135), rng.uniform(0.01, 0.016), 0.05))
blob_cloud('lilyPads', M['pad'], pads, subdivisions=2)


# ------------------------------------------------------------------ alligators by the tower's pond, an egret and a heron, an airboat on the slough
def alligator(name, x, y, a, z, L=0.12):
    c, s_ = math.cos(a), math.sin(a)
    blobs = []
    for k in range(14):
        t = k / 13.0
        u = (0.5 - t) * L
        w = L * (0.07 + 0.09 * math.sin(math.pi * min(1.0, t * 1.4)) if t < 0.7 else 0.07 * (1.0 - t) / 0.3 + 0.01)
        blobs.append(((x + c * u, y + s_ * u, z), max(w, 0.003), 0.42))
    for side in (-1, 1):
        for t in (0.32, 0.6):
            u = (0.5 - t) * L
            blobs.append(((x + c * u - s_ * side * L * 0.09, y + s_ * u + c * side * L * 0.09, z - 0.002), L * 0.035, 0.5))
    blob_cloud(name, M['gator'], blobs, subdivisions=2)


alligator('gatorBasking', TOWER_POND[0] - 0.11, TOWER_POND[1] + 0.11, math.radians(160), G + 0.004)
alligator('gatorSwimming', TOWER_POND[0] + 0.02, TOWER_POND[1] - 0.02, math.radians(20), G - 0.013)
alligator('gatorSlough', 0.55, slough_y(0.55) - 0.02, math.radians(205), G - 0.013)


def wader(name, x, y, a, mat, h=0.075):
    for s_ in (-1, 1):
        tube(name + f'Leg{s_}', M['hair'], [(x + 0.002 * s_, y, G - 0.012), (x + 0.002 * s_, y, G - 0.012 + h * 0.45)], 0.0012, 1)
    blob_cloud(name + 'Body', mat, [((x, y, G - 0.012 + h * 0.55), h * 0.17, 0.7)], subdivisions=2)
    hx, hy = x + 0.015 * math.cos(a), y + 0.015 * math.sin(a)
    tube(name + 'Neck', mat, [(x + 0.006 * math.cos(a), y + 0.006 * math.sin(a), G - 0.012 + h * 0.62), (hx, hy, G - 0.012 + h * 0.95)], 0.0022, 1)
    tube(name + 'Bill', M['yellow'], [(hx, hy, G - 0.012 + h * 0.95), (hx + 0.012 * math.cos(a), hy + 0.012 * math.sin(a), G - 0.012 + h * 0.92)], 0.0012, 1)


wader('egret', LILY_POND[0] + 0.1, LILY_POND[1] + 0.06, math.radians(-30), M['white'])
wader('heron', -0.2, slough_y(-0.2) - 0.075, math.radians(-60), M['heron'], h=0.09)

bx, by = -0.02, slough_y(-0.02)
ab = math.atan(0.45 + 0.29 * math.cos(2.2 * -0.02 + 0.3))          # along the slough
c, s_ = math.cos(ab), math.sin(ab)
box('airboatHull', M['hull'], (bx, by, G - 0.007), (0.13, 0.055, 0.014), rot_z=ab, bevel=0.004)
box('airboatSeat', M['hull'], (bx - c * 0.02, by - s_ * 0.02, G + 0.016), (0.018, 0.022, 0.044), rot_z=ab, bevel=0.003)
ring_m = Matrix.Translation((bx - c * 0.056, by - s_ * 0.056, G + 0.046)) @ Matrix.Rotation(ab, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
pts = [tuple(ring_m @ Vector((0.034 * math.cos(2 * math.pi * k / 32), 0.034 * math.sin(2 * math.pi * k / 32), 0))) for k in range(33)]
tube('airboatCage', M['cage'], pts, 0.0022, 1)
for k in range(4):
    a = k * math.pi / 4
    tube(f'airboatCageSpoke{k}', M['cage'], [tuple(ring_m @ Vector((0.034 * math.cos(a), 0.034 * math.sin(a), 0))), tuple(ring_m @ Vector((-0.034 * math.cos(a), -0.034 * math.sin(a), 0)))], 0.0012, 1)
box_m('airboatProp', M['iron'], ring_m @ Matrix.Translation((0, 0, 0.004)), (0.062, 0.008, 0.003))
person('airboatPilot', bx - c * 0.02, by - s_ * 0.02, ab, 'yellow', scale=0.75, z=G + 0.038)
person('airboatRider', bx + c * 0.025, by + s_ * 0.025, ab, 'red', scale=0.75, z=G + 0.0)
person('airboatRider2', bx + c * 0.008, by + s_ * 0.008, ab, 'blue', scale=0.75, z=G + 0.0)
render('everglades')
