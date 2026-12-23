# Djerba in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and drawn closer
# together than it is: the island's settlement pattern. The Fadhloun Mosque, whitewashed and sculpted:
# its prayer hall under rows of barrel vaults, sloping buttresses, the mihrab's little dome, its squat
# tapering minaret with the rounded cap, the stair up the wall to the roof, the court behind and the
# ablutions' domed rooms. A menzel, the fortified farmhouse round its court, its vaulted rooms and the
# domed corner room, its covered gate. The little white mosque on the shore. Fields parted by tabias,
# the earth banks crowned with prickly pear; olive groves (scenery.py's wood), date palms, dry grass in
# drifts (scenery.py); the sandy tracks; the shallow sea with two fishing boats; people.
# Run: blender -b --factory-startup -P djerba.py -- out.png 1024 out.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood, grass_drifts
import numpy as np

setup(base=False)
PL = Plan(0.04)
S = PL.S
REACH = PL.reach
rng = random.Random(1640)
WZ = -0.3                                      # the sea
TOPH = 0.35                                    # the island's ground above it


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
HALL = (-14.0, -2.0, 6.0, 8.0)                 # the Fadhloun Mosque's prayer hall
COURT = (-14.0, 8.0, 6.0, 18.0)                # its court
MENZEL = (17.0, 3.0, 30.0, 15.0)
SHRINE = (14.0, -16.5)                         # the little mosque on the shore
GN, GR = 901, 38.5
gx = np.linspace(-GR, GR, GN)
X, Y = np.meshgrid(gx, gx)
RR = np.hypot(X, Y)
n1, n2, n3 = fbm(X, Y, 7.0, 61), fbm(X, Y, 1.8, 62), fbm(X, Y, 16.0, 63)
SHORE = -23.0 + 2.0 * np.sin(X / 8.0 + 0.7) + 1.1 * np.sin(X / 3.9) + 2.0 * (fbm(X, 0.3 * X, 9.0, 64) - 0.5)
UP = Y - SHORE
TABIAS = [[(-33.0, 21.0), (-20.0, 23.0), (-9.0, 24.5), (4.0, 23.5), (14.0, 22.0), (26.0, 20.0), (33.0, 12.0)],
          [(-20.0, 23.0), (-22.0, 31.0), (-19.0, 37.0)], [(-9.0, 24.5), (-6.0, 32.0), (-8.0, 37.0)], [(4.0, 23.5), (7.0, 31.0), (6.0, 37.0)],
          [(-35.0, -4.0), (-27.0, -2.0), (-23.0, 8.0), (-20.0, 23.0)], [(27.0, -8.0), (35.0, -4.0)], [(26.0, 20.0), (23.0, 28.0), (24.0, 36.0)]]
BD = np.full(X.shape, 1e9)
for t in TABIAS:
    BD = np.minimum(BD, poly_dist(X, Y, t))
BANK = 1.0 * smooth(1.0 - BD / 1.5) * smooth((REACH - 5.0 - RR) / 4.0)
LANDH = TOPH * smooth((UP - 2.0) / 3.0) * smooth((REACH - 1.5 - RR) / 3.0) + BANK
HG = np.where(UP < 0.0, WZ, WZ + (LANDH - WZ) * smooth(UP / 1.2))
PATHS = [[(-26.0, -10.0), (-17.0, -7.5), (-8.0, -8.0), (3.0, -6.5), (10.0, -8.5), (13.0, -12.5)], [(3.0, -6.5), (11.0, -2.0), (23.5, 0.0)],
         [(-26.0, -10.0), (-31.0, -13.0)], [(23.5, 0.0), (29.0, -3.0), (31.0, -9.0)], [(-8.0, -8.0), (-9.0, -16.0)]]
PD = np.full(X.shape, 1e9)
for p in PATHS:
    PD = np.minimum(PD, poly_dist(X, Y, p))
INSIDE = ((X > COURT[0]) & (X < COURT[2]) & (Y > COURT[1]) & (Y < COURT[3])) | ((X > MENZEL[0]) & (X < MENZEL[2]) & (Y > MENZEL[1]) & (Y < MENZEL[3]))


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
    img[:] = rgb('#ccab78') * (0.94 + 0.1 * n1)[..., None]                           # the sandy soil, its tones shading into each other
    img += (rgb('#bf9c6c') - rgb('#ccab78')) * (0.7 * smooth((n3 - 0.45) / 0.35))[..., None]
    img += (rgb('#c6b47f') - rgb('#ccab78')) * (0.5 * smooth((0.4 - n3) / 0.3))[..., None]
    soil = img.copy()
    img += (rgb('#b88f5e') - rgb('#ccab78')) * (0.8 * smooth(BANK / 0.5))[..., None]  # the banks' redder earth
    fill(img, (PD < 1.1), '#e4d4ac')                                                  # the sandy tracks
    fill(img, (PD < 1.1) & (n2 > 0.66), '#dccb9f')
    fill(img, INSIDE, '#e7dcc2')                                                      # the courts, swept and pale
    fill(img, (UP >= 0.0) & (UP < 4.0), '#ecdcb4')                                    # the beach
    fill(img, (UP >= 0.0) & (UP < 4.0) & (n2 > 0.6), '#e3d2a8')
    sea = (rgb('#2f8f9e') * (0.95 + 0.08 * n1)[..., None] + (rgb('#62bcb3') - rgb('#2f8f9e')) * smooth((UP + 7.0) / 7.0)[..., None])
    img[UP < 0.0] = sea[UP < 0.0]
    rim = (RR > REACH - 2.6) & (UP >= 4.0)
    img[rim] = soil[rim]                                                              # only the plain soil or the sea at the rim
    return img


IMG = ground_picture()
M['djGround'] = picture('djGround', IMG, 2 * GR)
M['djSea'] = picture('djSea', IMG, 2 * GR, rough=0.3, vary=0.03, bump=0.05)
M['djBank'] = cavity(material('djBank', '#c3a06f', 0.95, vary='#b8956a', vary_scale=40, bump=0.6, bump_scale=200), 0.04, 0.6)
land = ground_tile(lambda x, y: hg(x / S, y / S) * S, [M['djGround'], M['djSea'], M['djBank']],
                   lambda z, nz, x, y: 1 if z / S < WZ + 0.02 else (2 if nz < 0.6 else 0), rings=320, segs=960)
BEFORE = set(bpy.data.objects)

M['djLime'] = cavity(material('djLime', '#f2efe7', 0.75, vary='#e6e2d8', vary_scale=18, bump=0.3, bump_scale=150), 0.05, 0.62)   # whitewash
M['djDark'] = material('djDark', '#45403a', 0.85)
M['djBlue'] = material('djBlue', '#2f6fa8', 0.55)
M['djCactus'] = material('djCactus', '#6d8d4c', 0.7, vary='#7a9a55', vary_scale=60, bump=0.3, bump_scale=300)
M['djPalm'] = material('djPalm', '#5f8a3a', 0.8, vary='#6f9842', vary_scale=40, bump=0.4, bump_scale=300)
M['djHull'] = material('djHull', '#eeeae0', 0.55)
M['djSail'] = material('djSail', '#efe6cf', 0.8)
K = Kit(PL)


def zfoot(x0, y0, x1, y1):
    return min(hg(x, y) for x in (x0, (x0 + x1) / 2, x1) for y in (y0, (y0 + y1) / 2, y1)) - 0.3


def round_top(pts, z, r, name, closed=True):
    """The rounded lime coping along a wall's top: a tube half sunk in it."""
    P = [PL.p(x, y, z) for x, y in pts] + ([PL.p(pts[0][0], pts[0][1], z)] if closed else [])
    tube(name, M['djLime'], P, r * S)


def squircle_dome(cx, cy, z, half, rise, name):
    """A rounded cap on a square: rings of rounded squares closing to the top."""
    bm = bmesh.new()
    rows = []
    n = 24
    for i in range(9):
        t = i / 8
        h = half * math.cos(t * math.pi / 2) ** 0.8
        row = []
        for k in range(n):
            a = 2 * math.pi * k / n
            c, s_ = math.cos(a), math.sin(a)
            row.append(bm.verts.new(PL.p(cx + h * math.copysign(abs(c) ** 0.45, c), cy + h * math.copysign(abs(s_) ** 0.45, s_), z + rise * math.sin(t * math.pi / 2))))
        rows.append(row)
    for a_, b_ in zip(rows, rows[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a_[k], a_[j], b_[j], b_[k]))
    bm.faces.new(list(reversed(rows[0])))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    finish(name, bm, M['djLime'], smooth_all=True)


def minaret(cx, cy, zb, b0, b1, h, name):
    """A squat minaret tapering from b0 to b1 across, its gallery's rounded parapet and the rounded cap."""
    bm = K.bm('lime')
    add_prism(bm, [bm.verts.new(PL.p(cx + u * b0 / 2, cy + v * b0 / 2, zb)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
              [bm.verts.new(PL.p(cx + u * b1 / 2, cy + v * b1 / 2, zb + h)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    e = b1 / 2 + 0.25
    K.box('lime', cx - e, cy - e, cx + e, cy + e, zb + h - 0.1, zb + h + 0.9)
    round_top([(cx - e, cy - e), (cx + e, cy - e), (cx + e, cy + e), (cx - e, cy + e)], zb + h + 0.9, 0.22, name + 'Coping')
    K.box('lime', cx - b1 * 0.32, cy - b1 * 0.32, cx + b1 * 0.32, cy + b1 * 0.32, zb + h + 0.8, zb + h + 2.0)
    squircle_dome(cx, cy, zb + h + 1.95, b1 * 0.36, b1 * 0.42, name + 'Cap')
    for k in range(2):
        f = 0.35 + 0.3 * k
        K.opening('dark', cx, cy - (b0 + (b1 - b0) * f) / 2, zb + h * f, 0.3, 0.9, 0, -1, 'round', 0.3)


def walls(x0, y0, x1, y1, z0, h, sides, name, t=0.8):
    """Lime walls round a rectangle, `sides` of 'swne', with the rounded coping: the walls along x run past
    the corners, those along y stop at their inner faces, so no two tops ever lie on each other."""
    for side in sides:
        if side in 'sn':
            y = y0 if side == 's' else y1
            K.box('lime', x0 - t / 2, y - t / 2, x1 + t / 2, y + t / 2, z0, z0 + h)
            round_top([(x0 - t / 2, y), (x1 + t / 2, y)], z0 + h, t / 2 + 0.02, name + side, closed=False)
        else:
            x = x0 if side == 'w' else x1
            ya = y0 + (t / 2 if 's' in sides else -t / 2)
            yb = y1 - (t / 2 if 'n' in sides else -t / 2)
            K.box('lime', x - t / 2, ya, x + t / 2, yb, z0, z0 + h)
            round_top([(x, ya), (x, yb)], z0 + h, t / 2 + 0.02, name + side, closed=False)


def dome(name, x, y, z, r, rise):
    lathe(name, M['djLime'], [(r * S * math.cos(t * math.pi / 2) ** 0.8, rise * S * math.sin(t * math.pi / 2)) for t in [i / 10 for i in range(11)]],
          PL.p(x, y, z), segs=40, smooth=True)


# ------------------------------------------------------------------ the Fadhloun Mosque
hx0, hy0, hx1, hy1 = HALL
zm = zfoot(hx0 - 2.0, hy0 - 2.0, hx1 + 8.0, COURT[3] + 1.0)
HZ = zm + 4.6
K.box('lime', hx0, hy0, hx1, hy1, zm, HZ)
round_top([(hx0, hy0), (hx1, hy0), (hx1, hy1), (hx0, hy1)], HZ, 0.42, 'hallCoping')
for k in range(4):                                                               # the roof's barrel vaults
    a0, a1 = hx0 + 0.5 + k * 4.75, hx0 + 0.5 + (k + 1) * 4.75 - 0.25
    K.prism_y('lime', hy0 + 0.5, hy1 - 0.5, [(a0, HZ - 0.05)] + [(a0 + (a1 - a0) * i / 12, HZ + 1.0 * math.sin(math.pi * i / 12)) for i in range(13)] + [(a1, HZ - 0.05)])
K.box('lime', hx1 - 4.3, hy0 + 1.4, hx1 - 0.7, hy0 + 5.0, HZ - 0.1, HZ + 1.5)                         # the mihrab's dome on its square
round_top([(hx1 - 4.3, hy0 + 1.4), (hx1 - 0.7, hy0 + 1.4), (hx1 - 0.7, hy0 + 5.0), (hx1 - 4.3, hy0 + 5.0)], HZ + 1.5, 0.3, 'mihrabCoping')
dome('mihrabDome', hx1 - 2.5, hy0 + 3.2, HZ + 1.45, 1.55, 1.5)
for k, x in enumerate((hx0 + 1.8, hx0 + 5.9, hx0 + 10.0, hx0 + 14.1, hx0 + 18.2)):                          # sloping buttresses along the front
    hb = 4.2 + rng.uniform(-0.3, 0.2)
    K.side_prism('lime', x + rng.uniform(-0.2, 0.2), hy0, 0, -1, 1.0, [(-0.1, zm), (1.5, zm), (1.2, zm + 0.9), (0.5, zm + hb - 0.6), (0.15, zm + hb - 0.05), (-0.1, zm + hb)])
for x in (hx0 + 4.0, hx0 + 12.1):
    K.opening('door', x, hy0, hg(x, hy0 - 1.0), 1.3, 2.3, 0, -1, 'round', 0.3)
for x in (hx0 + 8.0, hx0 + 16.1):
    K.opening('dark', x, hy0, hg(x, hy0 - 1.0) + 2.0, 0.6, 1.0, 0, -1, 'round', 0.3)
SZ = HZ - zm                                                                       # the stair up the west wall to the roof
STEPS = [(hy0 + 0.6, zm)]
for i in range(12):
    STEPS += [(hy0 + 0.6 + 0.62 * i, zm + 0.3 + SZ * (i + 1) / 12), (hy0 + 0.6 + 0.62 * (i + 1), zm + 0.3 + SZ * (i + 1) / 12)]
K.prism_x('lime', hx0 - 1.5, hx0 + 0.05, STEPS + [(hy0 + 0.6 + 0.62 * 12, zm)])
cx0, cy0, cx1, cy1 = COURT                                                         # the court's walls, the gate
walls(cx0, cy0, cx1, cy1, zm, 3.2, 'wne', 'court')
K.opening('door', cx1 + 0.4, (cy0 + cy1) / 2, zm + 0.3, 1.4, 2.4, 1, 0, 'round', 0.3)
minaret(hx0 - 1.6, cy0 + 2.4, zm, 3.6, 2.8, 8.6, 'minaret')
K.box('lime', hx1, hy0 + 0.6, hx1 + 7.0, hy0 + 7.6, zm, zm + 3.3)                  # the ablutions' rooms and their domes
round_top([(hx1, hy0 + 0.6), (hx1 + 7.0, hy0 + 0.6), (hx1 + 7.0, hy0 + 7.6), (hx1, hy0 + 7.6)], zm + 3.3, 0.36, 'ablCoping')
for k, (dx, dy) in enumerate(((hx1 + 2.0, hy0 + 2.6), (hx1 + 5.0, hy0 + 2.6), (hx1 + 3.5, hy0 + 5.7))):
    dome(f'ablDome{k}', dx, dy, zm + 3.25, 1.25, 1.15)
K.opening('door', hx1 + 3.5, hy0 + 0.6, hg(hx1 + 3.5, hy0 - 0.4), 1.1, 2.1, 0, -1, 'round', 0.3)

# ------------------------------------------------------------------ the menzel
mx0, my0, mx1, my1 = MENZEL
zz = zfoot(mx0, my0 - 2.5, mx1, my1)
walls(mx0, my0, mx1, my1, zz, 4.2, 'swne', 'menzel')
K.box('lime', mx0 + 0.4, my1 - 4.2, mx1 - 0.4, my1 - 0.4, zz, zz + 3.6)                # the rooms along the back, their vaults
for k in range(3):
    a0, a1 = mx0 + 0.6 + k * 4.0, mx0 + 0.6 + (k + 1) * 4.0 - 0.3
    K.prism_y('lime', my1 - 4.0, my1 - 0.6, [(a0, zz + 3.55)] + [(a0 + (a1 - a0) * i / 12, zz + 3.6 + 1.0 * math.sin(math.pi * i / 12)) for i in range(13)] + [(a1, zz + 3.55)])
K.box('lime', mx1 - 4.2, my0 + 0.4, mx1 - 0.4, my1 - 4.2, zz, zz + 3.6)               # the rooms down the east side
K.prism_x('lime', mx1 - 4.0, mx1 - 0.6, [(my0 + 0.8, zz + 3.55)] + [(my0 + 0.8 + (my1 - my0 - 5.4) * i / 12, zz + 3.6 + 1.0 * math.sin(math.pi * i / 12)) for i in range(13)]
          + [(my1 - 4.6, zz + 3.55)])
K.box('lime', mx1 - 4.6, my1 - 4.6, mx1 + 0.6, my1 + 0.6, zz, zz + 5.8)                # the domed corner room
round_top([(mx1 - 4.6, my1 - 4.6), (mx1 + 0.6, my1 - 4.6), (mx1 + 0.6, my1 + 0.6), (mx1 - 4.6, my1 + 0.6)], zz + 5.8, 0.36, 'cornerCoping')
dome('cornerDome', mx1 - 2.0, my1 - 2.0, zz + 5.75, 2.1, 1.9)
gx0 = (mx0 + mx1) / 2 - 2.2                                                       # the covered gate
K.box('lime', gx0, my0 - 2.4, gx0 + 4.4, my0 + 0.3, zz, zz + 3.4)
K.prism_x('lime', gx0 + 0.2, gx0 + 4.2, [(my0 - 2.2, zz + 3.35)] + [(my0 - 2.2 + 2.3 * i / 10, zz + 3.4 + 0.7 * math.sin(math.pi * i / 10)) for i in range(11)] + [(my0 + 0.1, zz + 3.35)])
K.opening('door', gx0 + 2.2, my0 - 2.4, hg(gx0 + 2.2, my0 - 3.0), 1.5, 2.5, 0, -1, 'round', 0.3)
for x in (mx0 + 2.5, mx1 - 2.5):
    K.opening('dark', x, my0 - 0.4, zz + 2.6, 0.5, 0.7, 0, -1, 'rect', 0.3)
wx, wy = mx0 + 4.5, my0 + 4.0
annulus('well', M['djLime'], 0.85 * S, 0.5 * S, PL.p(0, 0, hg(wx, wy) - 0.2).z, PL.p(0, 0, hg(wx, wy) + 0.8).z, segs=24, center=PL.xy(wx, wy))
cylinder('wellDark', M['djDark'], 0.52 * S, 0.7 * S, PL.p(wx, wy, hg(wx, wy) - 0.3), segs=24)

# ------------------------------------------------------------------ the little mosque on the shore
sx, sy = SHRINE
zs = zfoot(sx - 6.0, sy - 3.5, sx + 4.0, sy + 3.5)
K.box('lime', sx - 3.5, sy - 3.0, sx + 3.5, sy + 3.0, zs, zs + 3.6)
round_top([(sx - 3.5, sy - 3.0), (sx + 3.5, sy - 3.0), (sx + 3.5, sy + 3.0), (sx - 3.5, sy + 3.0)], zs + 3.6, 0.32, 'shrineCoping')
K.box('lime', sx - 1.9, sy - 1.9, sx + 1.9, sy + 1.9, zs + 3.5, zs + 4.4)
dome('shrineDome', sx, sy, zs + 4.35, 1.75, 1.7)
minaret(sx - 4.6, sy + 2.0, zs, 2.4, 1.9, 6.4, 'shrineMinaret')
K.opening('door', sx + 1.0, sy - 3.0, hg(sx + 1.0, sy - 3.6), 1.1, 2.1, 0, -1, 'round', 0.3)
K.opening('dark', sx - 1.6, sy - 3.0, zs + 1.9, 0.5, 0.9, 0, -1, 'round', 0.3)

# ------------------------------------------------------------------ fishing boats


def boat(cx, cy, head, L, B, name, sail=True):
    c, s_ = math.cos(head), math.sin(head)

    def P(u, v, z):
        return PL.p(cx + c * u - s_ * v, cy + s_ * u + c * v, WZ + z)

    bm = bmesh.new()
    rings, top = [], []
    N = 12
    for k in range(N + 1):
        t = k / N
        u = (t - 0.5) * L
        w = max(B / 2 * math.sin(math.pi * (0.12 + 0.88 * t)) ** 0.6, 0.04)
        zd = 0.55 + 0.45 * t ** 3 + 0.2 * (1 - t) ** 2
        zk = -0.4 * math.sin(math.pi * (0.06 + 0.88 * t)) ** 0.5
        rings.append([bm.verts.new(P(u, v, z)) for v, z in ((-w, zd), (-0.8 * w, 0.05), (0.0, zk), (0.8 * w, 0.05), (w, zd))])
        top.append((u, w, zd))
    for a, b in zip(rings, rings[1:]):
        for j in range(4):
            bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
        bm.faces.new((a[4], b[4], b[0], a[0]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    finish(name + 'Hull', bm, M['djHull'], smooth_sides=True)
    for side in (-1, 1):
        tube(f'{name}Rail{side}', M['djBlue'], [P(u, side * w, zd + 0.04) for u, w, zd in top], 0.07 * S)
    if not sail:
        return
    tube(name + 'Mast', M['trunk'], [P(0.1 * L, 0.0, 0.4), P(0.1 * L + 0.3, 0.0, 4.6)], 0.08 * S)
    T, Pk, C = (0.42 * L, 0.0, 1.0), (-0.3 * L, 0.0, 5.2), (-0.36 * L, 0.0, 1.1)
    tube(name + 'Yard', M['trunk'], [P(0.47 * L, 0.0, 0.8), P(-0.34 * L, 0.0, 5.4)], 0.07 * S)
    bm = bmesh.new()
    n, vv = 8, {}
    for i in range(n + 1):
        for j in range(n + 1 - i):
            a_, b_ = i / n, j / n
            bulge = 1.2 * max(a_ * b_ * (1.0 - a_ - b_), 0.0) ** (1.0 / 3.0)
            vv[i, j] = bm.verts.new(P(T[0] + a_ * (Pk[0] - T[0]) + b_ * (C[0] - T[0]), bulge, T[2] + a_ * (Pk[2] - T[2]) + b_ * (C[2] - T[2])))
    for i in range(n):
        for j in range(n - i):
            bm.faces.new((vv[i, j], vv[i + 1, j], vv[i, j + 1]))
            if j < n - i - 1:
                bm.faces.new((vv[i + 1, j], vv[i + 1, j + 1], vv[i, j + 1]))
    finish(name + 'Sail', bm, M['djSail'], smooth_all=True)


boat(-10.0, -28.5, 0.2, 7.0, 2.2, 'boatA')
boat(5.0, -30.0, -2.8, 6.0, 2.0, 'boatB', sail=False)

# ------------------------------------------------------------------ prickly pear along the tabias
bm = bmesh.new()
for t in TABIAS:
    for (ax, ay), (bx, by) in zip(t, t[1:]):
        L = math.hypot(bx - ax, by - ay)
        for k in range(int(L / 1.5)):
            if rng.random() < 0.3:
                continue
            f = (k + rng.uniform(0.2, 0.8)) * 1.5 / L
            x, y = ax + (bx - ax) * f + rng.uniform(-0.3, 0.3), ay + (by - ay) * f + rng.uniform(-0.3, 0.3)
            if PL.r(x, y) > REACH - 6.0:
                continue
            z = hg(x, y)
            for _ in range(rng.randint(3, 6)):
                a, tilt = rng.uniform(0, math.pi), rng.uniform(-0.5, 0.5)
                c = PL.p(x + rng.uniform(-0.5, 0.5), y + rng.uniform(-0.5, 0.5), z + rng.uniform(0.3, 1.1))
                bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=Matrix.Translation(c) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'Y')
                                           @ Matrix.Diagonal((0.5 * S, 0.16 * S, 0.62 * S, 1)))
finish('pricklyPear', bm, M['djCactus'], smooth_all=True)

# ------------------------------------------------------------------ date palms, olive groves and dry grass (scenery.py)
RECTS = [(HALL[0] - 4.0, HALL[1] - 3.0, HALL[2] + 8.5, COURT[3] + 1.0), (MENZEL[0] - 1.0, MENZEL[1] - 3.4, MENZEL[2] + 1.2, MENZEL[3] + 1.2),
         (SHRINE[0] - 6.5, SHRINE[1] - 4.0, SHRINE[0] + 4.5, SHRINE[1] + 4.0)]


def blocked(xm, ym, rm):
    if any(a - rm < xm < c + rm and b - rm < ym < d + rm for a, b, c, d in RECTS):
        return True
    return sample(UP, xm, ym) < 5.0 + rm or sample(BD, xm, ym) < 1.8 + rm or sample(PD, xm, ym) < 1.2 + rm


OCC = []
for cx, cy, n in ((31.0, 0.0, 2), (-27.0, -12.0, 2), (22.0, -11.0, 2), (-2.0, 22.0, 2), (-29.0, 5.0, 2), (5.0, -14.0, 1), (14.0, 19.0, 2)):
    for _ in range(n * 14):
        if n <= 0:
            break
        x, y = cx + rng.gauss(0, 2.6), cy + rng.gauss(0, 2.6)
        if PL.r(x, y) < REACH - 4.5 and not blocked(x, y, 1.5) and all(math.hypot(x - a, y - b) > 3.0 for a, b in OCC):
            OCC.append((x, y))
            K.palm(x, y, rng.uniform(6.5, 9.0), z=hg(x, y) - 0.2, name=f'palm{len(OCC)}')
            n -= 1


def keep_clear(x, y, r):
    xm, ym, rm = x / S, y / S, r / S
    return blocked(xm, ym, rm) or any(math.hypot(xm - a, ym - b) < 2.5 + rm for a, b in OCC)


OLIVE = ('#7f8d5a', '#8c9864', '#6f7f4e')
for k, (cx, cy, r) in enumerate(((-28.0, 8.0, 7.0), (-14.0, 29.0, 6.0), (0.0, 29.0, 6.0), (-27.0, 22.0, 5.0), (17.0, 28.0, 6.0), (31.0, 6.0, 4.0), (-27.0, -17.0, 4.0), (-17.0, -14.5, 5.5))):
    wood(None, (cx * S, cy * S, r * S), kind='broadleaf', size=2.4 * S, density=0.4, cap=40, seed=90 + k, colours=OLIVE, gaps=0.15, avoid=keep_clear)
grass_drifts(None, None, size=0.55 * S, density=0.5, cap=260, seed=33, colours=('#a7a25f', '#b4ab6a', '#98984f'), avoid=keep_clear)

# ------------------------------------------------------------------ people
SPOTS = [(hx0 + 4.0, hy0 - 1.6), (hx0 + 5.0, hy0 - 2.3), (-3.0, -7.0), (8.0, -7.6), (hx1 + 3.5, hy0 - 1.4), (0.0, 13.0), (-6.0, 11.0), (gx0 + 2.2, my0 - 3.6), (gx0 + 0.5, my0 - 4.2),
         (mx0 + 5.0, my0 + 4.5), (mx0 + 7.5, my0 + 3.0), (sx + 1.5, sy - 4.0), (sx - 1.0, sy - 4.6), (12.0, -2.5), (27.0, -2.0), (-21.0, -9.0), (-7.0, -21.5), (1.5, -18.5)]
K.people([(x, y, hg(x, y)) for x, y in SPOTS], PL.people_scale(exaggerate=1.5), seed=1640)
K.build({'lime': M['djLime'], 'dark': M['djDark'], 'door': M['djBlue'], 'palm': M['djPalm']}, name='djerba')

# turned so the mosque's front and the shore look at the camera
R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('djerba')
