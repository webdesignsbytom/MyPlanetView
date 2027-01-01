# Antigua Guatemala in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres along the Calle del Arco
# (the 5a Avenida Norte), the Volcan de Agua brought round behind the town and drawn far smaller than it is.
# The Arco de Santa Catalina spanning the street: yellow plaster with white mouldings, paired pilasters with their bases
# and capitals, the passage under its archivolt with keystone and imposts, the entablature, the nuns' passage over it
# with its row of small windows recessed in white frames, the top cornice and the tiled hipped roof; the clock tower on
# it with corner pilasters, a clock on each face in its moulded ring, a bell in each side, its cornice and finials, the
# octagonal cupola with its ribs and the open lantern with ball and cross. Along the street the one-storey colonial
# houses, each its own colour over a painted base: every door a real recess with two panelled wooden leaves in a white
# surround, every window recessed with glass and glazing bars behind an iron grille (reja) standing on its sill, corner
# pilasters and a cornice, the tiled eaves on their rafters; clay tile roofs laid in courses with ridge tiles, galleries
# on posts round the patios behind, with fountains, pots and trees. At the far end La Merced: its yellow front in two
# tiers of columns wrapped in white stucco, niches, the choir window and the great door in its orders, the crest with its
# niche and cross, the squat belfry towers with bells and cupolas. Cobbled streets with kerbed pavements, a chicken bus,
# tuk-tuks, a fruit stall, jacarandas in bloom on their trunks, garden trees, people; behind, the volcano with ridged and
# gullied slopes, a forest of grouped crowns on its lower flanks, scrub higher up and the crater at the top.
# The ground is one piece with the base (ground_tile, through scenery's Land).
# Run: blender -b --factory-startup -P antigua-guatemala.py -- antigua-guatemala-1024.png 1024 antigua-guatemala.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *
from mathutils import noise as mnoise

setup(base=False)
S = 0.044                                             # metres to the tile's units
PL = Plan(S)
K = Kit(PL)
REACH = PL.reach                                      # the base's radius in metres
TURN = math.radians(0.0)                              # the scene turned on the tile at the end
_ca = math.atan2(-math.cos(math.radians(32.0)), -math.sin(math.radians(32.0))) - TURN
CAMX, CAMY = math.cos(_ca), math.sin(_ca)             # towards the camera, in the plan
rng = random.Random(1543)


def seen(nx, ny):
    return nx * CAMX + ny * CAMY > 0.1


def nz(x, y, f, seed):
    return mnoise.noise(Vector((x * f, y * f, seed)))


def sm(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ materials
def plaster(name, base, vary, rough=0.86, cav=0.55, bump=0.1):
    return cavity(material(name, base, rough, vary=vary, vary_scale=1.0 / (2.5 * S), bump=bump, bump_scale=1.0 / (0.3 * S)), 0.008, cav)


def tiles(name, base, vary, axis):
    m = material(name, base, 0.72, vary=vary, vary_scale=1.0 / (3.0 * S), bump=0.14, bump_scale=1.0 / (0.25 * S))
    return cavity(banded(m, axis, 0.314 / (0.34 * S), strength=0.34), 0.006, 0.6)


WALLS = [('#e3a646', '#d8993a'), ('#c65a43', '#b94f3a'), ('#6a97c8', '#5f8abb'), ('#93b97c', '#86ad70'), ('#efe6d1', '#e4d9c1'),
         ('#e8873f', '#dc7a35'), ('#f0d06a', '#e6c35c'), ('#82c0c4', '#74b2b6'), ('#b39bd0', '#a68ec4'), ('#dcbc8c', '#cfae7e')]
ZOCS = ['#3f6a48', '#2f4e72', '#b8863c', '#8a857b', '#6e4a33', '#f1ebdd']
ROOFS = [('#bb5d3c', '#ab5235'), ('#a9533a', '#9a4933'), ('#c86d45', '#b9623d')]
MATS = {
    'arco': plaster('acArco', '#e6aa3a', '#dc9e31'),
    'arcoT': plaster('acArcoT', '#f4efe3', '#eae3d3', rough=0.7, cav=0.6),
    'merced': plaster('acMerced', '#efc23c', '#e6b532'),
    'mercedT': plaster('acMercedT', '#f8f4ea', '#eee8d9', rough=0.7, cav=0.6),
    'trim': plaster('acTrim', '#f2ede1', '#e8e1d1', rough=0.72, cav=0.6),
    'stone': plaster('acStone', '#b9b1a1', '#aaa292', rough=0.85, bump=0.2),
    'kerb': plaster('acKerb', '#a9a397', '#9c968a', rough=0.85, bump=0.2),
    'pave': cavity(masonry('acPave', '#cdc3b0', '#a1978a', scale=1.0 / (0.7 * S), rough=0.82, vary='#c2b8a4'), 0.006, 0.6),
    'glass': material('acGlass', '#5d7a8e', 0.3, vary='#6c8a9d', vary_scale=1.0 / (2.0 * S)),
    'wood': cavity(material('acWood', '#6b4429', 0.66, vary='#5b3920', vary_scale=1.0 / (0.6 * S), bump=0.12, bump_scale=1.0 / (0.1 * S)), 0.004, 0.6),
    'woodG': cavity(material('acWoodG', '#3f644c', 0.6, vary='#375a43', vary_scale=1.0 / (0.6 * S)), 0.004, 0.6),
    'woodB': cavity(material('acWoodB', '#36597d', 0.6, vary='#304f70', vary_scale=1.0 / (0.6 * S)), 0.004, 0.6),
    'iron': material('acIron', '#2f2c29', 0.5, metallic=0.45),
    'beam': material('acBeam', '#5c3b22', 0.72, vary='#4c311c', vary_scale=1.0 / (0.5 * S)),
    'ridge': plaster('acRidge', '#bd6a47', '#b26243', rough=0.72),
    'clock': material('acClock', '#f7f3ea', 0.5),
    'ink': material('acInk', '#3a3530', 0.6),
    'gilt': material('acGilt', '#d8ae55', 0.3, metallic=0.8),
    'bronze': material('acBronze', '#8a6532', 0.35, metallic=0.9),
    'lampGlass': material('acLampGlass', '#f3dca4', 0.3, emission=('#f6d796', 0.4)),
    'jac': material('acJacaranda', '#8d74d2', 0.8, vary='#7d66c6', vary_scale=1.0 / (0.8 * S), bump=0.45, bump_scale=1.0 / (0.18 * S), sss=0.06),
    'jac2': material('acJacaranda2', '#7559bd', 0.8, vary='#694fae', vary_scale=1.0 / (0.8 * S), bump=0.45, bump_scale=1.0 / (0.18 * S), sss=0.06),
    'leafG': material('acLeafG', '#4f8f38', 0.8, vary='#437f30', vary_scale=1.0 / (1.0 * S), bump=0.35, bump_scale=1.0 / (0.3 * S)),
    'leafD': material('acLeafD', '#2f6a30', 0.8, vary='#295d2a', vary_scale=1.0 / (1.0 * S), bump=0.35, bump_scale=1.0 / (0.3 * S)),
    'bougain': material('acBougain', '#c63f86', 0.75, vary='#d6559a', vary_scale=1.0 / (0.5 * S), bump=0.3, bump_scale=1.0 / (0.2 * S)),
    'pot': plaster('acPot', '#b8673e', '#a95c37', rough=0.8),
    'water': material('acWater', '#4d8fb0', 0.2, vary='#5a9cbb', vary_scale=1.0 / (1.0 * S)),
    'busBlue': material('acBusBlue', '#2058b8', 0.35, coat=0.6),
    'busRed': material('acBusRed', '#d0302c', 0.35, coat=0.6),
    'busYellow': material('acBusYellow', '#f2c21c', 0.35, coat=0.6),
    'busGreen': material('acBusGreen', '#2f9a58', 0.35, coat=0.6),
    'chrome': material('acChrome', '#d8dadc', 0.15, metallic=1.0),
    'busGlass': material('acBusGlass', '#33404c', 0.2),
    'tyre': material('acTyre', '#262626', 0.8),
    'white': material('acWhite', '#f4f4f2', 0.5),
    'canvas': material('acCanvas', '#2f7fa8', 0.7),
    'fruitO': material('acFruitO', '#ee8a26', 0.5, vary='#f2a33a', vary_scale=1.0 / (0.3 * S)),
    'fruitY': material('acFruitY', '#f0cf3a', 0.5, vary='#e6bf2a', vary_scale=1.0 / (0.3 * S)),
    'fruitG': material('acFruitG', '#7fae3a', 0.5, vary='#6a9a30', vary_scale=1.0 / (0.3 * S)),
}
for k, (c, v) in enumerate(WALLS):
    MATS[f'w{k}'] = plaster(f'acWall{k}', c, v)
for k, c in enumerate(ZOCS):
    MATS[f'z{k}'] = plaster(f'acZoc{k}', c, c, rough=0.8)
for k, (c, v) in enumerate(ROOFS):
    MATS[f'rx{k}'] = tiles(f'acTilesX{k}', c, v, 'X')
    MATS[f'ry{k}'] = tiles(f'acTilesY{k}', c, v, 'Y')

# ------------------------------------------------------------------ the plan
SW, PV = 3.5, 1.3                                     # the carriageway's half width, a pavement's width
FX = SW + PV                                          # the house fronts along the Calle del Arco
KY = -27.0                                            # the cross street's kerb
FY = KY + PV                                          # its house fronts
AX, AY0, AY1 = 9.0, -7.4, -3.0                        # the arch's half width and its faces
PY0, PY1, PX = 11.5, 16.5, 12.5                       # the little square before La Merced
VX, VY, VH = 17.5, 22.0, 18.5                         # the volcano's summit and height
VRMAX = 30.0                                          # its foot's reach
STREETS = [(-FX, -REACH - 2.0, FX, PY0), (-REACH - 2.0, -REACH - 2.0, REACH + 2.0, FY), (-PX, PY0, PX, PY1 + 0.5)]
BUILT = []                                            # footprints of everything built, (x0, y0, x1, y1)
PATIOS = []                                           # (x0, y0, x1, y1, tiled)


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


def head_pts(uc, w, h1, shape, n=12):
    """An opening's head from its left spring (uc - w/2, h1) over to its right."""
    hw = w / 2
    if shape == 'rect':
        return [(uc - hw, h1), (uc + hw, h1)]
    if shape == 'seg':
        rise = 0.24 * w
        rr = (hw * hw + rise * rise) / (2 * rise)
        a0 = math.asin(hw / rr)
        return [(uc + rr * math.sin(-a0 + 2 * a0 * k / n), h1 + rise - rr + rr * math.cos(-a0 + 2 * a0 * k / n)) for k in range(n + 1)]
    return [(uc - hw * math.cos(math.pi * k / n), h1 + hw * math.sin(math.pi * k / n)) for k in range(n + 1)]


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
        return [(uc + r * math.cos(2 * math.pi * k / 32), zc + r * math.sin(2 * math.pi * k / 32)) for k in range(32)]
    lo, up = lines((uc, w + 2 * grow, h0 - grow, h1 + (grow if shape == 'rect' else 0.0), shape))
    return tidy(lo + up[::-1])


def band_shape(uc, wo, wi, z0, h1, shape, up_o=0.0, up_i=0.0):
    """The band between two openings of one shape (an arch's order, a window's frame), open at its foot."""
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
        K.relief(role, x, y, nx, ny, -0.05, proud + 0.14, rect(uc - w / 2 - b - 0.1, h0 - 0.18, uc + w / 2 + b + 0.1, h0 + 0.03))


def bell(x, y, z, r):
    prof = [(0.0, 1.05), (0.4, 1.0), (0.55, 0.75), (0.62, 0.3), (0.95, 0.0), (0.9, -0.05), (0.0, -0.05)]
    lathe(f'bell{len(BELLS)}', MATS['bronze'], [(a * r * S, b * r * S) for a, b in prof], PL.p(x, y, z), segs=16, smooth=True)
    BELLS.append((x, y))


BELLS = []


def reja(x, y, nx, ny, a, b, h0, h1, uc):
    """An iron window grille standing out from the wall on the sill: bars, rails, returns and its crest."""
    R = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    gl, gr, gt = a - 0.14, b + 0.14, h1 + 0.2
    nb = max(4, round((gr - gl) / 0.21))
    for k in range(nb + 1):
        u = gl + (gr - gl) * k / nb
        R('iron', 0.3, 0.38, rect(u - 0.04, h0 - 0.02, u + 0.04, gt))
    for zz in (h0 + 0.12, h0 + 0.5 * (h1 - h0), gt - 0.06):
        R('iron', 0.29, 0.39, rect(gl - 0.03, zz - 0.04, gr + 0.03, zz + 0.04))
        for u in (gl, gr):
            px, py = at(x, y, nx, ny, u)
            K.side_prism('iron', px, py, nx, ny, 0.08, [(0.0, zz - 0.04), (0.34, zz - 0.04), (0.34, zz + 0.04), (0.0, zz + 0.04)])
    R('iron', -0.02, 0.42, rect(gl - 0.06, gt, gr + 0.06, gt + 0.08))
    for u in (gl + 0.12, uc, gr - 0.12):
        px, py = at(x, y, nx, ny, u, 0.36)
        K.blob('iron', px, py, gt + 0.17, 0.1)


def fill(x, y, nx, ny, t, o):
    """What stands in an opening, set back in it, and its surround on the wall."""
    uc, w, h0, h1, shape, kind = o[:6]
    opt = o[6] if len(o) > 6 else {}
    R = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    a, b = uc - w / 2, uc + w / 2
    bk = -t
    fr = opt.get('frame', 'trim')
    top = top_of(o)
    if kind in ('reja', 'win', 'small'):
        bw = opt.get('b', 0.17 if kind != 'small' else 0.14)
        frame(x, y, nx, ny, o, bw, opt.get('proud', 0.08), fr, sill=kind != 'reja')
        R('glass', bk - 0.03, bk + 0.03, outline(o, 0.02))
        sash = opt.get('sash', 'wood')
        if opt.get('shutters'):                       # closed wooden leaves, panelled
            for s in (-1, 1):
                u0, u1 = sorted((uc + s * 0.03, uc + s * (w / 2 + 0.01)))
                R(sash, bk - 0.02, bk + 0.08, rect(u0, h0 - 0.01, u1, h1 + 0.01))
                p0, p1 = sorted((uc + s * 0.12, uc + s * (w / 2 - 0.08)))
                for z0, z1 in ((h0 + 0.12, h0 + 0.45 * (h1 - h0)), (h0 + 0.55 * (h1 - h0), h1 - 0.12)):
                    R(sash, bk - 0.02, bk + 0.13, rect(p0, z0, p1, z1))
        else:                                         # glass with its glazing bars
            R(sash, bk - 0.01, bk + 0.09, rect(uc - 0.05, h0 - 0.01, uc + 0.05, (h1 + top) / 2 if shape != 'rect' else h1 + 0.01))
            zm = h0 + 0.62 * (h1 - h0)
            R(sash, bk - 0.01, bk + 0.09, rect(a - 0.01, zm - 0.05, b + 0.01, zm + 0.05))
            if kind != 'small':
                for u in (a + 0.06, b - 0.06):
                    R(sash, bk - 0.01, bk + 0.07, rect(u - 0.06, h0 - 0.01, u + 0.06, h1 + 0.01))
        if kind == 'reja':
            R(fr, -0.05, 0.44, rect(a - 0.34, h0 - 0.22, b + 0.34, h0 + 0.02))
            R(fr, -0.05, 0.26, rect(a - 0.18, h0 - 0.42, b + 0.18, h0 - 0.2))
            reja(x, y, nx, ny, a, b, h0, top, uc)
        hood = opt.get('hood')
        if hood:
            hw = w / 2 + bw + 0.25
            tz = top + (bw if shape == 'rect' else 0.08)
            R(fr, -0.05, opt.get('proud', 0.08) + 0.24, rect(uc - hw, tz + 0.04, uc + hw, tz + 0.26))
    elif kind == 'door':
        sb = opt.get('b', 0.3)
        frame(x, y, nx, ny, o, sb, opt.get('proud', 0.11), fr, sill=False, zbot=h0 - 0.1)
        dm = opt.get('door', 'wood')
        R(dm, bk - 0.03, bk + 0.05, outline(o, 0.02))
        hh = top - h0
        for s in (-1, 1):
            u0, u1 = sorted((uc + s * 0.1, uc + s * (w / 2 - 0.14)))
            R(dm, bk - 0.02, bk + 0.13, rect(u0, h0 + 0.2, u1, h0 + 0.42 * hh))
            R(dm, bk - 0.02, bk + 0.13, rect(u0, h0 + 0.52 * hh, u1, min(h1, h0 + 0.9 * hh) - 0.14))
            R('iron', bk + 0.05, bk + 0.2, rect(uc + s * 0.18 - 0.05, h0 + 0.47 * hh - 0.05, uc + s * 0.18 + 0.05, h0 + 0.47 * hh + 0.05))
        R(dm, bk - 0.02, bk + 0.09, rect(uc - 0.04, h0, uc + 0.04, h1))
        R('stone', bk - 0.05, 0.3, rect(a - 0.22, h0 - 0.26, b + 0.22, h0 + 0.03))
        hw = w / 2 + sb + 0.22
        tz = top + (sb if shape == 'rect' else 0.1)
        R(fr, -0.05, opt.get('proud', 0.11) + 0.22, rect(uc - hw, tz + 0.02, uc + hw, tz + 0.24))
        R(fr, -0.05, opt.get('proud', 0.11) + 0.12, rect(uc - hw + 0.12, tz + 0.24, uc + hw - 0.12, tz + 0.36))
        if shape == 'round':
            R(fr, -0.05, opt.get('proud', 0.11) + 0.16, [(uc - 0.22, top - 0.06), (uc + 0.22, top - 0.06), (uc + 0.3, top + 0.4), (uc - 0.3, top + 0.4)])
    elif kind == 'gate':                              # a church door in its orders of arches
        n, step = opt.get('orders', 2), 0.42
        R('wood', bk - 0.03, bk + 0.06, outline(o, 0.02))
        hh = top - h0
        for s in (-1, 1):
            u0, u1 = sorted((uc + s * 0.12, uc + s * (w / 2 - 0.16)))
            for z0, z1 in ((h0 + 0.25, h0 + 0.33 * hh), (h0 + 0.4 * hh, h0 + 0.66 * hh), (h0 + 0.72 * hh, h1 - 0.1)):
                R('wood', bk - 0.02, bk + 0.15, rect(u0, z0, u1, z1))
        R('wood', bk - 0.02, bk + 0.1, rect(uc - 0.05, h0, uc + 0.05, h1))
        R('stone', bk - 0.05, 0.4, rect(a - 0.3, h0 - 0.3, b + 0.3, h0 + 0.03))
        for k in range(1, n + 1):
            wi, wo = w + 2 * step * (k - 1) + (0.02 if k == 1 else 0.0), w + 2 * step * k
            d1 = 0.12 + 0.22 * k
            R(fr, -0.05, d1, band_shape(uc, wo, wi, h0 - 0.1, h1, shape))
            for s in (-1, 1):
                u = uc + s * (w / 2 + step * (k - 0.5))
                R(fr, -0.05, d1 + 0.1, rect(u - step * 0.5 - 0.06, h1 - 0.35, u + step * 0.5 + 0.06, h1 + 0.02))
        R(fr, -0.05, 0.12 + 0.22 * n + 0.2, [(uc - 0.3, top + step * n - 0.1), (uc + 0.3, top + step * n - 0.1), (uc + 0.4, top + step * n + 0.55),
                                              (uc - 0.4, top + step * n + 0.55)])
    elif kind == 'niche':
        frame(x, y, nx, ny, o, opt.get('b', 0.18), opt.get('proud', 0.12), fr, sill=False)
        R(fr, -0.05, 0.36, rect(a - 0.16, h0 - 0.32, b + 0.16, h0 + 0.02))
        R(fr, -0.05, 0.24, [(a - 0.02, h0 - 0.32), (b + 0.02, h0 - 0.32), (uc + 0.12, h0 - 0.7), (uc - 0.12, h0 - 0.7)])
        r_ = w / 2 - 0.04                             # a scallop shell in its head
        for k in range(7):
            ang = math.pi * (k + 0.5) / 7
            ca, sa = math.cos(ang), math.sin(ang)
            R(fr, bk - 0.01, bk + 0.16, [(uc + 0.08 * ca, h1 + 0.08 * sa), (uc + r_ * math.cos(ang - 0.17), h1 + r_ * math.sin(ang - 0.17)),
                                         (uc + r_ * math.cos(ang + 0.17), h1 + r_ * math.sin(ang + 0.17))])
        R(fr, bk - 0.01, bk + 0.3, rect(uc - w * 0.32, h0, uc + w * 0.32, h0 + 0.22))
    elif kind == 'bell':
        frame(x, y, nx, ny, o, opt.get('b', 0.2), opt.get('proud', 0.1), fr, sill=True)
        px, py = at(x, y, nx, ny, uc, bk + min(0.55, t * 0.5))
        rb = min(0.5, w * 0.33)
        bell(px, py, h1 - 0.1 - 1.05 * rb, rb)
        R('beam', bk + 0.05, min(-0.05, bk + 1.2), rect(uc - 0.07, h1 - 0.12, uc + 0.07, h1 + 0.02))
    elif kind == 'clock':
        r, zc = w / 2, (h0 + h1) / 2
        ring(fr, x, y, nx, ny, uc, zc, r + 0.02, r + 0.34, -0.05, 0.2, n=36)
        ring(fr, x, y, nx, ny, uc, zc, r + 0.12, r + 0.24, -0.05, 0.32, n=36)
        ring(fr, x, y, nx, ny, uc, zc, r - 0.12, r + 0.03, bk - 0.02, bk + 0.3, n=36)
        R('clock', bk - 0.03, bk + 0.08, [(uc + (r - 0.08) * math.cos(2 * math.pi * k / 36), zc + (r - 0.08) * math.sin(2 * math.pi * k / 36)) for k in range(36)])
        for k in range(12):
            ang = 2 * math.pi * k / 12
            ca, sa = math.cos(ang), math.sin(ang)
            r0, r1, hw = r * 0.66, r * (0.84 if k % 3 else 0.88), (0.07 if k % 3 else 0.1)
            R('ink', bk + 0.06, bk + 0.12, [(uc + r0 * ca - hw * sa, zc + r0 * sa + hw * ca), (uc + r1 * ca - hw * sa, zc + r1 * sa + hw * ca),
                                            (uc + r1 * ca + hw * sa, zc + r1 * sa - hw * ca), (uc + r0 * ca + hw * sa, zc + r0 * sa - hw * ca)])
        for ang, ln, hw in ((math.radians(150.0), 0.5, 0.07), (math.radians(80.0), 0.74, 0.05)):
            ca, sa = math.cos(ang), math.sin(ang)
            R('ink', bk + 0.1, bk + 0.16, [(uc - hw * sa - 0.1 * ca, zc + hw * ca - 0.1 * sa), (uc + ln * r * ca, zc + ln * r * sa),
                                           (uc + hw * sa - 0.1 * ca, zc - hw * ca - 0.1 * sa)])
        R('ink', bk + 0.1, bk + 0.2, [(uc + 0.09 * math.cos(2 * math.pi * k / 10), zc + 0.09 * math.sin(2 * math.pi * k / 10)) for k in range(10)])
    elif kind == 'open':
        frame(x, y, nx, ny, o, opt.get('b', 0.18), opt.get('proud', 0.1), fr, sill=opt.get('sill', False))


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


def block(role, x0, y0, x1, y1, zb, zt, t, sides, core_top=None):
    """A block whose skinned sides ({side: columns}) are real walls t thick, pierced by their openings."""
    ins = {s: (t if s in sides else 0.003) for s in 'SWNE'}
    K.box(role, x0 + ins['W'], y0 + ins['S'], x1 - ins['E'], y1 - ins['N'], zb, zt - 0.03 if core_top is None else core_top)
    for s, cols in sides.items():
        fx, fy, nx, ny, L = face_of(x0, y0, x1, y1, s)
        lo, hi = skin_range(s, L, sides, t)
        wall(role, fx, fy, nx, ny, lo, hi, zb, zt, t, cols)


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
    add_prism(bm, [bm.verts.new(A + p) for p in (-sw - sh, sw - sh, sw + sh, -sw + sh)],
              [bm.verts.new(B + p) for p in (-sw - sh, sw - sh, sw + sh, -sw + sh)])


def gable(role, x0, y0, x1, y1, ze, along, pitch=24.0, ov0=0.45, ov1=0.45, ovg0=0.3, ovg1=0.3, th=0.2, course=0.75, lip=0.08,
          fill_role=None, fill_range=None, ridge='ridge'):
    """A pitched roof of tiles in courses, each course's foot standing proud, over a rectangle whose walls stop at
    ze, the ridge running along `along`: its eaves ov0 and ov1 out at the low and high sides, ovg0/ovg1 past the ends,
    the gable ends' walls (fill_role) under it over fill_range, and ridge tiles along its top. Returns the ridge."""
    tp = math.tan(math.radians(pitch))
    if along == 'x':
        p0, p1, a0, a1 = y0, y1, x0, x1
    else:
        p0, p1, a0, a1 = x0, x1, y0, y1
    m, half = (p0 + p1) / 2, (p1 - p0) / 2
    zu = ze - 0.05
    z_ru = zu + half * tp
    ze0, ze1 = zu - ov0 * tp, zu - ov1 * tp

    def slope(pe, z_, n):
        pts = [(pe, z_)]
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            pts.append((pe + (m - pe) * t0, z_ + (z_ru + th - z_) * t0 + lip))
            pts.append((pe + (m - pe) * t1, z_ + (z_ru + th - z_) * t1))
        return pts
    s0 = slope(p0 - ov0, ze0 + th, max(2, round((half + ov0) / course)))
    s1 = slope(p1 + ov1, ze1 + th, max(2, round((half + ov1) / course)))
    shell = s0 + list(reversed(s1))[1:] + [(p1 + ov1, ze1), (m, z_ru), (p0 - ov0, ze0)]
    prism = K.prism_x if along == 'x' else K.prism_y
    prism(role, a0 - ovg0, a1 + ovg1, tidy(shell))
    if fill_role:
        q0, q1 = fill_range or (p0, p1)
        zq = lambda p: zu + (half - abs(p - m)) * tp + 0.08
        pts = [(q0, ze - 0.12), (q1, ze - 0.12), (q1, zq(q1))] + ([(m, zq(m))] if q0 + 0.01 < m < q1 - 0.01 else []) + [(q0, zq(q0))]
        prism(fill_role, a0 + 0.02, a1 - 0.02, pts)
    zt = z_ru + th
    if ridge:
        prism(ridge, a0 - ovg0 - 0.05, a1 + ovg1 + 0.05, [(m - 0.22, zt - 0.12), (m + 0.22, zt - 0.12), (m + 0.13, zt + 0.15), (m - 0.13, zt + 0.15)])
    return zt


def hip_roof(role, x0, y0, x1, y1, ze, pitch=26.0, ov=0.45, course=0.75, lip=0.08, ridge='ridge'):
    """A hipped roof laid in courses, each course a solid ring standing proud of the one above, with ridge tiles up
    its hips and along its ridge. Returns the ridge's height."""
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
            beam(ridge, (ex, ey, z_e + lip + 0.06), (rx, ry, zr + 0.08), 0.3, 0.2)
        if abs(cx1 - cx0) + abs(cy1 - cy0) > 0.1:
            beam(ridge, (cx0, cy0, zr + 0.08), (cx1, cy1, zr + 0.08), 0.34, 0.22)
    return zr


# ------------------------------------------------------------------ trees: jacarandas and patio trees on real trunks
def crown(role, x, y, z, r, seed, lumps=6):
    """A crown of grouped blobs, flat-bottomed and lumpy, never one round ball."""
    cr = random.Random(seed)
    K.blob(role, x, y, z, r * 0.62, 0.72)
    for k in range(lumps):
        a = 2 * math.pi * k / lumps + cr.uniform(-0.3, 0.3)
        o = r * cr.uniform(0.42, 0.62)
        K.blob(role, x + o * math.cos(a), y + o * math.sin(a), z + cr.uniform(-0.25, 0.15) * r, r * cr.uniform(0.38, 0.52), 0.72)
    K.blob(role, x + cr.uniform(-0.2, 0.2) * r, y + cr.uniform(-0.2, 0.2) * r, z + 0.3 * r, r * 0.44, 0.8)


def branchy_tree(name, x, y, h, r, role, seed, limbs=4, green=None):
    """A tree on a real trunk forking into limbs, each limb holding its own group of blobs."""
    tr = random.Random(seed)
    fork = (x + tr.uniform(-0.2, 0.2), y + tr.uniform(-0.2, 0.2), h * 0.36)
    tube(f'{name}Trunk', M['trunk'], [PL.p(x, y, -0.2), PL.p((x + fork[0]) / 2, (y + fork[1]) / 2, h * 0.2), PL.p(*fork)], max(0.16, r * 0.07) * S)
    a0 = tr.uniform(0, 2 * math.pi)
    for k in range(limbs):
        a = a0 + 2 * math.pi * k / limbs + tr.uniform(-0.35, 0.35)
        reach = r * tr.uniform(0.45, 0.62)
        tip = (x + reach * math.cos(a), y + reach * math.sin(a), h * tr.uniform(0.6, 0.7))
        mid = (fork[0] + (tip[0] - fork[0]) * 0.5, fork[1] + (tip[1] - fork[1]) * 0.5, fork[2] + (tip[2] - fork[2]) * 0.62)
        tube(f'{name}Limb{k}', M['trunk'], [PL.p(*fork), PL.p(*mid), PL.p(*tip)], max(0.1, r * 0.04) * S)
        crown(role, tip[0], tip[1], tip[2] + r * 0.22, r * tr.uniform(0.5, 0.62), seed * 7 + k, lumps=5)
        if green and tr.random() < 0.5:
            K.blob(green, tip[0] + tr.uniform(-0.5, 0.5), tip[1] + tr.uniform(-0.5, 0.5), tip[2] - 0.1, r * 0.22, 0.75)


def jacaranda(name, x, y, h=8.0, r=4.2, seed=1):
    """A jacaranda in bloom: a leaning trunk forking low into spreading limbs, an open umbrella of separate violet
    clusters at their tips in two shades, a little green among them, the sky showing between."""
    tr = random.Random(seed)
    fork = (x + tr.uniform(-0.3, 0.3), y + tr.uniform(-0.3, 0.3), h * 0.3)
    tube(f'{name}Trunk', M['trunk'], [PL.p(x, y, -0.2), PL.p((x + fork[0]) / 2, (y + fork[1]) / 2, h * 0.16), PL.p(*fork)], max(0.16, r * 0.06) * S)
    a0 = tr.uniform(0, 2 * math.pi)
    tips = [(fork[0], fork[1], h * 0.86)]
    for k in range(6):
        a = a0 + 2 * math.pi * k / 6 + tr.uniform(-0.3, 0.3)
        reach = r * tr.uniform(0.55, 0.82)
        tip = (x + reach * math.cos(a), y + reach * math.sin(a), h * tr.uniform(0.62, 0.76))
        mid = (fork[0] + (tip[0] - fork[0]) * 0.45, fork[1] + (tip[1] - fork[1]) * 0.45, fork[2] + (tip[2] - fork[2]) * 0.7)
        tube(f'{name}Limb{k}', M['trunk'], [PL.p(*fork), PL.p(*mid), PL.p(*tip)], max(0.09, r * 0.032) * S)
        tips.append(tip)
    for k, (tx, ty, tz) in enumerate(tips):
        for q in range(4 if k else 3):
            role = 'jac' if (k + q) % 3 else 'jac2'
            K.blob(role, tx + tr.uniform(-0.3, 0.3) * r * 0.5, ty + tr.uniform(-0.3, 0.3) * r * 0.5, tz + tr.uniform(-0.1, 0.25) * r * 0.3,
                   r * tr.uniform(0.17, 0.25), 0.62)
        if tr.random() < 0.45:
            K.blob('leafG', tx + tr.uniform(-0.4, 0.4), ty + tr.uniform(-0.4, 0.4), tz - 0.25, r * 0.13, 0.7)
    jr = random.Random(seed + 3)                       # a few fallen flowers under it
    for _ in range(10):
        a, d = jr.uniform(0, 2 * math.pi), jr.uniform(0.5, r * 0.9)
        K.blob('jac', x + d * math.cos(a), y + d * math.sin(a), 0.02, 0.18, 0.25)


# ------------------------------------------------------------------ the houses
GAL = 2.0


def sub(r, side, d0, d1):
    """The part of rectangle r from d0 to d1 metres in from its side."""
    x0, y0, x1, y1 = r
    return {'S': (x0, y0 + d0, x1, y0 + d1), 'N': (x0, y1 - d1, x1, y1 - d0),
            'W': (x0 + d0, y0, x0 + d1, y1), 'E': (x1 - d1, y0, x1 - d0, y1)}[side]


def front_cols(L, hr, h, z0=0.16):
    """A house front's openings: its big door (the zaguan) and its tall grilled windows."""
    n = max(2, round((L - 0.4) / 2.4))
    ucs = [-(L / 2 - 0.35) + (L - 0.7) * (i + 0.5) / n for i in range(n)]
    di = hr.choice(sorted({n // 2, (n - 1) // 2}))
    cols = []
    for i, uc in enumerate(ucs):
        if i == di:
            shape = 'round' if hr.random() < 0.5 else 'rect'
            w = 1.9 if L > 6.0 else (1.6 if L > 5.2 else 1.4)
            top = min(3.7, h - 1.25)
            h1 = top - w / 2 if shape == 'round' else top
            dm = hr.choice(('wood', 'wood', 'wood', 'woodG', 'woodB'))
            cols.append((uc - w / 2 - 0.05, uc + w / 2 + 0.05, [(uc, w, z0, h1, shape, 'door', {'door': dm})]))
        else:
            top = min(3.45, h - 1.3)
            cols.append((uc - 0.62, uc + 0.62, [(uc, 1.15, z0 + 0.95, top, 'rect', 'reja', {'shutters': hr.random() < 0.35})]))
    return cols


def side_cols(L, hr, h, n=1):
    ucs = [-L / 2 + L * (i + 0.5) / n for i in range(n)]
    return [(uc - 0.62, uc + 0.62, [(uc, 1.1, 1.1, min(3.4, h - 1.3), 'rect', 'reja', {'shutters': hr.random() < 0.4})]) for uc in ucs]


def dress(wk, zk, x, y, nx, ny, lo, hi, h, cols, rafters_ov=0.0, pitch=24.0, lamp=False, hr=None):
    """A dressed house front's paint and plaster: the painted base broken at the doors, corner pilasters, the cornice,
    the rafters under the tiled eaves, an iron lantern."""
    R = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    doors = sorted((A, B) for A, B, ops in cols if any(o[5] == 'door' for o in ops))
    cur = lo
    for A, B in doors + [(hi + 0.3, hi + 0.3)]:
        if A - 0.32 > cur + 0.05:
            R(f'z{zk}', -0.05, 0.05, rect(cur, -0.1, A - 0.32, 1.0))
            R(f'z{zk}', -0.05, 0.08, rect(cur, 1.0, A - 0.32, 1.12))
        cur = B + 0.32
    for u in (lo + 0.27, hi - 0.27):
        R('trim', -0.05, 0.12, rect(u - 0.27, 1.0, u + 0.27, h - 0.6))
        R('trim', -0.05, 0.17, rect(u - 0.33, h - 0.85, u + 0.33, h - 0.6))
    R('trim', -0.05, 0.14, rect(lo, h - 0.62, hi, h - 0.42))
    R('trim', -0.05, 0.24, rect(lo, h - 0.42, hi, h - 0.24))
    if rafters_ov:
        tp = math.tan(math.radians(pitch))
        zu = h - 0.05
        top = lambda d: zu - d * tp - 0.015
        u = lo + 0.3
        while u < hi - 0.2:
            px, py = at(x, y, nx, ny, u)
            dd = rafters_ov - 0.12
            K.side_prism('beam', px, py, nx, ny, 0.13, [(-0.05, top(-0.05)), (dd, top(dd)), (dd, top(dd) - 0.14), (-0.05, top(-0.05) - 0.18)])
            u += 0.6
    if lamp and hr is not None:
        u = lo + 0.9 if hr.random() < 0.5 else hi - 0.9
        px, py = at(x, y, nx, ny, u)
        K.side_prism('iron', px, py, nx, ny, 0.07, [(-0.05, 3.95), (0.62, 3.95), (0.62, 4.04), (-0.05, 4.04)])
        K.side_prism('iron', px, py, nx, ny, 0.07, [(-0.05, 3.6), (0.05, 3.6), (0.5, 3.98), (0.4, 3.98)])
        lx, ly = at(x, y, nx, ny, u, 0.55)
        K.box('iron', lx - 0.17, ly - 0.17, lx + 0.17, ly + 0.17, 3.86, 3.94)
        K.box('lampGlass', lx - 0.13, ly - 0.13, lx + 0.13, ly + 0.13, 3.42, 3.86)
        K.box('iron', lx - 0.17, ly - 0.17, lx + 0.17, ly + 0.17, 3.36, 3.43)


def gallery_posts(r, front, deep, gal, h):
    """The patio gallery: posts on stone bases along its edge, the beam on them, its raised floor."""
    gr = sub(r, front, deep, deep + gal)
    K.box('stone', *gr, -0.2, 0.14)
    edge = sub(r, front, deep + gal - 0.32, deep + gal - 0.1)
    x0, y0, x1, y1 = edge
    K.box('beam', x0, y0, x1, y1, h - 0.36, h - 0.09)
    along_x = front in 'SN'
    L = (x1 - x0) if along_x else (y1 - y0)
    n = max(1, round((L - 1.0) / 2.3))
    for k in range(n + 1):
        s = 0.55 + (L - 1.1) * k / n
        cx, cy = (x0 + s, (y0 + y1) / 2) if along_x else ((x0 + x1) / 2, y0 + s)
        K.box('stone', cx - 0.2, cy - 0.2, cx + 0.2, cy + 0.2, 0.1, 0.45)
        K.box('beam', cx - 0.11, cy - 0.11, cx + 0.11, cy + 0.11, 0.4, h - 0.34)
        K.box('beam', cx - 0.4 if along_x else cx - 0.12, cy - 0.12 if along_x else cy - 0.4, cx + 0.4 if along_x else cx + 0.12,
              cy + 0.12 if along_x else cy + 0.4, h - 0.48, h - 0.35)


def patio_life(pr, hr, kind, name):
    """What grows and plays in a patio: a fountain, a tree or a jacaranda, potted plants along its walls."""
    x0, y0, x1, y1 = pr
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    small = min(x1 - x0, y1 - y0)
    if kind == 'jac':
        jacaranda(name + 'Jac', cx, cy, h=7.6, r=3.8, seed=hr.randrange(1000))
    elif kind == 'tree':
        branchy_tree(name + 'Tree', cx, cy, 5.6, 2.6, 'leafD', hr.randrange(1000), limbs=3)
    elif kind == 'fountain' and small > 2.4:
        oc = [(cx + 0.95 * math.cos(math.pi / 8 + math.pi * k / 4), cy + 0.95 * math.sin(math.pi / 8 + math.pi * k / 4)) for k in range(8)]
        K.band('stone', oc, -0.1, 0.55, 0.22)
        K.solid('water', offset_outline(oc, 0.02), -0.1, 0.42)
        lathe(name + 'Pila', MATS['stone'], [(0.18 * S, 0.0), (0.14 * S, 0.7 * S), (0.42 * S, 0.85 * S), (0.42 * S, 0.98 * S), (0.1 * S, 1.0 * S),
                                             (0.08 * S, 1.3 * S), (0.0, 1.38 * S)], PL.p(cx, cy, 0.3), segs=16)
    for _ in range(int(small * 1.6) + 2):              # pots of plants by the walls
        side = hr.randrange(4)
        u = hr.uniform(0.15, 0.85)
        px = x0 + 0.45 if side == 0 else x1 - 0.45 if side == 1 else x0 + (x1 - x0) * u
        py = y0 + 0.45 if side == 2 else y1 - 0.45 if side == 3 else y0 + (y1 - y0) * u
        K.box('pot', px - 0.2, py - 0.2, px + 0.2, py + 0.2, 0.0, 0.42)
        K.blob(hr.choice(('leafG', 'leafD', 'leafG')), px, py, 0.7, hr.uniform(0.32, 0.45), 0.85)


def house(name, r, front, h, wk, zk, rk, seed, deep=6.0, gal=GAL, roof='gable', ends=(False, False), dress_sides=(), back=0.0,
          patio='fountain', lamp=True, ov_front=0.8):
    """A one-storey colonial house in rectangle r, its street front on `front`: the front wing with its dressed front,
    the gallery on posts round the patio behind, the patio and its walls, a back wing when `back` is given."""
    hr = random.Random(seed)
    role = f'w{wk}'
    D = (r[3] - r[1]) if front in 'SN' else (r[2] - r[0])
    deep = min(deep, D)
    gal = min(gal, D - deep)
    wing = sub(r, front, 0.0, deep)
    BUILT.append(tuple(r))
    sides = {}
    fx, fy, nx, ny, L = face_of(*wing, front)
    front_seen = seen(nx, ny)
    if front_seen:
        sides[front] = front_cols(L - 0.6, hr, h)
    for s in dress_sides:
        sx, sy, snx, sny, sL = face_of(*wing, s)
        if seen(snx, sny):
            sides[s] = side_cols(sL - 1.4, hr, h, n=max(1, int((sL - 1.0) / 3.2)))
    block(role, *wing, -0.3, h, 0.45, sides)
    for s, cols in sides.items():
        sx, sy, snx, sny, sL = face_of(*wing, s)
        lo, hi = skin_range(s, sL, sides, 0.45)
        dress(wk, zk, sx, sy, snx, sny, lo, hi, h, cols, rafters_ov=ov_front if s == front else 0.0, lamp=lamp and s == front, hr=hr)
    along = 'x' if front in 'SN' else 'y'
    span = sub(r, front, 0.0, deep + gal)
    if roof == 'hip':
        hip_roof(f'r{along}{rk}', *span, h, pitch=25.0, ov=ov_front)
    else:
        lo_side = front in 'SW'                       # the front lies at the span's low side
        ov0, ov1 = (ov_front, 0.35) if lo_side else (0.35, ov_front)
        a, b = (span[1], span[3]) if along == 'x' else (span[0], span[2])
        fr_ = (a, a + deep) if lo_side else (b - deep, b)
        gable(f'r{along}{rk}', *span, h, along, pitch=24.0, ov0=ov0, ov1=ov1, ovg0=0.3 if ends[0] else -0.02, ovg1=0.3 if ends[1] else -0.02,
              fill_role=role, fill_range=fr_)
    if gal > 0.5:
        gallery_posts(r, front, deep, gal, h)
    rest = D - deep - gal
    if back > 0.5 and rest > back + 2.0:
        bw = sub(r, front, D - back, D)
        K.box(role, *bw, -0.3, h - 0.6)
        b_along = along
        gable(f'r{b_along}{(rk + 1) % 3}', *bw, h - 0.6, b_along, pitch=24.0, ov0=0.35, ov1=0.35, ovg0=-0.02, ovg1=-0.02, fill_role=role)
        rest -= back
    if rest > 1.8:
        pr = sub(r, front, deep + gal, deep + gal + rest)
        PATIOS.append((*pr, hr.random() < 0.6))
        px0, py0, px1, py1 = pr
        hw = 2.6 + 0.5 * hr.random()
        if along == 'x':
            K.box(role, px0, py0, px0 + 0.35, py1, -0.3, hw)
            K.box(role, px1 - 0.35, py0, px1, py1, -0.3, hw + 0.05)
            K.box('trim', px0 - 0.05, py0, px0 + 0.4, py1, hw - 0.03, hw + 0.12)
            K.box('trim', px1 - 0.4, py0, px1 + 0.05, py1, hw + 0.02, hw + 0.17)
            if back <= 0.5:
                yb = py1 if front == 'S' else py0
                K.box(role, px0 + 0.35, min(yb, yb + (0.35 if front == 'N' else -0.35)), px1 - 0.35, max(yb, yb + (0.35 if front == 'N' else -0.35)), -0.3, hw - 0.1)
        else:
            K.box(role, px0, py0, px1, py0 + 0.35, -0.3, hw)
            K.box(role, px0, py1 - 0.35, px1, py1, -0.3, hw + 0.05)
            K.box('trim', px0, py0 - 0.05, px1, py0 + 0.4, hw - 0.03, hw + 0.12)
            K.box('trim', px0, py1 - 0.4, px1, py1 + 0.05, hw + 0.02, hw + 0.17)
            if back <= 0.5:
                xb = px1 if front == 'W' else px0
                K.box(role, min(xb, xb + (0.35 if front == 'E' else -0.35)), py0 + 0.35, max(xb, xb + (0.35 if front == 'E' else -0.35)), py1 - 0.35, -0.3, hw - 0.1)
        patio_life((px0 + 0.4, py0 + 0.4, px1 - 0.4, py1 - 0.4), hr, patio, name)
    if hr.random() < 0.35 and front_seen:             # bougainvillea spilling over the front's eave end
        u = (hr.uniform(-0.4, -0.25) if hr.random() < 0.5 else hr.uniform(0.25, 0.4)) * L
        for q in range(6):
            px, py = at(fx, fy, nx, ny, u + hr.uniform(-0.6, 0.6), hr.uniform(0.2, 0.45))
            K.blob('bougain', px, py, h - 0.6 - hr.uniform(0.0, 1.8) * q / 5, hr.uniform(0.28, 0.42), 0.85)


# the front row along the cross street, each house facing the camera
HOUSES = [
    ('h1', (-12.6, FY, -FX, FY + 7.5), 'S', 5.6, 0, 1, 0, dict(deep=7.5, gal=0.0, roof='hip')),
    ('h2', (-19.2, FY, -12.6, FY + 7.5), 'S', 5.2, 2, 5, 1, dict(roof='hip', dress_sides=('W',))),
    ('h5', (FX, FY, 12.6, FY + 7.5), 'S', 5.4, 5, 1, 2, dict(deep=7.5, gal=0.0, roof='hip', dress_sides=('W',))),
    ('h6', (12.6, FY, 19.2, FY + 7.5), 'S', 5.9, 7, 4, 0, dict(roof='hip')),
    # along the Calle del Arco, before the arch
    ('h3', (-15.6, FY + 7.5, -FX, -12.8), 'E', 5.3, 6, 0, 1, dict(patio='jac')),
    ('h4', (-15.6, -12.8, -FX, AY0), 'E', 5.8, 3, 2, 2, dict(ends=(False, False), patio='fountain')),
    ('h7', (FX, FY + 7.5, 15.6, -12.8), 'W', 5.5, 1, 5, 0, dict(patio='tree')),
    ('h8', (FX, -12.8, 15.6, AY0), 'W', 5.1, 4, 1, 1, dict(patio='fountain')),
    # and beyond it, up to the square before La Merced
    ('h9', (-15.6, AY1, -FX, 4.3), 'E', 5.6, 8, 3, 2, dict(patio='tree')),
    ('h10', (-15.6, 4.3, -FX, PY0), 'E', 5.2, 0, 1, 0, dict(patio='fountain')),
    ('h11', (FX, AY1, 13.6, 4.3), 'W', 5.7, 2, 4, 1, dict(patio='jac')),
    ('h12', (FX, 4.3, 13.6, PY0), 'W', 5.3, 9, 0, 2, dict(patio='tree', ends=(False, True))),
]
for nm_, r_, fr_, h_, wk_, zk_, rk_, kw in HOUSES:
    house(nm_, r_, fr_, h_, wk_, zk_, rk_, seed=hash(nm_) & 0xffff, **kw)

# ------------------------------------------------------------------ the Arco de Santa Catalina
AR, SPR = 3.3, 4.6                                    # the passage's half width and spring: its crown at 7.9
ZE, ZT = 9.4, 13.2                                    # the entablature's top, the top cornice's
AD = AY1 - AY0
ACY = (AY0 + AY1) / 2
BUILT.append((-AX, AY0, AX, AY1))
prof = [(-AX, -0.3), (-AR, -0.3), (-AR, SPR)] + [(-AR * math.cos(math.pi * k / 28), SPR + AR * math.sin(math.pi * k / 28)) for k in range(1, 28)] \
    + [(AR, SPR), (AR, -0.3), (AX, -0.3), (AX, 9.1), (-AX, 9.1)]
K.prism_y('arco', AY0, AY1, prof)
small = lambda uc, z0=10.2: (uc - 0.6, uc + 0.6, [(uc, 0.85, z0, z0 + 1.3, 'rect', 'small', {'frame': 'arcoT', 'sash': 'wood', 'b': 0.15, 'proud': 0.1})])
block('arco', -AX, AY0, AX, AY1, 8.9, ZT, 0.4, {'S': [small(u) for u in (-6.5, -2.0, 0.0, 2.0, 6.5)],
                                               'N': [small(u) for u in (-6.5, -2.0, 0.0, 2.0, 6.5)],
                                               'W': [small(0.0)]})
for (fx, fy, nx, ny) in ((0.0, AY0, 0.0, -1.0), (0.0, AY1, 0.0, 1.0)):
    R = lambda role, d0, d1, prof_: K.relief(role, fx, fy, nx, ny, d0, d1, prof_)
    for u in (-8.45, -4.55, 4.55, 8.45):              # the paired pilasters: bases, shafts, capitals
        R('arcoT', -0.1, 0.32, rect(u - 0.45, 0.6, u + 0.45, 8.0))
        R('arcoT', -0.1, 0.42, rect(u - 0.56, 0.0, u + 0.56, 0.62))
        R('arcoT', -0.1, 0.38, rect(u - 0.52, 0.62, u + 0.52, 0.85))
        R('arcoT', -0.1, 0.42, rect(u - 0.55, 7.75, u + 0.55, 8.05))
        R('arcoT', -0.1, 0.5, rect(u - 0.62, 8.05, u + 0.62, 8.32))
        R('arcoT', -0.1, 0.26, rect(u - 0.36, ZE + 0.25, u + 0.36, ZT - 0.95))
        R('arcoT', -0.1, 0.34, rect(u - 0.44, ZT - 0.95, u + 0.44, ZT - 0.78))
    R('arcoT', -0.1, 0.2, band_shape(0.0, 2 * (AR + 0.62), 2 * AR + 0.02, 0.0, SPR, 'round'))       # the archivolt
    R('arcoT', -0.1, 0.3, band_shape(0.0, 2 * (AR + 0.78), 2 * (AR + 0.6), 0.85, SPR, 'round'))
    R('arcoT', -0.1, 0.48, [(-0.42, SPR + AR - 0.05), (0.42, SPR + AR - 0.05), (0.58, SPR + AR + 1.05), (-0.58, SPR + AR + 1.05)])   # keystone
    R('arcoT', -0.1, 0.56, rect(-0.66, SPR + AR + 1.05, 0.66, SPR + AR + 1.25))
    for s in (-1, 1):                                 # the imposts' fronts
        R('arcoT', -0.1, 0.38, rect(*sorted((s * AR, s * (AR + 0.85))), SPR - 0.42, SPR))
    R('arcoT', -0.1, 0.1, rect(-AX, -0.3, -3.55 - 0.02, 0.62))    # the plinth's band either side
    R('arcoT', -0.1, 0.1, rect(3.57, -0.3, AX, 0.62))
for s in (-1, 1):                                     # inside the passage: the imposts and the plinth along each pier
    K.relief('arcoT', s * AR, ACY, -s, 0.0, -0.1, 0.18, rect(-AD / 2, SPR - 0.42, AD / 2, SPR))
    K.relief('arcoT', s * AR, ACY, -s, 0.0, -0.1, 0.1, rect(-AD / 2, -0.3, AD / 2, 0.62))
OUT = [(-AX, AY0), (AX, AY0), (AX, AY1), (-AX, AY1)]
for nx_, x_ in ((-1.0, -AX), (1.0, AX)):              # pilasters round the corners on the sides
    for yy in (AY0 + 0.45, AY1 - 0.45):
        K.relief('arcoT', x_, yy, nx_, 0.0, -0.1, 0.32, rect(-0.45, 0.6, 0.45, 8.0))
        K.relief('arcoT', x_, yy, nx_, 0.0, -0.1, 0.26, rect(-0.36, ZE + 0.25, 0.36, ZT - 0.95))
K.band('arcoT', OUT, 8.3, 8.68, 0.3)                  # the entablature: architrave, frieze, cornice
K.band('arco', OUT, 8.67, 8.95, 0.12)
K.cornice('arcoT', OUT, ZE, out=0.62, h=0.5)
K.band('arcoT', OUT, ZE - 0.02, ZE + 0.12, 0.2)
K.cornice('arcoT', OUT, ZT, out=0.72, h=0.85)         # the top cornice
K.box('arco', -AX + 0.1, AY0 + 0.1, AX - 0.1, AY1 - 0.1, ZT - 0.1, ZT + 0.5)
hip_roof('rx0', -AX, AY0, AX, AY1, ZT + 0.45, pitch=28.0, ov=0.5)
# a lantern hanging in the passage
cylinder('archLanternChain', MATS['iron'], 0.03 * S, 1.3 * S, PL.p(0.0, ACY, SPR + AR - 1.25), segs=6)
K.box('iron', -0.2, ACY - 0.2, 0.2, ACY + 0.2, SPR + AR - 1.32, SPR + AR - 1.24)
K.box('lampGlass', -0.15, ACY - 0.15, 0.15, ACY + 0.15, SPR + AR - 1.75, SPR + AR - 1.32)
K.box('iron', -0.2, ACY - 0.2, 0.2, ACY + 0.2, SPR + AR - 1.82, SPR + AR - 1.74)

# the clock tower on the arch
TX, TY0, TY1, TZ0, TZ1 = 2.5, AY0 + 0.55, AY1 - 0.55, 13.0, 18.7
TCY = (TY0 + TY1) / 2
clock = [(-1.32, 1.32, [(0.0, 2.5, 15.05, 17.55, 'circle', 'clock', {'frame': 'arcoT'})])]
bellc = [(-0.6, 0.6, [(0.0, 0.85, 15.1, 16.6, 'round', 'bell', {'frame': 'arcoT', 'b': 0.16})])]
block('arco', -TX, TY0, TX, TY1, TZ0, TZ1, 0.3, {'S': clock, 'N': clock, 'W': bellc, 'E': bellc})
TOUT = [(-TX, TY0), (TX, TY0), (TX, TY1), (-TX, TY1)]
for s_ in 'SNWE':
    fx, fy, nx, ny, L = face_of(-TX, TY0, TX, TY1, s_)
    for u in (-L / 2 + 0.25, L / 2 - 0.25):
        K.relief('arcoT', fx, fy, nx, ny, -0.1, 0.22, rect(u - 0.25, 14.3, u + 0.25, TZ1 - 0.55))
        K.relief('arcoT', fx, fy, nx, ny, -0.1, 0.3, rect(u - 0.31, TZ1 - 0.72, u + 0.31, TZ1 - 0.55))
K.band('arcoT', TOUT, 14.0, 14.38, 0.2)
K.cornice('arcoT', TOUT, TZ1 + 0.1, out=0.48, h=0.62)
for sx in (-1, 1):                                    # urns on the cornice's corners
    for yy in (TY0 - 0.12, TY1 + 0.12):
        K.box('arcoT', sx * (TX + 0.12) - 0.2, yy - 0.2, sx * (TX + 0.12) + 0.2, yy + 0.2, TZ1 + 0.08, TZ1 + 0.4)
        lathe(f'towerUrn{sx}{yy:.0f}', MATS['arcoT'], [(r * S, z * S) for r, z in ((0.16, 0.0), (0.26, 0.18), (0.24, 0.38), (0.1, 0.5), (0.13, 0.62), (0.0, 0.72))],
              PL.p(sx * (TX + 0.12), yy, TZ1 + 0.4), segs=12, smooth=True)
# the attic with its scrolls, the octagonal cupola, the open lantern, ball and cross
K.box('arco', -1.85, TCY - 1.25, 1.85, TCY + 1.25, TZ1 - 0.2, TZ1 + 0.75)
K.band('arcoT', [(-1.85, TCY - 1.25), (1.85, TCY - 1.25), (1.85, TCY + 1.25), (-1.85, TCY + 1.25)], TZ1 + 0.62, TZ1 + 0.82, 0.12)
for sx in (-1, 1):
    K.relief('arcoT', sx * 1.85, TCY, sx, 0.0, -0.1, 0.55, [(-1.1, TZ1 + 0.1), (1.1, TZ1 + 0.1), (1.1, TZ1 + 0.3)] +
             [(0.75 * math.cos(math.pi * k / 10), TZ1 + 0.3 + 0.45 * math.sin(math.pi * k / 10)) for k in range(11)] + [(-1.1, TZ1 + 0.3)])
CZ = TZ1 + 0.82
lathe('cupolaDrum', MATS['arco'], [(1.32 * S, 0.0), (1.32 * S, 0.8 * S)], PL.p(0.0, TCY, CZ), segs=8)
lathe('cupolaDrumCornice', MATS['arcoT'], [(1.32 * S, 0.0), (1.48 * S, 0.08 * S), (1.48 * S, 0.24 * S), (1.3 * S, 0.3 * S)], PL.p(0.0, TCY, CZ + 0.62), segs=8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    K.relief('arcoT', 1.22 * math.cos(a), TCY + 1.22 * math.sin(a), math.cos(a), math.sin(a), -0.05, 0.08,
             rect(-0.18, 0.12 + CZ, 0.18, 0.55 + CZ))
DOME = [(1.36 * math.cos(t * math.pi / 2) ** 0.8, 1.55 * math.sin(t * math.pi / 2)) for t in [k / 10 for k in range(11)]]
DOME[-1] = (0.0, DOME[-1][1])
lathe('cupola', MATS['arco'], [(r * S, z * S) for r, z in DOME], PL.p(0.0, TCY, CZ + 0.9), segs=8)
for k in range(8):
    a = 2 * math.pi * k / 8
    tube(f'cupolaRib{k}', MATS['arcoT'], [PL.p((r + 0.05) * math.cos(a), TCY + (r + 0.05) * math.sin(a), CZ + 0.9 + z) for r, z in DOME[:-2]], 0.08 * S)
LZ = CZ + 0.9 + 1.5
lathe('lanternBase', MATS['arcoT'], [(0.62 * S, 0.0), (0.62 * S, 0.14 * S), (0.0, 0.14 * S)], PL.p(0.0, TCY, LZ - 0.05), segs=16)
for k in range(8):
    a = 2 * math.pi * k / 8
    K.box('arcoT', 0.44 * math.cos(a) - 0.07, TCY + 0.44 * math.sin(a) - 0.07, 0.44 * math.cos(a) + 0.07, TCY + 0.44 * math.sin(a) + 0.07, LZ + 0.08, LZ + 0.92)
lathe('lanternCap', MATS['arcoT'], [(0.64 * S, 0.0), (0.64 * S, 0.14 * S), (0.0, 0.14 * S)], PL.p(0.0, TCY, LZ + 0.9), segs=16)
lathe('lanternDome', MATS['arco'], [(r * S, z * S) for r, z in ((0.52, 0.0), (0.46, 0.22), (0.3, 0.42), (0.0, 0.52))], PL.p(0.0, TCY, LZ + 1.03), segs=16, smooth=True)
lathe('lanternBall', MATS['gilt'], [(0.0, 0.0), (0.18 * S, 0.06 * S), (0.2 * S, 0.22 * S), (0.0, 0.36 * S)], PL.p(0.0, TCY, LZ + 1.5), segs=12, smooth=True)
cylinder('crossV', MATS['iron'], 0.07 * S, 1.2 * S, PL.p(0.0, TCY, LZ + 1.8), segs=6)
bar('crossH', MATS['iron'], PL.p(-0.38, TCY, LZ + 2.65), PL.p(0.38, TCY, LZ + 2.65), 0.11 * S)

# the low wings either side of the arch, stepping down to the houses
for s in (-1, 1):
    x0, x1 = sorted((s * AX, s * 15.6))
    BUILT.append((x0, AY0 + 0.3, x1, AY1 - 0.3))
    wc = [(-1.6 - 0.62, -1.6 + 0.62, [(-1.6, 1.1, 2.4, 4.3, 'rect', 'reja', {})]), (1.6 - 0.62, 1.6 + 0.62, [(1.6, 1.1, 2.4, 4.3, 'rect', 'reja', {})])]
    block('arco', x0, AY0 + 0.3, x1, AY1 - 0.3, -0.3, 6.6, 0.42, {'S': wc})
    fx, fy, nx, ny, L = face_of(x0, AY0 + 0.3, x1, AY1 - 0.3, 'S')
    K.relief('arcoT', fx, fy, nx, ny, -0.05, 0.14, rect(-L / 2, 6.0, L / 2, 6.2))
    K.relief('arcoT', fx, fy, nx, ny, -0.05, 0.08, rect(-L / 2, -0.3, L / 2, 0.7))
    hip_roof('ry1' if s < 0 else 'ry2', x0, AY0 + 0.3, x1, AY1 - 0.3, 6.6, pitch=25.0, ov=0.45)

# ------------------------------------------------------------------ La Merced at the end of the street
MY = PY1                                              # its front
MW, TW = 6.3, 3.8                                     # the front's half width between the towers, a tower's width
MTY0, MTY1 = MY - 0.6, MY + 3.6                       # the towers stand a little forward
NAVE1 = 28.0
MERCED = (-MW - TW, MTY0, MW + TW, NAVE1)
BUILT.append(MERCED)
MZ1, MZ2 = 6.4, 11.6                                  # the tiers' cornices


def merced_cols():
    door = (-1.55, 1.55, [(0.0, 2.6, 0.45, 4.0, 'round', 'gate', {'frame': 'mercedT', 'orders': 2}),
                          (0.0, 1.7, 7.3, 9.2, 'round', 'win', {'frame': 'mercedT', 'b': 0.22, 'proud': 0.14, 'sash': 'wood'})])
    cols = [door]
    for u in (-3.65, 3.65):
        cols.append((u - 0.62, u + 0.62, [(u, 1.0, 1.8, 3.9, 'round', 'niche', {'frame': 'mercedT'}),
                                          (u, 1.0, 7.6, 9.3, 'round', 'niche', {'frame': 'mercedT'})]))
    return cols


NWY = (MY + 1.2 + NAVE1) / 2                         # the nave's west face: u runs to -y from here
NAVE_W = [(NWY - y - 0.68, NWY - y + 0.68, [(NWY - y, 1.2, 5.2, 7.4, 'round', 'win', {'frame': 'mercedT'})]) for y in (23.05, 26.1)]
block('merced', -MW, MY, MW, MY + 1.2, -0.3, MZ2, 0.55, {'S': merced_cols()})          # the front, a screen wall
block('merced', -MW + 0.3, MY + 1.2, MW - 0.3, NAVE1, -0.3, 10.4, 0.5, {'W': NAVE_W})   # the nave behind it
gable('ry0', -MW + 0.3, MY + 1.2, MW - 0.3, NAVE1, 10.4, 'y', pitch=26.0, ov0=0.5, ov1=0.5, ovg0=0.0, ovg1=0.4, fill_role='merced')
for yy in (21.5, 24.6, 27.6):                         # buttresses down the nave's west side
    K.side_prism('merced', -MW + 0.3, yy, -1.0, 0.0, 1.3, [(-0.3, -0.3), (1.4, -0.3), (1.4, 6.0), (0.7, 8.2), (0.7, 9.4), (-0.3, 10.2)])
    K.side_prism('mercedT', -MW + 0.3, yy, -1.0, 0.0, 1.42, [(1.3, 5.8), (1.52, 5.8), (1.52, 6.05), (1.3, 6.05)])
# the front: columns wrapped in stucco, entablatures, panels of ornament
FR = lambda role, d0, d1, prof_: K.relief(role, 0.0, MY, 0.0, -1.0, d0, d1, prof_)
FR('mercedT', -0.1, 0.12, rect(-MW, -0.3, MW, 0.45))
for z0, z1 in ((0.45, MZ1 - 0.9), (MZ1 + 0.45, MZ2 - 0.85)):
    for u in (-5.3, -2.15, 2.15, 5.3):                 # engaged columns: base, shaft, capital
        cx, cy = u, MY - 0.12
        bm = K.bm('merced')
        bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.36 * S, radius2=0.33 * S, depth=(z1 - z0 - 0.7) * S,
                              matrix=Matrix.Translation(PL.p(cx, cy, (z0 + z1) / 2)))
        bt = K.bm('mercedT')
        for zz, r0, r1, hh in ((z0 + 0.12, 0.52, 0.5, 0.24), (z0 + 0.32, 0.46, 0.44, 0.16), (z1 - 0.3, 0.4, 0.5, 0.2), (z1 - 0.12, 0.56, 0.56, 0.24)):
            bmesh.ops.create_cone(bt, cap_ends=True, segments=16, radius1=r0 * S, radius2=r1 * S, depth=hh * S, matrix=Matrix.Translation(PL.p(cx, cy, zz)))
        K.box('mercedT', cx - 0.55, cy - 0.55, cx + 0.55, cy + 0.12, z0 - 0.02, z0 + 0.08)
        zz, ring_ = z0 + 0.6, 0
        while zz < z1 - 0.55:                         # the stucco: rings and a lattice of studs round the shaft
            bmesh.ops.create_cone(bt, cap_ends=True, segments=16, radius1=0.4 * S, radius2=0.4 * S, depth=0.09 * S, matrix=Matrix.Translation(PL.p(cx, cy, zz)))
            for j in range(7):
                a = math.pi * (0.08 + 0.84 * (j + 0.5 * (ring_ % 2)) / 7) + math.pi
                K.blob('mercedT', cx + 0.37 * math.cos(a), cy + 0.37 * math.sin(a), zz + 0.21, 0.09, 1.2)
            zz += 0.42
            ring_ += 1
    FR('mercedT', -0.1, 0.62, rect(-MW - 0.1, z1, MW + 0.1, z1 + 0.22))
    FR('merced', -0.1, 0.5, rect(-MW, z1 + 0.22, MW, z1 + 0.5))
    FR('mercedT', -0.1, 0.78, rect(-MW - 0.25, z1 + 0.5, MW + 0.25, z1 + 0.72))
    FR('mercedT', -0.1, 0.9, rect(-MW - 0.35, z1 + 0.72, MW + 0.35, z1 + 0.85))
    for u0, u1 in ((-4.85, -2.6), (2.6, 4.85)):        # the panels round the niches: studs of white ornament
        for zz in [z0 + 0.4 + 0.55 * k for k in range(int((z1 - z0 - 0.6) / 0.55))]:
            for uu in (u0 + 0.25, u1 - 0.25):
                FR('mercedT', -0.05, 0.1, [(uu, zz - 0.17), (uu + 0.13, zz), (uu, zz + 0.17), (uu - 0.13, zz)])
# the crest over the top tier: its curved outline edged in white, a niche, scrolls, urns and the cross
CR = [(3.9, MZ2 + 0.85), (3.9, MZ2 + 1.3)] + [(3.9 - 1.6 * math.sin(t * math.pi / 2), MZ2 + 1.3 + 1.2 * (1 - math.cos(t * math.pi / 2))) for t in [k / 8 for k in range(1, 9)]] \
    + [(2.3 - 0.9 * t, MZ2 + 2.5 + 0.9 * t) for t in (0.5, 1.0)] + [(1.4 * math.cos(t * math.pi / 2), MZ2 + 3.4 + 0.9 * math.sin(t * math.pi / 2)) for t in [k / 6 for k in range(7)]]
CR_FULL = CR + [(-u, z) for u, z in reversed(CR[:-1])]
NI = (0.0, 1.1, MZ2 + 1.25, MZ2 + 2.4)
ni_path = [(0.0, MZ2 + 0.85), (0.0, NI[2]), (-0.55, NI[2]), (-0.55, NI[3])] + [(-0.55 * math.cos(math.pi * k / 10), NI[3] + 0.55 * math.sin(math.pi * k / 10)) for k in range(1, 6)]
for s in (-1, 1):                                     # each half of the crest's wall round the niche
    half = [(s * u, z) for u, z in CR if u >= 0.0]
    poly = tidy(list(reversed(half)) + [(s * abs(u), z) for u, z in ni_path])
    FR('merced', -0.55, 0.0, poly)
FR('merced', -0.85, -0.5, tidy(CR_FULL))
for a_, b_ in zip(CR_FULL, CR_FULL[1:]):              # the moulded edge along its top
    du, dz = b_[0] - a_[0], b_[1] - a_[1]
    ln = math.hypot(du, dz) or 1.0
    pu, pz = dz / ln * 0.22, -du / ln * 0.22          # outward, the outline running clockwise
    FR('mercedT', -0.4, 0.2, [(a_[0], a_[1] - 0.05), (b_[0], b_[1] - 0.05), (b_[0] + pu, b_[1] + pz), (a_[0] + pu, a_[1] + pz)])
fill(0.0, MY, 0.0, -1.0, 0.55, (0.0, 1.1, NI[2], NI[3], 'round', 'niche', {'frame': 'mercedT'}))
for u in (-MW + 0.1, -3.9, 3.9, MW - 0.1):            # urns along the top cornice
    K.box('mercedT', u - 0.25, MY - 0.55, u + 0.25, MY - 0.05, MZ2 + 0.85, MZ2 + 1.2)
    lathe(f'mercedUrn{u:.0f}', MATS['mercedT'], [(r * S, z * S) for r, z in ((0.2, 0.0), (0.34, 0.25), (0.3, 0.5), (0.12, 0.62), (0.16, 0.78), (0.0, 0.92))],
          PL.p(u, MY - 0.3, MZ2 + 1.2), segs=12, smooth=True)
cylinder('mercedCrossV', MATS['iron'], 0.08 * S, 1.5 * S, PL.p(0.0, MY - 0.3, MZ2 + 4.25), segs=6)
bar('mercedCrossH', MATS['iron'], PL.p(-0.45, MY - 0.3, MZ2 + 5.3), PL.p(0.45, MY - 0.3, MZ2 + 5.3), 0.13 * S)
# the two squat belfry towers with their cupolas
for s in (-1, 1):
    x0, x1 = sorted((s * MW, s * (MW + TW)))
    belf = [(-0.85, 0.85, [(0.0, 1.4, 7.5, 9.6, 'round', 'bell', {'frame': 'mercedT', 'b': 0.22})])]
    low = [(-0.55, 0.55, [(0.0, 0.9, 3.2, 4.6, 'round', 'win', {'frame': 'mercedT', 'b': 0.18})])]
    sides = {'S': [(-0.85, 0.85, [low[0][2][0], belf[0][2][0]])]}
    if s < 0:
        sides['W'] = [(-0.85, 0.85, [low[0][2][0], belf[0][2][0]])]
    block('merced', x0, MTY0, x1, MTY1, -0.3, MZ2 + 0.3, 0.55, sides)
    TO = [(x0, MTY0), (x1, MTY0), (x1, MTY1), (x0, MTY1)]
    K.band('mercedT', TO, -0.3, 0.5, 0.14)
    K.band('mercedT', TO, 6.5, 6.85, 0.22)
    K.cornice('mercedT', TO, MZ2 + 0.65, out=0.55, h=0.7)
    for side_ in ('S', 'W', 'E', 'N'):
        fx, fy, nx, ny, L = face_of(x0, MTY0, x1, MTY1, side_)
        if not seen(nx, ny):
            continue
        for u in (-L / 2 + 0.27, L / 2 - 0.27):
            K.relief('mercedT', fx, fy, nx, ny, -0.1, 0.2, rect(u - 0.27, 0.5, u + 0.27, MZ2 - 0.1))
        for zz in [1.0 + 0.6 * k for k in range(9)]:   # ornament studs up the tower's face
            for u in (-L / 2 + 0.9, L / 2 - 0.9):
                K.relief('mercedT', fx, fy, nx, ny, -0.05, 0.08, [(u, zz - 0.15), (u + 0.12, zz), (u, zz + 0.15), (u - 0.12, zz)])
    cx, cy = (x0 + x1) / 2, (MTY0 + MTY1) / 2
    lathe(f'mercedTowerDrum{s}', MATS['merced'], [(1.45 * S, 0.0), (1.45 * S, 0.7 * S)], PL.p(cx, cy, MZ2 + 0.6), segs=8)
    lathe(f'mercedTowerDrumC{s}', MATS['mercedT'], [(1.45 * S, 0.0), (1.6 * S, 0.1 * S), (1.6 * S, 0.24 * S), (1.42 * S, 0.3 * S)], PL.p(cx, cy, MZ2 + 1.2), segs=8)
    TD = [(1.45 * math.cos(t * math.pi / 2) ** 0.8, 1.5 * math.sin(t * math.pi / 2)) for t in [k / 10 for k in range(11)]]
    TD[-1] = (0.0, TD[-1][1])
    lathe(f'mercedTowerDome{s}', MATS['merced'], [(r * S, z * S) for r, z in TD], PL.p(cx, cy, MZ2 + 1.5), segs=8)
    for k in range(8):
        a = 2 * math.pi * k / 8
        tube(f'mercedTowerRib{s}{k}', MATS['mercedT'], [PL.p(cx + (r + 0.05) * math.cos(a), cy + (r + 0.05) * math.sin(a), MZ2 + 1.5 + z) for r, z in TD[:-2]], 0.08 * S)
    for k in range(6):
        a = 2 * math.pi * k / 6
        K.box('mercedT', cx + 0.3 * math.cos(a) - 0.06, cy + 0.3 * math.sin(a) - 0.06, cx + 0.3 * math.cos(a) + 0.06, cy + 0.3 * math.sin(a) + 0.06, MZ2 + 2.95, MZ2 + 3.55)
    lathe(f'mercedTowerLantern{s}', MATS['mercedT'], [(0.45 * S, 0.0), (0.45 * S, 0.12 * S), (0.3 * S, 0.3 * S), (0.0, 0.42 * S)], PL.p(cx, cy, MZ2 + 3.55), segs=12, smooth=True)
    lathe(f'mercedTowerBall{s}', MATS['gilt'], [(0.0, 0.0), (0.15 * S, 0.05 * S), (0.16 * S, 0.2 * S), (0.0, 0.3 * S)], PL.p(cx, cy, MZ2 + 3.95), segs=12, smooth=True)
    for xx in (x0 + 0.1, x1 - 0.1):
        for yy in (MTY0 + 0.1,):
            lathe(f'mercedTowerUrn{s}{xx:.0f}', MATS['mercedT'], [(r * S, z * S) for r, z in ((0.18, 0.0), (0.28, 0.2), (0.24, 0.42), (0.1, 0.52), (0.0, 0.66))],
                  PL.p(xx, yy, MZ2 + 0.65), segs=12, smooth=True)
# the steps up to its door, across the front
K.box('stone', -MW - TW - 0.4, MY - 1.7, MW + TW + 0.4, MY + 0.2, -0.3, 0.2)
K.box('stone', -MW - TW - 0.2, MY - 1.15, MW + TW + 0.2, MY + 0.2, -0.3, 0.42)

# ------------------------------------------------------------------ pavements and kerbs
for s in (-1, 1):
    for y0_, y1_ in ((FY, AY0), (AY1, PY0)):
        x0, x1 = sorted((s * (SW + 0.2), s * (FX + 0.3)))
        K.box('pave', x0, y0_, x1, y1_, -0.1, 0.15)
        k0, k1 = sorted((s * SW, s * (SW + 0.24)))
        K.box('kerb', k0, y0_ - (PV if y0_ == FY else 0.0), k1, y1_, -0.1, 0.18)
    x0, x1 = sorted((s * (SW + 0.2), s * 19.2))
    K.box('pave', x0, KY + 0.2, x1, FY + 0.3, -0.1, 0.15)
    k0, k1 = sorted((s * SW, s * 19.2))
    K.box('kerb', k0, KY, k1, KY + 0.24, -0.1, 0.18)
BUILT.extend([(-FX, FY, -SW, AY0), (SW, FY, FX, AY0), (-19.2, KY, 19.2, FY)])

# ------------------------------------------------------------------ the chicken bus, tuk-tuks, a fruit stall


def bus(x0, yc):
    """A painted chicken bus, its bonnet to the east: blue skirt, yellow stripe, red top, the glass set in behind its
    pillars, the luggage rack and its bundles, the ladder at the back, chrome bumpers, wheels."""
    L, W = 10.6, 1.25
    K.box('busBlue', x0, yc - W, x0 + L, yc + W, 0.55, 1.6)
    K.box('busYellow', x0 - 0.02, yc - W - 0.02, x0 + L + 0.02, yc + W + 0.02, 1.6, 1.82)
    K.box('busGlass', x0 + 0.08, yc - W + 0.08, x0 + L - 0.08, yc + W - 0.08, 1.8, 2.62)
    K.box('busRed', x0, yc - W, x0 + L, yc + W, 2.6, 2.95)
    K.box('busGreen', x0 - 0.02, yc - W - 0.02, x0 + L + 0.02, yc + W + 0.02, 1.0, 1.12)
    K.box('white', x0 + 0.1, yc - W + 0.1, x0 + L - 0.1, yc + W - 0.1, 2.94, 3.06)
    K.box('busYellow', x0 + L, yc - W + 0.15, x0 + L + 1.6, yc + W - 0.15, 0.55, 1.75)
    K.box('busRed', x0 + L, yc - W + 0.2, x0 + L + 1.4, yc + W - 0.2, 1.74, 1.8)
    K.box('chrome', x0 + L + 1.6, yc - 0.8, x0 + L + 1.7, yc + 0.8, 0.7, 1.5)
    K.box('chrome', x0 - 0.15, yc - W - 0.05, x0 + L + 1.8, yc + W + 0.05, 0.42, 0.6)
    K.box('busGlass', x0 + L - 0.02, yc - W + 0.2, x0 + L + 0.06, yc + W - 0.2, 1.85, 2.55)
    for k in range(10):                               # the window pillars, painted, standing proud of the glass
        x = x0 + 0.2 + k * (L - 0.4) / 9
        for s in (-1, 1):
            y0_, y1_ = sorted((yc + s * (W - 0.1), yc + s * (W + 0.04)))
            K.box('busRed' if k % 2 else 'busBlue', x - 0.08, y0_, x + 0.08, y1_, 1.8, 2.62)
    for s in (-1, 1):
        K.box('iron', x0 + 0.2, yc + s * (W - 0.15) - 0.04, x0 + L - 0.3, yc + s * (W - 0.15) + 0.04, 3.38, 3.46)
    for k in range(6):
        x = x0 + 0.3 + k * (L - 0.6) / 5
        for s in (-1, 1):
            K.box('iron', x - 0.04, yc + s * (W - 0.15) - 0.04, x + 0.04, yc + s * (W - 0.15) + 0.04, 3.05, 3.42)
    for zq in (0.9, 1.5, 2.1, 2.7, 3.3):
        K.box('iron', x0 - 0.16, yc - 0.8, x0 - 0.1, yc + 0.0, zq - 0.03, zq + 0.03)
    for s_ in (-0.8, 0.0):
        K.box('iron', x0 - 0.16, yc + s_ - 0.03, x0 - 0.1, yc + s_ + 0.03, 0.8, 3.4)
    for k, (x, c) in enumerate(((x0 + 1.4, 'busRed'), (x0 + 3.0, 'busYellow'), (x0 + 4.6, 'busGreen'), (x0 + 6.4, 'canvas'), (x0 + 8.3, 'busRed'))):
        K.box(c, x - 0.6, yc - 0.7 + 0.2 * (k % 2), x + 0.6, yc + 0.5, 3.06, 3.06 + 0.5 + 0.1 * (k % 3))
    for wx in (x0 + 1.8, x0 + L - 0.4):
        for s in (-1, 1):
            cylinder(f'busWheel{wx:.0f}{s}', MATS['tyre'], 0.55 * S, 0.35 * S, (0, 0, 0), segs=16,
                     matrix=Matrix.Translation(PL.p(wx, yc + s * (W - 0.1), 0.55)) @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Translation((0, 0, -0.175 * S)))
            cylinder(f'busHub{wx:.0f}{s}', MATS['chrome'], 0.25 * S, 0.37 * S, (0, 0, 0), segs=12,
                     matrix=Matrix.Translation(PL.p(wx, yc + s * (W - 0.1), 0.55)) @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Translation((0, 0, -0.185 * S)))
    for s in (-0.85, 0.85):
        cylinder(f'busLamp{s}', MATS['clock'], 0.18 * S, 0.1 * S, (0, 0, 0), segs=10,
                 matrix=Matrix.Translation(PL.p(x0 + L + 1.62, yc + s, 1.5)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))


def tuktuk(x, y, along, role):
    """A three-wheeled taxi with its canopy on posts; `along` the axis it runs on, its nose to the lower end."""
    if along == 'y':
        K.box(role, x - 0.72, y - 1.1, x + 0.72, y + 1.1, 0.45, 1.45)
        K.box('iron', x - 0.78, y - 1.0, x + 0.78, y + 1.15, 2.1, 2.22)
        K.box('busGlass', x - 0.58, y - 1.18, x + 0.58, y - 1.1, 1.45, 2.05)
        posts = ((x - 0.7, y - 0.85), (x + 0.7, y - 0.85), (x - 0.7, y + 1.05), (x + 0.7, y + 1.05))
        wheels, rot = ((x, y - 0.95), (x - 0.68, y + 0.7), (x + 0.68, y + 0.7)), Matrix.Rotation(math.pi / 2, 4, 'Y')
    else:
        K.box(role, x - 1.1, y - 0.72, x + 1.1, y + 0.72, 0.45, 1.45)
        K.box('iron', x - 1.0, y - 0.78, x + 1.15, y + 0.78, 2.1, 2.22)
        K.box('busGlass', x - 1.18, y - 0.58, x - 1.1, y + 0.58, 1.45, 2.05)
        posts = ((x - 0.85, y - 0.7), (x - 0.85, y + 0.7), (x + 1.05, y - 0.7), (x + 1.05, y + 0.7))
        wheels, rot = ((x - 0.95, y), (x + 0.7, y - 0.68), (x + 0.7, y + 0.68)), Matrix.Rotation(math.pi / 2, 4, 'X')
    for px, py in posts:
        K.box('iron', px - 0.05, py - 0.05, px + 0.05, py + 0.05, 1.45, 2.1)
    for k, (wx, wy) in enumerate(wheels):
        cylinder(f'tuk{x:.0f}{y:.0f}Wheel{k}', MATS['tyre'], 0.3 * S, 0.2 * S, (0, 0, 0), segs=12,
                 matrix=Matrix.Translation(PL.p(wx, wy, 0.3)) @ rot @ Matrix.Translation((0, 0, -0.1 * S)))


bus(-9.0, KY - 2.3)
tuktuk(1.9, 2.5, 'y', 'busRed')
tuktuk(8.5, KY - 1.6, 'x', 'busBlue')
tuktuk(4.6, KY - 4.6, 'x', 'busGreen')
for k, (x, y) in enumerate(((-10.2, 13.4), (-7.4, 13.4))):   # fruit stalls on the square, under striped awnings
    K.box('beam', x - 1.1, y - 0.55, x + 1.1, y + 0.55, 0.75, 0.88)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box('beam', x + sx * 1.0 - 0.05, y + sy * 0.45 - 0.05, x + sx * 1.0 + 0.05, y + sy * 0.45 + 0.05, 0.0, 0.75 if sy < 0 else 2.3)
    for j in range(5):
        K.side_prism('canvas' if j % 2 else 'white', x - 1.2 + 0.48 * j + 0.24, y - 0.7, 0.0, -1.0, 0.48, [(-1.3, 2.3), (0.0, 1.9), (0.0, 1.97), (-1.3, 2.37)])
    fr_ = ('fruitO', 'fruitY', 'fruitG', 'busRed')
    for q in range(12):
        K.blob(fr_[(q + k) % 4], x - 0.85 + 0.155 * q, y + (0.18 if q % 2 else -0.18), 1.0, 0.16)
BUILT.extend([(-11.5, 12.6, -6.1, 14.2)])

# ------------------------------------------------------------------ the ground: cobbled streets, patios, gardens, the volcano
VR_CACHE = {}


def foot(a):
    """The volcano's foot along the bearing a from its summit: its reach, cut short to stay inside the rim and to
    come down to the ground just short of the town (behind La Merced it runs on, hidden by the church), so its
    slopes run out naturally on every side."""
    k = int(round(a / (2 * math.pi) * 720)) % 720
    if k not in VR_CACHE:
        aa = 2 * math.pi * k / 720
        ux, uy = math.cos(aa), math.sin(aa)
        rb = REACH - 1.6
        pu = VX * ux + VY * uy
        s_ = -pu + math.sqrt(max(0.0, pu * pu - (VX * VX + VY * VY) + rb * rb))
        c = 0.0
        while c < VRMAX and town_d(VX + c * ux, VY + c * uy, skip=MERCED) > 0.6:
            c += 0.25
        VR_CACHE[k] = min(VRMAX, s_, c + 0.8)
    return VR_CACHE[k]


def gully(xm, ym):
    """How near a spot lies to a gully's floor on the volcano (1 in it, 0 on the spurs between)."""
    dx, dy = xm - VX, ym - VY
    a = math.atan2(dy, dx)
    d = math.hypot(dx, dy)
    w = 0.9 * nz(xm, ym, 0.07, 3.1) + 0.3 * nz(xm, ym, 0.2, 3.7)
    s1 = abs(math.sin(a * 5.5 + w * 1.2 + d * 0.03))
    s2 = abs(math.sin(a * 11.0 + w * 2.0 + 1.3))
    return min(1.0, (1.0 - s1) ** 1.8 + 0.5 * (1.0 - s2) ** 2.6 * sm((d - 5.0) / 4.0))


def volcano_raw(xm, ym):
    dx, dy = xm - VX, ym - VY
    d = math.hypot(dx, dy)
    if d > VRMAX:
        return 0.0
    vr = foot(math.atan2(dy, dx))
    t = d / vr
    if t >= 1.0:
        return 0.0
    h = min(VH * (1.0 - t) ** 1.25, VH * 0.84)        # a broad cone steepening near its top, the top cut off ...
    h -= 1.2 * sm((2.0 - d) / 1.2)                     # ... for the crater, its rim uneven
    h += 0.3 * nz(xm, ym, 0.5, 8.0) * sm((3.4 - d) / 1.5)
    h -= 2.4 * min(1.0, vr / 16.0) * gully(xm, ym) * sm((d - 2.4) / 3.5) * sm((vr - d) / 5.0)   # the barrancos down its sides, spurs between
    h += 0.45 * nz(xm, ym, 0.3, 5.5) * sm(d / 4.0) * (1.0 - t)
    return max(0.0, h)


def rect_d(xm, ym, r_):
    x0, y0, x1, y1 = r_
    return math.hypot(max(x0 - xm, 0.0, xm - x1), max(y0 - ym, 0.0, ym - y1))


def town_d(xm, ym, skip=None):
    return min(min(rect_d(xm, ym, r_) for r_ in BUILT if r_ is not skip), min(rect_d(xm, ym, r_) for r_ in STREETS),
               min(rect_d(xm, ym, p[:4]) for p in PATIOS))


def ground_m(xm, ym):
    v = volcano_raw(xm, ym)
    if v <= 0.0:
        return 0.0
    return v * sm((town_d(xm, ym) - 0.3) / 3.0)


def on_street(xm, ym):
    return any(r_[0] <= xm <= r_[2] and r_[1] <= ym <= r_[3] for r_ in STREETS)


GM = [cavity(masonry('acSetts', '#8f887c', '#5e584f', scale=1.0 / (0.42 * S), rough=0.88, vary='#9c9488'), 0.006, 0.6),
      material('acGarden', '#6e9c43', 0.9, vary='#79a64b', vary_scale=1.0 / (4.0 * S), bump=0.15, bump_scale=1.0 / (0.4 * S)),
      cavity(masonry('acPatioTiles', '#c48a62', '#9a6a4c', scale=1.0 / (0.5 * S), rough=0.8, vary='#b98058'), 0.006, 0.6),
      material('acForestFloor', '#41702f', 0.92, vary='#4b7a35', vary_scale=1.0 / (3.0 * S), bump=0.25, bump_scale=1.0 / (0.4 * S)),
      material('acScrub', '#67873a', 0.92, vary='#759444', vary_scale=1.0 / (2.5 * S), bump=0.3, bump_scale=1.0 / (0.4 * S)),
      cavity(material('acAsh', '#8b7e6b', 0.92, vary='#7b6f5d', vary_scale=1.0 / (1.5 * S), bump=0.5, bump_scale=1.0 / (0.3 * S)), 0.02, 0.6),
      material('acGully', '#506f36', 0.92, vary='#5a7a3c', vary_scale=1.0 / (2.0 * S), bump=0.3, bump_scale=1.0 / (0.4 * S)),
      cavity(material('acGreyScrub', '#74866a', 0.93, vary='#6a7c5f', vary_scale=1.0 / (1.5 * S), bump=0.45, bump_scale=1.0 / (0.3 * S)), 0.02, 0.6)]
COB, GARDEN, PATIO, FOREST, SCRUB, ASH, GULLY, GREY = range(8)


def pick(z, nzv, x, y):
    xm, ym = x / S, y / S
    if on_street(xm, ym):
        return COB
    for p in PATIOS:
        if p[0] <= xm <= p[2] and p[1] <= ym <= p[3]:
            return PATIO if p[4] else GARDEN
    h = z / S
    if h < 0.35:
        return FOREST if volcano_raw(xm, ym) > 0.8 else GARDEN
    rel = h / VH
    wob = 0.06 * nz(xm, ym, 0.25, 11.0)
    if rel > 0.81 + 0.5 * wob:                       # the small flat ash top
        return ASH
    if nzv < 0.5:                                     # the barrancos' steep walls: grey-green scrub
        return GREY
    g = gully(xm, ym)
    if rel > 0.45 + wob:
        return GULLY if g > 0.5 else (GREY if rel > 0.68 + wob else SCRUB)
    return GULLY if g > 0.55 and rel > 0.1 else FOREST


land = Land(base=lambda x, y: ground_m(x / S, y / S) * S)
land.mats = GM
land.pick = pick
land.build()


def avoid(x, y, r):
    xm, ym, rm = x / S, y / S, r / S
    return town_d(xm, ym) < rm * 0.7 + 0.6


def forest_area(x, y):
    xm, ym = x / S, y / S
    v = volcano_raw(xm, ym)
    if v < 0.5:
        return -1.0
    h = ground_m(xm, ym)
    return min((h + 0.6) / 2.5, (0.52 * VH - h) / 3.0, (0.6 - gully(xm, ym)) / 0.25)


def garden_area(x, y):
    xm, ym = x / S, y / S
    if volcano_raw(xm, ym) > 0.5:
        return -1.0
    return min(1.0, (town_d(xm, ym) - 1.0) / 3.0)


wood(land, area=forest_area, kind='broadleaf', size=0.05, density=1.15, cap=420, seed=23, colours=('#3b6a2b', '#477532', '#2e5426'),
     edge=0.25, gaps=0.12, avoid=avoid)
wood(land, area=garden_area, kind='broadleaf', size=0.046, density=1.3, cap=320, seed=41, colours=('#4a8434', '#57903c', '#3d722c'),
     edge=0.3, gaps=0.08, avoid=avoid)
jacaranda('squareJac', 10.6, 13.8, h=8.4, r=4.2, seed=77)

# ------------------------------------------------------------------ people
SPOTS = [(-4.2, -24.5, 0.15), (4.3, -22.0, 0.15), (-4.1, -17.0, 0.15), (4.2, -14.5, 0.15), (-4.3, -11.0, 0.15), (4.1, -9.0, 0.15),
         (-1.6, -21.0), (1.2, -13.0), (-0.8, -8.6), (1.4, -5.6), (-1.9, -4.2), (0.6, -1.0), (-1.0, 5.0), (-4.2, 1.0, 0.15), (4.2, 6.5, 0.15),
         (-4.1, 9.0, 0.15), (2.5, 12.8), (-2.8, 13.9), (0.4, 14.6), (5.6, 14.2), (-10.2, 12.3), (-7.6, 12.4), (-12.0, 14.8), (-9.0, -26.4, 0.15),
         (-15.5, -26.4, 0.15), (7.0, -26.3, 0.15), (16.0, -26.4, 0.15), (0.0, -29.0), (-11.0, -29.5), (12.5, -29.0), (-3.0, -31.0), (3.0, -24.0), (6.8, -29.4), (10.8, -28.6), (15.0, -27.6)]
K.people(SPOTS, PL.people_scale(1.5), seed=11)

K.build(MATS)
if TURN:
    R_ = Matrix.Rotation(TURN, 4, 'Z')
    for ob in bpy.data.objects:
        if ob.type in ('MESH', 'CURVE') and ob.name not in ('plinth',):
            ob.matrix_world = R_ @ ob.matrix_world
render('antigua-guatemala')
