# The Great Wall of China (Badaling) in the high-quality look (hq.py): forested hills rolling to the
# base's edge, and the wall winding over them along the ridges: its body of grey stone following the
# ground, the walkway on top, crenellations on the outer side and a low parapet on the inner,
# square watchtowers on the heights with their arched openings and battlements, a pavilion with red
# posts and a dark roof on the highest; woods in summer green with a few trees turning, glades of grass,
# granite cropping out on the steep slopes, a cleared strip of grass along the wall, and walkers. The
# hills cut straight at the base's edge, their soil, loess and granite showing down the side.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P great-wall.py -- great-wall-1024.png 1024 great-wall.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from mathutils import noise
from mathutils.kdtree import KDTree

setup(base=False)
rng = random.Random(1505)
M['wallStone'] = material('wallStone', '#c4b9a3', 0.8, vary='#978c78', vary_scale=30, bump=0.35, bump_scale=150)
M['walkway'] = material('walkway', '#8d8473', 0.85, vary='#7c7465', vary_scale=40, bump=0.3, bump_scale=200)
M['gwFloor'] = material('gwForestFloor', '#4f7c35', 0.9, vary='#5a863b', vary_scale=9, bump=0.45, bump_scale=180)
M['gwGrass'] = material('gwGrass', '#79a84a', 0.88, vary='#87b455', vary_scale=10, bump=0.35, bump_scale=260)
M['gwRock'] = cavity(material('gwGranite', '#9a9284', 0.88, vary='#857d70', vary_scale=6, bump=0.7, bump_scale=60), 0.03, 0.55)
M['gwSoil'] = material('gwSoil', '#5f4a37', 0.95, vary='#6b5540', vary_scale=12, bump=0.4, bump_scale=120)
M['gwLoess'] = banded(material('gwLoess', '#a68c69', 0.93, vary='#b19874', vary_scale=10, bump=0.35, bump_scale=110), 'Z', 0.314 / 0.006, strength=0.25)
M['gwBedrock'] = cavity(banded(material('gwBedrock', '#857e74', 0.88, vary='#918a7f', vary_scale=8, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.005, strength=0.35), 0.03, 0.5)
M['gwBedrockDark'] = cavity(banded(material('gwBedrockDark', '#6a645d', 0.88, vary='#766f67', vary_scale=8, bump=0.5, bump_scale=70), 'Z', 0.314 / 0.005, strength=0.35), 0.03, 0.5)
M['gwLeafOlive'] = material('gwLeafOlive', '#5e8a3a', 0.8, vary='#6a9642', vary_scale=14, bump=0.4, bump_scale=90)
M['postRed'] = material('postRed', '#b8322a', 0.5)
M['tiles'] = material('tiles', '#3d4148', 0.5, vary='#353840', vary_scale=20, bump=0.12, bump_scale=300)
M['autumn'] = material('autumn', '#d9822e', 0.8, vary='#c86d24', vary_scale=14, bump=0.4, bump_scale=90)
M['autumnRed'] = material('autumnRed', '#c0482c', 0.8, vary='#a83e26', vary_scale=14, bump=0.4, bump_scale=90)


def H(x, y):
    """The ground's height, cut straight at the base's edge (one piece with the rim: ground_tile): the
    hills the wall follows, on country rolling on past the edge."""
    h = (0.44 * math.exp(-((x + 0.55) ** 2 / 0.2 + (y + 0.12) ** 2 / 0.32))
         + 0.62 * math.exp(-((x - 0.52) ** 2 / 0.18 + (y - 0.36) ** 2 / 0.26))
         + 0.38 * math.exp(-((x - 0.05) ** 2 / 0.3 + (y - 0.95) ** 2 / 0.12))
         + 0.3 * math.exp(-((x + 0.75) ** 2 / 0.15 + (y - 0.75) ** 2 / 0.15))
         + 0.12 * math.exp(-((x - 0.0) ** 2 / 0.2 + (y + 0.95) ** 2 / 0.1))
         + 0.025 * math.sin(7 * x + 1) * math.cos(6 * y))
    rolls = 0.07 + 0.035 * math.sin(1.6 * x + 0.5) * math.cos(1.2 * y - 0.3) + 0.015 * math.sin(2.7 * x - 1.9 * y)
    return max(0.0, h + rolls)


# ------------------------------------------------------------------ the wall along the ridges
CTRL = [(-1.3, -0.46), (-0.92, -0.3), (-0.55, -0.14), (-0.22, -0.04), (0.06, 0.1), (0.3, 0.24), (0.53, 0.36), (0.84, 0.46), (1.22, 0.6)]


def catmull(pts, n):
    P = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = (Vector(P[j]) for j in (i - 1, i, i + 1, i + 2))
        for s in range(n):
            t = s / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(Vector(pts[-1]))
    return out


path = catmull(CTRL, 18)
W, WH = 0.13, 0.11
body, top, parapet = bmesh.new(), bmesh.new(), bmesh.new()
prev = None
samples = []
for i, p in enumerate(path):
    q = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
    q.normalize()
    n = Vector((-q.y, q.x))
    z = G + H(p.x, p.y)
    samples.append((p, q, n, z))
WALL = KDTree(len(path))
for i, p in enumerate(path):
    WALL.insert((p.x, p.y, 0.0), i)
WALL.balance()


def from_wall(x, y):
    return WALL.find((x, y, 0.0))[2]


def patches(x, y, scale, seed):
    """A smooth field over the tile, 0 to 1: woods and glades."""
    return 0.5 + 0.5 * noise.noise(Vector((x * scale + seed, y * scale - seed, 0.37 * seed)))


NAMES = ['gwFloor', 'gwGrass', 'gwRock', 'gwSoil', 'gwLoess', 'gwBedrock', 'gwBedrockDark']
FLOOR, GRASS, ROCK, SOIL, LOESS, BEDROCK, BEDROCK_DARK = range(len(NAMES))


def glade(x, y):
    return patches(x, y, 2.6, 4.2) > 0.68


def rocky(x, y, nz):
    """Granite cropping out in patches on the steepest slopes."""
    return nz < 0.66 and patches(x, y, 7.0, 9.1) > 0.42 - (0.66 - nz) * 2.0


def pick(z, nz, x, y):
    if rocky(x, y, nz):
        return ROCK
    if from_wall(x, y) < 0.14 + 0.03 * patches(x, y, 9.0, 1.1) or glade(x, y):
        return GRASS                                    # the cleared strip along the wall, and the glades
    return FLOOR


def side(z, x, y):
    """The cut down the base's edge: the ground's own cover, its soil, the loess, then the granite."""
    top = H(x, y)
    if z > top - 0.012:
        return pick(z, 1.0, x, y)
    if z > top - 0.03:
        return SOIL
    a = math.atan2(y, x)
    if z > top - 0.075 + 0.012 * math.sin(a * 5.0 + 0.8):
        return LOESS
    u = z + 0.01 * math.sin(a * 7.0 + 0.4) + 0.005 * math.sin(a * 19.0)
    return BEDROCK_DARK if math.sin(u * 120.0) + 0.4 * math.sin(u * 290.0 + 1.0) > 0.45 else BEDROCK


land = ground_tile(H, [M[k] for k in NAMES], pick, rings=320, segs=1000, side=side, side_rows=40)
for i, (p, q, n, z) in enumerate(samples):
    L = p + n * (W / 2)
    R = p - n * (W / 2)
    zt = z + WH
    vb = [body.verts.new((L.x, L.y, z - 0.07)), body.verts.new((R.x, R.y, z - 0.07)), body.verts.new((R.x, R.y, zt)), body.verts.new((L.x, L.y, zt))]
    vt = [top.verts.new((L.x - n.x * 0.012, L.y - n.y * 0.012, zt + 0.001)), top.verts.new((R.x + n.x * 0.012, R.y + n.y * 0.012, zt + 0.001))]
    if prev is None:
        first_vb = vb
    if prev:
        pb, pt = prev
        body.faces.new((pb[0], pb[3], vb[3], vb[0]))
        body.faces.new((pb[1], vb[1], vb[2], pb[2]))
        top.faces.new((pt[0], vt[0], vt[1], pt[1]))
    prev = (vb, vt)
    # the outer side's crenellations, the inner side's low parapet
    if i % 2 == 0:
        c = L - n * 0.006
        bmesh.ops.create_cube(parapet, size=1.0, matrix=Matrix.Translation((c.x, c.y, zt + 0.018)) @ Matrix.Rotation(math.atan2(q.y, q.x), 4, 'Z') @ Matrix.Diagonal((0.024, 0.016, 0.046, 1)))
    if i < len(samples) - 1:
        p2, _, _, z2 = samples[i + 1]
        a = R + n * 0.006
        b = (p2 - samples[i + 1][2] * (W / 2)) + samples[i + 1][2] * 0.006
        mid = (a + b) / 2
        seg = (b - a)
        bmesh.ops.create_cube(parapet, size=1.0, matrix=Matrix.Translation((mid.x, mid.y, (zt + z2 + WH) / 2 + 0.01)) @ Matrix.Rotation(math.atan2(seg.y, seg.x), 4, 'Z') @ Matrix.Diagonal((seg.length + 0.004, 0.016, 0.026, 1)))
body.faces.new(first_vb)
body.faces.new(list(reversed(prev[0])))
finish('wallBody', body, M['wallStone'], smooth_sides=False)
finish('walkway', top, M['walkway'], smooth_sides=False)
finish('parapets', parapet, M['wallStone'], bevel=0.002, smooth_sides=False)


def watchtower(name, x, y, pavilion=False):
    z = G + H(x, y)
    h = 0.34
    box(name, M['wallStone'], (x, y, z + h / 2 - 0.04), (0.24, 0.24, h + 0.08), bevel=0.004)
    specs = []
    for nx, ny in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        tx, ty = -ny, nx
        for u in (-0.045, 0.045):
            specs.append((x + nx * 0.12 + tx * u, y + ny * 0.12 + ty * u, z + 0.15, 0.045, 0.09, (nx, ny), 'round'))
    windows(name + 'Openings', M['shadow'], specs, depth=0.008)
    box(name + 'Cornice', M['wallStone'], (x, y, z + h - 0.035), (0.258, 0.258, 0.016), bevel=0.002)
    bm = bmesh.new()
    for nx, ny in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        tx, ty = -ny, nx
        for k in range(5):
            u = -0.105 + k * 0.0525
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((x + nx * 0.12 + tx * u, y + ny * 0.12 + ty * u, z + h - 0.008)) @ Matrix.Diagonal((0.026 if ny else 0.018, 0.018 if ny else 0.026, 0.046, 1)))
    finish(name + 'Merlons', bm, M['wallStone'], bevel=0.002, smooth_sides=False)
    if pavilion:
        for sx in (-1, 1):
            for sy in (-1, 1):
                cylinder(f'{name}Post{sx}{sy}', M['postRed'], 0.01, 0.12, (x + sx * 0.07, y + sy * 0.07, z + h - 0.03), segs=8)
        hip_roof(name + 'Roof', M['tiles'], x, y, z + h + 0.09, 0.19, 0.19, 0.1, over=0.03)
    return z


for k, (x, y, pav) in enumerate(((-0.55, -0.14, False), (0.06, 0.1, False), (0.53, 0.36, True), (-1.0, -0.32, False), (0.95, 0.5, False))):
    watchtower(f'tower{k}', x, y, pav)

# ------------------------------------------------------------------ the woods: trees in stands and thickets, glades between, clear of the wall
SHADES = ('leaf', 'leafDark', 'gwLeafOlive')
CROWNS = {k: [] for k in SHADES + ('autumn', 'autumnRed')}
TRUNKS = bmesh.new()
STEP = 0.042
count = 0
for i in range(-36, 37):
    for j in range(-36, 37):
        x, y = i * STEP + rng.uniform(-0.45, 0.45) * STEP, j * STEP + rng.uniform(-0.45, 0.45) * STEP
        w = from_wall(x, y)
        wood = patches(x, y, 3.4, 2.6) * 0.75 + patches(x, y, 11.0, 7.7) * 0.25
        if w < 0.17 or glade(x, y) or rng.random() > (wood - 0.3) * 2.2:
            continue
        r = rng.uniform(0.028, 0.042) * min(1.0, 0.75 + (w - 0.17) * 1.2)
        if math.hypot(x, y) > PLINTH_R - 0.012 - r * 1.25:
            continue
        gx = (H(x + 0.01, y) - H(x - 0.01, y)) / 0.02
        gy = (H(x, y + 0.01) - H(x, y - 0.01)) / 0.02
        if rocky(x, y, 1.0 / math.sqrt(1.0 + gx * gx + gy * gy)):
            continue                                     # none on the bare rock
        z = G + H(x, y) - 0.008
        h = r * rng.uniform(2.2, 2.9)
        turning = patches(x, y, 9.0, 5.5) > 0.74 and rng.random() < 0.5         # a few stands turning early
        shade = (rng.choice(('autumn', 'autumn', 'autumnRed')) if turning else
                 SHADES[int(patches(x, y, 6.0, 3.3) * 2.99)] if rng.random() < 0.7 else rng.choice(SHADES))
        bmesh.ops.create_cone(TRUNKS, cap_ends=True, segments=8, radius1=r * 0.14, radius2=r * 0.09, depth=h * 0.55, matrix=Matrix.Translation((x, y, z + h * 0.275)))
        for k in range(4):
            a = k * math.pi / 2 + rng.uniform(0.0, 1.2)
            CROWNS[shade].append(((x + math.cos(a) * r * 0.45, y + math.sin(a) * r * 0.45, z + h * rng.uniform(0.62, 0.77)), r * rng.uniform(0.55, 0.75), 0.95))
        CROWNS[shade].append(((x, y, z + h * 0.85), r * 0.7, 0.95))
        count += 1
finish('trunks', TRUNKS, M['trunk'], smooth_sides=False)
for key, blobs in CROWNS.items():
    blob_cloud('woods' + key, M[key], blobs)
print('TREES', count)

# ------------------------------------------------------------------ walkers on the wall
for k, i in enumerate((14, 22, 30, 60, 75, 95, 120)):
    p, q, n, z = samples[i]
    person(f'walker{k}', p.x + n.x * 0.015 * (k % 2), p.y, rng.random() * 6, ('red', 'blue', 'yellow', 'green')[k % 4], z=z + WH)

render('great-wall')
