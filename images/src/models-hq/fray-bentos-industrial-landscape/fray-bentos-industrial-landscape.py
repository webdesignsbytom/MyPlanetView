# The Fray Bentos Industrial Landscape in the high-quality look (hq.py, parts.py), laid out in metres, drawn
# closer together than it is: the Anglo meat works on the bank of the Uruguay River. The great brick
# block of the cold store facing the river, its bays of windows, loading doors and cornice, the white
# ANGLO letters on their steel frame along its roof; behind it the sheds under saw-tooth roofs; the boiler
# house and its tall brick chimney; the water tower. The long pier on its piles out into the brown river,
# the rails along it, the crane and the shed at its head; the riverside road and the siding. The cattle
# pens with their ramp; a row of the Barrio Anglo's workers' houses in their gardens; the manager's house
# among trees; groups of eucalyptus and planes; visitors.
# The ground is one piece with the base (ground_tile), its colours one picture over the whole tile.
# Run: blender -b --factory-startup -P fray-bentos-industrial-landscape.py -- out.png 1024 out.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
import numpy as np

setup(base=False)
PL = Plan(0.026)
S = PL.S
REACH = PL.reach
rng = random.Random(1865)                      # Liebig's Extract of Meat Company began here in 1865
WZ = -0.3                                      # the river's surface
PLAT = 1.4                                     # the works' ground above it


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


def picture(name, img, sx, sz=None, proj='FLAT', rough=0.85, vary=0.08, bump=0.35):
    """A material showing img (rows bottom up, sRGB): laid flat from above sx metres across (FLAT), or
    wrapped round walls sx metres across and sz high (BOX)."""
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
    mp.inputs['Scale'].default_value = (1.0 / (sx * S), 1.0 / (sx * S), 1.0 / ((sz or sx) * S))
    mp.inputs['Location'].default_value = (0.5, 0.5, 0.0) if proj == 'FLAT' else (0.0, 0.0, 0.0)
    l.new(obj, mp.inputs['Vector'])
    tx = n.new('ShaderNodeTexImage')
    tx.image, tx.projection, tx.projection_blend = im, proj, 0.2
    tx.extension = 'EXTEND' if proj == 'FLAT' else 'REPEAT'
    l.new(mp.outputs['Vector'], tx.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.0 / (3.0 * S)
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


def brickwork(n=512, courses=24):
    """Stretcher bond: every course set over by half a brick, each brick its own shade, sooty in places."""
    U, V = np.meshgrid((np.arange(n) + 0.5) / n, (np.arange(n) + 0.5) / n)
    c = np.floor(V * courses)
    t = U * 16.0 + (c % 2) * 0.5
    k = np.floor(t)
    fu, fv = t - k, V * courses - c
    h = (np.sin(k * 12.9898 + c * 78.233) * 43758.5453) % 1.0
    img = np.empty((n, n, 3))
    img[:] = rgb('#a5513a')
    img *= (0.86 + 0.22 * h)[..., None]
    fill(img, (fu < 0.05) | (fu > 0.95) | (fv < 0.1) | (fv > 0.9), '#c7b49a')
    return img


# ------------------------------------------------------------------ the ground: the river, its bank, the works' yards, roads, gardens
GN, GR = 1001, 59.0
gx = np.linspace(-GR, GR, GN)
X, Y = np.meshgrid(gx, gx)
RR = np.hypot(X, Y)
n1, n2, n3 = fbm(X, Y, 8.0, 21), fbm(X, Y, 2.0, 22), fbm(X, Y, 18.0, 23)
BANKY = -17.0 + 3.0 * np.sin(X / 14.0 + 0.6) + 1.6 * np.sin(X / 6.3) + 2.0 * (fbm(X, 0.37 * X, 9.0, 24) - 0.5)
ABOVE = Y - BANKY                                                                     # metres up the bank from the waterline
LANDH = PLAT * smooth((ABOVE - 0.6) / 7.0) * smooth((REACH - 2.5 - RR) / 6.0)
HG = np.where(ABOVE < 0.0, WZ, WZ + (LANDH - WZ) * smooth(ABOVE / 1.2))
ROADS = [[(-56.0, -3.5), (-20.0, -4.5), (10.0, -3.0), (50.0, -5.0)], [(-30.0, -4.0), (-31.0, 40.0)], [(20.0, -3.6), (21.0, 42.0)]]
RD = np.full(X.shape, 1e9)
for r_ in ROADS:
    RD = np.minimum(RD, poly_dist(X, Y, r_))
RAIL = [(-7.0, -12.0), (-7.0, -3.0), (-4.0, -1.0), (10.0, -0.8)]
RLD = poly_dist(X, Y, RAIL)
YARD = (X > -28.0) & (X < 31.0) & (Y > -1.5) & (Y < 37.0)
PENS = (X > 32.0) & (X < 50.0) & (Y > 0.0) & (Y < 14.0)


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
    img[:] = rgb('#76a04a') * (0.93 + 0.13 * n1)[..., None]                           # grass, its tones shading into each other
    img += (rgb('#8fae58') - rgb('#76a04a')) * (0.6 * smooth((n3 - 0.45) / 0.35))[..., None]
    lawn = img.copy()
    fill(img, (ABOVE >= 0.0) & (ABOVE < 1.6), '#a89a7a')                              # mud and stones at the waterline
    fill(img, (ABOVE >= 0.0) & (ABOVE < 1.6) & (n2 > 0.6), '#8e8169')
    fill(img, YARD, '#b8b2a5')                                                        # the works' concrete yards
    fill(img, YARD & (n2 > 0.66), '#aaa396')
    fill(img, YARD & (n1 < 0.38), '#a39a88')
    fill(img, PENS, '#9c8463')                                                        # the pens' trodden earth
    fill(img, PENS & (n2 > 0.6), '#8d7657')
    fill(img, RD < 3.0, '#7f7c78')                                                    # the roads
    fill(img, (RD < 3.0) & (n2 > 0.7), '#77746f')
    fill(img, (RD >= 3.0) & (RD < 3.5), '#a7a091')
    fill(img, RLD < 1.4, '#857766')                                                   # the siding's ballast
    fill(img, (RLD > 0.45) & (RLD < 0.62), '#4d4842')                                 # its rails
    river = (rgb('#6c8277') * (0.94 + 0.1 * n1)[..., None] + (rgb('#7d8c7c') - rgb('#6c8277')) * smooth((n3 - 0.4) / 0.4)[..., None])
    img[ABOVE < 0.0] = river[ABOVE < 0.0]                                             # the river, brown-green, its tones drifting
    rim = (RR > REACH - 2.6) & (ABOVE >= 0.0)
    img[rim] = lawn[rim]                                                              # only grass or water at the rim
    return img


M['fbGround'] = picture('fbGround', ground_picture(), 2 * GR)
M['fbWater'] = material('fbWater', '#6c8277', 0.45, vary='#7a8a7b', vary_scale=10)
land = ground_tile(lambda x, y: hg(x / S, y / S) * S, [M['fbGround'], M['fbWater']],
                   lambda z, nz, x, y: 1 if z / S < WZ + 0.02 else 0, rings=320, segs=960)
BEFORE = set(bpy.data.objects)

M['fbBrick'] = picture('fbBrick', brickwork(), 3.2, 1.8, proj='BOX', rough=0.85, vary=0.1, bump=0.2)
M['fbStone'] = cavity(material('fbStone', '#d9d1c2', 0.7, vary='#cdc4b3', vary_scale=20), 0.03, 0.55)
M['fbTin'] = material('fbTin', '#868a8c', 0.5, vary='#7a7e80', vary_scale=14, bump=0.05, metallic=0.2)
M['fbRust'] = material('fbRust', '#8c5f43', 0.7, vary='#7d5339', vary_scale=18, bump=0.1)
M['fbSteel'] = material('fbSteel', '#4e5559', 0.5, metallic=0.4)
M['fbWhite'] = material('fbWhite', '#f3f1ea', 0.5)
M['fbHouse'] = material('fbHouse', '#e9e1cf', 0.8, vary='#ddd3bd', vary_scale=20)
M['fbTimber'] = material('fbTimber', '#7a6148', 0.85, vary='#6a523b', vary_scale=30, bump=0.2)
M['fbDark'] = material('fbDark', '#2f2c2a', 0.9)
M['fbHull'] = material('fbHull', '#3c4144', 0.6, vary='#454a4d', vary_scale=12)
M['fbLeaf1'] = material('fbLeaf1', '#4f7d36', 0.85, vary='#5a8a3d', vary_scale=40, bump=0.6, bump_scale=300)
M['fbLeaf2'] = material('fbLeaf2', '#6c9346', 0.85, vary='#779e4e', vary_scale=40, bump=0.6, bump_scale=300)
M['fbEuca'] = material('fbEuca', '#6f8a63', 0.85, vary='#7c9670', vary_scale=40, bump=0.6, bump_scale=300)
K = Kit(PL)
Z0 = PLAT                                                                             # the works stand on the plateau


def facade(x0, x1, y, ny, z0, floors, fh, bay=5.0, seed=0):
    """Windows in bays between brick piers along a wall facing ny: each window's sash white, dark,
    or bricked up, the ground floor with loading doors here and there."""
    r = random.Random(seed)
    n = max(1, int(round((x1 - x0) / bay)))
    w = (x1 - x0) / n
    for i in range(n):
        cx = x0 + w * (i + 0.5)
        K.relief('brick', x0 + w * i, y, 0.0, ny, 0.0, 0.35, [(-0.45, z0), (0.45, z0), (0.45, z0 + floors * fh), (-0.45, z0 + floors * fh)])
        for f in range(floors):
            z = z0 + f * fh
            if f == 0 and r.random() < 0.35:
                K.window(cx, y, z, 2.6, 3.1, 0.0, ny, frame='white', glass='dark', sill=False, bars=False)
                continue
            for u in (-w * 0.22, w * 0.22):
                state = r.random()
                glass = 'brick' if state < 0.12 else ('dark' if state < 0.3 else 'glass')
                K.window(cx + u, y, z + 0.9, 1.15, fh * 0.52, 0.0, ny, frame='white', glass=glass, sill=True, bars=glass == 'glass')


# the cold store, its ANGLO letters
CX0, CX1, CY0, CY1, CH = -26.0, 16.0, 2.0, 16.0, 17.0
K.box('brick', CX0, CY0, CX1, CY1, Z0 - 0.6, CH + Z0)
K.band('stone', [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)], Z0 - 0.6, Z0 + 0.8, 0.15)
K.band('stone', [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)], Z0 + CH - 0.6, Z0 + CH - 0.2, 0.3)
K.band('brick', [(CX0, CY0), (CX1, CY0), (CX1, CY1), (CX0, CY1)], Z0 + CH, Z0 + CH + 1.0, 0.0)
K.box('tin', CX0 + 0.4, CY0 + 0.4, CX1 - 0.4, CY1 - 0.4, Z0 + CH, Z0 + CH + 0.35)
facade(CX0, CX1, CY0, -1.0, Z0 + 0.8, 4, 3.9, seed=1)
for x in (CX0, CX1):
    for j in range(3):
        y = CY0 + 2.6 + 4.4 * j
        for f in range(4):
            K.window(x, y, Z0 + 1.7 + 3.9 * f, 1.15, 2.0, -1.0 if x < 0 else 1.0, 0.0, frame='white', glass='glass' if (j + f) % 3 else 'dark', sill=True)
LX, LZ, LH = -6.0, Z0 + CH + 1.6, 5.2                                                 # the letters' frame
for k in range(7):
    x = LX - 13.0 + 26.0 * k / 6
    K.box('steel', x - 0.12, CY0 + 1.2, x + 0.12, CY0 + 1.45, Z0 + CH + 0.3, LZ + LH + 0.3)
    K.turned_box('steel', x, CY0 + 2.6, 0.18, 3.0, Z0 + CH + 0.3, Z0 + CH + 0.5, 0.0)
K.box('steel', LX - 13.3, CY0 + 1.2, LX + 13.3, CY0 + 1.45, LZ - 0.2, LZ)
K.box('steel', LX - 13.3, CY0 + 1.2, LX + 13.3, CY0 + 1.45, LZ + LH + 0.1, LZ + LH + 0.3)
cu = bpy.data.curves.new('angloLetters', 'FONT')
cu.body = 'ANGLO'
cu.align_x, cu.align_y = 'CENTER', 'BOTTOM'
cu.size = LH * 1.35 * S
cu.space_character = 1.15
cu.extrude = 0.18 * S
letters = bpy.data.objects.new('angloLetters', cu)
bpy.context.scene.collection.objects.link(letters)
letters.data.materials.append(M['fbWhite'])
letters.matrix_world = Matrix.Translation(PL.p(LX, CY0 + 0.95, LZ)) @ Matrix.Rotation(math.radians(90.0), 4, 'X')
# the sheds behind under saw-tooth roofs
SX0, SX1, SY0, SY1, SH = -28.0, 12.0, 16.0, 34.0, 7.5
K.box('brick', SX0, SY0, SX1, SY1, Z0 - 0.5, Z0 + SH)
for j in range(5):
    y0 = SY0 + 0.2 + 3.55 * j
    K.prism_x('tin', SX0 + 0.2, SX1 - 0.2, [(y0, Z0 + SH), (y0 + 3.5, Z0 + SH), (y0 + 3.5, Z0 + SH + 2.4)])
    K.relief('glass', (SX0 + SX1) / 2, y0 + 3.45, 0.0, 1.0, -0.05, 0.05, [(-19.6, Z0 + SH + 0.2), (19.6, Z0 + SH + 0.2), (19.6, Z0 + SH + 2.1), (-19.6, Z0 + SH + 2.1)])
facade(SX0, CX0, SY0 + 0.1, -1.0, Z0 + 0.3, 1, 3.6, bay=4.0, seed=5)
for j in range(4):
    y = SY0 + 3.0 + 4.2 * j
    K.window(SX0, y, Z0 + 1.0, 1.6, 3.0, -1.0, 0.0, frame='white', glass='dark' if j % 2 else 'glass', sill=True)
# the boiler house and its chimney
BX0, BX1, BY0, BY1, BH = 16.0, 30.0, 5.0, 20.0, 10.5
K.box('brick', BX0, BY0, BX1, BY1, Z0 - 0.5, Z0 + BH)
K.band('stone', [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)], Z0 + BH - 0.5, Z0 + BH - 0.1, 0.25)
K.prism_y('tin', BY0 - 0.4, BY1 + 0.4, [(BX0 - 0.4, Z0 + BH), (BX1 + 0.4, Z0 + BH), ((BX0 + BX1) / 2, Z0 + BH + 3.2)])
K.relief('brick', (BX0 + BX1) / 2, BY0, 0.0, -1.0, 0.0, 0.3, [(-7.0, Z0 + BH), (7.0, Z0 + BH), (0.0, Z0 + BH + 3.2)])
for u in (-4.0, 0.0, 4.0):
    K.window((BX0 + BX1) / 2 + u, BY0, Z0 + 2.0, 2.0, 5.5, 0.0, -1.0, shape='arch', frame='white', glass='glass' if u else 'dark', sill=True)
CHX, CHY = 25.0, 23.5
K.box('brick', CHX - 2.6, CHY - 2.6, CHX + 2.6, CHY + 2.6, Z0 - 0.5, Z0 + 4.5)
K.box('stone', CHX - 2.8, CHY - 2.8, CHX + 2.8, CHY + 2.8, Z0 + 4.5, Z0 + 4.9)
lathe('chimney', M['fbBrick'], [(2.1 * S, 0.0), (1.95 * S, 8.0 * S), (1.6 * S, 22.0 * S), (1.45 * S, 27.0 * S), (1.0 * S, 27.0 * S)],
      PL.p(CHX, CHY, Z0 + 4.9).to_tuple(), segs=28)
lathe('chimneyCap', M['fbBrick'], [(1.5 * S, 0.0), (1.85 * S, 0.5 * S), (1.85 * S, 1.3 * S), (1.2 * S, 1.3 * S)], PL.p(CHX, CHY, Z0 + 31.6).to_tuple(), segs=28)
annulus('chimneyBand', M['fbStone'], 1.82 * S, 1.5 * S, PL.p(0, 0, Z0 + 20.0).z, PL.p(0, 0, Z0 + 20.6).z, segs=28, center=PL.xy(CHX, CHY))
cylinder('chimneyMouth', M['fbDark'], 1.15 * S, 0.1 * S, PL.p(CHX, CHY, Z0 + 32.85).to_tuple(), segs=20)
# the water tower
WX, WY = -36.0, 19.0
K.box('brick', WX - 2.2, WY - 2.2, WX + 2.2, WY + 2.2, Z0 - 0.5, Z0 + 13.0)
K.box('stone', WX - 2.5, WY - 2.5, WX + 2.5, WY + 2.5, Z0 + 13.0, Z0 + 13.5)
for f in range(3):
    K.window(WX, WY - 2.2, Z0 + 1.5 + 4.0 * f, 0.9, 2.0, 0.0, -1.0, frame='white', glass='dark', sill=True)
cylinder('waterTank', M['fbRust'], 3.4 * S, 4.2 * S, PL.p(WX, WY, Z0 + 13.5).to_tuple(), segs=32)
lathe('waterTankLid', M['fbRust'], [(3.5 * S, 0.0), (3.0 * S, 0.65 * S), (1.8 * S, 1.05 * S), (0.0, 1.2 * S)], PL.p(WX, WY, Z0 + 17.7).to_tuple(), segs=32, smooth=True)
# the pier, its rails, shed and crane
PY0, PY1, PXL, PXR = -9.0, -47.0, -9.6, -4.4
DZ = 1.0
K.box('timber', PXL, PY1 + 6.0, PXR, PY0, DZ - 0.35, DZ)
K.box('timber', -19.0, PY1, PXR, PY1 + 6.0, DZ - 0.35, DZ)                          # its head
for y in np.arange(PY0 - 2.0, PY1 + 6.0, -4.0):
    for x in (PXL + 0.4, PXR - 0.4):
        cylinder(f'pile{x:.0f}_{y:.0f}', M['fbTimber'], 0.28 * S, (DZ - WZ + 1.0) * S, PL.p(x, y, WZ - 1.0).to_tuple(), segs=8)
for x in np.arange(-18.4, -4.4, 3.4):
    for y in (PY1 + 0.5, PY1 + 5.5):
        cylinder(f'pileHead{x:.0f}_{y:.0f}', M['fbTimber'], 0.3 * S, (DZ - WZ + 1.0) * S, PL.p(x, y, WZ - 1.0).to_tuple(), segs=8)
for x in (-7.75, -6.25):                                                              # the rails out along it
    K.box('steel', x - 0.06, PY1 + 2.5, x + 0.06, PY0 + 3.0, DZ, DZ + 0.12)
for k, (x, y) in enumerate(((-18.2, PY1 + 0.6), (-14.0, PY1 + 0.6), (-4.9, -40.0), (-4.9, -26.0))):   # bollards
    cylinder(f'bollard{k}', M['fbSteel'], 0.22 * S, 0.5 * S, PL.p(x, y, DZ).to_tuple(), segs=10)
K.box('tin', -12.8, PY1 + 1.0, -9.9, PY1 + 5.4, DZ, DZ + 3.2)                          # the shed
K.prism_y('rust', PY1 + 0.6, PY1 + 5.8, [(-13.1, DZ + 3.2), (-9.6, DZ + 3.2), (-11.35, DZ + 4.3)])
K.window(-11.35, PY1 + 1.0, DZ, 1.6, 2.4, 0.0, -1.0, frame='white', glass='dark', sill=False, bars=False)
K.box('rust', -18.2, PY1 + 2.0, -15.8, PY1 + 4.4, DZ, DZ + 1.4)                       # the crane: its base, cab and jib
K.box('rust', -18.6, PY1 + 1.7, -15.4, PY1 + 4.7, DZ + 1.4, DZ + 3.6)
K.box('dark', -18.65, PY1 + 2.3, -16.6, PY1 + 4.1, DZ + 2.3, DZ + 3.3)
K.box('rust', -18.2, PY1 + 3.0, -17.4, PY1 + 3.6, DZ + 3.6, DZ + 4.8)
JIB = PL.p(-1.0, -40.0, DZ + 10.5)
tube('craneJib', M['fbRust'], [PL.p(-16.4, PY1 + 3.2, DZ + 3.0), JIB], 0.32 * S)
tube('craneTie', M['fbSteel'], [PL.p(-17.0, PY1 + 3.2, DZ + 4.6), JIB], 0.06 * S)
tube('craneRope', M['fbSteel'], [JIB, PL.p(-1.0, -40.0, DZ + 4.0)], 0.04 * S)
# a steamer moored alongside the pier, loading
HULL = [(0.5 + 3.3 * math.cos(math.pi * j / 8), -22.5 + 1.2 * math.sin(math.pi * j / 8)) for j in range(9)]
HULL += [(-2.8, -38.0), (-1.8, -41.5), (0.5, -44.0), (2.8, -41.5), (3.8, -38.0)]
HULL = sorted(HULL, key=lambda q: math.atan2(q[1] + 32.0, q[0] - 0.5))
K.solid('hull', HULL, WZ - 0.8, WZ + 2.4)
K.band('rust', HULL, WZ - 0.1, WZ + 0.45, 0.04)
inset = [(0.5 + (x - 0.5) * 0.9, -32.0 + (y + 32.0) * 0.95) for x, y in HULL]
K.solid('timber', inset, WZ + 2.2, WZ + 2.55)
K.box('white', -1.6, -30.5, 2.6, -25.0, WZ + 2.5, WZ + 5.6)                           # the bridge house
K.box('white', -1.1, -29.8, 2.1, -26.6, WZ + 5.6, WZ + 7.4)
K.box('dark', -1.15, -29.85, 2.15, -29.5, WZ + 6.2, WZ + 7.0)
for j in range(4):
    K.window(-1.0 + 1.0 * j, -30.5, WZ + 3.4, 0.5, 0.6, 0.0, -1.0, frame='white', glass='dark', sill=False, bars=False)
cylinder('funnel', M['fbDark'], 0.95 * S, 4.4 * S, PL.p(0.5, -23.6, WZ + 5.4).to_tuple(), segs=20)
annulus('funnelBand', M['fbWhite'], 1.0 * S, 0.9 * S, PL.p(0, 0, WZ + 8.4).z, PL.p(0, 0, WZ + 9.0).z, segs=20, center=PL.xy(0.5, -23.6))
for y in (-37.5, -20.6):                                                              # masts and derricks
    cylinder(f'mast{y:.0f}', M['fbDark'], 0.18 * S, 9.0 * S, PL.p(0.5, y, WZ + 2.5).to_tuple(), segs=10)
    tube(f'derrick{y:.0f}', M['fbDark'], [PL.p(0.5, y, WZ + 3.2), PL.p(-3.5, y + (2.5 if y < -30 else -2.5), WZ + 7.5)], 0.1 * S)
for y0 in (-36.0, -33.0):                                                             # hatches
    K.box('dark', -0.6, y0, 1.6, y0 + 2.0, WZ + 2.5, WZ + 2.9)

# the siding's wagons
for y, col in ((-20.0, 'rust'), (-29.5, 'tin')):                                    # wagons on the pier's rails
    K.turned_box(col, -7.0, y, 2.6, 7.6, DZ + 0.6, DZ + 3.2, 0.0)
    K.turned_box('dark', -7.0, y, 2.0, 7.0, DZ + 0.12, DZ + 0.6, 0.0)

# ------------------------------------------------------------------ the cattle pens and their ramp
PEN_X = [32.0, 37.0, 41.5, 46.0, 50.0]
PEN_Y = [0.0, 5.0, 9.5, 14.0]
RAILS = bmesh.new()


def fence(ax, ay, bx, by):
    L = math.hypot(bx - ax, by - ay)
    n = max(1, int(L / 2.4))
    for j in range(n + 1):
        x, y = ax + (bx - ax) * j / n, ay + (by - ay) * j / n
        if PL.r(x, y) < REACH - 2.0:
            K.box('timber', x - 0.1, y - 0.1, x + 0.1, y + 0.1, hg(x, y) - 0.2, hg(x, y) + 1.5)
    for z in (0.6, 1.0, 1.4):
        p0, p1 = PL.p(ax, ay, hg(ax, ay) + z), PL.p(bx, by, hg(bx, by) + z)
        d = p1 - p0
        rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_cube(RAILS, size=1.0, matrix=Matrix.Translation((p0 + p1) / 2) @ rot @ Matrix.Diagonal((0.08 * S, 0.12 * S, d.length, 1)))


for x in PEN_X:
    fence(x, PEN_Y[0], x, PEN_Y[-1] if x < 48.0 else 9.5)
for y in PEN_Y:
    fence(PEN_X[0], y, 46.0 if y > 10.0 else 50.0, y)
for k in range(6):                                                                    # the ramp from the pens up to the works
    K.box('timber', 30.2 + 0.3 * k, 8.0, 31.9, 10.0, hg(31.0, 9.0) - 0.2, hg(31.0, 9.0) + 0.25 * (6 - k))
finish('penRails', RAILS, M['fbTimber'], smooth_sides=False)

# ------------------------------------------------------------------ the Barrio Anglo's houses and the manager's house
HOUSES = [(-48.0, 2.0, 0.05), (-41.0, 3.5, -0.04), (-48.5, 12.0, 0.02), (-41.5, 12.5, 0.06), (-47.0, 22.0, -0.03), (-40.0, 23.5, 0.03), (-23.0, 41.0, 0.0), (-14.0, 41.5, 0.04)]
for k, (x, y, a) in enumerate(HOUSES):
    if PL.r(x, y) > REACH - 6.5:
        continue
    w, d = rng.uniform(6.0, 7.2), rng.uniform(7.5, 9.0)
    z = min(hg(x + u, y + v) for u in (-w / 2, w / 2) for v in (-d / 2, d / 2)) - 0.3
    K.box('house', x - w / 2, y - d / 2, x + w / 2, y + d / 2, z, z + 3.4)
    K.prism_x('rust' if k % 3 else 'tin', x - w / 2 - 0.4, x + w / 2 + 0.4, [(y - d / 2 - 0.5, z + 3.3), (y + d / 2 + 0.5, z + 3.3), (y, z + 5.4)])
    K.window(x - 1.5, y - d / 2, z + 0.3, 1.0, 2.2, 0.0, -1.0, frame='white', glass='dark', sill=False, bars=False)
    K.window(x + 1.4, y - d / 2, z + 1.0, 1.2, 1.4, 0.0, -1.0, frame='white', glass='glass', sill=True)
    K.box('brick', x + 0.8, y + d / 2 - 1.6, x + 1.6, y + d / 2 - 0.8, z + 3.0, z + 6.2)
MHX, MHY = 36.0, 30.0                                                                 # the manager's house, its veranda
K.box('house', MHX - 7.0, MHY - 5.0, MHX + 7.0, MHY + 5.0, hg(MHX, MHY) - 0.4, hg(MHX, MHY) + 7.0)
K.hip('rust', MHX - 7.0, MHY - 5.0, MHX + 7.0, MHY + 5.0, hg(MHX, MHY) + 7.0, 3.0, 0.6)
K.box('white', MHX - 7.8, MHY - 7.6, MHX + 7.8, MHY - 5.0, hg(MHX, MHY) + 3.3, hg(MHX, MHY) + 3.6)
K.box('white', MHX - 7.8, MHY - 7.6, MHX + 7.8, MHY - 5.0, hg(MHX, MHY) - 0.3, hg(MHX, MHY) + 0.4)
for j in range(7):
    x = MHX - 7.4 + 14.8 * j / 6
    K.box('white', x - 0.14, MHY - 7.4, x + 0.14, MHY - 7.1, hg(MHX, MHY) + 0.4, hg(MHX, MHY) + 3.3)
for u in (-4.5, -1.5, 1.5, 4.5):
    for f, z in enumerate((0.9, 4.3)):
        K.window(MHX + u, MHY - 5.0, hg(MHX, MHY) + z, 1.2, 2.2, 0.0, -1.0, frame='white', glass='glass' if (f + int(u)) % 2 else 'dark', sill=True)

# ------------------------------------------------------------------ trees: eucalyptus and planes in groups
TREES = [(CX0 - 3.0, CY0 - 3.0, 0.0)]
CROWNS = {'fbLeaf1': [], 'fbLeaf2': [], 'fbEuca': []}
BLOCKS = [(CX0 - 1.5, CY0 - 1.5, CX1 + 1.5, SY1 + 1.5), (BX0 - 1.0, BY0 - 1.0, BX1 + 1.0, BY1 + 1.0), (CHX - 4.0, CHY - 4.0, CHX + 4.0, CHY + 4.0),
          (WX - 4.0, WY - 4.0, WX + 4.0, WY + 4.0), (MHX - 9.0, MHY - 9.0, MHX + 9.0, MHY + 6.0), (30.0, -1.0, 51.0, 15.0), (-9.0, -12.0, -3.0, 0.0)]


def free(x, y, cr):
    if PL.r(x, y) > REACH - cr - 1.0 or sample(ABOVE, x, y) < 2.0 or sample(RD, x, y) < cr * 0.6 + 2.5 or sample(RLD, x, y) < cr + 1.0:
        return False
    if any(x0 - cr < x < x1 + cr and y0 - cr < y < y1 + cr for x0, y0, x1, y1 in BLOCKS):
        return False
    if any(abs(x - hx) < 4.5 + cr and abs(y - hy) < 5.5 + cr for hx, hy, _ in HOUSES):
        return False
    return all(math.hypot(x - a, y - b) > 0.6 * (cr + c) for a, b, c in TREES)


def grove(cx, cy, rad, n, cr0, cr1, key, h0, h1, tall=1.0):
    for _ in range(n * 10):
        if n <= 0:
            break
        a, dd = rng.uniform(0, 2 * math.pi), rad * math.sqrt(rng.random())
        x, y, cr = cx + dd * math.cos(a), cy + dd * math.sin(a), rng.uniform(cr0, cr1)
        if not free(x, y, cr):
            continue
        TREES.append((x, y, cr))
        z, h = hg(x, y), rng.uniform(h0, h1)
        K.solid('trunk', [(x + 0.32 * math.cos(math.pi * j / 4), y + 0.32 * math.sin(math.pi * j / 4)) for j in range(8)], z - 0.3, z + h + cr * 0.6)
        b = rng.uniform(0, 2 * math.pi)
        CROWNS[key].append((PL.p(x, y, z + h + cr * 0.8 * tall), cr * S, 0.8 * tall))
        CROWNS[key].append((PL.p(x + 0.45 * cr * math.cos(b), y + 0.45 * cr * math.sin(b), z + h + cr * 1.15 * tall), 0.72 * cr * S, 0.85 * tall))
        CROWNS[key].append((PL.p(x - 0.4 * cr * math.cos(b + 0.9), y - 0.4 * cr * math.sin(b + 0.9), z + h + cr * 0.95 * tall), 0.66 * cr * S, 0.85 * tall))
        n -= 1


for cx, cy, rad, n in ((-38.0, -9.0, 6.0, 4), (-22.0, -9.0, 4.0, 2), (12.0, -9.5, 5.0, 3), (34.0, -10.0, 6.0, 4), (46.0, 24.0, 5.0, 2)):
    grove(cx, cy, rad, n, 2.6, 3.6, 'fbEuca', 6.0, 8.0, tall=1.35)                   # eucalyptus along the bank
for cx, cy, rad, n in ((28.0, 40.0, 6.0, 3), (44.0, 36.0, 4.0, 2), (-34.0, 34.0, 5.0, 3), (-2.0, 42.0, 5.0, 3), (-52.0, -2.0, 3.0, 1), (-36.0, 0.0, 3.0, 2),
                       (-52.0, 16.0, 3.0, 2), (10.0, 40.0, 4.0, 2), (-15.0, 49.0, 3.0, 2)):
    grove(cx, cy, rad, n, 2.8, 3.8, rng.choice(('fbLeaf1', 'fbLeaf2')), 2.8, 4.0)
for key, blobs in CROWNS.items():
    if blobs:
        blob_cloud(key + 'Crowns', M[key], blobs, subdivisions=2)

# ------------------------------------------------------------------ visitors
SPOTS = [(-7.0, -20.0, DZ), (-6.3, -31.0, DZ), (-8.0, -38.0, DZ), (-10.0, -44.0, DZ), (-5.2, -44.5, DZ), (-14.5, -43.0, DZ), (1.0, -34.6, WZ + 2.55), (2.6, -38.0, WZ + 2.55), (-20.0, -2.5, hg(-20.0, -2.5)),
         (-17.0, -6.5, hg(-17.0, -6.5)), (-2.0, -0.5, hg(-2.0, -0.5)), (6.0, -1.0, hg(6.0, -1.0)), (14.0, 0.0, hg(14.0, 0.0)), (-12.0, 0.2, hg(-12.0, 0.2)),
         (19.0, 2.0, hg(19.0, 2.0)), (-30.0, 6.0, hg(-30.0, 6.0)), (-44.0, 7.5, hg(-44.0, 7.5)), (30.0, 22.0, hg(30.0, 22.0)), (36.0, 21.5, hg(36.0, 21.5)),
         (-26.0, -3.0, hg(-26.0, -3.0)), (2.0, -5.5, hg(2.0, -5.5))]
K.people(SPOTS, PL.people_scale(exaggerate=1.5), seed=1865)
K.build({'brick': M['fbBrick'], 'stone': M['fbStone'], 'tin': M['fbTin'], 'rust': M['fbRust'], 'steel': M['fbSteel'], 'white': M['fbWhite'], 'house': M['fbHouse'],
         'timber': M['fbTimber'], 'dark': M['fbDark'], 'glass': M['window'], 'trunk': M['trunk'], 'hull': M['fbHull']}, name='anglo')

# turned so the works' river front looks at the camera
R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('fray-bentos-industrial-landscape')
