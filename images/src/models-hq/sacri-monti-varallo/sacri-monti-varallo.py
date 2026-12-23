# Sacro Monte di Varallo (the Sacri Monti of Piedmont and Lombardy), in the high-quality look (hq.py, parts.py,
# scenery.py), laid out in metres: the "New Jerusalem" on its mount above the Sesia: at the back the Basilica
# dell'Assunta, its white marble front in two orders with pilasters, scrolls, niches and pediment, the raised crossing
# with its drum, lead dome and lantern, the apse and the bell tower; before it the square between two arcaded palaces,
# its paving and fountain, a balustrade at its front; below, the gardens with the chapels of the life of Christ,
# plastered, with porticoes, under Roman tiles or grey stone slabs, two with little domes, joined by gravel walks
# down to the Golden Gate; woods round the edge, grass in drifts (scenery.py), pilgrims.
# Run: blender -b --factory-startup -P sacri-monti-varallo.py -- out.png 1024 out.blend [samples]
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
rng = random.Random(1068)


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


# ------------------------------------------------------------------ the plan: the basilica at the back, its square between two arcaded palaces, the gardens of chapels in front down to the Golden Gate
FY, NH, B = 12.5, 16.0, 1.2                                  # the basilica's front, its nave's walls' height, its size
WX0, WX1, WY0, WY1 = 16.0, 24.0, -10.0, 22.0                 # the palaces either side of the square (mirrored in x)
GN, GR = 1001, 46.0
gx = np.linspace(-GR, GR, GN)
X, Y = np.meshgrid(gx, gx)
RR = np.hypot(X, Y)
n1, n2, n3, n4, n5 = fbm(X, Y, 9.0, 91), fbm(X, Y, 2.2, 92), fbm(X, Y, 20.0, 93), fbm(X, Y, 5.0, 94), fbm(X, Y, 3.0, 95)
HG = 0.5 * (n1 - 0.5) * smooth((np.hypot(np.maximum(np.abs(X) - 26.0, 0.0), np.maximum(np.maximum(-26.0 - Y, Y - 36.0), 0.0)) - 1.0) / 6.0) * smooth((REACH - 2.5 - RR) / 5.0)
SQUARE = (np.abs(X) < WX0) & (Y > -11.0) & (Y < FY + 0.5)
CHAPELS = [(-9.5, -19.0, 'oct'), (-18.0, -22.0, 'gable'),                                        # in three groups at different distances: before the square's left,
           (11.5, -20.0, 'hip'), (19.0, -26.5, 'oct'),                                           # before its right,
           (29.0, -10.0, 'gable'), (30.5, 0.0, 'oct'), (31.0, 12.0, 'hip')]                     # and out beyond the right palace
PATHS = [[(0.0, -36.0), (0.0, -11.0)], [(0.0, -27.0), (-9.5, -26.5), (-18.0, -29.5)], [(0.0, -27.0), (11.5, -27.5), (19.0, -33.0)],
         [(11.5, -27.5), (23.0, -18.5), (29.0, -18.0)]]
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
    img[:] = rgb('#7ea64b') * (0.93 + 0.12 * n1)[..., None]                           # the mount's lawns and meadows, mottled in three tones
    img += (rgb('#64903f') - img) * (0.75 * smooth((n4 - 0.47) / 0.12))[..., None]
    img += (rgb('#97a95a') - img) * (0.55 * smooth((n5 - 0.58) / 0.1))[..., None]
    rimg = img.copy()
    img[SQUARE] = (rgb('#d4cbb8') * (0.95 + 0.07 * n2)[..., None])[SQUARE]             # the square's stone paving
    fill(img, SQUARE & ((np.abs(X) < 0.5) | (np.abs(Y - 1.0) < 0.5) | (np.abs(np.hypot(X, Y - 1.0) - 6.0) < 0.5)), '#bfb4a0')   # its pattern of darker bands
    fill(img, (PD < 1.3) & (RR < REACH - 2.8), '#d8cbaa')                              # the gravel walks between the chapels
    rim = RR > REACH - 2.6
    img[rim] = rimg[rim]                                                              # only grass at the rim
    return img


IMG = ground_picture()
M['svGround'] = picture('svGround', IMG, 2 * GR)
land = ground_tile(lambda x, y: hg(x / S, y / S) * S, [M['svGround']], lambda z, nz, x, y: 0, rings=300, segs=900)
BEFORE = set(bpy.data.objects)


def canals(mat, axis, period, gap=0.3):
    """Rows of tiles or stone slabs running down a roof's slopes: a dark line between each row and the next, pressed in,
    `period` metres apart across the slope (axis 'X' on a roof whose ridge runs along y, 'Y' on one whose ridge runs along x)."""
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


def roof_mat(name, base, vary, axis, course, row):
    mat = material(name, base, 0.75, vary=vary, vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.3 * S))
    return cavity(canals(banded(mat, 'Z', math.pi / 10.0 / (course * S), strength=0.45), axis, row), 0.02, 0.55)


M['svTileX'] = roof_mat('svTileX', '#a65a3c', '#954f34', 'X', 0.34, 0.48)        # Roman tiles, on roofs whose ridges run along y
M['svTileY'] = roof_mat('svTileY', '#a65a3c', '#954f34', 'Y', 0.34, 0.48)        # and along x
M['svSlabX'] = roof_mat('svSlabX', '#7d7a73', '#706d66', 'X', 0.5, 0.75)         # the Valsesia's grey stone slabs (piode)
M['svSlabY'] = roof_mat('svSlabY', '#7d7a73', '#706d66', 'Y', 0.5, 0.75)
M['svMarble'] = cavity(material('svMarble', '#f2eee6', 0.6, vary='#e7e2d7', vary_scale=30), 0.015, 0.5)
M['svPlaster'] = cavity(material('svPlaster', '#e9d3a6', 0.85, vary='#dfc699', vary_scale=20, bump=0.15, bump_scale=200), 0.015, 0.5)
M['svPlaster2'] = cavity(material('svPlaster2', '#efe2c6', 0.85, vary='#e5d6b7', vary_scale=20, bump=0.15, bump_scale=200), 0.015, 0.5)
M['svTrim'] = cavity(material('svTrim', '#cbc4b4', 0.8, vary='#bdb6a6', vary_scale=30, bump=0.2, bump_scale=200), 0.02, 0.5)
M['svDome'] = material('svDome', '#7f8a86', 0.5, vary='#74807c', vary_scale=20, metallic=0.2)   # the dome's lead
M['svRecess'] = material('svRecess', '#5c5146', 0.9)
K = Kit(PL)

# ------------------------------------------------------------------ the basilica, B times its first size about the middle of its front: its short nave, the white marble front in two
# orders, the raised crossing, the drum and dome with its lantern; the bell tower
def bx(x):
    return x * B


def by(y):
    return FY + (y - FY) * B


K.prism_y('plaster', FY, by(20.3), [(bx(-7.5), -0.3), (bx(7.5), -0.3), (bx(7.5), NH * B), (0.0, (NH + 4.2) * B), (bx(-7.5), NH * B)])
K.prism_y('tileX', by(FY + 0.4), by(20.3), [(bx(-8.2), (NH - 0.05) * B), (bx(8.2), (NH - 0.05) * B), (0.0, (NH + 4.6) * B)])
K.cornice('trim', [(bx(-7.5), FY), (bx(7.5), FY), (bx(7.5), by(20.3)), (bx(-7.5), by(20.3))], NH * B, out=0.5, h=0.8)
K.box('marble', bx(-8.8), by(FY - 1.0), bx(8.8), by(FY + 0.3), -0.3, 10.0 * B)                     # the front: the lower order, full width
K.box('marble', bx(-6.2), by(FY - 0.9), bx(6.2), by(FY + 0.3), 9.9 * B, 20.5 * B)                  # the upper order, narrower, with its scrolls
for sx in (-1, 1):
    K.relief('marble', bx(sx * 6.2), by(FY - 0.45), 0.0, -1.0, -0.4 * B, 0.4 * B,
             [(u * B, z * B) for u, z in ((-sx * 0.3, 9.9), (sx * 2.6, 9.9), (sx * 2.4, 10.8), (sx * 1.2, 11.6), (sx * 0.3, 13.5), (-sx * 0.3, 13.5))])
K.pilasters(bx(-8.4), by(FY - 1.0), bx(8.4), by(FY - 1.0), 3, 0.0, 9.2 * B, w=0.9 * B, out=0.35 * B, role='trim')
K.pilasters(bx(-5.8), by(FY - 0.9), bx(5.8), by(FY - 0.9), 3, 10.6 * B, 19.4 * B, w=0.8 * B, out=0.3 * B, role='trim')
K.cornice('trim', [(bx(-8.8), by(FY - 1.0)), (bx(8.8), by(FY - 1.0)), (bx(8.8), by(FY + 0.3)), (bx(-8.8), by(FY + 0.3))], 10.4 * B, out=0.55, h=0.9)
K.cornice('trim', [(bx(-6.2), by(FY - 0.9)), (bx(6.2), by(FY - 0.9)), (bx(6.2), by(FY + 0.3)), (bx(-6.2), by(FY + 0.3))], 20.4 * B, out=0.5, h=0.8)
K.relief('trim', 0.0, by(FY - 0.9), 0.0, -1.0, -0.2, 0.6, [(bx(-6.6), 20.35 * B), (bx(6.6), 20.35 * B), (0.0, 23.6 * B)])                 # the pediment
K.portal(0.0, by(FY - 1.0), 0.0, 2.8 * B, 5.2 * B, 0.0, -1.0, orders=2, shape='round', frame='trim', inner='recess', door='door', step=0.5)
for sx in (-1, 1):
    K.opening('recess', bx(sx * 5.6), by(FY - 1.0), 2.0 * B, 1.6 * B, 4.0 * B, 0.0, -1.0, 'round', 0.35)            # niches with their statues' shadows
    K.opening('recess', bx(sx * 3.4), by(FY - 0.9), 13.4 * B, 1.3 * B, 3.2 * B, 0.0, -1.0, 'round', 0.35)
K.window(0.0, by(FY - 0.9), 13.0 * B, 2.0 * B, 4.2 * B, 0.0, -1.0, shape='round', frame='trim', glass='glass', sill=True, bars=False, depth=0.3)
CR = [(bx(-7.9), by(20.0)), (bx(7.9), by(20.0)), (bx(7.9), by(31.0)), (bx(-7.9), by(31.0))]
K.box('plaster', bx(-7.9), by(20.0), bx(7.9), by(31.0), -0.3, (NH + 3.0) * B)        # the crossing raised square under the drum
K.cornice('trim', CR, (NH + 3.0) * B, out=0.5, h=0.8)
K.hip('tileY', bx(-7.9), by(20.0), bx(7.9), by(31.0), (NH + 2.95) * B, 1.8, over=0.5)
K.dome(0.0, by(25.5), (NH + 3.6) * B, 5.2 * B, 5.0 * B, M['svDome'], ribs=8, rib_mat=M['svTrim'], drum=4.2 * B, drum_mat=M['svPlaster'], cornice_mat=M['svTrim'],
       drum_windows=8, frame='trim', glass='glass', lantern_mat=M['svMarble'], finial='ball', finial_mat=M['svDome'], name='svDome')
BTX, BTY = 13.4, by(27.0)                                                          # the bell tower beside the crossing
K.box('plaster', BTX - 3.0, BTY - 3.0, BTX + 3.0, BTY + 3.0, -0.3, 29.0)
tw = [(BTX - 3.0, BTY - 3.0), (BTX + 3.0, BTY - 3.0), (BTX + 3.0, BTY + 3.0), (BTX - 3.0, BTY + 3.0)]
K.plinth('trim', tw, h=1.0, out=0.25)
for z in (10.0, 19.5):
    K.string_course('trim', tw, z, out=0.2, h=0.4)
K.cornice('trim', tw, 29.0, out=0.5, h=0.8)
for nx, ny in ((0.0, -1.0), (-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
    K.opening('trim', BTX + nx * 3.0, BTY + ny * 3.0, 22.6, 2.2, 4.4, nx, ny, 'round', 0.3)
    K.opening('dark', BTX + nx * 3.0, BTY + ny * 3.0, 22.9, 1.6, 3.8, nx, ny, 'round', 0.4)
K.hip('slabX', BTX - 3.0, BTY - 3.0, BTX + 3.0, BTY + 3.0, 28.95, 4.8, over=0.5)

# ------------------------------------------------------------------ the square: the two palaces with their arcades below and windows above, the fountain, the balustrade at the front with its steps
for sx in (-1, 1):
    x0, x1 = sorted((sx * WX0, sx * WX1))
    xi = sx * WX0                                                                  # the face looking into the square
    K.box('plaster2', x0, WY0, x1, WY1, -0.3, 10.0)
    K.band('trim', [(x0, WY0), (x1, WY0), (x1, WY1), (x0, WY1)], -0.3, 0.6, 0.2)
    K.string_course('trim', [(x0, WY0), (x1, WY0), (x1, WY1), (x0, WY1)], 5.0, out=0.2, h=0.3)
    K.hip('tileY', x0, WY0, x1, WY1, 9.95, 2.0, over=0.6)
    a, b = ((xi, WY0), (xi, WY1)) if sx < 0 else ((xi, WY1), (xi, WY0))
    K.row('recess', a[0], a[1], b[0], b[1], 10, 0.0, 2.3, 3.9, shape='round', depth=0.4)       # the arcade
    for y in np.linspace(WY0 + 1.6, WY1 - 1.6, 10):
        K.window(xi, y, 6.0, 1.1, 2.0, -sx, 0.0, frame='trim', glass='glass', sill=True, bars=True, depth=0.25)
        K.window(sx * WX1, y, 6.0, 1.1, 2.0, sx, 0.0, frame='trim', glass='glass', sill=True, bars=True, depth=0.25)
    for x in np.linspace(x0 + 1.4, x1 - 1.4, 3):
        K.window(x, WY0, 6.0, 1.1, 2.0, 0.0, -1.0, frame='trim', glass='glass', sill=True, bars=True, depth=0.25)
        K.opening('recess', x, WY0, 0.0, 1.9, 3.4, 0.0, -1.0, 'round', 0.35)
lathe('svFountain', M['svTrim'], [(r * S, zz * S) for r, zz in ((2.6, 0.0), (2.6, 0.7), (2.3, 0.7), (2.3, 0.35), (0.5, 0.35), (0.35, 1.6), (1.2, 1.9), (1.1, 2.1),
                                                                (0.25, 2.2), (0.2, 3.0), (0.0, 3.2))], PL.p(0.0, 1.0, -0.1), segs=32)
lathe('svFountainWater', M['water'], [(2.31 * S, 0.0), (2.31 * S, 0.05 * S), (0.0, 0.05 * S)], PL.p(0.0, 1.0, 0.45), segs=32)
for sx in (-1, 1):
    K.box('trim', sx * 2.4, -11.3, sx * WX0, -10.5, -0.3, 0.9)                    # the balustrade
    K.box('trim', sx * 2.3, -11.45, sx * (WX0 - 0.05), -10.35, 0.85, 1.15)
    for k in range(5):
        x = sx * (3.6 + 2.6 * k)
        K.box('trim', x - 0.3, -11.55, x + 0.3, -10.25, 0.8, 1.3)

# ------------------------------------------------------------------ the chapels in the gardens: plastered, each with its portico of two columns, under tiles or stone slabs; the Golden Gate
def chapel(k, x, y, kind):
    wall = 'plaster' if k % 2 else 'plaster2'
    if kind == 'oct':
        r = 3.0
        octo = [(x + r / math.cos(math.pi / 8) * math.cos(math.pi / 8 + j * math.pi / 4), y + r / math.cos(math.pi / 8) * math.sin(math.pi / 8 + j * math.pi / 4)) for j in range(8)]
        K.solid(wall, octo, -0.3, 5.4)
        K.band('trim', octo, -0.3, 0.5, 0.18)
        K.cornice('trim', octo, 5.4, out=0.35, h=0.5)
        K.dome(x, y, 5.35, 2.7, 2.4, M['svDome'], lantern_mat=M['svTrim'], finial='ball', finial_mat=M['svDome'], name=f'svChapelDome{k}')
        fy = y - r
    else:
        w, d, h = (5.6, 6.6, 5.2) if kind == 'gable' else (6.0, 5.4, 4.8)
        K.box(wall, x - w / 2, y - d / 2, x + w / 2, y + d / 2, -0.3, h)
        K.band('trim', [(x - w / 2, y - d / 2), (x + w / 2, y - d / 2), (x + w / 2, y + d / 2), (x - w / 2, y + d / 2)], -0.3, 0.5, 0.18)
        roof = ('slab' if k % 3 == 0 else 'tile') + ('X' if kind == 'gable' else 'Y')
        if kind == 'gable':
            K.prism_y(wall, y - d / 2 + 0.01, y + d / 2 - 0.01, [(x - w / 2 + 0.01, h - 0.05), (x + w / 2 - 0.01, h - 0.05), (x, h + 2.2)])
            K.prism_y(roof, y - d / 2 - 2.9, y + d / 2 + 0.4, [(x - w / 2 - 0.5, h - 0.1), (x + w / 2 + 0.5, h - 0.1), (x, h + 2.55)])
        else:
            K.hip(roof, x - w / 2, y - d / 2 - 2.5, x + w / 2, y + d / 2, h - 0.05, 2.2, over=0.45)
        fy = y - d / 2
    K.opening('door', x, fy, 0.0, 1.3, 2.5, 0.0, -1.0, 'round', 0.3)
    for sx in (-1, 1):                                                             # the portico's two columns before the door
        cylinder(f'svCol{k}{sx}', M['svTrim'], 0.25 * S, ((4.35 if kind == 'oct' else h) + 0.1) * S, PL.p(x + sx * 1.6, fy - 2.3, -0.1), segs=12)
    if kind == 'oct':
        K.box('trim', x - 2.1, fy - 2.7, x + 2.1, fy + 0.4, 4.3, 4.65)
        K.prism_x('slabX', x - 2.5, x + 2.5, [(fy - 3.0, 4.6), (fy + 0.6, 4.6), (fy + 0.6, 5.6)])


for k, (x, y, kind) in enumerate(CHAPELS):
    chapel(k, x, y, kind)
K.prism_y('marble', -31.0, -29.6, [(-4.2, -0.3), (-1.7, -0.3), (-1.7, 3.2)] + [(1.7 * math.cos(a), 3.2 + 1.7 * math.sin(a)) for a in np.linspace(math.pi, 0.0, 13)][1:-1]
          + [(1.7, 3.2), (1.7, -0.3), (4.2, -0.3), (4.2, 6.6), (-4.2, 6.6)])      # the Golden Gate at the foot of the walk
K.cornice('trim', [(-4.2, -31.0), (4.2, -31.0), (4.2, -29.6), (-4.2, -29.6)], 6.9, out=0.35, h=0.7)
K.relief('trim', 0.0, -31.0, 0.0, -1.0, -0.2, 0.5, [(-4.4, 6.85), (4.4, 6.85), (0.0, 8.4)])

# ------------------------------------------------------------------ the mount's woods round the edge, groves between the chapels, the grass in drifts (scenery.py); visitors
LANDS = Land(base=lambda x, y: hg(x / S, y / S) * S)


def keep_clear(x, y, r):
    xm, ym, rm = x / S, y / S, r / S
    if -WX1 - 1.5 - rm < xm < WX1 + 1.5 + rm and -12.5 - rm < ym < WY1 + 1.5 + rm:
        return True
    if -12.0 - rm < xm < 17.5 + rm and WY1 - rm < ym < by(31.0) + 6.5 + rm:
        return True
    if -5.0 - rm < xm < 5.0 + rm and -32.0 - rm < ym < -28.5 + rm:
        return True
    return sample(PD, xm, ym) < 1.6 + rm or any(math.hypot(xm - cx, ym - (cy - 1.5)) < 5.6 + rm for cx, cy, _ in CHAPELS)


WOODS = ('#3d6a2d', '#4a7533', '#355f2a', '#5a7d36')
for k, (cx, cy, r) in enumerate(((-26.0, -30.0, 6.0), (26.0, -24.0, 4.5), (-33.0, -4.0, 8.0), (-31.0, 12.0, 8.0), (-25.0, 28.0, 8.0), (27.0, 26.0, 7.0),
                                 (-14.0, 31.0, 6.0))):
    wood(LANDS, (cx * S, cy * S, r * S), kind='broadleaf', size=1.8 * S, density=1.5, cap=120, seed=20 + k, colours=WOODS, gaps=0.06, edge=0.2, avoid=keep_clear)
grass_drifts(LANDS, None, size=0.5 * S, density=1.5, cap=1500, seed=29, colours=('#7a9e44', '#8eaa52', '#6a8f3d'), avoid=keep_clear)
SPOTS = [(0.0, -33.5), (-1.0, -24.0), (4.0, -19.0), (-9.5, -26.5), (-21.5, -15.5), (16.0, -20.0), (24.0, -13.5), (-4.0, -5.0), (5.0, -2.5), (3.5, 6.5), (-6.0, 8.0),
         (-1.5, 8.6), (9.0, -7.0), (-11.0, 3.0), (12.0, 10.0)]
K.people([(x, y, 0.0) for x, y in SPOTS], PL.people_scale(exaggerate=1.5), seed=1068)
K.build({'plaster': M['svPlaster'], 'plaster2': M['svPlaster2'], 'marble': M['svMarble'], 'trim': M['svTrim'], 'recess': M['svRecess'], 'glass': M['glass'],
         'door': M['door'], 'dark': M['shadow'], 'tileX': M['svTileX'], 'tileY': M['svTileY'], 'slabX': M['svSlabX'], 'slabY': M['svSlabY']}, name='varallo')

# turned so the basilica's front and the square look at the camera
R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('sacri-monti-varallo')
