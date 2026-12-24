# Chartres Cathedral in the high-quality look (hq.py, parts.py), laid out in metres from its parvis, every detail built
# in depth: the west front between its two mismatched towers; the Royal Portal's three doorways in their orders, column
# statues in the jambs, figures up the archivolts, the lintels and the tympana with Christ in his mandorla; the three
# lancets in their orders under hood moulds; the great rose in real tracery, its spokes, rings and oculi standing out of
# a splayed reveal; the gallery of kings in its niches and the gable with the Virgin; the plain octagonal south spire
# with its arris rolls, corner turrets and lucarnes, and the Flamboyant north spire: two lanterns of deep openings under
# crocketed gablets ringed by pinnacles and galleries, then the openwork spire, crockets up every arris; the nave and
# its aisles, Chartres' clerestory of twin lancets and an oculus in plate tracery, the buttress piers with their statue
# niches and pinnacles, the flying buttresses in two tiers joined by their wheels of colonnettes, along the nave and
# round the chevet; the transept fronts with their roses, lancets and gables, the three-bay porches with gablets and
# pinnacles before three portals, the stumps of the transept towers; the apse, the ambulatory and the radiating chapels;
# the green copper roofs with standing seams and iron cresting on the ridges; the old town round the close, its houses
# with framed windows, shutters, some timber framing, roofs of tiles and slates in courses, dormers and chimneys;
# lawns, lime trees, people.
# Run: blender -b --factory-startup -P chartres.py -- chartres-1024.png 1024 chartres.blend [samples]
import math, os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *
from scenery import *

setup(top='paving')
rng = random.Random(1730)
S = 0.018
YO = 2.0                                                              # the cathedral's middle, set back from the tile's middle
PL = Plan(S, origin=(0.0, -YO))
CLOSE = masonry('chartresClose', '#bcb4a6', '#9d958a', scale=150, rough=0.85, vary='#b1a99b')
bpy.data.objects['turf'].data.materials[0] = CLOSE
BEFORE = set(bpy.data.objects)

STONE = cavity(ashlar('chStone', '#d2c8b6', '#bfb5a3', '#c9bfad', 0.6, 0.3, S), 0.02, 0.45)
OLD = cavity(ashlar('chOld', '#bbb3a5', '#a69e90', '#b1a99b', 0.6, 0.3, S), 0.02, 0.45)
LACE = cavity(ashlar('chLace', '#c6beb0', '#b2aa9c', '#bcb4a6', 0.5, 0.25, S), 0.02, 0.45)
TRIM = cavity(material('chTrim', '#e3dac8', 0.65, vary='#d8cfbc', vary_scale=14, bump=0.05, bump_scale=200), 0.02, 0.45)
STATUE = cavity(material('chStatue', '#dccfb6', 0.7, vary='#cdc0a7', vary_scale=30), 0.02, 0.5)
COPPER = cavity(material('chCopper', '#5f9e86', 0.5, vary='#6dab92', vary_scale=10, metallic=0.2), 0.02, 0.5)
SEAMM = material('chSeam', '#7cb69d', 0.45, metallic=0.2)
GLASS = material('chGlass', '#34507e', 0.35, vary='#5b3f78', vary_scale=60)
DARK = material('chDark', '#4a443d', 0.9)
LOUVRE = material('chLouvre', '#5b5148', 0.8)
LIMES = ('#6fa04a', '#7cae55', '#5d8e3c')

K = Kit(PL)
SEAMS = bmesh.new()
NH, AH = 37.0, 15.0                                                   # the nave's walls and the aisles'
RIDGE = 52.0
NY0, NY1 = -44.0, 40.0                                                # the nave from the towers to the apse
TY0, TY1 = -2.0, 12.0                                                 # the transept
TYC = (TY0 + TY1) / 2
FY = -60.0                                                            # the west front's face
TW = 16.0                                                             # the towers' width


# ------------------------------------------------------------------ shapes
def arch_at(span, zs, rise, t):
    """A point (u, z) on an arch from its left springing (t 0) over its crown (t 0.5) to its right (t 1): round when
    its rise is half its span, two-centred and pointed when more."""
    h = span / 2
    c = max(0.0, (rise * rise - h * h) / span)
    R_ = h + c
    th_a = math.acos(-c / R_)
    s_ = t if t <= 0.5 else 1.0 - t
    th = math.pi + (th_a - math.pi) * s_ / 0.5
    u, z = c + R_ * math.cos(th), zs + R_ * math.sin(th)
    return (u, z) if t <= 0.5 else (-u, z)


def arc_pts(span, zs, rise, n=12):
    return [arch_at(span, zs, rise, i / n) for i in range(n + 1)]


def rise_of(w, shape):
    return w * (0.87 if shape == 'pointed' else 0.5)


def outline(w, h, shape='pointed', n=12):
    """An opening's outline, (u, z) from its foot: rect, round or pointed."""
    if shape == 'rect':
        return [(-w / 2, 0.0), (w / 2, 0.0), (w / 2, h), (-w / 2, h)]
    rise = min(h, rise_of(w, shape))
    return [(-w / 2, 0.0)] + arc_pts(w, h - rise, rise, n) + [(w / 2, 0.0)]


def band(wo, ho, wi, hi, shape='pointed'):
    """An arched band between two outlines, open at the foot."""
    return outline(wo, ho, shape) + list(reversed(outline(wi, hi, shape)))


def circle(r, zc, n=24):
    return [(r * math.cos(2 * math.pi * k / n), zc + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def ring(r_out, r_in, zc, n=28, gap=0.03):
    a = [-math.pi / 2 + gap + (2 * math.pi - 2 * gap) * k / n for k in range(n + 1)]
    return [(r_out * math.cos(t), zc + r_out * math.sin(t)) for t in a] + [(r_in * math.cos(t), zc + r_in * math.sin(t)) for t in reversed(a)]


def rel(role, x, y, nx, ny, d0, d1, pts, z=0.0, kit=None):
    (kit or K).relief(role, x, y, nx, ny, d0, d1, [(u, z + v) for u, v in pts])


def oct_pts(cx, cy, r, a0=math.pi / 8):
    return [(cx + r * math.cos(a0 + k * math.pi / 4), cy + r * math.sin(a0 + k * math.pi / 4)) for k in range(8)]


# ------------------------------------------------------------------ windows, roses, portals, statues
def lancet(x, y, z, w, h, nx, ny, depth=0.65, orders=2, fill='glass', t=0.32, hood=True, sill=True, shape='pointed', back=-0.15):
    """A window deep in its wall: the glass at the wall's face, its orders of arches stepping out round it, the inner
    standing furthest out, a hood mould over its head ending in label stops, and its sill."""
    rel(fill, x, y, nx, ny, back - 0.15, 0.04, outline(w, h, shape), z)
    for i in range(orders):
        rel('trim', x, y, nx, ny, back, depth * (1.0 - 0.35 * i), band(w + 2 * t * (i + 1), h + t * (i + 1), w + 2 * t * i, h + t * i, shape), z)
    wo, ho = w + 2 * t * orders, h + t * orders
    zs = ho - min(ho, rise_of(wo, shape))
    if hood:
        d = depth * 0.45 + 0.08
        rel('trim', x, y, nx, ny, back, d, arc_pts(wo + 0.44, zs, ho + 0.22 - zs) + list(reversed(arc_pts(wo, zs, ho - zs))), z)
        for s_ in (-1.0, 1.0):
            u = s_ * (wo / 2 + 0.12)
            rel('trim', x - ny * u, y + nx * u, nx, ny, back, d, [(-0.14, zs - 0.4), (0.14, zs - 0.4), (0.14, zs + 0.02), (-0.14, zs + 0.02)], z)
    if sill:
        rel('trim', x, y, nx, ny, back, depth + 0.1, [(-wo / 2 - 0.12, -0.3), (wo / 2 + 0.12, -0.3), (wo / 2 + 0.12, 0.0), (-wo / 2 - 0.12, 0.0)], z)


def plate_window(x, y, z, w, h, nx, ny, depth=0.7, back=-0.15):
    """Chartres' clerestory: twin lancets and an oculus over them in plate tracery, under an arch in two orders."""
    lw, off = w * 0.34, w * 0.24
    zs = h - rise_of(w, 'pointed')
    lh = zs + lw * 0.78
    for s_ in (-1.0, 1.0):
        px, py = x - ny * s_ * off, y + nx * s_ * off
        rel('glass', px, py, nx, ny, back - 0.15, 0.04, outline(lw, lh), z)
        rel('trim', px, py, nx, ny, back, depth * 0.5, band(lw + 0.36, lh + 0.18, lw, lh), z)
    r, zc = 0.17 * w, zs + 0.55 * w
    rel('glass', x, y, nx, ny, back - 0.15, 0.04, circle(r, zc), z)
    rel('trim', x, y, nx, ny, back, depth * 0.5, ring(r + 0.26, r, zc), z)
    lancet(x, y, z, w, h, nx, ny, depth=depth, orders=2, fill='stoneface', t=0.35, back=back)


def rose_window(name, x, y, z, R, nx, ny, petals=12):
    """A rose in real tracery: its glass, a splayed reveal in three orders, the rim, a middle ring and the eye, spokes
    between them, rays out to the rim and a ring of oculi between the rays, all standing out of the wall."""
    rot = Matrix.Rotation(math.atan2(ny, nx) + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')
    tan, up, nrm = Vector((-ny, nx, 0.0)), Vector((0.0, 0.0, 1.0)), Vector((nx, ny, 0.0))

    def pt(rho, a, d):
        v = Vector((x, y, z)) + tan * (rho * math.cos(a)) + up * (rho * math.sin(a)) + nrm * d
        return PL.p(v.x, v.y, v.z)

    def at(rho=0.0, a=0.0):
        return Matrix.Translation(pt(rho, a, 0.0)) @ rot
    cylinder(f'{name}Glass', GLASS, (R + 0.05) * S, 0.1 * S, (0, 0, 0), segs=64, matrix=at())
    for r0, r1, d in ((R, R + 0.55, 0.95), (R + 0.55, R + 1.1, 0.65), (R + 1.1, R + 1.6, 0.38)):
        annulus(f'{name}Order{r0:.1f}', TRIM, r1 * S, r0 * S, 0.0, d * S, segs=72, matrix=at())
    annulus(f'{name}Rim', TRIM, R * S, (R - 0.38) * S, 0.0, 0.6 * S, segs=72, matrix=at())
    annulus(f'{name}Mid', TRIM, 0.62 * R * S, (0.62 * R - 0.3) * S, 0.0, 0.55 * S, segs=56, matrix=at())
    annulus(f'{name}Eye', TRIM, 0.24 * R * S, (0.24 * R - 0.28) * S, 0.0, 0.6 * S, segs=40, matrix=at())
    for k in range(petals):
        a = 2 * math.pi * k / petals
        bar(f'{name}Spoke{k}', TRIM, pt(0.24 * R - 0.1, a, 0.3), pt(0.62 * R - 0.2, a, 0.3), 0.34 * S)
        bar(f'{name}Ray{k}', TRIM, pt(0.62 * R - 0.1, a, 0.3), pt(R - 0.3, a, 0.3), 0.3 * S)
        annulus(f'{name}Oculus{k}', TRIM, 0.13 * R * S, (0.13 * R - 0.22) * S, 0.0, 0.5 * S, segs=24, matrix=at(0.81 * R, a + math.pi / petals))


def statue(x, y, z, h, a, role='statue'):
    """A standing figure on its pedestal under its canopy: a column of drapery and a head."""
    K.turned_box('trim', x, y, 0.62, 0.55, z - 0.45, z, a)
    K.turned_box(role, x, y, 0.44, 0.38, z, z + 0.8 * h, a)
    K.blob(role, x, y, z + 0.9 * h, 0.2, 1.25)
    K.turned_box('trim', x, y, 0.64, 0.58, z + h + 0.05, z + h + 0.35, a)


def gablet(cx, cy, nx, ny, hw, z, rise, out=0.4, role='trim', fill=None, crockets='trim'):
    """A gable on a wall facing (nx, ny), crockets up its rakes and a finial."""
    K.pediment(cx + ny * hw, cy - nx * hw, cx - ny * hw, cy + nx * hw, z, rise, out=out, role=role, fill=fill)
    if crockets:
        for f in (0.2, 0.4, 0.6, 0.8):
            for s_ in (-1.0, 1.0):
                u = s_ * (hw + 0.4) * (1.0 - f)
                K.blob(crockets, cx - ny * u + nx * out * 0.7, cy + nx * u + ny * out * 0.7, z + 0.5 + (rise + 0.1) * f + 0.2, 0.3)
        K.blob(crockets, cx + nx * out * 0.6, cy + ny * out * 0.6, z + rise + 0.95, 0.45, 1.6)


def portal(x, y, z, w, h, nx, ny, orders=3, step=0.38, shape='round', statues=True):
    """A doorway in its orders, each standing further out, figures up every archivolt, column statues in the jambs, the
    door, the lintel with its row of figures and the tympanum with Christ in a mandorla and the four symbols."""
    a = math.atan2(ny, nx)
    sizes = [(w + 2 * step * k, h + step * 1.1 * k) for k in range(orders + 1)]
    for k in range(1, orders + 1):
        (wo, ho), (wi, hi) = sizes[k], sizes[k - 1]
        dk = 0.15 + 0.3 * k
        rel('trim', x, y, nx, ny, -0.2, dk, band(wo, ho, wi, hi, shape), z)
        wm, hm = (wo + wi) / 2, (ho + hi) / 2
        rise = rise_of(wm, shape)
        for j in range(7):
            u, zz = arch_at(wm, hm - rise, rise, 0.08 + 0.84 * j / 6)
            K.blob('statue', x - ny * u + nx * (dk + 0.05), y + nx * u + ny * (dk + 0.05), z + zz, 0.19, 1.2)
        if statues:
            um, hs = (wo + wi) / 4, min(4.4, hi - rise_of(wi, shape) - 2.0)
            for s_ in (-1.0, 1.0):
                statue(x - ny * s_ * um + nx * (dk + 0.15), y + nx * s_ * um + ny * (dk + 0.15), z + 1.5, hs, a)
    rise = rise_of(w, shape)
    zs = h - rise
    rel('door', x, y, nx, ny, -0.1, 0.1, [(-w / 2, 0.0), (w / 2, 0.0), (w / 2, zs - 0.6), (-w / 2, zs - 0.6)], z)
    rel('trim', x, y, nx, ny, -0.1, 0.3, [(-w / 2, zs - 0.6), (w / 2, zs - 0.6), (w / 2, zs), (-w / 2, zs)], z)
    for j in range(7):
        u = -w / 2 + w * (j + 0.5) / 7
        K.blob('statue', x - ny * u + nx * 0.34, y + nx * u + ny * 0.34, z + zs - 0.3, 0.14, 1.6)
    rel('trim', x, y, nx, ny, -0.1, 0.12, arc_pts(w, zs, rise), z)
    zc, rx, rz = zs + rise * 0.45, min(0.5, w * 0.17), rise * 0.36
    rel('statue', x, y, nx, ny, 0.05, 0.24, [(rx * math.cos(t), zc + rz * math.sin(t)) for t in [2 * math.pi * k / 20 for k in range(20)]], z)
    K.blob('statue', x + nx * 0.3, y + ny * 0.3, z + zc + rz * 0.55, 0.17, 1.2)
    K.blob('statue', x + nx * 0.3, y + ny * 0.3, z + zc - rz * 0.1, 0.3, 1.6)
    for su, fz in ((-0.3, 0.3), (0.3, 0.3), (-0.2, 0.62), (0.2, 0.62)):
        u = su * w
        K.blob('statue', x - ny * u + nx * 0.25, y + nx * u + ny * 0.25, z + zs + rise * fz, 0.15, 1.0)


def seam(p0, p1, w=0.18, h=0.3):
    """A standing seam of the copper from p0 to p1 (metres, with z) down a roof."""
    (x0, y0, z0), (x1, y1, z1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    sx, sy = -(y1 - y0) / L * w / 2, (x1 - x0) / L * w / 2
    a = [SEAMS.verts.new(PL.p(x0 - sx, y0 - sy, z0)), SEAMS.verts.new(PL.p(x0 + sx, y0 + sy, z0)), SEAMS.verts.new(PL.p(x0, y0, z0 + h))]
    b = [SEAMS.verts.new(PL.p(x1 - sx, y1 - sy, z1)), SEAMS.verts.new(PL.p(x1 + sx, y1 + sy, z1)), SEAMS.verts.new(PL.p(x1, y1, z1 + h))]
    add_prism(SEAMS, a, b)


def cresting(name, x0, y0, x1, y1, z, step=1.4):
    """The iron cresting along a ridge: a copper roll and a row of fleurons."""
    bar(name + 'Roll', SEAMM, PL.p(x0, y0, z + 0.05), PL.p(x1, y1, z + 0.05), 0.5 * S)
    n = int(math.hypot(x1 - x0, y1 - y0) / step)
    for i in range(n + 1):
        px, py = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
        K.box('iron', px - 0.07, py - 0.07, px + 0.07, py + 0.07, z, z + 1.0)
        K.blob('iron', px, py, z + 1.1, 0.2, 1.6)


def plate(role, origin, tan, upf, nrm, pts, d0, d1):
    """A shape lying on a sloping face: (u along tan, v up the face) points, standing from d0 to d1 off it."""
    bm = K.bm(role)
    add_prism(bm, [bm.verts.new(PL.p(*(origin + tan * u + upf * v + nrm * d1))) for u, v in pts],
              [bm.verts.new(PL.p(*(origin + tan * u + upf * v + nrm * d0))) for u, v in pts])


def oct_spire(role, cx, cy, z0, prof, a0=math.pi / 8):
    """An eight-sided spire through (r to its corners, z over z0) rings to its tip."""
    bm = K.bm(role)
    angs = [a0 + k * math.pi / 4 for k in range(8)]
    rings = [[bm.verts.new(PL.p(cx + r * math.cos(a), cy + r * math.sin(a), z0 + z)) for a in angs] for r, z in prof[:-1]]
    tip = bm.verts.new(PL.p(cx, cy, z0 + prof[-1][1]))
    for ra, rb in zip(rings, rings[1:]):
        for k in range(8):
            bm.faces.new((ra[k], ra[(k + 1) % 8], rb[(k + 1) % 8], rb[k]))
    for k in range(8):
        bm.faces.new((rings[-1][k], rings[-1][(k + 1) % 8], tip))
    bm.faces.new(list(reversed(rings[0])))
    return angs


def r_at(prof, z):
    for (ra, za), (rb, zb) in zip(prof, prof[1:]):
        if za <= z <= zb:
            return ra + (rb - ra) * (z - za) / (zb - za)
    return 0.0


# ================================================================== the nave, its aisles, buttresses and flyers
K.box('stone', -8.0, NY0, 8.0, NY1, -0.2, NH)
BAYS = [NY0 + 4.0 + 7.0 * k for k in range(6)] + [TY1 + 4.0 + 7.0 * k for k in range(4)]


def flyers(ax, ay, bx, by, top):
    """Two tiers of flying buttresses from a pier's top to the wall, the wheel of colonnettes between them, and a thin
    third flyer to the eaves."""
    K.flying_buttress(ax, ay, 22.0, bx, by, 25.5, w=1.2, thick=1.3, drop=3.6, role='stone')
    K.flying_buttress(ax, ay, 28.0, bx, by, 31.8, w=1.1, thick=1.2, drop=3.6, role='stone')
    for t in (0.16, 0.3, 0.44, 0.58, 0.72, 0.86):
        z0 = 23.3 + 3.5 * t
        z1 = 24.4 + 6.8 * math.sin(t * math.pi / 2)
        K.turned_box('trim', ax + (bx - ax) * t, ay + (by - ay) * t, 0.3, 0.3, z0, z1, math.atan2(by - ay, bx - ax))
    K.flying_buttress(ax + (bx - ax) * 0.25, ay + (by - ay) * 0.25, top - 1.0, bx, by, NH - 1.0, w=0.7, thick=0.7, drop=1.6, role='stone')


for sx in (-1.0, 1.0):
    for y0, y1 in ((NY0 + 0.5, TY0), (TY1, NY1)):
        x0, x1 = sorted((sx * 7.9, sx * 16.0))
        K.box('stone', x0, y0, x1, y1, -0.2, AH)
        K.box('trim', min(sx * 16.0, sx * 16.6), y0, max(sx * 16.0, sx * 16.6), y1, AH - 0.6, AH)
        K.prism_y('copper', y0, y1, [(sx * 16.6, AH - 0.2), (sx * 7.95, AH + 5.4), (sx * 7.95, AH - 0.2)])
        y = y0 + 0.8
        while y < y1 - 0.6:
            seam((sx * 16.55, y, AH - 0.1), (sx * 8.1, y, AH + 5.3))
            y += 1.6
    K.box('trim', min(sx * 8.0, sx * 9.3), NY0, max(sx * 8.0, sx * 9.3), NY1, NH - 0.9, NH)        # the corbelled cornice and the balustrade
    for ya, yb in ((NY0 + 0.4, TY0 - 0.2), (TY1 + 0.2, NY1)):
        K.parapet([(sx * 8.95, ya), (sx * 8.95, yb)], NH, h=1.05, spacing=0.85, role='trim')
    for yb in BAYS:                                                   # the buttress piers, their niches and pinnacles, the flyers
        K.box('stone', min(sx * 16.0, sx * 21.4), yb - 1.2, max(sx * 16.0, sx * 21.4), yb + 1.2, -0.2, 15.6)
        K.prism_y('stone', yb - 1.2, yb + 1.2, [(sx * 18.4, 15.6), (sx * 21.4, 15.6), (sx * 18.4, 17.6)])
        K.box('stone', min(sx * 18.4, sx * 21.4), yb - 1.1, max(sx * 18.4, sx * 21.4), yb + 1.1, 15.6, 30.0)
        rel('dark', sx * 21.4, yb, sx, 0.0, -0.2, 0.04, outline(1.1, 3.4), 22.4)
        rel('trim', sx * 21.4, yb, sx, 0.0, -0.15, 0.4, band(1.6, 3.65, 1.1, 3.4), 22.4)
        statue(sx * 21.75, yb, 22.9, 2.4, 0.0 if sx > 0 else math.pi)
        gablet(sx * 21.4, yb, sx, 0.0, 0.85, 28.0, 2.0, out=0.3)
        K.pinnacle(sx * 19.9, yb, 30.0, 7.5, 1.7, shaft='stone', top='trim', crockets='trim')
        flyers(sx * 18.8, yb, sx * 8.0, yb, 30.0)
        if not (TY0 - 3.0 < yb + 3.5 < TY1 + 3.0) and yb + 3.5 < NY1 - 1.0:
            plate_window(sx * 8.0, yb + 3.5, 21.0, 4.6, 14.4, sx, 0.0)
            lancet(sx * 16.0, yb + 3.5, 3.6, 2.0, 8.4, sx, 0.0, depth=0.6)
K.prism_y('copper', NY0 - 0.2, NY1, [(-8.7, NH - 0.1), (8.7, NH - 0.1), (0.0, RIDGE)])
y = NY0 + 0.6
while y < NY1 - 0.2:
    if not (TY0 - 0.9 < y < TY1 + 0.9):
        for sx in (-1.0, 1.0):
            seam((sx * 8.65, y, NH - 0.05), (sx * 0.35, y, RIDGE - 0.35 * (RIDGE - NH) / 8.7 - 0.1))
    y += 1.6
cresting('chNaveCrest', 0.0, NY0 + 0.5, 0.0, NY1, RIDGE)

# ================================================================== the transept: its fronts, roses, gables, porches and tower stumps
K.box('stone', -32.0, TY0, 32.0, TY1, -0.2, NH)
K.prism_x('copper', -32.3, 32.3, [(TY0 - 0.7, NH - 0.1), (TY1 + 0.7, NH - 0.1), (TYC, RIDGE)])
x = -31.6
while x < 31.7:
    if abs(x) > 9.0:
        for sy, yy in ((-1.0, TY0 - 0.65), (1.0, TY1 + 0.65)):
            seam((x, yy, NH - 0.05), (x, TYC + sy * 0.35, RIDGE - 0.35 * (RIDGE - NH) / 7.7 - 0.1))
    x += 1.6
cresting('chTransCrest', -31.8, TYC, 31.8, TYC, RIDGE)
for sy, yy in ((-1.0, TY0), (1.0, TY1)):
    for xa, xb in ((-32.0, -9.0), (9.0, 32.0)):
        K.box('trim', xa, min(yy, yy + sy * 1.3), xb, max(yy, yy + sy * 1.3), NH - 0.9, NH)
        K.parapet([(xa + 0.4, yy + sy * 0.95), (xb - 0.4, yy + sy * 0.95)], NH, h=1.05, spacing=0.85, role='trim')
    for xx in (-20.5, 20.5):
        plate_window(xx, yy, 21.0, 4.6, 14.4, 0.0, sy)
        lancet(xx, yy, 4.0, 2.0, 9.0, 0.0, sy, depth=0.6)
PB, PW = 3.733, 1.2                                                   # the porches' bays and piers
PIERS = [TY0 - 1.0 + k * (PW + PB) for k in range(4)]
for sx in (-1.0, 1.0):
    xf = sx * 32.0
    rel('stone', xf, TYC, sx, 0.0, -0.6, 0.5, [(-7.9, NH - 0.1), (7.9, NH - 0.1), (0.0, RIDGE + 0.7)])        # the gable
    for s_ in (-1.0, 1.0):
        rel('trim', xf, TYC, sx, 0.0, -0.6, 0.75, [(s_ * 8.4, NH - 0.1), (s_ * 7.6, NH - 0.1), (0.0, RIDGE + 0.55), (0.0, RIDGE + 1.35)])
        for f in (0.15, 0.32, 0.49, 0.66, 0.83):
            u = s_ * 8.0 * (1.0 - f)
            K.blob('trim', xf + sx * 0.6, TYC + sx * u, NH + (RIDGE + 1.0 - NH) * f + 0.3, 0.4)
    K.blob('trim', xf + sx * 0.4, TYC, RIDGE + 1.9, 0.6, 1.8)
    for k in range(7):                                                # an arcade across the gable's foot
        u = -6.0 + 2.0 * k
        rel('trim', xf, TYC + sx * u, sx, 0.0, -0.1, 0.62, band(1.5, 3.2, 1.0, 2.95), NH + 0.4)
        rel('dark', xf, TYC + sx * u, sx, 0.0, -0.2, 0.55, outline(1.0, 2.95), NH + 0.4)
    rose_window(f'chTransRose{sx:+.0f}', xf, TYC, 31.6, 4.3, sx, 0.0)
    for u in (-4.6, -2.3, 0.0, 2.3, 4.6):
        lancet(xf, TYC + u, 17.8, 1.3, 7.2, sx, 0.0, depth=0.55, orders=1, t=0.3, hood=False)
    # the three-bay porch before the three portals
    xa, xb = sorted((sx * 37.6, sx * 39.0))
    for py in PIERS:
        K.box('stone', xa, py, xb, py + PW, -0.2, 13.0)
        statue(sx * 39.35, py + PW / 2, 1.5, 3.6, 0.0 if sx > 0 else math.pi)
        K.pinnacle(sx * 38.3, py + PW / 2, 13.0, 7.0, 1.0, shaft='stone', top='trim', crockets='trim')
    for j in range(3):
        ya, yb = PIERS[j] + PW, PIERS[j + 1]
        ym = (ya + yb) / 2
        K.prism_x('stone', xa, xb, [(ya, 13.0)] + [(ym + u, z) for u, z in outline(PB, 9.3)[1:-1]] + [(yb, 13.0)])
        rel('trim', sx * 39.0, ym, sx, 0.0, -0.1, 0.38, band(PB + 0.7, 9.65, PB, 9.3), 0.0)
        gablet(sx * 39.0, ym, sx, 0.0, PB / 2 + 0.45, 12.6, 5.0, out=0.45)
        K.prism_x('copper', min(sx * 32.0, sx * 39.2), max(sx * 32.0, sx * 39.2), [(ya - 0.65, 12.9), (yb + 0.65, 12.9), (ym, 17.3)])
        portal(xf, ym, 0.0, 2.5, 8.2, sx, 0.0, orders=3, step=0.34, shape='pointed')
    for y0 in (PIERS[0], PIERS[3]):                                   # its open sides
        prof = [(32.0, 13.0), (32.0, -0.2), (33.0, -0.2)] + [(34.8 + u, z) for u, z in outline(3.6, 8.6)] + [(36.6, -0.2), (37.6, -0.2), (37.6, 13.0)]
        K.prism_y('stone', y0, y0 + PW, [(sx * px, pz) for px, pz in prof])
    # the stumps of the towers either side
    for y0 in (TY0 - 6.0, TY1):
        x0, x1 = sorted((sx * 26.0, sx * 33.0))
        K.box('old', x0, y0, x1, y0 + 6.0, -0.2, 41.0)
        K.band('trim', [(x0, y0), (x1, y0), (x1, y0 + 6.0), (x0, y0 + 6.0)], 40.2, 41.0, 0.5)
        K.parapet([(x0 + 0.3, y0 + 0.3), (x1 - 0.3, y0 + 0.3), (x1 - 0.3, y0 + 5.7), (x0 + 0.3, y0 + 5.7)], 41.0, closed=True, h=1.0, spacing=0.9, role='trim')
        for z in (14.0, 26.0):
            K.band('trim', [(x0, y0), (x1, y0), (x1, y0 + 6.0), (x0, y0 + 6.0)], z - 0.2, z + 0.2, 0.3)
        lancet(sx * 33.0, y0 + 3.0, 28.0, 1.8, 9.5, sx, 0.0, depth=0.7, fill='dark')
        lancet(sx * 33.0, y0 + 3.0, 16.0, 1.4, 7.0, sx, 0.0, depth=0.55, orders=1)
        yo = y0 if y0 < TY0 else y0 + 6.0
        lancet(sx * 29.5, yo, 28.0, 1.8, 9.5, 0.0, -1.0 if y0 < TY0 else 1.0, depth=0.7, fill='dark')
        for yb_ in (y0 + 0.9, y0 + 5.1):
            K.buttress(sx * 33.0, yb_, sx, 0.0, 1.6, 1.6, 36.0, steps=3, role='old')

# ================================================================== the chevet: the apse, the ambulatory, the radiating chapels and their flyers
lathe('chApse', STONE, [(8.0 * S, 0.0), (8.0 * S, (NH + 0.2) * S)], PL.p(0.0, NY1, -0.2), segs=64)
lathe('chApseCornice', TRIM, [(8.0 * S, 0.0), (9.0 * S, 0.3 * S), (9.0 * S, 0.9 * S), (8.0 * S, 0.9 * S)], PL.p(0.0, NY1, NH - 0.9), segs=64)
lathe('chApseRoof', COPPER, [(8.7 * S, 0.0), (0.0, (RIDGE - NH + 0.1) * S)], PL.p(0.0, NY1, NH - 0.1), segs=64)
K.parapet([(8.7 * math.cos(math.radians(a)), NY1 + 8.7 * math.sin(math.radians(a))) for a in range(0, 181, 15)], NH, h=1.05, spacing=0.85, role='trim')
for d in range(4, 180, 7):
    a = math.radians(d)
    seam((8.65 * math.cos(a), NY1 + 8.65 * math.sin(a), NH - 0.05), (0.5 * math.cos(a), NY1 + 0.5 * math.sin(a), RIDGE - 0.5 * (RIDGE - NH) / 8.7 - 0.1))
lathe('chAmbulatory', STONE, [(16.0 * S, 0.0), (16.0 * S, (AH + 0.2) * S)], PL.p(0.0, NY1, -0.2), segs=96)
lathe('chAmbCornice', TRIM, [(16.0 * S, 0.0), (16.7 * S, 0.25 * S), (16.7 * S, 0.6 * S), (16.0 * S, 0.6 * S)], PL.p(0.0, NY1, AH - 0.6), segs=96)
lathe('chAmbRoof', COPPER, [(16.6 * S, 0.0), (7.9 * S, 5.5 * S)], PL.p(0.0, NY1, AH - 0.2), segs=96)
for d in range(2, 180, 5):
    a = math.radians(d)
    seam((16.55 * math.cos(a), NY1 + 16.55 * math.sin(a), AH - 0.1), (8.2 * math.cos(a), NY1 + 8.2 * math.sin(a), AH + 5.2))
for k in range(5):
    a = math.radians(20 + 35 * k)
    cx, cy = 17.5 * math.cos(a), NY1 + 17.5 * math.sin(a)
    lathe(f'chChapel{k}', STONE, [(4.2 * S, 0.0), (4.2 * S, 12.2 * S)], PL.p(cx, cy, -0.2), segs=40)
    lathe(f'chChapelCornice{k}', TRIM, [(4.2 * S, 0.0), (4.8 * S, 0.2 * S), (4.8 * S, 0.6 * S), (4.2 * S, 0.6 * S)], PL.p(cx, cy, 11.4), segs=40)
    lathe(f'chChapelRoof{k}', COPPER, [(4.8 * S, 0.0), (0.0, 4.6 * S)], PL.p(cx, cy, 11.9), segs=40)
    for j in range(10):
        b = 2 * math.pi * j / 10
        seam((cx + 4.75 * math.cos(b), cy + 4.75 * math.sin(b), 11.95), (cx + 0.35 * math.cos(b), cy + 0.35 * math.sin(b), 16.1), w=0.14, h=0.22)
    for dd in (-50.0, 0.0, 50.0):
        b = a + math.radians(dd)
        lancet(cx + 4.2 * math.cos(b), cy + 4.2 * math.sin(b), 2.8, 1.2, 6.2, math.cos(b), math.sin(b), depth=0.5, orders=1, t=0.28, back=-0.4)
for d in (37.5, 72.5, 107.5, 142.5):
    a = math.radians(d)
    lancet(16.0 * math.cos(a), NY1 + 16.0 * math.sin(a), 3.6, 1.8, 8.0, math.cos(a), math.sin(a), depth=0.55, back=-0.4)
for k in range(6):
    a = math.radians(10 + 32 * k)
    ca, sa = math.cos(a), math.sin(a)
    K.turned_box('stone', 21.0 * ca, NY1 + 21.0 * sa, 3.2, 2.4, -0.2, 30.0, a)
    K.pinnacle(21.0 * ca, NY1 + 21.0 * sa, 30.0, 7.0, 1.6, shaft='stone', top='trim', crockets='trim')
    flyers(19.6 * ca, NY1 + 19.6 * sa, 8.0 * ca, NY1 + 8.0 * sa, 30.0)
for d in (26, 58, 90, 122, 154):
    a = math.radians(d)
    plate_window(8.0 * math.cos(a), NY1 + 8.0 * math.sin(a), 21.0, 3.0, 13.6, math.cos(a), math.sin(a), depth=0.65, back=-0.6)

# ================================================================== the west front
K.box('stone', -7.6, FY, 7.6, NY0 + 1.0, -0.2, 46.0)
K.prism_y('stone', FY, NY0 + 1.0, [(-7.6, 45.9), (7.6, 45.9), (0.0, 55.0)])
portal(0.0, FY, 0.0, 2.8, 10.0, 0.0, -1.0, orders=3, step=0.45)       # the Royal Portal
for sx in (-1.0, 1.0):
    portal(sx * 5.15, FY, 0.0, 2.1, 8.4, 0.0, -1.0, orders=3, step=0.45)
K.box('trim', -7.6, FY - 0.6, 7.6, FY, 11.7, 12.5)
for x, w, h in ((-4.6, 2.3, 7.6), (0.0, 2.7, 8.6), (4.6, 2.3, 7.6)):    # the three lancets
    lancet(x, FY, 13.4, w, h, 0.0, -1.0, depth=0.8, orders=2, t=0.32)
rose_window('chWestRose', 0.0, FY, 30.0, 5.2, 0.0, -1.0)
K.box('trim', -7.6, FY - 0.6, 7.6, FY, 36.6, 37.2)                     # the gallery of kings
K.box('trim', -7.6, FY - 0.6, 7.6, FY, 40.3, 40.9)
for k in range(9):
    x = -6.4 + 1.6 * k
    rel('dark', x, FY, 0.0, -1.0, -0.2, 0.04, outline(1.05, 2.8, 'round'), 37.3)
    rel('trim', x, FY, 0.0, -1.0, -0.1, 0.45, band(1.45, 3.0, 1.05, 2.8, 'round'), 37.3)
    statue(x, FY - 0.25, 37.65, 2.0, -math.pi / 2)
K.box('trim', -7.6, FY - 0.5, 7.6, FY, 45.3, 46.0)
for s_ in (-1.0, 1.0):                                                # the gable's raking copings, crockets and finial
    rel('trim', 0.0, FY, 0.0, -1.0, -0.3, 0.35, [(s_ * 8.1, 45.9), (s_ * 7.4, 45.9), (0.0, 54.7), (0.0, 55.6)])
    for f in (0.15, 0.32, 0.49, 0.66, 0.83):
        K.blob('trim', s_ * 7.8 * (1.0 - f), FY - 0.3, 46.2 + 9.0 * f + 0.2, 0.36)
K.blob('trim', 0.0, FY - 0.2, 56.2, 0.55, 1.8)
rel('dark', 0.0, FY, 0.0, -1.0, -0.2, 0.04, outline(1.6, 3.6), 47.4)
rel('trim', 0.0, FY, 0.0, -1.0, -0.15, 0.4, band(2.2, 3.9, 1.6, 3.6), 47.4)
statue(0.0, FY - 0.3, 47.9, 2.6, -math.pi / 2)

# ------------------------------------------------------------------ the two towers
for sx in (-1.0, 1.0):
    tx, ty = sx * 15.6, FY + TW / 2
    role = 'old' if sx > 0 else 'stone'
    SQ = [(tx - TW / 2, FY), (tx + TW / 2, FY), (tx + TW / 2, FY + TW), (tx - TW / 2, FY + TW)]
    K.box(role, tx - TW / 2, FY, tx + TW / 2, FY + TW, -0.2, 46.0)
    for z in (14.0, 28.0):
        K.band('trim', SQ, z - 0.2, z + 0.25, 0.35)
    K.band('trim', SQ, 45.2, 46.0, 0.6)
    for u in (-6.8, 6.8):
        K.buttress(tx + u, FY, 0.0, -1.0, 2.6, 2.6, 42.0, steps=3, role=role)
    for yy in (FY + 1.4, FY + TW - 1.4):
        K.buttress(tx + sx * TW / 2, yy, sx, 0.0, 2.6, 2.6, 42.0, steps=3, role=role)
    for px, py, nx, ny in ((tx, FY, 0.0, -1.0), (tx + sx * TW / 2, ty, sx, 0.0)):
        lancet(px, py, 16.0, 1.6, 7.5, nx, ny, depth=0.65)
        for u in (-3.0, 3.0):                                         # the belfry's louvred openings
            bx, by = px - ny * u, py + nx * u
            lancet(bx, by, 30.5, 2.4, 11.5, nx, ny, depth=0.85, orders=2, fill='dark')
            zz = 1.0
            while zz < 11.5 - rise_of(2.4, 'pointed') - 0.2:
                rel('louvre', bx, by, nx, ny, -0.1, 0.22, [(-1.2, zz), (1.2, zz), (1.2, zz + 0.16), (-1.2, zz + 0.16)], 30.5)
                zz += 0.75

# the south spire: a plain octagon of stone, its arris rolls and bands, its corner turrets and lucarnes
tx, ty = 15.6, FY + TW / 2
SPROF = [(7.4, 0.0), (7.1, 4.0), (5.4, 20.0), (3.0, 38.0), (0.9, 54.0), (0.0, 58.0)]
angs = oct_spire('old', tx, ty, 46.0, SPROF)
for a in angs:
    for (ra, za), (rb, zb) in zip(SPROF[:-2], SPROF[1:-1]):
        bar(f'chSouthArris{a:.2f}{za:.0f}', OLD, PL.p(tx + (ra + 0.05) * math.cos(a), ty + (ra + 0.05) * math.sin(a), 46.0 + za),
            PL.p(tx + (rb + 0.05) * math.cos(a), ty + (rb + 0.05) * math.sin(a), 46.0 + zb), 0.45 * S)
for zr in (12.0, 30.0, 45.0):
    r = r_at(SPROF, zr) + 0.25
    K.solid('trim', oct_pts(tx, ty, r), 46.0 + zr - 0.25, 46.0 + zr + 0.25)
for j in range(4):
    a = math.pi / 4 + j * math.pi / 2
    x, y = tx + 6.4 * math.cos(a), ty + 6.4 * math.sin(a)
    K.solid('old', oct_pts(x, y, 1.45), 45.8, 54.0)
    K.solid('trim', oct_pts(x, y, 1.65), 53.8, 54.3)
    lathe(f'chSouthTurretTop{j}', OLD, [(1.5 * S, 0.0), (0.0, 7.0 * S)], PL.p(x, y, 54.3), segs=8)
    for f in (0.25, 0.5, 0.75):
        for b in range(4):
            bb = b * math.pi / 2 + math.pi / 8
            K.blob('old', x + 1.5 * (1 - f) * math.cos(bb), y + 1.5 * (1 - f) * math.sin(bb), 54.3 + 7.0 * f, 0.22)
for j in range(4):
    a = j * math.pi / 2
    ap = r_at(SPROF, 2.0) * math.cos(math.pi / 8)
    K.dormer(tx + ap * math.cos(a), ty + ap * math.sin(a), 48.0, 3.2, 7.5, math.cos(a), math.sin(a), wall='old', roof='old', glass='dark', out=1.4)
    b = math.pi / 4 + a
    ap = r_at(SPROF, 20.0) * math.cos(math.pi / 8)
    K.dormer(tx + ap * math.cos(b), ty + ap * math.sin(b), 66.0, 1.2, 2.8, math.cos(b), math.sin(b), wall='old', roof='old', glass='dark', out=0.9)
lathe('chSouthBall', M['iron'], [(0.0, 0.0), (0.45 * S, 0.22 * S), (0.45 * S, 0.62 * S), (0.0, 0.9 * S)], PL.p(tx, ty, 103.8), segs=12, smooth=True)
cylinder('chSouthCross', M['iron'], 0.1 * S, 3.0 * S, PL.p(tx, ty, 104.4), segs=6)
bar('chSouthCrossBar', M['iron'], PL.p(tx - 0.8, ty, 106.6), PL.p(tx + 0.8, ty, 106.6), 0.18 * S)

# the north spire: two Flamboyant lanterns ringed by pinnacles and galleries, then the openwork spire
tx, ty = -15.6, FY + TW / 2
K.parapet([(tx - 7.6, FY + 0.4), (tx + 7.6, FY + 0.4), (tx + 7.6, FY + TW - 0.4), (tx - 7.6, FY + TW - 0.4)], 46.0, closed=True, h=1.1, spacing=0.9, role='trim')
for u, v in ((-7.1, -7.1), (7.1, -7.1), (7.1, 7.1), (-7.1, 7.1)):
    K.pinnacle(tx + u, ty + v, 46.0, 10.0, 1.5, shaft='lace', top='lace', crockets='lace')
for z0, z1, r, rp, hp, wo, ho in ((46.2, 59.5, 6.2, 7.0, 16.0, 1.9, 8.4), (59.7, 71.3, 4.8, 5.6, 13.0, 1.5, 7.0)):
    K.solid('lace', oct_pts(tx, ty, r), z0, z1)
    ap = r * math.cos(math.pi / 8)
    for k in range(8):
        a = k * math.pi / 4
        ca, sa = math.cos(a), math.sin(a)
        lancet(tx + ap * ca, ty + ap * sa, z0 + 1.6, wo, ho, ca, sa, depth=0.6, orders=2, fill='dark', t=0.28, hood=False)
        gablet(tx + ap * ca, ty + ap * sa, ca, sa, wo / 2 + 0.75, z1 - 2.4, 3.4, out=0.5, role='lace')
        b = a + math.pi / 8
        K.pinnacle(tx + rp * math.cos(b), ty + rp * math.sin(b), z0, hp, 0.9 if r > 5 else 0.75, shaft='lace', top='lace', crockets='lace')
    K.solid('trim', oct_pts(tx, ty, r + 0.8), z1 - 0.1, z1 + 0.25)
    K.parapet(oct_pts(tx, ty, r + 0.5), z1 + 0.25, closed=True, h=1.0, spacing=0.8, role='trim')
NPROF = [(4.6, 0.0), (3.6, 12.0), (2.2, 25.0), (0.8, 37.0), (0.0, 41.0)]
Z0N = 71.6
angs = oct_spire('lace', tx, ty, Z0N, NPROF)
for k, a in enumerate(angs):
    b = angs[(k + 1) % 8]
    for zr in (2.5, 8.5, 14.5, 20.5, 26.5):
        pa = Vector((tx + r_at(NPROF, zr) * math.cos(a), ty + r_at(NPROF, zr) * math.sin(a), Z0N + zr))
        pb = Vector((tx + r_at(NPROF, zr) * math.cos(b), ty + r_at(NPROF, zr) * math.sin(b), Z0N + zr))
        qa = Vector((tx + r_at(NPROF, zr + 1.0) * math.cos(a), ty + r_at(NPROF, zr + 1.0) * math.sin(a), Z0N + zr + 1.0))
        qb = Vector((tx + r_at(NPROF, zr + 1.0) * math.cos(b), ty + r_at(NPROF, zr + 1.0) * math.sin(b), Z0N + zr + 1.0))
        m = (pa + pb) / 2
        tan = (pb - pa).normalized()
        upf = ((qa + qb) / 2 - m).normalized()
        nrm = tan.cross(upf)
        if nrm.dot(Vector((m.x - tx, m.y - ty, 0.0))) < 0:
            nrm = -nrm
        fw = (pb - pa).length
        ow = fw * 0.42
        oh = min(4.6, ow * 2.6)
        plate('dark', m, tan, upf, nrm, outline(ow, oh), -0.1, 0.06)
        plate('trim', m, tan, upf, nrm, band(ow + 0.36, oh + 0.18, ow, oh), -0.1, 0.24)
    zr = 1.5
    while zr < 38.0:
        rr = r_at(NPROF, zr) + 0.15
        K.blob('lace', tx + rr * math.cos(a), ty + rr * math.sin(a), Z0N + zr, 0.42 * (1.0 - zr / 48.0), 0.8)
        zr += 2.3
for zr in (11.0, 23.0):
    K.solid('trim', oct_pts(tx, ty, r_at(NPROF, zr) + 0.25), Z0N + zr - 0.25, Z0N + zr + 0.25)
lathe('chNorthBall', M['iron'], [(0.0, 0.0), (0.4 * S, 0.2 * S), (0.4 * S, 0.55 * S), (0.0, 0.8 * S)], PL.p(tx, ty, Z0N + 40.8), segs=12, smooth=True)
cylinder('chNorthCross', M['iron'], 0.1 * S, 3.0 * S, PL.p(tx, ty, Z0N + 41.4), segs=6)
bar('chNorthCrossBar', M['iron'], PL.p(tx - 0.8, ty, Z0N + 43.6), PL.p(tx + 0.8, ty, Z0N + 43.6), 0.18 * S)

finish('chSeams', SEAMS, SEAMM, smooth_sides=False)
K.build({'stone': STONE, 'old': OLD, 'lace': LACE, 'trim': TRIM, 'statue': STATUE, 'copper': COPPER, 'iron': M['iron'], 'glass': GLASS,
         'dark': DARK, 'shade': DARK, 'recess': DARK, 'door': M['door'], 'louvre': LOUVRE, 'stoneface': STONE}, 'ch')

# ================================================================== the old town round the close
KH = Kit(PL)
HWALLS = ['#e8dcc4', '#ddcba8', '#efe6d4', '#d8c4a6', '#e6d3b8', '#d9cfc0']
CAM = (math.sin(math.radians(18.0)), -math.cos(math.radians(18.0)))  # toward the camera, in the plan


def town_house(cx, cy, t, w, d, h, k):
    """A house of the old town, its long faces on the street and the close: windows in frames with sills and bars,
    shutters on some, timber framing on others, a door, a cornice, its roof of tiles or slates in courses, a dormer
    and a chimney."""
    ux, uy, vx, vy = -math.sin(t), math.cos(t), math.cos(t), math.sin(t)

    def at(u, v):
        return (cx + u * ux + v * vx, cy + u * uy + v * vy)
    timber = k % 4 == 1
    wall = 'tw' if timber else f'w{k % len(HWALLS)}'
    out = [at(-w / 2, -d / 2), at(w / 2, -d / 2), at(w / 2, d / 2), at(-w / 2, d / 2)]
    KH.solid(wall, out, -0.2, h)
    KH.band('htrim', out, -0.2, 0.55, 0.1)
    KH.band('htrim', out, h - 0.4, h, 0.28)
    floors = max(2, int((h - 0.6) / 3.1))
    n = max(2, int(w / 2.7))
    roof = 'slate' if (k // 2) % 2 else 'tile'
    rise = d * (0.55 if roof == 'slate' else 0.42)
    for side in (-1.0, 1.0):
        fx, fy = side * vx, side * vy
        if fx * CAM[0] + fy * CAM[1] < -0.25:
            continue
        for f in range(floors):
            zf = 0.9 + f * 3.1
            for j in range(n):
                px, py = at(-w / 2 + w * (j + 0.5) / n, side * d / 2)
                if f == 0 and j == n // 2:
                    KH.opening('door', px, py, 0.0, 1.1, 2.3, fx, fy, 'rect', 0.3)
                    KH.relief('htrim', px, py, fx, fy, -0.1, 0.28, [(-0.8, 2.3), (0.8, 2.3), (0.8, 2.6), (-0.8, 2.6)])
                    continue
                KH.window(px, py, zf, 1.0, 1.55, fx, fy, frame='htrim', glass='hglass', depth=0.24)
                if k % 3 == 2 and not timber:
                    for s_ in (-1.0, 1.0):
                        KH.opening('shut', px - fy * s_ * 0.85, py + fx * s_ * 0.85, zf - 0.05, 0.55, 1.65, fx, fy, 'rect', 0.27)
        if timber:                                                    # the framing of the upper floors
            mx, my = at(0.0, side * d / 2)
            for j in range(n + 1):
                px, py = at(-w / 2 + 0.15 + (w - 0.3) * j / n, side * d / 2)
                KH.relief('timber', px, py, fx, fy, -0.05, 0.14, [(-0.14, 3.0), (0.14, 3.0), (0.14, h - 0.4), (-0.14, h - 0.4)])
            for f in range(1, floors):
                for zz in (0.9 + f * 3.1 - 0.95, 0.9 + f * 3.1 - 0.25):
                    KH.relief('timber', mx, my, fx, fy, -0.05, 0.14, [(-w / 2, zz), (w / 2, zz), (w / 2, zz + 0.22), (-w / 2, zz + 0.22)])
                zb = 0.9 + f * 3.1 - 0.03
                for j in (0, n):
                    px, py = at(-w / 2 + 0.15 + (w - 0.3) * j / n, side * d / 2)
                    s_ = 1.0 if j == 0 else -1.0
                    KH.relief('timber', px, py, fx, fy, -0.05, 0.13, [(-s_ * 0.1, zb), (-s_ * 0.38, zb), (-s_ * 0.95, zb + 1.7), (-s_ * 0.67, zb + 1.7)])
        if k % 2 == 0:                                                # a dormer on the roof this side
            vd = d / 2 - 1.6
            zf_ = h - 0.05 + rise * (0.95 / (d / 2 + 0.45))
            KH.dormer(*at(-w * 0.2, side * vd), zf_ + 0.2, 1.1, 1.3, fx, fy, wall='htrim', roof=roof, glass='hglass', out=1.1)
    prof = coursed_profile(-d / 2 - 0.45, d / 2 + 0.45, h - 0.05, 0.0, h + rise, 8 if roof == 'slate' else 6, lip=0.13)
    bm = KH.bm(roof)
    add_prism(bm, [bm.verts.new(PL.p(*at(-w / 2 - 0.3, v), z)) for v, z in prof], [bm.verts.new(PL.p(*at(w / 2 + 0.3, v), z)) for v, z in prof])
    for s_ in (-1.0, 1.0):
        KH.relief(wall, *at(s_ * w / 2, 0.0), s_ * ux, s_ * uy, -0.4, 0.0, [(-d / 2, h - 0.05), (d / 2, h - 0.05), (0.0, h + rise - 0.15)])
    chx, chy = at(w / 2 - 1.1, 0.5)
    KH.turned_box('chim', chx, chy, 0.8, 0.7, h + rise * 0.6, h + rise + 1.3, t)
    KH.turned_box('htrim', chx, chy, 1.0, 0.9, h + rise + 1.15, h + rise + 1.4, t)
    for o in (-0.18, 0.18):
        KH.turned_box('pot', chx + vx * o, chy + vy * o, 0.22, 0.22, h + rise + 1.4, h + rise + 1.85, t)


def skip(x, y, inner):
    return (y < -55.0 and abs(x) < 46.0) or (inner and y > 44.0)


k = 0
for R_front, dmin, dmax, hmin, hmax, inner in ((59.5, 6.5, 7.5, 8.0, 11.5, True), (70.0, 7.5, 8.5, 9.0, 13.0, False)):
    s = rng.uniform(0.0, 4.0)
    circ = 2 * math.pi * R_front
    while s < circ - 6.0:
        w = rng.uniform(7.0, 9.5)
        t = (s + w / 2) / R_front
        d = rng.uniform(dmin, dmax)
        h = rng.uniform(hmin, hmax)
        cx, cy = (R_front + d / 2) * math.cos(t), -YO + (R_front + d / 2) * math.sin(t)
        if not skip(cx, cy, inner) and math.hypot(R_front + d + 0.5, w / 2 + 0.35) < PL.reach - 0.8:
            town_house(cx, cy, t, w, d, h, k)
            k += 1
        s += w + (rng.uniform(1.8, 2.6) if rng.random() < 0.18 else 0.0)
roles = {f'w{j}': cavity(material(f'chWall{j}', c, 0.85, vary=c, vary_scale=30, bump=0.06, bump_scale=200), 0.02, 0.5) for j, c in enumerate(HWALLS)}
roles.update({'tw': cavity(material('chTimberWall', '#ece3cf', 0.85, vary='#e4dac4', vary_scale=30), 0.02, 0.5),
              'timber': material('chTimber', '#4a3426', 0.8, vary='#55402f', vary_scale=40),
              'htrim': cavity(material('chHouseTrim', '#efe9dc', 0.7), 0.02, 0.5), 'hglass': material('chHouseGlass', '#3a4652', 0.25, coat=0.5),
              'door': M['door'], 'shut': material('chShutter', '#62808c', 0.7),
              'tile': cavity(material('chTile', '#9a5a40', 0.75, vary='#8a4f38', vary_scale=14), 0.02, 0.5),
              'slate': cavity(material('chSlate', '#5d6470', 0.6, vary='#555c68', vary_scale=14), 0.02, 0.5),
              'chim': cavity(material('chChimney', '#9a6a52', 0.85, vary='#8c5f49', vary_scale=40), 0.02, 0.5),
              'pot': material('chPot', '#b0683e', 0.7)})
KH.build(roles, 'chH')

# ================================================================== lawns along the nave, lime trees, people on the parvis
LAWN_R = 57.5
for sx in (-1.0, 1.0):
    for y0, y1 in ((-50.0, -8.0), (18.0, 46.0)):
        x0, x1 = sorted((sx * 26.0, sx * 52.0))
        pts = []
        for (ax, ay), (bx, by) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            for j in range(24):
                px, py = ax + (bx - ax) * j / 24, ay + (by - ay) * j / 24
                r = math.hypot(px, py + YO)
                if r > LAWN_R:
                    px, py = px * LAWN_R / r, -YO + (py + YO) * LAWN_R / r
                pts.append(PL.xy(px, py))
        slab(f'chLawn{sx:+.0f}{y0:.0f}', M['lawn'], pts, G - 0.002, G + 0.2 * S, margin=0.005)
for j, (x, y) in enumerate(((-46.0, -30.0), (-50.0, -12.0), (45.0, -31.0), (50.0, -14.0), (-40.0, 30.0), (40.0, 34.0), (-26.0, 56.0), (26.0, 56.0))):
    tx_, ty_ = PL.xy(x, y)
    wood(None, (tx_, ty_, 2.5 * S), kind='broadleaf', size=0.06, density=1.3, cap=2, seed=31 + 7 * j, colours=LIMES, edge=0.1, gaps=0.1)
K2 = Kit(PL)
K2.people([(rng.uniform(-30.0, 30.0), rng.uniform(-72.0, -62.0)) for _ in range(16)], PL.people_scale(1.3), seed=1730)
K2.build({}, 'chP')

R = Matrix.Rotation(math.radians(-18.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = R @ ob.matrix_world
render('chartres')
