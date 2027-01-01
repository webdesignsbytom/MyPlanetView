# Toledo in the high-quality look (hq.py, parts.py), laid out in metres and drawn big: the old city on its rocky
# hill in the bend of the Tagus, the river deep in its gorge round the front and both sides. At the top the
# Alcazar on its battered platform: the great square block, its four corner towers under coursed slate spires
# with their needles and balls, rows of windows recessed in stone frames with pediments and cornices, the
# portal, string courses and cornice, quoins, slate roofs with dormers, and the arcaded inner courtyard. The
# cathedral: the tall west tower in its stages (blind tracery, tall windows, the belfry with its bells), its
# octagon with flying buttresses and pinnacles, the spire with its three crowns of spikes; the west front's
# three portals in their orders under a crocketed gable, the gallery of niches and the rose; the Mozarabic
# chapel's drum and octagonal dome with its lantern; the stepped nave and aisles with tracery windows,
# buttresses, pinnacles, flying buttresses and balustrades; the south transept's portal and rose; the
# polygonal chevet. Round them the old houses packed close, stepping down the terraced slopes: every
# window and door a real recess in the wall with its frame and sill, glass and glazing bars or shutters set
# back in it, iron grilles on the ground floor, iron balconies, arched doorways; terracotta roofs in tile
# courses with ridge tiles, chimneys; a few patio houses with their galleries; Mudejar brick church towers
# with blind arcades and belfries. The rocky gorge with its ledges and boulders, olive groves on the far
# bank, and the Puente de Alcantara over the Tagus with its gate tower and the far gateway; people.
# The ground is one piece with the base (ground_tile): the river level with the turf top, matte over the edge.
# Run: blender -b --factory-startup -P toledo.py -- toledo-1024.png 1024 toledo.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from mathutils import noise as mnoise

setup(base=False)
S = 0.0175                                            # metres to the tile's units
PL = Plan(S)
K = Kit(PL)
REACH = PL.reach                                      # the base's radius in metres
TURN = math.radians(-7.0)                             # the scene turned on the tile at the end
_ca = math.atan2(-math.cos(math.radians(32.0)), -math.sin(math.radians(32.0))) - TURN
CAMX, CAMY = math.cos(_ca), math.sin(_ca)             # towards the camera, in the plan
rng = random.Random(1085)


def nz(x, y, f, seed):
    return mnoise.noise(Vector((x * f, y * f, seed)))


def seen(nx, ny):
    return nx * CAMX + ny * CAMY > 0.1


# ------------------------------------------------------------------ materials
def stone(name, base, vary, rough=0.82, bump=0.18, cav=0.55, scale=2.5):
    return cavity(material(name, base, rough, vary=vary, vary_scale=1.0 / (scale * S), bump=bump, bump_scale=1.0 / (0.3 * S)), 0.008, cav)


def tiles(name, base, vary, axis):
    m = material(name, base, 0.72, vary=vary, vary_scale=1.0 / (3.0 * S), bump=0.14, bump_scale=1.0 / (0.25 * S))
    return cavity(banded(m, axis, 0.314 / (0.42 * S), strength=0.32), 0.006, 0.6)


def lead(name, base, vary, axis):
    m = material(name, base, 0.5, vary=vary, vary_scale=1.0 / (3.0 * S), metallic=0.25)
    return cavity(banded(m, axis, 0.314 / (0.7 * S), strength=0.25), 0.006, 0.65)


WALLS = [('#e8d8b6', '#dccaa4'), ('#dfc79c', '#d1b88b'), ('#f0e6cf', '#e4d8bd'), ('#d6bb90', '#c8ac80'), ('#ead4a8', '#ddc697'),
         ('#cdb38c', '#bfa57e'), ('#c99a6e', '#b88a60')]
ROOFS = [('#c06640', '#b15b38'), ('#b9603f', '#a75437'), ('#c97a4f', '#b96d46'), ('#a95a3e', '#9a4f37'), ('#cf8458', '#bf774f')]
MATS = {
    'trim': stone('tdTrim', '#f1e9d7', '#e5dcc7', rough=0.7, cav=0.6),
    'brickT': stone('tdBrickT', '#b5694b', '#a55d42', rough=0.8),
    'brickM': cavity(banded(material('tdBrickM', '#bd7552', 0.82, vary='#ab6747', vary_scale=1.0 / (2.0 * S), bump=0.2,
                                     bump_scale=1.0 / (0.2 * S)), 'Z', 0.314 / (0.35 * S), strength=0.22), 0.008, 0.55),
    'rubble': stone('tdRubble', '#c9b08a', '#b59c78', rough=0.9, bump=0.35),
    'glass': material('tdGlass', '#3f5262', 0.35, vary='#4c6274', vary_scale=1.0 / (2.0 * S)),
    'sash': material('tdSash', '#ece7dc', 0.6),
    'shutter': cavity(banded(material('tdShutter', '#6a4a31', 0.66, vary='#5b3f2a', vary_scale=1.0 / (3.0 * S)), 'Z', 0.314 / (0.14 * S), strength=0.35), 0.004, 0.6),
    'shutterG': cavity(banded(material('tdShutterG', '#4a6a4c', 0.62, vary='#41604a', vary_scale=1.0 / (3.0 * S)), 'Z', 0.314 / (0.14 * S), strength=0.35), 0.004, 0.6),
    'door': material('tdDoor', '#5d3d26', 0.62, vary='#4d321f', vary_scale=1.0 / (0.6 * S), bump=0.1, bump_scale=1.0 / (0.1 * S)),
    'iron': material('tdIron', '#463f39', 0.5, metallic=0.45),
    'ridge': stone('tdRidge', '#9f4d31', '#8f452c', rough=0.72),
    'alc': cavity(ashlar('tdAlc', '#dfcca4', '#bba886', '#d3bf96', 1.4, 0.7, S), 0.01, 0.5),
    'alcTrim': stone('tdAlcTrim', '#ede2c8', '#e1d5ba', rough=0.68, cav=0.6),
    'slate': cavity(material('tdSlate', '#56606d', 0.55, vary='#4c5662', vary_scale=1.0 / (3.0 * S), bump=0.14, bump_scale=1.0 / (0.25 * S)), 0.006, 0.65),
    'leadRoll': material('tdLeadRoll', '#8c949b', 0.45, metallic=0.35),
    'cat': cavity(ashlar('tdCat', '#e7dcc4', '#c9bda5', '#ddd1b8', 1.2, 0.6, S), 0.01, 0.5),
    'catTrim': stone('tdCatTrim', '#f2ebdb', '#e7dfcc', rough=0.66, cav=0.6),
    'leadX': lead('tdLeadX', '#8f989e', '#848d93', 'X'),
    'leadY': lead('tdLeadY', '#8f989e', '#848d93', 'Y'),
    'spire': cavity(material('tdSpire', '#59616a', 0.5, vary='#505861', vary_scale=1.0 / (2.0 * S), metallic=0.3), 0.006, 0.65),
    'crown': material('tdCrown', '#7d8792', 0.4, metallic=0.55),
    'gilt': material('tdGilt', '#d7ad52', 0.3, metallic=0.8),
    'bridge': cavity(ashlar('tdBridge', '#cdb791', '#ad9a78', '#c2ac86', 1.1, 0.55, S), 0.01, 0.5),
    'bridgeTrim': stone('tdBridgeTrim', '#dcc8a3', '#d0bb95', rough=0.75),
    'rockB': cavity(material('tdBoulder', '#9a8b75', 0.9, vary='#857763', vary_scale=1.0 / (1.2 * S), bump=0.6, bump_scale=1.0 / (0.25 * S)), 0.01, 0.5),
    'oliveTrunk': material('tdOliveTrunk', '#6e6150', 0.85, vary='#5d5244', vary_scale=1.0 / (0.6 * S)),
    'pave': stone('tdPave', '#d9ccb0', '#cdbfa2', rough=0.8, bump=0.12),
}
for k, (c, v) in enumerate(WALLS):
    MATS[f'w{k}'] = stone(f'tdWall{k}', c, v, rough=0.85, bump=0.14, cav=0.55)
for k, (c, v) in enumerate(ROOFS):
    MATS[f'rx{k}'] = tiles(f'tdTilesX{k}', c, v, 'X')
    MATS[f'ry{k}'] = tiles(f'tdTilesY{k}', c, v, 'Y')
OLIVES = [material(f'tdOlive{k}', c, 0.85, vary=v, vary_scale=1.0 / (1.5 * S), bump=0.35, bump_scale=1.0 / (0.3 * S))
          for k, (c, v) in enumerate((('#7e8c56', '#717f4c'), ('#6d7c4a', '#627042'), ('#8b9762', '#7d8957')))]
GM = [material('tdScrub', '#9c955c', 0.92, vary='#8a8a50', vary_scale=1.0 / (5.0 * S), bump=0.35, bump_scale=1.0 / (0.5 * S)),
      cavity(material('tdRock', '#806f59', 0.9, vary='#665846', vary_scale=1.0 / (1.6 * S), bump=0.8, bump_scale=1.0 / (0.5 * S)), 0.02, 0.65),
      material('tdStreet', '#c2b092', 0.86, vary='#b39f80', vary_scale=1.0 / (2.0 * S), bump=0.2, bump_scale=1.0 / (0.25 * S)),
      material('tdTagus', '#4b7b70', 0.28, vary='#568779', vary_scale=1.0 / (6.0 * S), bump=0.03, bump_scale=1.0 / (1.5 * S)),
      material('tdBank', '#bda477', 0.92, vary='#ae956a', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.4 * S)),
      material('tdPlaza', '#ddd0b5', 0.8, vary='#d1c3a6', vary_scale=1.0 / (2.0 * S), bump=0.12, bump_scale=1.0 / (0.3 * S)),
      cavity(material('tdRockL', '#988564', 0.9, vary='#7f6e52', vary_scale=1.0 / (2.0 * S), bump=0.6, bump_scale=1.0 / (0.5 * S)), 0.02, 0.6)]
SCRUB, ROCK, STREET, WATER, BANK, PLAZA, ROCKL = range(7)

# ------------------------------------------------------------------ the lie of the land
RIVER = [(-100.0, 32.0), (-80.0, 18.0), (-71.0, -2.0), (-66.0, -24.0), (-54.0, -44.0), (-32.0, -59.0), (-2.0, -66.0), (28.0, -62.0),
         (50.0, -50.0), (62.0, -28.0), (67.0, -2.0), (68.0, 24.0), (74.0, 48.0), (92.0, 70.0)]
HW = 5.0                                              # the river's half width
CITYPOLY = RIVER + [(92.0, 140.0), (-100.0, 140.0)]
ZC = 19.5                                             # the cathedral's floor above the river
ZA = 25.0                                             # the Alcazar's platform
PLAZAS = [(-56.5, -46.4, -3.0, 11.0), (-42.0, -8.0, -14.0, -8.6)]
CL = 6.5                                              # the rock cliff's top, metres from the water's edge
PLAT = [(9.0, -14.0), (52.0, -14.0), (52.0, 33.0), (9.0, 33.0)]
BY = -39.0                                            # the bridge's axis (along x)
SHELVES = [(36.5, 49.5, -45.5, -32.5), (62.5, 71.0, -45.5, -32.5)]


def seg_d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - dx * t, py - ay - dy * t)


def river_d(x, y):
    return min(seg_d(x, y, *a, *b) for a, b in zip(RIVER, RIVER[1:]))


def inside(x, y):
    """On the city's side of the river."""
    c = False
    n = len(CITYPOLY)
    for k in range(n):
        (ax, ay), (bx, by) = CITYPOLY[k], CITYPOLY[(k + 1) % n]
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            c = not c
    return c


def in_rect(x, y, r, m=0.0):
    return r[0] - m <= x <= r[1] + m and r[2] - m <= y <= r[3] + m


def rect_w(x, y, r, blend):
    return (sst(0.0, 1.0, (x - r[0] + blend) / blend) * sst(0.0, 1.0, (r[1] + blend - x) / blend)
            * sst(0.0, 1.0, (y - r[2] + blend) / blend) * sst(0.0, 1.0, (r[3] + blend - y) / blend))


def city_top(x, y):
    """The city's plateau, in terraces: highest at the Alcazar, falling north and a little south, flat round the cathedral."""
    p = 17.5 + 7.0 * math.exp(-((x - 30.0) ** 2 + (y - 11.0) ** 2) / 900.0)
    p -= 6.0 * sst(22.0, 78.0, y)
    p += 0.09 * min(y + 10.0, 0.0)
    p += 1.2 * nz(x, y, 0.025, 1.7)
    L = 2.6
    k = p / L
    p = L * (math.floor(k) + sst(0.74, 1.0, k - math.floor(k)))
    p += (ZC - p) * rect_w(x, y, (-56.5, 6.0, -14.0, 19.0), 4.0)
    if in_rect(x, y, (PLAT[0][0], PLAT[1][0], PLAT[0][1], PLAT[2][1])):
        p = min(p, ZA - 0.3)
    return p


def ground_m(x, y):
    """Metres above the river: the gorge, the cliffs with their ledges, the city's terraces, the far bank."""
    r = math.hypot(x, y)
    d = river_d(x, y)
    if d < HW:
        return 0.0
    e = d - HW
    fade = sst(0.0, 1.0, (REACH - 0.5 - r) / 5.5)
    if inside(x, y):
        if e < 2.2:
            h = 0.45 + 0.3 * e
        else:
            top = city_top(x, y)
            hcl = min(9.0 + 1.2 * nz(x, y, 0.04, 2.2), top - 1.0)
            if e < CL:                                 # the rock: strata in ledges, broken up
                t = (e - 2.2) / (CL - 2.2)
                hc = 1.11 + (hcl - 1.11) * (0.75 * sst(0.0, 1.0, t) + 0.25 * t)
                w = math.sin(math.pi * t)
                q = hc + 1.6 * nz(x, y, 0.09, 3.3)
                k = q / 2.3
                led = 2.3 * (math.floor(k) + sst(0.55, 1.0, k - math.floor(k))) - (q - hc)
                h = hc + (led - hc) * 0.85 * w + 1.0 * nz(x, y, 0.3, 5.1) * w
            else:                                      # the slope up to the plateau, in terraces
                e2 = 11.0 + 11.0 * sst(0.0, 1.0, (-12.0 - y) / 20.0)
                f = min(1.0, (e - CL) / (e2 - CL))
                raw = hcl + (top - hcl) * (0.55 * f + 0.45 * sst(0.0, 1.0, f))
                k = raw / 2.2
                q = 2.2 * (math.floor(k) + sst(0.72, 1.0, k - math.floor(k)))
                h = raw + (q - raw) * sst(0.0, 0.12, f) * (1.0 - sst(0.9, 1.0, f))
    else:
        if e < 1.8:
            h = 0.45 + 0.3 * e
        else:
            t = min(1.0, (e - 1.8) / 5.0)
            hc = 0.99 + 3.4 * sst(0.0, 1.0, t) + 1.1 * sst(0.0, 1.0, t) * nz(x, y, 0.05, 7.7)
            w = math.sin(math.pi * min(t, 1.0))
            q = hc + 0.8 * nz(x, y, 0.1, 8.1)
            k = q / 1.8
            led = 1.8 * (math.floor(k) + sst(0.5, 1.0, k - math.floor(k))) - (q - hc)
            h = hc + (led - hc) * 0.7 * w + 0.5 * nz(x, y, 0.25, 9.3) * w
    for sh in SHELVES:
        wgt = rect_w(x, y, sh, 2.5)
        if wgt > 0.0:
            h += (6.3 - h) * wgt
    return max(h, 0.35) * fade


def H(x, y):
    return ground_m(x / S, y / S) * S


def pick(z, nzl, x, y):
    mx, my = x / S, y / S
    d = river_d(mx, my)
    if d < HW:
        return WATER
    e = d - HW
    if any(in_rect(mx, my, p) for p in PLAZAS):
        return PLAZA
    if any(in_rect(mx, my, sh, -0.5) for sh in SHELVES) and nzl > 0.9:
        return STREET
    ins = inside(mx, my)
    if e < (2.2 if ins else 1.8):
        return BANK
    if nzl < 0.8:
        return ROCK if e < CL + 1.0 or not ins else ROCKL
    if ins and e < CL + 0.5:
        return SCRUB
    if ins and e < 9.0 + 11.0 * sst(0.0, 1.0, (-12.0 * S - y) / (20.0 * S)):
        return SCRUB if nzl > 0.97 else ROCKL
    if ins:
        return STREET
    return SCRUB if nzl > 0.9 else ROCKL


land = ground_tile(H, GM, pick, rings=330, segs=960)


# ------------------------------------------------------------------ walls with real openings
def rect(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def at(x, y, nx, ny, u, d=0.0):
    return x - ny * u + nx * d, y + nx * u + ny * d


def tidy(pts):
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) > 1e-5 or abs(p[1] - out[-1][1]) > 1e-5:
            out.append(p)
    if len(out) > 1 and abs(out[0][0] - out[-1][0]) < 1e-5 and abs(out[0][1] - out[-1][1]) < 1e-5:
        out.pop()
    return out


def area(pts):
    return 0.5 * sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))


def head_pts(uc, w, h1, shape, n=10):
    """An opening's head from its left spring (uc - w/2, h1) over to its right."""
    hw = w / 2
    if shape == 'rect':
        return [(uc - hw, h1), (uc + hw, h1)]
    if shape == 'round':
        return [(uc - hw * math.cos(math.pi * k / n), h1 + hw * math.sin(math.pi * k / n)) for k in range(n + 1)]
    if shape == 'seg':
        rise = 0.22 * w
        rr = (hw * hw + rise * rise) / (2 * rise)
        a0 = math.asin(hw / rr)
        return [(uc + rr * math.sin(-a0 + 2 * a0 * k / n), h1 + rise - rr + rr * math.cos(-a0 + 2 * a0 * k / n)) for k in range(n + 1)]
    R = 0.8 * w                                       # a two-centred pointed arch
    cx = uc - hw + R
    ta = math.acos((uc - cx) / R)
    m = n // 2 + 1
    left = [(cx + R * math.cos(math.pi + (ta - math.pi) * k / (m - 1)), h1 + R * math.sin(math.pi + (ta - math.pi) * k / (m - 1))) for k in range(m)]
    return left + [(2 * uc - x, z) for x, z in reversed(left[:-1])]


def lines(o):
    """An opening's lower and upper edges, each from its left to its right."""
    uc, w, h0, h1, shape = o[:5]
    if shape == 'circle':
        r, zc, n = w / 2, (h0 + h1) / 2, 16
        return ([(uc - r * math.cos(math.pi * k / n), zc - r * math.sin(math.pi * k / n)) for k in range(n + 1)],
                [(uc - r * math.cos(math.pi * k / n), zc + r * math.sin(math.pi * k / n)) for k in range(n + 1)])
    return [(uc - w / 2, h0), (uc + w / 2, h0)], head_pts(uc, w, h1, shape)


def top_of(o):
    return max(z for _, z in lines(o)[1])


def outline(o, grow=0.0):
    uc, w, h0, h1, shape = o[:5]
    if shape == 'circle':
        zc, r = (h0 + h1) / 2, w / 2 + grow
        return [(uc + r * math.cos(2 * math.pi * k / 28), zc + r * math.sin(2 * math.pi * k / 28)) for k in range(28)]
    lo, up = lines((uc, w + 2 * grow, h0 - grow, h1 + (grow if shape == 'rect' else 0.0), shape))
    return tidy(lo + up[::-1])


def band_shape(uc, wo, wi, z0, h1, shape, up_o=0.0, up_i=0.0):
    """The U-shaped band between two openings of one shape (an arch's order, a window's frame), open at its foot."""
    outer = head_pts(uc, wo, h1 + up_o, shape)
    inner = head_pts(uc, wi, h1 + up_i, shape)
    return tidy([(uc - wo / 2, z0)] + outer + [(uc + wo / 2, z0), (uc + wi / 2, z0)] + inner[::-1] + [(uc - wi / 2, z0)])


def ring(role, x, y, nx, ny, uc, zc, r0, r1, d0, d1, n=28):
    for k in range(n):
        a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        K.relief(role, x, y, nx, ny, d0, d1, [(uc + r1 * math.cos(a), zc + r1 * math.sin(a)), (uc + r1 * math.cos(b), zc + r1 * math.sin(b)),
                                              (uc + r0 * math.cos(b), zc + r0 * math.sin(b)), (uc + r0 * math.cos(a), zc + r0 * math.sin(a))])


def frame(x, y, nx, ny, o, b, proud, role, sill=True, zbot=None):
    """An opening's surround standing proud of the wall, its inner edge a hair outside the reveal, and its sill."""
    uc, w, h0, h1, shape = o[:5]
    if shape == 'circle':
        ring(role, x, y, nx, ny, uc, (h0 + h1) / 2, w / 2 + 0.02, w / 2 + b, -0.05, proud)
        return
    z0 = h0 if zbot is None else zbot
    K.relief(role, x, y, nx, ny, -0.05, proud, band_shape(uc, w + 2 * b, w + 0.02, z0, h1, shape, b if shape == 'rect' else 0.0, 0.01 if shape == 'rect' else 0.0))
    if sill:
        K.relief(role, x, y, nx, ny, -0.05, proud + 0.13, rect(uc - w / 2 - b - 0.1, h0 - 0.18, uc + w / 2 + b + 0.1, h0 + 0.03))


def bell(x, y, z, r):
    prof = [(0.0, 1.05), (0.4, 1.0), (0.55, 0.75), (0.62, 0.3), (0.95, 0.0), (0.9, -0.05), (0.0, -0.05)]
    lathe(f'bell{len(BELLS)}', M['bronze'], [(a * r * S, b * r * S) for a, b in prof], PL.p(x, y, z), segs=16, smooth=True)
    BELLS.append((x, y))


BELLS = []


def tracery(x, y, nx, ny, bk, uc, wi, h0, h1, shape, lights, role):
    """Mullions dividing a window into lights, each light under its own arch, and an oculus in the head."""
    lw = wi / lights
    for k in range(1, lights):
        u = uc - wi / 2 + lw * k
        K.relief(role, x, y, nx, ny, bk - 0.01, bk + 0.2, rect(u - 0.1, h0 - 0.02, u + 0.1, h1 + 0.02))
    if lights < 2 or shape == 'rect':
        return
    for k in range(lights):
        lc = uc - wi / 2 + lw * (k + 0.5)
        K.relief(role, x, y, nx, ny, bk - 0.01, bk + 0.18, band_shape(lc, lw + 0.04, lw - 0.2, h1 - 0.02, h1, shape))
    apex_i = max(z for _, z in head_pts(uc, wi, h1, shape))
    apex_l = max(z for _, z in head_pts(uc, lw, h1, shape))
    rr = max(0.25, (apex_i - apex_l) * 0.36)
    zc = (apex_i + apex_l) / 2
    ring(role, x, y, nx, ny, uc, zc, rr - 0.13, rr, bk - 0.01, bk + 0.18, n=14)


def fill(x, y, nx, ny, t, o):
    """What stands in an opening, set back in it, and its surround on the wall."""
    uc, w, h0, h1, shape, kind = o[:6]
    opt = o[6] if len(o) > 6 else {}
    R = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    a, b = uc - w / 2, uc + w / 2
    bk = -t
    fr = opt.get('frame', 'trim')
    top = top_of(o)
    if kind in ('win', 'shut', 'reja', 'balc', 'awin'):
        bw = opt.get('b', 0.17)
        frame(x, y, nx, ny, o, bw, opt.get('proud', 0.08), fr, sill=kind != 'balc')
        R('glass', bk - 0.03, bk + 0.03, outline(o, 0.02))
        if kind == 'shut':
            sh = opt.get('shutter', 'shutter')
            R(sh, bk - 0.02, bk + 0.11, rect(a - 0.02, h0 - 0.02, uc - 0.035, h1 + 0.02))
            R(sh, bk - 0.02, bk + 0.11, rect(uc + 0.035, h0 - 0.02, b + 0.02, h1 + 0.02))
        else:
            sash = opt.get('sash', 'sash')
            R(sash, bk - 0.01, bk + 0.1, rect(uc - 0.065, h0 - 0.02, uc + 0.065, h1 + 0.02))
            zm = h0 + 0.64 * (h1 - h0)
            R(sash, bk - 0.01, bk + 0.1, rect(a - 0.02, zm - 0.065, b + 0.02, zm + 0.065))
        if kind == 'reja' or opt.get('reja'):
            for k in range(1, 4):
                u = a + w * k / 4
                R('iron', 0.03, 0.15, rect(u - 0.05, h0 - 0.12, u + 0.05, h1 + 0.12))
            for zz in (h0 + 0.3, h1 - 0.3):
                R('iron', 0.05, 0.17, rect(a - 0.12, zz - 0.05, b + 0.12, zz + 0.05))
        if kind == 'balc':
            R(fr, -0.05, 0.82, rect(a - 0.45, h0 - 0.2, b + 0.45, h0 - 0.03))
            R('iron', 0.7, 0.79, rect(a - 0.42, h0 + 0.86, b + 0.42, h0 + 0.95))
            R('iron', 0.7, 0.79, rect(a - 0.42, h0 - 0.06, b + 0.42, h0 + 0.04))
            n = max(3, int((w + 0.84) / 0.3))
            for k in range(n + 1):
                u = a - 0.4 + (w + 0.8) * k / n
                R('iron', 0.71, 0.78, rect(u - 0.03, h0 - 0.05, u + 0.03, h0 + 0.9))
            for u in (a - 0.39, b + 0.39):
                px, py = at(x, y, nx, ny, u)
                K.side_prism('iron', px, py, nx, ny, 0.06, [(0.0, h0 + 0.86), (0.76, h0 + 0.86), (0.76, h0 + 0.95), (0.0, h0 + 0.95)])
                K.side_prism('iron', px, py, nx, ny, 0.06, [(0.3, h0 - 0.05), (0.38, h0 - 0.05), (0.38, h0 + 0.9), (0.3, h0 + 0.9)])
        hood = opt.get('hood')
        hw = w / 2 + bw + 0.3
        tz = top + (bw if shape == 'rect' else 0.0)
        if hood == 'cornice':
            R(fr, -0.05, opt.get('proud', 0.08) + 0.26, rect(uc - hw, tz + 0.05, uc + hw, tz + 0.32))
            R(fr, -0.05, opt.get('proud', 0.08) + 0.14, rect(uc - hw + 0.12, tz - 0.02, uc + hw - 0.12, tz + 0.08))
        elif hood == 'pediment':
            R(fr, -0.05, opt.get('proud', 0.08) + 0.22, [(uc - hw, tz + 0.05), (uc + hw, tz + 0.05), (uc + hw, tz + 0.22), (uc, tz + 0.22 + hw * 0.42),
                                                          (uc - hw, tz + 0.22)])
    elif kind == 'door':
        frame(x, y, nx, ny, o, opt.get('b', 0.3), opt.get('proud', 0.1), fr, sill=False, zbot=h0 - 0.15)
        dm = opt.get('door', 'door')
        R(dm, bk - 0.03, bk + 0.06, outline(o, 0.02))
        hh = h1 - h0
        for s in (-1, 1):
            u0, u1 = sorted((uc + s * 0.09, uc + s * (w / 2 - 0.12)))
            R(dm, bk - 0.02, bk + 0.12, rect(u0, h0 + 0.22, u1, h0 + 0.45 * hh))
            R(dm, bk - 0.02, bk + 0.12, rect(u0, h0 + 0.55 * hh, u1, h1 - 0.16))
        R(fr, bk - 0.05, 0.3, rect(a - 0.25, h0 - 0.2, b + 0.25, h0 + 0.03))
        if opt.get('hood') == 'pediment':
            hw = w / 2 + 0.6
            R(fr, -0.05, 0.4, [(uc - hw, top + 0.35), (uc + hw, top + 0.35), (uc + hw, top + 0.55), (uc, top + 0.55 + hw * 0.4), (uc - hw, top + 0.55)])
        if opt.get('arms'):
            R(fr, -0.05, 0.25, rect(uc - 0.75, top + 1.25, uc + 0.75, top + 2.75))
            R('gilt', -0.05, 0.36, [(uc - 0.5, top + 2.5), (uc + 0.5, top + 2.5), (uc + 0.5, top + 1.85), (uc, top + 1.4), (uc - 0.5, top + 1.85)])
    elif kind in ('gothic', 'blind'):
        lights = opt.get('lights', 2)
        tr = opt.get('frame', 'catTrim')
        frame(x, y, nx, ny, o, opt.get('b', 0.28), opt.get('proud', 0.16), tr, sill=opt.get('sill', True))
        wi = w - 2 * opt.get('order', 0.26)
        K.relief(tr, x, y, nx, ny, bk - 0.02, -0.45 * t, band_shape(uc, w + 0.04, wi, h0 - 0.02, h1, shape))
        if kind == 'gothic':
            R('glass', bk - 0.03, bk + 0.03, outline(o, 0.02))
        tracery(x, y, nx, ny, bk, uc, wi, h0, h1, shape, lights, tr)
    elif kind == 'rose':
        tr = opt.get('frame', 'catTrim')
        r, zc = w / 2, (h0 + h1) / 2
        ring(tr, x, y, nx, ny, uc, zc, r + 0.02, r + 0.5, -0.05, 0.25, n=36)
        ring(tr, x, y, nx, ny, uc, zc, r - 0.35, r + 0.03, bk - 0.02, -0.4 * t, n=36)
        R('glass', bk - 0.03, bk + 0.03, outline(o, 0.02))
        ring(tr, x, y, nx, ny, uc, zc, r * 0.22, r * 0.34, bk - 0.01, bk + 0.22, n=18)
        n = 12
        for k in range(n):
            ang = 2 * math.pi * k / n
            ca, sa, cb, sb = math.cos(ang), math.sin(ang), -math.sin(ang), math.cos(ang)
            r0, r1, hw = r * 0.33, r - 0.33, 0.08
            R(tr, bk - 0.01, bk + 0.2, [(uc + r0 * ca + hw * cb, zc + r0 * sa + hw * sb), (uc + r1 * ca + hw * cb, zc + r1 * sa + hw * sb),
                                        (uc + r1 * ca - hw * cb, zc + r1 * sa - hw * sb), (uc + r0 * ca - hw * cb, zc + r0 * sa - hw * sb)])
            ring(tr, x, y, nx, ny, uc + r * 0.72 * math.cos(ang + math.pi / n), zc + r * 0.72 * math.sin(ang + math.pi / n), r * 0.1, r * 0.17,
                 bk - 0.01, bk + 0.16, n=10)
    elif kind == 'bell':
        frame(x, y, nx, ny, o, opt.get('b', 0.25), opt.get('proud', 0.12), fr, sill=True)
        px, py = at(x, y, nx, ny, uc, bk + min(0.75, t * 0.5))
        rb = min(0.55, w * 0.34)
        bell(px, py, h1 - 0.25 - 1.05 * rb, rb)
        K.relief('iron', x, y, nx, ny, bk + 0.1, bk + min(1.3, t - 0.1), rect(uc - 0.06, h1 - 0.3, uc + 0.06, h1 - 0.15))
    elif kind == 'arch':
        frame(x, y, nx, ny, o, opt.get('b', 0.2), opt.get('proud', 0.1), fr, sill=False)
        for u in (a, b):
            R(fr, -0.05, 0.22, rect(u - 0.3, h1 - 0.35, u + 0.3, h1 + 0.02))
            R(fr, -0.05, 0.16, rect(u - 0.26, h0 - 0.05, u + 0.26, h0 + 0.35))
        if opt.get('balustrade'):
            p0, p1 = at(x, y, nx, ny, a - 0.05, -0.3), at(x, y, nx, ny, b + 0.05, -0.3)
            K.parapet([p0, p1], h0, h=1.0, spacing=0.32, role=fr)
    elif kind == 'slit':
        frame(x, y, nx, ny, o, opt.get('b', 0.18), opt.get('proud', 0.08), fr, sill=False)
    elif kind == 'portal':
        portal(x, y, nx, ny, t, o, opt)


def portal(x, y, nx, ny, t, o, opt):
    """A doorway in its orders of arches stepping out from the door, set back in the wall; a lintel and tympanum,
    a trumeau; capitals on each order; a crocketed gable over it."""
    uc, w, h0, h1, shape = o[:5]
    R = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    fr = opt.get('frame', 'catTrim')
    n, step = opt.get('orders', 3), opt.get('step', 0.45)
    bk = -t
    a, b = uc - w / 2, uc + w / 2
    lintel = h1 - 0.3
    R('door', bk - 0.03, bk + 0.06, rect(a - 0.02, h0 - 0.02, b + 0.02, lintel))
    for s in (-1, 1):
        u0, u1 = sorted((uc + s * 0.25, uc + s * (w / 2 - 0.15)))
        R('door', bk - 0.02, bk + 0.12, rect(u0, h0 + 0.3, u1, lintel - 0.3))
    R(fr, bk - 0.03, bk + 0.2, rect(a - 0.02, lintel, b + 0.02, lintel + 0.4))
    R(fr, bk - 0.03, bk + 0.08, [(a - 0.02, lintel + 0.35), (b + 0.02, lintel + 0.35)] + head_pts(uc, w + 0.04, h1, shape)[::-1])
    if w > 2.0:
        R(fr, bk - 0.03, bk + 0.32, rect(uc - 0.2, h0 - 0.02, uc + 0.2, lintel))
    R(fr, bk - 0.05, 0.3, rect(a - 0.3, h0 - 0.2, b + 0.3, h0 + 0.03))
    for k in range(1, n + 1):
        wi, wo = w + 2 * step * (k - 1) + (0.02 if k == 1 else 0.0), w + 2 * step * k
        d1 = 0.1 + 0.24 * k
        R(fr, -0.05, d1, band_shape(uc, wo, wi, h0 - 0.1, h1, shape))
        for s in (-1, 1):
            u = uc + s * (w / 2 + step * (k - 0.5))
            R(fr, -0.05, d1 + 0.1, rect(u - step * 0.5 - 0.06, h1 - 0.4, u + step * 0.5 + 0.06, h1 + 0.02))
            R(fr, -0.05, d1 + 0.06, rect(u - step * 0.5 - 0.04, h0 - 0.1, u + step * 0.5 + 0.04, h0 + 0.5))
    gable = opt.get('gable', 0.0)
    if gable:
        wo = w + 2 * step * n
        dg = 0.1 + 0.24 * n
        base = max(z for _, z in head_pts(uc, wo, h1, shape)) - 0.5
        hw = wo / 2 + 0.25
        R(fr, -0.05, dg, [(uc - hw, base), (uc + hw, base), (uc, base + gable)])
        R(fr, -0.05, dg + 0.12, [(uc - hw - 0.2, base - 0.1), (uc, base + gable + 0.3), (uc + hw + 0.2, base - 0.1), (uc + hw - 0.25, base - 0.1),
                                 (uc, base + gable - 0.22), (uc - hw + 0.25, base - 0.1)])
        for f in (0.2, 0.4, 0.6, 0.8):
            for s in (-1, 1):
                u = uc + s * hw * (1 - f)
                px, py = at(x, y, nx, ny, u, dg * 0.8)
                K.blob(fr, px, py, base + gable * f + 0.28, 0.3)
        px, py = at(x, y, nx, ny, uc, dg * 0.8)
        K.blob(fr, px, py, base + gable + 0.55, 0.45, 1.5)


def wall(role, x, y, nx, ny, lo, hi, zb, zt, t, cols):
    """A wall's face from u = lo to hi and zb to zt, a skin t thick in front of the wall's core, pierced right
    through by its openings in columns [(A, B, openings)]: the core shows at the back of each, the reveals between."""
    d0 = -t - 0.05

    def piece(poly):
        poly = tidy(poly)
        if len(poly) >= 3 and abs(area(poly)) > 1e-4:
            K.relief(role, x, y, nx, ny, d0, 0.0, poly)
    cur = lo
    for A, B, ops in sorted(cols, key=lambda c: c[0]):
        A, B = max(A, lo), min(B, hi)
        if A > cur + 1e-4:
            piece(rect(cur, zb, A, zt))
        prev = [(A, zb), (B, zb)]
        for o in sorted(ops, key=lambda o: o[2]):
            lower, upper = lines(o)
            piece([(A, prev[0][1])] + prev + [(B, prev[-1][1]), (B, lower[-1][1])] + lower[::-1] + [(A, lower[0][1])])
            if lower[0][0] > A + 1e-4:
                piece(rect(A, lower[0][1], lower[0][0], upper[0][1]))
            if lower[-1][0] < B - 1e-4:
                piece(rect(lower[-1][0], lower[-1][1], B, upper[-1][1]))
            prev = upper
        piece([(A, prev[0][1])] + prev + [(B, prev[-1][1]), (B, zt), (A, zt)])
        cur = B
    if hi > cur + 1e-4:
        piece(rect(cur, zb, hi, zt))
    for A, B, ops in cols:
        for o in ops:
            fill(x, y, nx, ny, t, o)


def face_of(x0, y0, x1, y1, side):
    return {'S': ((x0 + x1) / 2, y0, 0.0, -1.0, x1 - x0), 'N': ((x0 + x1) / 2, y1, 0.0, 1.0, x1 - x0),
            'W': (x0, (y0 + y1) / 2, -1.0, 0.0, y1 - y0), 'E': (x1, (y0 + y1) / 2, 1.0, 0.0, y1 - y0)}[side]


def skin_range(side, L, skinned, t):
    lo, hi = -L / 2, L / 2
    if side == 'W':
        if 'S' in skinned:
            hi -= t + 0.05
        if 'N' in skinned:
            lo += t + 0.05
    elif side == 'E':
        if 'S' in skinned:
            lo += t + 0.05
        if 'N' in skinned:
            hi -= t + 0.05
    return lo, hi


def block(role, x0, y0, x1, y1, zb, zt, t, sides, core_top=None, ranges=None, core=None):
    """A block of masonry whose skinned sides ({side: columns}) are real walls t thick, pierced by their openings."""
    ins = {s: (t if s in sides else 0.003) for s in 'SWNE'}
    K.box(core or role, x0 + ins['W'], y0 + ins['S'], x1 - ins['E'], y1 - ins['N'], zb, zt - 0.03 if core_top is None else core_top)
    for s, cols in sides.items():
        if cols is None:                              # the core stands back for a wall drawn elsewhere
            continue
        fx, fy, nx, ny, L = face_of(x0, y0, x1, y1, s)
        lo, hi = (ranges or {}).get(s, skin_range(s, L, sides, t))
        wall(role, fx, fy, nx, ny, lo, hi, zb, zt, t, cols)


def poly_block(role, pts, zb, zt, t, faces, open_edges=(), core_top=None):
    """A convex block (pts counter-clockwise) whose edges are walls t thick, pierced by openings {edge: columns}."""
    K.solid(role, offset_outline(pts, -t), zb, zt - 0.03 if core_top is None else core_top)
    n = len(pts)
    for k in range(n):
        if k in open_edges:
            continue
        (ax, ay), (bx, by) = pts[k], pts[(k + 1) % n]
        L = math.hypot(bx - ax, by - ay)
        nx, ny = (by - ay) / L, -(bx - ax) / L
        wall(role, (ax + bx) / 2, (ay + by) / 2, nx, ny, -L / 2, L / 2, zb, zt, t, faces.get(k, []))


def edge_normal(pts, k):
    (ax, ay), (bx, by) = pts[k], pts[(k + 1) % len(pts)]
    L = math.hypot(bx - ax, by - ay)
    return (by - ay) / L, -(bx - ax) / L, L, (ax + bx) / 2, (ay + by) / 2


# ------------------------------------------------------------------ roofs in courses
def loft(role, rings):
    """Closed rings of (x, y, z) points joined into one solid, capped at both ends."""
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(x, y, z)) for x, y, z in r] for r in rings]
    n = len(rings[0])
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[-1])
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))


def beam(role, a, b, w, h):
    """A bar of w x h from a to b (plan metres with z), its h kept upright."""
    A, B = PL.p(*a), PL.p(*b)
    v = B - A
    side = v.cross(Vector((0, 0, 1)))
    if side.length < 1e-9:
        side = Vector((1, 0, 0))
    side.normalize()
    up = side.cross(v).normalized()
    sw, sh = side * (w * S / 2), up * (h * S / 2)
    bm = K.bm(role)
    front = [bm.verts.new(A + p) for p in (-sw - sh, sw - sh, sw + sh, -sw + sh)]
    back = [bm.verts.new(B + p) for p in (-sw - sh, sw - sh, sw + sh, -sw + sh)]
    add_prism(bm, front, back)


def gable(role, x0, y0, x1, y1, ze, along, pitch=24.0, ov=0.45, ovg=0.3, th=0.22, course=0.9, lip=0.09, wall_role=None, ridge='ridge'):
    """A pitched roof: a shell of tiles in courses, each course's foot standing proud, over a rectangle whose walls
    stop at ze; the gable ends' walls (wall_role) under it and ridge tiles along its top."""
    tp = math.tan(math.radians(pitch))
    if along == 'x':
        p0, p1, a0, a1 = y0, y1, x0, x1
    else:
        p0, p1, a0, a1 = x0, x1, y0, y1
    m, half = (p0 + p1) / 2, (p1 - p0) / 2
    zu = ze - 0.05
    z_eu, z_ru = zu - ov * tp, zu + half * tp
    n = max(2, round((half + ov) / course))
    top = coursed_profile(p0 - ov, p1 + ov, z_eu + th, m, z_ru + th, n, lip)
    shell = top + [(p1 + ov, z_eu), (m, z_ru), (p0 - ov, z_eu)]
    prism = K.prism_x if along == 'x' else K.prism_y
    prism(role, a0 - ovg, a1 + ovg, shell)
    if wall_role:
        prism(wall_role, a0 + 0.02, a1 - 0.02, [(p0, ze - 0.12), (p1, ze - 0.12), (p1, zu + 0.08), (m, z_ru + 0.08), (p0, zu + 0.08)])
    if ridge:
        zt = z_ru + th
        prism(ridge, a0 - ovg - 0.05, a1 + ovg + 0.05, [(m - 0.22, zt - 0.12), (m + 0.22, zt - 0.12), (m + 0.13, zt + 0.15), (m - 0.13, zt + 0.15)])
    return z_ru + th


def coursed_hip(role, x0, y0, x1, y1, ze, pitch=26.0, ov=0.45, course=0.9, lip=0.09, ridge='ridge', apex=None):
    """A hipped roof (a pyramid on a square) laid in courses, each course a ring standing proud of the one above, with
    ridge tiles up its hips and along its ridge. Returns the ridge's height."""
    tp = math.tan(math.radians(pitch))
    X0, Y0, X1, Y1 = x0 - ov, y0 - ov, x1 + ov, y1 + ov
    hmin = min(X1 - X0, Y1 - Y0) / 2
    z_e = ze - 0.05 - ov * tp
    n = max(2, round(hmin / course))
    for k in range(n):
        i0, i1 = hmin * k / n, min(hmin * (k + 1) / n, hmin - 0.03)
        z0, z1 = z_e + i0 * tp, z_e + i1 * tp

        def rr(i, z):
            return [(X0 + i, Y0 + i, z), (X1 - i, Y0 + i, z), (X1 - i, Y1 - i, z), (X0 + i, Y1 - i, z)]
        loft(role, [rr(i0, z0 - 0.04), rr(i0, z0 + lip), rr(i1, z1)])
    zr = z_e + (hmin - 0.03) * tp
    if ridge:
        cx0, cy0, cx1, cy1 = X0 + hmin, Y0 + hmin, X1 - hmin, Y1 - hmin
        for (ex, ey), (rx, ry) in (((X0, Y0), (cx0, cy0)), ((X1, Y0), (cx1, cy0)), ((X1, Y1), (cx1, cy1)), ((X0, Y1), (cx0, cy1))):
            beam(ridge, (ex, ey, z_e + lip + 0.06), (rx, ry, zr + 0.08), 0.32, 0.22)
        if abs(cx1 - cx0) + abs(cy1 - cy0) > 0.1:
            beam(ridge, (cx0, cy0, zr + 0.08), (cx1, cy1, zr + 0.08), 0.36, 0.24)
    return zr


def coursed_spire(role, cx, cy, z0, half, h, n=9, lip=0.12, flare=1.35, rolls='leadRoll', sides=4, rot=0.0):
    """A pointed roof on a square or polygon, in courses of slates, its eaves flared out (bell-cast), lead rolls
    up its edges. Returns its tip."""
    def ringp(rad, z):
        return [(cx + rad * math.cos(rot + 2 * math.pi * k / sides), cy + rad * math.sin(rot + 2 * math.pi * k / sides), z) for k in range(sides)]
    rad0 = half / math.cos(math.pi / sides)
    zs = [z0 + h * (k / n) ** flare for k in range(n + 1)]
    rs = [max(0.06, rad0 * (1 - k / n)) for k in range(n + 1)]
    for k in range(n):
        loft(role, [ringp(rs[k], zs[k] - 0.04), ringp(rs[k], zs[k] + lip), ringp(rs[k + 1], zs[k + 1])])
    if rolls:
        for j in range(sides):
            a = rot + 2 * math.pi * j / sides
            pts = [(cx + (rs[k] + 0.06) * math.cos(a), cy + (rs[k] + 0.06) * math.sin(a), zs[k] + lip + 0.04) for k in range(n)]
            for p, q in zip(pts, pts[1:]):
                beam(rolls, p, q, 0.2, 0.16)
    return z0 + h


# ------------------------------------------------------------------ the houses
SH = 3.15


def house_cols(fx, fy, nx, ny, lo, hi, zb, zt, side, hr, sh_role):
    L = hi - lo
    n = max(1, int((L - 0.6) / 2.55))
    ucs = [lo + L * (i + 0.5) / n for i in range(n)]
    gcol = [ground_m(*at(fx, fy, nx, ny, u, 0.8)) for u in ucs]
    f0 = max(gcol)
    door_i = hr.randrange(n) if (side == 'S' or hr.random() < 0.35) else -1
    cols = []
    for i, uc in enumerate(ucs):
        g = gcol[i]
        ops = []
        if f0 - g > 2.9:
            ops.append((uc, 0.85, g + 0.6, g + 1.45, 'rect', 'reja'))
        if i == door_i and f0 - g < 0.8 and f0 + 3.0 < zt - 0.4:
            shape = 'round' if hr.random() < 0.45 else 'rect'
            ops.append((uc, 1.5, max(g, zb + 0.2) + 0.03, f0 + (2.05 if shape == 'round' else 2.6), shape, 'door', {'frame': 'trim' if hr.random() < 0.6 else 'brickT'}))
        elif f0 + 2.6 < zt - 0.4:
            ops.append((uc, 1.1, f0 + 1.0, f0 + 2.45, 'rect', 'reja'))
        k = 1
        while f0 + k * SH + 2.6 < zt - 0.45:
            z = f0 + k * SH
            r_ = hr.random()
            if side == 'S' and r_ < 0.28:
                ops.append((uc, 1.2, z + 0.15, z + 2.5, 'rect', 'balc', {'shutter': sh_role}))
            elif r_ < 0.62:
                ops.append((uc, 1.2, z + 0.8, z + 2.45, 'rect', 'win'))
            else:
                ops.append((uc, 1.2, z + 0.8, z + 2.45, 'rect', 'shut', {'shutter': sh_role}))
            k += 1
        cols.append((uc - 0.95, uc + 0.95, ops))
    return cols


def footing(x0, y0, x1, y1):
    hs = [ground_m(x, y) for x in (x0, (x0 + x1) / 2, x1) for y in (y0, (y0 + y1) / 2, y1)]
    return min(hs), max(hs)


def house(x0, y0, x1, y1, nst, tone, rt, roof_kind, seed, chimney=True):
    hr = random.Random(seed)
    glo, ghi = footing(x0, y0, x1, y1)
    zb, zt = glo - 0.5, ghi + nst * SH + 0.55
    t = 0.5
    role = f'w{tone}'
    sh_role = 'shutterG' if hr.random() < 0.4 else 'shutter'
    sides = {}
    for s in ('S', 'W'):
        fx, fy, nx, ny, L = face_of(x0, y0, x1, y1, s)
        lo, hi = skin_range(s, L, ('S', 'W'), t)
        sides[s] = house_cols(fx, fy, nx, ny, lo + 0.25, hi - 0.25, zb, zt, s, hr, sh_role)
    block(role, x0, y0, x1, y1, zb, zt, t, sides)
    ol = [(x0 + 0.05, y0 + 0.05), (x1 - 0.05, y0 + 0.05), (x1 - 0.05, y1 - 0.05), (x0 + 0.05, y1 - 0.05)]
    K.band('brickT', ol, zt - 0.5, zt - 0.27, 0.2)
    K.band('brickT', ol, zt - 0.28, zt + 0.03, 0.36)
    w, d = x1 - x0, y1 - y0
    if roof_kind == 'hip':
        zr = coursed_hip(f'rx{rt}', x0, y0, x1, y1, zt, pitch=25.0)
        rx, ry = (x0 + x1) / 2, (y0 + y1) / 2 + d * 0.15
    else:
        along = 'x' if w >= d else 'y'
        zr = gable(f'r{along}{rt}', x0, y0, x1, y1, zt, along, wall_role=role)
        rx, ry = ((x0 + x1) / 2 + hr.uniform(-w * 0.25, w * 0.25), (y0 + y1) / 2 + 1.0) if along == 'x' else ((x0 + x1) / 2 + 1.0, (y0 + y1) / 2 + hr.uniform(-d * 0.25, d * 0.25))
    if chimney and hr.random() < 0.4:
        K.chimney(rx, ry, zr - 1.4, 2.4, w=0.8, role=role, cap='brickT')
    return zt


# ------------------------------------------------------------------ the cathedral
CY = 4.0
XW, XE = -46.0, -8.0                                  # the west front's plane and the chevet's start
Y_OUT, Y_IN, Y_NAVE = CY - 12.5, CY - 9.0, CY - 5.0
CO, CI, CN = ZC + 10.0, ZC + 15.5, ZC + 24.0          # the outer aisles', inner aisles' and nave's wall tops
CT = 0.9
BAYS_W = [-41.5, -35.33, -29.17, -23.0]
BAYS_E = [-17.0, -12.5, -8.0]


def gothic_cols(bounds, w, h0, h1, kind='gothic', lights=2, extra=None):
    cols = []
    for u0, u1 in zip(bounds, bounds[1:]):
        uc = (u0 + u1) / 2
        o = (uc, w, h0, h1, 'pointed', kind, dict({'lights': lights}, **(extra or {})))
        cols.append((uc - w / 2 - 0.05, uc + w / 2 + 0.05, [o]))
    return cols


# the south outer aisle, either side of the transept, its windows between buttresses
for xs in (BAYS_W, BAYS_E):
    x0, x1 = xs[0] - (0.1 if xs is BAYS_W else 0.0), xs[-1]
    cx = (x0 + x1) / 2
    cols = gothic_cols([x - cx for x in xs], 2.3 if xs is BAYS_W else 1.9, ZC + 3.2, ZC + 6.8)
    block('cat', x0, Y_OUT, x1, Y_IN + 0.3, ZC - 0.6, CO, CT, {'S': cols}, ranges={'S': (x0 - cx, x1 - cx)})
    # the outer aisle's lean-to roof
    K.prism_x('leadX', x0, x1, [(Y_IN + 0.25, ZC + 12.95), (Y_OUT - 0.5, ZC + 9.825), (Y_OUT - 0.5, ZC + 9.575), (Y_IN + 0.25, ZC + 12.7)])
for x in BAYS_W[1:-1] + BAYS_E[1:]:
    K.buttress(x, Y_OUT, 0.0, -1.0, 1.3, 2.1, CO - 0.3, steps=2, role='cat', z0=ZC - 0.5)
    K.pinnacle(x, Y_OUT - 1.0, CO - 1.3, 5.2, 1.0, shaft='cat', top='catTrim', crockets='catTrim')
    # two flights of flying buttresses over the aisles to the clerestory, a pinnacled pier between them
    K.flying_buttress(x, Y_OUT - 0.6, CO + 1.0, x, Y_IN - 0.3, CI - 1.0, w=0.6, thick=0.7, drop=1.8, role='cat')
    K.box('cat', x - 0.5, Y_IN - 0.7, x + 0.5, Y_IN + 0.5, CI - 1.5, CI + 2.2)
    K.pinnacle(x, Y_IN - 0.1, CI + 2.1, 4.2, 0.9, shaft='cat', top='catTrim', crockets='catTrim')
    K.flying_buttress(x, Y_IN + 0.3, CI + 2.0, x, Y_NAVE - 0.1, CN - 2.8, w=0.6, thick=0.7, drop=1.8, role='cat')
    K.pinnacle(x, Y_NAVE - 0.5, CN - 0.4, 4.6, 0.9, shaft='cat', top='catTrim', crockets='catTrim')

# the south inner aisle above the outer roof, its oculi
for xs in (BAYS_W, BAYS_E):
    x0, x1 = (XW if xs is BAYS_W else xs[0]), xs[-1]
    cx = (x0 + x1) / 2
    cols = []
    for u0, u1 in zip(xs, xs[1:]):
        uc = (u0 + u1) / 2 - cx
        cols.append((uc - 0.9, uc + 0.9, [(uc, 1.4, ZC + 13.4, ZC + 14.8, 'circle', 'rose', {'frame': 'catTrim'})]))
    K.box('cat', x0, Y_IN + 0.003, x1, Y_NAVE + 0.3, ZC - 0.6, ZC + 12.0)
    block('cat', x0, Y_IN, x1, Y_NAVE + 0.3, ZC + 12.0, CI, CT, {'S': cols}, ranges={'S': (x0 - cx, x1 - cx)}, core_top=CI - 0.03)
    K.prism_x('leadX', x0, x1, [(Y_NAVE + 0.25, ZC + 18.15), (Y_IN - 0.5, ZC + 15.41), (Y_IN - 0.5, ZC + 15.16), (Y_NAVE + 0.25, ZC + 17.9)])
# the clerestory: tall tracery windows over the inner aisle's roof
for xs in (BAYS_W, BAYS_E):
    x0, x1 = (XW if xs is BAYS_W else xs[0]), xs[-1]
    cx = (x0 + x1) / 2
    cols = gothic_cols([x - cx for x in xs], 2.6 if xs is BAYS_W else 2.2, ZC + 18.7, ZC + 21.3)
    K.box('cat', x0, Y_NAVE + 0.003, x1, CY + 5.0, ZC - 0.6, ZC + 17.4)
    block('cat', x0, Y_NAVE, x1, CY + 5.0, ZC + 17.4, CN, CT, {'S': cols}, ranges={'S': (x0 - cx, x1 - cx)})
    K.parapet([(x0 + 0.2, Y_NAVE - 0.3), (x1 - 0.2, Y_NAVE - 0.3)], CN - 0.05, h=1.1, spacing=0.85, role='catTrim')
    K.box('catTrim', x0, Y_NAVE - 0.55, x1, Y_NAVE + 0.4, CN - 0.45, CN - 0.02)
# the north side: aisles and nave as plain masses (the camera sees their roofs)
K.box('cat', XW, CY + 5.0, XE, CY + 9.0, ZC - 0.6, CI)
K.box('cat', -41.5, CY + 9.0, XE, CY + 12.5, ZC - 0.6, CO)
K.box('cat', XW, CY + 4.9, XE, CY + 5.1, CI - 0.1, CN - 0.03)
K.prism_x('leadX', -41.5, XE, [(CY + 8.75, ZC + 12.95), (CY + 13.0, ZC + 9.825), (CY + 13.0, ZC + 9.575), (CY + 8.75, ZC + 12.7)])
K.prism_x('leadX', XW, XE, [(CY + 4.75, ZC + 18.15), (CY + 9.5, ZC + 15.41), (CY + 9.5, ZC + 15.16), (CY + 4.75, ZC + 17.9)])
# the nave's roof, behind its balustrade
NAVE_RIDGE = gable('leadX', XW - 0.3, Y_NAVE, XE + 0.6, CY + 5.0, CN - 0.25, 'x', pitch=24.0, ov=-0.45, ovg=0.0, th=0.25, course=1.4, lip=0.06,
                   ridge='catTrim')

# the south transept: its front with the portal of the Lions, a gallery of niches and a rose, under its gable
TX0, TX1 = -23.0, -17.0
cols = [(-1.35, 1.35, [(0.0, 2.6, ZC + 0.05, ZC + 5.0, 'pointed', 'portal', {'orders': 2, 'gable': 2.4}),
                       (0.0, 3.8, ZC + 15.9, ZC + 19.7, 'circle', 'rose', {})])]
for u in (-1.9, 0.0, 1.9):
    if u:
        cols.append((u - 0.5, u + 0.5, [(u, 0.85, ZC + 11.2, ZC + 12.9, 'pointed', 'blind', {'lights': 1, 'order': 0.14, 'b': 0.16, 'sill': False})]))
    else:
        cols[0][2].insert(1, (u, 0.85, ZC + 11.2, ZC + 12.9, 'pointed', 'blind', {'lights': 1, 'order': 0.14, 'b': 0.16, 'sill': False}))
block('cat', TX0, Y_OUT, TX1, CY + 12.5, ZC - 0.6, CN, CT, {'S': cols})
K.string_course('catTrim', [(TX0, Y_OUT), (TX1, Y_OUT), (TX1, CY + 12.5), (TX0, CY + 12.5)], ZC + 10.2, out=0.3, h=0.4)
K.string_course('catTrim', [(TX0, Y_OUT), (TX1, Y_OUT), (TX1, CY + 12.5), (TX0, CY + 12.5)], ZC + 14.3, out=0.3, h=0.4)
gable('leadY', TX0, Y_OUT, TX1, CY + 12.5, CN, 'y', pitch=36.0, ov=0.25, ovg=0.25, th=0.25, course=1.2, lip=0.06, wall_role='cat', ridge='catTrim')
for x in (TX0, TX1):
    K.buttress(x, Y_OUT, 0.0, -1.0, 1.2, 1.6, CN - 2.0, steps=3, role='cat', z0=ZC - 0.5)
    K.pinnacle(x, Y_OUT - 0.5, CN - 3.0, 6.5, 1.1, shaft='cat', top='catTrim', crockets='catTrim')

# the chevet: three polygonal storeys round the east end, as the aisles and the nave
def half_poly(r, sides=5, chord=-0.6):
    pts = [(XE + chord, CY - r)]
    for j in range(sides + 1):
        a = -math.pi / 2 + math.pi * j / sides
        pts.append((XE + r * math.cos(a), CY + r * math.sin(a)))
    pts.append((XE + chord, CY + r))
    return pts


for r, zt, zlow, kind in ((12.5, CO, ZC - 0.6, 'gothic'), (9.0, CI, ZC + 12.0, 'rose'), (5.0, CN, ZC + 17.4, 'gothic')):
    pts = half_poly(r)
    faces = {}
    for k in range(1, len(pts) - 2):
        nx, ny, L, mx, my = edge_normal(pts, k)
        if not seen(nx, ny):
            continue
        if kind == 'rose':
            faces[k] = [(-0.9, 0.9, [(0.0, 1.4, ZC + 13.4, ZC + 14.8, 'circle', 'rose', {})])]
        elif r > 10:
            faces[k] = [(-1.0, 1.0, [(0.0, 1.8, ZC + 3.2, ZC + 6.8, 'pointed', 'gothic', {'lights': 2})])]
        else:
            faces[k] = [(-0.9, 0.9, [(0.0, 1.6, ZC + 18.7, ZC + 21.3, 'pointed', 'gothic', {'lights': 2})])]
    if zlow > ZC:
        K.solid('cat', offset_outline(pts, -0.2), ZC - 0.6, zlow + 0.02)
    poly_block('cat', pts, zlow, zt, CT, faces, open_edges=(len(pts) - 1,))
    if r > 10:
        for j in range(1, 5):
            a = -math.pi / 2 + math.pi * j / 5
            ca, sa = math.cos(a), math.sin(a)
            if ca * CAMX + sa * CAMY > -0.3:
                K.buttress(XE + r * ca, CY + r * sa, ca, sa, 1.2, 1.9, CO - 0.3, steps=2, role='cat', z0=ZC - 0.5)
                K.pinnacle(XE + (r + 0.9) * ca, CY + (r + 0.9) * sa, CO - 1.3, 5.0, 1.0, shaft='cat', top='catTrim', crockets='catTrim')
# the chevet's roofs: lean-to rings over the ambulatories, the apse's half cone in courses
for r_in, z_in, r_out, z_out in ((9.0, ZC + 12.95, 13.0, ZC + 9.825), (5.0, ZC + 18.15, 9.5, ZC + 15.41)):
    for j in range(5):
        a0, a1 = -math.pi / 2 + math.pi * j / 5, -math.pi / 2 + math.pi * (j + 1) / 5

        def q(a, r, z):
            return (XE + r * math.cos(a), CY + r * math.sin(a), z)
        loft('leadX', [[q(a0, r_in - 0.05, z_in), q(a0, r_out, z_out), q(a0, r_out, z_out - 0.25), q(a0, r_in - 0.05, z_in - 0.25)],
                       [q(a1, r_in - 0.05, z_in), q(a1, r_out, z_out), q(a1, r_out, z_out - 0.25), q(a1, r_in - 0.05, z_in - 0.25)]])
apex = (XE, CY, NAVE_RIDGE)
eave = [(XE - 0.4, CY - 4.6)] + [(XE + 4.6 * math.cos(-math.pi / 2 + math.pi * j / 5), CY + 4.6 * math.sin(-math.pi / 2 + math.pi * j / 5)) for j in range(6)] + [(XE - 0.4, CY + 4.6)]
ze = CN - 0.05
nc = 5
for k in range(nc):
    f0, f1 = k / nc, min((k + 1) / nc, 0.97)
    rr = lambda f, dz: [(px + (apex[0] - px) * f, py + (apex[1] - py) * f, ze + (apex[2] - ze) * f + dz) for px, py in eave]
    loft('leadX', [rr(f0, -0.04), rr(f0, 0.07), rr(f1, 0.0)])

# the west front between the tower and the Mozarabic chapel: three portals, a gallery of niches, the rose
WF = (XW - 0.6, CY - 7.2, XW + 2.0, CY + 7.2)
cols = [(-1.4, 1.4, [(0.0, 2.6, ZC + 0.05, ZC + 5.6, 'pointed', 'portal', {'orders': 3, 'gable': 3.4}), (0.0, 4.8, ZC + 16.4, ZC + 21.2, 'circle', 'rose', {})])]
for u in (-5.0, 5.0):
    cols.append((u - 0.95, u + 0.95, [(u, 1.8, ZC + 0.05, ZC + 4.4, 'pointed', 'portal', {'orders': 2, 'step': 0.4})]))
for k in range(9):
    u = -6.0 + 1.5 * k
    if abs(u) < 1.6:
        continue
    for c in cols:
        if c[0] <= u <= c[1]:
            break
    else:
        cols.append((u - 0.5, u + 0.5, [(u, 0.85, ZC + 13.0, ZC + 14.6, 'pointed', 'blind', {'lights': 1, 'order': 0.14, 'b': 0.14, 'sill': False})]))
cols[0][2].insert(1, (0.0, 0.85, ZC + 13.0, ZC + 14.6, 'pointed', 'blind', {'lights': 1, 'order': 0.14, 'b': 0.14, 'sill': False}))
for u in (-1.5, 1.5):
    cols.append((u - 0.5, u + 0.5, [(u, 0.85, ZC + 13.0, ZC + 14.6, 'pointed', 'blind', {'lights': 1, 'order': 0.14, 'b': 0.14, 'sill': False})]))
block('cat', *WF, ZC - 0.6, ZC + 26.5, CT, {'W': cols}, ranges={'W': (-7.2, 7.2)})
WFO = [(WF[0], WF[1]), (WF[2], WF[1]), (WF[2], WF[3]), (WF[0], WF[3])]
for z in (ZC + 12.3, ZC + 15.6):
    K.string_course('catTrim', WFO, z, out=0.3, h=0.4)
K.cornice('catTrim', WFO, ZC + 26.5, out=0.6, h=0.9)
K.parapet([(WF[0] - 0.1, WF[1] + 0.3), (WF[0] - 0.1, WF[3] - 0.3)], ZC + 26.5, h=1.2, spacing=0.8, role='catTrim')
for yy in (WF[1] + 0.6, CY, WF[3] - 0.6):
    K.pinnacle(WF[0] + 0.3, yy, ZC + 26.4, 5.0, 1.0, shaft='cat', top='catTrim', crockets='catTrim')

# the Mozarabic chapel at the south-west corner: its block, the drum and the octagonal dome with its lantern
MC = (-50.5, CY - 16.0, -41.5, CY - 7.0)
mcx, mcy = (MC[0] + MC[2]) / 2, (MC[1] + MC[3]) / 2
cols_s = [(u - 0.9, u + 0.9, [(u, 1.5, ZC + 5.0, ZC + 8.2, 'round', 'gothic', {'lights': 1, 'order': 0.2})]) for u in (-2.2, 2.2)]
cols_w = [(u - 0.9, u + 0.9, [(u, 1.5, ZC + 5.0, ZC + 8.2, 'round', 'gothic', {'lights': 1, 'order': 0.2})]) for u in (-2.2, 2.2)]
block('cat', *MC, ZC - 0.6, ZC + 13.0, CT, {'S': cols_s, 'W': cols_w})
MCO = [(MC[0], MC[1]), (MC[2], MC[1]), (MC[2], MC[3]), (MC[0], MC[3])]
K.band('catTrim', offset_outline(MCO, -0.05), ZC - 0.3, ZC + 1.0, 0.35)
K.string_course('catTrim', MCO, ZC + 4.4, out=0.25, h=0.35)
K.cornice('catTrim', MCO, ZC + 13.0, out=0.6, h=0.9)
K.box('cat', MC[0] + 0.4, MC[1] + 0.4, MC[2] - 0.4, MC[3] - 0.4, ZC + 12.9, ZC + 13.6)
ROT8 = math.pi / 8
octo = [(mcx + 4.2 * math.cos(ROT8 + math.pi / 4 * k), mcy + 4.2 * math.sin(ROT8 + math.pi / 4 * k)) for k in range(8)]
faces = {}
for k in range(8):
    nx, ny, L, mx, my = edge_normal(octo, k)
    if seen(nx, ny):
        faces[k] = [(-0.65, 0.65, [(0.0, 1.0, ZC + 14.3, ZC + 16.1, 'round', 'gothic', {'lights': 1, 'order': 0.12, 'b': 0.18})])]
poly_block('cat', octo, ZC + 13.4, ZC + 17.6, 0.55, faces)
for k in range(8):
    px, py = octo[k]
    ca, sa = math.cos(ROT8 + math.pi / 4 * k), math.sin(ROT8 + math.pi / 4 * k)
    K.relief('catTrim', px, py, ca, sa, -0.3, 0.25, rect(-0.35, ZC + 13.4, 0.35, ZC + 17.5))
K.band('catTrim', octo, ZC + 17.4, ZC + 17.9, 0.45)
DR = 4.3
prof = [(DR * math.cos(t_ * math.pi / 2) ** 0.8 + 0.0, 4.6 * math.sin(t_ * math.pi / 2)) for t_ in [k / 8 for k in range(9)]]
prof = [(max(r_, 0.85), z_) for r_, z_ in prof]
lathe('mozDome', MATS['slate'], [(r_ * S, z_ * S) for r_, z_ in prof], (0, 0, 0), segs=8,
      matrix=Matrix.Translation(PL.p(mcx, mcy, ZC + 17.85)) @ Matrix.Rotation(ROT8, 4, 'Z'))
for k in range(8):
    a = ROT8 + math.pi / 4 * k
    pts = [(mcx + (r_ + 0.08) * math.cos(a), mcy + (r_ + 0.08) * math.sin(a), ZC + 17.85 + z_ + 0.05) for r_, z_ in prof]
    for p, q_ in zip(pts, pts[1:]):
        beam('leadRoll', p, q_, 0.22, 0.18)
LZ = ZC + 17.85 + prof[-1][1] - 0.1
for k in range(8):
    a = ROT8 + math.pi / 4 * k
    K.box('catTrim', mcx + 0.75 * math.cos(a) - 0.13, mcy + 0.75 * math.sin(a) - 0.13, mcx + 0.75 * math.cos(a) + 0.13, mcy + 0.75 * math.sin(a) + 0.13, LZ, LZ + 1.9)
lathe('mozLanternBase', MATS['catTrim'], [(0.0, 0.0), (1.0 * S, 0.0), (1.0 * S, 0.25 * S), (0.0, 0.25 * S)], PL.p(mcx, mcy, LZ - 0.1), segs=8)
lathe('mozLanternCap', MATS['slate'], [(0.0, 0.0), (1.05 * S, 0.0), (1.05 * S, 0.25 * S), (0.75 * S, 0.5 * S), (0.3 * S, 1.2 * S), (0.0, 1.35 * S)],
      PL.p(mcx, mcy, LZ + 1.85), segs=8)
lathe('mozBall', MATS['gilt'], [(0.0, 0.0), (0.3 * S, 0.12 * S), (0.3 * S, 0.45 * S), (0.0, 0.6 * S)], PL.p(mcx, mcy, LZ + 3.15), segs=12, smooth=True)
K.box('iron', mcx - 0.05, mcy - 0.05, mcx + 0.05, mcy + 0.05, LZ + 3.7, LZ + 5.0)
K.box('iron', mcx - 0.05, mcy - 0.4, mcx + 0.05, mcy + 0.4, LZ + 4.4, LZ + 4.52)

# the tower: square stages with blind tracery, tall windows and the belfry, the octagon and the spire with its crowns
TW = (-51.5, CY + 7.0, -41.5, CY + 17.0)
tcx, tcy = (TW[0] + TW[2]) / 2, (TW[1] + TW[3]) / 2
TWO = [(TW[0], TW[1]), (TW[2], TW[1]), (TW[2], TW[3]), (TW[0], TW[3])]
for zb, zt, t, mk in ((ZC - 0.6, ZC + 12.0, 0.45, 'blind'), (ZC + 12.0, ZC + 24.0, 0.8, 'gothic'), (ZC + 24.0, ZC + 34.0, 2.2, 'bell')):
    sides = {}
    for s in ('S', 'W'):
        fx, fy, nx, ny, L = face_of(*TW, s)
        lo, hi = skin_range(s, L, ('S', 'W'), t)
        cols = []
        for u in (-2.2, 2.2):
            if mk == 'blind':
                o = (u, 2.3, ZC + 2.0, ZC + 8.4, 'pointed', 'blind', {'lights': 2, 'order': 0.2, 'b': 0.2})
            elif mk == 'gothic':
                o = (u, 2.0, ZC + 14.0, ZC + 20.6, 'pointed', 'gothic', {'lights': 2, 'order': 0.22})
            else:
                o = (u, 2.2, ZC + 25.6, ZC + 30.9, 'pointed', 'bell', {'frame': 'catTrim', 'b': 0.3})
            cols.append((max(lo, u - 1.6), min(hi, u + 1.6), [o]))
        sides[s] = cols
    block('cat', *TW, zb, zt, t, sides, core_top=zt)
for z in (ZC + 12.0, ZC + 24.0):
    K.string_course('catTrim', TWO, z, out=0.35, h=0.45)
K.cornice('catTrim', TWO, ZC + 34.0, out=0.6, h=0.9)
K.parapet([(TW[0] + 0.1, TW[1] + 0.1), (TW[2] - 0.1, TW[1] + 0.1), (TW[2] - 0.1, TW[3] - 0.1), (TW[0] + 0.1, TW[3] - 0.1)], ZC + 34.0, closed=True, h=1.0,
          spacing=0.8, role='catTrim')
for (cxp, cyp), (sx, sy) in zip(TWO, ((-1, -1), (1, -1), (1, 1), (-1, 1))):
    for nx, ny in ((float(sx), 0.0), (0.0, float(sy))):
        K.buttress(cxp - (0.0 if nx else sx * 0.8), cyp - (0.0 if ny else sy * 0.8), nx, ny, 1.5, 1.4, ZC + 32.5, steps=3, role='cat', z0=ZC - 0.5)
    K.pinnacle(cxp + sx * 0.3, cyp + sy * 0.3, ZC + 33.6, 6.5, 1.3, shaft='cat', top='catTrim', crockets='catTrim')
# the octagon
ZO0, ZO1 = ZC + 34.4, ZC + 45.0
octt = [(tcx + 4.4 * math.cos(ROT8 + math.pi / 4 * k), tcy + 4.4 * math.sin(ROT8 + math.pi / 4 * k)) for k in range(8)]
faces = {}
for k in range(8):
    nx, ny, L, mx, my = edge_normal(octt, k)
    if seen(nx, ny):
        faces[k] = [(-0.95, 0.95, [(0.0, 1.5, ZO0 + 1.6, ZO0 + 6.6, 'pointed', 'bell', {'frame': 'catTrim', 'b': 0.22})])]
poly_block('cat', octt, ZO0 - 0.5, ZO1, 1.1, faces)
for k in range(8):
    px, py = octt[k]
    a = ROT8 + math.pi / 4 * k
    K.pinnacle(px + 0.35 * math.cos(a), py + 0.35 * math.sin(a), ZO1 - 0.6, 4.2, 0.75, shaft='cat', top='catTrim', crockets='catTrim')
K.band('catTrim', octt, ZO1 - 0.5, ZO1 + 0.05, 0.4)
for (cxp, cyp), (sx, sy) in zip(TWO, ((-1, -1), (1, -1), (1, 1), (-1, 1))):
    a = math.atan2(sy, sx)
    K.flying_buttress(cxp + sx * 0.3 - sx * 0.6, cyp + sy * 0.3 - sy * 0.6, ZC + 37.5, tcx + 4.2 * math.cos(a), tcy + 4.2 * math.sin(a), ZO1 - 3.0,
                      w=0.55, thick=0.6, drop=1.5, role='cat')
# the spire, its three crowns of spikes, ball and cross
SP0, SPH, SPR = ZO1 - 0.1, 17.0, 3.5
coursed_spire('spire', tcx, tcy, SP0, SPR * math.cos(math.pi / 8), SPH, n=12, lip=0.08, flare=1.0, rolls='crown', sides=8, rot=ROT8)
for f, nsp, ln in ((0.3, 16, 2.4), (0.52, 14, 2.0), (0.72, 12, 1.6)):
    z = SP0 + SPH * f
    rr = SPR * (1 - f) / math.cos(math.pi / 8)
    lathe(f'crownBand{f}', MATS['crown'], [(0.0, 0.0), ((rr + 0.3) * S, 0.0), ((rr + 0.3) * S, 0.55 * S), ((rr + 0.15) * S, 0.75 * S), (0.0, 0.75 * S)],
          PL.p(tcx, tcy, z - 0.2), segs=16)
    bm = K.bm('crown')
    for j in range(nsp):
        a = 2 * math.pi * j / nsp
        el = math.radians(52.0)
        bx, by = tcx + (rr + 0.25) * math.cos(a), tcy + (rr + 0.25) * math.sin(a)
        tip = PL.p(bx + ln * math.cos(el) * math.cos(a), by + ln * math.cos(el) * math.sin(a), z + 0.3 + ln * math.sin(el))
        sz = 0.13
        base = [bm.verts.new(PL.p(bx + dx * math.cos(a) - dy * math.sin(a), by + dx * math.sin(a) + dy * math.cos(a), z + 0.3 + dz))
                for dx, dy, dz in ((-sz, -sz, -sz), (sz, -sz, sz), (sz, sz, sz), (-sz, sz, -sz))]
        tv = bm.verts.new(tip)
        for k in range(4):
            bm.faces.new((base[k], base[(k + 1) % 4], tv))
        bm.faces.new(base[::-1])
        K.blob('gilt', bx + ln * math.cos(el) * math.cos(a), by + ln * math.cos(el) * math.sin(a), z + 0.3 + ln * math.sin(el) + 0.1, 0.16)
STOP = SP0 + SPH
lathe('spireBall', MATS['gilt'], [(0.0, 0.0), (0.45 * S, 0.15 * S), (0.45 * S, 0.6 * S), (0.0, 0.8 * S)], PL.p(tcx, tcy, STOP - 0.15), segs=12, smooth=True)
K.box('iron', tcx - 0.08, tcy - 0.08, tcx + 0.08, tcy + 0.08, STOP + 0.5, STOP + 2.6)
K.box('iron', tcx - 0.08, tcy - 0.65, tcx + 0.08, tcy + 0.65, STOP + 1.9, STOP + 2.08)

# ------------------------------------------------------------------ the Alcazar on its battered platform
ACX, ACY = 30.0, 11.0
AB = (13.0, -6.0, 47.0, 28.0)                          # the block
ABO = [(AB[0], AB[1]), (AB[2], AB[1]), (AB[2], AB[3]), (AB[0], AB[3])]
AT = 20.0                                             # the walls' top above the platform
bot = [ground_m(x, y) for x, y in offset_outline(PLAT, 2.0)]
zlow = min(min(ground_m(PLAT[0][0] + (PLAT[1][0] - PLAT[0][0]) * k / 20, PLAT[0][1] - 1.5) for k in range(21)),
           min(ground_m(PLAT[1][0] + 1.5, PLAT[1][1] + (PLAT[2][1] - PLAT[1][1]) * k / 20) for k in range(21))) - 1.0
bat = 0.16 * (ZA - zlow)
loft('alc', [[(x, y, zlow) for x, y in offset_outline(PLAT, bat)], [(x, y, ZA + 0.1) for x, y in PLAT]])
K.band('alcTrim', offset_outline(PLAT, -0.05), ZA - 0.3, ZA + 0.15, 0.3)
K.parapet([(PLAT[0][0] + 0.3, PLAT[0][1] + 0.3), (PLAT[1][0] - 0.3, PLAT[1][1] + 0.3), (PLAT[2][0] - 0.3, PLAT[2][1] - 0.3)], ZA + 0.15, h=1.0,
          spacing=0.7, role='alcTrim')
K.parapet([(PLAT[0][0] + 0.3, PLAT[0][1] + 0.3), (PLAT[3][0] + 0.3, PLAT[3][1] - 0.3)], ZA + 0.15, h=1.0, spacing=0.7, role='alcTrim')
ZA0 = ZA + 0.1
ROWS = [(ZA0 + 1.4, ZA0 + 3.6, 1.4, 'awin', {'frame': 'alcTrim', 'b': 0.3, 'proud': 0.14, 'reja': True}),
        (ZA0 + 6.3, ZA0 + 9.2, 1.6, 'awin', {'frame': 'alcTrim', 'b': 0.3, 'proud': 0.14, 'hood': 'pediment'}),
        (ZA0 + 11.6, ZA0 + 14.0, 1.5, 'awin', {'frame': 'alcTrim', 'b': 0.28, 'proud': 0.14, 'hood': 'cornice'}),
        (ZA0 + 16.3, ZA0 + 17.8, 1.3, 'awin', {'frame': 'alcTrim', 'b': 0.26, 'proud': 0.12})]


def alc_cols(lo, hi, n, portal_mid=False):
    cols = []
    for i in range(n):
        uc = lo + (hi - lo) * (i + 0.5) / n
        ops = []
        for h0, h1, w, kind, opt in ROWS:
            if portal_mid and i == n // 2 and h0 < ZA0 + 4.0:
                ops.append((uc, 2.6, ZA0 + 0.03, ZA0 + 3.9, 'round', 'door', {'frame': 'alcTrim', 'b': 0.45, 'proud': 0.2, 'hood': 'pediment', 'arms': True}))
            else:
                ops.append((uc, w, h0, h1, 'rect', kind, opt))
        cols.append((uc - 1.4, uc + 1.4, ops))
    return cols


# the four wings round the courtyard: the outer faces (south and west seen) and the courtyard's galleries
block('alc', AB[0], AB[1], AB[2], 3.0, ZA - 0.4, ZA0 + AT, 0.9, {'S': alc_cols(-13.1, 13.1, 7, portal_mid=True), 'W': alc_cols(-4.5, 0.5, 1)},
      ranges={'S': (-13.1, 13.1), 'W': (-4.5, 0.5)})
block('alc', AB[0], 3.0, 22.0, 19.0, ZA - 0.4, ZA0 + AT, 0.9, {'W': alc_cols(-8.0, 8.0, 4)}, ranges={'W': (-8.0, 8.0)})
block('alc', AB[0], 19.0, 22.0, AB[3], ZA - 0.4, ZA0 + AT, 0.9, {'W': alc_cols(-0.5, 4.5, 1)}, ranges={'W': (-0.5, 4.5)})
GAL = []
for k in range(5):
    uc = -8.0 + 16.0 * (k + 0.5) / 5
    GAL.append((uc - 1.6, uc + 1.6, [(uc, 2.4, ZA0 + 0.1, ZA0 + 4.0, 'round', 'arch', {'frame': 'alcTrim'}),
                                     (uc, 2.4, ZA0 + 6.8, ZA0 + 10.3, 'round', 'arch', {'frame': 'alcTrim', 'balustrade': True})]))
ATT = [((-8.0 + 16.0 * (k + 0.5) / 5) - 1.0, (-8.0 + 16.0 * (k + 0.5) / 5) + 1.0,
        [((-8.0 + 16.0 * (k + 0.5) / 5), 1.2, ZA0 + 14.2, ZA0 + 16.0, 'rect', 'awin', {'frame': 'alcTrim', 'b': 0.24})]) for k in range(5)]
# the north wing's courtyard face: two galleries and the attic
block('alc', 22.0, 19.0, 38.0, 22.0, ZA - 0.4, ZA0 + 12.6, 2.99, {'S': GAL}, core_top=ZA0 + 12.6, ranges={'S': (-8.0, 8.0)})
block('alc', 22.0, 19.0, 38.0, 22.0, ZA0 + 12.6, ZA0 + AT, 0.8, {'S': ATT}, ranges={'S': (-8.0, 8.0)})
# the east wing's courtyard face
block('alc', 38.0, 3.0, 41.0, 19.0, ZA - 0.4, ZA0 + 12.6, 2.99, {'W': GAL}, core_top=ZA0 + 12.6, ranges={'W': (-8.0, 8.0)})
block('alc', 38.0, 3.0, 41.0, 19.0, ZA0 + 12.6, ZA0 + AT, 0.8, {'W': ATT}, ranges={'W': (-8.0, 8.0)})
K.box('alc', 22.0 + 0.003, 22.0, AB[2] - 0.003, AB[3] - 0.003, ZA - 0.4, ZA0 + AT - 0.03)
K.box('alc', 41.0, 3.0, AB[2] - 0.003, 22.0, ZA - 0.4, ZA0 + AT - 0.03)
K.box('alc', 38.0, 19.0, 41.0, 22.0, ZA - 0.4, ZA0 + AT - 0.03)
for z in (ZA0 + 5.1, ZA0 + 10.5, ZA0 + 15.3):
    K.string_course('alcTrim', offset_outline(ABO, -0.05), z, out=0.35, h=0.4)
K.band('alcTrim', offset_outline(ABO, -0.05), ZA - 0.2, ZA0 + 1.0, 0.35)
K.cornice('alcTrim', offset_outline(ABO, -0.05), ZA0 + AT, out=0.8, h=1.0)
for z in (ZA0 + 4.55, ZA0 + 11.3):
    for (x0, y0, x1, y1) in ((22.0, 19.0, 38.0, 19.0), (38.0, 3.0, 38.0, 19.0)):
        if y0 == y1:
            K.box('alcTrim', x0, y1 - 0.35, x1, y1 + 0.05, z - 0.2, z + 0.2)
        else:
            K.box('alcTrim', x0 - 0.35, y0, x0 + 0.05, y1, z - 0.2, z + 0.2)
# the wings' slate roofs, with dormers on the outer slopes
RZ = ZA0 + AT
gable('slate', 17.5, -6.0, 42.5, 3.0, RZ, 'x', pitch=35.0, ov=0.35, ovg=0.0, th=0.25, course=0.8, lip=0.1, ridge='leadRoll')
gable('slate', 17.5, 19.0, 42.5, 28.0, RZ, 'x', pitch=35.0, ov=0.35, ovg=0.0, th=0.25, course=0.8, lip=0.1, ridge='leadRoll')
gable('slate', 13.0, -1.5, 22.0, 23.5, RZ, 'y', pitch=35.0, ov=0.35, ovg=0.0, th=0.25, course=0.8, lip=0.1, ridge='leadRoll')
gable('slate', 38.0, -1.5, 47.0, 23.5, RZ, 'y', pitch=35.0, ov=0.35, ovg=0.0, th=0.25, course=0.8, lip=0.1, ridge='leadRoll')
tp35 = math.tan(math.radians(35.0))


def dormer(x0, y0, x1, y1, front, zr_front):
    """A dormer on a roof slope: its front a wall with a window recessed in its frame, under a little slate roof."""
    zb, zt = zr_front - 0.6, zr_front + 1.55
    fx, fy, nx, ny, L = face_of(x0, y0, x1, y1, front)
    o = (0.0, 0.8, zr_front + 0.2, zr_front + 1.15, 'round', 'awin', {'frame': 'alcTrim', 'b': 0.16, 'proud': 0.08})
    block('alcTrim', x0, y0, x1, y1, zb, zt, 0.3, {front: [(-0.5, 0.5, [o])]})
    gable('slate', x0, y0, x1, y1, zt, 'y' if front == 'S' else 'x', pitch=42.0, ov=0.18, ovg=0.2, th=0.16, course=0.5, lip=0.06, ridge='leadRoll')


for k in range(7):
    uc = ACX - 13.1 + 26.2 * (k + 0.5) / 7
    dormer(uc - 0.75, -5.0, uc + 0.75, -2.6, 'S', RZ - 0.05 + 0.25 + (1.0 - 0.35) * tp35)
for k in range(5):
    uc = 3.0 + 16.0 * (k + 0.5) / 5
    dormer(14.0, uc - 0.75, 16.4, uc + 0.75, 'W', RZ - 0.05 + 0.25 + (1.0 - 0.35) * tp35)
# the corner towers: rows of windows, quoins, cornice, and their coursed slate spires with needles and balls
for tx, ty in ((12.5, -6.5), (47.5, -6.5), (12.5, 28.5), (47.5, 28.5)):
    T4 = (tx - 4.5, ty - 4.5, tx + 4.5, ty + 4.5)
    sides = {}
    for s in ('S', 'W'):
        fx, fy, nx, ny, L = face_of(*T4, s)
        lo, hi = skin_range(s, L, ('S', 'W'), 0.9)
        cols = []
        for u in (-2.0, 2.0):
            ops = [(u, w * 0.85, h0, h1 - 0.2, 'rect', kind, opt) for h0, h1, w, kind, opt in ROWS]
            ops.append((u, 1.2, ZA0 + 21.3, ZA0 + 23.4, 'rect', 'awin', {'frame': 'alcTrim', 'b': 0.26, 'proud': 0.12, 'hood': 'cornice'}))
            cols.append((max(lo, u - 1.2), min(hi, u + 1.2), ops))
        sides[s] = cols
    block('alc', *T4, ZA - 0.4, ZA0 + 26.0, 0.9, sides)
    T4O = [(T4[0], T4[1]), (T4[2], T4[1]), (T4[2], T4[3]), (T4[0], T4[3])]
    K.cornice('alcTrim', offset_outline(T4O, -0.05), ZA0 + 26.0, out=0.7, h=1.0)
    K.string_course('alcTrim', offset_outline(T4O, -0.05), ZA0 + 20.3, out=0.4, h=0.45)
    for z in (ZA0 + 5.1, ZA0 + 10.5, ZA0 + 15.3):
        K.string_course('alcTrim', offset_outline(T4O, -0.05), z, out=0.35, h=0.4)
    for s in ('S', 'W'):
        fx, fy, nx, ny, L = face_of(*T4, s)
        for end in (-1, 1):
            z, j = ZA0 + 1.2, 0
            while z < ZA0 + 25.0:
                ln = 1.1 if j % 2 == 0 else 0.65
                u0 = end * L / 2
                u1 = u0 - end * ln
                K.relief('alcTrim', fx, fy, nx, ny, -0.05, 0.13, rect(min(u0, u1), z, max(u0, u1), z + 0.62))
                z += 0.7
                j += 1
    coursed_spire('slate', tx, ty, ZA0 + 25.9, 4.85, 9.5, n=9, lip=0.24, flare=1.45, rot=math.pi / 4)
    sz = ZA0 + 25.9 + 9.5
    K.box('slate', tx - 0.28, ty - 0.28, tx + 0.28, ty + 0.28, sz - 0.6, sz + 1.4)
    lathe(f'alcBall{tx}{ty}', MATS['gilt'], [(0.0, 0.0), (0.42 * S, 0.14 * S), (0.42 * S, 0.56 * S), (0.0, 0.72 * S)], PL.p(tx, ty, sz + 1.3), segs=12, smooth=True)
    K.box('iron', tx - 0.05, ty - 0.05, tx + 0.05, ty + 0.05, sz + 1.9, sz + 3.4)
    K.box('iron', tx - 0.04, ty, tx + 0.04, ty + 0.8, sz + 2.6, sz + 3.1)

# ------------------------------------------------------------------ the Puente de Alcantara, its gate tower and the far gateway
BF = (BY - 3.4, BY + 3.4)
DECK = 6.6


def bridge_piece(prof, d0=-6.8, d1=0.0):
    K.relief('bridge', 0.0, BF[0], 0.0, -1.0, d0, d1, prof)


# the main arch over the river, its pier with cutwaters, the small flood arch, the abutments
bridge_piece(head_pts(53.8, 9.6, 0.6, 'round', 16) + [(58.6, DECK - 0.3), (49.0, DECK - 0.3)])
bridge_piece(rect(47.4, -1.0, 49.0, DECK - 0.3))
bridge_piece(rect(58.6, -1.0, 60.6, DECK - 0.3))
bridge_piece(head_pts(62.1, 3.0, 0.9, 'round', 10) + [(63.6, DECK - 0.3), (60.6, DECK - 0.3)])
bridge_piece(rect(63.6, -0.5, 65.0, DECK - 0.3))
bridge_piece(rect(47.4, DECK - 0.32, 65.0, DECK))
for side, (fy, ny) in enumerate(((BF[0], -1.0), (BF[1], 1.0))):
    sgn = 1.0 if ny < 0 else -1.0                      # u runs along +x on the south face, -x on the north
    for cx_, w_, h1_ in ((53.8, 9.6, 0.6), (62.1, 3.0, 0.9)):
        K.relief('bridgeTrim', 0.0, fy, 0.0, ny, -0.1, 0.16, [(sgn * u, z) for u, z in band_shape(cx_, w_ + 1.2, w_ + 0.02, h1_ - 0.02, h1_, 'round')])
    K.relief('bridgeTrim', 0.0, fy, 0.0, ny, -0.2, 0.18, [(sgn * u, z) for u, z in rect(47.4, DECK - 0.55, 65.0, DECK - 0.25)])
    K.relief('bridge', 0.0, fy, 0.0, ny, -0.5, 0.0, [(sgn * u, z) for u, z in rect(47.4, DECK - 0.05, 65.0, DECK + 1.0)])
    K.relief('bridgeTrim', 0.0, fy, 0.0, ny, -0.58, 0.08, [(sgn * u, z) for u, z in rect(47.3, DECK + 0.98, 65.1, DECK + 1.2)])
    tipy = fy + ny * 2.2
    K.solid('bridge', [(58.6, fy - ny * 0.2), (60.6, fy - ny * 0.2), (59.6, tipy)], -1.0, 3.6)
    bm = K.bm('bridgeTrim')
    base = [bm.verts.new(PL.p(px, py, 3.55)) for px, py in ((58.5, fy - ny * 0.2), (60.7, fy - ny * 0.2), (59.6, tipy + ny * 0.15))]
    tv = bm.verts.new(PL.p(59.6, fy - ny * 0.2, 5.2))
    bm.faces.new(base[::-1] if ny < 0 else base)
    for k in range(3):
        bm.faces.new((base[k], base[(k + 1) % 3], tv))
# the gate tower at the city's end: a horseshoe arch through it, slits, the arms, a corbelled crown of merlons
GT = (41.4, BY - 3.8, 47.6, BY + 3.8)
GZ0, GZ1 = DECK - 0.9, DECK + 14.5
hs_r = 1.75 / math.cos(math.radians(25.0))
hs_c = DECK + 3.6
horse = [(hs_r * math.cos(math.radians(a)), hs_c + hs_r * math.sin(math.radians(a))) for a in range(205, -26, -10)] + [(hs_r * math.cos(math.radians(-25.0)), hs_c + hs_r * math.sin(math.radians(-25.0)))]
jamb = lambda yo: tidy([(BY - 1.75, GZ0), (BY - 1.75, horse[0][1])] + [(BY + u, z) for u, z in horse[:3]] + [(BY - hs_r, hs_c), (yo, hs_c), (yo, GZ0)])
left = jamb(GT[1] + 0.6)                              # behind the south wall's skin
right = [(2 * BY - y_, z) for y_, z in jamb(GT[1])]
topp = tidy([(GT[1] + 0.6, hs_c), (BY - hs_r, hs_c)] + [(BY + u, z) for u, z in horse if z >= hs_c - 1e-6][1:-1] + [(BY + hs_r, hs_c), (GT[3], hs_c), (GT[3], GZ1), (GT[1] + 0.6, GZ1)])
for prof in (left, right, topp):
    K.relief('bridge', GT[0], BY, -1.0, 0.0, -(GT[2] - GT[0]), -0.003, [(-(y_ - BY), z) for y_, z in prof])
K.box('pave', GT[0] - 0.4, BY - 1.74, GT[2] + 0.01, BY + 1.74, GZ0, DECK - 0.003)
K.relief('bridgeTrim', GT[0], BY, -1.0, 0.0, -0.05, 0.25, [(-(y_ - BY), z) for y_, z in tidy([(BY - 1.95, GZ0)] + [(BY + u * 1.12, hs_c + (z - hs_c) * 1.12) for u, z in horse] + [(BY + 1.95, GZ0), (BY + 1.75, GZ0)] + [(BY + u, z) for u, z in horse[::-1]] + [(BY - 1.75, GZ0)])])
K.relief('bridgeTrim', GT[0], BY, -1.0, 0.0, -0.05, 0.2, rect(-2.6, hs_c + hs_r + 0.5, 2.6, hs_c + hs_r + 3.0))
K.relief('bridge', GT[0], BY, -1.0, 0.0, -0.05, 0.1, rect(-2.3, hs_c + hs_r + 0.7, 2.3, hs_c + hs_r + 2.8))
GS = []
GS.append((-1.6, 1.6, [(0.0, 1.5, GZ0 + 6.8, GZ0 + 8.2, 'pointed', 'blind', {'lights': 1, 'order': 0.12, 'frame': 'bridgeTrim', 'b': 0.25, 'sill': False}),
                       (0.0, 0.35, GZ0 + 10.4, GZ0 + 12.0, 'rect', 'slit', {'frame': 'bridgeTrim'})]))
for u in (-2.0, 2.0):
    GS.append((u - 0.4, u + 0.4, [(u, 0.3, GZ0 + 3.0, GZ0 + 4.6, 'rect', 'slit', {'frame': 'bridgeTrim'}), (u, 0.3, GZ0 + 10.4, GZ0 + 12.0, 'rect', 'slit', {'frame': 'bridgeTrim'})]))
wall('bridge', (GT[0] + GT[2]) / 2, GT[1], 0.0, -1.0, -3.1, 3.1, GZ0, GZ1, 0.6, GS)
GTO = [(GT[0], GT[1]), (GT[2], GT[1]), (GT[2], GT[3]), (GT[0], GT[3])]
K.band('bridgeTrim', offset_outline(GTO, -0.05), GZ1 - 0.1, GZ1 + 0.35, 0.45)
K.merlons([(x + 0.15 * sx, y + 0.15 * sy) for (x, y), (sx, sy) in zip(offset_outline(GTO, 0.25), ((1, 1), (-1, 1), (-1, -1), (1, -1)))], GZ1 + 0.3, closed=True,
          w=0.8, h=1.2, step=1.45, depth=0.5, role='bridge', caps='bridgeTrim')
K.box('bridge', GT[0] + 0.2, GT[1] + 0.2, GT[2] - 0.2, GT[3] - 0.2, GZ1 - 0.1, GZ1 + 0.4)
for k in range(9):
    u = -3.0 + 6.0 * k / 8
    K.relief('bridgeTrim', (GT[0] + GT[2]) / 2, GT[1], 0.0, -1.0, -0.05, 0.45, [(u - 0.15, GZ1 - 0.75), (u + 0.15, GZ1 - 0.75), (u + 0.15, GZ1 - 0.1), (u - 0.15, GZ1 - 0.1)])
# the far gateway: its arch over the road, pilasters, entablature, the attic with the arms and its balls
FG = (65.0, BY - 4.2, 67.2, BY + 4.2)
fz1 = DECK + 8.4
arch_o = (0.0, 3.4, DECK, DECK + 3.4, 'round')
prof_side = lambda s: tidy([(s * 4.2, DECK - 0.8), (s * 1.7, DECK - 0.8), (s * 1.7, DECK + 3.4), (s * 4.2, DECK + 3.4)])
K.relief('bridge', FG[0], BY, -1.0, 0.0, -(FG[2] - FG[0]), 0.0, rect(-4.2, DECK - 0.8, -1.7, DECK + 3.4))
K.relief('bridge', FG[0], BY, -1.0, 0.0, -(FG[2] - FG[0]), 0.0, rect(1.7, DECK - 0.8, 4.2, DECK + 3.4))
K.relief('bridge', FG[0], BY, -1.0, 0.0, -(FG[2] - FG[0]), 0.0, [(-4.2, DECK + 3.4)] + head_pts(0.0, 3.4, DECK + 3.4, 'round', 12) + [(4.2, DECK + 3.4), (4.2, fz1), (-4.2, fz1)])
K.relief('bridgeTrim', FG[0], BY, -1.0, 0.0, -0.05, 0.18, band_shape(0.0, 4.2, 3.42, DECK + 3.0, DECK + 3.4, 'round'))
for u in (-3.2, 3.2):
    K.relief('bridgeTrim', FG[0], BY, -1.0, 0.0, -0.05, 0.3, rect(u - 0.45, DECK, u + 0.45, fz1 - 1.0))
K.relief('bridgeTrim', FG[0], BY, -1.0, 0.0, -0.05, 0.45, rect(-4.5, fz1 - 1.1, 4.5, fz1 - 0.4))
K.relief('bridgeTrim', FG[0], BY, -1.0, 0.0, -0.05, 0.6, rect(-4.6, fz1 - 0.45, 4.6, fz1 - 0.05))
K.relief('bridge', FG[0], BY, -1.0, 0.0, -(FG[2] - FG[0]) + 0.4, -0.2, [(-2.4, fz1 - 0.1), (2.4, fz1 - 0.1), (2.4, fz1 + 1.6), (0.0, fz1 + 2.5), (-2.4, fz1 + 1.6)])
K.relief('gilt', FG[0], BY, -1.0, 0.0, -0.3, 0.05, [(-0.6, fz1 + 1.8), (0.6, fz1 + 1.8), (0.6, fz1 + 0.9), (0.0, fz1 + 0.4), (-0.6, fz1 + 0.9)])
for u in (-3.6, 3.6):
    px, py = FG[0] + 1.1, BY - u
    K.box('bridgeTrim', px - 0.4, py - 0.4, px + 0.4, py + 0.4, fz1 - 0.1, fz1 + 0.5)
    K.blob('bridgeTrim', px, py, fz1 + 0.95, 0.45)

# ------------------------------------------------------------------ churches: Mudejar brick towers with blind arcades and belfries
def church(tx, ty, nave, seed):
    hr = random.Random(seed)
    tw = 5.2
    T = (tx - tw / 2, ty - tw / 2, tx + tw / 2, ty + tw / 2)
    g0, g1 = footing(*T)
    z0 = g1
    stages = ((g0 - 0.5, z0 + 6.5, 0.4, 'rubble', 'slit'), (z0 + 6.5, z0 + 11.5, 0.4, 'brickM', 'blind2'), (z0 + 11.5, z0 + 16.0, 0.4, 'brickM', 'blind3'),
              (z0 + 16.0, z0 + 20.6, 1.25, 'brickM', 'bell'))
    for zb, zt, t, role, mk in stages:
        sides = {}
        for s in ('S', 'W'):
            fx, fy, nx, ny, L = face_of(*T, s)
            lo, hi = skin_range(s, L, ('S', 'W'), t)
            if mk == 'slit':
                cols = [(-0.4, 0.4, [(0.0, 0.32, z0 + 3.2, z0 + 4.6, 'round', 'slit', {'frame': 'brickT', 'b': 0.14})])]
            elif mk == 'blind2':
                cols = [(u - 0.75, u + 0.75, [(u, 1.3, z0 + 7.3, z0 + 9.6, 'round', 'blind', {'lights': 1, 'order': 0.16, 'frame': 'brickT', 'b': 0.18, 'sill': False})])
                        for u in (-0.85, 0.85)]
            elif mk == 'blind3':
                cols = [(u - 0.5, u + 0.5, [(u, 0.8, z0 + 12.3, z0 + 14.6, 'pointed', 'blind', {'lights': 1, 'order': 0.12, 'frame': 'brickT', 'b': 0.15, 'sill': False})])
                        for u in (-1.35, 0.0, 1.35)]
            else:
                cols = [(u - 0.68, u + 0.68, [(u, 1.15, z0 + 16.7, z0 + 18.9, 'round', 'bell', {'frame': 'brickT', 'b': 0.2})]) for u in (-0.85, 0.85)]
            sides[s] = [(max(lo, A), min(hi, B), ops) for A, B, ops in cols]
        block(role, *T, zb, zt, t, sides, core_top=zt)
    TO = [(T[0], T[1]), (T[2], T[1]), (T[2], T[3]), (T[0], T[3])]
    for z in (z0 + 6.5, z0 + 11.5, z0 + 16.0):
        K.band('brickT', offset_outline(TO, -0.05), z - 0.2, z + 0.12, 0.2)
        K.band('brickT', offset_outline(TO, -0.05), z + 0.1, z + 0.25, 0.32)
    K.band('brickT', offset_outline(TO, -0.05), z0 + 20.3, z0 + 20.65, 0.3)
    zr = coursed_hip(f'rx{hr.randrange(len(ROOFS))}', *T, z0 + 20.6, pitch=36.0, ov=0.4, course=0.6, lip=0.08)
    K.box('iron', tx - 0.05, ty - 0.05, tx + 0.05, ty + 0.05, zr, zr + 2.0)
    K.box('iron', tx - 0.45, ty - 0.04, tx + 0.45, ty + 0.04, zr + 1.35, zr + 1.47)
    # its nave
    x0, y0, x1, y1 = nave
    n0, n1 = footing(x0, y0, x1, y1)
    nz0, nzt = n0 - 0.5, n1 + 8.6
    L = x1 - x0
    cols = [(u - 0.7, u + 0.7, [(u, 1.0, n1 + 4.0, n1 + 6.4, 'round', 'gothic', {'lights': 1, 'order': 0.14, 'frame': 'brickT', 'b': 0.2})])
            for u in (-L / 2 + L * 0.2, L / 2 - L * 0.2)]
    cols.append((-1.2, 1.2, [(0.0, 1.7, n1 + 0.03, n1 + 2.9, 'round', 'door', {'frame': 'brickT', 'b': 0.35})]))
    block('rubble', x0, y0, x1, y1, nz0, nzt, 0.5, {'S': cols})
    K.band('brickT', [(x0 + 0.05, y0 + 0.05), (x1 - 0.05, y0 + 0.05), (x1 - 0.05, y1 - 0.05), (x0 + 0.05, y1 - 0.05)], nzt - 0.5, nzt + 0.03, 0.35)
    gable(f'rx{hr.randrange(len(ROOFS))}', x0, y0, x1, y1, nzt, 'x', pitch=26.0, wall_role='rubble')
    return T


CHURCHES = [church(-37.0, -31.5, (-34.4, -34.6, -22.0, -27.6), 31), church(-61.0, 26.0, (-58.4, 23.0, -47.0, 29.5), 32),
            church(-18.0, 39.0, (-15.4, 36.0, -4.0, 42.5), 33)]
CHURCH_RECTS = [(T[0] - 1.0, T[2] + 1.0, T[1] - 1.0, T[3] + 1.0) for T in CHURCHES] + [(-35.4, -21.0, -35.6, -26.6), (-59.4, -46.0, 22.0, 30.5),
                                                                                       (-16.4, -3.0, 35.0, 43.5)]


# ------------------------------------------------------------------ patio houses
def patio_house(x0, y0, x1, y1, tone, rt, seed):
    hr = random.Random(seed)
    dw = 4.3
    glo, ghi = footing(x0, y0, x1, y1)
    zb, zt = glo - 0.5, ghi + 2 * SH + 0.55
    role = f'w{tone}'
    sh = 'shutterG' if hr.random() < 0.5 else 'shutter'
    # the outer wings: south and west faces with their windows, the courtyard's north side a two-storey gallery
    fx, fy, nx, ny, L = face_of(x0, y0, x1, y0 + dw, 'S')
    block(role, x0, y0, x1, y0 + dw, zb, zt, 0.5, {'S': house_cols(fx, fy, nx, ny, -L / 2 + 0.3, L / 2 - 0.3, zb, zt, 'S', hr, sh)})
    fx, fy, nx, ny, L = face_of(x0, y0 + dw, x0 + dw, y1, 'W')
    block(role, x0, y0 + dw, x0 + dw, y1, zb, zt, 0.5, {'W': house_cols(fx, fy, nx, ny, -L / 2 + 0.3, L / 2 - 0.3, zb, zt, 'W', hr, sh)})
    cx0, cx1, cy0, cy1 = x0 + dw, x1 - dw, y0 + dw, y1 - dw
    L = cx1 - cx0
    n = max(2, int(L / 2.2))
    gal = []
    for k in range(n):
        uc = -L / 2 + L * (k + 0.5) / n
        gal.append((uc - L / n / 2 + 0.25, uc + L / n / 2 - 0.25, [(uc, L / n - 0.7, ghi + 0.05, ghi + 2.1, 'round', 'arch', {'frame': 'trim', 'b': 0.12}),
                                                                   (uc, L / n - 0.7, ghi + SH + 0.2, ghi + SH + 2.0, 'round', 'arch', {'frame': 'trim', 'b': 0.12, 'balustrade': True})]))
    block(role, cx0, cy1, cx1, y1, zb, zt, 1.6, {'S': gal}, ranges={'S': (-L / 2, L / 2)})
    block(role, cx1, cy0, x1, y1, zb, zt, 0.5, {'W': [(-0.8, 0.8, [(0.0, 1.1, ghi + SH + 0.8, ghi + SH + 2.4, 'rect', 'win')])]}, ranges={'W': (-(cy1 - cy0) / 2, (cy1 - cy0) / 2 - 0.0)})
    K.box(role, x0 + 0.003, cy1, cx0, y1 - 0.003, zb, zt - 0.03)
    for gx0, gy0, gx1, gy1, al in ((x0, y0, x1, y0 + dw, 'x'), (x0, y1 - dw, x1, y1, 'x'), (x0, y0 + dw - 0.01, x0 + dw, y1 - dw + 0.01, 'y'),
                                   (x1 - dw, y0 + dw - 0.01, x1, y1 - dw + 0.01, 'y')):
        gable(f'r{al}{rt}', gx0, gy0, gx1, gy1, zt, al, pitch=24.0, ov=0.4, ovg=0.0 if al == 'y' else 0.3)
    K.blob('trim', (cx0 + cx1) / 2, (cy0 + cy1) / 2, ghi + 0.35, 0.5, 0.6)
    TREE.append(((cx0 + cx1) / 2 + 1.0, (cy0 + cy1) / 2 - 0.6, ghi, 1.3))


TREE = []
PATIOS = [(-4.0, -29.5, 8.5, -17.0, 2, 1, 51), (-44.0, 26.0, -30.5, 39.0, 0, 3, 52), (22.0, 41.0, 35.0, 54.0, 4, 2, 53)]
for x0, y0, x1, y1, tone, rt, seed in PATIOS:
    patio_house(x0, y0, x1, y1, tone, rt, seed)

# ------------------------------------------------------------------ the old houses, packed close and stepping down the slopes
STREETS = [[(8.0, -18.0), (12.0, -26.0), (20.0, -34.0), (30.0, -40.0)],
           [(-58.0, 0.0), (-58.0, 14.0), (-54.0, 26.0), (-46.0, 38.0), (-36.0, 48.0)],
           [(6.0, -12.0), (6.5, 2.0), (6.0, 18.0), (4.0, 32.0), (6.0, 46.0), (12.0, 62.0)],
           [(-30.0, 18.0), (-28.0, 30.0), (-22.0, 46.0), (-10.0, 56.0), (-4.0, 72.0)],
           [(54.0, 36.0), (42.0, 44.0), (30.0, 58.0), (24.0, 70.0)],
           [(-46.0, 22.0), (-36.0, 24.0), (-24.0, 22.0), (-10.0, 24.0), (4.0, 24.0)],
           [(8.0, 38.0), (20.0, 38.0), (34.0, 38.0), (50.0, 40.0)]]
KEEP_OUT = [(-56.5, 6.5, -14.5, 18.8), (-52.5, -40.5, 10.0, 22.0), (PLAT[0][0] - 3.5, PLAT[1][0] + 4.0, PLAT[0][1] - 4.0, PLAT[2][1] + 2.5),
            (34.0, 72.0, -48.0, -30.0)] + CHURCH_RECTS + [(x0 - 0.8, x1 + 0.8, y0 - 0.8, y1 + 0.8) for x0, y0, x1, y1, *_ in PATIOS]


def street_d(x, y):
    return min(seg_d(x, y, *a, *b) for st in STREETS for a, b in zip(st, st[1:]))


HOUSES = []
STEP = 7.4
for j in range(-13, 14):
    for i in range(-13, 14):
        x = (i + 0.5 * (j % 2)) * STEP + rng.uniform(-0.3, 0.3)
        y = j * STEP + rng.uniform(-0.3, 0.3)
        w, d = STEP - rng.uniform(0.5, 1.7), STEP - rng.uniform(0.5, 1.5)
        x0, y0, x1, y1 = x - w / 2, y - d / 2, x + w / 2, y + d / 2
        if math.hypot(x, y) + max(w, d) / 2 > REACH - 6.5:
            continue
        if any(in_rect(x, y, r, max(w, d) / 2) for r in KEEP_OUT):
            continue
        if street_d(x, y) < max(w, d) / 2 + 0.5:
            continue
        if not all(inside(px, py) and river_d(px, py) - HW > CL + 1.2 for px, py in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))):
            continue
        glo, ghi = footing(x0, y0, x1, y1)
        if ghi - glo > 5.2:
            continue
        HOUSES.append((x0, y0, x1, y1))
# then smaller houses into the gaps left, so the town packs close down the slopes
NBIG = len(HOUSES)
for j in range(-30, 31):
    for i in range(-30, 31):
        x = (i + 0.5 * (j % 2)) * 3.0 + rng.uniform(-0.4, 0.4)
        y = j * 3.0 + rng.uniform(-0.4, 0.4)
        w, d = rng.uniform(4.6, 6.0), rng.uniform(4.6, 5.8)
        x0, y0, x1, y1 = x - w / 2, y - d / 2, x + w / 2, y + d / 2
        if math.hypot(x, y) + max(w, d) / 2 > REACH - 6.5 or any(in_rect(x, y, r, max(w, d) / 2) for r in KEEP_OUT):
            continue
        if street_d(x, y) < max(w, d) / 2 + 0.5:
            continue
        if any(x0 < h[2] + 0.5 and h[0] - 0.5 < x1 and y0 < h[3] + 0.5 and h[1] - 0.5 < y1 for h in HOUSES):
            continue
        if not all(inside(px, py) and river_d(px, py) - HW > CL + 1.0 for px, py in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))):
            continue
        glo, ghi = footing(x0, y0, x1, y1)
        if ghi - glo > 4.6:
            continue
        HOUSES.append((x0, y0, x1, y1))
for k, (x0, y0, x1, y1) in enumerate(HOUSES):
    hr = random.Random(700 + k)
    nst = hr.choice((2, 2, 3, 3, 3, 4) if k < NBIG else (2, 2, 3))
    house(x0, y0, x1, y1, nst, hr.randrange(len(WALLS)), hr.randrange(len(ROOFS)), 'hip' if hr.random() < 0.22 else 'gable', 900 + k)

# ------------------------------------------------------------------ the rocky gorge: boulders on its ledges, olive groves on the far bank
bm = K.bm('rockB')
br = random.Random(77)
nb = 0
for _ in range(9000):
    if nb >= 230:
        break
    a, rr = br.uniform(0, 2 * math.pi), br.uniform(40.0, REACH - 3.5)
    x, y = rr * math.cos(a), rr * math.sin(a)
    d = river_d(x, y)
    if d < HW + 0.6:
        continue
    e = d - HW
    ins = inside(x, y)
    if (ins and not 0.8 < e < 10.0) or (not ins and not 0.6 < e < 6.0):
        continue
    if any(in_rect(x, y, sh, 1.0) for sh in SHELVES) or in_rect(x, y, (PLAT[0][0] - 6.0, PLAT[1][0] + 6.0, PLAT[0][1] - 6.0, PLAT[2][1] + 6.0)):
        continue
    r = br.uniform(0.5, 1.5)
    z = ground_m(x, y)
    res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r * S,
                                     matrix=Matrix.Translation(PL.p(x, y, z - 0.25 * r)) @ Matrix.Rotation(br.uniform(0, 6.3), 4, 'Z') @ Matrix.Diagonal((1.0, br.uniform(0.6, 1.0), br.uniform(0.45, 0.75), 1.0)))
    for v in res['verts']:
        v.co += Vector((br.uniform(-0.2, 0.2), br.uniform(-0.2, 0.2), br.uniform(-0.15, 0.15))) * r * S
    nb += 1

OL_BLOBS = [[] for _ in OLIVES]
GROVES = []
gr = random.Random(91)
for _ in range(4000):
    if len(GROVES) >= 13:
        break
    a = gr.uniform(0, 2 * math.pi)
    rr = gr.uniform(74.0, 79.5)
    x, y = rr * math.cos(a), rr * math.sin(a)
    if inside(x, y) or river_d(x, y) < HW + 3.0 or any(in_rect(x, y, sh, 3.0) for sh in SHELVES):
        continue
    if any(math.hypot(x - gx, y - gy) < 13.0 for gx, gy in GROVES):
        continue
    GROVES.append((x, y))
for k in range(9):
    a = gr.uniform(0, 2 * math.pi)
    x, y = gr.uniform(-60.0, 60.0), gr.uniform(60.0, 78.0)
    if math.hypot(x, y) < REACH - 8.0 and inside(x, y) and river_d(x, y) > HW + 4.0 and not any(in_rect(x, y, r, 3.0) for r in KEEP_OUT):
        GROVES.append((x, y))
for _ in range(3000):                                 # groups on the city's slopes, below the houses
    if len(GROVES) >= 34:
        break
    x, y = gr.uniform(-75.0, 75.0), gr.uniform(-75.0, 75.0)
    e = river_d(x, y) - HW
    if not inside(x, y) or not CL + 1.0 < e < 10.0 + 11.0 * sst(0.0, 1.0, (-12.0 - y) / 20.0) or math.hypot(x, y) > REACH - 8.0:
        continue
    if any(math.hypot(x - gx, y - gy) < 11.0 for gx, gy in GROVES):
        continue
    GROVES.append((x, y))
OLV = []
for gx, gy in GROVES:
    rot = gr.uniform(0, math.pi)
    for i in range(-3, 4):
        for j in range(-3, 4):
            u, v = i * 4.3 + gr.uniform(-0.6, 0.6), j * 4.3 + gr.uniform(-0.6, 0.6)
            if u * u + v * v > 8.0 ** 2 or gr.random() < 0.15:
                continue
            x, y = gx + u * math.cos(rot) - v * math.sin(rot), gy + u * math.sin(rot) + v * math.cos(rot)
            if math.hypot(x, y) > REACH - 4.5 or river_d(x, y) < HW + 1.5 or any(in_rect(x, y, sh, 1.5) for sh in SHELVES):
                continue
            if inside(x, y) and river_d(x, y) - HW < CL - 0.5:
                continue
            if any(in_rect(x, y, r, 1.0) for r in KEEP_OUT) or any(math.hypot(x - (h[0] + h[2]) / 2, y - (h[1] + h[3]) / 2) < 6.5 for h in HOUSES):
                continue
            OLV.append((x, y, ground_m(x, y), gr.uniform(1.55, 2.0)))
for x, y, g, cr in OLV + [(x, y, g, cr) for x, y, g, cr in TREE]:
    ti = gr.randrange(len(OLIVES))
    cz = g + 1.5 + cr * 0.55
    OL_BLOBS[ti].append((PL.p(x, y, cz), cr * S, 0.72))
    for _ in range(3):
        a, o = gr.uniform(0, 2 * math.pi), gr.uniform(0.45, 0.75) * cr
        OL_BLOBS[ti].append((PL.p(x + o * math.cos(a), y + o * math.sin(a), cz - gr.uniform(0.1, 0.45) * cr), cr * gr.uniform(0.5, 0.7) * S, 0.75))
    tube(f'olive{len(OL_BLOBS[ti])}_{ti}', MATS['oliveTrunk'], [PL.p(x, y, g - 0.3), PL.p(x + 0.25, y + 0.1, g + 0.9), PL.p(x + 0.1, y - 0.1, cz - 0.3)], 0.2 * S)
for ti, blobs in enumerate(OL_BLOBS):
    if blobs:
        blob_cloud(f'oliveCrowns{ti}', OLIVES[ti], blobs, subdivisions=2)

# ------------------------------------------------------------------ people
SPOTS = [(-52.0, 0.5, ZC), (-50.5, 7.0, ZC), (-53.5, 4.0, ZC), (-48.5, -1.5, ZC), (-34.0, -12.0, ZC), (-27.0, -11.8, ZC), (-19.5, -12.5, ZC),
         (-12.5, -12.2, ZC), (-30.0, -13.0, ZC), (18.0, -12.6, ZA0), (27.0, -12.4, ZA0), (36.0, -12.8, ZA0), (44.0, -12.5, ZA0),
         (51.5, BY - 0.6, DECK), (56.5, BY + 0.8, DECK), (60.5, BY - 0.4, DECK), (30.0, 11.0, ZA0), (27.0, 8.0, ZA0)]
for st in STREETS:
    for a, b in zip(st, st[1:]):
        if rng.random() < 0.35:
            x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            if inside(x, y) and river_d(x, y) > HW + 12.0:
                SPOTS.append((x, y, ground_m(x, y)))
K.people(SPOTS, PL.people_scale(1.5), seed=11)

K.build(MATS)
R = Matrix.Rotation(TURN, 4, 'Z')
for ob in bpy.data.objects:
    if ob.type in ('MESH', 'CURVE'):                 # the olive trunks are curves
        ob.matrix_world = R @ ob.matrix_world
print('HOUSES', NBIG, len(HOUSES), 'OLIVES', len(OLV), 'BOULDERS', nb)
render('toledo')
