# Sebastia (Samaria), in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres: the acropolis
# hill and on its top the Temple of Augustus, its podium and its great stair, the stumps of its columns, three set
# up again; the Hellenistic round tower on the top's edge; the theatre's seats dug into the hill's flank; below,
# the colonnaded street with its inner row standing and its outer row in stumps, drums fallen on the paving;
# the basilica's colonnade on its terrace; olive groves round the hill and dry grass (scenery.py), visitors.
# Run: blender -b --factory-startup -P sebastia.py -- out.png 1024 out.blend [samples]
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
rng = random.Random(1809)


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


# ------------------------------------------------------------------ the plan: the acropolis hill, its temple and theatre, the colonnaded street below, the basilica
HC = (2.0, 14.0)                                # the hill: its middle, its half-sizes at the foot, its flat top's height
HA, HB, HH = 24.0, 19.0, 7.5
THC, ORCH = (-15.0, 6.0), 3.0                   # the theatre: the orchestra's middle and its floor, the seats rising up the hill
THA = math.atan2(HC[1] - THC[1], HC[0] - THC[0])
YS0, YS1 = -18.5, -11.5                         # the colonnaded street's two rows
BAS = (15.0, -6.0, 33.0, 4.0)                   # the basilica
GN, GR = 1001, 44.0
gx = np.linspace(-GR, GR, GN)
X, Y = np.meshgrid(gx, gx)
RR = np.hypot(X, Y)
n1, n2, n3 = fbm(X, Y, 7.0, 71), fbm(X, Y, 1.8, 72), fbm(X, Y, 16.0, 73)
SDH = (np.abs((X - HC[0]) / HA) ** 3 + np.abs((Y - HC[1]) / HB) ** 3) ** (1.0 / 3.0)
HM = HH * smooth((1.0 - SDH) / 0.5) + 0.25 * (n3 - 0.5) * smooth((1.0 - SDH) / 0.3)
TR_ = np.hypot(X - THC[0], Y - THC[1])
TA = np.angle(np.exp(1j * (np.arctan2(Y - THC[1], X - THC[0]) - THA)))
CAVEA = (np.abs(TA) < math.radians(98.0)) & (TR_ < 11.6) & (X < -8.0)                    # dug into the slope, short of the temple's stair
HM = np.where(TR_ < 3.2, ORCH, np.where(CAVEA, np.minimum(HM, ORCH + 0.42 * np.clip((TR_ - 3.2) / 0.8, 0.0, 11.0)), HM))   # the cavea dug into the slope
HM = np.where((TR_ < 3.6) | (CAVEA & (TR_ < 12.2)), HM, np.maximum(HM, 0.0))
HG = HM * smooth((REACH - 2.5 - RR) / 5.0)
PATHS = [[(3.5, -11.0), (3.5, 3.0)], [(-34.0, -15.0), (34.0, -15.0)], [(3.5, -18.5), (2.0, -30.0), (-1.0, -40.0)], [(-6.0, 2.0), (-12.0, 0.5), (-15.0, 2.5)]]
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
    img[:] = rgb('#a8a466') * (0.93 + 0.12 * n1)[..., None]                           # the groves' grass, its tones shading into each other
    img += (rgb('#b9976c') - img) * (0.55 * smooth((n3 - 0.5) / 0.25))[..., None]      # the red earth ploughed under the olives
    img += (rgb('#94995c') - img) * (0.4 * smooth((0.36 - n2) / 0.14))[..., None]
    grass = img.copy()
    img += (rgb('#c2b088') - img) * (0.5 * smooth((n2 - 0.55) / 0.15) * (SDH < 0.62))[..., None]   # the hill top's worn limestone ground
    street = (np.abs(Y - (YS0 + YS1) / 2) < (YS1 - YS0) / 2 - 0.4) & (np.abs(X) < 34.5)
    row = np.floor((X + 100.0) / 1.1)
    col = np.floor((Y + 100.0 + (row % 2) * 0.4) / 0.8)
    tone = (np.sin(row * 12.9898 + col * 78.233) * 43758.5453) % 1.0
    img[street] = (rgb('#d4c9ae') * (0.9 + 0.12 * tone)[..., None])[street]            # the colonnaded street's paving
    fill(img, (PD < 1.1) & ~street & (RR < REACH - 2.8), '#cfc09c')                    # the tracks
    bas = (X > BAS[0] + 0.5) & (X < BAS[2] - 0.5) & (Y > BAS[1] + 0.5) & (Y < BAS[3] - 0.5)
    pav = bas & (n2 > 0.52)                                                          # the basilica's floor: grass over it, its paving showing in patches
    img[pav] = (rgb('#c9bd9c') * (0.88 + 0.14 * tone)[..., None])[pav]
    orch = TR_ < 3.2
    img[orch] = (rgb('#d2c6a8') * (0.95 + 0.06 * n2)[..., None])[orch]
    rim = RR > REACH - 2.6
    img[rim] = grass[rim]                                                             # only grass at the rim
    return img


M['sbGround'] = picture('sbGround', ground_picture(), 2 * GR)
land = ground_tile(lambda x, y: hg(x / S, y / S) * S, [M['sbGround']], lambda z, nz, x, y: 0, rings=320, segs=960)
BEFORE = set(bpy.data.objects)

M['sbStone'] = ashlar('sbStone', '#d8c7a3', '#bfae8b', '#cdbb95', 1.0, 0.5, S)                  # the temple's and the theatre's limestone
M['sbPodium'] = ashlar('sbPodium', '#dccba6', '#a6977a', '#cfbc95', 1.6, 0.62, S)              # the podium's big coursed blocks
M['sbCol'] = cavity(material('sbCol', '#e6dac0', 0.6, vary='#d9cdb2', vary_scale=20, bump=0.3, bump_scale=200), 0.03, 0.5)   # the columns
M['sbRubble'] = rubble('sbRubble', '#c6b28c', '#a39070', 0.45, 0.25, S, vary='#b8a47f')
K = Kit(PL)


def gmin(pts):
    return min(hg(x, y) for x, y in pts)


def col(name, x, y, z, h, capital=True, k=1.0):
    """A column, k times the street's size: its plinth, its shaft (tapering), its capital when it stands whole."""
    r = 0.42 * k
    K.box('col', x - 0.55 * k, y - 0.55 * k, x + 0.55 * k, y + 0.55 * k, z - 0.4, z + 0.35 * k)
    lathe(name, M['sbCol'], [(r * S, 0.0), (0.86 * r * S, h * S), (0.0, h * S)], PL.p(x, y, z + 0.3 * k), segs=18, smooth=True)
    if capital:
        lathe(name + 'Neck', M['sbCol'], [(0.9 * r * S, 0.0), (1.25 * r * S, 0.35 * k * S), (0.0, 0.35 * k * S)], PL.p(x, y, z + 0.25 * k + h), segs=18, smooth=True)
        K.box('col', x - 0.6 * k, y - 0.6 * k, x + 0.6 * k, y + 0.6 * k, z + 0.55 * k + h, z + 0.9 * k + h)


def drum(name, x, y, z, a, L, r=0.42):
    """A fallen column drum lying on the ground, turned by a."""
    m = Matrix.Translation(PL.p(x, y, z + r)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Translation((0.0, 0.0, -L * S / 2))
    lathe(name, M['sbCol'], [(r * S, 0.0), (r * S, L * S), (0.0, L * S)], (0.0, 0.0, 0.0), segs=18, matrix=m)


# ------------------------------------------------------------------ the Temple of Augustus: its podium on the hill top, its great stair, its columns' stumps
TK = 1.3                                                                           # the temple drawn 1.3 times life, the landmark
TCX = 3.5
PX0, PY0, PX1, PY1 = TCX - 8.0 * TK, 11.5, TCX + 8.0 * TK, 11.5 + 12.0 * TK
PZ = HH + 3.6 * TK
pb = gmin([(PX0, PY0), (PX1, PY0), (PX0, PY1), (PX1, PY1), (PX0, (PY0 + PY1) / 2), (PX1, (PY0 + PY1) / 2), ((PX0 + PX1) / 2, PY1)]) - 0.4
K.box('podium', PX0, PY0, PX1, PY1, pb, PZ)
K.box('stone', PX0 - 0.4, PY0 - 0.4, PX1 + 0.4, PY1 + 0.4, pb - 0.05, HH + 0.95)              # its moulded base course
K.box('stone', PX0 - 0.15, PY0 - 0.15, PX1 + 0.15, PY1 + 0.15, PZ - 2.05, PZ - 1.75)          # a string course
K.box('stone', PX0 - 0.35, PY0 - 0.35, PX1 + 0.35, PY1 + 0.35, PZ - 0.55, PZ - 0.12)          # its cornice
SR, ST = 0.3 * TK, 0.54 * TK                                                       # the stair: each step's rise and tread
SX0, SX1, NST = TCX - 6.5 * TK, TCX + 6.5 * TK, 11
SY0 = PY0 - ST * NST + 0.3
for k in range(NST):                                                               # each step its own width so no faces meet
    K.box('stone', SX0 + 0.012 * k, SY0 + ST * k, SX1 - 0.012 * k, PY0 + 0.3, gmin([(SX0, SY0), (SX1, SY0), (TCX, SY0)]) - 0.4, HH + SR * (k + 1))
for s_ in (-1, 1):                                                                 # the stair's cheeks
    xc = SX0 - 0.95 if s_ < 0 else SX1 + 0.95
    zc = gmin([(xc, SY0 - 0.6), (xc, PY0)]) - 0.4
    K.prism_x('stone', xc - 0.9, xc + 0.9, [(SY0 - 0.6, zc), (PY0 + 0.2, zc), (PY0 + 0.2, PZ - 0.25), (SY0 - 0.6, HH + 0.62)])
for k in range(6):                                                                 # the peristyle's stumps round the podium's top, three set up again at the back
    for x, y in ((PX0 + 1.6 + (PX1 - PX0 - 3.2) * k / 5, PY0 + 1.6), (PX0 + 1.6 + (PX1 - PX0 - 3.2) * k / 5, PY1 - 1.6)):
        tall = y > PY0 + 5.0 and k in (0, 1, 2)
        col(f'tCol{k}{int(y)}', x, y, PZ, 6.2 * TK if tall else rng.uniform(0.4, 2.0), capital=tall, k=TK)
for k in range(1, 4):
    for x in (PX0 + 1.6, PX1 - 1.6):
        col(f'tColS{k}{int(x)}', x, PY0 + 1.6 + (PY1 - PY0 - 3.2) * k / 4, PZ, rng.uniform(0.4, 1.6), capital=False, k=TK)
CX0, CY0, CX1, CY1 = TCX - 5.2, PY0 + 4.0, TCX + 5.2, PY1 - 4.0                     # the cella's low walls
for x0, y0, x1, y1 in ((CX0, CY0, CX1, CY0 + 0.9), (CX0, CY1 - 0.9, CX1, CY1)):
    K.box('rubble', x0, y0, x1, y1, PZ - 0.2, PZ + rng.uniform(0.7, 1.2))
for x in (CX0, CX1 - 0.9):
    K.box('rubble', x, CY0 + 0.8, x + 0.9, CY1 - 0.8, PZ - 0.2, PZ + rng.uniform(0.6, 1.1))

# ------------------------------------------------------------------ the Hellenistic round tower on the hill top's edge
RTX, RTY = -14.0, 20.5
lathe('roundTower', M['sbRubble'], [(3.2 * S, 0.0), (3.0 * S, 5.4 * S), (0.0, 5.4 * S)], PL.p(RTX, RTY, gmin([(RTX + 3.2 * math.cos(a), RTY + 3.2 * math.sin(a)) for a in range(0, 7)]) - 0.4), segs=40)

# ------------------------------------------------------------------ the theatre: its seats rising up the slope, broken at the ends, the stage's footing
for j in range(10):
    r0 = 3.2 + 0.8 * j
    z1 = ORCH + 0.42 * (j + 1)
    a0, a1 = THA - math.radians(94.0 - 3.0 * (j % 3)), THA + math.radians(94.0 - 2.0 * (j % 2))
    n = 22 + 2 * j
    for i in range(n):
        if rng.random() < 0.12:
            continue
        t0, t1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        pts = [(THC[0] + r0 * math.cos(t0), THC[1] + r0 * math.sin(t0)), (THC[0] + (r0 + 0.8) * math.cos(t0), THC[1] + (r0 + 0.8) * math.sin(t0)),
               (THC[0] + (r0 + 0.8) * math.cos(t1), THC[1] + (r0 + 0.8) * math.sin(t1)), (THC[0] + r0 * math.cos(t1), THC[1] + r0 * math.sin(t1))]
        if z1 - gmin(pts) > 2.6 or max(p[0] for p in pts) > -8.0:                 # no seat high over the hill's falling sides, none by the stair
            continue
        K.solid('stone', pts, min(gmin(pts), z1 - 0.42) - 0.4, z1)
sx, sy = THC[0] - 4.6 * math.cos(THA), THC[1] - 4.6 * math.sin(THA)               # the stage's footing across the front
K.turned_box('stone', sx, sy, 12.0, 1.8, gmin([(sx, sy)]) - 0.6, ORCH + 0.9, THA + math.pi / 2)

# ------------------------------------------------------------------ the colonnaded street: the inner row standing, the outer row in stumps, drums fallen
for y in (YS0, YS1):
    K.box('stone', -34.0, y - 0.75, 34.0, y + 0.75, gmin([(-34.0, y), (34.0, y), (0.0, y)]) - 0.4, max(hg(x, y) for x in range(-34, 35, 4)) + 0.25)
CXS = [-32.3 + 3.4 * k for k in range(20)]
ZS = max(hg(x, y) for x in range(-34, 35, 4) for y in (YS0, YS1)) + 0.25
for k, x in enumerate(CXS):
    if math.hypot(x, YS1) < REACH - 3.0 and rng.random() > 0.12:
        whole = rng.random() < 0.78
        col(f'nCol{k}', x, YS1, ZS, 5.6 if whole else rng.uniform(1.2, 3.6), capital=whole)
    if math.hypot(x, YS0) < REACH - 3.0 and rng.random() > 0.45:
        col(f'sCol{k}', x, YS0, ZS, rng.uniform(0.4, 1.8), capital=False)
for k, (x, y, a) in enumerate(((-21.0, -14.0, 0.3), (-4.5, -16.2, -0.2), (12.0, -13.6, 0.5), (24.0, -16.5, -0.4), (-28.0, -21.5, 1.2), (19.0, -21.0, 0.9))):
    drum(f'drum{k}', x, y, hg(x, y) if abs(y + 15.0) > 3.4 else ZS, a, rng.uniform(1.6, 2.6))
K.box('col', -9.0, -15.6, -7.8, -14.4, ZS - 0.1, ZS + 0.5)                       # a capital lying in the street

# ------------------------------------------------------------------ the basilica on its terrace: its walls' footings, its colonnade round the floor
bx0, by0, bx1, by1 = BAS
zb = gmin([(bx0, by0), (bx1, by0), (bx0, by1), (bx1, by1)])
for x0, y0, x1, y1 in ((bx0, by0, bx1, by0 + 0.8), (bx0, by1 - 0.8, bx1, by1), (bx0, by0 + 0.7, bx0 + 0.8, by1 - 0.7), (bx1 - 0.8, by0 + 0.7, bx1, by1 - 0.7)):
    K.box('rubble', x0, y0, x1, y1, zb - 0.4, zb + rng.uniform(0.5, 0.9))
for k in range(6):
    for y in (by0 + 2.4, by1 - 2.4):
        x = bx0 + 2.6 + (bx1 - bx0 - 5.2) * k / 5
        tall = y < by0 + 3.0 and k in (1, 2, 3, 4)
        col(f'bCol{k}{int(y)}', x, y, zb, 5.0 if tall else rng.uniform(0.3, 1.5), capital=tall)
for k, x in enumerate((bx0 + 2.6, bx1 - 2.6)):                                         # the colonnade's ends
    col(f'bColE{k}', x, (by0 + by1) / 2, zb, rng.uniform(0.5, 1.4), capital=False)
drum('bDrum0', bx0 + 7.0, by0 + 4.6, zb, 0.6, 2.2)

# ------------------------------------------------------------------ the olive groves round the hill and on its slopes, dry grass (scenery.py)
LANDS = Land(base=lambda x, y: hg(x / S, y / S) * S)


def keep_clear(x, y, r):
    xm, ym, rm = x / S, y / S, r / S
    return (abs(ym + 15.0) < 5.6 + rm or (PX0 - 3.0 - rm < xm < PX1 + 3.0 + rm and SY0 - 3.0 - rm < ym < PY1 + 2.5 + rm)
            or (SX0 - 2.6 - rm < xm < SX1 + 2.6 + rm and -11.0 < ym < SY0) or math.hypot(xm - THC[0], ym - THC[1]) < 12.6 + rm
            or (BAS[0] - 0.8 - rm < xm < BAS[2] + 0.8 + rm and BAS[1] - 0.8 - rm < ym < BAS[3] + 0.8 + rm)
            or math.hypot(xm - RTX, ym - RTY) < 4.0 + rm or sample(PD, xm, ym) < 1.2 + rm)


OLIVE = ('#7c8c58', '#6f8150', '#8a9963')
for k, (cx, cy, r) in enumerate(((-28.0, -30.0, 8.0), (25.0, -30.0, 8.0), (-16.0, -5.0, 9.0), (18.0, 8.0, 8.0), (-24.0, 22.0, 9.0), (20.0, 26.0, 9.0),
                                 (0.0, 35.0, 9.0), (-33.0, 6.0, 6.0), (34.0, 8.0, 6.0), (-10.0, -31.0, 5.5), (12.0, -31.0, 5.5), (-4.0, 3.0, 4.0))):
    wood(LANDS, (cx * S, cy * S, r * S), kind='broadleaf', size=2.2 * S, density=1.4, cap=150, seed=80 + k, colours=OLIVE, gaps=0.08, edge=0.25, avoid=keep_clear)
grass_drifts(LANDS, None, size=0.55 * S, density=1.0, cap=1000, seed=47, colours=('#a7a25f', '#b4ab6a', '#98984f'), avoid=keep_clear)

# ------------------------------------------------------------------ visitors on the street, the stair, the podium, in the theatre and the basilica
SPOTS = [(-18.0, -15.4), (-6.0, -14.6), (8.0, -15.8), (21.0, -14.8), (30.0, -15.2), (3.0, -6.0), (1.5, 4.4), (6.5, 6.6), (4.0, 9.6), (0.0, 13.6), (11.5, 21.0),
         (-15.0, 6.5), (-11.0, 9.5), (-17.5, 10.0), (20.0, -1.0), (27.0, 1.5), (-1.0, -28.0)]


def zat(x, y):
    """What a visitor stands on: the street's paving, a step of the stair, the podium, a row of seats, or the ground."""
    tr, ta = math.hypot(x - THC[0], y - THC[1]), math.atan2(y - THC[1], x - THC[0]) - THA
    if abs(y + 15.0) < 3.4 and abs(x) < 34.0:
        return ZS
    if SX0 < x < SX1 and SY0 <= y < PY0:
        return HH + SR * (min(int((y - SY0) / ST), NST - 1) + 1)
    if PX0 < x < PX1 and PY0 <= y < PY1:
        return PZ
    if 3.2 <= tr < 11.2 and abs(math.atan2(math.sin(ta), math.cos(ta))) < math.radians(90.0):
        return ORCH + 0.42 * (int((tr - 3.2) / 0.8) + 1)
    return hg(x, y)


K.people([(x, y, zat(x, y)) for x, y in SPOTS], PL.people_scale(exaggerate=1.5), seed=1809)
K.build({'stone': M['sbStone'], 'podium': M['sbPodium'], 'col': M['sbCol'], 'rubble': M['sbRubble']}, name='sebastia')

# turned so the street and the stair look at the camera
R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('sebastia')
