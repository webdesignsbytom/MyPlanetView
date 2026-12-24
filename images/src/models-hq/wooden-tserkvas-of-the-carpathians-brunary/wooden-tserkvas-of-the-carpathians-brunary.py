# The Church of St Michael the Archangel at Brunary Wyzne, one of the Wooden Tserkvas of the Carpathian Region
# (Poland), in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres. The Lemko church of 1797 in
# its three parts rising to the west: the sanctuary and the nave, their log walls clad in shingles on a field-stone
# sill, each under a broken tented roof of shingles with a short boarded break, an octagonal drum, an onion cupola,
# a false lantern, a second small onion and a three-barred cross; the skirt roof (soboty) round them; the west tower
# with its sloping boarded walls, west door and slits, the overhanging belfry with its arched openings, its tented
# roof and the tallest cupola. The churchyard's low stone wall with a shingled coping and the roofed gate, the
# graves, the path to the west door, the old trees in stands round it, the meadow's grass, people.
# Run: blender -b --factory-startup -P wooden-tserkvas-of-the-carpathians-brunary.py -- out.png 1024 out.blend 256
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood, grass_drifts, Land
import numpy as np

setup(base=False)
PL = Plan(0.085)
S = PL.S
REACH = PL.reach
rng = random.Random(1797)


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

from hq import wood_material

# ------------------------------------------------------------------ the plan: the church along x (west tower, nave, sanctuary to the east), its south side to the front
TC, TB, TT, ZT = -8.0, 3.3, 2.65, 10.2          # the tower: its middle, half-width at the ground and at the top of its sloping walls, that top
NX0, NX1, NY, ZN = -4.9, 4.9, 4.6, 6.2          # the nave: its ends, half-width, walls' top
SX0, SX1, SY, ZS = 4.8, 10.8, 3.3, 5.2          # the sanctuary: its ends, half-width, walls' top
WALL = [(-11.8, -9.5), (11.0, -9.5), (14.0, -6.5), (14.0, 6.0)]   # the churchyard's low stone wall along the front and the east end
GX = -9.5                                       # its gate
PATHS = [[(-9.5, -21.0), (-9.5, -6.9), (-12.4, -5.0), (-13.1, -1.6), (-12.0, 0.0)], [(-9.5, -7.6), (4.0, -7.6)]]
GN, GR = 1001, 21.0
gx = np.linspace(-GR, GR, GN)
X, Y = np.meshgrid(gx, gx)
RR = np.hypot(X, Y)
n1, n2, n3 = fbm(X, Y, 5.0, 81), fbm(X, Y, 1.3, 82), fbm(X, Y, 11.0, 83)
BD = np.maximum(np.maximum(np.maximum(-14.5 - X, X - 14.5), np.maximum(-10.5 - Y, Y - 7.5)), 0.0)   # how far out from the churchyard
BACK = -0.53 * X + 0.848 * Y                    # how far back from the camera, once turned
HG = smooth(BD / 4.0) * (0.5 * (n1 - 0.5) + 1.6 * smooth((BACK - 9.0) / 7.0)) * smooth((REACH - 2.2 - RR) / 4.0)
PD = np.full(X.shape, 1e9)
for p in PATHS:
    PD = np.minimum(PD, poly_dist(X, Y, p))
PW = np.where(Y < -7.0, 1.0, 0.75)              # the path is wider out to the gate
WD = poly_dist(X, Y, WALL)                      # how far from the churchyard wall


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
    img[:] = rgb('#83ab4f') * (0.92 + 0.13 * n1)[..., None]                           # the meadow, two-toned
    img += (rgb('#9cbb5d') - img) * (0.5 * smooth((n3 - 0.55) / 0.15))[..., None]
    img += (rgb('#6e9547') - img) * (0.45 * smooth((n2 - 0.6) / 0.12))[..., None]
    n4 = fbm(X, Y, 3.2, 84)
    img += (rgb('#a6c065') - img) * (0.55 * smooth((n4 - 0.56) / 0.1))[..., None]          # the meadow's second tone, in patches
    img += (rgb('#62893f') - img) * (0.4 * smooth((0.42 - n4) / 0.1))[..., None]
    rimg = img.copy()
    yard = (X > -11.8) & (X < 14.0) & (Y > -9.5) & (Y < 7.0)
    img[yard] += ((rgb('#79a44a') - img) * 0.35)[yard]                               # the mown churchyard
    drip = (np.maximum(np.abs(X - (NX0 + NX1) / 2) - (NX1 - NX0) / 2 - 1.5, np.abs(Y) - NY - 1.5) < 0.0) | (np.maximum(np.abs(X - (SX0 + SX1) / 2) - (SX1 - SX0) / 2 - 1.5, np.abs(Y) - SY - 1.5) < 0.0) \
        | (np.maximum(np.abs(X - TC) - TB - 1.5, np.abs(Y) - TB - 1.5) < 0.0)
    img[drip] = (rgb('#a59c8a') * (0.94 + 0.1 * n2)[..., None])[drip]               # the gravel under the skirt roof's drip
    pth = (PD < PW) & (RR < REACH - 2.8)
    img[pth] = (rgb('#d3c6a6') * (0.95 + 0.08 * n2)[..., None])[pth]               # the path to the west door
    rim = RR > REACH - 2.6
    img[rim] = rimg[rim]                                                              # only grass at the rim
    return img


IMG = ground_picture()
M['brGround'] = picture('brGround', IMG, 2 * GR)
land = ground_tile(lambda x, y: hg(x / S, y / S) * S, [M['brGround']], lambda z, nz, x, y: 0, rings=300, segs=900)
BEFORE = set(bpy.data.objects)


def zs(period):
    """A banded material's scale for bands `period` metres apart."""
    return math.pi / 10.0 / (period * S)


M['brShingle'] = cavity(banded(material('brShingle', '#7c7468', 0.9, vary='#686157', vary_scale=1.0 / (1.5 * S), bump=0.5, bump_scale=1.0 / (0.12 * S)), 'Z', zs(0.24), 0.55), 0.02, 0.5)
M['brWall'] = cavity(banded(material('brWall', '#5d4230', 0.9, vary='#4c3628', vary_scale=1.0 / (1.5 * S), bump=0.5, bump_scale=1.0 / (0.12 * S)), 'Z', zs(0.22), 0.6), 0.02, 0.45)
M['brBoards'] = cavity(boarded(material('brBoards', '#6b4f3a', 0.85, vary='#5a4333', vary_scale=1.0 / (1.5 * S), bump=0.3, bump_scale=1.0 / (0.2 * S)), 0.26 * S, 0.45), 0.02, 0.45)
M['brStone'] = cavity(masonry('brStone', '#aaa293', '#726b60', scale=1.0 / (0.9 * S), rough=0.9, vary='#9a9283'), 0.02, 0.45)
M['brGrave'] = material('brGrave', '#c2bcb0', 0.8, vary='#ada79b', vary_scale=1.0 / (0.6 * S))
M['brWood'] = wood_material('brWood', '#8a6440', '#5c3f26')
M['brDark'] = material('brDark', '#221a14', 0.95)
M['brIron'] = material('brIron', '#2c2a27', 0.45, metallic=0.6)
K = Kit(PL)


def stack(role, cx, cy, sides, rings):
    """A closed solid through rings of (half-width along x, half-width along y, z), bottom to top, each ring a square
    (sides 4) or a regular polygon stretched to its half-widths; a last ring of zero width ends in a point."""
    bm = K.bm(role)
    c = math.cos(math.pi / sides)
    angs = [2.0 * math.pi * (k + 0.5) / sides for k in range(sides)]
    loops = []
    for hx, hy, z in rings:
        if hx < 1e-4:
            loops.append(bm.verts.new(PL.p(cx, cy, z)))
        else:
            loops.append([bm.verts.new(PL.p(cx + hx * math.cos(a) / c, cy + hy * math.sin(a) / c, z)) for a in angs])
    bm.faces.new(list(reversed(loops[0])))
    for a, b in zip(loops, loops[1:]):
        if isinstance(b, list):
            for k in range(sides):
                bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
        else:
            for k in range(sides):
                bm.faces.new((a[k], a[(k + 1) % sides], b))
    if isinstance(loops[-1], list):
        bm.faces.new(loops[-1])


def tent(hx0, hy0, z0, hx1, hy1, z1, courses, lip=0.09, drop=0.06, fascia=0.2):
    """A tented roof's stage as rings for stack(): a fascia at the eaves, then courses of shingles from (hx0, hy0) at z0
    up to (hx1, hy1) at z1, each course's foot standing `lip` proud of the one above it and `drop` below its top, so every
    course throws its own shadow line."""
    rings = [(hx0 + lip, hy0 + lip, z0 - fascia), (hx0 + lip, hy0 + lip, z0)]
    for i in range(courses):
        t0, t1 = i / courses, (i + 1) / courses
        if i:
            rings.append((hx0 + (hx1 - hx0) * t0 + lip, hy0 + (hy1 - hy0) * t0 + lip, z0 + (z1 - z0) * t0 - drop))
        rings.append((hx0 + (hx1 - hx0) * t1, hy0 + (hy1 - hy0) * t1, z0 + (z1 - z0) * t1))
    return rings


def onion(u, z0):
    """A shingled onion cupola u metres in radius from z0: its neck, its bulb, its drawn-out tip, in octagonal facets."""
    prof = [(0.48, 0.0), (0.62, 0.12), (0.92, 0.38), (1.04, 0.66), (1.0, 0.92), (0.8, 1.22), (0.52, 1.5), (0.3, 1.78), (0.16, 2.05), (0.0, 2.3)]
    return [(r * u, r * u, z0 + z * u) for r, z in prof]


def cross(x, y, z, h):
    """The three-barred iron cross, its bars across x so they face the camera."""
    tube(f'brCross{x:.1f}', M['brIron'], [PL.p(x, y, z), PL.p(x, y, z + h)], 0.07 * S)
    tube(f'brCrossTop{x:.1f}', M['brIron'], [PL.p(x - 0.28 * h, y, z + 0.86 * h), PL.p(x + 0.28 * h, y, z + 0.86 * h)], 0.06 * S)
    tube(f'brCrossMid{x:.1f}', M['brIron'], [PL.p(x - 0.42 * h, y, z + 0.66 * h), PL.p(x + 0.42 * h, y, z + 0.66 * h)], 0.065 * S)
    tube(f'brCrossLow{x:.1f}', M['brIron'], [PL.p(x - 0.25 * h, y, z + 0.32 * h), PL.p(x + 0.25 * h, y, z + 0.44 * h)], 0.06 * S)


def cupola(cx, cy, z0, drum, u, h_cross):
    """The cupola on a roof's top: an octagonal boarded drum, the shingled onion, the small false lantern, a second,
    smaller onion and the cross."""
    stack('boards', cx, cy, 8, [(drum, drum, z0 - 0.3), (drum, drum, z0 + 0.55 * u)])
    stack('shingle', cx, cy, 8, [(drum + 0.12, drum + 0.12, z0 + 0.55 * u - 0.08), (drum + 0.12, drum + 0.12, z0 + 0.55 * u + 0.06)])
    z = z0 + 0.55 * u + 0.06
    stack('shingle', cx, cy, 8, onion(u, z - 0.04))
    z += 2.1 * u                                                                       # the false lantern on the bulb's neck
    lr = 0.34 * u
    stack('boards', cx, cy, 8, [(lr, lr, z - 0.1), (lr, lr, z + 0.55 * u)])
    stack('shingle', cx, cy, 8, onion(0.42 * u, z + 0.5 * u))
    cross(cx, cy, z + 0.5 * u + 0.82 * u, h_cross)


def skirt(role, pts, z, out, drop, th=0.22, closed=True):
    """The soboty: a skirt roof from the wall line at height z, out `out` metres and down `drop`, th thick, mitred at
    its corners, an open run ending square; pts anticlockwise."""
    n = len(pts)
    norms = []
    for k in range(n if closed else n - 1):
        (ax, ay), (bx, by) = pts[k], pts[(k + 1) % n]
        length = math.hypot(bx - ax, by - ay)
        norms.append(((by - ay) / length, -(bx - ax) / length))
    ms = []
    for k in range(n):
        if closed or 0 < k < n - 1:
            a, b = norms[k - 1], norms[k]
        else:
            a = b = norms[0] if k == 0 else norms[-1]
        d = 1.0 + a[0] * b[0] + a[1] * b[1]
        ms.append(((a[0] + b[0]) / d, (a[1] + b[1]) / d))
    bm = K.bm(role)
    inner = [bm.verts.new(PL.p(x, y, z)) for x, y in pts]
    outer = [bm.verts.new(PL.p(x + out * mx, y + out * my, z - drop)) for (x, y), (mx, my) in zip(pts, ms)]
    outer_lo = [bm.verts.new(PL.p(x + out * mx, y + out * my, z - drop - th)) for (x, y), (mx, my) in zip(pts, ms)]
    inner_lo = [bm.verts.new(PL.p(x - 0.05 * mx, y - 0.05 * my, z - th)) for (x, y), (mx, my) in zip(pts, ms)]
    for k in range(n if closed else n - 1):
        j = (k + 1) % n
        bm.faces.new((inner[k], outer[k], outer[j], inner[j]))
        bm.faces.new((outer[k], outer_lo[k], outer_lo[j], outer[j]))
        bm.faces.new((outer_lo[k], inner_lo[k], inner_lo[j], outer_lo[j]))
        bm.faces.new((inner_lo[k], inner[k], inner[j], inner_lo[j]))
    if not closed:
        bm.faces.new((inner[0], inner_lo[0], outer_lo[0], outer[0]))
        bm.faces.new((inner[-1], outer[-1], outer_lo[-1], inner_lo[-1]))


def framed(x, y, nx, ny, z, w, h):
    """A small window, dark in its plank frame."""
    K.opening('dark', x, y, z, w, h, nx, ny, 'rect', 0.3)
    K.relief('wood', x, y, nx, ny, -0.08, 0.12, [(-w / 2 - 0.16, z - 0.16), (w / 2 + 0.16, z - 0.16), (w / 2 + 0.16, z + h + 0.16), (-w / 2 - 0.16, z + h + 0.16)])


# ------------------------------------------------------------------ the nave and the sanctuary: the field-stone sill, the shingled log walls, small windows
NAVE = [(NX0, -NY), (NX1, -NY), (NX1, NY), (NX0, NY)]
SANC = [(SX0, -SY), (SX1, -SY), (SX1, SY), (SX0, SY)]
K.solid('stone', offset_outline(NAVE, 0.2), -0.2, 0.55)
K.solid('stone', offset_outline(SANC, 0.2), -0.2, 0.52)
K.solid('wall', NAVE, 0.45, ZN)
K.solid('wall', SANC, 0.42, ZS)
for x in (-2.3, 2.1):
    framed(x, -NY, 0.0, -1.0, 3.55, 0.75, 1.05)
    framed(x, NY, 0.0, 1.0, 3.55, 0.75, 1.05)
framed(7.9, -SY, 0.0, -1.0, 3.25, 0.7, 0.95)
framed(SX1, 0.0, 1.0, 0.0, 3.25, 0.7, 0.95)
K.band('wood', NAVE, ZN - 0.55, ZN - 0.25, 0.1)                                     # the wall plates under the eaves
K.band('wood', SANC, ZS - 0.53, ZS - 0.24, 0.1)

# ------------------------------------------------------------------ the soboty round the nave, the sanctuary and the tower
skirt('shingle', NAVE, 2.85, 1.35, 0.75)
skirt('shingle', [(SX0 + 0.05, -SY), (SX1, -SY), (SX1, SY), (SX0 + 0.05, SY)], 2.8, 1.3, 0.72, closed=False)

# ------------------------------------------------------------------ the nave's broken tented roof, its break and its cupola
NCX = (NX0 + NX1) / 2
stack('shingle', NCX, 0.0, 4, tent(NX1 - NCX + 0.8, NY + 0.8, ZN - 0.1, 2.35, 2.35, 9.7, 6))
K.box('boards', NCX - 2.05, -2.05, NCX + 2.05, 2.05, 9.4, 10.75)                  # the break: a short boarded wall
stack('shingle', NCX, 0.0, 4, tent(2.55, 2.55, 10.65, 0.85, 0.85, 12.9, 4, fascia=0.16))
cupola(NCX, 0.0, 12.75, 0.66, 1.15, 1.9)

# ------------------------------------------------------------------ the sanctuary's lower broken tented roof and cupola
SCX = (SX0 + SX1) / 2
stack('shingle', SCX, 0.0, 4, tent(SX1 - SCX + 0.7, SY + 0.7, ZS - 0.1, 1.65, 1.65, 7.7, 5))
K.box('boards', SCX - 1.45, -1.45, SCX + 1.45, 1.45, 7.45, 8.35)
stack('shingle', SCX, 0.0, 4, tent(1.85, 1.85, 8.25, 0.62, 0.62, 9.85, 3, fascia=0.14))
cupola(SCX, 0.0, 9.72, 0.5, 0.92, 1.6)

# ------------------------------------------------------------------ the tower: sloping boarded walls on its stone sill, the west door, slits, the overhanging belfry, its tented roof and cupola
K.solid('stone', [(TC - TB - 0.22, -TB - 0.22), (TC + TB + 0.05, -TB - 0.22), (TC + TB + 0.05, TB + 0.22), (TC - TB - 0.22, TB + 0.22)], -0.2, 0.5)
stack('boards', TC, 0.0, 4, [(TB, TB, 0.42), (TT, TT, ZT)])


def tower_half(z):
    return TB + (TT - TB) * (z - 0.42) / (ZT - 0.42)


h28 = tower_half(2.85)
skirt('shingle', [(NX0 - 0.05, h28), (TC - h28, h28), (TC - h28, -h28), (NX0 - 0.05, -h28)], 2.85, 1.35, 0.75, closed=False)
xw = TC - tower_half(1.0)
K.opening('dark', xw - 0.03, 0.0, 0.5, 1.2, 1.85, -1.0, 0.0, 'round', 0.4)        # the west door
K.relief('wood', xw - 0.03, 0.0, -1.0, 0.0, -0.3, 0.16, [(-1.0, 0.45), (1.0, 0.45), (1.0, 2.2), (0.0, 2.8), (-1.0, 2.2)])
for z in (4.6, 7.0):                                                               # slit windows
    hz = tower_half(z + 0.45)
    K.opening('dark', TC + 0.6, -hz, z, 0.3, 0.9, 0.0, -1.0, 'rect', 0.3)
    K.opening('dark', TC - hz, -0.6, z, 0.3, 0.9, -1.0, 0.0, 'rect', 0.3)
BH, ZB0, ZB1 = 3.05, ZT - 0.25, ZT + 3.3                                          # the belfry (izbica): its half-width, floor, top
BSQ = [(TC - BH, -BH), (TC + BH, -BH), (TC + BH, BH), (TC - BH, BH)]
K.box('boards', TC - BH, -BH, TC + BH, BH, ZB0, ZB1)
skirt('shingle', BSQ, ZB0 + 0.4, 0.5, 0.6, th=0.18)                               # its flared apron
K.band('wood', BSQ, ZB0 + 0.9, ZB0 + 1.06, 0.08)
K.band('wood', BSQ, ZB1 - 0.28, ZB1 - 0.04, 0.1)
for nx, ny in ((0.0, -1.0), (0.0, 1.0), (-1.0, 0.0), (1.0, 0.0)):
    for u in (-1.9, -0.63, 0.63, 1.9):
        K.opening('dark', TC + nx * BH - ny * u, ny * BH + nx * u, ZB0 + 1.25, 0.66, 1.4, nx, ny, 'round', 0.28)
stack('shingle', TC, 0.0, 4, tent(BH + 0.55, BH + 0.55, ZB1 - 0.08, 0.8, 0.8, ZB1 + 3.4, 6))
cupola(TC, 0.0, ZB1 + 3.25, 0.62, 1.32, 2.1)

# ------------------------------------------------------------------ the churchyard: the low stone wall with its coping, the roofed gate, graves
def wall_piece(p, q, ep, eq, k):
    """A run of the wall from p to q with its shingled coping, carried on past a corner by ep or eq metres."""
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    dx, dy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    for role, half, e, z0, z1 in (('stone', 0.3, 0.0, -0.2, 0.95 - 0.02 * k), ('shingle', 0.42, 0.1, 0.9 - 0.02 * k, 1.08 + 0.025 * k)):   # each run's top a little higher, so none lie in one plane where they cross
        a = (p[0] - dx * (ep + e), p[1] - dy * (ep + e))
        b = (q[0] + dx * (eq + e), q[1] + dy * (eq + e))
        K.solid(role, [(a[0] + dy * half, a[1] - dx * half), (b[0] + dy * half, b[1] - dx * half), (b[0] - dy * half, b[1] + dx * half), (a[0] - dy * half, a[1] + dx * half)], z0, z1)


for k, (a, b) in enumerate(zip(WALL, WALL[1:])):
    ep, eq = (0.0 if k == 0 else 0.3), (0.0 if k == len(WALL) - 2 else 0.3)
    if a[1] == b[1] == -9.5 and a[0] < GX < b[0]:
        wall_piece(a, (GX - 1.5, -9.5), ep, 0.0, k)
        wall_piece((GX + 1.5, -9.5), b, 0.0, eq, k)
    else:
        wall_piece(a, b, ep, eq, k)
for x, y in (WALL[0], WALL[-1]):                                                   # the piers at the wall's two ends
    K.solid('stone', [(x - 0.36, y - 0.36), (x + 0.36, y - 0.36), (x + 0.36, y + 0.36), (x - 0.36, y + 0.36)], -0.2, 1.3)
for sx in (-1, 1):                                                                 # the gate: its posts, beam and little shingle roof
    K.box('wood', GX + sx * 1.5 - 0.22, -9.72, GX + sx * 1.5 + 0.22, -9.28, -0.2, 2.75)
K.box('wood', GX - 1.85, -9.78, GX + 1.85, -9.22, 2.5, 2.82)
K.prism_x('shingle', GX - 2.3, GX + 2.3, coursed_profile(-10.55, -8.45, 2.78, -9.5, 3.95, 3, 0.07))
GRAVES = [(0.6, -8.6), (2.1, -8.3), (3.7, -8.7), (5.3, -8.4), (6.9, -8.8), (8.4, -8.5), (9.9, -8.2), (12.4, -4.6), (12.7, -2.4), (12.3, 2.3), (12.8, 4.2)]
for k, (x, y) in enumerate(GRAVES):
    h = 0.95 + 0.25 * rng.random()
    K.box('grave', x - 0.32, y - 0.24, x + 0.32, y + 0.24, -0.15, 0.32)
    K.box('grave', x - 0.07, y - 0.07, x + 0.07, y + 0.07, 0.3, 0.3 + h)
    K.box('grave', x - 0.32, y - 0.06, x + 0.32, y + 0.06, 0.3 + 0.62 * h, 0.3 + 0.62 * h + 0.13)

# ------------------------------------------------------------------ the old trees in grouped stands outside the wall, the meadow's grass (scenery.py), people
LANDS = Land(base=lambda x, y: hg(x / S, y / S) * S)


def keep_clear(x, y, r):
    xm, ym, rm = x / S, y / S, r / S
    return (-13.2 - rm < xm < 14.6 + rm and -10.2 - rm < ym < 6.8 + rm) or sample(PD, xm, ym) < 1.3 + rm


def keep_grass(x, y, r):
    xm, ym, rm = x / S, y / S, r / S
    return ((-12.9 - rm < xm < 12.4 + rm and -6.3 - rm < ym < 6.3 + rm) or sample(PD, xm, ym) < 1.2 + rm or sample(WD, xm, ym) < 0.8 + rm
            or any(math.hypot(xm - gx_, ym - gy_) < 0.7 + rm for gx_, gy_ in GRAVES))


WOODS = ('#4f7a34', '#5d8a3c', '#46702f')
for k, (cx, cy, r) in enumerate(((-15.5, 9.0, 5.0), (-6.0, 13.5, 5.5), (5.0, 12.0, 5.0), (12.5, 10.0, 4.5), (-17.5, -2.0, 3.6), (-17.0, 3.8, 3.2), (-16.0, -6.5, 3.0),
                                  (-12.5, -12.0, 2.4), (16.4, 1.0, 3.2))):
    wood(LANDS, (cx * S, cy * S, r * S), kind='broadleaf', size=2.6 * S, density=1.4, cap=70, seed=60 + k, colours=WOODS, gaps=0.05, edge=0.2, avoid=keep_clear)
grass_drifts(LANDS, None, size=0.55 * S, density=2.4, cap=2400, seed=67, colours=('#78a042', '#8dac52', '#68903c'), avoid=keep_grass)
SPOTS = [(-10.6, -6.4), (-12.9, -3.2), (-3.5, -7.4), (11.6, -0.8)]
K.people([(x, y, 0.0) for x, y in SPOTS], PL.people_scale(exaggerate=1.5), seed=1797)
K.build({'wall': M['brWall'], 'shingle': M['brShingle'], 'boards': M['brBoards'], 'stone': M['brStone'], 'wood': M['brWood'], 'grave': M['brGrave'],
         'dark': M['brDark']}, name='brunary')

# turned so the church's south side and its sanctuary look at the camera, the tower behind to the left
R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('wooden-tserkvas-of-the-carpathians-brunary')
