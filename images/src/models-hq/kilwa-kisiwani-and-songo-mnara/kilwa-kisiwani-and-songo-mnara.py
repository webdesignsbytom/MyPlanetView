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
SHORE = -19.0 + 2.2 * np.sin(X / 8.0 + 0.4) + 1.2 * np.sin(X / 3.7) + 2.0 * (fbm(X, 0.31 * X, 8.0, 44) - 0.5)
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
