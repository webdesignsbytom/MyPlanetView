# San Millan de Yuso (with Suso up the valley), in the high-quality look (hq.py, parts.py, scenery.py), laid out in
# metres: the great monastery of honey sandstone in the valley of the Cardenas, "the Escorial of La Rioja": its church
# along the front with buttresses, tall round-headed windows, its south door and five-sided apse under the tiled roof;
# its tower at the west end, square with string courses and corner balls, an octagonal belfry and a lead cupola with a
# lantern; behind, the cloister block's wings in three storeys round two courts with arcades and galleries, lawns
# and fountains; the gravel forecourt to the west; meadows, joined groves on the slopes (scenery.py), visitors.
# Run: blender -b --factory-startup -P san-millan-yuso-and-suso.py -- out.png 1024 out.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood, grass_drifts, Land
import numpy as np

setup(base=False)
PL = Plan(0.036)
S = PL.S
REACH = PL.reach
rng = random.Random(805)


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


# ------------------------------------------------------------------ the plan: the church along the front, its tower at the west end, the two cloisters behind, the forecourt to the west
CH0, CY0, CH1, CY1, CHH = -16.0, -15.0, 20.0, -2.0, 15.0     # the church: its walls and their height
TX0, TY0, TX1, TY1 = -23.3, -15.3, -15.8, -7.8               # the tower
KY1, WH = 22.0, 12.0                                         # the cloister block's back and its wings' height
WINGS = [(-15.9, -8.0), (2.0, 9.0), (18.0, 25.9)]            # the west, middle and east wings (x0, x1) between the church and the north wing
COURTS = [(-8.0, 2.0), (9.0, 18.0)]                          # the two cloisters' courts (x0, x1), y from CY1 to 14
NY0 = 14.0                                                   # the north wing, y from NY0 to KY1
GN, GR = 1001, 46.0
gx = np.linspace(-GR, GR, GN)
X, Y = np.meshgrid(gx, gx)
RR = np.hypot(X, Y)
n1, n2, n3, n4 = fbm(X, Y, 9.0, 61), fbm(X, Y, 2.2, 62), fbm(X, Y, 20.0, 63), fbm(X, Y, 5.0, 64)
BD = np.maximum(np.maximum(np.maximum(-27.0 - X, X - 28.0), np.maximum(-17.0 - Y, Y - 24.0)), 0.0)   # how far out from the monastery and its forecourt
FAR = smooth((BD - 3.0) / 8.0)
HG = FAR * (1.1 * (n1 - 0.5) + 2.6 * smooth((Y - 26.0) / 9.0) + 1.2 * smooth((X - 30.0) / 7.0)) * smooth((REACH - 2.5 - RR) / 6.0)
PATHS = [[(-27.0, -28.0), (-30.0, -18.0), (-30.0, -6.0)], [(-30.0, -18.0), (-6.0, -21.0), (14.0, -20.5), (31.0, -14.0)]]
PD = np.full(X.shape, 1e9)
for p in PATHS:
    PD = np.minimum(PD, poly_dist(X, Y, p))
FORE = (X > -34.0) & (X < -23.3) & (Y > -14.0) & (Y < 12.0)                                     # the gravel forecourt before the west door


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
    img[:] = rgb('#86ad52') * (0.93 + 0.12 * n1)[..., None]                           # the valley's meadows, mottled in two greens
    img += (rgb('#6a9443') - img) * (0.75 * smooth((n4 - 0.47) / 0.12))[..., None]
    img += (rgb('#9dba5e') - img) * (0.45 * smooth((n3 - 0.55) / 0.15))[..., None]
    img += (rgb('#71964a') - img) * (0.4 * smooth((n2 - 0.6) / 0.15))[..., None]
    rimg = img.copy()
    fill(img, (PD < 1.5) & (RR < REACH - 2.8), '#d6c8a7')                              # the lanes
    img[FORE] = (rgb('#7aa94b') * (0.95 + 0.08 * n2)[..., None])[FORE]                 # the forecourt's lawn, its walk to the west front
    fill(img, FORE & (np.abs(Y + 4.0) < 1.4), '#ddd1b6')
    fill(img, (X > -24.0) & (X < 27.0) & (Y > -17.0) & (Y < 23.5) & (PD > 1.5), '#cfc2a2')   # gravel round the walls
    for x0, x1 in COURTS:                                                             # the cloisters' lawns, their walks and their fountains
        court = (X > x0) & (X < x1) & (Y > CY1) & (Y < NY0)
        img[court] = (rgb('#69a347') * (0.95 + 0.08 * n2)[..., None])[court]
        cx, cy = (x0 + x1) / 2, (CY1 + NY0) / 2
        fill(img, court & ((np.abs(X - cx) < 0.8) | (np.abs(Y - cy) < 0.8) | (np.abs(X - x0) < 1.6) | (np.abs(X - x1) < 1.6)
                           | (np.abs(Y - CY1) < 1.6) | (np.abs(Y - NY0) < 1.6) | (np.hypot(X - cx, Y - cy) < 2.4)), '#e0d5bd')
    rim = RR > REACH - 2.6
    img[rim] = rimg[rim]                                                              # only grass at the rim
    return img


IMG = ground_picture()
M['smGround'] = picture('smGround', IMG, 2 * GR)
land = ground_tile(lambda x, y: hg(x / S, y / S) * S, [M['smGround']], lambda z, nz, x, y: 0, rings=300, segs=900)
BEFORE = set(bpy.data.objects)

M['smStone'] = ashlar('smStone', '#cfae78', '#a88d62', '#c4a26c', 0.7, 0.3, S)            # the honey-coloured sandstone of La Rioja
M['smTrim'] = material('smTrim', '#e1c996', 0.75, vary='#d6bc86', vary_scale=30, bump=0.2, bump_scale=120)


def canals(mat, axis, period, gap=0.32):
    """The rows of curved Spanish tiles running down a roof's slopes: a dark line between each row and the next,
    pressed in, the rows `period` metres apart across the slope (axis 'X' for a roof whose ridge runs along x)."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    coord = n.new('ShaderNodeTexCoord')
    wave = n.new('ShaderNodeTexWave')
    wave.wave_type, wave.bands_direction, wave.wave_profile = 'BANDS', axis, 'SAW'
    wave.inputs['Scale'].default_value = math.pi / 10.0 / (period * S)
    l.new(coord.outputs['Object'], wave.inputs['Vector'])
    edge = n.new('ShaderNodeMath')
    edge.operation = 'GREATER_THAN'
    edge.inputs[1].default_value = 0.82
    l.new(wave.outputs['Fac'], edge.inputs[0])
    dark = n.new('ShaderNodeMath')
    dark.operation = 'MULTIPLY'
    dark.inputs[1].default_value = gap
    l.new(edge.outputs['Value'], dark.inputs[0])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs['B'].default_value = (0.0, 0.0, 0.0, 1.0)
    if bsdf.inputs['Base Color'].links:
        l.new(bsdf.inputs['Base Color'].links[0].from_socket, mix.inputs['A'])
    else:
        mix.inputs['A'].default_value = bsdf.inputs['Base Color'].default_value
    l.new(dark.outputs['Value'], mix.inputs['Factor'])
    l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.45
    bump.inputs['Distance'].default_value = 0.002
    l.new(wave.outputs['Fac'], bump.inputs['Height'])
    if bsdf.inputs['Normal'].links:
        l.new(bsdf.inputs['Normal'].links[0].from_socket, bump.inputs['Normal'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def roof_tiles(name, axis):
    mat = material(name, '#a8593a', 0.75, vary='#974e33', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.3 * S))
    return cavity(canals(banded(mat, 'Z', math.pi / 10.0 / (0.34 * S), strength=0.45), axis, 0.48), 0.02, 0.55)


M['smRoof'] = roof_tiles('smRoof', 'X')                                               # ridges along x: the church, the north wing
M['smRoofY'] = roof_tiles('smRoofY', 'Y')                                             # ridges along y: the side wings; and the apse
M['smRidge'] = material('smRidge', '#8f4a30', 0.8, vary='#80422b', vary_scale=20)
M['smDome'] = material('smDome', '#76726c', 0.55, vary='#6b675f', vary_scale=20, metallic=0.2)   # the tower's cupola in lead
M['smRecess'] = material('smRecess', '#6b5843', 0.9)
K = Kit(PL)

# ------------------------------------------------------------------ the church: its walls with the west gable, buttresses and high windows, the south door, the five-sided apse, the tiled roof
mid = (CY0 + CY1) / 2
church = [(CH0, CY0), (CH1, CY0), (CH1, CY1), (CH0, CY1)]
K.prism_x('stone', CH0, CH1, [(CY0, -0.3), (CY1, -0.3), (CY1, CHH), (mid, CHH + 4.6), (CY0, CHH)])
K.plinth('trim', church, h=0.9, out=0.25)
K.cornice('trim', church, CHH, out=0.6, h=0.9)
K.prism_x('roof', CH0 - 0.6, CH1 + 0.4, [(CY0 - 0.7, CHH - 0.05), (CY1 + 0.7, CHH - 0.05), (mid, CHH + 5.0)])
K.prism_x('ridge', CH0 - 0.65, CH1 + 0.45, [(mid - 0.28, CHH + 4.7), (mid + 0.28, CHH + 4.7), (mid + 0.28, CHH + 5.1), (mid, CHH + 5.25), (mid - 0.28, CHH + 5.1)])
for x in (-10.0, -4.0, 2.0, 8.0, 14.0):
    K.buttress(x, CY0, 0.0, -1.0, 1.4, 1.7, CHH - 1.2, steps=2, role='stone')
for x in (-13.0, -1.0, 5.0, 11.0, 17.0):
    K.window(x, CY0, 8.0, 1.8, 4.2, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)
K.portal(-7.0, CY0, 0.0, 2.6, 4.6, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='recess', door='door', step=0.4)
K.relief('trim', -7.0, CY0, 0.0, -1.0, -0.2, 0.5, [(-2.6, 6.6), (2.6, 6.6), (2.6, 7.2), (0.0, 8.6), (-2.6, 7.2)])   # the door's pediment
K.window(-7.0, CY0, 9.6, 1.4, 2.6, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=False, bars=False, depth=0.3)
K.apse(CH1, mid, 5.0, CHH - 2.0, 4.0, 0.0, wall='stone', roof='roofY', trim='trim', recess='recess', sides=5, windows=(-36.0, 0.0, 36.0), window_w=1.3, window_h=3.6)
K.window(CH0, -4.9, 8.0, 1.6, 3.6, -1.0, 0.0, shape='round', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)

# ------------------------------------------------------------------ the tower: its square shaft with string courses and windows, its corner balls, the octagonal belfry, the lead cupola and lantern
TCX, TCY = (TX0 + TX1) / 2, (TY0 + TY1) / 2
tower = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
K.box('stone', TX0, TY0, TX1, TY1, -0.3, 24.0)
K.plinth('trim', tower, h=1.0, out=0.3)
for z in (8.6, 16.6):
    K.string_course('trim', tower, z, out=0.2, h=0.4)
K.cornice('trim', tower, 24.0, out=0.55, h=0.9)
for z in (10.6, 18.6):
    K.window(TCX, TY0, z, 1.0, 2.0, 0.0, -1.0, shape='round', frame='trim', glass='dark', sill=True, bars=False, depth=0.3)
    K.window(TX0, TCY, z, 1.0, 2.0, -1.0, 0.0, shape='round', frame='trim', glass='dark', sill=True, bars=False, depth=0.3)
for x, y in tower:
    K.blob('trim', x + 0.35 * (1 if x < TCX else -1), y + 0.35 * (1 if y < TCY else -1), 24.55, 0.5)
OA = 3.1                                                                           # the belfry's half-width, its faces square to the shaft's
octo = [(TCX + OA / math.cos(math.pi / 8) * math.cos(math.pi / 8 + k * math.pi / 4), TCY + OA / math.cos(math.pi / 8) * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
K.solid('stone', octo, 23.95, 29.6)
K.cornice('trim', octo, 29.6, out=0.45, h=0.7)
for k in range(8):
    a = k * math.pi / 4
    c, s_ = math.cos(a), math.sin(a)
    if k % 2 == 0:
        K.opening('trim', TCX + OA * c, TCY + OA * s_, 24.75, 1.9, 3.6, c, s_, 'round', 0.3)
        K.opening('dark', TCX + OA * c, TCY + OA * s_, 25.0, 1.4, 3.1, c, s_, 'round', 0.4)
    else:
        K.opening('trim', TCX + OA * c, TCY + OA * s_, 26.0, 0.9, 1.3, c, s_, 'round', 0.3)
K.dome(TCX, TCY, 29.6, 2.9, 2.9, M['smDome'], ribs=8, rib_mat=M['smTrim'], lantern_mat=M['smTrim'], finial='ball', finial_mat=M['smDome'], name='smCupola')

# ------------------------------------------------------------------ the cloister block: the north wing with its gables, the west, middle and east wings, the courts' arcades in two storeys
K.prism_x('stone', CH0, 26.0, [(NY0, -0.3), (KY1, -0.3), (KY1, WH), ((NY0 + KY1) / 2, WH + 3.6), (NY0, WH)])
K.prism_x('roof', CH0 - 0.5, 26.5, [(NY0 - 0.5, WH - 0.05), (KY1 + 0.5, WH - 0.05), ((NY0 + KY1) / 2, WH + 4.0)])
NM = (NY0 + KY1) / 2
K.prism_x('ridge', CH0 - 0.55, 26.55, [(NM - 0.28, WH + 3.7), (NM + 0.28, WH + 3.7), (NM + 0.28, WH + 4.1), (NM, WH + 4.25), (NM - 0.28, WH + 4.1)])
K.band('trim', [(CH0, NY0), (26.0, NY0), (26.0, KY1), (CH0, KY1)], -0.3, 0.8, 0.22)
for k, (x0, x1) in enumerate(WINGS):
    K.box('stone', x0, CY1 - 0.2, x1, NY0 + 0.2, -0.3, WH)
    rise = 3.4 if x1 - x0 > 7.5 else 3.0
    K.prism_y('roofY', CY1 - 0.6, (NY0 + KY1) / 2, [(x0 - 0.5, WH - 0.05 - 0.05 * k), (x1 + 0.5, WH - 0.05 - 0.05 * k), ((x0 + x1) / 2, WH + rise)])
    xm = (x0 + x1) / 2
    K.prism_y('ridge', CY1 - 0.6, NY0 + 3.2, [(xm - 0.26, WH + rise - 0.3), (xm + 0.26, WH + rise - 0.3), (xm + 0.26, WH + rise + 0.1), (xm, WH + rise + 0.24), (xm - 0.26, WH + rise + 0.1)])
    K.band('trim', [(x0, CY1 - 0.2), (x1, CY1 - 0.2), (x1, NY0 + 0.2), (x0, NY0 + 0.2)], -0.3, 0.8 - 0.04 * (k + 1), 0.22)
for f in range(3):                                                                 # the windows looking out, in three storeys
    z = 1.2 + 4.0 * f
    for y in (0.6, 3.6, 6.6, 9.6, 12.4):
        K.window(WINGS[0][0], y, z, 1.0, 1.7, -1.0, 0.0, frame='trim', glass='glass', sill=True, bars=True, depth=0.25)
        K.window(WINGS[2][1], y, z, 1.0, 1.7, 1.0, 0.0, frame='trim', glass='glass', sill=True, bars=True, depth=0.25)
    for y in (16.0, 20.0):
        K.window(CH0, y, z, 1.0, 1.7, -1.0, 0.0, frame='trim', glass='glass', sill=True, bars=True, depth=0.25)
        K.window(26.0, y, z, 1.0, 1.7, 1.0, 0.0, frame='trim', glass='glass', sill=True, bars=True, depth=0.25)
for x0, x1 in COURTS:                                                              # each court's four faces: a round-arched arcade, a gallery above, windows on top
    faces = [((x0, CY1), (x0, NY0)), ((x0, NY0), (x1, NY0)), ((x1, NY0), (x1, CY1)), ((x1, CY1), (x0, CY1))]
    for k, ((ax, ay), (bx, by)) in enumerate(faces):
        L = math.hypot(bx - ax, by - ay)
        n = max(2, int(L / 3.0))
        K.row('recess', ax, ay, bx, by, n, 0.0, 2.1, 3.3, shape='round', depth=0.35)
        K.row('recess', ax, ay, bx, by, n, 4.4, 1.7, 2.5, shape='round', depth=0.3)
        if k < 3:
            K.row('glass', ax, ay, bx, by, n, 8.6, 1.0, 1.5, shape='rect', depth=0.25)
    cx, cy = (x0 + x1) / 2, (CY1 + NY0) / 2
    lathe(f'smFountain{x0}', M['smTrim'], [(1.6 * S, 0.0), (1.6 * S, 0.6 * S), (1.35 * S, 0.6 * S), (1.35 * S, 0.3 * S), (0.4 * S, 0.3 * S), (0.3 * S, 1.6 * S),
                                         (0.7 * S, 1.8 * S), (0.0, 1.9 * S)], PL.p(cx, cy, -0.1), segs=24)
    lathe(f'smFountainWater{x0}', M['water'], [(1.36 * S, 0.0), (1.36 * S, 0.05 * S), (0.0, 0.05 * S)], PL.p(cx, cy, 0.4), segs=24)

# ------------------------------------------------------------------ the valley round it: joined groves on the slopes behind and at the sides, the meadows' grass (scenery.py), visitors
LANDS = Land(base=lambda x, y: hg(x / S, y / S) * S)


def keep_clear(x, y, r):
    xm, ym, rm = x / S, y / S, r / S
    return ((-26.0 - rm < xm < 29.0 + rm and -18.5 - rm < ym < 25.0 + rm) or (-35.5 - rm < xm < -22.0 + rm and -15.5 - rm < ym < 13.5 + rm)
            or sample(PD, xm, ym) < 1.8 + rm)


for k, (cx, cy, r) in enumerate(((-27.0, 27.0, 9.0), (6.0, 33.0, 8.0), (29.0, 25.0, 8.0), (35.0, 3.0, 6.0), (37.0, -12.0, 4.5), (-37.0, 18.0, 5.0))):
    wood(LANDS, (cx * S, cy * S, r * S), kind='broadleaf', size=2.0 * S, density=1.3, cap=120, seed=40 + k, gaps=0.1, edge=0.25, avoid=keep_clear)
def keep_walks(x, y, r):
    xm, ym, rm = x / S, y / S, r / S
    return sample(PD, xm, ym) < 1.6 + rm or abs(ym + 4.0) < 1.6 + rm or xm > -24.5 - rm


for k, xr in enumerate((-32.8, -26.2)):                                           # the forecourt's two rows of trees, either side of the walk
    wood(LANDS, [(xr * S - 1.2 * S, -12.0 * S), (xr * S + 1.2 * S, -12.0 * S), (xr * S + 1.2 * S, 10.0 * S), (xr * S - 1.2 * S, 10.0 * S)], kind='broadleaf',
         size=1.5 * S, density=1.6, cap=14, seed=60 + k, gaps=0.0, edge=0.1, avoid=keep_walks)
grass_drifts(LANDS, None, size=0.5 * S, density=1.1, cap=1200, seed=47, colours=('#7f9e45', '#93ad55', '#6f8f3e'), avoid=keep_clear)
SPOTS = [(-30.0, -8.0), (-28.0, 2.0), (-30.2, 6.0), (-29.5, -12.0), (-12.0, -21.0), (4.0, -20.8), (20.0, -18.8), (-7.0, -17.2), (-5.5, -16.8),
         (-3.0, 2.0), (-5.0, 10.0), (13.0, 4.0), (15.5, 11.0)]
K.people([(x, y, 0.0) for x, y in SPOTS], PL.people_scale(exaggerate=1.5), seed=1035)
K.build({'stone': M['smStone'], 'trim': M['smTrim'], 'roof': M['smRoof'], 'roofY': M['smRoofY'], 'ridge': M['smRidge'], 'recess': M['smRecess'], 'glass': M['glass'], 'door': M['door'], 'dark': M['shadow']},
        name='sanmillan')

# turned so the church's south side and the tower look at the camera
R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('san-millan-yuso-and-suso')
