# The Kingdom of Saba at Marib in the high-quality look (hq.py, parts.py), laid out in metres: the Temple of
# Bar'an, the "Throne of Bilqis", as the archaeologists have laid it bare. Its podium of fine limestone
# ashlar on a stepped plinth, the broad staircase up its front between cheek walls, and on top the row of
# six square monolithic pillars, five standing to their notched capitals and one broken short; behind them
# the low ruined walls of the cella. Before it the walled court: flagstones, the altar, a basin, the
# peristyle's pillars along its sides broken at every height, a fallen shaft, the gate's two pillars. All
# in its excavated hollow in the sand, with the tracks and spoil of the dig round it; on the dunes beyond,
# the ruined mud-brick tower houses of old Marib on one side, date palms and acacias, desert shrubs in
# clumps, and visitors.
# The ground is one piece with the base (ground_tile), its colours one picture over the whole tile.
# Run: blender -b --factory-startup -P kingdom-of-saba-landmarks-marib.py -- out.png 1024 out.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
import numpy as np

setup(base=False)
PL = Plan(0.05)
S = PL.S
REACH = PL.reach
rng = random.Random(715)                       # the Sabaean kingdom's great age, about 700 BC
FL = -1.3                                      # the dig's floor below the sand
PIT = (15.0, -25.5, 16.5)                      # the dig: its half-width, its front and back


def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)])


def fill(img, mask, colour):
    img[mask] = rgb(colour)


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def vnoise(X, Y, sc, seed):
    xs, ys = X / sc + seed * 17.13, Y / sc + seed * 31.71
    xi, yi = np.floor(xs), np.floor(ys)
    u, v = xs - xi, ys - yi
    u, v = u * u * (3.0 - 2.0 * u), v * v * (3.0 - 2.0 * v)
    h = lambda a, b: (np.sin(a * 127.1 + b * 311.7) * 43758.5453) % 1.0
    return (h(xi, yi) * (1 - u) + h(xi + 1, yi) * u) * (1 - v) + (h(xi, yi + 1) * (1 - u) + h(xi + 1, yi + 1) * u) * v


def fbm(X, Y, sc, seed, octaves=3):
    tot, amp, norm = 0.0, 1.0, 0.0
    for k in range(octaves):
        tot = tot + amp * vnoise(X, Y, sc / 2 ** k, seed + k)
        norm += amp
        amp *= 0.5
    return tot / norm


def picture(name, img, sx, rough=0.85, vary=0.08, bump=0.35):
    """A material showing img (rows bottom up, sRGB) laid flat from above, sx metres across, centred."""
    h, w, _ = img.shape
    im = bpy.data.images.new(name, w, h, alpha=False)
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = np.clip(img, 0.0, 1.0)
    im.pixels.foreach_set(px.ravel())
    im.pack()
    mat = material(name, '#ffffff', rough, bump=bump, bump_scale=600)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    obj = n.new('ShaderNodeTexCoord').outputs['Object']
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (sx * S),) * 3
    mp.inputs['Location'].default_value = (0.5, 0.5, 0.0)
    l.new(obj, mp.inputs['Vector'])
    tx = n.new('ShaderNodeTexImage')
    tx.image, tx.projection, tx.extension = im, 'FLAT', 'EXTEND'
    l.new(mp.outputs['Vector'], tx.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.0 / (2.0 * S)
    l.new(obj, nz.inputs['Vector'])
    rg = n.new('ShaderNodeMapRange')
    l.new(nz.outputs['Fac'], rg.inputs['Value'])
    rg.inputs['From Min'].default_value, rg.inputs['From Max'].default_value = 0.3, 0.7
    rg.inputs['To Min'].default_value, rg.inputs['To Max'].default_value = 1.0 - vary, 1.0 + vary * 0.4
    cm = n.new('ShaderNodeCombineColor')
    for k in range(3):
        l.new(rg.outputs['Result'], cm.inputs[k])
    mx = n.new('ShaderNodeMix')
    mx.data_type, mx.blend_type = 'RGBA', 'MULTIPLY'
    mx.inputs['Factor'].default_value = 1.0
    l.new(tx.outputs['Color'], mx.inputs[6])
    l.new(cm.outputs['Color'], mx.inputs[7])
    l.new(mx.outputs[2], n['Principled BSDF'].inputs['Base Color'])
    return mat


# ------------------------------------------------------------------ the ground: dunes, the dig's hollow, the court's flagstones
GN, GR = 801, 31.0
gx = np.linspace(-GR, GR, GN)
X, Y = np.meshgrid(gx, gx)
RR = np.hypot(X, Y)
hw, y0, y1 = PIT
ox, oy = np.abs(X) - (hw - 3.0), np.maximum(y0 + 3.0 - Y, Y - (y1 - 3.0))
PITD = np.hypot(np.maximum(ox, 0.0), np.maximum(oy, 0.0)) + np.minimum(np.maximum(ox, oy), 0.0) - 3.0   # metres outside the dig
n1, n2, n3 = fbm(X, Y, 7.0, 11), fbm(X, Y, 1.6, 12), fbm(X, Y, 16.0, 13)
DUNE = (2.2 * smooth((n3 - 0.35) / 0.5) + 0.6 * (n1 - 0.5)) * smooth((REACH - 2.5 - RR) / 6.0)
BANK = smooth(PITD / 2.4)
HG = FL * (1.0 - BANK) + np.maximum(DUNE, 0.0) * BANK
COURT = (np.abs(X) < 12.5) & (Y > -23.0) & (Y < 1.0)


def sample(grid, x, y):
    fx = min(max((x + GR) / (2 * GR) * (GN - 1), 0.0), GN - 1.001)
    fy = min(max((y + GR) / (2 * GR) * (GN - 1), 0.0), GN - 1.001)
    i, j = int(fx), int(fy)
    tx, ty = fx - i, fy - j
    return (grid[j, i] * (1 - tx) + grid[j, i + 1] * tx) * (1 - ty) + (grid[j + 1, i] * (1 - tx) + grid[j + 1, i + 1] * tx) * ty


def hg(x, y):
    return sample(HG, x, y)


def ground_picture():
    img = np.empty((GN, GN, 3))
    img[:] = rgb('#dcc193') * (0.94 + 0.12 * n1)[..., None]                           # the sand, its tones drifting
    img += (rgb('#e6cfa3') - rgb('#dcc193')) * (0.8 * smooth((n3 - 0.5) / 0.3))[..., None]
    fill(img, (n2 > 0.7) & (PITD > 3.0), '#cdb083')                                    # gravel lying on it
    fill(img, (PITD < 0.0), '#c6a97f')                                                 # the dig's trodden floor
    fill(img, (PITD < 0.0) & (n2 > 0.62), '#bb9d74')
    fill(img, (PITD >= 0.0) & (PITD < 2.4) & (n1 > 0.45), '#cfb184')                   # its banks
    row = np.floor((Y + 100.0) / 1.1)
    col = np.floor((X + 100.0 + (row % 3) * 0.45) / 1.5)
    tone = (np.sin(row * 12.9898 + col * 78.233) * 43758.5453) % 1.0
    fill(img, COURT, '#d6c5a2')                                                        # the court's flagstones, each its own shade
    fill(img, COURT & (tone > 0.6), '#cbb894')
    fill(img, COURT & (tone < 0.15), '#ddd0b2')
    fill(img, COURT & (tone > 0.9), '#bfa987')
    fill(img, COURT & (((Y + 100.0) % 1.1 < 0.06) | ((X + 100.0 + (row % 3) * 0.45) % 1.5 < 0.06)), '#a89574')
    fill(img, COURT & (n2 > 0.74), '#c3a77d')                                          # sand blown over them
    track = (np.abs(X - (3.5 + 3.0 * np.sin(Y / 6.0))) < 1.1) & (Y < -26.0) & (RR < REACH - 2.6)
    fill(img, track, '#cfb488')                                                        # the visitors' way in
    return img


M['mbGround'] = picture('mbGround', ground_picture(), 2 * GR)
land = ground_tile(lambda x, y: hg(x / S, y / S) * S, [M['mbGround']], lambda z, nz, x, y: 0, rings=300, segs=900)
BEFORE = set(bpy.data.objects)

M['mbAshlar'] = ashlar('mbAshlar', '#dccdb0', '#c2b192', '#d1c09f', 1.1, 0.5, S)
M['mbPillar'] = cavity(material('mbPillar', '#ded1b6', 0.75, vary='#cfbf9f', vary_scale=24, bump=0.35, bump_scale=200), 0.03, 0.55)
M['mbRubble'] = rubble('mbRubble', '#c5b08e', '#a39176', 0.5, 0.3, S, vary='#b29e7e')
M['mbMud'] = material('mbMud', '#a98863', 0.9, vary='#9a7a56', vary_scale=20, bump=0.5, bump_scale=220)
M['mbGypsum'] = material('mbGypsum', '#ece4d4', 0.7, vary='#ddd3c0', vary_scale=20)
M['mbDark'] = material('mbDark', '#3d3026', 0.9)
M['mbTimber'] = material('mbTimber', '#7d6247', 0.8, vary='#6d5440', vary_scale=30)
M['mbAcacia'] = material('mbAcacia', '#6f8440', 0.85, vary='#7c9049', vary_scale=40, bump=0.6, bump_scale=300)
M['mbShrub'] = material('mbShrub', '#7a8a4a', 0.9, vary='#6b7b40', vary_scale=40, bump=0.6, bump_scale=300)
M['mbPalm'] = material('mbPalm', '#5f8238', 0.8, vary='#6e8f43', vary_scale=40, bump=0.4, bump_scale=300)

# ------------------------------------------------------------------ the Temple of Bar'an
K = Kit(PL)
TOP = 3.6                                                                             # the podium's top
K.box('ashlar', -9.1, 0.4, 9.1, 13.6, FL - 0.3, -0.2)                                 # the stepped plinth
K.box('ashlar', -8.5, 1.0, 8.5, 13.0, FL - 0.3, 3.3)                                  # the podium
K.box('ashlar', -8.75, 0.75, 8.75, 13.25, 3.3, TOP)                                   # its top course
for k in range(14):                                                                   # the staircase
    K.box('ashlar', -3.1, -6.0 + 0.5 * k, 3.1, 1.0, FL - 0.2, FL + (TOP - FL) * (k + 1) / 14)
for s in (-1, 1):                                                                     # its cheek walls
    K.prism_x('ashlar', *sorted((s * 3.1, s * 3.8)), [(-6.4, FL - 0.2), (1.0, FL - 0.2), (1.0, TOP + 0.45), (-6.4, FL + 0.6)])
PX = [-6.25 + 2.5 * k for k in range(6)]
for k, x in enumerate(PX):                                                            # the six pillars, one broken
    y = 2.6
    top = TOP + (2.9 if k == 3 else 12.4 + 0.15 * math.sin(k * 2.1))
    shaft = top if k == 3 else top - 0.3                                              # the shaft runs up inside its capital
    K.box('pillar', x - 0.52, y - 0.42, x + 0.52, y + 0.42, TOP - 0.1, shaft)
    K.box('pillar', x - 0.64, y - 0.54, x + 0.64, y + 0.54, TOP - 0.1, TOP + 0.35)
    if k == 3:
        K.prism_x('pillar', x - 0.52, x + 0.52, [(y - 0.42, top), (y + 0.42, top), (y + 0.42, top + 0.55), (y - 0.1, top + 0.2)])
        continue
    K.box('pillar', x - 0.62, y - 0.52, x + 0.62, y + 0.52, top - 0.75, top)          # the capital
    for nx, ny, w in ((0, -1, 1.04), (0, 1, 1.04), (-1, 0, 0.84), (1, 0, 0.84)):     # its notched band
        for j in range(5):
            u = -w / 2 + w * (j + 0.5) / 5
            K.relief('pillar', x + nx * 0.52, y + ny * 0.42, nx, ny, 0.0, 0.12, [(u - 0.07, top - 1.25), (u + 0.07, top - 1.25), (u + 0.07, top - 0.95), (u - 0.07, top - 0.95)])
CELLA = [(-6.6, 5.8), (6.6, 5.8), (6.6, 12.2), (-6.6, 12.2)]
for j, ((ax, ay), (bx, by)) in enumerate(zip(CELLA, CELLA[1:] + CELLA[:1])):          # the cella's ruined walls
    L = math.hypot(bx - ax, by - ay)
    n = max(2, int(L / 2.2))
    for i in range(n):
        if j == 0 and abs(ax + (bx - ax) * (i + 0.5) / n) < 1.6:
            continue                                                                  # its doorway
        t0, t1 = i / n, (i + 1) / n
        h = rng.uniform(0.9, 2.8)
        px0, py0 = ax + (bx - ax) * t0, ay + (by - ay) * t0
        px1, py1 = ax + (bx - ax) * t1, ay + (by - ay) * t1
        K.box('rubble', min(px0, px1) - 0.4, min(py0, py1) - 0.4, max(px0, px1) + 0.4, max(py0, py1) + 0.4, TOP - 0.1, TOP + h)
for x, y in ((-3.0, 8.0), (3.0, 8.0), (-3.0, 10.4), (3.0, 10.4)):                    # stumps of its inner pillars
    K.box('pillar', x - 0.4, y - 0.35, x + 0.4, y + 0.35, TOP - 0.1, TOP + rng.uniform(0.6, 1.6))

# the court before it: its walls, the peristyle along its sides, the altar, the basin, the gate
WALL = [(-2.4, -23.0), (-12.5, -23.0), (-12.5, 0.6), (-9.1, 0.6)]
for s in (-1, 1):
    pts = [(s * x, y) for x, y in WALL]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        n = max(1, int(L / 3.0))
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            h = rng.uniform(0.8, 1.8)
            qx0, qy0, qx1, qy1 = ax + (bx - ax) * t0, ay + (by - ay) * t0, ax + (bx - ax) * t1, ay + (by - ay) * t1
            K.box('rubble', min(qx0, qx1) - 0.45, min(qy0, qy1) - 0.45, max(qx0, qx1) + 0.45, max(qy0, qy1) + 0.45, FL - 0.2, FL + h)
    for i, y in enumerate((-20.0, -16.6, -13.2, -9.8, -6.4, -3.0)):
        x = s * 10.7
        h = rng.choice((rng.uniform(1.0, 2.6), rng.uniform(3.0, 5.5)))
        K.box('pillar', x - 0.4, y - 0.36, x + 0.4, y + 0.36, FL - 0.1, FL + h)
        K.box('pillar', x - 0.5, y - 0.46, x + 0.5, y + 0.46, FL - 0.1, FL + 0.3)
for x in (-1.6, 1.6):                                                                 # the gate's pillars
    K.box('pillar', x - 0.45, -23.4, x + 0.45, -22.6, FL - 0.1, FL + 5.8)
    K.box('pillar', x - 0.56, -23.5, x + 0.56, -22.5, FL + 5.6, FL + 6.2)
K.box('ashlar', -1.1, -11.8, 1.1, -10.2, FL - 0.1, FL + 1.25)                         # the altar
K.box('ashlar', -1.3, -12.0, 1.3, -10.0, FL - 0.1, FL + 0.35)
K.box('ashlar', -1.7, -12.4, 1.7, -9.6, FL - 0.1, FL + 0.12)
annulus('basin', M['mbAshlar'], 1.3 * S, 0.95 * S, PL.p(0, 0, FL - 0.1).z, PL.p(0, 0, FL + 0.7).z, segs=32, center=PL.xy(6.0, -16.0))
K.box('dark', 4.95, -17.05, 7.05, -14.95, FL - 0.1, FL + 0.35)
K.turned_box('pillar', -6.0, -7.5, 6.8, 0.8, FL, FL + 0.75, math.radians(18.0))         # a fallen shaft
K.turned_box('pillar', 7.2, -5.0, 3.2, 0.8, FL, FL + 0.75, math.radians(-64.0))
K.turned_box('pillar', -13.6, 6.0, 4.5, 0.85, FL, FL + 0.8, math.radians(80.0))         # drums laid out by the dig

# the timber steps down into the dig from the visitors' way
for k in range(5):
    z = FL + (0.0 - FL) * (k + 1) / 5
    K.box('timber', 2.4, -25.3 - 0.55 * k, 4.6, -24.75 - 0.55 * k, FL - 0.2, z)

# ------------------------------------------------------------------ old Marib's tower houses, in ruin, on the dunes
for k, (x, y, w, d, h, ang) in enumerate(((-20.0, 6.0, 5.0, 5.0, 11.0, 0.15), (-19.5, 14.0, 4.6, 4.4, 8.5, -0.1), (-13.0, 20.5, 5.2, 4.8, 12.5, 0.05))):
    z = min(hg(x + u, y + v) for u in (-w / 2, w / 2) for v in (-d / 2, d / 2)) - 0.4
    c, s_ = math.cos(ang), math.sin(ang)
    corner = lambda u, v: (x + u * c - v * s_, y + u * s_ + v * c)
    K.solid('mud', [corner(-w / 2, -d / 2), corner(w / 2, -d / 2), corner(w / 2, d / 2), corner(-w / 2, d / 2)], z, z + h)
    K.solid('mud', [corner(-w / 2, -d / 2), corner(-w / 2 + 1.6, -d / 2), corner(-w / 2 + 1.6, -d / 2 + 1.4), corner(-w / 2, -d / 2 + 1.4)], z + h, z + h + 1.3)
    K.solid('mud', [corner(w / 2 - 2.2, d / 2 - 1.2), corner(w / 2, d / 2 - 1.2), corner(w / 2, d / 2), corner(w / 2 - 2.2, d / 2)], z + h, z + h + 0.8)
    for fz in (3.4, 6.6, 9.8):                                                         # gypsum bands at the floors
        if fz < h - 0.5:
            K.band('gypsum', [corner(-w / 2, -d / 2), corner(w / 2, -d / 2), corner(w / 2, d / 2), corner(-w / 2, d / 2)], z + fz, z + fz + 0.22, 0.06)
    for fz in (1.6, 4.6, 7.8, 10.8):                                                   # small windows framed in gypsum
        if fz > h - 1.2:
            continue
        for u in (-w / 4 + rng.uniform(-0.3, 0.3), w / 4 + rng.uniform(-0.3, 0.3)):
            if rng.random() < 0.25:
                continue
            for (px_, py_), nx, ny in ((corner(u, -d / 2), s_, -c), (corner(w / 2, u * d / w), c, s_)):   # on the front and the right side
                K.relief('gypsum', px_, py_, nx, ny, -0.05, 0.08, [(-0.5, z + fz - 0.1), (0.5, z + fz - 0.1), (0.5, z + fz + 1.2), (-0.5, z + fz + 1.2)])
                K.relief('dark', px_, py_, nx, ny, -0.05, 0.12, [(-0.32, z + fz), (0.32, z + fz), (0.32, z + fz + 1.0), (-0.32, z + fz + 1.0)])

# ------------------------------------------------------------------ date palms, acacias, shrubs in clumps
OCC = [(0.0, 7.0, 10.5), (0.0, -11.0, 13.5), (-20.0, 6.0, 4.0), (-19.5, 14.0, 3.6), (-13.0, 20.5, 4.0)]


def free(x, y, r):
    return PL.r(x, y) < REACH - r - 1.0 and sample(PITD, x, y) > r * 0.6 + 0.6 and all(math.hypot(x - a, y - b) > r + c for a, b, c in OCC)


for cx, cy, n in ((15.0, 20.0, 5), (21.0, 9.0, 3), (-24.0, -6.0, 2), (7.0, 24.0, 2)):  # date palms in little groves
    for _ in range(n * 10):
        if n <= 0:
            break
        x, y = cx + rng.gauss(0, 2.6), cy + rng.gauss(0, 2.6)
        if free(x, y, 3.8):
            OCC.append((x, y, 1.5))
            K.palm(x, y, rng.uniform(6.5, 9.0), z=hg(x, y) - 0.2, name=f'palm{len(OCC)}')
            n -= 1
CROWNS = []
for cx, cy, n in ((-21.0, -15.0, 3), (19.0, -14.0, 3), (24.0, -2.0, 1), (-6.0, 22.0, 2), (-25.0, 3.0, 1)):   # acacias, flat-topped
    for _ in range(n * 10):
        if n <= 0:
            break
        x, y = cx + rng.gauss(0, 3.0), cy + rng.gauss(0, 3.0)
        cr = rng.uniform(2.2, 3.2)
        if free(x, y, cr):
            OCC.append((x, y, cr))
            z, h = hg(x, y), rng.uniform(2.6, 3.4)
            b = rng.uniform(0, 2 * math.pi)
            for side in (-1, 1):
                tube(f'acacia{len(OCC)}_{side}', M['trunk'], [PL.p(x, y, z - 0.2), PL.p(x + side * 0.35 * cr * math.cos(b), y + side * 0.35 * cr * math.sin(b), z + h)], 0.16 * S)
            CROWNS.append((PL.p(x, y, z + h + 0.45), cr * S, 0.32))
            CROWNS.append((PL.p(x + 0.4 * cr * math.cos(b), y + 0.4 * cr * math.sin(b), z + h + 0.3), 0.7 * cr * S, 0.34))
            CROWNS.append((PL.p(x - 0.4 * cr * math.cos(b + 0.7), y - 0.4 * cr * math.sin(b + 0.7), z + h + 0.35), 0.65 * cr * S, 0.34))
            n -= 1
blob_cloud('acaciaCrowns', M['mbAcacia'], CROWNS, subdivisions=2)
SHRUBS = []
for cx, cy in ((-9.0, -28.0), (12.0, -26.5), (-17.0, -24.0), (19.0, -24.5), (-3.0, -28.6), (-26.0, -9.0), (26.0, 4.0), (-24.0, 12.0), (17.0, 14.0), (2.0, 24.5), (-16.0, -21.0), (20.0, -21.0), (-4.0, 18.5)):
    for _ in range(rng.randint(4, 7)):
        x, y = cx + rng.gauss(0, 1.3), cy + rng.gauss(0, 1.3)
        r = rng.uniform(0.35, 0.75)
        if free(x, y, r):
            SHRUBS.append((PL.p(x, y, hg(x, y) + 0.2 * r), r * S, 0.7))
blob_cloud('shrubs', M['mbShrub'], SHRUBS, subdivisions=2)

# ------------------------------------------------------------------ visitors
SPOTS = [(-1.2, -4.0, FL + 1.4), (1.5, -2.0, FL + 2.8), (-2.0, 1.8, TOP), (2.2, 4.2, TOP), (-4.0, 4.0, TOP), (0.5, -14.0, FL), (-3.0, -17.5, FL), (3.5, -19.5, FL),
         (-6.5, -10.0, FL), (7.5, -8.0, FL), (-8.5, -2.5, FL), (9.0, -19.0, FL), (-1.0, -21.5, FL), (3.6, -26.8, hg(3.6, -26.8)), (4.8, -28.3, hg(4.8, -28.3)),
         (-13.5, 10.5, FL), (13.0, 5.0, FL), (-17.0, 2.0, hg(-17.0, 2.0)), (18.0, -9.0, hg(18.0, -9.0)), (11.0, 18.5, hg(11.0, 18.5))]
K.people(SPOTS, PL.people_scale(exaggerate=1.5), seed=715)
K.build({'ashlar': M['mbAshlar'], 'pillar': M['mbPillar'], 'rubble': M['mbRubble'], 'mud': M['mbMud'], 'gypsum': M['mbGypsum'], 'dark': M['mbDark'],
         'timber': M['mbTimber'], 'palm': M['mbPalm']}, name='marib')

# turned so the temple's front looks at the camera
R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('kingdom-of-saba-landmarks-marib')
