# Reims Cathedral (Notre-Dame de Reims) in the high-quality look (hq.py, parts.py), laid out in metres and drawn
# big, seen from its parvis at the north-west. Every window, niche and door is a real opening through a wall's
# skin, its glass, door leaf or statue set back in the reveal, its orders stepping in, its frame and hood mould
# standing proud. The west front: the three deep portals between their buttresses, each under a tall pointed
# gable with its sculpture group in a recess, crockets and a finial; the jamb statues on their pedestals under
# canopies stepping in with the orders (the Smiling Angel among them on the north portal), figures up the
# archivolts, the trumeau statues, and the tympana glazed in tracery as Reims has them; the buttresses' statues,
# tabernacles and pinnacles; the great rose in real tracery deep in its pointed arch over a row of glazed lancets;
# the towers' tall two-light windows; the Gallery of Kings, a king in every niche under its crocketed canopy,
# running across the front and round the north tower; the central gable with its group; the two towers' open
# belfry stages, the sky showing through their tall lancet bays, the openwork octagonal turrets at their corners
# under crocketed pinnacles, their flat tops behind openwork parapets (no spires). The nave and choir: aisle and
# clerestory windows in bar tracery with sills, openwork parapets, buttress piers with blind arcading, the angels
# in their tabernacles on the piers under tall crocketed pinnacles, flying buttresses in two tiers. The north
# transept front: its portal, rose and gable between its two tower stumps with their louvred bays. The chevet's
# ambulatory and radiating chapels, its radiating flyers and pinnacles, and the little angel's flèche at the east
# end of the roof. Lead roofs laid in courses with batten rolls, ridge rolls and fleur-de-lys cresting. The Palais
# du Tau beside it: real windows and doors, a slate mansard with dormers and chimneys, the Gothic hall's tall roof.
# The parvis in setts with a flagstone apron, Joan of Arc on her horse on her pedestal, lamps, plane trees in groups
# of smooth crowns, people. Statues: the scanned Madonnina (UBICA.srl) as the saints and kings, the Winged Victory
# of Samothrace (CosmoWenman) as the angels, the equestrian Napoleon standing in for Joan (all CC BY 4.0, _sources/).
# Run: blender -b --factory-startup -P reims.py -- reims-1024.png 1024 reims.blend [samples]
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup(top='paving')
BEFORE = set(bpy.data.objects)
S = 0.021                                             # metres to the tile's units
PL = Plan(S, origin=(0.0, -2.0))
K = Kit(PL)
TURN = math.radians(10.0)                             # the scene turned on the tile at the end
_ca = math.atan2(-math.cos(math.radians(32.0)), -math.sin(math.radians(32.0))) - TURN
CAMX, CAMY = math.cos(_ca), math.sin(_ca)             # towards the camera, in the plan
rng = random.Random(1211)


def seen(nx, ny):
    return nx * CAMX + ny * CAMY > 0.05


# ------------------------------------------------------------------ materials
def stone(name, base, vary, rough=0.76, bump=0.12, cav=0.55):
    return cavity(material(name, base, rough, vary=vary, vary_scale=1.0 / (2.5 * S), bump=bump, bump_scale=1.0 / (0.3 * S)), 0.01, cav)


MATS = {
    'wall': cavity(ashlar('rmWall', '#ddd3be', '#ccc2ac', '#d3c8b2', 1.3, 0.62, S), 0.012, 0.5),
    'pier': cavity(ashlar('rmPier', '#d4c9b3', '#c3b8a2', '#cabfa9', 1.1, 0.55, S), 0.012, 0.5),
    'trim': stone('rmTrim', '#ebe3d2', '#e0d7c4', rough=0.7),
    'statue': stone('rmStatue', '#e6dcc8', '#d8cdb7', rough=0.72),
    'glass': material('rmGlass', '#2d4877', 0.35, vary='#433f78', vary_scale=1.0 / (1.2 * S)),
    'dark': material('rmDark', '#4d463e', 0.9),
    'door': material('rmDoor', '#5a3d27', 0.62, vary='#4b321f', vary_scale=1.0 / (0.6 * S), bump=0.1, bump_scale=1.0 / (0.1 * S)),
    'iron': material('rmIron', '#3f3c38', 0.5, metallic=0.5),
    'lead': cavity(material('rmLead', '#6d7883', 0.5, vary='#64707b', vary_scale=1.0 / (4.0 * S), metallic=0.3, bump=0.08,
                            bump_scale=1.0 / (0.4 * S)), 0.008, 0.6),
    'roll': material('rmRoll', '#86909a', 0.45, metallic=0.35),
    'crest': material('rmCrest', '#a2abb2', 0.4, metallic=0.45),
    'gilt': material('rmGilt', '#d3a64c', 0.3, metallic=0.8),
    'louvre': material('rmLouvre', '#6a6159', 0.8),
    'slate': cavity(material('rmSlate', '#57626f', 0.55, vary='#4e5965', vary_scale=1.0 / (3.0 * S), bump=0.12, bump_scale=1.0 / (0.25 * S)), 0.006, 0.65),
    'sridge': material('rmSlateRidge', '#48515d', 0.5, metallic=0.2),
    'tau': cavity(ashlar('rmTau', '#e7dcc6', '#d2c6af', '#ddd1ba', 1.0, 0.45, S), 0.01, 0.5),
    'htrim': stone('rmHTrim', '#f2ecde', '#e7e0d0', rough=0.7),
    'hglass': material('rmHGlass', '#45596b', 0.4, vary='#51677b', vary_scale=1.0 / (2.0 * S)),
    'sash': material('rmSash', '#efebe2', 0.6),
    'chim': stone('rmChim', '#cdbfa6', '#bdae94', rough=0.82),
    'flags': cavity(ashlar('rmFlags', '#d2cab9', '#a69e8f', '#c7bfad', 1.6, 1.05, S), 0.01, 0.6),
    'trunk': material('rmTrunk', '#a2967e', 0.8, vary='#857a64', vary_scale=1.0 / (0.8 * S)),
    'lampGlass': material('rmLampGlass', '#f1e6c4', 0.3),
    'bronze': material('rmBronze', '#55574d', 0.42, vary='#495047', vary_scale=1.0 / (1.0 * S), metallic=0.7),
}
SETTS = cavity(ashlar('rmSetts', '#bdb5a6', '#8f887b', '#b1a998', 0.75, 0.55, S), 0.01, 0.6)
bpy.data.objects['turf'].data.materials[0] = SETTS
CROWNS = [material(f'rmPlane{k}', c, 0.85, vary=v, vary_scale=1.0 / (3.0 * S), bump=0.3, bump_scale=1.0 / (0.6 * S))
          for k, (c, v) in enumerate((('#6f9447', '#7b9f50'), ('#62893f', '#6e9446'), ('#7ea153', '#89aa5c')))]


# ------------------------------------------------------------------ shapes in a wall's plane (u along the wall, z up)
def at(x, y, nx, ny, u, d=0.0):
    return x - ny * u + nx * d, y + nx * u + ny * d


def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def tidy(pts):
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) > 1e-5 or abs(p[1] - out[-1][1]) > 1e-5:
            out.append(p)
    while len(out) > 1 and abs(out[0][0] - out[-1][0]) < 1e-5 and abs(out[0][1] - out[-1][1]) < 1e-5:
        out.pop()
    return out


def area(pts):
    return 0.5 * sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))


def head(uc, w, h1, shape, n=12):
    """An opening's head from its left springing (uc - w/2, h1) over to its right: rect, round or an equilateral
    pointed arch."""
    hw = w / 2
    if shape == 'rect':
        return [(uc - hw, h1), (uc + hw, h1)]
    if shape == 'round':
        return [(uc - hw * math.cos(math.pi * k / n), h1 + hw * math.sin(math.pi * k / n)) for k in range(n + 1)]
    if shape == 'seg':
        rr = w * 0.9
        a0 = math.asin(hw / rr)
        return [(uc + rr * math.sin(-a0 + 2 * a0 * k / n), h1 - rr * math.cos(a0) + rr * math.cos(-a0 + 2 * a0 * k / n)) for k in range(n + 1)]
    R = w
    m = n // 2
    left = [(uc + hw + R * math.cos(math.pi - math.pi / 3 * k / m), h1 + R * math.sin(math.pi - math.pi / 3 * k / m)) for k in range(m + 1)]
    return left + [(2 * uc - u, z) for u, z in reversed(left[:-1])]


def rise(w, shape):
    return {'rect': 0.0, 'round': w / 2, 'seg': w * 0.9 * (1 - math.cos(math.asin(0.5 / 0.9)))}.get(shape, 0.866 * w)


def circle(uc, zc, r, n=32):
    return [(uc + r * math.cos(2 * math.pi * k / n), zc + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def lines(o):
    """An opening's lower and upper edges, each from its left to its right."""
    uc, w, h0, h1, shape = o[:5]
    if shape == 'circle':
        r, zc, n = w / 2, (h0 + h1) / 2, 20
        return ([(uc - r * math.cos(math.pi * k / n), zc - r * math.sin(math.pi * k / n)) for k in range(n + 1)],
                [(uc - r * math.cos(math.pi * k / n), zc + r * math.sin(math.pi * k / n)) for k in range(n + 1)])
    return [(uc - w / 2, h0), (uc + w / 2, h0)], head(uc, w, h1, shape)


def outline(uc, w, h0, h1, shape, grow=0.0):
    if shape == 'circle':
        return circle(uc, (h0 + h1) / 2, w / 2 + grow, 40)
    return tidy([(uc - w / 2 - grow, h0 - grow), (uc + w / 2 + grow, h0 - grow)] + head(uc, w + 2 * grow, h1 + (grow if shape == 'rect' else 0.0), shape)[::-1])


def band(uc, wo, wi, z0, ho, hi, shape):
    """The U-shaped band between an outer opening (wo wide, springing at ho) and an inner one (wi, hi), open at z0."""
    return tidy([(uc - wo / 2, z0)] + head(uc, wo, ho, shape) + [(uc + wo / 2, z0), (uc + wi / 2, z0)] + head(uc, wi, hi, shape)[::-1] + [(uc - wi / 2, z0)])


def ring(role, x, y, nx, ny, uc, zc, r0, r1, d0, d1, n=28):
    for k in range(n):
        a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        K.relief(role, x, y, nx, ny, d0, d1, [(uc + r1 * math.cos(a), zc + r1 * math.sin(a)), (uc + r1 * math.cos(b), zc + r1 * math.sin(b)),
                                              (uc + r0 * math.cos(b), zc + r0 * math.sin(b)), (uc + r0 * math.cos(a), zc + r0 * math.sin(a))])


def spin(uc, zc, a, pts):
    """(s across, r out) points turned to point out from (uc, zc) at the angle a."""
    ca, sa = math.cos(a), math.sin(a)
    return [(uc + r * ca - s * sa, zc + r * sa + s * ca) for s, r in pts]


# ------------------------------------------------------------------ walls pierced by real openings
STATUES = []                                          # (kind, x, y, z, height, facing, slim) in metres
SPAN = {'saint': 0.45, 'angel': 0.78, 'gilt': 0.78}  # each figure's width (its widest, wings and all) to its height


def statue(x, y, z, h, facing, kind='saint', fit=None):
    """A figure h tall; `fit` the width it must stand in (a niche's, a tabernacle's), slimmed to it."""
    slim = 1.0 if fit is None else min(1.0, fit / (SPAN[kind] * h))
    STATUES.append((kind, x, y, z, h, facing, slim))


def face(role, ax, ay, bx, by, zb, zt, t, holes, ext=0.05):
    """A wall's face from (ax, ay) to (bx, by), its outward normal to the right, a skin t thick (and ext more into
    the core behind it), pierced right through by its holes (s from a along the wall, w, foot, springing, shape,
    kind, options); each opening is filled by its kind, set back in its reveal."""
    L = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / L, -(bx - ax) / L
    x, y = (ax + bx) / 2, (ay + by) / 2
    ops = [(o[0] - L / 2,) + tuple(o[1:]) for o in holes]
    d0 = -t - ext

    def piece(poly):
        poly = tidy(poly)
        if len(poly) >= 3 and abs(area(poly)) > 1e-4:
            K.relief(role, x, y, nx, ny, d0, 0.0, poly)
    cols = []
    for o in sorted(ops, key=lambda o: o[0]):
        a, b = o[0] - o[1] / 2 - 0.08, o[0] + o[1] / 2 + 0.08
        if cols and a < cols[-1][1]:
            cols[-1][1] = max(cols[-1][1], b)
            cols[-1][2].append(o)
        else:
            cols.append([a, b, [o]])
    lo, hi = -L / 2, L / 2
    cur = lo
    for A, B, col in cols:
        A, B = max(A, lo), min(B, hi)
        if A > cur + 1e-4:
            piece(quad(cur, zb, A, zt))
        prev = [(A, zb), (B, zb)]
        for o in sorted(col, key=lambda o: o[2]):
            lower, upper = lines(o)
            piece([(A, prev[0][1])] + prev + [(B, prev[-1][1]), (B, lower[-1][1])] + lower[::-1] + [(A, lower[0][1])])
            if lower[0][0] > A + 1e-4:
                piece(quad(A, lower[0][1], lower[0][0], upper[0][1]))
            if lower[-1][0] < B - 1e-4:
                piece(quad(lower[-1][0], lower[-1][1], B, upper[-1][1]))
            prev = upper
        piece([(A, prev[0][1])] + prev + [(B, prev[-1][1]), (B, zt), (A, zt)])
        cur = B
    if hi > cur + 1e-4:
        piece(quad(cur, zb, hi, zt))
    for o in ops:
        if o[5]:
            FILL[o[5]](x, y, nx, ny, t, o)
    return x, y, nx, ny, L


def f_lancet(x, y, nx, ny, t, o):
    """A Gothic window: the roll round its edge and its hood mould standing proud, the sill, two orders stepping in
    through the reveal, the glass at the back, and bar tracery standing out of the glass: mullions, the lights'
    heads and an oculus. 'open' leaves it unglazed (a belfry bay, the sky through it); 'louvre' fills it with boards."""
    uc, w, h0, h1, shape, kind = o[:6]
    opt = o[6] if len(o) > 6 else {}
    R = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    tr = opt.get('trim', 'trim')
    bk = -t
    R(tr, -0.05, 0.1, band(uc, w + 0.34, w + 0.02, h0, h1, h1, shape))
    if opt.get('hood', True):
        hw = min(0.3, 0.06 * w + 0.1)
        R(tr, -0.05, 0.3, band(uc, w + 0.34 + 2 * hw, w + 0.3, h1, h1, h1, shape))
        for s in (-1, 1):
            u = uc + s * (w / 2 + 0.17 + hw / 2)
            R(tr, -0.05, 0.3, quad(u - hw / 2 - 0.06, h1 - 0.55, u + hw / 2 + 0.06, h1 + 0.02))
    if opt.get('sill', True) and kind != 'open':
        R(tr, -0.05, 0.34, quad(uc - w / 2 - 0.4, h0 - 0.32, uc + w / 2 + 0.4, h0 + 0.02))
    a = opt.get('order', max(0.15, min(0.38, w * 0.065)))
    orders = opt.get('orders', 2)
    wk = w + 0.04
    back = bk + (0.01 if kind == 'open' else -0.02)
    for k in range(orders):
        wn = w - 2 * a * (k + 1)
        R(tr, back, -t * (0.18 + 0.3 * k), band(uc, wk, wn, h0 - 0.02, h1, h1, shape))
        wk = wn
    wi = wk
    if kind == 'open':
        tb, tf = -t * 0.72, -t * 0.48
    else:
        tb, tf = bk - 0.02, bk + 0.25
        R('dark' if kind == 'louvre' else opt.get('glass', 'glass'), bk - 0.03, bk + 0.03, outline(uc, wi, h0, h1, shape, 0.02))
    lights = opt.get('lights', 2)
    if lights >= 2:
        lw = wi / lights
        for k in range(1, lights):
            u = uc - wi / 2 + lw * k
            R(tr, tb, tf, quad(u - 0.1, h0 - 0.02, u + 0.1, h1 + 0.05))
        for k in range(lights):
            lc = uc - wi / 2 + lw * (k + 0.5)
            R(tr, tb, tf, band(lc, lw + 0.03, max(0.2, lw - 0.24), h1, h1, h1, shape))
        apex_m, apex_l = h1 + rise(wi, shape), h1 + rise(lw, shape)
        rr = max(0.25, (apex_m - apex_l) * 0.4)
        zc = apex_l + (apex_m - apex_l) * 0.42
        ring(tr, x, y, nx, ny, uc, zc, rr - 0.15, rr, tb, tf, n=16)
        for k in range(6):
            aa = math.pi / 2 + 2 * math.pi * k / 6
            K.blob(tr, *at(x, y, nx, ny, uc + (rr - 0.18) * math.cos(aa), tf - 0.06), zc + (rr - 0.18) * math.sin(aa), 0.09)
    if kind == 'louvre':
        n = int((h1 + rise(wi, shape) * 0.5 - h0) / 0.62)
        for k in range(n):
            z = h0 + 0.35 + 0.62 * k
            R('louvre', bk + 0.03, bk + 0.32, quad(uc - wi / 2 - 0.02, z, uc + wi / 2 + 0.02, z + 0.16))


def f_rose(x, y, nx, ny, t, o):
    """A rose: its rim moulding on the face, a splayed reveal in two orders, the glass at the back, and the tracery
    standing out of it: the eye, spokes, a ring, the petals' pointed heads, a crown of oculi, cusps round the rim."""
    uc, w, h0, h1, shape, kind = o[:6]
    opt = o[6] if len(o) > 6 else {}
    R = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    r, zc, bk = w / 2, (h0 + h1) / 2, -t
    n = opt.get('petals', 12)
    seg = 56 if r > 3 else 36
    ring('trim', x, y, nx, ny, uc, zc, r + 0.02, r + 0.55, -0.05, 0.3, seg)
    ring('trim', x, y, nx, ny, uc, zc, r - 0.4, r + 0.03, bk - 0.02, -0.3 * t, seg)
    ring('trim', x, y, nx, ny, uc, zc, r - 0.8, r - 0.38, bk - 0.02, -0.6 * t, seg)
    ri = r - 0.8
    R('glass', bk - 0.03, bk + 0.03, circle(uc, zc, ri + 0.03, seg))
    tb, tf = bk - 0.02, bk + 0.3
    ring('trim', x, y, nx, ny, uc, zc, 0.13 * ri, 0.22 * ri, tb, tf + 0.05, 20)
    ring('trim', x, y, nx, ny, uc, zc, 0.66 * ri, 0.72 * ri, tb, tf, seg)
    ring('trim', x, y, nx, ny, uc, zc, ri - 0.2, ri + 0.03, tb, tf, seg)
    hw = max(0.08, 0.022 * ri)
    for k in range(n):
        a = 2 * math.pi * k / n
        R('trim', tb, tf, spin(uc, zc, a, [(-hw, 0.2 * ri), (hw, 0.2 * ri), (hw, 0.68 * ri), (-hw, 0.68 * ri)]))
        R('trim', tb, tf, spin(uc, zc, a + math.pi / n, [(-hw, 0.7 * ri), (hw, 0.7 * ri), (hw, ri - 0.1), (-hw, ri - 0.1)]))
        wp = 2 * 0.5 * ri * math.sin(math.pi / n) - 0.1
        R('trim', tb, tf, spin(uc, zc, a + math.pi / n, [(s, rr) for s, rr in band(0.0, wp + 0.04, max(0.1, wp - 0.36), 0.42 * ri, 0.42 * ri, 0.42 * ri, 'pointed')]))
        oc_r, oc_c = 0.105 * ri, 0.855 * ri
        ca, sa = math.cos(a), math.sin(a)
        ring('trim', x, y, nx, ny, uc + oc_c * ca, zc + oc_c * sa, oc_r - 0.12, oc_r, tb, tf, 12)
        for j in (-1, 1):
            K.blob('trim', *at(x, y, nx, ny, uc + (ri - 0.15) * math.cos(a + j * math.pi / (2 * n)), tf - 0.08),
                   zc + (ri - 0.15) * math.sin(a + j * math.pi / (2 * n)), 0.12)


def f_niche(x, y, nx, ny, t, o):
    """A statue's niche: the roll round its edge, colonnettes with capitals either side, a crocketed canopy over its
    head, the corbel inside, and its statue standing back in it."""
    uc, w, h0, h1, shape, kind = o[:6]
    opt = o[6] if len(o) > 6 else {}
    R = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    R('trim', -0.05, 0.1, band(uc, w + 0.26, w + 0.02, h0, h1, h1, shape))
    for s in (-1, 1):
        u = uc + s * (w / 2 + 0.3)
        R('trim', -0.05, 0.3, quad(u - 0.12, h0, u + 0.12, h1))
        R('trim', -0.05, 0.4, quad(u - 0.2, h1 - 0.32, u + 0.2, h1 + 0.04))
        R('trim', -0.05, 0.38, quad(u - 0.2, h0 - 0.05, u + 0.2, h0 + 0.3))
    if opt.get('canopy', True):
        hw, apex = w / 2 + 0.42, h1 + rise(w, shape)
        R('trim', -0.05, 0.42, [(uc - hw, h1), (uc, apex + 1.15), (uc + hw, h1), (uc + hw - 0.3, h1), (uc, apex + 0.68), (uc - hw + 0.3, h1)])
        for f in (0.3, 0.62):
            for s in (-1, 1):
                K.blob('trim', *at(x, y, nx, ny, uc + s * hw * (1 - f) * 0.98, 0.3), h1 + (apex + 1.15 - h1) * f + 0.2, 0.14)
        K.blob('trim', *at(x, y, nx, ny, uc, 0.3), apex + 1.4, 0.2, 1.5)
    R('trim', -t - 0.02, -t + 0.5, quad(uc - w / 2 + 0.05, h0 - 0.02, uc + w / 2 - 0.05, h0 + 0.3))
    h = opt.get('statue', min(h1 + rise(w, shape) * 0.4 - h0 - 0.45, 3.6 * w))
    if h > 0.6:
        px, py = at(x, y, nx, ny, uc, -t + 0.36)
        statue(px, py, h0 + 0.3, h, math.atan2(ny, nx), opt.get('kind', 'saint'), fit=w - 0.15)


def f_win(x, y, nx, ny, t, o):
    """A house's window: its stone surround standing proud with a sill, a keystone or a cornice over it, the glass
    set back in the reveal in its sash with glazing bars, shutters open on the wall when given, a railing when long."""
    uc, w, h0, h1, shape, kind = o[:6]
    opt = o[6] if len(o) > 6 else {}
    R = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    fr = opt.get('frame', 'htrim')
    bw, bk = 0.16, -t
    top = h1 + rise(w, shape)
    R(fr, -0.05, 0.1, band(uc, w + 2 * bw, w + 0.02, h0, h1 + (bw if shape == 'rect' else 0.0), h1 + (0.01 if shape == 'rect' else 0.0), shape))
    if opt.get('sill', True):
        R(fr, -0.05, 0.24, quad(uc - w / 2 - bw - 0.12, h0 - 0.2, uc + w / 2 + bw + 0.12, h0 + 0.02))
    R('hglass', bk - 0.03, bk + 0.03, outline(uc, w, h0, h1, shape, 0.02))
    R('sash', bk - 0.01, bk + 0.07, band(uc, w + 0.03, w - 0.16, h0 - 0.02, h1, h1 - (0.08 if shape == 'rect' else 0.0), shape))
    R('sash', bk - 0.01, bk + 0.1, quad(uc - 0.045, h0 - 0.02, uc + 0.045, top - 0.05))
    for f in (0.36, 0.68):
        z = h0 + (h1 - h0) * f
        R('sash', bk - 0.01, bk + 0.1, quad(uc - w / 2, z - 0.04, uc + w / 2, z + 0.04))
    hood = opt.get('hood')
    if hood == 'key':
        R(fr, -0.05, 0.22, [(uc - 0.22, top + bw - 0.25), (uc + 0.22, top + bw - 0.25), (uc + 0.3, top + bw + 0.22), (uc - 0.3, top + bw + 0.22)])
    elif hood == 'cornice':
        hw = w / 2 + bw + 0.25
        R(fr, -0.05, 0.3, quad(uc - hw, top + bw + 0.04, uc + hw, top + bw + 0.3))
    elif hood == 'pediment':
        hw = w / 2 + bw + 0.3
        R(fr, -0.05, 0.28, [(uc - hw, top + bw + 0.04), (uc + hw, top + bw + 0.04), (uc + hw, top + bw + 0.2), (uc, top + bw + 0.2 + hw * 0.36), (uc - hw, top + bw + 0.2)])
    if opt.get('shutters'):
        for s in (-1, 1):
            u0, u1 = sorted((uc + s * (w / 2 + bw + 0.04), uc + s * (w / 2 + bw + 0.04 + w / 2)))
            R(opt['shutters'], -0.02, 0.08, quad(u0, h0, u1, h1))
            for k in range(1, int((h1 - h0) / 0.32)):
                R(opt['shutters'], 0.0, 0.11, quad(u0 + 0.05, h0 + 0.32 * k - 0.03, u1 - 0.05, h0 + 0.32 * k + 0.03))
    if opt.get('rail'):
        R('iron', 0.18, 0.26, quad(uc - w / 2 - 0.1, h0 + 0.95, uc + w / 2 + 0.1, h0 + 1.04))
        R('iron', 0.18, 0.26, quad(uc - w / 2 - 0.1, h0 + 0.05, uc + w / 2 + 0.1, h0 + 0.12))
        for k in range(int(w / 0.18) + 1):
            u = uc - w / 2 + w * k / int(w / 0.18)
            R('iron', 0.19, 0.25, quad(u - 0.025, h0 + 0.05, u + 0.025, h0 + 1.0))


def f_door(x, y, nx, ny, t, o):
    """A door: its surround standing proud, the leaves set back in the reveal with their panels, the fanlight over
    them, and the step."""
    uc, w, h0, h1, shape, kind = o[:6]
    opt = o[6] if len(o) > 6 else {}
    R = lambda role, d0, d1, prof: K.relief(role, x, y, nx, ny, d0, d1, prof)
    fr, bk = opt.get('frame', 'htrim'), -t
    top = h1 + rise(w, shape)
    R(fr, -0.05, 0.14, band(uc, w + 0.6, w + 0.02, h0 - 0.1, h1 + (0.3 if shape == 'rect' else 0.0), h1 + (0.01 if shape == 'rect' else 0.0), shape))
    lz = h1 - 0.7 if shape == 'rect' else h1
    R('door', bk - 0.03, bk + 0.06, quad(uc - w / 2 - 0.02, h0 - 0.02, uc + w / 2 + 0.02, lz))
    R('hglass', bk - 0.03, bk + 0.03, outline(uc, w, lz, h1, shape, 0.02) if shape != 'rect' else quad(uc - w / 2 - 0.02, lz, uc + w / 2 + 0.02, h1 + 0.02))
    R('sash', bk - 0.01, bk + 0.1, quad(uc - w / 2 - 0.02, lz - 0.05, uc + w / 2 + 0.02, lz + 0.08))
    hh = lz - h0
    for s in (-1, 1):
        u0, u1 = sorted((uc + s * 0.1, uc + s * (w / 2 - 0.14)))
        R('door', bk - 0.02, bk + 0.13, quad(u0, h0 + 0.25, u1, h0 + 0.42 * hh))
        R('door', bk - 0.02, bk + 0.13, quad(u0, h0 + 0.52 * hh, u1, lz - 0.18))
    R(fr, bk - 0.05, 0.42, quad(uc - w / 2 - 0.35, h0 - 0.2, uc + w / 2 + 0.35, h0 + 0.03))
    if opt.get('hood') == 'pediment':
        hw = w / 2 + 0.75
        R(fr, -0.05, 0.4, [(uc - hw, top + 0.35), (uc + hw, top + 0.35), (uc + hw, top + 0.55), (uc, top + 0.55 + hw * 0.4), (uc - hw, top + 0.55)])


FILL = {'lancet': f_lancet, 'open': f_lancet, 'louvre': f_lancet, 'rose': f_rose, 'niche': f_niche, 'win': f_win, 'door': f_door}


def poly_block(role, pts, zb, zt, t, faces, core_top=None):
    """A convex block (pts counter-clockwise) whose edges in `faces` ({edge: holes}) are walls t thick pierced by their
    holes, the core behind them."""
    K.solid(role, offset_outline(pts, -t), zb, zt - 0.03 if core_top is None else core_top)
    n = len(pts)
    for k, holes in faces.items():
        (ax, ay), (bx, by) = pts[k], pts[(k + 1) % n]
        face(role, ax, ay, bx, by, zb, zt, t, holes)


def edge(pts, k):
    (ax, ay), (bx, by) = pts[k], pts[(k + 1) % len(pts)]
    L = math.hypot(bx - ax, by - ay)
    return (by - ay) / L, -(bx - ax) / L, L, (ax + bx) / 2, (ay + by) / 2


# ------------------------------------------------------------------ small parts
def panel(x, y, nx, ny, u, z, w, h, d=0.22, role='trim', shape='pointed'):
    """A blind arch in relief: its frame standing proud and the field inside set back behind it."""
    K.relief(role, x, y, nx, ny, -0.1, d, band(u, w + 0.36, w, z, z + h, z + h, shape))
    K.relief(role, x, y, nx, ny, -0.1, d, quad(u - w / 2 - 0.18, z - 0.2, u + w / 2 + 0.18, z + 0.01))
    K.relief(role, x, y, nx, ny, -0.1, d * 0.35, outline(u, w, z, z + h, shape))
    K.relief(role, x, y, nx, ny, -0.1, d * 0.6, quad(u - 0.07, z, u + 0.07, z + h + 0.1))


def crocket_rake(x, y, nx, ny, d, u0, z0, u1, z1, n, r=0.3, role='trim'):
    for k in range(1, n + 1):
        f = k / (n + 1)
        K.blob(role, *at(x, y, nx, ny, u0 + (u1 - u0) * f, d), z0 + (z1 - z0) * f + r * 1.1, r)


def gable_front(x, y, nx, ny, hw, z0, apex, depth, role='wall', recess=0.9, group=(), coping=True, crockets=0):
    """A gable standing on a wall: its triangle `depth` deep, a recess in its face holding its group of statues, a
    coping proud along its rakes, crockets up them and a finial."""
    R = lambda rl, d0, d1, prof: K.relief(rl, x, y, nx, ny, d0, d1, prof)
    R(role, -depth, -recess + 0.02, [(-hw, z0), (hw, z0), (0.0, apex)])
    zi0 = z0 + 0.8
    api = apex - 1.6
    hwi = (api - zi0) * hw / (apex - z0)
    R(role, -recess - 0.05, 0.0, [(-hw, z0), (hw, z0), (hwi, zi0), (-hwi, zi0)])
    R(role, -recess - 0.05, 0.0, [(-hw, z0), (-hwi, zi0), (0.0, api), (0.0, apex)])
    R(role, -recess - 0.05, 0.0, [(hwi, zi0), (hw, z0), (0.0, apex), (0.0, api)])
    R('trim', -recess - 0.05, -recess + 0.4, quad(-hwi + 0.3, zi0 - 0.02, hwi - 0.3, zi0 + 0.3))
    if coping:
        s = (apex - z0) / hw
        R('trim', -0.25, 0.32, [(-hw - 0.35, z0 - 0.1), (0.0, apex + 0.35 * s), (hw + 0.35, z0 - 0.1), (hw - 0.3, z0 - 0.1), (0.0, apex - 0.3 * s), (-hw + 0.3, z0 - 0.1)])
        n = crockets or max(3, int(math.hypot(hw, apex - z0) / 1.3))
        for sgn in (-1, 1):
            crocket_rake(x, y, nx, ny, 0.12, sgn * (hw + 0.2), z0 + 0.1, 0.0, apex + 0.2, n, 0.3)
        K.blob('trim', *at(x, y, nx, ny, 0.0, 0.1), apex + 0.35 * s + 0.75, 0.55, 1.6)
        for sgn in (-1, 1):
            K.blob('trim', *at(x, y, nx, ny, sgn * 0.42, 0.1), apex + 0.35 * s + 0.55, 0.28)
    for u, hh, kind in group:
        px, py = at(x, y, nx, ny, u, -recess + 0.42)
        statue(px, py, zi0 + 0.3, hh, math.atan2(ny, nx), kind, fit=1.2)


def oct_pts(cx, cy, r, a0=math.pi / 8):
    return [(cx + r * math.cos(a0 + k * math.pi / 4), cy + r * math.sin(a0 + k * math.pi / 4)) for k in range(8)]


def spirelet(cx, cy, z0, r, h, sides=8, role='trim', crockets=True, a0=None):
    """A crocketed spirelet: a faceted pyramid of `sides` on a moulded base, crockets up its arrises, a finial."""
    a0 = math.pi / sides if a0 is None else a0
    pts = [(cx + r * math.cos(a0 + 2 * math.pi * k / sides), cy + r * math.sin(a0 + 2 * math.pi * k / sides)) for k in range(sides)]
    K.solid(role, [(cx + (r + 0.12) * math.cos(a0 + 2 * math.pi * k / sides), cy + (r + 0.12) * math.sin(a0 + 2 * math.pi * k / sides)) for k in range(sides)],
            z0 - 0.3, z0 + 0.05)
    K.polygon_roof(role, pts, (cx, cy, z0 + h), z0)
    if crockets:
        for k in range(sides):
            a = a0 + 2 * math.pi * k / sides
            for f in (0.22, 0.44, 0.66):
                rr = r * (1 - f) + 0.05
                K.blob(role, cx + rr * math.cos(a), cy + rr * math.sin(a), z0 + h * f, max(0.13, r * 0.16))
    K.blob(role, cx, cy, z0 + h + 0.15, max(0.18, r * 0.24), 1.5)


def pinnacle(cx, cy, z0, w, h, role='trim'):
    """A pinnacle: its square shaft with a little gable on each face, then a crocketed spirelet."""
    K.pinnacle(cx, cy, z0, h, w, shaft='pier', top=role, crockets=role)


def tabernacle(cx, cy, z0, w, d, h, facing, pin_h, kind='angel', sh=None):
    """An open tabernacle on a pier's head: four posts, a gablet on each face with crockets, a statue inside facing
    out, and a crocketed pinnacle over it."""
    hw, hd = w / 2, d / 2
    K.box('pier', cx - hw - 0.15, cy - hd - 0.15, cx + hw + 0.15, cy + hd + 0.15, z0 - 0.4, z0 + 0.15)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box('trim', cx + sx * hw - 0.22, cy + sy * hd - 0.22, cx + sx * hw + 0.22, cy + sy * hd + 0.22, z0, z0 + h)
    K.box('pier', cx - hw - 0.2, cy - hd - 0.2, cx + hw + 0.2, cy + hd + 0.2, z0 + h - 0.05, z0 + h + 0.45)
    for nx, ny, L in ((1, 0, d), (-1, 0, d), (0, 1, w), (0, -1, w)):
        ex, ey = cx + nx * (hw + 0.2), cy + ny * (hd + 0.2)
        g = L / 2 + 0.2
        K.relief('trim', ex, ey, nx, ny, -0.3, 0.12, band(0.0, L - 0.05, L - 0.5, z0 + h * 0.55, z0 + h * 0.6, z0 + h * 0.6, 'pointed'))
        K.relief('trim', ex, ey, nx, ny, -0.35, 0.05, [(-g, z0 + h + 0.4), (g, z0 + h + 0.4), (0.0, z0 + h + 0.4 + g * 1.1)])
        for sgn in (-1, 1):
            crocket_rake(ex, ey, nx, ny, 0.02, sgn * g, z0 + h + 0.45, 0.0, z0 + h + 0.4 + g * 1.1, 2, 0.17)
        K.blob('trim', *at(ex, ey, nx, ny, 0.0, -0.1), z0 + h + 0.55 + g * 1.1, 0.2, 1.4)
    K.pinnacle(cx, cy, z0 + h + 0.45, pin_h, min(w, d) * 0.62, shaft='pier', top='trim', crockets='trim')
    statue(cx, cy, z0 + 0.15, sh or h * 0.72, facing, kind, fit=min(w, d) - 0.3)


def stepped_pier(x, y, nx, ny, w, prof, role='pier'):
    K.side_prism(role, x, y, nx, ny, w, prof)


def flyers(ax, ay, bx, by, z_up, z_lo, top_wall, low_wall):
    """Two tiers of flying buttresses from a pier (a) to the clerestory wall (b)."""
    K.flying_buttress(ax, ay, z_up, bx, by, top_wall, w=1.0, thick=1.2, drop=3.4, role='pier')
    K.flying_buttress(ax, ay, z_lo, bx, by, low_wall, w=0.95, thick=1.0, drop=2.6, role='pier')


def openwork(role, ax, ay, bx, by, z0, h, t=0.45, step=1.0):
    """An openwork parapet along a wall's head from a to b (its face to the right): a row of little pointed
    openings right through it, and its coping."""
    L = math.hypot(bx - ax, by - ay)
    n = max(1, int(L / step))
    holes = [(L * (k + 0.5) / n, min(0.62, L / n - 0.3), z0 + 0.22, z0 + h - 0.32 - 0.5 * min(0.62, L / n - 0.3), 'pointed', None) for k in range(n)]
    face(role, ax, ay, bx, by, z0, z0 + h, t, holes, ext=0.0)
    nx, ny = (by - ay) / L, -(bx - ax) / L
    K.relief(role, (ax + bx) / 2, (ay + by) / 2, nx, ny, -t - 0.08, 0.1, quad(-L / 2 - 0.05, z0 + h - 0.02, L / 2 + 0.05, z0 + h + 0.22))


def cornice(ax, ay, bx, by, z, out=0.5, role='trim'):
    """A moulded cornice along a wall's face from a to b, stepping out in three mouldings under z."""
    L = math.hypot(bx - ax, by - ay)
    nx, ny = (by - ay) / L, -(bx - ax) / L
    x, y = (ax + bx) / 2, (ay + by) / 2
    for f0, f1, o_ in ((0.0, 0.3, 0.35), (0.3, 0.62, 0.7), (0.62, 1.0, 1.0)):
        K.relief(role, x, y, nx, ny, -0.3, out * o_, quad(-L / 2 - out * o_, z - 0.9 + 0.9 * f0, L / 2 + out * o_, z - 0.9 + 0.9 * f1))


# ------------------------------------------------------------------ lead roofs laid in courses
def loft(role, rings):
    """Closed rings of plan points (x, y, z) joined into one solid, capped at both ends."""
    bm = K.bm(role)
    vs = [[bm.verts.new(PL.p(x, y, z)) for x, y, z in r] for r in rings]
    n = len(rings[0])
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[-1])
    for a, b in zip(vs, vs[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((a[k], a[j], b[j], b[k]))


def rod(role, a, b, w, h):
    """A bar w x h from a to b (plan metres with z), its h kept upright."""
    A, B = PL.p(*a), PL.p(*b)
    v = B - A
    side = v.cross(Vector((0, 0, 1)))
    if side.length < 1e-9:
        side = Vector((1, 0, 0))
    side.normalize()
    up = side.cross(v).normalized()
    sw, shh = side * (w * S / 2), up * (h * S / 2)
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(A + p) for p in (-sw - shh, sw - shh, sw + shh, -sw + shh)], [bm.verts.new(B + p) for p in (-sw - shh, sw - shh, sw + shh, -sw + shh)])


def crest(a, b, z, step=1.3):
    """The ridge's roll and its cresting of lead fleurs-de-lys."""
    (ax, ay), (bx, by) = a, b
    rod('roll', (ax, ay, z + 0.15), (bx, by, z + 0.15), 0.5, 0.42)
    L = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L, (by - ay) / L
    for k in range(int(L / step) + 1):
        px, py = ax + ux * k * step, ay + uy * k * step
        K.box('crest', px - 0.06, py - 0.06, px + 0.06, py + 0.06, z + 0.3, z + 1.15)
        K.blob('crest', px, py, z + 1.3, 0.17, 1.9)
        for s in (-1, 1):
            K.blob('crest', px + s * ux * 0.2, py + s * uy * 0.2, z + 1.08, 0.12, 1.3)
        K.box('crest', px - ux * 0.25 - 0.05, py - uy * 0.25 - 0.05, px + ux * 0.25 + 0.05, py + uy * 0.25 + 0.05, z + 0.88, z + 0.96)


def gable_roof(axis, a0, a1, c0, c1, ze, zr, rolls=(True, False), course=2.3, roll=1.4, cresting=True):
    """A pitched lead roof along `axis` from a0 to a1, across from c0 to c1 (eaves at ze, ridge at zr): its courses
    each standing proud of the one above, batten rolls down the slopes turned to the camera, the ridge roll and its
    cresting."""
    cm = (c0 + c1) / 2
    n = max(3, round(math.hypot(cm - c0, zr - ze) / course))
    prof = coursed_profile(c0, c1, ze, cm, zr, n, 0.13)
    (K.prism_y if axis == 'y' else K.prism_x)('lead', a0, a1, prof)
    for side, c_e in ((0, c0), (1, c1)):
        if not rolls[side]:
            continue
        k = 0
        a = a0 + roll * 0.5
        while a < a1 - 0.3:
            p, q = (c_e + (cm - c_e) * 0.02, ze + 0.2), (cm + (c_e - cm) * 0.03, zr + 0.06)
            if axis == 'y':
                rod('roll', (p[0], a, p[1]), (q[0], a, q[1]), 0.17, 0.17)
            else:
                rod('roll', (a, p[0], p[1]), (a, q[0], q[1]), 0.17, 0.17)
            a += roll
            k += 1
    if cresting:
        crest((cm, a0) if axis == 'y' else (a0, cm), (cm, a1) if axis == 'y' else (a1, cm), zr)


def lean_profile(c0, z0, c1, z1, n, lip=0.12, th=0.6):
    pts = [(c0, z0 - th)]
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        pts.append((c0 + (c1 - c0) * t0, z0 + (z1 - z0) * t0 + lip))
        pts.append((c0 + (c1 - c0) * t1, z0 + (z1 - z0) * t1))
    return pts + [(c1, z0 - th)]


def lean_roof(axis, a0, a1, c_low, z_low, c_high, z_high, rolls=True, roll=1.4):
    n = max(2, round(math.hypot(c_high - c_low, z_high - z_low) / 2.0))
    (K.prism_y if axis == 'y' else K.prism_x)('lead', a0, a1, lean_profile(c_low, z_low, c_high, z_high, n))
    if rolls:
        a = a0 + roll * 0.5
        while a < a1 - 0.3:
            p, q = (c_low + (c_high - c_low) * 0.02, z_low + 0.18), (c_high, z_high + 0.05)
            rod('roll', (p[0], a, p[1]) if axis == 'y' else (a, p[0], p[1]), (q[0], a, q[1]) if axis == 'y' else (a, q[0], q[1]), 0.15, 0.15)
            a += roll


def sector_roof(cx, cy, a0, a1, prof, rolls=0, hips=True):
    """A polygonal roof's facet between the corner lines at angles a0 and a1 round (cx, cy): the profile (r, z) along
    each corner line, closed, lofted across; batten rolls down it and lead rolls on its hips."""
    ring0 = [(cx + r * math.cos(a0), cy + r * math.sin(a0), z) for r, z in prof]
    ring1 = [(cx + r * math.cos(a1), cy + r * math.sin(a1), z) for r, z in prof]
    loft('lead', [ring0, ring1])
    (r_e, z_e), (r_t, z_t) = prof[1], prof[-3] if len(prof) > 3 else prof[-2]
    if hips:
        rod('roll', (cx + r_e * math.cos(a0), cy + r_e * math.sin(a0), z_e + 0.2), (cx + r_t * math.cos(a0), cy + r_t * math.sin(a0), z_t + 0.15), 0.32, 0.3)
    for k in range(1, rolls):
        f = k / rolls
        a = a0 + (a1 - a0) * f
        e = math.cos((a1 - a0) / 2) / math.cos(a - (a0 + a1) / 2)
        rod('roll', (cx + r_e * e * math.cos(a), cy + r_e * e * math.sin(a), z_e + 0.18), (cx + r_t * e * math.cos(a), cy + r_t * e * math.sin(a), z_t + 0.1), 0.15, 0.15)


def cone_prof(r_e, z_e, r_t, z_t, n, lip=0.12):
    """A facet's coursed slope from its eave (r_e, z_e) up to (r_t, z_t), closed below."""
    pts = [(r_t, z_e - 0.5), (r_e, z_e - 0.5)]
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        pts.append((r_e + (r_t - r_e) * t0, z_e + (z_t - z_e) * t0 + lip))
        pts.append((r_e + (r_t - r_e) * t1, z_e + (z_t - z_e) * t1))
    return pts


# ================================================================== the plan
FY = -56.0                                            # the west front's face
DEP = 7.5                                             # the portals' depth
PF = FY - DEP                                         # the porches' fronts
BF = PF - 0.6                                         # the buttresses' fronts
NB0 = -42.0                                           # the nave from the towers' backs
BAY = 7.05
Y_TR = NB0 + 6 * BAY                                  # 0.3: the transept's west aisle
TV0, TV1 = Y_TR + 6.0, Y_TR + 21.0                    # the transept's high vessel
Y_CH = TV1 + 6.0                                      # the choir's first bay
AY = Y_CH + 2 * BAY                                   # the apse's middle
EAVE, RIDGE, AISLE = 40.0, 53.0, 16.0
XC, XA = 7.5, 15.5                                    # the clerestory's and the aisles' faces


# ================================================================== the west front
# ---- the portals, deep between their buttresses, each under its gable
def porch(cx, bw, w0, wn, n, s0, sn, z_top, apex, group, angel=None, figures=7, nx=0.0, ny=-1.0, depth=DEP, gable=True, trumeau='saint'):
    """A portal at (cx along the front): the porch's skin pierced by its outer arch, the orders stepping in to the
    door with their jamb statues on pedestals under canopies and figures up the archivolts, the door's leaves, the
    trumeau and its statue, the lintel, the tympanum glazed in tracery, and the gable over it."""
    if nx == 0.0:
        fx, fy = cx, PF if depth == DEP else FY - depth
    else:
        fx, fy = (-30.4, cx)
    R = lambda role, d0, d1, prof: K.relief(role, fx, fy, nx, ny, d0, d1, prof)
    ux, uy = -ny, nx
    a = (fx - ux * bw / 2, fy - uy * bw / 2)
    b = (fx + ux * bw / 2, fy + uy * bw / 2)
    face('wall', a[0], a[1], b[0], b[1], -0.2, z_top, depth, [(bw / 2, wn, -0.2, sn, 'pointed', None)])
    ws = [w0 + (wn - w0) * k / n for k in range(n + 1)]
    ss = [s0 + (sn - s0) * k / n for k in range(n + 1)]
    for k in range(1, n + 1):
        df = -depth + depth * k / n - (0.08 if k == n else 0.0)
        R('trim', -depth - 0.02, df, band(0.0, ws[k] + (0.04 if k == n else 0.0), ws[k - 1], -0.2, ss[k], ss[k - 1], 'pointed'))
        wm, sm = (ws[k] + ws[k - 1]) / 2, (ss[k] + ss[k - 1]) / 2
        pts = head(0.0, wm, sm, 'pointed', 16)
        for j in range(1, len(pts) - 1, 2):
            u, z = pts[j]
            K.blob('statue', *at(fx, fy, nx, ny, u, df + 0.2), z + 0.05, 0.25, 1.35)
        um = (ws[k] + ws[k - 1]) / 4
        for sgn in (-1, 1):
            u = sgn * um
            R('trim', df - 0.1, df + 0.78, quad(u - 0.4, -0.2, u + 0.4, 1.9))
            R('trim', df - 0.1, df + 0.86, quad(u - 0.46, 1.75, u + 0.46, 2.0))
            R('trim', df - 0.1, df + 0.86, quad(u - 0.46, 5.75, u + 0.46, 6.15))
            R('trim', df - 0.1, df + 0.7, [(u - 0.42, 6.1), (u + 0.42, 6.1), (u, 6.95)])
            px, py = at(fx, fy, nx, ny, u, df + 0.42)
            kind = 'angel' if (angel is not None and k == angel and sgn < 0) else 'saint'
            statue(px, py, 2.0, 3.55, math.atan2(ny, nx) - sgn * 0.32, kind, fit=0.95)
    lz = s0 - 1.1
    R('door', -depth - 0.08, -depth + 0.06, quad(-w0 / 2 - 0.02, -0.2, w0 / 2 + 0.02, lz))
    for sgn in (-1, 1):
        u0, u1 = sorted((sgn * 0.5, sgn * (w0 / 2 - 0.15)))
        for z0, z1 in ((0.3, lz * 0.42), (lz * 0.5, lz - 0.3)):
            R('door', -depth - 0.02, -depth + 0.16, quad(u0, z0, u1, z1))
        for zz in (lz * 0.2, lz * 0.75):
            R('iron', -depth, -depth + 0.2, quad(u0 + 0.05, zz, u1 - 0.05, zz + 0.12))
    R('trim', -depth - 0.02, -depth + 0.7, quad(-0.38, -0.2, 0.38, lz))
    R('trim', -depth - 0.02, -depth + 1.0, quad(-0.5, 2.1, 0.5, 2.4))
    px, py = at(fx, fy, nx, ny, 0.0, -depth + 0.62)
    statue(px, py, 2.4, 3.3, math.atan2(ny, nx), trumeau, fit=0.95)
    R('trim', -depth - 0.02, -depth + 1.0, quad(-0.5, 5.8, 0.5, 6.15))
    R('trim', -depth - 0.02, -depth + 0.4, quad(-w0 / 2 - 0.02, lz, w0 / 2 + 0.02, lz + 0.6))
    for j in range(figures):
        u = -w0 / 2 + w0 * (j + 0.5) / figures
        K.blob('statue', *at(fx, fy, nx, ny, u, -depth + 0.48), lz + 0.33, 0.15, 1.7)
    tz = lz + 0.6
    R('glass', -depth - 0.06, -depth + 0.02, tidy([(-w0 / 2 - 0.02, tz - 0.05), (w0 / 2 + 0.02, tz - 0.05)] + head(0.0, w0 + 0.04, s0, 'pointed')[::-1]))
    apex0 = s0 + rise(w0, 'pointed')
    rr = min(0.3 * w0, (apex0 - tz) * 0.3)
    zc = apex0 - rr - 0.45
    ring('trim', fx, fy, nx, ny, 0.0, zc, rr - 0.2, rr, -depth - 0.02, -depth + 0.24, 20)
    ring('trim', fx, fy, nx, ny, 0.0, zc, rr * 0.25, rr * 0.38, -depth - 0.02, -depth + 0.24, 12)
    for j in range(8):
        R('trim', -depth - 0.02, -depth + 0.22, spin(0.0, zc, 2 * math.pi * j / 8, [(-0.07, rr * 0.36), (0.07, rr * 0.36), (0.07, rr - 0.15), (-0.07, rr - 0.15)]))
    for j in (-1, 1):
        u = j * w0 / 6
        R('trim', -depth - 0.02, -depth + 0.22, quad(u - 0.08, tz, u + 0.08, zc - rr * 0.7))
    R('trim', -depth - 0.02, -depth + 0.22, quad(-w0 / 2, zc - rr - 0.08, w0 / 2, zc - rr + 0.06))
    if gable:
        gable_front(fx, fy, nx, ny, bw / 2, z_top - 0.02, apex, depth, group=group)


# central, north and south portals; the north one has the Smiling Angel among its jamb statues
porch(0.0, 14.0, 5.0, 13.0, 6, 8.8, 10.6, 22.5, 35.0, [(-0.8, 2.9, 'saint'), (0.8, 2.9, 'saint'), (-2.6, 2.1, 'angel'), (2.6, 2.1, 'angel')], figures=9)
porch(-15.75, 11.5, 4.0, 10.4, 5, 8.2, 9.4, 19.0, 30.5, [(0.0, 3.0, 'saint'), (-1.7, 2.3, 'saint'), (1.7, 2.3, 'saint')], angel=2)
porch(15.75, 11.5, 4.0, 10.4, 5, 8.2, 9.4, 19.0, 30.5, [(0.0, 3.0, 'saint'), (-1.7, 2.3, 'angel'), (1.7, 2.3, 'angel')])

# ---- the four buttresses between and beside the portals, their statues, tabernacles and pinnacles
for x0, x1 in ((-25.3, -21.5), (-10.0, -7.0), (7.0, 10.0), (21.5, 25.3)):
    xm, bw = (x0 + x1) / 2, x1 - x0
    stepped_pier(xm, FY, 0.0, -1.0, bw, [(-0.3, -0.2), (DEP + 0.6, -0.2), (DEP + 0.6, 33.0), (DEP - 1.2, 34.6), (4.0, 34.6), (4.0, 45.6), (2.4, 47.6),
                                         (-0.3, 47.6)])
    K.relief('trim', xm, BF, 0.0, -1.0, -0.3, 0.25, quad(-bw / 2 - 0.25, -0.2, bw / 2 + 0.25, 1.2))
    for z in (14.0, 26.0):
        K.relief('trim', xm, BF, 0.0, -1.0, -0.3, 0.2, quad(-bw / 2 - 0.15, z, bw / 2 + 0.15, z + 0.45))
    panel(xm, BF, 0.0, -1.0, 0.0, 15.0, bw - 1.2, 9.0)
    panel(xm, FY - 4.0, 0.0, -1.0, 0.0, 36.0, bw - 1.3, 7.0)
    K.relief('trim', xm, BF, 0.0, -1.0, -0.1, 0.8, quad(-0.45, -0.2, 0.45, 1.9))
    K.relief('trim', xm, BF, 0.0, -1.0, -0.1, 0.9, quad(-0.5, 5.75, 0.5, 6.15))
    K.relief('trim', xm, BF, 0.0, -1.0, -0.1, 0.75, [(-0.45, 6.1), (0.45, 6.1), (0.0, 6.95)])
    statue(xm, BF - 0.42, 2.0, 3.55, -math.pi / 2, fit=0.95)
    if x0 < 0 and seen(-1.0, 0.0):
        panel(x0, FY - 4.0, -1.0, 0.0, 0.0, 3.0, 2.2, 9.5)
        panel(x0, FY - 4.0, -1.0, 0.0, 0.0, 16.0, 2.2, 10.0)
    tabernacle(xm, FY - DEP + 1.5, 34.6, bw - 1.0, 2.6, 6.0, -math.pi / 2, 7.5, kind='saint', sh=3.6)

# ---- the towers' lower stages and the middle between them: walls with their windows, the rose deep in its arch
TOWER_X = (10.0, 24.5)
K.box('wall', -10.05, FY + 2.8, 10.05, NB0, -0.2, 58.47)
face('wall', -10.0, FY, 10.0, FY, -0.2, 58.5, 1.2, [(10.0, 16.4, 23.8, 31.5, 'pointed', None)])
cx_, cy_ = 0.0, FY
for k, (wo, wi, df) in enumerate(((16.44, 15.6, -0.35), (15.6, 14.8, -0.7))):
    K.relief('trim', cx_, cy_, 0.0, -1.0, -1.22, df, band(0.0, wo, wi, 23.78, 31.5, 31.5, 'pointed'))
    pts = head(0.0, (wo + wi) / 2, 31.5, 'pointed', 20)
    for j in range(1, len(pts) - 1, 2):
        u, z = pts[j]
        K.blob('statue', *at(cx_, cy_, 0.0, -1.0, u, df + 0.18), z, 0.26, 1.35)
K.relief('trim', cx_, cy_, 0.0, -1.0, -0.05, 0.35, band(0.0, 17.6, 16.5, 31.5, 31.5, 31.5, 'pointed'))
crocket_rake(cx_, cy_, 0.0, -1.0, 0.2, -8.8, 31.6, 0.0, 31.5 + rise(17.6, 'pointed') + 0.2, 9, 0.3)
crocket_rake(cx_, cy_, 0.0, -1.0, 0.2, 8.8, 31.6, 0.0, 31.5 + rise(17.6, 'pointed') + 0.2, 9, 0.3)
K.relief('trim', cx_, cy_, 0.0, -1.0, -0.05, 0.4, quad(-8.6, 23.4, 8.6, 23.85))
face('wall', -8.9, FY + 1.2, 8.9, FY + 1.2, 23.6, 46.5, 1.55,
     [(8.9, 11.4, 38.6 - 5.7, 38.6 + 5.7, 'circle', 'rose', {'petals': 12})] +
     [(8.9 + u, 1.9, 24.4, 28.9, 'pointed', 'lancet', {'lights': 1, 'hood': False, 'orders': 1}) for u in (-5.2, -2.6, 0.0, 2.6, 5.2)])

for sx in (-1, 1):
    xi, xo = sx * TOWER_X[0], sx * TOWER_X[1]
    x_lo, x_hi = min(xi, xo), max(xi, xo)
    tm = (x_lo + x_hi) / 2
    K.box('wall', x_lo + (1.2 if sx < 0 else 0.0), FY + 1.2, x_hi - (0.0 if sx < 0 else 0.0), NB0, -0.2, 58.47)
    face('wall', x_lo, FY, x_hi, FY, -0.2, 58.5, 1.2, [(tm - x_lo, 5.2, 31.6, 41.8, 'pointed', 'lancet', {'lights': 2})])
    if sx < 0:
        face('wall', x_lo, NB0, x_lo, FY + 1.26, -0.2, 58.5, 1.2,
             [(NB0 - (-49.5), 4.4, 31.6, 41.6, 'pointed', 'lancet', {'lights': 2}), (NB0 - (-49.5), 3.0, 12.0, 18.0, 'pointed', 'lancet', {'lights': 1})])
        stepped_pier(x_lo, NB0 - 1.6, -1.0, 0.0, 3.0, [(-0.3, -0.2), (4.2, -0.2), (4.2, 16.0), (3.6, 17.2), (3.6, 34.0), (2.8, 35.2), (2.8, 46.0), (-0.3, 46.0)])
        panel(x_lo - 4.2, NB0 - 1.6, -1.0, 0.0, 0.0, 3.0, 1.8, 9.5)
        panel(x_lo - 3.6, NB0 - 1.6, -1.0, 0.0, 0.0, 20.0, 1.8, 10.0)
        tabernacle(x_lo - 1.5, NB0 - 1.6, 46.0, 2.2, 2.2, 5.2, math.pi, 6.5, kind='angel', sh=3.2)
    for z in (22.8, 30.8):
        K.relief('trim', tm, FY, 0.0, -1.0, -0.3, 0.3, quad(-(x_hi - x_lo) / 2, z, (x_hi - x_lo) / 2, z + 0.42))
for z in (30.8,):
    K.relief('trim', 0.0, FY, 0.0, -1.0, -0.3, 0.3, quad(-10.0, z, -8.3, z + 0.42))
    K.relief('trim', 0.0, FY, 0.0, -1.0, -0.3, 0.3, quad(8.3, z, 10.0, z + 0.42))

# ---- the Gallery of Kings: a king in every niche under its canopy, across the front and round the north tower
G0, G1 = 47.5, 58.5
kings = [(x + 25.7, 1.5, 48.4, 55.0, 'pointed', 'niche', {'statue': 4.4}) for x in [-8.75 + 2.5 * k for k in range(8)]]
kings += [(sx * (11.65 + 2.45 * k) + 25.7, 1.5, 48.4, 55.0, 'pointed', 'niche', {'statue': 4.4}) for sx in (-1, 1) for k in range(6)]
face('wall', -25.7, FY - 1.2, 25.7, FY - 1.2, G0, G1, 1.2, kings)
side_n = 5
L_side = (FY + 0.06) - NB0
face('wall', -25.7, NB0, -25.7, FY + 0.06, G0, G1, 1.2, [(L_side * (k + 0.5) / side_n, 1.5, 48.4, 55.0, 'pointed', 'niche', {'statue': 4.4}) for k in range(side_n)])
cornice(-25.9, FY - 1.2, 25.9, FY - 1.2, G1 + 0.3, out=0.5)
cornice(-25.7, NB0, -25.7, FY - 1.2, G1 + 0.3, out=0.5)
K.relief('trim', 0.0, FY - 1.2, 0.0, -1.0, -0.3, 0.35, quad(-25.9, G0 - 0.3, 25.9, G0 + 0.25))
openwork('trim', -25.9, FY - 1.2 - 0.6, 25.9, FY - 1.2 - 0.6, G1 + 0.3, 1.5, t=0.45, step=1.05)
openwork('trim', -25.7 - 0.6, NB0, -25.7 - 0.6, FY - 1.2 - 0.62, G1 + 0.3, 1.5, t=0.45, step=1.05)

# ---- the central gable over the gallery and its group
K.box('wall', -9.0, FY + 0.2, 9.0, FY + 3.6, G1, G1 + 0.5)
gable_front(0.0, FY + 0.2, 0.0, -1.0, 9.0, G1 + 0.48, G1 + 15.0, 3.6, group=[(0.0, 3.6, 'saint'), (-1.5, 3.0, 'saint'), (1.5, 3.0, 'saint')])
for sx in (-1, 1):
    pinnacle(sx * 9.6, FY + 0.6, G1 + 0.4, 1.1, 8.0)

# ---- the belfry stages: hollow, the sky through their tall bays; openwork turrets at the corners; flat tops
B0, B1 = G1, 79.0
for sx in (-1, 1):
    xa, xb = sx * 10.8, sx * 23.7
    x_lo, x_hi = min(xa, xb), max(xa, xb)
    y_lo, y_hi = FY + 0.8, NB0 - 0.8
    t = 1.6
    bay = lambda L: [(L / 2, 5.3 if L > 11 else 4.9, 60.4, 72.6, 'pointed', 'open', {'lights': 2, 'order': 0.36, 'hood': True})]
    face('wall', x_lo, y_lo, x_hi, y_lo, B0, B1, t, bay(x_hi - x_lo), ext=0.0)
    face('wall', x_hi, y_hi, x_lo, y_hi, B0, B1, t, bay(x_hi - x_lo), ext=0.0)
    face('wall', x_lo, y_hi - t - 0.06, x_lo, y_lo + t + 0.06, B0, B1, t, bay(y_hi - y_lo - 2 * t - 0.12), ext=0.0)
    face('wall', x_hi, y_lo + t + 0.06, x_hi, y_hi - t - 0.06, B0, B1, t, bay(y_hi - y_lo - 2 * t - 0.12), ext=0.0)
    ol = [(x_lo, y_lo), (x_hi, y_lo), (x_hi, y_hi), (x_lo, y_hi)]
    K.band('trim', ol, B0 - 0.1, B0 + 0.55, 0.35)
    K.band('trim', ol, 70.6, 71.1, 0.25)
    K.band('trim', ol, B1 - 0.8, B1 - 0.3, 0.3)
    K.band('trim', ol, B1 - 0.32, B1 + 0.05, 0.55)
    K.box('lead', x_lo + t - 0.05, y_lo + t - 0.05, x_hi - t + 0.05, y_hi - t + 0.05, B1 - 1.0, B1 - 0.12)
    for (ax, ay), (bx, by) in zip(ol, ol[1:] + ol[:1]):
        L = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / L, (by - ay) / L
        openwork('trim', ax + ux * 1.9, ay + uy * 1.9, bx - ux * 1.9, by - uy * 1.9, B1 + 0.05, 1.4, t=0.45, step=1.0)
    for cx, cy in ol:
        r = 1.95
        corners = oct_pts(cx, cy, r)
        for px, py in corners:
            K.box('trim', px - 0.17, py - 0.17, px + 0.17, py + 0.17, B0, B1 + 1.6)
        for z0, z1 in ((B0, B0 + 0.6), (64.6, 65.0), (70.6, 71.0), (75.4, 75.8), (B1 + 1.4, B1 + 1.9)):
            K.band('trim', corners, z0, z1, 0.12)
            if z0 > B1:
                K.solid('trim', corners, z0, z0 + 0.08)
        lathe(f'rmNewel{sx}{cx:.0f}{cy:.0f}', MATS['pier'], [(0.55 * S, 0.0), (0.55 * S, (B1 + 1.5 - B0) * S)], PL.p(cx, cy, B0), segs=10)
        for k in range(8):
            a = math.pi / 8 + k * math.pi / 4 + math.pi / 8
            px, py = cx + (r - 0.05) * math.cos(a), cy + (r - 0.05) * math.sin(a)
            for z0 in (B0 + 0.6, 65.0, 71.0, 75.8):
                K.relief('trim', px, py, math.cos(a), math.sin(a), -0.12, 0.05, band(0.0, 1.4, 1.0, z0, z0 + 1.6, z0 + 1.6, 'pointed'))
        spirelet(cx, cy, B1 + 1.9, r * 0.92, 6.4)

# ================================================================== the nave, its aisles, piers and flyers
for sx in (-1, 1):
    north = sx < 0
    # the aisle
    K.box('wall', sx * XC if not north else -XA + 1.0, NB0 - 0.3, sx * XA if not north else -XC + 0.05, TV0, -0.2, AISLE - 0.03) if north else \
        K.box('wall', XC - 0.05, NB0 - 0.3, XA, TV0, -0.2, AISLE - 0.03)
    # the clerestory
    if north:
        bays = [(Y_TR - (NB0 + BAY * (k + 0.5) + 0.5), 3.4, 4.2, 10.6, 'pointed', 'lancet', {'lights': 2}) for k in range(6)]
        face('wall', -XA, Y_TR, -XA, NB0 - 0.3, -0.2, AISLE, 1.0, bays)
        cornice(-XA, Y_TR, -XA, NB0 - 0.3, AISLE - 0.05, out=0.45)
        openwork('trim', -XA - 0.15, Y_TR - 1.4, -XA - 0.15, NB0 - 0.3, AISLE - 0.05, 1.35, t=0.45, step=1.05)
        K.relief('trim', -XA, (Y_TR + NB0) / 2, -1.0, 0.0, -0.3, 0.3, quad(-(Y_TR - NB0) / 2, -0.2, (Y_TR - NB0) / 2, 1.1))
        K.relief('trim', -XA, (Y_TR + NB0) / 2, -1.0, 0.0, -0.3, 0.22, quad(-(Y_TR - NB0) / 2, 3.5, (Y_TR - NB0) / 2, 3.85))
        clere = [(TV0 - (NB0 + BAY * (k + 0.5)), 5.0, 23.4, 32.6, 'pointed', 'lancet', {'lights': 2}) for k in range(6)]
        clere.append((TV0 - (Y_TR + 3.0), 4.2, 23.4, 32.6, 'pointed', 'lancet', {'lights': 2}))
        face('wall', -XC, TV0, -XC, NB0 - 0.3, -0.2, EAVE, 1.1, clere)
        K.box('wall', -XC + 1.1, NB0 - 0.3, XC, TV0, -0.2, EAVE - 0.03)
        cornice(-XC, TV0, -XC, NB0 - 0.3, EAVE, out=0.6)
        openwork('trim', -XC - 0.2, TV0, -XC - 0.2, NB0 - 0.3, EAVE, 1.6, t=0.5, step=1.05)
        K.relief('trim', -XC, (TV0 + NB0) / 2, -1.0, 0.0, -0.3, 0.25, quad(-(TV0 - NB0) / 2, 22.6, (TV0 - NB0) / 2, 23.0))
    # the piers, the angels' tabernacles and the flyers
    for k in range(1, 7):
        y = NB0 + BAY * k
        stepped_pier(sx * XA, y, float(sx), 0.0, 2.0, [(-0.4, -0.2), (4.0, -0.2), (4.0, 1.2), (3.8, 1.5), (3.8, 15.2), (3.2, 16.4), (3.2, 33.4), (-0.4, 33.4)])
        if north:
            K.relief('trim', -XA - 4.0, y, -1.0, 0.0, -0.2, 0.22, quad(-1.2, -0.2, 1.2, 1.1))
            for z in (8.6, 15.2):
                K.relief('trim', -XA - (3.8 if z < 15 else 3.2), y, -1.0, 0.0, -0.2, 0.2, quad(-1.15, z, 1.15, z + 0.4))
            panel(-XA - 3.8, y, -1.0, 0.0, 0.0, 2.0, 1.2, 5.4)
            panel(-XA - 3.2, y, -1.0, 0.0, 0.0, 18.0, 1.2, 12.5)
        tabernacle(sx * (XA + 1.5), y, 33.4, 2.4, 1.9, 5.6, math.atan2(0.0, sx), 8.0, kind='angel', sh=3.3)
        flyers(sx * (XA + 1.4), y, sx * (XC - 0.15), y, 31.6, 24.6, 36.0, 29.0)
    if north:
        K.flying_buttress(-XA - 2.4, Y_TR + 0.9, 31.6, -XA - 2.4, TV0 + 0.15, 36.0, w=1.0, thick=1.2, drop=3.0, role='pier')
    # the aisle's lean-to roof
    lean_roof('y', NB0 - 0.3, TV0, sx * (XA + 0.1), AISLE + 0.7, sx * (XC - 0.05), 22.2, rolls=north)

# the nave's roof, on to the apse
gable_roof('y', NB0 - 0.6, AY + 0.05, -XC + 0.3, XC - 0.3, EAVE + 0.15, RIDGE, rolls=(True, False))

# ================================================================== the transept arms
for sx in (-1, 1):
    north = sx < 0
    xo = sx * 23.0
    x_lo, x_hi = min(sx * XC, xo), max(sx * XC, xo)
    # the west aisle and the east aisle
    K.box('wall', x_lo, Y_TR, x_hi, TV0, -0.2, AISLE - 0.03)
    K.box('wall', x_lo, TV1, x_hi, Y_CH, -0.2, AISLE - 0.03)
    lean_roof('x', min(xo, sx * XA), max(xo, sx * XA), Y_TR - 0.1, AISLE + 0.7, TV0 - 0.05, 22.2, rolls=north)
    lean_roof('x', x_lo, x_hi, Y_CH + 0.1, AISLE + 0.7, TV1 + 0.05, 22.2, rolls=False)
    # the high vessel
    if north:
        face('wall', xo, TV0, -XC, TV0, -0.2, EAVE, 1.1, [(xo_ + 23.0, 4.0, 23.4, 32.0, 'pointed', 'lancet', {'lights': 2}) for xo_ in (-20.6, -11.8)])
        K.box('wall', x_lo, TV0 + 1.1, x_hi, TV1, -0.2, EAVE - 0.03)
        cornice(xo, TV0, -XC, TV0, EAVE, out=0.6)
        openwork('trim', xo, TV0 - 0.2, -XC - 0.5, TV0 - 0.2, EAVE, 1.6, t=0.5, step=1.05)
        if seen(0.0, -1.0):
            openwork('trim', -XA, Y_TR - 0.15, xo + 0.4, Y_TR - 0.15, AISLE - 0.05, 1.35, t=0.45, step=1.05)
    else:
        K.box('wall', x_lo, TV0, x_hi, TV1, -0.2, EAVE - 0.03)
    gable_roof('x', min(sx * 0.5, sx * 30.0), max(sx * 0.5, sx * 30.0), TV0 + 0.3, TV1 - 0.3, EAVE + 0.15, RIDGE, rolls=(north, False))
    # the front: the two tower stumps, the portal, the rose and the gable between them
    xf = sx * 31.0
    for y0, y1 in ((Y_TR - 1.0, Y_TR + 7.0), (TV1 - 1.0, TV1 + 7.0)):
        tx0, tx1 = min(xf, sx * 23.0), max(xf, sx * 23.0)
        ym = (y0 + y1) / 2
        first = y0 < 5
        if north:
            K.box('wall', tx0 + 1.2, y0 + (1.2 if first else 0.0), tx1, y1, -0.2, 56.97)
            face('wall', tx0, y1, tx0, y0 + (1.26 if first else 0.0), -0.2, 57.0, 1.2,
                 [(y1 - ym, 2.4, 20.0, 27.6, 'pointed', 'lancet', {'lights': 1}), (y1 - ym, 3.0, 42.0, 51.0, 'pointed', 'louvre', {'lights': 2, 'order': 0.22})])
            if first:
                face('wall', tx0, y0, tx1, y0, -0.2, 57.0, 1.2,
                     [(4.0, 2.4, 20.0, 27.6, 'pointed', 'lancet', {'lights': 1}), (4.0, 3.0, 42.0, 51.0, 'pointed', 'louvre', {'lights': 2, 'order': 0.22})])
        else:
            # the south towers show only their belfry stage over the roofs: louvred bays on the faces turned to us
            K.box('wall', tx0 + 1.2, y0 + (1.2 if first else 0.0), tx1, y1, -0.2, 56.97)
            face('wall', tx0, y1, tx0, y0 + (1.26 if first else 0.0), -0.2, 57.0, 1.2,
                 [(y1 - ym, 3.0, 42.0, 51.0, 'pointed', 'louvre', {'lights': 2, 'order': 0.22})])
            if first:
                face('wall', tx0, y0, tx1, y0, -0.2, 57.0, 1.2, [(4.0, 3.0, 42.0, 51.0, 'pointed', 'louvre', {'lights': 2, 'order': 0.22})])
        ol = [(tx0, y0), (tx1, y0), (tx1, y1), (tx0, y1)]
        K.plinth('trim', ol, h=1.2, out=0.35)
        for z in (16.0, 40.0):
            K.string_course('trim', ol, z, out=0.3, h=0.45)
        K.band('trim', ol, 56.4, 57.3, 0.5)
        for (ax, ay), (bx, by) in zip(ol, ol[1:] + ol[:1]):
            L = math.hypot(bx - ax, by - ay)
            ux, uy = (bx - ax) / L, (by - ay) / L
            openwork('trim', ax + ux * 0.7, ay + uy * 0.7, bx - ux * 0.7, by - uy * 0.7, 57.3, 1.3, t=0.4, step=1.0)
        K.box('lead', tx0 + 0.5, y0 + 0.5, tx1 - 0.5, y1 - 0.5, 56.6, 57.15)
        for cx, cy in ol:
            K.pinnacle(cx, cy, 57.0, 7.5, 1.3, shaft='pier', top='trim', crockets='trim')
        if north:
            for (bx_, by_, nx_, ny_) in ((tx0, y0 + 0.9, -1.0, 0.0), (tx0, y1 - 0.9, -1.0, 0.0)) + (((tx0 + 0.9, y0, 0.0, -1.0),) if first else ()):
                K.buttress(bx_, by_, nx_, ny_, 1.6, 1.6, 40.0, steps=3, role='pier')
    # the middle of the front
    xm0 = sx * 30.4
    if north:
        porch(13.8, 11.6, 4.0, 8.8, 4, 7.6, 8.4, 17.4, 0.0, [], nx=-1.0, ny=0.0, depth=2.6, gable=False, figures=6)
        K.box('wall', -27.8, TV0 + 1.0, -23.0, TV1 - 1.0, -0.2, 17.38)
        face('wall', xm0, TV1 + 1.0, xm0, TV0 - 1.0, 17.4, EAVE, 1.4,
             [(TV1 + 1.0 - 13.8, 9.0, 24.4, 33.4, 'circle', 'rose', {'petals': 12})] +
             [(TV1 + 1.0 - 13.8 + u, 1.5, 18.6, 21.6, 'pointed', 'lancet', {'lights': 1, 'hood': False, 'orders': 1}) for u in (-3.6, -1.8, 0.0, 1.8, 3.6)])
        K.box('wall', xm0 + 1.4, TV0 - 1.0, -23.0, TV1 + 1.0, 17.4, EAVE - 0.03)
        K.relief('trim', xm0, 13.8, -1.0, 0.0, -0.3, 0.35, quad(-6.0, 17.2, 6.0, 17.8))
        cornice(xm0, TV1 + 1.0, xm0, TV0 - 1.0, EAVE, out=0.5)
        gable_front(xm0, 13.8, -1.0, 0.0, 6.5, EAVE - 0.02, RIDGE + 1.5, 7.4, group=[(0.0, 3.4, 'saint'), (-1.3, 2.6, 'angel'), (1.3, 2.6, 'angel')])
    else:
        K.box('wall', min(xm0, 23.0 * sx), TV0 - 1.0, max(xm0, 23.0 * sx), TV1 + 1.0, -0.2, EAVE - 0.03)
        gable_front(xm0, 13.8, 1.0, 0.0, 6.5, EAVE - 0.02, RIDGE + 1.5, 7.4, group=[])

# ================================================================== the choir, the apse, the ambulatory and its chapels
K.box('wall', -XC + 1.1, TV1, XC, AY + 0.3, -0.2, EAVE - 0.03)
face('wall', -XC, AY + 0.3, -XC, TV1, -0.2, EAVE, 1.1,
     [(AY + 0.3 - (Y_CH + BAY * (k + 0.5)), 5.0, 23.4, 32.6, 'pointed', 'lancet', {'lights': 2}) for k in range(2)] +
     [(AY + 0.3 - (TV1 + 3.0), 4.2, 23.4, 32.6, 'pointed', 'lancet', {'lights': 2})])
cornice(-XC, AY + 0.3, -XC, TV1, EAVE, out=0.6)
openwork('trim', -XC - 0.2, AY + 0.3, -XC - 0.2, TV1, EAVE, 1.6, t=0.5, step=1.05)
for sx in (-1, 1):
    north = sx < 0
    if north:
        K.box('wall', -XA + 1.0, Y_CH, -XC + 0.05, AY + 0.3, -0.2, AISLE - 0.03)
        face('wall', -XA, AY + 0.3, -XA, Y_CH, -0.2, AISLE, 1.0,
             [(AY + 0.3 - (Y_CH + BAY * (k + 0.5) + 0.5), 3.4, 4.2, 10.6, 'pointed', 'lancet', {'lights': 2}) for k in range(2)])
        cornice(-XA, AY + 0.3, -XA, Y_CH, AISLE - 0.05, out=0.45)
        openwork('trim', -XA - 0.15, AY + 0.3, -XA - 0.15, Y_CH, AISLE - 0.05, 1.35, t=0.45, step=1.05)
    else:
        K.box('wall', XC - 0.05, Y_CH, XA, AY + 0.3, -0.2, AISLE - 0.03)
    lean_roof('y', TV1, AY + 0.05, sx * (XA + 0.1), AISLE + 0.7, sx * (XC - 0.05), 22.2, rolls=north)
    for y in (Y_CH, Y_CH + BAY):
        stepped_pier(sx * XA, y, float(sx), 0.0, 2.0, [(-0.4, -0.2), (4.0, -0.2), (4.0, 1.2), (3.8, 1.5), (3.8, 15.2), (3.2, 16.4), (3.2, 33.4), (-0.4, 33.4)])
        if north:
            panel(-XA - 3.8, y, -1.0, 0.0, 0.0, 2.0, 1.2, 5.4)
            panel(-XA - 3.2, y, -1.0, 0.0, 0.0, 18.0, 1.2, 12.5)
        tabernacle(sx * (XA + 1.5), y, 33.4, 2.4, 1.9, 5.6, math.atan2(0.0, sx), 8.0, kind='angel', sh=3.3)
        flyers(sx * (XA + 1.4), y, sx * (XC - 0.15), y, 31.6, 24.6, 36.0, 29.0)

# the apse: five faces of a decagon at the clerestory, its windows, its half-pyramid roof
AP = [(7.5 * math.cos(math.radians(a)), AY + 7.5 * math.sin(math.radians(a))) for a in (0, 36, 72, 108, 144, 180)]
AMB = [(15.5 * math.cos(math.radians(a)), AY + 15.5 * math.sin(math.radians(a))) for a in (0, 36, 72, 108, 144, 180)]


def half_poly(ring_pts):
    return ring_pts + [(ring_pts[-1][0], AY - 0.4), (ring_pts[0][0], AY - 0.4)]


ap = half_poly(AP)
poly_block('wall', ap, -0.2, EAVE, 1.1, {k: ([(edge(ap, k)[2] / 2, 3.6, 23.4, 32.6, 'pointed', 'lancet', {'lights': 2})] if seen(*edge(ap, k)[:2]) else [])
                                         for k in range(5)})
for k in range(5):
    nx_, ny_, L, mx, my = edge(ap, k)
    (ax, ay), (bx, by) = ap[k], ap[k + 1]
    cornice(ax, ay, bx, by, EAVE, out=0.5)
    if seen(nx_, ny_):
        openwork('trim', ax + nx_ * 0.2, ay + ny_ * 0.2, bx + nx_ * 0.2, by + ny_ * 0.2, EAVE, 1.6, t=0.5, step=1.05)
    a0, a1 = math.radians(36 * k), math.radians(36 * (k + 1))
    sector_roof(0.0, AY, a0, a1, cone_prof(7.2, EAVE + 0.15, 0.05, RIDGE, 5), rolls=5 if seen(math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2)) else 0)

# the ambulatory round it, and the five radiating chapels
amb = half_poly(AMB)
K.solid('wall', offset_outline(amb, -1.0), -0.2, AISLE - 0.03)
for k in range(5):
    nx_, ny_, L, mx, my = edge(amb, k)
    (ax, ay), (bx, by) = amb[k], amb[k + 1]
    face('wall', ax, ay, bx, by, -0.2, AISLE, 1.0, [])
    cornice(ax, ay, bx, by, AISLE - 0.05, out=0.45)
    a0, a1 = math.radians(36 * k), math.radians(36 * (k + 1))
    sector_roof(0.0, AY, a0, a1, lean_profile(15.8, AISLE + 0.7, 7.3, 22.2, 4)[::1], hips=False)
    am = (a0 + a1) / 2
    cxp, cyp = 18.4 * math.cos(am), AY + 18.4 * math.sin(am)
    ch = oct_pts(cxp, cyp, 4.75, am + math.pi / 8)
    faces = {}
    for j in range(8):
        enx, eny, eL, emx, emy = edge(ch, j)
        if enx * math.cos(am) + eny * math.sin(am) > -0.2 and seen(enx, eny):
            faces[j] = [(eL / 2, 2.0, 3.6, 9.6, 'pointed', 'lancet', {'lights': 1, 'order': 0.18})]
    poly_block('wall', ch, -0.2, 13.5, 0.9, faces)
    K.band('trim', ch, 12.9, 13.5, 0.4)
    K.plinth('trim', ch, h=1.0, out=0.3)
    for j in range(8):
        aa, bb = am + math.pi / 8 + j * math.pi / 4 - math.pi / 8, am + math.pi / 8 + (j + 1) * math.pi / 4 - math.pi / 8
        sector_roof(cxp, cyp, am + math.pi / 8 + j * math.pi / 4, am + math.pi / 8 + (j + 1) * math.pi / 4, cone_prof(5.0, 13.6, 0.05, 19.6, 3), rolls=0)
    for j in range(8):
        a = am + math.pi / 8 + j * math.pi / 4
        if math.cos(a - am) > 0.2:
            px, py = cxp + 4.9 * math.cos(a), cyp + 4.9 * math.sin(a)
            K.buttress(px, py, math.cos(a), math.sin(a), 0.9, 1.3, 12.4, steps=2, role='pier')
            K.pinnacle(px + 0.4 * math.cos(a), py + 0.4 * math.sin(a), 12.4, 4.2, 0.75, shaft='pier', top='trim', crockets='trim')
for k in range(1, 5):
    a = math.radians(36 * k)
    c, s_ = math.cos(a), math.sin(a)
    px, py = 15.5 * c, AY + 15.5 * s_
    stepped_pier(px, py, c, s_, 2.4, [(-0.4, -0.2), (5.6, -0.2), (5.6, 1.2), (5.4, 1.5), (5.4, 15.2), (4.6, 16.4), (4.6, 33.4), (-0.4, 33.4)])
    tabernacle(px + 2.3 * c, py + 2.3 * s_, 33.4, 2.4, 2.4, 5.6, a, 8.0, kind='angel', sh=3.3)
    K.flying_buttress(px + 1.8 * c, py + 1.8 * s_, 31.6, 7.35 * c, AY + 7.35 * s_, 36.0, w=1.0, thick=1.2, drop=3.4, role='pier')
    K.flying_buttress(px + 1.8 * c, py + 1.8 * s_, 24.6, 7.35 * c, AY + 7.35 * s_, 29.0, w=0.95, thick=1.0, drop=2.6, role='pier')

# ---- the little angel's flèche at the east end of the roof
FX, FYE = 0.0, AY - 3.2
f0 = RIDGE - 1.6
fr = oct_pts(FX, FYE, 1.9)
K.solid('lead', fr, f0, f0 + 4.4)
for k in range(8):
    a = math.pi / 8 + k * math.pi / 4 + math.pi / 8
    c, s_ = math.cos(a), math.sin(a)
    px, py = FX + 1.73 * c, FYE + 1.73 * s_
    K.relief('dark', px, py, c, s_, -0.2, 0.04, outline(0.0, 0.7, f0 + 2.0, f0 + 3.4, 'pointed'))
    K.relief('roll', px, py, c, s_, -0.1, 0.12, band(0.0, 0.95, 0.72, f0 + 1.9, f0 + 3.4, f0 + 3.4, 'pointed'))
K.band('roll', fr, f0 + 4.3, f0 + 4.7, 0.3)
for k in range(8):
    a = math.pi / 8 + k * math.pi / 4
    statue(FX + 2.05 * math.cos(a), FYE + 2.05 * math.sin(a), f0 + 4.7, 1.7, a, 'saint', fit=0.6)
lathe('rmFlecheSpire', MATS['lead'], [(1.55 * S, 0.0), (1.55 * S, 0.5 * S), (0.05 * S, 10.5 * S)], PL.p(FX, FYE, f0 + 4.7), segs=8,
      matrix=None)
for k in range(8):
    a = k * math.pi / 4
    rod('roll', (FX + 1.6 * math.cos(a), FYE + 1.6 * math.sin(a), f0 + 5.2), (FX + 0.1 * math.cos(a), FYE + 0.1 * math.sin(a), f0 + 15.0), 0.16, 0.16)
    for f in (0.2, 0.42, 0.64):
        K.blob('roll', FX + 1.6 * (1 - f) * math.cos(a), FYE + 1.6 * (1 - f) * math.sin(a), f0 + 5.2 + 9.8 * f, 0.18)
for zz, rr in ((f0 + 7.4, 1.2), (f0 + 10.0, 0.75)):
    lathe(f'rmFlecheBand{zz:.0f}', MATS['gilt'], [(rr * S, 0.0), (rr * S, 0.22 * S), (0.0, 0.22 * S)], PL.p(FX, FYE, zz), segs=8)
K.blob('gilt', FX, FYE, f0 + 15.3, 0.28)
statue(FX, FYE, f0 + 15.5, 2.4, -math.pi / 2 - 0.5, 'gilt')

# ================================================================== the Palais du Tau, south of the parvis
TAU_H, TAU_T = 10.0, 0.55


def tau_windows(L, floors=((1.0, 3.4), (5.6, 3.2)), step=3.6, door_at=None, shape='seg'):
    n = max(1, int(L / step))
    ops = []
    for k in range(n):
        s = L * (k + 0.5) / n
        for z0, h in floors:
            if door_at is not None and k == door_at and z0 < 2:
                ops.append((s, 1.8, -0.2, 3.1, 'round', 'door', {'hood': 'pediment'}))
            else:
                ops.append((s, 1.3, z0, z0 + h - rise(1.3, shape), shape, 'win', {'hood': 'key' if z0 < 2 else 'cornice'}))
    return ops


def mansard(x0, y0, x1, y1, ze, dormers=()):
    """A slate mansard over a rectangle: the steep lower slopes in slate courses, the shallow top, a lead roll on
    each hip, the dormers on the lower slopes with their windows recessed, and the ridge."""
    br, top = 3.2, 1.6
    z1 = ze + br
    for k in range(5):
        i0, i1 = 0.9 * k / 5, 0.9 * (k + 1) / 5
        za, zb = ze + br * k / 5, ze + br * (k + 1) / 5
        r = lambda i, z: [(x0 - 0.3 + i, y0 - 0.3 + i, z), (x1 + 0.3 - i, y0 - 0.3 + i, z), (x1 + 0.3 - i, y1 + 0.3 - i, z), (x0 - 0.3 + i, y1 + 0.3 - i, z)]
        rings = [r(i0, za - 0.04), r(i0 - 0.06, za + 0.1), r(i1, zb)]
        loft('slate', rings)
    i = 0.9
    X0, Y0, X1, Y1 = x0 - 0.3 + i, y0 - 0.3 + i, x1 + 0.3 - i, y1 + 0.3 - i
    hmin = min(X1 - X0, Y1 - Y0) / 2
    loft('slate', [[(X0, Y0, z1 - 0.02), (X1, Y0, z1 - 0.02), (X1, Y1, z1 - 0.02), (X0, Y1, z1 - 0.02)],
                   [(X0 + hmin * 0.98, Y0 + hmin * 0.98, z1 + top), (X1 - hmin * 0.98, Y0 + hmin * 0.98, z1 + top),
                    (X1 - hmin * 0.98, Y1 - hmin * 0.98, z1 + top), (X0 + hmin * 0.98, Y1 - hmin * 0.98, z1 + top)]])
    for (ex, ey), (ix, iy) in (((x0 - 0.3, y0 - 0.3), (X0, Y0)), ((x1 + 0.3, y0 - 0.3), (X1, Y0)), ((x1 + 0.3, y1 + 0.3), (X1, Y1)), ((x0 - 0.3, y1 + 0.3), (X0, Y1))):
        rod('sridge', (ex, ey, ze + 0.15), (ix, iy, z1 + 0.1), 0.22, 0.2)
    rod('sridge', (X0 + hmin, Y0 + hmin, z1 + top + 0.05), (X1 - hmin, Y1 - hmin, z1 + top + 0.05), 0.3, 0.25)
    K.band('htrim', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], ze - 0.7, ze + 0.02, 0.45)
    for (dx, dy, nx, ny) in dormers:
        dormer(dx, dy, nx, ny, ze + 0.2)
    return z1 + top


def dormer(x, y, nx, ny, z0, w=1.7, h=2.1):
    """A dormer on a mansard's lower slope: its stone front pierced by a real window, cheeks back into the roof, and
    a little slate roof with a pediment."""
    out = 0.15
    fx, fy = x + nx * out, y + ny * out
    ux, uy = -ny, nx
    face('htrim', fx - ux * w / 2, fy - uy * w / 2, fx + ux * w / 2, fy + uy * w / 2, z0, z0 + h, 0.3, [(w / 2, 0.95, z0 + 0.35, z0 + h - 0.55, 'seg', 'win', {'sill': True})])
    K.side_prism('htrim', fx - nx * 0.3, fy - ny * 0.3, nx, ny, w, [(-1.8, z0), (0.0, z0), (0.0, z0 + h), (-1.8, z0 + h)])
    K.relief('slate', fx, fy, nx, ny, -2.0, 0.25, [(-w / 2 - 0.25, z0 + h - 0.05), (w / 2 + 0.25, z0 + h - 0.05), (0.0, z0 + h + 0.95)])
    K.relief('htrim', fx, fy, nx, ny, -0.05, 0.35, [(-w / 2 - 0.3, z0 + h - 0.12), (w / 2 + 0.3, z0 + h - 0.12), (w / 2 + 0.3, z0 + h + 0.05), (0.0, z0 + h + 0.95), (-w / 2 - 0.3, z0 + h + 0.05)])


def tau_block(x0, y0, x1, y1, fronts, door=None):
    sides = {}
    K.box('tau', x0 + (TAU_T if 'W' in fronts else 0.0), y0 + (TAU_T if 'S' in fronts else 0.0), x1, y1, -0.2, TAU_H - 0.03)
    if 'S' in fronts:
        face('tau', x0, y0, x1, y0, -0.2, TAU_H, TAU_T, tau_windows(x1 - x0, door_at=door))
    if 'W' in fronts:
        face('tau', x0, y1, x0, y0 + (TAU_T + 0.06 if 'S' in fronts else 0.0), -0.2, TAU_H, TAU_T, tau_windows(y1 - y0 - (TAU_T + 0.06 if 'S' in fronts else 0.0)))
    ol = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    K.plinth('htrim', ol, h=0.9, out=0.2)
    K.string_course('htrim', ol, 4.8, out=0.18, h=0.3)
    for px, py in ol:
        for k in range(6):
            z = 1.2 + k * 1.45
            K.box('htrim', px - 0.42 - (0.25 if k % 2 else 0.0), py - 0.42, px + 0.42, py + 0.42 + (0.25 if k % 2 else 0.0), z, z + 0.7)


W2 = (30.0, -44.0, 50.0, -34.0)
tau_block(*W2, fronts='SW', door=2)
dorm = [(30.0 + 20.0 * (k + 0.5) / 5, -44.0 + 0.9, 0.0, -1.0) for k in range(5)]
top2 = mansard(*W2, TAU_H, dormers=dorm)
W1 = (35.0, -34.0, 45.0, -10.0)
tau_block(*W1, fronts='W')
top1 = mansard(*W1, TAU_H, dormers=[(35.0 + 0.9, -34.0 + 24.0 * (k + 0.5) / 5, -1.0, 0.0) for k in range(5)])
for (cx, cy, h0) in ((33.0, -39.0, top2), (47.0, -39.0, top2), (40.0, -14.0, top1), (40.0, -28.0, top1)):
    K.chimney(cx, cy, h0 - 1.6, 3.2, w=1.1, role='chim', cap='htrim')
# the Salle du Tau: the Gothic hall, its tall windows and steep slate roof
K.box('tau', 45.0, -32.0, 55.0, -12.0, -0.2, 13.97)
face('tau', 45.0, -32.0, 55.0, -32.0, -0.2, 14.0, 0.7, [(5.0, 3.0, 4.0, 10.5, 'pointed', 'lancet', {'lights': 2, 'glass': 'hglass', 'trim': 'htrim'})])
K.relief('tau', 50.0, -32.0, 0.0, -1.0, -10.0, 0.0, [(-5.0, 13.95), (5.0, 13.95), (0.0, 22.5)])
K.relief('htrim', 50.0, -32.0, 0.0, -1.0, -0.2, 0.3, [(-5.4, 13.8), (0.0, 22.9), (5.4, 13.8), (4.9, 13.8), (0.0, 22.2), (-4.9, 13.8)])
K.prism_y('slate', -31.6, -11.6, coursed_profile(44.6, 55.4, 13.9, 50.0, 22.4, 8, 0.12))
rod('sridge', (50.0, -31.6, 22.45), (50.0, -11.6, 22.45), 0.35, 0.3)
K.buttress(45.0, -26.0, -1.0, 0.0, 1.0, 1.4, 12.0, steps=2, role='tau')
K.buttress(45.0, -19.0, -1.0, 0.0, 1.0, 1.4, 12.0, steps=2, role='tau')

# ================================================================== the parvis: setts, the flagstone apron, Joan, lamps, plane trees, people
FOOT = [(-31.5, Y_TR - 1.5), (-15.5 - 6.0, Y_TR - 1.5), (-21.5, NB0 - 1.0), (-26.5, NB0 - 1.0), (-26.5, BF - 1.2), (26.5, BF - 1.2), (26.5, NB0 - 1.0),
        (21.5, NB0 - 1.0), (21.5, Y_TR - 1.5), (31.5, Y_TR - 1.5), (31.5, TV1 + 8.5), (21.5, TV1 + 8.5), (21.5, AY), (0.0, AY + 25.0), (-21.5, AY),
        (-21.5, TV1 + 8.5), (-31.5, TV1 + 8.5)]
apron = slab('rmApron', MATS['flags'], [PL.xy(x, y) for x, y in FOOT[::-1]], G - 0.0005, G + 0.12 * S)
JX, JY = -38.0, -46.0
K.box('trim', JX - 3.4, JY - 2.4, JX + 3.4, JY + 2.4, -0.2, 0.6)
K.box('trim', JX - 2.9, JY - 1.9, JX + 2.9, JY + 1.9, 0.55, 1.1)
K.box('wall', JX - 2.4, JY - 1.4, JX + 2.4, JY + 1.4, 1.05, 4.8)
K.box('trim', JX - 2.75, JY - 1.75, JX + 2.75, JY + 1.75, 4.75, 5.35)
K.relief('bronze', JX, JY - 1.4, 0.0, -1.0, -0.05, 0.06, quad(-1.4, 2.2, 1.4, 3.6))
joan = import_model('equestrian-napoleon', 'rmJoan')
if joan is not None:
    stand_sourced(joan, cut=0.02, turn=0.0, height=6.2 * S, z=G + 5.35 * S, mat=MATS['bronze'], report=False)
    joan.data.transform(Matrix.Translation(Vector((*PL.xy(JX, JY), 0.0))) @ Matrix.Rotation(math.radians(-50.0), 4, 'Z'))
for k, (lx, ly) in enumerate(((-30.0, -66.0), (-46.0, -36.0), (-52.0, -18.0), (-44.0, 12.0), (30.0, -66.0), (-10.0, -68.5), (10.0, -68.5))):
    if PL.r(lx, ly) < PL.reach - 2.5:
        K.box('iron', lx - 0.1, ly - 0.1, lx + 0.1, ly + 0.1, 0.0, 4.2)
        K.box('iron', lx - 0.25, ly - 0.25, lx + 0.25, ly + 0.25, 0.0, 0.5)
        K.blob('lampGlass', lx, ly, 4.5, 0.32, 1.3)
        K.box('iron', lx - 0.3, ly - 0.3, lx + 0.3, ly + 0.3, 4.85, 5.0)

# plane trees in groups: pale trunks and grouped smooth crowns
# a row along the north rim, clear of the cathedral as we see it (each crown below the walls behind it)
TREES = [(-57.0, -32.0), (-55.0, -25.0), (-61.0, -17.0), (-63.0, -6.0), (-60.0, 4.0), (-56.0, 12.0), (-48.0, 24.0), (-42.0, 36.0),
         (-36.0, 44.0), (-26.0, 52.0), (-18.0, 60.0), (34.0, 4.0), (42.0, 10.0), (36.0, 20.0), (27.0, 38.0), (33.0, 30.0)]
LEAF = [[], [], []]
for k, (tx, ty) in enumerate(TREES):
    if PL.r(tx, ty) > PL.reach - 6.0:
        continue
    h = rng.uniform(11.5, 14.0)
    tube(f'rmPlaneTrunk{k}', MATS['trunk'], [PL.p(tx, ty, 0.0), PL.p(tx + 0.2, ty - 0.1, h * 0.45), PL.p(tx + 0.4, ty, h * 0.7)], 0.38 * S)
    for j in range(3):
        a = 2 * math.pi * j / 3 + rng.uniform(0, 1)
        tube(f'rmPlaneBough{k}{j}', MATS['trunk'], [PL.p(tx + 0.3, ty, h * 0.55), PL.p(tx + 1.8 * math.cos(a), ty + 1.8 * math.sin(a), h * 0.78)], 0.18 * S)
    tone = k % 3
    for j in range(9):
        a, e = rng.uniform(0, 2 * math.pi), rng.uniform(0.2, 1.0)
        LEAF[tone].append((PL.p(tx + 3.0 * e * math.cos(a), ty + 3.0 * e * math.sin(a), h * 0.78 + rng.uniform(-0.6, 1.4)), rng.uniform(2.4, 3.2) * S, 0.85))
    LEAF[tone].append((PL.p(tx, ty, h * 0.95), 2.8 * S, 0.8))
for tone in range(3):
    if LEAF[tone]:
        blob_cloud(f'rmPlaneCrowns{tone}', CROWNS[tone], LEAF[tone], subdivisions=2)

SPOTS = []
for _ in range(400):
    if len(SPOTS) >= 46:
        break
    x, y = rng.uniform(-60.0, 40.0), rng.uniform(-72.0, 10.0)
    if PL.r(x, y) > PL.reach - 3.0:
        continue
    if (-26.0 < x < 26.0 and y > BF - 1.0) or (x > -22.0 and y > NB0 - 2.0) or (JX - 4.0 < x < JX + 4.0 and JY - 3.5 < y < JY + 3.5):
        continue
    if 28.0 < x < 52.0 and y > -46.0:
        continue
    if any(math.hypot(x - tx, y - ty) < 2.2 for tx, ty in TREES):
        continue
    SPOTS.append((x, y))
K.people(SPOTS, PL.people_scale(1.5), seed=1211)

# ================================================================== build, the statues, turn the scene and render
K.build(MATS, 'rm')


def sourced_mesh(folder, cut, faces, mat):
    src = import_model(folder, 'rm' + folder)
    stand_sourced(src, cut=cut, turn=0.0, height=1.0, z=0.0, mat=None, report=False)
    if len(src.data.polygons) > faces:
        mod = src.modifiers.new('decimate', 'DECIMATE')
        mod.ratio = faces / len(src.data.polygons)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(src.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(src, do_unlink=True)
    me.materials.clear()
    me.materials.append(mat)
    for p in me.polygons:
        p.material_index = 0
        p.use_smooth = True
    return me


MESHES = {'saint': sourced_mesh('madonnina', 0.34, 3000, MATS['statue']), 'angel': sourced_mesh('winged-victory', 0.1, 3000, MATS['statue'])}
MESHES['gilt'] = MESHES['angel'].copy()
MESHES['gilt'].materials.clear()
MESHES['gilt'].materials.append(MATS['gilt'])
TURNS = {'saint': math.pi / 2, 'angel': math.pi / 2, 'gilt': math.pi / 2}
for k, (kind, x, y, z, h, facing, slim) in enumerate(STATUES):
    ob = bpy.data.objects.new(f'rmStatue{k}', MESHES[kind])
    bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world = Matrix.Translation(PL.p(x, y, z)) @ Matrix.Rotation(facing + TURNS[kind], 4, 'Z') @ Matrix.Scale(h * S, 4) @ Matrix.Diagonal((slim, slim, 1.0, 1.0))

R = Matrix.Rotation(TURN, 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
print('STATUES', len(STATUES))
render('reims')
