# Kilwa Kisiwani in the high-quality look (hq.py, parts.py), laid out in metres, drawn closer together than
# it is: the Swahili trading city's island on the Indian Ocean. The Great Mosque of coral stone: its old
# northern hall, its walls standing ragged, and the southern extension roofed in rows of small domes and
# vaults on octagonal columns, some fallen in, and the Great Dome at its corner with its ribs. The Gereza
# on the shore, its coral walls and round towers, the gate to the sea. The palace of Husuni Kubwa's courts
# and its octagonal pool. Baobabs, coconut palms and shrubs; the beach, dhows on the water, visitors.
# The ground is one piece with the base (ground_tile), its colours one picture over the whole tile.
# Run: blender -b --factory-startup -P kilwa-kisiwani-and-songo-mnara.py -- out.png 1024 out.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
import numpy as np

setup(base=False)
PL = Plan(0.04)
S = PL.S
REACH = PL.reach
rng = random.Random(1331)                      # Ibn Battuta came to Kilwa in 1331
WZ = -0.3                                      # the sea
TOPH = 1.6                                     # the island's ground above it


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


# ------------------------------------------------------------------ the plan
MQ = (-2.0, 6.0)                               # the Great Mosque: the extension's south-west corner
GZ = (-17.0, -6.5, 7.0)                        # the Gereza: its middle, its half-size
HK = (19.0, -5.0)                              # Husuni Kubwa's pool
GN, GR = 901, 38.5
gx = np.linspace(-GR, GR, GN)
X, Y = np.meshgrid(gx, gx)
RR = np.hypot(X, Y)
n1, n2, n3 = fbm(X, Y, 6.0, 41), fbm(X, Y, 1.6, 42), fbm(X, Y, 14.0, 43)
SHORE = -22.0 + 2.2 * np.sin(X / 8.0 + 0.4) + 1.2 * np.sin(X / 3.7) + 2.0 * (fbm(X, 0.31 * X, 8.0, 44) - 0.5)
UP = Y - SHORE
LANDH = TOPH * smooth((UP - 3.0) / 4.0) * smooth((REACH - 1.5 - RR) / 3.0)
HG = np.where(UP < 0.0, WZ, WZ + (LANDH - WZ) * smooth(UP / 1.5))
POOLR = 3.0                                                                         # the pool's octagon, metres from its middle to a side
OCTD = np.maximum(np.maximum(np.abs(X - HK[0]), np.abs(Y - HK[1])), (np.abs(X - HK[0]) + np.abs(Y - HK[1])) / math.sqrt(2.0))
HG = HG - 1.3 * smooth((POOLR - OCTD) / 0.2)
MOSQ = (X > -2.0) & (X < 18.4) & (Y > 6.0) & (Y < 27.0)
SMALL = (X > -24.0) & (X < -16.4) & (Y > 10.0) & (Y < 17.6)
FORT = (X > -23.3) & (X < -10.7) & (Y > -12.8) & (Y < -0.2)
COURT = (X > 11.3) & (X < 30.7) & (Y > -12.2) & (Y < 3.2)
PATHS = [[(-17.0, 1.0), (-10.0, 3.0), (-3.0, 3.5), (8.0, 1.0), (14.0, -1.0)], [(-6.0, 3.4), (-8.0, 14.0), (-12.0, 26.0)], [(-17.0, 0.5), (-16.0, -1.0)]]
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
    img[:] = rgb('#8ea24f') * (0.93 + 0.13 * n1)[..., None]                           # coarse grass, its tones shading
    img += (rgb('#b1ad6a') - rgb('#8ea24f')) * (0.6 * smooth((n3 - 0.45) / 0.35))[..., None]
    grass = img.copy()
    fill(img, (n2 > 0.66) & (n3 < 0.5), '#b9a880')                                    # sandy soil showing through
    fill(img, PD < 1.1, '#d6c7a0')                                                    # the paths
    fill(img, (UP >= 0.0) & (UP < 4.5), '#e7d9b5')                                    # the beach
    fill(img, (UP >= 0.0) & (UP < 4.5) & (n2 > 0.62), '#ddceaa')
    fill(img, (UP >= 0.0) & (UP < 1.0), '#cdbd97')
    sea = (rgb('#2f8d95') * (0.94 + 0.1 * n1)[..., None] + (rgb('#5bb3ac') - rgb('#2f8d95')) * smooth((UP + 6.0) / 6.0)[..., None])
    img[UP < 0.0] = sea[UP < 0.0]                                                     # the sea, paler over the shallows
    fill(img, MOSQ | SMALL, '#d9d0bb')                                                # lime-plastered floors
    fill(img, (MOSQ | SMALL) & (n2 > 0.6), '#cbc1a9')
    fill(img, (MOSQ | SMALL) & (n2 < 0.25), '#e2dac6')
    fill(img, FORT & (n2 > 0.5), '#c3b78f')                                           # the fort's court, sand through the grass
    fill(img, COURT & (n2 > 0.45), '#cfc29c')                                         # the palace's courts
    fill(img, COURT & (n2 > 0.7), '#c2b48c')
    fill(img, OCTD < POOLR + 0.6, '#ddd3bd')                                          # the pool and its paving
    rim = (RR > REACH - 2.4) & (UP >= 4.5)
    img[rim] = grass[rim]
    return img


IMG = ground_picture()
M['kwGround'] = picture('kwGround', IMG, 2 * GR)
M['kwSea'] = picture('kwSea', IMG, 2 * GR, rough=0.3, vary=0.03, bump=0.05)                  # the same picture, glossy: paler over the shallows
M['kwRock'] = cavity(material('kwRock', '#c9bea6', 0.9, vary='#b8ad94', vary_scale=40, bump=0.8, bump_scale=200), 0.04, 0.5)
land = ground_tile(lambda x, y: hg(x / S, y / S) * S, [M['kwGround'], M['kwSea'], M['kwRock']],
                   lambda z, nz, x, y: 1 if z / S < WZ + 0.02 else (2 if nz < 0.55 else 0), rings=320, segs=960)
BEFORE = set(bpy.data.objects)

M['kwCoral'] = rubble('kwCoral', '#d3cab6', '#b4a993', 0.45, 0.28, S, vary='#c4baa4')             # coral rag in lime mortar
M['kwRender'] = cavity(material('kwRender', '#e6dfcf', 0.85, vary='#d6ceba', vary_scale=25, bump=0.4, bump_scale=200), 0.03, 0.55)
M['kwDark'] = material('kwDark', '#4a4036', 0.9)
M['kwPool'] = material('kwPool', '#5f9c8c', 0.25, vary='#6aa592', vary_scale=8)
M['kwHull'] = material('kwHull', '#6e4b2d', 0.7, vary='#7d5735', vary_scale=30)
M['kwRail'] = material('kwRail', '#a88a5e', 0.7)
M['kwSail'] = material('kwSail', '#efe6cf', 0.8, vary='#e4d9bd', vary_scale=20)
M['kwBaobab'] = cavity(material('kwBaobab', '#8f8170', 0.85, vary='#7f7262', vary_scale=15, bump=0.5, bump_scale=120), 0.04, 0.6)
M['kwLeaf'] = material('kwLeaf', '#5d7f36', 0.85, vary='#6c8e40', vary_scale=40, bump=0.6, bump_scale=300)
M['kwShrub'] = material('kwShrub', '#6e8a3e', 0.9, vary='#5f7a35', vary_scale=40, bump=0.6, bump_scale=300)
M['kwPalm'] = material('kwPalm', '#5f8a36', 0.8, vary='#6f9a40', vary_scale=40, bump=0.4, bump_scale=300)
K = Kit(PL)


def zfoot(x0, y0, x1, y1):
    return min(hg(x, y) for x in (x0, (x0 + x1) / 2, x1) for y in (y0, (y0 + y1) / 2, y1)) - 0.3


def wall(ax, ay, bx, by, zb, h, t=0.75, rag=0.0, seed=0, gaps=(), ext=0.0, role='coral'):
    """A coral wall from (ax, ay) to (bx, by), `ext` metres past each end, h high above zb, its top broken
    down by up to `rag` metres; gaps are (metres along, width) doorways."""
    L = math.hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / L, (by - ay) / L
    wr = random.Random(seed)
    n = max(2, int((L + 2 * ext) / 0.7))
    tops, lvl = [], wr.uniform(-1.0, 1.0)
    for k in range(n + 1):
        lvl = 0.55 * lvl + 0.45 * wr.uniform(-1.0, 1.0)
        tops.append(h - rag * (0.5 + 0.5 * lvl))

    def top(u):
        f = min(max((u + ext) / (L + 2 * ext) * n, 0.0), n - 1e-6)
        i = int(f)
        return tops[i] + (tops[i + 1] - tops[i]) * (f - i)

    cuts = [-ext] + [v for g, w in sorted(gaps) for v in (g - w / 2, g + w / 2)] + [L + ext]
    for s0, s1 in zip(cuts[::2], cuts[1::2]):
        us = [s1] + [(L + 2 * ext) * k / n - ext for k in range(n, -1, -1) if s0 < (L + 2 * ext) * k / n - ext < s1] + [s0]
        K.relief(role, ax, ay, dy, -dx, -t / 2, t / 2, [(s0, zb), (s1, zb)] + [(u, zb + top(u)) for u in us])


def dome(x, y, z, rd, rise, name, ribs=0, mat=None):
    """A low dome, its foot at z (sunk into what it stands on), with ribs when asked."""
    prof = [(rd * math.cos(t * math.pi / 2) ** 0.8, rise * math.sin(t * math.pi / 2)) for t in [k / 10 for k in range(11)]]
    lathe(name, mat or M['kwRender'], [(r * S, zz * S) for r, zz in prof], PL.p(x, y, z), segs=40, smooth=True)
    for k in range(ribs):
        a = 2 * math.pi * k / ribs
        tube(f'{name}Rib{k}', mat or M['kwRender'], [PL.p(x + (r + 0.03) * math.cos(a), y + (r + 0.03) * math.sin(a), z + zz) for r, zz in prof[1:-1]], 0.07 * rd * S)


def arch(ax, ay, bx, by, zr, spring, t=0.55):
    """An arch between two columns, its top at zr, its springing `spring` metres below."""
    L = math.hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / L, (by - ay) / L
    prof = [(0.0, zr), (0.0, zr - spring)] + [(0.25 + (L - 0.5) * k / 10, zr - spring + (spring - 0.2) * math.sin(math.pi * k / 10)) for k in range(11)] + [(L, zr - spring), (L, zr)]
    K.relief('render', ax, ay, dy, -dx, -t / 2, t / 2, prof)


def hall(x0, y0, nx_, ny_, bay, wh, zb, kind, name, t=0.8, rd=1.45, rise=1.25):
    """A roofed hall of nx_ x ny_ square bays: kind(i, j) gives each bay's roof, 'dome', 'flute', 'vault',
    'fallen' (open to the sky, its columns and arches showing) or None (built apart)."""
    x1, y1 = x0 + nx_ * bay, y0 + ny_ * bay
    zr = zb + wh
    wall(x0, y0, x1, y0, zb, wh + 0.8, t, ext=t / 2, seed=1)
    wall(x0, y1, x1, y1, zb, wh + 0.8, t, ext=t / 2, seed=2)
    wall(x0, y0 + t / 2, x0, y1 - t / 2, zb, wh + 0.8, t, seed=3)
    wall(x1, y0 + t / 2, x1, y1 - t / 2, zb, wh + 0.8, t, seed=4)
    posts = set()
    for i in range(nx_):
        for j in range(ny_):
            k = kind(i, j)
            bx0, by0 = x0 + i * bay, y0 + j * bay
            cx, cy = bx0 + bay / 2, by0 + bay / 2
            if k is None:
                continue
            if k == 'fallen':
                for (ax, ay, bx, by, ni, nj) in ((bx0, by0, bx0 + bay, by0, i, j - 1), (bx0, by0 + bay, bx0 + bay, by0 + bay, i, j + 1),
                                                 (bx0, by0, bx0, by0 + bay, i - 1, j), (bx0 + bay, by0, bx0 + bay, by0 + bay, i + 1, j)):
                    if 0 <= ni < nx_ and 0 <= nj < ny_ and kind(ni, nj) is not None:
                        arch(ax, ay, bx, by, zr + 0.3, 1.5)
                        for px, py in ((ax, ay), (bx, by)):
                            if x0 < px < x1 and y0 < py < y1:
                                posts.add((round(px, 2), round(py, 2)))
                continue
            K.box('render', bx0, by0, bx0 + bay, by0 + bay, zr, zr + 0.35)
            if k == 'vault':
                K.prism_x('render', bx0 + 0.15, bx0 + bay - 0.15, [(cy - bay / 2 + 0.15, zr + 0.3)] +
                          [(cy - bay / 2 + 0.15 + (bay - 0.3) * a / 10, zr + 0.35 + 0.33 * bay * math.sin(math.pi * a / 10)) for a in range(11)] + [(cy + bay / 2 - 0.15, zr + 0.3)])
            else:
                dome(cx, cy, zr + 0.3, rd * (1.12 if k == 'flute' else 1.0), rise * (1.25 if k == 'flute' else 1.0), f'{name}Dome{i}{j}', ribs=12 if k == 'flute' else 0)
    for n_, (px, py) in enumerate(sorted(posts)):
        column(f'{name}Col{n_}', M['kwRender'], *PL.xy(px, py), PL.p(0, 0, zb).z, (wh - 1.5 + 0.35) * S, 0.24 * S, segs=8)
    return zr


# ------------------------------------------------------------------ the Great Mosque
BAY = 3.4
EX0, EY0 = MQ
zm = zfoot(EX0 - 0.5, EY0 - 0.5, EX0 + 6 * BAY + 0.5, 27.5)
WH = 4.4
GDOME = {(0, 0), (0, 1), (1, 0), (1, 1)}
FALLEN = {(3, 0), (5, 1), (2, 2), (4, 2)}


def ext_kind(i, j):
    if (i, j) in GDOME:
        return None
    if (i, j) in FALLEN:
        return 'fallen'
    if (i, j) == (4, 0):
        return 'flute'
    return 'dome' if (i + j) % 2 == 0 else 'vault'


zr = hall(EX0, EY0, 6, 3, BAY, WH, zm, ext_kind, 'ext')
K.box('coral', EX0 - 0.45, EY0 - 0.45, EX0 + 2 * BAY + 0.4, EY0 + 2 * BAY + 0.4, zm, zr + 1.6)       # the Great Dome's chamber
dome(EX0 + BAY, EY0 + BAY, zr + 1.55, 3.0, 2.8, 'greatDome', ribs=16)
lathe('greatDomeBand', M['kwRender'], [(3.25 * S, 0.0), (3.25 * S, 0.3 * S), (2.9 * S, 0.3 * S)], PL.p(EX0 + BAY, EY0 + BAY, zr + 1.5), segs=40)
for i in range(2, 6):
    K.opening('dark', EX0 + BAY * (i + 0.5), EY0 - 0.4, zm + 0.3, 1.4, 2.6, 0, -1, 'round', 0.3)
K.opening('dark', EX0 + BAY, EY0 - 0.45, zm + 0.3, 1.7, 3.2, 0, -1, 'round', 0.3)
K.opening('dark', EX0 - 0.4, EY0 + 2.5 * BAY, zm + 0.3, 1.4, 2.6, -1, 0, 'round', 0.3)
K.opening('dark', EX0 - 0.45, EY0 + BAY, zm + 0.3, 1.4, 2.6, -1, 0, 'round', 0.3)
RUBBLE = []
for (i, j) in FALLEN:                                                                       # fallen coral heaped in the open bays
    for _ in range(3):
        x, y = EX0 + BAY * (i + rng.uniform(0.25, 0.75)), EY0 + BAY * (j + rng.uniform(0.25, 0.75))
        RUBBLE.append((PL.p(x, y, hg(x, y)), rng.uniform(0.35, 0.6) * S, 0.5))
# the old prayer hall behind: roofless, its walls standing ragged, rows of columns, the mihrab
NY1 = 27.0
X1 = EX0 + 6 * BAY
wall(EX0, NY1, X1, NY1, zm, 4.0, 0.8, rag=1.8, seed=11, ext=0.4)
wall(EX0, EY0 + 3 * BAY + 0.4, EX0, NY1 - 0.4, zm, 3.9, 0.8, rag=1.9, seed=12, gaps=[(4.5, 1.5)])
wall(X1, EY0 + 3 * BAY + 0.4, X1, NY1 - 0.4, zm, 3.6, 0.8, rag=2.0, seed=13, gaps=[(3.0, 1.5)])
K.solid('coral', [(7.2, NY1 + 0.3), (9.2, NY1 + 0.3), (9.7, NY1 + 1.0), (9.2, NY1 + 1.7), (7.2, NY1 + 1.7), (6.7, NY1 + 1.0)], zm, zm + 3.4)
for r_, y in enumerate((18.9, 21.6, 24.3)):
    for k in range(7):
        x = EX0 + (X1 - EX0) * (k + 0.5) / 7 + rng.uniform(-0.1, 0.1)
        if rng.random() < 0.6:
            column(f'oldCol{r_}{k}', M['kwRender'], *PL.xy(x, y), PL.p(0, 0, zm).z, rng.uniform(3.5, 3.9) * S, 0.24 * S, segs=8)
        else:
            cylinder(f'oldCol{r_}{k}', M['kwRender'], 0.24 * S, rng.uniform(0.9, 2.3) * S, PL.p(x, y, zm), segs=8)
            if rng.random() < 0.5:
                RUBBLE.append((PL.p(x + rng.uniform(-1.0, 1.0), y + rng.uniform(-1.0, 1.0), hg(x, y)), 0.45 * S, 0.5))

# ------------------------------------------------------------------ the Small Domed Mosque
SB = 2.53
zs = zfoot(-24.5, 9.5, -15.9, 18.1)


def small_kind(i, j):
    return 'flute' if (i, j) == (1, 1) else 'dome'


zrs = hall(-24.0, 10.0, 3, 3, SB, 3.4, zs, small_kind, 'small', t=0.7, rd=1.02, rise=0.95)
cylinder('smallFinial', M['kwRender'], 0.2 * S, 0.9 * S, PL.p(-24.0 + 1.5 * SB, 10.0 + 1.5 * SB, zrs + 0.3 + 0.95 * 1.25 - 0.1), segs=8)
for i in range(3):
    K.opening('dark', -24.0 + SB * (i + 0.5), 10.0 - 0.35, zs + 0.3, 1.1, 2.2, 0, -1, 'round', 0.3)

# ------------------------------------------------------------------ the Gereza, the fort on the shore
GX0, GY0, GX1, GY1 = GZ[0] - GZ[2], GZ[1] - GZ[2], GZ[0] + GZ[2], GZ[1] + GZ[2]
zg = zfoot(GX0 - 2.5, GY0 - 2.5, GX1 + 2.5, GY1 + 2.5)
GH = 6.2
wall(GX0, GY0, GX1, GY0, zg, GH, 1.4, seed=21)
wall(GX0, GY1, GX1, GY1, zg, GH, 1.4, seed=22)
wall(GX0, GY0 + 0.7, GX0, GY1 - 0.7, zg, GH, 1.4, seed=23)
wall(GX1, GY0 + 0.7, GX1, GY1 - 0.7, zg, GH, 1.4, seed=24)


def merlon_row(ax, ay, bx, by, z, ox, oy, seed):
    L = math.hypot(bx - ax, by - ay)
    a = math.atan2(by - ay, bx - ax)
    mr = random.Random(seed)
    n = int(L / 1.5)
    for k in range(n):
        if mr.random() < 0.15:
            continue
        t = (k + 0.5) / n
        x, y = ax + (bx - ax) * t + ox, ay + (by - ay) * t + oy
        K.turned_box('coral', x, y, 0.9, 0.5, z - 0.1, z + 0.9, a)
        K.turned_box('render', x, y, 0.55, 0.35, z + 0.85, z + 1.15, a)


merlon_row(GX0 + 2.6, GY0, GZ[0] - 2.9, GY0, zg + GH, 0.0, -0.42, 31)
merlon_row(GZ[0] + 2.9, GY0, GX1 - 2.6, GY0, zg + GH, 0.0, -0.42, 36)
merlon_row(GX0 + 2.6, GY1, GX1 - 2.6, GY1, zg + GH, 0.0, 0.42, 32)
merlon_row(GX0, GY0 + 2.6, GX0, GY1 - 2.6, zg + GH, -0.42, 0.0, 33)
merlon_row(GX1, GY0 + 2.6, GX1, GY1 - 2.6, zg + GH, 0.42, 0.0, 34)
for k, (tx, ty) in enumerate(((GX0, GY0), (GX1, GY0), (GX1, GY1), (GX0, GY1))):            # the round towers
    lathe(f'gTower{k}', M['kwCoral'], [(2.75 * S, 0.0), (2.45 * S, (GH + 1.4) * S), (0.0, (GH + 1.4) * S)], PL.p(tx, ty, zg), segs=36)
    for m in range(9):
        a = 2 * math.pi * (m + 0.3 * k) / 9
        x, y = tx + 2.15 * math.cos(a), ty + 2.15 * math.sin(a)
        K.turned_box('coral', x, y, 0.9, 0.5, zg + GH + 1.3, zg + GH + 2.3, a + math.pi / 2)
        K.turned_box('render', x, y, 0.55, 0.35, zg + GH + 2.25, zg + GH + 2.55, a + math.pi / 2)
K.box('coral', GZ[0] - 2.6, GY0 - 1.2, GZ[0] + 2.6, GY0 + 0.75, zg, zg + GH + 1.0)                      # the gate to the sea
merlon_row(GZ[0] - 2.6, GY0 - 1.2, GZ[0] + 2.6, GY0 - 1.2, zg + GH + 1.0, 0.0, 0.28, 35)
K.opening('dark', GZ[0], GY0 - 1.2, hg(GZ[0], GY0 - 1.6), 2.2, 3.6, 0, -1, 'round', 0.3)
K.opening('dark', GZ[0] - 4.6, GY0 - 0.7, zg + GH - 1.9, 0.5, 1.0, 0, -1, 'rect', 0.3)
K.opening('dark', GZ[0] + 4.6, GY0 - 0.7, zg + GH - 1.9, 0.5, 1.0, 0, -1, 'rect', 0.3)
wall(GX0 + 0.7, GY1 - 4.0, GX1 - 0.7, GY1 - 4.0, zg, 3.6, 0.6, rag=1.4, seed=41, gaps=[(3.0, 1.2), (8.5, 1.2)])   # rooms along the back wall
for k, x in enumerate((GX0 + 4.5, GX0 + 9.0)):
    wall(x, GY1 - 3.7, x, GY1 - 0.7, zg, 3.2, 0.6, rag=1.2, seed=42 + k)

# ------------------------------------------------------------------ Husuni Kubwa: its courts and the octagonal pool
CX0, CY0, CX1, CY1 = 11.0, -12.5, 31.0, 3.5
zh = zfoot(CX0, CY0, CX1, CY1)
wall(CX0, CY0, CX1, CY0, zh, 3.5, 0.7, rag=1.3, seed=51, ext=0.35, gaps=[(5.0, 1.6)])
wall(CX0, CY1, CX1, CY1, zh, 3.7, 0.7, rag=1.4, seed=52, ext=0.35, gaps=[(9.0, 1.4)])
wall(CX0, CY0 + 0.35, CX0, CY1 - 0.35, zh, 3.6, 0.7, rag=1.4, seed=53, gaps=[(9.5, 1.4)])
wall(CX1, CY0 + 0.35, CX1, CY1 - 0.35, zh, 3.3, 0.7, rag=1.2, seed=54)
wall(27.0, CY0 + 0.35, 27.0, CY1 - 0.35, zh, 3.4, 0.7, rag=1.4, seed=55, gaps=[(8.5, 1.3)])
wall(27.35, -4.0, CX1 - 0.35, -4.0, zh, 3.2, 0.7, rag=1.2, seed=56, gaps=[(1.8, 1.1)])
wall(CX0 + 0.35, -0.5, 14.8, -0.5, zh, 2.9, 0.7, rag=1.0, seed=57)
wall(23.2, -0.5, 26.65, -0.5, zh, 3.0, 0.7, rag=1.0, seed=58)
OCT = [(HK[0] + POOLR / math.cos(math.pi / 8) * math.cos(math.pi / 8 + k * math.pi / 4), HK[1] + POOLR / math.cos(math.pi / 8) * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
K.band('render', OCT, TOPH - 0.15, TOPH + 0.22, 0.55)                                        # the pool's coping
OCTW = [(HK[0] + (POOLR - 0.05) / math.cos(math.pi / 8) * math.cos(math.pi / 8 + k * math.pi / 4), HK[1] + (POOLR - 0.05) / math.cos(math.pi / 8) * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
K.solid('pool', OCTW, TOPH - 1.45, TOPH - 0.75)
for k in range(4):                                                                         # steps down into it
    K.box('render', HK[0] - 1.0 - 0.03 * k, HK[1] + POOLR - 0.45 * (k + 1), HK[0] + 1.0 + 0.03 * k, HK[1] + POOLR + 0.1, TOPH - 1.4, TOPH - 0.28 * (k + 1))

# ------------------------------------------------------------------ dhows on the water


def dhow(cx, cy, head, L, B, name, sail=True):
    c, s_ = math.cos(head), math.sin(head)

    def P(u, v, z):                               # u along the hull from its middle, v across it, z above the sea
        return PL.p(cx + c * u - s_ * v, cy + s_ * u + c * v, WZ + z)

    bm = bmesh.new()
    rings, top = [], []
    N = 14
    for k in range(N + 1):
        t = k / N
        u = (t - 0.5) * L
        w = max(B / 2 * math.sin(math.pi * (0.1 + 0.9 * t)) ** 0.6, 0.04)
        zd = 0.75 + 0.8 * t ** 3 + 0.45 * (1 - t) ** 2
        zk = -0.55 * math.sin(math.pi * (0.06 + 0.88 * t)) ** 0.5
        rings.append([bm.verts.new(P(u, v, z)) for v, z in ((-w, zd), (-0.8 * w, 0.05), (0.0, zk), (0.8 * w, 0.05), (w, zd))])
        top.append((u, w, zd))
    for a, b in zip(rings, rings[1:]):
        for j in range(4):
            bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
        bm.faces.new((a[4], b[4], b[0], a[0]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    finish(name + 'Hull', bm, M['kwHull'], smooth_sides=True)
    for side in (-1, 1):
        tube(f'{name}Rail{side}', M['kwRail'], [P(u, side * w, zd + 0.06) for u, w, zd in top], 0.08 * S)
    um = 0.12 * L
    tube(name + 'Mast', M['trunk'], [P(um, 0.0, 0.5), P(um + 0.5, 0.0, 7.6)], 0.12 * S)
    if not sail:
        tube(name + 'Yard', M['trunk'], [P(0.42 * L, 0.0, 1.7), P(-0.4 * L, 0.0, 1.9)], 0.1 * S)
        tube(name + 'Furled', M['kwSail'], [P(0.3 * L, 0.0, 1.95), P(-0.3 * L, 0.0, 2.15)], 0.22 * S)
        return
    T, Pk, C = (0.4 * L, 0.0, 1.8), (-0.32 * L, 0.0, 9.0), (-0.38 * L, 0.0, 1.9)
    tube(name + 'Yard', M['trunk'], [P(0.46 * L, 0.0, 1.5), P(-0.36 * L, 0.0, 9.3)], 0.1 * S)
    bm = bmesh.new()
    n = 10
    vv = {}
    for i in range(n + 1):
        for j in range(n + 1 - i):
            a_, b_ = i / n, j / n
            bulge = 2.0 * max(a_ * b_ * (1.0 - a_ - b_), 0.0) ** (1.0 / 3.0)
            u = T[0] + a_ * (Pk[0] - T[0]) + b_ * (C[0] - T[0])
            z = T[2] + a_ * (Pk[2] - T[2]) + b_ * (C[2] - T[2])
            vv[i, j] = bm.verts.new(P(u, bulge, z))
    for i in range(n):
        for j in range(n - i):
            bm.faces.new((vv[i, j], vv[i + 1, j], vv[i, j + 1]))
            if j < n - i - 1:
                bm.faces.new((vv[i + 1, j], vv[i + 1, j + 1], vv[i, j + 1]))
    finish(name + 'Sail', bm, M['kwSail'], smooth_all=True)


dhow(-8.0, -30.0, 0.12, 11.0, 3.0, 'dhowA')
dhow(15.0, -27.0, 2.6, 9.0, 2.6, 'dhowB', sail=False)

# ------------------------------------------------------------------ baobabs, palms, shrubs
RECTS = [(-3.0, 5.0, 19.5, 28.8), (-25.0, 9.0, -15.4, 18.6), (-27.0, -15.6, -7.0, 3.4), (10.0, -13.5, 32.0, 4.5)]
OCC = []


def free(x, y, r, beach=False):
    if PL.r(x, y) > REACH - r - 1.0 or sample(UP, x, y) < (2.0 if beach else 5.0) or sample(PD, x, y) < 0.5 * r + 1.0:
        return False
    if any(a - 0.6 * r < x < c + 0.6 * r and b - 0.6 * r < y < d + 0.6 * r for a, b, c, d in RECTS):
        return False
    return all(math.hypot(x - a, y - b) > r + c for a, b, c in OCC)


CROWNS = []
for bx, by, h in ((1.0, -10.5, 5.0), (-17.0, 24.5, 5.5), (24.5, 17.0, 5.2), (-31.0, -4.0, 4.6), (6.0, 31.0, 4.4)):
    cr = 3.2
    if not free(bx, by, cr):
        continue
    OCC.append((bx, by, cr))
    z = hg(bx, by) - 0.3
    lathe(f'baobab{len(OCC)}', M['kwBaobab'], [(r * S, zz * S) for r, zz in ((1.3, 0.0), (1.38, 0.5), (1.25, 0.45 * h), (0.95, 0.75 * h), (0.6, h), (0.4, h + 0.25))],
          PL.p(bx, by, z), segs=20, smooth=True, sx=1.0, sy=0.88)
    b0 = rng.uniform(0, 2 * math.pi)
    for k in range(5):
        a = b0 + 2 * math.pi * k / 5 + rng.uniform(-0.3, 0.3)
        reach_, up = rng.uniform(1.8, 2.6), rng.uniform(1.6, 2.4)
        mid = PL.p(bx + 0.5 * reach_ * math.cos(a), by + 0.5 * reach_ * math.sin(a), z + h + 0.4 * up)
        end = (bx + reach_ * math.cos(a), by + reach_ * math.sin(a), z + h + up)
        tube(f'baobab{len(OCC)}b{k}', M['kwBaobab'], [PL.p(bx, by, z + h - 0.3), mid, PL.p(*end)], 0.22 * S)
        CROWNS.append((PL.p(end[0], end[1], end[2] + 0.4), rng.uniform(1.3, 1.7) * S, 0.5))
    CROWNS.append((PL.p(bx, by, z + h + 2.2), 1.9 * S, 0.45))
blob_cloud('baobabCrowns', M['kwLeaf'], CROWNS, subdivisions=2)
for cx, cy, n in ((-30.0, 8.0, 3), (28.0, 10.0, 3), (-5.0, -15.5, 2), (12.5, -16.0, 2), (-29.0, 20.0, 2), (-31.5, -11.0, 1)):   # coconut palms
    for _ in range(n * 12):
        if n <= 0:
            break
        x, y = cx + rng.gauss(0, 2.2), cy + rng.gauss(0, 2.2)
        if free(x, y, 2.4, beach=True):
            OCC.append((x, y, 1.2))
            K.palm(x, y, rng.uniform(7.0, 9.5), z=hg(x, y) - 0.2, name=f'palm{len(OCC)}')
            n -= 1
SHRUBS = []
for cx, cy in ((-8.0, -7.0), (6.0, -6.0), (-30.0, -10.0), (-12.0, 8.0), (22.0, 8.0), (33.0, -2.0), (-6.0, 24.0), (14.0, 31.0), (-24.0, 28.0), (-32.0, 14.0),
               (8.0, -13.5), (-6.5, -12.0), (20.0, 26.0), (28.0, 22.0)):
    for _ in range(rng.randint(4, 7)):
        x, y = cx + rng.gauss(0, 1.4), cy + rng.gauss(0, 1.4)
        r = rng.uniform(0.4, 0.8)
        if free(x, y, r):
            SHRUBS.append((PL.p(x, y, hg(x, y) + 0.2 * r), r * S, 0.7))
blob_cloud('shrubs', M['kwShrub'], SHRUBS, subdivisions=2)
blob_cloud('rubble', M['kwRock'], RUBBLE, subdivisions=2)

# ------------------------------------------------------------------ visitors
SPOTS = [(EX0 + BAY * 3.5, EY0 + BAY * 0.45), (3.0, 20.0), (8.5, 23.0), (13.0, 19.5), (2.0, 3.6), (6.0, 2.9), (-5.0, 4.2), (GZ[0] - 0.6, GY0 - 2.6),
         (GZ[0] + 1.2, GY0 - 3.4), (GZ[0] - 2.0, GZ[1]), (GZ[0] + 3.0, GZ[1] - 1.5), (HK[0], HK[1] + 4.2), (HK[0] + 4.4, HK[1] - 0.5), (14.5, -8.0),
         (-6.0, -21.0), (4.0, -20.5), (25.5, -17.5), (-8.0, 12.0), (-10.5, 21.0), (-20.0, 8.6), (-1.0, -3.0), (9.0, -2.0)]
K.people([(x, y, hg(x, y)) for x, y in SPOTS], PL.people_scale(exaggerate=1.5), seed=1331)
K.build({'coral': M['kwCoral'], 'render': M['kwRender'], 'dark': M['kwDark'], 'pool': M['kwPool'], 'palm': M['kwPalm']}, name='kilwa')

# turned so the shore and the fort look at the camera
R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('kilwa-kisiwani-and-songo-mnara')
