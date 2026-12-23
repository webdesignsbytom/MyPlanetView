# Orheiul Vechi in the high-quality look (hq.py, parts.py), laid out in metres, drawn much smaller than
# it is and closer together. The limestone promontory over the Răut: its cliff in two tiers with a ledge
# between, buttresses and gullies in its face, cave mouths in it, scree and scrub at its foot, the clifftop
# coming down to the valley at the west end and towards the back, so no cliff is cut at the rim. In the
# face the cave monastery: the balcony cut into the rock under its overhang, its parapet, the arched door,
# the cells' windows and a little bell; over it, on the clifftop, the stone gatehouse over the stair. On
# top the white church of the Ascension in its walled yard: the cross-shaped nave under green roofs, the
# pediments, pilasters and cornices, the arched windows, the five-sided apse, the drum and green onion dome
# at the crossing, the bell tower with its belfry and onion at the west end, the porch, gilt crosses; the
# monks' house behind; the old stone cross at the cliff's edge; tracks across the dry steppe grass. Below,
# the Răut winding round the promontory with its banks, reeds and willows, a wooden footbridge; across it
# Butuceni: limewashed and blue houses with verandas under tile and reed roofs, summer kitchens, fences,
# vegetable plots, orchards and haystacks along the village street, and the fields beyond it: wheat,
# sunflowers, maize, lucerne, ploughland and a vineyard. Visitors and villagers.
# The ground is one piece with the base (ground_tile), its colours one picture over the whole tile.
# Run: blender -b --factory-startup -P orheiul-vechi.py -- orheiul-vechi-1024.png 1024 orheiul-vechi.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
import numpy as np

setup(base=False)
PL = Plan(0.03)
S = PL.S
rng = random.Random(1905)                      # the church was built in 1905

FP = 1.0                                       # the valley floor
X0, Y0, A, BS, BN = -6.0, 16.0, 34.0, 22.0, 40.0   # the promontory's outline: its middle, half-width, depth to the front and the back
TOP = 16.0                                     # the clifftop over the valley at its highest
RIVER = [(-58.0, -5.0), (-46.0, -12.0), (-36.0, -20.0), (-24.0, -17.0), (-13.0, -16.5), (-2.0, -19.0), (8.0, -22.0), (18.0, -15.0),
         (25.0, -7.0), (31.0, 2.0), (37.5, 12.0), (38.5, 22.0), (41.0, 31.0), (47.0, 41.0)]
STREET = [(-58.0, -31.0), (-40.0, -33.0), (-24.0, -35.5), (-8.0, -37.0), (8.0, -38.0), (20.0, -33.0), (30.0, -24.0), (38.0, -14.0), (46.0, -2.0),
          (56.0, 10.0)]
CXc = 2.0                                      # the church's crossing, across
MX = 19.0                                      # the cave monastery, along the cliff's front
XCX = -12.0                                    # the stone cross, along it


# ------------------------------------------------------------------ helpers
def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)])


def fill(img, mask, colour):
    img[mask] = rgb(colour)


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


def spline(pts, n=8):
    """A Catmull-Rom curve through the points, n pieces between each two."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    out.append(tuple(pts[-1]))
    return out


def poly_dist(X, Y, pts):
    """How far each point lies from the line through pts, and how far along it the nearest point is."""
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


def octagon(x, y, r, rot=0.0):
    return [(x + r * math.cos(rot + math.pi * (k + 0.5) / 4), y + r * math.sin(rot + math.pi * (k + 0.5) / 4)) for k in range(8)]


def loc(cx, cy, a, u, v):
    return cx + u * math.cos(a) - v * math.sin(a), cy + u * math.sin(a) + v * math.cos(a)


def rect(cx, cy, a, u0, v0, u1, v1):
    return [loc(cx, cy, a, u, v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]


# ------------------------------------------------------------------ the land, worked out on a grid
GN, GR = 1201, 52.0
gx = np.linspace(-GR, GR, GN)
X, Y = np.meshgrid(gx, gx)
TH, RR = np.arctan2(Y - Y0, X - X0), np.hypot(X - X0, Y - Y0)
BB = np.where(Y < Y0, BS, BN)
RAD = A * BB / np.sqrt((BB * np.cos(TH)) ** 2 + (A * np.sin(TH)) ** 2)
D = (RAD + 1.7 * np.sin(7 * TH + 0.6) + 1.0 * np.sin(12 * TH + 2.1) + 0.55 * np.sin(19 * TH + 4.0) - RR
     + 1.8 * (fbm(X, Y, 8.0, 1) - 0.5) + 2.0 * (fbm(X, Y, 3.2, 8) - 0.5))                    # metres inside the cliff's foot
HT = (TOP - FP) * smooth((X + 46.0) / 28.0) * (1.0 - 0.9 * smooth((Y - 20.0) / 26.0))        # the cliff's height there
FL = FP + 0.35 * (fbm(X, Y, 14.0, 7) - 0.5)
GW = 1.0 + 5.0 * (1.0 - smooth(HT / 9.0))                                                     # where it is low, a slope, not a cliff
TAL = 0.12 * HT
LEDGE = FL + TAL + (HT - TAL) * (0.47 + 0.18 * (fbm(X, Y, 13.0, 3) - 0.5))
LW = (1.3 + 1.6 * fbm(X, Y, 10.0, 4)) * GW
W1, W2 = 1.0 * GW, 1.5 * GW
EDGE = W1 + LW + W2                                                                           # where the clifftop begins
HG = (FL + TAL * smooth((D + 5.0 * GW) / (5.0 * GW)) + (LEDGE - FL - TAL) * smooth(D / W1) + (FL + HT - LEDGE) * smooth((D - W1 - LW) / W2)
      + 0.45 * (fbm(X, Y, 9.0, 2) - 0.5) * smooth(D / 6.0) + 0.2 * (fbm(X, Y, 2.0, 9) - 0.5))


def sample(grid, x, y):
    fx = min(max((x + GR) / (2 * GR) * (GN - 1), 0.0), GN - 1.001)
    fy = min(max((y + GR) / (2 * GR) * (GN - 1), 0.0), GN - 1.001)
    i, j = int(fx), int(fy)
    tx, ty = fx - i, fy - j
    return (grid[j, i] * (1 - tx) + grid[j, i + 1] * tx) * (1 - ty) + (grid[j + 1, i] * (1 - tx) + grid[j + 1, i + 1] * tx) * ty


def inward(x, y):
    gxv = sample(D, x + 0.3, y) - sample(D, x - 0.3, y)
    gyv = sample(D, x, y + 0.3) - sample(D, x, y - 0.3)
    L = math.hypot(gxv, gyv) or 1.0
    return gxv / L, gyv / L


def south_out(x):
    y = Y0
    while sample(D, x, y) > 0.0 and y > -GR:
        y -= 0.1
    return y


def east_out(y):
    x = X0
    while sample(D, x, y) > 0.0 and x < GR:
        x += 0.1
    return x


def top_edge(x):
    y = south_out(x)
    while sample(D, x, y) < sample(EDGE, x, y) + 0.3 and y < Y0:
        y += 0.1
    return y


XCY = top_edge(XCX) + 1.3
YF = max(max(top_edge(x) for x in range(-13, 14, 2)) + 1.2, XCY + 2.4)                         # the churchyard's front wall, behind the cliff's edge
CYc = max(9.0, YF + 8.6)
YARD = (-13.0, YF, 13.0, CYc + 10.5)
RV = spline(RIVER)
RD, RS = poly_dist(X, Y, RV)
RHW = 3.3 + 0.8 * np.sin(RS * 0.08 + 1.0) + 0.5 * np.sin(RS * 0.21 + 2.0) + 0.8 * (fbm(X, Y, 6.0, 11) - 0.5)
RVS = RHW - RD                                                                                # inside the river where positive
HG = np.where(RVS > -2.5, np.maximum(HG - (FL + 0.6) * smooth((RVS + 2.2) / 3.0), 0.1), HG)
yi = np.minimum.reduce([X - YARD[0], YARD[2] - X, Y - YARD[1], YARD[3] - Y])
inside = yi > 0
TY = float(HG[inside].mean())
HG = HG + (TY - HG) * smooth((yi + 1.0) / 3.0)
HG0 = HG.copy()


# the cave monastery: the balcony cut back into the cliff to a flat wall, floored at the ledge
MY = south_out(MX)
gxm, gym = inward(MX, MY)
NMX, NMY = -gxm, -gym                                                                         # out of the cliff
TMX, TMY = -NMY, NMX
LM = float(sample(LEDGE, MX, MY))
ALONG = (X - MX) * TMX + (Y - MY) * TMY
DP = -((X - MX) * NMX + (Y - MY) * NMY)
NOTCH = (np.abs(ALONG) < 4.6) & (DP < 3.0) & (HG > LM) & (D > -1.5)
HG = np.where(NOTCH, LM, HG)
NOTCHF = NOTCH.astype(float)
CAVEROOF = max(float(sample(HG0, MX - NMX * 5.5, MY - NMY * 5.5)), LM + 5.0)
GX, GY = MX - NMX * 7.0, MY - NMY * 7.0                                                       # the gatehouse over the stair


def hg(x, y):
    return sample(HG, x, y)


# tracks over the clifftop and down the west end, the lane to the footbridge
TRACKS = [spline([(-20.5, -8.0), (-30.0, -6.5), (-38.5, 1.0), (-37.0, 9.5), (-27.0, 12.5), (-17.0, CYc + 0.5), (YARD[0] - 0.3, CYc)], 6),
          spline([(-11.0, CYc - 5.0), (-10.6, YF + 1.0), (-10.6, YF - 0.5), (XCX + 0.9, XCY + 0.6)], 4),
          spline([(YARD[2] + 0.3, CYc - 3.0), (GX - 0.5, GY + 2.0)], 3),
          spline([(YARD[2] - 2.0, YARD[3] + 0.3), (15.0, YARD[3] + 5.0), (9.0, 38.0), (4.0, 47.0), (2.0, 56.0)], 6),
          spline([(-20.0, -35.0), (-20.2, -28.0), (-20.4, -21.5)], 3)]
TD = np.full(X.shape, 1e9)
for t in TRACKS:
    TD = np.minimum(TD, poly_dist(X, Y, t)[0])
ST = spline(STREET)
SD, SS = poly_dist(X, Y, ST)
STX, STY = np.array([p[0] for p in ST]), np.array([p[1] for p in ST])
SOUTH = Y < np.interp(X, STX, STY) - 2.9

# the village: houses north of the street, facing it
ST_L = [0.0]
for (x0, y0), (x1, y1) in zip(ST, ST[1:]):
    ST_L.append(ST_L[-1] + math.hypot(x1 - x0, y1 - y0))


def st_at(s):
    for k in range(len(ST) - 1):
        if ST_L[k + 1] >= s:
            (x0, y0), (x1, y1) = ST[k], ST[k + 1]
            t, L = (s - ST_L[k]) / (ST_L[k + 1] - ST_L[k]), ST_L[k + 1] - ST_L[k]
            return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, (x1 - x0) / L, (y1 - y0) / L
    return ST[-1][0], ST[-1][1], 1.0, 0.0


HOUSES = []
s = 9.0
while s < ST_L[-1] - 9.0:
    x, y, tx, ty = st_at(s)
    w, dp = rng.uniform(7.5, 9.5), rng.uniform(4.8, 5.6)
    for side in (1, -1):                                                                      # north of the street, else south of it
        a = math.atan2(ty, tx) + (0.0 if side > 0 else math.pi)
        off = 2.3 + 1.6 + dp / 2
        cx, cy = x - ty * off * side, y + tx * off * side
        corners = [loc(cx, cy, a, u, v) for u in (-w / 2 - 1.0, w / 2 + 4.6) for v in (-dp / 2 - 1.8, dp / 2 + (0.4 if side > 0 else 2.0))]
        if abs(x + 20.0) > 6.5 and all(PL.r(*c) < PL.reach - 1.5 and sample(RVS, *c) < -0.4 for c in corners):
            HOUSES.append((cx, cy, a, w, dp, rng.random(), side))
            break
    s += rng.uniform(13.5, 15.5)

# fields beyond the street, strips slanting out to the rim
UX = X + 0.35 * (Y + 36.0)
BND = [-80.0, -41.0, -28.0, -15.0, -3.0, 9.0, 21.0, 33.0, 80.0]
CROPS = ['lucerne', 'wheat', 'sunflower', 'maize', 'vines', 'wheat', 'plough', 'sunflower']
ANG = [78.0, 12.0, 74.0, 70.0, 72.0, 16.0, 76.0, 10.0]
FIELD = np.full(X.shape, -1)
for k in range(len(CROPS)):
    FIELD = np.where(SOUTH & (UX > BND[k] + 0.6) & (UX < BND[k + 1] - 0.6), k, FIELD)
FIELD = np.where(np.abs(UX - BND[4]) < 1.3, -2, FIELD)                                          # the farm track
for cx, cy, a, w, dp, kind, side in HOUSES:
    if side < 0:
        U = (X - cx) * math.cos(a) + (Y - cy) * math.sin(a)
        V = -(X - cx) * math.sin(a) + (Y - cy) * math.cos(a)
        FIELD = np.where((U > -w / 2 - 2.0) & (U < w / 2 + 6.0) & (V > -dp / 2 - 3.0) & (V < dp / 2 + 8.5), -1, FIELD)
FIELDF, VINEF = FIELD.astype(float), (FIELD == 4).astype(float)


# ------------------------------------------------------------------ the ground's picture
def picture(name, img, sx, loc_=(0.5, 0.5, 0.0), rough=0.9, vary=0.08):
    h, w, _ = img.shape
    im = bpy.data.images.new(name, w, h, alpha=False)
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = np.clip(img, 0.0, 1.0)
    im.pixels.foreach_set(px.ravel())
    im.pack()
    mat = material(name, '#ffffff', rough, bump=0.35, bump_scale=700)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    obj = n.new('ShaderNodeTexCoord').outputs['Object']
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / sx, 1.0 / sx, 1.0 / sx)
    mp.inputs['Location'].default_value = loc_
    l.new(obj, mp.inputs['Vector'])
    tx = n.new('ShaderNodeTexImage')
    tx.image, tx.projection, tx.extension = im, 'FLAT', 'EXTEND'
    l.new(mp.outputs['Vector'], tx.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.0 / (4.0 * S)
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


def ground_picture():
    img = np.empty((GN, GN, 3))
    n1, n2, n3 = fbm(X, Y, 7.0, 21), fbm(X, Y, 2.5, 22), fbm(X, Y, 16.0, 23)
    img[:] = rgb('#86a756')                                                                   # the valley's meadow
    fill(img, n1 > 0.56, '#93b061')
    fill(img, n1 < 0.42, '#7a9b4b')
    fill(img, (n2 > 0.66) & (n1 > 0.45), '#a1b56a')
    high = HG > FL + 1.6
    fill(img, high, '#a8ad64')                                                                # dry steppe grass on the heights
    fill(img, high & (n1 > 0.55), '#b9b676')
    fill(img, high & (n1 < 0.4), '#95a259')
    fill(img, high & (n2 > 0.7), '#c3bd86')
    talus = (D > -5.0 * GW) & (D < 0.0) & (HT > 4.0)
    fill(img, talus, '#9da36a')                                                               # scree and scrub at the cliff's foot
    fill(img, talus & (n2 > 0.58), '#bfb89c')
    band = (D >= 0.0) & (D < W1 + LW + W2 + 0.4) & (HT > 4.0)
    fill(img, band, '#9a9e63')                                                                # the ledges: grass and bare rock
    fill(img, band & (n2 > 0.5), '#cbc3a9')
    fill(img, inside, '#86a65a')                                                              # the churchyard's grass
    fill(img, inside & (n1 > 0.58), '#90ad62')
    fill(img, NOTCH, '#cfc7ae')
    # the village: yards, vegetable plots
    for cx, cy, a, w, dp, _, _ in HOUSES:
        U = (X - cx) * math.cos(a) + (Y - cy) * math.sin(a)
        V = -(X - cx) * math.sin(a) + (Y - cy) * math.cos(a)
        fill(img, (U > -w / 2 - 1.2) & (U < w / 2 + 6.5) & (V > -dp / 2 - 2.6) & (V < dp / 2 + 1.2) & (n2 > 0.35), '#b3a47f')
        plot = (U > -w / 2 + 0.5) & (U < w / 2 + 5.5) & (V > dp / 2 + 1.6) & (V < dp / 2 + 7.0) & (RVS < -2.5)
        fill(img, plot, '#7b5f45')
        fill(img, plot & ((U + 40.0) % 0.7 < 0.38), '#557d3b')
    # fields
    for k, crop in enumerate(CROPS):
        f = FIELD == k
        t = math.radians(ANG[k])
        q = X * math.cos(t) + Y * math.sin(t)
        if crop == 'wheat':
            fill(img, f, '#d7bb68')
            fill(img, f & (n1 > 0.55), '#ccb05e')
            fill(img, f & (n2 > 0.62), '#dfc677')
            fill(img, f & (q % 12.0 < 0.3) | f & ((q + 1.6) % 12.0 < 0.3), '#b49c57')
        elif crop == 'sunflower':
            fill(img, f, '#7c8f3b')
            fill(img, f & (q % 0.75 < 0.42), '#d9b836')
            fill(img, f & (q % 0.75 < 0.42) & (n2 > 0.6), '#c7a531')
        elif crop == 'maize':
            fill(img, f, '#6a933d')
            fill(img, f & (q % 0.75 < 0.3), '#557d35')
            fill(img, f & (n1 > 0.6), '#78a046')
        elif crop == 'plough':
            fill(img, f, '#8a6b4c')
            fill(img, f & (q % 0.55 < 0.22), '#745840')
            fill(img, f & (n1 > 0.6), '#957556')
        elif crop == 'lucerne':
            fill(img, f, '#7fae55')
            fill(img, f & (q % 4.0 < 2.0), '#74a24d')
        else:
            fill(img, f, '#8d7356')
            fill(img, f & ((q % 2.2) > 0.55) & ((q % 2.2) < 1.65), '#7f9b50')
    fill(img, (FIELD == -1) & SOUTH & (n1 > 0.62), '#94b062')
    fill(img, FIELD == -2, '#b8a888')
    fill(img, (SD < 3.1) & (SD >= 2.3), '#7f9a4d')                                           # the street and its verges
    fill(img, SD < 2.3, '#b9a88a')
    fill(img, (SD < 2.3) & (np.abs(SD - 0.9) < 0.22), '#a69575')
    fill(img, (TD < 1.05) & (TD >= 0.75), '#b6aa86')                                          # tracks
    fill(img, TD < 0.75, '#d6c9a7')
    return img


M['ovPic'] = picture('ovPic', ground_picture(), 2 * GR * S, rough=0.92, vary=0.08)
M['ovWater'] = material('ovWater', '#5f94a0', 0.35, vary='#6aa0aa', vary_scale=8, bump=0.06, bump_scale=60)
M['ovBank'] = material('ovBank', '#a39577', 0.95, vary='#8d8166', vary_scale=40, bump=0.6, bump_scale=500)
M['ovSoil'] = material('ovSoil', '#8c6f51', 0.95, vary='#7f6449', vary_scale=30, bump=0.5, bump_scale=300)


def limestone(name, base, light, dark):
    """Pale limestone: two tones mottled at two sizes, weathering streaks running down it, crevices darker."""
    mat = material(name, base, 0.9, vary=light, vary_scale=22, bump=1.0, bump_scale=220)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    obj = n.new('ShaderNodeTexCoord').outputs['Object']
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (1.6 * S), 1.0 / (1.6 * S), 1.0 / (9.0 * S))
    l.new(obj, mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Detail'].default_value = 4.0
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    rg = n.new('ShaderNodeMapRange')
    rg.clamp = True
    l.new(nz.outputs['Fac'], rg.inputs['Value'])
    rg.inputs['From Min'].default_value, rg.inputs['From Max'].default_value = 0.5, 0.72
    rg.inputs['To Max'].default_value = 0.7
    base_ = n['Principled BSDF'].inputs['Base Color']
    mx = n.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    l.new(rg.outputs['Result'], mx.inputs['Factor'])
    l.new(base_.links[0].from_socket, mx.inputs[6])
    mx.inputs[7].default_value = lin(dark)
    l.new(mx.outputs[2], base_)
    return cavity(mat, 0.035, 0.5)


M['ovRock'] = limestone('ovRock', '#d3c8ad', '#e1d8c3', '#a3977c')
NAMES = ['ovPic', 'ovWater', 'ovBank', 'ovRock', 'ovSoil']


def pick(z, nz, x, y):
    xm, ym, zm = x / S, y / S, z / S
    rv = sample(RVS, xm, ym)
    if rv > -1.0 and zm < 0.14:
        return 1
    if nz < 0.6 or sample(NOTCHF, xm, ym) > 0.5:
        return 3
    if rv > -2.8 and zm < 0.62:
        return 2
    return 0


land = ground_tile(lambda x, y: hg(x / S, y / S) * S, [M[n] for n in NAMES], pick, rings=360, segs=1100, side=4)
BEFORE = set(bpy.data.objects)

# ------------------------------------------------------------------ materials
M['ovWhite'] = cavity(material('ovWhite', '#f3f0e8', 0.6, vary='#ebe6db', vary_scale=10, bump=0.1, bump_scale=200), 0.03, 0.6)
M['ovTrim'] = cavity(material('ovTrim', '#e9e1cd', 0.6, vary='#e0d7c1', vary_scale=10), 0.03, 0.6)
M['ovPlinth'] = material('ovPlinth', '#b6ae9e', 0.85, vary='#a9a190', vary_scale=20, bump=0.3, bump_scale=200)
M['ovGreen'] = material('ovGreen', '#3d7c62', 0.4, vary='#46876b', vary_scale=10, metallic=0.35)
M['ovDome'] = material('ovDome', '#3e8d69', 0.3, vary='#4a9a74', vary_scale=8, metallic=0.45)
M['ovGold'] = material('ovGold', '#d8b24a', 0.25, metallic=0.9)
M['ovGlass'] = material('ovGlass', '#2c3946', 0.15)
M['ovDark'] = material('ovDark', '#2a2420', 0.95)
M['ovDoor'] = material('ovDoor', '#6a4a30', 0.7, vary='#5d412a', vary_scale=20)
M['ovStone'] = cavity(material('ovStone', '#d6ccb2', 0.9, vary='#c8bd9f', vary_scale=14, bump=0.6, bump_scale=200), 0.04, 0.55)
M['ovTimber'] = material('ovTimber', '#6e4e34', 0.8, vary='#7a593d', vary_scale=20)
M['ovLime'] = cavity(material('ovLime', '#f1ede2', 0.75, vary='#e7e1d2', vary_scale=12, bump=0.2, bump_scale=200), 0.03, 0.6)
M['ovBlueW'] = cavity(material('ovBlueW', '#a9c3d9', 0.75, vary='#9db8cf', vary_scale=12, bump=0.2, bump_scale=200), 0.03, 0.6)
M['ovBlue'] = material('ovBlue', '#3f6fa6', 0.6)
M['ovPlinthB'] = material('ovPlinthB', '#5d7d97', 0.8)
M['ovTile'] = material('ovTile', '#9c5d40', 0.7, vary='#8d5239', vary_scale=14, bump=0.4, bump_scale=300)
M['ovReed'] = thatch('ovReed', '#c4ab72', '#9b8352')
M['ovTin'] = material('ovTin', '#8f9a9f', 0.45, vary='#9aa4a8', vary_scale=10, metallic=0.4)
M['ovFence'] = material('ovFence', '#86735c', 0.85, vary='#796852', vary_scale=20)
M['ovHay'] = thatch('ovHay', '#dcc27a', '#b99f5a')
M['ovTrunk'] = material('ovTrunk', '#5b4634', 0.9)
M['ovLeaf1'] = material('ovLeaf1', '#4f7f35', 0.85, vary='#5a8a3c', vary_scale=40, bump=0.6, bump_scale=300)
M['ovLeaf2'] = material('ovLeaf2', '#6b9443', 0.85, vary='#759e4a', vary_scale=40, bump=0.6, bump_scale=300)
M['ovLeaf3'] = material('ovLeaf3', '#3d6b3a', 0.85, vary='#467542', vary_scale=40, bump=0.6, bump_scale=300)
M['ovWillow'] = material('ovWillow', '#97ae67', 0.85, vary='#a3b874', vary_scale=40, bump=0.6, bump_scale=300)
M['ovFruit'] = material('ovFruit', '#5f8f3d', 0.85, vary='#6b9b45', vary_scale=40, bump=0.6, bump_scale=300)
M['ovShrub'] = material('ovShrub', '#6c8743', 0.9, vary='#78924b', vary_scale=40, bump=0.6, bump_scale=300)
M['ovVine'] = material('ovVine', '#5d8b36', 0.85, vary='#699740', vary_scale=40, bump=0.6, bump_scale=300)
M['ovReeds'] = material('ovReeds', '#93a457', 0.9, vary='#a3b062', vary_scale=40, bump=0.6, bump_scale=300)
M['ovBoulder'] = cavity(material('ovBoulder', '#cfc6ad', 0.9, vary='#bdb397', vary_scale=30, bump=0.8, bump_scale=200), 0.04, 0.5)

K = Kit(PL)
CROWNS = {k: [] for k in ('ovLeaf1', 'ovLeaf2', 'ovLeaf3', 'ovWillow', 'ovFruit', 'ovShrub', 'ovVine', 'ovReeds', 'ovBoulder')}
SPOTS = []


def crown(key, x, y, z, r, squat=0.85):
    CROWNS[key].append((PL.p(x, y, z), r * S, squat))


def tree(x, y, cr, key, h=None, k=K):
    z = hg(x, y)
    h = h or rng.uniform(2.4, 3.4)
    k.solid('trunk', octagon(x, y, 0.18 + 0.05 * cr), z - 0.3, z + h + cr * 0.5)
    a = rng.uniform(0, 2 * math.pi)
    crown(key, x, y, z + h + cr * 0.85, cr)
    crown(key, x + 0.4 * cr * math.cos(a), y + 0.4 * cr * math.sin(a), z + h + cr * 1.25, 0.7 * cr)


TREES = []


def grove(cx, cy, rad, n, cr0, cr1, keys, ok, h=None):
    for _ in range(n * 6):
        if n <= 0:
            break
        a, dd = rng.uniform(0, 2 * math.pi), rad * math.sqrt(rng.random())
        x, y, cr = cx + dd * math.cos(a), cy + dd * math.sin(a), rng.uniform(cr0, cr1)
        if PL.r(x, y) > PL.reach - cr - 1.0 or not ok(x, y) or any(math.hypot(x - a2, y - b2) < 0.62 * (cr + r2) for a2, b2, r2 in TREES):
            continue
        TREES.append((x, y, cr))
        tree(x, y, cr, rng.choice(keys), h)
        n -= 1


# ------------------------------------------------------------------ the church of the Ascension, built from its yard's ground and raised there
KC = Kit(PL)
CHURCH0 = set(bpy.data.objects)


def gold_cross(x, y, z, s=1.0):
    KC.box('gold', x - 0.08 * s, y - 0.08 * s, x + 0.08 * s, y + 0.08 * s, z - 0.2, z + 2.0 * s)
    KC.box('gold', x - 0.6 * s, y - 0.07 * s, x + 0.6 * s, y + 0.07 * s, z + 1.2 * s, z + 1.35 * s)
    KC.box('gold', x - 0.32 * s, y - 0.07 * s, x + 0.32 * s, y + 0.07 * s, z + 1.62 * s, z + 1.74 * s)
    KC.box('gold', x - 0.36 * s, y - 0.07 * s, x + 0.36 * s, y + 0.07 * s, z + 0.62 * s, z + 0.72 * s)


def onion(name, x, y, z, r, h):
    prof = [(0.62, 0.0), (0.62, 0.06), (1.0, 0.16), (1.13, 0.32), (1.06, 0.5), (0.78, 0.68), (0.38, 0.84), (0.13, 0.94), (0.06, 1.0), (0.0, 1.0)]
    lathe(name, M['ovDome'], [(a * r * S, b * h * S) for a, b in prof], PL.p(x, y, z).to_tuple(), segs=40, smooth=True)
    KC.solid('gold', octagon(x, y, 0.16), z + h - 0.05, z + h + 0.35)
    gold_cross(x, y, z + h + 0.3)


NX0, NX1, NY0, NY1 = CXc - 6.0, CXc + 5.0, CYc - 4.2, CYc + 4.2                               # the nave
TX0, TX1, TY0, TY1 = CXc - 2.2, CXc + 2.6, CYc - 7.4, CYc + 7.4                               # the transept
WH = 7.6
CROSS = [(NX0, NY0), (TX0, NY0), (TX0, TY0), (TX1, TY0), (TX1, NY0), (NX1, NY0), (NX1, NY1), (TX1, NY1), (TX1, TY1), (TX0, TY1), (TX0, NY1), (NX0, NY1)]
KC.solid('white', CROSS, -1.5, WH)
KC.band('plinth', CROSS, -1.5, 0.8, 0.22)
KC.band('trim', CROSS, 6.55, 7.05, 0.18)
KC.band('trim', CROSS, 7.0, WH, 0.36)
for k in range(len(CROSS)):
    (x0, y0), (x1, y1) = CROSS[k], CROSS[(k + 1) % len(CROSS)]
    if math.hypot(x1 - x0, y1 - y0) > 2.0:
        KC.pilasters(x0, y0, x1, y1, 1, 0.8, 6.55, w=0.7, out=0.16, role='trim', capitals=False)
for x, y, nx, ny, w, h, z in ((NX0 + 2.0, NY0, 0, -1, 1.2, 2.6, 2.4), (NX1 - 1.2, NY0, 0, -1, 1.0, 2.4, 2.5), (CXc + 0.2, TY0, 0, -1, 1.4, 3.0, 2.0),
                              (NX0 + 2.0, NY1, 0, 1, 1.2, 2.6, 2.4), (NX1 - 1.2, NY1, 0, 1, 1.0, 2.4, 2.5), (CXc + 0.2, TY1, 0, 1, 1.4, 3.0, 2.0),
                              (TX0, CYc - 5.8, -1, 0, 1.0, 2.4, 2.5), (TX1, CYc - 5.8, 1, 0, 1.0, 2.4, 2.5), (TX1, CYc + 5.8, 1, 0, 1.0, 2.4, 2.5)):
    KC.window(x, y, z, w, h, nx, ny, shape='round', frame='trim', glass='glass')
KC.window(CXc + 0.2, TY0 - 0.2, WH + 0.75, 0.9, 0.9, 0, -1, shape='round', frame='trim', glass='glass', sill=False)
KC.pediment(TX0, TY0, TX1, TY0, WH, 2.6, out=0.42, role='trim', fill='white')
KC.pediment(TX1, TY1, TX0, TY1, WH, 2.6, out=0.42, role='trim', fill='white')
KC.prism_y('roof', TY0 - 0.25, TY1 + 0.25, [(TX0 - 0.5, WH - 0.05), (TX1 + 0.5, WH - 0.05), (CXc + 0.2, WH + 2.65)])
KC.prism_x('roof', NX0 - 0.3, NX1 + 0.1, [(NY0 - 0.5, WH - 0.05), (NY1 + 0.5, WH - 0.05), (CYc, WH + 2.65)])
KC.apse(NX1, CYc, 3.6, 6.6, 2.2, 0.0, wall='white', roof='roof', trim='trim', recess='dark', sides=5, windows=(-36.0, 0.0, 36.0),
        window_w=0.9, window_h=2.2, plinth=0.8)
# the drum and dome over the crossing
DX = CXc + 0.2
KC.solid('white', octagon(DX, CYc, 2.7), WH, 13.4)
KC.band('trim', octagon(DX, CYc, 2.7), 12.85, 13.45, 0.32)
KC.band('trim', octagon(DX, CYc, 2.7), 9.9, 10.25, 0.14)
for k in range(8):
    a = math.pi * k / 4
    c, s_ = math.cos(a), math.sin(a)
    r8 = 2.7 * math.cos(math.pi / 8)
    KC.window(DX + r8 * c, CYc + r8 * s_, 10.5, 0.75, 1.75, c, s_, shape='round', frame='trim', glass='glass', sill=False)
    ca, sa = math.cos(a + math.pi / 8), math.sin(a + math.pi / 8)
    KC.relief('trim', DX + 2.7 * ca, CYc + 2.7 * sa, ca, sa, -0.2, 0.12, [(-0.22, 10.25), (0.22, 10.25), (0.22, 12.85), (-0.22, 12.85)])
KC.solid('roof', octagon(DX, CYc, 2.55), 13.4, 13.9)
onion('mainDome', DX, CYc, 13.85, 2.55, 4.9)
# the bell tower, its porch
BX0, BX1, BY0, BY1 = NX0 - 4.6, NX0, CYc - 2.4, CYc + 2.4
TWR = [(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)]
KC.solid('white', TWR, -1.5, 10.8)
KC.band('plinth', TWR, -1.5, 0.8, 0.22)
KC.band('trim', TWR, 6.55, 7.05, 0.18)
KC.band('trim', TWR, 10.3, 10.85, 0.34)
for (x0, y0), (x1, y1) in zip(TWR, TWR[1:] + TWR[:1]):
    KC.pilasters(x0, y0, x1, y1, 1, 0.8, 10.3, w=0.6, out=0.14, role='trim', capitals=False)
KC.window(BX0, CYc, 4.6, 0.9, 1.9, -1, 0, shape='round', frame='trim', glass='glass')
for y, ny in ((BY0, -1), (BY1, 1)):
    KC.window((BX0 + BX1) / 2, y, 2.6, 0.9, 2.0, 0, ny, shape='round', frame='trim', glass='glass')
    KC.window((BX0 + BX1) / 2, y, 7.6, 0.8, 1.7, 0, ny, shape='round', frame='trim', glass='glass')
BEL = [(BX0 + 0.35, BY0 + 0.35), (BX1 - 0.35, BY0 + 0.35), (BX1 - 0.35, BY1 - 0.35), (BX0 + 0.35, BY1 - 0.35)]
KC.solid('white', BEL, 10.8, 15.0)
KC.band('trim', BEL, 14.45, 15.0, 0.32)
for (x0, y0), (x1, y1) in zip(BEL, BEL[1:] + BEL[:1]):
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / L, -(x1 - x0) / L
    KC.window((x0 + x1) / 2, (y0 + y1) / 2, 11.5, 1.5, 2.6, nx, ny, shape='round', frame='trim', glass='dark', sill=False, bars=False)
    KC.pediment(x0, y0, x1, y1, 15.0, 1.1, out=0.3, role='trim', fill='white')
KC.hip('roof', BEL[0][0], BEL[0][1], BEL[2][0], BEL[2][1], 14.95, 1.3, 0.3)
KC.solid('white', octagon((BX0 + BX1) / 2, CYc, 1.3), 15.4, 17.0)
KC.band('trim', octagon((BX0 + BX1) / 2, CYc, 1.3), 16.7, 17.05, 0.18)
onion('towerDome', (BX0 + BX1) / 2, CYc, 17.0, 1.35, 3.0)
PX0 = BX0 - 1.9
PORCH = [(PX0, CYc - 1.7), (BX0 + 0.2, CYc - 1.7), (BX0 + 0.2, CYc + 1.7), (PX0, CYc + 1.7)]
KC.solid('white', PORCH, -1.5, 4.3)
KC.band('plinth', PORCH, -1.5, 0.6, 0.15)
KC.prism_x('roof', PX0 - 0.35, BX0 + 0.1, [(CYc - 2.05, 4.25), (CYc + 2.05, 4.25), (CYc, 5.6)])
KC.pediment(PX0, CYc + 1.7, PX0, CYc - 1.7, 4.3, 1.25, out=0.3, role='trim', fill='white')
KC.window(PX0, CYc, 0.0, 1.5, 2.9, -1, 0, shape='round', frame='trim', glass='door', sill=False, bars=False)
# the yard's wall, its gate; the monks' house
WALL_PTS = [((YARD[0], YARD[1]), (-11.6, YARD[1])), ((-9.6, YARD[1]), (YARD[2], YARD[1])), ((YARD[2], YARD[1]), (YARD[2], YARD[3])),
            ((YARD[2], YARD[3]), (YARD[0], YARD[3])), ((YARD[0], YARD[3]), (YARD[0], CYc + 1.6)), ((YARD[0], CYc - 1.6), (YARD[0], YARD[1]))]
for (x0, y0), (x1, y1) in WALL_PTS:
    L = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / L * 0.22, -(x1 - x0) / L * 0.22
    KC.solid('white', [(x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny)], -0.8, 1.05)
    KC.solid('roof', [(x0 - nx * 1.6, y0 - ny * 1.6), (x1 - nx * 1.6, y1 - ny * 1.6), (x1 + nx * 1.6, y1 + ny * 1.6), (x0 + nx * 1.6, y0 + ny * 1.6)], 1.0, 1.2)
for y in (CYc - 1.6, CYc + 1.6):
    KC.box('white', YARD[0] - 0.4, y - 0.4, YARD[0] + 0.4, y + 0.4, -0.8, 2.4)
    KC.box('roof', YARD[0] - 0.5, y - 0.5, YARD[0] + 0.5, y + 0.5, 2.4, 2.65)
KC.prism_y('roof', CYc - 2.1, CYc + 2.1, [(YARD[0] - 0.55, 2.6), (YARD[0] + 0.55, 2.6), (YARD[0], 3.3)])
HX0, HY0, HX1, HY1 = 6.5, CYc + 6.4, 12.4, CYc + 9.6
KC.box('white', HX0, HY0, HX1, HY1, -0.8, 3.1)
KC.band('plinth', [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)], -0.8, 0.5, 0.12)
KC.hip('roof', HX0 - 1.6, HY0 - 1.7, HX1 + 0.4, HY1 + 0.4, 3.05, 1.9, 0.0)
KC.box('plinth', HX0, HY0 - 1.6, HX1, HY0, -0.6, 0.35)
for k in range(5):
    x = HX0 + 0.2 + (HX1 - HX0 - 0.4) * k / 4
    KC.box('trim', x - 0.1, HY0 - 1.45, x + 0.1, HY0 - 1.25, 0.35, 3.1)
for x in (HX0 + 1.3, HX0 + 3.0, HX1 - 1.3):
    KC.window(x, HY0, 1.0, 0.9, 1.3, 0, -1, frame='trim', glass='glass')
# the stone cross at the cliff's edge
zc = hg(XCX, XCY) - TY
KC.box('stone', XCX - 1.0, XCY - 1.0, XCX + 1.0, XCY + 1.0, zc - 0.5, zc + 0.35)
KC.box('stone', XCX - 0.65, XCY - 0.65, XCX + 0.65, XCY + 0.65, zc + 0.35, zc + 0.8)
KC.box('stone', XCX - 0.26, XCY - 0.2, XCX + 0.26, XCY + 0.2, zc + 0.8, zc + 4.9)
KC.box('stone', XCX - 1.15, XCY - 0.19, XCX + 1.15, XCY + 0.19, zc + 3.35, zc + 3.85)
KC.box('stone', XCX - 0.45, XCY - 0.22, XCX + 0.45, XCY + 0.22, zc + 4.9, zc + 5.05)
# the gatehouse over the monastery's stair, on the clifftop
zg = hg(GX, GY) - TY
ga = math.atan2(TMY, TMX)
KC.solid('stone', rect(GX, GY, ga, -1.6, -1.4, 1.6, 1.4), zg - 0.6, zg + 3.0)
KC.solid('stone', rect(GX, GY, ga, -1.85, -1.65, 1.85, 1.65), zg + 3.0, zg + 3.3)
KC.relief('stone', *loc(GX, GY, ga, 0.0, -1.4), NMX, NMY, -0.3, 0.0, [(-1.1, zg + 3.3), (1.1, zg + 3.3), (1.1, zg + 4.6), (0.0, zg + 5.3), (-1.1, zg + 4.6)])
KC.relief('dark', *loc(GX, GY, ga, 0.0, -1.4), NMX, NMY, -0.35, 0.05, [(-0.4, zg + 3.5), (0.4, zg + 3.5), (0.4, zg + 4.3)] +
          [(0.4 * math.cos(math.pi * k / 6), zg + 4.3 + 0.4 * math.sin(math.pi * k / 6)) for k in range(1, 6)] + [(-0.4, zg + 4.3)])
KC.relief('dark', *loc(GX, GY, ga, 0.0, -1.4), NMX, NMY, -0.1, 0.05, [(-0.65, zg - 0.1), (0.65, zg - 0.1), (0.65, zg + 1.7)] +
          [(0.65 * math.cos(math.pi * k / 6), zg + 1.7 + 0.65 * math.sin(math.pi * k / 6)) for k in range(1, 6)] + [(-0.65, zg + 1.7)])
KC.blob('gold', *loc(GX, GY, ga, 0.0, -1.55), zg + 3.75, 0.26, 1.1)
KC.build({'white': M['ovWhite'], 'trim': M['ovTrim'], 'plinth': M['ovPlinth'], 'roof': M['ovGreen'], 'gold': M['ovGold'], 'glass': M['ovGlass'],
          'dark': M['ovDark'], 'door': M['ovDoor'], 'stone': M['ovStone']}, name='church')
for ob in set(bpy.data.objects) - CHURCH0:
    ob.matrix_world = Matrix.Translation((0.0, 0.0, TY * S)) @ ob.matrix_world
for x, y in ((CXc - 3.0, YF + 2.2), (CXc + 6.0, YF + 3.0), (CXc - 10.0, CYc - 4.0), (YARD[0] - 1.0, CYc), (-9.0, YF + 4.2), (10.0, CYc + 5.6),
             (XCX + 1.4, XCY - 0.6), (XCX - 1.3, XCY + 0.4), (XCX + 0.2, XCY + 1.6), (GX + 2.2, GY - 1.0), (GX - 2.4, GY - 0.4), (-24.0, 11.6),
             (-36.8, 5.0), (13.5, YARD[3] + 1.5), (-10.6, YF + 0.2)):
    SPOTS.append((x, y, hg(x, y)))

# ------------------------------------------------------------------ the cave monastery: overhang, back wall, balcony
ma = math.atan2(TMY, TMX)


def mloc(u, dp):
    return MX + u * TMX - dp * NMX, MY + u * TMY - dp * NMY


front = [mloc(u, 0.9 + 0.35 * math.sin(1.3 * u + 0.5) + 0.15 * math.sin(3.1 * u)) for u in np.linspace(5.0, -5.0, 15)]
K.solid('rock', front + [mloc(-5.0, 3.5), mloc(5.0, 3.5)], LM + 4.1, CAVEROOF + 0.15)
BWX, BWY = mloc(0.0, 3.0)
K.relief('stone', BWX, BWY, NMX, NMY, -0.3, 0.1, [(-1.15, LM - 0.1), (1.15, LM - 0.1), (1.15, LM + 2.3)] +
         [(1.15 * math.cos(math.pi * k / 8), LM + 2.3 + 1.15 * math.sin(math.pi * k / 8)) for k in range(1, 8)] + [(-1.15, LM + 2.3)])
K.relief('dark', BWX, BWY, NMX, NMY, -0.3, 0.16, [(-0.7, LM), (0.7, LM), (0.7, LM + 2.2)] +
         [(0.7 * math.cos(math.pi * k / 8), LM + 2.2 + 0.7 * math.sin(math.pi * k / 8)) for k in range(1, 8)] + [(-0.7, LM + 2.2)])
for u, z in ((-3.2, 1.3), (-2.1, 1.5), (2.2, 1.5), (3.3, 1.2)):
    cx_, cy_ = mloc(u, 3.0)
    K.relief('dark', cx_, cy_, NMX, NMY, -0.3, 0.12, [(-0.3, LM + z), (0.3, LM + z), (0.3, LM + z + 0.6)] +
             [(0.3 * math.cos(math.pi * k / 6), LM + z + 0.6 + 0.3 * math.sin(math.pi * k / 6)) for k in range(1, 6)] + [(-0.3, LM + z + 0.6)])
K.relief('stone', BWX, BWY, NMX, NMY, -0.3, 0.12, [(-0.08, LM + 3.6), (0.08, LM + 3.6), (0.08, LM + 3.95), (-0.08, LM + 3.95)])
K.relief('stone', BWX, BWY, NMX, NMY, -0.3, 0.12, [(-0.06, LM + 3.3), (0.06, LM + 3.3), (0.06, LM + 4.05), (-0.06, LM + 4.05)])
for u0, u1 in ((-4.4, -0.9), (0.9, 4.4)):
    K.solid('stone', [mloc(u0, 0.75), mloc(u1, 0.75), mloc(u1, 1.15), mloc(u0, 1.15)], LM - 0.8, LM + 1.0)
    K.solid('stone', [mloc(u0 - 0.05, 0.7), mloc(u1 + 0.05, 0.7), mloc(u1 + 0.05, 1.2), mloc(u0 - 0.05, 1.2)], LM + 1.0, LM + 1.12)
for u in (-0.9, 0.9):
    K.solid('stone', [mloc(u - 0.25, 0.7), mloc(u + 0.25, 0.7), mloc(u + 0.25, 1.2), mloc(u - 0.25, 1.2)], LM - 0.8, LM + 1.35)
for u in (-3.9, -3.0):
    K.solid('timber', [mloc(u - 0.08, 2.0), mloc(u + 0.08, 2.0), mloc(u + 0.08, 2.16), mloc(u - 0.08, 2.16)], LM, LM + 2.3)
K.solid('timber', [mloc(-4.05, 2.0), mloc(-2.85, 2.0), mloc(-2.85, 2.16), mloc(-4.05, 2.16)], LM + 2.2, LM + 2.36)
K.blob('bell', *mloc(-3.45, 2.08), LM + 1.95, 0.24, 1.2)
SPOTS += [(*mloc(-1.8, 1.8), LM), (*mloc(1.6, 1.5), LM), (*mloc(2.8, 2.2), LM)]

# ------------------------------------------------------------------ caves in the cliff
CAVES = [(-24.0, 'up'), (-8.5, 'low'), (4.5, 'up'), (25.5, 'up'), (-29.0, 'low'), (-15.0, 'up')]
for x, tier in CAVES + [(None, 'up'), (None, 'low')]:
    if x is None:
        y = rng.uniform(4.0, 24.0)
        x0, y0 = east_out(y), y
    else:
        x0, y0 = x, south_out(x)
    gxv, gyv = inward(x0, y0)
    ht = sample(HT, x0 + gxv * 6.0, y0 + gyv * 6.0)
    if ht < 7.0:
        continue
    fl, le = sample(FL, x0, y0), sample(LEDGE, x0 + gxv * 2.0, y0 + gyv * 2.0)
    zb = fl + 0.12 * ht + (le - fl - 0.12 * ht) * rng.uniform(0.12, 0.55) if tier == 'low' else le + (fl + ht - le) * rng.uniform(0.08, 0.5)
    px, py = x0 + gxv * 9.0, y0 + gyv * 9.0
    while hg(px, py) > zb and (px - x0) * gxv + (py - y0) * gyv > -6.0:
        px, py = px - gxv * 0.05, py - gyv * 0.05
    w, h = rng.uniform(0.9, 2.8), rng.uniform(0.8, 2.1)
    ph = rng.uniform(0, 6)
    shape = [(w / 2 * math.cos(t) * (1.0 + 0.12 * math.sin(3 * t + ph)), zb + 0.1 + h * (0.5 + (0.5 if math.sin(t) > 0 else 0.42) * math.sin(t)))
             for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    K.relief('dark', px - gxv * 0.12, py - gyv * 0.12, -gxv, -gyv, -0.5, 0.0, shape)

# ------------------------------------------------------------------ the footbridge over the Răut
bi = min(range(len(RV)), key=lambda i: abs(RV[i][0] + 20.3))
(ax, ay), (bx_, by_) = RV[bi - 1], RV[bi + 1]
tl = math.hypot(bx_ - ax, by_ - ay)
FBX, FBY = RV[bi]
FTX, FTY = (bx_ - ax) / tl, (by_ - ay) / tl
FNX, FNY = -FTY, FTX                                                                          # across the river
half = sample(RHW, FBX, FBY) + 2.6
fz = FP + 0.1
K.side_prism('timber', FBX, FBY, FNX, FNY, 1.7, [(-half, fz - 0.4), (-half + 2.2, 1.75), (half - 2.2, 1.75), (half, fz - 0.4), (half - 2.2, 1.45), (-half + 2.2, 1.45)])
for side in (-1, 1):
    ox, oy = FBX + FTX * 0.8 * side, FBY + FTY * 0.8 * side
    K.side_prism('timber', ox, oy, FNX, FNY, 0.08, [(-half + 0.3, fz + 0.75), (-half + 2.2, 2.65), (half - 2.2, 2.65), (half - 0.3, fz + 0.75),
                                                    (half - 0.3, fz + 0.62), (half - 2.2, 2.52), (-half + 2.2, 2.52), (-half + 0.3, fz + 0.62)])
    for t in np.linspace(-half + 0.4, half - 0.4, 9):
        zt = 1.75 if abs(t) < half - 2.2 else fz + (1.75 - fz) * (half - abs(t)) / 2.2
        K.box('timber', ox + FNX * t - 0.07, oy + FNY * t - 0.07, ox + FNX * t + 0.07, oy + FNY * t + 0.07, -0.3 if abs(t) < half - 2.6 else zt - 0.5, zt + 0.95)
SPOTS += [(FBX + FNX * 0.8, FBY + FNY * 0.8, 1.75), (FBX - FNX * 1.6 + FTX * 0.3, FBY - FNY * 1.6 + FTY * 0.3, 1.75)]

# ------------------------------------------------------------------ Butuceni: houses, summer kitchens, fences, haystacks, orchards


def hip_roof(role, cx, cy, a, u0, v0, u1, v1, z, rise):
    bm = K.bm(role)
    c = [bm.verts.new(PL.p(*loc(cx, cy, a, u, v), z)) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    inset = min(u1 - u0, v1 - v0) / 2
    vm = (v0 + v1) / 2
    r0 = bm.verts.new(PL.p(*loc(cx, cy, a, u0 + inset, vm), z + rise))
    r1 = bm.verts.new(PL.p(*loc(cx, cy, a, u1 - inset, vm), z + rise))
    bm.faces.new((c[0], c[1], r1, r0))
    bm.faces.new((c[2], c[3], r0, r1))
    bm.faces.new((c[1], c[2], r1))
    bm.faces.new((c[3], c[0], r0))
    bm.faces.new((c[3], c[2], c[1], c[0]))


for n_, (cx, cy, a, w, dp, kind, side) in enumerate(HOUSES):
    z0 = min(hg(*p) for p in rect(cx, cy, a, -w / 2, -dp / 2, w / 2, dp / 2))
    wall = 'blueW' if kind < 0.3 else 'lime'
    roof = 'reed' if kind > 0.72 else ('tin' if 0.55 < kind <= 0.72 else 'tile')
    fnx, fny = math.sin(a), -math.cos(a)
    K.solid(wall, rect(cx, cy, a, -w / 2, -dp / 2, w / 2, dp / 2), z0 - 0.4, z0 + 2.9)
    K.solid('plinthB', rect(cx, cy, a, -w / 2 - 0.06, -dp / 2 - 0.06, w / 2 + 0.06, dp / 2 + 0.06), z0 - 0.4, z0 + 0.55)
    K.solid('lime', rect(cx, cy, a, -w / 2 + 0.2, -dp / 2 - 1.7, w / 2 - 0.2, -dp / 2), z0 - 0.3, z0 + 0.42)
    for k in range(5):
        u = -w / 2 + 0.4 + (w - 0.8) * k / 4
        K.solid('blue', rect(*loc(cx, cy, a, u, -dp / 2 - 1.5), a, -0.1, -0.1, 0.1, 0.1), z0 + 0.42, z0 + 2.85)
    hip_roof(roof, cx, cy, a, -w / 2 - 0.45, -dp / 2 - 1.95, w / 2 + 0.45, dp / 2 + 0.45, z0 + 2.85, 2.4 if roof == 'reed' else 1.9)
    for u in (-w / 2 + 1.4, w / 2 - 1.4):
        K.window(*loc(cx, cy, a, u, -dp / 2), z0 + 1.0, 0.95, 1.15, fnx, fny, frame='blue', glass='glass', depth=0.2)
    K.window(*loc(cx, cy, a, 0.0, -dp / 2), z0 + 0.42, 0.95, 2.0, fnx, fny, frame='blue', glass='door', sill=False, bars=False, depth=0.2)
    K.window(*loc(cx, cy, a, w / 2, 0.0), z0 + 1.0, 0.9, 1.1, math.cos(a), math.sin(a), frame='blue', glass='glass', depth=0.2)
    for u in (-w / 4, w / 4):
        K.window(*loc(cx, cy, a, u, dp / 2), z0 + 1.0, 0.9, 1.1, -fnx, -fny, frame='blue', glass='glass', depth=0.2)
    ch = loc(cx, cy, a, w / 4, 0.6)
    K.box('lime', ch[0] - 0.3, ch[1] - 0.3, ch[0] + 0.3, ch[1] + 0.3, z0 + 3.5, z0 + 5.0)
    # the summer kitchen
    kx, ky = loc(cx, cy, a, w / 2 + 2.9, 0.8)
    K.solid('lime', rect(kx, ky, a, -1.5, -1.3, 1.5, 1.3), z0 - 0.4, z0 + 2.3)
    hip_roof('tin' if roof != 'tin' else 'tile', kx, ky, a, -1.8, -1.6, 1.8, 1.6, z0 + 2.25, 1.1)
    K.window(*loc(kx, ky, a, 0.0, -1.3), z0, 0.85, 1.9, fnx, fny, frame='blue', glass='door', sill=False, bars=False, depth=0.2)
    # the fence and gate on the street
    for u0, u1 in ((-w / 2 - 1.2, w / 2 + 1.0), (w / 2 + 3.2, w / 2 + 4.8)):
        K.solid('fence', rect(cx, cy, a, u0, -dp / 2 - 2.15, u1, -dp / 2 - 2.05), z0 - 0.3, z0 + 1.15)
    K.solid('blue', rect(cx, cy, a, w / 2 + 1.0, -dp / 2 - 2.18, w / 2 + 3.2, -dp / 2 - 2.02), z0 - 0.1, z0 + 1.6)
    # a haystack or two, the orchard behind
    if kind > 0.4:
        hx, hy = loc(cx, cy, a, -w / 2 + rng.uniform(0.5, 2.5), dp / 2 + rng.uniform(8.0, 9.5))
        if sample(RVS, hx, hy) < -3.0:
            lathe(f'hay{n_}', M['ovHay'], [(1.3 * S, 0.0), (1.35 * S, 0.9 * S), (1.1 * S, 1.9 * S), (0.6 * S, 2.7 * S), (0.0, 3.0 * S)],
                  PL.p(hx, hy, hg(hx, hy) - 0.1).to_tuple(), segs=20, smooth=True)
    for _ in range(rng.randint(4, 7)):
        u, v = rng.uniform(-w / 2, w / 2 + 5.0), rng.uniform(dp / 2 + 7.8, dp / 2 + 16.0)
        x, y = loc(cx, cy, a, u, v)
        cr = rng.uniform(1.3, 1.9)
        if sample(RVS, x, y) < -cr - 1.5 and PL.r(x, y) < PL.reach - cr - 1.0 and all(math.hypot(x - a2, y - b2) > 0.7 * (cr + r2) for a2, b2, r2 in TREES):
            TREES.append((x, y, cr))
            tree(x, y, cr, 'ovFruit', rng.uniform(1.3, 1.8))
    big = loc(cx, cy, a, -w / 2 - 2.4, rng.uniform(-1.0, 2.0))
    if all(math.hypot(big[0] - a2, big[1] - b2) > 4.0 for a2, b2, r2 in TREES) and PL.r(*big) < PL.reach - 4.0:
        TREES.append((big[0], big[1], 3.0))
        tree(big[0], big[1], rng.uniform(2.6, 3.2), rng.choice(('ovLeaf1', 'ovLeaf3')), rng.uniform(2.8, 3.6))
    for u in (rng.uniform(-w / 2, w / 2), rng.uniform(w / 2, w / 2 + 6.0)):
        x, y = loc(cx, cy, a, u, -dp / 2 - rng.uniform(4.0, 5.6))
        SPOTS.append((x, y, hg(x, y)))
    if n_ % 2 == 0:
        x, y = loc(cx, cy, a, rng.uniform(-w / 2, w / 2), -dp / 2 - 1.2)
        SPOTS.append((x, y, z0 + 0.42))

# the vineyard's rows
t = math.radians(ANG[4])
for q in np.arange(-60.0, 60.0, 2.2):
    for p_ in np.arange(-60.0, 60.0, 0.6):
        x, y = q * math.cos(t) - p_ * math.sin(t), q * math.sin(t) + p_ * math.cos(t)
        if abs(x) < GR - 0.5 and abs(y) < GR - 0.5 and sample(VINEF, x, y) > 0.99 and PL.r(x, y) < PL.reach - 1.2:
            crown('ovVine', x, y, hg(x, y) + 0.75, 0.5, 1.25)

# ------------------------------------------------------------------ trees: willows by the river, scrub at the cliff's foot, groves on the heights, reeds
for s_c in (12.0, 26.0, 47.0, 66.0, 86.0, 101.0, 116.0):
    for _ in range(rng.randint(3, 5)):
        k = min(range(len(RV)), key=lambda i: abs(sum(math.hypot(RV[j + 1][0] - RV[j][0], RV[j + 1][1] - RV[j][1]) for j in range(i)) - s_c - rng.uniform(-4, 4)))
        (ax, ay), (bx_, by_) = RV[max(k - 1, 0)], RV[min(k + 1, len(RV) - 1)]
        L = math.hypot(bx_ - ax, by_ - ay) or 1.0
        nx, ny = -(by_ - ay) / L, (bx_ - ax) / L
        side = rng.choice((-1, 1))
        off = sample(RHW, *RV[k]) + rng.uniform(1.8, 3.4)
        x, y = RV[k][0] + nx * side * off, RV[k][1] + ny * side * off
        cr = rng.uniform(2.0, 2.8)
        if (PL.r(x, y) < PL.reach - cr - 1.0 and sample(RVS, x, y) < -1.4 and sample(D, x, y) < -3.0 and sample(SD, x, y) > 3.5
                and math.hypot(x - FBX, y - FBY) > 4.5 and all(math.hypot(x - a2, y - b2) > 0.6 * (cr + r2) for a2, b2, r2 in TREES)):
            TREES.append((x, y, cr))
            tree(x, y, cr, 'ovWillow', rng.uniform(1.8, 2.6))
for k in range(0, len(RV) - 1, 2):
    if rng.random() < 0.5:
        continue
    (ax, ay), (bx_, by_) = RV[k], RV[k + 1]
    L = math.hypot(bx_ - ax, by_ - ay) or 1.0
    nx, ny = -(by_ - ay) / L, (bx_ - ax) / L
    side = rng.choice((-1, 1))
    for j in range(rng.randint(3, 6)):
        t_ = rng.random()
        off = sample(RHW, ax, ay) - 0.2 + rng.uniform(-0.3, 0.6)
        x, y = ax + (bx_ - ax) * t_ + nx * side * off, ay + (by_ - ay) * t_ + ny * side * off
        if PL.r(x, y) < PL.reach - 1.5 and math.hypot(x - FBX, y - FBY) > 3.5:
            crown('ovReeds', x, y, 0.3, rng.uniform(0.4, 0.65), 1.5)


def scrub_ok(x, y):
    return -4.8 < sample(D, x, y) < -0.4 and sample(HT, x, y) > 5.0 and abs((x - MX) * TMX + (y - MY) * TMY) > 7.5 and sample(TD, x, y) > 2.0


for cx in (-27.0, -14.0, -9.0, 4.0, 9.0, 23.0):
    y0 = south_out(cx)
    grove(cx, y0 - 2.4, 4.0, rng.randint(2, 4), 1.5, 2.4, ('ovLeaf1', 'ovLeaf3', 'ovShrub'), scrub_ok, h=1.2)
for cy in (6.0, 15.0, 24.0):
    x0 = east_out(cy)
    grove(x0 + 2.4, cy, 4.0, rng.randint(2, 3), 1.5, 2.3, ('ovLeaf1', 'ovLeaf3', 'ovShrub'), scrub_ok, h=1.2)
# shrubs clinging to the ledges, in clumps
for _ in range(16):
    if rng.random() < 0.7:
        x = rng.uniform(-30.0, 28.0)
        x0, y0 = x, south_out(x)
    else:
        y0 = rng.uniform(2.0, 26.0)
        x0 = east_out(y0)
    gxv, gyv = inward(x0, y0)
    if sample(HT, x0 + gxv * 6, y0 + gyv * 6) < 6.0 or abs((x0 - MX) * TMX + (y0 - MY) * TMY) < 6.5 or PL.r(x0, y0) > PL.reach - 3.0:
        continue
    dd = sample(W1, x0, y0) + 0.35 * sample(LW, x0, y0)
    for _ in range(rng.randint(3, 6)):
        x, y = x0 + gxv * dd + rng.uniform(-1.4, 1.4) * gyv, y0 + gyv * dd - rng.uniform(-1.4, 1.4) * gxv
        r = rng.uniform(0.45, 0.85)
        crown('ovShrub', x, y, hg(x, y) + 0.3 * r, r, 0.8)
# boulders fallen at the foot
for _ in range(10):
    x = rng.uniform(-28.0, 27.0)
    y0 = south_out(x)
    if abs((x - MX) * TMX + (y0 - MY) * TMY) < 6.0 or sample(HT, x, y0 + 6.0) < 6.0:
        continue
    for _ in range(rng.randint(2, 4)):
        bx2, by2 = x + rng.uniform(-1.5, 1.5), y0 - rng.uniform(0.6, 3.0)
        r = rng.uniform(0.35, 0.8)
        crown('ovBoulder', bx2, by2, hg(bx2, by2) + 0.1, r, 0.65)


def top_ok(x, y):
    return (sample(D, x, y) > 7.0 and sample(TD, x, y) > 2.5 and not (YARD[0] - 2.0 < x < YARD[2] + 2.0 and YARD[1] - 2.0 < y < YARD[3] + 2.0)
            and math.hypot(x - GX, y - GY) > 4.0 and math.hypot(x - XCX, y - XCY) > 4.0)


for cx, cy, rr, n in ((-22.0, 24.0, 6.0, 6), (-12.0, 32.0, 7.0, 7), (18.0, 30.0, 6.0, 5), (24.0, 18.0, 4.0, 3), (-30.0, 16.0, 5.0, 4),
                      (2.0, 30.0, 4.0, 3), (-2.0, 40.0, 5.0, 4), (22.0, 40.0, 4.0, 3)):
    grove(cx, cy, rr, n, 2.0, 3.0, ('ovLeaf1', 'ovLeaf2', 'ovLeaf3'), top_ok)
grove(-10.5, CYc + 8.0, 1.5, 2, 2.2, 2.6, ('ovLeaf1', 'ovLeaf2'), lambda x, y: True)
grove(15.5, YARD[3] - 1.0, 2.0, 2, 2.0, 2.5, ('ovLeaf2',), lambda x, y: sample(TD, x, y) > 2.0)
# the old fortress's footings on the heights
for fx0, fy0, fw, fd, fa in ((-25.0, 30.0, 15.0, 10.0, 0.25), (8.0, 36.0, 9.0, 7.0, -0.2)):
    pts = rect(fx0, fy0, fa, -fw / 2, -fd / 2, fw / 2, fd / 2)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = int(L / 1.6)
        for k in range(n):
            if rng.random() < 0.2:
                continue
            ax, ay = x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n
            bx2, by2 = x0 + (x1 - x0) * (k + 1) / n, y0 + (y1 - y0) * (k + 1) / n
            nx, ny = (y1 - y0) / L * 0.45, -(x1 - x0) / L * 0.45
            zz = hg((ax + bx2) / 2, (ay + by2) / 2)
            K.solid('stone', [(ax - nx, ay - ny), (bx2 - nx, by2 - ny), (bx2 + nx, by2 + ny), (ax + nx, ay + ny)], zz - 0.6, zz + rng.uniform(0.4, 1.6))
# groves in the valley beyond the river and in the fields' corners


def valley_ok(x, y):
    return sample(D, x, y) < -6.0 and sample(RVS, x, y) < -2.5 and sample(SD, x, y) > 4.0 and sample(FIELDF, x, y) < -0.5 and sample(TD, x, y) > 2.0


for cx, cy, rr, n in ((40.0, 10.0, 5.0, 4), (44.0, 22.0, 3.0, 2), (-40.0, -22.0, 4.0, 3), (-44.0, -6.0, 3.0, 2), (30.0, 30.0, 3.0, 2)):
    grove(cx, cy, rr, n, 2.0, 2.8, ('ovLeaf1', 'ovLeaf2', 'ovLeaf3'), valley_ok)

# ------------------------------------------------------------------ people in the fields and the street
for k in range(10):
    x, y, tx, ty = st_at(rng.uniform(8.0, ST_L[-1] - 8.0))
    sd_ = rng.uniform(-1.6, 1.6)
    if PL.r(x - ty * sd_, y + tx * sd_) < PL.reach - 3.0:
        SPOTS.append((x - ty * sd_, y + tx * sd_, hg(x - ty * sd_, y + tx * sd_)))
for x, y in ((-30.0, -38.0), (12.0, -40.0), (-8.0, -36.0)):
    if PL.r(x, y) < PL.reach - 3.0:
        SPOTS.append((x, y, hg(x, y)))
for t_ in TRACKS[0][::3]:
    if rng.random() < 0.5:
        SPOTS.append((t_[0], t_[1], hg(*t_)))
K.people(SPOTS, PL.people_scale(exaggerate=1.5), seed=1905)
for key, blobs in CROWNS.items():
    if blobs:
        blob_cloud(key + 'Crowns', M[key], blobs, subdivisions=2)
K.build({'rock': M['ovRock'], 'stone': M['ovStone'], 'dark': M['ovDark'], 'timber': M['ovTimber'], 'bell': M['ovGold'], 'lime': M['ovLime'],
         'blueW': M['ovBlueW'], 'blue': M['ovBlue'], 'plinthB': M['ovPlinthB'], 'tile': M['ovTile'], 'reed': M['ovReed'], 'tin': M['ovTin'],
         'fence': M['ovFence'], 'glass': M['ovGlass'], 'door': M['ovDoor'], 'trunk': M['ovTrunk']}, name='land')

# laid out with the cliff's face to the south: turned so it faces the camera
R = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in [land] + list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world

render('orheiul-vechi')
