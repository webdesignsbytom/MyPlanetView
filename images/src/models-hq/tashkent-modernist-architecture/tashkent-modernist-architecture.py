# Tashkent's modernist architecture in the high-quality look (hq.py, parts.py, scenery.py), laid out in
# metres and drawn closer together than they stand: the Chorsu Bazaar's great turquoise dome on its ring
# of arches and glazed band, two smaller domed halls and the market's stalls round it; the Hotel
# Uzbekistan behind, its slab veiled in the concrete screen of pointed arches; the State Circus under its
# folded shell dome; a boulevard with cars, plane trees in groups (scenery.py's wood), lawns, fountains,
# people. The ground is one piece with the base (ground_tile), its colours one picture over the tile.
# Run: blender -b --factory-startup -P tashkent-modernist-architecture.py -- out.png 1024 out.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood
import numpy as np

setup(base=False)
PL = Plan(0.022)
S = PL.S
REACH = PL.reach
rng = random.Random(1966)                      # the year the earthquake made the city build anew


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


def sample(grid, x, y):
    fx = min(max((x + GR) / (2 * GR) * (GN - 1), 0.0), GN - 1.001)
    fy = min(max((y + GR) / (2 * GR) * (GN - 1), 0.0), GN - 1.001)
    i, j = int(fx), int(fy)
    tx, ty = fx - i, fy - j
    return (grid[j, i] * (1 - tx) + grid[j, i + 1] * tx) * (1 - ty) + (grid[j + 1, i] * (1 - tx) + grid[j + 1, i + 1] * tx) * ty




# ------------------------------------------------------------------ the plan
CH = (0.0, -20.0)                              # the Chorsu Bazaar's great dome
CHR = 22.0
HALLS = [(-38.0, -22.0, 9.0), (36.0, -24.0, 8.0)]     # its two smaller domed halls
HU = (-18.0, 33.0)                             # the Hotel Uzbekistan's slab: its middle, length, depth
HL, HD = 56.0, 13.0
FL0, FH, NF = 4.8, 2.85, 12                    # its screen: the first floor, a floor's height, the floors
HH = FL0 + FH * NF + 0.4
PODIUM = (-44.0, 19.5, 8.0, 41.0)
CI = (38.0, 28.0)                              # the circus
CIR = 14.0
ROADY = 8.0                                    # the boulevard
FOUNTAINS = [(-44.0, -4.0, 4.0), (52.0, -8.0, 3.2)]
GN, GR = 1101, 69.0
gx = np.linspace(-GR, GR, GN)
X, Y = np.meshgrid(gx, gx)
RR = np.hypot(X, Y)
n1, n2, n3 = fbm(X, Y, 8.0, 51), fbm(X, Y, 2.0, 52), fbm(X, Y, 20.0, 53)
RC = np.hypot(X - CH[0], Y - CH[1])
RCI = np.hypot(X - CI[0], Y - CI[1])
PATHS = [[(-60.0, -20.0), (-50.0, -12.0), (-44.0, -8.5), (-36.0, -9.0), (-27.0, -12.0)], [(-44.0, 0.0), (-46.0, 1.5)],
         [(60.0, -22.0), (52.0, -12.5), (44.0, -9.5), (30.0, -4.0)], [(52.0, -4.0), (53.0, 1.5)], [(-20.0, -50.0), (-12.0, -44.0)], [(20.0, -50.0), (12.0, -44.0)]]
PD = np.full(X.shape, 1e9)
for p in PATHS:
    PD = np.minimum(PD, poly_dist(X, Y, p))


def ground_picture():
    img = np.empty((GN, GN, 3))
    img[:] = rgb('#7f9f4b') * (0.93 + 0.12 * n1)[..., None]                           # the lawns, their tones shading into each other
    img += (rgb('#8daa55') - rgb('#7f9f4b')) * (0.6 * smooth((n3 - 0.45) / 0.35))[..., None]
    img += (rgb('#6f9142') - rgb('#7f9f4b')) * (0.5 * smooth((0.4 - n3) / 0.3))[..., None]
    grass = img.copy()
    row = np.floor((Y + 200.0) / 1.6)
    col = np.floor((X + 200.0 + (row % 2) * 0.8) / 1.6)
    tone = (np.sin(row * 12.9898 + col * 78.233) * 43758.5453) % 1.0
    pave = rgb('#d9d2c2') * (0.95 + 0.07 * tone)[..., None]
    plaza = (RC < CHR + 10.0) | (RCI < CIR + 8.0) | ((X > PODIUM[0] - 3.0) & (X < PODIUM[2] + 3.0) & (Y > 14.0) & (Y < PODIUM[3]))
    for fx, fy, fr in FOUNTAINS:
        plaza |= np.hypot(X - fx, Y - fy) < fr + 3.0
    for hx, hy, hr in HALLS:
        plaza |= np.hypot(X - hx, Y - hy) < hr + 4.0
    img[plaza] = pave[plaza]
    fill(img, (PD < 1.2) & ~plaza, '#cfc7b4')                                         # paths through the lawns
    road = np.abs(Y - ROADY) < 6.0
    asphalt = rgb('#65686c') * (0.94 + 0.08 * n2)[..., None]
    img[road] = asphalt[road]
    fill(img, (np.abs(np.abs(Y - ROADY) - 6.2) < 0.3), '#bdb7aa')                     # the kerbs
    dash = ((X + 200.0) % 7.0) < 3.5
    fill(img, road & (np.abs(np.abs(Y - ROADY) - 2.9) < 0.12) & dash, '#e8e6df')       # the lanes' dashes
    fill(img, road & (np.abs(Y - ROADY) < 0.16), '#e8e6df')                           # the middle line
    rim = RR > REACH - 2.6
    img[rim] = grass[rim]                                                             # only lawn at the rim
    return img


M['tkGround'] = picture('tkGround', ground_picture(), 2 * GR)
land = ground_tile(lambda x, y: 0.0, [M['tkGround']], lambda z, nz, x, y: 0, rings=320, segs=960)
BEFORE = set(bpy.data.objects)

M['chStone'] = cavity(material('chStone', '#ddd2bd', 0.8, vary='#cfc3ab', vary_scale=20, bump=0.3, bump_scale=200), 0.03, 0.55)
M['chTile'] = cavity(material('chTile', '#26a3a8', 0.48, vary='#1f939a', vary_scale=180, bump=0.25, bump_scale=700), 0.03, 0.75)   # opaque glazed tile
M['chBlue'] = material('chBlue', '#1f4f8f', 0.35)
M['chWhite'] = cavity(material('chWhite', '#eceae4', 0.55, vary='#e2dfd7', vary_scale=20), 0.03, 0.6)
M['chGlass'] = material('chGlass', '#4f7383', 0.12)
M['tkDark'] = material('tkDark', '#3e3c3a', 0.8)
M['huGlass'] = material('huGlass', '#56707e', 0.15)
M['ciShell'] = cavity(material('ciShell', '#ebe8e1', 0.5, vary='#dedad1', vary_scale=15, bump=0.2, bump_scale=200), 0.04, 0.55)
M['water'] = material('tkWater', '#4f98a8', 0.1)
M['spray'] = material('tkSpray', '#e8f2f4', 0.4)
for nm, c in (('awnBlue', '#3f74b5'), ('awnGreen', '#4d9a62'), ('awnOrange', '#e0913a'), ('awnWhite', '#efece4'), ('awnYellow', '#e3c450'), ('awnTeal', '#3aa2a0')):
    M[nm] = material(nm, c, 0.7)
for nm, c in (('carWhite', '#eeeeea'), ('carSilver', '#b9bdc0'), ('carBlue', '#3c5f8c'), ('carYellow', '#e6c23c'), ('carGrey', '#585d63'), ('carGlass', '#3f4f5a')):
    M[nm] = material(nm, c, 0.3)
K = Kit(PL)


def ring_tube(name, mat, cx, cy, r, z, rad, n=96):
    pts = [PL.p(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n), z) for k in range(n)]
    tube(name, mat, pts + [pts[0]], rad * S)


def ribbed_dome(cx, cy, z, rd, rise, ribs, rings, name, lantern=True):
    """A tiled dome: its turquoise shell, blue ribs down it and blue rings round it, a lantern at the top."""
    prof = [(rd * math.cos(t * math.pi / 2) ** 0.75, rise * math.sin(t * math.pi / 2)) for t in [k / 20 for k in range(21)]]
    lathe(name, M['chTile'], [(r * S, zz * S) for r, zz in prof], PL.p(cx, cy, z), segs=96, smooth=True)
    for k in range(ribs):
        a = 2 * math.pi * k / ribs
        tube(f'{name}Rib{k}', M['chBlue'], [PL.p(cx + (r + 0.04 * rd) * math.cos(a), cy + (r + 0.04 * rd) * math.sin(a), z + zz + 0.01 * rd) for r, zz in prof[1:-2]], 0.011 * rd * S)
    for k, t in enumerate(rings):
        r, zz = rd * math.cos(t * math.pi / 2) ** 0.75, rise * math.sin(t * math.pi / 2)
        ring_tube(f'{name}Ring{k}', M['chBlue'], cx, cy, r + 0.035 * rd, z + zz + 0.012 * rd, 0.013 * rd)
    zig = []                                                                      # a darker blue band of zigzags round its foot
    nz_ = 2 * ribs * 3
    for k in range(nz_ + 1):
        t = 0.1 if k % 2 == 0 else 0.2
        a = 2 * math.pi * k / nz_
        r, zz = rd * math.cos(t * math.pi / 2) ** 0.75 + 0.03 * rd, rise * math.sin(t * math.pi / 2) + 0.01 * rd
        zig.append(PL.p(cx + r * math.cos(a), cy + r * math.sin(a), z + zz))
    tube(f'{name}Zig', M['chBlue'], zig, 0.011 * rd * S)
    if lantern:
        lr = 0.145 * rd
        lathe(f'{name}Lantern', M['chWhite'], [(lr * S, 0.0), (lr * S, 0.09 * rd * S), (0.0, 0.09 * rd * S)], PL.p(cx, cy, z + rise - 0.06 * rd), segs=32)
        lathe(f'{name}Cap', M['chBlue'], [((lr + 0.01 * rd) * S * math.cos(t * math.pi / 2) ** 0.8, 0.07 * rd * S * math.sin(t * math.pi / 2)) for t in [k / 8 for k in range(9)]],
              PL.p(cx, cy, z + rise + 0.025 * rd), segs=32, smooth=True)


def domed_hall(cx, cy, r, h, rise, arches, name):
    """A round hall: its stone ring with arched doors, a glazed band, a cornice, the ribbed dome."""
    lathe(f'{name}Base', M['chStone'], [(r * S, -0.3 * S), (r * S, h * S), (0.0, h * S)], PL.p(cx, cy, 0.0), segs=96)
    for k in range(arches):
        a = 2 * math.pi * (k + 0.5) / arches
        K.opening('dark', cx + r * math.cos(a), cy + r * math.sin(a), 0.0, min(3.0, 2 * math.pi * r / arches * 0.55), min(4.4, h - 1.0), math.cos(a), math.sin(a), 'round', 0.3)
    gb = 0.14 * r
    lathe(f'{name}Glass', M['chGlass'], [((r - 0.6) * S, (h - 0.1) * S), ((r - 0.6) * S, (h + gb) * S), (0.0, (h + gb) * S)], PL.p(cx, cy, 0.0), segs=96)
    nm = int(2 * math.pi * r / 2.6)
    for k in range(nm):
        a = 2 * math.pi * k / nm
        K.turned_box('white', cx + (r - 0.45) * math.cos(a), cy + (r - 0.45) * math.sin(a), 0.3, 0.4, h - 0.1, h + gb, a + math.pi / 2)
    lathe(f'{name}Cornice', M['chWhite'], [((r + 0.6) * S, 0.0), ((r + 0.6) * S, 0.8 * S), (0.0, 0.8 * S)], PL.p(cx, cy, h + gb - 0.1), segs=96)
    lathe(f'{name}Band', M['chBlue'], [((r + 0.15) * S, 0.0), ((r + 0.15) * S, 0.7 * S), (0.0, 0.7 * S)], PL.p(cx, cy, h + gb + 0.6), segs=96)
    ribbed_dome(cx, cy, h + gb + 1.2, r - 0.1, rise, 12 if r > 15 else 8, (0.42, 0.72), name + 'Dome')


# ------------------------------------------------------------------ the Chorsu Bazaar
domed_hall(CH[0], CH[1], CHR, 5.6, 12.0, 24, 'chorsu')
for k, (hx, hy, hr) in enumerate(HALLS):
    domed_hall(hx, hy, hr, 4.2, 0.6 * hr, 10, f'hall{k}')
AWN = ['awnBlue', 'awnGreen', 'awnOrange', 'awnWhite', 'awnYellow', 'awnTeal']
STALLS = []
for rr_, a0, a1 in ((CHR + 4.2, 196.0, 344.0), (CHR + 8.0, 205.0, 255.0), (CHR + 8.0, 285.0, 335.0)):
    a = a0
    while a < a1:
        L = rng.uniform(2.6, 3.6)
        ar = math.radians(a)
        x, y = CH[0] + rr_ * math.cos(ar), CH[1] + rr_ * math.sin(ar)
        if all(math.hypot(x - hx, y - hy) > hr + 4.0 for hx, hy, hr in HALLS) and PL.r(x, y) < REACH - 4.0:
            t = ar + math.pi / 2
            role = rng.choice(AWN)
            K.turned_box('stone', x, y, L - 0.3, 2.0, -0.2, 2.1, t)
            K.turned_box(role, x - 0.25 * math.cos(ar), y - 0.25 * math.sin(ar), L, 2.8, 2.05, 2.3, t)
            STALLS.append((x, y))
        a += math.degrees((L + rng.uniform(0.3, 1.4)) / rr_)

# ------------------------------------------------------------------ the Hotel Uzbekistan
x0, x1 = HU[0] - HL / 2, HU[0] + HL / 2
y0, y1 = HU[1] - HD / 2, HU[1] + HD / 2
K.box('hwhite', *PODIUM[:2], *PODIUM[2:], -0.3, 4.6)
K.box('hglass', PODIUM[0] + 1.0, PODIUM[1] - 0.15, PODIUM[2] - 1.0, PODIUM[1] - 0.05, 0.6, 3.8)
K.box('hwhite', x0, y0, x1, y1, 4.0, HH)
K.box('hglass', x0 + 0.5, y0 - 0.25, x1 - 0.5, y0 - 0.1, 4.7, HH - 0.6)
NC = 20
CW = HL / NC
for k in range(NC + 1):                                                           # the screen: its fins, its floors, an arch in each bay
    u = x0 + k * CW
    K.box('hscreen', u - 0.175, y0 - 1.45, u + 0.175, y0, 4.4, HH - 0.2)
for f in range(NF + 1):
    z = FL0 + f * FH
    K.box('hscreen', x0 - 0.175, y0 - 1.4, x1 + 0.175, y0, z, z + 0.3)
RRA = 1.75
for f in range(NF):
    zf, zt = FL0 + f * FH + 0.3, FL0 + (f + 1) * FH
    zs = zf + 0.5
    for k in range(NC):
        u0, u1 = x0 + k * CW + 0.175, x0 + (k + 1) * CW - 0.175
        w = u1 - u0
        tm = math.acos((RRA - w / 2) / RRA)
        right = [(u1 - RRA + RRA * math.cos(tm * i / 6), zs + RRA * math.sin(tm * i / 6)) for i in range(1, 7)]
        left = [(u0 + RRA - RRA * math.cos(tm * i / 6), zs + RRA * math.sin(tm * i / 6)) for i in range(5, -1, -1)]
        K.relief('hscreen', 0.0, y0 - 1.25, 0.0, -1.0, -0.15, 0.15, [(u0, zt), (u1, zt), (u1, zs)] + right + left)
K.box('hscreen', x0 - 0.4, y0 - 1.6, x1 + 0.4, y0 + 0.6, HH - 0.3, HH + 0.9)            # the crown
K.box('hwhite', HU[0] - 9.0, y0 + 3.0, HU[0] + 9.0, y1 - 3.0, HH + 0.5, HH + 3.2)
for k in range(6):                                                                # the podium's doors
    K.opening('dark', PODIUM[0] + 6.0 + k * 8.6, PODIUM[1] - 0.2, 0.0, 2.2, 2.8, 0, -1, 'rect', 0.3)

# ------------------------------------------------------------------ the State Circus
lathe('ciBase', M['chWhite'], [(CIR * S, -0.3 * S), (CIR * S, 2.0 * S), (0.0, 2.0 * S)], PL.p(*CI, 0.0), segs=96)
lathe('ciGlass', M['chGlass'], [((CIR - 0.3) * S, 1.9 * S), ((CIR - 0.3) * S, 6.5 * S), (0.0, 6.5 * S)], PL.p(*CI, 0.0), segs=96)
for k in range(44):
    a = 2 * math.pi * k / 44
    K.turned_box('white', CI[0] + (CIR - 0.2) * math.cos(a), CI[1] + (CIR - 0.2) * math.sin(a), 0.35, 0.45, 1.9, 6.5, a + math.pi / 2)
lathe('ciRing', M['chWhite'], [((CIR + 0.7) * S, 0.0), ((CIR + 0.7) * S, 0.9 * S), (0.0, 0.9 * S)], PL.p(*CI, 6.4), segs=96)


def shell(cx, cy, z0, rd, rise, folds, name):
    """The circus's folded shell: its rim scalloped into folds that fade towards the crown."""
    bm = bmesh.new()
    segs, rings = folds * 8, 16
    rows = []
    for i in range(rings + 1):
        t = i / rings
        fade = (1 - t) ** 1.5
        row = []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            w = math.cos(folds * a)
            r = rd * math.cos(t * math.pi / 2) ** 0.7 * (1 + 0.06 * fade * w)
            row.append(bm.verts.new(PL.p(cx + r * math.cos(a), cy + r * math.sin(a), z0 + rise * math.sin(t * math.pi / 2) + 0.9 * fade * w)))
        rows.append(row)
    for a_, b_ in zip(rows, rows[1:]):
        for k in range(segs):
            j = (k + 1) % segs
            bm.faces.new((a_[k], a_[j], b_[j], b_[k]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    finish(name, bm, M['ciShell'], smooth_all=True)


shell(CI[0], CI[1], 7.6, CIR + 1.6, 9.0, 20, 'ciShell')
lathe('ciLantern', M['chWhite'], [(1.6 * S, 0.0), (1.6 * S, 1.4 * S), (0.0, 1.4 * S)], PL.p(*CI, 16.2), segs=32)
ca = math.atan2(-CI[1], -CI[0])                                                   # its entrance canopy, looking at the plaza
K.turned_box('white', CI[0] + (CIR + 2.0) * math.cos(ca), CI[1] + (CIR + 2.0) * math.sin(ca), 4.5, 9.0, 3.4, 3.9, ca)
for s_ in (-1, 1):
    px, py = CI[0] + (CIR + 3.8) * math.cos(ca) - s_ * 3.6 * math.sin(ca), CI[1] + (CIR + 3.8) * math.sin(ca) + s_ * 3.6 * math.cos(ca)
    K.box('white', px - 0.2, py - 0.2, px + 0.2, py + 0.2, 0.0, 3.45)

# ------------------------------------------------------------------ fountains
SPRAY = []
for k, (fx, fy, fr) in enumerate(FOUNTAINS):
    annulus(f'fountRim{k}', M['chStone'], fr * S, (fr - 0.5) * S, PL.p(0, 0, -0.2).z, PL.p(0, 0, 0.6).z, segs=64, center=PL.xy(fx, fy))
    cylinder(f'fountWater{k}', M['water'], (fr - 0.45) * S, 0.55 * S, PL.p(fx, fy, -0.1), segs=64)
    for m in range(5):
        a = 2 * math.pi * m / 5
        d = 0.0 if m == 0 else 0.45 * fr
        SPRAY.append((PL.p(fx + d * math.cos(a), fy + d * math.sin(a), 1.0 + (1.2 if m == 0 else 0.3)), (0.7 if m == 0 else 0.4) * S, 1.6))
blob_cloud('spray', M['spray'], SPRAY, subdivisions=2)

# ------------------------------------------------------------------ the boulevard's traffic
CARS = [(-50.0, -1, 'carWhite'), (-36.5, -1, 'carSilver'), (-21.0, -1, 'carYellow'), (-4.0, -1, 'carGrey'), (17.0, -1, 'carWhite'), (34.0, -1, 'carBlue'),
        (-44.0, 1, 'carBlue'), (-27.0, 1, 'carWhite'), (-9.5, 1, 'carSilver'), (11.0, 1, 'carYellow'), (28.5, 1, 'carGrey'), (47.0, 1, 'carWhite')]
for x, side, role in CARS:
    y = ROADY + side * 2.9 * (1.0 if abs(x) % 2 < 1 else 0.6)
    t = 0.0 if side < 0 else math.pi
    c, s_ = math.cos(t), math.sin(t)
    K.turned_box(role, x, y, 4.3, 1.8, 0.2, 1.05, t)
    K.turned_box('carGlass', x - 0.25 * c, y - 0.25 * s_, 2.3, 1.6, 1.0, 1.5, t)
    K.turned_box(role, x - 0.25 * c, y - 0.25 * s_, 2.1, 1.66, 1.45, 1.58, t)
K.turned_box('carWhite', 2.0, ROADY + 3.0, 11.5, 2.5, 0.3, 2.9, math.pi)                # a trolleybus
K.turned_box('carGlass', 2.0, ROADY + 3.0, 11.0, 2.56, 1.4, 2.4, math.pi)
K.turned_box('carBlue', 2.0, ROADY + 3.0, 11.2, 2.4, 2.85, 3.1, math.pi)

# ------------------------------------------------------------------ plane trees in groups (scenery.py)


def keep_clear(x, y, r):
    """True where no tree may stand: the road, the buildings, their plazas, the fountains."""
    xm, ym, rm = x / S, y / S, r / S
    if abs(ym - ROADY) < 7.0 + rm or math.hypot(xm - CH[0], ym - CH[1]) < CHR + 10.0 + rm or math.hypot(xm - CI[0], ym - CI[1]) < CIR + 8.0 + rm:
        return True
    if PODIUM[0] - 3.0 - rm < xm < PODIUM[2] + 3.0 + rm and 13.0 - rm < ym < PODIUM[3] + 2.0 + rm:
        return True
    if any(math.hypot(xm - hx, ym - hy) < hr + 4.0 + rm for hx, hy, hr in HALLS):
        return True
    if any(math.hypot(xm - fx, ym - fy) < fr + 3.0 + rm for fx, fy, fr in FOUNTAINS):
        return True
    return sample(PD, xm, ym) < 1.2 + 0.6 * rm


for k, (cx, cy, r) in enumerate(((-52.0, -10.0, 14.0), (-30.0, -50.0, 11.0), (30.0, -50.0, 11.0), (54.0, -12.0, 10.0), (17.0, 46.0, 7.0), (-56.0, 20.0, 8.0),
                                 (58.0, 18.0, 6.0), (-8.0, 16.5, 5.0), (25.0, 17.0, 4.5))):
    wood(None, (cx * S, cy * S, r * S), kind='broadleaf', size=3.0 * S, density=0.9, cap=60, seed=70 + k, colours=('#5f8a3c', '#6c9643', '#577f37'), avoid=keep_clear)

# ------------------------------------------------------------------ people
SPOTS = [(CH[0] + (CHR + 2.0) * math.cos(a), CH[1] + (CHR + 2.0) * math.sin(a)) for a in (3.6, 4.1, 4.5, 4.9, 5.5, 6.0, 0.4)]
SPOTS += [(x + rng.uniform(-1.0, 1.0), y + rng.uniform(-1.0, 1.0)) for x, y in rng.sample(STALLS, min(8, len(STALLS)))]
SPOTS += [(-30.0, 16.0), (-22.0, 17.0), (-5.0, 15.5), (0.0, 17.5), (CI[0] - 18.0, CI[1] - 10.0), (CI[0] - 21.0, CI[1] - 6.0), (CI[0] - 15.0, CI[1] - 14.0),
          (-44.0, 1.0), (-40.0, -9.0), (50.0, -3.0), (47.0, -10.5), (-38.0, -12.0), (36.0, -14.0), (-12.0, -47.0), (14.0, -46.0)]
SPOTS = [(x, y) for x, y in SPOTS if abs(y - ROADY) > 6.6 and math.hypot(x - CH[0], y - CH[1]) > CHR + 1.0]
K.people([(x, y, 0.0) for x, y in SPOTS], PL.people_scale(exaggerate=1.5), seed=1966)
mats = {'dark': M['tkDark'], 'white': M['chWhite'], 'stone': M['chStone'], 'hwhite': M['chWhite'], 'hglass': M['huGlass'], 'hscreen': M['chWhite']}
mats.update({nm: M[nm] for nm in AWN + ['carWhite', 'carSilver', 'carBlue', 'carYellow', 'carGrey', 'carGlass']})
K.build(mats, name='tashkent')

# turned so the dome and the hotel's screen look at the camera
R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('tashkent-modernist-architecture')
