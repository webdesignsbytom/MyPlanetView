# Monticello in the high-quality look (hq.py, parts.py), laid out in metres, its dependencies, gardens and
# Mulberry Row drawn closer in, as from the West Lawn. Jefferson's house of Flemish-bond brick on its
# little mountain: the tall white-framed sashes with dark green shutters and the small windows over them,
# the polygonal bays at its ends, the white Doric entablature and balustrade round the low grey roof, the
# chimneys, the portico of four Doric columns under its pediment with the round window, and the octagonal
# dome with a round window in each face of its drum and the skylight on top. The L-shaped terrace walks
# over the dependencies with their Chinese railings, ending in the two pavilions. The West Lawn with the
# winding roundabout walk round it between continuous flower borders, the oval beds by the house, groups
# of trees with smooth crowns and one copper beech; the fishpond. On the east, Mulberry Row: the lane, the
# log cabins and the stone weaver's cottage among mulberry trees. In front, below its stone wall, the
# vegetable-garden terrace in its beds and the garden pavilion on the wall. Visitors.
# The ground is one piece with the base (ground_tile), its colours one picture over the whole tile.
# Run: blender -b --factory-startup -P monticello.py -- monticello-1024.png 1024 monticello.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
import numpy as np

setup(base=False)
PL = Plan(0.032)
S = PL.S
rng = random.Random(1772)                      # building began in 1769; Jefferson moved in in 1770
TOPZ = 2.0                                     # the mountaintop over the garden terrace
WALLY = -29.5                                  # the garden's stone wall
HX, HY0, HY1, HH = 14.5, 2.0, 15.0, 8.0         # the house: half-width, west and east walls, height to the frieze
TW, TXC, TY0, TYC, TH = 5.6, 26.0, -17.0, 11.8, 1.6   # the terraces: width, middle of the long runs, their ends, the cross runs, height
LOOP = (0.0, -11.5, 18.5, 12.5)                # the roundabout walk: its middle and half-axes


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
    best, along, s0 = np.full(X.shape, 1e9), np.zeros(X.shape), 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy
        t = np.clip(((X - x0) * dx + (Y - y0) * dy) / L2, 0.0, 1.0)
        d = np.hypot(X - x0 - t * dx, Y - y0 - t * dy)
        m = d < best
        best, along = np.where(m, d, best), np.where(m, s0 + t * math.sqrt(L2), along)
        s0 += math.sqrt(L2)
    return best, along


def picture(name, img, sx, sz=None, centre=(0.0, 0.0), z0=0.0, proj='FLAT', rough=0.8, vary=0.08, bump=0.3):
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
    mp.inputs['Location'].default_value = (0.5 - centre[0] / sx, 0.5 - centre[1] / sx, -(G + z0 * S) / ((sz or sx) * S)) if proj == 'FLAT' else (0.0, 0.0, 0.0)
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


def flemish(n=512, courses=20):
    """Flemish bond: each course stretcher, header, stretcher, the next set over by half a brick, the headers
    burnt darker, every brick its own shade, pale lime joints."""
    U, V = np.meshgrid((np.arange(n) + 0.5) / n, (np.arange(n) + 0.5) / n)
    c = np.floor(V * courses)
    t = U * 24.0 + (c % 2) * 1.5
    k = np.floor(t / 3.0)
    f = t - k * 3.0
    header = f >= 2.0
    fu = np.where(header, f - 2.0, f / 2.0)
    fv = V * courses - c
    h = (np.sin((k * 2 + header) * 12.9898 + c * 78.233) * 43758.5453) % 1.0
    img = np.empty((n, n, 3))
    img[:] = rgb('#a9553c')
    img *= (0.88 + 0.2 * h)[..., None]
    img[header] = rgb('#86412f') * (0.9 + 0.2 * h[header])[..., None]
    fill(img, (fu < 0.06) | (fu > 0.94) | (fv < 0.1) | (fv > 0.9), '#d9cbb0')
    return img


# ------------------------------------------------------------------ the roundabout walk and its borders
def loop_pts(off=0.0, n=160):
    """The roundabout walk's line, round the West Lawn from one side of the house to the other, winding a little."""
    cx, cy, a, b = LOOP
    pts = []
    for k in range(n + 1):
        t = math.radians(118.0 + (304.0) * k / n)
        c, s_ = math.cos(t), math.sin(t)
        r = 1.0 + 0.035 * math.sin(5 * t + 0.7) + 0.02 * math.sin(11 * t)
        x = (a + off) * r * math.copysign(abs(c) ** (2 / 2.6), c)
        y = (b + off) * r * math.copysign(abs(s_) ** (2 / 2.6), s_)
        pts.append((cx + x, cy + y))
    return pts


WALK = loop_pts()
OVAL_E = [(9.0 * math.cos(2 * math.pi * k / 48), 27.0 + 5.0 * math.sin(2 * math.pi * k / 48)) for k in range(49)]   # the carriage turn on the East Lawn
WALKS = [WALK, [(-27.0, WALLY + 1.8), (27.0, WALLY + 1.8)], [(33.0, -24.0), (33.5, -6.0), (33.0, 10.0), (33.6, 25.5)],
         [(-22.0, -24.0), (-30.0, -14.0), (-34.0, -2.0)], [(0.0, 15.5), (0.0, 22.0)], OVAL_E]
GN, GR = 1201, 48.0
gx = np.linspace(-GR, GR, GN)
X, Y = np.meshgrid(gx, gx)
RR = np.hypot(X, Y)
REACH = PL.reach
TOP = TOPZ * smooth((REACH - 1.5 - RR) / 7.0)
GARDEN = (Y < WALLY) & (np.abs(X) < 31.0)
STEP = smooth((WALLY - Y) / 0.45) * smooth((26.0 - np.abs(X)) / 5.0)
WD, WS = poly_dist(X, Y, WALK)
BORDER = (WD > 1.0) & (WD < 2.4)                                                       # the flower borders both sides of the walk
OVALS = [(-19.5, -0.5, 2.6, 1.6), (19.5, -0.5, 2.6, 1.6), (-19.8, 6.5, 1.7, 2.6), (19.8, 6.5, 1.7, 2.6)]
OV = np.zeros(X.shape, bool)
for ox, oy, ax, ay in OVALS:
    OV |= ((X - ox) / ax) ** 2 + ((Y - oy) / ay) ** 2 < 1.0
BEDS = BORDER | OV
HG = TOP * (1.0 - STEP) + 0.22 * smooth((np.minimum(WD - 1.0, 2.4 - WD)) / 0.3) * BORDER
for ox, oy, ax, ay in OVALS:
    q = np.sqrt(((X - ox) / ax) ** 2 + ((Y - oy) / ay) ** 2)
    HG = HG + 0.22 * smooth((1.0 - q) / 0.2) * (TOP > TOPZ - 0.01)
HG = HG + 0.12 * (fbm(X, Y, 9.0, 4) - 0.5) * GARDEN


def sample(grid, x, y):
    fx = min(max((x + GR) / (2 * GR) * (GN - 1), 0.0), GN - 1.001)
    fy = min(max((y + GR) / (2 * GR) * (GN - 1), 0.0), GN - 1.001)
    i, j = int(fx), int(fy)
    tx, ty = fx - i, fy - j
    return (grid[j, i] * (1 - tx) + grid[j, i + 1] * tx) * (1 - ty) + (grid[j + 1, i] * (1 - tx) + grid[j + 1, i + 1] * tx) * ty


def hg(x, y):
    return sample(HG, x, y)


PD = WD.copy()                                                                    # how far from any walk
for w in WALKS[1:]:
    PD = np.minimum(PD, poly_dist(X, Y, w)[0])


def ground_picture():
    img = np.empty((GN, GN, 3))
    n1, n2, n3 = fbm(X, Y, 7.0, 41), fbm(X, Y, 2.2, 42), fbm(X, Y, 15.0, 43)
    img[:] = rgb('#6f9e45') * (0.93 + 0.13 * n1)[..., None]                           # the lawns, their tones shading into each other
    img += (rgb('#86ad57') - rgb('#6f9e45')) * (0.55 * smooth((n3 - 0.42) / 0.35) * (0.6 + 0.4 * n2))[..., None]
    lawn = img.copy()                                                                 # kept for the rim
    fill(img, PD < 0.95, '#d8cba8')                                                    # gravel walks
    fill(img, (PD < 0.95) & (n2 > 0.6), '#cdbf9b')
    fill(img, (PD < 1.1) & (PD >= 0.95), '#b8aa86')
    # the flower borders: drifts of one kind of flower after another along the walk, foliage between
    drift = np.floor(WS / 3.6 + 1.6 * fbm(X, Y, 4.0, 44))                            # drifts a few metres long, two along the border's width
    kind = (np.sin(drift * 12.9898 + np.floor(WD / 1.7) * 3.3) * 43758.5453) % 1.0
    fill(img, BEDS, '#4f7a37')
    cols = ['#e5c23e', '#8a62b5', '#f1ede3', '#e08a3a', '#5d7fc6', '#b19ad6', '#f0d35c']
    for j, c in enumerate(cols):
        fill(img, BORDER & (kind >= j / len(cols)) & (kind < (j + 1) / len(cols)) & (n2 > 0.3), c)
    fill(img, BORDER & (n2 > 0.78), '#5c8a3e')
    for k, (ox, oy, ax, ay) in enumerate(OVALS):
        q = ((X - ox) / ax) ** 2 + ((Y - oy) / ay) ** 2
        fill(img, (q < 0.85) & (n2 > 0.3), cols[(k * 2 + 1) % len(cols)])
        fill(img, (q < 0.35) & (n2 > 0.3), cols[(k * 2 + 4) % len(cols)])
    # the vegetable garden: beds of different crops, each its own size, its rows running its own way
    gb = (Y < WALLY - 0.8) & (np.abs(X) < 24.5) & (RR < REACH - 2.8)
    fill(img, gb, '#b9aa86')
    edges = [-24.5, -19.0, -14.5, -9.0, -4.0, 0.5, 5.5, 10.0, 15.5, 20.0, 24.5]
    crops = [('#7b5f45', '#5e8a3c', 0.55, 0.0), ('#6f5540', '#8ab058', 0.7, 90.0), ('#7b5f45', '#4a7a39', 0.45, 0.0), ('#7a5d44', '#7d4f78', 0.6, 0.0),
             ('#76593f', '#6c9a45', 0.8, 90.0), ('#7b5f45', '#b5b04a', 0.5, 0.0), ('#6f5540', '#3f6e33', 0.65, 90.0), ('#7b5f45', '#97b862', 0.4, 0.0),
             ('#76593f', '#5b8a3d', 0.9, 0.0), ('#7a5d44', '#7f9e48', 0.55, 90.0), ('#7b5f45', '#4f7c3a', 0.7, 0.0)]
    for k in range(len(edges) - 1):
        for half, (y0, y1) in enumerate(((-38.5, WALLY - 1.2), (-60.0, -39.7))):
            m = gb & (X > edges[k] + 0.45) & (X < edges[k + 1] - 0.45) & (Y > y0) & (Y < y1)
            soil, leaf, sp, ang = crops[(k + 3 * half) % len(crops)]
            t = math.radians(ang)
            q = X * math.cos(t) + Y * math.sin(t)
            fill(img, m, soil)
            fill(img, m & ((q % sp) < sp * 0.55), leaf)
            fill(img, m & ((q % sp) < sp * 0.55) & (n2 > 0.62), '#6e9c4a')
    fill(img, (np.abs(X) < 24.5) & (np.abs(Y - (WALLY - 0.6)) < 0.6), '#9a8b6c')
    # Mulberry Row's lane, packed earth
    fill(img, (PD < 1.4) & (X > 30.0), '#bda886')
    rim = RR > REACH - 2.4                                                            # only lawn at the rim, so nothing streaks down the side
    img[rim] = lawn[rim]
    return img


M['moGround'] = picture('moGround', ground_picture(), 2 * GR, rough=0.88, vary=0.07, bump=0.35)
M['moWall'] = rubble('moWall', '#a99b86', '#6f665a', 0.7, 0.35, S, vary='#8e8170')
land = ground_tile(lambda x, y: hg(x / S, y / S) * S, [M['moGround'], M['moWall']],
                   lambda z, nz, x, y: 1 if nz < 0.5 else 0, rings=320, segs=960)
BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ materials
M['moBrick'] = picture('moBrick', flemish(), 4.0, 1.5, proj='BOX', rough=0.8, vary=0.1, bump=0.15)
M['moBrickDark'] = material('moBrickDark', '#7f3d2c', 0.85, vary='#743728', vary_scale=24, bump=0.15, bump_scale=240)
M['moTrim'] = cavity(material('moTrim', '#f4f1ea', 0.45, vary='#e9e5dc', vary_scale=14), 0.03, 0.5)
M['moTin'] = material('moTin', '#7f878c', 0.45, vary='#767e83', vary_scale=12, bump=0.04, metallic=0.25)
M['moShutter'] = material('moShutter', '#2d4a3a', 0.55, vary='#283f32', vary_scale=30)
M['moDeck'] = material('moDeck', '#9a7650', 0.75, vary='#8a6845', vary_scale=40)
M['moDark'] = material('moDark', '#2a2622', 0.9)
M['moLog'] = material('moLog', '#7c6044', 0.85, vary='#6c533a', vary_scale=30, bump=0.4, bump_scale=200)
M['moShingle'] = material('moShingle', '#6d655d', 0.85, vary='#625a52', vary_scale=30, bump=0.4, bump_scale=300)
M['moStone'] = rubble('moStone', '#b3a68f', '#756b5d', 0.5, 0.3, S, vary='#9a8d77')
M['moWater'] = material('moWater', '#5b7f86', 0.3, vary='#668b92', vary_scale=8)
M['moTrunk'] = material('moTrunk', '#5c4836', 0.9)
M['moLeaf1'] = material('moLeaf1', '#4f7f35', 0.85, vary='#5a8a3c', vary_scale=40, bump=0.6, bump_scale=300)
M['moLeaf2'] = material('moLeaf2', '#6a9441', 0.85, vary='#759e4a', vary_scale=40, bump=0.6, bump_scale=300)
M['moLeaf3'] = material('moLeaf3', '#3e6c38', 0.85, vary='#477642', vary_scale=40, bump=0.6, bump_scale=300)
M['moBeech'] = material('moBeech', '#6e3f3a', 0.85, vary='#7a4a42', vary_scale=40, bump=0.6, bump_scale=300)
M['moBean'] = material('moBean', '#5d8b3a', 0.85, vary='#6a9844', vary_scale=40, bump=0.6, bump_scale=300)

# ------------------------------------------------------------------ the house, the terraces and pavilions: built from the mountaintop and raised to it
KH = Kit(PL)
HOUSE0 = set(bpy.data.objects)
RAIL = bmesh.new()


def beam(bm, p0, p1, thick):
    d = p1 - p0
    rot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((p0 + p1) / 2) @ rot @ Matrix.Diagonal((thick * S, thick * S, d.length, 1)))


def sash(x, y, z, w, h, nx, ny, shutters=True):
    """A white-framed sash window, its panes divided, with dark green shutters folded back beside it."""
    KH.window(x, y, z, w, h, nx, ny, frame='trim', glass='glass', sill=True)
    if shutters:
        for s in (-1, 1):
            u = s * (w / 2 + 0.55)
            KH.relief('shutter', x - ny * u, y + nx * u, nx, ny, -0.1, 0.14, [(-0.32, z - 0.05), (0.32, z - 0.05), (0.32, z + h + 0.05), (-0.32, z + h + 0.05)])


# the main block with its polygonal end bays
BAY = [(HX, 5.4), (HX + 2.2, 6.6), (HX + 2.2, 10.4), (HX, 11.6)]
OUT = [(-HX, HY0), (HX, HY0)] + BAY + [(HX, HY1), (-HX, HY1)] + [(-x, y) for x, y in reversed(BAY)]
KH.solid('brick', OUT, -1.0, HH)
KH.band('brickDark', OUT, -1.0, 0.9, 0.12)
KH.band('trim', OUT, HH - 0.05, HH + 1.05, 0.2)
KH.band('trim', OUT, HH + 1.0, HH + 1.35, 0.55)
for k in range(len(OUT)):                                                             # the frieze's triglyphs
    (x0, y0), (x1, y1) = OUT[k], OUT[(k + 1) % len(OUT)]
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / L, -(x1 - x0) / L
    for j in range(int(L / 1.5)):
        t = (j + 0.5) / int(L / 1.5)
        KH.relief('trim', x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, nx, ny, 0.1, 0.32, [(-0.2, HH + 0.1), (0.2, HH + 0.1), (0.2, HH + 0.9), (-0.2, HH + 0.9)])
KH.hip('tin', -HX + 0.6, HY0 + 0.6, HX - 0.6, HY1 - 0.6, HH + 1.3, 2.8, 0.0)
for sx in (-1, 1):
    KH.polygon_roof('tin', [(sx * x, y) for x, y in BAY], (sx * HX, 8.5, HH + 2.4), HH + 1.3)
KH.parapet([(-HX - 0.25, HY0 - 0.25), (-6.8, HY0 - 0.25)], HH + 1.35, h=1.0, spacing=0.45, role='trim')
KH.parapet([(6.8, HY0 - 0.25), (HX + 0.25, HY0 - 0.25), (HX + 0.25, 5.2)], HH + 1.35, h=1.0, spacing=0.45, role='trim')
KH.parapet([(HX + 0.25, 11.8), (HX + 0.25, HY1 + 0.25), (-HX - 0.25, HY1 + 0.25), (-HX - 0.25, 11.8)], HH + 1.35, h=1.0, spacing=0.45, role='trim')
KH.parapet([(-HX - 0.25, 5.2), (-HX - 0.25, HY0 - 0.25)], HH + 1.35, h=1.0, spacing=0.45, role='trim')
for x, y in ((-10.5, 4.0), (10.5, 4.0), (-10.5, 13.0), (10.5, 13.0)):
    KH.box('brick', x - 0.7, y - 0.45, x + 0.7, y + 0.45, HH + 1.0, HH + 5.2)
    KH.box('trim', x - 0.82, y - 0.57, x + 0.82, y + 0.57, HH + 5.2, HH + 5.45)
for x in (-12.6, -9.0, 9.0, 12.6):                                                   # the west front's windows
    sash(x, HY0, 1.3, 1.5, 4.4, 0, -1)
    sash(x, HY0, 6.3, 1.3, 1.1, 0, -1, shutters=False)
for pts in (BAY, [(-x, y) for x, y in reversed(BAY)]):                               # the bays' windows, round their faces
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        sash((x0 + x1) / 2, (y0 + y1) / 2, 1.3, 1.25 if L > 3.0 else 1.0, 4.2, (y1 - y0) / L, -(x1 - x0) / L, shutters=L > 3.0)
for sx in (-1, 1):
    sash(sx * HX, 3.6, 1.3, 1.3, 4.2, sx, 0)
for x in (-4.2, 4.2):                                                                 # under the portico
    sash(x, HY0, 1.3, 1.4, 4.6, 0, -1, shutters=False)
KH.window(0.0, HY0, 0.9, 2.4, 5.0, 0, -1, frame='trim', glass='glass', sill=False)
# the portico
PY0 = HY0 - 8.5
KH.box('brickDark', -6.6, PY0, 6.6, HY0 + 0.2, -1.0, 1.0)
KH.box('trim', -6.75, PY0 - 0.15, 6.75, HY0 + 0.2, 1.0, 1.15)
for k in range(4):
    KH.box('trim', -4.0, PY0 - 0.45 - 0.5 * k, 4.0, PY0, -1.0, 0.85 - 0.28 * k)
for k, x in enumerate((-5.3, -1.8, 1.8, 5.3)):
    column(f'column{k}', M['moTrim'], *PL.xy(x, PY0 + 0.7), PL.p(0, 0, 1.15).z, (HH - 1.15) * S, 0.45 * S, segs=20)
for x in (-5.3, 5.3):
    KH.box('trim', x - 0.35, HY0 - 0.2, x + 0.35, HY0 + 0.05, 1.15, HH)
KH.box('trim', -6.6, PY0 + 0.1, 6.6, HY0, HH - 0.05, HH + 1.05)
KH.box('trim', -6.95, PY0 - 0.25, 6.95, HY0, HH + 1.0, HH + 1.35)
for j in range(9):
    KH.relief('trim', -6.0 + 1.5 * j, PY0 + 0.1, 0.0, -1.0, 0.1, 0.32, [(-0.2, HH + 0.1), (0.2, HH + 0.1), (0.2, HH + 0.9), (-0.2, HH + 0.9)])
KH.prism_y('tin', PY0 - 0.25, HY0 + 3.0, [(-7.1, HH + 1.3), (7.1, HH + 1.3), (0.0, HH + 4.4)])
KH.pediment(-6.6, PY0 + 0.1, 6.6, PY0 + 0.1, HH + 1.35, 2.9, out=0.45, role='trim')
KH.relief('trim', 0.0, PY0 + 0.1, 0.0, -1.0, 0.1, 0.32, [(0.9 * math.cos(2 * math.pi * j / 24), HH + 2.6 + 0.9 * math.sin(2 * math.pi * j / 24)) for j in range(24)])
KH.relief('glass', 0.0, PY0 + 0.1, 0.0, -1.0, 0.1, 0.36, [(0.62 * math.cos(2 * math.pi * j / 24), HH + 2.6 + 0.62 * math.sin(2 * math.pi * j / 24)) for j in range(24)])
# the dome: its octagonal drum of brick with a round window in each face, the grey dome, the skylight
DX, DY, DZ = 0.0, 7.5, HH + 1.3
OCT = [(DX + 5.6 * math.cos(math.pi * k / 4), DY + 5.6 * math.sin(math.pi * k / 4)) for k in range(8)]
KH.solid('brick', OCT, DZ - 0.5, DZ + 4.0)
KH.band('trim', OCT, DZ + 3.6, DZ + 4.2, 0.3)
for k in range(8):
    a = math.pi * (k + 0.5) / 4
    c, s_ = math.cos(a), math.sin(a)
    ap = 5.6 * math.cos(math.pi / 8)
    KH.relief('trim', DX + ap * c, DY + ap * s_, c, s_, -0.1, 0.12, [(0.85 * math.cos(2 * math.pi * j / 20), DZ + 2.1 + 0.85 * math.sin(2 * math.pi * j / 20)) for j in range(20)])
    KH.relief('glass', DX + ap * c, DY + ap * s_, c, s_, -0.1, 0.16, [(0.6 * math.cos(2 * math.pi * j / 20), DZ + 2.1 + 0.6 * math.sin(2 * math.pi * j / 20)) for j in range(20)])
lathe('dome', M['moTin'], [(r * S, z * S) for r, z in ((5.75, 0.0), (5.5, 1.1), (4.8, 2.3), (3.7, 3.25), (2.2, 3.85), (1.45, 4.0))],
      PL.p(DX, DY, DZ + 4.15).to_tuple(), segs=8)
cylinder('skylight', M['glass'], 1.4 * S, 0.7 * S, PL.p(DX, DY, DZ + 8.1).to_tuple(), segs=16)
lathe('skylightCap', M['moTrim'], [(1.55 * S, 0.0), (1.2 * S, 0.3 * S), (0.0, 0.42 * S)], PL.p(DX, DY, DZ + 8.75).to_tuple(), segs=16)
annulus('skylightRing', M['moTrim'], 1.65 * S, 1.3 * S, PL.p(0, 0, DZ + 8.0).z, PL.p(0, 0, DZ + 8.2).z, segs=16, center=PL.xy(DX, DY))

# the terraces over the dependencies, their Chinese railings, the pavilions


def railing(a, b, z0, z1):
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    n = max(1, int(L / 2.0))
    beam(RAIL, PL.p(a[0], a[1], z1), PL.p(b[0], b[1], z1), 0.16)
    beam(RAIL, PL.p(a[0], a[1], z0), PL.p(b[0], b[1], z0), 0.14)
    for j in range(n + 1):
        q = (a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n)
        KH.box('trim', q[0] - 0.1, q[1] - 0.1, q[0] + 0.1, q[1] + 0.1, z0 - 0.1, z1 + 0.1)
        if j < n:
            r_ = (a[0] + (b[0] - a[0]) * (j + 1) / n, a[1] + (b[1] - a[1]) * (j + 1) / n)
            beam(RAIL, PL.p(q[0], q[1], z0), PL.p(r_[0], r_[1], z1), 0.07)
            beam(RAIL, PL.p(q[0], q[1], z1), PL.p(r_[0], r_[1], z0), 0.07)


for sx in (-1, 1):
    runs = [(sorted((sx * (HX - 0.3), sx * (TXC + TW / 2))), (TYC, TYC + TW)), (sorted((sx * (TXC - TW / 2), sx * (TXC + TW / 2))), (TY0, TYC))]
    for (x0, x1), (y0, y1) in runs:
        KH.box('brick', x0, y0, x1, y1, -1.0, TH)
        KH.box('deck', x0 - 0.15, y0 - 0.15, x1 + 0.15, y1 + 0.15, TH, TH + 0.2)
    inner = sx * (TXC - TW / 2)
    outer = sx * (TXC + TW / 2)
    railing((inner, TY0), (inner, TYC), TH + 0.3, TH + 1.25)
    railing((sx * (HX + 0.3), TYC), (inner, TYC), TH + 0.3, TH + 1.25)
    railing((outer, TY0), (outer, TYC + TW), TH + 0.3, TH + 1.25)
    railing((outer, TYC + TW), (sx * (HX + 0.3), TYC + TW), TH + 0.3, TH + 1.25)
    for y in (-12.0, -6.0, 0.0, 6.0):
        KH.window(outer, y, 0.0, 1.1, 1.35, sx, 0, frame='trim', glass='door', sill=False, bars=False)
    # the pavilion at the terrace's end
    px, py = sx * TXC, TY0 - 3.5
    KH.box('brick', px - 3.5, py - 3.5, px + 3.5, py + 3.5, -1.0, 6.0)
    KH.band('brickDark', [(px - 3.5, py - 3.5), (px + 3.5, py - 3.5), (px + 3.5, py + 3.5), (px - 3.5, py + 3.5)], -1.0, 0.7, 0.1)
    KH.band('trim', [(px - 3.5, py - 3.5), (px + 3.5, py - 3.5), (px + 3.5, py + 3.5), (px - 3.5, py + 3.5)], 5.6, 6.3, 0.35)
    KH.hip('tin', px - 3.7, py - 3.7, px + 3.7, py + 3.7, 6.25, 2.6, 0.0)
    KH.box('brick', px + sx * 1.5 - 0.45, py + 1.5 - 0.45, px + sx * 1.5 + 0.45, py + 1.5 + 0.45, 6.0, 9.4)
    KH.box('trim', px + sx * 1.5 - 0.55, py + 1.5 - 0.55, px + sx * 1.5 + 0.55, py + 1.5 + 0.55, 9.4, 9.6)
    for u in (-1.6, 1.6):
        sash(px + u, py - 3.5, 0.7, 1.15, 2.2, 0, -1)
        sash(px + u, py - 3.5, 3.6, 1.15, 1.7, 0, -1)
        sash(px - sx * 3.5, py + u, 0.7, 1.15, 2.2, -sx, 0)
        sash(px - sx * 3.5, py + u, 3.6, 1.15, 1.7, -sx, 0)

# the garden pavilion on the wall
GPX, GPY = 11.0, WALLY + 2.4
KH.box('brick', GPX - 2.2, GPY - 2.2, GPX + 2.2, GPY + 2.2, -2.4, 3.9)
KH.band('trim', [(GPX - 2.2, GPY - 2.2), (GPX + 2.2, GPY - 2.2), (GPX + 2.2, GPY + 2.2), (GPX - 2.2, GPY + 2.2)], 3.6, 4.1, 0.28)
KH.hip('tin', GPX - 2.45, GPY - 2.45, GPX + 2.45, GPY + 2.45, 4.05, 2.1, 0.0)
KH.box('trim', GPX - 0.12, GPY - 0.12, GPX + 0.12, GPY + 0.12, 6.0, 6.6)
for nx, ny in ((0, -1), (1, 0), (-1, 0), (0, 1)):
    KH.window(GPX + nx * 2.2, GPY + ny * 2.2, 0.5, 1.5, 2.6, nx, ny, frame='trim', glass='glass', sill=False)
KH.build({'brick': M['moBrick'], 'brickDark': M['moBrickDark'], 'trim': M['moTrim'], 'tin': M['moTin'], 'glass': M['window'], 'shutter': M['moShutter'],
          'deck': M['moDeck'], 'door': M['moDark']}, name='house')
finish('railings', RAIL, M['moTrim'], smooth_sides=False)
for ob in set(bpy.data.objects) - HOUSE0:
    ob.matrix_world = Matrix.Translation((0.0, 0.0, TOPZ * S)) @ ob.matrix_world

# ------------------------------------------------------------------ Mulberry Row, the fishpond, the garden's trellises
K = Kit(PL)
for k, (x, y, w, d, kind) in enumerate(((37.0, -14.0, 4.6, 3.8, 'log'), (37.5, -5.0, 6.0, 4.6, 'stone'), (37.0, 4.0, 4.6, 3.8, 'log'), (36.5, 12.0, 4.4, 3.6, 'log'))):
    z = min(hg(x + u, y + v) for u in (-w / 2, w / 2) for v in (-d / 2, d / 2))
    K.box('log' if kind == 'log' else 'stone', x - w / 2, y - d / 2, x + w / 2, y + d / 2, z - 0.5, z + 2.6)
    K.prism_x('shingle', x - w / 2 - 0.35, x + w / 2 + 0.35, [(y - d / 2 - 0.4, z + 2.55), (y + d / 2 + 0.4, z + 2.55), (y, z + 4.3)])
    K.box('stone', x + w / 2 - 0.1, y - 0.6, x + w / 2 + 0.7, y + 0.6, z - 0.3, z + 5.0)
    K.window(x - w / 2, y, z, 0.95, 1.9, -1, 0, frame='trim', glass='door', sill=False, bars=False)
    K.window(x - w / 2, y + d / 2 - 1.0 if d > 4 else y - 1.2, z + 0.9, 0.7, 0.8, -1, 0, frame='trim', glass='glass', sill=False)
PX0, PY0_, PX1, PY1 = -38.5, -9.0, -31.0, -5.0                                          # the fishpond
zp = hg((PX0 + PX1) / 2, (PY0_ + PY1) / 2)
K.box('stone', PX0 - 0.5, PY0_ - 0.5, PX1 + 0.5, PY1 + 0.5, zp - 0.6, zp + 0.3)
K.box('water', PX0, PY0_, PX1, PY1, zp - 0.2, zp + 0.22)
for x in (-22.0, -8.0, 5.0, 19.0):                                                    # bean arbours in the garden
    for j in range(4):
        y = -36.0 + 1.6 * j
        K.box('timber', x - 0.06, y - 0.06, x + 0.06, y + 0.06, -0.2, 2.0)
        K.box('timber', x + 2.0 - 0.06, y - 0.06, x + 2.0 + 0.06, y + 0.06, -0.2, 2.0)
    K.box('timber', x - 0.08, -36.1, x + 2.08, -36.0 + 4.9, 1.95, 2.05)
SPOTS = []
CROWNS = {'moLeaf1': [], 'moLeaf2': [], 'moLeaf3': [], 'moBeech': [], 'moBean': []}
for x in (-22.0, -8.0, 5.0, 19.0):
    for j in range(5):
        for u in (0.0, 2.0):
            CROWNS['moBean'].append((PL.p(x + u, -36.0 + 1.2 * j, 1.2), 0.5 * S, 1.6))
    for j in range(3):
        CROWNS['moBean'].append((PL.p(x + 1.0, -36.0 + 1.6 * j + 0.8, 2.1), 0.75 * S, 0.5))

# ------------------------------------------------------------------ trees: groups with smooth crowns, the copper beech, the mulberries
TREES = []


def tree(x, y, cr, key, h):
    z = hg(x, y)
    K.solid('trunk', [(x + (0.2 + 0.05 * cr) * math.cos(math.pi * j / 4), y + (0.2 + 0.05 * cr) * math.sin(math.pi * j / 4)) for j in range(8)], z - 0.3, z + h + cr * 0.5)
    b = rng.uniform(0, 2 * math.pi)
    CROWNS[key].append((PL.p(x, y, z + h + cr * 0.8), cr * S, 0.8))
    CROWNS[key].append((PL.p(x + 0.45 * cr * math.cos(b), y + 0.45 * cr * math.sin(b), z + h + cr * 1.05), 0.75 * cr * S, 0.85))
    CROWNS[key].append((PL.p(x - 0.4 * cr * math.cos(b + 0.9), y - 0.4 * cr * math.sin(b + 0.9), z + h + cr * 0.95), 0.68 * cr * S, 0.85))


def grove(cx, cy, rad, n, cr0, cr1, ok, keys=('moLeaf1', 'moLeaf1', 'moLeaf2', 'moLeaf3'), h=(3.0, 4.5)):
    for _ in range(n * 8):
        if n <= 0:
            break
        a, dd = rng.uniform(0, 2 * math.pi), rad * math.sqrt(rng.random())
        x, y, cr = cx + dd * math.cos(a), cy + dd * math.sin(a), rng.uniform(cr0, cr1)
        if PL.r(x, y) > PL.reach - cr - 0.8 or not ok(x, y, cr) or any(math.hypot(x - a2, y - b2) < 0.62 * (cr + r2) for a2, b2, r2 in TREES):
            continue
        TREES.append((x, y, cr))
        tree(x, y, cr, rng.choice(keys), rng.uniform(*h))
        n -= 1


def free(x, y, cr):
    if sample(PD, x, y) < cr * 0.5 + 0.8 or sample(BEDS.astype(float), x, y) > 0.2:
        return False
    if -HX - 4.0 - cr < x < HX + 4.0 + cr and PY0 - 3.0 - cr < y < HY1 + 3.0:
        return False
    if any(sx * x > TXC - TW / 2 - cr - 1.0 and sx * x < TXC + TW / 2 + cr + 1.0 and TY0 - 8.0 - cr < y < TYC + TW + cr for sx in (-1, 1)):
        return False
    if any(HX - cr - 1.0 < sx * x < TXC + TW / 2 + cr + 1.0 and TYC - cr - 1.0 < y < TYC + TW + cr + 1.0 for sx in (-1, 1)):
        return False
    if (y < WALLY + 1.5 + cr * 0.4 and abs(x) < 24.5 + 0.5 * cr) or (34.0 < x < 41.0 and -18.0 < y < 15.5):
        return False
    return not (PX0 - 1.0 - cr < x < PX1 + 1.0 + cr and PY0_ - 1.0 - cr < y < PY1 + 1.0 + cr)


grove(-17.0, 27.0, 2.0, 1, 5.0, 5.4, free, keys=('moBeech',), h=(4.5, 5.0))
for cx, cy, rad, n in ((14.0, 30.0, 5.0, 3), (-30.0, 24.0, 6.0, 4), (25.0, 25.0, 5.0, 3), (3.0, 37.0, 4.0, 3), (-37.0, 6.0, 5.0, 3), (-36.0, -20.0, 4.0, 3),
                       (40.0, 22.0, 4.0, 2), (29.0, -30.0, 3.5, 3), (-29.0, -30.0, 3.5, 3), (-40.0, -15.0, 3.0, 2), (-8.0, 31.0, 3.0, 2)):
    grove(cx, cy, rad, n, 2.6, 3.8, free)
for x, y in ((31.5, -18.0), (31.0, -9.0), (31.6, 0.0), (31.0, 8.5), (40.5, -9.5), (40.0, 0.5), (39.5, 8.0), (35.0, 19.0), (38.5, -20.0)):
    if PL.r(x, y) < PL.reach - 3.0 and all(math.hypot(x - a2, y - b2) > 0.6 * (2.4 + r2) for a2, b2, r2 in TREES):
        cr = rng.uniform(2.0, 2.6)
        TREES.append((x, y, cr))
        tree(x, y, cr, rng.choice(('moLeaf2', 'moLeaf1')), rng.uniform(2.2, 3.0))
for key, blobs in CROWNS.items():
    if blobs:
        blob_cloud(key + 'Crowns', M[key], blobs, subdivisions=2)

# ------------------------------------------------------------------ visitors
for k in range(0, len(WALK), 9):
    x, y = WALK[k]
    if rng.random() < 0.7:
        SPOTS.append((x + rng.uniform(-0.5, 0.5), y + rng.uniform(-0.5, 0.5), hg(x, y)))
for x, y in ((-1.5, -6.8), (1.8, -7.6), (3.0, -16.0), (-4.0, -19.0), (-24.0, -22.5), (24.0, -22.4), (0.5, -27.4), (-14.0, -27.0), (19.0, -27.5),
             (33.4, -12.0), (33.0, 2.0), (34.0, 16.0), (-33.0, -12.0), (-6.0, -37.5), (12.0, -40.0), (-18.0, -34.0), (0.0, 18.0), (2.0, 20.0)):
    SPOTS.append((x, y, hg(x, y)))
for sx in (-1, 1):
    for y in (-10.0, 2.0):
        SPOTS.append((sx * TXC, y, TOPZ + TH + 0.2))
K.people(SPOTS, PL.people_scale(exaggerate=1.5), seed=1772)
K.build({'log': M['moLog'], 'stone': M['moStone'], 'shingle': M['moShingle'], 'trim': M['moTrim'], 'door': M['moDark'], 'glass': M['window'],
         'water': M['moWater'], 'timber': M['moDeck'], 'trunk': M['moTrunk']}, name='grounds')

# turned so the West front faces the camera
R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('monticello')
