# Tauric Chersonese in the high-quality look (hq.py, parts.py), laid out in metres, drawn closer together
# than it is: the Greek city on its headland over the Black Sea. On the shore the Basilica of 1935, its
# row of white marble columns re-erected on the edge, some still carrying their architrave, the bases of
# the other row, the apse and the mosaic floor; the old fog bell hanging between its two stone piers.
# Behind them the ruined town in its grid of streets: houses' walls of rough limestone standing at every
# height; the theatre's curve of seats; the city wall with its square towers and the great round tower
# of Zeno; St Vladimir's Cathedral on the rise, cream stone under its dome. Dry grass, pines in groups,
# shrubs, the rocky shore and the blue sea, visitors.
# The ground is one piece with the base (ground_tile), its colours one picture over the whole tile.
# Run: blender -b --factory-startup -P tauric-chersonese.py -- tauric-chersonese-1024.png 1024 tauric-chersonese.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
import numpy as np

setup(base=False)
PL = Plan(0.03)
S = PL.S
REACH = PL.reach
rng = random.Random(422)                       # the city was founded in 422-421 BC
WZ = -0.4                                      # the sea
TOPH = 2.6                                     # the headland above it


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
    nz.inputs['Scale'].default_value = 1.0 / (2.5 * S)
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


# ------------------------------------------------------------------ the plan: the shore, the basilica, the theatre, the cathedral, the wall
BAS = (-4.0, -17.0)                            # the basilica's middle; its columns run along x
THX, THY, THR = -24.0, 6.0, 9.5                # the theatre, opening south
CAX, CAY, CAW = 22.0, 19.0, 11.0               # the cathedral, its half-width
WALLY = 33.0                                   # the city wall's line, behind
BELL = (-27.0, -17.0)
ZX, ZY = -30.0, 27.0                           # Zeno's tower, at the wall's corner

GN, GR = 1001, 51.0
gx = np.linspace(-GR, GR, GN)
X, Y = np.meshgrid(gx, gx)
RR = np.hypot(X, Y)
n1, n2, n3 = fbm(X, Y, 7.0, 31), fbm(X, Y, 1.8, 32), fbm(X, Y, 16.0, 33)
SHORE = -29.5 + 2.5 * np.sin(X / 9.0 + 1.0) + 1.4 * np.sin(X / 4.1) + 3.0 * (fbm(X, 0.29 * X, 10.0, 34) - 0.5)
UP = Y - SHORE                                                                         # metres in from the waterline
LANDH = (TOPH * smooth((UP - 0.3) / 3.2) + 1.6 * smooth((Y - 8.0) / 18.0)) * smooth((REACH - 2.5 - RR) / 6.0)
HG = np.where(UP < 0.0, WZ, WZ + (LANDH - WZ) * smooth(UP / 0.8))
TH = np.hypot(X - THX, Y - THY)
STREETS_X = [-41.0, -31.0, -21.5, -12.0, -3.0, 6.0, 15.5, 25.0]
STREETS_Y = [-9.0, -0.5, 8.0, 16.5, 25.0]
SD = np.full(X.shape, 1e9)
for x in STREETS_X:
    SD = np.minimum(SD, np.where((Y > -9.0) & (Y < WALLY - 2.0), np.abs(X - x), 1e9))
for y in STREETS_Y:
    SD = np.minimum(SD, np.where((X > -42.0) & (X < 34.0), np.abs(Y - y), 1e9))
PATH = np.minimum(np.abs(Y - (-12.0 + 1.5 * np.sin(X / 8.0))), 1e9)
BASF = (np.abs(X - BAS[0]) < 12.5) & (np.abs(Y - BAS[1]) < 4.2)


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
    img[:] = rgb('#a9a868') * (0.93 + 0.13 * n1)[..., None]                           # dry grass, its tones shading into each other
    img += (rgb('#c1b57a') - rgb('#a9a868')) * (0.7 * smooth((n3 - 0.45) / 0.35))[..., None]
    img += (rgb('#8f9a58') - rgb('#a9a868')) * (0.5 * smooth((0.4 - n3) / 0.3))[..., None]
    grass = img.copy()
    ruin = (Y > -10.0) & (Y < WALLY - 1.0) & (X > -43.0) & (X < 35.0)
    fill(img, ruin & (n2 > 0.5), '#b9ab86')                                           # the dig's bare earth and rubble between the walls
    fill(img, ruin & (n2 > 0.68), '#c9bea2')
    fill(img, (SD < 1.6), '#cfc3a5')                                                  # the streets
    fill(img, (SD < 1.6) & (n2 > 0.64), '#c2b594')
    fill(img, (PATH < 1.1) & (UP > 3.0) & (RR < REACH - 3.0), '#d4c9ad')              # the visitors' path along the shore
    row = np.floor((Y + 100.0) / 0.7)
    col = np.floor((X + 100.0 + (row % 2) * 0.35) / 0.7)
    tone = (np.sin(row * 12.9898 + col * 78.233) * 43758.5453) % 1.0
    fill(img, BASF, '#cdbf9f')                                                        # the basilica's floor, its mosaic in places
    fill(img, BASF & (tone > 0.7), '#b9a07a')
    mos = BASF & (np.abs(X - BAS[0] + 2.0) < 6.0) & (np.abs(Y - BAS[1]) < 2.4)
    fill(img, mos & (tone > 0.55), '#8c6f55')
    fill(img, mos & (tone < 0.2), '#e7e0cf')
    fill(img, (UP >= 0.0) & (UP < 2.0), '#b5ad98')                                    # the rocky shore
    fill(img, (UP >= 0.0) & (UP < 2.0) & (n2 > 0.55), '#9c9481')
    sea = rgb('#3f7c96') * (0.93 + 0.1 * n1)[..., None] + (rgb('#4c8ba3') - rgb('#3f7c96')) * smooth((n3 - 0.4) / 0.4)[..., None]
    fill(img, UP < 0.0, '#3f7c96')
    img[UP < 0.0] = sea[UP < 0.0]
    rim = (RR > REACH - 2.6) & (UP >= 0.0)
    img[rim] = grass[rim]                                                             # only grass or sea at the rim
    return img


M['tcGround'] = picture('tcGround', ground_picture(), 2 * GR)
M['tcSea'] = material('tcSea', '#3f7c96', 0.45, vary='#4a88a0', vary_scale=10)
M['tcRock'] = cavity(material('tcRock', '#b3aa94', 0.9, vary='#a29983', vary_scale=40, bump=0.8, bump_scale=200), 0.04, 0.5)
land = ground_tile(lambda x, y: hg(x / S, y / S) * S, [M['tcGround'], M['tcSea'], M['tcRock']],
                   lambda z, nz, x, y: 1 if z / S < WZ + 0.02 else (2 if nz < 0.55 else 0), rings=320, segs=960)
BEFORE = set(bpy.data.objects)

M['tcMarble'] = cavity(material('tcMarble', '#eeebe4', 0.5, vary='#e2ddd2', vary_scale=20, bump=0.3, bump_scale=200), 0.03, 0.5)
M['tcRubble'] = rubble('tcRubble', '#c9bc9d', '#a39577', 0.45, 0.25, S, vary='#b7a987')
M['tcAshlar'] = ashlar('tcAshlar', '#d3c7aa', '#c4b797', '#c8bb9c', 1.0, 0.5, S)
M['tcCream'] = cavity(material('tcCream', '#e6dcc5', 0.7, vary='#dcd0b6', vary_scale=20), 0.03, 0.5)
M['tcDome'] = material('tcDome', '#7d8c86', 0.45, vary='#74837d', vary_scale=12, metallic=0.3)
M['tcGold'] = material('tcGold', '#c9a24a', 0.3, metallic=0.8)
M['tcBronze'] = material('tcBronze', '#6e5a3a', 0.4, metallic=0.6)
M['tcDark'] = material('tcDark', '#35302b', 0.9)
M['tcPine'] = material('tcPine', '#4a6b3c', 0.85, vary='#557747', vary_scale=40, bump=0.6, bump_scale=300)
M['tcShrub'] = material('tcShrub', '#6d7d45', 0.9, vary='#7a8a4e', vary_scale=40, bump=0.6, bump_scale=300)
K = Kit(PL)

# ------------------------------------------------------------------ the Basilica of 1935 on the shore
bx, by = BAS
zb = hg(bx, by)
for y0_ in (by - 2.3, by + 1.1):                                                     # the two rows' stylobates; the floor between shows
    K.box('ashlar', bx - 10.0, y0_, bx + 10.0, y0_ + 1.4, zb - 0.6, zb + 0.15)
for s in (-1, 1):                                                                     # the outer walls' footings
    K.box('rubble', bx - 12.0, by + s * 3.8 - 0.4, bx + 12.0, by + s * 3.8 + 0.4, zb - 0.3, zb + rng.uniform(0.5, 0.9))
apse = [(bx + 12.0 + 3.6 * math.sin(math.pi * j / 10), by + 3.6 * math.cos(math.pi * j / 10)) for j in range(11)]
for (ax, ay), (cx, cy) in zip(apse, apse[1:]):
    K.turned_box('rubble', (ax + cx) / 2, (ay + cy) / 2, math.hypot(cx - ax, cy - ay) + 0.4, 0.8, zb - 0.3, zb + rng.uniform(0.6, 1.4),
                 math.atan2(cy - ay, cx - ax))
COLS = [bx - 9.0 + 3.0 * k for k in range(7)]
CTOP = zb + 0.15 + 7.6
for k, x in enumerate(COLS):                                                          # the row re-erected on the edge, and the other row's bases
    column(f'basCol{k}', M['tcMarble'], *PL.xy(x, by - 1.6), PL.p(0, 0, zb + 0.15).z, (7.6 - 0.1 * (k % 2)) * S, 0.42 * S, segs=16)
    lathe(f'basBase{k}', M['tcMarble'], [(0.5 * S, 0.0), (0.5 * S, 0.3 * S), (0.36 * S, 0.45 * S), (0.36 * S, 0.5 * S)], PL.p(x, by + 1.8, zb + 0.15).to_tuple(), segs=16)
    if k in (2, 3):
        lathe(f'basStump{k}', M['tcMarble'], [(0.32 * S, 0.0), (0.3 * S, rng.uniform(1.2, 2.2) * S)], PL.p(x, by + 1.8, zb + 0.6).to_tuple(), segs=16)
for x0, x1 in ((COLS[1] - 0.6, COLS[3] + 0.6), (COLS[4] - 0.6, COLS[5] + 0.6)):       # the architrave on some of them
    K.box('marble', x0, by - 1.95, x1, by - 1.25, CTOP + 0.1, CTOP + 0.75)
    K.box('marble', x0 - 0.1, by - 2.05, x1 + 0.1, by - 1.15, CTOP + 0.75, CTOP + 0.95)
K.turned_box('marble', bx + 6.5, by + 0.4, 4.2, 0.62, zb + 0.15, zb + 0.75, math.radians(12.0))   # a fallen shaft
K.box('marble', bx - 4.0, by, bx - 2.6, by + 1.1, zb + 0.15, zb + 0.65)             # a capital lying on the floor

# ------------------------------------------------------------------ the fog bell between its piers
gx_, gy_ = BELL
zg = hg(gx_, gy_)
for s in (-1, 1):
    K.box('ashlar', gx_ + s * 2.0 - 0.6, gy_ - 0.6, gx_ + s * 2.0 + 0.6, gy_ + 0.6, zg - 0.4, zg + 4.6)
K.box('ashlar', gx_ - 2.8, gy_ - 0.7, gx_ + 2.8, gy_ + 0.7, zg + 4.6, zg + 5.3)
K.box('ashlar', gx_ - 3.0, gy_ - 0.8, gx_ + 3.0, gy_ + 0.8, zg + 5.3, zg + 5.55)
lathe('bell', M['tcBronze'], [(0.0, 0.0), (0.95 * S, 0.0), (0.85 * S, 0.25 * S), (0.62 * S, 0.9 * S), (0.55 * S, 1.45 * S), (0.3 * S, 1.65 * S), (0.0, 1.7 * S)],
      PL.p(gx_, gy_, zg + 2.6).to_tuple(), segs=24, smooth=True)
cylinder('bellHanger', M['tcDark'], 0.08 * S, 0.4 * S, PL.p(gx_, gy_, zg + 4.25).to_tuple(), segs=8)

# ------------------------------------------------------------------ the theatre
for j in range(9):                                                                    # its seats rising in a curve, broken at the ends
    r0 = 3.2 + 0.75 * j
    z0 = hg(THX, THY) + 0.38 * j
    a0, a1 = math.radians(-10.0 - 3.0 * (j % 3)), math.radians(190.0 + 2.0 * (j % 2))
    n = 26
    for i in range(n):
        if rng.random() < 0.1:
            continue
        t0, t1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        pts = [(THX + r0 * math.cos(t0), THY + r0 * math.sin(t0)), (THX + (r0 + 0.8) * math.cos(t0), THY + (r0 + 0.8) * math.sin(t0)),
               (THX + (r0 + 0.8) * math.cos(t1), THY + (r0 + 0.8) * math.sin(t1)), (THX + r0 * math.cos(t1), THY + r0 * math.sin(t1))]
        K.solid('ashlar', pts, z0 - 0.6, z0 + 0.38)
K.box('ashlar', THX - 6.0, THY - 4.5, THX + 6.0, THY - 2.8, hg(THX, THY) - 0.4, hg(THX, THY) + 0.9)   # the stage's footing

# ------------------------------------------------------------------ the ruined town in its grid
SKIP = [(BAS[0] - 13.5, BAS[1] - 5.0, BAS[0] + 16.0, BAS[1] + 5.0), (THX - 11.0, THY - 4.5, THX + 11.0, THY + 11.0), (CAX - CAW - 2.0, CAY - CAW - 3.0, CAX + CAW + 2.0, CAY + CAW + 2.0),
        (gx_ - 3.5, gy_ - 2.5, gx_ + 3.5, gy_ + 2.5), (ZX - 7.5, ZY - 7.5, ZX + 7.5, ZY + 7.5)]
for i in range(len(STREETS_X) - 1):
    for j in range(len(STREETS_Y) - 1):
        x0, x1 = STREETS_X[i] + 1.8, STREETS_X[i + 1] - 1.8
        y0, y1 = STREETS_Y[j] + 1.8, STREETS_Y[j + 1] - 1.8
        lines = [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
        mx = rng.uniform(x0 + 3.0, x1 - 3.0)
        lines.append(((mx, y0), (mx, y1)))                                            # rooms within, each house its own plan
        my = rng.uniform(y0 + 2.5, y1 - 2.5)
        lines.append(((x0, my), (mx, my)) if rng.random() < 0.5 else ((mx, my), (x1, my)))
        for (ax, ay), (cx, cy) in lines:
            L = math.hypot(cx - ax, cy - ay)
            n = max(1, int(L / 2.6))
            for k in range(n):
                if rng.random() < 0.16:
                    continue
                t0, t1 = k / n, (k + 1) / n
                px0, py0 = ax + (cx - ax) * t0, ay + (cy - ay) * t0
                px1, py1 = ax + (cx - ax) * t1, ay + (cy - ay) * t1
                qx, qy = (px0 + px1) / 2, (py0 + py1) / 2
                if PL.r(qx, qy) > REACH - 3.0 or sample(UP, qx, qy) < 5.0 or any(a < qx < c and b < qy < d for a, b, c, d in SKIP):
                    continue                                                          # each wall only where nothing else stands
                z = hg(qx, qy)
                K.box('rubble', min(px0, px1) - 0.35, min(py0, py1) - 0.35, max(px0, px1) + 0.35, max(py0, py1) + 0.35, z - 0.4, z + rng.uniform(0.3, 1.9))

# ------------------------------------------------------------------ the city wall, its towers, Zeno's tower
WPTS = [(ZX, ZY), (-18.0, 32.0), (-6.0, 34.5), (8.0, 37.5)]
for (ax, ay), (cx, cy) in zip(WPTS, WPTS[1:]):
    L = math.hypot(cx - ax, cy - ay)
    n = max(1, int(L / 3.0))
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        px, py = ax + (cx - ax) * (t0 + t1) / 2, ay + (cy - ay) * (t0 + t1) / 2
        if PL.r(px, py) > REACH - 4.0:
            continue
        z = hg(px, py)
        K.turned_box('ashlar', px, py, L / n + 0.1, 2.4, z - 0.5, z + rng.uniform(4.2, 5.6), math.atan2(cy - ay, cx - ax))
for x, y in ((-12.0, 33.25), (1.0, 36.0)):
    if PL.r(x, y) < REACH - 6.0:
        z = hg(x, y)
        K.box('ashlar', x - 3.0, y - 3.4, x + 3.0, y + 2.4, z - 0.5, z + 7.2)
lathe('zeno', M['tcAshlar'], [(6.2 * S, 0.0), (6.2 * S, 7.8 * S), (5.6 * S, 7.8 * S), (5.6 * S, 8.4 * S)], PL.p(ZX, ZY, hg(ZX, ZY) - 0.5).to_tuple(), segs=40)
cylinder('zenoTop', M['tcRubble'], 5.5 * S, 0.25 * S, PL.p(ZX, ZY, hg(ZX, ZY) + 7.6).to_tuple(), segs=40)

# ------------------------------------------------------------------ St Vladimir's Cathedral
KC = Kit(PL)
CHURCH0 = set(bpy.data.objects)
zc = max(hg(CAX + u, CAY + v) for u in (-CAW, CAW) for v in (-CAW, CAW))
CW, AR = 6.0, 4.5                                                                     # the cross's arms: half-width, reach past the core
CROSS = [(-CW, -CAW), (CW, -CAW), (CW, -CW), (CAW, -CW), (CAW, CW), (CW, CW), (CW, CAW), (-CW, CAW), (-CW, CW), (-CAW, CW), (-CAW, -CW), (-CW, -CW)]
CROSS = [(CAX + u, CAY + v) for u, v in CROSS]
KC.solid('cream', CROSS, -1.0, 14.0)
KC.box('cream', CAX - CW - 0.01, CAY - CW - 0.01, CAX + CW + 0.01, CAY + CW + 0.01, -1.0, 15.0)
KC.band('ashlar', CROSS, -1.0, 1.4, 0.3)
KC.band('cream', CROSS, 13.4, 14.2, 0.5)
for z in (4.6, 9.2):
    KC.band('ashlar', CROSS, z, z + 0.4, 0.12)
for u, v, nx, ny in ((0, -CAW, 0, -1), (CAW, 0, 1, 0), (0, CAW, 0, 1), (-CAW, 0, -1, 0)):           # a gable over each arm's end
    KC.pediment(CAX + u + ny * CW, CAY + v - nx * CW, CAX + u - ny * CW, CAY + v + nx * CW, 14.2, 3.2, out=0.5, role='cream')
for u, v, nx, ny in ((0, -CAW, 0, -1), (CAW, 0, 1, 0), (0, CAW, 0, 1), (-CAW, 0, -1, 0)):
    for t in (-3.0, 0.0, 3.0):
        KC.window(CAX + u - ny * t, CAY + v + nx * t, 5.6 if t else 2.0, 1.3 if t else 2.6, 3.0 if t else 6.6, nx, ny, shape='arch', frame='cream', glass='glass' if t else 'dark', sill=True)
    KC.window(CAX + u, CAY + v, 10.0, 2.2, 3.0, nx, ny, shape='arch', frame='cream', glass='glass', sill=True)
KC.prism_y('roof', CAY - CAW - 0.3, CAY + CAW + 0.3, [(CAX - CW - 0.3, 14.2), (CAX + CW + 0.3, 14.2), (CAX, 17.3)])   # the arms' roofs
KC.prism_x('roof', CAX - CAW - 0.3, CAX + CAW + 0.3, [(CAY - CW - 0.3, 14.2), (CAY + CW + 0.3, 14.2), (CAY, 17.3)])
KC.build({'cream': M['tcCream'], 'ashlar': M['tcAshlar'], 'glass': M['window'], 'dark': M['tcDark'], 'roof': M['tcDome']}, name='cathedral')
for u, v in ((-CW, -CW), (CW, -CW), (CW, CW), (-CW, CW)):                            # the corner turrets with small domes
    x, y = CAX + u * 1.35, CAY + v * 1.35
    cylinder(f'turret{u:.0f}{v:.0f}', M['tcCream'], 1.4 * S, 2.6 * S, PL.p(x, y, 14.0).to_tuple(), segs=16)
    lathe(f'turretDome{u:.0f}{v:.0f}', M['tcDome'], [(1.55 * S, 0.0), (1.4 * S, 0.7 * S), (0.9 * S, 1.4 * S), (0.3 * S, 1.75 * S), (0.0, 1.8 * S)],
          PL.p(x, y, 16.6).to_tuple(), segs=20, smooth=True)
    cylinder(f'turretCross{u:.0f}{v:.0f}', M['tcGold'], 0.08 * S, 1.3 * S, PL.p(x, y, 18.3).to_tuple(), segs=6)
cylinder('drum', M['tcCream'], 4.2 * S, 5.2 * S, PL.p(CAX, CAY, 15.0).to_tuple(), segs=32)
annulus('drumCornice', M['tcAshlar'], 4.6 * S, 4.1 * S, PL.p(0, 0, 19.8).z, PL.p(0, 0, 20.3).z, segs=32, center=PL.xy(CAX, CAY))
lathe('cathedralDome', M['tcDome'], [(4.5 * S, 0.0), (4.3 * S, 1.4 * S), (3.6 * S, 2.9 * S), (2.4 * S, 4.0 * S), (1.0 * S, 4.5 * S), (0.0, 4.6 * S)],
      PL.p(CAX, CAY, 20.3).to_tuple(), segs=40, smooth=True)
cylinder('domeLantern', M['tcGold'], 0.5 * S, 1.0 * S, PL.p(CAX, CAY, 24.8).to_tuple(), segs=12)
cylinder('domeCross', M['tcGold'], 0.1 * S, 2.4 * S, PL.p(CAX, CAY, 25.8).to_tuple(), segs=6)
bar('domeCrossBar', M['tcGold'], PL.p(CAX - 0.7, CAY, 27.4), PL.p(CAX + 0.7, CAY, 27.4), 0.14 * S)
for ob in set(bpy.data.objects) - CHURCH0:
    ob.matrix_world = Matrix.Translation((0.0, 0.0, zc * S)) @ ob.matrix_world

# ------------------------------------------------------------------ pines in groups, shrubs
TREES = [(CAX, CAY, CAW + 3.0), (THX, THY, THR + 3.0), (BAS[0], BAS[1], 13.0), (ZX, ZY, 7.0), (gx_, gy_, 3.5)]
CROWNS = []


def free(x, y, cr):
    if PL.r(x, y) > REACH - cr - 1.0 or sample(UP, x, y) < 4.0 or sample(SD, x, y) < cr * 0.5 + 1.2:
        return False
    if -42.0 < x < 34.0 and -9.0 < y < WALLY - 1.0 and sample(SD, x, y) < 5.0:
        return False
    return all(math.hypot(x - a, y - b) > 0.55 * cr + c for a, b, c in TREES)


for cx, cy, rad, n in ((36.0, -6.0, 5.0, 3), (-42.0, -8.0, 4.0, 2), (30.0, 38.0, 4.0, 2), (-16.0, 41.0, 4.0, 2), (14.0, -14.0, 4.0, 2), (-38.0, 14.0, 4.0, 2)):
    for _ in range(n * 12):
        if n <= 0:
            break
        x, y = cx + rng.gauss(0, rad * 0.6), cy + rng.gauss(0, rad * 0.6)
        cr = rng.uniform(2.6, 3.6)
        if not free(x, y, cr):
            continue
        TREES.append((x, y, cr * 0.5))
        z, h = hg(x, y), rng.uniform(5.0, 7.0)
        b = rng.uniform(0, 2 * math.pi)
        tube(f'pine{len(TREES)}', M['trunk'], [PL.p(x, y, z - 0.3), PL.p(x + 0.3 * math.cos(b), y + 0.3 * math.sin(b), z + h)], 0.22 * S)
        CROWNS.append((PL.p(x + 0.3 * math.cos(b), y + 0.3 * math.sin(b), z + h + 0.5), cr * S, 0.5))
        CROWNS.append((PL.p(x + 0.3 * math.cos(b) + 0.5 * cr * math.cos(b + 1.2), y + 0.3 * math.sin(b) + 0.5 * cr * math.sin(b + 1.2), z + h + 0.2), 0.7 * cr * S, 0.5))
        CROWNS.append((PL.p(x + 0.3 * math.cos(b) - 0.5 * cr * math.cos(b + 0.4), y + 0.3 * math.sin(b) - 0.5 * cr * math.sin(b + 0.4), z + h + 0.35), 0.65 * cr * S, 0.5))
        n -= 1
blob_cloud('pineCrowns', M['tcPine'], CROWNS, subdivisions=2)
SHRUBS = []
for cx, cy in ((10.0, -20.0), (-16.0, -20.0), (24.0, -15.0), (-36.0, -13.0), (32.0, 6.0), (-43.0, 2.0), (36.0, 26.0), (-28.0, 38.0), (16.0, 40.0), (-6.0, 40.0)):
    for _ in range(rng.randint(4, 8)):
        x, y = cx + rng.gauss(0, 1.6), cy + rng.gauss(0, 1.6)
        r = rng.uniform(0.4, 0.9)
        if free(x, y, r):
            SHRUBS.append((PL.p(x, y, hg(x, y) + 0.2 * r), r * S, 0.7))
blob_cloud('shrubs', M['tcShrub'], SHRUBS, subdivisions=2)
ROCKS = []                                                                        # boulders along the waterline and a few in the shallows
for k in range(90):
    x = rng.uniform(-REACH, REACH)
    y = sample(SHORE, x, 0.0) + rng.uniform(-3.5, 1.2)
    r = rng.uniform(0.5, 1.4) * (1.0 if rng.random() < 0.8 else 1.6)
    if PL.r(x, y) > REACH - r - 1.5:
        continue
    ROCKS.append((PL.p(x, y, WZ + 0.1 * r), r * S, 0.55))
blob_cloud('shoreRocks', M['tcRock'], ROCKS, subdivisions=2)

# ------------------------------------------------------------------ visitors
SPOTS = [(bx - 7.5, by - 2.8), (bx - 2.0, by - 2.5), (bx + 3.0, by + 0.5), (bx + 8.0, by - 0.5), (gx_ + 0.5, gy_ - 2.2), (gx_ - 2.4, gy_ - 2.0), (THX - 2.0, THY - 1.5),
         (THX + 3.0, THY + 4.6), (THX - 4.5, THY + 6.0), (-15.5, -2.0), (-15.0, 8.0), (-3.0, 6.5), (-3.5, 17.0), (8.5, -4.0), (8.0, 9.0), (CAX - 2.0, CAY - CAW - 3.0),
         (CAX + 3.0, CAY - CAW - 2.0), (20.0, 1.0), (-40.0, -2.0), (14.0, -11.5), (-12.0, -11.0), (26.0, -10.0)]
K.people([(x, y, hg(x, y)) for x, y in SPOTS], PL.people_scale(exaggerate=1.5), seed=422)
K.build({'ashlar': M['tcAshlar'], 'rubble': M['tcRubble'], 'marble': M['tcMarble']}, name='chersonese')

# turned so the shore looks at the camera
R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('tauric-chersonese')
