# The Horseshoe Estate (Hufeisensiedlung) at Britz, for the Berlin Modernist Housing Estates (Germany), in the
# high-quality look (hq.py, parts.py, scenery.py), laid out in metres. Bruno Taut and Martin Wagner's horseshoe of 1925-30:
# 25 straight three-storey houses bent round the sunken garden and its glacial pond, in white render; on the garden side
# each house's two stacks of loggias with blue walls, on the street side its blue stair bay and coloured door, the attic's
# little windows, the flat roofs with their coping, chimneys and hatches, the clinker plinth; the front gardens' hedges and
# the walk round the outside; the broad steps down from the forecourt into the garden between their cheek walls; the pond's
# matte water and reeds; the Fritz-Reuter-Allee across the front, fading out at both ends; Taut's coloured two-storey
# terraces under clay-tiled gables in short rows in the front and side corners, with front gardens behind hedges; the trees
# in stands, the hedged green with its walk and round bed on the front lawn, the lawns' grass; people.
# Run: blender -b --factory-startup -P berlin-modernist-estates-hufeisensiedlung.py -- out.png 1024 out.blend 256
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import wood, grass_drifts, Land
import numpy as np

setup(base=False)
PL = Plan(0.0195)
S = PL.S
REACH = PL.reach
rng = random.Random(644)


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

# ------------------------------------------------------------------ the plan: Taut's horseshoe of 25 straight three-storey houses round the sunken garden and its pond, set toward the
# back of the tile and opening toward the camera onto the Fritz-Reuter-Allee; the steps down from the forecourt into the garden; Taut's coloured
# two-storey terraces in short rows in the front and side corners. (a, b) is the camera's frame: a across the view, b toward the camera.
E, C = (0.990, -0.139), (-0.139, -0.990)


def xy(a, b):
    return (a * E[0] + b * C[0], a * E[1] + b * C[1])


HCX, HCY = xy(3.0, -19.0)                       # the horseshoe's middle, off the tile's own
NSEG = 25
A0 = math.radians(-104.0)                       # the opening's middle, facing the camera
GAP = math.radians(33.0)                        # half the opening
STEP = (2 * math.pi - 2 * GAP) / NSEG
A = [A0 + GAP + STEP * k for k in range(NSEG + 1)]
RI, RQ, RO = 36.0, 37.4, 47.0                   # the garden face, the loggias' back walls, the street face
RC = (RI + RO) / 2
ZF = (0.7, 3.6, 6.5)                            # the three floors
ZL, ZE = 9.4, 11.0                              # the attic's band, the eaves
RP, RB, ZG = 33.0, 27.0, -2.0                   # the garden path's inner edge (the top of the bank), the bank's foot, the garden's floor
PCX, PCY, PA, PRA, PRB = HCX + 1.0, HCY + 4.0, math.radians(10.0), 15.5, 9.5     # the pond: its middle, turn and half-axes
ZW = -2.5                                       # the water
NSTEP, TREAD = 10, 0.6
RISE = 1.95 / NSTEP
FOOT = RP - NSTEP * TREAD                       # the steps' foot in the garden
SW = 10.0                                       # half the steps' width
TX, TY = -math.sin(A0), math.cos(A0)            # along the opening (u)
VX, VY = math.cos(A0), math.sin(A0)             # out through it (v)
SB0 = 33.0                                      # the Allee's middle line, across the view
ROWS = [(-32.0, 46.5, -8.0, 6, 'ochre', 'blue', 5.0, 3.6), (28.5, 47.5, 9.0, 6, 'oxred', 'render', 5.0, 3.6),
        (-58.0, 5.0, 32.0, 3, 'oxred', 'render', 5.4, 4.6), (59.5, 8.0, -34.0, 3, 'ochre', 'blue', 5.4, 4.6)]
# the terraces: a, b, turn, houses, front colour, end houses' colour, a house's width, the front gardens' depth
HD, ZT, ZR = 8.6, 6.2, 9.5                                                           # a terrace house's depth, eaves and ridge
GN, GR = 1201, 78.0
gx = np.linspace(-GR, GR, GN)
X, Y = np.meshgrid(gx, gx)
RR = np.hypot(X, Y)
RH = np.hypot(X - HCX, Y - HCY)
AH = np.arctan2(Y - HCY, X - HCX)
SA, SB = X * E[0] + Y * E[1], X * C[0] + Y * C[1]
n1, n2, n3, n4 = fbm(X, Y, 9.0, 41), fbm(X, Y, 2.0, 42), fbm(X, Y, 20.0, 43), fbm(X, Y, 5.0, 44)
U = (X - HCX) * TX + (Y - HCY) * TY
V = (X - HCX) * VX + (Y - HCY) * VY
OPEN = np.abs(np.angle(np.exp(1j * (AH - A0)))) < GAP


def pond_r(t):
    e = PRA * PRB / np.sqrt((PRB * np.cos(t)) ** 2 + (PRA * np.sin(t)) ** 2)
    return e * (1.0 + 0.07 * np.sin(3 * t + 1.0) + 0.05 * np.sin(5 * t + 2.3))


def pond_local(x, y):
    dx, dy = x - PCX, y - PCY
    return dx * math.cos(PA) + dy * math.sin(PA), -dx * math.sin(PA) + dy * math.cos(PA)


def pond_pt(t, d):
    """The point d metres out from the pond's shore at angle t (the pond's own frame)."""
    r = float(pond_r(t)) + d
    lx, ly = r * math.cos(t), r * math.sin(t)
    return PCX + lx * math.cos(PA) - ly * math.sin(PA), PCY + lx * math.sin(PA) + ly * math.cos(PA)


PXr, PYr = pond_local(X, Y)
DP = np.hypot(PXr, PYr) - pond_r(np.arctan2(PYr, PXr))  # out from the shore, metres


def bank_at(r):
    return ZG * float(smooth((RP - r) / (RP - RB)))


def line(v):
    return -1.95 * min(max((RP - v) / (RP - FOOT), 0.0), 1.0)


bank = np.where(DP > 0, ZG - 0.5 * (1.0 - smooth(DP / 4.0)), ZW - 0.8 * smooth(-DP / 3.0))
und = 0.3 * (n4 - 0.5) * smooth((RB - RH) / 5.0) * smooth((DP - 4.0) / 4.0)
HG = ZG * smooth((RP - RH) / (RP - RB)) + und + np.minimum(0.0, bank - ZG)     # the garden sunk in its bowl, the pond's hollow
CUT = (np.abs(U) < SW + 0.3) & (V > FOOT) & (V < RP) & (V > 0)                       # the ground cut away under the steps
HG[CUT] = np.minimum(HG[CUT], -1.95 * np.clip((RP - V[CUT]) / (RP - FOOT), 0.0, 1.0) - 0.3)


def sample(grid, x, y):
    fx = min(max((x + GR) / (2 * GR) * (GN - 1), 0.0), GN - 1.001)
    fy = min(max((y + GR) / (2 * GR) * (GN - 1), 0.0), GN - 1.001)
    i, j = int(fx), int(fy)
    tx, ty = fx - i, fy - j
    return (grid[j, i] * (1 - tx) + grid[j, i + 1] * tx) * (1 - ty) + (grid[j + 1, i] * (1 - tx) + grid[j + 1, i + 1] * tx) * ty


def hg(x, y):
    return sample(HG, x, y)


def ang_pt(r, a):
    return (HCX + r * math.cos(a), HCY + r * math.sin(a))


def lerp(p, q, f):
    return (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)


def row_frame(row):
    """A terrace's middle and its axes in plan: along the row (t), and out of its front (n)."""
    a, b, th = row[0], row[1], math.radians(row[2])
    t = xy(math.cos(th), -math.sin(th))
    n = xy(math.sin(th), math.cos(th))
    return xy(a, b), t, n


def row_doors(row):
    k = row[3]
    return [(i - (k - 1) / 2) * row[6] + (1.5 if i % 2 == 0 else -1.5) for i in range(k)]


I = [ang_pt(RI, a) for a in A]
Q = [ang_pt(RQ, a) for a in A]
O = [ang_pt(RO, a) for a in A]
DOORS = [lerp(O[k], O[k + 1], 0.5) for k in range(NSEG)]
SF = (HCX + FOOT * VX, HCY + FOOT * VY)                                                  # the steps' foot, and the walk on from there to the pond
SLX, SLY = pond_local(*SF)
tf = math.atan2(SLY, SLX)
LOOPF = pond_pt(tf, 5.6)

PAVED = ((RH > RP) & (RH < RI + 1.0)) | (OPEN & (RH >= RP) & (RH < 50.3)) | ((RH > 48.5) & (RH < 50.3))   # the garden path, the forecourt, the walk round the outside
for dx, dy in DOORS:                                                                     # the paths through the front gardens to the doors
    PAVED |= poly_dist(X, Y, [(dx, dy), (HCX + (dx - HCX) * 50.4 / 47.0, HCY + (dy - HCY) * 50.4 / 47.0)]) < 0.8
ROWMASK = np.zeros(X.shape, bool)
for row in ROWS:                                                                         # the terraces' footprints, the walks before their front gardens, the paths to their doors
    th = math.radians(row[2])
    s = (SA - row[0]) * math.cos(th) - (SB - row[1]) * math.sin(th)
    d = (SA - row[0]) * math.sin(th) + (SB - row[1]) * math.cos(th)
    half, fg = row[3] * row[6] / 2, row[7]
    ROWMASK |= (np.abs(s) < half + 0.6) & (np.abs(d) < HD / 2 + 0.6)
    PAVED |= (np.abs(s) < half + 0.8) & (d > HD / 2 + fg) & (d < HD / 2 + fg + 1.8)
    for sd in row_doors(row):
        PAVED |= (np.abs(s - sd) < 0.55) & (d > HD / 2) & (d < HD / 2 + fg + 0.1)
GRAVEL = ((DP > 4.6) & (DP < 6.6)) | ((poly_dist(X, Y, [SF, LOOPF]) < 1.2) & (DP > 5.0))
GREEN_V0, GREEN_V1, GREEN_U, BED_V = 59.5, 80.0, 10.0, 74.0                         # the hedged green on the front lawn, its walk and round bed
BEDR = np.hypot(U, V - BED_V)
GRAVEL |= ((np.abs(U) < 1.2) & (V > 57.0) & (V < BED_V)) | ((BEDR < 3.2) & (BEDR > 1.6))
GRAVEL &= ~PAVED
BED = BEDR <= 1.6
STAIRS = (np.abs(U) < SW + 1.3) & (V > FOOT - 0.6) & (V < RP + 0.4) & (V > 0)
HEDGE_FOOT = (RH > 47.9) & (RH < 48.5) & ~OPEN
END = np.abs(SA - 1.0) - 55.0 - 5.0 * (n1 - 0.5)                                      # the Allee fades out into the grass at both ends
srow = np.floor((SB - SB0) / 1.1)
keep = np.modf(np.abs(np.sin(srow * 12.9898 + np.floor(SA / 1.6 + 0.4 * (srow % 3)) * 78.233)) * 43758.5453)[0]
ROAD = (np.abs(SB - SB0) < 3.5) & (END < 0.0)
WALK = (np.abs(SB - SB0) >= 3.5) & (np.abs(SB - SB0) < 5.5) & ((END < -2.0) | ((END < 3.0) & (keep > (END + 2.0) / 5.0)))
KERB = (np.abs(np.abs(SB - SB0) - 3.6) < 0.12) & (END < 0.0)
STREET = ROAD | WALK
HOUSES = (RH > RI - 0.4) & (RH < RO + 0.2) & ~OPEN
LAWN = ~PAVED & ~GRAVEL & ~BED & ~STAIRS & ~HEDGE_FOOT & ~STREET & ~HOUSES & ~ROWMASK & (DP > 1.2)
GF = LAWN.astype(float)
TF = (LAWN & ((RH < RB - 0.5) | (RH > 51.0)) & (DP > 2.5) & ~((np.abs(U) < 15.0) & (V > 38.0))).astype(float)


def ground_picture():
    img = np.empty((GN, GN, 3))
    img[:] = rgb('#83ab4f') * (0.92 + 0.13 * n1)[..., None]                           # the lawns, two-toned
    img += (rgb('#a3bf63') - img) * (0.5 * smooth((n4 - 0.56) / 0.1))[..., None]
    img += (rgb('#668e41') - img) * (0.4 * smooth((0.42 - n4) / 0.1))[..., None]
    rimg = img.copy()
    ring = np.floor(RH / 1.2)                                                         # the paths' and the forecourt's slabs, laid in rings
    pave = rgb('#cfc9bc') * (0.93 + 0.09 * n2)[..., None]
    pave += (rgb('#bbb4a6') - pave) * (0.5 * smooth((n3 - 0.55) / 0.15))[..., None]
    pave[((RH / 1.2) % 1.0 < 0.06) | (((AH * RH / 1.5 + 0.5 * (ring % 2)) % 1.0) < 0.05)] *= 0.87
    img[PAVED] = pave[PAVED]
    img[GRAVEL] = (rgb('#d8ceb5') * (0.93 + 0.1 * n2)[..., None])[GRAVEL]
    img[BED] = (rgb('#5e4c3b') * (0.9 + 0.15 * n2)[..., None])[BED]
    shore = (DP > -0.3) & (DP < 0.9) & ~GRAVEL
    img[shore] = (rgb('#8d8a5b') * (0.9 + 0.15 * n2)[..., None])[shore]
    wet = DP <= -0.3
    img[wet] = rgb('#4e5b49')
    img[STAIRS] = rgb('#cdc6b6')
    img[HEDGE_FOOT] = rgb('#3e5a2f')
    slab = rgb('#bdb8ae') * (0.93 + 0.09 * n2)[..., None]                             # the Allee: its pavements' slabs, the road, the kerbs
    slab[((SA / 1.6 + 0.4 * (srow % 3)) % 1.0 < 0.06) | (((SB - SB0) / 1.1) % 1.0 < 0.07)] *= 0.88
    img[WALK] = slab[WALK]
    img[ROAD] = (rgb('#5e6165') * (0.9 + 0.12 * n2 + 0.06 * n3)[..., None])[ROAD]
    img[KERB] = rgb('#d4d0c7')
    rim = RR > REACH - 2.6
    img[rim] = rimg[rim]                                                              # only grass at the rim
    return img


IMG = ground_picture()
M['bzGround'] = picture('bzGround', IMG, 2 * GR)
land = ground_tile(lambda x, y: hg(x / S, y / S) * S, [M['bzGround']], lambda z, nz, x, y: 0, rings=360, segs=1100)
BEFORE = set(bpy.data.objects)


def zs(period):
    return math.pi / 10.0 / (period * S)


M['bzRender'] = cavity(material('bzRender', '#eeebe3', 0.8, vary='#e2ddd2', vary_scale=1.0 / (2.0 * S), bump=0.12, bump_scale=1.0 / (0.15 * S)), 0.02, 0.5)   # Taut's white render
M['bzBlue'] = material('bzBlue', '#3a6cc4', 0.75, vary='#3463b6', vary_scale=1.0 / (2.0 * S))                  # the strong blue of the loggias, the stair bays, the rows' ends
M['bzOchre'] = cavity(material('bzOchre', '#cf9f4a', 0.8, vary='#c39443', vary_scale=1.0 / (2.0 * S), bump=0.12, bump_scale=1.0 / (0.15 * S)), 0.02, 0.5)
M['bzOxred'] = cavity(material('bzOxred', '#93412f', 0.8, vary='#86392a', vary_scale=1.0 / (2.0 * S), bump=0.12, bump_scale=1.0 / (0.15 * S)), 0.02, 0.5)
M['bzClinker'] = material('bzClinker', '#a8875c', 0.85, vary='#97784f', vary_scale=1.0 / (0.8 * S), bump=0.25, bump_scale=1.0 / (0.1 * S))
for tag, col, var in (('A', '#968c7f', '#8b8276'), ('B', '#a09586', '#958b7d'), ('C', '#8c8378', '#81796e')):   # the flat roofs, a tone to each house
    M['bzRoof' + tag] = material('bzRoof' + tag, col, 0.9, vary=var, vary_scale=1.0 / (2.5 * S), bump=0.2, bump_scale=1.0 / (0.3 * S))
M['bzTile'] = cavity(banded(material('bzTile', '#a9563c', 0.75, vary='#9a4c34', vary_scale=1.0 / (1.5 * S), bump=0.2, bump_scale=1.0 / (0.12 * S)), 'Z', zs(0.32), 0.35),
                     0.02, 0.6)                                                       # the terraces' clay tiles in courses
M['bzCoping'] = material('bzCoping', '#d6d2ca', 0.75, vary='#cbc6bd', vary_scale=1.0 / (2.0 * S))
M['bzBrick'] = material('bzBrick', '#8c4d38', 0.85, vary='#7a412f', vary_scale=1.0 / (0.5 * S), bump=0.2, bump_scale=1.0 / (0.1 * S))
M['bzGlass'] = material('bzGlass', '#3b4452', 0.3, vary='#4d5566', vary_scale=1.0 / (4.0 * S))
M['bzFrame'] = material('bzFrame', '#f6f4ee', 0.6)
M['bzDoorY'] = material('bzDoorY', '#d9a22c', 0.6)
M['bzDoorG'] = material('bzDoorG', '#3f7a4c', 0.6)
M['bzDoorR'] = material('bzDoorR', '#b4482f', 0.6)
M['bzDoorW'] = material('bzDoorW', '#e7e1d2', 0.6)
M['bzHedge'] = material('bzHedge', '#4b7334', 0.9, vary='#5a8540', vary_scale=1.0 / (1.2 * S), bump=0.6, bump_scale=1.0 / (0.25 * S))
M['bzPlant'] = material('bzPlant', '#5b8a3c', 0.9, vary='#6d9a45', vary_scale=1.0 / (0.6 * S), bump=0.5, bump_scale=1.0 / (0.15 * S))
M['bzWater'] = material('bzWater', '#5c8086', 0.65, vary='#54777d', vary_scale=1.0 / (6.0 * S), bump=0.03, bump_scale=1.0 / (1.5 * S))   # matte, so no sky glare
M['bzStep'] = material('bzStep', '#cdc6b6', 0.85, vary='#bdb6a5', vary_scale=1.0 / (1.0 * S), bump=0.2, bump_scale=1.0 / (0.1 * S))
M['bzReed'] = material('bzReed', '#7c8a46', 0.9, vary='#8e9a52', vary_scale=1.0 / (0.8 * S), bump=0.4, bump_scale=1.0 / (0.15 * S))
K = Kit(PL)


def skin(role, k, f0, f1, z0, z1, d0=0.0, d1=1.0):
    """A piece of the garden face's skin, between the face (d 0) and the loggias' back walls (d 1)."""
    a0, a1 = lerp(I[k], I[k + 1], f0), lerp(I[k], I[k + 1], f1)
    b0, b1 = lerp(Q[k], Q[k + 1], f0), lerp(Q[k], Q[k + 1], f1)
    K.solid(role, [lerp(a0, b0, d0), lerp(a1, b1, d0), lerp(a1, b1, d1), lerp(a0, b0, d1)], z0, z1)


def rect(role, cx, cy, ux, uy, hw, hd, z0, z1):
    vx, vy = -uy, ux
    K.solid(role, [(cx - ux * hw - vx * hd, cy - uy * hw - vy * hd), (cx + ux * hw - vx * hd, cy + uy * hw - vy * hd),
                   (cx + ux * hw + vx * hd, cy + uy * hw + vy * hd), (cx - ux * hw + vx * hd, cy - uy * hw + vy * hd)], z0, z1)


# ------------------------------------------------------------------ the horseshoe, house by house
LOG = ((0.05, 0.37), (0.63, 0.95))              # the two loggia stacks of each house on the garden side
WALLS = ((0.0, 0.05), (0.37, 0.63), (0.95, 1.0))
DOOR_ROLES = ('doorY', 'doorG', 'doorR', 'doorW')
DEPTH = RQ - RI
for k in range(NSEG):
    m = (A[k] + A[k + 1]) / 2
    sx, sy = math.cos(m), math.sin(m)           # the street face's normal; the garden face's is its opposite
    gx_, gy_ = -sx, -sy
    tl = math.hypot(I[k + 1][0] - I[k][0], I[k + 1][1] - I[k][1])
    ux, uy = (I[k + 1][0] - I[k][0]) / tl, (I[k + 1][1] - I[k][1]) / tl
    K.solid('render', [Q[k], Q[k + 1], O[k + 1], O[k]], -0.3, ZE)                     # the house's body
    skin('render', k, 0.0, 1.0, -0.3, ZF[0])
    skin('render', k, 0.0, 1.0, ZL, ZE)
    for f0, f1 in WALLS:
        skin('render', k, f0, f1, ZF[0], ZL)
    lq = math.hypot(Q[k + 1][0] - Q[k][0], Q[k + 1][1] - Q[k][1])
    for f0, f1 in LOG:                                                                 # the loggias: blue back and side walls, floors, parapets
        for zf in ZF[1:]:
            skin('render', k, f0, f1, zf - 0.2, zf)
        for zf in ZF:
            skin('render', k, f0, f1, zf, zf + 0.95, 0.0, 0.22 / DEPTH)
        bx, by = lerp(Q[k], Q[k + 1], (f0 + f1) / 2)
        K.opening('blue', bx, by, ZF[0], (f1 - f0) * lq - 0.1, ZL - ZF[0], gx_, gy_, 'rect', 0.06)
        for f, sgn in ((f0, 1.0), (f1, -1.0)):
            p, q = lerp(I[k], I[k + 1], f), lerp(Q[k], Q[k + 1], f)
            ln = math.hypot(q[0] - p[0], q[1] - p[1])
            wx, wy = (q[0] - p[0]) / ln, (q[1] - p[1]) / ln
            nx, ny = -wy, wx
            if (nx * ux + ny * uy) * sgn < 0:
                nx, ny = -nx, -ny
            K.opening('blue', (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, ZF[0], ln - 0.1, ZL - ZF[0], nx, ny, 'rect', 0.04)
        for zf in ZF:
            px, py = lerp(Q[k], Q[k + 1], f0 + 0.3 * (f1 - f0))
            K.window(px, py, zf + 0.1, 0.95, 2.05, gx_, gy_, frame='frame', glass='glass', sill=False)
            px, py = lerp(Q[k], Q[k + 1], f0 + 0.8 * (f1 - f0))
            K.window(px, py, zf + 0.95, 0.6, 1.1, gx_, gy_, frame='frame', glass='glass', sill=False, bars=False)
            if rng.random() < 0.22:                                                    # a few balcony plants
                px, py = lerp(lerp(I[k], I[k + 1], f0 + rng.uniform(0.2, 0.8) * (f1 - f0)), lerp(Q[k], Q[k + 1], f0 + 0.5 * (f1 - f0)), 0.08)
                for j in range(rng.randint(2, 3)):
                    K.blob('plant', px + ux * 0.5 * j, py + uy * 0.5 * j, zf + 1.1, rng.uniform(0.28, 0.4))
    for zf in ZF:                                                                      # the garden face's window between the loggias
        px, py = lerp(I[k], I[k + 1], 0.5)
        K.window(px, py, zf + 0.9, 0.9, 1.35, gx_, gy_, frame='frame', glass='glass')
    for f in (0.15, 0.5, 0.85):                                                        # the attic's little windows
        px, py = lerp(I[k], I[k + 1], f)
        K.window(px, py, ZL + 0.45, 0.6, 0.55, gx_, gy_, frame='frame', glass='glass', sill=False, bars=False)
    for f in (0.1, 0.25, 0.75, 0.9):
        px, py = lerp(O[k], O[k + 1], f)
        K.window(px, py, ZL + 0.45, 0.6, 0.55, sx, sy, frame='frame', glass='glass', sill=False, bars=False)
    dx, dy = DOORS[k]                                                                  # the street face: the blue stair bay, its coloured door, the flats' windows
    K.relief('blue', dx, dy, sx, sy, -0.1, 0.12, [(-1.0, ZF[0]), (1.0, ZF[0]), (1.0, ZL), (-1.0, ZL)])
    K.opening('frame', dx, dy, 0.1, 1.6, 2.55, sx, sy, 'rect', 0.4)
    K.opening(DOOR_ROLES[(k * 3 + rng.randint(0, 1)) % 4], dx, dy, 0.15, 1.15, 2.3, sx, sy, 'rect', 0.46)
    K.relief('step', dx, dy, sx, sy, -0.1, 0.9, [(-0.95, -0.2), (0.95, -0.2), (0.95, 0.14), (-0.95, 0.14)])
    for zs_ in (3.0, 5.9):
        K.window(dx, dy, zs_, 0.85, 1.9, sx, sy, frame='frame', glass='glass', sill=False, depth=0.42)
    K.window(dx, dy, 8.7, 0.85, 0.5, sx, sy, frame='frame', glass='glass', sill=False, bars=False, depth=0.42)
    for zf in ZF:
        for f in (0.11, 0.29, 0.71, 0.89):
            px, py = lerp(O[k], O[k + 1], f)
            K.window(px, py, zf + 0.9, 1.15, 1.45, sx, sy, frame='frame', glass='glass')
    K.solid('roof' + rng.choice('ABC'), [I[k], I[k + 1], O[k + 1], O[k]], ZE, ZE + 0.1)   # the flat roof, its chimneys and hatches
    for f in sorted(rng.sample((0.08, 0.22, 0.5, 0.78, 0.92), rng.randint(1, 2))):
        cx, cy = lerp(ang_pt(RC + rng.uniform(-2.2, 2.2), A[k]), ang_pt(RC + rng.uniform(-2.2, 2.2), A[k + 1]), f + rng.uniform(-0.04, 0.04))
        top = ZE + rng.uniform(1.2, 1.7)
        rect('brick', cx, cy, ux, uy, 0.5, 0.35, ZE + 0.05, top)
        rect('coping', cx, cy, ux, uy, 0.6, 0.45, top, top + 0.15)
    if rng.random() < 0.4:
        cx, cy = lerp(ang_pt(RC + rng.uniform(-1.5, 1.5), A[k]), ang_pt(RC + rng.uniform(-1.5, 1.5), A[k + 1]), rng.uniform(0.3, 0.7))
        rect('coping', cx, cy, ux, uy, 0.45, 0.45, ZE + 0.05, ZE + 0.45)
    h0 = [ang_pt(47.9, A[k]), ang_pt(47.9, A[k + 1])]                                  # the front gardens' hedges, open at the door
    h1 = [ang_pt(48.5, A[k]), ang_pt(48.5, A[k + 1])]
    for f0, f1 in ((0.0, 0.42), (0.58, 1.0)):
        K.solid('hedge', [lerp(h0[0], h0[1], f0), lerp(h0[0], h0[1], f1), lerp(h1[0], h1[1], f1), lerp(h1[0], h1[1], f0)], -0.1, 0.9 + 0.08 * rng.random())

OUTLINE = O + list(reversed(I))
K.band('clinker', OUTLINE, -0.2, ZF[0], 0.08)                                          # the clinker plinth, and the coping round the roof
K.band('coping', OUTLINE, ZE, ZE + 0.4, 0.3)
for a, nx, ny in ((A[0], math.sin(A[0]), -math.cos(A[0])), (A[-1], -math.sin(A[-1]), math.cos(A[-1]))):   # the two ends, facing the forecourt
    for r in (39.5, 44.0):
        x, y = ang_pt(r, a)
        for zf in ZF:
            K.window(x, y, zf + 0.9, 1.2, 1.4, nx, ny, frame='frame', glass='glass')
    for r in (39.0, 41.5, 44.0):
        x, y = ang_pt(r, a)
        K.window(x, y, ZL + 0.45, 0.6, 0.55, nx, ny, frame='frame', glass='glass', sill=False, bars=False)


# ------------------------------------------------------------------ the broad steps down into the garden, their cheek walls with copings, the kerb at the top
def uv_solid(role, pts, z0, z1):
    K.solid(role, [(HCX + u * TX + v * VX, HCY + u * TY + v * VY) for u, v in pts], z0, z1)


for k in range(NSTEP):
    v1 = RP - k * TREAD
    uv_solid('step', [(-SW, v1 - TREAD), (SW, v1 - TREAD), (SW, v1), (-SW, v1)], -2.7, -(k + 1) * RISE)
uv_solid('step', [(-SW, RP), (SW, RP), (SW, RP + 0.4), (-SW, RP + 0.4)], -0.6, 0.02)
VS = [FOOT - 0.6 + 0.4 * j for j in range(int(round((RP + 0.4 - FOOT + 0.6) / 0.4)) + 1)]
for s in (-1, 1):
    bx, by = HCX + s * (SW + 0.5) * TX, HCY + s * (SW + 0.5) * TY
    for v0, v1 in zip(VS, VS[1:]):
        t0 = max(bank_at(math.hypot(v0, SW + 1.1)), line(v0)) + 0.8
        t1 = max(bank_at(math.hypot(v1, SW + 1.1)), line(v1)) + 0.8
        K.side_prism('clinker', bx, by, VX, VY, 1.0, [(v0, -2.8), (v1, -2.8), (v1, t1), (v0, t0)])
        K.side_prism('step', bx, by, VX, VY, 1.2, [(v0, t0), (v1, t1), (v1, t1 + 0.14), (v0, t0 + 0.14)])

# ------------------------------------------------------------------ the green on the front lawn: low hedges round it, the walk in from the Allee to the round bed
for pts in (((-GREEN_U, GREEN_V0), (-GREEN_U + 0.6, GREEN_V0), (-GREEN_U + 0.6, GREEN_V1 - 0.6), (-GREEN_U, GREEN_V1 - 0.6)),
            ((GREEN_U - 0.6, GREEN_V0), (GREEN_U, GREEN_V0), (GREEN_U, GREEN_V1 - 0.6), (GREEN_U - 0.6, GREEN_V1 - 0.6)),
            ((-GREEN_U, GREEN_V1 - 0.6), (GREEN_U, GREEN_V1 - 0.6), (GREEN_U, GREEN_V1), (-GREEN_U, GREEN_V1))):
    uv_solid('hedge', pts, -0.1, 0.62)
for j in range(8):
    a = 2 * math.pi * j / 8 + rng.uniform(-0.2, 0.2)
    rr = 0.0 if j == 0 else rng.uniform(0.7, 1.1)
    K.blob('plant', HCX + rr * math.cos(a) * TX + (BED_V + rr * math.sin(a)) * VX, HCY + rr * math.cos(a) * TY + (BED_V + rr * math.sin(a)) * VY, 0.3,
           rng.uniform(0.45, 0.65))

# ------------------------------------------------------------------ the pond's water, matte, and reeds in groups at its edge
K.solid('water', [pond_pt(2 * math.pi * j / 96, 0.6) for j in range(96)], ZW - 0.3, ZW)
for t0 in (0.6, 2.9, 4.4):
    for j in range(7):
        x, y = pond_pt(t0 + rng.uniform(-0.12, 0.12), rng.uniform(-0.6, 0.5))
        K.blob('reed', x, y, ZW + 0.15, rng.uniform(0.45, 0.85), 0.8)


# ------------------------------------------------------------------ Taut's terraces: two storeys under clay-tiled gables, coloured fronts with blue or white end houses,
# coloured doors, front gardens behind hedges facing the camera
def terrace(row):
    (cx, cy), (tx, ty), (nx, ny) = row_frame(row)
    k, face, ends, HW, fg = row[3], row[4], row[5], row[6], row[7]
    length = k * HW
    for i in range(k):
        s = (i - (k - 1) / 2) * HW
        hx, hy = cx + tx * s, cy + ty * s
        role = ends if i in (0, k - 1) else face
        rect(role, hx, hy, tx, ty, HW / 2, HD / 2, -0.3, ZT)
        K.side_prism(role, hx, hy, nx, ny, HW, [(-HD / 2, ZT), (HD / 2, ZT), (0.0, ZR - 0.3)])
        side = 1.0 if i % 2 == 0 else -1.0
        fx, fy = hx + nx * HD / 2, hy + ny * HD / 2
        ddx, ddy = fx + tx * 1.5 * side, fy + ty * 1.5 * side
        K.opening('frame', ddx, ddy, 0.05, 1.3, 2.45, nx, ny, 'rect', 0.36)
        K.opening(DOOR_ROLES[(i + rng.randint(0, 2)) % 4], ddx, ddy, 0.1, 0.95, 2.25, nx, ny, 'rect', 0.42)
        K.relief('step', ddx, ddy, nx, ny, -0.1, 0.8, [(-0.8, -0.2), (0.8, -0.2), (0.8, 0.12), (-0.8, 0.12)])
        K.window(fx - tx * 1.3 * side, fy - ty * 1.3 * side, 1.0, 1.25, 1.3, nx, ny, frame='frame', glass='glass')
        for u in (-1.3, 1.3):
            K.window(fx + tx * u, fy + ty * u, 3.9, 1.05, 1.25, nx, ny, frame='frame', glass='glass')
    for sgn in (-1.0, 1.0):                                                            # the gable ends' windows
        ex, ey = cx + tx * sgn * length / 2, cy + ty * sgn * length / 2
        for z, w, h in ((1.0, 1.1, 1.3), (3.9, 1.0, 1.25), (6.6, 0.6, 0.6)):
            K.window(ex, ey, z, w, h, tx * sgn, ty * sgn, frame='frame', glass='glass', sill=z < 6.0, bars=z < 6.0)
    K.side_prism('tile', cx, cy, nx, ny, length + 1.0, [(-HD / 2 - 0.55, ZT - 0.15), (0.0, ZR), (HD / 2 + 0.55, ZT - 0.15), (HD / 2 + 0.2, ZT - 0.15),
                                                          (0.0, ZR - 0.45), (-HD / 2 - 0.2, ZT - 0.15)])
    for i in range(1, k, 2):                                                           # chimneys at the party walls
        s = (i - k / 2) * HW + rng.uniform(-0.3, 0.3)
        d = rng.choice((-1.0, 1.0)) * rng.uniform(0.6, 1.4)
        ccx, ccy = cx + tx * s + nx * d, cy + ty * s + ny * d
        rect('brick', ccx, ccy, tx, ty, 0.35, 0.3, ZR - 1.6, ZR + 0.9)
        rect('coping', ccx, ccy, tx, ty, 0.42, 0.37, ZR + 0.9, ZR + 1.02)
    doors = row_doors(row)                                                             # the hedge before the front gardens, open at each door
    cuts = [-length / 2 - 0.4] + sum(([sd - 0.6, sd + 0.6] for sd in doors), []) + [length / 2 + 0.4]
    for s0, s1 in zip(cuts[0::2], cuts[1::2]):
        d0, d1 = HD / 2 + fg - 0.6, HD / 2 + fg
        K.solid('hedge', [(cx + tx * s0 + nx * d0, cy + ty * s0 + ny * d0), (cx + tx * s1 + nx * d0, cy + ty * s1 + ny * d0),
                          (cx + tx * s1 + nx * d1, cy + ty * s1 + ny * d1), (cx + tx * s0 + nx * d1, cy + ty * s0 + ny * d1)], -0.1, 0.85 + 0.1 * rng.random())


for row in ROWS:
    terrace(row)

# ------------------------------------------------------------------ the trees in stands: in the garden's front half and beside the pond, where the Allee fades, between the rows;
# the lawns' grass; people
LANDS = Land(base=lambda x, y: hg(x / S, y / S) * S)


def keep_clear(x, y, r):
    return sample(TF, x / S, y / S) < 0.5


def keep_grass(x, y, r):
    return sample(GF, x / S, y / S) < 0.5


WOODS = ('#4f7a34', '#5e8b3c', '#46702f')
CLUMPS = [(HCX + dx, HCY + dy, r) for dx, dy, r in ((-21.0, 3.0, 4.8), (22.0, -1.0, 5.4), (-18.0, -15.0, 3.6), (19.0, -16.0, 3.6))]
CLUMPS += [xy(a, b) + (r,) for a, b, r in ((-63.0, 30.0, 3.4), (63.0, 30.0, 3.4), (-53.0, 45.0, 2.6), (50.0, 43.0, 2.6))]
for k, (cx, cy, r) in enumerate(CLUMPS):
    wood(LANDS, (cx * S, cy * S, r * S), kind='broadleaf', size=2.7 * S, density=1.5, cap=90, seed=60 + k, colours=WOODS, gaps=0.06, edge=0.2, avoid=keep_clear)
grass_drifts(LANDS, None, size=0.6 * S, density=1.6, cap=2400, seed=69, colours=('#78a042', '#8dac52', '#68903c'), avoid=keep_grass)
SPOTS = [(HCX + u * TX + v * VX, HCY + u * TY + v * VY) for u, v in ((-4.0, 44.0), (5.0, 41.5), (8.0, 47.0), (-9.0, 39.0))]
SPOTS += [lerp(SF, LOOPF, 0.4), lerp(SF, LOOPF, 0.75), pond_pt(-1.2, 5.6), pond_pt(-2.2, 5.6), pond_pt(3.6, 5.6)]
SPOTS += [xy(a, b) for a, b in ((-20.0, SB0 - 4.5), (14.0, SB0 + 4.6), (38.0, SB0 - 4.4))]
SPOTS += [(HCX + u * TX + v * VX, HCY + u * TY + v * VY) for u, v in ((0.4, 64.0), (-2.8, 72.5))]
for row, s in ((ROWS[0], -3.0), (ROWS[1], 4.0), (ROWS[2], 1.0)):
    (cx, cy), (tx, ty), (nx, ny) = row_frame(row)
    SPOTS.append((cx + tx * s + nx * (HD / 2 + row[7] + 0.9), cy + ty * s + ny * (HD / 2 + row[7] + 0.9)))
PEOPLE = [(x, y, hg(x, y)) for x, y in SPOTS] + [(HCX + 2.0 * TX + 31.0 * VX, HCY + 2.0 * TY + 31.0 * VY, -4 * RISE)]
K.people(PEOPLE, PL.people_scale(exaggerate=1.5), seed=644)
K.build({'render': M['bzRender'], 'blue': M['bzBlue'], 'ochre': M['bzOchre'], 'oxred': M['bzOxred'], 'clinker': M['bzClinker'], 'roofA': M['bzRoofA'],
         'roofB': M['bzRoofB'], 'roofC': M['bzRoofC'], 'tile': M['bzTile'], 'coping': M['bzCoping'], 'brick': M['bzBrick'], 'glass': M['bzGlass'],
         'frame': M['bzFrame'], 'doorY': M['bzDoorY'], 'doorG': M['bzDoorG'], 'doorR': M['bzDoorR'], 'doorW': M['bzDoorW'], 'hedge': M['bzHedge'],
         'plant': M['bzPlant'], 'water': M['bzWater'], 'step': M['bzStep'], 'reed': M['bzReed']}, name='hufeisen')

# turned so the opening and its steps face the camera, the horseshoe's far side showing its blue loggias across the garden
R = Matrix.Rotation(math.radians(-24.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('berlin-modernist-estates-hufeisensiedlung')
