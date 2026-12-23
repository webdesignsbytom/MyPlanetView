# Seville's Plaza de España in the high-quality look (hq.py, parts.py), laid out in metres with the open side
# of the half-circle towards the camera: the great curved building of Flemish-bond brick, its ground floor an
# arcade of round arches on white pilasters with keystones, the gallery behind it with its tiled dado and
# doors, the terrace over the arcade behind its blue, yellow and white ceramic balustrade, the main wall's
# tall windows with their stone surrounds and hoods and the smaller ones over them between white pilasters,
# the string course and cornice, the roof balustrade with its pinnacles and the tiled roof; in front of the
# arcade the provinces' alcoves, each a tiled bench under a painted tile picture between tiled bookcases with
# a crest over it; the two gate pavilions with their great arches between columns, balconies and scrolled
# gables; the central building with its portal between columns, the loggia, the corner turrets and the crest
# with the arms; and at the ends the two baroque towers in their stages: the brick shaft with white quoins,
# balconies and windows, the belfry with its balustrade and pinnacles, the octagons and the ceramic dome with
# its lantern and vane. The canal follows the curve in its stone kerbs behind ceramic balustrades, crossed by
# four tiled bridges with their lamps, rowing boats on it; the paved plaza with its bands, the great fountain
# in the middle, horse carriages and crowds; across the front the avenue, and the Parque de María Luisa:
# lawns, winding albero paths and groups of trees.
# Run: blender -b --factory-startup -P plaza-de-espana.py -- plaza-de-espana-1024.png 1024 plaza-de-espana.blend [samples]
import os, sys, math, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
import numpy as np

setup(base=False)
PL = Plan(0.0145)
S = PL.S
rng = random.Random(1929)                      # built for the Ibero-American Exposition of 1929

CX, CY = 0.0, -40.0                            # the half-circle's middle
R_IN, R_OUT = 78.0, 92.0                       # the arcade's face to the plaza, the building's back
GAL = 4.4                                      # the gallery behind the arcade, to the main wall
TA, TR = 86.0, 85.0                            # the towers' angle round and radius
MIDA = 11.0                                    # the central building's half-width, in degrees
GATE, GH = 47.0, 4.6                           # the gate pavilions' angle and half-width in degrees
RM, HW, AE = 56.5, 4.5, 78.0                   # the canal's middle radius, half-width and its ends' angle
BRIDGES = (-52.0, -20.0, 20.0, 52.0)
FOUNT = (0.0, -18.0)
BLUE, YEL, WHITE, GREEN = '#2a5aa8', '#e2b440', '#f3efe4', '#3f8a5a'


# ------------------------------------------------------------------ pictures
def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)])


def grid(w, h):
    return np.meshgrid((np.arange(w) + 0.5) / w, (np.arange(h) + 0.5) / h)


def fill(img, mask, colour):
    img[mask] = rgb(colour)


def picture(name, img, sx, sz=None, loc=(0.0, 0.0, 0.0), rough=0.5, extend=False, proj='BOX', coat=0.0, vary=0.08):
    """A material showing `img` (rows bottom up, sRGB) on the objects' own coordinates, one picture sx tile
    units across and sz high, shifted by loc (in pictures), a little uneven over it."""
    h, w, _ = img.shape
    im = bpy.data.images.new(name, w, h, alpha=False)
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = np.clip(img, 0.0, 1.0)
    im.pixels.foreach_set(px.ravel())
    im.pack()
    mat = material(name, '#ffffff', rough, coat=coat)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    obj = n.new('ShaderNodeTexCoord').outputs['Object']
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / sx, 1.0 / sx, 1.0 / (sx if sz is None else sz))
    mp.inputs['Location'].default_value = loc
    l.new(obj, mp.inputs['Vector'])
    tx = n.new('ShaderNodeTexImage')
    tx.image, tx.projection, tx.projection_blend = im, proj, 0.2
    tx.extension = 'EXTEND' if extend else 'REPEAT'
    l.new(mp.outputs['Vector'], tx.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.0 / (6.0 * S)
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
    U, V = grid(n, n)
    c = np.floor(V * courses)
    t = U * 24.0 + (c % 2) * 1.5
    k = np.floor(t / 3.0)
    f = t - k * 3.0
    header = f >= 2.0
    fu = np.where(header, f - 2.0, f / 2.0)
    fv = V * courses - c
    h = (np.sin((k * 2 + header) * 12.9898 + c * 78.233) * 43758.5453) % 1.0
    img = np.empty((n, n, 3))
    img[:] = rgb('#c66a40')
    img *= (0.88 + 0.2 * h)[..., None]
    img[header] = rgb('#a2512f') * (0.9 + 0.2 * h[header])[..., None]
    fill(img, (fu < 0.06) | (fu > 0.94) | (fv < 0.1) | (fv > 0.9), '#dfcfae')
    return img


def azulejo(pal, n=512, k=6):
    """Sevillian tiles, each a four-fold flower: petals round a ring, quarter rosettes in the corners meeting
    into flowers of their own, a band along each tile's edge; thin joints."""
    U, V = grid(n, n)
    x, y = (U * k) % 1.0 - 0.5, (V * k) % 1.0 - 0.5
    r, a = np.hypot(x, y), np.arctan2(y, x)
    rc = np.hypot(0.5 - np.abs(x), 0.5 - np.abs(y))
    img = np.empty((n, n, 3))
    img[:] = rgb(WHITE)
    fill(img, r < 0.31 * (0.55 + 0.45 * np.abs(np.cos(4 * a))), pal[0])
    fill(img, r < 0.12, pal[1])
    fill(img, np.abs(r - 0.12) < 0.02, pal[0])
    fill(img, rc < 0.2, pal[2])
    fill(img, np.abs(rc - 0.2) < 0.025, pal[0])
    fill(img, ((0.5 - np.abs(x)) < 0.035) & (rc > 0.22), pal[0])
    fill(img, ((0.5 - np.abs(y)) < 0.035) & (rc > 0.22), pal[0])
    fill(img, ((0.5 - np.abs(x)) < 0.006) | ((0.5 - np.abs(y)) < 0.006), '#d8d4ca')
    return img


def baluster(n=128):
    """A ceramic baluster up its height: yellow foot, blue belly, white collar, blue neck, yellow cap."""
    t = (np.arange(n) + 0.5) / n
    col = np.empty((n, 3))
    col[:] = rgb(BLUE)
    col[t < 0.14] = rgb(YEL)
    col[(t > 0.55) & (t < 0.68)] = rgb(WHITE)
    col[t > 0.88] = rgb(YEL)
    col[np.abs(t - 0.35) < 0.04] = rgb(WHITE)
    return np.repeat(col[:, None, :], 4, axis=1)


def chevron(n=256):
    """The domes' ceramic: zigzag courses of blue, white and yellow."""
    U, V = grid(n, n)
    w = (V * 8 + np.abs((U * 6) % 1.0 - 0.5) * 1.2) % 1.0
    img = np.empty((n, n, 3))
    img[:] = rgb(BLUE)
    fill(img, w < 0.3, WHITE)
    fill(img, (w > 0.55) & (w < 0.68), YEL)
    return img


def mural(n=2048, hgt=96, L=64.0, H=1.6, seed=7):
    """A long run of painted tile pictures, one stretch on each province's bench: skies, hills, fields, rivers
    and towns, and between them borders and coats of arms."""
    U, V = grid(n, hgt)
    X, Z = U * L, V * H
    r = random.Random(seed)
    img = np.empty((hgt, n, 3))
    img[:] = rgb('#bcd3e6')
    fill(img, Z < 1.0, '#d9e4ea')
    for k in range(3):
        f, ph, amp, base = r.uniform(0.4, 1.2), r.uniform(0, 6), r.uniform(0.1, 0.22), 0.85 - 0.22 * k
        fill(img, Z < base + amp * np.sin(X * f + ph) + 0.08 * np.sin(X * 3.1 + ph), ('#8fb06a', '#c9a557', '#6e9a5a')[k])
    fill(img, np.abs(Z - 0.32 - 0.1 * np.sin(X * 0.7)) < 0.06, '#4d84b8')
    x = 0.5
    while x < L - 1.0:
        w = r.uniform(0.3, 0.7)
        hz = r.uniform(0.5, 0.95)
        fill(img, (X > x) & (X < x + w) & (Z > hz - 0.25) & (Z < hz), WHITE)
        fill(img, (X > x - 0.04) & (X < x + w + 0.04) & (Z > hz) & (Z < hz + 0.08), '#c0663f')
        x += r.uniform(1.5, 4.0)
    fill(img, (X % 4.0 < 0.12) | (Z < 0.07) | (Z > H - 0.07), BLUE)
    fill(img, (X % 0.2 < 0.01) | (Z % 0.2 < 0.01), '#cfcac0')
    return img


def paving(n=2048):
    """The plaza's paving: slabs laid round the curve, each a little different, with pale and grey bands: in
    front of the alcoves, along the canal, round the fountain, out from it to the bridges and the central
    building, and along the open side."""
    U, V = grid(n, n)
    X, Y = (U - 0.5) * 3.0 / S, (V - 0.5) * 3.0 / S
    rr = np.hypot(X - CX, Y - CY)
    s = rr * np.arctan2(X - CX, Y - CY)
    hsh = lambda a, b: (np.sin(a * 12.9898 + b * 78.233) * 43758.5453) % 1.0
    ring_i = np.floor(rr / 1.3)
    ln = 1.4 + 0.8 * hsh(ring_i, 2.3)
    q = (s + hsh(ring_i, 5.1) * ln) / ln
    idx = np.floor(q)
    tone = hsh(ring_i * 1.7 + 0.3, idx)
    img = np.empty((n, n, 3))
    img[:] = rgb('#d9c4a0')
    fill(img, tone > 0.3, '#ccb490')
    fill(img, tone > 0.55, '#d5c09b')
    fill(img, tone > 0.8, '#c3a983')
    fill(img, (rr > RM + HW + 2.7) & (rr < R_IN - 5.6) & (tone > 0.45), '#bea37c')
    fill(img, ((q - idx) * ln < 0.08) | ((rr / 1.3 - ring_i) * 1.3 < 0.08), '#b4a081')
    CREAM, GREY = '#efe4cb', '#9c9384'
    fill(img, np.abs(rr - (R_IN - 5.0)) < 0.5, CREAM)
    fill(img, np.abs(rr - (RM + HW + 2.2)) < 0.35, GREY)
    fill(img, np.abs(rr - (RM - HW - 2.2)) < 0.35, GREY)
    fx, fy = FOUNT
    df = np.hypot(X - fx, Y - fy)
    fill(img, np.abs(df - 15.0) < 0.7, CREAM)
    fill(img, np.abs(df - 16.3) < 0.3, GREY)
    for tx, ty in [ring_pt(RM - HW - 1.5, b) for b in BRIDGES] + [(0.0, CY + R_IN - 6.0), (fx, CY)]:
        L = math.hypot(tx - fx, ty - fy)
        ux, uy = (tx - fx) / L, (ty - fy) / L
        along = (X - fx) * ux + (Y - fy) * uy
        across = np.abs((X - fx) * uy - (Y - fy) * ux)
        on = (along > 16.6) & (along < L)
        fill(img, on & (across < 1.4), GREY)
        fill(img, on & (across < 1.0), CREAM)
    th = np.degrees(np.arctan2(X - fx, Y - fy))
    rose = (df > 16.8) & (df < 29.0) & (np.floor((th + 180.0) / 11.25) % 2 == 0) & (rr < RM - HW - 2.7)
    fill(img, rose, '#c2a37e')
    fill(img, (np.abs(df - 29.3) < 0.35) & (rr < RM - HW - 2.7), GREY)
        fill(img, on & (np.abs(across - 1.2) < 0.25), GREY)
    fill(img, (Y > CY - 1.8) & (Y < CY - 0.6), CREAM)
    return img


def ring_pt(r, a):
    t = math.radians(a)
    return CX + r * math.sin(t), CY + r * math.cos(t)


# ------------------------------------------------------------------ materials
M['pdBrick'] = picture('pdBrick', flemish(), 4.0 * S, rough=0.8, vary=0.1)
M['pdStone'] = material('pdStone', '#efe6d2', 0.55, vary='#e3d8c0', vary_scale=20, bump=0.1, bump_scale=200)
M['pdTile'] = picture('pdTile', azulejo((BLUE, YEL, YEL)), 2.4 * S, rough=0.3, coat=0.2)
M['pdTile2'] = picture('pdTile2', azulejo((BLUE, YEL, GREEN)), 2.0 * S, rough=0.3, coat=0.2)
M['pdTileB'] = material('pdTileB', '#2c5fae', 0.3, vary='#3468b6', vary_scale=40, coat=0.25)
M['pdMural'] = picture('pdMural', mural(), 64.0 * S, 1.6 * S, loc=(0.0, 0.0, -(G + 0.85 * S) / (1.6 * S)), rough=0.3, coat=0.2, vary=0.04)
M['pdBaluT'] = picture('pdBaluT', baluster(), 1.0, 0.82 * S, loc=(0.0, 0.0, -(G + 8.46 * S) / (0.82 * S)), rough=0.3, coat=0.2, vary=0.03)
M['pdBaluC'] = picture('pdBaluC', baluster(), 1.0, 0.82 * S, loc=(0.0, 0.0, -(G + 0.46 * S) / (0.82 * S)), rough=0.3, coat=0.2, vary=0.03)
M['pdDome'] = picture('pdDome', chevron(), 2.6 * S, rough=0.3, coat=0.25)
M['pdRoof'] = banded(material('pdRoof', '#c0623d', 0.7, vary='#ad5534', vary_scale=14, bump=0.12, bump_scale=200), 'Z', 320.0, strength=0.25)
M['pdShade'] = material('pdShade', '#5d4a3b', 0.85)
M['pdDoor'] = material('pdDoor', '#5b3f28', 0.7, vary='#4f3622', vary_scale=60, bump=0.3, bump_scale=400)
M['pdIron'] = material('pdIron', '#2f3236', 0.5, metallic=0.5)
M['pdGold'] = material('pdGold', '#d0a845', 0.3, metallic=0.8)
M['pdLampGlass'] = material('pdLampGlass', '#f4ecd6', 0.4)
M['pdWater'] = material('pdWater', '#5b9aa2', 0.18, vary='#66a6ad', vary_scale=8, bump=0.05, bump_scale=40, coat=0.2)
M['pdSpray'] = material('pdSpray', '#e3f0f2', 0.3)
M['pdRoad'] = material('pdRoad', '#8b8984', 0.85, vary='#95938e', vary_scale=40, bump=0.3, bump_scale=600)
M['pdAlbero'] = material('pdAlbero', '#d5b26a', 0.95, vary='#c9a55e', vary_scale=60, bump=0.6, bump_scale=900)
M['pdCut'] = material('pdCut', '#8c7a61', 0.95, vary='#7d6c55', vary_scale=30, bump=0.6, bump_scale=300)
M['pdTrunk'] = material('pdTrunk', '#5d4a37', 0.9)
M['pdLeaf'] = material('pdLeaf', '#4f7f35', 0.85, vary='#5a8a3c', vary_scale=40, bump=0.6, bump_scale=300)
M['pdLeaf2'] = material('pdLeaf2', '#6b9443', 0.85, vary='#759e4a', vary_scale=40, bump=0.6, bump_scale=300)
M['pdLeaf3'] = material('pdLeaf3', '#3d6b3a', 0.85, vary='#467542', vary_scale=40, bump=0.6, bump_scale=300)
M['pdCoach'] = material('pdCoach', '#26332c', 0.4, coat=0.3)
M['pdHood'] = material('pdHood', '#e9dfc6', 0.8)
M['pdWheel'] = material('pdWheel', '#d9a930', 0.5)
M['pdHorse1'] = material('pdHorse1', '#7a5134', 0.7)
M['pdHorse2'] = material('pdHorse2', '#d9d2c4', 0.7)
M['pdHull1'] = material('pdHull1', '#f0ede4', 0.45, coat=0.2)
M['pdHull2'] = material('pdHull2', '#2f63a8', 0.45, coat=0.2)
M['pdHull3'] = material('pdHull3', '#3f8a5a', 0.45, coat=0.2)
M['pdBoatIn'] = material('pdBoatIn', '#a5845a', 0.7)
M['pdPave'] = picture('pdPave', paving(), 3.0, 3.0, loc=(0.5, 0.5, 0.0), proj='FLAT', extend=True, rough=0.8, vary=0.06)


def lawn(name, base, light, dry):
    """Grass, drier and paler in patches."""
    mat = material(name, base, 0.95, vary=light, vary_scale=14, bump=0.8, bump_scale=900)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (9.0 * S),) * 3
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Detail'].default_value = 3.0
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    rg = n.new('ShaderNodeMapRange')
    rg.clamp = True
    l.new(nz.outputs['Fac'], rg.inputs['Value'])
    rg.inputs['From Min'].default_value, rg.inputs['From Max'].default_value = 0.52, 0.68
    rg.inputs['To Max'].default_value = 0.45
    base_ = n['Principled BSDF'].inputs['Base Color']
    mx = n.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    l.new(rg.outputs['Result'], mx.inputs['Factor'])
    l.new(base_.links[0].from_socket, mx.inputs[6])
    mx.inputs[7].default_value = lin(dry)
    l.new(mx.outputs[2], base_)
    return mat


M['pdLawn'] = lawn('pdLawn', '#6a9842', '#74a249', '#8f9f50')


# ------------------------------------------------------------------ the ground: the plaza, the canal sunk in it, the avenue and the park
PATHS = [[(-104.0, -56.0), (-72.0, -68.0), (-42.0, -60.0), (-12.0, -66.0), (18.0, -60.0), (48.0, -70.0), (104.0, -54.0)],
         [(-22.0, -51.0), (-30.0, -76.0), (-52.0, -94.0)], [(26.0, -51.0), (36.0, -80.0), (56.0, -92.0)], [(2.0, -51.0), (6.0, -80.0), (-6.0, -102.0)],
         [(-96.0, -46.0), (-94.0, -20.0)], [(96.0, -46.0), (94.0, -20.0)]]


def seg_d(x, y, pts):
    best = 1e9
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0
        t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - x0 - t * dx, y - y0 - t * dy))
    return best


def polar(x, y):
    return math.hypot(x - CX, y - CY), math.degrees(math.atan2(x - CX, y - CY))


def in_canal(x, y):
    r, a = polar(x, y)
    if abs(a) <= AE:
        return abs(r - RM) < HW
    return any(math.hypot(x - ex, y - ey) < HW for ex, ey in (ring_pt(RM, AE), ring_pt(RM, -AE)))


def pick(z, nz, x, y):
    if z < -0.5 * S:
        return 1
    x, y = x / S, y / S
    r, a = polar(x, y)
    if y > CY - 2.0 and r < R_OUT + 2.0:
        return 0
    if CY - 10.0 < y <= CY - 2.0:
        return 2
    if any(seg_d(x, y, p) < 1.8 for p in PATHS):
        return 4
    return 3


land = ground_tile(lambda x, y: -1.0 * S if in_canal(x / S, y / S) else 0.0,
                   [M['pdPave'], M['pdWater'], M['pdRoad'], M['pdLawn'], M['pdAlbero'], M['pdCut']], pick, rings=320, segs=900, side=5)
BEFORE = set(bpy.data.objects)
K = Kit(PL)


# ------------------------------------------------------------------ helpers
def inward(a):
    t = math.radians(a)
    return -math.sin(t), -math.cos(t)


def degs(a0, a1, step):
    n = max(1, int(round(abs(a1 - a0) / step)))
    return [a0 + (a1 - a0) * k / n for k in range(n + 1)]


def sector(role, r0, r1, a0, a1, z0, z1, step=1.0):
    K.solid(role, [ring_pt(r1, a) for a in degs(a0, a1, step)] + [ring_pt(r0, a) for a in reversed(degs(a0, a1, step))], z0, z1)


def curved_roof(role, r0, r1, a0, a1, z0, rise, step=1.0):
    """A pitched roof along the curve, its ridge midway between r0 and r1, its ends hipped."""
    rm = (r0 + r1) / 2
    bm = K.bm(role)
    da = 0.35 * (r1 - r0) / rm * 180 / math.pi
    n = max(1, int(round(abs(a1 - a0) / step)))
    arcs = [[bm.verts.new(PL.p(*ring_pt(r, a0 + d + (a1 - a0 - 2 * d) * k / n), z)) for k in range(n + 1)]
            for r, z, d in ((r0, z0, 0.0), (rm, z0 + rise, da), (r1, z0, 0.0))]
    for k in range(len(arcs[0]) - 1):
        bm.faces.new((arcs[0][k], arcs[0][k + 1], arcs[1][k + 1], arcs[1][k]))
        bm.faces.new((arcs[1][k], arcs[1][k + 1], arcs[2][k + 1], arcs[2][k]))
        bm.faces.new((arcs[2][k], arcs[2][k + 1], arcs[0][k + 1], arcs[0][k]))
    for k in (0, -1):
        bm.faces.new((arcs[0][k], arcs[1][k], arcs[2][k]))


def arch_pts(uc, w, zs, rise, n=10):
    """An arch's outline from its left springing over its crown to its right springing, (u, z): round when
    rise is half its width, pointed when more."""
    h = w / 2
    c = max(0.0, (rise * rise - h * h) / (2 * h))
    rho = h + c
    left = [(uc - h * (1 - i / n), zs + math.sqrt(max(0.0, rho * rho - (h * (1 - i / n) + c) ** 2))) for i in range(n + 1)]
    return left + [(2 * uc - u, z) for u, z in reversed(left[:-1])]


def ring_pts(uc, z0, w, zs, rise, t):
    """The band t wide round an arch, down both its jambs to z0."""
    outer = [(uc - w / 2 - t, z0)] + arch_pts(uc, w + 2 * t, zs, rise + t) + [(uc + w / 2 + t, z0)]
    inner = [(uc + w / 2, z0)] + list(reversed(arch_pts(uc, w, zs, rise))) + [(uc - w / 2, z0)]
    return outer + inner


class Wall:
    """A wall's face on the plan: u along it, d out from it, z up."""

    def __init__(self, x, y, nx, ny):
        self.x, self.y, self.nx, self.ny = x, y, nx, ny

    def at(self, u, d):
        return self.x - self.ny * u + self.nx * d, self.y + self.nx * u + self.ny * d

    def relief(self, role, d0, d1, prof):
        K.relief(role, self.x, self.y, self.nx, self.ny, d0, d1, prof)

    def rect(self, role, u0, u1, z0, z1, d0, d1):
        self.relief(role, d0, d1, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])

    def panel(self, role, u, z, w, h, d, shape='rect', depth=0.2):
        x, y = self.at(u, d)
        K.opening(role, x, y, z, w, h, self.nx, self.ny, shape, depth)

    def window(self, u, z, w, h, shape='round', hood=None, bars=False, d=0.0):
        x, y = self.at(u, d)
        K.window(x, y, z, w, h, self.nx, self.ny, shape=shape, frame='stone', glass='glass', hood=hood, bars=bars)

    def solid(self, role, u0, u1, d0, d1, z0, z1):
        K.solid(role, [self.at(u0, d0), self.at(u1, d0), self.at(u1, d1), self.at(u0, d1)], z0, z1)

    def hip(self, role, u0, u1, d0, d1, z, rise):
        """A hipped roof over the block u0..u1, d0..d1, its ridge along u."""
        bm = K.bm(role)
        dm, inset = (d0 + d1) / 2, abs(d1 - d0) / 2
        base = [bm.verts.new(PL.p(*self.at(u, d), z)) for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1))]
        top = [bm.verts.new(PL.p(*self.at(u, d), z + rise)) for u, d in ((u0 + inset, dm - 0.02), (u1 - inset, dm - 0.02), (u1 - inset, dm + 0.02), (u0 + inset, dm + 0.02))]
        add_prism(bm, base, top)


def octagon(x, y, r, rot=0.0):
    return [(x + r * math.cos(rot + math.pi / 8 + k * math.pi / 4), y + r * math.sin(rot + math.pi / 8 + k * math.pi / 4)) for k in range(8)]


def balustrade(pts, z, h, step, bal, rail='stone', closed=False):
    """A rail on balusters along a line of points: the balusters ceramic (or `bal`), the rails stone."""
    segs = list(zip(pts, pts[1:])) + ([(pts[-1], pts[0])] if closed else [])
    for i, ((ax, ay), (bx, by)) in enumerate(segs):
        L, ang = math.hypot(bx - ax, by - ay), math.atan2(by - ay, bx - ax)
        e = 0.012 * (i % 2)
        K.turned_box(rail, (ax + bx) / 2, (ay + by) / 2, L + 0.25, 0.42, z + h - 0.22 + e, z + h + e, ang)
        K.turned_box(rail, (ax + bx) / 2, (ay + by) / 2, L + 0.2, 0.38, z - 0.05 + e, z + 0.16 + e, ang)
        n = max(1, round(L / step))
        for k in range(n):
            t = (k + 0.5) / n
            K.solid(bal, octagon(ax + (bx - ax) * t, ay + (by - ay) * t, 0.12), z + 0.16, z + h - 0.22)


def gable(hw, z, top):
    """A scrolled baroque gable's outline: concave sides rising from the corners to a round top."""
    pts = [(-hw, z), (hw, z)]
    for k in range(1, 9):
        t = k / 8
        pts.append((hw - hw * 0.55 * t, z + (top - z) * 0.62 * (1 - math.cos(t * math.pi / 2))))
    for k in range(1, 12):
        t = math.pi * k / 12
        pts.append((hw * 0.45 * math.cos(t), z + (top - z) * 0.62 + (top - z) * 0.38 * math.sin(t)))
    for k in range(8, 0, -1):
        t = k / 8
        pts.append((-(hw - hw * 0.55 * t), z + (top - z) * 0.62 * (1 - math.cos(t * math.pi / 2))))
    return pts


def obelisk(x, y, z, h, w):
    """A small stone obelisk on its block, a ceramic ball on top."""
    K.box('stone', x - w * 0.7, y - w * 0.7, x + w * 0.7, y + w * 0.7, z - 0.05, z + w * 0.8)
    bm = K.bm('stone')
    base = [bm.verts.new(PL.p(x + dx, y + dy, z + w * 0.8)) for dx, dy in ((-w / 2, -w / 2), (w / 2, -w / 2), (w / 2, w / 2), (-w / 2, w / 2))]
    top = [bm.verts.new(PL.p(x + dx * 0.4, y + dy * 0.4, z + h)) for dx, dy in ((-w / 2, -w / 2), (w / 2, -w / 2), (w / 2, w / 2), (-w / 2, w / 2))]
    add_prism(bm, base, top)
    K.blob('tileB', x, y, z + h + w * 0.35, w * 0.45)


# ------------------------------------------------------------------ the wings: the main range, the gallery and its arcade, the terrace, the walls over it, the roof
SEGMENTS = [(MIDA, GATE - GH), (GATE + GH, TA - 4.3)]
BAYS = []
for sgn in (-1, 1):
    for a0, a1 in SEGMENTS:
        n = max(1, round((a1 - a0) / 3.4))
        step = (a1 - a0) / n
        for k in range(n):
            BAYS.append((sgn * (a0 + step * (k + 0.5)), step, k == 0, k == n - 1, k))
        A0, A1 = sorted((sgn * a0, sgn * a1))
        sector('brick', R_IN + GAL - 0.2, R_OUT, A0, A1, -0.3, 17.0)
        sector('stone', R_IN - 0.35, R_IN + GAL, A0, A1, 7.5, 8.3)
        sector('tile', R_IN + GAL - 0.25, R_IN + GAL + 0.1, A0, A1, -0.2, 1.6)
        sector('stone', R_IN + GAL - 0.5, R_IN + GAL + 0.1, A0, A1, 13.15, 13.5)
        sector('stone', R_IN + GAL - 0.9, R_IN + GAL + 0.1, A0, A1, 16.5, 17.3)
        sector('stone', R_OUT - 0.1, R_OUT + 0.5, A0, A1, 16.5, 17.3)
        sector('stone', R_IN - 0.45, R_IN + 0.15, A0, A1, 7.25, 7.55)
        curved_roof('roof', R_IN + GAL - 0.4, R_OUT + 0.4, A0, A1, 17.1, 4.6)
        balustrade([ring_pt(R_IN - 0.15, a) for a in degs(A0, A1, 1.2)], 8.3, 1.0, 0.62, 'baluT')
        balustrade([ring_pt(R_IN + GAL - 0.6, a) for a in degs(A0, A1, 1.2)], 17.3, 0.9, 0.7, 'stone')

for a, step, first, last, k in BAYS:
    nx, ny = inward(a)
    arc = Wall(*ring_pt(R_IN, a), nx, ny)
    bw = 2 * R_IN * math.sin(math.radians(step / 2)) + 0.15
    aw = bw * 0.64
    arc.relief('brick', -0.9, 0.0, [(-bw / 2, -0.3), (-aw / 2, -0.3)] + arch_pts(0.0, aw, 4.3, aw / 2) + [(aw / 2, -0.3), (bw / 2, -0.3), (bw / 2, 7.4), (-bw / 2, 7.4)])
    arc.relief('stone', -0.05, 0.12, ring_pts(0.0, 4.0, aw, 4.3, aw / 2, 0.42))
    arc.rect('stone', -0.35, 0.35, 4.3 + aw / 2 - 0.15, 4.3 + aw / 2 + 0.85, -0.05, 0.24)
    for s in (-1, 1):
        u = s * (aw / 2 + 0.36)
        arc.rect('stone', u - 0.22, u + 0.22, -0.3, 4.0, -0.05, 0.22)
        arc.rect('stone', u - 0.32, u + 0.32, 3.7, 4.05, -0.05, 0.32)
        arc.rect('stone', u - 0.3, u + 0.3, -0.3, 0.5, -0.05, 0.3)
    back = Wall(*ring_pt(R_IN + GAL - 0.3, a), nx, ny)
    back.panel('door', 0.0, 0.0, 1.5, 3.1, 0.0, 'round', 0.2)
    # the province's alcove in front of the arcade
    al = Wall(*ring_pt(R_IN - 2.4, a), nx, ny)
    al.rect('tile', -1.6, 1.6, -0.2, 2.7, -0.45, 0.0)
    al.rect('mural', -1.35, 1.35, 0.85, 2.45, -0.05, 0.08)
    al.rect('tile2', -1.5, 1.5, -0.2, 0.5, 0.0, 0.7)
    al.rect('stone', -1.55, 1.55, 0.5, 0.6, -0.05, 0.75)
    for s in (-1, 1):
        al.rect('tile2', s * 1.6, s * 2.05, -0.2, 3.0, -0.45, 0.6)
        al.rect('stone', s * 1.55, s * 2.1, 3.0, 3.2, -0.5, 0.65)
    al.rect('stone', -0.9, 0.9, 2.7, 3.35, -0.45, -0.1)
    al.panel('tileB', 0.0, 2.72, 0.75, 0.58, -0.08, 'round', 0.1)
    # the main wall over the terrace
    up = Wall(*ring_pt(R_IN + GAL - 0.2, a), nx, ny)
    bw2 = 2 * (R_IN + GAL) * math.sin(math.radians(step / 2))
    for u in [-bw2 / 2] + ([bw2 / 2] if last else []):
        up.rect('stone', u - 0.3, u + 0.3, 8.3, 16.5, -0.15, 0.3)
    up.window(0.0, 8.7, 1.6, 3.4, 'round', hood='pediment' if k % 2 else 'cornice')
    up.window(0.0, 13.95, 1.3, 2.0, 'rect', bars=True)
    if k % 2 == 0:
        obelisk(*ring_pt(R_IN + GAL - 0.6, a - step / 2), 18.2, 2.6, 0.55)
    out = Wall(*ring_pt(R_OUT, a), -nx, -ny)
    for z, h in ((3.0, 2.8), (9.0, 3.0), (13.8, 2.0)):
        out.window(0.0, z, 1.3, h, 'round' if z < 13 else 'rect')

# ------------------------------------------------------------------ the gate pavilions: great arches through the wings
for sgn in (-1, 1):
    a = sgn * GATE
    nx, ny = inward(a)
    wl = Wall(*ring_pt(R_IN - 1.5, a), nx, ny)
    dep = R_OUT - R_IN + 3.0
    wl.solid('brick', -6.9, 6.9, 0.0, -dep, -0.3, 22.0)
    wl.relief('stone', -0.2, 0.55, [(-5.4, -0.3), (-3.3, -0.3)] + arch_pts(0.0, 6.6, 7.2, 3.3) + [(3.3, -0.3), (5.4, -0.3), (5.4, 11.4), (-5.4, 11.4)])
    wl.relief('shade', -0.2, 0.1, [(-3.6, -0.3)] + arch_pts(0.0, 7.2, 7.2, 3.6) + [(3.6, -0.3)])
    wl.relief('stone', 0.45, 0.68, ring_pts(0.0, 6.9, 6.6, 7.2, 3.3, 0.5))
    for s in (-1, 1):
        x, y = wl.at(s * 4.6, 1.3)
        cylinder(f'gateCol{a:.0f}{s}', M['pdStone'], 0.42 * S, 10.6 * S, (x * S, y * S, PL.p(0, 0, 0.6).z), segs=16)
        wl.rect('stone', s * 4.6 - 0.55, s * 4.6 + 0.55, -0.3, 0.6, -0.1, 1.85)
        wl.rect('stone', s * 4.6 - 0.6, s * 4.6 + 0.6, 11.1, 11.5, -0.1, 1.9)
        wl.rect('stone', s * 6.9 - 0.45, s * 6.9 + 0.45, -0.3, 21.6, -0.2, 0.3)
    wl.rect('stone', -6.3, 6.3, 11.4, 12.5, -0.2, 2.05)
    x, y = wl.at(0.0, 0.0)
    K.balcony(x, y, 12.9, 7.6, nx, ny, 1.1, 'stone', 'iron')
    for u in (-2.3, 0.0, 2.3):
        wl.window(u, 13.2, 1.4, 3.4, 'round', hood='cornice' if u else 'pediment')
    wl.rect('stone', -7.1, 7.1, 17.7, 18.2, -0.3, 0.35)
    wl.rect('tile', -2.2, 2.2, 18.7, 21.0, -0.05, 0.12)
    wl.rect('stone', -7.2, 7.2, 21.4, 22.4, -0.3, 0.6)
    wl.relief('stone', -0.35, 0.22, gable(7.0, 22.3, 28.6))
    wl.relief('brick', -0.35, 0.32, [(u * 0.9, 22.35 + (z - 22.3) * 0.88) for u, z in gable(7.0, 22.3, 28.6)])
    wl.panel('tileB', 0.0, 23.3, 2.6, 2.6, 0.36, 'round', 0.1)
    wl.panel('pdGoldRole', 0.0, 23.1, 3.0, 3.0, 0.33, 'round', 0.08)
    for u, z in ((-6.6, 22.4), (6.6, 22.4), (0.0, 28.55)):
        obelisk(*wl.at(u, 0.0), z, 3.2, 0.7)
    wl.hip('roof', -6.9, 6.9, -2.0, -dep, 21.95, 4.5)

# ------------------------------------------------------------------ the central building
cw = Wall(0.0, CY + R_IN - 3.0, 0.0, -1.0)
yf, yb = CY + R_IN - 3.0, CY + R_OUT + 1.0
K.box('brick', -16.0, yf, 16.0, yb, -0.3, 26.0)
OUT = [(-16.0, yf), (16.0, yf), (16.0, yb), (-16.0, yb)]
K.plinth('stone', OUT, 1.0, 0.3)
K.string_course('stone', OUT, 19.7, 0.3, 0.45)
K.cornice('stone', OUT, 26.0, 0.9, 1.2)
cw.relief('stone', -0.2, 0.8, [(-6.4, -0.3), (-3.2, -0.3)] + arch_pts(0.0, 6.4, 6.6, 3.2) + [(3.2, -0.3), (6.4, -0.3), (6.4, 12.0), (-6.4, 12.0)])
cw.relief('shade', -0.2, 0.1, [(-3.5, -0.3)] + arch_pts(0.0, 7.0, 6.6, 3.5) + [(3.5, -0.3)])
cw.panel('door', 0.0, 0.0, 4.6, 6.4, 0.15, 'rect', 0.2)
cw.relief('stone', 0.7, 0.95, ring_pts(0.0, 6.3, 6.4, 6.6, 3.2, 0.5))
for u in (-7.6, -5.4, 5.4, 7.6):
    x, y = cw.at(u, 1.4)
    cylinder(f'centralCol{u:.0f}', M['pdStone'], 0.5 * S, 11.2 * S, (x * S, y * S, PL.p(0, 0, 0.6).z), segs=16)
    cw.rect('stone', u - 0.65, u + 0.65, -0.3, 0.6, -0.1, 2.05)
cw.rect('stone', -16.3, 16.3, 11.7, 13.2, -0.2, 2.2)
for u in (-11.8, 11.8):
    cw.window(u, 1.2, 2.4, 5.2, 'round', hood='pediment')
cw.relief('stone', -0.2, 0.5, [(-9.6, 13.2)] + sum(([(-9.6 + 3.84 * k + 0.45, 13.2)] + arch_pts(-9.6 + 3.84 * (k + 0.5), 2.94, 16.6, 1.47) + [(-9.6 + 3.84 * (k + 1) - 0.45, 13.2)]
                                                    for k in range(5)), []) + [(9.6, 13.2), (9.6, 19.5), (-9.6, 19.5)])
cw.rect('shade', -9.4, 9.4, 13.2, 19.0, -0.2, 0.08)
balustrade([cw.at(-9.6, 0.9), cw.at(9.6, 0.9)], 13.2, 1.0, 0.6, 'baluT')
for u in (-12.8, 12.8):
    cw.window(u, 14.0, 1.8, 3.6, 'round', hood='pediment')
    x, y = cw.at(u, 0.0)
    K.balcony(x, y, 13.8, 3.0, 0.0, -1.0, 0.9, 'stone', 'iron')
for k in range(7):
    cw.window(-12.0 + 4.0 * k, 20.6, 1.4, 2.6, 'rect', hood='cornice', bars=True)
for s in (-1, 1):
    balustrade([cw.at(s * 16.6, 0.6), cw.at(s * 7.7, 0.6)], 26.0, 1.0, 0.6, 'stone')
for s in (-1, 1):
    K.box('brick', s * 13.0, yf - 0.2, s * 16.4, yf + 3.4, 25.5, 30.0)
    K.box('stone', s * 12.8 - 0.1, yf - 0.4, s * 16.6, yf + 3.6, 29.6, 30.3)
    lathe(f'centralTurret{s}', M['pdDome'], [(1.5 * S, 0.0), (1.45 * S, 0.8 * S), (1.0 * S, 1.9 * S), (0.4 * S, 2.6 * S), (0.05 * S, 2.9 * S)],
          PL.p(s * 14.7, yf + 1.6, 30.25), segs=24, smooth=True)
    obelisk(s * 14.7, yf + 1.6, 33.1, 2.0, 0.4)
cw.relief('stone', -0.3, 0.7, gable(7.5, 26.0, 34.5))
cw.panel('pdGoldRole', 0.0, 27.0, 4.2, 4.9, 0.72, 'round', 0.1)
cw.panel('tileB', 0.0, 27.3, 3.5, 4.3, 0.8, 'round', 0.1)
cw.panel('pdGoldRole', 0.0, 28.6, 1.4, 1.4, 0.88, 'round', 0.08)
for u, z in ((-7.2, 26.0), (7.2, 26.0), (0.0, 34.4)):
    obelisk(*cw.at(u, 0.2), z, 3.4, 0.75)
K.hip('roof', -16.0, yf + 3.0, 16.0, yb, 26.1, 6.0, over=0.5)


# ------------------------------------------------------------------ the two towers at the ends
def tower(a):
    """A baroque tower in its stages: the brick shaft with white quoins, string courses, windows, balconies and
    cornice; the belfry with its arched openings, balustrade and pinnacles; the brick octagon and the white
    one over it; the ceramic dome, its lantern, ball, cross and vane."""
    nx, ny = inward(a)
    tx, ty = -ny, nx
    cx, cy = ring_pt(TR, a)
    rot = math.atan2(ty, tx)

    def at(u, v):
        return cx + tx * u + nx * v, cy + ty * u + ny * v

    def sq(h):
        return [at(-h, -h), at(h, -h), at(h, h), at(-h, h)]

    K.solid('brick', sq(6.0), -0.3, 40.6)
    for su in (-1, 1):
        for sv in (-1, 1):
            q = at(su * 6.0, sv * 6.0)
            K.solid('stone', [(q[0] + dx, q[1] + dy) for dx, dy in ((-0.65, -0.65), (0.65, -0.65), (0.65, 0.65), (-0.65, 0.65))], -0.3, 40.4)
    for z in (8.0, 17.0, 28.2):
        K.string_course('stone', sq(6.0), z, 0.35, 0.45)
    K.cornice('stone', sq(6.0), 41.2, 0.9, 1.2)
    for fnx, fny, cu, cv in ((nx, ny, 0.0, 6.0), (-nx, -ny, 0.0, -6.0), (tx, ty, 6.0, 0.0), (-tx, -ty, -6.0, 0.0)):
        f = Wall(*at(cu, cv), fnx, fny)
        f.window(0.0, 9.4, 1.6, 3.0, 'round', hood='cornice')
        f.window(0.0, 13.9, 1.3, 2.0, 'rect', bars=True)
        f.window(0.0, 18.6, 1.9, 4.6, 'round', hood='pediment')
        K.balcony(*f.at(0.0, 0.0), 18.4, 3.0, fnx, fny, 0.9, 'stone', 'iron')
        for u in (-1.5, 1.5):
            f.window(u, 29.6, 1.3, 4.2, 'round', hood='cornice')
        f.panel('glass', 0.0, 35.6, 1.8, 1.8, 0.0, 'round', 0.3)
        f.panel('stone', 0.0, 35.3, 2.5, 2.4, 0.0, 'round', 0.2)
        f.rect('tile', -2.2, 2.2, 38.2, 39.6, -0.05, 0.12)
        g = Wall(*at(cu * 4.9 / 6.0, cv * 4.9 / 6.0), fnx, fny)
        g.panel('stone', 0.0, 42.6, 3.9, 6.8, 0.0, 'round', 0.2)
        g.panel('shade', 0.0, 42.9, 3.2, 6.1, 0.0, 'round', 0.3)
    K.solid('brick', sq(4.9), 40.5, 51.0)
    for su in (-1, 1):
        for sv in (-1, 1):
            q = at(su * 4.9, sv * 4.9)
            K.solid('stone', [(q[0] + dx, q[1] + dy) for dx, dy in ((-0.45, -0.45), (0.45, -0.45), (0.45, 0.45), (-0.45, 0.45))], 41.0, 50.8)
    K.cornice('stone', sq(4.9), 51.8, 0.7, 0.8)
    balustrade(sq(5.3), 51.8, 1.0, 0.6, 'baluT', closed=True)
    for q in sq(5.4):
        obelisk(*q, 52.8, 3.4, 0.7)
    K.solid('brick', octagon(cx, cy, 3.9, rot), 50.9, 59.0)
    for k in range(8):
        th = rot + k * math.pi / 4
        c8 = math.cos(math.pi / 8) * 3.9
        q = (cx + 3.9 * math.cos(rot + math.pi / 8 + k * math.pi / 4), cy + 3.9 * math.sin(rot + math.pi / 8 + k * math.pi / 4))
        K.solid('stone', [(q[0] + dx, q[1] + dy) for dx, dy in ((-0.3, -0.3), (0.3, -0.3), (0.3, 0.3), (-0.3, 0.3))], 51.6, 58.9)
        f = Wall(cx + c8 * math.cos(th), cy + c8 * math.sin(th), math.cos(th), math.sin(th))
        f.window(0.0, 53.4, 1.1, 2.8, 'round')
    K.cornice('stone', octagon(cx, cy, 3.9, rot), 59.8, 0.6, 0.8)
    K.solid('stone', octagon(cx, cy, 2.9, rot), 58.9, 63.7)
    for k in range(0, 8, 2):
        th = rot + k * math.pi / 4
        c8 = math.cos(math.pi / 8) * 2.9
        Wall(cx + c8 * math.cos(th), cy + c8 * math.sin(th), math.cos(th), math.sin(th)).panel('glass', 0.0, 61.0, 0.9, 0.9, 0.0, 'round', 0.25)
    K.cornice('stone', octagon(cx, cy, 2.9, rot), 64.0, 0.4, 0.5)
    lathe(f'towerDome{a:.0f}', M['pdDome'], [(3.2 * S, 0.0), (3.25 * S, 1.0 * S), (2.9 * S, 2.4 * S), (2.1 * S, 3.7 * S), (1.0 * S, 4.7 * S), (0.3 * S, 5.1 * S)],
          PL.p(cx, cy, 63.9), segs=32, smooth=True)
    lathe(f'towerLantern{a:.0f}', M['pdStone'], [(0.75 * S, 0.0), (0.75 * S, 1.6 * S), (1.0 * S, 1.7 * S), (1.0 * S, 1.95 * S), (0.2 * S, 2.3 * S)],
          PL.p(cx, cy, 68.9), segs=12)
    K.blob('gold', cx, cy, 71.6, 0.5)
    K.box('iron', cx - 0.07, cy - 0.07, cx + 0.07, cy + 0.07, 71.9, 74.6)
    K.turned_box('iron', cx, cy, 1.9, 0.12, 73.3, 73.45, rot)
    K.turned_box('iron', *at(0.5, 0.0), 1.0, 0.05, 73.9, 74.4, rot)


for sgn in (-1, 1):
    tower(sgn * TA)

# ------------------------------------------------------------------ the canal: its kerbs, ceramic balustrades and lamps
def canal_outline(off=0.0):
    hw = HW + off
    pts = [ring_pt(RM - hw, a) for a in degs(-AE, AE, 1.0)]
    for end, sgn in ((AE, 1.0), (-AE, -1.0)):
        t = math.radians(end)
        ex, ey = ring_pt(RM, end)
        rx, ry, tx, ty = math.sin(t), math.cos(t), math.cos(t) * sgn, -math.sin(t) * sgn
        cap = [(ex - rx * hw * math.cos(math.pi * k / 12) + tx * hw * math.sin(math.pi * k / 12),
                ey - ry * hw * math.cos(math.pi * k / 12) + ty * hw * math.sin(math.pi * k / 12)) for k in range(1, 12)]
        if sgn > 0:
            pts += cap + [ring_pt(RM + hw, a) for a in degs(AE, -AE, 1.0)]
        else:
            pts += list(reversed(cap))
    return pts


CANAL = canal_outline()
K.band('stone', CANAL, -1.3, 0.3, 0.8)
K.band('stone', CANAL, -1.3, 0.3, -0.6)


def near_bridge(x, y, m=3.9):
    for b in BRIDGES:
        t = math.radians(b)
        rx, ry = math.sin(t), math.cos(t)
        dx, dy = x - CX, y - CY
        if abs(dx * ry - dy * rx) < m and abs(dx * rx + dy * ry - RM) < HW + 4.0:
            return True
    return False


rail = canal_outline(0.45)
run = []
for p in rail + [rail[0]]:
    if near_bridge(*p):
        if len(run) > 1:
            balustrade(run, 0.3, 1.0, 0.62, 'baluC')
        run = []
    else:
        run.append(p)
if len(run) > 1:
    balustrade(run, 0.3, 1.0, 0.62, 'baluC')
for a in (-70.0, -36.0, 0.0, 36.0, 70.0):
    for r in (RM - HW - 0.45, RM + HW + 0.45):
        x, y = ring_pt(r, a)
        K.box('stone', x - 0.35, y - 0.35, x + 0.35, y + 0.35, 0.3, 1.6)
        K.lamp(x, y, 4.4, 'iron')


# ------------------------------------------------------------------ the four tiled bridges
def bridge(b):
    t = math.radians(b)
    rx, ry = math.sin(t), math.cos(t)
    cx, cy = ring_pt(RM, b)
    L, aw = HW + 3.2, HW - 0.4
    prof = [(v, 0.3 + 1.4 * (1 - (v / L) ** 2)) for v in [-L + 2 * L * k / 16 for k in range(17)]]
    arch = [(aw * math.cos(math.pi * k / 14), -1.0 + 1.6 * math.sin(math.pi * k / 14)) for k in range(15)]
    K.side_prism('brick', cx, cy, rx, ry, 6.0, [(-L, -1.4), (-aw, -1.4)] + list(reversed(arch)) + [(aw, -1.4), (L, -1.4)] + list(reversed(prof)))
    outer = [(aw * 1.12 * math.cos(math.pi * k / 14), -1.0 + 2.05 * math.sin(math.pi * k / 14)) for k in range(15)]
    K.side_prism('stone', cx, cy, rx, ry, 6.2, list(reversed(outer)) + arch)
    for s in (-1, 1):
        px, py = cx - ry * s * 2.8, cy + rx * s * 2.8
        K.side_prism('tile', px, py, rx, ry, 0.5, [(v, z - 0.1) for v, z in prof] + [(v, z + 1.0) for v, z in reversed(prof)])
        K.side_prism('stone', px, py, rx, ry, 0.66, [(v, z + 1.0) for v, z in prof] + [(v, z + 1.22) for v, z in reversed(prof)])
        for v in (-L + 0.4, L - 0.4):
            qx, qy = px + rx * v, py + ry * v
            K.box('tile2', qx - 0.45, qy - 0.45, qx + 0.45, qy + 0.45, 0.2, 1.9)
            K.box('stone', qx - 0.55, qy - 0.55, qx + 0.55, qy + 0.55, 1.9, 2.15)
            K.lamp(qx, qy, 4.6, 'iron')


for b in BRIDGES:
    bridge(b)

# ------------------------------------------------------------------ the great fountain
fx, fy = FOUNT
fc = PL.p(fx, fy, 0.0)
annulus('fountainRim', M['pdTile'], 11.0 * S, 10.5 * S, fc.z - 0.2 * S, fc.z + 0.8 * S, segs=96, center=(fc.x, fc.y))
annulus('fountainCoping', M['pdStone'], 11.3 * S, 10.35 * S, fc.z + 0.8 * S, fc.z + 1.02 * S, segs=96, center=(fc.x, fc.y))
cylinder('fountainPool', M['pdWater'], 10.52 * S, 0.75 * S, (fc.x, fc.y, fc.z - 0.2 * S), segs=96)
lathe('fountainTiers', M['pdStone'], [(r * S, z * S) for r, z in ((3.6, 0.4), (3.6, 1.3), (2.6, 1.5), (1.3, 2.0), (1.1, 3.0), (4.4, 3.3), (4.4, 3.8), (1.0, 4.0),
                                                                    (0.8, 5.4), (2.2, 5.7), (2.2, 6.05), (0.6, 6.2), (0.45, 7.6), (0.7, 8.0), (0.0, 8.4))],
      (fc.x, fc.y, fc.z), segs=48, smooth=True)
cylinder('fountainBowl1', M['pdWater'], 4.2 * S, 0.4 * S, (fc.x, fc.y, fc.z + 3.45 * S), segs=48)
cylinder('fountainBowl2', M['pdWater'], 2.05 * S, 0.3 * S, (fc.x, fc.y, fc.z + 5.8 * S), segs=32)
for k in range(12):
    t = 2 * math.pi * k / 12
    tube(f'jetA{k}', M['pdSpray'], [PL.p(fx + 4.4 * math.cos(t), fy + 4.4 * math.sin(t), 3.8), PL.p(fx + 6.0 * math.cos(t), fy + 6.0 * math.sin(t), 4.4),
                                     PL.p(fx + 7.6 * math.cos(t), fy + 7.6 * math.sin(t), 0.6)], 0.13 * S)
    t2 = t + math.pi / 12
    tube(f'jetB{k}', M['pdSpray'], [PL.p(fx + 10.2 * math.cos(t2), fy + 10.2 * math.sin(t2), 0.8), PL.p(fx + 8.8 * math.cos(t2), fy + 8.8 * math.sin(t2), 2.2),
                                     PL.p(fx + 7.2 * math.cos(t2), fy + 7.2 * math.sin(t2), 0.6)], 0.1 * S)
tube('jetTop', M['pdSpray'], [PL.p(fx, fy, 8.3), PL.p(fx, fy, 10.0)], 0.16 * S)


# ------------------------------------------------------------------ boats on the canal, horse carriages, lamps along the avenue
def boat(x, y, hd, hull):
    fx_, fy_ = math.cos(hd), math.sin(hd)
    pts = []
    for k in range(16):
        t = 2 * math.pi * k / 16
        u, v = 2.1 * math.cos(t), 0.75 * math.sin(t) * (0.55 if math.cos(t) > 0.6 else 1.0)
        pts.append((x + fx_ * u - fy_ * v, y + fy_ * u + fx_ * v))
    K.band(hull, pts, -1.05, -0.5, 0.12)
    K.solid('boatIn', pts, -1.05, -0.8)
    for s in (-1, 1):
        a0 = PL.p(x - fy_ * s * 0.5, y + fx_ * s * 0.5, -0.3)
        a1 = PL.p(x - fy_ * s * 2.4 + fx_ * 0.6, y + fx_ * s * 2.4 + fy_ * 0.6, -0.98)
        tube(f'oar{x:.0f}{y:.0f}{s}', M['pdBoatIn'], [a0, a1], 0.05 * S)
    return (x, y, -0.8)


SPOTS = []
for k, (a, off, hull) in enumerate(((-64.0, -1.6, 'hull1'), (-38.0, 1.4, 'hull2'), (-6.0, -1.2, 'hull3'), (8.0, 1.8, 'hull1'), (36.0, -1.0, 'hull2'),
                                     (66.0, 1.2, 'hull3'), (-28.0, 0.5, 'hull3'))):
    x, y = ring_pt(RM + off, a)
    SPOTS.append(boat(x, y, -math.radians(a) + rng.uniform(-0.4, 0.4), hull))


def carriage(x, y, hd, horse):
    """A horse carriage heading hd: the horse in its shafts, the dark coach on its yellow wheels with the folded
    hood behind, its driver up on the box."""
    fx_, fy_ = math.cos(hd), math.sin(hd)

    def at(f, s):
        return x + fx_ * f - fy_ * s, y + fy_ * f + fx_ * s

    for f, z, r in ((2.0, 1.45, 0.55), (2.6, 1.5, 0.58), (3.2, 1.5, 0.55), (3.6, 1.85, 0.34), (3.85, 2.2, 0.3), (4.15, 2.3, 0.3), (4.45, 2.1, 0.2), (1.55, 1.2, 0.2)):
        K.blob(horse, *at(f, 0.0), z, r, 0.95)
    for f in (2.0, 3.2):
        for s in (-0.28, 0.28):
            K.solid(horse, octagon(*at(f, s), 0.1), 0.0, 1.3)
    for s in (-0.55, 0.55):
        K.turned_box('coach', *at(1.8, s), 2.2, 0.08, 1.05, 1.15, hd)
    K.turned_box('coach', *at(0.0, 0.0), 2.3, 1.5, 0.75, 1.7, hd)
    K.turned_box('coach', *at(0.75, 0.0), 0.7, 1.4, 1.7, 2.0, hd)
    K.turned_box('hood', *at(-0.7, 0.0), 0.7, 1.55, 1.7, 2.35, hd)
    for f, r in ((-0.6, 0.72), (0.85, 0.52)):
        for s in (-0.85, 0.85):
            wx, wy = at(f, s)
            m = Matrix.Translation((wx * S, wy * S, PL.p(0, 0, r).z)) @ Matrix.Rotation(hd, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
            cylinder(f'wheel{x:.0f}{y:.0f}{f}{s}', M['pdWheel'], r * S, 0.12 * S, (0, 0, -0.06 * S), segs=20, matrix=m)
    SPOTS.append((*at(0.75, 0.0), 1.2))


for x, y, hd, horse in ((-24.0, -6.0, 0.4, 'horse1'), (26.0, -20.0, 2.5, 'horse2'), (-40.0, -46.0, 0.0, 'horse2'), (30.0, -45.0, math.pi, 'horse1'),
                        (12.0, 6.0, -0.3, 'horse1')):
    carriage(x, y, hd, horse)
for lx in (-80.0, -56.0, -32.0, -12.0, 12.0, 32.0, 56.0, 80.0):
    K.lamp(lx, CY - 1.5, 4.6, 'iron')

# ------------------------------------------------------------------ the park: groups of trees on the lawns
CROWNS = {'pdLeaf': [], 'pdLeaf2': [], 'pdLeaf3': []}
GROUPS = ((-84.0, -56.0, 9.0), (-62.0, -70.0, 11.0), (-36.0, -80.0, 11.0), (-12.0, -90.0, 9.0), (14.0, -90.0, 9.0), (38.0, -80.0, 11.0),
          (62.0, -70.0, 11.0), (84.0, -56.0, 9.0), (-24.0, -60.0, 7.0), (24.0, -60.0, 7.0), (-50.0, -94.0, 6.0), (50.0, -94.0, 6.0),
          (0.0, -62.0, 5.0), (-95.0, -6.0, 5.0), (95.0, -6.0, 5.0), (-70.0, 52.0, 8.0), (70.0, 52.0, 8.0))
trees = []
for gx, gy, gr in GROUPS:
    for _ in range(int(gr * gr * 1.6)):
        a, dd = rng.uniform(0, 2 * math.pi), gr * math.sqrt(rng.random())
        tx, ty, cr = gx + dd * math.cos(a), gy + dd * math.sin(a), rng.uniform(3.0, 4.8)
        r0, _a = polar(tx, ty)
        if (PL.r(tx, ty) > PL.reach - cr - 2.0 or (ty > CY - 10.0 - cr and r0 < R_OUT + cr + 2.0) or CY - 12.0 - cr < ty < CY + 1.0
                or any(seg_d(tx, ty, p) < cr + 1.0 for p in PATHS) or any(math.hypot(tx - a2, ty - b2) < 0.6 * (cr + r2) for a2, b2, r2 in trees)):
            continue
        trees.append((tx, ty, cr))
        h = rng.uniform(3.0, 4.2)
        K.solid('trunk', octagon(tx, ty, 0.35), -0.2, h + cr * 0.5)
        key = rng.choice(('pdLeaf', 'pdLeaf', 'pdLeaf2', 'pdLeaf3'))
        CROWNS[key].append((PL.p(tx, ty, h + cr * 0.9), cr * S, 0.85))
        CROWNS[key].append((PL.p(tx + 0.4 * cr * math.cos(a), ty + 0.4 * cr * math.sin(a), h + cr * 1.25), 0.72 * cr * S, 0.85))
for key, blobs in CROWNS.items():
    blob_cloud(key + 'Crowns', M[key], blobs, subdivisions=2)

# ------------------------------------------------------------------ people: along the alcoves, by the canal, on the bridges and the terrace, round the fountain, in the park


def add_crowd(cx, cy, sd, n, z=0.0, ok=None):
    tries = 0
    while n > 0 and tries < n * 60:
        tries += 1
        x, y = rng.gauss(cx, sd), rng.gauss(cy, sd)
        r, a = polar(x, y)
        if ok is not None and not ok(x, y, r, a):
            continue
        if PL.r(x, y) < PL.reach - 4.0 and all((x - p[0]) ** 2 + (y - p[1]) ** 2 > 1.3 ** 2 for p in SPOTS):
            SPOTS.append((x, y, z))
            n -= 1


plaza_ok = lambda x, y, r, a: y > CY + 0.5 and (r < RM - HW - 1.8 or RM + HW + 1.8 < r < R_IN - 3.6) and math.hypot(x - fx, y - fy) > 12.0
for a in range(-76, 80, 8):
    add_crowd(*ring_pt(R_IN - 6.0, a + rng.uniform(-3, 3)), 2.2, rng.randint(2, 5), ok=plaza_ok)
for a in range(-72, 76, 9):
    add_crowd(*ring_pt(RM + HW + 3.0, a), 1.6, rng.randint(1, 3), ok=plaza_ok)
    add_crowd(*ring_pt(RM - HW - 3.0, a), 1.6, rng.randint(1, 2), ok=plaza_ok)
for k in range(14):
    t = 2 * math.pi * k / 14 + rng.uniform(-0.1, 0.1)
    add_crowd(fx + 13.0 * math.cos(t), fy + 13.0 * math.sin(t), 1.0, 1, ok=plaza_ok)
add_crowd(0.0, -32.0, 6.0, 14, ok=plaza_ok)
add_crowd(-30.0, 10.0, 5.0, 8, ok=plaza_ok)
add_crowd(30.0, 8.0, 5.0, 8, ok=plaza_ok)
for b in BRIDGES:
    for v in (-1.6, 0.8):
        x, y = ring_pt(RM + v, b)
        SPOTS.append((x, y, 1.6))
for a in range(-80, 82, 7):
    if abs(a) > MIDA + 1 and abs(abs(a) - GATE) > GH + 1 and rng.random() < 0.6:
        x, y = ring_pt(R_IN + 1.6, a + rng.uniform(-2, 2))
        SPOTS.append((x, y, 8.3))
add_crowd(0.0, -46.0, 10.0, 10, ok=lambda x, y, r, a: CY - 9.0 < y < CY - 2.5)
for p in PATHS:
    for (x0, y0), (x1, y1) in zip(p, p[1:]):
        if rng.random() < 0.7:
            t = rng.uniform(0.2, 0.8)
            add_crowd(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 0.6, rng.randint(1, 2), ok=lambda x, y, r, a: y < CY - 11.0 or abs(x) > 93.0)
K.people(SPOTS, PL.people_scale(exaggerate=1.5), seed=1929)

K.build({'brick': M['pdBrick'], 'stone': M['pdStone'], 'tile': M['pdTile'], 'tile2': M['pdTile2'], 'tileB': M['pdTileB'], 'mural': M['pdMural'],
         'baluT': M['pdBaluT'], 'baluC': M['pdBaluC'], 'roof': M['pdRoof'], 'shade': M['pdShade'], 'door': M['pdDoor'], 'glass': M['window'],
         'iron': M['pdIron'], 'gold': M['pdGold'], 'pdGoldRole': M['pdGold'], 'lampGlass': M['pdLampGlass'], 'trunk': M['pdTrunk'],
         'coach': M['pdCoach'], 'hood': M['pdHood'], 'horse1': M['pdHorse1'], 'horse2': M['pdHorse2'], 'hull1': M['pdHull1'], 'hull2': M['pdHull2'],
         'hull3': M['pdHull3'], 'boatIn': M['pdBoatIn']})

# laid out with the open side of the half-circle to the south: turned so it faces the camera
R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('plaza-de-espana')
