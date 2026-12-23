# Hulbuk, the capital of ancient Khuttal, in the high-quality look (hq.py, parts.py, scenery.py), laid out
# in metres: the citadel raised again on its great earth mound. Its battered walls of fired brick with
# rounded merlons, round towers at the corners and along the sides, the tall gate between its two big
# towers with the pointed arch in its frame, the ramp climbing the mound to it. Inside the court, the
# palace's iwan facing the gate and its rooms. Round the mound fields, orchards and mulberries (scenery.py's
# wood), dry grass in drifts (scenery.py), the tracks, people.
# Run: blender -b --factory-startup -P ancient-khuttal-hulbuk.py -- out.png 1024 out.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood, grass_drifts, Land
import numpy as np

setup(base=False)
PL = Plan(0.035)
S = PL.S
REACH = PL.reach
rng = random.Random(1001)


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
MC = (0.0, 3.0)                                # the mound: its middle, its half-sizes at the foot, its height
MA, MB, MH = 27.0, 22.0, 7.0
WX0, WY0, WX1, WY1 = -19.0, -12.0, 19.0, 18.0  # the citadel's walls (their middle lines)
WTOP = MH + 8.0
GN, GR = 1001, 44.0
gx = np.linspace(-GR, GR, GN)
X, Y = np.meshgrid(gx, gx)
RR = np.hypot(X, Y)
n1, n2, n3 = fbm(X, Y, 7.0, 91), fbm(X, Y, 1.8, 92), fbm(X, Y, 16.0, 93)
SD = ((np.abs(X - MC[0]) / MA) ** 4 + (np.abs(Y - MC[1]) / MB) ** 4) ** 0.25
HM = MH * smooth((1.0 - SD) / 0.2) * (1.0 + 0.03 * (n3 - 0.5))
RD = np.hypot(np.maximum(np.abs(X - (WX0 + WX1) / 2) - (WX1 - WX0) / 2, 0.0), np.maximum(np.abs(Y - (WY0 + WY1) / 2) - (WY1 - WY0) / 2, 0.0))
FREE = smooth((RD - 4.5) / 2.0) * (1.0 - smooth((7.0 - np.abs(X)) / 1.5) * (Y < -8.0))   # off the towers' feet and the ramp
TH = np.arctan2((Y - MC[1]) / MB, (X - MC[0]) / MA)
GUL = np.zeros(X.shape)                                                            # rain gullies down the loess flanks, each its own width and wander
for k, a in enumerate((-163.0, -134.0, -116.0, -63.0, -41.0, -17.0, 9.0, 33.0, 61.0, 94.0, 121.0, 148.0, 171.0)):
    d = np.angle(np.exp(1j * (TH - math.radians(a) - 0.09 * (n2 - 0.5) - 0.04 * np.sin(SD * 11.0 + 1.7 * k))))
    GUL = np.maximum(GUL, (0.7 + 0.3 * ((k * 7) % 5) / 4.0) * np.exp(-(d * 22.0 / (0.9 + 0.35 * (k % 3))) ** 2))
FLANK = smooth((SD - 0.84) / 0.06) * smooth((1.03 - SD) / 0.07) * FREE
GUL = GUL * FLANK
HM = HM - GUL * np.sin(np.pi * np.clip((SD - 0.84) / 0.2, 0.0, 1.0)) + FLANK * (0.55 * (n2 - 0.5) + 0.3 * (n1 - 0.5))
RAMP = MH * np.clip((Y + 29.0) / 14.4, 0.0, 1.0) * smooth((3.6 - np.abs(X)) / 0.6) * (Y < -12.0)
HG = np.maximum(HM, RAMP)
PATHS = [[(0.0, -29.0), (-2.0, -34.0), (-8.0, -40.0)], [(0.0, -29.0), (10.0, -31.0), (24.0, -30.0), (32.0, -24.0)], [(-27.0, 8.0), (-34.0, 14.0), (-38.0, 18.0)],
         [(0.0, -29.0), (-14.0, -27.0), (-26.0, -18.0), (-29.0, 0.0), (-27.0, 8.0)]]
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
    img[:] = rgb('#a3a465') * (0.93 + 0.12 * n1)[..., None]                          # dry grass, its tones shading into each other
    img += (rgb('#b2ab70') - rgb('#a3a465')) * (0.6 * smooth((n3 - 0.45) / 0.35))[..., None]
    grass = img.copy()
    earth = rgb('#b59a72') * (0.93 + 0.1 * n1)[..., None]
    mound = SD < 1.06
    img[mound] = earth[mound]                                                        # the mound's bare loess
    img += (rgb('#9a9a5c') - img) * (0.45 * smooth((n2 - 0.55) / 0.2) * mound * (SD > 0.82))[..., None]
    img += (rgb('#9b7f5d') - img) * (0.55 * smooth(GUL / 0.5))[..., None]               # the gullies' darker, wetter loess
    img += (rgb('#8f9653') - img) * (0.5 * smooth(GUL / 0.5) * smooth((SD - 0.95) / 0.06))[..., None]   # grass creeping up their feet
    court = (X > WX0 + 1.0) & (X < WX1 - 1.0) & (Y > WY0 + 1.0) & (Y < WY1 - 1.0)
    row = np.floor((Y + 200.0) / 0.6)
    col = np.floor((X + 200.0 + (row % 2) * 0.3) / 0.6)
    tone = (np.sin(row * 12.9898 + col * 78.233) * 43758.5453) % 1.0
    img[court] = (rgb('#c7a57a') * (0.92 + 0.12 * tone)[..., None])[court]            # the court's brick floor
    ramp = (np.abs(X) < 3.0) & (Y < -12.0) & (Y > -29.5)
    img[ramp] = (rgb('#c2a47c') * (0.93 + 0.1 * tone)[..., None])[ramp]
    fill(img, (PD < 1.2) & ~ramp, '#c9b48e')                                          # the tracks
    rim = RR > REACH - 2.6
    img[rim] = grass[rim]                                                             # only grass at the rim
    return img


M['hbGround'] = picture('hbGround', ground_picture(), 2 * GR)
land = ground_tile(lambda x, y: hg(x / S, y / S) * S, [M['hbGround']], lambda z, nz, x, y: 0, rings=320, segs=960)
BEFORE = set(bpy.data.objects)

M['hbBrick'] = ashlar('hbBrick', '#c98d5d', '#bf9670', '#c08454', 0.9, 0.3, S)              # fired brick, warm, its courses quiet at map size
M['hbLight'] = cavity(material('hbLight', '#d8bb92', 0.85, vary='#ccae85', vary_scale=25, bump=0.3, bump_scale=200), 0.03, 0.6)
M['hbDark'] = material('hbDark', '#4a3d33', 0.85)
M['hbTile'] = material('hbTile', '#3f8f9c', 0.45, vary='#357f8b', vary_scale=60)
K = Kit(PL)
CX, CY = (WX0 + WX1) / 2, (WY0 + WY1) / 2


def merlon(x, y, nx, ny, z, d0, d1, w=1.1, h=1.2):
    """A rounded merlon standing on a wall's top at z, its face looking along (nx, ny)."""
    K.relief('brick', x, y, nx, ny, d0, d1, [(-w / 2, z - 0.1), (w / 2, z - 0.1)] + [(w / 2 * math.cos(math.pi * k / 8), z + h - w / 2 + w / 2 * math.sin(math.pi * k / 8)) for k in range(9)])


def bwall(ax, ay, bx, by, z0, z1, t0, t1, crenel=True):
    """A battered wall, t0 thick at its foot and t1 at its top, rounded merlons along its outer edge."""
    L = math.hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / L, (by - ay) / L
    nx, ny = dy, -dx
    if nx * ((ax + bx) / 2 - CX) + ny * ((ay + by) / 2 - CY) < 0:
        nx, ny = -nx, -ny
    bm = K.bm('brick')
    add_prism(bm, [bm.verts.new(PL.p(px + nx * s_ * t0 / 2, py + ny * s_ * t0 / 2, z0)) for (px, py), s_ in (((ax, ay), -1), ((bx, by), -1), ((bx, by), 1), ((ax, ay), 1))],
              [bm.verts.new(PL.p(px + nx * s_ * t1 / 2, py + ny * s_ * t1 / 2, z1)) for (px, py), s_ in (((ax, ay), -1), ((bx, by), -1), ((bx, by), 1), ((ax, ay), 1))])
    if not crenel:
        return
    n = int(L / 1.8)
    for k in range(n):
        t = (k + 0.5) / n
        merlon(ax + (bx - ax) * t, ay + (by - ay) * t, nx, ny, z1, t1 / 2 - 0.62, t1 / 2 - 0.02)


def tower(x, y, z0, r0, r1, h, name):
    """A round tower, battered, its band and its ring of rounded merlons; its foot carried down the batter
    to the lowest ground under it, so it never stands out over the mound's shoulder."""
    zb = min([z0] + [hg(x + (r0 + 0.3) * math.cos(a), y + (r0 + 0.3) * math.sin(a)) - 0.3 for a in np.linspace(0.0, 2 * math.pi, 16, endpoint=False)])
    rb = r0 + (z0 - zb) * (r0 - r1) / h
    lathe(name, M['hbBrick'], [(rb * S, 0.0), (r1 * S, (z0 + h - zb) * S), (0.0, (z0 + h - zb) * S)], PL.p(x, y, zb), segs=40)
    lathe(name + 'Band', M['hbLight'], [((r1 + 0.25) * S, 0.0), ((r1 + 0.25) * S, 0.45 * S), (0.0, 0.45 * S)], PL.p(x, y, z0 + h - 0.5), segs=40)
    n = max(8, int(2 * math.pi * r1 / 1.8))
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        c, s_ = math.cos(a), math.sin(a)
        merlon(x + (r1 - 0.3) * c, y + (r1 - 0.3) * s_, c, s_, z0 + h - 0.05, -0.3, 0.3, w=1.0, h=1.1)


# ------------------------------------------------------------------ the citadel
ZW = MH - 0.4
bwall(WX0, WY0, WX1, WY0, ZW, WTOP, 2.6, 1.7)
bwall(WX0, WY1, WX1, WY1, ZW, WTOP, 2.6, 1.7)
bwall(WX0, WY0, WX0, WY1, ZW, WTOP, 2.6, 1.7)
bwall(WX1, WY0, WX1, WY1, ZW, WTOP, 2.6, 1.7)
TOWERS = [(WX0, WY0, 3.1, 2.6, 10.0), (WX1, WY0, 3.1, 2.6, 10.0), (WX0, WY1, 3.1, 2.6, 10.0), (WX1, WY1, 3.1, 2.6, 10.0), (WX0, 3.0, 2.7, 2.3, 9.4), (WX1, 3.0, 2.7, 2.3, 9.4),
          (-9.5, WY1, 2.7, 2.3, 9.4), (9.5, WY1, 2.7, 2.3, 9.4), (-12.0, WY0, 2.6, 2.2, 9.2), (12.0, WY0, 2.6, 2.2, 9.2), (-4.6, WY0, 3.3, 2.8, 11.4), (4.6, WY0, 3.3, 2.8, 11.4)]
for k, (x, y, r0, r1, h) in enumerate(TOWERS):
    tower(x, y, ZW, r0, r1, h, f'tower{k}')
GZ0, GZ1 = ZW, MH + 10.6                                                          # the gate: its block, the frame, the pointed arch
K.box('brick', -2.9, WY0 - 1.9, 2.9, WY0 + 1.2, GZ0, GZ1)
K.relief('light', 0.0, WY0 - 1.9, 0, -1, -0.1, 0.3, [(-2.4, MH), (2.4, MH), (2.4, GZ1 - 0.9), (-2.4, GZ1 - 0.9)])
K.opening('dark', 0.0, WY0 - 2.2, MH, 2.8, 6.4, 0, -1, 'pointed', 0.3)
K.box('light', -3.1, WY0 - 2.1, 3.1, WY0 + 1.4, GZ1 - 0.5, GZ1)
for x in (-2.0, -0.65, 0.65, 2.0):
    merlon(x, WY0 - 1.75, 0, -1, GZ1, -0.3, 0.3, w=1.0, h=1.0)
for k in range(6):                                                                # arrow slits in the front wall
    x = (-16.0, -14.5, -8.5, 8.5, 14.5, 16.0)[k]
    K.opening('dark', x, WY0 - 1.15, MH + 4.6, 0.25, 1.3, 0, -1, 'rect', 0.3)
for s_ in (-1, 1):                                                                # the ramp's parapets
    K.prism_x('brick', s_ * 3.3 - 0.3, s_ * 3.3 + 0.3, [(-29.5, -0.3), (WY0 - 1.9, MH - 0.3), (WY0 - 1.9, MH + 0.9), (-29.5, 0.9)])
# the palace inside: its iwan facing the gate, the rooms' walls
IZ = MH - 0.2
K.box('brick', -8.0, WY1 - 7.0, 8.0, WY1 - 0.6, IZ, MH + 10.0)
K.relief('light', 0.0, WY1 - 7.0, 0, -1, -0.1, 0.35, [(-4.2, MH), (4.2, MH), (4.2, MH + 9.4), (-4.2, MH + 9.4)])
K.opening('dark', 0.0, WY1 - 7.35, MH, 5.0, 7.6, 0, -1, 'pointed', 0.3)
K.box('tile', -4.0, WY1 - 7.5, 4.0, WY1 - 7.2, MH + 8.3, MH + 9.0)
K.box('light', -8.3, WY1 - 7.3, 8.3, WY1 - 0.3, MH + 9.95, MH + 10.4)
for k, x in enumerate((-6.2, 6.2)):
    K.opening('dark', x, WY1 - 7.0, MH, 1.2, 2.6, 0, -1, 'pointed', 0.3)
ROOMS = [(-16.5, -2.0, -9.0, 5.0), (-16.5, 5.0, -10.5, 10.5), (9.0, -2.0, 16.5, 5.0), (10.5, 5.0, 16.5, 10.5), (-16.5, -9.5, -11.0, -4.0), (11.0, -9.5, 16.5, -4.0)]
for k, (x0, y0, x1, y1) in enumerate(ROOMS):
    hgt = 1.6 + 0.6 * (k % 3)
    for (ax, ay, bx, by), tag in (((x0, y0, x1, y0), 's'), ((x0, y1, x1, y1), 'n')):
        K.box('brick', ax - 0.35, ay - 0.35, bx + 0.35, by + 0.35, IZ, MH + hgt)
    for ax in (x0, x1):
        K.box('brick', ax - 0.35, y0 + 0.35, ax + 0.35, y1 - 0.35, IZ, MH + hgt - 0.3)
    K.opening('dark', (x0 + x1) / 2, y0 - 0.35, MH, 1.0, min(1.9, hgt - 0.2), 0, -1, 'rect', 0.3)

# ------------------------------------------------------------------ orchards and mulberries round the mound, dry grass (scenery.py)


def keep_clear(x, y, r):
    xm, ym, rm = x / S, y / S, r / S
    sd = ((abs(xm - MC[0]) / (MA + rm)) ** 4 + (abs(ym - MC[1]) / (MB + rm)) ** 4) ** 0.25
    return sd < 1.06 or sample(PD, xm, ym) < 1.4 + rm or (abs(xm) < 4.2 + rm and ym < -10.0)


def flank_clear(x, y, r):
    xm, ym, rm = x / S, y / S, r / S
    sd = ((abs(xm - MC[0]) / MA) ** 4 + (abs(ym - MC[1]) / MB) ** 4) ** 0.25
    rd = math.hypot(max(abs(xm - (WX0 + WX1) / 2) - (WX1 - WX0) / 2, 0.0), max(abs(ym - (WY0 + WY1) / 2) - (WY1 - WY0) / 2, 0.0))
    return sd < 0.9 or rd < 4.5 + rm or sample(PD, xm, ym) < 1.4 + rm or (abs(xm) < 4.6 + rm and ym < -10.0)


def flank_ring(x, y):
    sd = ((abs(x / S - MC[0]) / MA) ** 4 + (abs(y / S - MC[1]) / MB) ** 4) ** 0.25
    return 6.0 * min(sd - 0.91, 1.1 - sd)


MOUND = Land(base=lambda x, y: hg(x / S, y / S) * S)                                # the mound for scenery.py, so scrub and tussocks sit on its flanks
FRUIT = ('#5f8a3c', '#6c9643', '#577f37')
for k, (cx, cy, r) in enumerate(((-33.0, -16.0, 8.0), (32.0, -10.0, 8.0), (-32.0, 24.0, 7.0), (30.0, 25.0, 8.0), (-14.0, -36.0, 5.0), (16.0, -36.0, 5.0), (0.0, 37.0, 6.0),
                                 (-25.0, -30.0, 5.5), (27.0, -27.0, 5.5), (-38.5, 5.0, 4.5), (38.5, 8.0, 4.5), (-15.0, 35.0, 5.0), (16.0, 36.0, 5.0))):
    wood(MOUND, (cx * S, cy * S, r * S), kind='broadleaf', size=2.4 * S, density=0.8, cap=70, seed=150 + k, colours=FRUIT, gaps=0.2, avoid=keep_clear)
wood(MOUND, flank_ring, kind='broadleaf', size=1.1 * S, density=0.5, cap=70, seed=171, colours=('#7d8a4a', '#6f7f42', '#879252'), edge=0.25, gaps=0.45, trunks=False, avoid=flank_clear)
grass_drifts(MOUND, None, size=0.6 * S, density=0.6, cap=340, seed=37, colours=('#a7a25f', '#b4ab6a', '#98984f'), avoid=flank_clear)

# ------------------------------------------------------------------ people
SPOTS = [(0.8, -24.0), (-1.0, -20.0), (1.2, -16.5), (-0.6, WY0 - 3.0), (1.5, -4.0), (-3.0, 2.0), (4.0, 7.0), (-1.0, WY1 - 8.5), (-12.0, 0.0), (12.5, 1.0),
         (-2.5, -31.0), (5.0, -30.5), (-20.0, -22.0), (22.0, -29.0), (-28.5, -4.0), (-29.0, 10.0)]
K.people([(x, y, hg(x, y)) for x, y in SPOTS], PL.people_scale(exaggerate=1.5), seed=1001)
K.build({'brick': M['hbBrick'], 'light': M['hbLight'], 'dark': M['hbDark'], 'tile': M['hbTile']}, name='hulbuk')

# turned so the gate and the ramp look at the camera
R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('ancient-khuttal-hulbuk')
