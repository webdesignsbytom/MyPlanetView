# Old Nisa (Mithradatkirt), the Parthian kings' citadel, in the high-quality look (hq.py, parts.py, scenery.py),
# laid out in metres: the natural hill raised into a flat-topped mound, the five straight runs of its mud-brick
# wall on the edge with their square towers, the gate in the front run and the ramp climbing to it; on the
# top, dug out of the debris, the Square Hall with its four clustered piers, the Round Hall (a round hall in a
# square block, its corners filled) and the Square House of storerooms round its court; the clay worn into
# gullies down the flanks; the steppe round it with saxaul in groups and dry grass in drifts (scenery.py), visitors.
# Run: blender -b --factory-startup -P nisa-parthian-fortresses.py -- out.png 1024 out.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood, grass_drifts, Land
import numpy as np

setup(base=False)
PL = Plan(0.032)
S = PL.S
REACH = PL.reach
rng = random.Random(1242)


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
P = [(-25.0, -17.0), (-30.0, 9.0), (-5.0, 28.0), (26.0, 15.0), (20.0, -21.0)]   # the citadel's wall line: five straight runs, clockwise round the top
MH = 7.0                                        # the mound's flat top over the plain
GN, GR = 1001, 48.0
gx = np.linspace(-GR, GR, GN)
X, Y = np.meshgrid(gx, gx)
RR = np.hypot(X, Y)
n1, n2, n3 = fbm(X, Y, 7.0, 61), fbm(X, Y, 1.8, 62), fbm(X, Y, 16.0, 63)


def seg_normal(a, b):
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    return (-(b[1] - a[1]) / L, (b[0] - a[0]) / L)                                 # outward: the wall runs clockwise


def np_inside(X, Y, poly):
    ins = np.zeros(X.shape, bool)
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if ay != by:
            ins ^= ((ay > Y) != (by > Y)) & (X < ax + (Y - ay) * (bx - ax) / (by - ay))
    return ins


def pip(x, y, poly):
    ins = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            ins = not ins
    return ins


GATE = ((P[4][0] + P[0][0]) / 2, (P[4][1] + P[0][1]) / 2)                     # the gate, mid-way along the front run
GNX, GNY = seg_normal(P[4], P[0])
GDX, GDY = -GNY, GNX                                                               # along the front run
DW = poly_dist(X, Y, P + [P[0]])
INS = np_inside(X, Y, P)
SD = np.where(INS, DW, -DW)                                                        # in from the wall line (out is negative)
U = (X - GATE[0]) * GNX + (Y - GATE[1]) * GNY                                      # out from the gate, and across
V = (X - GATE[0]) * GDX + (Y - GATE[1]) * GDY
RAMPM = smooth((2.9 - np.abs(V)) / 0.6) * (U > 0.0)
RAMPZ = MH * np.clip(1.0 - (U - 1.0) / 12.0, 0.0, 1.0)
TH = np.arctan2(Y - 3.0, X + 2.0)
GUL = np.zeros(X.shape)                                                            # rain gullies down the flanks, each its own width and wander
for k, a in enumerate((-158.0, -135.0, -118.0, -66.0, -44.0, -21.0, 4.0, 27.0, 49.0, 76.0, 101.0, 127.0, 150.0, 172.0)):
    d = np.angle(np.exp(1j * (TH - math.radians(a) - 0.09 * (n2 - 0.5) - 0.04 * np.sin(SD * 1.3 + 1.7 * k))))
    GUL = np.maximum(GUL, (0.7 + 0.3 * ((k * 7) % 5) / 4.0) * np.exp(-(d * 33.0 / (1.0 + 0.4 * (k % 3))) ** 2))
FLANK = smooth((-SD - 2.0) / 1.2) * smooth((SD + 9.8) / 1.5) * (1.0 - smooth((4.5 - np.abs(V)) / 1.0) * (U > -2.0))
GUL = GUL * FLANK
HM = MH * smooth((SD + 9.5) / 8.0)                                                 # the flat top, the walls on its edge, the flanks falling to the plain
HM = HM + 1.3 * np.exp(-(DW / 2.4) ** 2) * (SD > -6.0)                             # the clay slumped off the walls either side
HM = HM + 0.32 * (n2 - 0.5) * smooth((SD - 3.0) / 3.0) + 0.25 * (n3 - 0.5) * smooth((SD - 3.0) / 3.0)   # the unexcavated debris on the top
HM = HM - 1.1 * GUL * np.sin(np.pi * np.clip((-SD - 1.5) / 8.0, 0.0, 1.0)) + FLANK * (0.55 * (n2 - 0.5) + 0.35 * (n1 - 0.5))
HG = np.maximum(HM, RAMPZ * RAMPM) * smooth((REACH - 2.5 - RR) / 5.0)
PATHS = [[(GATE[0] + GNX * 13.0, GATE[1] + GNY * 13.0), (-4.5, -36.0), (-7.0, -44.0)],
         [(GATE[0] + GNX * 13.0, GATE[1] + GNY * 13.0), (14.0, -33.0), (30.0, -30.0), (40.0, -22.0)]]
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


SQH = (-9.0, -2.0, 7.5)                         # the Square Hall: its middle, its half-size
RDH = (10.0, -2.0, 8.0)                         # the Round Hall
SQX = (-11.0, 8.0, 9.0, 19.0)                   # the Square House of storerooms


def ground_picture():
    img = np.empty((GN, GN, 3))
    img[:] = rgb('#b6ae77') * (0.93 + 0.12 * n1)[..., None]                           # the steppe, its tones shading into each other
    img += (rgb('#c6b98a') - img) * (0.55 * smooth((n3 - 0.5) / 0.3))[..., None]
    img += (rgb('#9fa067') - img) * (0.45 * smooth((0.38 - n3) / 0.25))[..., None]
    img += (rgb('#c9bc8e') - img) * (0.5 * smooth((n2 - 0.62) / 0.12))[..., None]           # bare, paler ground between the tussocks
    img += (rgb('#949860') - img) * (0.4 * smooth((0.36 - n2) / 0.12))[..., None]
    plain = img.copy()
    clay = rgb('#d2bf9b') * (0.93 + 0.1 * n1)[..., None]                               # the mound's clay
    mound = SD > -10.5
    img[mound] = (clay * smooth((SD + 10.5) / 1.5)[..., None] + plain * (1.0 - smooth((SD + 10.5) / 1.5))[..., None])[mound]
    img += (rgb('#ab9370') - img) * (0.6 * smooth(GUL / 0.5))[..., None]               # the gullies' darker clay
    img += (rgb('#b3a77c') - img) * (0.35 * smooth((n2 - 0.6) / 0.2) * (SD > 3.0))[..., None]   # the top's debris, a little grass on it
    for cx, cy, hs in (SQH, RDH):
        m = (np.abs(X - cx) < hs - 1.0) & (np.abs(Y - cy) < hs - 1.0)
        img[m] = (rgb('#d6c4a0') * (0.96 + 0.06 * n2)[..., None])[m]                  # the excavated halls' floors
    m = (X > SQX[0] + 0.7) & (X < SQX[2] - 0.7) & (Y > SQX[1] + 0.7) & (Y < SQX[3] - 0.7)
    img[m] = (rgb('#d3c19c') * (0.96 + 0.06 * n2)[..., None])[m]
    ramp = RAMPM > 0.5
    img[ramp] = (rgb('#cdb994') * (0.95 + 0.07 * n2)[..., None])[ramp]
    fill(img, (PD < 1.3) & ~ramp & (RR < REACH - 2.8), '#d2c29c')                      # the visitors' tracks
    rim = RR > REACH - 2.6
    img[rim] = plain[rim]                                                             # only the steppe at the rim
    return img


M['nsGround'] = picture('nsGround', ground_picture(), 2 * GR)
land = ground_tile(lambda x, y: hg(x / S, y / S) * S, [M['nsGround']], lambda z, nz, x, y: 0, rings=320, segs=960)
BEFORE = set(bpy.data.objects)

M['nsClay'] = cavity(material('nsClay', '#ab875c', 0.95, vary='#9d7c55', vary_scale=35, bump=0.5, bump_scale=160), 0.04, 0.55)   # mud brick, warmer than the ground
M['nsPier'] = cavity(material('nsPier', '#b8955f', 0.92, vary='#a9885a', vary_scale=40, bump=0.4, bump_scale=200), 0.03, 0.6)
K = Kit(PL)


def ground_min(x, y, nx, ny, t):
    return min(hg(x + nx * t / 2, y + ny * t / 2), hg(x - nx * t / 2, y - ny * t / 2), hg(x, y))


def thick_wall(pts, t, h, rag, seed, role='clay'):
    """A wall of mud brick along a run of (x, y) points, one solid, its top worn down by up to `rag` metres,
    its foot below the lowest ground under it."""
    wr = random.Random(seed)
    bm = K.bm(role)
    rows, lvl = [], wr.uniform(-1.0, 1.0)
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        nx, ny = (b[1] - a[1]) / L, -(b[0] - a[0]) / L
        lvl = 0.6 * lvl + 0.4 * wr.uniform(-1.0, 1.0)
        zb, zt = ground_min(x, y, nx, ny, t) - 0.4, hg(x, y) + h - rag * (0.5 + 0.5 * lvl)
        rows.append([bm.verts.new(PL.p(x + nx * t / 2, y + ny * t / 2, zb)), bm.verts.new(PL.p(x - nx * t / 2, y - ny * t / 2, zb)),
                     bm.verts.new(PL.p(x - nx * t / 2, y - ny * t / 2, zt)), bm.verts.new(PL.p(x + nx * t / 2, y + ny * t / 2, zt))])
    for a, b in zip(rows, rows[1:]):
        for k in range(4):
            bm.faces.new((a[k], b[k], b[(k + 1) % 4], a[(k + 1) % 4]))
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])


def wall(ax, ay, bx, by, h, t, rag, seed, gaps=(), ext=0.0, role='clay'):
    """A straight wall from (ax, ay) to (bx, by), `ext` metres past each end, h over the ground, its top worn
    down by up to `rag` metres; gaps are (metres along, width) doorways."""
    L = math.hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / L, (by - ay) / L
    zb = min(ground_min(px, py, dy, -dx, t) for px, py in ((ax, ay), (bx, by), ((ax + bx) / 2, (ay + by) / 2))) - 0.4
    g = hg((ax + bx) / 2, (ay + by) / 2)
    wr = random.Random(seed)
    n = max(2, int((L + 2 * ext) / 0.7))
    tops, lvl = [], wr.uniform(-1.0, 1.0)
    for k in range(n + 1):
        lvl = 0.55 * lvl + 0.45 * wr.uniform(-1.0, 1.0)
        tops.append(g + h - rag * (0.5 + 0.5 * lvl))

    def top(u):
        f = min(max((u + ext) / (L + 2 * ext) * n, 0.0), n - 1e-6)
        i = int(f)
        return tops[i] + (tops[i + 1] - tops[i]) * (f - i)

    cuts = [-ext] + [v for gp, w in sorted(gaps) for v in (gp - w / 2, gp + w / 2)] + [L + ext]
    for s0, s1 in zip(cuts[::2], cuts[1::2]):
        us = [s1] + [(L + 2 * ext) * k / n - ext for k in range(n, -1, -1) if s0 < (L + 2 * ext) * k / n - ext < s1] + [s0]
        K.relief(role, ax, ay, dy, -dx, -t / 2, t / 2, [(s0, zb), (s1, zb)] + [(u, top(u)) for u in us])


def run_pts(vs, step=0.8):
    pts = []
    for a, b in zip(vs, vs[1:]):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        pts += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    return pts + [vs[-1]]


# ------------------------------------------------------------------ the citadel's wall: one run from one side of the gate round to the other, its towers
TW = 3.0
GG = 2.4                                                                           # half the gate's gap
thick_wall(run_pts([(GATE[0] + GDX * GG, GATE[1] + GDY * GG), P[0], P[1], P[2], P[3], P[4], (GATE[0] - GDX * GG, GATE[1] - GDY * GG)]), TW, 4.6, 1.8, 7)
TOWERS = []


def tower(x, y, nx, ny, w, d, h, seed):
    """A square tower of mud brick standing out from the wall, worn: its top a little over the wall's and rounded
    off at its edges and corners in steps, its outer face battered and slumped down the slope in the clay washed off it."""
    tr = random.Random(seed)
    g = hg(x, y)
    top = g + h - tr.uniform(-0.4, 1.2)
    out = TW / 2 + d
    zf = min(hg(x + nx * dd - ny * ww, y + ny * dd + nx * ww) for dd in (out, out + 1.6) for ww in (-w / 2, 0.0, w / 2))
    zb = min(zf, g) - 0.4
    fall = 1.6 * tr.uniform(0.8, 1.2)
    for k, (wk, dz, sh) in enumerate(((w, -0.75, 0.0), (w - 0.9, 0.0, 0.35), (w - 1.9, 0.3, 0.8))):   # the worn crown, narrower and lower to the edges
        tk = top + dz
        K.side_prism('clay', x, y, nx, ny, wk, [(-TW / 2 + 0.3 + 0.12 * k, zb - 0.05 * k), (out + 1.6 - sh, zb - 0.05 * k), (out + 1.6 - sh, zf + 0.2), (out + 0.4 - sh, zf + 0.25 * (tk - zf)),
                                                (out - sh, tk - fall), (out - 0.5 - sh, tk - 0.5), (out - 1.2 - sh, tk), (-TW / 2 + 0.3 + 0.12 * k, tk)])
    TOWERS.append((x + nx * out / 2, y + ny * out / 2))


TSPOTS = []
for k in range(5):                                                                 # at each corner, square to its bisector
    a, v, b = P[k - 1], P[k], P[(k + 1) % 5]
    n1_, n2_ = seg_normal(a, v), seg_normal(v, b)
    L = math.hypot(n1_[0] + n2_[0], n1_[1] + n2_[1])
    TSPOTS.append((v[0], v[1], (n1_[0] + n2_[0]) / L, (n1_[1] + n2_[1]) / L, 5.3))
for k in range(5):                                                                 # along the runs, about every nine metres
    a, b = P[k], P[(k + 1) % 5]
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    n = max(2, round(L / 9.0))
    nx, ny = seg_normal(a, b)
    for j in range(1, n):
        x, y = a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n
        if math.hypot(x - GATE[0], y - GATE[1]) > 6.5:
            TSPOTS.append((x, y, nx, ny, 4.9))
for s_ in (-1, 1):                                                                 # the two guarding the gate
    TSPOTS.append((GATE[0] + s_ * GDX * 4.7, GATE[1] + s_ * GDY * 4.7, GNX, GNY, 5.7))
for k, (x, y, nx, ny, h) in enumerate(TSPOTS):
    tower(x, y, nx, ny, 4.4, 2.4, h, 300 + k)

# ------------------------------------------------------------------ the Square Hall: thick walls, its door, its four clustered piers
cx, cy, hs = SQH
T1 = 2.0
wall(cx - hs, cy - hs, cx + hs, cy - hs, 3.4, T1, 1.1, 401, gaps=((hs, 2.8),), ext=T1 / 2)
wall(cx - hs, cy + hs, cx + hs, cy + hs, 3.8, T1, 1.0, 402, ext=T1 / 2)
wall(cx - hs, cy - hs + T1 / 2 - 0.1, cx - hs, cy + hs - T1 / 2 + 0.1, 3.6, T1, 1.1, 403)
wall(cx + hs, cy - hs + T1 / 2 - 0.1, cx + hs, cy + hs - T1 / 2 + 0.1, 3.5, T1, 1.1, 404)
for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
    px, py = cx + sx * 2.9, cy + sy * 2.9
    g = hg(px, py)
    hc = (3.6, 2.6, 3.1, 2.2)[k]
    K.box('pier', px - 0.6, py - 0.6, px + 0.6, py + 0.6, g - 0.3, g + hc)
    for ax, ay in ((0.6, 0.0), (-0.6, 0.0), (0.0, 0.6), (0.0, -0.6)):              # the engaged half-columns round the core, lower than it
        lathe(f'nsHalf{k}{ax}{ay}', M['nsPier'], [(0.42 * S, 0.0), (0.4 * S, (hc - 0.25) * S), (0.0, (hc - 0.25) * S)], PL.p(px + ax, py + ay, g - 0.3), segs=20, smooth=True)

# ------------------------------------------------------------------ the Round Hall: a square outside, a round hall within, the corners filled
cx, cy, hs = RDH
T2 = 2.2
wall(cx - hs, cy - hs, cx + hs, cy - hs, 3.6, T2, 1.1, 411, gaps=((hs, 2.6),), ext=T2 / 2)
wall(cx - hs, cy + hs, cx + hs, cy + hs, 4.0, T2, 1.0, 412, ext=T2 / 2)
wall(cx - hs, cy - hs + T2 / 2 - 0.1, cx - hs, cy + hs - T2 / 2 + 0.1, 3.8, T2, 1.1, 413)
wall(cx + hs, cy - hs + T2 / 2 - 0.1, cx + hs, cy + hs - T2 / 2 + 0.1, 3.7, T2, 1.1, 414)
RR0 = 5.6
ring = [(cx + RR0 * math.cos(a), cy + RR0 * math.sin(a)) for a in np.linspace(-math.pi / 2 + 0.26, 1.5 * math.pi - 0.26, 64)]
thick_wall(ring, 1.4, 4.2, 1.2, 415)                                               # the round hall's wall, its door to the south
ci = hs - T2 + 0.1
ca = math.sqrt(6.0 ** 2 - ci ** 2)
for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
    arc = [(cx + sx * 6.0 * math.cos(a), cy + sy * 6.0 * math.sin(a)) for a in np.linspace(math.atan2(ci, ca), math.atan2(ca, ci), 8)]
    poly = [(cx + sx * ci, cy + sy * ca), (cx + sx * ci, cy + sy * ci), (cx + sx * ca, cy + sy * ci)] + arc[::-1][1:-1]
    if sx * sy < 0:
        poly = poly[::-1]
    K.solid('clay', poly, hg(cx, cy) - 0.3, hg(cx, cy) + 1.7 + 0.25 * k)

# ------------------------------------------------------------------ the Square House: storerooms round a court
x0, y0, x1, y1 = SQX
T3, IN = 1.4, 3.4
wall(x0, y0, x1, y0, 2.6, T3, 0.9, 421, gaps=(((x1 - x0) / 2, 2.0),), ext=T3 / 2)
wall(x0, y1, x1, y1, 2.8, T3, 0.9, 422, ext=T3 / 2)
wall(x0, y0 + T3 / 2 - 0.1, x0, y1 - T3 / 2 + 0.1, 2.7, T3, 0.9, 423)
wall(x1, y0 + T3 / 2 - 0.1, x1, y1 - T3 / 2 + 0.1, 2.6, T3, 0.9, 424)
cx0, cy0, cx1, cy1 = x0 + IN, y0 + IN, x1 - IN, y1 - IN                            # the court's walls
T4 = 1.0
wall(cx0, cy0, cx1, cy0, 2.2, T4, 0.8, 425, gaps=(((cx1 - cx0) / 2, 1.8),), ext=T4 / 2)
wall(cx0, cy1, cx1, cy1, 2.3, T4, 0.8, 426, ext=T4 / 2)
wall(cx0, cy0 + T4 / 2 - 0.1, cx0, cy1 - T4 / 2 + 0.1, 2.2, T4, 0.8, 427)
wall(cx1, cy0 + T4 / 2 - 0.1, cx1, cy1 - T4 / 2 + 0.1, 2.1, T4, 0.8, 428)
for k, xx in enumerate(np.linspace(x0, x1, 7)[1:-1]):                              # the storerooms' cross walls
    if abs(xx - (x0 + x1) / 2) > 1.6:
        wall(xx, y0, xx, cy0, 2.0, 0.9, 0.7, 430 + k)
    wall(xx, cy1, xx, y1, 2.1, 0.9, 0.7, 440 + k)
for k, yy in enumerate(np.linspace(y0, y1, 4)[1:-1]):
    wall(x0, yy, cx0, yy, 2.0, 0.9, 0.7, 450 + k)
    wall(cx1, yy, x1, yy, 1.9, 0.9, 0.7, 460 + k)

# ------------------------------------------------------------------ the steppe: saxaul and tamarisk in groups, dry grass in drifts (scenery.py)
LANDS = Land(base=lambda x, y: hg(x / S, y / S) * S)


def keep_clear(x, y, r):
    xm, ym, rm = x / S, y / S, r / S
    return (sample(SD, xm, ym) > -2.5 - rm or any(math.hypot(xm - tx, ym - ty) < 3.6 + rm for tx, ty in TOWERS)
            or sample(PD, xm, ym) < 1.5 + rm or sample(RAMPM, xm, ym) > 0.05 or sample(SD, xm, ym) > -7.0 - rm and r > 0.9 * S)


SHRUB = ('#8b9666', '#7a8759', '#97a171')
for k, (cx, cy, r) in enumerate(((-36.0, -24.0, 6.0), (33.0, -30.0, 5.5), (-40.0, 18.0, 5.0), (40.0, 12.0, 5.5), (-18.0, 39.0, 5.5), (20.0, 37.0, 5.5), (-25.0, -36.0, 4.0))):
    wood(LANDS, (cx * S, cy * S, r * S), kind='broadleaf', size=1.5 * S, density=0.9, cap=45, seed=70 + k, colours=SHRUB, gaps=0.35, avoid=keep_clear)
grass_drifts(LANDS, None, size=0.6 * S, density=1.0, cap=950, seed=43, colours=('#a8a462', '#b5ad6c', '#9a9a55'), avoid=keep_clear)

# ------------------------------------------------------------------ visitors on the ramp, in the gate court, in the halls and the house, on the tracks
SPOTS = [(GATE[0] + GNX * 8.0 + 0.6, GATE[1] + GNY * 8.0), (GATE[0] + GNX * 4.5 - 0.7, GATE[1] + GNY * 4.5), (GATE[0] + GNX * 11.5, GATE[1] + GNY * 11.5 + 0.5),
         (GATE[0] - GNX * 3.0, GATE[1] - GNY * 3.0), (GATE[0] - GNX * 4.5 + 3.0, GATE[1] - GNY * 4.5), (-6.0, -13.0), (8.0, -13.5),
         (SQH[0] - 1.0, SQH[1] - 4.5), (SQH[0] + 1.5, SQH[1]), (RDH[0] + 0.5, RDH[1] - 1.0), (RDH[0] - 2.0, RDH[1] + 2.0), (-1.0, 13.5), (2.5, 13.0),
         (-5.0, -38.5), (18.0, -32.5), (31.0, -29.0)]
K.people([(x, y, hg(x, y)) for x, y in SPOTS], PL.people_scale(exaggerate=1.5), seed=1242)
K.build({'clay': M['nsClay'], 'pier': M['nsPier']}, name='nisa')

# turned so the gate and its ramp look at the camera
R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('nisa-parthian-fortresses')
