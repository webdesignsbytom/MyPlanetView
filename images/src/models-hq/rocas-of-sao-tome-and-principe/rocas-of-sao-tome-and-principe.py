# The roças of Sao Tome and Principe in the high-quality look (hq.py, parts.py, scenery.py), laid out in
# metres and drawn closer together than they stand: a plantation estate in the forest. The roça's great
# hospital on its stone podium: the tall central pavilion with its loggia and pediment, the long wings,
# hipped tiled roofs, the grand stair climbing to the podium and the two flights up to the loggia. The
# avenue of royal palms leading to it, the concrete drying yards with cocoa beans spread out, the
# drying house with its brick chimney, the workers' rows (sanzalas) under rusty iron, the administrator's
# house with its veranda, the chapel. The forest round it (scenery.py's wood); people.
# Run: blender -b --factory-startup -P rocas-of-sao-tome-and-principe.py -- out.png 1024 out.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood
import numpy as np

setup(base=False)
PL = Plan(0.033)
S = PL.S
REACH = PL.reach
rng = random.Random(1975)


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
POD = (-24.0, 12.0, 24.0, 32.0)                # the hospital's stone podium
PZ = 2.4
PAV = (-7.0, 14.0, 7.0, 30.0)                  # its central pavilion
WINGS = [(-22.0, 18.0, -7.0, 30.0), (7.0, 18.0, 22.0, 30.0)]
YARDS = [(-27.0, -24.0, -9.0, -4.0), (9.0, -24.0, 27.0, -4.0)]     # the drying yards
FACT = (27.0, 0.0, 38.0, 11.0)                 # the drying house
CHIM = (32.5, 13.5)
SANZ = [(-38.0, -8.0, -28.0, -3.5), (-38.0, 4.5, -28.0, 9.0)]
ADMIN = (-26.0, -34.0, -15.0, -26.0)
CHAPEL = (16.0, -36.0, 23.0, -28.0)
GN, GR = 1001, 46.5
gx = np.linspace(-GR, GR, GN)
X, Y = np.meshgrid(gx, gx)
RR = np.hypot(X, Y)
n1, n2, n3 = fbm(X, Y, 7.0, 81), fbm(X, Y, 1.8, 82), fbm(X, Y, 16.0, 83)
PATHS = [[(-9.0, -14.0), (-20.0, -18.0), (-24.0, -25.0)], [(9.0, -14.0), (20.0, -27.0)], [(-9.0, 0.0), (-27.0, 0.5), (-33.0, 0.5)], [(9.0, 1.0), (27.0, 4.0)],
         [(-24.0, 6.0), (-30.0, 2.0)]]
PD = np.full(X.shape, 1e9)
for p in PATHS:
    PD = np.minimum(PD, poly_dist(X, Y, p))


def sample(grid, x, y):
    fx = min(max((x + GR) / (2 * GR) * (GN - 1), 0.0), GN - 1.001)
    fy = min(max((y + GR) / (2 * GR) * (GN - 1), 0.0), GN - 1.001)
    i, j = int(fx), int(fy)
    tx, ty = fx - i, fy - j
    return (grid[j, i] * (1 - tx) + grid[j, i + 1] * tx) * (1 - ty) + (grid[j + 1, i] * (1 - tx) + grid[j + 1, i + 1] * tx) * ty


def inside(rect, m=0.0):
    a, b, c, d = rect
    return (X > a - m) & (X < c + m) & (Y > b - m) & (Y < d + m)


def ground_picture():
    img = np.empty((GN, GN, 3))
    img[:] = rgb('#76a046') * (0.92 + 0.13 * n1)[..., None]                           # the lawns and pasture, their tones shading
    img += (rgb('#86ad52') - rgb('#76a046')) * (0.6 * smooth((n3 - 0.45) / 0.35))[..., None]
    img += (rgb('#5f8d3c') - rgb('#76a046')) * (0.5 * smooth((0.4 - n3) / 0.3))[..., None]
    grass = img.copy()
    earth = rgb('#b88d62') * (0.93 + 0.1 * n2)[..., None]
    road = (np.abs(X) < 4.2) & (Y < 5.0) & (Y > -REACH)
    road |= PD < 1.2
    img[road] = earth[road]                                                           # the red-earth avenue and tracks
    gravel = rgb('#cbbf9f') * (0.94 + 0.08 * n2)[..., None]
    yard = inside((-26.0, 4.0, 26.0, 13.0)) | inside(FACT, 1.5) | inside(ADMIN, 1.5) | inside(CHAPEL, 1.5)
    for r in SANZ:
        yard |= inside(r, 1.5)
    img[yard] = gravel[yard]
    rim = RR > REACH - 2.6
    img[rim] = grass[rim]                                                             # only grass at the rim
    return img


M['rcGround'] = picture('rcGround', ground_picture(), 2 * GR)
land = ground_tile(lambda x, y: 0.0, [M['rcGround']], lambda z, nz, x, y: 0, rings=320, segs=960)
BEFORE = set(bpy.data.objects)

M['rcWall'] = cavity(material('rcWall', '#e9d28d', 0.85, vary='#dcc480', vary_scale=18, bump=0.25, bump_scale=150), 0.04, 0.62)    # faded yellow lime
M['rcTrim'] = cavity(material('rcTrim', '#f2eee4', 0.75, vary='#e6e1d5', vary_scale=20), 0.03, 0.62)
M['rcStone'] = cavity(material('rcStone', '#9c968a', 0.9, vary='#8c867b', vary_scale=30, bump=0.5, bump_scale=200), 0.04, 0.55)
M['rcRoofX'] = banded(material('rcRoofX', '#b4613d', 0.8, vary='#a25635', vary_scale=40), 'X', 50.0, 0.3)
M['rcRoofY'] = banded(material('rcRoofY', '#b4613d', 0.8, vary='#a25635', vary_scale=40), 'Y', 50.0, 0.3)
M['rcIronX'] = banded(material('rcIronX', '#9a5b3e', 0.6, vary='#86503a', vary_scale=30, metallic=0.2), 'X', 90.0, 0.45)       # rusty corrugated iron
M['rcIronY'] = banded(material('rcIronY', '#9a5b3e', 0.6, vary='#86503a', vary_scale=30, metallic=0.2), 'Y', 90.0, 0.45)
M['rcGlass'] = material('rcGlass', '#4d5a5e', 0.3)
M['rcDark'] = material('rcDark', '#47413a', 0.85)
M['rcDoor'] = material('rcDoor', '#5e7f5a', 0.6)
M['rcConcrete'] = cavity(material('rcConcrete', '#cfcabd', 0.9, vary='#c2bdaf', vary_scale=25, bump=0.3, bump_scale=200), 0.03, 0.6)
M['rcBeans'] = material('rcBeans', '#7a4e33', 0.9, vary='#6a422b', vary_scale=300, bump=0.6, bump_scale=900)
M['rcBrick'] = cavity(material('rcBrick', '#a86c50', 0.85, vary='#97604a', vary_scale=40, bump=0.3, bump_scale=300), 0.04, 0.6)
M['rcOchre'] = cavity(material('rcOchre', '#d7b98a', 0.85, vary='#ccad7e', vary_scale=20), 0.04, 0.62)
M['rcFaded'] = cavity(material('rcFaded', '#cdbda3', 0.85, vary='#c1b096', vary_scale=20), 0.04, 0.62)
M['rcPalm'] = material('rcPalm', '#5a8a36', 0.8, vary='#6a9840', vary_scale=40, bump=0.4, bump_scale=300)
K = Kit(PL)


def front_windows(x0, x1, y, z, n, w, h, shape='rect', frame='trim'):
    for k in range(n):
        K.window(x0 + (x1 - x0) * (k + 0.5) / n, y, z, w, h, 0, -1, shape=shape, frame=frame, glass='glass', depth=0.25)


def side_windows(x, y0, y1, z, n, w, h, nx):
    for k in range(n):
        K.window(x, y0 + (y1 - y0) * (k + 0.5) / n, z, w, h, nx, 0, frame='trim', glass='glass', depth=0.25)


# ------------------------------------------------------------------ the hospital
px0, py0, px1, py1 = POD
K.box('stone', px0, py0, px1, py1, -0.3, PZ)
K.band('trim', [(px0, py0), (px1, py0), (px1, py1), (px0, py1)], PZ - 0.25, PZ + 0.05, 0.15)
for k in range(10):                                                              # the podium's cellar openings
    x = px0 + 2.4 + k * 4.8
    if abs(x) > 5.5:
        K.opening('dark', x, py0, 0.3, 1.0, 1.4, 0, -1, 'round', 0.3)
FL = 4.3                                                                         # a storey
for (x0, y0, x1, y1) in WINGS:
    top = PZ + 2 * FL
    K.box('wall', x0, y0, x1, y1, PZ - 0.1, top)
    out = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.band('trim', out, PZ + FL - 0.2, PZ + FL + 0.2, 0.15)
    K.cornice('trim', out, top + 0.05, out=0.5, h=0.7)
    K.hip('roofX', x0, y0, x1, y1, top, 3.2, over=0.7)
    for f in range(2):
        front_windows(x0 + 0.4, x1 - 0.4, y0, PZ + 0.8 + f * FL, 5, 1.2, 2.4)
    xs = x0 if x0 < 0 else x1
    side_windows(xs, y0 + 0.5, y1 - 0.5, PZ + 0.8 + FL, 3, 1.2, 2.4, -1 if x0 < 0 else 1)
    side_windows(xs, y0 + 0.5, y1 - 0.5, PZ + 0.8, 3, 1.2, 2.4, -1 if x0 < 0 else 1)
    for qx in (x0, x1):                                                           # white corner pilasters
        if abs(qx) > 8.0:
            K.box('trim', qx - 0.45, y0 - 0.15, qx + 0.45, y0 + 0.6, PZ - 0.1, top)
ax0, ay0, ax1, ay1 = PAV
PTOP = PZ + 3 * FL
K.box('wall', ax0, ay0, ax1, ay1, PZ - 0.1, PTOP)
pout = [(ax0, ay0), (ax1, ay0), (ax1, ay1), (ax0, ay1)]
for f in (1, 2):
    K.band('trim', pout, PZ + f * FL - 0.2, PZ + f * FL + 0.2, 0.15)
K.cornice('trim', pout, PTOP + 0.05, out=0.55, h=0.7)
for qx in (ax0, ax1):
    K.box('trim', qx - 0.5, ay0 - 0.2, qx + 0.5, ay0 + 0.7, PZ - 0.1, PTOP)
K.hip('roofX', ax0, ay0, ax1, ay1, PTOP, 3.8, over=0.7)
K.pediment(ax0 + 0.5, ay0, ax1 - 0.5, ay0, PTOP + 0.05, 2.4, 0.7, 'trim', fill='wall')
K.opening('dark', 0.0, ay0, PTOP + 0.9, 1.2, 1.2, 0, -1, 'round', 0.45)
K.opening('door', 0.0, ay0, PZ, 2.0, 3.2, 0, -1, 'round', 0.3)                   # the door at the podium, the loggia above, windows over it
for k, x in enumerate((-4.0, 0.0, 4.0)):
    K.opening('dark', x, ay0, PZ + FL + 0.3, 2.4, 3.4, 0, -1, 'round', 0.3)
    if k != 1:
        K.window(x, ay0, PZ + 0.8, 1.2, 2.4, 0, -1, frame='trim', glass='glass', depth=0.25)
    K.window(x, ay0, PZ + 2 * FL + 0.8, 1.2, 2.4, 0, -1, shape='round', frame='trim', glass='glass', depth=0.25)
K.box('trim', ax0 + 0.6, ay0 - 1.2, ax1 - 0.6, ay0 + 0.05, PZ + FL - 0.3, PZ + FL)              # the loggia's balcony
K.parapet([(ax0 + 0.8, ay0 - 1.1), (ax1 - 0.8, ay0 - 1.1)], PZ + FL, h=1.0, spacing=0.5, role='trim')
for s_ in (-1, 1):                                                               # the two flights up from the podium to the balcony
    xa, xb = s_ * 6.9, s_ * 2.2
    prof = [(xa, PZ - 0.1)]
    for i in range(10):
        x_i = xa + (xb - xa) * i / 10
        z_i = PZ + (FL - 0.3) * (i + 1) / 10
        prof += [(x_i, z_i), (xa + (xb - xa) * (i + 1) / 10, z_i)]
    prof += [(xb, PZ - 0.1)]
    if s_ > 0:
        prof = list(reversed(prof))
    K.prism_y('trim', ay0 - 1.7, ay0 - 0.3, prof)
    tube(f'flightRail{s_}', M['rcTrim'], [PL.p(xa, ay0 - 1.65, PZ + 0.9), PL.p(xb, ay0 - 1.65, PZ + FL + 0.7)], 0.07 * S)
STEPS = [(py0 + 0.05, -0.3), (py0 - 8.0, -0.3)]                                 # the grand stair to the podium
for i in range(8):
    STEPS += [(py0 - 8.0 + i, PZ * (i + 1) / 8), (py0 - 7.0 + i, PZ * (i + 1) / 8)]
K.prism_x('trim', -4.6, 4.6, STEPS)
for s_ in (-1, 1):
    K.prism_x('stone', s_ * 4.6 - 0.3, s_ * 4.6 + 0.3, [(py0 + 0.05, -0.3), (py0 - 8.3, -0.3), (py0 - 8.3, 0.6), (py0 + 0.05, PZ + 0.7)])
    K.parapet([(s_ * 9.0, py0 + 0.3), (s_ * 23.5, py0 + 0.3)], PZ, h=1.0, spacing=0.9, role='trim')

# ------------------------------------------------------------------ the drying yards, the drying house and its chimney
BEANS = []
for k, (x0, y0, x1, y1) in enumerate(YARDS):
    K.box('concrete', x0, y0, x1, y1, -0.2, 0.25)
    K.band('concrete', [(x0 + 0.35, y0 + 0.35), (x1 - 0.35, y0 + 0.35), (x1 - 0.35, y1 - 0.35), (x0 + 0.35, y1 - 0.35)], 0.2, 0.45, 0.35)
    for j in range(3):
        w, d = rng.uniform(4.0, 7.0), rng.uniform(3.0, 5.5)
        cx, cy = rng.uniform(x0 + 1.0 + w / 2, x1 - 1.0 - w / 2), y0 + 1.0 + (y1 - y0 - 2.0) * (j + 0.5) / 3 + rng.uniform(-0.8, 0.8)
        K.box('beans', cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2, 0.2, 0.32)
        BEANS.append((cx, cy))
fx0, fy0, fx1, fy1 = FACT
K.box('ochre', fx0, fy0, fx1, fy1, -0.2, 6.5)
K.prism_y('ironY', fy0 - 0.6, fy1 + 0.6, [(fx0 - 0.6, 6.45), (fx1 + 0.6, 6.45), ((fx0 + fx1) / 2, 9.0)])
K.prism_y('ironY', fy0 + 2.0, fy1 - 2.0, [((fx0 + fx1) / 2 - 1.6, 8.6), ((fx0 + fx1) / 2 + 1.6, 8.6), ((fx0 + fx1) / 2, 10.0)])   # its ridge vent
for k in range(3):
    K.opening('door', fx0 + 2.0 + k * 3.6, fy0, 0.0, 2.2, 3.2, 0, -1, 'rect', 0.3)
side_windows(fx0, fy0 + 0.5, fy1 - 0.5, 3.6, 3, 1.0, 1.4, -1)
lathe('chimney', M['rcBrick'], [(1.15 * S, -0.3 * S), (1.15 * S, 1.6 * S), (0.95 * S, 1.6 * S), (0.72 * S, 17.0 * S), (0.85 * S, 17.0 * S), (0.85 * S, 17.8 * S), (0.0, 17.8 * S)],
      PL.p(*CHIM, 0.0), segs=24)

# ------------------------------------------------------------------ the workers' rows, the administrator's house, the chapel
for k, (x0, y0, x1, y1) in enumerate(SANZ):
    role = 'ochre' if k == 0 else 'faded'
    K.box(role, x0, y0, x1, y1, -0.2, 3.2)
    K.hip('ironX', x0, y0, x1, y1, 3.15, 1.3, over=0.6)
    for j in range(5):
        x = x0 + (x1 - x0) * (j + 0.5) / 5
        K.opening('door', x - 0.6, y0, 0.0, 0.9, 2.1, 0, -1, 'rect', 0.25)
        K.opening('dark', x + 0.7, y0, 1.1, 0.6, 0.8, 0, -1, 'rect', 0.25)
ax0, ay0, ax1, ay1 = ADMIN
K.box('trim', ax0, ay0, ax1, ay1, -0.2, 7.4)
K.band('wall', [(ax0, ay0), (ax1, ay0), (ax1, ay1), (ax0, ay1)], 3.5, 3.8, 0.12)
K.hip('roofX', ax0, ay0, ax1, ay1, 7.35, 2.6, over=0.6)
for f in range(2):
    front_windows(ax0 + 0.4, ax1 - 0.4, ay0, 0.9 + f * 3.7, 4, 1.0, 2.0)
K.box('wood', ax0 - 0.3, ay0 - 2.4, ax1 + 0.3, ay0 - 0.05, 3.5, 3.75)            # its veranda: the floor of the balcony on posts, a lean-to roof
for k in range(6):
    x = ax0 + (ax1 - ax0) * k / 5
    K.box('trim', x - 0.12, ay0 - 2.3, x + 0.12, ay0 - 2.06, 0.0, 6.8)
K.parapet([(ax0, ay0 - 2.2), (ax1, ay0 - 2.2)], 3.75, h=0.95, spacing=0.45, role='trim')
K.prism_x('ironX', ax0 - 0.4, ax1 + 0.4, [(ay0 - 2.7, 6.7), (ay0 + 0.05, 7.3), (ay0 + 0.05, 7.45), (ay0 - 2.7, 6.85)])
cx0, cy0, cx1, cy1 = CHAPEL
cmx = (cx0 + cx1) / 2
K.box('trim', cx0, cy0, cx1, cy1, -0.2, 5.6)
K.prism_x('roofX', cx0 - 0.3, cx1 + 0.3, [(cy0 + 0.2, 5.55), (cy1 + 0.4, 5.55), ((cy0 + cy1) / 2, 7.6)])
K.prism_y('trim', cy0 - 0.4, cy0 + 0.6, [(cx0 - 0.1, -0.2), (cx1 + 0.1, -0.2), (cx1 + 0.1, 5.6), (cmx + 1.3, 7.4), (cmx + 1.0, 7.4), (cmx + 1.0, 9.2), (cmx + 0.6, 9.7),
                                         (cmx - 0.6, 9.7), (cmx - 1.0, 9.2), (cmx - 1.0, 7.4), (cmx - 1.3, 7.4), (cx0 - 0.1, 5.6)])         # the front's bell gable
K.opening('dark', cmx, cy0 - 0.4, 7.5, 1.0, 1.5, 0, -1, 'round', 0.3)
K.opening('door', cmx, cy0 - 0.4, 0.0, 1.6, 2.8, 0, -1, 'round', 0.3)
K.box('iron', cmx - 0.06, cy0 - 0.06, cmx + 0.06, cy0 + 0.06, 9.65, 10.9)
K.box('iron', cmx - 0.4, cy0 - 0.06, cmx + 0.4, cy0 + 0.06, 10.3, 10.45)
side_windows(cx1, cy0 + 1.0, cy1 - 1.0, 1.8, 2, 0.9, 2.0, 1)

# ------------------------------------------------------------------ royal palms down the avenue, the forest round the estate
PALMS = []
for side in (-1, 1):
    y = -REACH + 7.0 + rng.uniform(0.0, 1.5)
    while y < -9.0:
        x = side * (6.2 + rng.uniform(-0.3, 0.3))
        if PL.r(x, y) < REACH - 4.0:
            PALMS.append((x, y))
            K.palm(x, y, rng.uniform(9.5, 11.5), z=-0.2, name=f'palm{len(PALMS)}')
        y += rng.uniform(4.6, 5.6)
BLOCKS = [POD, FACT, ADMIN, CHAPEL] + YARDS + SANZ + [(-5.0, -REACH, 5.0, 12.0)]


def keep_clear(x, y, r):
    xm, ym, rm = x / S, y / S, r / S
    if any(a - 1.2 - rm < xm < c + 1.2 + rm and b - 1.2 - rm < ym < d + 1.2 + rm for a, b, c, d in BLOCKS):
        return True
    if math.hypot(xm - CHIM[0], ym - CHIM[1]) < 2.5 + rm or sample(PD, xm, ym) < 1.5 + rm:
        return True
    return any(math.hypot(xm - a, ym - b) < 2.0 + rm for a, b in PALMS)


TROP = ('#3f7a3a', '#4c8840', '#356b33')
for k, (cx, cy, r) in enumerate(((-33.0, 26.0, 13.0), (32.0, 27.0, 13.0), (0.0, 40.0, 8.0), (40.0, -14.0, 7.0), (-41.0, 16.0, 7.0), (-36.0, -21.0, 7.0),
                                 (34.0, -30.0, 6.0), (-14.0, -40.0, 5.0), (-20.0, 38.0, 7.0), (19.0, 39.0, 7.0), (41.0, 5.0, 5.0))):
    wood(None, (cx * S, cy * S, r * S), kind='broadleaf', size=3.0 * S, density=1.2, cap=120, seed=120 + k, colours=TROP, avoid=keep_clear)

# ------------------------------------------------------------------ people
SPOTS = [(0.5, -3.0), (-1.5, 1.0), (1.8, 6.0), (-0.6, 9.5), (-3.0, py0 + 0.8), (3.5, py0 + 1.0), (0.0, -16.0), (-1.2, -28.0), (2.0, -34.0)]
SPOTS += [(x + rng.uniform(-1.0, 1.0), y + rng.uniform(-1.0, 1.0)) for x, y in BEANS[:4]]
SPOTS += [(-33.0, 0.5), (-29.5, 1.5), (-35.0, -10.0), (25.0, -1.0), (fx0 + 3.5, fy0 - 1.5), (ADMIN[0] + 4.0, ADMIN[1] - 3.2), (cmx + 1.0, cy0 - 2.0), (-14.0, 5.0), (14.0, 6.0)]
K.people([(x, y, 0.32 if any(a < x < c and b < y < d for a, b, c, d in YARDS) else (PZ if POD[0] < x < POD[2] and POD[1] < y < POD[3] else 0.0)) for x, y in SPOTS],
         PL.people_scale(exaggerate=1.5), seed=1975)
K.build({'wall': M['rcWall'], 'trim': M['rcTrim'], 'stone': M['rcStone'], 'roofX': M['rcRoofX'], 'roofY': M['rcRoofY'], 'ironX': M['rcIronX'], 'ironY': M['rcIronY'],
         'glass': M['rcGlass'], 'dark': M['rcDark'], 'door': M['rcDoor'], 'concrete': M['rcConcrete'], 'beans': M['rcBeans'], 'ochre': M['rcOchre'], 'faded': M['rcFaded'],
         'wood': M['rcDoor'], 'iron': M['rcDark'], 'palm': M['rcPalm']}, name='roca')

# turned so the hospital's front looks at the camera
R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('rocas-of-sao-tome-and-principe')
