# Urnes Stave Church in the high-quality look (hq.py, parts.py, scenery.py), laid out in metres and drawn big on
# its terrace above the Lustrafjord, seen from the north-west so the famous north portal faces the camera.
# The church is built as a stave church is: a footing of dry stones, sill beams crossing at the corners, round
# corner staves, walls of upright planks standing in relief with dark joints between them, wall plates along their
# heads; the nave with its raised middle (clerestory walls with round gluggar windows) over the lean-to aisle roof
# that runs round all four sides, the lower chancel to the east, the little west porch; every roof laid in courses
# of pointed scale shingles (spon) standing proud of one another, ridge caps with carved crest boards, barge boards
# crossing over each gable; the ridge turret with its louvred belfry, flared skirt, shingled spire and iron cross.
# The north portal and the planks round it, the west gable and the north-west corner stave are carved with Urnes-
# style animal interlace in real relief; the windows and doors are real openings cut through the planks, with
# linings, frames, sills, set-back glass with glazing bars and board doors with iron straps.
# Round it: the churchyard's dry-stone wall of laid stones, the shingled lychgate with its open gates, headstones
# and iron crosses; the Urnes farm beside it (the white farmhouse with its entry porch and chimney, the red barn,
# the stabbur on its posts under a turf roof), apple trees; hay meadows with hay racks and roundpole fences, the
# gravel path up from the shore; the wooded slope rising behind (spruce in tiered crowns, birches); the fjord along
# the front, level with the base's top. Visitors and farm folk.
# The ground is one piece with the base (ground_tile).
# Run: blender -b --factory-startup -P urnes-stave-church.py -- urnes-stave-church-1024.png 1024 urnes-stave-church.blend [samples]
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hq import *
from hq import window_outline
from parts import *
import scenery

setup(base=False)
BEFORE = set(bpy.data.objects)
rng = random.Random(1130)
S = 0.075
PL = Plan(S)
K = Kit(PL)
R = PL.reach
nz = scenery._nz
RIM_T = PLINTH_R - 0.03


def mt(name, base, rough, vary, size, bump=0.0, bsize=0.05, ao=None, **kw):
    """A material whose mottle and bump are given in metres."""
    m = material(name, base, rough, vary=vary, vary_scale=1.0 / (size * S), bump=bump, bump_scale=1.0 / (bsize * S), **kw)
    return cavity(m, *ao) if ao else m


MAT = {
    'plank': mt('usPlank', '#6e4a33', 0.72, '#5f3f2b', 0.35, 0.25, 0.05, (0.01, 0.55)),
    'carve': mt('usCarve', '#86643f', 0.7, '#74563a', 0.3, 0.2, 0.04, (0.012, 0.42)),
    'beam': mt('usBeam', '#5e3f2b', 0.74, '#513626', 0.5, 0.2, 0.05, (0.012, 0.5)),
    'recess': material('usRecess', '#46332a', 0.9),
    'shingle': mt('usShingle', '#66513f', 0.82, '#574535', 0.4, 0.3, 0.05, (0.01, 0.5)),
    'deck': material('usDeck', '#4f392b', 0.85),
    'glass': mt('usGlass', '#566874', 0.42, '#61737f', 0.3),
    'door': mt('usDoor', '#62432c', 0.7, '#543825', 0.2),
    'iron': material('usIron', '#57585a', 0.45, metallic=0.5),
    'stoneA': mt('usStoneA', '#908c83', 0.9, '#7f7b73', 0.3, 0.5, 0.06, (0.01, 0.6)),
    'stoneB': mt('usStoneB', '#a09a8e', 0.9, '#8e887d', 0.3, 0.5, 0.06, (0.01, 0.6)),
    'stoneC': mt('usStoneC', '#85827d', 0.9, '#76736e', 0.3, 0.5, 0.06, (0.01, 0.6)),
    'core': mt('usCore', '#6d6a64', 0.95, '#5f5c57', 0.3, 0.4, 0.05),
    'head': mt('usHead', '#a8a49b', 0.8, '#97938a', 0.2, 0.2, 0.03),
    'white': mt('usWhite', '#e9e5dc', 0.7, '#dcd7cc', 0.4, 0.15, 0.05, (0.01, 0.6)),
    'trim': mt('usTrim', '#f3f1ea', 0.6, '#e8e5dd', 0.4),
    'red': mt('usRed', '#a23f2c', 0.78, '#8f3626', 0.4, 0.2, 0.05, (0.01, 0.55)),
    'slate': mt('usSlate', '#626a72', 0.6, '#565d65', 0.5, 0.25, 0.05, (0.01, 0.5)),
    'fdoor': mt('usFarmDoor', '#4f6b55', 0.6, '#47614c', 0.3),
    'chimney': mt('usChimney', '#d6d0c5', 0.85, '#c8c1b5', 0.3, 0.2, 0.04),
    'turf': mt('usTurf', '#6f9440', 0.9, '#7fa44a', 0.6, 0.5, 0.08),
    'hay': mt('usHay', '#c9b267', 0.95, '#b39d55', 0.3, 0.6, 0.04),
    'post': mt('usPost', '#8c7a63', 0.85, '#7a6954', 0.3),
}
MAT['tube'] = MAT['carve']
SMOOTH = {'tube', 'turf', 'hay'}


class Bag:
    """A building's geometry in its own frame, in metres: solids gathered per role, built once with its materials."""

    def __init__(self, name, matrix):
        self.name, self.m, self.bms = name, matrix, {}

    def bm(self, role):
        return self.bms.setdefault(role, bmesh.new())

    def pt(self, x, y, z):
        return self.m @ Vector((x, y, z))

    def build(self):
        for role, bm in self.bms.items():
            bmesh.ops.transform(bm, matrix=self.m, verts=bm.verts)
            finish(f'{self.name}{role.capitalize()}', bm, MAT[role], smooth_sides=False, smooth_all=role in SMOOTH)


def frame(X, Y, z, a):
    """A frame in metres at plan point (X, Y), z metres above the base's top, its x turned by a."""
    return Matrix.Translation(PL.p(X, Y, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Scale(S, 4)


def prism(bag, role, front, back):
    bm = bag.bm(role)
    add_prism(bm, [bm.verts.new(Vector(p)) for p in front], [bm.verts.new(Vector(p)) for p in back])


def bx(bag, role, x0, y0, x1, y1, z0, z1):
    q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    prism(bag, role, [(x, y, z0) for x, y in q], [(x, y, z1) for x, y in q])


def prism_x(bag, role, x0, x1, prof):
    prism(bag, role, [(x0, y, z) for y, z in prof], [(x1, y, z) for y, z in prof])


def cyl(bag, role, x, y, z0, z1, r, segs=10, r1=None):
    r1 = r if r1 is None else r1
    prism(bag, role, [(x + r * math.cos(2 * math.pi * k / segs), y + r * math.sin(2 * math.pi * k / segs), z0) for k in range(segs)],
          [(x + r1 * math.cos(2 * math.pi * k / segs), y + r1 * math.sin(2 * math.pi * k / segs), z1) for k in range(segs)])


def ball(bag, role, c, r, squat=1.0, sub=1):
    bmesh.ops.create_icosphere(bag.bm(role), subdivisions=sub, radius=1.0,
                               matrix=Matrix.Translation(c) @ Matrix.Diagonal((r, r, r * squat, 1.0)))


def beam_along(bag, role, p0, p1, up, w, h, lift=0.0):
    """A board along p0-p1, w wide, h deep, standing `lift` off along `up`."""
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0).normalized()
    side = d.cross(Vector(up)).normalized()
    up = side.cross(d).normalized()
    cs = [side * (-w / 2) + up * lift, side * (w / 2) + up * lift, side * (w / 2) + up * (lift + h), side * (-w / 2) + up * (lift + h)]
    prism(bag, role, [p0 + c for c in cs], [p1 + c for c in cs])


def sweep(bag, role, pts, r, sides=6, closed=False, ref=(0.0, 0.0, 1.0)):
    """A round tube through points (carved interlace, a helix)."""
    bm = bag.bm(role)
    n = len(pts)
    pts = [Vector(p) for p in pts]
    rings = []
    for i in range(n):
        a = pts[(i + 1) % n] if closed else pts[min(i + 1, n - 1)]
        b = pts[(i - 1) % n] if closed else pts[max(i - 1, 0)]
        T = (a - b).normalized()
        rf = Vector(ref)
        if abs(T.dot(rf)) > 0.95:
            rf = Vector((0.0, 0.0, 1.0)) if abs(T.z) < 0.9 else Vector((1.0, 0.0, 0.0))
        B = T.cross(rf).normalized()
        N = B.cross(T).normalized()
        rings.append([bm.verts.new(pts[i] + r * (math.cos(2 * math.pi * k / sides) * N + math.sin(2 * math.pi * k / sides) * B)) for k in range(sides)])
    for i in range(n if closed else n - 1):
        a, b = rings[i], rings[(i + 1) % n]
        for k in range(sides):
            bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
    if not closed:
        bm.faces.new(rings[0])
        bm.faces.new(list(reversed(rings[-1])))


class Wall:
    """A wall's outer face through (ox, oy) with outward normal (nx, ny): s runs along it to the right as seen from
    outside, d out from it, z up."""

    def __init__(self, ox, oy, nx, ny):
        self.ox, self.oy, self.nx, self.ny = ox, oy, nx, ny

    def at(self, s, d, z):
        return (self.ox - self.ny * s + self.nx * d, self.oy + self.nx * s + self.ny * d, z)

    def relief(self, bag, role, d0, d1, prof):
        prism(bag, role, [self.at(s, d1, z) for s, z in prof], [self.at(s, d0, z) for s, z in prof])

    def side(self, bag, role, s0, s1, prof):
        prism(bag, role, [self.at(s0, d, z) for d, z in prof], [self.at(s1, d, z) for d, z in prof])


def quad(s0, z0, s1, z1):
    return [(s0, z0), (s1, z0), (s1, z1), (s0, z1)]


def band(bag, w, outer, inner, d0, d1, role, skip=()):
    """A frame between two outlines (same count of points, the same way round), mitred, standing d0 to d1."""
    n = len(outer)
    for k in range(n):
        if k in skip:
            continue
        j = (k + 1) % n
        w.relief(bag, role, d0, d1, [outer[k], outer[j], inner[j], inner[k]])


def loop(kind, sa, sb, z0, z1, inset=0.0, foot=0.0):
    """An opening's outline: a rectangle, or a round head (its arch's top at z1), inset by `inset` at the sides and
    head and by `foot` at the foot."""
    w, h = sb - sa - 2 * inset, z1 - inset - z0 - foot
    c = (sa + sb) / 2
    if kind == 'round':
        return [(c + u, z0 + foot + v) for u, v in window_outline(w, h, 'round', steps=10)]
    return [(c + u, z0 + foot + v) for u, v in window_outline(w, h, 'rect')]


def circle_pts(c, zc, r, n=16, square=False):
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n - math.pi * 3 / 4
        ca, sa = math.cos(a), math.sin(a)
        f = r / max(abs(ca), abs(sa)) if square else r
        out.append((c + f * ca, zc + f * sa))
    return out


def plank_wall(bag, w, s0, s1, z0, z1, holes=(), top=None, role='plank', t=0.16, pw=0.34, gap=0.025, core='recess'):
    """Upright planks on wall w from s0 to s1, z0 up to z1 (or top(s) on a gable), each plank's face chamfered so it
    stands in relief, dark joints between them; holes (sa, sb, z0, z1, kind) left open through them and through the
    core behind them, which closes the joints."""
    ztop = top or (lambda s: z1)
    role_at = role if callable(role) else (lambda s: role)
    cuts = sorted({s0, s1} | {h[0] for h in holes if s0 < h[0] < s1} | {h[1] for h in holes if s0 < h[1] < s1})

    def spans(mid):
        col = sorted((h[2], h[3]) for h in holes if h[0] - 1e-6 <= mid <= h[1] + 1e-6)
        out, lo = [], z0
        for hz0, hz1 in col:
            if hz0 - lo > 0.03:
                out.append((lo, hz0))
            lo = hz1
        out.append((lo, None))
        return out

    for p, q in zip(cuts, cuts[1:]):
        if q - p < 0.05:
            continue
        n = max(1, round((q - p) / pw))
        wd = (q - p) / n
        for i in range(n):
            a, b = p + i * wd + gap / 2, p + (i + 1) * wd - gap / 2
            mid, wp = (a + b) / 2, b - a
            prof = [(a, -t), (b, -t), (b, -0.4 * t), (b - 0.2 * wp, 0.0), (a + 0.2 * wp, 0.0), (a, -0.4 * t)]
            for za, zb in spans(mid):
                if zb is None and min(ztop(a), ztop(b)) - za < 0.05:
                    continue
                prism(bag, role_at(mid), [w.at(s, d, za) for s, d in prof], [w.at(s, d, zb if zb is not None else ztop(s)) for s, d in prof])
        if core:
            mid = (p + q) / 2
            prof = [(p, -t - 0.2), (q, -t - 0.2), (q, -0.7 * t), (p, -0.7 * t)]
            for za, zb in spans(mid):
                if zb is None and min(ztop(p), ztop(q)) - za < 0.05:
                    continue
                prism(bag, core, [w.at(s, d, za) for s, d in prof], [w.at(s, d, (zb if zb is not None else ztop(s) - 0.02)) for s, d in prof])


def dress(bag, w, hole, t=0.16, frame='beam', leaf='door', glass='glass', f=0.13, lining='beam', bars='beam', hood=True):
    """An opening's real depth: its lining through the wall, a mitred frame standing proud round it, then a sill and
    a drip board over a window, set-back glass with glazing bars, or a set-back board door with iron straps; a
    round window in a square board; louvre boards across a belfry opening."""
    sa, sb, z0, z1, kind = hole
    back = -t - 0.22
    if kind == 'disc':
        c, zc, r = (sa + sb) / 2, (z0 + z1) / 2, (sb - sa) * 0.36
        sq, ci = circle_pts(c, zc, (sb - sa) / 2, square=True), circle_pts(c, zc, r)
        band(bag, w, sq, ci, back, 0.05, frame)
        band(bag, w, circle_pts(c, zc, r + 0.11), ci, 0.04, 0.11, frame)
        w.relief(bag, glass, back + 0.02, back + 0.07, circle_pts(c, zc, r + 0.02))
        w.relief(bag, bars, back + 0.07, back + 0.1, quad(c - 0.025, zc - r, c + 0.025, zc + r))
        w.relief(bag, bars, back + 0.07, back + 0.105, quad(c - r, zc - 0.025, c + r, zc + 0.025))
        return
    door = kind in ('door', 'round')
    shape = 'round' if kind == 'round' else 'rect'
    outer = loop(shape, sa, sb, z0, z1)
    th = 0.06
    band(bag, w, outer, loop(shape, sa, sb, z0, z1, th, 0.0 if door else th), back - 0.02, 0.0, lining, skip=(0,) if door else ())
    big = loop(shape, sa - f, sb + f, z0 - (0.0 if door else f), z1 + f)
    band(bag, w, big, outer, -0.03, 0.07, frame, skip=(0,) if door else ())
    if kind == 'louvre':
        n = int((z1 - z0) / 0.17)
        for k in range(n):
            zk = z0 + 0.1 + (z1 - z0 - 0.2) * k / max(1, n - 1)
            w.side(bag, frame, sa + th + 0.01, sb - th - 0.01, [(-0.02, zk + 0.1), (-0.02, zk + 0.15), (-0.24, zk - 0.03), (-0.24, zk - 0.08)])
        return
    inner = loop(shape, sa, sb, z0, z1, th - 0.012, 0.0 if door else th - 0.012)
    if door:
        w.relief(bag, leaf, back + 0.02, back + 0.09, inner)
        n = max(2, round((sb - sa) / 0.2))
        for k in range(n):
            u0 = sa + th + (sb - sa - 2 * th) * k / n + 0.012
            u1 = sa + th + (sb - sa - 2 * th) * (k + 1) / n - 0.012
            um = (u0 + u1) / 2
            ztop_ = z1 - th
            if shape == 'round':
                rr = (sb - sa) / 2 - th
                ztop_ = z1 - th - rr + math.sqrt(max(0.0, rr * rr - (um - (sa + sb) / 2) ** 2)) - 0.03
            w.relief(bag, leaf, back + 0.08, back + 0.12, quad(u0, z0, u1, ztop_))
        for zz in (z0 + 0.35, z0 + (z1 - z0) * 0.55):
            w.relief(bag, 'iron', back + 0.1, back + 0.15, quad(sa + th, zz, sb - th - 0.12, zz + 0.07))
            w.relief(bag, 'iron', back + 0.1, back + 0.16, circle_pts(sb - th - 0.14, zz + 0.035, 0.06, n=8))
        return
    w.relief(bag, glass, back + 0.02, back + 0.07, inner)
    cm, zm = (sa + sb) / 2, (z0 + z1) / 2
    w.relief(bag, bars, back + 0.07, back + 0.1, quad(cm - 0.025, z0, cm + 0.025, z1))
    for zz in ((zm,) if z1 - z0 < 1.0 else (z0 + (z1 - z0) / 3, z0 + 2 * (z1 - z0) / 3)):
        w.relief(bag, bars, back + 0.07, back + 0.105, quad(sa, zz - 0.025, sb, zz + 0.025))
    w.relief(bag, frame, -0.06, 0.17, quad(sa - f - 0.12, z0 - f - 0.09, sb + f + 0.12, z0 - f + 0.004))
    if hood:
        w.relief(bag, frame, -0.06, 0.15, quad(sa - f - 0.1, z1 + f + 0.004, sb + f + 0.1, z1 + f + 0.1))


def shingles(bag, A, B, C, D, course=0.4, tab=0.3, lip=0.08, thick=0.035, role='shingle', deck='deck', t_end=1.0, kind='scale'):
    """A roof face laid in courses: A, B its eave's ends, D and C its top's ends over A and B. Every course is a thin
    slab tilted out of the roof's plane so its lower edge stands `lip` proud of the course below it, that edge cut
    into pointed scale shingles (spon) or square slates, every other course set over by half; a board deck under."""
    A, B, C, D = Vector(A), Vector(B), Vector(C), Vector(D)
    nrm = (B - A).cross(D - A)
    if nrm.length < 1e-9:
        nrm = (B - A).cross(C - A)
    nrm.normalize()
    if nrm.z < 0:
        nrm = -nrm
    L = ((D - A).length + (C - B).length) / 2

    def P(s, t):
        return A.lerp(B, s).lerp(D.lerp(C, s), t)

    n = max(1, round(L * t_end / course))
    bm = bag.bm(role)
    notch = (0.14 if kind == 'scale' else 0.05) / L
    for k in range(n):
        t0 = t_end * k / n
        t1 = min(t_end, t_end * (k + 1.6) / n)
        m = max(1, round((P(1, t0) - P(0, t0)).length / tab))
        edges = [i / m for i in range(m + 1)]
        if k % 2 and m > 1:
            edges = [0.0] + [(i + 0.5) / m for i in range(m)] + [1.0]
        low = []
        for ea, eb in zip(edges, edges[1:]):
            if kind == 'scale':
                low += [(ea, t0 + notch), (ea + 0.22 * (eb - ea), t0 + notch * 0.3), ((ea + eb) / 2, t0), (eb - 0.22 * (eb - ea), t0 + notch * 0.3)]
            else:
                low += [(ea, t0 + notch), (ea + 0.06 * (eb - ea), t0), (eb - 0.06 * (eb - ea), t0)]
        low.append((1.0, t0 + notch))
        poly = low + [(1.0, t1), (0.0, t1)]
        top = [P(s, t) + nrm * (lip * (1.0 - (t - t0) / (t1 - t0))) for s, t in poly]
        add_prism(bm, [bm.verts.new(p) for p in top], [bm.verts.new(p - nrm * thick) for p in top])
    if deck:
        q = [A, B, C] if (C - D).length < 1e-6 else [A, B, C, D]
        prism(bag, deck, [p - nrm * 0.02 for p in q], [p - nrm * 0.17 for p in q])
    return nrm


def gable_roof(bag, x0, x1, yc, half, zw, tp, eave=0.5, verge=0.4, crest=True, crossed=(True, True), role='shingle',
               deck='deck', board='beam', kind='scale', course=0.4, tab=0.3, barge=(True, True)):
    """A pitched roof along x over walls at yc +- half whose heads stand at zw, its slope tp (rise per run): two faces
    of courses, the ridge capped, a carved crest board along it, barge boards up each gable, crossing over the apex."""
    he, ze, zr = half + eave, zw - eave * tp, zw + half * tp
    xa, xb = x0 - verge, x1 + verge
    shingles(bag, (xa, yc - he, ze), (xb, yc - he, ze), (xb, yc, zr), (xa, yc, zr), role=role, deck=deck, kind=kind, course=course, tab=tab)
    shingles(bag, (xb, yc + he, ze), (xa, yc + he, ze), (xa, yc, zr), (xb, yc, zr), role=role, deck=deck, kind=kind, course=course, tab=tab)
    c, e, th = 0.3, 0.13, 0.07
    prism_x(bag, board, xa - 0.04, xb + 0.04, [(yc - c, zr - c * tp + e), (yc, zr + e), (yc + c, zr - c * tp + e),
                                                (yc + c, zr - c * tp + e - th), (yc, zr + e - th), (yc - c, zr - c * tp + e - th)])
    if crest:
        pts = [(xa + 0.1, zr + e - 0.05), (xb - 0.1, zr + e - 0.05)]
        m = max(2, int((xb - xa - 0.2) / 0.32))
        for i in range(m, -1, -1):
            x = xa + 0.1 + (xb - xa - 0.2) * i / m
            pts.append((x, zr + e + 0.34))
            if i:
                pts.append((x - (xb - xa - 0.2) / m / 2, zr + e + 0.17))
        prism(bag, board, [(x, yc - 0.035, z) for x, z in pts], [(x, yc + 0.035, z) for x, z in pts])
    run = math.hypot(he, zr - ze)
    for x_end, out, on in ((xa, -1.0, barge[0]), (xb, 1.0, barge[1])):
        if not on:
            continue
        cross = crossed[0] if out < 0 else crossed[1]
        for side, off in ((-1.0, 0.02), (1.0, 0.05)):
            dy, dz = -side * he / run, (zr - ze) / run              # along the rake, up towards the ridge
            ny_, nz_ = side * (zr - ze) / run, he / run              # out of the roof, up
            ext = 1.0 if cross else 0.0
            p0 = (yc + side * he - dy * 0.06 - ny_ * 0.12, ze - dz * 0.06 - nz_ * 0.12)
            p1 = (yc + dy * ext - ny_ * 0.12, zr + dz * ext - nz_ * 0.12)
            wb = 0.34
            prof = [p0, p1, (p1[0] + ny_ * wb, p1[1] + nz_ * wb), (p0[0] + ny_ * wb, p0[1] + nz_ * wb)]
            if cross:
                prof.insert(2, (p1[0] + dy * 0.25 + ny_ * wb * 0.5, p1[1] + dz * 0.25 + nz_ * wb * 0.5))
            xi, xo = x_end + out * off, x_end + out * (off + 0.1)
            prism(bag, board, [(xi, y, z) for y, z in prof], [(xo, y, z) for y, z in prof])
    return ze, zr


def interlace(bag, w, sa, sb, za, zb, r=0.075):
    """Urnes-style interlace carved on planks inside a raised border: a slender beast's body looping in figure-eights,
    a thinner snake winding through it, the bands rising and dipping where they cross."""
    cs, cz = (sa + sb) / 2, (za + zb) / 2
    hs, hz = (sb - sa) / 2 - 0.17, (zb - za) / 2 - 0.17
    if zb - za > sb - sa:
        curves = ((3, 1, math.pi / 2, 0.0, r, 1.0, 1.0), (2, 1, 0.0, 0.0, r * 0.62, 0.55, 0.8))
    else:
        curves = ((1, 3, 0.0, math.pi / 2, r, 1.0, 1.0), (1, 2, 0.0, 0.0, r * 0.62, 0.8, 0.55))
    for p, q, ph1, ph2, rad, ws, wz in curves:
        N = 44 * max(p, q)
        pts = []
        for k in range(N):
            th = 2 * math.pi * k / N
            pts.append(w.at(cs + hs * ws * math.sin(p * th + ph1), 0.05 + 0.035 * math.sin(2 * max(p, q) * th + 0.5), cz + hz * wz * math.sin(q * th + ph2)))
        sweep(bag, 'tube', pts, rad, sides=6, closed=True, ref=(w.nx, w.ny, 0.0))
    band(bag, w, quad(sa, za, sb, zb), quad(sa + 0.07, za + 0.07, sb - 0.07, zb - 0.07), -0.03, 0.08, 'carve')


# ================================================================== the plan
XC, YC, CA, ZC = 0.4, 1.0, math.radians(144.0), 1.6      # the nave's middle on the plan, the church's turn, the terrace
U0, U1, V0, V1, RCN = -8.4, 11.6, -5.8, 7.4, 2.4         # the churchyard wall's centre line (church frame)


def to_plan(u, v):
    c, s_ = math.cos(CA), math.sin(CA)
    return XC + c * u - s_ * v, YC + s_ * u + c * v


def to_local(X, Y):
    c, s_ = math.cos(CA), math.sin(CA)
    dx, dy = X - XC, Y - YC
    return c * dx + s_ * dy, -s_ * dx + c * dy


def sd_yard(u, v):
    cu, cv = (U0 + U1) / 2, (V0 + V1) / 2
    qx, qy = abs(u - cu) - ((U1 - U0) / 2 - RCN), abs(v - cv) - ((V1 - V0) / 2 - RCN)
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - RCN


def shore_y(X):
    return -14.3 + 0.7 * math.sin(0.23 * X + 0.5) + 0.35 * math.sin(0.57 * X + 1.9)


def rect_d(x, y, x0, y0, x1, y1):
    qx, qy = max(x0 - x, 0.0, x - x1), max(y0 - y, 0.0, y - y1)
    return math.hypot(qx, qy) if (qx or qy) else -min(x - x0, x1 - x, y - y0, y1 - y)


CHURCH_RECTS = [(-4.6, -4.0, 4.6, 4.0), (4.6, -2.5, 9.4, 2.5), (-6.8, -1.3, -4.6, 1.3)]


def church_d(u, v):
    return min(rect_d(u, v, *r) for r in CHURCH_RECTS)


# the farm: (plan x, y, turn, length, width)
FARMHOUSE = (13.5, -4.8, math.radians(-25.0), 6.2, 4.2)
BARN = (13.2, 6.0, math.radians(115.0), 8.0, 5.4)
STABBUR = (16.0, -0.4, math.radians(-25.0), 2.8, 2.8)
FARM = [FARMHOUSE, BARN, STABBUR]


def foot_d(b, X, Y):
    x, y, a, L, W = b
    c, s_ = math.cos(a), math.sin(a)
    lx, ly = c * (X - x) + s_ * (Y - y), -s_ * (X - x) + c * (Y - y)
    return rect_d(lx, ly, -L / 2, -W / 2, L / 2, W / 2)


GATE_OUT = to_plan(U0 - 1.0, 0.0)
PATH = [(7.5, -13.9), (8.0, -11.0), (8.3, -8.2), GATE_OUT]
FARM_PATH = [(8.3, -8.2), (10.2, -7.2), (11.6, -7.0)]


def seg_d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def path_d(X, Y):
    return min(min(seg_d(X, Y, *a, *b) for a, b in zip(p, p[1:])) for p in (PATH, FARM_PATH))


SPRUCE_GROUPS = [(-11.5, 12.0, 4.2), (-15.5, 7.0, 2.6), (-7.0, 16.0, 2.4), (8.0, 14.6, 2.2), (-16.2, 2.2, 1.6)]


def in_forest(X, Y, m=0.0):
    return any(math.hypot(X - cx, Y - cy) < r + m for cx, cy, r in SPRUCE_GROUPS)


def terr(X, Y):
    z = ZC + 0.8 * sst(-4.0, 14.0, Y) - 0.5 * sst(7.0, 15.0, X) * (1.0 - sst(3.0, 10.0, Y))
    z += 4.0 * sst(10.0, 17.5, Y - 0.5 * X)
    z += 0.3 * nz(X * 0.09, Y * 0.09, 1.7) + 0.1 * nz(X * 0.3, Y * 0.3, 4.1)
    return z


def H(X, Y):
    """The ground's height in metres: the fjord level with the base's top, the bank up from it, the churchyard's
    flat terrace, the slope rising behind; everything brought down to the base's top inside the rim."""
    d = Y - shore_y(X)
    if d <= 0.0:
        return 0.0
    z = terr(X, Y)
    u, v = to_local(X, Y)
    z = ZC + (z - ZC) * sst(0.5, 2.6, sd_yard(u, v))
    z = 0.06 + (z - 0.06) * sst(0.15, 3.4, d)
    r = math.hypot(X, Y)
    z *= sst(0.0, 1.0, (R - 0.35 - r) / (2.4 + 0.5 * z))
    return max(z, 0.0)


def gz(X, Y):
    return H(X, Y)


# ------------------------------------------------------------------ the ground's paints
GRASS = [mt('usMeadow', '#6c9a42', 0.92, '#77a449', 2.0, 0.15, 0.04),
         mt('usHayField', '#83a046', 0.93, '#90a84e', 1.5, 0.3, 0.03),
         mt('usLawn', '#64953e', 0.9, '#6e9e44', 2.0, 0.12, 0.03),
         mt('usGravel', '#b9ac90', 0.92, '#a99d82', 0.4, 0.5, 0.03),
         mt('usForest', '#566c38', 0.94, '#61743e', 1.5, 0.3, 0.05),
         scenery.scenery_rock('usRock', '#8b877d', '#7a766d', scale=0.06),
         mt('usShore', '#a49e91', 0.92, '#918b7f', 0.3, 0.6, 0.04),
         mt('usWater', '#24585c', 0.2, '#2b6468', 3.0, 0.05, 0.6, coat=0.3),
         mt('usYard', '#a99d83', 0.93, '#998d74', 0.5, 0.4, 0.03)]
MEADOW, HAY, LAWN, GRAVEL, FOREST, ROCK, SHORE, WATER, YARD = range(9)


def hay_field(X, Y):
    """The hay meadows: in front of the churchyard down to the bank, along the left, on the slope behind; edges ragged."""
    e = 1.4 * nz(X * 0.22, Y * 0.22, 8.3)
    return (X < 3.0 + e and Y < -4.0 + e) or (X < -12.0 + e and Y < 4.0 + e) or (-3.0 + e < X < 7.0 + e and Y > 13.5 + e)


def pick(z, nzv, x, y):
    X, Y = x / S, y / S
    d = Y - shore_y(X)
    if math.hypot(x, y) > RIM_T:
        return WATER if d < 0.3 else MEADOW
    if d < 0.05 and z / S < 0.04:
        return WATER
    if d < 0.8 + 0.25 * nz(X * 0.5, Y * 0.5, 2.2):
        return SHORE
    u, v = to_local(X, Y)
    if sd_yard(u, v) < -0.35:
        if church_d(u, v) < 0.75 or (u < -6.0 and abs(v) < 0.75):
            return GRAVEL
        return LAWN
    if path_d(X, Y) < 0.75 + 0.12 * nz(X * 0.8, Y * 0.8, 5.0):
        return GRAVEL
    if min(foot_d(b, X, Y) for b in FARM) < 1.3:
        return YARD
    if nzv < 0.72 and Y > 8.0:
        return ROCK
    if in_forest(X, Y, 1.2):
        return FOREST
    if hay_field(X, Y):
        return HAY
    return MEADOW


land = ground_tile(lambda x, y: H(x / S, y / S) * S, GRASS, pick, rings=300, segs=900)

# ================================================================== the church (its frame: x east, y north, z up from the terrace)
CH = Bag('usChurch', frame(XC, YC, ZC, CA))
T = 0.16

# the walls (outer faces)
AN, AS_, AW, AE = Wall(0.0, 4.0, 0, 1), Wall(0.0, -4.0, 0, -1), Wall(-4.6, 0.0, -1, 0), Wall(4.6, 0.0, 1, 0)
NN, NS, NW_, NE = Wall(0.0, 2.5, 0, 1), Wall(0.0, -2.5, 0, -1), Wall(-3.1, 0.0, -1, 0), Wall(3.1, 0.0, 1, 0)
CN, CS, CE = Wall(0.0, 2.5, 0, 1), Wall(0.0, -2.5, 0, -1), Wall(9.4, 0.0, 1, 0)
PW, PN, PS = Wall(-6.8, 0.0, -1, 0), Wall(0.0, 1.3, 0, 1), Wall(0.0, -1.3, 0, -1)

AZ, NZ0, NZ, CZ, PZ = 4.3, 4.4, 7.9, 4.4, 2.5     # wall heads: aisle, clerestory foot and head, chancel, porch
TN, TC, TP = 1.6, 1.6, 1.43                       # roof slopes: nave, chancel, porch (the aisles 45 degrees)

PORTAL = (1.8, 2.9, 0.8, 3.3, 'round')
HOLES = {
    'AN': [PORTAL, (-2.8, -2.0, 2.0, 3.0, 'rect')],
    'AW': [(-3.25, -2.65, 2.2, 3.0, 'rect')],
    'NN': [(1.3, 1.9, 6.4, 7.0, 'disc'), (-1.9, -1.3, 6.4, 7.0, 'disc')],
    'CN': [(-8.0, -7.2, 2.0, 3.1, 'rect')],
    'CE': [(-0.4, 0.4, 2.1, 3.1, 'rect'), (-0.3, 0.3, 5.35, 5.95, 'disc')],
    'PW': [(-0.55, 0.55, 0.8, 2.3, 'door')],
}


def gtop(zw, half, tp, c=0.0):
    return lambda s: zw + (half - abs(s - c)) * tp - 0.24


carved = lambda s: 'carve' if 0.25 < s < 4.4 else 'plank'
plank_wall(CH, AN, -4.6, 4.6, 0.78, AZ - 0.3, HOLES['AN'], role=carved)
plank_wall(CH, AS_, -4.6, 4.6, 0.78, AZ - 0.3)
plank_wall(CH, AW, -4.0, 4.0, 0.78, AZ - 0.3, HOLES['AW'])
plank_wall(CH, AE, -4.0, 4.0, 0.78, AZ - 0.3)
plank_wall(CH, NN, -3.1, 3.1, NZ0, NZ - 0.3, HOLES['NN'])
plank_wall(CH, NS, -3.1, 3.1, NZ0, NZ - 0.3)
plank_wall(CH, NW_, -2.5, 2.5, NZ0, 0, top=gtop(NZ, 2.5, TN), role=lambda s: 'carve')
plank_wall(CH, NE, -2.5, 2.5, NZ0, 0, top=gtop(NZ, 2.5, TN))
plank_wall(CH, CN, -9.4, -4.6, 0.78, CZ - 0.3, HOLES['CN'])
plank_wall(CH, CS, 4.6, 9.4, 0.78, CZ - 0.3)
plank_wall(CH, CE, -2.5, 2.5, 0.78, 0, HOLES['CE'], top=gtop(CZ, 2.5, TC))
plank_wall(CH, PW, -1.3, 1.3, 0.78, 0, HOLES['PW'], top=gtop(PZ, 1.3, TP))
plank_wall(CH, PN, 4.6, 6.8, 0.78, PZ - 0.3)
plank_wall(CH, PS, -6.8, -4.6, 0.78, PZ - 0.3)
for key, w in (('AN', AN), ('AW', AW), ('NN', NN), ('CN', CN), ('CE', CE), ('PW', PW)):
    for hole in HOLES[key]:
        dress(CH, w, hole)

# the portal: its round-headed door, the carved planks either side and over it, the carved north-west corner stave
sa, sb, pz0, pz1, _ = PORTAL
rr_ = (sb - sa) / 2
cm_ = (sa + sb) / 2
AN.relief(CH, 'carve', -T - 0.2, 0.0, [(sa, pz1)] + [(cm_ + (rr_ + 0.01) * math.cos(math.pi - k * math.pi / 20), pz1 - rr_ + (rr_ + 0.01) * math.sin(math.pi - k * math.pi / 20)) for k in range(11)])
AN.relief(CH, 'carve', -T - 0.2, 0.0, [(sb, pz1)] + [(cm_ + (rr_ + 0.01) * math.cos(k * math.pi / 20), pz1 - rr_ + (rr_ + 0.01) * math.sin(k * math.pi / 20)) for k in range(11)])
interlace(CH, AN, 0.3, 1.58, 0.95, 3.95)
interlace(CH, AN, 3.12, 4.32, 0.95, 3.95)
sweep(CH, 'tube', [AN.at(s, 0.06 + 0.03 * math.sin(s * 9.0), 3.68 + 0.14 * math.sin(s * 7.0)) for s in [1.62 + 1.46 * k / 30 for k in range(31)]], 0.07,
      ref=(0.0, 1.0, 0.0))
roll = [(sa - 0.065, 0.85)] + [(cm_ + (rr_ + 0.065) * math.cos(math.pi - k * math.pi / 16), pz1 - rr_ + (rr_ + 0.065) * math.sin(math.pi - k * math.pi / 16))
                              for k in range(17)] + [(sb + 0.065, 0.85)]
sweep(CH, 'tube', [AN.at(s_, 0.08, z_) for s_, z_ in roll], 0.055, ref=(0.0, 1.0, 0.0))
interlace(CH, NW_, -1.25, 1.25, 7.95, 9.35, r=0.08)
for k in range(2):
    sweep(CH, 'tube', [(-4.6 + 0.29 * math.cos(th), 4.0 + 0.29 * math.sin(th), 0.95 + (th - math.pi * k) / (7 * math.pi) * 2.95)
                       for th in [math.pi * k + 7 * math.pi * i / 70 for i in range(71)]], 0.065)

# the footing of laid stones, the sill beams crossing at the corners, the corner staves, the wall plates
STONES = ('stoneA', 'stoneB', 'stoneC')


def stone(bag, c, lx, ly, lz, a, seed=None):
    r_ = rng if seed is None else random.Random(seed)
    out = bmesh.ops.create_icosphere(bag.bm(r_.choice(STONES)), subdivisions=1, radius=1.0,
                                     matrix=Matrix.Translation(c) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((lx, ly, lz, 1.0)))
    for v in out['verts']:
        v.co += Vector((r_.uniform(-0.12, 0.12) * lx, r_.uniform(-0.12, 0.12) * ly, r_.uniform(-0.1, 0.1) * lz))


def footing(w, s0, s1):
    w.relief(CH, 'core', -0.45, 0.2, quad(s0 - 0.3, -0.5, s1 + 0.3, 0.44 if w.nx else 0.42))
    n = max(1, round((s1 - s0 + 0.6) / 0.5))
    for row, zc in enumerate((0.1, 0.32)):
        for i in range(n):
            s = s0 - 0.3 + (s1 - s0 + 0.6) * (i + 0.5 + 0.5 * (row % 2) - 0.25) / n
            if not (s0 - 0.3 < s < s1 + 0.3):
                continue
            c = Vector(w.at(s, 0.18, zc))
            stone(CH, c, (s1 - s0 + 0.6) / n * 0.55, 0.2, 0.13, math.atan2(w.nx, -w.ny))


for w, s0, s1 in ((AN, -4.6, 4.6), (AS_, -4.6, 4.6), (AW, -4.0, 4.0), (AE, -4.0, -2.6), (AE, 2.6, 4.0), (CN, -9.4, -4.6),
                  (CS, 4.6, 9.4), (CE, -2.5, 2.5), (PW, -1.3, 1.3), (PN, 4.6, 6.8), (PS, -6.8, -4.6)):
    footing(w, s0, s1)
    lo = 0.45 if w.nx == 0 else 0.47
    w.relief(CH, 'beam', -0.26, 0.08, quad(s0 - 0.32, lo, s1 + 0.32, lo + 0.35))
for w, s0, s1, zt in ((AN, -4.6, 4.6, AZ), (AS_, -4.6, 4.6, AZ), (AW, -4.0, 4.0, AZ + 0.02), (AE, -4.0, 4.0, AZ + 0.02),
                      (NN, -3.1, 3.1, NZ), (NS, -3.1, 3.1, NZ), (NW_, -2.5, 2.5, NZ + 0.02), (NE, -2.5, 2.5, NZ + 0.02),
                      (CN, -9.4, -4.6, CZ), (CS, 4.6, 9.4, CZ), (CE, -2.5, 2.5, CZ + 0.02), (PN, 4.6, 6.8, PZ), (PS, -6.8, -4.6, PZ),
                      (PW, -1.3, 1.3, PZ + 0.02)):
    w.relief(CH, 'beam', -0.28, 0.1, quad(s0 - 0.22, zt - 0.32, s1 + 0.22, zt))
for x, y, z0, z1, r in [(x, y, 0.62, AZ - 0.3, 0.26) for x in (-4.6, 4.6) for y in (-4.0, 4.0)] + \
                       [(x, y, NZ0, NZ - 0.3, 0.22) for x in (-3.1, 3.1) for y in (-2.5, 2.5)] + \
                       [(9.4, y, 0.62, CZ - 0.3, 0.24) for y in (-2.5, 2.5)] + [(-6.8, y, 0.62, PZ - 0.3, 0.2) for y in (-1.3, 1.3)]:
    cyl(CH, 'beam', x, y, z0, z1, r, segs=12)
    cyl(CH, 'beam', x, y, z1 - 0.02, z1 + 0.12, r + 0.06, segs=12)

# ------------------------------------------------------------------ the roofs
# the aisles' lean-to roof round all four sides, hipped at the corners, a flashing board where it meets the clerestory
EO, EZ, IZ = (5.2, 4.6), AZ - 0.6, 5.8
OUT = [(EO[0], -EO[1]), (EO[0], EO[1]), (-EO[0], EO[1]), (-EO[0], -EO[1])]
INN = [(3.1, -2.5), (3.1, 2.5), (-3.1, 2.5), (-3.1, -2.5)]
for k in range(4):
    j = (k + 1) % 4
    shingles(CH, (*OUT[k], EZ), (*OUT[j], EZ), (*INN[j], IZ), (*INN[k], IZ))
    beam_along(CH, 'beam', (*OUT[k], EZ), (*INN[k], IZ), (OUT[k][0] * 0.5, OUT[k][1] * 0.5, 2.0), 0.26, 0.17, lift=0.0)
    a0, a1 = Vector((*OUT[k], EZ)), Vector((*OUT[j], EZ))
    beam_along(CH, 'beam', a0 - Vector((0, 0, 0.12)), a1 - Vector((0, 0, 0.12)), (0, 0, 1), 0.06, 0.2)
for w, s0, s1 in ((NN, -3.25, 3.25), (NS, -3.25, 3.25), (NW_, -2.65, 2.65), (NE, -2.65, 2.65)):
    e_ = 0.02 if w.nx else 0.0
    w.relief(CH, 'beam', -0.05, 0.13, quad(s0, IZ - 0.08 + e_, s1, IZ + 0.24 + e_))
NZE, NZR = gable_roof(CH, -3.1, 3.1, 0.0, 2.5, NZ, TN, eave=0.5, verge=0.42)
gable_roof(CH, 3.0, 9.4, 0.0, 2.5, CZ, TC, eave=0.45, verge=0.4, barge=(False, True))
gable_roof(CH, -6.8, -4.2, 0.0, 1.3, PZ, TP, eave=0.35, verge=0.3, crest=False, barge=(True, False), course=0.36, tab=0.26)

# the ridge turret: plank walls, louvred openings, its flared skirt and shingled spire, the iron cross
TH, TZ0, TZ1 = 0.75, 10.7, 13.4
for w in (Wall(0.0, TH, 0, 1), Wall(0.0, -TH, 0, -1), Wall(-TH, 0.0, -1, 0), Wall(TH, 0.0, 1, 0)):
    hole = (-0.42, 0.42, 12.05, 13.0, 'louvre')
    plank_wall(CH, w, -TH, TH, TZ0, TZ1 - 0.25, [hole], t=0.1, pw=0.25, gap=0.02)
    dress(CH, w, hole, t=0.1, f=0.1)
    w.relief(CH, 'beam', -0.18, 0.08, quad(-TH - 0.12, TZ1 - 0.27, TH + 0.12, TZ1))
bx(CH, 'recess', -0.5, -0.5, 0.5, 0.5, 11.85, 13.2)
for x in (-TH, TH):
    for y in (-TH, TH):
        cyl(CH, 'beam', x, y, TZ0, TZ1 - 0.25, 0.11, segs=8)
SK0, SK1, SZ0, SZ1 = 1.12, 0.5, TZ1 - 0.35, TZ1 + 0.3
so = [(SK0, -SK0), (SK0, SK0), (-SK0, SK0), (-SK0, -SK0)]
si = [(SK1, -SK1), (SK1, SK1), (-SK1, SK1), (-SK1, -SK1)]
SP0, SPZ0, SPZ1 = 0.62, SZ1 - 0.08, 18.3
sp = [(SP0, -SP0), (SP0, SP0), (-SP0, SP0), (-SP0, -SP0)]
for k in range(4):
    j = (k + 1) % 4
    shingles(CH, (*so[k], SZ0), (*so[j], SZ0), (*si[j], SZ1), (*si[k], SZ1), course=0.3, tab=0.22, lip=0.06, thick=0.025)
    beam_along(CH, 'beam', (*so[k], SZ0), (*si[k], SZ1), (so[k][0], so[k][1], 1.0), 0.16, 0.13, lift=0.0)
    shingles(CH, (*sp[k], SPZ0), (*sp[j], SPZ0), (0.0, 0.0, SPZ1), (0.0, 0.0, SPZ1), course=0.3, tab=0.2, lip=0.06, thick=0.025, t_end=0.95)
    beam_along(CH, 'beam', (*sp[k], SPZ0), (0.0, 0.0, SPZ1), (sp[k][0], sp[k][1], 0.3), 0.15, 0.12, lift=0.0)
cyl(CH, 'iron', 0.0, 0.0, SPZ1 - 0.4, SPZ1 + 1.6, 0.045, segs=6)
ball(CH, 'iron', Vector((0.0, 0.0, SPZ1 + 0.25)), 0.17, sub=2)
bx(CH, 'iron', -0.36, -0.04, 0.36, 0.04, SPZ1 + 1.05, SPZ1 + 1.13)

# ================================================================== the churchyard: its dry-stone wall, the lychgate, the graves
def yard_ring(step=0.5):
    """Points along the wall's centre line (rounded rectangle), with their outward normals."""
    cu, cv = (U0 + U1) / 2, (V0 + V1) / 2
    hu, hv = (U1 - U0) / 2 - RCN, (V1 - V0) / 2 - RCN
    path = []
    corners = [(cu + hu, cv - hv, -math.pi / 2), (cu + hu, cv + hv, 0.0), (cu - hu, cv + hv, math.pi / 2), (cu - hu, cv - hv, math.pi)]
    for (ax, ay, a0), (bx_, by, _) in zip(corners, corners[1:] + corners[:1]):
        for k in range(8):
            a = a0 + (math.pi / 2) * k / 8
            path.append((ax + RCN * math.cos(a), ay + RCN * math.sin(a)))
        a = a0 + math.pi / 2
        p0 = (ax + RCN * math.cos(a), ay + RCN * math.sin(a))
        p1 = (bx_ + RCN * math.cos(a), by + RCN * math.sin(a))
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(1, int(L / step))
        path += [(p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n) for i in range(n)]
    return path


def local_ground(u, v):
    return gz(*to_plan(u, v)) - ZC


RING = yard_ring()
GATE = (-1.35, 1.35)
for i, (u, v) in enumerate(RING):
    un, vn = RING[(i + 1) % len(RING)]
    if abs(u - U0) < 0.3 and GATE[0] < v < GATE[1] or (abs(un - U0) < 0.3 and GATE[0] < vn < GATE[1] and abs(u - U0) < 0.3):
        continue
    L = math.hypot(un - u, vn - v)
    if L < 1e-6 or L > 1.0:
        continue
    a = math.atan2(vn - v, un - u)
    nx_, ny_ = math.sin(a), -math.cos(a)                     # to the right of the path's direction: outward
    mu, mv = (u + un) / 2, (v + vn) / 2
    zo = min(0.0, local_ground(mu + nx_ * 0.9, mv + ny_ * 0.9))
    zb = zo - 0.25
    c_, s_ = math.cos(a), math.sin(a)
    prism(CH, 'core', [(mu + c_ * x - s_ * y, mv + s_ * x + c_ * y, zb) for x, y in quad(-L / 2 - 0.02, -0.3, L / 2 + 0.02, 0.3)],
          [(mu + c_ * x - s_ * y, mv + s_ * x + c_ * y, 0.9 + 0.01 * (i % 2)) for x, y in quad(-L / 2 - 0.02, -0.3, L / 2 + 0.02, 0.3)])
    rows = [zc for zc in (0.15, 0.45, 0.75) if zc > zo + 0.05] + [zo + 0.12 + 0.3 * k for k in range(int((0.0 - zo) / 0.3))]
    for zc in rows:
        for side in (-1, 1):
            off = 0.5 * ((i + int(zc * 7)) % 2) * L
            c = Vector((mu + nx_ * side * 0.24 + c_ * (off - L / 4), mv + ny_ * side * 0.24 + s_ * (off - L / 4), zc))
            stone(CH, c, L * 0.55, 0.22, 0.16, a)
    stone(CH, Vector((mu, mv, 0.98)), L * 0.6, 0.42, 0.12, a + rng.uniform(-0.1, 0.1))

# the lychgate over the path through the west wall: four posts, beams, a shingled roof with crossed barge boards, open gates
LG = Bag('usGate', frame(*to_plan(U0, 0.0), ZC, CA + math.pi / 2))     # its x along the wall, y out of the churchyard (west)
for x in (-1.25, 1.25):
    for y in (-0.55, 0.55):
        bx(LG, 'beam', x - 0.11, y - 0.11, x + 0.11, y + 0.11, -0.2, 2.35)
        stone(LG, Vector((x, y, 0.05)), 0.25, 0.25, 0.14, 0.0, seed=int(x * 10 + y * 100))
for y in (-0.55, 0.55):
    bx(LG, 'beam', -1.5, y - 0.12, 1.5, y + 0.12, 2.3, 2.55)
for x in (-1.25, 1.25):
    bx(LG, 'beam', x - 0.12, -0.8, x + 0.12, 0.8, 2.12, 2.32)
gable_roof(LG, -1.5, 1.5, 0.0, 0.55, 2.55, 1.25, eave=0.45, verge=0.3, crest=False, course=0.32, tab=0.24)
for sgn in (-1, 1):                                               # the two gates, swung open into the churchyard
    hinge = Vector((sgn * 1.1, 0.45, 0.0))
    a = math.radians(-70.0 * sgn)
    dirv = Vector((-sgn * math.cos(math.radians(70.0)), math.sin(math.radians(70.0)), 0.0))
    for z0_, z1_ in ((0.35, 0.47), (1.05, 1.17)):
        beam_along(LG, 'beam', hinge + Vector((0, 0, z0_)), hinge + dirv * 1.0 + Vector((0, 0, z0_)), (0, 0, 1), 0.06, z1_ - z0_)
    for k in range(7):
        p = hinge + dirv * (0.07 + 0.86 * k / 6)
        bx(LG, 'post', p.x - 0.03, p.y - 0.03, p.x + 0.03, p.y + 0.03, 0.2, 1.3 + 0.08 * math.sin(k * math.pi / 6))
LG.build()

# graves in rows: headstones with rounded and pointed heads, iron crosses, a few flowers
GRAVES = []
for v in (5.3, 6.4):
    for u in [-5.8 + 1.35 * k for k in range(12)]:
        GRAVES.append((u + rng.uniform(-0.15, 0.15), v + rng.uniform(-0.1, 0.1)))
for v in (-4.9,):
    for u in [-5.0 + 1.5 * k for k in range(10)]:
        GRAVES.append((u, v))
for u in (10.4,):
    for v in [-3.6 + 1.3 * k for k in range(7)]:
        GRAVES.append((u, v))
FLOWERS = []
for k, (u, v) in enumerate(GRAVES):
    if sd_yard(u, v) > -0.9 or church_d(u, v) < 0.9 or (abs(u - (-2.35)) < 1.0 and v > 4.0 and v < 5.9):
        continue
    kind = rng.random()
    w = Wall(u, v, -1, 0)
    if kind < 0.24:
        bx(CH, 'iron', u - 0.035, v - 0.035, u + 0.035, v + 0.035, -0.1, 1.05)
        bx(CH, 'iron', u - 0.04, v - 0.28, u + 0.04, v + 0.28, 0.7, 0.77)
        band(CH, w, circle_pts(0.0, 0.735, 0.17, n=12), circle_pts(0.0, 0.735, 0.12, n=12), -0.03, 0.03, 'iron')
    else:
        role = rng.choice(('head', 'stoneA', 'stoneB'))
        ww, hh = rng.uniform(0.5, 0.7), rng.uniform(0.6, 0.95)
        shape = rng.choice(('round', 'round', 'pointed', 'rect'))
        w.relief(CH, role, -0.08, 0.08, [(s, z - 0.15) for s, z in window_outline(ww, hh + 0.15, shape)])
        bx(CH, role, u - 0.15, v - ww / 2 - 0.08, u + 0.15, v + ww / 2 + 0.08, -0.1, 0.1)
    if rng.random() < 0.45:
        FLOWERS.append(CH.pt(u - 0.35, v + rng.uniform(-0.2, 0.2), 0.1))
CH.build()
if FLOWERS:
    blob_cloud('usFlowersR', M['red'], [(p, 0.13 * S, 0.8) for p in FLOWERS[::2]], subdivisions=1)
    blob_cloud('usFlowersY', M['yellow'], [(p, 0.13 * S, 0.8) for p in FLOWERS[1::2]], subdivisions=1)


# ================================================================== the farm
def foot_ground(b, pad=0.6):
    x, y, a, L, W = b
    c, s_ = math.cos(a), math.sin(a)
    zs = []
    for i in range(5):
        for j in range(5):
            lx, ly = -L / 2 - pad + (L + 2 * pad) * i / 4, -W / 2 - pad + (W + 2 * pad) * j / 4
            zs.append(gz(x + c * lx - s_ * ly, y + s_ * lx + c * ly))
    return min(zs), max(zs)


def foundation(bag, L, W, zlo, role='core'):
    """A building's stone foundation from below the lowest ground up to its sill."""
    bx(bag, role, -L / 2 - 0.12, -W / 2 - 0.12, L / 2 + 0.12, W / 2 + 0.12, zlo - 0.3, 0.32)
    for w, s0, s1 in ((Wall(0.0, -W / 2 - 0.12, 0, -1), -L / 2 - 0.1, L / 2 + 0.1), (Wall(-L / 2 - 0.12, 0.0, -1, 0), -W / 2 - 0.1, W / 2 + 0.1),
                      (Wall(0.0, W / 2 + 0.12, 0, 1), -L / 2 - 0.1, L / 2 + 0.1), (Wall(L / 2 + 0.12, 0.0, 1, 0), -W / 2 - 0.1, W / 2 + 0.1)):
        n = max(1, round((s1 - s0) / 0.55))
        rows = [0.18] + [0.18 - 0.3 * k for k in range(1, int((0.18 - zlo) / 0.3) + 1)]
        for row, zc in enumerate(rows):
            for i in range(n):
                s = s0 + (s1 - s0) * (i + 0.5 + 0.25 * (row % 2) - 0.125) / n
                stone(bag, Vector(w.at(s, 0.02, zc)), (s1 - s0) / n * 0.55, 0.12, 0.16, math.atan2(w.nx, -w.ny))


def corner_boards(bag, L, W, z0, z1, role):
    for x in (-L / 2, L / 2):
        for y in (-W / 2, W / 2):
            sx, sy = (1 if x > 0 else -1), (1 if y > 0 else -1)
            bx(bag, role, min(x - sx * 0.15, x + sx * 0.05), min(y - sy * 0.15, y + sy * 0.05),
               max(x - sx * 0.15, x + sx * 0.05), max(y - sy * 0.15, y + sy * 0.05), z0, z1)


# the white farmhouse: a storey and a half of upright panelling, white frames, a slate roof with its chimney, the entry porch
fx, fy, fa, FL, FW = FARMHOUSE
zlo, zhi = foot_ground(FARMHOUSE)
FH = Bag('usHouse', frame(fx, fy, zhi + 0.25, fa))
foundation(FH, FL, FW, zlo - zhi - 0.25)
HW, HP = 4.5, 0.8
hF, hB, hL, hR = Wall(0.0, -FW / 2, 0, -1), Wall(0.0, FW / 2, 0, 1), Wall(-FL / 2, 0.0, -1, 0), Wall(FL / 2, 0.0, 1, 0)
HH = {
    'F': [(-0.5, 0.5, 0.35, 2.4, 'door'), (-2.5, -1.6, 0.95, 2.25, 'rect'), (1.6, 2.5, 0.95, 2.25, 'rect'),
          (-2.45, -1.65, 3.0, 4.0, 'rect'), (1.65, 2.45, 3.0, 4.0, 'rect')],
    'L': [(-1.45, -0.55, 0.95, 2.25, 'rect'), (0.55, 1.45, 0.95, 2.25, 'rect')],
    'R': [(-1.45, -0.55, 0.95, 2.25, 'rect'), (0.55, 1.45, 0.95, 2.25, 'rect'), (-0.45, 0.45, 3.0, 4.0, 'rect'), (-0.3, 0.3, 4.75, 5.35, 'rect')],
    'B': [(-2.5, -1.6, 0.95, 2.25, 'rect'), (1.6, 2.5, 0.95, 2.25, 'rect')],
}
plank_wall(FH, hF, -FL / 2, FL / 2, 0.3, HW - 0.2, HH['F'], role='white', t=0.1, pw=0.22, gap=0.018)
plank_wall(FH, hB, -FL / 2, FL / 2, 0.3, HW - 0.2, HH['B'], role='white', t=0.1, pw=0.22, gap=0.018)
plank_wall(FH, hL, -FW / 2, FW / 2, 0.3, 0, HH['L'], top=gtop(HW, FW / 2, HP), role='white', t=0.1, pw=0.22, gap=0.018)
plank_wall(FH, hR, -FW / 2, FW / 2, 0.3, 0, HH['R'], top=gtop(HW, FW / 2, HP), role='white', t=0.1, pw=0.22, gap=0.018)
for key, w in (('F', hF), ('B', hB), ('L', hL), ('R', hR)):
    for hole in HH[key]:
        dress(FH, w, hole, t=0.1, frame='trim', leaf='fdoor', lining='trim', bars='trim', f=0.11)
corner_boards(FH, FL, FW, 0.25, HW, 'trim')
for w, s0, s1 in ((hF, -FL / 2, FL / 2), (hB, -FL / 2, FL / 2)):
    w.relief(FH, 'trim', -0.2, 0.06, quad(s0 - 0.15, HW - 0.3, s1 + 0.15, HW))
gable_roof(FH, -FL / 2, FL / 2, 0.0, FW / 2, HW, HP, eave=0.45, verge=0.35, crest=False, crossed=(False, False), role='slate', deck='deck',
           board='trim', kind='slate', course=0.32, tab=0.36)
for cxh in (-1.2, 1.6):
    bx(FH, 'chimney', cxh - 0.32, -0.32, cxh + 0.32, 0.32, HW, HW + FW / 2 * HP + 0.9)
    bx(FH, 'slate', cxh - 0.4, -0.4, cxh + 0.4, 0.4, HW + FW / 2 * HP + 0.9, HW + FW / 2 * HP + 1.02)
    bx(FH, 'recess', cxh - 0.2, -0.2, cxh + 0.2, 0.2, HW + FW / 2 * HP + 0.95, HW + FW / 2 * HP + 1.05)
FH.build()
PO = Bag('usPorch', FH.m @ Matrix.Translation((0.0, -FW / 2, 0.0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'))   # x out of the facade
for y in (-0.8, 0.8):
    bx(PO, 'trim', 1.35, y - 0.08, 1.51, y + 0.08, 0.3, 2.6)
    bx(PO, 'trim', -0.1, y - 0.09, 1.55, y + 0.09, 2.5, 2.68)
for k, (x0_, x1_, zt_) in enumerate(((0.0, 1.7, 0.3), (0.0, 1.95, 0.12))):
    bx(PO, 'chimney', x0_, -1.0 + 0.12 * k, x1_, 1.0 - 0.12 * k, -0.4, zt_)
gable_roof(PO, -0.2, 1.5, 0.0, 0.8, 2.68, 1.0, eave=0.25, verge=0.18, crest=False, crossed=(False, False), role='slate', board='trim',
           kind='slate', course=0.28, tab=0.3, barge=(False, True))
PO.build()

# the red barn: board walls with white corner boards and frames, the big doors in its gable, a slate roof
bxp, byp, ba, BL, BW = BARN
zlo, zhi = foot_ground(BARN)
BN = Bag('usBarn', frame(bxp, byp, zhi + 0.2, ba))
foundation(BN, BL, BW, zlo - zhi - 0.2)
BWH, BP = 4.2, 0.84
bF, bB, bL, bR = Wall(0.0, -BW / 2, 0, -1), Wall(0.0, BW / 2, 0, 1), Wall(-BL / 2, 0.0, -1, 0), Wall(BL / 2, 0.0, 1, 0)
BH = {'L': [(-1.2, 1.2, 0.35, 3.0, 'door'), (-0.5, 0.5, 4.3, 5.2, 'door')],
      'B': [(-3.1, -2.4, 1.5, 2.1, 'rect'), (-0.35, 0.35, 1.5, 2.1, 'rect'), (2.4, 3.1, 1.5, 2.1, 'rect'), (1.0, 1.9, 0.35, 2.4, 'door')],
      'F': [(-2.0, -1.3, 1.5, 2.1, 'rect'), (1.3, 2.0, 1.5, 2.1, 'rect')], 'R': []}
plank_wall(BN, bF, -BL / 2, BL / 2, 0.3, BWH - 0.2, BH['F'], role='red', t=0.1, pw=0.3, gap=0.022)
plank_wall(BN, bB, -BL / 2, BL / 2, 0.3, BWH - 0.2, BH['B'], role='red', t=0.1, pw=0.3, gap=0.022)
plank_wall(BN, bL, -BW / 2, BW / 2, 0.3, 0, BH['L'], top=gtop(BWH, BW / 2, BP), role='red', t=0.1, pw=0.3, gap=0.022)
plank_wall(BN, bR, -BW / 2, BW / 2, 0.3, 0, BH['R'], top=gtop(BWH, BW / 2, BP), role='red', t=0.1, pw=0.3, gap=0.022)
for key, w in (('F', bF), ('B', bB), ('L', bL)):
    for hole in BH[key]:
        dress(BN, w, hole, t=0.1, frame='trim', leaf='red', lining='trim', bars='trim', f=0.1)
for sgn in (-1, 1):                                                # the big doors' braces
    bL.relief(BN, 'trim', -0.2, -0.15, [(sgn * 0.08, 0.5), (sgn * 0.18, 0.5), (sgn * 1.08, 2.75), (sgn * 0.98, 2.75)])
corner_boards(BN, BL, BW, 0.25, BWH, 'trim')
for w, s0, s1 in ((bF, -BL / 2, BL / 2), (bB, -BL / 2, BL / 2)):
    w.relief(BN, 'trim', -0.2, 0.06, quad(s0 - 0.15, BWH - 0.3, s1 + 0.15, BWH))
gable_roof(BN, -BL / 2, BL / 2, 0.0, BW / 2, BWH, BP, eave=0.45, verge=0.35, crest=False, crossed=(False, False), role='slate', deck='deck',
           board='trim', kind='slate', course=0.34, tab=0.38)
BN.build()

# the stabbur: the storehouse on posts with their flat stones, its overhanging loft, a turf roof, the steps up
sx_, sy_, sa_, SL, SW = STABBUR
zlo, zhi = foot_ground(STABBUR, pad=0.2)
SB = Bag('usStabbur', frame(sx_, sy_, zhi, sa_))
for x in (-1.1, 1.1):
    for y in (-1.1, 1.1):
        stone(SB, Vector((x, y, 0.0)), 0.3, 0.3, 0.18, 0.3, seed=int(x * 7 + y * 13 + 50))
        bx(SB, 'beam', x - 0.13, y - 0.13, x + 0.13, y + 0.13, zlo - zhi - 0.2, 1.0)
        bx(SB, 'stoneB', x - 0.3, y - 0.3, x + 0.3, y + 0.3, 1.0, 1.1)
sbF, sbB, sbL, sbR = Wall(0.0, -1.3, 0, -1), Wall(0.0, 1.3, 0, 1), Wall(-1.3, 0.0, -1, 0), Wall(1.3, 0.0, 1, 0)
SH = [(-0.35, 0.35, 1.25, 2.85, 'door')]
for w in (sbF, sbB, sbL, sbR):
    plank_wall(SB, w, -1.3, 1.3, 1.1, 3.0, SH if w is sbF else (), role='beam', t=0.12, pw=0.3)
dress(SB, sbF, SH[0], t=0.12, frame='trim', leaf='door', lining='beam')
for w in (Wall(0.0, -1.55, 0, -1), Wall(0.0, 1.55, 0, 1), Wall(-1.55, 0.0, -1, 0), Wall(1.55, 0.0, 1, 0)):
    plank_wall(SB, w, -1.55, 1.55, 3.05, 0, top=(gtop(4.2, 1.55, 1.0) if w.nx else (lambda s: 4.15)), role='beam', t=0.12, pw=0.3)
for w in (sbF, sbB, sbL, sbR):
    w.relief(SB, 'beam', -0.1, 0.32, quad(-1.62, 2.95, 1.62, 3.08))
ze_, zr_ = gable_roof(SB, -1.55, 1.55, 0.0, 1.55, 4.2, 1.0, eave=0.4, verge=0.3, crest=False, crossed=(True, True), role='beam', deck='deck',
                      course=0.5, tab=0.6, kind='slate')
for k in range(5):                                                 # the steps up to the door, standing clear of it
    bx(SB, 'beam', -0.45 - 0.01 * (k % 2), -2.4 + 0.2 * k, 0.45 + 0.01 * (k % 2), -2.2 + 0.2 * k, -0.6, 0.2 + 0.22 * k)
SB.build()
# turf on the stabbur's roof: a lumpy layer of grass over its boards, tussocks in it
TV, TF = [], []
for side in (-1, 1):
    he = 1.55 + 0.4
    A = SB.m @ Vector((-1.85, side * he, ze_ + 0.08))
    Bv = SB.m @ Vector((1.85, side * he, ze_ + 0.08))
    Cv = SB.m @ Vector((1.85, 0.0, zr_ + 0.08))
    Dv = SB.m @ Vector((-1.85, 0.0, zr_ + 0.08))
    nrm = ((Bv - A).cross(Dv - A)).normalized()
    if nrm.z < 0:
        nrm = -nrm
    grid = []
    for i in range(13):
        row = []
        for j in range(7):
            s, t = i / 12, j / 6
            p = A.lerp(Bv, s).lerp(Dv.lerp(Cv, s), t)
            h = (0.2 + 0.07 * nz(p.x * 60, p.y * 60, side)) * S * (0.4 if j == 0 or i in (0, 12) else 1.0)
            row.append(len(TV))
            TV.append(tuple(p + nrm * h))
        grid.append(row)
    base = len(TV)
    for i in range(12):
        for j in range(6):
            TF.append((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    for i in range(13):
        for j in range(7):
            TV.append(tuple(Vector(TV[grid[i][j]]) - nrm * 0.22 * S))
    for i in range(12):
        for j in range(6):
            TF.append((base + i * 7 + j, base + i * 7 + j + 1, base + (i + 1) * 7 + j + 1, base + (i + 1) * 7 + j))
    for i in range(12):
        TF.append((grid[i][0], base + i * 7, base + (i + 1) * 7, grid[i + 1][0]))
        TF.append((grid[i + 1][6], base + (i + 1) * 7 + 6, base + i * 7 + 6, grid[i][6]))
    for j in range(6):
        TF.append((grid[0][j + 1], base + j + 1, base + j, grid[0][j]))
        TF.append((grid[12][j], base + 12 * 7 + j, base + 12 * 7 + j + 1, grid[12][j + 1]))
tb = bmesh.new()
tvs = [tb.verts.new(v) for v in TV]
for f_ in TF:
    tb.faces.new([tvs[i] for i in f_])
finish('usStabburTurf', tb, MAT['turf'], smooth_all=True)


# ================================================================== trees, meadows, hay racks, fences, the shore
def spruce(V, X, Y, h, r):
    """A spruce in tiers of grouped round crowns, narrowing to its top: never a cone."""
    z = gz(X, Y)
    cylinder(f'usSpruceTrunk{len(V)}', M['trunk'], 0.14 * S, 0.3 * h * S, PL.p(X, Y, z - 0.2), segs=6, r2=0.09 * S)
    tiers = 7
    for i in range(tiers):
        f = i / (tiers - 1)
        zc = z + h * (0.2 + 0.72 * f)
        ri = r * (1.0 - 0.82 * f) ** 0.95
        nb = max(3, round(7 * (1.0 - 0.55 * f)))
        a0 = rng.uniform(0, 2 * math.pi)
        for k in range(nb):
            a = a0 + 2 * math.pi * (k + rng.uniform(-0.2, 0.2)) / nb
            o = ri * rng.uniform(0.42, 0.6)
            V.append((PL.p(X + o * math.cos(a), Y + o * math.sin(a), zc - ri * rng.uniform(0.08, 0.3)), ri * rng.uniform(0.5, 0.64) * S, rng.uniform(0.55, 0.75)))
        V.append((PL.p(X, Y, zc), 0.62 * ri * S, 0.75))
    V.append((PL.p(X, Y, z + h * 0.97), 0.2 * r * S, 1.6))


def birch(V, X, Y, h, r):
    """A birch: a white trunk forking into a tall, loose crown of leafy groups that hangs low round the trunk."""
    z = gz(X, Y)
    cylinder(f'usBirchTrunk{len(V)}', BARK, 0.15 * S, 0.7 * h * S, PL.p(X, Y, z - 0.2), segs=8, r2=0.07 * S)
    for s_ in (-1, 1):
        a = rng.uniform(0, 2 * math.pi)
        p0 = PL.p(X, Y, z + 0.36 * h)
        p1 = PL.p(X + 0.4 * r * math.cos(a), Y + 0.4 * r * math.sin(a), z + 0.7 * h)
        bar(f'usBirchFork{len(V)}{s_}', BARK, p0, p1, 0.08 * S)
    for k in range(22):
        t = rng.uniform(0.0, 1.0)
        wide = r * (0.45 + 0.55 * math.sin(math.pi * (0.25 + 0.75 * t)))
        a, o = rng.uniform(0, 2 * math.pi), wide * math.sqrt(rng.uniform(0.15, 1.0))
        V.append((PL.p(X + o * math.cos(a), Y + o * math.sin(a), z + h * (0.38 + 0.56 * t)), r * rng.uniform(0.3, 0.42) * S, 1.15))


def apple(V, F_, X, Y, h=4.0, r=2.0):
    z = gz(X, Y)
    cylinder(f'usAppleTrunk{len(V)}', M['trunk'], 0.16 * S, 0.5 * h * S, PL.p(X, Y, z - 0.2), segs=8, r2=0.11 * S)
    for k in range(7):
        a, o = 2 * math.pi * k / 7 + rng.uniform(-0.3, 0.3), rng.uniform(0.35, 0.65) * r
        V.append((PL.p(X + o * math.cos(a), Y + o * math.sin(a), z + h * rng.uniform(0.62, 0.78)), r * rng.uniform(0.48, 0.6) * S, 0.8))
    V.append((PL.p(X, Y, z + h * 0.85), r * 0.62 * S, 0.8))
    for k in range(14):
        a, b = rng.uniform(0, 2 * math.pi), rng.uniform(-0.2, 0.9)
        F_.append((PL.p(X + 1.02 * r * math.cos(a) * math.cos(b), Y + 1.02 * r * math.sin(a) * math.cos(b), z + h * 0.72 + 0.8 * r * math.sin(b)), 0.14 * S, 1.0))


BARK = mt('usBark', '#e9e5dc', 0.7, '#cfc9be', 0.15)
SPR, BIR, APP, FRUIT = [], [], [], []
clear_of = lambda X, Y, m: (church_d(*to_local(X, Y)) > m and sd_yard(*to_local(X, Y)) > 0.8 + m * 0.3 and min(foot_d(b, X, Y) for b in FARM) > m
                            and path_d(X, Y) > 1.2 and math.hypot(X, Y) < R - 2.4)
for cx, cy, gr in SPRUCE_GROUPS:
    n = int(gr * gr * 0.55) + 2
    got = 0
    for _ in range(300):
        if got >= n:
            break
        a, o = rng.uniform(0, 2 * math.pi), gr * math.sqrt(rng.random())
        X, Y = cx + o * math.cos(a), cy + o * math.sin(a)
        rr2 = rng.uniform(1.2, 1.7)
        if not clear_of(X, Y, 2.0) or math.hypot(X, Y) > R - 1.2 - rr2 or any(math.hypot(X - px, Y - py) < 1.7 for px, py in [t[:2] for t in SPR]):
            continue
        SPR.append((X, Y, rng.uniform(7.5, 10.5) * (1.0 - 0.15 * o / gr), rr2))
        got += 1
SPV = []
for X, Y, h, r in SPR:
    spruce(SPV, X, Y, h, r)
for X, Y, h, r in [(-3.8, 15.0, 7.5, 2.0), (3.4, 15.4, 7.0, 1.9), (5.6, 13.2, 7.0, 1.7), (-14.6, -3.2, 8.0, 1.9),
                   (-16.6, -0.6, 7.0, 1.7), (-13.0, -10.0, 7.5, 1.8), (11.0, -12.6, 6.5, 1.6), (-8.4, 13.2, 8.0, 1.9), (9.6, 10.6, 7.0, 1.7)]:
    if clear_of(X, Y, 1.2):
        birch(BIR, X, Y, h, r)
    else:
        print('BIRCH SKIPPED', X, Y)
for X, Y in [(10.4, -10.3), (13.0, -10.6), (15.6, -8.6), (10.6, 12.2), (12.6, 10.9), (7.8, 12.0)]:
    if clear_of(X, Y, 1.0):
        apple(APP, FRUIT, X, Y, rng.uniform(3.6, 4.4), rng.uniform(1.6, 2.0))
    else:
        print('APPLE SKIPPED', X, Y)
SPRUCE = mt('usSpruce', '#33603a', 0.85, '#2b5432', 1.0, 0.35, 0.2)
SPRUCE2 = mt('usSpruce2', '#3b6b3f', 0.85, '#335d37', 1.0, 0.35, 0.2)
half = len(SPV) // 2
blob_cloud('usSpruces', SPRUCE, SPV[:half], subdivisions=1)
blob_cloud('usSpruces2', SPRUCE2, SPV[half:], subdivisions=1)
blob_cloud('usBirches', mt('usBirchLeaf', '#86b250', 0.85, '#94bd5c', 1.0, 0.4, 0.15), BIR, subdivisions=2)
blob_cloud('usApples', mt('usAppleLeaf', '#5f9a3d', 0.85, '#6ca646', 1.0, 0.4, 0.15), APP, subdivisions=2)
blob_cloud('usFruit', mt('usFruit', '#c8402f', 0.5, '#d4553a', 0.2), FRUIT, subdivisions=1)

# hay racks (hesjer) across the meadows: posts and wires hung thick with hay
PB = Bag('usPlanItems', frame(0.0, 0.0, 0.0, 0.0))
HAYB = []
for (ax, ay), (bx_, by) in (((-11.8, -7.4), (-6.4, -9.0)), ((-5.2, -9.4), (-1.4, -10.0)), ((-16.2, -2.0), (-13.8, 2.6))):
    L = math.hypot(bx_ - ax, by - ay)
    n = max(2, int(L / 1.8))
    for k in range(n + 1):
        X, Y = ax + (bx_ - ax) * k / n, ay + (by - ay) * k / n
        z = gz(X, Y)
        cyl(PB, 'post', X, Y, z - 0.3, z + 2.0, 0.06, segs=6)
    m = int(L / 0.32)
    for k in range(m + 1):
        X, Y = ax + (bx_ - ax) * k / m, ay + (by - ay) * k / m
        z = gz(X, Y)
        for zc, rad in ((0.55, 0.3), (1.0, 0.28), (1.42, 0.24)):
            HAYB.append((PL.p(X + rng.uniform(-0.04, 0.04), Y + rng.uniform(-0.04, 0.04), z + zc), rad * S * rng.uniform(0.9, 1.1), 1.25))
blob_cloud('usHayRacks', MAT['hay'], HAYB, subdivisions=1)


def skigard(ax, ay, bx_, by):
    """A roundpole fence: pairs of posts, the poles leaning between them all one way."""
    L = math.hypot(bx_ - ax, by - ay)
    ux, uy = (bx_ - ax) / L, (by - ay) / L
    for k in range(int(L / 1.4) + 1):
        X, Y = ax + ux * 1.4 * k, ay + uy * 1.4 * k
        z = gz(X, Y)
        for sgn in (-1, 1):
            cyl(PB, 'post', X - uy * 0.08 * sgn, Y + ux * 0.08 * sgn, z - 0.3, z + 1.35, 0.045, segs=5)
    for k in range(int((L - 1.5) / 0.38) + 1):
        X0, Y0 = ax + ux * (0.1 + 0.38 * k), ay + uy * (0.1 + 0.38 * k)
        X1, Y1 = X0 + ux * 1.35, Y0 + uy * 1.35
        beam_along(PB, 'post', (X0, Y0, gz(X0, Y0) + 0.12), (X1, Y1, gz(X1, Y1) + 1.15), (0, 0, 1), 0.07, 0.07)


for seg in (((-12.6, -11.6), (-6.0, -12.4)), ((-4.6, -12.5), (2.4, -12.0)), ((9.2, -7.8), (9.8, -1.6)), ((-12.6, 3.6), (-17.2, 5.6)),
            ((5.4, 12.0), (9.0, 8.6))):
    skigard(*seg[0], *seg[1])
PB.build()

# long grass in drifts over the hay meadows
TV2, TF2 = [[], []], [[], []]
got = 0
for _ in range(6000):
    if got >= 420:
        break
    X, Y = rng.uniform(-R, R), rng.uniform(-R, R)
    if math.hypot(X, Y) > R - 1.2 or nz(X * 0.3, Y * 0.3, 3.3) < -0.08:
        continue
    zg_ = gz(X, Y)
    if pick(zg_ * S, 1.0, X * S, Y * S) != HAY or path_d(X, Y) < 1.2:
        continue
    k = 0 if nz(X * 0.6, Y * 0.6, 7.7) > 0.0 else 1
    scenery._tussock(TV2[k], TF2[k], X * S, Y * S, (zg_ - 0.05) * S, 0.5 * S * rng.uniform(0.8, 1.25), rng)
    got += 1
for k, col in enumerate(('#a3ad58', '#8fa44c')):
    if TV2[k]:
        scenery._mesh(f'usLongGrass{k}', TV2[k], TF2[k], [mt(f'usLongGrass{k}', col, 0.9, col, 1.0)], smooth=True)

# a rowing boat on the fjord, its oars shipped
BT = Bag('usBoat', frame(1.8, -16.6, 0.0, math.radians(18.0)))
ST = []
for i in range(13):
    x = -2.2 + 4.4 * i / 12
    f = 1.0 - (x / 2.25) ** 2
    b = max(0.04, 0.68 * f ** 0.65)
    zg, zk = 0.42 + 0.22 * (x / 2.2) ** 2, -0.16 * f ** 0.5
    out = [(-b, zg), (-0.93 * b, zg - 0.38 * (zg - zk)), (-0.58 * b, zk + 0.1 * (zg - zk)), (0.0, zk), (0.58 * b, zk + 0.1 * (zg - zk)),
           (0.93 * b, zg - 0.38 * (zg - zk)), (b, zg)]
    inn = [(y * 0.86, zg - (zg - z) * 0.84) for y, z in reversed(out)]
    ST.append([(x, y, z) for y, z in out + inn])
bmb = BT.bm('trim')
rings = [[bmb.verts.new(p) for p in st] for st in ST]
for a, b in zip(rings, rings[1:]):
    for k in range(len(a)):
        j = (k + 1) % len(a)
        bmb.faces.new((a[k], a[j], b[j], b[k]))
bmb.faces.new(rings[0])
bmb.faces.new(list(reversed(rings[-1])))
for x in (-0.7, 0.6):
    bx(BT, 'post', x - 0.13, -0.55, x + 0.13, 0.55, 0.18, 0.26)
for y in (-0.25, 0.25):
    beam_along(BT, 'post', (-1.4, y, 0.3), (1.5, y * 1.2, 0.32), (0, 0, 1), 0.06, 0.05)
BT.build()

# boulders along the shore in a few groups, half in the water
BV, BF = [], []
for gx_, nn in ((-6.0, 4), (1.6, 3), (5.4, 5), (-10.8, 3), (12.0, 3)):
    gy_ = shore_y(gx_)
    for k in range(nn):
        X, Y = gx_ + rng.uniform(-1.4, 1.4), gy_ + rng.uniform(-0.5, 0.6)
        if math.hypot(X, Y) > R - 1.2:
            continue
        scenery._block(BV, BF, X * S, Y * S, (gz(X, Y) - 0.15) * S, rng.uniform(0.35, 0.7) * S, rng)
scenery._mesh('usBoulders', BV, BF, [scenery.scenery_rock('usBoulder', '#8f8a80', '#7d786f', scale=0.05)], smooth=False)

# ================================================================== people
spots = [(5.2, -5.6), (6.0, -4.4), (8.1, -10.6), (8.5, -6.6), (-9.6, -9.4), (-4.0, -10.6), (11.6, -1.9), (13.6, -8.2), (-12.4, -4.0),
         (3.4, -12.6)]
K.people([(x, y, gz(x, y)) for x, y in spots], PL.people_scale(1.5), seed=11)

# the whole scene turned so the camera looks along the plan's +y
TURN = Matrix.Rotation(math.radians(-32.0), 4, 'Z')
for ob in set(bpy.data.objects) - BEFORE:
    ob.matrix_world = TURN @ ob.matrix_world
render('urnes-stave-church')
