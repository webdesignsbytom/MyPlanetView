# Bamberg's Old Town Hall in the high-quality look (hq.py, parts.py), laid out in metres and drawn big: the town hall
# on its island in the Regnitz, filling the tile, the river round it running off the base both ways, a narrow quay
# on each bank. The gate tower over the Upper Bridge: its passage right through, the rusticated gate storey with the
# moulded arch and keystone, the stone balcony on its consoles over the gate with its balustrade, the frescoed
# storeys between corner pilasters, recessed windows in eared frames, oculi and the clocks, string courses and the
# cornice; the Baroque bell roof with its ox-eye dormers, the open lantern with its bell, the onion and the gilt orb,
# all in coursed copper with rolls up the edges. The main hall: the rusticated ground storey with its barred windows
# and portal, the frescoed upper walls (Anwander's painted fields, framed) between real pilasters with bases and
# capitals, rows of windows recessed in eared frames with sills and hoods, the balcony over the portal, the cornice,
# the tiled roof in courses, hipped at its end, with two rows of dormers and chimneys. The half-timbered
# Rottmeisterhaus at the island's tip: its stone ground storey with arched windows, two jettied timber storeys and the
# jettied gable hanging over the water on joist ends and brackets, the framing in relief (sills, heads, posts, rails,
# St Andrew's crosses), small-paned windows recessed in the plaster, its steep tiled roof with dormers. The Upper
# Bridge from both banks: segmental arches in voussoirs, cutwaters, the deck's cornice, parapets with coping, St John
# of Nepomuk on the pulpit over the near pier. The houses on the far bank: windows and doors recessed in their
# frames, shutters, gables and dormers, tile roofs in courses, chimneys; trees in groups as accents, lamps, benches,
# boats and people. The ground is one piece with the base (ground_tile): the river level with the turf top, matte
# over the edge; the quays come down to it inside the rim.
# Run: blender -b --factory-startup -P bamberg.py -- bamberg-1024.png 1024 bamberg.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(base=False)
S = 0.042                                             # metres to the tile's units
PL = Plan(S)
K = Kit(PL)
REACH = PL.reach                                      # the base's radius in metres
TURN = math.radians(4.0)                              # the scene turned on the tile at the end
_ca = math.radians(-122.0) - TURN
CAMX, CAMY = math.cos(_ca), math.sin(_ca)             # towards the camera, in the plan
rng = random.Random(1386)


# ------------------------------------------------------------------ materials
def stone(name, base, vary, rough=0.82, bump=0.16, cav=0.55, scale=2.5):
    return cavity(material(name, base, rough, vary=vary, vary_scale=1.0 / (scale * S), bump=bump, bump_scale=1.0 / (0.3 * S)), 0.008, cav)


def tiles(name, base, vary, axis):
    m = material(name, base, 0.72, vary=vary, vary_scale=1.0 / (3.0 * S), bump=0.14, bump_scale=1.0 / (0.25 * S))
    return cavity(banded(m, axis, 0.314 / (0.34 * S), strength=0.3), 0.006, 0.6)


def painted(name, stops):
    """A fresco's field as it reads from the bridge: figures in robes against sky and painted stone, soft patches
    drawn out upright."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n['Principled BSDF']
    bsdf.inputs['Roughness'].default_value = 0.85
    tc = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0 / (0.55 * S), 1.0 / (0.55 * S), 1.0 / (1.3 * S))
    tex = n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 1.0
    tex.inputs['Detail'].default_value = 4.0
    l.new(tc.outputs['Object'], mp.inputs['Vector'])
    l.new(mp.outputs['Vector'], tex.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    for k, (pos, colour) in enumerate(stops):
        el = els[k] if k < 2 else els.new(pos)
        el.position, el.color = pos, lin(colour)
    l.new(tex.outputs['Fac'], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    return cavity(mat, 0.01, 0.6)


WALLS = [('#efdcae', '#e4d09f'), ('#e6b99c', '#dbad8f'), ('#d7dec6', '#cbd2b9'), ('#f2e9d6', '#e8dec9'), ('#eac894', '#dfbb86'),
         ('#cdd7dc', '#c0cbd0'), ('#ecccc0', '#e1bfb2'), ('#e3d3b4', '#d7c6a6')]
ROOFS = [('#b25a3b', '#a14f33'), ('#c0673f', '#ae5c38'), ('#a65238', '#954a32'), ('#c47452', '#b36849')]
MATS = {
    'quay': cavity(ashlar('bbQuay', '#a99d87', '#7b7262', '#b3a792', 1.3, 0.6, S), 0.01, 0.5),
    'pave': cavity(masonry('bbPave', '#bcae95', '#8e8270', scale=1.0 / (0.45 * S)), 0.006, 0.6),
    'trim': stone('bbTrim', '#dcc59c', '#d0b98f', rough=0.72, cav=0.6),
    'rustic': cavity(ashlar('bbRustic', '#cfb489', '#9d8562', '#c5aa80', 1.2, 0.55, S), 0.01, 0.5),
    'bridge': cavity(ashlar('bbBridge', '#c6ad86', '#937f5e', '#bba27b', 1.1, 0.5, S), 0.01, 0.5),
    'fresco': stone('bbFresco', '#efe1c3', '#e7d6b4', rough=0.86, bump=0.06),
    'tower': stone('bbTowerWall', '#ecd9bb', '#e2cdab', rough=0.86, bump=0.06),
    'paintA': painted('bbPaintA', ((0.30, '#a7bfcf'), (0.40, '#d6c39b'), (0.47, '#b5705f'), (0.54, '#e2d2ae'), (0.61, '#6f8c62'), (0.70, '#c9a46c'),
                                   (0.78, '#9fb8c9'))),
    'paintB': painted('bbPaintB', ((0.30, '#b1c6d3'), (0.42, '#dcc9a2'), (0.50, '#5f7fa6'), (0.57, '#d4a271'), (0.65, '#ecdcb8'), (0.74, '#8b6a8f'),
                                   (0.82, '#a9c0cd'))),
    'paintC': painted('bbPaintC', ((0.32, '#d9c7a0'), (0.42, '#9db5c6'), (0.50, '#c4826a'), (0.58, '#e8d8b4'), (0.66, '#7c9670'), (0.76, '#d8b47c'))),
    'glass': material('bbGlass', '#3c4f5e', 0.3, vary='#4a5f70', vary_scale=1.0 / (2.0 * S)),
    'sash': material('bbSash', '#eeeae0', 0.6),
    'shutter': cavity(banded(material('bbShutter', '#5a7656', 0.66, vary='#4e694b', vary_scale=1.0 / (3.0 * S)), 'Z', 0.314 / (0.14 * S), strength=0.35), 0.004, 0.6),
    'shutterB': cavity(banded(material('bbShutterB', '#5f7c92', 0.66, vary='#536f84', vary_scale=1.0 / (3.0 * S)), 'Z', 0.314 / (0.14 * S), strength=0.35), 0.004, 0.6),
    'door': material('bbDoor', '#5d3d26', 0.62, vary='#4d321f', vary_scale=1.0 / (0.6 * S), bump=0.1, bump_scale=1.0 / (0.1 * S)),
    'iron': material('bbIron', '#3f3934', 0.5, metallic=0.45),
    'gilt': material('bbGilt', '#d6aa50', 0.3, metallic=0.8),
    'clock': material('bbClock', '#f3eee2', 0.5),
    'bronze': material('bbBronze', '#9a7440', 0.4, metallic=0.7),
    'ridge': stone('bbRidge', '#9b4b31', '#8c432c', rough=0.72),
    'copper': cavity(material('bbCopper', '#6d8a80', 0.45, vary='#5e7b71', vary_scale=1.0 / (2.0 * S), metallic=0.3), 0.006, 0.6),
    'copperRoll': material('bbCopperRoll', '#80a094', 0.4, metallic=0.35),
    'timber': material('bbTimber', '#5a3a27', 0.72, vary='#4a2f1f', vary_scale=1.0 / (1.0 * S), bump=0.1, bump_scale=1.0 / (0.15 * S)),
    'plaster': stone('bbPlaster', '#f3eee2', '#ebe4d6', rough=0.88, bump=0.05),
    'statue': stone('bbStatue', '#9d9585', '#8a8272', rough=0.8),
    'brick': stone('bbBrick', '#a8573f', '#964c37', rough=0.8),
    'hull': material('bbHull', '#6e4a30', 0.6, vary='#5e3f29', vary_scale=1.0 / (1.0 * S)),
    'boat': material('bbBoat', '#e9e4d8', 0.5),
    'canopy': material('bbCanopy', '#2f5a7a', 0.7),
    'lampGlass': material('bbLampGlass', '#f4e6b8', 0.3),
    'trunk': M['trunk'],
    'wood': M['wood'],
}
for k, (c, v) in enumerate(WALLS):
    MATS[f'w{k}'] = stone(f'bbWall{k}', c, v, rough=0.86, bump=0.08)
for k, (c, v) in enumerate(ROOFS):
    MATS[f'rx{k}'] = tiles(f'bbTilesX{k}', c, v, 'X')
    MATS[f'ry{k}'] = tiles(f'bbTilesY{k}', c, v, 'Y')
LEAVES = [material(f'bbLeaf{k}', c, 0.85, vary=v, vary_scale=1.0 / (1.2 * S), bump=0.3, bump_scale=1.0 / (0.3 * S))
          for k, (c, v) in enumerate((('#5f8f3f', '#52803a'), ('#6f9a45', '#5f8a3c'), ('#55833f', '#4a7637')))]
WATER = material('bbRegnitz', '#2b5a4f', 0.2, vary='#33665a', vary_scale=1.0 / (6.0 * S), bump=0.03, bump_scale=1.0 / (1.5 * S))

# ------------------------------------------------------------------ the lie of the land: the Regnitz, its banks, the island
CY = -4.0                                             # the island's middle line
YN, YF = -25.0, 14.5                                  # the near and far banks' water lines
BANK = 2.4                                            # the quays over the water
ISL = 1.5                                             # the island's walk over the water


def bank_h(x, y):
    """The quay's top: level, coming down to the water's level inside the rim."""
    return BANK * sst(0.0, 1.0, (REACH - 0.3 - math.hypot(x, y)) / 3.0)


def ground_m(x, y):
    if y < YN - 0.3 or y > YF + 0.3:
        return bank_h(x, y)
    return 0.0


BEDS = []                                             # the lawn beds under the trees


def pick(z, nzl, x, y):
    mx, my = x / S, y / S
    if YN - 0.3 <= my <= YF + 0.3:
        return 0
    if any(math.hypot(mx - bx, my - by) < br for bx, by, br in BEDS):
        return 2
    return 1


TREE_GROUPS = [[(5.4, -29.8), (7.9, -30.6), (9.4, -28.9)], [(15.4, -28.4), (17.6, -27.2)],      # each group one canopy
               [(-25.0, 18.6), (-22.8, 20.4), (-24.6, 22.4)], [(23.2, 18.4), (25.4, 18.0), (24.2, 20.8)]]
BEDS += [(8.0, -29.6, 5.6), (16.6, -27.7, 2.6), (-23.6, 20.6, 4.2), (24.3, 19.1, 3.8)]
land = ground_tile(lambda x, y: ground_m(x / S, y / S) * S, [WATER, MATS['pave'], M['lawn']], pick, rings=300, segs=900)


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


def arc(c, w, zs, rise, n=12):
    """A segmental arch's curve over a span w about c, springing at zs, rising `rise`."""
    hw = w / 2
    rr = (hw * hw + rise * rise) / (2 * rise)
    a0 = math.asin(min(1.0, hw / rr))
    return [(c + rr * math.sin(-a0 + 2 * a0 * k / n), zs + rise - rr + rr * math.cos(-a0 + 2 * a0 * k / n)) for k in range(n + 1)]


def head_pts(uc, w, h1, shape, n=10):
    """An opening's head from its left spring (uc - w/2, h1) over to its right."""
    hw = w / 2
    if shape == 'rect':
        return [(uc - hw, h1), (uc + hw, h1)]
    if shape == 'round':
        return [(uc - hw * math.cos(math.pi * k / n), h1 + hw * math.sin(math.pi * k / n)) for k in range(n + 1)]
    return arc(uc, w, h1, 0.22 * w, n)                 # 'seg': a segmental head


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


def disc(role, x, y, nx, ny, uc, zc, r, d0, d1, n=28):
    K.relief(role, x, y, nx, ny, d0, d1, [(uc + r * math.cos(2 * math.pi * k / n), zc + r * math.sin(2 * math.pi * k / n)) for k in range(n)])


def strut(role, x, y, nx, ny, u0, z0, u1, z1, w, d1, d0=-0.05):
    """A straight member on a wall from (u0, z0) to (u1, z1), w wide (a brace, a hand)."""
    L = math.hypot(u1 - u0, z1 - z0)
    pu, pz = -(z1 - z0) / L * w / 2, (u1 - u0) / L * w / 2
    K.relief(role, x, y, nx, ny, d0, d1, [(u0 + pu, z0 + pz), (u1 + pu, z1 + pz), (u1 - pu, z1 - pz), (u0 - pu, z0 - pz)])


def frame(x, y, nx, ny, o, b, proud, role, sill=True, zbot=None, ears=False):
    """An opening's surround standing proud of the wall, its inner edge a hair outside the reveal; its sill; Baroque
    ears at its upper corners."""
    uc, w, h0, h1, shape = o[:5]
    if shape == 'circle':
        ring(role, x, y, nx, ny, uc, (h0 + h1) / 2, w / 2 + 0.02, w / 2 + b, -0.05, proud)
        return
    z0 = h0 if zbot is None else zbot
    K.relief(role, x, y, nx, ny, -0.05, proud, band_shape(uc, w + 2 * b, w + 0.02, z0, h1, shape, b if shape == 'rect' else 0.0, 0.01 if shape == 'rect' else 0.0))
    if sill:
        K.relief(role, x, y, nx, ny, -0.05, proud + 0.13, rect(uc - w / 2 - b - 0.1, h0 - 0.18, uc + w / 2 + b + 0.1, h0 + 0.03))
    if ears and shape == 'rect':
        for s in (-1, 1):
            u0, u1 = sorted((uc + s * (w / 2 + b - 0.02), uc + s * (w / 2 + b + 0.14)))
            K.relief(role, x, y, nx, ny, -0.05, proud + 0.02, rect(u0, h1 + b - 0.4, u1, h1 + b))


def fill(x, y, nx, ny, t, o):
    """What stands in an opening, set back in it, and its surround on the wall."""
    uc, w, h0, h1, shape, kind = o[:6]
    opt = o[6] if len(o) > 6 else {}
    R = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    a, b = uc - w / 2, uc + w / 2
    bk = -t
    fr = opt.get('frame', 'trim')
    top = top_of(o)
    bw = opt.get('b', 0.18)
    pr = opt.get('proud', 0.1)
    if kind == 'win':
        frame(x, y, nx, ny, o, bw, pr, fr, sill=opt.get('sill', True), ears=opt.get('ears', False))
        R('glass', bk - 0.03, bk + 0.03, outline(o, 0.02))
        sash = opt.get('sash', 'sash')
        if shape == 'circle':
            zc = (h0 + h1) / 2
            R(sash, bk - 0.01, bk + 0.08, rect(uc - 0.04, h0 - 0.02, uc + 0.04, h1 + 0.02))
            R(sash, bk - 0.01, bk + 0.08, rect(a - 0.02, zc - 0.04, b + 0.02, zc + 0.04))
        else:
            R(sash, bk - 0.01, bk + 0.09, rect(uc - 0.05, h0 - 0.02, uc + 0.05, top + 0.02))
            for f in ((0.62,) if h1 - h0 < 1.9 else (0.33, 0.66)):
                zm = h0 + f * (h1 - h0)
                R(sash, bk - 0.01, bk + 0.09, rect(a - 0.02, zm - 0.045, b + 0.02, zm + 0.045))
        if opt.get('bars'):
            for k in range(1, 4):
                u = a + w * k / 4
                R('iron', -t * 0.5 - 0.04, -t * 0.5 + 0.04, rect(u - 0.03, h0 - 0.05, u + 0.03, top + 0.05))
        sh = opt.get('shutters')
        if sh:
            for s in (-1, 1):
                u0, u1 = sorted((uc + s * (w / 2 + bw + 0.03), uc + s * (w / 2 + bw + 0.03 + w / 2 + 0.06)))
                R(sh, -0.03, 0.09, rect(u0, h0 - 0.03, u1, h1 + 0.03))
        hood = opt.get('hood')
        hw = w / 2 + bw + 0.25
        tz = top + (bw if shape == 'rect' else 0.0)
        if hood == 'cornice':
            R(fr, -0.05, pr + 0.24, rect(uc - hw, tz + 0.06, uc + hw, tz + 0.3))
            R(fr, -0.05, pr + 0.14, rect(uc - hw + 0.12, tz - 0.02, uc + hw - 0.12, tz + 0.08))
        elif hood == 'seg':
            R(fr, -0.05, pr + 0.22, tidy([(uc - hw, tz + 0.04)] + arc(uc, 2 * hw, tz + 0.04, 0.42, 10)[1:-1] + [(uc + hw, tz + 0.04), (uc + hw, tz + 0.2)]
                                         + arc(uc, 2 * hw, tz + 0.2, 0.42, 10)[::-1][1:-1] + [(uc - hw, tz + 0.2)]))
        elif hood == 'pediment':
            R(fr, -0.05, pr + 0.2, [(uc - hw, tz + 0.04), (uc + hw, tz + 0.04), (uc + hw, tz + 0.2), (uc, tz + 0.2 + hw * 0.42), (uc - hw, tz + 0.2)])
        if opt.get('key') and shape != 'rect':
            R(fr, -0.05, pr + 0.12, [(uc - 0.14, top - 0.1), (uc + 0.14, top - 0.1), (uc + 0.2, top + bw + 0.12), (uc - 0.2, top + bw + 0.12)])
    elif kind == 'door':
        frame(x, y, nx, ny, o, opt.get('b', 0.25), opt.get('proud', 0.12), fr, sill=False, zbot=h0 - 0.12, ears=opt.get('ears', False))
        dm = opt.get('door', 'door')
        R(dm, bk - 0.03, bk + 0.06, outline(o, 0.02))
        hh = h1 - h0
        for s in (-1, 1):
            u0, u1 = sorted((uc + 0.07 * s, uc + s * (w / 2 - 0.1)))
            R(dm, bk - 0.02, bk + 0.11, rect(u0, h0 + 0.2, u1, h0 + 0.45 * hh))
            R(dm, bk - 0.02, bk + 0.11, rect(u0, h0 + 0.55 * hh, u1, h1 - 0.15))
        R(fr, bk - 0.05, 0.22, rect(a - 0.2, h0 - 0.16, b + 0.2, h0 + 0.02))
        if shape == 'round':                          # the fanlight in the arch, with its bars
            R(dm, bk - 0.01, bk + 0.09, rect(a - 0.02, h1 - 0.06, b + 0.02, h1 + 0.06))
            for k in range(-2, 3):
                ang = math.pi / 2 + k * math.pi / 6
                strut('sash', x, y, nx, ny, uc, h1, uc + w / 2 * math.cos(ang), h1 + w / 2 * math.sin(ang), 0.06, bk + 0.08, bk - 0.01)
        if opt.get('hood') == 'cornice':
            hw = w / 2 + 0.55
            R(fr, -0.05, 0.42, rect(uc - hw, top + 0.3, uc + hw, top + 0.55))
            R(fr, -0.05, 0.3, rect(uc - hw + 0.15, top + 0.22, uc + hw - 0.15, top + 0.32))
    elif kind == 'arch':                              # an open arch: its frame only
        frame(x, y, nx, ny, o, bw, pr, fr, sill=False)


def wall(role, x, y, nx, ny, lo, hi, zb, zt, t, cols, ridge=None):
    """A wall's face from u = lo to hi and zb to zt, a skin t thick in front of the wall's core, pierced right through
    by its openings in columns [(A, B, openings)]: the core shows at the back of each, the reveals between. With
    ridge (zr, half) the top rises from zt at u = +-half to zr at u = 0 (a gable end)."""
    d0 = -t - 0.05

    def ztop(u):
        if ridge is None:
            return zt
        return zt + (ridge[0] - zt) * max(0.0, 1.0 - abs(u) / ridge[1])

    def apex(u0, u1):
        return [(0.0, ridge[0])] if ridge is not None and u0 < 0.0 < u1 else []

    def piece(poly):
        poly = tidy(poly)
        if len(poly) >= 3 and abs(area(poly)) > 1e-4:
            K.relief(role, x, y, nx, ny, d0, 0.0, poly)
    cur = lo
    for A, B, ops in sorted(cols, key=lambda c: c[0]):
        A, B = max(A, lo), min(B, hi)
        if A > cur + 1e-4:
            piece([(cur, zb), (A, zb), (A, ztop(A))] + apex(cur, A) + [(cur, ztop(cur))])
        prev = [(A, zb), (B, zb)]
        for o in sorted(ops, key=lambda o: o[2]):
            lower, upper = lines(o)
            piece([(A, prev[0][1])] + prev + [(B, prev[-1][1]), (B, lower[-1][1])] + lower[::-1] + [(A, lower[0][1])])
            if lower[0][0] > A + 1e-4:
                piece(rect(A, lower[0][1], lower[0][0], upper[0][1]))
            if lower[-1][0] < B - 1e-4:
                piece(rect(lower[-1][0], lower[-1][1], B, upper[-1][1]))
            prev = upper
        piece([(A, prev[0][1])] + prev + [(B, prev[-1][1]), (B, ztop(B))] + apex(A, B) + [(A, ztop(A))])
        cur = B
    if hi > cur + 1e-4:
        piece([(cur, zb), (hi, zb), (hi, ztop(hi))] + apex(cur, hi) + [(cur, ztop(cur))])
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


def block(role, x0, y0, x1, y1, zb, zt, t, sides, core=None, ridge=None):
    """A block whose skinned sides ({side: columns}) are real walls t thick, pierced by their openings. ridge
    ('x' or 'y', zr): its end walls rise to a ridge at zr running along x or y."""
    ins = {s: (t if s in sides else 0.003) for s in 'SWNE'}
    cx0, cy0, cx1, cy1 = x0 + ins['W'], y0 + ins['S'], x1 - ins['E'], y1 - ins['N']
    crole = core or role
    if ridge is None:
        K.box(crole, cx0, cy0, cx1, cy1, zb, zt - 0.03)
    elif ridge[0] == 'x':
        K.prism_x(crole, cx0, cx1, [(cy0, zb), (cy1, zb), (cy1, zt - 0.03), ((y0 + y1) / 2, ridge[1] - 0.06), (cy0, zt - 0.03)])
    else:
        K.prism_y(crole, cy0, cy1, [(cx0, zb), (cx1, zb), (cx1, zt - 0.03), ((x0 + x1) / 2, ridge[1] - 0.06), (cx0, zt - 0.03)])
    for s, cols in sides.items():
        fx, fy, nx, ny, L = face_of(x0, y0, x1, y1, s)
        lo, hi = skin_range(s, L, sides, t)
        rd = (ridge[1], L / 2) if ridge is not None and (ridge[0] == 'x') == (s in 'WE') else None
        wall(role, fx, fy, nx, ny, lo, hi, zb, zt, t, cols, rd)


def painted_field(role, x, y, nx, ny, uc, w, z0, z1, fr='trim'):
    """A fresco's field on a wall (paint, all but flush) in a moulded frame standing proud."""
    K.relief(role, x, y, nx, ny, -0.04, 0.015, rect(uc - w / 2, z0, uc + w / 2, z1))
    b = 0.15
    K.relief(fr, x, y, nx, ny, -0.04, 0.1, rect(uc - w / 2 - b, z0 - b, uc + w / 2 + b, z0 + 0.03))
    K.relief(fr, x, y, nx, ny, -0.04, 0.1, rect(uc - w / 2 - b, z1 - 0.03, uc + w / 2 + b, z1 + b))
    K.relief(fr, x, y, nx, ny, -0.04, 0.1, rect(uc - w / 2 - b, z0 + 0.03, uc - w / 2 + 0.03, z1 - 0.03))
    K.relief(fr, x, y, nx, ny, -0.04, 0.1, rect(uc + w / 2 - 0.03, z0 + 0.03, uc + w / 2 + b, z1 - 0.03))


def pilaster(role, x, y, nx, ny, u, z0, z1, w=0.7, out=0.26):
    """A pilaster with its base and capital."""
    K.relief(role, x, y, nx, ny, -0.05, out, rect(u - w / 2, z0, u + w / 2, z1))
    K.relief(role, x, y, nx, ny, -0.05, out + 0.08, rect(u - w / 2 - 0.1, z0, u + w / 2 + 0.1, z0 + 0.45))
    K.relief(role, x, y, nx, ny, -0.05, out + 0.12, rect(u - w / 2 - 0.12, z1 - 0.5, u + w / 2 + 0.12, z1 - 0.12))
    K.relief(role, x, y, nx, ny, -0.05, out + 0.18, rect(u - w / 2 - 0.18, z1 - 0.12, u + w / 2 + 0.18, z1))


def balustrade(role, pts, z, h=0.95, step=0.3):
    """A stone balustrade along a line of points: a plinth, turned balusters, a handrail."""
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        ang = math.atan2(by - ay, bx - ax)
        K.turned_box(role, (ax + bx) / 2, (ay + by) / 2, L + 0.2, 0.32, z - 0.02, z + 0.14, ang)
        K.turned_box(role, (ax + bx) / 2, (ay + by) / 2, L + 0.26, 0.36, z + h - 0.16, z + h, ang)
        n = max(2, int(L / step))
        for k in range(1, n):
            px, py = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
            K.turned_box(role, px, py, 0.13, 0.13, z + 0.12, z + h - 0.14, ang)
            K.turned_box(role, px, py, 0.2, 0.2, z + 0.3, z + 0.52, ang)
    for px, py in pts:
        K.box(role, px - 0.17, py - 0.17, px + 0.17, py + 0.17, z - 0.02, z + h + 0.04)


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


def apex_of(span, ze, pitch):
    """The top of a gable end wall under a roof from gable(): a hair into its shell."""
    return ze - 0.05 + span / 2 * math.tan(math.radians(pitch)) + 0.06


def gable(role, x0, y0, x1, y1, ze, along, pitch=50.0, ov=0.45, ovg=0.3, th=0.24, course=0.72, lip=0.1, ridge='ridge'):
    """A pitched roof: a shell of tiles in courses, each course's foot standing proud, over a rectangle whose walls
    stop at ze, with ridge tiles along its top. Returns the ridge's top."""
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
    a0o = a0 - ovg[0] if isinstance(ovg, tuple) else a0 - ovg
    a1o = a1 + ovg[1] if isinstance(ovg, tuple) else a1 + ovg
    prism(role, a0o, a1o, shell)
    zt = z_ru + th
    if ridge:
        prism(ridge, a0o - 0.05, a1o + 0.05, [(m - 0.22, zt - 0.12), (m + 0.22, zt - 0.12), (m + 0.13, zt + 0.16), (m - 0.13, zt + 0.16)])
    return zt


def roof_z(p0, ze, pitch, ov, th, dist):
    """The top of a gable() roof's slope `dist` metres in from its wall line."""
    tp = math.tan(math.radians(pitch))
    return ze - 0.05 - ov * tp + th + (ov + dist) * tp


def hip_roof(role, X0, Y0, X1, Y1, z_e, pitch=52.0, course=0.72, lip=0.1, hips='E', ridge='ridge'):
    """A roof in courses over the outline X0..X1, Y0..Y1 (its eaves, overhang and all) from eaves at z_e: its long
    sides slope to the ridge, and the ends named in `hips` are hipped. Returns the ridge's height."""
    tp = math.tan(math.radians(pitch))
    hmin = (Y1 - Y0) / 2
    n = max(2, round(hmin / course))

    def rr(i, z):
        a = X0 + (i if 'W' in hips else 0.0)
        b = X1 - (i if 'E' in hips else 0.0)
        return [(a, Y0 + i, z), (b, Y0 + i, z), (b, Y1 - i, z), (a, Y1 - i, z)]
    for k in range(n):
        i0, i1 = hmin * k / n, min(hmin * (k + 1) / n, hmin - 0.03)
        z0, z1 = z_e + i0 * tp, z_e + i1 * tp
        loft(role, [rr(i0, z0 - 0.04), rr(i0, z0 + lip), rr(i1, z1)])
    zr = z_e + (hmin - 0.03) * tp
    ym = (Y0 + Y1) / 2
    ra = X0 + (hmin if 'W' in hips else -0.05)
    rb = X1 - (hmin if 'E' in hips else -0.05)
    beam(ridge, (ra, ym, zr + 0.08), (rb, ym, zr + 0.08), 0.36, 0.26)
    for end, xe, xr in (('W', X0, X0 + hmin), ('E', X1, X1 - hmin)):
        if end in hips:
            for ye in (Y0, Y1):
                beam(ridge, (xe, ye, z_e + lip + 0.06), (xr, ym, zr + 0.08), 0.32, 0.22)
    return zr


def coursed_cap(role, cx, cy, prof, sides, rot, lip=0.09, course=0.6, rolls=None, seams=0):
    """A roof turned round (cx, cy) from a profile of (half-width across the flats, z) points, laid in courses: where
    it narrows upwards each course's foot stands proud of the one above; rolls up its edges."""
    pts = []
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        m = max(1, round(math.hypot(r1 - r0, z1 - z0) / course))
        pts += [(r0 + (r1 - r0) * k / m, z0 + (z1 - z0) * k / m) for k in range(m)]
    pts.append(prof[-1])
    fac = 1.0 / math.cos(math.pi / sides)

    def ringp(r, z):
        return [(cx + r * fac * math.cos(rot + 2 * math.pi * k / sides), cy + r * fac * math.sin(rot + 2 * math.pi * k / sides), z) for k in range(sides)]
    for (r0, z0), (r1, z1) in zip(pts, pts[1:]):
        lp = lip if r1 < r0 - 0.02 else 0.0
        loft(role, [ringp(r0, z0 - 0.03), ringp(r0, z0 + lp), ringp(max(r1, 0.03), z1)])
    if rolls:
        for j in range(sides):
            ang = rot + 2 * math.pi * j / sides
            path = [(cx + (r * fac + 0.05) * math.cos(ang), cy + (r * fac + 0.05) * math.sin(ang), z + 0.04) for r, z in pts if r > 0.15]
            for p, q in zip(path, path[1:]):
                beam(rolls, p, q, 0.16, 0.14)
            na = ang + math.pi / sides                       # the face's outward normal, for its standing seams
            for f in [(i + 1) / (seams + 1) for i in range(seams)]:
                ang2 = ang + 2 * math.pi / sides
                path = [(cx + r * fac * ((1 - f) * math.cos(ang) + f * math.cos(ang2)) + 0.05 * math.cos(na),
                         cy + r * fac * ((1 - f) * math.sin(ang) + f * math.sin(ang2)) + 0.05 * math.sin(na), z + 0.03) for r, z in pts if r > 0.4]
                for p, q in zip(path, path[1:]):
                    beam(rolls, p, q, 0.09, 0.1)


def dormer(xc, yd, w, zs, wall_role, roof_role, depth, hwin=1.2, shape='round', pitch=48.0, frame_role='trim'):
    """A dormer on a roof's slope facing -y: its front a gabled wall with a window recessed in its frame, under a little
    roof in courses; zs the slope's height at its front."""
    x0, x1 = xc - w / 2, xc + w / 2
    zb, zt = zs - 0.5, zs + hwin + 0.85
    zr = apex_of(w, zt, pitch)
    ww = w - 0.95
    o = (0.0, ww, zs + 0.3, zs + 0.3 + hwin - (ww / 2 if shape == 'round' else 0.0), shape, 'win', {'frame': frame_role, 'b': 0.13, 'proud': 0.07, 'sill': False})
    block(wall_role, x0, yd, x1, yd + depth, zb, zt, 0.25, {'S': [(-ww / 2 - 0.15, ww / 2 + 0.15, [o])]}, ridge=('y', zr))
    gable(roof_role, x0, yd, x1, yd + depth, zt, 'y', pitch=pitch, ov=0.16, ovg=(0.22, 0.0), th=0.15, course=0.42, lip=0.06)


# ------------------------------------------------------------------ the quays' walls and the island
def quay_wall(yw, land):
    """The quay's wall along the water at yw (the land towards `land`), its top following the quay down at the rim, with
    its coping, broken where a bridge lands."""
    reach = REACH - 0.4
    ymax = max(abs(yw - land * 0.12), abs(yw + land * 1.0))
    xmax = math.sqrt(reach ** 2 - ymax ** 2)
    for xa, xb in ((-xmax, BX0 + 0.25), (BX1 - 0.25, xmax)):
        xs = [xa + (xb - xa) * k / max(2, int((xb - xa) / 0.6)) for k in range(max(2, int((xb - xa) / 0.6)) + 1)]
        rings_w, rings_c = [], []
        for x in xs:
            h = bank_h(x, yw + land * 0.5)
            ya, yb = yw + land * 0.9, yw
            rings_w.append([(x, ya, -0.8), (x, yb, -0.8), (x, yb, h + 0.08), (x, ya, h + 0.08)])
            ya, yb = yw + land * 1.0, yw - land * 0.12
            rings_c.append([(x, ya, h - 0.06), (x, yb, h - 0.06), (x, yb, h + 0.2), (x, ya, h + 0.2)])
        loft('quay', rings_w)
        loft('trim', rings_c)


BX0, BX1 = -10.0, -3.0                                # the Upper Bridge's sides
quay_wall(YN, -1.0)
quay_wall(YF, 1.0)

IS = [(-26.8, CY - 7.2), (28.5, CY - 7.2), (33.0, CY), (28.5, CY + 7.2), (-26.8, CY + 7.2), (-30.2, CY)]
K.solid('quay', IS, -0.8, ISL - 0.06)
K.solid('pave', offset_outline(IS, -0.03), ISL - 0.3, ISL)
K.band('trim', offset_outline(IS, -0.02), ISL - 0.32, ISL + 0.12, 0.19)

# ------------------------------------------------------------------ the gate tower
TX0, TX1 = -12.5, -0.5
TY0, TY1 = CY - 6.0, CY + 6.0
TXC = (TX0 + TX1) / 2
TO = [(TX0, TY0), (TX1, TY0), (TX1, TY1), (TX0, TY1)]
DECK_T = 4.2                                          # the passage's floor
PW = 4.4                                              # its width
P_SPR = DECK_T + 3.3                                  # its arch's springing
P_TOP = P_SPR + PW / 2
ZB = ISL - 0.3
ZL = 11.4                                             # the gate storey's top
TH = 32.0                                             # the cornice's top
# the gate storey, rusticated and a little proud of the walls above, pierced by the passage
G0, G1 = TY0 - 0.15, TY1 + 0.15
K.prism_y('rustic', G0, G1, [(TX0 - 0.15, ZB), (TXC - PW / 2, ZB), (TXC - PW / 2, P_SPR), (TX0 - 0.15, P_SPR)])
K.prism_y('rustic', G0, G1, [(TXC + PW / 2, ZB), (TX1 + 0.15, ZB), (TX1 + 0.15, P_SPR), (TXC + PW / 2, P_SPR)])
K.prism_y('rustic', G0, G1, tidy([(TX0 - 0.15, P_SPR)] + head_pts(TXC, PW, P_SPR, 'round', 18) + [(TX1 + 0.15, P_SPR), (TX1 + 0.15, ZL), (TX0 - 0.15, ZL)]))
K.box('pave', TXC - PW / 2 - 0.1, G0 + 0.5, TXC + PW / 2 + 0.1, G1 - 0.5, ZB, DECK_T + 0.015)
GO = [(TX0 - 0.15, G0), (TX1 + 0.15, G0), (TX1 + 0.15, G1), (TX0 - 0.15, G1)]
K.band('trim', offset_outline(GO, -0.02), ZB, ISL + 0.55, 0.22)
K.band('trim', offset_outline(GO, -0.02), ZL - 0.28, ZL + 0.18, 0.3)
for gy, gny in ((G0, -1.0), (G1, 1.0)):              # the gate's arch: its orders, imposts, keystone
    R = lambda role, d0, d1, prof: K.relief(role, TXC, gy, 0.0, gny, d0, d1, prof)
    R('trim', -0.05, 0.24, band_shape(0.0, PW + 1.0, PW + 0.02, DECK_T - 0.02, P_SPR, 'round'))
    R('trim', -0.05, 0.13, band_shape(0.0, PW + 1.7, PW + 0.96, DECK_T - 0.02, P_SPR, 'round'))
    for s in (-1, 1):
        u0, u1 = sorted((s * (PW / 2 - 0.04), s * (PW / 2 + 1.0)))
        R('trim', -0.05, 0.34, rect(u0, P_SPR - 0.38, u1, P_SPR + 0.04))
        u0, u1 = sorted((s * (PW / 2 + 0.85), s * (PW / 2 + 1.25)))
        R('trim', -0.05, 0.2, rect(u0, DECK_T - 0.02, u1, DECK_T + 0.5))
    R('trim', -0.05, 0.42, [(-0.38, P_TOP - 0.05), (0.38, P_TOP - 0.05), (0.55, P_TOP + 1.15), (-0.55, P_TOP + 1.15)])
    R('gilt', -0.05, 0.5, [(-0.28, P_TOP + 0.35), (0.28, P_TOP + 0.35), (0.28, P_TOP + 0.85), (0.0, P_TOP + 0.6), (-0.28, P_TOP + 0.85)])
# the quoins at the gate storey's corners, long and short in turn
for cx_, cy_ in ((TX0 - 0.15, G0), (TX1 + 0.15, G0), (TX0 - 0.15, G1), (TX1 + 0.15, G1)):
    sx, sy = (1 if cx_ < TXC else -1), (1 if cy_ < CY else -1)
    z, j = ZB + 0.6, 0
    while z < ZL - 0.5:
        ln = 1.15 if j % 2 == 0 else 0.7
        xa, xb = sorted((cx_ - sx * 0.14, cx_ + sx * ln))
        ya, yb = sorted((cy_ - sy * 0.14, cy_ + sy * (1.85 - ln)))
        K.box('trim', xa, ya, xb, yb, z, z + 0.62)
        z += 0.7
        j += 1

# the tower's storeys above: frescoed walls between pilasters, windows in eared frames, the balcony door, clocks
TT = 0.55
STOREY_A, STOREY_B, STOREY_C, STOREY_D = (ZL + 0.5, 16.4), (16.8, 21.4), (21.8, 26.4), (26.8, TH - 0.9)
WIN = {'frame': 'trim', 'b': 0.22, 'proud': 0.12, 'ears': True}
S_COLS = [(-1.25, 1.25, [(0.0, 1.8, 12.05, 14.6, 'round', 'door', {'frame': 'trim', 'b': 0.26, 'proud': 0.14, 'door': 'door'}),
                         (0.0, 1.5, 17.5, 20.2, 'rect', 'win', dict(WIN, hood='cornice')),
                         (0.0, 1.3, 22.4, 24.5, 'round', 'win', {'frame': 'trim', 'b': 0.22, 'proud': 0.12, 'key': True})])]
W_COLS = [(-1.0, 1.0, [(0.0, 1.3, 22.4, 24.5, 'round', 'win', {'frame': 'trim', 'b': 0.22, 'proud': 0.12, 'key': True})])]
for u in (-3.4, 3.4):
    S_COLS.append((u - 0.8, u + 0.8, [(u, 1.1, 17.7, 19.9, 'rect', 'win', dict(WIN, hood='cornice')),
                                      (u, 1.0, 28.5, 29.5, 'circle', 'win', {'frame': 'trim', 'b': 0.2, 'proud': 0.12, 'sill': False})]))
    W_COLS.append((u - 0.8, u + 0.8, [(u, 1.1, 17.7, 19.9, 'rect', 'win', dict(WIN, hood='cornice')),
                                      (u, 1.0, 28.5, 29.5, 'circle', 'win', {'frame': 'trim', 'b': 0.2, 'proud': 0.12, 'sill': False})]))
block('tower', TX0, TY0, TX1, TY1, ZL - 0.2, TH - 0.2, TT, {'S': S_COLS, 'W': W_COLS})
for z in (STOREY_A[1] + 0.2, STOREY_B[1] + 0.2, STOREY_C[1] + 0.2):
    K.string_course('trim', TO, z, out=0.32, h=0.4)
K.cornice('trim', TO, TH, out=0.8, h=0.9)
for (cx_, cy_) in TO:                                  # the corner pilasters
    sx, sy = (1 if cx_ < TXC else -1), (1 if cy_ < CY else -1)
    xa, xb = sorted((cx_ - sx * 0.22, cx_ + sx * 0.75))
    ya, yb = sorted((cy_ - sy * 0.22, cy_ + sy * 0.75))
    K.box('trim', xa, ya, xb, yb, ZL + 0.15, TH - 0.95)
    xa, xb = sorted((cx_ - sx * 0.3, cx_ + sx * 0.85))
    ya, yb = sorted((cy_ - sy * 0.3, cy_ + sy * 0.85))
    K.box('trim', xa, ya, xb, yb, ZL + 0.15, ZL + 0.6)
    K.box('trim', xa, ya, xb, yb, TH - 1.5, TH - 1.2)
for fx, fy, nx, ny in ((TXC, TY0, 0.0, -1.0), (TX0, CY, -1.0, 0.0)):
    for u in (-1.75, 1.75):
        z0 = ZL + 0.2 if ny else 16.6
        pilaster('trim', fx, fy, nx, ny, u, z0, TH - 1.3, w=0.5, out=0.24)
    # the clock: its dial, chapter ring, hands, and the frame round it
    zc = 29.0
    disc('trim', fx, fy, nx, ny, 0.0, zc, 1.55, -0.05, 0.14, n=32)
    disc('clock', fx, fy, nx, ny, 0.0, zc, 1.25, -0.05, 0.19, n=32)
    ring('gilt', fx, fy, nx, ny, 0.0, zc, 1.02, 1.15, -0.05, 0.22, n=32)
    for k in range(12):
        ang = 2 * math.pi * k / 12
        strut('iron', fx, fy, nx, ny, 0.86 * math.cos(ang), zc + 0.86 * math.sin(ang), 1.0 * math.cos(ang), zc + 1.0 * math.sin(ang), 0.07, 0.23)
    strut('iron', fx, fy, nx, ny, 0.0, zc, -0.45, zc + 0.5, 0.11, 0.26)
    strut('iron', fx, fy, nx, ny, 0.0, zc, 0.6, zc + 0.6, 0.08, 0.28)
    disc('gilt', fx, fy, nx, ny, 0.0, zc, 0.12, -0.05, 0.3, n=12)
    K.relief('trim', fx, fy, nx, ny, -0.05, 0.2, [(-1.15, zc + 1.45), (1.15, zc + 1.45), (0.65, zc + 1.85), (0.0, zc + 2.0), (-0.65, zc + 1.85)])
# the frescoes beside the balcony door and on the storey under the clocks
for u, role in ((-3.4, 'paintA'), (3.4, 'paintB')):
    painted_field(role, TXC, TY0, 0.0, -1.0, u, 2.0, 12.4, 15.8)
    painted_field('paintC' if u < 0 else 'paintA', TXC, TY0, 0.0, -1.0, u, 1.9, 22.3, 25.9)
    painted_field('paintB' if u < 0 else 'paintC', TX0, CY, -1.0, 0.0, u, 1.9, 22.3, 25.9)
# the balcony over the gate: its slab on consoles, a stone balustrade
for gy, gny in ((TY0, -1.0),):
    K.side_prism('trim', TXC, gy, 0.0, gny, 4.8, [(-0.1, 11.55), (1.35, 11.55), (1.55, 11.72), (1.55, 11.98), (-0.1, 11.98)])
    for u in (-1.8, 0.0, 1.8):
        px, py = at(TXC, gy, 0.0, gny, u)
        K.side_prism('trim', px, py, 0.0, gny, 0.36, [(-0.1, 10.25), (0.22, 10.25), (0.35, 10.6), (1.25, 11.56), (-0.1, 11.56)])
    pts = [at(TXC, gy, 0.0, gny, -2.25, 0.0), at(TXC, gy, 0.0, gny, -2.25, 1.35), at(TXC, gy, 0.0, gny, 2.25, 1.35), at(TXC, gy, 0.0, gny, 2.25, 0.0)]
    balustrade('trim', pts, 11.98, h=0.95, step=0.28)
# the bell roof on the cornice: an ogee in coursed copper with rolls up its corners, ox-eye dormers on two faces
BELL = [(6.75, TH - 0.02), (6.05, TH + 0.5), (5.55, TH + 1.4), (5.35, TH + 2.6), (5.1, TH + 3.9), (4.5, TH + 5.1), (3.5, TH + 6.1), (2.55, TH + 6.75),
        (2.15, TH + 7.0)]
coursed_cap('copper', TXC, CY, BELL, 4, math.pi / 4, lip=0.15, course=0.62, rolls='copperRoll', seams=5)
for side in ('S', 'W'):
    if side == 'S':
        x0, y0, x1, y1 = TXC - 0.95, TY0 - 0.15, TXC + 0.95, TY0 + 2.2
        cols = {'S': [(-0.6, 0.6, [(0.0, 0.8, TH + 1.25, TH + 2.05, 'circle', 'win', {'frame': 'trim', 'b': 0.16, 'proud': 0.08, 'sill': False})])]}
        zr = apex_of(1.9, TH + 2.55, 45.0)
        block('tower', x0, y0, x1, y1, TH + 0.4, TH + 2.55, 0.25, cols, ridge=('y', zr))
        gable('copper', x0, y0, x1, y1, TH + 2.55, 'y', pitch=45.0, ov=0.14, ovg=(0.2, 0.0), th=0.14, course=0.4, lip=0.06, ridge='copperRoll')
    else:
        x0, y0, x1, y1 = TX0 - 0.15, CY - 0.95, TX0 + 2.2, CY + 0.95
        cols = {'W': [(-0.6, 0.6, [(0.0, 0.8, TH + 1.25, TH + 2.05, 'circle', 'win', {'frame': 'trim', 'b': 0.16, 'proud': 0.08, 'sill': False})])]}
        zr = apex_of(1.9, TH + 2.55, 45.0)
        block('tower', x0, y0, x1, y1, TH + 0.4, TH + 2.55, 0.25, cols, ridge=('x', zr))
        gable('copper', x0, y0, x1, y1, TH + 2.55, 'x', pitch=45.0, ov=0.14, ovg=(0.2, 0.0), th=0.14, course=0.4, lip=0.06, ridge='copperRoll')
# the open lantern: eight arched faces between pilasters, its bell inside, a cornice
ZN0 = TH + 7.0
K.solid('copper', [(TXC + 2.15 / math.cos(math.pi / 8) * math.cos(math.pi / 8 + k * math.pi / 4), CY + 2.15 / math.cos(math.pi / 8) * math.sin(math.pi / 8 + k * math.pi / 4))
                   for k in range(8)], ZN0 - 0.1, ZN0 + 0.4)
RL, ZL0, ZL1 = 1.85, ZN0 + 0.4, ZN0 + 3.9
OCT = [(TXC + RL / math.cos(math.pi / 8) * math.cos(math.pi / 8 + k * math.pi / 4), CY + RL / math.cos(math.pi / 8) * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
K.solid('tower', offset_outline(OCT, -0.2), ZL0 - 0.05, ZL0 + 0.25)
for k in range(8):
    ang = k * math.pi / 4
    fx, fy = TXC + RL * math.cos(ang), CY + RL * math.sin(ang)
    hw = RL * math.tan(math.pi / 8)
    wall('tower', fx, fy, math.cos(ang), math.sin(ang), -hw, hw, ZL0, ZL1, 0.28,
         [(-0.45, 0.45, [(0.0, 0.8, ZL0 + 0.55, ZL1 - 1.0, 'round', 'arch', {'frame': 'trim', 'b': 0.1, 'proud': 0.06})])])
    vx, vy = OCT[k]
    K.turned_box('trim', vx, vy, 0.36, 0.36, ZL0, ZL1, math.pi / 8 + ang)
K.band('trim', offset_outline(OCT, -0.03), ZL0 - 0.15, ZL0 + 0.35, 0.16)
K.cornice('trim', offset_outline(OCT, -0.03), ZL1 + 0.35, out=0.4, h=0.6)
lathe('lanternBell', MATS['bronze'], [(r * S, z * S) for r, z in ((0.0, 1.05), (0.33, 1.0), (0.45, 0.72), (0.5, 0.3), (0.72, 0.0), (0.66, -0.05), (0.0, -0.05))],
      PL.p(TXC, CY, ZL0 + 1.2), segs=16, smooth=True)
K.box('iron', TXC - 0.06, CY - 0.06, TXC + 0.06, CY + 0.06, ZL0 + 2.2, ZL1)
# the onion, a second small one, the gilt orb, the spike and the vane
ZO = ZL1 + 0.35
ONION = [(2.2, ZO), (2.55, ZO + 0.5), (2.7, ZO + 1.1), (2.45, ZO + 1.8), (1.8, ZO + 2.45), (1.0, ZO + 2.95), (0.45, ZO + 3.4), (0.3, ZO + 3.8),
         (0.52, ZO + 4.15), (0.58, ZO + 4.45), (0.4, ZO + 4.85), (0.14, ZO + 5.2)]
coursed_cap('copper', TXC, CY, ONION, 8, math.pi / 8, lip=0.11, course=0.42, rolls='copperRoll', seams=1)
lathe('orb', MATS['gilt'], [(r * S, z * S) for r, z in ((0.0, 0.0), (0.3, 0.06), (0.42, 0.36), (0.3, 0.68), (0.0, 0.74))], PL.p(TXC, CY, ZO + 5.15), segs=20, smooth=True)
K.box('iron', TXC - 0.06, CY - 0.06, TXC + 0.06, CY + 0.06, ZO + 5.8, ZO + 8.2)
K.box('gilt', TXC - 0.03, CY, TXC + 0.03, CY + 1.0, ZO + 7.1, ZO + 7.6)
K.box('gilt', TXC - 0.4, CY - 0.04, TXC + 0.4, CY + 0.04, ZO + 6.6, ZO + 6.7)

# ------------------------------------------------------------------ the main hall
HX0, HX1 = TX1, 27.5
HY0, HY1 = CY - 5.5, CY + 5.5
HO = [(HX0, HY0), (HX1, HY0), (HX1, HY1), (HX0, HY1)]
Z_G = 5.4                                             # the rusticated ground storey's top
HE = 14.4                                             # the eaves
HT = 0.5
HXC = (HX0 + HX1) / 2
BAYS = [-12.0 + 4.0 * k for k in range(7)]             # the bays' middles along the front (u)
K.box('fresco', HX0 + 0.003, HY0 + HT, HX1 - 0.003, HY1 - 0.003, ZB, HE - 0.03)
G_COLS, U_COLS = [], []
for k, u in enumerate(BAYS):
    if k == 3:
        G_COLS.append((u - 1.35, u + 1.35, [(u, 1.9, ISL + 0.05, 3.6, 'round', 'door', {'frame': 'trim', 'b': 0.3, 'proud': 0.16})]))
        U_COLS.append((u - 1.2, u + 1.2, [(u, 1.6, Z_G + 0.38, 8.45, 'round', 'door', {'frame': 'trim', 'b': 0.24, 'proud': 0.14, 'door': 'glass'}),
                                          (u, 1.4, 10.75, 12.6, 'rect', 'win', dict(WIN, b=0.2))]))
        continue
    G_COLS.append((u - 0.9, u + 0.9, [(u, 1.2, 2.35, 4.25, 'rect', 'win', {'frame': 'trim', 'b': 0.2, 'proud': 0.12, 'bars': True})]))
    if k in (0, 6):
        continue
    U_COLS.append((u - 1.0, u + 1.0, [(u, 1.4, 6.15, 8.65, 'rect', 'win', dict(WIN, b=0.2, hood='cornice')),
                                      (u, 1.4, 10.75, 12.6, 'rect', 'win', dict(WIN, b=0.2))]))
wall('rustic', HXC, HY0, 0.0, -1.0, -14.0, 14.0, ZB, Z_G, HT, G_COLS)
wall('fresco', HXC, HY0, 0.0, -1.0, -14.0, 14.0, Z_G, HE, HT, U_COLS)
K.band('trim', HO, ZB, ISL + 0.5, 0.22)
K.string_course('trim', HO, Z_G, out=0.3, h=0.42)
K.cornice('trim', HO, HE, out=0.8, h=0.9)
for k in range(1, 7):                                  # the pilasters between the bays, and at the corner
    u = -14.0 + 4.0 * k
    if k == 6:
        u = 13.65
    pilaster('trim', HXC, HY0, 0.0, -1.0, u, Z_G + 0.22, HE - 1.32, w=0.7 if k < 6 else 0.75, out=0.28)
K.box('trim', HX1 - 0.75, HY0 - 0.25, HX1 + 0.25, HY0 + 0.6, ZB, Z_G - 0.2)
for z in [2.0 + 0.7 * j for j in range(5)]:            # the rusticated corner's channels
    K.box('trim', HX1 - 0.8, HY0 - 0.3, HX1 + 0.3, HY0 + 0.65, z, z + 0.48)
# the frescoes: the big painted fields at the ends, the fields between the storeys, the frieze under the cornice
for u, w, role in ((-12.15, 2.4, 'paintA'), (11.8, 2.2, 'paintB')):
    painted_field(role, HXC, HY0, 0.0, -1.0, u, w, 6.2, 12.75)
for k, u in enumerate(BAYS):
    role = ('paintC', 'paintA', 'paintB')[k % 3]
    if 0 < k < 6 and k != 3:
        painted_field(role, HXC, HY0, 0.0, -1.0, u, 2.5, 9.55, 10.3)
    painted_field(('paintB', 'paintC', 'paintA')[k % 3], HXC, HY0, 0.0, -1.0, u, 2.5, 13.0, 13.38)
# the balcony over the portal
u3 = BAYS[3]
px, py = at(HXC, HY0, 0.0, -1.0, u3)
K.side_prism('trim', px, py, 0.0, -1.0, 3.2, [(-0.1, Z_G + 0.02), (1.0, Z_G + 0.02), (1.15, Z_G + 0.16), (1.15, Z_G + 0.36), (-0.1, Z_G + 0.36)])
for u in (-1.2, 1.2):
    qx, qy = at(HXC, HY0, 0.0, -1.0, u3 + u)
    K.side_prism('trim', qx, qy, 0.0, -1.0, 0.3, [(-0.1, Z_G - 0.9), (0.2, Z_G - 0.9), (0.95, Z_G + 0.04), (-0.1, Z_G + 0.04)])
balustrade('trim', [at(HXC, HY0, 0.0, -1.0, u3 - 1.45, 0.0), at(HXC, HY0, 0.0, -1.0, u3 - 1.45, 0.95), at(HXC, HY0, 0.0, -1.0, u3 + 1.45, 0.95),
                    at(HXC, HY0, 0.0, -1.0, u3 + 1.45, 0.0)], Z_G + 0.36, h=0.9, step=0.26)
K.relief('trim', HXC, HY0, 0.0, -1.0, -0.05, 0.24, [(u3 - 1.3, 9.35), (u3 + 1.3, 9.35), (u3 + 0.8, 10.05), (u3, 10.3), (u3 - 0.8, 10.05)])
K.relief('gilt', HXC, HY0, 0.0, -1.0, -0.05, 0.3, [(u3 - 0.35, 9.45), (u3 + 0.35, 9.45), (u3 + 0.35, 9.95), (u3, 10.12), (u3 - 0.35, 9.95)])
# the roof: tiles in courses, hipped at the end, two rows of dormers, chimneys
HPITCH = 52.0
tp_h = math.tan(math.radians(HPITCH))
RY0 = HY0 - 0.95
zr_h = hip_roof('rx0', HX0 - 1.0, RY0, HX1 + 0.95, HY1 + 0.95, HE - 0.03, pitch=HPITCH, hips='E')
for k, u in enumerate(BAYS):
    xc = HXC + u
    yd = HY0 + 0.65
    dormer(xc, yd, 1.9, HE - 0.03 + (yd - RY0) * tp_h, 'fresco', 'rx0', 2.9, hwin=1.25, shape='round')
for xc in (HXC - 8.0, HXC, HXC + 8.0):
    yd = HY0 + 3.1
    dormer(xc, yd, 1.4, HE - 0.03 + (yd - RY0) * tp_h, 'fresco', 'rx0', 2.2, hwin=0.8, shape='rect')
for xc in (HXC - 4.0, HXC + 6.0):
    K.chimney(xc, CY + 1.2, zr_h - 1.6, 2.8, w=0.85, role='brick', cap='trim')

# ------------------------------------------------------------------ the Rottmeisterhaus: stone below, two jettied timber storeys and the gable
RX0, RX1 = -26.0, TX0 + 0.3
RY0_, RY1_ = CY - 5.0, CY + 5.0
R1, R2, R3 = 5.4, 8.6, 11.8
ARCHW = {'frame': 'trim', 'b': 0.2, 'proud': 0.12, 'key': True}
xcR = (RX0 + RX1) / 2
rs_cols = {'S': [(u - 0.8, u + 0.8, [(u, 1.0, 2.5, 3.9, 'round', 'win', ARCHW)]) for u in (-5.3, -2.3, 0.7)]
                + [(3.8 - 1.0, 3.8 + 1.0, [(3.8, 1.3, ISL + 0.05, 3.6, 'round', 'door', {'frame': 'trim', 'b': 0.24, 'proud': 0.12})])],
           'W': [(u - 0.8, u + 0.8, [(u, 1.0, 2.5, 3.9, 'round', 'win', ARCHW)]) for u in (-2.2, 2.2)]}
block('rustic', RX0, RY0_, RX1, RY1_, ZB, R1, 0.5, rs_cols)
RO = [(RX0, RY0_), (RX1, RY0_), (RX1, RY1_), (RX0, RY1_)]
K.band('trim', RO, R1 - 0.38, R1 - 0.05, 0.14)
K.band('trim', RO, ZB, ISL + 0.45, 0.18)


def timber_face(fx, fy, nx, ny, L, lo, hi, z0, z1, pattern, t=0.3, role='plaster'):
    """A timber-framed face: plaster pierced by small-paned windows in white frames, and the framing in relief: the
    sill and head beams, posts at every bay, rails under and over the windows, St Andrew's crosses in the breasts
    and in the closed bays."""
    n = len(pattern)
    bw = L / n
    us = [-L / 2 + bw * k for k in range(n + 1)]
    cols = []
    for k, c in enumerate(pattern):
        uc = (us[k] + us[k + 1]) / 2
        if c == 'W':
            cols.append((uc - 0.56, uc + 0.56, [(uc, 0.95, z0 + 0.98, z0 + 2.36, 'rect', 'win', {'frame': 'sash', 'b': 0.07, 'proud': 0.07, 'sill': False})]))
    wall(role, fx, fy, nx, ny, lo, hi, z0, z1, t, cols)
    R = lambda d1, prof: K.relief('timber', fx, fy, nx, ny, -0.05, d1, prof)
    R(0.13, rect(-L / 2, z0, L / 2, z0 + 0.3))
    R(0.13, rect(-L / 2, z1 - 0.28, L / 2, z1))
    for u in us:
        R(0.115, rect(u - 0.13, z0 + 0.2, u + 0.13, z1 - 0.18))
    for k, c in enumerate(pattern):
        a, b = us[k] + 0.13, us[k + 1] - 0.13
        if c == 'W':
            R(0.105, rect(a - 0.05, z0 + 0.83, b + 0.05, z0 + 0.98))
            R(0.105, rect(a - 0.05, z0 + 2.36, b + 0.05, z0 + 2.5))
            strut('timber', fx, fy, nx, ny, a, z0 + 0.3, b, z0 + 0.83, 0.13, 0.095)
            strut('timber', fx, fy, nx, ny, a, z0 + 0.83, b, z0 + 0.3, 0.13, 0.09)
        else:
            strut('timber', fx, fy, nx, ny, a, z0 + 0.3, b, z1 - 0.28, 0.17, 0.095)
            strut('timber', fx, fy, nx, ny, a, z1 - 0.28, b, z0 + 0.3, 0.17, 0.09)
            R(0.1, rect(a - 0.05, z0 + 1.45, b + 0.05, z0 + 1.6))


def timber_storey(x0, y0, x1, y1, z0, z1, pat_s, pat_w):
    """A jettied timber storey: its core, the S and W faces framed, the corner posts, and the joist ends under it."""
    t = 0.3
    K.box('plaster', x0 + t, y0 + t, x1, y1 - 0.003, z0 - 0.02, z1 - 0.03)
    fx, fy, nx, ny, L = face_of(x0, y0, x1, y1, 'S')
    timber_face(fx, fy, nx, ny, L, -L / 2, L / 2, z0, z1, pat_s, t)
    fx, fy, nx, ny, L = face_of(x0, y0, x1, y1, 'W')
    lo, hi = skin_range('W', L, ('S', 'W'), t)
    timber_face(fx, fy, nx, ny, L, lo, hi, z0, z1, pat_w, t)
    K.box('timber', x0 - 0.16, y0 - 0.16, x0 + 0.3, y0 + 0.3, z0, z1)
    K.box('timber', x0 - 0.16, y1 - 0.3, x0 + 0.3, y1 + 0.16, z0, z1)
    for k in range(int((x1 - x0 - 0.6) / 0.8) + 1):           # the joist ends under the jetty
        x = x0 + 0.5 + 0.8 * k
        if x > x1 - 0.4:
            break
        K.box('timber', x - 0.11, y0 - 0.05, x + 0.11, y0 + 0.7, z0 - 0.3, z0 + 0.05)
    for k in range(int((y1 - y0 - 0.6) / 0.8) + 1):
        y = y0 + 0.5 + 0.8 * k
        if y > y1 - 0.4:
            break
        K.box('timber', x0 - 0.05, y - 0.11, x0 + 0.7, y + 0.11, z0 - 0.3, z0 + 0.05)
    for k in range(0, len(pat_w) + 1, 2):                     # the brackets under the jetty over the water
        y = y0 + (y1 - y0) * k / len(pat_w)
        y = min(max(y, y0 + 0.4), y1 - 0.4)
        K.side_prism('timber', x0, y, -1.0, 0.0, 0.2, [(-0.75, z0 - 1.25), (-0.55, z0 - 1.25), (0.02, z0 - 0.28), (-0.75, z0 - 0.28)])


timber_storey(RX0 - 0.6, RY0_ - 0.6, RX1, RY1_ + 0.6, R1, R2, 'XWWXWWXWX', 'XWWXWWX')
timber_storey(RX0 - 1.2, RY0_ - 1.2, RX1, RY1_ + 1.2, R2, R3, 'XWWXWWXWW', 'XWWXXWWX')
# the gable over the water, jettied again, framed, its windows recessed
GX = RX0 - 1.5
RPITCH = 56.0
GH = (RY1_ + 1.2) - CY                                 # the roof's half span
zr_g = apex_of(2 * GH, R3, RPITCH)
K.prism_x('plaster', GX + 0.25, GX + 0.9, [(CY - GH + 0.2, R3 - 0.05), (CY + GH - 0.2, R3 - 0.05), (CY, zr_g - 0.35)])
gcols = [(u - 0.55, u + 0.55, [(u, 0.85, R3 + 0.75, R3 + 2.0, 'rect', 'win', {'frame': 'sash', 'b': 0.07, 'proud': 0.07, 'sill': False})]) for u in (-2.0, 2.0)]
gcols.append((-0.5, 0.5, [(0.0, 0.75, R3 + 3.95, R3 + 4.95, 'rect', 'win', {'frame': 'sash', 'b': 0.07, 'proud': 0.07, 'sill': False})]))
wall('plaster', GX, CY, -1.0, 0.0, -GH, GH, R3 - 0.02, R3, 0.3, gcols, ridge=(zr_g, GH))


def gz(u):
    return R3 + (zr_g - 0.1 - R3) * (1.0 - abs(u) / GH)


GR = lambda d1, prof: K.relief('timber', GX, CY, -1.0, 0.0, -0.05, d1, prof)
GR(0.13, rect(-GH + 0.2, R3, GH - 0.2, R3 + 0.3))
GR(0.12, rect(-GH * 0.55, R3 + 3.3, GH * 0.55, R3 + 3.55))
GR(0.115, rect(-0.13, R3 + 0.2, 0.13, R3 + 3.4))
for u in (-3.1, -1.25, 1.25, 3.1):
    GR(0.115, rect(u - 0.13, R3 + 0.2, u + 0.13, gz(abs(u) + 0.13)))
for s in (-1, 1):
    lo_, hi_ = sorted((s * 0.47, s * 0.73))                                                       # the posts by the top window
    GR(0.115, rect(lo_, R3 + 3.45, hi_, gz(0.73) - 0.05))
    strut('timber', GX, CY, -1.0, 0.0, s * 3.2, R3 + 0.3, s * 4.9, gz(4.9) - 0.05, 0.17, 0.095)       # the braces at the gable's feet
    strut('timber', GX, CY, -1.0, 0.0, s * 0.73, R3 + 3.55, s * 2.0, gz(2.0) - 0.1, 0.15, 0.09)       # and over the collar
    lo_, hi_ = sorted((s * 1.38, s * 2.97))                                                       # the breast under each window
    strut('timber', GX, CY, -1.0, 0.0, lo_, R3 + 0.3, hi_, R3 + 0.68, 0.13, 0.095)
    strut('timber', GX, CY, -1.0, 0.0, lo_, R3 + 0.68, hi_, R3 + 0.3, 0.13, 0.09)
    GR(0.105, rect(lo_ - 0.05, R3 + 0.66, hi_ + 0.05, R3 + 0.75))
    GR(0.105, rect(lo_ - 0.05, R3 + 2.0, hi_ + 0.05, R3 + 2.14))
for k in range(int((2 * GH - 0.6) / 0.8) + 1):        # the gable's joist ends, and its brackets
    y = CY - GH + 0.5 + 0.8 * k
    if y > CY + GH - 0.4:
        break
    K.box('timber', GX - 0.05, y - 0.11, GX + 0.45, y + 0.11, R3 - 0.3, R3 + 0.05)
for y in (CY - GH + 0.6, CY - 2.0, CY + 2.0, CY + GH - 0.6):
    K.side_prism('timber', GX, y, -1.0, 0.0, 0.2, [(-0.45, R3 - 1.05), (-0.25, R3 - 1.05), (0.02, R3 - 0.28), (-0.45, R3 - 0.28)])
# its roof, steep and tiled in courses, with two dormers on the river side and a chimney
gable('rx1', GX, CY - GH, RX1, CY + GH, R3, 'x', pitch=RPITCH, ov=0.45, ovg=(0.5, 0.2))
for xc in (-22.6, -16.4):
    yd = CY - GH + 1.4
    dormer(xc, yd, 1.6, roof_z(CY - GH, R3, RPITCH, 0.45, 0.24, 1.4), 'plaster', 'rx1', 2.3, hwin=1.0, shape='rect', pitch=50.0, frame_role='sash')
K.chimney(-17.5, CY + 1.0, zr_g - 2.4, 3.0, w=0.8, role='brick', cap='trim')


# ------------------------------------------------------------------ the Upper Bridge, from both banks to the tower
def arc_yz(ya, yb, zs, rise):
    pts = arc((ya + yb) / 2, abs(yb - ya), zs, rise, 14)
    return pts if ya < yb else pts[::-1]


def WR(role, d0, d1, pts):
    """A shape on the bridge's west face, from (y, z) points."""
    K.relief(role, BX0, 0.0, -1.0, 0.0, d0, d1, [(-y, z) for y, z in pts])


def bridge(yA, yW, arches, piers, pulpit=None):
    """Half the Upper Bridge, from the tower's face at yA to the bank's water line at yW: its body with segmental arches
    in voussoirs, cutwaters on its piers, the deck's cornice, parapets with coping, the paving; a pulpit over a pier
    for the statue. Returns the deck's height along it."""
    sg = 1.0 if yW > yA else -1.0
    y_in, y_end = yA - sg * 0.6, yW + sg * 1.5

    def dk(y):
        f = min(1.0, max(0.0, (y - yA) / (yW - yA)))
        return DECK_T + (BANK + 0.05 - DECK_T) * f
    poly = [(y_in, -0.8)]
    for ya, yb, zs, rise in arches:
        poly += [(ya, -0.8), (ya, zs)] + arc_yz(ya, yb, zs, rise) + [(yb, zs), (yb, -0.8)]
    poly += [(y_end, -0.8), (y_end, BANK + 0.05), (yW, BANK + 0.05), (yA, DECK_T), (y_in, DECK_T)]
    K.prism_x('bridge', BX0, BX1, tidy(poly))
    # the voussoirs round each arch on the west face, the keystone proud
    for ya, yb, zs, rise in arches:
        c, w = (ya + yb) / 2, abs(yb - ya)
        hw = w / 2
        rr = (hw * hw + rise * rise) / (2 * rise)
        a0 = math.asin(min(1.0, hw / rr))
        zc = zs + rise - rr
        nv = 2 * int(rr * 2 * a0 / 1.1) + 1
        for j in range(nv):
            t0, t1 = -a0 + 2 * a0 * j / nv, -a0 + 2 * a0 * (j + 1) / nv
            key = j == nv // 2
            ro = rr + (0.72 if key else 0.5)
            pts = [(c + rr * math.sin(t0), zc + rr * math.cos(t0)), (c + rr * math.sin(t1), zc + rr * math.cos(t1)),
                   (c + ro * math.sin(t1), zc + ro * math.cos(t1)), (c + ro * math.sin(t0), zc + ro * math.cos(t0))]
            WR('trim' if key else 'bridge', -0.05, 0.2 if key else (0.12 if j % 2 else 0.09), pts)
    # the deck's cornice
    WR('trim', -0.05, 0.24, [(yA, DECK_T - 0.56), (yW, BANK + 0.05 - 0.56), (yW, BANK + 0.05 - 0.26), (yA, DECK_T - 0.26)])
    # the cutwaters, capped, or carried up into the pulpit
    for ya, yb in piers:
        ym, hp = (ya + yb) / 2, abs(yb - ya) / 2
        tri = [(BX0 + 0.1, ym - hp), (BX0 + 0.1, ym + hp), (BX0 - 2.0, ym)]
        if pulpit is not None and abs(ym - pulpit) < 0.01:
            K.solid('bridge', tri, -0.8, dk(ym) - 0.3)
            K.band('trim', offset_outline(tri, -0.02), dk(ym) - 0.6, dk(ym) - 0.28, 0.2)
            K.solid('pave', offset_outline(tri, -0.05), dk(ym) - 0.3, dk(ym) + 0.035)
            tip = (BX0 - 1.55, ym)
            for e in ((BX0 + 0.3, ym - hp + 0.15), (BX0 + 0.3, ym + hp - 0.15)):
                L = math.hypot(e[0] - tip[0], e[1] - tip[1])
                ang = math.atan2(e[1] - tip[1], e[0] - tip[0])
                cx_, cy_ = (e[0] + tip[0]) / 2, (e[1] + tip[1]) / 2
                K.turned_box('bridge', cx_, cy_, L, 0.42, dk(ym) - 0.3, dk(ym) + 0.95, ang)
                K.turned_box('trim', cx_, cy_, L + 0.1, 0.6, dk(ym) + 0.9, dk(ym) + 1.1, ang)
            px, py = tip
            K.box('trim', px - 0.55, py - 0.55, px + 0.55, py + 0.55, dk(ym), dk(ym) + 0.35)
            K.box('bridge', px - 0.42, py - 0.42, px + 0.42, py + 0.42, dk(ym) + 0.3, dk(ym) + 1.45)
            K.box('trim', px - 0.55, py - 0.55, px + 0.55, py + 0.55, dk(ym) + 1.4, dk(ym) + 1.7)
            STATUES.append((px, py, dk(ym) + 1.7))
        else:
            zt = max(zs for _, _, zs, _ in arches) + 1.7
            K.solid('bridge', tri, -0.8, zt)
            bm = K.bm('trim')
            base = [bm.verts.new(PL.p(x, y, zt - 0.05)) for x, y in offset_outline(tri, 0.12)]
            tv = bm.verts.new(PL.p(BX0 + 0.1, ym, zt + 1.2))
            bm.faces.new(base[::-1])
            for k in range(3):
                bm.faces.new((base[k], base[(k + 1) % 3], tv))
    # the parapets with their coping, the posts at the bank, the paving
    y_post = yW + sg * 1.3
    stations = sorted({yA - sg * 0.1, yW, y_post})
    gap = None
    if pulpit is not None:
        hp = next(abs(b - a) / 2 for a, b in piers if abs((a + b) / 2 - pulpit) < 0.01)
        gap = (pulpit - hp + 0.1, pulpit + hp - 0.1)
    for xa, xb, west in ((BX0 - 0.06, BX0 + 0.42, True), (BX1 - 0.42, BX1 + 0.06, False)):
        spans = [(stations[0], stations[-1])]
        if west and gap:
            spans = [(stations[0], gap[0]), (gap[1], stations[-1])]
        for s0, s1 in spans:
            ys = sorted({s0, s1} | {y for y in stations if s0 < y < s1})
            loft('bridge', [[(xa, y, dk(y) - 0.3), (xb, y, dk(y) - 0.3), (xb, y, dk(y) + 0.95), (xa, y, dk(y) + 0.95)] for y in ys])
            loft('trim', [[(xa - 0.08, y, dk(y) + 0.9), (xb + 0.08, y, dk(y) + 0.9), (xb + 0.08, y, dk(y) + 1.1), (xa - 0.08, y, dk(y) + 1.1)] for y in ys])
        xm = (xa + xb) / 2
        K.box('bridge', xm - 0.42, y_post - 0.42, xm + 0.42, y_post + 0.42, BANK - 0.2, BANK + 1.4)
        K.box('trim', xm - 0.52, y_post - 0.52, xm + 0.52, y_post + 0.52, BANK + 1.35, BANK + 1.55)
        K.blob('trim', xm, y_post, BANK + 1.85, 0.3)
    ys = sorted({y_in, yA, yW, yW + sg * 1.2})
    loft('pave', [[(BX0 + 0.4, y, dk(y) - 0.2), (BX1 - 0.4, y, dk(y) - 0.2), (BX1 - 0.4, y, dk(y) + 0.035), (BX0 + 0.4, y, dk(y) + 0.035)] for y in ys])
    return dk


STATUES = []
deck_near = bridge(TY0, YN, [(-11.8, -16.8, 0.15, 2.45), (-18.8, -23.8, 0.1, 1.6)], [(-16.8, -18.8)], pulpit=-17.8)
deck_far = bridge(TY1, YF, [(3.8, 7.8, 0.15, 2.15), (9.6, 13.6, 0.1, 1.5)], [(7.8, 9.6)])


def scan_mesh(folder, cut, keep=24000):
    """A scanned figure's mesh, thinned to `keep` vertices (it stands a few metres tall on the tile), stood up."""
    src = import_model(folder, folder + 'Figure')
    n = len(src.data.vertices)
    if n > keep:
        mod = src.modifiers.new('thin', 'DECIMATE')
        mod.ratio = keep / n
        thin = bpy.data.meshes.new_from_object(src.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        src.modifiers.remove(mod)
        old = src.data
        src.data = thin
        bpy.data.meshes.remove(old)
    stand_sourced(src, cut=cut, turn=0.0, height=S, z=0.0, mat=MATS['statue'], report=False)
    me = src.data
    bpy.data.objects.remove(src, do_unlink=True)
    return me


NEPOMUK = scan_mesh('nepomuk', 0.2)
for k, (x, y, z) in enumerate(STATUES):               # St John of Nepomuk on the pulpit, facing the river and the camera
    ob = bpy.data.objects.new(f'statue{k}', NEPOMUK)
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(math.atan2(CAMY, CAMX) + math.pi / 2, 4, 'Z') @ Matrix.Scale(3.0, 4)

# ------------------------------------------------------------------ the houses on the far bank
SH = 3.0


def house(x0, x1, nst, tone, rt, kind, seed, west=False):
    """A townhouse facing the river: windows and a door recessed in their frames, shutters, string courses, the eaves'
    cornice; its gable to the river or its eaves with dormers; a tiled roof in courses and a chimney."""
    hr = random.Random(seed)
    y0 = YF + 2.3
    xm = max(abs(x0), abs(x1)) + 0.6
    y1 = min(y0 + 10.5, math.sqrt((REACH - 3.6) ** 2 - xm ** 2) - 0.6)
    zb = min(bank_h(x, y) for x in (x0, x1) for y in (y0, y1)) - 0.4
    zf0 = BANK + 0.25
    zt = zf0 + nst * SH + 0.45
    t = 0.45
    role = f'w{tone}'
    w, d = x1 - x0, y1 - y0
    pitch = hr.choice((48.0, 52.0, 55.0))
    sh = hr.choice((None, 'shutter', 'shutterB'))
    hood = hr.choice((None, 'cornice', 'seg'))
    n = 3 if w >= 8.2 else 2
    axes = [-w / 2 + w * (i + 0.5) / n for i in range(n)]
    door_i = hr.randrange(n)

    def column(uc, ground_door, floors):
        ops = []
        if ground_door:
            shape = hr.choice(('round', 'rect'))
            ops.append((uc, 1.25, zf0 - 0.2, zf0 + (1.95 if shape == 'round' else 2.45), shape, 'door', {'frame': 'trim', 'b': 0.22, 'proud': 0.12}))
        else:
            ops.append((uc, 1.1, zf0 + 0.85, zf0 + 2.3, 'rect', 'win', {'frame': 'trim', 'b': 0.17, 'proud': 0.1}))
        for f in range(1, floors):
            z = zf0 + f * SH
            opt = {'frame': 'trim', 'b': 0.17, 'proud': 0.1}
            if sh:
                opt['shutters'] = sh
            if hood and f == 1:
                opt['hood'] = hood
            ops.append((uc, 1.05, z + 0.85, z + 2.4, 'rect', 'win', opt))
        return ops
    attic = {'frame': 'trim', 'b': 0.15, 'proud': 0.09}
    front = [[uc - 0.8, uc + 0.8, column(uc, i == door_i, nst)] for i, uc in enumerate(axes)]
    sides = {'S': front}
    if kind == 'gable':
        zr = apex_of(w, zt, pitch)
        top = [(0.0, 0.85, zt + 0.55, zt + 1.75, 'rect', 'win', attic)]
        if zr - zt > 4.6:
            top.append((0.0, 0.62, zt + 2.6, zt + 3.4, 'rect', 'win', attic))
        if n == 3:
            front[1][2] += top
        else:
            front.append([-0.55, 0.55, top])
    else:
        zr = apex_of(d, zt, pitch)
    if west:
        m = 2 if d > 7.0 else 1
        wax = [-d / 2 + d * (i + 0.5) / m for i in range(m)] if m == 2 else [-d / 4]
        cols = [[uc - 0.8, uc + 0.8, column(uc, False, nst)] for uc in wax]
        if kind != 'gable':
            cols.append([-0.55, 0.55, [(0.0, 0.85, zt + 0.55, zt + 1.75, 'rect', 'win', attic)]])
            if m == 1:
                cols[0][0], cols[0][1] = max(cols[0][0], -d / 2 + 0.6), min(cols[0][1], -0.7)
        sides['W'] = cols
    block(role, x0, y0, x1, y1, zb, zt, t, sides, ridge=('y' if kind == 'gable' else 'x', zr))
    ol = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.band('trim', ol, zb, BANK + 0.45, 0.12)
    K.string_course('trim', ol, zf0 + SH - 0.15, out=0.14, h=0.26)
    K.band('trim', ol, zt - 0.3, zt + 0.02, 0.3)
    if kind == 'gable':
        zr_ = gable(f'ry{rt}', x0, y0, x1, y1, zt, 'y', pitch=pitch, ov=0.4, ovg=(0.35, 0.0))
        cx_, cy_ = (x0 + x1) / 2 + hr.choice((-1, 1)) * 1.0, y0 + d * 0.62
    else:
        zr_ = gable(f'rx{rt}', x0, y0, x1, y1, zt, 'x', pitch=pitch, ov=0.45, ovg=(0.3 if west else 0.0, 0.0))
        if d >= 8.0:
            for uc in (axes if n == 2 else axes[::2]):
                yd = y0 + 0.75
                dormer((x0 + x1) / 2 + uc, yd, 1.5, roof_z(y0, zt, pitch, 0.45, 0.24, 0.75), role, f'rx{rt}', 2.8, hwin=0.95, shape='rect', pitch=50.0)
        cx_, cy_ = (x0 + x1) / 2 + hr.uniform(-w * 0.25, w * 0.25), (y0 + y1) / 2 + 1.0
    if hr.random() < 0.75:
        K.chimney(cx_, cy_, zr_ - 2.2, 3.0, w=0.75, role='brick', cap='trim')


HOUSES = [(-21.0, -16.1, 4, 0, 0, 'gable', True), (-16.06, -10.3, 3, 4, 2, 'eaves', False),
          (-2.7, 5.2, 4, 1, 1, 'eaves', True), (5.24, 11.0, 4, 3, 3, 'gable', False), (11.04, 16.0, 3, 6, 0, 'gable', False),
          (16.04, 21.4, 4, 2, 2, 'eaves', False)]
for k, (x0, x1, nst, tone, rt, kind, west) in enumerate(HOUSES):
    house(x0, x1, nst, tone, rt, kind, 900 + k, west)

# ------------------------------------------------------------------ trees in groups, lamps, benches, boats, people
for gi, grp in enumerate(TREE_GROUPS):
    blobs = []
    for k, (x, y) in enumerate(grp):
        g = bank_h(x, y)
        cr = rng.uniform(1.75, 2.15)
        cz = g + rng.uniform(3.4, 4.2) + cr * 0.6
        blobs.append((PL.p(x, y, cz), cr * S, 0.85))
        for j in range(3):
            a, o = rng.uniform(0, 2 * math.pi), rng.uniform(0.45, 0.7) * cr
            blobs.append((PL.p(x + o * math.cos(a), y + o * math.sin(a), cz - rng.uniform(0.2, 0.55) * cr), cr * rng.uniform(0.55, 0.72) * S, 0.85))
        tube(f'trunk{gi}_{k}', MATS['trunk'], [PL.p(x, y, g - 0.3), PL.p(x + 0.15, y - 0.1, g + 1.8), PL.p(x, y, cz - 0.4)], 0.24 * S)
    blob_cloud(f'crown{gi}', LEAVES[gi % len(LEAVES)], blobs, subdivisions=2)


def lamp(x, y, z, h=4.0):
    K.box('iron', x - 0.08, y - 0.08, x + 0.08, y + 0.08, z - 0.1, z + h)
    K.box('iron', x - 0.16, y - 0.16, x + 0.16, y + 0.16, z - 0.1, z + 0.5)
    K.box('lampGlass', x - 0.24, y - 0.24, x + 0.24, y + 0.24, z + h, z + h + 0.55)
    bm = K.bm('iron')
    base = [bm.verts.new(PL.p(x + dx, y + dy, z + h + 0.53)) for dx, dy in ((-0.34, -0.34), (0.34, -0.34), (0.34, 0.34), (-0.34, 0.34))]
    tv = bm.verts.new(PL.p(x, y, z + h + 0.95))
    bm.faces.new(base[::-1])
    for k in range(4):
        bm.faces.new((base[k], base[(k + 1) % 4], tv))


for x in (-21.0, -15.0, 0.5, 13.5, 20.5):
    lamp(x, YN - 1.3, BANK)
for x in (-15.0, -8.0, 0.0, 9.0):
    lamp(x, YF + 1.2, BANK)
for xb, yb in ((-17.8, YN - 2.6), (2.5, YN - 3.6)):
    K.box('wood', xb - 1.0, yb - 0.25, xb + 1.0, yb + 0.25, BANK + 0.42, BANK + 0.5)
    K.box('wood', xb - 1.0, yb - 0.32, xb + 1.0, yb - 0.24, BANK + 0.5, BANK + 0.95)
    for sx in (-0.85, 0.85):
        K.box('iron', xb + sx - 0.05, yb - 0.25, xb + sx + 0.05, yb + 0.25, BANK - 0.05, BANK + 0.43)


def boat(x, y, a, length, beam_, canopy=False):
    """A riverboat: its hull lofted from bow to stern, a pale rubbing strake round its gunwale, benches, and a canopy on
    posts."""
    ca, sa = math.cos(a), math.sin(a)
    pt = lambda u, v, z: (x + ca * u - sa * v, y + sa * u + ca * v, z)

    def half(u):
        return max(0.08, beam_ / 2 * max(0.0, 1.0 - (abs(u) / (length / 2)) ** 2.2) ** 0.5)
    us = [-length / 2 + length * k / 8 for k in range(9)]
    loft('hull', [[pt(u, -half(u), 0.75 + 0.25 * (abs(u) / (length / 2)) ** 2), pt(u, -half(u) * 0.7, -0.15), pt(u, half(u) * 0.7, -0.15),
                   pt(u, half(u), 0.75 + 0.25 * (abs(u) / (length / 2)) ** 2)] for u in us])
    loft('boat', [[pt(u, -half(u) - 0.06, 0.6), pt(u, half(u) + 0.06, 0.6), pt(u, half(u) + 0.06, 0.74), pt(u, -half(u) - 0.06, 0.74)] for u in us[1:-1]])
    for k in range(int(length / 1.6) - 1):
        u = -length / 2 + 1.6 * (k + 1)
        px, py, _ = pt(u, 0.0, 0)
        K.turned_box('wood', px, py, 0.35, 2 * half(u) - 0.2, 0.4, 0.62, a)
    if canopy:
        for su in (-length * 0.28, length * 0.28):
            for sv in (-beam_ * 0.38, beam_ * 0.38):
                px, py, _ = pt(su, sv, 0)
                K.box('iron', px - 0.05, py - 0.05, px + 0.05, py + 0.05, 0.6, 2.4)
        cx_, cy_, _ = pt(0.0, 0.0, 0)
        K.turned_box('canopy', cx_, cy_, length * 0.62, beam_ * 0.86, 2.35, 2.5, a)


boat(-20.5, -19.5, 0.1, 7.5, 2.3, canopy=True)
boat(12.5, YF - 1.5, 0.06, 5.5, 1.6)
boat(28.0, CY - 9.6, -0.1, 5.0, 1.5)

SPOTS = [(TXC - 1.6, -13.5, deck_near(-13.5)), (TXC + 1.4, -15.2, deck_near(-15.2)), (TXC - 0.6, -19.8, deck_near(-19.8)),
         (TXC + 1.8, -21.6, deck_near(-21.6)), (TXC + 0.3, -23.8, deck_near(-23.8)), (TXC - 1.2, 6.0, deck_far(6.0)),
         (-18.5, YN - 3.2, BANK), (-12.5, YN - 1.9, BANK), (-11.2, YN - 4.5, BANK), (-1.5, YN - 2.0, BANK), (1.2, YN - 5.2, BANK),
         (5.5, YN - 1.8, BANK), (10.5, YN - 2.4, BANK), (14.8, YN - 1.6, BANK), (19.0, YN - 2.0, BANK), (-6.0, YN - 4.0, BANK),
         (4.0, CY - 6.4, ISL), (9.5, CY - 6.5, ISL), (17.0, CY - 6.3, ISL), (24.5, CY - 6.5, ISL), (29.5, CY - 1.0, ISL),
         (-18.0, YF + 1.0, BANK), (2.0, YF + 1.2, BANK), (7.5, YF + 0.9, BANK), (18.0, YF + 1.1, BANK)]
K.people(SPOTS, PL.people_scale(1.5), seed=17)

K.build(dict(MATS, **{f'lf{k}': m for k, m in enumerate(LEAVES)}))
R = Matrix.Rotation(TURN, 4, 'Z')
for ob in bpy.data.objects:
    if ob.type in ('MESH', 'CURVE'):
        ob.matrix_world = R @ ob.matrix_world
render('bamberg')
