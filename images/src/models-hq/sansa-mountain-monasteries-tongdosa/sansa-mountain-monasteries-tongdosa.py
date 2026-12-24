# Tongdosa (the Sansa mountain monasteries), in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres:
# the temple of the Buddha's relics below Yeongchwisan, its axis climbing from the front through the Gate of the Four
# Heavenly Kings, the lower court with its three-storey stone pagoda, its halls and the bell pavilion with the great
# bell, the Gate of Non-duality, the middle court's stone lantern and side halls, to the great hall (Daeungjeon) on
# its high podium, which holds no statue and looks onto the Diamond Precepts Platform behind it: two stone tiers, a
# fence, the bell-shaped stupa. Dark pillars, lattice doors, green-painted brackets, grey tiled hip-and-gable roofs;
# the precinct's side walls; pine woods on the hills round it (scenery.py), grass, visitors.
# Run: blender -b --factory-startup -P sansa-mountain-monasteries-tongdosa.py -- out.png 1024 out.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood, grass_drifts, Land
import numpy as np

setup(base=False)
PL = Plan(0.041)
S = PL.S
REACH = PL.reach
rng = random.Random(1562)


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


# ------------------------------------------------------------------ the plan: the gates and courts climbing the axis from the front, the main hall at the back, the relic platform behind it
PX0, PX1, PY0, PY1 = -20.5, 20.5, -25.0, 18.0               # the precinct inside its side walls
GN, GR = 1001, 40.0
gx = np.linspace(-GR, GR, GN)
X, Y = np.meshgrid(gx, gx)
RR = np.hypot(X, Y)
n1, n2, n3, n4, n5 = fbm(X, Y, 9.0, 71), fbm(X, Y, 2.2, 72), fbm(X, Y, 20.0, 73), fbm(X, Y, 5.0, 74), fbm(X, Y, 3.0, 75)
BD = np.maximum(np.maximum(np.maximum(PX0 - 2.0 - X, X - PX1 - 2.0), np.maximum(PY0 - 5.5 - Y, Y - 30.0)), 0.0)
FAR = smooth((BD - 1.0) / 6.0)
HG = FAR * (0.8 * (n1 - 0.5) + 6.0 * smooth((Y - 26.0) / 7.0) + 2.4 * smooth((np.abs(X) - 24.0) / 6.0)) * smooth((REACH - 2.5 - RR) / 5.0)
COURT = (X > PX0) & (X < PX1) & (Y > PY0 - 5.0) & (Y < 29.5)
PATHS = [[(0.0, -33.0), (0.0, 5.0)], [(0.0, 5.0), (-8.0, 18.0)], [(-6.0, -6.5), (-12.5, -6.5)], [(6.0, -6.5), (12.5, -6.5)]]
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
    img[:] = rgb('#7fa64c') * (0.93 + 0.12 * n1)[..., None]                           # the hill's grass, mottled in three tones
    img += (rgb('#62893d') - img) * (0.75 * smooth((n4 - 0.47) / 0.12))[..., None]
    img += (rgb('#9aa95a') - img) * (0.6 * smooth((n5 - 0.58) / 0.1))[..., None]
    rimg = img.copy()
    img[COURT] = (rgb('#d9cfba') * (0.95 + 0.07 * n2)[..., None])[COURT]               # the courts' raked sand
    img += (rgb('#cbbfa6') - img) * (0.4 * smooth((n3 - 0.55) / 0.15) * COURT)[..., None]
    fill(img, (PD < 1.3) & (RR < REACH - 2.8), '#c3bdb2')                              # the granite walks
    rim = RR > REACH - 2.6
    img[rim] = rimg[rim]                                                              # only grass at the rim
    return img


IMG = ground_picture()
M['tdGround'] = picture('tdGround', IMG, 2 * GR)
land = ground_tile(lambda x, y: hg(x / S, y / S) * S, [M['tdGround']], lambda z, nz, x, y: 0, rings=300, segs=900)
BEFORE = set(bpy.data.objects)

M['tdTile'] = banded(material('tdTile', '#4d5257', 0.5, vary='#454a4e', vary_scale=40), 'Z', math.pi / 10.0 / (0.3 * S), strength=0.4)   # the grey roof tiles
M['tdCol'] = material('tdCol', '#6d4632', 0.65, vary='#623e2c', vary_scale=40)                  # the pillars' dark lacquer
M['tdGreen'] = material('tdGreen', '#3f7a68', 0.6, vary='#4a8a72', vary_scale=60)              # the painted brackets under the eaves
M['tdWall'] = cavity(material('tdWall', '#efe9dc', 0.8, vary='#e5dfd1', vary_scale=20), 0.015, 0.5)
M['tdLatt'] = banded(material('tdLatt', '#a07a4e', 0.7, vary='#93704a', vary_scale=30), 'X', math.pi / 10.0 / (0.25 * S), strength=0.5)   # the lattice doors
M['tdStone'] = cavity(material('tdStone', '#c9c2b4', 0.8, vary='#b8b0a1', vary_scale=20, bump=0.25, bump_scale=200), 0.02, 0.5)
M['tdGranite'] = cavity(material('tdGranite', '#dcd7cc', 0.75, vary='#cec8bb', vary_scale=30, bump=0.2, bump_scale=200), 0.02, 0.5)
M['tdBronze'] = material('tdBronze', '#5b5a42', 0.45, metallic=0.6)
K = Kit(PL)


def stairs(cx, w, y_front, z_top, n, depth=0.42):
    """Steps up the front of a podium to z_top, each its own width so no two faces meet flush."""
    rise = z_top / n
    for k in range(n):
        K.box('stone', cx - w / 2 - 0.01 * k, y_front - depth * (n - k), cx + w / 2 + 0.01 * k, y_front + 0.3 + 0.05 * k, -0.3 - 0.02 * k, rise * (k + 1))


def hall(name, cx, cy, w, d, zp, h, bx, by, doors=True, gable=0.55, over=2.0, rise=None, steps=True):
    """A hall on its stone podium zp high: dark pillars bx by by bays, lattice doors across the front and white walls round
    the rest, the green painted bracket band, and its hip-and-gable roof of grey tiles."""
    K.box('stone', cx - w / 2 - 1.1, cy - d / 2 - 1.1, cx + w / 2 + 1.1, cy + d / 2 + 1.1, -0.3, zp)
    if steps and zp > 0.4:
        stairs(cx, min(w * 0.4, 5.0), cy - d / 2 - 1.1, zp, max(2, int(zp / 0.3)))
    cols = [(cx - w / 2 + w * k / bx, y) for k in range(bx + 1) for y in (cy - d / 2, cy + d / 2)]
    cols += [(x, cy - d / 2 + d * k / by) for k in range(1, by) for x in (cx - w / 2, cx + w / 2)]
    for k, (x, y) in enumerate(cols):
        cylinder(f'{name}Col{k}', M['tdCol'], 0.3 * S, (h + 0.1) * S, PL.p(x, y, zp - 0.05), segs=10)
    K.box('wall', cx - w / 2 + 0.12, cy - d / 2 + 0.6, cx + w / 2 - 0.12, cy + d / 2 - 0.12, zp - 0.05, zp + h - 0.05)
    if doors:
        K.box('latt', cx - w / 2 + 0.16, cy - d / 2 + 0.16, cx + w / 2 - 0.16, cy - d / 2 + 0.62, zp - 0.04, zp + h * 0.86)
    K.box('green', cx - w / 2 - 0.35, cy - d / 2 - 0.35, cx + w / 2 + 0.35, cy + d / 2 + 0.35, zp + h, zp + h + 0.75)
    W, D = w + 2 * over, d + 2 * over
    K.east_roof(f'{name}Roof', M['tdTile'], cx, cy, zp + h + 0.72, W, D, max(W - D * 1.05, W * 0.3), rise or D * 0.36, 0.9, curve=1.2, gable=gable,
                gable_mat=M['tdGreen'])


def pagoda(name, x, y, k=1.0):
    """A three-storey stone pagoda: its two-tier base, each storey's body and its thin roof slab."""
    K.box('granite', x - 2.3 * k, y - 2.3 * k, x + 2.3 * k, y + 2.3 * k, -0.3, 0.9 * k)
    K.box('granite', x - 1.75 * k, y - 1.75 * k, x + 1.75 * k, y + 1.75 * k, 0.85 * k, 1.9 * k)
    z = 1.85 * k
    for b, hh in ((1.2, 1.5), (0.95, 0.75), (0.8, 0.65)):
        K.box('granite', x - b * k, y - b * k, x + b * k, y + b * k, z, z + hh * k)
        K.box('granite', x - (b + 0.75) * k, y - (b + 0.75) * k, x + (b + 0.75) * k, y + (b + 0.75) * k, z + hh * k - 0.02, z + (hh + 0.32) * k)
        z += (hh + 0.32) * k
    lathe(f'{name}Finial', M['tdGranite'], [(r * k * S, zz * k * S) for r, zz in ((0.35, 0.0), (0.3, 0.5), (0.45, 0.8), (0.12, 1.1), (0.3, 1.5), (0.1, 1.9), (0.0, 2.5))],
          PL.p(x, y, z - 0.02), segs=12, smooth=True)


# ------------------------------------------------------------------ the Gate of the Four Heavenly Kings, the lower court (the stone pagoda, the halls, the bell pavilion), the Gate of Non-duality
hall('gateKings', 0.0, -25.0, 9.0, 4.6, 0.5, 3.6, 3, 1, doors=False)
K.opening('dark', 0.0, -27.3, 0.5, 2.4, 3.0, 0.0, -1.0, 'rect', 0.3)
pagoda('lowPagoda', -4.3, -12.5)
hall('yaksa', -13.0, -18.5, 8.0, 5.5, 0.8, 3.5, 3, 2)
hall('yeongsan', -13.0, -8.8, 8.0, 5.0, 0.8, 3.5, 3, 2)
hall('hwaeom', 13.0, -8.8, 8.0, 5.0, 0.8, 3.5, 3, 2)
BX, BY = 13.0, -18.5                                                               # the bell pavilion: open below, the great bell in the floor above
K.box('stone', BX - 4.0, BY - 3.7, BX + 4.0, BY + 3.7, -0.3, 0.5)
for k, (x, y) in enumerate((BX + sx * 3.0, BY + sy * 2.7) for sx in (-1, 0, 1) for sy in (-1, 1)):
    cylinder(f'bellCol{k}', M['tdCol'], 0.3 * S, 5.6 * S, PL.p(x, y, 0.45), segs=10)
K.box('latt', BX - 3.4, BY - 3.1, BX + 3.4, BY + 3.1, 2.6, 2.9)
lathe('bell', M['tdBronze'], [(r * S, zz * S) for r, zz in ((1.0, 0.0), (0.95, 0.3), (0.8, 1.2), (0.75, 1.7), (0.4, 1.9), (0.0, 2.0))], PL.p(BX, BY, 2.95), segs=24, smooth=True)
K.box('green', BX - 3.35, BY - 3.05, BX + 3.35, BY + 3.05, 6.0, 6.7)
K.east_roof('bellRoof', M['tdTile'], BX, BY, 6.68, 10.4, 9.8, 3.0, 3.4, 0.9, curve=1.2, gable=0.55, gable_mat=M['tdGreen'])
hall('gateNonduality', 0.0, -3.0, 8.5, 4.2, 0.7, 3.6, 3, 1, doors=False)
K.opening('dark', 0.0, -5.1, 0.7, 2.3, 3.0, 0.0, -1.0, 'rect', 0.3)

# ------------------------------------------------------------------ the middle court's small pagoda and side halls; the upper court: the great hall, the relic platform behind it, the judgement hall
hall('gwaneum', -14.0, 0.5, 7.0, 5.0, 0.9, 3.4, 3, 2)
hall('yonghwa', 14.0, 0.5, 7.0, 5.0, 0.9, 3.4, 3, 2)
pagoda('upPagoda', 6.2, 2.2, k=0.7)
hall('daeung', 0.0, 12.0, 18.0, 12.0, 2.4, 6.0, 5, 3, over=2.6)                  # the great hall: no statue inside, it looks onto the relics
hall('myeongbu', 15.0, 22.5, 7.0, 5.0, 0.9, 3.4, 3, 2, over=1.6)
GX, GY = -13.5, 24.0                                                               # the Diamond Precepts Platform: two stone tiers, its fence, the bell-shaped stupa
K.box('granite', GX - 4.6, GY - 4.6, GX + 4.6, GY + 4.6, -0.3, 0.9)
K.box('granite', GX - 3.3, GY - 3.3, GX + 3.3, GY + 3.3, 0.85, 1.8)
for k in range(24):
    side, t = divmod(k, 6)
    u = -4.15 + 8.3 * (t + 0.5) / 6
    x, y = ((GX + u, GY - 4.15), (GX + 4.15, GY + u), (GX - u, GY + 4.15), (GX - 4.15, GY - u))[side]
    if side == 0 and t in (2, 3):
        continue                                                                   # the fence's opening to the front
    K.box('granite', x - 0.18, y - 0.18, x + 0.18, y + 0.18, 0.85, 1.95)
lathe('stupa', M['tdGranite'], [(r * S, zz * S) for r, zz in ((2.0, 0.0), (2.0, 0.45), (1.7, 0.55), (1.7, 0.9), (1.85, 1.4), (1.7, 2.3), (1.2, 3.0), (0.45, 3.35), (0.35, 3.7),
                                                             (0.5, 3.9), (0.18, 4.15), (0.26, 4.6), (0.0, 5.0))], PL.p(GX, GY, 1.75), segs=32, smooth=True)

# ------------------------------------------------------------------ the precinct's side walls of stone under a tiled coping; the pine woods round it to the rim, the grass in drifts and tufts (scenery.py); visitors
for x in (PX0, PX1):
    for y0, y1 in ((PY0 - 1.0, -6.0), (-3.5, PY1)):
        K.box('stone', x - 0.35, y0, x + 0.35, y1, -0.3, 1.0)
        K.box('wall', x - 0.3, y0 + 0.05, x + 0.3, y1 - 0.05, 0.95, 1.9)
        K.prism_y('tile', y0 - 0.2, y1 + 0.2, [(x - 0.7, 1.85), (x + 0.7, 1.85), (x, 2.45)])
LANDS = Land(base=lambda x, y: hg(x / S, y / S) * S)


def keep_clear(x, y, r):
    xm, ym, rm = x / S, y / S, r / S
    return (PX0 - 2.0 - rm < xm < PX1 + 2.0 + rm and PY0 - 6.0 - rm < ym < 29.5 + rm) or sample(PD, xm, ym) < 1.6 + rm


PINE = ('#2f5a33', '#3b683d', '#46753f', '#35603a')
for k, (cx, cy, r) in enumerate(((-29.0, 16.0, 9.0), (-31.0, -2.0, 8.0), (-28.0, -19.0, 8.0), (29.0, 16.0, 9.0), (31.0, -2.0, 8.0), (28.0, -19.0, 8.0),
                                 (-6.0, 33.0, 6.0), (8.0, 33.0, 6.0))):
    wood(LANDS, (cx * S, cy * S, r * S), kind='broadleaf', size=1.9 * S, density=1.5, cap=160, seed=80 + k, colours=PINE, gaps=0.05, edge=0.2, avoid=keep_clear)
grass_drifts(LANDS, None, size=0.5 * S, density=1.6, cap=1600, seed=57, colours=('#7a9e44', '#8eaa52', '#6a8f3d'), avoid=keep_clear)
FRONT = [(-36.0 * S, -37.0 * S), (36.0 * S, -37.0 * S), (36.0 * S, -24.0 * S), (-36.0 * S, -24.0 * S)]
grass_drifts(LANDS, FRONT, size=0.7 * S, density=1.6, cap=500, seed=59, colours=('#88a64c', '#a0ad5c', '#74943f'), avoid=keep_clear)
for k, cx in enumerate((-22.0, 22.0)):                                            # the lawn's front corners, thick with tufts
    grass_drifts(LANDS, (cx * S, -27.0 * S, 8.0 * S), size=0.65 * S, density=2.2, cap=320, seed=61 + k, colours=('#86a44a', '#9eab5a', '#71913e'), avoid=keep_clear)
SPOTS = [(0.0, -31.5), (0.6, -20.0), (-4.0, -16.5), (4.5, -15.0), (-6.5, -7.0), (7.0, -6.0), (-1.0, 0.8), (3.0, 3.5), (-3.5, 3.8), (-11.0, 17.5), (-13.5, 18.6),
         (11.0, 15.0), (2.0, -21.2)]
K.people([(x, y, 0.0) for x, y in SPOTS], PL.people_scale(exaggerate=1.5), seed=1562)
K.build({'stone': M['tdStone'], 'granite': M['tdGranite'], 'wall': M['tdWall'], 'latt': M['tdLatt'], 'green': M['tdGreen'], 'tile': M['tdTile'], 'dark': M['shadow']},
        name='tongdosa')
for ob in bpy.data.objects:                                                       # the roofs' tiled planes shaded flat, so they read as facets
    if ob.type == 'MESH' and ob.name.endswith('Roof'):
        for poly in ob.data.polygons:
            poly.use_smooth = False

# turned so the gates and the great hall's front look at the camera
R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('sansa-mountain-monasteries-tongdosa')
