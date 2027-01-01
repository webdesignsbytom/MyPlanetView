# Drottningholm Palace in the high-quality look (hq.py, parts.py), laid out in metres: Tessin's palace on
# Lovön seen from its Baroque garden. The long pale ochre front: the corps de logis of three storeys, the
# stair pavilion standing forward in its middle with four giant pilasters, its entablature and pediment
# with the royal cartouche, the arched garden door under a balcony and the flight of steps down to the
# terrace; the corner pavilions with their pilasters; the lower two-storey wings beyond. Every window and
# door is a real opening cut into the wall: the glass and the door leaves set back in their reveals,
# white sashes with glazing bars, stone surrounds, sills, keystones and cornice hoods standing proud;
# plinths, string courses, quoin pilasters and the main cornices. The copper-green bell roofs of the stair
# hall and the corner pavilions with their seams, hip rolls and oeil-de-boeuf dormers, each under an open
# lantern with arched openings, its cap and gilt ball; the dark slate roofs laid in courses, with real
# dormers and tall stuccoed chimneys. In front the garden: the gravel terrace, the two parterres de
# broderie of clipped box raised in scrolls and volutes on their gravel beds within grass borders and
# tiered yews, the Hercules fountain on the axis and two smaller fountains of the water parterre, and the
# avenues of clipped limes either side, their crowns grouped into rows. Behind the palace Lake Malaren with
# a jetty and a white steamboat. Visitors on the paths. The courtyards behind are left out.
# Run: blender -b --factory-startup -P drottningholm.py -- drottningholm-1024.png 1024 drottningholm.blend [samples]
import math, os, sys, random
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from parts import *

setup()
BEFORE = set(bpy.data.objects)
PL = Plan(0.0203, origin=(0.0, 5.0))           # x along the front, y back towards the lake; the garden at y < 0
S = PL.S
K = Kit(PL)
rng = random.Random(1662)
T = 0.75                                         # how deep every window and door sits in its wall

# ------------------------------------------------------------------ materials
WALL = cavity(material('dhWall', '#d9a957', 0.86, vary='#cf9d4c', vary_scale=1.0 / (3.0 * S), bump=0.08, bump_scale=1.0 / (0.12 * S)), 0.012, 0.5)
TRIM = cavity(material('dhTrim', '#efe8d7', 0.7, vary='#e3dbc7', vary_scale=1.0 / (2.0 * S), bump=0.06, bump_scale=1.0 / (0.1 * S)), 0.012, 0.55)
STONE = cavity(material('dhStone', '#aaa498', 0.85, vary='#999286', vary_scale=1.0 / (1.5 * S), bump=0.25, bump_scale=1.0 / (0.12 * S)), 0.012, 0.6)
GLASS = material('dhGlass', '#34475a', 0.35, vary='#3e5468', vary_scale=1.0 / (0.8 * S))
DOOR = material('dhDoor', '#5b3d27', 0.6, vary='#4d3320', vary_scale=1.0 / (0.3 * S))
SLATE = cavity(banded(material('dhSlate', '#3d434b', 0.55, vary='#353a41', vary_scale=1.0 / (2.5 * S), bump=0.15, bump_scale=1.0 / (0.2 * S)),
                      'Z', math.pi / (10.0 * 0.42 * S), strength=0.3), 0.012, 0.55)
COPPER = cavity(boarded(material('dhCopper', '#62a489', 0.5, vary='#72b299', vary_scale=1.0 / (3.0 * S), metallic=0.15), 0.85 * S, strength=0.3, gap=0.24),
                0.012, 0.6)
RIB = material('dhRib', '#4e8d73', 0.45, metallic=0.2)
GILT = material('dhGilt', '#e0ad45', 0.28, metallic=0.9)
SHADE = material('dhShade', '#3a342e', 0.9)
GRAVEL = material('dhGravel', '#e3d6b9', 0.92, vary='#d5c6a5', vary_scale=1.0 / (1.5 * S), bump=0.3, bump_scale=1.0 / (0.05 * S))
BOX = material('dhBox', '#2d6532', 0.85, vary='#357239', vary_scale=1.0 / (1.2 * S), bump=0.5, bump_scale=1.0 / (0.08 * S))
YEW = material('dhYew', '#24552b', 0.85, vary='#2c6232', vary_scale=1.0 / (0.8 * S), bump=0.5, bump_scale=1.0 / (0.08 * S))
LIME = material('dhLime', '#4f8e3b', 0.86, vary='#5c9b45', vary_scale=1.0 / (4.0 * S), bump=0.45, bump_scale=1.0 / (0.3 * S))
LAKE = material('dhLake', '#3b6f99', 0.4, vary='#457aa2', vary_scale=1.0 / (6.0 * S), bump=0.05, bump_scale=1.0 / (1.5 * S))
BASIN = material('dhBasin', '#3f7eab', 0.3, vary='#4a8bb5', vary_scale=1.0 / (2.0 * S))
JET = material('dhJet', '#eef5f8', 0.35)
WOOD = material('dhWood', '#7b5b3e', 0.8, vary='#6a4c33', vary_scale=1.0 / (0.6 * S))
HULL = material('dhHull', '#f2f0e9', 0.5)
NAVY = material('dhNavy', '#24344d', 0.6)
IRON = material('dhIron', '#2f3337', 0.5, metallic=0.5)


# ------------------------------------------------------------------ openings cut into walls
def quad(u0, z0, u1, z1):
    return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def moved(pts, du, dz):
    return [(u + du, z + dz) for u, z in pts]


def arch_top(w, h, shape, n=8):
    """An opening's head, w wide with its crown at h: the springing height and the points from the right
    springing over the crown to the left."""
    if shape == 'round':
        zs = h - w / 2
        return zs, [(w / 2 * math.cos(math.pi * k / (2 * n)), zs + w / 2 * math.sin(math.pi * k / (2 * n))) for k in range(2 * n + 1)]
    if shape == 'seg':
        rs = w * 0.2
        r = (w * w / 4 + rs * rs) / (2 * rs)
        a0 = math.asin(w / 2 / r)
        return h - rs, [(r * math.sin(a0 - 2 * a0 * k / (2 * n)), h - r + r * math.cos(a0 - 2 * a0 * k / (2 * n))) for k in range(2 * n + 1)]
    return h, [(w / 2, h), (-w / 2, h)]


def head_fills(w, h, shape):
    """The wall left in the corners of an arched opening's box, either side of its head."""
    if shape == 'rect':
        return []
    zs, pts = arch_top(w, h, shape)
    m = len(pts) // 2
    return [[(w / 2, h)] + pts[m::-1], [(-w / 2, h)] + pts[:m - 1:-1]]


def band(wo, ho, wi, hi, shape):
    """The band between two openings of one shape standing on the same sill: open at the foot."""
    po, pi = arch_top(wo, ho, shape)[1], arch_top(wi, hi, shape)[1]
    return [(-wo / 2, 0.0)] + po[::-1] + [(wo / 2, 0.0), (wi / 2, 0.0)] + pi + [(-wi / 2, 0.0)]


def wall(ax, ay, bx, by, z0, z1, holes=(), role='wall', t=T):
    """A wall's face from (ax, ay) to (bx, by), its outside to the right of that line, standing z0 to z1
    and t deep behind its face, with real openings through it: holes of (u along the wall, sill, width,
    height, shape). The wall is laid as the pieces between the openings, so each opening is a hole."""
    length = math.hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / length, (by - ay) / length
    nx, ny = dy, -dx
    boxes = [(u - w / 2, u + w / 2, zb, zb + h) for u, zb, w, h, shape in holes]
    cuts = sorted({0.0, length, *[b[0] for b in boxes], *[b[1] for b in boxes]})
    runs = []
    for ua, ub in zip(cuts, cuts[1:]):
        if ub - ua < 1e-3:
            continue
        mid = (ua + ub) / 2
        spans, z = [], z0
        for c0, c1 in sorted((b[2], b[3]) for b in boxes if b[0] < mid < b[1]):
            if c0 > z + 1e-3:
                spans.append((z, c0))
            z = max(z, c1)
        if z < z1 - 1e-3:
            spans.append((z, z1))
        if runs and runs[-1][2] == spans:
            runs[-1][1] = ub
        else:
            runs.append([ua, ub, spans])
    for ua, ub, spans in runs:
        for za, zb in spans:
            K.relief(role, ax, ay, nx, ny, -t - 0.1, 0.0, quad(ua, za, ub, zb))
    for u, zb, w, h, shape in holes:
        for poly in head_fills(w, h, shape):
            K.relief(role, ax, ay, nx, ny, -t - 0.1, 0.0, moved(poly, u, zb))
    return ax, ay, dx, dy, nx, ny


def dress(F, u, zb, w, h, shape='rect', hood=None, transoms=2, t=T, fill='glass', sw=0.3):
    """What an opening in a wall F (from wall()) shows: the glass (or a door's leaves) at the back of its
    reveal, the white sash with its glazing bars just in front of it, and on the face the stone surround,
    the sill and a hood: 'key' (a keystone), 'cornice' (a frieze and cornice) or 'pediment'."""
    ax, ay, dx, dy, nx, ny = F
    x, y = ax + dx * u, ay + dy * u
    K.opening(fill, x - nx * t, y - ny * t, zb, w, h, nx, ny, 'rect', 0.12)
    zs = arch_top(w, h, shape)[0]
    if fill == 'glass':
        d0, d1, fw = -t - 0.03, -t + 0.16, 0.15
        K.relief('trim', x, y, nx, ny, d0, d1, moved(band(w - 0.01, h - 0.005, w - 2 * fw, h - fw, shape), 0.0, zb))
        K.relief('trim', x, y, nx, ny, d0, d1, quad(-w / 2 + 0.005, zb, w / 2 - 0.005, zb + 0.2))
        K.relief('trim', x, y, nx, ny, d0, d1, quad(-0.08, zb, 0.08, zs))
        for k in range(1, transoms + 1):
            zt = zb + (zs - zb) * k / (transoms + 1)
            K.relief('trim', x, y, nx, ny, d0, d1, quad(-w / 2, zt - 0.07, w / 2, zt + 0.07))
        if shape != 'rect':
            K.relief('trim', x, y, nx, ny, d0, d1, quad(-w / 2, zs - 0.07, w / 2, zs + 0.07))
    K.relief('trim', x, y, nx, ny, -0.08, 0.17, moved(band(w + 2 * sw, h + sw, w + 0.05, h + 0.025, shape), 0.0, zb))
    if fill == 'glass':
        K.relief('trim', x, y, nx, ny, -0.15, 0.3, quad(-(w / 2 + sw + 0.15), zb - 0.26, w / 2 + sw + 0.15, zb + 0.05))
    top = zb + h + sw
    if hood == 'key':
        K.relief('trim', x, y, nx, ny, -0.08, 0.26, [(-0.2, zb + h - 0.15), (0.2, zb + h - 0.15), (0.3, top + 0.18), (-0.3, top + 0.18)])
    elif hood in ('cornice', 'pediment'):
        hw = w / 2 + sw
        K.relief('trim', x, y, nx, ny, -0.08, 0.12, quad(-hw, top - 0.02, hw, top + 0.3))
        K.relief('trim', x, y, nx, ny, -0.08, 0.38, quad(-hw - 0.25, top + 0.3, hw + 0.25, top + 0.55))
        if hood == 'pediment':
            K.relief('trim', x, y, nx, ny, -0.08, 0.34, [(-hw - 0.2, top + 0.54), (hw + 0.2, top + 0.54), (0.0, top + 0.54 + hw * 0.5)])


def windows_on(F, us, floors, w=1.6):
    """A wall F's windows: one column at each u, a window on each floor (sill, height, hood)."""
    for u in us:
        for zb, h, hood in floors:
            dress(F, u, zb, w, h, hood=hood)


def holes_for(us, floors, w=1.6):
    return [(u, zb, w, h, 'rect') for u in us for zb, h, hood in floors]


def corner(x, y, sx, sy, z0, z1, w=1.15, out=0.24):
    """A quoin pilaster wrapping a corner (sx, sy: the outward sides), its base and capital."""
    K.box('trim', x - sx * w, y - sy * w, x + sx * out, y + sy * out, z0, z1)
    K.box('trim', x - sx * (w + 0.12), y - sy * (w + 0.12), x + sx * (out + 0.14), y + sy * (out + 0.14), z1 - 0.5, z1)
    K.box('trim', x - sx * (w + 0.1), y - sy * (w + 0.1), x + sx * (out + 0.1), y + sy * (out + 0.1), z0, z0 + 0.5)


def lesene(F, u, z0, z1, w=1.0, out=0.24):
    ax, ay, dx, dy, nx, ny = F
    x, y = ax + dx * u, ay + dy * u
    K.relief('trim', x, y, nx, ny, -0.1, out, quad(-w / 2, z0, w / 2, z1))
    K.relief('trim', x, y, nx, ny, -0.1, out + 0.14, quad(-w / 2 - 0.12, z1 - 0.5, w / 2 + 0.12, z1))
    K.relief('trim', x, y, nx, ny, -0.1, out + 0.1, quad(-w / 2 - 0.1, z0, w / 2 + 0.1, z0 + 0.5))


def mouldings(outline, eave, courses, cornice_out=0.85):
    K.plinth('stone', outline, h=1.2, out=0.28)
    for zc in courses:
        K.string_course('trim', outline, zc, out=0.22, h=0.32)
    K.band('trim', outline, eave - 1.75, eave - 1.45, 0.14)                       # the architrave under the frieze
    K.cornice('trim', outline, eave, out=cornice_out, h=1.2)


# ------------------------------------------------------------------ roofs
def slate_hip(x0, y0, x1, y1, z0, rise, courses=10, lip=0.13, over=0.9, ridge_roll=True):
    """A hipped roof of slates over a rectangle, laid in courses, each course's foot standing out over the
    one below it so it casts its line, with lead rolls on its hips and ridge."""
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    m = min(xb - xa, yb - ya) / 2
    top = m - 0.06
    for i in range(courses):
        t0, t1 = i / courses, (i + 1) / courses
        da, db = top * t0 - (lip if i else 0.0), top * t1
        za, zb = z0 + rise * t0 - (0.05 if i else 0.0), z0 + rise * t1
        bm = K.bm('slate')
        lo = [bm.verts.new(PL.p(px, py, za)) for px, py in ((xa + da, ya + da), (xb - da, ya + da), (xb - da, yb - da), (xa + da, yb - da))]
        hi = [bm.verts.new(PL.p(px, py, zb)) for px, py in ((xa + db, ya + db), (xb - db, ya + db), (xb - db, yb - db), (xa + db, yb - db))]
        add_prism(bm, lo, hi)
    zt = z0 + rise
    corners = ((xa, ya, 1, 1), (xb, ya, -1, 1), (xb, yb, -1, -1), (xa, yb, 1, -1))
    for k, (cx, cy, sx, sy) in enumerate(corners):
        tube(f'dhHip{next(UID)}', RIB_SLATE, [PL.p(cx + sx * top * f, cy + sy * top * f, z0 + rise * f + 0.12) for f in (0.0, 0.5, 1.0)], 0.13 * S)
    if ridge_roll:
        if xb - xa >= yb - ya:
            tube(f'dhRidge{next(UID)}', RIB_SLATE, [PL.p(xa + top, (ya + yb) / 2, zt + 0.1), PL.p(xb - top, (ya + yb) / 2, zt + 0.1)], 0.16 * S)
        else:
            tube(f'dhRidge{next(UID)}', RIB_SLATE, [PL.p((xa + xb) / 2, ya + top, zt + 0.1), PL.p((xa + xb) / 2, yb - top, zt + 0.1)], 0.16 * S)


RIB_SLATE = material('dhLead', '#4c535b', 0.45, metallic=0.4)
UID = iter(range(100000))

BELL = [(0.0, 0.0), (0.06, 0.04), (0.11, 0.1), (0.14, 0.2), (0.16, 0.32), (0.2, 0.46), (0.27, 0.6), (0.37, 0.72), (0.5, 0.83), (0.64, 0.91),
        (0.77, 0.97), (0.86, 1.0)]


def bell_roof(name, cx, cy, hx, hy, z0, height, top_f=0.86, U=10):
    """A Swedish bell roof in copper over a rectangle hx by hy (half sizes) about (cx, cy): its four faces
    flaring at the eaves and rounding over at the top, each face its own sheet (hard hips), hip rolls,
    and a flat top for the lantern; an oblong one runs up to a short ridge."""
    m = min(hx, hy)
    rings = [(hx - f / 0.86 * top_f * m, hy - f / 0.86 * top_f * m, z0 + z * height) for f, z in BELL]
    bm = bmesh.new()
    for e in range(4):
        grid = []
        for rx, ry, z in rings:
            c = ((-rx, -ry), (rx, -ry), (rx, ry), (-rx, ry))
            (p0x, p0y), (p1x, p1y) = c[e], c[(e + 1) % 4]
            grid.append([bm.verts.new(PL.p(cx + p0x + (p1x - p0x) * j / U, cy + p0y + (p1y - p0y) * j / U, z)) for j in range(U + 1)])
        for a, b in zip(grid, grid[1:]):
            for j in range(U):
                bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    rx, ry, z = rings[-1]
    bm.faces.new([bm.verts.new(PL.p(cx + px, cy + py, z)) for px, py in ((-rx, -ry), (rx, -ry), (rx, ry), (-rx, ry))])
    rx, ry, z = rings[0]
    bm.faces.new([bm.verts.new(PL.p(cx + px, cy + py, z)) for px, py in ((-rx, ry), (rx, ry), (rx, -ry), (-rx, -ry))])
    finish(name, bm, COPPER, smooth_all=True)
    for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        tube(f'{name}Hip{k}', RIB, [PL.p(cx + sx * (rx_ + 0.06), cy + sy * (ry_ + 0.06), z_ + 0.06) for rx_, ry_, z_ in rings], 0.2 * S)
    tube(f'{name}Eave', RIB, [PL.p(cx + px, cy + py, z0 + 0.12) for px, py in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy), (-hx, -hy))], 0.17 * S)
    return rings


def bell_point(rings, e, u, k):
    """A point on a bell roof's face e (0 front, 1 right, 2 back, 3 left) at u (-1..1 along it) on ring k."""
    rx, ry, z = rings[k]
    return ((u * rx, -ry), (rx, u * ry), (-u * rx, ry), (-rx, -u * ry))[e] + (z,)


def lantern(name, cx, cy, z0, a, h, sides=8, cap_h=2.4):
    """An open lantern: a ring of walls with a real arched opening in each face, glazed, pilasters on its
    corners, its cornice, a little copper bell cap with ribs, and a gilt ball and spike."""
    r = a / math.cos(math.pi / sides)
    pts = [(cx + r * math.cos(2 * math.pi * (k + 0.5) / sides - math.pi / 2), cy + r * math.sin(2 * math.pi * (k + 0.5) / sides - math.pi / 2))
           for k in range(sides)]
    side = 2 * a * math.tan(math.pi / sides)
    ow = min(side * 0.55, 1.0)
    for k in range(sides):
        (ax, ay), (bx, by) = pts[k], pts[(k + 1) % sides]
        F = wall(ax, ay, bx, by, z0, z0 + h, [(side / 2, z0 + 0.45, ow, h * 0.62, 'round')], role='trim', t=0.32)
        dress(F, side / 2, z0 + 0.45, ow, h * 0.62, shape='round', t=0.32, transoms=1, sw=0.16)
    K.solid('trim', offset_outline(pts, -0.36), z0, z0 + h)
    for px, py in pts:
        K.box('trim', px - 0.22, py - 0.22, px + 0.22, py + 0.22, z0, z0 + h)
    K.band('trim', pts, z0 + h - 0.05, z0 + h + 0.35, 0.3)
    K.band('trim', pts, z0 - 0.3, z0 + 0.05, 0.18)
    rr = r + 0.25
    prof = [(rr, 0.0), (rr * 0.92, 0.18 * cap_h), (rr * 0.72, 0.42 * cap_h), (rr * 0.42, 0.7 * cap_h), (rr * 0.18, 0.9 * cap_h), (0.12, cap_h)]
    zc = z0 + h + 0.35
    lathe(name + 'Cap', COPPER, [(q * S, zz * S) for q, zz in prof], (0.0, 0.0, 0.0), segs=sides,
          matrix=Matrix.Translation(PL.p(cx, cy, zc)) @ Matrix.Rotation(math.pi / sides - math.pi / 2, 4, 'Z'))
    for k in range(sides):
        ang = 2 * math.pi * (k + 0.5) / sides - math.pi / 2
        tube(f'{name}Rib{k}', RIB, [PL.p(cx + (q + 0.08) * math.cos(ang), cy + (q + 0.08) * math.sin(ang), zc + zz) for q, zz in prof[:-1]], 0.09 * S)
    lathe(name + 'Ball', GILT, [(0.0, 0.0), (0.42 * S, 0.12 * S), (0.5 * S, 0.5 * S), (0.42 * S, 0.88 * S), (0.0, 1.0 * S)], PL.p(cx, cy, zc + cap_h - 0.05), segs=16, smooth=True)
    cylinder(name + 'Spike', GILT, 0.1 * S, 1.8 * S, PL.p(cx, cy, zc + cap_h + 0.9), segs=8, r2=0.02 * S)
    return zc + cap_h + 2.7


def chimney(x, y, z0, z1, w=1.5, d=2.4):
    K.box('wall', x - w / 2, y - d / 2, x + w / 2, y + d / 2, z0, z1)
    K.box('trim', x - w / 2 - 0.12, y - d / 2 - 0.12, x + w / 2 + 0.12, y + d / 2 + 0.12, z1 - 1.0, z1 - 0.75)
    K.box('trim', x - w / 2 - 0.2, y - d / 2 - 0.2, x + w / 2 + 0.2, y + d / 2 + 0.2, z1, z1 + 0.3)
    for s in (-1, 1):
        K.box('stone', x - 0.35, y + s * 0.55 - 0.35, x + 0.35, y + s * 0.55 + 0.35, z1 + 0.29, z1 + 0.75)
        K.box('dark', x - 0.2, y + s * 0.55 - 0.2, x + 0.2, y + s * 0.55 + 0.2, z1 + 0.5, z1 + 0.76)


def dormer(x, y, z_roof, slope, w=1.7, h=2.3):
    """A dormer on a roof's front slope (facing -y, rising `slope` metres a metre), its front at y: cheeks
    and front in stucco, a real window set back in it, a slated gable roof with a trim pediment edge, all
    running back until buried in the roof."""
    zb = z_roof - 0.4
    zt = zb + h
    depth = (zt + w * 0.55 + 0.4 - zb) / slope
    K.box('wall', x - w / 2 + 0.3, y + 0.3, x + w / 2 - 0.3, y + depth, zb, zt)
    F = wall(x - w / 2, y, x + w / 2, y, zb, zt, [(w / 2, zb + 0.55, 0.85, 1.35, 'round')], t=0.3)
    dress(F, w / 2, zb + 0.55, 0.85, 1.35, shape='round', t=0.3, transoms=1, sw=0.16)
    K.box('wall', x - w / 2, y + 0.4, x - w / 2 + 0.35, y + depth, zb, zt)
    K.box('wall', x + w / 2 - 0.35, y + 0.4, x + w / 2, y + depth, zb, zt)
    K.prism_y('slate', y - 0.25, y + depth, coursed_profile(x - w / 2 - 0.3, x + w / 2 + 0.3, zt - 0.05, x, zt + w * 0.55, 3, 0.1))
    K.relief('trim', x, y - 0.25, 0.0, -1.0, -0.05, 0.12, [(-w / 2 - 0.35, zt - 0.1), (w / 2 + 0.35, zt - 0.1), (0.0, zt + w * 0.55 + 0.12)])


# ------------------------------------------------------------------ the palace
EC, EP, EPR, EW = 16.0, 17.4, 16.8, 11.4                       # the eaves: corps de logis, corner pavilions, stair pavilion, wings
F3 = [(2.0, 2.8, 'key'), (6.6, 3.4, 'cornice'), (11.6, 2.3, None)]
F2 = [(2.0, 2.6, 'key'), (5.9, 2.6, 'cornice')]
CB = [14.2, 17.8, 21.4, 25.0, 28.6]                             # the corps de logis' window bays either side of the stair pavilion
PB = [35.5, 39.5, 43.5]
WB = [50.5, 54.0, 57.5, 61.0, 64.5]

# the corps de logis, x -32..32, y 0..21
K.box('wall', -32.0, T, 32.0, 21.0, -0.2, EC - 0.1)
us = sorted([32.0 + s * b for b in CB for s in (-1, 1)])
F = wall(-32.0, 0.0, 32.0, 0.0, -0.2, EC, holes_for(us, F3))
windows_on(F, us, F3)
mouldings([(-32.0, 0.0), (32.0, 0.0), (32.0, 21.0), (-32.0, 21.0)], EC, (5.75, 11.15))

# the stair pavilion standing forward, x -11..11, y -2.4..0, with its door, giant pilasters and pediment
K.box('wall', -11.0, -2.4 + T, 11.0, 0.6, -0.2, EPR - 0.1)
DOOR_W, DOOR_H = 2.5, 4.1
SB = [-7.0, 0.0, 7.0]
holes = [(11.0 + b, zb, 1.6, h, 'rect') for b in (-7.0, 7.0) for zb, h, hood in F3]
holes += [(11.0, 1.2, DOOR_W, DOOR_H, 'round'), (11.0, 6.35, 1.7, 3.65, 'rect'), (11.0, 11.6, 1.6, 2.3, 'rect')]
F = wall(-11.0, -2.4, 11.0, -2.4, -0.2, EPR, holes)
for b in (-7.0, 7.0):
    windows_on(F, [11.0 + b], F3)
dress(F, 11.0, 1.2, DOOR_W, DOOR_H, shape='round', hood='key', fill='door', sw=0.34)
dress(F, 11.0, 6.35, 1.7, 3.65, hood='pediment')
dress(F, 11.0, 11.6, 1.6, 2.3)
# the door's leaves with their panels, and the fanlight in its arch
for s in (-1, 1):
    for z0_, z1_ in ((1.55, 2.7), (2.95, 3.85)):
        K.relief('door', s * DOOR_W / 4, -2.4 + T - 0.06, 0.0, -1.0, 0.0, 0.1, quad(-DOOR_W / 4 + 0.18, z0_, DOOR_W / 4 - 0.18, z1_))
K.relief('trim', 0.0, -2.4 + T - 0.06, 0.0, -1.0, 0.0, 0.12, quad(-0.05, 1.2, 0.05, 4.05))
K.relief('glass', 0.0, -2.4 + T - 0.07, 0.0, -1.0, 0.0, 0.11, [(u, z + 1.2) for u, z in arch_top(DOOR_W - 0.3, DOOR_H - 0.15, 'round')[1]])
K.relief('trim', 0.0, -2.4 + T - 0.06, 0.0, -1.0, 0.0, 0.16, quad(-DOOR_W / 2, 4.05 - 0.07, DOOR_W / 2, 4.05 + 0.07))
for k in range(1, 4):
    a = math.pi * k / 4
    K.relief('trim', 0.0, -2.4 + T - 0.06, 0.0, -1.0, 0.0, 0.16,
             [(0.05 * math.sin(a), 4.05 - 0.05 * math.cos(a)), (-0.05 * math.sin(a), 4.05 + 0.05 * math.cos(a)),
              (-0.05 * math.sin(a) + 1.1 * math.cos(a), 4.05 + 0.05 * math.cos(a) + 1.1 * math.sin(a)),
              (0.05 * math.sin(a) + 1.1 * math.cos(a), 4.05 - 0.05 * math.cos(a) + 1.1 * math.sin(a))])
# the door's pilasters and entablature, and the balcony over it
for s in (-1, 1):
    K.relief('trim', s * 2.25, -2.4, 0.0, -1.0, -0.1, 0.42, quad(-0.32, 1.2, 0.32, 5.25))
    K.relief('trim', s * 2.25, -2.4, 0.0, -1.0, -0.1, 0.52, quad(-0.42, 4.95, 0.42, 5.25))
K.relief('trim', 0.0, -2.4, 0.0, -1.0, -0.1, 0.55, quad(-2.75, 5.25, 2.75, 5.6))
K.relief('trim', 0.0, -2.4, 0.0, -1.0, -0.1, 1.45, quad(-2.4, 6.05, 2.4, 6.35))
for s in (-1, 1):
    K.side_prism('trim', s * 1.9, -2.4, 0.0, -1.0, 0.35, [(-0.1, 6.06), (1.3, 6.06), (0.2, 5.6), (-0.1, 5.6)])
K.parapet([(-2.25, -3.7), (2.25, -3.7)], 6.34, h=1.0, spacing=0.45)
K.parapet([(-2.25, -3.7), (-2.25, -2.45)], 6.34, h=1.0, spacing=0.45)
K.parapet([(2.25, -3.7), (2.25, -2.45)], 6.34, h=1.0, spacing=0.45)
# the giant order: corner pilasters wrapping the pavilion's corners, two between its bays
for s in (-1, 1):
    K.box('trim', s * 11.0 - s * 1.3, -2.4 - 0.32, s * 11.0 + s * 0.24, -2.4 + 1.25, 1.2, EPR - 1.75)
    K.box('trim', s * 11.0 - s * 1.42, -2.4 - 0.48, s * 11.0 + s * 0.38, -2.4 + 1.25, EPR - 2.45, EPR - 1.75)
    K.box('trim', s * 11.0 - s * 1.4, -2.4 - 0.44, s * 11.0 + s * 0.34, -2.4 + 1.25, 1.2, 1.75)
    K.relief('trim', s * 3.55, -2.4, 0.0, -1.0, -0.1, 0.32, quad(-0.65, 1.2, 0.65, EPR - 1.75))
    K.relief('trim', s * 3.55, -2.4, 0.0, -1.0, -0.1, 0.48, quad(-0.8, EPR - 2.45, 0.8, EPR - 1.75))
    K.relief('trim', s * 3.55, -2.4, 0.0, -1.0, -0.1, 0.44, quad(-0.78, 1.2, 0.78, 1.75))
    for zv in (EPR - 2.15,):
        K.blob('trim', s * 3.55 - 0.62, -2.4 - 0.45, zv, 0.24)
        K.blob('trim', s * 3.55 + 0.62, -2.4 - 0.45, zv, 0.24)
mouldings([(-11.0, -2.4), (11.0, -2.4), (11.0, 0.6), (-11.0, 0.6)], EPR, (5.75, 11.15), cornice_out=0.95)
# the pediment, its tympanum with the crowned cartouche, and the slated roof behind it
K.pediment(-11.0, -2.4, 11.0, -2.4, EPR, 3.4, out=0.75)
K.prism_y('slate', -2.3, 1.6, coursed_profile(-11.5, 11.5, EPR - 0.05, 0.0, EPR + 3.55, 5, 0.14))
oval = [(1.5 * math.cos(2 * math.pi * k / 24), EPR + 1.55 + 0.95 * math.sin(2 * math.pi * k / 24)) for k in range(24)]
K.relief('trim', 0.0, -2.4, 0.0, -1.0, 0.3, 0.72, oval)
K.relief('gold', 0.0, -2.4, 0.0, -1.0, 0.3, 0.8, [(u * 0.62, (z - EPR - 1.55) * 0.62 + EPR + 1.55) for u, z in oval])
for k, u in enumerate((-0.5, 0.0, 0.5)):
    K.blob('gold', u, -3.18, EPR + 2.75 + (0.18 if k == 1 else 0.0), 0.28)
# the steps down to the terrace between their cheek walls
for k in range(5):
    K.box('stone', -4.2, -2.4 - (5 - k) * 0.85, 4.2, -2.3, -0.1, 0.24 * (k + 1))
for s in (-1, 1):
    K.side_prism('stone', s * 4.55, -2.4, 0.0, -1.0, 0.7, [(-0.1, -0.1), (4.45, -0.1), (4.45, 0.75), (0.0, 1.85), (-0.1, 1.85)])
    K.box('trim', s * 4.55 - 0.45, -6.95, s * 4.55 + 0.45, -6.05, 0.7, 1.0)
    lathe(f'urn{s}', TRIM, [(0.0, 0.0), (0.28 * S, 0.0), (0.2 * S, 0.15 * S), (0.42 * S, 0.45 * S), (0.36 * S, 0.8 * S), (0.18 * S, 0.95 * S), (0.0, 1.05 * S)],
          PL.p(s * 4.55, -6.5, 1.0), segs=14, smooth=True)

# the stair hall's attic and its great bell roof with oeil-de-boeuf dormers and the lantern
K.box('wall', -10.5, 0.7, 10.5, 20.3, EC - 1.0, 17.7)
K.band('trim', [(-10.5, 0.7), (10.5, 0.7), (10.5, 20.3), (-10.5, 20.3)], 17.3, 17.7, 0.35)
CR = bell_roof('dhStairBell', 0.0, 10.5, 11.2, 10.5, 17.6, 10.8)
K.box('copper', -2.0, 10.5 - 1.9, 2.0, 10.5 + 1.9, 17.6 + 10.8 - 0.7, 17.6 + 10.8 + 0.1)
lantern('dhStairLantern', 0.0, 10.5, 17.6 + 10.8 + 0.1, 1.55, 3.6, sides=8, cap_h=2.6)
for e, u in ((0, -0.55), (0, 0.55), (3, 0.0)):
    k = 3
    px, py, pz = bell_point(CR, e, u, k)
    nx, ny = ((0.0, -1.0), (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0))[e]
    x0, y0 = px - nx * 0.9, py + 10.5 - ny * 0.9
    K.side_prism('copper', x0, y0, nx, ny, 1.5, [(-0.4, pz - 0.6), (0.92, pz - 0.6), (0.92, pz + 1.4), (-0.4, pz + 1.8)])
    F = wall(x0 + nx * 1.25 + ny * 0.8, y0 + ny * 1.25 - nx * 0.8, x0 + nx * 1.25 - ny * 0.8, y0 + ny * 1.25 + nx * 0.8, pz - 0.6, pz + 1.4,
             [(0.8, pz - 0.35, 0.9, 1.2, 'round')], role='trim', t=0.3)
    dress(F, 0.8, pz - 0.35, 0.9, 1.2, shape='round', t=0.3, transoms=0, sw=0.14)
    K.side_prism('copper', x0, y0, nx, ny, 1.9, [(-0.4, pz + 1.35), (1.55, pz + 1.35), (1.4, pz + 1.75), (-0.4, pz + 2.3)])

# the corner pavilions, x 32..47 either side, y -3..21, under their bell roofs
for s in (-1, 1):
    x0, x1 = sorted((s * 32.0, s * 47.0))
    xo = x0 if s < 0 else x1                                     # the outer side
    xi = x1 if s < 0 else x0                                     # the inner side
    K.box('wall', x0 + (T if s < 0 else 0.0), -3.0 + T, x1, 21.0, -0.2, EP - 0.1)
    us = sorted(s * p - x0 for p in PB)
    F = wall(x0, -3.0, x1, -3.0, -0.2, EP, holes_for(us, F3))
    windows_on(F, us, F3)
    for b in (37.5, 41.5):
        lesene(F, s * b - x0, 1.2, EP - 1.75)
    if s < 0:
        K.box('wall', -47.0, 2.0, -47.0 + T + 0.12, 21.0, -0.2, EP - 0.1)
        F = wall(-47.0, 2.0, -47.0, -3.0, -0.2, EP, holes_for([2.5], F3))
        windows_on(F, [2.5], F3)
    corner(xo, -3.0, s, -1, 1.2, EP - 1.75)
    corner(xi, -3.0, -s, -1, 1.2, EP - 1.75)
    mouldings([(x0, -3.0), (x1, -3.0), (x1, 21.0), (x0, 21.0)], EP, (5.75, 11.15))
    pr = bell_roof(f'dhPavBell{s}', s * 39.5, 9.0, 8.2, 12.7, EP - 0.05, 9.6, top_f=0.97)
    zr = EP - 0.05 + 9.6
    K.box('copper', s * 39.5 - 0.5, 9.0 - 5.4, s * 39.5 + 0.5, 9.0 + 5.4, zr - 0.6, zr + 0.25)
    tube(f'dhPavRidge{s}', RIB, [PL.p(s * 39.5, 9.0 - 5.6, zr + 0.25), PL.p(s * 39.5, 9.0 + 5.6, zr + 0.25)], 0.22 * S)
    K.box('copper', s * 39.5 - 1.6, 9.0 - 1.6, s * 39.5 + 1.6, 9.0 + 1.6, zr - 1.2, zr + 0.3)
    lantern(f'dhPavLantern{s}', s * 39.5, 9.0, zr + 0.3, 1.25, 2.9, sides=8, cap_h=2.1)
    for u in (-0.42, 0.42):
        px, py, pz = bell_point(pr, 0, u, 4)
        x0d, y0d = s * 39.5 + px, 9.0 + py + 0.9                        # a point 0.9 inside the bell's front face
        K.side_prism('copper', x0d, y0d, 0.0, -1.0, 1.3, [(-0.4, pz - 0.55), (0.85, pz - 0.55), (0.85, pz + 1.2), (-0.4, pz + 1.6)])
        F = wall(x0d - 0.7, y0d - 1.15, x0d + 0.7, y0d - 1.15, pz - 0.55, pz + 1.2, [(0.7, pz - 0.3, 0.75, 1.05, 'round')], role='trim', t=0.28)
        dress(F, 0.7, pz - 0.3, 0.75, 1.05, shape='round', t=0.28, transoms=0, sw=0.12)
        K.side_prism('copper', x0d, y0d, 0.0, -1.0, 1.7, [(-0.4, pz + 1.15), (1.45, pz + 1.15), (1.3, pz + 1.5), (-0.4, pz + 2.0)])

# the wings, x 47..67 either side, y 2..19, two storeys under slated hipped roofs
for s in (-1, 1):
    x0, x1 = sorted((s * 47.0, s * 67.0))
    xo = x0 if s < 0 else x1
    K.box('wall', x0 + (T if s < 0 else 0.0), 2.0 + T, x1, 19.0, -0.2, EW - 0.1)
    us = sorted(s * b - x0 for b in WB)
    F = wall(x0, 2.0, x1, 2.0, -0.2, EW, holes_for(us, F2))
    windows_on(F, us, F2)
    if s < 0:
        ys = [5.5, 9.0, 12.5, 16.0]
        F = wall(-67.0, 19.0, -67.0, 2.0, -0.2, EW, holes_for([19.0 - y for y in ys], F2))
        windows_on(F, [19.0 - y for y in ys], F2)
        corner(-67.0, 19.0, -1, 1, 1.2, EW - 1.75)
    corner(xo, 2.0, s, -1, 1.2, EW - 1.75)
    mouldings([(x0, 2.0), (x1, 2.0), (x1, 19.0), (x0, 19.0)], EW, (5.3,))
    slate_hip(x0 + (0.0 if s < 0 else -1.0), 2.0, x1 + (1.0 if s < 0 else 0.0), 19.0, EW - 0.05, 6.4, courses=8)
    chimney(s * 57.0, 10.5, 13.5, 19.6)
    for b in (50.5, 57.5, 64.5):
        dormer(s * b, 3.9, EW - 0.05 + (3.9 - 1.1) * 6.4 / 9.34 + 0.4, 6.4 / 9.34)

# the corps de logis' roof, its dormers and chimneys
slate_hip(-32.0, 0.0, 32.0, 21.0, EC - 0.05, 9.0, courses=10)
for b in (17.8, 25.0):
    for s in (-1, 1):
        dormer(s * b, 2.4, EC - 0.05 + (2.4 + 0.9) * 9.0 / 11.34 + 0.4, 9.0 / 11.34)
for b in (16.2, 28.0):
    for s in (-1, 1):
        for yc in (8.3, 12.7):
            chimney(s * b, yc, 20.0, 27.2, w=1.3, d=1.9)

# ------------------------------------------------------------------ the ground: Lake Malaren behind, the gravel of the garden in front
SL = [0]


def gravel(name, pts, mat=GRAVEL):
    SL[0] += 1
    return slab(name, mat, [PL.xy(x, y) for x, y in pts], G - 0.002, G + 0.0005 + 0.00018 * SL[0], margin=0.03)


SHORE = 31.0
slab('lake', LAKE, [PL.xy(x, y) for x, y in ((-120.0, SHORE), (120.0, SHORE), (120.0, 140.0), (-120.0, 140.0))], G - 0.004, G + 0.0004, margin=0.02)
slab('quay', STONE, [PL.xy(x, y) for x, y in ((-120.0, SHORE - 0.8), (120.0, SHORE - 0.8), (120.0, SHORE + 0.5), (-120.0, SHORE + 0.5))], G - 0.003, G + 0.0042, margin=0.03)
gravel('backDrive', ((-120.0, 19.5), (120.0, 19.5), (120.0, SHORE - 0.8), (-120.0, SHORE - 0.8)))
gravel('terrace', ((-120.0, -10.0), (120.0, -10.0), (120.0, 2.5), (-120.0, 2.5)))
gravel('axis', ((-5.0, -44.0), (5.0, -44.0), (5.0, -10.0), (-5.0, -10.0)))
gravel('cross', ((-36.0, -47.5), (36.0, -47.5), (36.0, -44.0), (-36.0, -44.0)))
gravel('axisFront', ((-5.0, -120.0), (5.0, -120.0), (5.0, -47.5), (-5.0, -47.5)))
for s in (-1, 1):
    gravel(f'side{s}', ((s * 31.0, -47.5), (s * 36.0, -47.5), (s * 36.0, -10.0), (s * 31.0, -10.0)))
    for xa, xb in ((38.5, 43.5), (50.5, 55.5)):
        gravel(f'alley{s}{xa}', ((s * xa, -120.0), (s * xb, -120.0), (s * xb, -10.0), (s * xa, -10.0)))
FY = -54.0
gravel('plaza', [(9.0 * math.cos(2 * math.pi * k / 64), FY + 9.0 * math.sin(2 * math.pi * k / 64)) for k in range(64)])

# ------------------------------------------------------------------ the parterres de broderie
HU, HV = 11.5, 14.5                                   # each embroidered field's half sizes
PY = -28.0


def scroll(x, y, h, length, k0, k1, p=3.0, sign=1, step=0.25):
    """A scroll of box: a line whose bending grows along it until it curls into a volute."""
    pts, s = [(x, y)], 0.0
    while s < length:
        h += sign * (k0 + (k1 - k0) * (s / length) ** p) * step
        x += step * math.cos(h)
        y += step * math.sin(h)
        pts.append((x, y))
        s += step
    return pts


HEDGE = [(-1.0, -0.15), (-1.0, 0.62), (-0.72, 0.9), (0.0, 1.0), (0.72, 0.9), (1.0, 0.62), (1.0, -0.15)]


def hedge(pts, hw=0.37, h=0.72, closed=False, role='box'):
    """A clipped box hedge along a line: a rounded-top ribbon standing on the gravel."""
    bm = K.bm(role)
    n = len(pts)
    rings = []
    for i, (x, y) in enumerate(pts):
        (xa, ya), (xb, yb) = (pts[i - 1], pts[(i + 1) % n]) if closed else (pts[max(i - 1, 0)], pts[min(i + 1, n - 1)])
        ln = math.hypot(xb - xa, yb - ya)
        px, py = -(yb - ya) / ln, (xb - xa) / ln
        rings.append([bm.verts.new(PL.p(x + px * a * hw, y + py * a * hw, z * h)) for a, z in HEDGE])
    m = len(HEDGE)
    for ra, rb in list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else []):
        for k in range(m):
            j = (k + 1) % m
            bm.faces.new((ra[k], ra[j], rb[j], rb[k]))
    if not closed:
        bm.faces.new(rings[0])
        bm.faces.new(list(reversed(rings[-1])))


QUARTER = [scroll(0.9, 2.0, math.radians(72), 16.5, 0.04, 1.5, 3.0, -1),          # the long arm, curling into its volute
           scroll(0.9, 12.9, math.radians(2), 7.4, 0.02, 1.55, 2.5, -1),          # the scroll at the head
           scroll(4.6, 0.9, math.radians(8), 7.6, 0.04, 1.5, 2.5, 1),             # the low volute
           scroll(9.7, 1.1, math.radians(97), 5.0, 0.05, 1.7, 2.2, 1),            # the side scroll
           scroll(3.2, 6.2, math.radians(60), 5.0, 0.05, 1.8, 2.2, 1),            # the tendril off the arm
           scroll(10.0, 13.1, math.radians(-112), 3.8, 0.05, 1.9, 2.0, -1)]       # the corner curl


def yew(name, x, y, k=1.0):
    """A clipped yew in three tiers."""
    prof = [(0.0, 0.0), (1.05, 0.05), (1.2, 0.55), (1.05, 1.25), (0.8, 1.4), (0.95, 1.6), (0.85, 2.3), (0.55, 2.45), (0.68, 2.65), (0.55, 3.25),
            (0.28, 3.55), (0.12, 3.85), (0.0, 3.95)]
    lathe(name, YEW, [(r * k * S, z * k * S) for r, z in prof], PL.p(x, y, 0.0), segs=18, smooth=True)


for s in (-1, 1):
    cx = s * 18.0
    gravel(f'bed{s}', ((cx - HU, PY - HV), (cx + HU, PY - HV), (cx + HU, PY + HV), (cx - HU, PY + HV)))
    c = 0.9
    hu, hv = HU - 0.2, HV - 0.2
    hedge([(cx - hu + c, PY - hv), (cx + hu - c, PY - hv), (cx + hu, PY - hv + c), (cx + hu, PY + hv - c), (cx + hu - c, PY + hv),
           (cx - hu + c, PY + hv), (cx - hu, PY + hv - c), (cx - hu, PY - hv + c)], closed=True)
    for q in QUARTER:
        for mu in (1, -1):
            for mv in (1, -1):
                hedge([(cx + mu * u, PY + mv * v) for u, v in q])
    hedge([(cx + 2.6 * math.cos(2 * math.pi * k / 40), PY + 3.4 * math.sin(2 * math.pi * k / 40)) for k in range(40)], closed=True)
    K.blob('box', cx, PY, 0.75, 1.1, 0.8)
    for u in (-1, 1):
        for v in (-1, 0, 1):
            yew(f'yew{s}{u}{v}', cx + u * (HU + 0.85), PY + v * (HV + 0.85), 0.95 if v else 0.8)

# ------------------------------------------------------------------ the fountains
def basin(name, x, y, r, jet_h, pedestal=True):
    lathe(name + 'Rim', STONE, [(r * S, 0.0), ((r + 0.15) * S, 0.25 * S), ((r + 0.15) * S, 0.55 * S), ((r + 0.3) * S, 0.62 * S), ((r + 0.3) * S, 0.78 * S),
                                ((r - 0.45) * S, 0.78 * S), ((r - 0.45) * S, 0.0)], PL.p(x, y, -0.1), segs=72)
    cylinder(name + 'Water', BASIN, (r - 0.42) * S, 0.52 * S, PL.p(x, y, -0.1), segs=72)
    z = 0.42
    if pedestal:
        lathe(name + 'Pedestal', STONE, [(1.6 * S, 0.0), (1.3 * S, 0.5 * S), (0.75 * S, 1.2 * S), (0.75 * S, 2.0 * S), (1.5 * S, 2.4 * S), (1.5 * S, 2.7 * S), (0.0, 2.7 * S)],
              PL.p(x, y, 0.3), segs=28)
        K.blob('bronze', x, y, 3.3, 0.9, 1.1)
        K.blob('bronze', x - 0.5, y + 0.2, 3.9, 0.55, 1.3)
        K.blob('bronze', x + 0.4, y - 0.2, 4.2, 0.45, 1.4)
        z = 4.4
    lathe(name + 'Jet', JET, [(0.32 * S, 0.0), (0.24 * S, jet_h * 0.45 * S), (0.13 * S, jet_h * 0.85 * S), (0.0, jet_h * S)], PL.p(x, y, z), segs=14, smooth=True)
    blob_cloud(name + 'Spray', JET, [(PL.p(x + 0.9 * math.cos(a), y + 0.9 * math.sin(a), 0.5), 0.55 * S, 0.45) for a in [2 * math.pi * k / 8 for k in range(8)]])


basin('hercules', 0.0, FY, 6.0, 6.5)
# the water parterre: lawn panels edged in box, two smaller fountains in each
for s in (-1, 1):
    panel = [(7.0, -49.8), (27.0, -49.8), (27.0, -56.5), (23.5, -60.0), (9.5, -60.0), (7.0, -57.5)]
    hedge([(s * x, y) for x, y in panel], hw=0.3, h=0.55, closed=True)
    for bx in (12.0, 21.5):
        basin(f'small{s}{bx}', s * bx, -54.6, 2.4, 3.2, pedestal=False)

# ------------------------------------------------------------------ the avenues of clipped limes
for s in (-1, 1):
    for xr in (38.0, 44.0, 50.0, 56.0):
        crowns = []
        j = 0
        while True:
            y = -22.0 - 5.0 * j
            j += 1
            x = s * xr
            if PL.r(x, y) + 3.0 > PL.reach - 3.2:
                break
            cylinder(f'limeTrunk{s}{xr}{j}', M['trunk'], 0.3 * S, 4.2 * S, PL.p(x, y, 0.0), segs=10, r2=0.22 * S)
            hh = rng.uniform(-0.2, 0.25)
            crowns.append((PL.p(x, y, 6.3 + hh), 2.55 * S, 1.05))
            crowns.append((PL.p(x + rng.uniform(-0.4, 0.4), y - 1.7, 5.9 + hh), 2.2 * S, 1.0))
            crowns.append((PL.p(x + rng.uniform(-0.4, 0.4), y + 1.7, 6.0 + hh), 2.2 * S, 1.0))
            crowns.append((PL.p(x, y, 7.7 + hh), 1.7 * S, 0.9))
        if crowns:
            blob_cloud(f'limes{s}{xr}', LIME, crowns, subdivisions=2)

# ------------------------------------------------------------------ the jetty and the steamboat on the lake
JX = -46.0
K.box('wood', JX - 1.2, SHORE - 0.5, JX + 1.2, 46.5, 0.35, 0.6)
for j in range(6):
    for sd in (-1, 1):
        yy = SHORE + 1.5 + j * 3.0
        K.box('wood', JX + sd * 1.05 - 0.18, yy - 0.18, JX + sd * 1.05 + 0.18, yy + 0.18, -0.4, 0.75)

BX, BY, BA = -44.8, 50.6, math.radians(42.0)
BL, BB = 15.5, 3.7
ca, sa = math.cos(BA), math.sin(BA)


def bp(u, v, z=0.0):
    """A point on the boat: u along it (bow +), v across."""
    return PL.p(BX + ca * u - sa * v, BY + sa * u + ca * v, z)


bm = bmesh.new()
rings = []
STN = [(-1.0, 0.62), (-0.85, 0.9), (-0.5, 1.0), (0.0, 1.0), (0.45, 0.95), (0.75, 0.72), (0.92, 0.38), (1.0, 0.04)]
SEC = [(-1.0, 1.5), (-0.96, 0.6), (-0.62, -0.15), (0.62, -0.15), (0.96, 0.6), (1.0, 1.5)]
for t, wf in STN:
    rings.append([bm.verts.new(bp(t * BL / 2, a * wf * BB / 2, z)) for a, z in SEC])
for a, b in zip(rings, rings[1:]):
    for k in range(len(SEC) - 1):
        bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
bm.faces.new(rings[0])
bm.faces.new(list(reversed(rings[-1])))
for a, b in zip(rings, rings[1:]):
    bm.faces.new((a[-1], a[0], b[0], b[-1]))
finish('boatHull', bm, HULL, smooth_all=True)
tube('boatBand', NAVY, [bp(t * BL / 2, wf * BB / 2 + 0.04, 1.05) for t, wf in STN] + [bp(t * BL / 2, -wf * BB / 2 - 0.04, 1.05) for t, wf in reversed(STN)], 0.14 * S)
# the deckhouse with real windows along its side, its roof deck and rail, the funnel
DU0, DU1, DV = -5.4, 2.6, 1.25
for sd in (-1, 1):
    ua, ub = (DU1, DU0) if sd > 0 else (DU0, DU1)                 # run so the wall's outside is to the right
    a0x, a0y = BX + ca * ua - sa * sd * DV, BY + sa * ua + ca * sd * DV
    b0x, b0y = BX + ca * ub - sa * sd * DV, BY + sa * ub + ca * sd * DV
    holes = [(0.9 + 1.15 * k, 2.05, 0.7, 0.85, 'round') for k in range(6)]
    F = wall(a0x, a0y, b0x, b0y, 1.45, 3.35, holes, role='hull', t=0.22)
    for u, zb, w, h, sh in holes:
        K.opening('glass', a0x + F[2] * u - F[4] * 0.22, a0y + F[3] * u - F[5] * 0.22, zb, w, h, F[4], F[5], 'rect', 0.1)
K.solid('hull', [(BX + ca * u - sa * v, BY + sa * u + ca * v) for u, v in ((DU0 + 0.25, -DV + 0.25), (DU1 - 0.25, -DV + 0.25), (DU1 - 0.25, DV - 0.25), (DU0 + 0.25, DV - 0.25))], 1.45, 3.3)
K.solid('hull', [(BX + ca * u - sa * v, BY + sa * u + ca * v) for u, v in ((DU0 - 0.03, -DV - 0.03), (DU0 + 0.25, -DV - 0.03), (DU0 + 0.25, DV + 0.03), (DU0 - 0.03, DV + 0.03))], 1.45, 3.35)
K.solid('hull', [(BX + ca * u - sa * v, BY + sa * u + ca * v) for u, v in ((DU1 - 0.25, -DV - 0.03), (DU1 + 0.03, -DV - 0.03), (DU1 + 0.03, DV + 0.03), (DU1 - 0.25, DV + 0.03))], 1.45, 3.35)
K.solid('hull', [(BX + ca * u - sa * v, BY + sa * u + ca * v) for u, v in ((DU0 - 0.6, -DV - 0.3), (DU1 + 0.5, -DV - 0.3), (DU1 + 0.5, DV + 0.3), (DU0 - 0.6, DV + 0.3))], 3.35, 3.55)
K.solid('wood', [(BX + ca * u - sa * v, BY + sa * u + ca * v) for u, v in ((DU0 - 0.3, -DV), (DU1 + 0.2, -DV), (DU1 + 0.2, DV), (DU0 - 0.3, DV))], 3.55, 3.62)
K.parapet([(BX + ca * u - sa * v, BY + sa * u + ca * v) for u, v in ((DU0 - 0.45, -DV - 0.2), (DU1 + 0.35, -DV - 0.2), (DU1 + 0.35, DV + 0.2), (DU0 - 0.45, DV + 0.2))],
          3.55, closed=True, h=0.85, spacing=0.7, role='hull')
cylinder('boatFunnel', IRON, 0.55 * S, 2.6 * S, bp(-0.6, 0.0, 3.5), segs=18)
cylinder('boatFunnelBand', GILT, 0.57 * S, 0.35 * S, bp(-0.6, 0.0, 5.45), segs=18)
cylinder('boatMast', WOOD, 0.08 * S, 4.6 * S, bp(4.6, 0.0, 1.5), segs=8)

# ------------------------------------------------------------------ visitors
spots = []
for _ in range(400):
    kind = rng.random()
    if kind < 0.45:
        x, y = rng.uniform(-60.0, 60.0), rng.uniform(-9.0, -4.5)
        if abs(x) < 5.5:
            continue
    elif kind < 0.7:
        x, y = rng.uniform(-3.5, 3.5), rng.uniform(-44.0, -10.0)
    elif kind < 0.85:
        x, y = rng.choice((-1, 1)) * rng.uniform(32.0, 35.0), rng.uniform(-46.0, -11.0)
    else:
        x, y = rng.uniform(-34.0, 34.0), rng.uniform(-47.0, -44.5)
    if math.hypot(x, y - FY) < 7.5 or any(math.hypot(x - px, y - py) < 2.0 for px, py in spots):
        continue
    spots.append((x, y))
    if len(spots) >= 30:
        break
K.people(spots, PL.people_scale(exaggerate=1.5), seed=1662)

K.build({'wall': WALL, 'trim': TRIM, 'stone': STONE, 'glass': GLASS, 'door': DOOR, 'slate': SLATE, 'copper': COPPER, 'gold': GILT, 'dark': SHADE,
         'box': BOX, 'bronze': M['bronze'], 'wood': WOOD, 'hull': HULL})

R = Matrix.Rotation(math.radians(-16.0), 4, 'Z')
for ob in list(set(bpy.data.objects) - BEFORE):
    ob.matrix_world = R @ ob.matrix_world
render('drottningholm')
