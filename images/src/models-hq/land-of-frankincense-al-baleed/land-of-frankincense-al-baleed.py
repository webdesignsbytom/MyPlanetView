# Land of Frankincense: Al Baleed (Zafar), in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres:
# the old port between the Arabian Sea in front and the khor's lagoon behind; the Great Mosque on its platform, its
# low walls, its mihrab and its minaret's stump, and its forest of octagonal limestone columns, most of them stumps,
# a few standing tall; the citadel with its thick walls, round towers, gate and rooms round its court; the city wall
# along the khor with its square towers; houses' footings; the white beach, the park's walks and lawns, coconut
# palms, dry grass in drifts (scenery.py), visitors.
# Run: blender -b --factory-startup -P land-of-frankincense-al-baleed.py -- out.png 1024 out.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood, grass_drifts, Land
import numpy as np

setup(base=False)
PL = Plan(0.042)
S = PL.S
REACH = PL.reach
rng = random.Random(1843)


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


def poly_dist(X, Y, pts):
    best = np.full(X.shape, 1e9)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        best = np.minimum(best, np.hypot(X - x0 - t * dx, Y - y0 - t * dy))
    return best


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


# ------------------------------------------------------------------ the plan: the sea a band in front, the khor a band behind, the mosque in the middle, the citadel beside it
WZ = -0.4                                       # the water
MX0, MY0, MX1, MY1 = -23.0, -13.0, 7.0, 9.0     # the Great Mosque's platform
CX0, CY0, CX1, CY1 = 12.0, -8.0, 27.0, 9.0      # the citadel
GN, GR = 1001, 40.0
gx = np.linspace(-GR, GR, GN)
X, Y = np.meshgrid(gx, gx)
RR = np.hypot(X, Y)
n1, n2, n3 = fbm(X, Y, 7.0, 81), fbm(X, Y, 1.8, 82), fbm(X, Y, 16.0, 83)
SEA = -26.5 + 1.0 * np.sin(X / 11.0 + 0.3) + 0.5 * np.sin(X / 4.7) + 1.2 * (fbm(X, 0.3 * X, 9.0, 84) - 0.5)
KH = 25.0 + 1.5 * np.sin(X / 10.0 + 1.2) + 1.0 * (fbm(X, 0.3 * X, 8.0, 85) - 0.5) - 6.0 * smooth((X - 28.0) / 6.0)
UPS, DK = Y - SEA, KH - Y                                                          # in from the sea, in from the khor
IN = np.minimum(UPS, DK)
LANDH = (0.3 + 0.35 * smooth((IN - 1.0) / 4.0) + 0.1 * (n3 - 0.5)) * smooth((REACH - 2.5 - RR) / 5.0)
HG = np.where(IN < 0.0, WZ, WZ + (LANDH - WZ) * smooth(IN / 0.8))
PATHS = [[(-27.0, -17.0), (9.5, -17.0), (9.5, 14.0)], [(19.5, -17.0), (19.5, -10.0)]]
PD = np.full(X.shape, 1e9)
for p in PATHS:
    PD = np.minimum(PD, poly_dist(X, Y, p))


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
    img[:] = rgb('#d3c6a2') * (0.94 + 0.1 * n1)[..., None]                           # the sandy ground of the dig
    img += (rgb('#a9a86c') - img) * (0.6 * smooth((n3 - 0.5) / 0.18))[..., None]       # the park's grass in patches
    img += (rgb('#c3b48c') - img) * (0.35 * smooth((n2 - 0.6) / 0.15))[..., None]
    rimg = rgb('#b8b27c') * (0.94 + 0.1 * n1)[..., None]                              # dry grass on the sand, at the rim
    fill(img, (PD < 1.3) & (RR < REACH - 2.8), '#e2d8bf')                              # the park's paved walks
    beach = (UPS >= 0.0) & (UPS < 3.0)
    img[beach] = (rgb('#ebe2c8') * (0.96 + 0.05 * n2)[..., None])[beach]               # the white beach
    img += (rgb('#d6c9a6') - img) * (smooth((0.8 - UPS) / 0.6) * (UPS >= 0.0))[..., None]
    mud = (DK >= 0.0) & (DK < 2.0)
    img[mud] = (rgb('#b4a684') * (0.95 + 0.07 * n2)[..., None])[mud]                  # the khor's muddy edge
    sea = rgb('#62b7b9') + (rgb('#2c7b99') - rgb('#62b7b9')) * smooth((-UPS - 1.5) / 8.0)[..., None]
    khor = rgb('#6aa59c') + (rgb('#3f7f86') - rgb('#6aa59c')) * smooth((-DK - 1.0) / 6.0)[..., None]
    img[UPS < 0.0] = (sea * (0.95 + 0.08 * n3)[..., None])[UPS < 0.0]
    img[DK < 0.0] = (khor * (0.95 + 0.08 * n3)[..., None])[DK < 0.0]
    rim = (RR > REACH - 2.6) & (IN >= 0.0)
    img[rim] = rimg[rim]                                                              # only grass or water at the rim
    return img


IMG = ground_picture()
M['abGround'] = picture('abGround', IMG, 2 * GR)
M['abWater'] = picture('abWater', IMG, 2 * GR, rough=0.3, vary=0.04, bump=0.0)          # the same picture, glossier, for the sea and the khor
land = ground_tile(lambda x, y: hg(x / S, y / S) * S, [M['abGround'], M['abWater']],
                   lambda z, nz, x, y: 1 if z / S < WZ + 0.02 else 0, rings=320, segs=960)
BEFORE = set(bpy.data.objects)

M['abStone'] = rubble('abStone', '#b59a6f', '#8f7c5e', 0.5, 0.3, S, vary='#a98d64')       # the coursed limestone of the walls, warmer than the ground
M['abCol'] = cavity(material('abCol', '#eee7d5', 0.82, vary='#ddd3bb', vary_scale=40, bump=0.3, bump_scale=200), 0.03, 0.55)   # the octagonal columns
M['abPlat'] = ashlar('abPlat', '#bea47a', '#9a8665', '#b39970', 1.2, 0.45, S)
M['abPalm'] = material('abPalm', '#5f9a3c', 0.8, vary='#6ea846', vary_scale=10, bump=0.3, bump_scale=120)
K = Kit(PL)


def ground_min(x, y, nx, ny, t):
    return min(hg(x + nx * t / 2, y + ny * t / 2), hg(x - nx * t / 2, y - ny * t / 2), hg(x, y))


def wall(ax, ay, bx, by, h, t, rag, seed, gaps=(), ext=0.0, role='stone', z0=None):
    """A ruined wall from (ax, ay) to (bx, by), `ext` metres past each end, h over the ground (or over z0),
    its top broken down by up to `rag` metres; gaps are (metres along, width) doorways."""
    L = math.hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / L, (by - ay) / L
    if z0 is None:
        zb = min(ground_min(px, py, dy, -dx, t) for px, py in ((ax, ay), (bx, by), ((ax + bx) / 2, (ay + by) / 2))) - 0.4
        g = hg((ax + bx) / 2, (ay + by) / 2)
    else:
        zb, g = z0 - 0.25, z0
    wr = random.Random(seed)
    n = max(2, int((L + 2 * ext) / 0.7))
    tops, lvl = [], wr.uniform(-1.0, 1.0)
    for k in range(n + 1):
        lvl = 0.55 * lvl + 0.45 * wr.uniform(-1.0, 1.0)
        tops.append(g + h - rag * (0.5 + 0.5 * lvl))

    def top(u):
        f = min(max((u + ext) / (L + 2 * ext) * n, 0.0), n - 1e-6)
        i = int(f)
        return tops[i] + (tops[i + 1] - tops[i]) * (f - i)

    cuts = [-ext] + [v for gp, w in sorted(gaps) for v in (gp - w / 2, gp + w / 2)] + [L + ext]
    for s0, s1 in zip(cuts[::2], cuts[1::2]):
        us = [s1] + [(L + 2 * ext) * k / n - ext for k in range(n, -1, -1) if s0 < (L + 2 * ext) * k / n - ext < s1] + [s0]
        K.relief(role, ax, ay, dy, -dx, -t / 2, t / 2, [(s0, zb), (s1, zb)] + [(u, top(u)) for u in us])


def box_walls(x0, y0, x1, y1, h, t, rag, seed, door=None, z0=None, role='stone'):
    """Four walls round a rectangle: those along x run past the corners, those along y stop just inside them;
    door: (side 's' or 'n', metres along, width)."""
    gs = ((door[1], door[2]),) if door and door[0] == 's' else ()
    gn = ((door[1], door[2]),) if door and door[0] == 'n' else ()
    wall(x0, y0, x1, y0, h, t, rag, seed, gaps=gs, ext=t / 2, role=role, z0=z0)
    wall(x0, y1, x1, y1, h, t, rag, seed + 1, gaps=gn, ext=t / 2, role=role, z0=z0)
    wall(x0, y0 + t / 2 - 0.1, x0, y1 - t / 2 + 0.1, h, t, rag, seed + 2, role=role, z0=z0)
    wall(x1, y0 + t / 2 - 0.1, x1, y1 - t / 2 + 0.1, h, t, rag, seed + 3, role=role, z0=z0)


def ruined_drum(k, x, y, r, hlo):
    """A ruined round tower: a battered drum up to hlo over the ground, its shell standing on in broken pieces of
    different heights round a lower rubble-filled middle (ring pieces alternate their radii a little, so none meet flush)."""
    zt = min(hg(x + r * math.cos(a), y + r * math.sin(a)) for a in range(7)) - 0.4
    zc = hg(x, y) + hlo
    lathe(f'cDrum{k}', M['abStone'], [(r * S, 0.0), ((r - 0.2) * S, (zc - zt) * S), (0.0, (zc - zt) * S)], PL.p(x, y, zt), segs=40)
    tr = random.Random(900 + k)
    a0 = tr.uniform(0.0, math.pi)
    for m in range(12):
        if tr.random() < 0.25:                                                     # a piece fallen
            continue
        ro = r - 0.24 - 0.06 * (m % 2)
        ri = ro - 0.9
        aa = np.linspace(a0 + 2 * math.pi * m / 12 - 0.03, a0 + 2 * math.pi * (m + 1) / 12 + 0.03, 5)
        ring = [(x + ro * math.cos(a), y + ro * math.sin(a)) for a in aa] + [(x + ri * math.cos(a), y + ri * math.sin(a)) for a in aa[::-1]]
        K.solid('stone', ring, zc - 0.15, zc + tr.uniform(0.25, 1.4))


# ------------------------------------------------------------------ the Great Mosque: its platform and steps, its low walls, its forest of octagonal columns, the mihrab, the minaret's stump
gm = min(hg(x, y) for x in (MX0, MX1, (MX0 + MX1) / 2) for y in (MY0, MY1, (MY0 + MY1) / 2)) - 0.4
PZ = max(hg(x, y) for x in (MX0, MX1, (MX0 + MX1) / 2) for y in (MY0, MY1, (MY0 + MY1) / 2)) + 1.0
MC = (MX0 + MX1) / 2                                                               # the mosque's axis, its door and its mihrab
K.box('plat', MX0, MY0, MX1, MY1, gm, PZ)
for k in range(3):                                                                 # its steps up from the south, each its own width
    K.box('plat', MC - 3.0 - 0.6 * (2 - k) + 0.01 * k, MY0 - 0.6 * (3 - k), MC + 3.0 + 0.6 * (2 - k) - 0.01 * k, MY0 + 0.3 + 0.1 * k, gm - 0.05 * k, PZ - 0.33 * (3 - k))
box_walls(MX0 + 0.45, MY0 + 0.45, MX1 - 0.45, MY1 - 0.45, 0.9, 0.8, 0.4, 501, door=('s', MC - (MX0 + 0.45), 3.0), z0=PZ)
apse = [(MC + 1.9 * math.cos(a), MY1 - 0.5 + 1.9 * math.sin(a)) for a in np.linspace(0.0, math.pi, 7)]
K.solid('stone', apse, gm, PZ + 2.0)                                                # the mihrab's niche standing out to the north
K.box('stone', MX0 - 0.1, MY1 - 3.2, MX0 + 3.1, MY1 + 0.1, gm, PZ + 3.4)             # the minaret's stump at the north-west corner
COLS = []
for i in range(14):
    for j in range(10):
        x, y = MX0 + 2.4 + (MX1 - MX0 - 4.8) * i / 13, MY0 + 2.6 + (MY1 - MY0 - 5.2) * j / 9
        if (5 <= i <= 8 and j <= 1) or (i == 0 and j == 9) or rng.random() < 0.07:     # the court open by the door, the minaret's corner, a few lost
            continue
        COLS.append((x, y))
for k, (x, y) in enumerate(COLS):
    tall = rng.random() < 0.12
    h = rng.uniform(3.6, 4.2) if tall else rng.uniform(1.0, 2.4)
    lathe(f'mCol{k}', M['abCol'], [(0.42 * S, 0.0), (0.42 * S, 0.3 * S), (0.33 * S, 0.42 * S), (0.33 * S, h * S), (0.0, h * S)], PL.p(x, y, PZ - 0.2), segs=8)
    if tall:
        K.box('col', x - 0.45, y - 0.45, x + 0.45, y + 0.45, PZ - 0.25 + h, PZ + h + 0.1)

# ------------------------------------------------------------------ the citadel: its thick walls and gate, its ruined round towers, its rooms round the court
CM = (CX0 + CX1) / 2
box_walls(CX0, CY0, CX1, CY1, 3.0, 1.8, 1.0, 601, door=('s', CM - CX0, 3.0))
for k, (x, y, r, hlo) in enumerate(((CX0, CY0, 2.6, 2.4), (CX1, CY0, 2.6, 2.1), (CX0, CY1, 2.6, 2.0), (CX1, CY1, 2.6, 2.6), (CM - 3.6, CY0 - 0.6, 2.0, 2.2), (CM + 3.6, CY0 - 0.6, 2.0, 2.5))):
    ruined_drum(k, x, y, r, hlo)
RY = CY1 - 5.5                                                                     # the rooms along the north wall and the east
wall(CX0, RY, CX1, RY, 1.8, 0.9, 0.7, 611, gaps=((4.5, 1.2), (11.0, 1.2)))
for k, x in enumerate((CX0 + 5.0, CX0 + 9.5)):
    wall(x, RY, x, CY1, 1.6, 0.8, 0.6, 620 + k)
wall(CX1 - 5.5, CY0, CX1 - 5.5, RY, 1.7, 0.9, 0.7, 630, gaps=((4.0, 1.2),))
lathe('well', M['abStone'], [(0.9 * S, 0.0), (0.9 * S, 0.9 * S), (0.65 * S, 0.9 * S), (0.65 * S, 0.5 * S)], PL.p(16.0, -1.0, hg(16.0, -1.0) - 0.3), segs=20)
lathe('wellWater', M['abWater'], [(0.66 * S, 0.0), (0.66 * S, 0.1 * S), (0.0, 0.1 * S)], PL.p(16.0, -1.0, hg(16.0, -1.0) + 0.25), segs=20)

# ------------------------------------------------------------------ the city wall along the khor, its square towers; houses' footings
WY = 16.0
wall(-24.0, WY, 8.0, WY, 1.8, 1.4, 0.8, 701, gaps=((10.0, 2.6),))
for k, x in enumerate((-21.0, -12.0, -3.0, 5.5)):
    K.box('stone', x - 1.6, WY - 0.2, x + 1.6, WY + 2.8, min(hg(x, WY), hg(x, WY + 2.8)) - 0.4, hg(x, WY) + 2.0 - 0.3 * (k % 2))
for k, (x0, y0, x1, y1, cx) in enumerate(((-22.0, 11.4, -13.0, 14.3, -17.5), (-30.5, -7.0, -26.5, 2.5, None))):
    box_walls(x0, y0, x1, y1, 1.0, 0.6, 0.45, 801 + 10 * k, door=('s', 2.0, 1.0))
    if cx is not None:
        wall(cx, y0, cx, y1, 0.9, 0.5, 0.4, 805 + 10 * k)
    else:
        wall(x0, (y0 + y1) / 2, x1, (y0 + y1) / 2, 0.9, 0.5, 0.4, 805 + 10 * k)

# ------------------------------------------------------------------ palms in clumps of two or three behind and at the sides (none in front of the ruins), scrub groups and dry grass (scenery.py)
def full_palm(x, y, h, lx, ly, name):
    """A palm: its trunk leaning (lx, ly) metres at the top, a full crown of drooping fronds round a tuft of rising ones (the role 'palm')."""
    bx, by = PL.xy(x, y)
    z0 = PL.p(0.0, 0.0, hg(x, y) - 0.2).z
    tube(name + 'Trunk', M['trunk'], [(bx, by, z0), (bx + 0.4 * lx * S, by + 0.4 * ly * S, z0 + h * 0.5 * S), (bx + lx * S, by + ly * S, z0 + h * S)], 0.3 * S)
    bm = K.bm('palm')
    top = Vector((bx + lx * S, by + ly * S, z0 + h * S))
    for j in range(16):
        a = 2 * math.pi * (j + 0.3 * (j % 2)) / 16
        droop = (0.55 + 0.35 * (j % 3) / 2) * S
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=Matrix.Translation(top + Vector((1.5 * S * math.cos(a), 1.5 * S * math.sin(a), -droop)))
                                   @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(0.25, 4, 'Y') @ Matrix.Diagonal((2.0 * S, 0.55 * S, 0.32 * S, 1)))
    for j in range(7):
        a = 2 * math.pi * (j + 0.5) / 7
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=Matrix.Translation(top + Vector((0.7 * S * math.cos(a), 0.7 * S * math.sin(a), 0.45 * S)))
                                   @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(-0.55, 4, 'Y') @ Matrix.Diagonal((1.3 * S, 0.45 * S, 0.3 * S, 1)))


CLUMPS = [(-16.5, 20.8, 3), (-7.0, 21.3, 2), (2.0, 21.5, 3), (13.0, 19.5, 2), (23.5, 14.5, 3), (-27.5, 7.0, 2)]
PALMS = []
k = 0
for cx, cy, n in CLUMPS:
    a0 = rng.uniform(0.0, 2 * math.pi)
    for q in range(n):
        a = a0 + 2 * math.pi * q / n
        px, py = cx + 1.2 * math.cos(a), cy + 1.2 * math.sin(a)
        if math.hypot(px, py) > REACH - 5.0 or sample(IN, px, py) < 1.2:
            continue
        lean = rng.uniform(0.5, 1.0)
        full_palm(px, py, rng.uniform(4.8, 6.6), lean * math.cos(a), lean * math.sin(a), f'palm{k}')
        PALMS.append((px, py))
        k += 1
LANDS = Land(base=lambda x, y: hg(x / S, y / S) * S)


def keep_clear(x, y, r):
    xm, ym, rm = x / S, y / S, r / S
    return (sample(IN, xm, ym) < 2.5 + rm or sample(PD, xm, ym) < 1.3 + rm or (MX0 - 1.0 - rm < xm < MX1 + 1.0 + rm and MY0 - 2.5 - rm < ym < MY1 + 2.0 + rm)
            or (CX0 - 3.5 - rm < xm < CX1 + 3.5 + rm and CY0 - 3.5 - rm < ym < CY1 + 3.5 + rm) or abs(ym - WY - 1.0) < 2.6 + rm
            or (-31.5 - rm < xm < -25.5 + rm and -8.0 - rm < ym < 3.5 + rm) or (-23.0 - rm < xm < -12.0 + rm and 10.5 - rm < ym < 15.0 + rm)
            or any(math.hypot(xm - px, ym - py) < 1.5 for px, py in PALMS))


SCRUB = ('#7f8a4a', '#8e9654', '#727f44')
for k, (cx, cy, r) in enumerate(((-12.0, -21.5, 4.0), (22.0, -18.5, 4.2), (-28.0, -14.0, 3.4), (29.0, 1.5, 3.2))):
    wood(LANDS, (cx * S, cy * S, r * S), kind='broadleaf', size=1.3 * S, density=1.3, cap=80, seed=70 + k, colours=SCRUB, gaps=0.1, avoid=keep_clear)
grass_drifts(LANDS, None, size=0.5 * S, density=1.0, cap=800, seed=53, colours=('#a7a25f', '#b4ab6a', '#98984f'), avoid=keep_clear)

# ------------------------------------------------------------------ visitors on the walks, among the columns, in the citadel
SPOTS = [(-22.0, -17.2), (-12.0, -16.8), (0.0, -17.2), (9.5, -6.0), (9.6, 8.0), (-8.0, -15.9), (-11.5, -2.0), (-4.0, 3.5), (-16.5, -6.0),
         (19.5, -12.0), (19.5, -2.0), (23.5, 0.5), (-8.0, 12.0), (5.0, -17.0)]
K.people([(x, y, PZ if MX0 < x < MX1 and MY0 < y < MY1 else hg(x, y)) for x, y in SPOTS], PL.people_scale(exaggerate=1.5), seed=1010)
K.build({'stone': M['abStone'], 'plat': M['abPlat'], 'col': M['abCol'], 'palm': M['abPalm']}, name='albaleed')

# turned so the sea and the mosque's steps look at the camera
R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('land-of-frankincense-al-baleed')
